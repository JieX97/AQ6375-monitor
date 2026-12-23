# -*- coding: utf-8 -*-
"""
Yokogawa AQ6375 光谱分析仪 免费远程控制脚本
=============================================
方案：PC 通过网线连接 AQ6375 的 ETHERNET 口 -> Python + PyVISA + pyvisa-py（纯 Python 后端，免费）
依赖：pip install pyvisa pyvisa-py
可选：pip install matplotlib   （用于 --plot 保存曲线图）

用法示例：
  python aq6375_control.py --ip 192.168.1.100 --check
  python aq6375_control.py --ip 192.168.1.100 --center 1550 --span 10 --rbw 0.05 --sens MID --points 1001 --out scan.csv --plot scan.png

说明：
  * AQ6375 以太网为裸 socket（RAW），默认端口 10001，命令/响应以 CR+LF 结尾。
  * 连接后必须先认证：OPEN "用户名" -> AUTHENTICATE CRAM-MD5. -> 发送密码 -> READY
    出厂默认用户名为 anonymous，此时密码可填任意字符串（本脚本默认 "anonymous"）。
  * 同一时刻只允许一个控制端连接（先关掉 AQ6370 Viewer 或其它脚本）。
  * 本脚本按官方样例流程：:INITiate:SMODe SINGle -> *CLS -> :INITiate -> 轮询 :STATus:OPERation:EVENt? 的 bit0。
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time

DEFAULT_PORT = 10001
DEFAULT_IP = os.environ.get("AQ6375_IP", "192.168.1.9")   # 当前这台仪器的 IP；可用环境变量 AQ6375_IP 覆盖


def import_pyvisa():
    try:
        import pyvisa  # noqa: F401
        return pyvisa
    except ImportError:
        sys.exit("缺少 pyvisa，请先执行:  pip install pyvisa pyvisa-py")


def connect(ip: str, port: int = DEFAULT_PORT, user: str = "anonymous",
            password: str = "anonymous", timeout_ms: int = 120000):
    """建立 TCPIP SOCKET 连接并完成 OPEN 认证。"""
    pyvisa = import_pyvisa()
    # "@py" 强制使用纯 Python 的 pyvisa-py 后端，无需安装 NI-VISA / Keysight IO Libraries
    rm = pyvisa.ResourceManager("@py")
    resource = f"TCPIP0::{ip}::{port}::SOCKET"
    inst = rm.open_resource(resource)
    inst.read_termination = "\r\n"
    inst.write_termination = "\r\n"
    inst.timeout = timeout_ms          # 毫秒；点数多时读取较慢，给足超时

    resp = inst.query(f'OPEN "{user}"').strip()
    if "AUTHENTICATE" not in resp.upper():
        inst.close()
        raise ConnectionError(f"OPEN 认证握手异常，仪器返回: {resp!r}（检查 IP/端口/REMOTE INTERFACE 设置）")

    resp = inst.query(password).strip()
    if resp.upper() != "READY":
        inst.close()
        raise ConnectionError(f"用户名或密码被拒绝，仪器返回: {resp!r}（检查 REMOTE USER ACCOUNT）")

    inst.write(":FORMat:DATA ASCii")   # 轨迹数据用 ASCII 文本传，便于 Python 解析
    return inst


def parse_floats(resp: str) -> list[float]:
    """解析仪器返回的逗号分隔浮点数；兼容可能出现的 IEEE 块头（#<n><len>）。"""
    s = resp.strip()
    if s.startswith("#") and len(s) > 2 and s[1].isdigit():
        ndigit = int(s[1])
        length = int(s[2:2 + ndigit])
        s = s[2 + ndigit:2 + ndigit + length]
    vals: list[float] = []
    for tok in s.replace("\r", "").replace("\n", "").split(","):
        tok = tok.strip()
        if tok:
            vals.append(float(tok))
    return vals


def single_sweep(inst, timeout_s: float = 300.0) -> None:
    """单次扫描并等待完成。"""
    inst.write(":INITiate:SMODe SINGle")
    inst.write("*CLS")
    inst.write(":INITiate")
    t0 = time.time()
    while True:
        ev = inst.query(":STATus:OPERation:EVENt?").strip()
        try:
            done = int(float(ev)) & 1          # bit0 = 扫描完成
        except ValueError:
            done = 0
        if done:
            return
        if time.time() - t0 > timeout_s:
            raise TimeoutError(f"等待扫描完成超时（{timeout_s:.0f} s），仪器事件寄存器={ev!r}")
        time.sleep(0.3)


def active_trace(inst, default: str = "TRA") -> str:
    """查询仪器当前激活的轨迹（TRA~TRG）；查询失败时退回 default。"""
    try:
        resp = inst.query(":TRACe:ACTive?").strip().upper()
        if resp.startswith("TR"):
            resp = resp[2:]
        if resp in ("A", "B", "C", "D", "E", "F", "G"):
            return "TR" + resp
    except Exception:
        pass
    return default


def fetch_trace(inst, trace: str = "TRA"):
    """读取指定轨迹的 X（波长）与 Y（功率），返回 nm / dBm。"""
    x_raw = parse_floats(inst.query(f":TRACe:X? {trace}"))
    y_raw = parse_floats(inst.query(f":TRACe:Y? {trace}"))
    n = min(len(x_raw), len(y_raw))
    x, y = x_raw[:n], y_raw[:n]
    # AQ6375 的 :TRACe:X? 返回波长（单位 m），这里统一换算成 nm
    if x and max(x) < 1e-2:
        x = [v * 1e9 for v in x]
    return x, y


def apply_settings(inst, args) -> None:
    """把命令行给出的测量条件写入仪器（未给出的保持仪器面板当前值）。"""
    if args.start is not None:
        inst.write(f":SENSe:WAVelength:STARt {args.start}nm")
    if args.stop is not None:
        inst.write(f":SENSe:WAVelength:STOP {args.stop}nm")
    if args.center is not None:
        inst.write(f":SENSe:WAVelength:CENTer {args.center}nm")
    if args.span is not None:
        inst.write(f":SENSe:WAVelength:SPAN {args.span}nm")
    if args.rbw is not None:
        inst.write(f":SENSe:BWIDth:RESolution {args.rbw}nm")
    if args.sens is not None:
        inst.write(f":SENSe:SENSe {args.sens}")
    if args.points is not None:
        inst.write(":SENSe:SWEep:POINts:AUTO OFF")
        inst.write(f":SENSe:SWEep:POINts {args.points}")


def save_csv(path: str, x: list[float], y: list[float]) -> None:
    # utf-8-sig 便于 Excel 直接双击打开
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["wavelength_nm", "power_dbm"])
        for wl, pw in zip(x, y):
            w.writerow([f"{wl:.6f}", f"{pw:.4f}"])


def save_plot(path: str, x: list[float], y: list[float]) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("[提示] 未安装 matplotlib，跳过出图（pip install matplotlib）")
        return
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    ax.plot(x, y, linewidth=0.9, color="#1f5fa8")
    ax.set_xlabel("Wavelength (nm)")
    ax.set_ylabel("Power (dBm)")
    ax.set_title("Yokogawa AQ6375 Spectrum")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    print(f"已保存曲线图: {path}")


def main() -> None:
    p = argparse.ArgumentParser(description="Yokogawa AQ6375 以太网免费控制（PyVISA + pyvisa-py）")
    p.add_argument("--ip", default=DEFAULT_IP, help=f"AQ6375 的 IP 地址，默认 {DEFAULT_IP}（可用环境变量 AQ6375_IP 覆盖）")
    p.add_argument("--port", type=int, default=DEFAULT_PORT, help="远程端口，默认 10001")
    p.add_argument("--user", default="anonymous", help="REMOTE USER ACCOUNT 用户名，默认 anonymous")
    p.add_argument("--password", default="anonymous", help="密码；anonymous 用户可填任意字符串")
    p.add_argument("--check", action="store_true", help="只连接并打印仪器标识，不扫描")
    p.add_argument("--center", type=float, help="中心波长 nm（1200~2400）")
    p.add_argument("--span", type=float, help="扫描跨度 nm")
    p.add_argument("--start", type=float, help="起始波长 nm")
    p.add_argument("--stop", type=float, help="终止波长 nm")
    p.add_argument("--rbw", type=float, help="分辨率 nm（0.05/0.1/0.2/0.5/1/2）")
    p.add_argument("--sens", choices=["NORM", "MID", "HIGH1", "HIGH2", "HIGH3", "NAUT", "NHLD"],
                   help="灵敏度档位")
    p.add_argument("--points", type=int, help="采样点数（101~50001）")
    p.add_argument("--trace", default=None, help="读取哪条轨迹 TRA~TRG；默认读取仪器当前激活的轨迹")
    p.add_argument("--out", default="aq6375_scan.csv", help="输出 CSV 路径")
    p.add_argument("--plot", default="", help="可选：输出 PNG 曲线图路径")
    p.add_argument("--sweep-timeout", type=float, default=300.0, help="等待扫描完成的超时秒数")
    args = p.parse_args()

    inst = None
    try:
        inst = connect(args.ip, args.port, args.user, args.password)
        try:
            idn = inst.query("*IDN?").strip()
        except Exception:
            idn = "(仪器未返回 *IDN?)"
        print(f"已连接: {idn}")

        if args.check:
            return

        trace = (args.trace or active_trace(inst)).upper()
        if not trace.startswith("TR"):
            trace = "TR" + trace
        print(f"读取轨迹: {trace}")

        apply_settings(inst, args)
        print("开始单次扫描 ...")
        single_sweep(inst, args.sweep_timeout)

        x, y = fetch_trace(inst, trace)
        if not x:
            sys.exit("未读到轨迹数据，请检查仪器是否已扫描出波形。")
        print(f"读取 {len(x)} 点: {x[0]:.4f} nm ~ {x[-1]:.4f} nm, 峰值 {max(y):.2f} dBm")

        save_csv(args.out, x, y)
        print(f"已保存 CSV: {args.out}")
        if args.plot:
            save_plot(args.plot, x, y)
    except Exception as e:  # noqa: BLE001
        print(f"[错误] {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        if inst is not None:
            try:
                inst.write("CLOSE")   # 退出远程，仪器回到本地面板操作
            except Exception:
                pass
            try:
                inst.close()
            except Exception:
                pass


if __name__ == "__main__":
    main()
