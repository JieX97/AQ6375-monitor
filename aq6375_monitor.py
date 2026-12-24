
# -*- coding: utf-8 -*-
"""
Yokogawa AQ6375 实时光谱监测窗口（免费方案：Python + pyvisa-py + tkinter + matplotlib）
====================================================
功能：
  * 连接 AQ6375 后循环「单次扫描 -> 读取轨迹 -> 刷新曲线」，电脑上实时看到光谱；
  * 空格：开始 / 暂停实时刷新；F5：手动单次扫描；Ctrl+S（或按钮）：随时保存当前光谱快照；
  * 快照 = 完整 CSV（wavelength_nm, power_dbm）+ 带标注的 PNG，存到 snapshots/ 目录；
  * 可切换轨迹（TRA~TRG）：切换时设为仪器当前激活轨迹，并保留该轨迹原有属性（不自动修改）；
  * FIX（冻结）轨迹：不扫描，只显示/可保存它的冻结数据，标题与属性栏标注 FIX；要实时刷新请手动把“轨迹属性”选为 WRITE；
  * 可手动设置当前轨迹属性（WRITE / FIX / MAX / MIN / RAVG），设置后回读显示；
  * 可改测量条件（中心波长 / 跨度 / 分辨率 / 灵敏度 / 采样点数）后「应用并扫描」；
  * 多轨迹叠加对比：勾选 TRA~TRG 任意其它轨迹与主轨迹同屏显示（带 [属性] 标注）；
  * 自动保存 + 测量日志：按“每隔 N 秒”或“每 N 次扫描”自动保存 CSV+PNG 到 snapshots/auto/，
    并往 snapshots/测量日志.csv 追加 时间/轨迹/峰值/峰值波长/积分总功率 等记录；
  * 仪器内置分析：谱宽(阈值/包络/RMS/Peak-RMS)、陷波宽度、DFB-LD、FP-LD、LED、SMSR、功率、PMD、
    WDM、滤波器峰/谷、WDM 滤波器峰/谷；结果在侧栏显示并导出 snapshots/analysis/*.csv；
  * 软件端分析（自定义参数，纯电脑计算，FIX 轨迹也能算）：谱宽/总览（可调阈值 dB 宽度、功率重心、RMS 宽度、
    积分/平均功率、底噪估计）、峰分析（最小峰间距/突出度/最小峰高/峰数/平滑窗口/范围可调，逐个给波长/功率/
    相对主峰/宽度/突出度）、SMSR（边模间隔可调）；支持随扫描自动刷新、图上标注峰、导出 snapshots/analysis/soft_*.csv；
  * 仪器标记：峰/谷搜索、点击图表放置 M0/M1/M2、读波长/功率及 Δλ/ΔP；
  * 稳定性时间序列：每个新扫描帧记录峰值功率、峰值波长、积分总功率，画在独立窗口并自动写 CSV；
  * Y 轴控制：读取/设置仪器参考电平、dB/格、参考位置（主刻度 Y1），绘图纵轴与仪器一致；
  * [第二梯队] 二进制高速取数：临时切换 :FORMat:DATA REAL,64 走 IEEE 块读取（失败自动回退 ASCII 并重连）；
  * [第二梯队] 曲线运算：A − B 差值曲线（dB，自动把 B 插值到 A 的波长网格，紫红色显示）；
  * [第二梯队] 线标记 L1/L2 区间分析：点图放置或手动输入两条竖线波长，实时统计区间峰值/最小/平均/积分功率/可调阈值 dB 宽度/RMS 宽度/纹波，可缩放到区间；
  * [第二梯队] 坐标/单位切换：横轴 nm / THz / cm⁻¹，纵轴 dBm / dBm/nm / W（软件显示换算，原始数据与 CSV 仍为 nm/dBm）；
  * [第二梯队] 快照元数据/备注：每次保存另写同名 .json，含仪器型号、全部测量条件、轨迹属性、显示单位、备注等；
  * [自定义文件名] 工具栏“文件名”框可自定义手动快照（Ctrl+S）的三件套文件名，留空自动命名；支持 {time}/{date}/{trace}/{seq} 占位符，重名自动加 _2/_3；保存成功弹绿色提示卡+按钮变绿“✓ 已保存”，连点 1.5 s 内不重复生成文件；
  * [自定义保存位置] 工具栏“保存位置…”或“显示”页设置数据根目录（默认程序目录）：快照存 <根目录>\snapshots\、仪器下载存 <根目录>\instrument_files\，设置写入 aq6375_settings.json 下次启动沿用；
  * [第二梯队] 软件平滑：移动平均（仅显示，不改原始数据、-210 无效点先插值补齐）；
  * [FFT 实时分析] “FFT”标签页：每帧对当前主轨迹做线性功率去趋势 + 加窗 FFT，实时显示单边幅度谱与最强周期峰表
    （空间频率 f(1/nm)、周期 Δλ(nm)、等效光程差 OPD(µm)、幅度/相对峰值/调制深度），独立 FFT 曲线窗口可实时跟随，
    支持窗函数/去趋势/横纵轴/频率显示范围调整，并可导出 snapshots/analysis/fft_*.csv + .png；
  * [多通道 FFT 对比] FFT 页勾选 TRA~TRG（可多选）后随每帧自动叠加多通道 FFT（只读查询各轨迹，不改 ACTive/属性），
    “抓取并对比”立即重读；图例/读数逐通道显示属性与最强峰；导出 snapshots/analysis/fft_multi_*.csv（长表）+ .png；
  * [FFT 随快照同步存储] 保存快照（手动 Ctrl+S / 自动保存）时若勾选了 FFT 分析：在光谱数据同一文件夹、同一主干同步写
    <主干>_FFT.csv + <主干>_FFT.png（勾选“启用实时 FFT”时，针对所保存的那一帧）；若还勾选了多通道“对比通道”，
    再加 <主干>_FFT_多通道.csv + <主干>_FFT_多通道.png（长表 + 叠加图）；参数取保存时 FFT 页当前设置，结果记入 <主干>.json 的 fft 字段；
  * [第二梯队] 峰值居中/自动跟踪：一键把峰值波长设为中心，或开启每次扫描后自动居中跟踪；
  * [第 14 项] 批量扫描：按条件列表自动循环「改中心/跨度/分辨率/灵敏度/点数 → 扫描 → 保存 CSV/PNG/JSON」，
    支持重复次数、停止、汇总 CSV（snapshots/batch_时间/）；
  * [第 15 项] 仪器文件管理：浏览 AQ6375 内部内存（INT）或 USB（EXT）里的文件，按扩展名筛选、多选/全部下载
    到 instrument_files/INT（或 EXT）/（读取 :MMEMory:CATalog? 与 :MMEMory:DATA?，单文件上限约 1 MB）；
  * [第 16 项] 自动仪器屏幕截图：每次保存数据（手动/自动/批量/温控）时自动截取 AQ6375 屏幕，存成同目录 `<数据文件名>_仪器屏幕.png`（只存这一张 PNG，不再另存 BMP），并在数据同名 JSON 的 instrument_screen 字段记录结果；不再单独操作；
  * [第 17 项] 马弗炉程序联动（“温控”标签页）：炉子没有通信接口时，照说明书只填数字（每行 温度 时间，即 CTC 程序 SP/T 顺序）推算各段时刻，
    到保温段中点（可取点位置可调）自动做一次单次扫描并保存 CSV/PNG/JSON 到 snapshots/temp_时间/，
    另存程序段.csv、采集记录.csv，可勾选要采集的段、定时/立即对齐启动、随时停止；
  * 功能说明窗口（工具栏“功能说明 (F1)”）逐项解释每个按钮/控件的作用；各控件悬停也有提示。

运行：
  python aq6375_monitor.py                    # 默认连 192.168.1.9:10001
  python aq6375_monitor.py --ip 192.168.1.9
  python aq6375_monitor.py --live             # 启动即开始实时刷新
  AQ6375Monitor.exe                           # 打包版（与普通程序相同用法；设置文件/数据在 exe 同目录）

仪器 IP 设置：
  * 程序右上角“IP 设置…”可修改仪器 IP 与端口（默认 192.168.1.9:10001），保存并立即重连，
    同时写入与 exe/程序同目录的 aq6375_settings.json（下次启动沿用）；
  * 也可用命令行 --ip/--port 或环境变量 AQ6375_IP 临时指定；
    优先级：--ip/--port > 环境变量 AQ6375_IP > 设置文件 > 默认 192.168.1.9:10001；
  * 光谱仪网络参数：IP 192.168.1.9，子网掩码 255.255.255.0，默认网关 192.168.1.1；
    电脑有线网卡需与仪器同网段（例如电脑 IP 192.168.1.20 / 掩码 255.255.255.0 / 网关 192.168.1.1）；
    可在同一“IP 设置…”对话框下半部分“电脑有线网卡 IP（本机）”里填电脑 IP/子网掩码/默认网关后点
    “应用电脑 IP（需管理员）”（Windows 会弹出 UAC 确认；内部就是调用随包 setup_pc_network.ps1 自动识别有线网卡，
    与独立的“配置网卡-右键以管理员身份运行.bat”是同一套逻辑；只改有线网卡、不影响 Wi-Fi；网关默认 192.168.1.1；
    应用成功后自动重连仪器）。

注意：
  * 同一时刻只允许一个客户端：本程序运行（占用连接）期间，别再开别的脚本 / Viewer；
    关闭窗口时会自动发 CLOSE 释放仪器面板。
  * 运行期间仪器处于远程状态（REMOTE 灯亮、面板锁定），这是正常现象。
  * 仪器端分析/标记仅对属性为 WRITE 的激活轨迹生效；当前轨迹为 FIX 时界面会提示。
  * 本窗口需要带 tkinter 的 Python 3.11（VS Code 当前解释器已具备）。
"""
from __future__ import annotations

import csv
import ipaddress
import json
import math
import os
import queue
import re
import select
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import types
from pathlib import Path

import matplotlib

matplotlib.use("TkAgg")
import numpy as np  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_agg import FigureCanvasAgg  # noqa: E402
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import FormatStrFormatter  # noqa: E402

import tkinter as tk  # noqa: E402
from tkinter import filedialog, ttk  # noqa: E402

from aq6375_control import (  # noqa: E402
    DEFAULT_IP,
    DEFAULT_PORT,
    active_trace,
    apply_settings,
    connect,
    parse_floats,
)

if getattr(sys, "frozen", False):
    # PyInstaller 打包成 exe 后 __file__ 指向临时解包目录 _MEIPASS；设置与数据必须放在 exe 所在目录
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent
DATA_ROOT = APP_DIR                 # 数据根目录（可自定义；默认程序目录）
SNAP_DIR = DATA_ROOT / "snapshots"
AUTO_DIR = SNAP_DIR / "auto"
ANALYSIS_DIR = SNAP_DIR / "analysis"
SCREEN_DIR = SNAP_DIR / "screens"
LOG_PATH = SNAP_DIR / "测量日志.csv"
SETTINGS_PATH = APP_DIR / "aq6375_settings.json"
DATA_ROOT_NOTE = ""                 # 启动加载设置时的提示（空=正常）
CONFIG_IP = ""                      # aq6375_settings.json 中保存的仪器 IP（空=默认）
CONFIG_PORT = 0                     # aq6375_settings.json 中保存的端口（0=默认）


def valid_instrument_host(host: str) -> bool:
    """校验仪器地址：IPv4（4 段 0~255）或合法主机名；不接受空白/非法字符。"""
    h = str(host or "").strip()
    if not h or len(h) > 253 or any(ch.isspace() for ch in h):
        return False
    parts = h.split(".")
    if all(part.isdigit() for part in parts):
        return len(parts) == 4 and all(0 <= int(part) <= 255 for part in parts)
    hostname = r"[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    return bool(re.fullmatch(rf"{hostname}(\.{hostname})*", h))


def save_settings() -> bool:
    """把当前保存位置与仪器地址写入 aq6375_settings.json（下次启动自动沿用）。"""
    try:
        payload = {"version": 1, "data_root": str(DATA_ROOT)}
        if CONFIG_IP:
            payload["ip"] = CONFIG_IP
        if CONFIG_PORT:
            payload["port"] = int(CONFIG_PORT)
        SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
        tmp = SETTINGS_PATH.with_name(SETTINGS_PATH.name + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, SETTINGS_PATH)
        return True
    except Exception:
        return False


def configure_data_root(root, persist: bool = True, create: bool = True) -> Path:
    """切换数据保存根目录（其下仍是 snapshots\\ 与 instrument_files\\）。

    校验并（create=True 时）创建目录、在 snapshots\\ 写探针确认可写后，才更新
    DATA_ROOT / SNAP_DIR / AUTO_DIR / ANALYSIS_DIR / SCREEN_DIR / LOG_PATH 全局变量；
    失败抛异常且保持原位置不变。persist=True 时写入设置文件，下次启动沿用。
    """
    global DATA_ROOT, SNAP_DIR, AUTO_DIR, ANALYSIS_DIR, SCREEN_DIR, LOG_PATH
    raw = str(root if root is not None else "").strip().strip('"').strip("'")
    if not raw:
        raise ValueError("保存位置不能为空")
    p = Path(raw).expanduser()
    if not p.is_absolute():
        p = APP_DIR / p
    p = p.resolve()
    if p.exists() and not p.is_dir():
        raise NotADirectoryError(f"不是文件夹：{p}")
    if create:
        p.mkdir(parents=True, exist_ok=True)
        snap = p / "snapshots"
        snap.mkdir(parents=True, exist_ok=True)
        probe = snap / f".aq6375_write_test_{os.getpid()}.tmp"
        try:
            with open(probe, "wb") as f:
                f.write(b"ok")
        finally:
            try:
                probe.unlink()
            except Exception:
                pass
    DATA_ROOT = p
    SNAP_DIR = p / "snapshots"
    AUTO_DIR = SNAP_DIR / "auto"
    ANALYSIS_DIR = SNAP_DIR / "analysis"
    SCREEN_DIR = SNAP_DIR / "screens"
    LOG_PATH = SNAP_DIR / "测量日志.csv"
    if persist:
        save_settings()
    return p


def configure_instrument_target(ip, port, persist: bool = True) -> bool:
    """设置仪器地址（写入 CONFIG_IP / CONFIG_PORT 全局变量）；persist=True 时写回设置文件。

    校验失败抛 ValueError；返回值为设置文件是否写入成功（False 表示仅本次运行生效）。
    """
    global CONFIG_IP, CONFIG_PORT
    h = str(ip or "").strip()
    if not valid_instrument_host(h):
        raise ValueError(f"IP 地址格式无效：{ip!r}")
    try:
        p = int(str(port).strip())
    except Exception:
        raise ValueError(f"端口无效：{port!r}") from None
    if not (1 <= p <= 65535):
        raise ValueError("端口需在 1~65535 之间")
    CONFIG_IP = h
    CONFIG_PORT = p
    if persist:
        return save_settings()
    return True


def load_settings() -> str:
    """启动时读取 aq6375_settings.json 的 ip/port/data_root；返回提示文字（正常为空）。"""
    global DATA_ROOT_NOTE, CONFIG_IP, CONFIG_PORT
    DATA_ROOT_NOTE = ""
    try:
        if not SETTINGS_PATH.exists():
            return ""
        data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return ""
        ip_raw = str(data.get("ip") or "").strip()
        if ip_raw and valid_instrument_host(ip_raw):
            CONFIG_IP = ip_raw
        try:
            port_raw = int(data.get("port") or 0)
            if 1 <= port_raw <= 65535:
                CONFIG_PORT = port_raw
        except Exception:
            pass
        raw = str(data.get("data_root") or "").strip()
        if not raw:
            return ""
        p = Path(raw).expanduser()
        if not p.is_absolute():
            p = APP_DIR / p
        p = p.resolve()
        if p == APP_DIR:
            return ""
        if not p.exists() or not p.is_dir():
            DATA_ROOT_NOTE = f"上次设置的保存位置不可用（{p}），本次使用默认位置：{APP_DIR}"
            return DATA_ROOT_NOTE
        configure_data_root(p, persist=False, create=False)
    except Exception as e:  # noqa: BLE001
        DATA_ROOT_NOTE = f"读取设置文件失败（{type(e).__name__}: {e}），本次使用默认位置：{APP_DIR}"
    return DATA_ROOT_NOTE


load_settings()


def resolve_instrument_target(cli_ip=None, cli_port=None):
    """按优先级解析启动时的仪器地址：--ip/--port > 环境变量 AQ6375_IP > 设置文件 > 默认。"""
    env_ip = (os.environ.get("AQ6375_IP") or "").strip()
    ip = str(cli_ip).strip() if cli_ip else (env_ip or CONFIG_IP or DEFAULT_IP)
    ip = str(ip).strip()
    port = int(cli_port) if cli_port is not None else int(CONFIG_PORT or DEFAULT_PORT)
    if not valid_instrument_host(ip):
        raise ValueError(f"仪器 IP 无效：{ip!r}（可用 --ip 指定，如 --ip 192.168.1.9）")
    if not (1 <= port <= 65535):
        raise ValueError(f"仪器端口无效：{port}（应为 1~65535，AQ6375 默认 10001）")
    return ip, port


# =====================================
# 电脑有线网卡 IP 设置（本机 PC 侧，窗口内“IP 设置…”）
# =====================================
PC_IP_DEFAULT = "192.168.1.20"
PC_MASK_DEFAULT = "255.255.255.0"
PC_GATEWAY_DEFAULT = "192.168.1.1"      # 与光谱仪网关一致（光谱仪：IP 192.168.1.9 / 掩码 255.255.255.0 / 网关 192.168.1.1）
PC_IP_RESULT_FILE = Path(tempfile.gettempdir()) / "aq6375_pc_ip_result.txt"


def valid_pc_ipv4(addr: str) -> bool:
    """校验电脑网卡 IPv4 地址：合法单播地址（非 0.0.0.0、回环、组播、保留/广播）。"""
    s = str(addr or "").strip()
    try:
        ip = ipaddress.IPv4Address(s)
    except Exception:
        return False
    if ip.is_unspecified or ip.is_loopback or ip.is_multicast or ip.is_reserved:
        return False
    if s == "255.255.255.255":
        return False
    return True


def mask_to_prefix(mask: str):
    """点分十进制子网掩码（如 255.255.255.0）→ 前缀长度 1~30；非法返回 None。"""
    s = str(mask or "").strip()
    try:
        ip = ipaddress.IPv4Address(s)
    except Exception:
        return None
    v = int(ip)
    inv = (~v) & 0xFFFFFFFF
    if inv & (inv + 1):          # 掩码必须由连续的高位 1 构成
        return None
    prefix = bin(v).count("1")
    if prefix < 1 or prefix > 30:
        return None
    return prefix


def prefix_to_mask(prefix: int) -> str:
    """前缀长度（1~30）→ 点分十进制子网掩码。"""
    p = max(0, min(32, int(prefix)))
    return str(ipaddress.IPv4Address((0xFFFFFFFF << (32 - p)) & 0xFFFFFFFF))


def ip_in_same_subnet(ip_a: str, prefix: int, ip_b: str) -> bool:
    """判断 ip_a/prefix 与 ip_b 是否在同一 IPv4 子网（ip_b 非法时返回 False）。"""
    try:
        net = ipaddress.IPv4Interface(f"{str(ip_a).strip()}/{int(prefix)}").network
        return ipaddress.IPv4Address(str(ip_b).strip()) in net
    except Exception:
        return False


def locate_pc_network_script():
    """查找随程序/随包分发的 setup_pc_network.ps1（exe 打包时也内嵌一份）。"""
    cands = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        cands.append(Path(meipass) / "setup_pc_network.ps1")
    cands.append(APP_DIR / "setup_pc_network.ps1")
    try:
        cands.append(Path(__file__).resolve().parent / "setup_pc_network.ps1")
    except Exception:
        pass
    for cand in cands:
        try:
            if cand.is_file():
                return cand
        except Exception:
            pass
    return None


def parse_pc_ip_result(result_file) -> tuple | None:
    """读取网卡脚本结果文件：返回 (ok, detail)，尚无结果返回 None；detail 为 ips|gateways。"""
    p = Path(result_file)
    try:
        if not p.exists():
            return None
        txt = p.read_text(encoding="utf-8-sig", errors="replace").strip()
    except Exception:
        return None
    if txt.startswith("OK|"):
        return True, txt[3:].strip()
    if txt.startswith("ERR|"):
        return False, txt[4:].strip()
    return None


def launch_pc_network_script(ip: str, prefix: int, gateway: str = "") -> tuple:
    """以管理员权限运行随包 setup_pc_network.ps1（与独立“配置网卡”bat 同一套逻辑）。

    返回 (已启动?, 说明, 结果文件路径)；脚本结果写入临时文件供界面轮询。
    """
    if sys.platform != "win32":
        return False, "仅支持 Windows", PC_IP_RESULT_FILE
    src = locate_pc_network_script()
    if src is None:
        return False, "未找到 setup_pc_network.ps1（应与程序/exe 放在同一目录，或重新解压发布包）", PC_IP_RESULT_FILE
    result_file = PC_IP_RESULT_FILE
    try:
        if result_file.exists():
            result_file.unlink()
    except Exception:
        pass
    try:
        run_script = Path(tempfile.gettempdir()) / "aq6375_setup_pc_network_run.ps1"
        shutil.copyfile(src, run_script)
    except Exception as e:  # noqa: BLE001
        return False, f"准备网卡脚本失败：{type(e).__name__}: {e}", result_file
    gw = str(gateway or "").strip()
    args = (f'-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "{run_script}" '
            f'-IP "{str(ip).strip()}" -Prefix {int(prefix)} -Gateway "{gw}" -ResultFile "{result_file}"')
    try:
        import ctypes
        ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", "powershell.exe", args, None, 0)
    except Exception as e:  # noqa: BLE001
        return False, f"调用管理员权限失败：{type(e).__name__}: {e}", result_file
    try:
        code = int(ret)
    except Exception:
        code = 0
    if code <= 32:
        hint = "（可能已在 UAC 弹窗点了“否”）" if code == 5 else ""
        return False, f"未能以管理员身份运行（错误码 {code}）{hint}", result_file
    return True, "已请求管理员权限，请在 Windows 弹窗中点“是”…", result_file


TRACES = ["TRA", "TRB", "TRC", "TRD", "TRE", "TRF", "TRG"]
X_UNITS = ["nm", "THz", "cm⁻¹"]
Y_UNITS = ["dBm", "dBm/nm", "W"]
C_NM_PER_S = 299792.458                     # 光速 (nm·THz)
ATTRS = ["WRITE", "FIX", "MAX", "MIN", "RAVG"]          # 轨迹属性（CALC 需另设表达式，界面不开放）
ATTR_MAP = {"0": "WRITE", "1": "FIX", "2": "MAX", "3": "MIN", "4": "RAVG", "5": "CALC"}
SENS_OPTS = ["NORM", "MID", "HIGH1", "HIGH2", "HIGH3", "NAUT", "NHLD"]
RBW_OPTS = ["0.05", "0.1", "0.2", "0.5", "1", "2"]

BATCH_SUMMARY_HEADER = [
    "序号", "标签", "轨迹", "属性",
    "中心设定_nm", "跨度设定_nm", "分辨率设定_nm", "灵敏度设定", "点数设定",
    "实际中心_nm", "实际跨度_nm", "实际分辨率_nm", "实际灵敏度", "实际点数",
    "起始波长_nm", "终止波长_nm", "数据点数",
    "峰值功率_dBm", "峰值波长_nm", "积分总功率_dBm",
    "扫描耗时_s", "完成时间", "CSV文件", "PNG文件", "JSON文件", "备注",
]


def safe_filename(text: str, default: str = "item") -> str:
    """把标签变成安全的文件名片段。"""
    s = re.sub(r'[\\/:*?"<>|\s,，;；]+', "_", str(text or "")).strip("._")
    return s[:40] or default


_FNAME_BAD = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_FNAME_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
                   *(f"LPT{i}" for i in range(1, 10))}


def make_snapshot_stem(pattern: str, trace: str, seq=None, now: float | None = None) -> str:
    """把用户填的“保存文件名”变成快照文件主干（不含扩展名）。

    · 空/全空白：沿用自动命名 aq6375_日期_时间_轨迹；
    · 支持占位符：{time}/{时间}=YYYYMMDD_HHMMSS，{date}/{日期}=YYYYMMDD，{trace}/{轨迹}=轨迹名，{seq}=帧序号；
    · 自动去掉末尾误粘贴的 .csv/.png/.json；Windows 非法字符 <>:"/\\|?* 与控制字符换成 _；
    · 去首尾空白和末尾的点/空格；命中保留设备名（CON、NUL、COM1…）前加 _；过长截到 120 字符；
    · 重名不覆盖由调用方追加 _2/_3…。
    """
    stamp = time.strftime("%Y%m%d_%H%M%S", time.localtime(now))
    date = time.strftime("%Y%m%d", time.localtime(now))
    trace_txt = str(trace or "TRA").strip() or "TRA"
    raw = str(pattern or "").strip()
    if not raw:
        return f"aq6375_{stamp}_{trace_txt}"
    s = raw
    for key, val in (("{time}", stamp), ("{时间}", stamp), ("{date}", date), ("{日期}", date),
                     ("{trace}", trace_txt), ("{轨迹}", trace_txt),
                     ("{seq}", "" if seq is None else str(seq))):
        s = s.replace(key, val)
    low = s.lower()
    for ext in (".csv", ".png", ".json"):
        if low.endswith(ext):
            s = s[:-len(ext)]
            break
    s = _FNAME_BAD.sub("_", s)
    s = s.strip().rstrip(". ")
    if not s:
        return f"aq6375_{stamp}_{trace_txt}"
    if s.upper() in _FNAME_RESERVED or s.split(".")[0].upper() in _FNAME_RESERVED:
        s = "_" + s
    if len(s) > 120:
        s = s[:120].rstrip(". ")
    return s or f"aq6375_{stamp}_{trace_txt}"


def safe_local_filename(name: str, default: str = "unnamed") -> str:
    """把仪器上的文件名变成本地 Windows 可用的文件名（保留扩展名，去掉路径与非法字符）。"""
    base = str(name or "").replace("\\", "/").split("/")[-1].strip()
    base = re.sub(r'[<>:"|?*\x00-\x1f]', "_", base).rstrip(". ")
    return base or default


def parse_batch_text(text: str):
    """解析批量扫描条件列表。

    每行一组：标签, 中心nm, 跨度nm, 分辨率nm, 灵敏度, 点数[, 重复次数]
    · 标签可省略（首字段不是数字时视为标签）；字段可用英文/中文逗号、分号或制表符分隔；
    · 空行、# 或 // 开头的行忽略；
    · 返回 (jobs, errors)：jobs 为已展开重复次数的任务列表，errors 为 [(行号, 说明)]。
    """
    jobs, errors = [], []

    def is_num(s: str) -> bool:
        try:
            float(s)
            return True
        except Exception:
            return False

    for lineno, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s or s.startswith("#") or s.startswith("//"):
            continue
        clean = s.replace("，", ",").replace("；", ",").replace(";", ",")
        if "\t" in raw:
            toks = [t.strip() for t in clean.split("\t")]
        else:
            toks = [t.strip() for t in clean.split(",")]
        toks = [t for t in toks if t != ""]
        if not toks:
            continue
        label = ""
        if not is_num(toks[0]):
            label = toks[0]
            toks = toks[1:]
        if len(toks) not in (5, 6):
            errors.append((lineno, f"需要 5 或 6 个字段（中心, 跨度, 分辨率, 灵敏度, 点数[, 重复次数]），"
                                   f"实际 {len(toks)} 个：{s}"))
            continue
        try:
            center = float(toks[0])
            span = float(toks[1])
            rbw = float(toks[2])
            sens = toks[3].upper()
            points = int(float(toks[4]))
            repeat = int(float(toks[5])) if len(toks) == 6 else 1
        except Exception as e:  # noqa: BLE001
            errors.append((lineno, f"字段解析失败（{e}）：{s}"))
            continue
        bad = []
        if not (1200 <= center <= 2400):
            bad.append("中心需在 1200~2400 nm")
        if not (0 < span <= 1200):
            bad.append("跨度需在 (0, 1200] nm")
        if f"{rbw:g}" not in RBW_OPTS:
            bad.append("分辨率需为 0.05/0.1/0.2/0.5/1/2 nm 之一")
        if sens not in SENS_OPTS:
            bad.append("灵敏度需为 " + "/".join(SENS_OPTS) + " 之一")
        if not (101 <= points <= 50001):
            bad.append("点数需在 101~50001")
        if not (1 <= repeat <= 99):
            bad.append("重复次数需在 1~99")
        if bad:
            errors.append((lineno, "；".join(bad) + f"：{s}"))
            continue
        base = label or f"L{lineno}"
        for r in range(repeat):
            nm = base if repeat == 1 else f"{base}-{r + 1}"
            jobs.append({"label": nm, "center": center, "span": span, "rbw": rbw,
                         "sens": sens, "points": points, "line": lineno})
    if not jobs and not errors:
        errors.append((0, "列表为空：至少填写一行条件（格式：标签, 中心nm, 跨度nm, 分辨率nm, 灵敏度, 点数[, 重复次数]）"))
    return jobs, errors


def fmt_span(seconds: float) -> str:
    """把秒数变成紧凑中文时长文本（用于倒计时/预计等待）。"""
    s = max(0, int(round(float(seconds))))
    if s >= 3600:
        return f"{s // 3600} h {s % 3600 // 60:02d} min"
    if s >= 60:
        return f"{s // 60} min {s % 60:02d} s"
    return f"{s} s"


def parse_furnace_program(text: str):
    """解析马弗炉 CTC 温度程序（说明书表格 SP1/T1/SP2/T2...）。

    推荐写法（只填数字，顺序与说明书“输入数据”列完全一致，固定为 SP1, T1, SP2, T2, ...）：
      每行两个数：折点温度 SP_i、该行的段运行时间 T_i（分钟）：
        0 45.0
        450 20.0
        450 65.0
        ...
        （也可每行一个数、全部空格/逗号分隔或全写一行；数字总数须为偶数。）
    兼容写法（带提示符，顺序任意，可照说明书表格文字抄）：
      SP1=0  T1=45  SP2=450  T2=20 ...
      · 数字后可跟单位/括号注释，如 45.0(45分钟)、450℃；全角符号、等号/冒号/逗号均可；

    程控器语义（合肥微元素类 CTC 程控器说明书）：
      · 第 i 段 = 从 SP_i 按 T_i 分钟运行到 SP_{i+1}（i = 1..N-1）；T_i 单位为分钟；
      · SP_i == SP_{i+1}（相差 < 0.05℃）的段是“保温段”，其余按升/降温；
      · 最后一个 T_N 为负数（如 -121）是“程序运行结束返回第一段并 STOP、自然降温”的结束码，不计时长；
      · 折点温度 SP_{i+1} 既是前一段的目标值，也是后一段的起始值。

    返回 (program, errors)。program 为 None 表示有错误（errors 为中文说明列表）；
    否则 program = {"start_temp", "segments":[{index,start,end,dur,rate,hold,kind,start_min,end_min}],
                    "total_min", "hold_count", "end_code", "n_points": 折点数}.
    """
    raw = str(text or "")
    trans = [("，", ","), ("；", ","), (";", ","), ("：", ":"), ("（", "("), ("）", ")"),
             ("−", "-"), ("–", "-"), ("—", "-"), ("－", "-"), ("＝", "="), ("、", ","),
             ("℃", "C"), ("°C", "C"), ("°c", "C"), ("　", " ")]
    for a, b in trans:
        raw = raw.replace(a, b)
    # 去掉行注释（# 或 // 之后）
    kept = []
    for line in raw.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("//"):
            continue
        for mark in ("#", "//"):
            if mark in s:
                s = s.split(mark, 1)[0]
        kept.append(s)
    body = "\n".join(kept)
    toks = re.sub(r"[\s,;=:()\[\]{}|/]+", " ", body).split()

    errors = []
    sp_vals, t_vals, nums = {}, {}, []
    labeled = False
    i = 0
    while i < len(toks):
        tok = toks[i]
        m = re.fullmatch(r"(SP|T)(\d+)", tok, re.IGNORECASE)
        if m:
            kind = m.group(1).upper()
            idx = int(m.group(2))
            if idx < 1:
                errors.append(f"{kind}{idx} 段号需从 1 开始")
                i += 1
                continue
            if i + 1 >= len(toks):
                errors.append(f"{kind}{idx} 后面缺少数值")
                i += 1
                continue
            nxt = toks[i + 1]
            vm = re.match(r"^[+-]?\d+(?:\.\d+)?", nxt)
            if not vm:
                errors.append(f"{kind}{idx} 后面的“{nxt}”不是数值")
                i += 2
                continue
            val = float(vm.group(0))
            if kind == "SP":
                if idx in sp_vals and abs(sp_vals[idx] - val) > 1e-9:
                    errors.append(f"SP{idx} 重复给出（{sp_vals[idx]:g} 与 {val:g}）")
                sp_vals[idx] = val
            else:
                if idx in t_vals and abs(t_vals[idx] - val) > 1e-9:
                    errors.append(f"T{idx} 重复给出（{t_vals[idx]:g} 与 {val:g}）")
                t_vals[idx] = val
            labeled = True
            i += 2
            continue
        mm = re.fullmatch(r"[+-]?\d+(?:\.\d+)?", tok)
        if mm:
            nums.append(float(tok))
        # 其它文字（表头/说明/单位）忽略
        i += 1

    if not labeled:
        # 只填数字模式：按顺序 SP1, T1, SP2, T2, ...
        if not nums:
            return None, ["没有找到数字：请按说明书顺序只填数字（每行两个：温度 时间），例如：0 45 / 450 20 / ..."]
        if len(nums) % 2 != 0:
            return None, [f"数字个数应为偶数（顺序 SP1, T1, SP2, T2, ...；每行：温度 时间），实际 {len(nums)} 个"]
        sp_vals = {k + 1: nums[2 * k] for k in range(len(nums) // 2)}
        t_vals = {k + 1: nums[2 * k + 1] for k in range(len(nums) // 2)}

    if errors:
        return None, errors
    if not sp_vals:
        return None, ["缺少 SP 温度值（至少要有 SP1 起始温度和 SP2 第一个折点温度）"]
    if not t_vals:
        return None, ["缺少 T 运行时间（T1 为第 1 段运行分钟数）"]

    n_pts = max(sp_vals)
    missing_sp = [k for k in range(1, n_pts + 1) if k not in sp_vals]
    if missing_sp:
        errors.append("缺少温度折点：" + "、".join(f"SP{k}" for k in missing_sp))
    missing_t = [k for k in range(1, n_pts) if k not in t_vals]
    if missing_t:
        errors.append("缺少段运行时间：" + "、".join(f"T{k}" for k in missing_t))
    extra_t = sorted(k for k in t_vals if k > n_pts)
    if extra_t:
        errors.append("时间编号超出折点数（只有 " + "、".join(f"SP{k}" for k in range(1, n_pts + 1)) + "）："
                      + "、".join(f"T{k}" for k in extra_t))
    end_code = None
    if n_pts in t_vals:
        v = t_vals[n_pts]
        if v <= -100:
            end_code = v
        else:
            errors.append(f"T{n_pts}={v:g} 没有对应的 SP{n_pts + 1}（若 T{n_pts} 是结束码请填负数，如 -121）")
    for k in range(1, n_pts):
        if k in t_vals:
            v = t_vals[k]
            if v <= -100:
                errors.append(f"T{k}={v:g} 是结束码，只能放在 T{n_pts}（T{k} 是第 {k} 段的运行时间，需大于 0 分钟）")
            elif v <= 0:
                errors.append(f"T{k}={v:g} 运行时间需大于 0 分钟")

    for k in sorted(sp_vals):
        if not (-100.0 <= sp_vals[k] <= 3000.0):
            errors.append(f"SP{k}={sp_vals[k]:g} 超出合理范围（-100~3000℃）")
    for k in range(1, n_pts):
        if k in t_vals and t_vals[k] > 100000:
            errors.append(f"T{k}={t_vals[k]:g} 运行时间过长（需 ≤ 100000 分钟）")

    if n_pts < 2:
        errors.append("至少需要 SP1（起始温度）、T1（第 1 段分钟数）、SP2（第 1 折点温度）才能组成第 1 段")
    if errors:
        return None, errors

    segments = []
    acc = 0.0
    holds = 0
    for k in range(1, n_pts):
        a, b, d = float(sp_vals[k]), float(sp_vals[k + 1]), float(t_vals[k])
        hold = abs(b - a) < 0.05
        kind = "保温" if hold else ("升温" if b > a else "降温")
        if hold:
            holds += 1
        segments.append({
            "index": k, "start": a, "end": b, "dur": d, "rate": (b - a) / d if d else 0.0,
            "hold": hold, "kind": kind, "start_min": acc, "end_min": acc + d,
        })
        acc += d
    program = {
        "start_temp": float(sp_vals[1]), "segments": segments, "total_min": acc,
        "hold_count": holds, "end_code": end_code, "n_points": n_pts,
    }
    return program, []


def temp_build_plan(program: dict, selected, pct: float, start_epoch):
    """由程序段 + 选中段号 + 取点位置(%) 生成采集计划（按取点时刻升序）。

    每个选中段在其段内 pct% 位置取点（50=中点）；start_epoch 为 None 时 epoch/时刻为 None（仅预览）。
    """
    sel = set(int(v) for v in (selected or []))
    plan = []
    seq = 0
    for seg in program["segments"]:
        if seg["index"] not in sel:
            continue
        seq += 1
        plan_min = seg["start_min"] + seg["dur"] * (float(pct) / 100.0)
        plan.append({
            "seq": seq, "seg_index": seg["index"], "kind": seg["kind"], "hold": seg["hold"],
            "start": seg["start"], "end": seg["end"], "dur": seg["dur"],
            "start_min": seg["start_min"], "end_min": seg["end_min"],
            "pct": float(pct), "plan_min": plan_min,
            "epoch": (float(start_epoch) + plan_min * 60.0) if start_epoch else None,
            "status": "待执行", "note": "", "trigger_epoch": None, "done_epoch": None,
            "delay_s": None, "result": {},
        })
    return plan


TEMP_PROGRAM_EXAMPLE = (
    "0 45.0\n450 20.0\n450 65.0\n1100 30.0\n1100 60.0\n500 -121\n"
)

TEMP_SUMMARY_HEADER = [
    "序号", "段号", "类型", "设定温度_C", "段起始_min", "段结束_min", "取点位置_%", "计划取点_min",
    "计划时刻", "实际触发时刻", "扫描完成时刻", "触发偏差_s", "完成偏差_s", "状态", "轨迹", "属性",
    "实际中心_nm", "实际跨度_nm", "实际分辨率_nm", "实际灵敏度", "实际点数",
    "峰值功率_dBm", "峰值波长_nm", "积分总功率_dBm", "扫描耗时_s", "CSV文件", "PNG文件", "JSON文件", "备注",
]

# matplotlib 中文字体
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ---------- 配色（深色仪器风） ----------
BG = "#0f1720"
FIELD = "#0b131c"
BORDER = "#2a3a4c"
FG = "#e6edf3"
MUTED = "#8fa3b8"
ACCENT = "#2f81f7"
ACCENT_FG = "#07121f"
PLOT_BG = "#0b131c"
GRID = "#1d2a39"
TRACE_YELLOW = "#ffd21f"
SIDEBAR_WIDTH = 610                 # 右侧功能栏宽度（px）：选项卡多但尽量不挤压光谱图
SENS_MAP = {"0": "NHLD", "1": "NAUT", "2": "MID", "3": "HIGH1", "4": "HIGH2", "5": "HIGH3", "6": "NORM"}
OVERLAY_COLORS = {"TRA": "#ff7b72", "TRB": "#58a6ff", "TRC": "#3fb950", "TRD": "#d2a8ff",
                  "TRE": "#f0883e", "TRF": "#79c0ff", "TRG": "#ff9e64"}
MARKER_COLORS = {0: "#58a6ff", 1: "#ffd21f", 2: "#db61a2"}

# ---------- 仪器分析类别（AQ6370C/AQ6375 远程手册 IM AQ6370C-17EN 7.6/7.7） ----------
ANALYSIS_CATS = [
    ("SWTHresh", "谱宽 SWTHresh（阈值法）"),
    ("SWENvelope", "谱宽 SWENvelope（包络法）"),
    ("SWRMs", "谱宽 SWRMs（RMS 法）"),
    ("SWPKrms", "谱宽 SWPKrms（Peak-RMS 法）"),
    ("NOTCh", "陷波宽度 NOTCh"),
    ("DFBLd", "DFB-LD 分析"),
    ("FPLD", "FP-LD 分析"),
    ("LED", "LED 分析"),
    ("SMSR", "SMSR 边模抑制比"),
    ("POWer", "功率 POWer（积分功率）"),
    ("PMD", "PMD 分析"),
    ("WDM", "WDM 分析"),
    ("FILPk", "滤波器峰值 FILPk"),
    ("FILBtm", "滤波器谷值 FILBtm"),
    ("WFPeak", "WDM 滤波器峰值 WFPeak"),
    ("WFBtm", "WDM 滤波器谷值 WFBtm"),
]
CAT_TITLE = dict(ANALYSIS_CATS)
CAT_LABEL_TO_KEY = {label: key for key, label in ANALYSIS_CATS}
CAT_DESC = {
    "SWTHresh": "阈值法谱宽：以最高峰为基准，下降到设定 dB 阈值处两侧交点之间的宽度；多模时取最外侧模式间跨度。",
    "SWENvelope": "包络法谱宽：对谱峰包络在指定电平处求总宽度（适合多峰/噪声谱）。",
    "SWRMs": "RMS 法谱宽：按功率分布的二阶矩（2σ 类）统计整段光谱的均方根宽度。",
    "SWPKrms": "Peak-RMS 法谱宽：结合峰值与 RMS 定义的谱宽。",
    "NOTCh": "陷波宽度：测量带阻/陷波滤波器凹口（最低谷附近）的宽度。",
    "DFBLd": "DFB 激光器分析：谱宽、峰值波长/电平、模式偏移、SMSR（边模抑制比）。",
    "FPLD": "FP 激光器分析：谱宽、峰值波长/电平、中心波长、总功率、模式数。",
    "LED": "LED 分析：谱宽、峰值波长/电平、中心波长、总功率。",
    "SMSR": "SMSR 边模抑制比：主峰与次高峰的波长/电平，Δ波长、Δ电平（主/次峰差）。",
    "POWer": "功率分析：按设定分辨率带宽对当前轨迹积分得到总功率（dBm）。",
    "PMD": "偏振模色散：由左右两个模式峰的频率差计算 PMD（ps）。",
    "WDM": "WDM 分析：识别多路信道峰并给出各信道参数（需先在仪器上设置 WDM 分析参数）。",
    "FILPk": "滤波器峰值分析：峰值波长/电平、中心波长、谱宽、左右串扰、纹波。",
    "FILBtm": "滤波器谷值分析：谷值波长/电平、中心、陷波宽度、左右串扰。",
    "WFPeak": "WDM 滤波器峰值：多通道滤波器各峰参数（原始结果按通道展开）。",
    "WFBtm": "WDM 滤波器谷值：多通道滤波器各谷参数（原始结果按通道展开）。",
}

_ANALYSIS_FIELDS = {
    "SWTHresh": [("中心波长", "nm"), ("谱宽(阈值法)", "nm"), ("模式数", "int")],
    "SWENvelope": [("中心波长", "nm"), ("谱宽(包络法)", "nm"), ("模式数", "int")],
    "SWRMs": [("中心波长", "nm"), ("谱宽(RMS)", "nm")],
    "SWPKrms": [("中心波长", "nm"), ("谱宽(Peak-RMS)", "nm"), ("模式数", "int")],
    "NOTCh": [("中心波长", "nm"), ("陷波宽度", "nm")],
    "DFBLd": [("谱宽", "nm"), ("峰值波长", "nm"), ("峰值电平", "dbm"), ("模式偏移", "nm"), ("SMSR", "db")],
    "FPLD": [("谱宽", "nm"), ("峰值波长", "nm"), ("峰值电平", "dbm"), ("中心波长", "nm"),
             ("总功率", "dbm"), ("模式数", "int")],
    "LED": [("谱宽", "nm"), ("峰值波长", "nm"), ("峰值电平", "dbm"), ("中心波长", "nm"), ("总功率", "dbm")],
    "SMSR": [("峰值波长", "nm"), ("峰值电平", "dbm"), ("2次峰波长", "nm"), ("2次峰电平", "dbm"),
             ("Δ波长", "nm"), ("Δ电平", "db")],
    "POWer": [("总功率", "dbm")],
    "PMD": [("左模式峰", "freq"), ("右模式峰", "freq"), ("PMD", "ps")],
    "FILPk": [("峰值波长", "nm"), ("峰值电平", "dbm"), ("中心波长", "nm"), ("谱宽", "nm"),
              ("左串扰", "db"), ("右串扰", "db"), ("纹波", "plain")],
    "FILBtm": [("谷值波长", "nm"), ("谷值电平", "dbm"), ("中心波长", "nm"), ("陷波宽度", "nm"),
               ("左串扰", "db"), ("右串扰", "db")],
}


def _fmt_val(kind: str, v: float) -> str:
    if kind == "nm":
        return f"{v * 1e9:.3f} nm" if abs(v) < 1e-2 else f"{v:.3f} nm"
    if kind == "dbm":
        return f"{v:.2f} dBm"
    if kind == "db":
        return f"{v:.2f} dB"
    if kind == "int":
        return f"{int(round(v))}"
    if kind == "freq":
        return f"{v / 1e12:.4f} THz" if abs(v) > 1e9 else f"{v:.4g} Hz"
    if kind == "ps":
        return f"{v:.4g} ps"
    return f"{v:.4g}"


def format_analysis(cat: str, vals) -> list:
    """按 AQ6370C/AQ6375 远程手册 7.7 的输出格式，把 :CALCulate:DATA? 的数值转成 [(名称, 文本)]。"""
    fields = _ANALYSIS_FIELDS.get(cat)
    if fields:
        lines = []
        for i, (lbl, kind) in enumerate(fields):
            if i >= len(vals):
                break
            lines.append((lbl, _fmt_val(kind, vals[i])))
        if len(vals) > len(fields):
            rest = ", ".join(f"{v:.4g}" for v in vals[len(fields):len(fields) + 8])
            lines.append(("附加数据", rest + (" …" if len(vals) > len(fields) + 8 else "")))
        return lines
    if cat in ("WDM", "WFPeak", "WFBtm") and vals:
        lines = [("通道数", f"{int(round(vals[0]))}")]
        if len(vals) > 1:
            preview = ", ".join(f"{v:.4g}" for v in vals[1:17])
            lines.append(("原始结果", preview + (" …" if len(vals) > 17 else "")))
        return lines
    return [("原始结果", ", ".join(f"{v:.4g}" for v in vals))]


def total_power_dbm(y) -> float:
    """软件积分总功率（dBm）：10*log10(Σ 10^(Pi/10))，忽略 -210 dBm 无效标记点。"""
    vals = [v for v in y if v > -200.0]
    if not vals:
        return float("nan")
    m = max(vals)
    return m + 10.0 * math.log10(sum(10.0 ** ((v - m) / 10.0) for v in vals))


# ---------- 显示单位换算（软件端，不改仪器状态；内部数据始终 nm / dBm） ----------
def x_to_display(x_nm, unit):
    """nm -> 显示横轴：nm / THz (f=c/λ) / cm⁻¹ (10000000/λ_nm)。"""
    arr = np.asarray(x_nm, dtype=float)
    if unit == "THz":
        with np.errstate(divide="ignore", invalid="ignore"):
            return C_NM_PER_S / arr
    if unit == "cm⁻¹":
        with np.errstate(divide="ignore", invalid="ignore"):
            return 1.0e7 / arr
    return arr


def x_from_display(val, unit):
    """显示横轴 -> nm（供点击放标记/线标记用）。"""
    if unit == "THz":
        return C_NM_PER_S / float(val) if val else float("nan")
    if unit == "cm⁻¹":
        return 1.0e7 / float(val) if val else float("nan")
    return float(val)


def fmt_x(nm, unit):
    if unit == "THz":
        return f"{x_to_display([nm], unit)[0]:.4f} THz"
    if unit == "cm⁻¹":
        return f"{x_to_display([nm], unit)[0]:.2f} cm^-1"   # matplotlib 字体无上标 ⁻¹，用 ASCII 记法
    return f"{nm:.2f} nm"


def y_to_display(y_dbm, unit, rbw_nm=0.05):
    """dBm -> 显示纵轴：dBm / dBm/nm (P-10log10(RBW)) / W (10^((P-30)/10))。"""
    arr = np.asarray(y_dbm, dtype=float)
    if unit == "dBm/nm":
        off = 10.0 * math.log10(max(float(rbw_nm), 1e-9))
        return arr - off
    if unit == "W":
        return 1.0e-3 * np.power(10.0, arr / 10.0)
    return arr


def fmt_y(y_dbm, unit, rbw_nm=0.05):
    if unit == "dBm/nm":
        off = 10.0 * math.log10(max(float(rbw_nm), 1e-9))
        return f"{y_dbm - off:.2f} dBm/nm"
    if unit == "W":
        return f"{1.0e-3 * 10.0 ** (y_dbm / 10.0):.3e} W"
    return f"{y_dbm:.2f} dBm"


def smooth_moving_average(y, win):
    """软件移动平均（仅显示用）：-210 无效点先按有效点线性插值补齐，再做居中滑动平均。"""
    n = len(y)
    win = max(1, int(win))
    if n == 0:
        return []
    arr = np.asarray(y, dtype=float).copy()
    bad = arr <= -200.0
    if bad.any():
        idx = np.arange(n)
        good = ~bad
        if good.any():
            arr[bad] = np.interp(idx[bad], idx[good], arr[good])
    if win <= 1 or n < 2:
        return arr.tolist()
    k = min(win, n)
    kernel = np.ones(k, dtype=float) / k
    left = k // 2
    right = k - 1 - left
    padded = np.pad(arr, (left, right), mode="edge")
    return np.convolve(padded, kernel, mode="valid").tolist()


def compute_interval_stats(x, y, l1, l2, threshold_db=3.0):
    """线标记 L1~L2 区间统计（nm / dBm）：峰值、最小、均值、积分功率、可调阈值宽度、RMS(2σ) 宽度、纹波。"""
    lo, hi = sorted((float(l1), float(l2)))
    xa = np.asarray(x, dtype=float)
    ya = np.asarray(y, dtype=float)
    m = (xa >= lo) & (xa <= hi) & (ya > -200.0)
    out = {"lo": lo, "hi": hi, "n": int(m.sum()), "threshold_db": float(threshold_db)}
    if out["n"] == 0:
        return out
    xv, yv = xa[m], ya[m]
    pk = int(np.argmax(yv))
    mn = int(np.argmin(yv))
    p_mw = np.power(10.0, yv / 10.0)
    psum = float(p_mw.sum())
    wl_mean = float((xv * p_mw).sum() / psum)
    sigma = math.sqrt(float(((xv - wl_mean) ** 2 * p_mw).sum() / psum))
    valid = np.ones(xv.size, dtype=bool)
    _l3, _r3, w3 = _soft_width_at_db(xv, yv, valid, pk, 3.0)
    thr_l, thr_r, thr_w = _soft_width_at_db(xv, yv, valid, pk, float(threshold_db))
    out.update({
        "start": float(xv[0]), "stop": float(xv[-1]),
        "peak_wl": float(xv[pk]), "peak_p": float(yv[pk]),
        "min_wl": float(xv[mn]), "min_p": float(yv[mn]),
        "avg_p": 10.0 * math.log10(float(p_mw.mean())),
        "total_p": 10.0 * math.log10(psum),
        "mean_wl": wl_mean, "sigma": sigma, "rms2": 2.0 * sigma,
        "ripple_db": float(yv[pk] - yv[mn]),
        "fwhm3": w3,
        "thr_width": thr_w, "thr_left": thr_l, "thr_right": thr_r,
    })
    return out


# =====================================
# 软件端谱分析（纯电脑计算；参数可自定义）
#   · 谱宽 / 总览：峰值、自定义阈值宽度、功率重心、RMS(2σ) 宽度、积分/平均功率、底噪估计；
#   · 峰分析：局部极大 + 突出度 / 最小峰高 / 最小峰间距筛选，逐个给出波长/功率/相对主峰/宽度；
#   · SMSR：主模与主模 ±间隔 之外最高边模的波长差与电平差；
#   · 可选预处理：平滑窗口（移动平均降噪）、分析范围（全谱 或 L1–L2 区间）。
#   不改变仪器状态；FIX 冻结轨迹同样可用。
# =====================================
SOFT_MODES = [("overview", "谱宽 / 总览"), ("peaks", "峰分析"), ("smsr", "SMSR 边模抑制比")]
SOFT_MODE_LABEL = {code: label for code, label in SOFT_MODES}
SOFT_MODE_BY_LABEL = {label: code for code, label in SOFT_MODES}
SOFT_RANGES = ["全谱", "L1–L2 区间"]
SOFT_PEAK_ANNOT_MAX = 12            # 图上最多标注的软件峰数（与“最多峰数”取较小值）


def _soft_smooth_win(v) -> int:
    try:
        w = int(round(float(v)))
    except Exception:
        return 0
    return max(0, min(501, w))


def _prep_soft_series(x, y, smooth_win=0, range_lo=None, range_hi=None):
    """软件分析预处理：截取 [lo, hi] 范围、可选移动平均平滑；-210/-200 以下无效点保持为 NaN。

    返回 (x_nm ndarray, y ndarray(无效=NaN), valid bool ndarray)；数据不足或范围内无点时返回空数组。
    """
    try:
        xa = np.asarray(x, dtype=float)
        ya = np.asarray(y, dtype=float)
    except Exception:
        empty = np.array([])
        return empty, empty, np.array([], dtype=bool)
    if xa.size != ya.size or xa.size < 2:
        empty = np.array([])
        return empty, empty, np.array([], dtype=bool)
    if range_lo is not None and range_hi is not None:
        lo, hi = sorted((float(range_lo), float(range_hi)))
        sel = (xa >= lo) & (xa <= hi)
        xa, ya = xa[sel], ya[sel]
    if xa.size < 2:
        empty = np.array([])
        return empty, empty, np.array([], dtype=bool)
    if xa[0] > xa[-1]:                      # 保证波长升序
        xa, ya = xa[::-1], ya[::-1]
    valid = np.isfinite(ya) & (ya > -200.0)
    arr = np.array(ya, dtype=float)
    win = _soft_smooth_win(smooth_win)
    if win >= 2 and int(valid.sum()) >= 2:
        bad = ~valid
        if bad.any():
            idx = np.arange(arr.size)
            arr[bad] = np.interp(idx[bad], idx[valid], arr[valid])
        arr = np.asarray(smooth_moving_average(arr, win), dtype=float)
    arr[~valid] = np.nan
    return xa, arr, valid


def _soft_width_at_db(xv, yv, valid, pk, thr_db):
    """峰值 pk 向下 thr_db 与左右谱线的线性插值交点；返回 (left, right, width)，任一侧无交点为 None。"""
    half = float(yv[pk]) - float(thr_db)
    left = None
    i = int(pk)
    while i > 0:
        if not valid[i - 1]:
            break
        if yv[i - 1] < half:
            den = float(yv[i]) - float(yv[i - 1])
            if den != 0.0:
                left = float(xv[i - 1] + (half - yv[i - 1]) * (xv[i] - xv[i - 1]) / den)
            break
        i -= 1
    right = None
    j = int(pk)
    n = int(xv.size)
    while j < n - 1:
        if not valid[j + 1]:
            break
        if yv[j + 1] < half:
            den = float(yv[j + 1]) - float(yv[j])
            if den != 0.0:
                right = float(xv[j] + (half - yv[j]) * (xv[j + 1] - xv[j]) / den)
            break
        j += 1
    width = (right - left) if (left is not None and right is not None) else None
    return left, right, width


def _soft_local_max(yv, valid) -> np.ndarray:
    """局部极大值索引（忽略 NaN/无效点；平台取最右点；端点不算峰）。"""
    n = int(yv.size)
    if n < 3:
        return np.array([], dtype=int)
    yc = np.where(valid, yv, -np.inf)
    left = np.zeros(n, dtype=bool)
    left[1:] = yc[1:] >= yc[:-1]
    right = np.zeros(n, dtype=bool)
    right[:-1] = yc[:-1] > yc[1:]
    return np.nonzero(valid & left & right)[0]


def _soft_prominence(yv, valid, i) -> float:
    """地形突出度：峰顶到两侧“更高点/边界/无效点”之间鞍部较低者的高度差。"""
    peak = float(yv[i])
    col_l = peak
    j = i - 1
    while j >= 0:
        if not valid[j]:
            col_l = -200.0
            break
        v = float(yv[j])
        if v > peak:
            break
        if v < col_l:
            col_l = v
        j -= 1
    col_r = peak
    j = i + 1
    n = int(yv.size)
    while j < n:
        if not valid[j]:
            col_r = -200.0
            break
        v = float(yv[j])
        if v > peak:
            break
        if v < col_r:
            col_r = v
        j += 1
    return float(peak - max(col_l, col_r))


def analyze_spectrum_soft(x, y, threshold_db=3.0, smooth_win=0, range_lo=None, range_hi=None) -> dict:
    """软件谱宽 / 总览：峰值、自定义阈值宽度、功率重心、RMS(2σ) 宽度、积分/平均功率、底噪估计。"""
    out = {"ok": False, "error": "", "threshold_db": float(threshold_db),
           "smooth_win": _soft_smooth_win(smooth_win)}
    try:
        thr = min(max(float(threshold_db), 0.05), 120.0)
    except Exception:
        thr = 3.0
    out["threshold_db"] = thr
    xv, yv, valid = _prep_soft_series(x, y, smooth_win, range_lo, range_hi)
    if xv.size < 3 or int(valid.sum()) < 3:
        out["error"] = "有效数据点不足（范围内需要 ≥3 个有效点，-210 dBm 无效点不计）"
        return out
    idxs = np.nonzero(valid)[0]
    xvv, yvv = xv[idxs], yv[idxs]
    pk_pos = int(np.argmax(yvv))
    pk = int(idxs[pk_pos])
    pk_wl, pk_p = float(xvv[pk_pos]), float(yvv[pk_pos])
    p_mw = np.power(10.0, yvv / 10.0)
    psum = float(p_mw.sum())
    mean_wl = float((xvv * p_mw).sum() / psum)
    sigma = math.sqrt(max(0.0, float(((xvv - mean_wl) ** 2 * p_mw).sum() / psum)))
    mn_pos = int(np.argmin(yvv))
    # 底噪估计：最低 10% 有效点的线性功率平均（至少 3 点）
    k_noise = max(3, int(round(0.10 * yvv.size)))
    k_noise = min(k_noise, yvv.size)
    low = np.sort(yvv)[:k_noise]
    noise_p = 10.0 * math.log10(float(np.power(10.0, low / 10.0).mean()))
    left, right, width = _soft_width_at_db(xv, yv, valid, pk, thr)
    _l3, _r3, width3 = _soft_width_at_db(xv, yv, valid, pk, 3.0)
    out.update({
        "x_start": float(xv[0]), "x_stop": float(xv[-1]),
        "n_valid": int(valid.sum()), "n_total": int(xv.size), "n_invalid": int(xv.size - int(valid.sum())),
        "peak_wl": pk_wl, "peak_p": pk_p,
        "thr_left": left, "thr_right": right, "width_nm": width,
        "width3_nm": width3,
        "center_wl": mean_wl, "rms2": 2.0 * sigma,
        "total_p": 10.0 * math.log10(psum),
        "avg_p": 10.0 * math.log10(psum / float(yvv.size)),
        "min_wl": float(xvv[mn_pos]), "min_p": float(yvv[mn_pos]),
        "noise_p": float(noise_p), "noise_n": int(k_noise),
    })
    out["ok"] = True
    return out


def find_soft_peaks(x, y, threshold_db=3.0, min_distance_nm=0.0, min_prominence_db=0.0,
                    min_peak_height_db=0.0, top_n=8, smooth_win=0,
                    range_lo=None, range_hi=None, max_candidates=600) -> dict:
    """软件峰分析：局部极大 + 突出度/最小峰高/最小峰间距筛选，按峰值降序输出前 top_n 个峰。

    每个峰：wl_nm / power_dbm / rel_db（相对最高峰）/ prominence_db / width_nm（@threshold_db）/
    thr_left / thr_right。
    """
    try:
        thr = min(max(float(threshold_db), 0.05), 120.0)
    except Exception:
        thr = 3.0
    try:
        min_dist = max(0.0, float(min_distance_nm))
    except Exception:
        min_dist = 0.0
    try:
        min_prom = max(0.0, float(min_prominence_db))
    except Exception:
        min_prom = 0.0
    try:
        min_h = max(0.0, float(min_peak_height_db))
    except Exception:
        min_h = 0.0
    try:
        top = min(max(int(round(float(top_n))), 1), 50)
    except Exception:
        top = 8
    out = {"ok": False, "error": "", "peaks": [], "n_found": 0, "n_pass": 0, "n_local": 0, "n_valid": 0,
           "threshold_db": thr, "min_distance_nm": min_dist, "min_prominence_db": min_prom,
           "min_peak_height_db": min_h, "top_n": top, "smooth_win": _soft_smooth_win(smooth_win),
           "range": [None, None]}
    xv, yv, valid = _prep_soft_series(x, y, smooth_win, range_lo, range_hi)
    if xv.size < 3 or int(valid.sum()) < 3:
        out["error"] = "有效数据点不足（范围内需要 ≥3 个有效点，-210 dBm 无效点不计）"
        return out
    out["range"] = [float(xv[0]), float(xv[-1])]
    out["n_valid"] = int(valid.sum())
    loc = _soft_local_max(yv, valid)
    out["n_local"] = int(loc.size)
    if loc.size == 0:
        out["ok"] = True
        return out
    global_max = float(np.max(yv[valid]))
    # 1) 最小峰高（相对最高峰 dB；0=不限）过滤，按峰值从高到低排序
    if min_h > 0:
        keep = [int(i) for i in loc if float(yv[i]) >= global_max - min_h]
    else:
        keep = [int(i) for i in loc]
    keep.sort(key=lambda i: -float(yv[i]))
    # 2) 突出度过滤（限制候选数量，避免噪声谱上耗时过长）
    passed = []
    for i in keep[:max(1, int(max_candidates))]:
        prom = _soft_prominence(yv, valid, i)
        if prom + 1e-12 >= min_prom:
            passed.append((i, prom))
    out["n_pass"] = len(passed)
    # 3) 最小峰间距（按峰高降序贪心接受），取前 top_n
    accepted = []
    for i, prom in passed:
        if min_dist > 0 and any(abs(float(xv[i]) - float(xv[j])) < min_dist for j, _p in accepted):
            continue
        accepted.append((i, prom))
        if len(accepted) >= top:
            break
    peaks = []
    for i, prom in accepted:
        left, right, width = _soft_width_at_db(xv, yv, valid, i, thr)
        peaks.append({
            "wl_nm": float(xv[i]), "power_dbm": float(yv[i]),
            "rel_db": float(yv[i] - global_max), "prominence_db": float(prom),
            "width_nm": width, "thr_left": left, "thr_right": right,
        })
    out.update({"ok": True, "peaks": peaks, "n_found": len(peaks), "global_max_dbm": global_max})
    return out


def analyze_smsr_soft(x, y, gap_nm=0.3, smooth_win=0, range_lo=None, range_hi=None) -> dict:
    """软件 SMSR 边模抑制比：主模（最高峰）与主模 ±gap_nm 之外最高边模（局部峰）的 Δλ 与 ΔP。"""
    try:
        gap = max(0.0, float(gap_nm))
    except Exception:
        gap = 0.3
    out = {"ok": False, "error": "", "gap_nm": gap, "smooth_win": _soft_smooth_win(smooth_win),
           "range": [None, None], "main_wl": None, "main_p": None,
           "side_wl": None, "side_p": None, "delta_nm": None, "smsr_db": None, "n_local": 0}
    xv, yv, valid = _prep_soft_series(x, y, smooth_win, range_lo, range_hi)
    if xv.size < 3 or int(valid.sum()) < 3:
        out["error"] = "有效数据点不足（范围内需要 ≥3 个有效点，-210 dBm 无效点不计）"
        return out
    out["range"] = [float(xv[0]), float(xv[-1])]
    idxs = np.nonzero(valid)[0]
    main_i = int(idxs[int(np.argmax(yv[idxs]))])
    out["main_wl"] = float(xv[main_i])
    out["main_p"] = float(yv[main_i])
    loc = _soft_local_max(yv, valid)
    out["n_local"] = int(loc.size)
    cand = [int(i) for i in loc if i != main_i and abs(float(xv[i]) - float(xv[main_i])) >= gap]
    if not cand:
        # 没有局部峰时退而求其次：取间隔外最高有效点
        mask = valid & (np.abs(xv - float(xv[main_i])) >= gap)
        if not mask.any():
            out["error"] = f"主模 ±{gap:g} nm 之外没有数据点（边模最小间隔过大或跨度太小）"
            return out
        sub = np.nonzero(mask)[0]
        side_i = int(sub[int(np.argmax(yv[sub]))])
    else:
        side_i = max(cand, key=lambda i: float(yv[i]))
    out.update({
        "side_wl": float(xv[side_i]), "side_p": float(yv[side_i]),
        "delta_nm": float(xv[side_i] - xv[main_i]),
        "smsr_db": float(yv[main_i] - yv[side_i]),
        "ok": True,
    })
    return out


def format_soft_report(mode: str, res: dict, trace: str = "", attr: str = "", tstr: str = "") -> list:
    """把软件端分析结果格式化为多行文本（读数框显示用）。"""
    head = f"[软件端] {SOFT_MODE_LABEL.get(mode, mode)}"
    if trace:
        head += f"    轨迹 {trace} [{attr or '?'}]"
    if tstr:
        head += f"    {tstr}"
    lines = [head]
    if not res or not res.get("ok"):
        lines.append("错误: " + str((res or {}).get("error", "未知错误")))
        return lines
    rng = res.get("range") or [res.get("x_start"), res.get("x_stop")]
    rl = res.get("range_label") or (f"{rng[0]:.3f}–{rng[1]:.3f} nm" if rng and rng[0] is not None else "—")
    win = res.get("smooth_win", 0)
    win_txt = f"平滑 {win} 点" if win >= 2 else "平滑 无"
    if mode == "overview":
        thr = float(res.get("threshold_db", 3.0))
        lines.append(f"范围 {rl}    有效点 {res['n_valid']}/{res['n_total']}    {win_txt}    阈值 {thr:g} dB")
        lines.append(f"峰值        {res['peak_p']:.2f} dBm @ {res['peak_wl']:.4f} nm")
        if res.get("width_nm") is not None:
            lines.append(f"阈值宽度    {res['width_nm']:.5f} nm @ {thr:g} dB"
                         f"（左 {res['thr_left']:.4f} / 右 {res['thr_right']:.4f} nm）")
        else:
            lines.append(f"阈值宽度    — @ {thr:g} dB（交点未完整形成：阈值过低、遇无效点或谱线中途抬升）")
        if abs(thr - 3.0) > 1e-9:
            w3 = res.get("width3_nm")
            lines.append("3 dB 宽度   " + (f"{w3:.5f} nm" if w3 is not None else "—"))
        lines.append(f"功率重心    {res['center_wl']:.4f} nm")
        lines.append(f"RMS 宽度(2σ) {res['rms2']:.5f} nm")
        lines.append(f"积分总功率  {res['total_p']:.2f} dBm    平均功率 {res['avg_p']:.2f} dBm")
        lines.append(f"最小功率    {res['min_p']:.2f} dBm @ {res['min_wl']:.4f} nm")
        lines.append(f"底噪估计    {res['noise_p']:.2f} dBm（最低 {res['noise_n']} 个有效点功率均值）")
    elif mode == "peaks":
        thr = float(res.get("threshold_db", 3.0))
        dist = float(res.get("min_distance_nm", 0.0))
        lines.append(f"条件：范围 {rl}    阈值 {thr:g} dB    最小峰间距 {dist:g} nm{'（不限）' if dist <= 0 else ''}"
                     f"    最小突出度 {res.get('min_prominence_db', 0):g} dB    最小峰高 {res.get('min_peak_height_db', 0):g} dB"
                     f"    最多 {res.get('top_n', 8)} 峰    {win_txt}")
        n_local = int(res.get("n_local", 0))
        if not res.get("peaks"):
            lines.append(f"未找到满足条件的峰（局部极大 {n_local} 个，有效点 {res.get('n_valid', 0)}）。")
            lines.append("可减小“最小突出度 / 最小峰高 / 最小峰间距”，或增大“平滑窗口”降噪后重试。")
        else:
            lines.append(f"满足条件 {res.get('n_pass', 0)} 个峰，按峰值从高到低显示前 {len(res['peaks'])} 个"
                         f"（局部极大 {n_local} 个，有效点 {res.get('n_valid', 0)}）：")
            for k, p in enumerate(res["peaks"], 1):
                wtxt = f"{p['width_nm']:.5f} nm" if p.get("width_nm") is not None else "—"
                lines.append(f" #{k}  {p['wl_nm']:.4f} nm  {p['power_dbm']:.2f} dBm  "
                             f"相对主峰 {p['rel_db']:+.2f} dB  突出度 {p['prominence_db']:.2f} dB  "
                             f"宽@{thr:g}dB {wtxt}")
    elif mode == "smsr":
        gap = float(res.get("gap_nm", 0.3))
        lines.append(f"范围 {rl}    {win_txt}    边模最小间隔 {gap:g} nm")
        lines.append(f"主模    {res['main_wl']:.4f} nm    {res['main_p']:.2f} dBm")
        if res.get("side_wl") is not None:
            lines.append(f"边模    {res['side_wl']:.4f} nm    {res['side_p']:.2f} dBm")
            lines.append(f"Δ波长   {res['delta_nm']:+.4f} nm      SMSR  {res['smsr_db']:.2f} dB")
        else:
            lines.append("边模    —（主模 ±间隔 之外没有其它峰；可减小“边模最小间隔”或扩大范围后重试）")
    else:
        for k, v in res.items():
            lines.append(f"{k}: {v}")
    return lines


def soft_result_rows(res: dict) -> list:
    """导出 CSV 用的 (项目, 数值) 行列表。"""
    mode = res.get("mode", "")
    params = res.get("params") or {}
    rows = [
        ["项目", "数值"],
        ["模式", str(SOFT_MODE_LABEL.get(mode, mode))],
        ["时间", str(res.get("time", ""))],
        ["轨迹", f"{res.get('trace', '')} [{res.get('attr', '')}]"],
        ["帧号", str(res.get("seq", ""))],
        ["范围", str(res.get("range_label", ""))],
        ["平滑窗口_点", str(res.get("smooth_win", params.get("smooth_win", 0)))],
    ]
    if not res.get("ok"):
        rows.append(["错误", str(res.get("error", ""))])
        return rows
    if mode == "overview":
        thr = res.get("threshold_db", 3.0)
        rows += [
            ["阈值_dB", f"{float(thr):g}"],
            ["峰值波长_nm", f"{res['peak_wl']:.4f}"],
            ["峰值功率_dBm", f"{res['peak_p']:.3f}"],
            ["阈值宽度_nm", "" if res.get("width_nm") is None else f"{res['width_nm']:.6f}"],
            ["阈值左交点_nm", "" if res.get("thr_left") is None else f"{res['thr_left']:.5f}"],
            ["阈值右交点_nm", "" if res.get("thr_right") is None else f"{res['thr_right']:.5f}"],
            ["3dB宽度_nm", "" if res.get("width3_nm") is None else f"{res['width3_nm']:.6f}"],
            ["功率重心波长_nm", f"{res['center_wl']:.5f}"],
            ["RMS宽度2sigma_nm", f"{res['rms2']:.6f}"],
            ["积分总功率_dBm", f"{res['total_p']:.3f}"],
            ["平均功率_dBm", f"{res['avg_p']:.3f}"],
            ["最小功率_dBm", f"{res['min_p']:.3f}"],
            ["最小功率波长_nm", f"{res['min_wl']:.4f}"],
            ["底噪估计_dBm", f"{res['noise_p']:.3f}"],
            ["底噪估计点数", str(res.get("noise_n", ""))],
            ["有效点数", str(res.get("n_valid", ""))],
            ["总点数", str(res.get("n_total", ""))],
            ["起点_nm", f"{res.get('x_start', float('nan')):.4f}"],
            ["终点_nm", f"{res.get('x_stop', float('nan')):.4f}"],
        ]
    elif mode == "peaks":
        rows += [
            ["阈值_dB", f"{float(res.get('threshold_db', 3.0)):g}"],
            ["最小峰间距_nm", f"{float(res.get('min_distance_nm', 0.0)):g}"],
            ["最小突出度_dB", f"{float(res.get('min_prominence_db', 0.0)):g}"],
            ["最小峰高_dB", f"{float(res.get('min_peak_height_db', 0.0)):g}"],
            ["最多峰数", str(res.get("top_n", ""))],
            ["局部极大数", str(res.get("n_local", ""))],
            ["满足条件峰数", str(res.get("n_pass", 0))],
            ["返回峰数", str(res.get("n_found", 0))],
            [],
            ["序号", "波长_nm", "峰值_dBm", "相对主峰_dB", "突出度_dB", "阈值宽度_nm", "阈值_dB",
             "左交点_nm", "右交点_nm"],
        ]
        for k, p in enumerate(res.get("peaks") or [], 1):
            rows.append([k, f"{p['wl_nm']:.4f}", f"{p['power_dbm']:.3f}", f"{p['rel_db']:.2f}",
                         f"{p['prominence_db']:.2f}",
                         "" if p.get("width_nm") is None else f"{p['width_nm']:.6f}",
                         f"{float(res.get('threshold_db', 3.0)):g}",
                         "" if p.get("thr_left") is None else f"{p['thr_left']:.5f}",
                         "" if p.get("thr_right") is None else f"{p['thr_right']:.5f}"])
    elif mode == "smsr":
        rows += [
            ["边模最小间隔_nm", f"{float(res.get('gap_nm', 0.3)):g}"],
            ["主模波长_nm", f"{res['main_wl']:.4f}"],
            ["主模功率_dBm", f"{res['main_p']:.3f}"],
            ["边模波长_nm", "" if res.get("side_wl") is None else f"{res['side_wl']:.4f}"],
            ["边模功率_dBm", "" if res.get("side_p") is None else f"{res['side_p']:.3f}"],
            ["Δ波长_nm", "" if res.get("delta_nm") is None else f"{res['delta_nm']:+.4f}"],
            ["SMSR_dB", "" if res.get("smsr_db") is None else f"{res['smsr_db']:.2f}"],
            ["局部极大数", str(res.get("n_local", ""))],
        ]
    else:
        for k, v in res.items():
            rows.append([str(k), str(v)])
    return rows


# =====================================
# 光谱 FFT 实时分析（单边幅度谱）
# =====================================
FFT_WINDOW_OPTS = [("汉宁 Hann", "hann"), ("汉明 Hamming", "hamming"),
                   ("布莱克曼 Blackman", "blackman"), ("矩形（不加窗）", "rect")]
FFT_DETREND_OPTS = [("去均值（去直流）", "mean"), ("线性去趋势", "linear"), ("不去除", "none")]
FFT_X_OPTS = [("空间频率 f (1/nm)", "freq"), ("等效光程差 OPD (µm)", "opd"),
              ("周期 Δλ (nm，对数轴)", "period")]
FFT_Y_OPTS = [("相对峰值 (dB)", "rel_db"), ("幅度 (dBm)", "dbm"), ("线性幅度 (mW)", "mw")]
FFT_TOP_N = 5


def _opt_label(opts, code) -> str:
    for label, val in opts:
        if val == code:
            return label
    return str(code)


def _fft_window_array(kind: str, n: int) -> np.ndarray:
    if kind == "hann":
        return np.hanning(n)
    if kind == "hamming":
        return np.hamming(n)
    if kind == "blackman":
        return np.blackman(n)
    return np.ones(n, dtype=float)


def _fft_peak_interp(amp: np.ndarray, i: int):
    """对局部峰做对数幅度抛物线插值，返回 (bin 偏移, 插值后幅度)。"""
    a0 = float(amp[i])
    if i <= 0 or i >= amp.size - 1:
        return 0.0, a0
    eps = 1e-300
    la = math.log(max(float(amp[i - 1]), eps))
    lb = math.log(max(a0, eps))
    lc = math.log(max(float(amp[i + 1]), eps))
    b = la - 2.0 * lb + lc
    if abs(b) < 1e-18:
        return 0.0, a0
    delta = 0.5 * (la - lc) / b
    if not math.isfinite(delta) or abs(delta) > 0.5:
        return 0.0, a0
    log_peak = lb - (lc - la) ** 2 / (8.0 * b)
    if not math.isfinite(log_peak):
        return 0.0, a0
    return float(delta), float(math.exp(min(log_peak, 700.0)))


def compute_spectrum_fft(x_nm, y_dbm, window: str = "hann", detrend: str = "mean",
                         top_n: int = FFT_TOP_N) -> dict:
    """对光谱做单边幅度谱 FFT（波长轴均匀采样）。

    * y_dbm 先换线性功率 mW：P = 10^(dBm/10)，<= -200 dBm 的 -210 无效点按 0 处理；
    * 去趋势（去均值 / 线性去趋势 / 不去除）后乘窗，rFFT 取单边幅度 A(f)=2|X(f)|/Σw；
    * 横轴等价表示：空间频率 f (1/nm)、周期 Δλ=1/f (nm)、等效光程差 OPD=λ0²·f (µm)；
    * peaks：按幅度从大到小的前 top_n 个局部峰（对数幅度抛物线插值后的频率与幅度）。
    """
    x = np.asarray(x_nm, dtype=float)
    y = np.asarray(y_dbm, dtype=float)
    n = int(x.size)
    base = {"ok": False, "n": n, "error": "", "warnings": [], "window": window, "detrend": detrend,
            "window_label": _opt_label(FFT_WINDOW_OPTS, window),
            "detrend_label": _opt_label(FFT_DETREND_OPTS, detrend),
            "peaks": [], "n_peaks": 0,
            "freq": np.array([]), "period": np.array([]), "opd_um": np.array([]),
            "amp_mw": np.array([]), "amp_dbm": np.array([]), "amp_rel_db": np.array([])}
    if n < 16 or y.size != n:
        base["error"] = f"点数太少（{n} 点，至少需要 16 点）"
        return base
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        base["error"] = "数据含 NaN/Inf，无法做 FFT"
        return base
    dxs = np.diff(x)
    dx = float(np.mean(dxs))
    if not (dx > 0.0):
        base["error"] = "波长序列不是递增，无法做 FFT"
        return base
    uniform = float(np.max(np.abs(dxs - dx))) <= max(1e-9, abs(dx) * 0.01)
    if not uniform:
        base["warnings"].append(f"波长步长不均匀（Δλ≈{dx:.6g} nm，最大偏差 "
                                f"{float(np.max(np.abs(dxs - dx))):.3g} nm），按平均步长计算频率轴")
    valid = y > -200.0
    n_valid = int(np.count_nonzero(valid))
    if n_valid < 8:
        base["error"] = "有效数据点不足（-210 dBm 无效点太多）"
        return base
    p_mw = np.where(valid, np.power(10.0, np.clip(y, -300.0, 100.0) / 10.0), 0.0)
    mean_mw = float(np.mean(p_mw))
    if detrend == "mean":
        sig = p_mw - mean_mw
    elif detrend == "linear":
        idx = np.arange(n, dtype=float)
        try:
            coef = np.polyfit(idx, p_mw, 1)
            sig = p_mw - np.polyval(coef, idx)
        except Exception:
            sig = p_mw - mean_mw
    else:
        sig = p_mw.copy()
    w = _fft_window_array(window, n)
    u = float(w.sum())
    if not (u > 0.0):
        w = np.ones(n, dtype=float)
        u = float(n)
    spec = np.fft.rfft(sig * w)
    k = np.arange(1, spec.size)
    amp = (2.0 / u) * np.abs(spec[1:])
    freq = k / (n * dx)
    nyq = 1.0 / (2.0 * abs(dx))
    lambda0 = float(0.5 * (x[0] + x[-1]))
    opd_um = (lambda0 ** 2) * freq / 1000.0
    amp_dbm = 20.0 * np.log10(np.maximum(amp, 1e-300))
    amax = float(amp.max()) if amp.size else 0.0
    if amax > 0.0:
        amp_rel = 20.0 * np.log10(np.maximum(amp, 1e-300) / amax)
    else:
        amp_rel = np.full(amp.shape, -300.0)

    peaks = []
    picked = []
    if amp.size >= 3 and amax > 0.0:
        cand = []
        if amp[0] > amp[1]:
            cand.append(0)
        inner = np.nonzero((amp[1:-1] > amp[:-2]) & (amp[1:-1] >= amp[2:]))[0] + 1
        cand.extend(int(i) for i in inner)
        if amp[-1] > amp[-2]:
            cand.append(int(amp.size - 1))
        cand.sort(key=lambda i: float(amp[i]), reverse=True)
        for i in cand:
            if any(abs(i - j) < 3 for j in picked):
                continue
            picked.append(i)
            delta, a_peak = _fft_peak_interp(amp, i)
            k_peak = float(i + 1) + float(delta)
            f_peak = k_peak / (n * dx)
            a_peak = max(float(a_peak), 1e-300)
            peaks.append({
                "bin": int(i + 1), "k": k_peak, "freq": f_peak,
                "period": (1.0 / f_peak) if f_peak > 0 else float("inf"),
                "opd_um": (lambda0 ** 2) * f_peak / 1000.0,
                "amp_mw": a_peak,
                "amp_dbm": 20.0 * math.log10(a_peak),
                "rel_db": 20.0 * math.log10(a_peak / amax),
                "mod_pct": (100.0 * a_peak / mean_mw) if mean_mw > 0 else None,
            })
            if len(picked) >= max(1, int(top_n)):
                break
    base.update({
        "ok": True,
        "dx_nm": dx, "uniform": uniform, "n_valid": n_valid, "n_invalid": n - n_valid,
        "mean_mw": mean_mw, "mean_dbm": (10.0 * math.log10(mean_mw) if mean_mw > 0 else float("-inf")),
        "df_per_nm": 1.0 / (n * dx), "f_nyq": nyq,
        "min_period_nm": 2.0 * dx, "max_period_nm": n * dx, "lambda0_nm": lambda0,
        "freq": freq, "period": 1.0 / freq, "opd_um": opd_um,
        "amp_mw": amp, "amp_dbm": amp_dbm, "amp_rel_db": amp_rel, "amp_max": amax,
        "peaks": peaks, "n_peaks": len(picked),
    })
    return base


def render_fft_axes(ax, res, view):
    """把 FFT 计算结果画到给定 Axes（FFT 窗口实时刷新与导出 PNG 共用）。"""
    ax.clear()
    ax.set_facecolor(PLOT_BG)
    ax.grid(True, color=GRID, linewidth=0.6)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    for sp in ax.spines.values():
        sp.set_color(BORDER)
    view = view or {}
    ax.set_title(view.get("title", "光谱 FFT 单边幅度谱") or "光谱 FFT 单边幅度谱",
                 loc="left", color=FG, fontsize=9.5, pad=8)
    if not res or not res.get("ok") or getattr(res.get("freq"), "size", 0) == 0:
        ax.set_xlabel("空间频率 f (1/nm)", color=MUTED, fontsize=9)
        ax.set_ylabel("相对幅度 (dB)", color=MUTED, fontsize=9)
        ax.text(0.5, 0.5, (res or {}).get("error") or view.get("empty", "等待光谱数据 ..."),
                transform=ax.transAxes, ha="center", va="center", color=MUTED, fontsize=10)
        return
    f = res["freq"]
    fmin, fmax = float(view.get("fmin", f[0])), float(view.get("fmax", f[-1]))
    mask = (f >= fmin - 1e-12) & (f <= fmax + 1e-12)
    if not mask.any():
        mask = np.ones(f.shape, dtype=bool)
        fmin, fmax = float(f[0]), float(f[-1])
    xu = view.get("xunit", "freq")
    yu = view.get("yunit", "rel_db")
    range_db = float(view.get("range_db", 80.0))
    freq_s = f[mask]
    period_s = res["period"][mask]
    opd_s = res["opd_um"][mask]
    amw_s = res["amp_mw"][mask]
    rel_s = res["amp_rel_db"][mask]
    dbm_s = res["amp_dbm"][mask]
    rev = slice(None, None, -1) if xu == "period" else slice(None)
    if xu == "period":
        x = period_s[::-1]
        xscale = "log"
        xlabel = "周期 Δλ = 1/f (nm，对数横轴)"
    elif xu == "opd":
        x = opd_s
        xscale = "linear"
        xlabel = f"等效光程差 OPD = λ0²·f (µm，λ0={res['lambda0_nm']:.2f} nm)"
    else:
        x = freq_s
        xscale = "linear"
        xlabel = "空间频率 f (1/nm)   （周期 Δλ = 1/f）"
    if yu == "dbm":
        y = dbm_s[rev]
        ymax = float(np.max(dbm_s))
        ylim = (ymax - range_db, ymax + 5.0)
        ylabel = "幅度 (dBm，20log10(A / 1 mW))"
    elif yu == "mw":
        y = amw_s[rev]
        ymax = float(np.max(amw_s))
        ylim = (0.0, max(ymax * 1.08, 1e-30))
        ylabel = "线性幅度 (mW)"
    else:
        y = rel_s[rev]
        ylim = (-range_db, 5.0)
        ylabel = "相对幅度 (dB，峰值 = 0 dB)"
    ax.plot(x, y, color="#39c5cf", linewidth=1.0, zorder=4)
    if xscale == "log":
        ax.set_xscale("log")
    x_lo, x_hi = float(x[0]), float(x[-1])
    if x_hi <= x_lo:
        pad = max(abs(x_lo) * 0.02, 1e-6)
        x_lo, x_hi = x_lo - pad, x_hi + pad
    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(*ylim)
    ax.set_xlabel(xlabel, color=MUTED, fontsize=9)
    ax.set_ylabel(ylabel, color=MUTED, fontsize=9)
    ax.tick_params(colors=MUTED, labelsize=8.5)

    def _px(pf):
        if xu == "period":
            return 1.0 / pf
        if xu == "opd":
            return (res["lambda0_nm"] ** 2) * pf / 1000.0
        return pf

    in_range = [(rank, p) for rank, p in enumerate(res.get("peaks") or [], 1)
                if fmin - 1e-12 <= p["freq"] <= fmax + 1e-12]
    for rank, p in in_range[:3]:
        xv = _px(p["freq"])
        if yu == "dbm":
            yv = p["amp_dbm"]
            if yv < ylim[0] or yv > ylim[1]:
                continue
        elif yu == "mw":
            yv = p["amp_mw"]
        else:
            yv = p["rel_db"]
            if yv < ylim[0] or yv > ylim[1]:
                continue
        if xscale == "log":
            frac = (math.log10(xv) - math.log10(x_lo)) / max(math.log10(x_hi) - math.log10(x_lo), 1e-12)
        else:
            frac = (xv - x_lo) / max(x_hi - x_lo, 1e-12)
        right = frac > 0.72
        ax.annotate(f"#{rank} f={p['freq']:.4g} /nm\nΔλ={p['period']:.4g} nm", xy=(xv, yv),
                    xytext=(-6 if right else 6, -4), textcoords="offset points",
                    ha="right" if right else "left", va="top", color="#ffd21f", fontsize=7.5, zorder=6,
                    bbox=dict(facecolor=PLOT_BG, edgecolor=BORDER, alpha=0.80, pad=1.5),
                    arrowprops=dict(arrowstyle="-", color="#ffd21f", lw=0.7))


def render_fft_axes_multi(ax, items, view):
    """多通道 FFT 叠加：在同一 Axes 画多条轨迹的单边幅度谱（每通道固定颜色 + 图例）。

    items: [{"trace", "attr", "res", "color", "label", "primary"}...]
    """
    ax.clear()
    ax.set_facecolor(PLOT_BG)
    ax.grid(True, color=GRID, linewidth=0.6)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    for sp in ax.spines.values():
        sp.set_color(BORDER)
    view = view or {}
    ax.set_title(view.get("title", "多通道 FFT 对比") or "多通道 FFT 对比",
                 loc="left", color=FG, fontsize=9.5, pad=8)
    xu = view.get("xunit", "freq")
    yu = view.get("yunit", "rel_db")
    range_db = float(view.get("range_db", 80.0))
    fmin = float(view.get("fmin", 0.0))
    fmax = float(view.get("fmax", 0.0))
    series = []
    for it in (items or []):
        res = (it or {}).get("res")
        if not res or not res.get("ok") or getattr(res.get("freq"), "size", 0) == 0:
            continue
        f = res["freq"]
        lo = fmin if fmax > fmin else float(f[0])
        hi = fmax if fmax > fmin else float(f[-1])
        mask = (f >= lo - 1e-12) & (f <= hi + 1e-12)
        if not mask.any():
            continue
        if xu == "period":
            x = res["period"][mask][::-1]
            xscale = "log"
        elif xu == "opd":
            x = res["opd_um"][mask]
            xscale = "linear"
        else:
            x = f[mask]
            xscale = "linear"
        if yu == "dbm":
            y = res["amp_dbm"][mask]
        elif yu == "mw":
            y = res["amp_mw"][mask]
        else:
            y = res["amp_rel_db"][mask]
        if xu == "period":
            y = y[::-1]
        color = it.get("color") or OVERLAY_COLORS.get(it.get("trace", ""), "#39c5cf")
        label = it.get("label") or it.get("trace") or "?"
        ax.plot(x, y, color=color, linewidth=1.25 if it.get("primary") else 1.0,
                label=label, zorder=5 if it.get("primary") else 4)
        series.append((x, y, it))
    if not series:
        ax.set_xlabel("空间频率 f (1/nm)", color=MUTED, fontsize=9)
        ax.set_ylabel("相对幅度 (dB)", color=MUTED, fontsize=9)
        ax.text(0.5, 0.5, view.get("empty", "等待多通道光谱数据 ..."),
                transform=ax.transAxes, ha="center", va="center", color=MUTED, fontsize=10)
        return
    all_x = np.concatenate([np.asarray(s[0], dtype=float) for s in series])
    all_y = np.concatenate([np.asarray(s[1], dtype=float) for s in series])
    finite = all_y[np.isfinite(all_y)]
    if finite.size == 0:
        finite = np.array([0.0])
    if xscale == "log":
        ax.set_xscale("log")
        x_lo, x_hi = float(np.max(all_x)), float(np.min(all_x))
        if not (x_hi > 0.0) or x_lo <= x_hi:
            mid = max(abs(x_lo), 1e-6)
            x_lo, x_hi = mid * 1.5, mid * 0.5
    else:
        x_lo, x_hi = float(np.min(all_x)), float(np.max(all_x))
        if x_hi <= x_lo:
            pad = max(abs(x_lo) * 0.02, 1e-6)
            x_lo, x_hi = x_lo - pad, x_hi + pad
    ax.set_xlim(x_lo, x_hi)
    if yu == "dbm":
        ymax = float(np.max(finite))
        ylim = (ymax - range_db, ymax + 5.0)
        ylabel = "幅度 (dBm，20log10(A / 1 mW))"
    elif yu == "mw":
        ymax = float(np.max(finite))
        ylim = (0.0, max(ymax * 1.08, 1e-30))
        ylabel = "线性幅度 (mW)"
    else:
        ylim = (-range_db, 5.0)
        ylabel = "相对幅度 (dB，各通道最强峰 = 0 dB)"
    ax.set_ylim(*ylim)
    if xu == "period":
        xlabel = "周期 Δλ = 1/f (nm，对数横轴)"
    elif xu == "opd":
        xlabel = "等效光程差 OPD = λ0²·f (µm，λ0 为各通道跨度中点)"
    else:
        xlabel = "空间频率 f (1/nm)   （周期 Δλ = 1/f）"
    ax.set_xlabel(xlabel, color=MUTED, fontsize=9)
    ax.set_ylabel(ylabel, color=MUTED, fontsize=9)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    try:
        ax.legend(loc="upper right", fontsize=7.3, framealpha=0.72, facecolor=PLOT_BG,
                  edgecolor=BORDER, labelcolor=FG, handlelength=1.8)
    except Exception:
        pass


# =====================================
# 功能说明文本（工具栏“功能说明 (F1)”窗口显示）
# =====================================
_ANALYSIS_HELP = "\n".join(f"    · {CAT_TITLE[k]}：{CAT_DESC[k]}" for k in CAT_DESC)

HELP_TEXT = r"""AQ6375 实时光谱监测程序 · 功能说明
====================================
运行：在 VS Code 打开 aq6375_monitor.py 按 F5，或命令行 python aq6375_monitor.py [--live]。
仪器：Yokogawa AQ6375，以太网 192.168.1.9:10001（改 IP 用右上角“IP 设置…”/ --ip 或环境变量 AQ6375_IP）。
连接地址：默认 192.168.1.9:10001；光谱仪网络参数：IP 192.168.1.9，掩码 255.255.255.0，网关 192.168.1.1。可在程序右上角“IP 设置…”修改（保存到 exe/程序同目录 aq6375_settings.json，下次启动沿用），也可用命令行 --ip/--port 或环境变量 AQ6375_IP 临时指定（优先级：--ip/--port > 环境变量 > 设置文件 > 默认）。若仪器改过 IP 而程序连不上，用“IP 设置…”。电脑网卡需与仪器同网段（如电脑 192.168.1.20 / 掩码 255.255.255.0 / 网关 192.168.1.1），可直接在“IP 设置…”的“电脑有线网卡 IP（本机）”里设置（也可用发布包里的“配置网卡-右键以管理员身份运行.bat”）。
同一时刻只允许一个客户端；本窗口占用连接期间不要再开其它脚本/Viewer。关闭窗口会自动发 CLOSE 释放仪器面板。

一、顶栏与工具栏
------------------------------------
【状态灯 / 连接文字】绿色=已连接（显示 *IDN? 返回的型号/序列号/固件）；黄色=连接中或提示；红色=连接异常（2 秒后自动重连）。连接时自动读取仪器测量条件与 Y 轴参数填入界面。
【IP 设置…（右上角连接状态旁）】修改仪器 IP 与端口（默认 192.168.1.9:10001）并立即重连：校验 IP/端口 → 保存到 exe/程序同目录 aq6375_settings.json（与保存位置同一文件，下次启动沿用）→ 断开旧连接（先发 CLOSE 释放仪器面板）→ 用新地址重连 → 重连成功自动回填新仪器的测量条件/轨迹/Y 轴。“恢复默认”把输入框填回 192.168.1.9:10001（需点“保存并重连”才生效）。若正在批量/温控运行，新地址会在当前任务结束后生效。
  · 同一对话框下半部分“电脑有线网卡 IP（本机）”：填电脑 IP（默认 192.168.1.20）、子网掩码（默认 255.255.255.0）与默认网关（默认 192.168.1.1，与光谱仪网关一致；留空=不设网关）后点“应用电脑 IP（需管理员）”→ Windows 弹出管理员（UAC）确认 → 程序以管理员权限调用随包 setup_pc_network.ps1（与独立“配置网卡”bat 同一套逻辑：自动识别连接仪器的有线网卡，设为静态 IPv4 + 默认网关，不改 Wi-Fi）→ 结果回显在此处（成功绿色 ✓ / 失败红色 ✗）并显示网关；成功后约 1.5 秒自动重连仪器，并把电脑 IP 与当前仪器 IP 做同网段检查（不同网段会提示可能连不上仪器，但不阻止）。校验：电脑 IP 必须为 IPv4 单播地址、掩码连续有效、网关与电脑 IP 同子网或留空、电脑 IP 不能与仪器 IP 相同；非法会直接提示且不改任何东西。若不要用界面，也可直接右键“配置网卡-右键以管理员身份运行.bat”。
【开始实时 / 暂停实时（空格）】开始后循环执行「单次扫描 → 读取激活轨迹 → 刷新曲线/叠加/差值/分析」；暂停只是不再自动扫描，连接和远程状态保持，仍可用单次扫描或保存。
【单次扫描（F5）】立即在同一连接里执行一次扫描并刷新（FIX 轨迹不会扫描，只给提示）。
【保存快照（Ctrl+S）】把当前屏幕上的光谱另存为 snapshots\aq6375_日期_时间_轨迹.csv（原始 nm/dBm 数据）、同名 .png（当前显示样子）和同名 .json（元数据+备注），并往 snapshots\测量日志.csv 追加一行。若在右侧“文件名”框填了名字，则改用该名字（见下）。
  · 保存反馈：成功后窗口上方居中弹出绿色提示卡“✓ 快照已保存：文件名”（含三件套、备注、保存位置、时刻，3 秒后自动消失，点击可关闭），同时“保存快照”按钮变绿显示“✓ 已保存” 1.6 秒；失败弹红色提示卡+按钮变红，无数据弹琥珀色提示；状态栏同步绿色✓/红色✗消息。
  · 自动仪器屏幕：保存数据后自动排队截取仪器屏幕，只在同目录写一张 <文件名>_仪器屏幕.png（不再另存 BMP）；截取完成后再次弹出绿色提示卡“✓ 快照与仪器屏幕已全部保存”，并回填 JSON 的 instrument_screen；失败则弹琥珀色提示“数据已保存，但仪器屏幕截取失败”，不影响 CSV/PNG/JSON。
  · FFT 同步存储：若“FFT”页勾选了“启用实时 FFT”（默认勾选）或勾选了“对比通道”，保存时会把当前保存这一帧的 FFT 结果一起写入同一文件夹、同一主干：<主干>_FFT.csv（列同独立导出：frequency_1_per_nm、period_nm、opd_um、amplitude_mW、amplitude_dBm、relative_dB）+ <主干>_FFT.png（按当前窗函数/去趋势/横纵轴/动态范围/频率范围/峰值标注绘制）；若还勾选了“对比通道”，再加 <主干>_FFT_多通道.csv（长表：每通道每频点一行）+ <主干>_FFT_多通道.png（叠加曲线+图例）。两者都没勾选时只存光谱三件套；FFT 失败不影响光谱保存，JSON 与提示里会记录原因。详见第六节“快照同步存储”。
  · 防连点误存：同一帧 + 同一文件名 + 同一备注 在 1.5 秒内反复点击只保存一次，之后快速点击只弹蓝色“↺ 这一帧刚刚已保存（未重复生成文件）”，并顺延冷却；要再存一份请停 1.5 秒后再点，或换一帧/改文件名/改备注。这样不用担心“以为没响应点很多次”造成大量重复文件。
【文件名】保存快照按钮右边的输入框，自定义手动快照（Ctrl+S / 保存快照按钮）的主文件名（光谱 CSV/PNG/JSON、随存的 FFT 与仪器屏幕文件都共用同一主干，只是后缀不同）。留空 = 自动 aq6375_日期_时间_轨迹。
  · 直接写想要的名称即可（中文、空格均可），如“样品A_450C” → snapshots\样品A_450C.csv/.png/.json；不用写扩展名，误粘贴 .csv/.png/.json 会自动去掉。
  · 占位符（可混用）：{time} 或 {时间} = 保存时刻 20261222_223815；{date} 或 {日期} = 20261222；{trace} 或 {轨迹} = 当前轨迹名（如 TRA）；{seq} = 帧序号。例：样品A_{time} → 样品A_20261222_223815.csv。
  · 自动清理：Windows 非法字符 < > : " / \ | ? * 与控制字符替换为 _；去首尾空格和末尾的点；误用保留名（CON、NUL、COM1…）前自动加 _；超 120 字符截断。
  · 重名不覆盖：若同名 .csv/.png/.json 已存在，自动追加 _2、_3…（例如“样品A_2.csv”）；日志与同名 .json 里的文件名同步为实际文件名。
  · 只作用于手动保存；自动保存（snapshots\auto\）、批量（标签命名）、温控（序号+段命名）、仪器截图与文件下载的命名规则不变。
  · 在该输入框里打字时，空格键作为文件名的一部分输入，不会切换实时（和备注框一样）。
【保存位置…】选择数据保存根目录（默认=程序所在目录）。所有输出仍按原结构放在该根目录下：快照/自动/批量/温控/分析/稳定性/截图/测量日志在 <根目录>\snapshots\，仪器文件下载在 <根目录>\instrument_files\。设定后立即生效并自动记住（写入程序目录 aq6375_settings.json，下次启动沿用）；已有旧文件不会自动搬移。也可在“显示”页“保存位置（数据根目录）”输入框直接填路径/浏览/恢复默认/点“打开快照文件夹”打开当前快照目录。详见第四节。
【功能说明（F1）】打开本窗口；鼠标停留在各按钮/输入框/下拉框约 0.6 秒也会弹出简要提示。
【读取轨迹（TRA~TRG）】切换仪器当前激活轨迹，同时只改变激活对象、保留该轨迹在仪器上的原有属性。切到新的轨迹不会自动改属性。
【轨迹属性（WRITE/FIX/MAX/MIN/RAVG）】手动设置当前轨迹的属性并回读显示；界面显示始终以仪器回读为准。
  · WRITE：正常写入，每次扫描都更新该轨迹；仪器端分析/标记只对 WRITE 轨迹执行。
  · FIX：冻结，扫描不再写入它；程序只读取并显示它已冻结的数据（标题标注 [FIX 冻结]，不扫描、不伪造刷新）。要恢复刷新请手动选 WRITE。
  · MAX：最大值保持（每次扫描取较大值）；MIN：最小值保持；RAVG：重复扫描平均。
  · 注意：把 FIX 轨迹手动改为 WRITE 后，仪器可能立即开始一次扫描并覆盖原冻结数据。
【测量条件行】中心 nm / 跨度 nm / 分辨率 nm / 灵敏度 / 采样点数，改完点“应用并扫描”。
  · 中心 1200~2400 nm，跨度 (0,1200] nm，点数 101~50001；灵敏度 NORM/MID/HIGH1/HIGH2/HIGH3/NAUT/NHLD。
  · 实测速度参考（100 nm 跨度、0.05 nm）：MID+10001 点约 10.3~10.8 s/帧；MID+2001 点约 2.4 s；NORM+10001 点约 3.6 s；HIGH1 及以上很慢（>90 s）适合最终精测。

二、“分析”标签页（仪器内置分析）
------------------------------------
【类别下拉框】选择要执行的仪器分析，下方会显示该类别的详细作用：
@@ANALYSIS_LIST@@
【执行分析】对当前激活轨迹执行所选分析（:CALCulate:CATegory → :CALCulate → 查询 :CALCulate? 等待完成 → :CALCulate:DATA? 取结果）。结果显示在文本框，并按手册 7.7 字段名解析后导出到 snapshots\analysis\analysis_时间_类别.csv。
【随扫描自动刷新】勾选后每次扫描完成都自动执行所选分析并刷新结果。
【限制】仪器端分析只对属性为 WRITE 的激活轨迹生效；FIX 轨迹会直接提示不执行。SMSR/DFB-LD 等分析会自动在仪器上摆放固定标记 M1/M2，程序会把它们同步到“标记”页和图上。NF 在本机固件不执行，未列入；OSNR/COLOR 本型号不支持。
【软件端分析（自定义参数，纯电脑计算）】对当前主轨迹的原始数据直接计算，不改变仪器状态，FIX 冻结轨迹也能用；结果在下方文本框显示，可导出 snapshots\analysis\soft_<模式>_日期_时间_轨迹.csv：
  · 内容 = 谱宽/总览：峰值及波长、峰值下降“阈值 dB”处的宽度（线性插值交点，并给出左右交点）、功率重心波长、RMS 宽度(2σ)、积分总功率、平均功率、最小功率、底噪估计（最低 10% 有效点的功率平均）。
  · 内容 = 峰分析：在有效点上找局部极大，再按 最小突出度(dB) / 最小峰高(dB，相对最高峰，“0”=不限) / 最小峰间距(nm，“0”=不限) 筛选，按峰值从高到低列出前“峰数”个峰：波长、功率、相对主峰 dB、突出度 dB、每个峰自身下降“阈值 dB”的宽度；同时给出局部极大总数与满足条件峰数，便于判断参数是否过松/过严。
  · 内容 = SMSR 边模抑制比：主模=最高峰；边模=主模 ±“边模间隔”(nm) 之外最高的局部峰（无局部峰时取间隔外最高有效点）；输出主/边模波长与功率、Δ波长、SMSR(dB)。
  · 阈值 dB（默认 3.0）：谱宽/总览与峰分析的宽度基准（3 = FWHM 半高全宽，10/20 = -10/-20 dB 宽度）；SMSR 不用它。
  · 最小间距 nm / 突出度 dB / 最小峰高 dB / 峰数：只作用于峰分析；突出度=峰顶比两侧鞍部至少高出的 dB；调大更严格、调小更容易列出小峰。
  · 平滑窗口 点（默认 0=不平滑）：>0 时分析前先对数据做移动平均（-210 无效点先插值补齐再平滑，无效位置仍不参与）；只影响分析，不改显示曲线与保存数据；噪声大时填 3~9 更稳定。
  · 边模间隔 nm（默认 0.3）：只作用于 SMSR，避免把主峰肩部/旁瓣误当边模。
  · 范围：全谱，或 L1–L2 区间（只用线标记之间的数据；未放齐 L1/L2 时执行会提示）。
  · 执行软件分析 / 随扫描自动刷新：点按钮按当前帧算一次；勾选自动刷新后每来一帧新光谱自动重算（不自动导出 CSV）。
  · 图上标注峰：勾选后按当前内容与参数在主图标注——峰分析用橙色三角+“#序号 波长”标注（最多 12 个）；SMSR 标“主模/边模”；标注随每帧与参数变化更新。
  · 导出 CSV：把最近一次结果（含条件参数与结果；峰分析为峰表格）导出到 snapshots\analysis\soft_<模式>_时间_轨迹.csv，重名自动 _2/_3。
  · 说明：-210 dBm 无效点自动忽略；有效点不足 3 个时给出原因；软件端分析不使用仪器端分析类别/参数，也不占用仪器连接。

三、“标记”标签页
------------------------------------
【仪器标记 M0（移动）/ M1 / M2（固定）】就是仪器自身的 marker：
  · 峰搜索：M0 落到当前轨迹最高峰；谷搜索：M0 落到最低谷；清除标记：清掉全部仪器标记。
  · 点图放置：先在“点图放置”选“移动 M0 / 固定 M1 / 固定 M2”，再在左边图表点击，程序把该标记放到点击的波长并校验回读（不满足会重试/提示）。
  · M1/M2 ← 移动标记位置：把固定标记放到 M0 当前位置（便于复制峰位做比较）。
  · 读数框显示 M0/M1/M2 的波长(nm)、功率(dBm)，并自动计算 Δ(M2−M1)/Δ(M1−M0)/Δ(M2−M0) 的波长差(nm)与功率差(dB)。
  · 仪器固定标记必须在移动标记存在时才能放置；FIX 轨迹上仪器标记不生效，会黄色提示。
【线标记 L1 / L2（软件端区间分析）】不改变仪器状态，任意轨迹（包括 FIX）都可用：
  · 把“点图放置”选为“线标记 L1”或“线标记 L2”，在图表上点击放置（青色=L1，橙色=L2）；也可直接在“L1 nm / L2 nm”输入框填波长（如 1550.5）后按回车或点“应用 L1/L2”（留空=取消该线；点图放置会自动回填输入框）。
  · 只统计两线之间的数据（自动取较小值为左端、较大值为右端），统计框实时刷新。
  · 峰值/最小：区间内有效点（排除 -210 无效点）的最大/最小功率及所在波长；峰谷差(纹波) = 峰值 − 最小值（dB）。
  · 平均功率：区间内有效点的线性功率平均（10·log10(mean(10^(P/10)))）。
  · 积分总功率：10·log10(Σ10^(P/10)) dBm（把每点功率换成 mW 相加，忽略 -210 点）。
  · 统计阈值 dB（默认 3.0，可改 0.1~120）：峰值宽度 = 以区间峰值为基准下降该 dB 与两侧谱线的线性插值交点间距（3=半高全宽 FWHM，10/20=-10/-20 dB 宽度）；阈值≠3 时另给一行 3 dB 宽度参考；区间内未形成完整交点时显示“—”。
  · RMS 宽度(2σ)：按功率加权计算的 2×标准差：2·sqrt(Σw(λ−λ̄)²/Σw)，w=10^(P/10)。
  · 功率重心波长：λ̄=Σ(w·λ)/Σw。
  · 缩放到 L1–L2：横轴只显示两线之间（放大细节）；取消缩放恢复整条谱；清除线标记同时删除 L1/L2（含输入框内容）并取消缩放。

四、“显示”标签页
------------------------------------
【显示单位（只影响显示与 PNG/读数，不改仪器、不改保存的 CSV 数据）】
  · 横轴 nm：原始波长；THz：f = 299792.458 / λ_nm；cm⁻¹：波数 = 10000000 / λ_nm（THz 与 cm⁻¹ 随波长增大而减小）。
  · 纵轴 dBm：原始功率；dBm/nm：功率谱密度 = P_dBm − 10·log10(RBW_nm)（RBW 取当前仪器分辨率带宽）；W：线性功率 = 10^((P_dBm−30)/10) W，纵轴改为线性刻度并按数据自动量程。
  · 切换后峰值标注、仪器标记标注、叠加/平滑/差值曲线同步换算；保存的 CSV、JSON、稳定性 CSV 与日志仍统一为 nm / dBm。
  · 纵轴选 W 时，A−B 差值曲线（dB 单位）会暂时隐藏（dB 与线性 W 不同轴）。
【纵轴量程（仪器主刻度 Y1）】参考电平(dBm)、dB/格、参考位置（从底部起算的格数，通常 0~8）；点“应用 Y 轴到仪器”写入 :DISPlay:TRACe:Y1:RLEVel/PDIV/RPOSition 并回读。绘图纵轴严格按参考电平±格数×dB/格 显示，和仪器面板刻度一致；连接时自动读取填入。
【叠加对比轨迹】勾选 TRA~TRG 任意其它轨迹即叠加到主图（不同颜色，图例标注 [属性]）；程序每帧后读取这些轨迹的 X/Y（FIX 轨迹也能读其冻结数据）。主轨迹本身不会被重复叠加。
【自动保存】勾选后按“每隔 N 秒”或“每 N 次扫描”自动保存到 snapshots\auto\（同样 CSV+PNG+JSON 三件套，勾选 FFT 时同样随存 FFT 数据/图与仪器屏幕 PNG）并写日志。只在有新数据的扫描帧触发（FIX 冻结帧不算）；时间模式从开启或上一保存时刻计时。
【快照备注 / 元数据】输入框里的文字会写入每次保存的同名 .json 的 note 字段（不会写进 CSV 数据列）。JSON 还包含：保存时间、类型(手动/自动)、仪器型号/序列号/IP/端口、中心/跨度/分辨率/灵敏度/点数、轨迹与属性、起止波长与点数、峰值波长/功率、积分总功率、保存时的显示单位与平滑/差值设置、仪器标记、线标记 L1/L2 与缩放、Y 轴参数、三个文件名、fft（随快照保存的 FFT 参数/文件/最强峰；未勾选 FFT 时为 {"enabled": false}）、instrument_screen（自动截屏结果，回填仪器屏幕 PNG 文件名）。
【保存位置（数据根目录）】默认 = 程序所在目录，输出结构为 <根目录>\snapshots\...（手动/自动/批量/温控/分析/稳定性/截图/测量日志）与 <根目录>\instrument_files\INT|EXT\（仪器文件下载）。修改方式：
  · 工具栏“保存位置…”或本区“浏览…”：弹出文件夹选择框（可在对话框里新建文件夹）；
  · 或在本区输入框直接填/粘贴路径后按回车或点“应用路径”（支持相对路径，按程序目录解析；带引号也可）；
  · “恢复默认”一键回到程序目录；“打开快照文件夹”在资源管理器中打开当前 <根目录>\snapshots\（快照所在目录）。
  · 生效前会校验：空路径/不是文件夹报错；自动创建根目录与 snapshots\ 并写探针确认可写；失败则保持原位置不变并提示原因。
  · 生效后新产生的文件（手动/自动/批量/温控/分析/稳定性/截图/日志/仪器文件下载）全部写入新位置；已存在的旧文件不搬家；正在进行的批量/温控任务和当前打开的稳定性文件仍写原文件夹，新任务用新位置。
  · 设置自动保存到程序目录 aq6375_settings.json（{"version":1,"data_root":"..."}），下次启动自动沿用；若启动时该目录不存在/不可用（如移动硬盘未插），会提示并临时使用默认程序目录。
  · 状态栏和保存提示：默认位置时用相对路径（snapshots\...）；自定义位置时保存提示显示完整路径，便于确认落盘位置。
  · 功能说明/界面里的 snapshots\、instrument_files\ 相对路径均相对当前数据根目录。

五、“处理”标签页（第二梯队）
------------------------------------
【曲线运算 A − B（差值谱）】勾选“启用”并选 A、B 两条轨迹（不能相同）。程序读取 A、B 的谱，把 B 线性插值到 A 的波长网格后计算 y = yA − yB（dB，等于两谱的功率比）。每次新扫描帧后自动更新，在主图以紫红色曲线显示并在图例标注“A−B (dB)”。任一侧是 -210 dBm 无效点处结果为 NaN，曲线在该处断开，避免假尖峰。结果不写回仪器。
【软件平滑（仅显示）】勾选“显示平滑曲线”并设窗口 N 点（建议奇数 3~15）。对当前主轨迹做居中移动平均（边缘按端点值延拓），-210 无效点先按有效点线性插值补齐再平滑，避免尖刺拉偏。平滑结果只作为青色辅助线叠加显示，黄色原始曲线、保存的 CSV/JSON 数据都保持原始未平滑值。输入框回车或失去焦点立即生效。
【峰值居中一次】取当前帧最高峰（忽略 -210 点）的波长，把它写成仪器扫描中心（:SENSe:WAVELength:CENTer 波长nm；只改中心，不改跨度），随后自动触发下一帧扫描；中心输入框会同步更新。适合快速把待测峰拉到屏幕中央。
【每次扫描后自动居中跟踪】勾选后，每个新扫描帧都会找最高峰；若与当前中心偏差 > 0.01 nm 就把中心改到峰值波长并继续扫描（暂停状态下会自动补一帧单次扫描来跟踪）。只对 WRITE 轨迹生效；FIX 轨迹不执行居中以防不必要触发。长时间跟踪时中心会随峰漂移，可关闭后手动把中心改回。
【使用二进制高速取数（推荐）】勾选时：读主轨迹前临时发 :FORMat:DATA REAL,64，按 IEEE-488.2 定长块格式（#<位数><长度><小端 double 数据>）通过 socket 直接读 Y 和 X，读完立刻切回 :FORMat:DATA ASCii。大点数（如 50001 点）比 ASCII 文本更快、更省带宽，精度为 IEEE double。仅主轨迹走二进制；叠加、差值、分析仍用 ASCII。若仪器/固件/网络不支持，程序捕获异常后自动切换 ASCII 并重连，状态显示“ASCII（二进制失败已回退…）”；此时可点掉勾选或重新勾选重试。下方标签实时显示当前取数状态。

六、“FFT”标签页（实时分析光谱 FFT）
------------------------------------
【用途】把光谱看成随波长变化的“信号”，用 FFT 找出其中周期性/准周期的结构：如标准具/FP 腔的等间隔纹波、双缝/多峰干涉条纹、模式拍频等。每收到一帧新扫描就自动重算，实现实时观察；纯电脑端计算，不改仪器状态与保存的原始数据（保存快照时可把 FFT 结果一并写入快照同目录，见下方“快照同步存储”）。
【启用实时 FFT】默认勾选：每个新扫描帧（实时、单次、批量每组、温控采集帧）都会重算一次当前主轨迹的 FFT 并刷新读数与曲线窗口；FIX 冻结帧只对其冻结数据算一次。取消勾选则暂停自动更新（已算结果保留，改动参数或打开窗口仍会按当前帧手动重算一次）。勾选时保存快照（手动 Ctrl+S / 自动保存）会把所保存那一帧的 FFT 同步存成 <主干>_FFT.csv + <主干>_FFT.png。
【FFT 曲线窗口】打开独立深色曲线窗口（960×620，可缩放）；关闭窗口只是隐藏，结果不丢，再次点击按当前帧与当前设置重画。窗口标题显示轨迹[属性]、时刻、点数、Δλ 步长与窗函数；最强 3 个峰自动标注 f 与周期 Δλ。
【导出 CSV+PNG】把当前 FFT 的全部频点单独导出到 snapshots\analysis\fft_日期_时间_轨迹.csv（UTF-8-sig，可直接 Excel 打开；列：frequency_1_per_nm、period_nm、opd_um、amplitude_mW、amplitude_dBm、relative_dB）和同名 .png（当前横轴/纵轴/频率范围/峰值标注）；同名自动 _2/_3。成功弹绿色提示卡并显示路径。注意：保存快照时若勾选了 FFT，程序会自动在快照同目录随存同样的 FFT 数据与图（<主干>_FFT.csv/.png），不需要再点这个按钮；此按钮用于随时单独导出当前/最新一次 FFT 结果。
【快照同步存储（随光谱一起保存）】保存快照（Ctrl+S / 保存快照按钮 / 自动保存）且满足以下任一条件时，除光谱 CSV/PNG/JSON 与仪器屏幕 PNG 外，还会在同一文件夹、同一主干同步写入 FFT 文件（重名时整个主干自动加 _2/_3，不会覆盖旧文件）：
  · 勾选“启用实时 FFT” → `<主干>_FFT.csv`（全部频点：frequency_1_per_nm, period_nm, opd_um, amplitude_mW, amplitude_dBm, relative_dB）+ `<主干>_FFT.png`（按当前窗函数/去趋势/横纵轴/动态范围/频率范围/峰值标注绘制）；
  · 还勾选了“对比通道”（TRA~TRG 任一或多个）→ 额外 `<主干>_FFT_多通道.csv`（长表：trace, attr, time, n, dx_nm, lambda0_nm, frequency_1_per_nm, period_nm, opd_um, amplitude_mW, amplitude_dBm, relative_dB）+ `<主干>_FFT_多通道.png`（叠加曲线+图例）；某通道无数据时只写有效通道并在 JSON 标出失败通道，不影响其它通道；
  · 只勾选“对比通道”而未勾选“启用实时 FFT” → 只写多通道两份文件；两者都没勾选 → 只保存普通光谱三件套（JSON 的 fft 字段为 {"enabled": false}）。
  · FFT 永远按“正在保存的这一帧”重新计算（不会把界面上残留的上一帧/旧结果写进去），参数取保存时 FFT 页当前设置；FFT 失败不影响光谱数据保存，状态栏/提示卡显示“⚠ FFT 失败：…”，原因记入 JSON 的 fft 字段。

【多通道 FFT 对比】勾选“对比通道”中的 TRA~TRG（可多选）后：
  · 随帧叠加（实时）：每来一帧新光谱，程序只读查询各勾选通道当前数据（:TRACe:Y? / :TRACe:X? TRx，不切 ACTive、不改属性），分别按当前窗函数/去趋势算 FFT，并在同一张 FFT 窗口里按通道固定颜色叠加显示；读数区变为逐通道对比（属性、点数、Δλ、λ0、前 3 个最强峰）；图例显示通道[属性]与最强峰 f/Δλ。
  · 抓取并对比：立即重读已勾选通道的当前数据并重算叠加（不依赖是否开着实时）。
  · 通道属性为 FIX 时读到的是冻结旧数据（读数区标“FIX 冻结旧数据”，图例标 [FIX]）；WRITE 通道随仪器扫描更新。若某通道无数据会单独报错，不影响其它通道。
  · 多个通道波长网格/跨度不同也能叠加：横轴用空间频率 f 或周期 Δλ（各自按自身 Δλ 计算）；自动频率上限取各通道 Nyquist/光学分辨率限制的最小值。纵轴“相对峰值 dB”以各通道自身最强峰为 0 dB，便于比形态/周期。
  · 勾选了任意“对比通道”时，保存快照（手动/自动）还会把多通道叠加结果随存到快照同目录：<主干>_FFT_多通道.csv + <主干>_FFT_多通道.png。
【导出对比 CSV+PNG】把多通道叠加结果单独导出到 snapshots\analysis\fft_multi_日期_时间.csv（长表：trace, attr, time, n, dx_nm, lambda0_nm, frequency_1_per_nm, period_nm, opd_um, amplitude_mW, amplitude_dBm, relative_dB）和同名 .png（叠加曲线+图例）；重名自动 _2/_3。保存快照时若已勾选对比通道，程序会自动随存多通道文件到快照同目录，无需再点此按钮。
【计算步骤】固定使用原始数据 x=波长 nm、y=dBm（不受“显示”页单位换算影响）：
  1. 线性功率 P(mW)=10^(dBm/10)；≤-200 dBm 的 -210 无效点按 0 处理；
  2. 去趋势：去均值（默认，减平均线性功率）/ 线性去趋势（再减最小二乘直线，抑制整体倾斜与宽峰包络造成的低频残留）/ 不去除；
  3. 乘窗抑制截断泄漏：汉宁 Hann（默认）/ 汉明 Hamming / 布莱克曼 Blackman（旁瓣更低）/ 矩形（不加窗，主瓣最窄但旁瓣泄漏大）；
  4. rFFT 得单边幅度 A(f)=2|X(f)|/Σw（Σw 为窗相干增益，结果单位 mW），再换算 dBm=20log10(A/1mW)、相对峰值 dB=20log10(A/Amax)；
  5. 局部峰用对数幅度抛物线插值，提高峰频率与幅度读数精度。
【横轴】空间频率 f=k/(N·Δλ)（单位 1/nm，即每 nm 的周期数，k=1..N/2，不含直流）；周期 Δλ=1/f（nm，对数横轴）；等效光程差 OPD=λ0²·f（µm，λ0=跨度中点波长）。三者一一对应。
【纵轴】相对峰值 dB（默认，峰值 0 dB；只显示峰值向下“动态范围”dB）；幅度 dBm（20log10(A/1mW)）；线性幅度 mW。
【动态范围 dB】对数纵轴显示范围 10~200（默认 80）：只影响显示，不改变数据；回车或离开输入框生效。
【频率范围 f_min~f_max (1/nm)】只画该频段；上限留空=自动：min(Nyquist=1/(2Δλ), 1/(2×分辨率RBW))，即不高于光谱仪光学分辨率对应的频率；填写数值可扩大到 Nyquist（最短周期 2Δλ）。回车或离开输入框生效。
【读数区】显示当前帧（轨迹[属性]/帧号/时刻/点数）、Δλ 步长、频率分辨率 Δf=1/(N·Δλ)、Nyquist、周期范围（最短 2Δλ ~ 最长 N·Δλ）、λ0、窗/去趋势/有效点/平均功率、绘图频率范围，以及前 5 个局部峰：f、周期 Δλ、OPD、线性幅度 mW、dBm、相对峰值 dB、调制深度=A/平均功率×100%。
【物理换算参考】若纹波来自法布里-珀罗标准具/谐振腔：纹波周期 Δλ=λ²/(2·n_g·L)（往返相位 2π·OPD/λ，OPD=2n_gL）；程序给出的等效 OPD=λ0²/Δλ，腔长 L=OPD/(2·n_g)（n_g 为群折射率：空气≈1、石英光纤≈1.46）。程序不含 n_g，仅作等效几何光程差参考；宽波段内 λ 变化大时纹波周期并非常数，峰会展宽。
【注意与限制】
  · 靠近最低频（周期接近整个扫描跨度）的强峰多为光谱整体包络/基线残留，不是周期纹波；可试“线性去趋势”。
  · 波长步长按平均 Δλ=(λ末-λ首)/(N-1) 计算；若仪器波长网格不均匀读数区会给出 ⚠ 警告。
  · 频率分辨率受总跨度限制（Δf=1/跨度）：要分开两个相近频率的峰需频差 ≥ Δf；增大跨度可提高频率分辨率。
  · 点数太少（<16）或有效点不足（<8）时会显示失败原因；-210 无效点按 0 处理可能带来边缘截断，可加窗减轻。
  · 批量扫描、温控联动运行期间仍可用它实时观察；FFT 只读当前主帧（多通道对比只读查询勾选轨迹的当前数据），不触发扫描、不改属性；除保存快照时按勾选情况把 FFT 数据/图写入快照同目录外，不影响保存与自动截图。

七、“稳定性”标签页
------------------------------------
【开始记录】新建 snapshots\stability_时间.csv 并打开一个三通道曲线窗口，此后每个新扫描帧（FIX 冻结帧不算）记录一个样本，同时写入 CSV。
【停止记录】关闭 CSV（已写数据保留）；曲线窗口继续可看历史。
【曲线窗口】三个子图：峰值功率(dBm)、峰值波长(nm)、积分总功率(dBm) 随相对时间的变化；右上角显示最新值与样本数。
【统计文本】样本数、时长；每项给出均值、标准差、峰峰值。峰值/积分功率计算会忽略 -210 无效点；CSV 列：时间、相对秒、轨迹、属性、峰值功率_dBm、峰值波长_nm、积分总功率_dBm、点数。

八、“批量”标签页（第 14 项：批量扫描）
------------------------------------
【功能】按条件列表自动依次执行：改测量条件（中心/跨度/分辨率/灵敏度/点数）→ 单次扫描 → 读取数据 → 保存该组 CSV/PNG/JSON → 下一组，最后/实时生成汇总表。适合波长扫描、不同分辨率/灵敏度对比、同一条件重复测多次等。
【条件列表格式】编辑框每行一组，字段用英文逗号、中文逗号、分号或制表符（Excel 复制粘贴）分隔：
  · 格式：标签, 中心nm, 跨度nm, 分辨率nm, 灵敏度, 点数[, 重复次数]
  · 标签可省略（首字段不是数字时当作标签）；重复次数默认 1（同一条件连续测 N 次，标签自动加 -1/-2…）。
  · 空行以及 # 或 // 开头的行忽略。
  · 示例：1565粗扫, 1565, 20, 0.2, NORM, 2001
          1565精扫, 1565, 20, 0.05, MID, 10001, 2
  · 校验范围与测量条件行一致：中心 1200~2400 nm；跨度 (0,1200] nm；分辨率 0.05/0.1/0.2/0.5/1/2 nm；灵敏度 NORM/MID/HIGH1/HIGH2/HIGH3/NAUT/NHLD；点数 101~50001；重复 1~99。开始前逐行校验，有错会列出错误行号且不启动。
【填入当前条件】把上方“测量条件行”当前的中心/跨度/分辨率/灵敏度/点数追加为列表最后一行（标签“当前条件”）。
【导入列表… / 导出列表…】从 .txt/.csv/.tsv 文件读入列表（自动跳过含“中心/跨度”或 center/span 的表头），或把当前编辑框内容存成文本文件，方便复用。
【清空】清除编辑框内容。
【每组保存 PNG 曲线图】勾选（默认）每组保存一张深色曲线图（标题含组号/标签/轨迹与条件，右上角标注峰值与耗时）；取消只存 CSV 与 JSON，更快更省空间。
【开始批量】先校验列表；若当前轨迹属性为 FIX（冻结）会拒绝执行并提示（FIX 不随扫描更新，必须先设为 WRITE）。开始时会自动暂停实时刷新；批量期间独占仪器，空格/单次扫描/改条件/切轨迹/改属性/峰值居中/标记/仪器分析/稳定性记录等会被暂时忽略并提示；显示类操作（单位/平滑/线标记）仍可用。图表会随每组扫描结果实时刷新。
【停止批量】向仪器发送 :ABORt 立即中止当前扫描并停止后续组；已完成的组与汇总行保留，被中止的那一组不保存。
【进度与结果】进度条与状态行显示“当前第几组/共几组、标签、阶段（设置测量条件/扫描中/完成/失败）”；下方文本逐组列出峰值功率、峰值波长、积分总功率、耗时与保存文件名，结束时显示完成组数、用时与汇总表路径。
【执行细节与限制】
  · 每组流程：apply_settings 写 :SENSe:WAVELength:CENTer/SPAN、:SENSe:BWIDth:RESolution、:SENSe:SENSe、:SENSe:SWEep:POINts（并关闭自动点数 AUTO OFF），稳定 0.35 s 后 *CLS + :INITiate，轮询 :STATus:OPERation:EVENt? 的 bit0（单组超时 180 s），完成后用 ASCII 读取 :TRACe:Y?/:TRACe:X?（批量统一走 ASCII，保证长序列稳定；10001 点读取约 1~2 s），并回读实际条件写入汇总/JSON。
  · 批量使用当前激活轨迹和它的属性（须为 WRITE）；不修改轨迹属性；批量结束时仪器保留最后一组的测量条件，且保持暂停状态（需实时监测请再按空格）；不会自动恢复批量前的条件。
  · 批量期间不触发“自动保存”和“稳定性记录”（避免重复/污染数据）；普通单帧的叠加轨迹会正常刷新；每组新帧会更新界面的测量条件行和中心输入框。
  · 单组保存失败（如磁盘/权限）只提示并继续；单组扫描失败记入汇总“备注”后继续下一组；若遇到连接断开/超时则结束批量并提示原因，程序随后自动重连。
  · 输出（每组数据 + 自动仪器屏幕）：CSV 两列 wavelength_nm,power_dbm（原始 nm/dBm）；PNG 曲线图；JSON 含批次号、设定条件与实际回读条件、轨迹属性、峰值、积分总功率、扫描耗时、文件名、instrument_screen 自动截屏结果；同目录另有 <同主干>_仪器屏幕.png（只此一张 PNG，随每组自动截取，每组约多 1~1.5 s）。
  · 汇总表 汇总.csv 每完成一组追加一行（utf-8-sig，可直接 Excel 打开）：序号、标签、轨迹、属性、中心/跨度/分辨率/灵敏度/点数（设定与实际）、起始/终止波长、数据点数、峰值功率/波长、积分总功率、扫描耗时、完成时间、CSV/PNG/JSON 文件名、备注（失败原因）。

九、“文件”标签页（第 15 项：仪器内存 / USB 文件管理）
------------------------------------
【自动仪器屏幕截图（第 16 项，已并入每次保存，不再单独操作）】每次保存数据时自动截取 AQ6375 仪器自身的屏幕画面（仪器面板实际显示：顶部日期时间、软键菜单、坐标/刻度、轨迹曲线、标记等，与电脑端绘图互补），用 Pillow 把仪器输出的 BMP 转成一张 `<数据文件名>_仪器屏幕.png`（无损 PNG，只保存这一张图，不再同时保留 BMP；若电脑缺 Pillow 或转换失败才退回只存原始 `<数据文件名>_仪器屏幕.bmp` 一张），放在数据所在同一文件夹；并在数据同名 .json 的 instrument_screen 字段记录结果、文件名、截取时刻与失败原因。工具栏/界面上不再单独列“截取仪器屏幕”按钮。
  · 触发范围：手动保存快照（Ctrl+S）、自动保存（snapshots\auto\）、批量扫描每组（batch_...\）、温控联动每个采集点（temp_...\）。每次保存只取一次仪器屏幕、只写一张图；保存数据成功后才截取；截取失败不会影响 CSV/PNG/JSON 数据，只在同名 JSON 和提示里记录失败原因。
  · 命名示例：手动快照 `样品A_450C.csv` → 同目录 `样品A_450C_仪器屏幕.png`；批量 `001_标签_TRA.csv` → `001_标签_TRA_仪器屏幕.png`；温控 `001_段2_保温_450C.csv` → `001_段2_保温_450C_仪器屏幕.png`；自动快照同理。若同名 PNG 已存在自动加 `_2`。
  · 流程：① :MMEMory:STORe:GRAPhics COLor,BMP,"AQSHOT_时间戳",INT（文件名不要带 .BMP，仪器会自动追加；实测带 .BMP 会变成 .BMP.BMP）。② 轮询 :MMEMory:CATalog? 等文件出现（最多 8 s）。③ :MMEMory:DATA? 用 IEEE 定长块读取原始 BMP 数据。④ 在内存中把 BMP 转成 PNG 并只写这一张 PNG；⑤ :MMEMory:DELete 删除仪器上的临时 AQSHOT 文件并复查目录。
  · 时机：手动/自动/温控在界面保存数据后向后台排队截屏（若正在实时扫描，会等当前/下一帧扫描结束后执行，通常约 1 秒完成）；保存完成的提示卡先显示“仪器屏幕自动截取中…”，完成后会再显示“✓ 快照与仪器屏幕已全部保存”并回填 JSON（失败则弹琥珀/红色说明）。批量每组扫描完成后在后台同步截屏（进度阶段显示“截取屏幕”，每组约增加 1~1.5 s）。
  · JSON 的 instrument_screen 字段：status = pending（截取中）/ saved（已保存）/ failed（失败）；ok；file（实际文件名，正常为 `<主干>_仪器屏幕.png`，无 Pillow 回退时为 `.bmp`）；captured_at 截取时刻；error/warn（失败或 PNG 转换警告）；note 说明。若截屏尚未完成就关闭程序，该字段可能停留在 pending，但已保存的数据文件不受影响。（旧版本保存的 JSON 里可能还有 bmp/png 两个字段。）
  · 限制与现象：截图保存的是仪器当前实际画面（面板正开着菜单就会截到菜单画面）；仪器只支持 BMP/TIFF 屏幕输出，PNG 由电脑转换；若电脑缺 Pillow 则退回只保留一张 BMP 并写 warn。截图前检查仪器内部存储可用空间（:MMEMory:CATalog? 可用空间单位 KB，低于 256 KB 会跳过并记录失败）。截取期间电脑端界面仍可操作（后台执行）。

【文件管理（第 15 项）】浏览 AQ6375 内部存储器（INT，仪器内部内存）或 USB 存储器（EXT，插在仪器 USB 口的 FAT32 U 盘）里的文件，并把选中的文件批量下载到电脑。只读操作：不删除、不改名、不上传，避免误改仪器上的数据或影响实验。
【存储器】下拉框切换“内部内存 INT / USB 存储器 EXT”，切换或点“刷新列表”都会读取所选存储器的文件列表。读取流程：:MMEMory:CDRive INTernal|EXTernal 切换 → 查询 :MMEMory:CDRive? 确认 → :MMEMory:CDIRectory? 读目录 → :MMEMory:CATalog? 读列表 → 最后自动切回内部存储器（INT）作为默认当前盘，避免影响其它操作。
  · 内部内存（INT）：本机实测可正常列出全部文件与剩余空间；列表来自仪器当前目录（INT:\ 根目录）。
  · USB（EXT）：需要仪器上插有 FAT32 格式 U 盘。若未检测到，:MMEMory:CDRive EXT 不会生效（仍为 INT），界面会在列表区提示“未检测到外部 USB 存储”，不会报错崩溃。
  · 列表上方信息：驱动器 · 显示数/总数 · 剩余空间（由 :MMEMory:CATalog? 返回的第 1 个值换算）；下方“仪器目录”显示 :MMEMory:CDIRectory? 的返回。
【文件列表】显示仪器返回的文件名与类型（按扩展名 CSV/BMP/其他自动标注）。单击选中，Ctrl/Shift 可多选；双击可下载选中的文件。文件名保留仪器上的原始字符（包括个别名字的前后空格），下载到本地时会把 Windows 不允许的字符（< > : " | ? * 及控制字符）替换成下划线，并去掉首尾空格。
【显示筛选】“显示”下拉框可选 全部 / CSV / BMP / 其他，只影响列表显示和“下载全部”的范围，不改变仪器上的文件，也不额外占用通信。
【下载选中 / 下载全部】“下载选中”下载列表里选中的文件；“下载全部”下载当前列表里显示的全部文件（例如筛选 CSV 后点“下载全部”就只下所有 CSV）。下载由后台线程逐个执行：
  · 对每个文件发送 :MMEMory:DATA? "文件名",INT（或 EXT）；仪器返回 IEEE-488.2 定长块：`#<n><n位长度><数据>`（本机实测如 `#54041975...` 即 5 位长度 40419 字节，后面可能跟 CRLF）。程序从底层 socket 按长度精确读取原始字节，不用高层 read（避免内容里的 CRLF 被当成结束符截断），原样写入本地文件，CSV/BMP 内容不会被改动。
  · 本地保存目录：当前数据根目录下的 instrument_files\INT\ 或 instrument_files\EXT\（默认在程序目录，自动创建）。若本地已有同名文件，不覆盖，自动改名为 原名_2.后缀、_3...
  · 单个文件上限约 1 MB（横河官方说明 :MMEMory:DATA? 最大 1 MB）；不存在或超限时仪器不返回数据，约 15 s 后按超时处理并把仪器错误码写进日志（错误码 123 通常表示文件不存在），不影响继续下载其它文件。
  · 进度与日志：状态行显示“正在下载 i/N：文件名 → 目录”；下方文本框逐条记录成功（原文件名 → 本地文件名、大小）或失败原因，结束汇总成功/失败数量。下载期间“下载/刷新”按钮暂时禁用，完成或中止后恢复。
  · 若正在实时刷新或单次扫描，文件列表/下载指令会在当前这一帧扫描结束后执行；批量扫描运行期间不能刷新/下载（先结束批量）。下载本身不改变仪器测量条件、轨迹、显示或 :FORMat:DATA。
【打开文件夹】在资源管理器中打开 instrument_files\ 下载目录（不存在会自动创建）。
【限制】本型号/固件未提供可靠的上传（电脑 → 仪器）与删除命令，故本页只做浏览与下载；如需删除或上传请在仪器面板 FILE 菜单操作。文件列表最多显示仪器返回的全部条目（本机实测 73 个），暂不支持子目录切换。

十、“温控”标签页（第 17 项：马弗炉程序联动）
------------------------------------
【适用场景】马弗炉/管式炉等外设没有通信接口，但可以在自己的程序控温器里设定温度程序（升温—保温—降温曲线）。做温度实验时，希望每个“保温段”中间自动采集一张光谱。因为没有温度读数反馈，本页是“按炉子程序的时间线到点触发”：用电脑时钟推算每个采集点的时刻，到点自动执行一次单次扫描并保存当前轨迹的光谱。时间精度取决于电脑时钟和炉子程序是否准点，与炉内实际温度无关（温度以炉子控制为准）。
【炉子程序怎么写】照说明书表格“输入数据”列从上到下只填数字即可，顺序固定为 SP1, T1, SP2, T2, ...（SP=折点温度℃，T=该行/该段运行时间分钟）：
  · 推荐写法（每行两个数：折点温度、时间；与说明书表格一一对应，不用写 SP/T 提示符）：
      0 45.0／450 20.0／450 65.0／1100 30.0／1100 60.0／500 -121（实际每行一对，共 6 行）
    也可每行只填一个数，或全部用空格/逗号隔开、全写一行；程序都按 SP1,T1,SP2,T2,... 顺序读取，数字总数须为偶数；
  · 兼容写法（带提示符，顺序任意，可直接粘贴说明书表格文字）：SP1=0  T1=45.0  SP2=450  T2=20.0 ...；数字后的“(45分钟)”“℃”等注释、全角标点会被忽略；
  · 含义：第 i 段 = 从 SP_i 温度按 T_i 分钟运行到 SP_{i+1}（T 单位为分钟）；SP_i 与 SP_{i+1} 相同（相差 <0.05℃）的段判为“保温段”，其余按升/降温并算出速率(℃/min)；
  · 最后一个 T 为负数（如 T6=-121）是程控器的“结束码”（运行结束返回第一段并 STOP、自然降温），不计入段时长；不要给中间段的 T 填负数；
  · 例（说明书示例，只填数字）：0 45／450 20／450 65／1100 30／1100 60／500 -121 → 5 段：1段 0→450℃/45min 升温；2段 450→450℃/20min 保温；3段 450→1100℃/65min 升温；4段 1100→1100℃/30min 保温；5段 1100→500℃/60min 降温；总时长 220 min，保温段为第 2、4 段，其中点为启动后第 55.0 min（45+20/2）与第 145.0 min（130+30/2）。
【解析程序 / 填入示例 / 清空】点“解析程序”校验并解析编辑框：显示总段数、保温段数、总时长；下方为每一段生成勾选框（默认勾选全部保温段，也可勾选升温/降温段）。有错会逐条列出原因（如数字个数不成对、缺少折点或时间、T≤0、T 超出折点数、温度超范围等）且不生成计划；改完需重新点“解析程序”。“填入示例”填入上面数字版说明书示例并解析；“清空”清空程序与计划。
【段内取点位置 %】在选中的每一段内按段时长的百分比确定采集时刻：50=段中点（默认，用于保温段最合适）；1~99 有效。例如 50 表示保温段进行到一半时触发扫描；改成 80 则在该段 80% 处采集。改完按回车或点“解析程序”刷新计划。
【启动时刻 (HH:MM:SS)】炉子实际启动的时间（HH:MM:SS 或 HH:MM）。留空 = 以点“开始联动”的时刻作为炉子启动时刻（适合“先按炉子启动，马上回来点开始联动”，几秒~几十秒的误差相对几十分钟的保温可忽略；要更准就直接填你按下启动键的时刻）。填未来时刻：程序先处于“等待炉子启动时刻”，到点后才开始按计划触发；填今天已过去的时刻：按“已运行时长”计算，若按程序总时长算今天该时刻早已结束，则自动按明天该时刻计划并在界面/日志说明。
【开始联动】先校验：炉子程序有效、至少勾选 1 段、取点位置 1~99、当前激活轨迹属性不能是 FIX（冻结轨迹不随扫描更新，会被拒绝并提示，请先在工具栏手动设 WRITE）、仪器已连接。通过后创建输出目录 snapshots\temp_日期_时间\，写入 程序段.csv（所有段的起止温度/类型/时长/速率/起止时刻/是否采集/取点时刻）与 采集记录.csv（计划表），并开始计时。若开始实时监测也开着：不会一直暂停；到采集点时会临时暂停实时（避免下一帧提前/延后），触发一次单次扫描并在收到该帧后立刻保存、随后自动恢复实时。若实时本来没开：到点直接请求一次单次扫描。
【到点触发与保存】判断顺序（GUI 每 80 ms 轮询一次）：到某个采集点的计划时刻 → 检查该点所在程序段是否已结束：未结束（到点或小幅延迟但仍在同一段内）立即触发；已结束则标“跳过：所在段已结束”（例如电脑休眠、联动开始太晚，错过了整段）。触发时记下“实际触发时刻”和“触发偏差”；等待后台线程完成这次扫描（最长 200 s），收到新的扫描帧后保存：
  · 单点文件（按采集序号命名）：001_段2_保温_450C.csv（两列 wavelength_nm, power_dbm，原始数据）、同名 .png（深色曲线图，标题含序号/段号/类型/设定温度、计划时刻、实际触发时刻与偏差、扫描耗时和峰值）、同名 .json（schema aq6375_monitor.templink/1：炉子程序原文、启动时刻、全部段、该点段号/类型/起止温度/段时长/取点位置/计划分钟/计划时刻/实际触发时刻/偏差/扫描完成时刻、仪器型号/IP/端口、测量条件、轨迹与属性、数据范围、峰值、积分总功率、扫描耗时、三个文件名、instrument_screen 自动截屏结果）；同目录另有 001_段2_保温_450C_仪器屏幕.png（只此一张 PNG），保存该点数据时自动截取，完成后回填 JSON 并在温控运行日志追加一行；
  · 采集记录.csv 在开始时预写好每个采集点（序号、段号、类型、设定温度、段起止分钟、取点位置、计划取点分钟、计划时刻），之后每次触发/完成/失败/跳过/停止都会整体刷新状态与结果列（实际触发时刻、扫描完成时刻、触发偏差_s、完成偏差_s、状态、轨迹、属性、实际中心/跨度/分辨率/灵敏度/点数、峰值功率/波长、积分总功率、扫描耗时_s、CSV/PNG/JSON 文件名、备注），可直接 Excel 打开；
  · 同时往 snapshots\测量日志.csv 追加一行（类型为“温控#序号(段N保温450C)”）。
【进度显示】进度条=已运行时间/程序总时长；状态文本实时显示：已运行 min/总 min、按程序当前处于第几段（类型、起止温度、按线性插值估算的温度，标注“非实测”）、下次采集点的序号/段/设定温度/程序分钟/时钟时刻/倒计时；正在采集时显示“采集中：等待扫描完成”；有完成/失败/跳过时显示“已保存 x/y”。计划表每行显示 #、段、程序段条件、取点min、计划时刻、状态（计划/待执行/采集中/已保存/跳过/失败/已停止/已取消）。
【停止联动】手动停止：未到点的采集点标“已取消”；若此刻正在等待某一帧扫描，该点标“已停止”（这一帧若随后仍完成，只显示在主图，不保存——但若开着自动保存它可能按普通帧处理）；已保存的点保留；采集记录.csv 更新状态；若采集前在实时监测会自动恢复。停止后可修改程序/重新开始。
【其他规则与限制】
  · 本联动与“批量扫描”互斥：温控运行中不能开始批量；批量运行中不能开始温控。温控运行期间仍可正常使用“文件”（刷新/下载/截屏）和显示类操作；这些操作若恰逢采集点，最多让该次触发/保存顺延一两秒，偏差会记录在 采集记录.csv。截图/文件下载本身不改变测量条件和轨迹。
  · 温控采集帧不触发“自动保存”（避免重复三件套），但会照常计入“稳定性记录”（若开着）。若想实验全程连续记录，可另行开启稳定性记录或实时监测。
  · 联动期间每帧仍会刷新主图，因此你可以在电脑上实时看到当前光谱；采集完成会自动切到刚保存的那一帧。
  · 修改/清空/解析程序在联动运行中被禁止（按钮与输入框临时禁用），需先停止联动。
  · 单点失败（FIX 属性、等待扫描超时 200 s、保存失败等）会记入状态/备注/日志并继续后续采集点（例如 FIX 中途改回 WRITE 后后面的点可成功）。
  · 时间基准是电脑时钟：请确保电脑时间准确、实验期间不休眠/不锁屏睡眠；电脑睡眠会错过所在段已结束的采集点（状态显示“跳过”）。本功能不读取炉子温度，不保证炉内实际温度与程序曲线一致（如炉子自身超调/滞后），只是按程序时间线安排采集。
  · 勾选升温/降温段也会按同一“取点位置 %”在段内时刻采集（此时设定温度取该段终点温度标注，实际温度在变化，仅供参考）。

十一、输出文件（默认都在程序目录下；若已自定义保存位置，则都在所选根目录下，相对结构不变）
------------------------------------
（下面 snapshots\... 与 instrument_files\... 均相对数据根目录：默认=程序目录，自定义=所选文件夹）
snapshots\aq6375_日期_时间_轨迹.csv    两列原始数据 wavelength_nm, power_dbm（手动 Ctrl+S）
  · 若工具栏“文件名”框填了自定义名称（如 样品A），则为 snapshots\样品A.csv/.png/.json；同名自动加 _2/_3；留空保持上面的自动命名
snapshots\aq6375_日期_时间_轨迹.png    当前绘图（含标题、峰值标注、图例、标记、线标记、当前单位/平滑/差值；缩放状态也会反映）
snapshots\aq6375_日期_时间_轨迹.json   元数据+备注+instrument_screen（自动截屏结果；files 字段记录实际三个文件名）+fft（随快照保存的 FFT 参数/文件/最强峰；未勾选 FFT 时为 {"enabled": false}）
snapshots\aq6375_日期_时间_轨迹_FFT.csv/.png   勾选“启用实时 FFT”时随快照保存的 FFT 数据（全部频点）与 FFT 图（与光谱同目录同主干）
snapshots\aq6375_日期_时间_轨迹_FFT_多通道.csv/.png   勾选多通道“对比通道”时随快照保存的长表（每通道每频点一行）与叠加图
snapshots\aq6375_日期_时间_轨迹_仪器屏幕.png   保存数据时自动截取的仪器屏幕（只存这一张 PNG；无 Pillow 时退回单张 .bmp）
snapshots\auto\...                     自动保存的三件套 + 同名 _仪器屏幕.png（文件名加 _2/_3 防重名）；勾选 FFT 时同样带 _FFT.csv/.png 与 _FFT_多通道.csv/.png
snapshots\batch_日期_时间\             批量扫描输出目录：001_标签_轨迹.csv/.png/.json + _仪器屏幕.png、002_...、汇总.csv
snapshots\screens\...（旧版手动截图遗留，自动截图不再写这里）   现在每次保存数据会在数据同一文件夹自动生成 <数据文件名>_仪器屏幕.png
snapshots\temp_日期_时间\               温控联动输出目录：001_段2_保温_450C.csv/.png/.json + _仪器屏幕.png、002_...、程序段.csv、采集记录.csv
snapshots\analysis\analysis_时间_类别.csv   仪器分析结果（类别、时间、轨迹、各字段、原始数值）
snapshots\analysis\soft_<模式>_时间_轨迹.csv  软件端分析结果（谱宽/总览、峰分析、SMSR；含条件参数与结果，“分析”页“导出 CSV”）
snapshots\analysis\fft_时间_轨迹.csv/.png   FFT 独立导出（全部频点：频率、周期、OPD、幅度 mW/dBm、相对峰值 dB）与当前设置的 FFT 曲线图（“FFT”页“导出 CSV+PNG”）；随快照保存的 FFT 在快照同目录 <主干>_FFT.csv/.png
snapshots\analysis\fft_multi_时间.csv/.png  多通道 FFT 对比独立导出：长表（每通道每频点一行，含 trace/attr/time/条件/幅度）+ 叠加曲线图（“FFT”页“导出对比 CSV+PNG”）；随快照保存的在 <主干>_FFT_多通道.csv/.png
snapshots\stability_时间.csv           稳定性时间序列
snapshots\测量日志.csv                 所有手动/自动快照的汇总：时间、类型、轨迹、属性、起始/终止波长、点数、峰值功率、峰值波长、积分总功率、文件路径
instrument_files\INT\... / EXT\...     从仪器内部内存 / USB 下载的原始文件（同名自动加 _2/_3）

十二、快捷键与鼠标
------------------------------------
空格 = 开始/暂停实时（输入框内输入时不触发）    F5 = 单次扫描    Ctrl+S = 保存快照    F1 = 功能说明
左键点击图表 = 放置“点图放置”下拉框选中的对象（M0/M1/M2 或 线标记 L1/L2）。
注意中文输入法开启时单键可能被输入法截获，所以保存请用 Ctrl+S 或按钮。

十三、注意事项与常见现象
------------------------------------
· -210 dBm：仪器给个别无效/超量程采样点的标记值；曲线尖刺即来源于此，峰值与积分计算已忽略 <=-200 的点。
· 仪器端分析与标记只对 WRITE 轨迹生效；FIX 轨迹只读冻结数据，界面会黄色提示。
· 同一时间只能有一个客户端连接；如果连接报“OPEN 握手异常/被拒绝”，先关掉其它脚本或 Viewer。
· 显示单位（THz/cm⁻¹/W/dBm/nm）是电脑端换算，仪器面板与保存数据不会改变；要改仪器显示请操作仪器或使用 Y 轴控制（dBm/对数刻度）。
· 二进制取数失败会自动回退 ASCII，不影响数据正确性；若一直显示已回退，可取消勾选直接使用 ASCII。
· 连续运行中仪器处于 REMOTE（面板锁住）正常；关闭窗口或退出程序会自动 CLOSE 解锁。
"""
HELP_TEXT = HELP_TEXT.replace("@@ANALYSIS_LIST@@", _ANALYSIS_HELP)


# =====================================
# 后台线程：独占仪器连接，负责扫描、读数、下发指令
# =====================================
class _ReconnectNow(Exception):
    """界面切换了仪器 IP/端口：主动结束当前会话并用新地址重连。"""


class AQ6375Worker(threading.Thread):
    def __init__(self, ip=DEFAULT_IP, port=DEFAULT_PORT, user="anonymous", password="anonymous"):
        super().__init__(daemon=True, name="aq6375-worker")
        self.ip, self.port, self.user, self.password = ip, port, user, password
        self.stop_evt = threading.Event()
        self.cmd_q: "queue.Queue[tuple]" = queue.Queue()
        self.lock = threading.Lock()
        self.latest = None            # (seq, time_str, trace, attr, x[nm], y[dBm], elapsed_s)
        self.seq = 0
        self.status = (f"正在连接 {ip}:{port} ...", "warn")
        self.device = None            # {"idn", "ip", "port", "active_trace", "trace_attr", "center", ...}
        self.trace_attr = ""
        self.want_live = False
        # 多轨迹叠加
        self.overlay_set = set()
        self.overlays = {}            # {tr: (x[nm], y[dBm], attr)}
        self.overlay_ver = 0
        # 多通道 FFT 对比（只读 :TRACe:X?/:Y? 读取选中轨迹，不改 ACTive/属性）
        self.fft_set = set()
        self.fft_traces = {}          # {tr: {"x", "y", "attr", "time", "error"}}
        self.fft_ver = 0
        # 仪器标记
        self.markers = {"items": [], "msg": "", "time": ""}   # items: [(n, x_nm, y_dBm)]
        self.marker_ver = 0
        # 仪器分析
        self.analysis = None
        self.analysis_ver = 0
        # Y 轴
        self.yaxis = {"ok": False}
        self.yaxis_ver = 0
        # ---- 第二梯队 ----
        self.use_binary = True            # 二进制高速取数（REAL,64；失败自动回退 ASCII）
        self.binary_state = "等待首次读取"
        self.binary_ver = 0
        self._binary_fallback_note = None # 二进制失败后保留提示，重连进入 ASCII 分支时不清掉
        self.diff_cfg = None              # 曲线运算 (A, B) 或 None
        self.diff = None                  # {"a","b","x","y"}
        self.diff_ver = 0
        self.auto_center = False          # 峰值自动居中跟踪
        self.center_val = None            # 当前扫描中心 (nm)，供居中判断/界面同步
        self.center_ver = 0
        # ---- 批量扫描 ----
        self.batch_q: "queue.Queue[tuple]" = queue.Queue()   # 事件：("item"/"error"/"done", payload)
        self.batch_cancel = threading.Event()
        self.batch_progress = {"running": False, "total": 0, "done": 0, "cur": 0,
                               "label": "", "phase": "空闲"}
        # ---- 仪器文件管理（内部内存 / USB）----
        self.mmem_q: "queue.Queue[tuple]" = queue.Queue()
        self.mmem = {"ok": False, "drive": "", "dir": "", "free": 0, "count": 0,
                     "files": [], "error": "", "time": ""}
        self.mmem_ver = 0
        # ---- 仪器屏幕截图（第 16 项）----
        self.screen_q: "queue.Queue[tuple]" = queue.Queue()

    # ---- GUI 调用 ----
    def set_live(self, on: bool):
        self.want_live = bool(on)
        self.cmd_q.put(("live", bool(on)))

    def request_single(self):
        self.cmd_q.put(("single",))

    def set_target(self, ip: str, port: int):
        """切换仪器 IP/端口：立即更新目标地址，并请求后台断开旧连接后重连新地址。"""
        with self.lock:
            self.ip, self.port = str(ip), int(port)
        self.cmd_q.put(("ipcfg", (str(ip), int(port))))

    def set_trace(self, tr: str):
        self.cmd_q.put(("trace", tr))

    def set_attr(self, attr: str):
        self.cmd_q.put(("attr", attr))

    def apply(self, params):
        self.cmd_q.put(("apply", params))

    def set_overlays(self, traces):
        self.cmd_q.put(("overlay", set(t for t in traces if t in TRACES)))

    def set_fft_traces(self, traces, grab=True):
        """设置多通道 FFT 对比的通道集合，并（默认）立即读取一次各通道当前数据。"""
        self.cmd_q.put(("fft", {"op": "set",
                                "traces": [t for t in (traces or []) if t in TRACES],
                                "grab": bool(grab)}))

    def fft_grab(self, traces=None):
        """重新读取多通道 FFT 选中通道的当前数据（traces=None 用已设置的集合）。"""
        payload = {"op": "grab"}
        if traces is not None:
            payload["traces"] = [t for t in traces if t in TRACES]
        self.cmd_q.put(("fft", payload))

    def marker_cmd(self, op: str, **kw):
        payload = {"op": op}
        payload.update(kw)
        self.cmd_q.put(("marker", payload))

    def analyze(self, cat: str):
        self.cmd_q.put(("analysis", cat))

    def set_auto_analysis(self, cat):
        self.cmd_q.put(("auto_analysis", cat))

    def set_yaxis(self, ref: float, pdiv: float, rpos: int):
        self.cmd_q.put(("yaxis", {"ref": float(ref), "pdiv": float(pdiv), "rpos": int(rpos)}))

    def set_binary(self, on: bool):
        self.cmd_q.put(("binary", bool(on)))

    def set_diff(self, a, b):
        self.cmd_q.put(("diff", (a, b)))

    def set_auto_center(self, on: bool):
        self.cmd_q.put(("auto_center", bool(on)))

    def center_on(self, wl_nm: float):
        self.cmd_q.put(("center_on", float(wl_nm)))

    def batch_start(self, jobs):
        self.cmd_q.put(("batch", list(jobs)))

    def batch_stop(self):
        self.batch_cancel.set()

    def mmem_list(self, drive="INT"):
        self.cmd_q.put(("mmem", {"op": "list", "drive": str(drive).upper()}))

    def mmem_download(self, drive, names, folder):
        self.cmd_q.put(("mmem", {"op": "download", "drive": str(drive).upper(),
                                 "files": list(names), "folder": str(folder)}))

    def screen_capture(self, out_dir, stem=None, tag=None):
        """自动随数据保存截取仪器屏幕：写 out_dir\\<stem>.png（只存一张图）；tag 原样带回界面用于回填 JSON/提示。"""
        self.cmd_q.put(("screen", {"out_dir": str(out_dir), "stem": stem, "tag": tag}))

    def stop(self):
        self.stop_evt.set()

    # ---- 内部工具 ----
    def _set_status(self, text, kind="info"):
        with self.lock:
            self.status = (text, kind)

    def _publish(self, trace, attr, x, y, elapsed):
        with self.lock:
            self.seq += 1
            self.latest = (self.seq, time.strftime("%H:%M:%S"), trace, attr, x, y, elapsed)

    def _set_binary_state(self, text: str):
        with self.lock:
            self.binary_state = text
            self.binary_ver += 1

    def _update_center(self, value: float):
        with self.lock:
            self.center_val = float(value)
            self.center_ver += 1
            if isinstance(self.device, dict) and self.device:
                info = dict(self.device)
                info["center"] = float(value)
                self.device = info

    def _batch_progress_set(self, running: bool, total: int, done: int, cur: int, label: str, phase: str):
        with self.lock:
            self.batch_progress = {"running": bool(running), "total": int(total), "done": int(done),
                                   "cur": int(cur), "label": label or "", "phase": phase}

    def _batch_refuse(self, msg: str):
        """拒绝/立即结束批量任务：通知界面结束并还原状态。"""
        self._set_status(msg, "warn")
        self._batch_progress_set(False, 0, 0, 0, "", msg)
        self.batch_q.put(("done", {"aborted": True, "total": 0, "completed": 0, "error": msg}))

    # ---- 第二梯队：二进制高速取数 / 曲线运算 / 峰值居中 ----
    @staticmethod
    def _query_binary(inst, cmd: str, timeout_s: float = 8.0):
        """通过 pyvisa-py 底层 socket 直接读 IEEE-488.2 定长块（AQ637x REAL,64 为小端 double）。

        不使用 pyvisa 高层读取，因为本连接启用了 '\r\n' 结束符，二进制数据里的 0x0A 会被当成结束符截断。
        """
        sess = inst.visalib.sessions[inst.session]
        sock = sess.interface
        pre = bytearray(getattr(sess, "_pending_buffer", b"") or b"")
        try:
            sess._pending_buffer.clear()
        except Exception:
            pass
        if pre.strip(b"\r\n"):
            raise RuntimeError(f"读取前 socket 有残留数据 {bytes(pre[:16])!r}")
        inst.write(cmd)
        deadline = time.time() + timeout_s

        def recv_exact(n: int) -> bytes:
            out = bytearray()
            while len(out) < n:
                rem = deadline - time.time()
                if rem <= 0:
                    raise TimeoutError("二进制块读取超时")
                r, _, _ = select.select([sock], [], [], rem)
                if not r:
                    raise TimeoutError("二进制块读取超时")
                chunk = sock.recv(n - len(out))
                if not chunk:
                    raise ConnectionError("仪器连接已断开")
                out.extend(chunk)
            return bytes(out)

        head = recv_exact(2)
        if head[:1] != b"#":
            raise ValueError(f"返回不是 IEEE 块头: {head!r}")
        try:
            nd = int(head[1:2].decode("ascii"))
        except Exception as e:  # noqa: BLE001
            raise ValueError(f"IEEE 块头非法: {head!r}") from e
        if nd <= 0:
            raise ValueError("不支持不定长 IEEE 块 (#0)")
        try:
            length = int(recv_exact(nd).decode("ascii"))
        except Exception as e:  # noqa: BLE001
            raise ValueError(f"IEEE 块长度字段非法: {e}") from e
        if length <= 0 or length % 8 != 0:
            raise ValueError(f"二进制块长度非法: {length}")
        payload = recv_exact(length)
        # 丢弃块后的尾随结束符（例如 \r\n），避免污染下一条 ASCII 查询
        idle_until = time.time() + 0.12
        while time.time() < idle_until:
            r, _, _ = select.select([sock], [], [], max(0.0, idle_until - time.time()))
            if not r:
                break
            try:
                extra = sock.recv(64)
            except Exception:
                break
            if not extra:
                break
        return list(struct.unpack(f"<{length // 8}d", payload))

    def _read_xy_binary(self, inst, trace: str):
        """临时切到 REAL,64 读 X/Y，再切回 ASCII；返回 (x[nm], y[dBm])。"""
        try:
            inst.write(":FORMat:DATA REAL,64")
            time.sleep(0.03)
            y = self._query_binary(inst, f":TRACe:Y? {trace}")
            x = self._query_binary(inst, f":TRACe:X? {trace}")
        finally:
            try:
                inst.write(":FORMat:DATA ASCii")
            except Exception:
                pass
        if x and max(x) < 1e-2:
            x = [v * 1e9 for v in x]
        n = min(len(x), len(y))
        if n == 0:
            raise ValueError("二进制读取返回空数据")
        return x[:n], y[:n]

    # ---- 第 15 项：仪器内存 / USB 文件管理（MMEMory）----
    @staticmethod
    def _parse_catalog(resp: str):
        """解析 :MMEMory:CATalog? 返回：<可用字节>,<文件数>,<文件名1>,<文件名2>,..."""
        txt = (resp or "").strip()
        # 个别固件可能用 IEEE 块包裹，这里做兼容
        if txt.startswith("#") and len(txt) > 2 and txt[1].isdigit():
            nd = int(txt[1])
            try:
                length = int(txt[2:2 + nd])
                txt = txt[2 + nd:2 + nd + length]
            except Exception:
                pass
        parts = txt.split(",")
        free = 0
        count = 0
        files = []
        if len(parts) >= 2:
            try:
                free = int(float(parts[0].strip()))
            except Exception:
                free = 0
            try:
                count = int(float(parts[1].strip()))
            except Exception:
                count = max(0, len(parts) - 2)
            # 文件名保留原样（可能有前导/尾随空格，查询时必须用原名），仅去掉 \r\n
            files = [p.strip("\r\n") for p in parts[2:]]
            files = [f for f in files if f.strip() != ""]
        return free, count, files

    @staticmethod
    def _instr_error(inst) -> str:
        """读取仪器错误队列（短超时），用于给失败的文件下载补充错误码。"""
        try:
            old = inst.timeout
            inst.timeout = 2500
            try:
                return inst.query(":SYSTem:ERRor?").strip()
            finally:
                inst.timeout = old
        except Exception:
            try:
                inst.clear()
            except Exception:
                pass
            return ""

    @staticmethod
    def _query_block_raw(inst, cmd: str, timeout_s: float = 15.0) -> bytes:
        """发送查询并从底层 socket 按 IEEE-488.2 定长块读取任意二进制内容（文件下载）。

        块格式实测为 #<n><n位长度><数据>（AQ6375 固件 02.03，例如 #540419...），
        之后可能跟 CRLF；payload 原样返回（仪器上的 CSV/BMP 文件字节）。
        文件不存在时仪器不返回任何字节（错误码 123），这里抛 TimeoutError。
        """
        sess = inst.visalib.sessions[inst.session]
        sock = sess.interface
        pre = bytearray(getattr(sess, "_pending_buffer", b"") or b"")
        try:
            sess._pending_buffer.clear()
        except Exception:
            pass
        if pre.strip(b"\r\n"):
            raise ConnectionError(f"读取前 socket 有残留数据 {bytes(pre[:16])!r}")
        inst.write(cmd)
        deadline = time.time() + timeout_s

        def recv_exact(n: int) -> bytes:
            out = bytearray()
            while len(out) < n:
                rem = deadline - time.time()
                if rem <= 0:
                    raise TimeoutError("文件数据块读取超时（文件可能不存在或超过 1 MB 限制）")
                r, _, _ = select.select([sock], [], [], rem)
                if not r:
                    raise TimeoutError("文件数据块读取超时（文件可能不存在或超过 1 MB 限制）")
                chunk = sock.recv(n - len(out))
                if not chunk:
                    raise ConnectionError("仪器连接已断开")
                out.extend(chunk)
            return bytes(out)

        head = recv_exact(2)
        if head[:1] != b"#":
            raise ValueError(f"返回不是 IEEE 块头: {head!r}")
        try:
            nd = int(head[1:2].decode("ascii"))
        except Exception as e:  # noqa: BLE001
            raise ValueError(f"IEEE 块头非法: {head!r}") from e
        if nd <= 0:
            raise ValueError("不支持不定长块 (#0)")
        try:
            length = int(recv_exact(nd).decode("ascii"))
        except Exception as e:  # noqa: BLE001
            raise ValueError(f"块长度字段非法: {e}") from e
        if length <= 0 or length > 64 * 1024 * 1024:
            raise ValueError(f"文件块长度异常: {length}")
        payload = recv_exact(length)
        # 丢弃块后的 CRLF 尾随符，避免污染下一条查询
        idle_until = time.time() + 0.08
        while time.time() < idle_until:
            r, _, _ = select.select([sock], [], [], max(0.0, idle_until - time.time()))
            if not r:
                break
            try:
                extra = sock.recv(64)
            except Exception:
                break
            if not extra:
                break
        return payload

    def _do_mmem(self, inst, payload: dict):
        op = payload.get("op")
        drive = "EXT" if str(payload.get("drive", "INT")).upper().startswith("EXT") else "INT"
        if op == "list":
            res = {"ok": False, "drive": drive, "dir": "", "free": 0, "count": 0,
                   "files": [], "error": "", "time": time.strftime("%H:%M:%S")}
            try:
                inst.write(f":MMEMory:CDRive {'EXTernal' if drive == 'EXT' else 'INTernal'}")
                time.sleep(0.3)
                cur = inst.query(":MMEMory:CDRive?").strip().upper()
                if drive == "EXT" and not cur.startswith("EXT"):
                    raise RuntimeError("未检测到外部 USB 存储（请确认已插入 FAT32 U 盘）；当前驱动器仍为 " + (cur or "未知"))
                if drive == "INT" and not cur.startswith("INT"):
                    raise RuntimeError(f"无法切换到内部存储器（当前驱动器 {cur or '未知'}）")
                try:
                    cdir = inst.query(":MMEMory:CDIRectory?").strip()
                except Exception:
                    cdir = ""
                cat = inst.query(":MMEMory:CATalog?")
                free, count, files = self._parse_catalog(cat)
                res.update({"ok": True, "dir": cdir, "free": free, "count": count, "files": files})
            except Exception as e:  # noqa: BLE001
                res["error"] = f"{type(e).__name__}: {e}"
            finally:
                try:
                    inst.write(":MMEMory:CDRive INTernal")
                    time.sleep(0.15)
                except Exception:
                    pass
            with self.lock:
                self.mmem = res
                self.mmem_ver += 1
            return

        if op == "download":
            names = [str(n) for n in (payload.get("files") or [])]
            folder = Path(payload.get("folder", "."))
            total = len(names)
            ok_n = 0
            err_n = 0
            fatal = None
            try:
                folder.mkdir(parents=True, exist_ok=True)
            except Exception as e:  # noqa: BLE001
                self.mmem_q.put(("start", {"total": total, "folder": str(folder), "drive": drive}))
                self.mmem_q.put(("done", {"ok": 0, "err": total, "done": 0, "total": total,
                                          "folder": str(folder), "drive": drive, "aborted": True,
                                          "error": f"无法创建下载目录：{e}"}))
                return
            self.mmem_q.put(("start", {"total": total, "folder": str(folder), "drive": drive}))
            for i, name in enumerate(names, 1):
                self.mmem_q.put(("progress", {"i": i, "total": total, "name": name, "drive": drive}))
                if any(ch in name for ch in '"\\/\r\n'):
                    err_n += 1
                    self.mmem_q.put(("item", {"i": i, "total": total, "name": name, "ok": False,
                                              "error": "文件名含不支持的字符", "folder": str(folder)}))
                    continue
                try:
                    data = self._query_block_raw(inst, f':MMEMory:DATA? "{name}",{drive}', timeout_s=15.0)
                except Exception as e:  # noqa: BLE001
                    err_txt = f"{type(e).__name__}: {e}"
                    if isinstance(e, TimeoutError):
                        code = self._instr_error(inst)
                        if code and code not in ("0", "+0", " 0"):
                            err_txt += f"（仪器错误码 {code}，123 通常表示文件不存在）"
                    err_n += 1
                    self.mmem_q.put(("item", {"i": i, "total": total, "name": name, "ok": False,
                                              "error": err_txt, "folder": str(folder)}))
                    if isinstance(e, ConnectionError) or "VisaIO" in type(e).__name__:
                        fatal = e
                        break
                    continue
                try:
                    local = folder / safe_local_filename(name)
                    if local.exists():
                        stem, suf = local.stem, local.suffix
                        k = 1
                        while local.exists():
                            k += 1
                            local = folder / f"{stem}_{k}{suf}"
                    local.write_bytes(data)
                except Exception as e:  # noqa: BLE001
                    err_n += 1
                    self.mmem_q.put(("item", {"i": i, "total": total, "name": name, "ok": False,
                                              "error": f"写入本地文件失败：{type(e).__name__}: {e}",
                                              "folder": str(folder)}))
                    continue
                ok_n += 1
                self.mmem_q.put(("item", {"i": i, "total": total, "name": name, "ok": True,
                                          "local": local.name, "size": len(data), "folder": str(folder)}))
            self.mmem_q.put(("done", {"ok": ok_n, "err": err_n, "done": ok_n + err_n, "total": total,
                                      "folder": str(folder), "drive": drive, "aborted": bool(fatal)}))
            if fatal is not None:
                raise ConnectionError(f"文件下载中断：{type(fatal).__name__}: {fatal}")

    def _capture_screen_raw(self, inst, job=None):
        """截取仪器当前屏幕为 BMP（可自动随保存数据执行）：返回 (res, fatal)。

        job 为 dict 或 None：
          · out_dir / stem: 写本地 <out_dir>\<stem>.png（只存一张 PNG；Pillow 不可用时退回存原始 .bmp 单文件），
            用于手动/自动/温控随数据保存，命名与数据同名 + _仪器屏幕；
          · return_bytes=True: 不写本地，只把原始 BMP 字节放 res["bmp_bytes"]（批量在界面线程按最终文件名校验写入）；
          · write_local 默认 = not return_bytes。
        仪器端流程：:MMEMory:STORe:GRAPhics COLor,BMP,"AQSHOT_时间戳",INT（名字不带扩展名）→ 轮询 :MMEMory:CATalog? →
        :MMEMory:DATA? 读取 IEEE 定长块 → 最后 :MMEMory:DELete 删除仪器上的临时截图。
        普通失败放进 res["error"]，连接级错误另放 fatal 由调用方决定重连。
        """
        if isinstance(job, str):
            job = {"out_dir": job}
        job = dict(job or {})
        out = Path(job.get("out_dir") or ".")
        stem = job.get("stem")
        return_bytes = bool(job.get("return_bytes"))
        write_local = bool(job.get("write_local", not return_bytes))
        res = {"ok": False, "error": "", "warn": "", "path": "", "file": "", "bmp": "", "png": "", "json": "",
               "size": 0, "time": time.strftime("%H:%M:%S"), "remote": "", "width": 0, "height": 0,
               "auto": bool(stem), "stem": str(stem or ""), "bmp_bytes": None,
               "tag": job.get("tag") if isinstance(job.get("tag"), dict) else {}}
        stamp = time.strftime("%Y%m%d_%H%M%S")
        base = f"AQSHOT_{stamp}"
        remote_name = base + ".BMP"
        created = False
        fatal = None
        try:
            # 1) 先读列表：检查重名与内部存储可用空间（:MMEMory:CATalog? 可用空间单位 KB，截图约 55 KB）
            files, free_kb = [], 0.0
            try:
                free_raw, _count, files = self._parse_catalog(inst.query(":MMEMory:CATalog?"))
                free_kb = float(free_raw) if free_raw else 0.0
            except Exception:
                files, free_kb = [], 0.0
            if free_kb and free_kb < 256:
                raise RuntimeError(f"仪器内部存储可用空间不足（剩余 {free_kb:.0f} KB，截图约需 60 KB）；请先在仪器 FILE 菜单清理文件")
            k = 1
            while any(str(f).strip().upper() == remote_name.upper() for f in files):
                k += 1
                base = f"AQSHOT_{stamp}_{k}"
                remote_name = base + ".BMP"
            # 2) 保存屏幕到内部内存：文件名不要带 .BMP 扩展名（仪器会自动追加）
            inst.write(f':MMEMory:STORe:GRAPhics COLor,BMP,"{base}",INT')
            t0 = time.time()
            while time.time() - t0 < 8.0:
                time.sleep(0.25)
                try:
                    _, _, cur_files = self._parse_catalog(inst.query(":MMEMory:CATalog?"))
                except Exception:
                    cur_files = []
                if any(str(f).strip().upper() == remote_name.upper() for f in cur_files):
                    created = True
                    break
                if time.time() - t0 > 0.8:
                    code = self._instr_error(inst)
                    if code and code not in ("0", "+0", " 0"):
                        raise RuntimeError(f"仪器生成截图失败（错误码 {code.strip()}）")
            if not created:
                code = self._instr_error(inst)
                raise RuntimeError("等待仪器生成截图超时（8 s）"
                                   + (f"，错误码 {code.strip()}" if code and code not in ("0", "+0", " 0") else ""))
            # 3) 下载原始 BMP（IEEE 定长块）
            data = self._query_block_raw(inst, f':MMEMory:DATA? "{remote_name}",INT', timeout_s=20.0)
            if not data.startswith(b"BM"):
                raise ValueError(f"下载内容不是 BMP 文件（开头 {data[:8]!r}，长度 {len(data)}）")
            res.update({"size": len(data), "remote": remote_name})
            if return_bytes:
                res["bmp_bytes"] = data
                try:
                    from PIL import Image
                    import io
                    with Image.open(io.BytesIO(data)) as im:
                        res["width"], res["height"] = im.size
                except Exception:
                    pass
                res["ok"] = True
            elif write_local:
                out.mkdir(parents=True, exist_ok=True)
                if stem:
                    sbase = safe_local_filename(str(stem), "screen")
                    if sbase.lower().endswith((".png", ".bmp")):
                        sbase = sbase[:-4]
                    sbase = sbase.rstrip(". ") or "screen"
                    fbase = sbase
                else:
                    fbase = f"osa_screen_{stamp}"
                # 每次保存只存一张仪器屏幕图（PNG）：不再同时保留 BMP 原件，避免出现两个同名截图文件
                png_path = out / f"{fbase}.png"
                k2 = 1
                while png_path.exists():
                    k2 += 1
                    png_path = out / f"{fbase}_{k2}.png"
                try:
                    from PIL import Image
                    import io
                    with Image.open(io.BytesIO(data)) as im:
                        im.load()
                        w0, h0 = im.size
                        im.save(png_path, format="PNG")
                    res.update({"width": w0, "height": h0, "file": png_path.name,
                                "png": png_path.name, "path": str(png_path)})
                except Exception as e:  # noqa: BLE001
                    # 没有 Pillow / PNG 转换失败：退回保存仪器原始 BMP（仍然只存一个文件）
                    bmp_path = png_path.with_suffix(".bmp")
                    k3 = 1
                    while bmp_path.exists():
                        k3 += 1
                        bmp_path = out / f"{png_path.stem}_{k3}.bmp"
                    bmp_path.write_bytes(data)
                    res.update({"file": bmp_path.name, "bmp": bmp_path.name, "path": str(bmp_path),
                                "warn": f"PNG 转换失败，已保留 BMP 原件：{type(e).__name__}: {e}"})
                res["ok"] = True
            else:
                res["ok"] = True
        except Exception as e:  # noqa: BLE001
            res["error"] = f"{type(e).__name__}: {e}"
            if isinstance(e, ConnectionError) or "VisaIO" in type(e).__name__:
                fatal = e
        finally:
            if created:
                try:
                    inst.write(f':MMEMory:DELete "{remote_name}",INT')
                    time.sleep(0.3)
                    try:
                        _, _, after = self._parse_catalog(inst.query(":MMEMory:CATalog?"))
                        if any(str(f).strip().upper() == remote_name.upper() for f in after):
                            res["warn"] = (res.get("warn", "") + "；" if res.get("warn") else "") + \
                                          f"仪器上的临时截图 {remote_name} 未删除，可在仪器 FILE 菜单手动删除"
                    except Exception:
                        pass
                except Exception:
                    pass
        return res, fatal

    def _do_screen(self, inst, job):
        res, fatal = self._capture_screen_raw(inst, job)
        res.pop("bmp_bytes", None)
        self.screen_q.put(("done", res))
        if fatal is not None:
            raise ConnectionError(f"截取仪器屏幕中断：{type(fatal).__name__}: {fatal}")

    @staticmethod
    def _read_trace_ascii(inst, trace: str):
        y = parse_floats(inst.query(f":TRACe:Y? {trace}"))
        x = parse_floats(inst.query(f":TRACe:X? {trace}"))
        if x and max(x) < 1e-2:
            x = [v * 1e9 for v in x]
        n = min(len(x), len(y))
        return x[:n], y[:n]

    def _refresh_diff(self, inst):
        """曲线运算 A − B（dB）：B 插值到 A 的波长网格；任一侧 -210 无效点输出 NaN 断开。"""
        cfg = self.diff_cfg
        if not cfg:
            with self.lock:
                self.diff = None
                self.diff_ver += 1
            return
        a, b = cfg
        try:
            xa, ya = self._read_trace_ascii(inst, a)
            xb, yb = self._read_trace_ascii(inst, b)
            if not xa or not xb or not ya or not yb:
                raise ValueError("参与运算的轨迹为空")
            xb_arr = np.asarray(xb, dtype=float)
            yb_arr = np.asarray(yb, dtype=float)
            if xb_arr[0] > xb_arr[-1]:
                xb_arr = xb_arr[::-1]
                yb_arr = yb_arr[::-1]
            interp = np.interp(np.asarray(xa, dtype=float), xb_arr, yb_arr)
            diff = []
            for pv, qv in zip(ya, interp):
                if pv <= -200.0 or qv <= -200.0:
                    diff.append(float("nan"))
                else:
                    diff.append(float(pv - qv))
            res = {"a": a, "b": b, "x": list(xa), "y": diff, "time": time.strftime("%H:%M:%S")}
        except Exception as e:  # noqa: BLE001
            res = {"a": a, "b": b, "x": [], "y": [], "err": f"{type(e).__name__}: {e}",
                   "time": time.strftime("%H:%M:%S")}
        with self.lock:
            self.diff = res
            self.diff_ver += 1

    def _apply_center(self, inst, wl_nm: float) -> bool:
        try:
            inst.write(f":SENSe:WAVelength:CENTer {wl_nm:.4f}nm")
            time.sleep(0.25)
            self._update_center(wl_nm)
            return True
        except Exception as e:  # noqa: BLE001
            self._set_status(f"设置扫描中心失败：{type(e).__name__}: {e}", "err")
            return False

    # ---- 主循环：断线自动重连 ----
    def run(self):
        while not self.stop_evt.is_set():
            inst = None
            try:
                self._set_status(f"正在连接 {self.ip}:{self.port} ...", "warn")
                inst = connect(self.ip, self.port, self.user, self.password, timeout_ms=20000)
                idn = inst.query("*IDN?").strip()
                trace = active_trace(inst)
                attr = self._read_attr(inst, trace)
                info = {"idn": idn, "port": self.port, "ip": self.ip,
                        "active_trace": trace, "trace_attr": attr}
                info.update(self._read_params(inst))
                self._refresh_yaxis(inst)
                with self.lock:
                    self.device = info
                    self.trace_attr = attr
                    if "center" in info:
                        self.center_val = info["center"]
                self._set_status(f"已连接 · {idn}", "ok")
                self._session(inst, trace, attr)
            except _ReconnectNow:
                if not self.stop_evt.is_set():
                    self._set_status(f"正在连接新地址 {self.ip}:{self.port} ...", "warn")
            except Exception as e:  # noqa: BLE001
                if not self.stop_evt.is_set():
                    self._set_status(f"连接异常：{type(e).__name__}: {e}（2 秒后自动重连）", "err")
                    time.sleep(2)
            finally:
                if inst is not None:
                    try:
                        inst.write("CLOSE")
                    except Exception:
                        pass
                    try:
                        inst.close()
                    except Exception:
                        pass

    def _read_params(self, inst):
        """读取当前测量条件，供界面预填（失败就跳过，不影响主功能）。"""
        info = {}

        def q(cmd):
            return inst.query(cmd).strip()

        try:
            v = float(q(":SENSe:WAVelength:CENTer?"))
            info["center"] = v * 1e9 if v < 1e-2 else v
        except Exception:
            pass
        try:
            v = float(q(":SENSe:WAVelength:SPAN?"))
            info["span"] = v * 1e9 if v < 1e-2 else v
        except Exception:
            pass
        try:
            v = float(q(":SENSe:BWIDth:RESolution?"))
            info["rbw"] = v * 1e9 if v < 1e-2 else v
        except Exception:
            pass
        try:
            info["points"] = int(float(q(":SENSe:SWEep:POINts?")))
        except Exception:
            pass
        try:
            s = q(":SENSe:SENSe?")
            info["sens"] = SENS_MAP.get(s, s.upper())
        except Exception:
            pass
        return info

    @staticmethod
    def _read_attr(inst, trace: str) -> str:
        """查询轨迹属性：0=WRITE 1=FIX 2=MAX 3=MIN 4=RAVG 5=CALC。"""
        try:
            v = inst.query(f":TRACe:ATTRibute:{trace}?").strip()
        except Exception:
            return ""
        if v in ATTR_MAP:
            return ATTR_MAP[v]
        try:
            return ATTR_MAP.get(str(int(float(v))), "")
        except ValueError:
            return v.upper()

    # ---- Y 轴 ----
    @staticmethod
    def _read_yaxis_raw(inst) -> dict:
        step = ""
        try:
            step = "RLEVel?"
            ref = float(inst.query(":DISPlay:TRACe:Y1:RLEVel?").strip())
            step = "PDIV?"
            pdiv = float(inst.query(":DISPlay:TRACe:Y1:PDIV?").strip())
            step = "RPOSition?"
            rpos = int(round(float(inst.query(":DISPlay:TRACe:Y1:RPOSition?").strip())))
            step = "DNUMber?"
            try:
                div = int(round(float(inst.query(":DISPlay:TRACe:Y:DNUMber?").strip())))
            except Exception:
                div = 8
            step = "SPACing?"
            try:
                spacing = inst.query(":DISPlay:TRACe:Y1:SPACing?").strip()
            except Exception:
                spacing = "0"
            step = "UNIT?"
            try:
                unit = inst.query(":DISPlay:TRACe:Y1:UNIT?").strip()
            except Exception:
                unit = "0"
            return {"ok": True, "ref": ref, "pdiv": pdiv, "rpos": rpos, "div": div,
                    "spacing": spacing, "unit": unit}
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "err": f"读取 Y 轴失败于 {step}: {type(e).__name__}: {e}"}

    def _refresh_yaxis(self, inst):
        d = self._read_yaxis_raw(inst)
        with self.lock:
            self.yaxis = d
            self.yaxis_ver += 1

    def _do_yaxis(self, inst, params):
        try:
            ref = float(params["ref"])
            pdiv = float(params["pdiv"])
            rpos = int(params["rpos"])
            inst.write(":DISPlay:TRACe:Y1:SPACing LOGarithmic")
            inst.write(":DISPlay:TRACe:Y1:UNIT DBM")
            inst.write(f":DISPlay:TRACe:Y1:RLEVel {ref:g}DBM")
            inst.write(f":DISPlay:TRACe:Y1:PDIV {pdiv:g}DB")
            inst.write(f":DISPlay:TRACe:Y1:RPOSition {rpos}DIV")
            time.sleep(0.25)
            d = self._read_yaxis_raw(inst)
            if d.get("ok"):
                d["msg"] = f"Y 轴已应用：参考电平 {d['ref']:.2f} dBm，{d['pdiv']:g} dB/格，参考位置 {d['rpos']}/{d['div']} 格"
            with self.lock:
                self.yaxis = d
                self.yaxis_ver += 1
        except Exception as e:  # noqa: BLE001
            with self.lock:
                self.yaxis = {"ok": False, "err": f"{type(e).__name__}: {e}"}
                self.yaxis_ver += 1

    # ---- 多轨迹叠加 ----
    def _refresh_overlays(self, inst, primary_trace):
        out = {}
        for tr in sorted(self.overlay_set):
            if tr == primary_trace:
                continue
            try:
                y = parse_floats(inst.query(f":TRACe:Y? {tr}"))
                if not y:
                    continue
                x = parse_floats(inst.query(f":TRACe:X? {tr}"))
                if x and max(x) < 1e-2:
                    x = [v * 1e9 for v in x]
                n = min(len(x), len(y))
                if n == 0:
                    continue
                a = self._read_attr(inst, tr) or ""
                out[tr] = (x[:n], y[:n], a)
            except Exception:
                continue
        with self.lock:
            self.overlays = out
            self.overlay_ver += 1

    # ---- 多通道 FFT 对比：只读读取选中轨迹当前数据 ----
    def _read_trace_bundle(self, inst, tr):
        """读取指定轨迹当前数据（:TRACe:Y?/:X? 只读查询，不切 ACTive、不改属性）。"""
        attr = self._read_attr(inst, tr) or ""
        now = time.strftime("%H:%M:%S")
        y = parse_floats(inst.query(f":TRACe:Y? {tr}"))
        if not y:
            return {"x": [], "y": [], "attr": attr, "time": now, "error": "该轨迹暂无数据"}
        x = parse_floats(inst.query(f":TRACe:X? {tr}"))
        if x and max(x) < 1e-2:
            x = [v * 1e9 for v in x]
        n = min(len(x), len(y))
        if n <= 0:
            return {"x": [], "y": [], "attr": attr, "time": now, "error": "该轨迹 X/Y 数据长度异常"}
        return {"x": list(x[:n]), "y": list(y[:n]), "attr": attr, "time": now, "error": ""}

    def _refresh_fft_traces(self, inst, skip=None):
        """读取 fft_set 中各轨迹当前数据；skip=当前主轨迹（其数据由最新帧直接提供）。

        逐个轨迹读失败只记为该项 error，不影响其它通道。
        """
        out = {}
        for tr in sorted(self.fft_set):
            if skip and tr == skip:
                continue
            try:
                out[tr] = self._read_trace_bundle(inst, tr)
            except Exception as e:  # noqa: BLE001
                out[tr] = {"x": [], "y": [], "attr": "", "time": time.strftime("%H:%M:%S"),
                           "error": f"{type(e).__name__}: {e}"}
        with self.lock:
            self.fft_traces = out
            self.fft_ver += 1

    # ---- 仪器标记 ----
    def _set_marker_msg(self, msg: str):
        with self.lock:
            cur = dict(self.markers)
            cur["msg"] = msg
            cur["time"] = time.strftime("%H:%M:%S")
            self.markers = cur
            self.marker_ver += 1

    def _read_markers(self, inst, msg: str = ""):
        items = []
        for n in (0, 1, 2):
            try:
                st = inst.query(f":CALCulate:MARKer:STATe? {n}").strip()
            except Exception:
                st = "0"
            if st != "1":
                continue
            try:
                xv = float(inst.query(f":CALCulate:MARKer:X? {n}").strip())
                yv = float(inst.query(f":CALCulate:MARKer:Y? {n}").strip())
            except Exception:
                continue
            if abs(xv) < 1e-2:
                xv *= 1e9
            items.append((n, xv, yv))
        with self.lock:
            self.markers = {"items": items, "msg": msg, "time": time.strftime("%H:%M:%S")}
            self.marker_ver += 1

    @staticmethod
    def _to_nm(v: float) -> float:
        return v * 1e9 if abs(v) < 1e-2 else v

    def _do_marker(self, inst, trace, attr, payload):
        op = payload.get("op")
        if attr == "FIX":
            self._set_marker_msg(
                f"当前轨迹 {trace} 为 FIX（冻结）：仪器端标记不生效；把“轨迹属性”改为 WRITE 或切到 WRITE 轨迹后再试")
            return

        def query_x_nm(n):
            try:
                return self._to_nm(float(inst.query(f":CALCulate:MARKer:X? {n}").strip()))
            except Exception:
                return None

        try:
            if op == "max":
                inst.write(":CALCulate:MARKer:MAXimum")
                time.sleep(0.2)
                self._read_markers(inst, "移动标记 M0 已放到最高峰")
            elif op == "min":
                inst.write(":CALCulate:MARKer:MINimum")
                time.sleep(0.2)
                self._read_markers(inst, "移动标记 M0 已放到最低谷")
            elif op == "clear":
                inst.write(":CALCulate:MARKer:AOFF")
                time.sleep(0.2)
                self._read_markers(inst, "已清除全部标记")
            elif op == "copy":
                dst = int(payload.get("dst", 1))
                st0 = inst.query(":CALCulate:MARKer:STATe? 0").strip()
                if st0 != "1":
                    self._read_markers(inst, "移动标记 M0 未放置：先点“峰搜索/谷搜索”，或在图上点一下放置 M0")
                    return
                x0 = query_x_nm(0)
                if inst.query(f":CALCulate:MARKer:STATe? {dst}").strip() != "1":
                    inst.write(f":CALCulate:MARKer:STATe {dst},ON")
                    time.sleep(0.22)
                if x0 is not None:
                    cur = query_x_nm(dst)
                    if cur is None or abs(cur - x0) > 0.005:
                        inst.write(f":CALCulate:MARKer:X {dst},{x0:.4f}nm")
                        time.sleep(0.22)
                        cur = query_x_nm(dst)
                        if cur is None or abs(cur - x0) > 0.005:
                            inst.write(f":CALCulate:MARKer:X {dst},{x0:.4f}nm")
                            time.sleep(0.25)
                self._read_markers(inst, f"已把 M{dst} 放到移动标记 M0 当前位置")
            elif op == "place":
                n = int(payload.get("marker", 0))
                wl = float(payload.get("wl", 0.0))
                if n == 0:
                    for _ in range(2):
                        inst.write(f":CALCulate:MARKer:X 0,{wl:.4f}nm")
                        time.sleep(0.22)
                        cur = query_x_nm(0)
                        if cur is not None and abs(cur - wl) <= 0.01:
                            break
                else:
                    try:
                        st0 = inst.query(":CALCulate:MARKer:STATe? 0").strip()
                    except Exception:
                        st0 = "0"
                    if st0 != "1":
                        # 固定标记必须放在移动标记存在时；顺带把移动标记放到同一位置
                        inst.write(f":CALCulate:MARKer:X 0,{wl:.4f}nm")
                        time.sleep(0.22)
                    try:
                        stn = inst.query(f":CALCulate:MARKer:STATe? {n}").strip()
                    except Exception:
                        stn = "0"
                    if stn != "1":
                        inst.write(f":CALCulate:MARKer:STATe {n},ON")
                        time.sleep(0.22)
                    for _ in range(3):
                        inst.write(f":CALCulate:MARKer:X {n},{wl:.4f}nm")
                        time.sleep(0.22)
                        cur = query_x_nm(n)
                        if cur is not None and abs(cur - wl) <= 0.01:
                            break
                    else:
                        got = "?" if cur is None else f"{cur:.2f} nm"
                        self._read_markers(inst, f"放置 M{n} 未生效（仪器回读 {got}），请重试或改用手动输入")
                        return
                self._read_markers(inst, f"已放置 M{n} @ {wl:.2f} nm")
        except Exception as e:  # noqa: BLE001
            self._set_marker_msg(f"标记操作失败：{type(e).__name__}: {e}")

    # ---- 仪器内置分析 ----
    def _publish_analysis(self, trace, attr, cat, vals=None, saved_path="", error=""):
        ts = time.strftime("%H:%M:%S")
        if error:
            res = {"ok": False, "cat": cat, "title": CAT_TITLE.get(cat, cat), "lines": [("错误", error)],
                   "trace": trace, "attr": attr, "time": ts, "path": "", "raw": []}
        else:
            res = {"ok": True, "cat": cat, "title": CAT_TITLE.get(cat, cat), "lines": format_analysis(cat, vals),
                   "trace": trace, "attr": attr, "time": ts, "path": saved_path, "raw": list(vals)}
        with self.lock:
            self.analysis = res
            self.analysis_ver += 1

    @staticmethod
    def _save_analysis_csv(trace, attr, cat, vals):
        try:
            ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
            stamp = time.strftime("%Y%m%d_%H%M%S")
            path = ANALYSIS_DIR / f"analysis_{stamp}_{cat}.csv"
            k = 1
            while path.exists():
                k += 1
                path = ANALYSIS_DIR / f"analysis_{stamp}_{cat}_{k}.csv"
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                wr = csv.writer(f)
                wr.writerow(["项目", "数值"])
                wr.writerow(["类别", f"{CAT_TITLE.get(cat, cat)} ({cat})"])
                wr.writerow(["时间", time.strftime("%Y-%m-%d %H:%M:%S")])
                wr.writerow(["轨迹", f"{trace} [{attr}]"])
                for lbl, val in format_analysis(cat, vals):
                    wr.writerow([lbl, val])
                wr.writerow(["原始数值", ", ".join(f"{v:.8g}" for v in vals)])
            return str(path)
        except Exception:
            return ""

    def _do_analysis(self, inst, trace, attr, cat):
        if cat not in CAT_TITLE:
            self._publish_analysis(trace, attr, cat, error=f"未知分析类别：{cat}")
            return
        if attr == "FIX":
            self._publish_analysis(
                trace, attr, cat,
                error=f"当前轨迹 {trace} 为 FIX（冻结），仪器端分析不会执行；请把“轨迹属性”改为 WRITE，或切换到 WRITE 轨迹后再执行")
            return
        try:
            inst.write(f":CALCulate:CATegory {cat}")
            time.sleep(0.08)
            inst.write(":CALCulate")
            st = ""
            for _ in range(12):
                time.sleep(0.08)
                st = inst.query(":CALCulate?").strip()
                if st == "1":
                    break
            if st != "1":
                self._publish_analysis(
                    trace, attr, cat,
                    error=f"仪器未执行分析（:CALCulate? 返回 {st!r}）；请确认当前轨迹为 WRITE 且已有数据")
                return
            raw = inst.query(":CALCulate:DATA?").strip()
            vals = []
            for tok in raw.replace("\r", "").replace("\n", "").split(","):
                tok = tok.strip()
                if tok:
                    try:
                        vals.append(float(tok))
                    except ValueError:
                        pass
            if not vals:
                self._publish_analysis(trace, attr, cat, error="分析没有返回数据")
                return
            path = self._save_analysis_csv(trace, attr, cat, vals)
            self._publish_analysis(trace, attr, cat, vals=vals, saved_path=path)
            # 部分分析（如 SMSR / DFB-LD）会自动在仪器上摆放标记 M1/M2，这里同步回界面
            try:
                self._read_markers(inst, "")
            except Exception:
                pass
        except Exception as e:  # noqa: BLE001
            self._publish_analysis(trace, attr, cat, error=f"{type(e).__name__}: {e}")

    # ---- 会话主循环 ----
    def _session(self, inst, trace, attr):
        x_cache = None
        live = self.want_live
        use_binary = self.use_binary
        single_pending = 0
        apply_pending = None
        frozen_done = False      # 当前 FIX 轨迹的冻结数据是否已读过一次
        auto_cat = None
        overlay_dirty = bool(self.overlay_set)
        batch_pending = None
        inst.write(":INITiate:SMODe SINGle")

        def flush_commands():
            nonlocal live, single_pending, apply_pending, overlay_dirty, trace, attr, frozen_done, auto_cat, x_cache, use_binary, batch_pending
            while True:
                try:
                    cmd = self.cmd_q.get_nowait()
                except queue.Empty:
                    break
                kind = cmd[0]
                if kind == "live":
                    live = cmd[1]
                elif kind == "single":
                    single_pending += 1
                elif kind == "trace":
                    new_tr = cmd[1].upper()
                    if new_tr in TRACES:
                        trace = new_tr
                        x_cache = None
                        frozen_done = False
                        overlay_dirty = True
                        inst.write(f":TRACe:ACTive {trace}")
                        # 只切换并回读属性，保留仪器上该轨迹的原有属性（不自动修改，由用户手动设）
                        attr = self._read_attr(inst, trace) or attr
                        with self.lock:
                            self.trace_attr = attr
                        if attr == "FIX":
                            self._set_status(
                                f"已切换轨迹 {trace}（属性 FIX 冻结，已保留）：扫描不会更新它；要刷新请在“轨迹属性”里手动选 WRITE", "warn")
                        else:
                            self._set_status(f"已切换轨迹 {trace}（属性 {attr or '未知'}，已保留）", "ok")
                        if not live and single_pending == 0:
                            single_pending = 1
                elif kind == "attr":
                    val = str(cmd[1]).upper()
                    if val in ATTRS:
                        frozen_done = False
                        overlay_dirty = True
                        inst.write(f":TRACe:ATTRibute:{trace} {val}")
                        attr = self._read_attr(inst, trace) or val
                        with self.lock:
                            self.trace_attr = attr
                        if attr == "FIX":
                            self._set_status(
                                f"轨迹 {trace} 属性已设为 FIX（冻结）：不再随扫描更新，显示/保存的是冻结数据；选 WRITE 恢复刷新", "ok")
                        else:
                            self._set_status(f"轨迹 {trace} 属性已设为 {attr}", "ok")
                        if not live and single_pending == 0:
                            single_pending = 1
                elif kind == "apply":
                    apply_pending = cmd[1]
                elif kind == "overlay":
                    self.overlay_set = set(cmd[1])
                    overlay_dirty = True
                elif kind == "fft":
                    payload = cmd[1] or {}
                    op = payload.get("op")
                    traces = [t for t in (payload.get("traces") or []) if t in TRACES]
                    if op == "set":
                        self.fft_set = set(traces)
                        if payload.get("grab", True) and self.fft_set:
                            self._refresh_fft_traces(inst, skip=None)
                        else:
                            with self.lock:
                                self.fft_traces = {k: v for k, v in self.fft_traces.items()
                                                   if k in self.fft_set}
                                self.fft_ver += 1
                    elif op == "grab":
                        if "traces" in payload:
                            self.fft_set = set(traces)
                        if self.fft_set:
                            self._refresh_fft_traces(inst, skip=None)
                elif kind == "marker":
                    self._do_marker(inst, trace, attr, cmd[1])
                elif kind == "analysis":
                    self._do_analysis(inst, trace, attr, cmd[1])
                elif kind == "auto_analysis":
                    auto_cat = cmd[1]
                    if auto_cat and attr != "FIX":
                        self._do_analysis(inst, trace, attr, auto_cat)
                elif kind == "yaxis":
                    self._do_yaxis(inst, cmd[1])
                elif kind == "binary":
                    use_binary = bool(cmd[1])
                    self.use_binary = use_binary
                    self._binary_fallback_note = None
                    x_cache = None
                    self._set_binary_state("准备使用二进制 REAL,64" if use_binary else "ASCII 文本（已关闭高速二进制）")
                    self._set_status("已切换取数方式：" + ("二进制 REAL,64（失败会自动回退 ASCII）" if use_binary else "ASCII 文本"),
                                     "ok")
                elif kind == "diff":
                    a, b = cmd[1]
                    if a and b and a != b:
                        self.diff_cfg = (a, b)
                        self._refresh_diff(inst)
                        self._set_status(f"曲线运算已开启：{a} − {b}（dB，B 插值到 A 的波长网格）", "ok")
                    else:
                        self.diff_cfg = None
                        self._refresh_diff(inst)
                        self._set_status("曲线运算已关闭" + ("（A 与 B 不能相同）" if a and b else ""), "ok")
                elif kind == "auto_center":
                    self.auto_center = bool(cmd[1])
                    if self.auto_center:
                        self._set_status("已开启峰值自动居中跟踪：每次扫描后把扫描中心移到最高峰（仅 WRITE 轨迹）", "ok")
                        if not live and single_pending == 0 and attr != "FIX":
                            single_pending = 1
                    else:
                        self._set_status("已关闭峰值自动居中跟踪", "ok")
                elif kind == "center_on":
                    wl = float(cmd[1])
                    if self._apply_center(inst, wl):
                        self._set_status(f"峰值居中：扫描中心已设为 {wl:.3f} nm", "ok")
                        x_cache = None
                        frozen_done = False
                        overlay_dirty = True
                        if not live and single_pending == 0 and attr != "FIX":
                            single_pending = 1
                elif kind == "batch":
                    batch_pending = cmd[1]
                elif kind == "mmem":
                    self._do_mmem(inst, cmd[1])
                elif kind == "screen":
                    self._do_screen(inst, cmd[1])
                elif kind == "ipcfg":
                    raise _ReconnectNow(f"切换仪器地址 → {cmd[1][0]}:{cmd[1][1]}")

        while not self.stop_evt.is_set():
            # 1) 处理界面下发的指令
            flush_commands()

            # 1.5) 批量扫描：顺序执行条件列表（暂停实时、独占扫描；仅 WRITE 轨迹可执行）
            if batch_pending is not None:
                jobs = batch_pending
                batch_pending = None
                if not jobs:
                    self._batch_refuse("批量任务为空")
                elif attr == "FIX":
                    self._batch_refuse(f"当前轨迹 {trace} 属性为 FIX（冻结），不能批量扫描；请先手动设为 WRITE")
                else:
                    live = False
                    self.want_live = False
                    single_pending = 0
                    self.batch_cancel.clear()
                    total = len(jobs)
                    completed = 0
                    aborted = False
                    err_stop = ""
                    self._batch_progress_set(True, total, 0, 0, "", "准备开始")
                    self._set_status(f"批量扫描开始：共 {total} 组（轨迹 {trace} / {attr}）", "ok")
                    for bi, job in enumerate(jobs, 1):
                        if self.batch_cancel.is_set() or self.stop_evt.is_set():
                            aborted = True
                            break
                        label = job.get("label", "")
                        self._batch_progress_set(True, total, completed, bi, label, "设置测量条件")
                        try:
                            params = types.SimpleNamespace(
                                start=None, stop=None,
                                center=float(job["center"]), span=float(job["span"]),
                                rbw=float(job["rbw"]), sens=str(job["sens"]), points=int(job["points"]))
                            apply_settings(inst, params)
                            time.sleep(0.35)
                            self._batch_progress_set(True, total, completed, bi, label, "扫描中")
                            t0 = time.time()
                            inst.write("*CLS")
                            inst.write(":INITiate")
                            local_abort = False
                            while True:
                                if self.stop_evt.is_set() or self.batch_cancel.is_set():
                                    try:
                                        inst.write(":ABORt")
                                    except Exception:
                                        pass
                                    local_abort = True
                                    break
                                ev = inst.query(":STATus:OPERation:EVENt?").strip()
                                try:
                                    done_bit = int(float(ev or 0)) & 1
                                except ValueError:
                                    done_bit = 0
                                if done_bit:
                                    break
                                if time.time() - t0 > 180:
                                    raise TimeoutError("等待扫描完成超时（180 s）")
                                time.sleep(0.1)
                            if local_abort:
                                aborted = True
                                break
                            elapsed = time.time() - t0
                            x_vals, y = self._read_trace_ascii(inst, trace)
                            if not x_vals or not y:
                                raise ValueError("未读到轨迹数据")
                            x_vals, y = list(x_vals), list(y)
                            actual = {}
                            try:
                                actual = self._read_params(inst)
                                with self.lock:
                                    if isinstance(self.device, dict):
                                        info = dict(self.device)
                                        info.update(actual)
                                        self.device = info
                                    if "center" in actual:
                                        self.center_val = float(actual["center"])
                                        self.center_ver += 1
                            except Exception:
                                pass
                            self._publish(trace, attr, x_vals, y, elapsed)
                            frame = (0, time.strftime("%H:%M:%S"), trace, attr, x_vals, y, elapsed)
                            # 每次保存数据时自动截取仪器屏幕（批量在 worker 内同步完成；截图失败不影响数据保存）
                            self._batch_progress_set(True, total, completed, bi, label, "截取屏幕")
                            try:
                                screen_res, _sfatal = self._capture_screen_raw(inst, {"return_bytes": True})
                            except Exception as se:  # noqa: BLE001
                                screen_res = {"ok": False, "error": f"{type(se).__name__}: {se}"}
                            if not isinstance(screen_res, dict):
                                screen_res = {"ok": False, "error": "未返回截图结果"}
                            self.batch_q.put(("item", {"index": bi, "total": total, "job": job,
                                                       "frame": frame, "actual": actual, "screen": screen_res}))
                            completed += 1
                            self._batch_progress_set(True, total, completed, bi, label, "完成")
                            self._set_status(f"批量 {bi}/{total} 完成：{label}（{elapsed:.1f} s）", "ok")
                        except Exception as e:  # noqa: BLE001
                            if self.stop_evt.is_set():
                                aborted = True
                                break
                            err = f"{type(e).__name__}: {e}"
                            self.batch_q.put(("error", {"index": bi, "total": total, "job": job, "error": err}))
                            completed += 1
                            self._batch_progress_set(True, total, completed, bi, label, "失败")
                            self._set_status(f"批量 {bi}/{total} 失败：{err}", "warn")
                            if isinstance(e, (ConnectionError, OSError, TimeoutError)) or "VisaIO" in type(e).__name__:
                                err_stop = err
                                break
                    phase = "已停止" if aborted else ("连接/超时中断" if err_stop else "完成")
                    self._batch_progress_set(False, total, completed, 0, "", phase)
                    self.batch_q.put(("done", {"aborted": aborted or bool(err_stop), "total": total,
                                               "completed": completed, "error": err_stop}))
                    x_cache = None
                    frozen_done = False
                    overlay_dirty = True
                    try:
                        if self.diff_cfg:
                            self._refresh_diff(inst)
                    except Exception:
                        pass
                    if err_stop:
                        time.sleep(0.1)
                        raise ConnectionError(f"批量扫描中断：{err_stop}")
                    self._set_status(f"批量扫描结束：完成 {completed}/{total} 组（{phase}）",
                                     "ok" if not aborted else "warn")
                    time.sleep(0.05)
                    continue

            if apply_pending is not None:
                params = apply_pending
                apply_pending = None
                apply_settings(inst, params)
                # 同步内部记录的中心波长（供“峰值自动居中跟踪”判断是否偏离）
                try:
                    if getattr(params, "center", None) is not None:
                        self._update_center(float(params.center))
                    elif getattr(params, "start", None) is not None and getattr(params, "stop", None) is not None:
                        self._update_center((float(params.start) + float(params.stop)) / 2.0)
                except Exception:
                    pass
                x_cache = None
                overlay_dirty = True
                self._set_status("已应用测量条件，开始扫描 ...", "ok")
                if not live and single_pending == 0:
                    single_pending = 1
                time.sleep(0.4)   # 等条件切换稳定
                # 回读仪器实际条件并同步到 device（供快照/温控联动等元数据使用）
                try:
                    actual = self._read_params(inst)
                    if actual:
                        with self.lock:
                            if isinstance(self.device, dict):
                                info = dict(self.device)
                                info.update(actual)
                                self.device = info
                except Exception:
                    pass

            if overlay_dirty:
                self._refresh_overlays(inst, trace)
                overlay_dirty = False

            if attr == "FIX":
                # 冻结轨迹：扫描不会写入它。不扫描，只把仪器里冻结的数据读出来显示一次（标注 FIX），不自动改属性
                if single_pending > 0:
                    single_pending = 0
                    self._set_status(
                        f"轨迹 {trace} 属性为 FIX（冻结）：扫描不会更新它；在“轨迹属性”手动选 WRITE 后才会出新数据", "warn")
                if not frozen_done:
                    frozen_done = True
                    y = parse_floats(inst.query(f":TRACe:Y? {trace}"))
                    if y:
                        if x_cache is None or len(x_cache) != len(y):
                            x_cache = parse_floats(inst.query(f":TRACe:X? {trace}"))
                            if x_cache and max(x_cache) < 1e-2:
                                x_cache = [v * 1e9 for v in x_cache]
                        n = min(len(x_cache), len(y))
                        self._publish(trace, attr, x_cache[:n], y[:n], 0.0)
                        if self.fft_set - {trace}:
                            try:
                                self._refresh_fft_traces(inst, skip=trace)
                            except Exception:
                                pass
                        if self.diff_cfg:
                            self._refresh_diff(inst)
                        self._set_status(
                            f"轨迹 {trace} 为 FIX（冻结）：显示的是冻结数据，不随扫描更新；要实时刷新请把“轨迹属性”手动改为 WRITE", "warn")
                    else:
                        self._set_status(
                            f"轨迹 {trace} 属性为 FIX 且没有数据；把“轨迹属性”手动改为 WRITE 后再扫描", "warn")
                time.sleep(0.1)
                continue

            if not live and single_pending <= 0:
                time.sleep(0.05)
                continue

            # 2) 一次单次扫描 + 等待完成
            t0 = time.time()
            inst.write("*CLS")
            inst.write(":INITiate")
            aborted = False
            while True:
                if self.stop_evt.is_set():
                    try:
                        inst.write(":ABORt")
                    except Exception:
                        pass
                    aborted = True
                    break
                ev = inst.query(":STATus:OPERation:EVENt?").strip()
                try:
                    done = int(float(ev or 0)) & 1
                except ValueError:
                    done = 0
                if done:
                    break
                if time.time() - t0 > 120:
                    raise TimeoutError("等待扫描完成超时")
                time.sleep(0.1)
            if aborted:
                break
            if single_pending > 0:
                single_pending -= 1

            # 3) 读数据：优先二进制 REAL,64（失败则关闭并抛错重连回退 ASCII）
            x_vals = None
            y = None
            if use_binary:
                try:
                    x_vals, y = self._read_xy_binary(inst, trace)
                    x_cache = None
                    self._set_binary_state("二进制 REAL,64（高速）")
                except Exception as e:  # noqa: BLE001
                    self.use_binary = False
                    use_binary = False
                    try:
                        inst.write(":FORMat:DATA ASCii")
                    except Exception:
                        pass
                    self._binary_fallback_note = f"ASCII（二进制失败已回退：{type(e).__name__}）"
                    self._set_binary_state(self._binary_fallback_note)
                    self._set_status(f"二进制取数失败（{type(e).__name__}: {e}），已切换 ASCII 并重连", "warn")
                    raise
            else:
                self._set_binary_state(self._binary_fallback_note or "ASCII 文本")
            if x_vals is None:
                y = parse_floats(inst.query(f":TRACe:Y? {trace}"))
                if y:
                    if x_cache is None or len(x_cache) != len(y):
                        x_cache = parse_floats(inst.query(f":TRACe:X? {trace}"))
                        if x_cache and max(x_cache) < 1e-2:
                            x_cache = [v * 1e9 for v in x_cache]
                    x_vals = x_cache
            if not y or not x_vals:
                self._set_status(f"轨迹 {trace} 暂无数据（先在仪器上扫描一次，或切换到有数据的轨迹）", "warn")
                time.sleep(0.3)
                continue
            n = min(len(x_vals), len(y))
            x_vals = list(x_vals[:n])
            y = list(y[:n])
            self._publish(trace, attr, x_vals, y, time.time() - t0)
            if self.fft_set - {trace}:
                try:
                    self._refresh_fft_traces(inst, skip=trace)
                except Exception:
                    pass

            # 4) 曲线运算、叠加轨迹、随扫描自动分析
            if self.diff_cfg:
                self._refresh_diff(inst)
            if self.overlay_set:
                self._refresh_overlays(inst, trace)
            if auto_cat and attr != "FIX":
                self._do_analysis(inst, trace, attr, auto_cat)

            # 5) 峰值自动居中跟踪（仅 WRITE；FIX 冻结轨迹不动）
            if self.auto_center and attr != "FIX":
                pk = None
                for idx, v in enumerate(y):
                    if v > -200.0 and (pk is None or v > y[pk]):
                        pk = idx
                if pk is not None:
                    pk_wl = float(x_vals[pk])
                    cur_c = self.center_val
                    if cur_c is None or abs(pk_wl - cur_c) > 0.01:
                        if self._apply_center(inst, pk_wl):
                            x_cache = None
                            overlay_dirty = True
                            self._set_status(
                                f"峰值跟踪：中心 → {pk_wl:.3f} nm（峰值 {y[pk]:.2f} dBm），继续扫描", "ok")
                            if not live and attr != "FIX":
                                single_pending = max(single_pending, 1)


# =====================================
# 稳定性时间序列窗口
# =====================================
class StabilityWindow:
    def __init__(self, root: tk.Tk):
        self.top = tk.Toplevel(root)
        self.top.title("AQ6375 稳定性时间序列")
        self.top.geometry("780x660")
        self.top.configure(bg=BG)
        self.top.protocol("WM_DELETE_WINDOW", self.top.withdraw)
        self.fig = Figure(figsize=(7.6, 6.2), dpi=100, facecolor=PLOT_BG)
        self.axes = self.fig.subplots(3, 1, sharex=True)
        self.fig.subplots_adjust(left=0.10, right=0.975, top=0.94, bottom=0.09, hspace=0.35)
        specs = [("峰值功率 (dBm)", "#ffd21f"), ("峰值波长 (nm)", "#58a6ff"), ("积分总功率 (dBm)", "#3fb950")]
        self.lines = []
        for ax, (title, color) in zip(self.axes, specs):
            ax.set_facecolor(PLOT_BG)
            ax.grid(True, color=GRID, linewidth=0.6)
            ax.tick_params(colors=MUTED, labelsize=8.5)
            ax.yaxis.set_major_formatter(FormatStrFormatter("%.3f"))
            ax.set_title(title, loc="left", color=FG, fontsize=10, pad=5)
            for sp in ax.spines.values():
                sp.set_color(BORDER)
            (ln,) = ax.plot([], [], color=color, linewidth=1.3, marker="o", markersize=3.2)
            self.lines.append(ln)
        self.axes[-1].set_xlabel("相对时间 (s)", color=MUTED, fontsize=9)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.top)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.canvas.draw()

    def show(self):
        self.top.deiconify()
        self.top.lift()

    def reset(self):
        for ln in self.lines:
            ln.set_data([], [])
        self.axes[0].set_title("峰值功率 (dBm)", loc="left", color=FG, fontsize=10, pad=5)
        self.axes[1].set_title("峰值波长 (nm)", loc="left", color=FG, fontsize=10, pad=5)
        self.axes[2].set_title("积分总功率 (dBm)", loc="left", color=FG, fontsize=10, pad=5)
        self.canvas.draw()

    def update(self, rows):
        if not rows:
            self.reset()
            return
        t = [r["rel"] for r in rows]
        vals = [[r["power"] for r in rows], [r["wl"] for r in rows], [r["total"] for r in rows]]
        names = ["峰值功率", "峰值波长", "积分总功率"]
        units = ["dBm", "nm", "dBm"]
        for i, ax in enumerate(self.axes):
            self.lines[i].set_data(t, vals[i])
            if len(t) == 1:
                ax.set_xlim(max(0.0, t[0] - 1.0), t[0] + 1.0)
            else:
                ax.set_xlim(t[0], max(t[-1], t[0] + 1e-6))
            fin = [v for v in vals[i] if isinstance(v, (int, float)) and math.isfinite(v)]
            if fin:
                vmin, vmax = min(fin), max(fin)
                pad = max((vmax - vmin) * 0.15, 0.02)
                ax.set_ylim(vmin - pad, vmax + pad)
            last = vals[i][-1]
            last_txt = f"{last:.3f}" if isinstance(last, (int, float)) and math.isfinite(last) else "--"
            ax.set_title(f"{names[i]} ({units[i]})    最新 {last_txt}    n={len(t)}",
                         loc="left", color=FG, fontsize=10, pad=5)
        self.canvas.draw()


class FFTWindow:
    """光谱 FFT 实时分析窗口（单边幅度谱，深色主题；关闭=隐藏，不丢结果）。"""

    def __init__(self, root: tk.Tk):
        self.top = tk.Toplevel(root)
        self.top.title("AQ6375 光谱 FFT 实时分析")
        self.top.geometry("960x620")
        self.top.minsize(560, 380)
        self.top.configure(bg=BG)
        self.top.protocol("WM_DELETE_WINDOW", self.top.withdraw)
        self.fig = Figure(figsize=(9.4, 5.8), dpi=100, facecolor=PLOT_BG)
        self.ax = self.fig.add_subplot(111)
        self.fig.subplots_adjust(left=0.09, right=0.975, top=0.91, bottom=0.13)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.top)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self._res = None
        self._view = None
        self._multi = None
        self._dirty = True
        render_fft_axes(self.ax, None, {"empty": "等待打开“FFT”标签页并启用实时 FFT ..."})
        self.canvas.draw()

    def is_visible(self) -> bool:
        try:
            return bool(self.top.winfo_exists()) and bool(self.top.winfo_viewable())
        except Exception:
            return False

    def show(self):
        self.top.deiconify()
        self.top.lift()
        self._redraw()

    def update_fft(self, res, view, multi=None):
        """multi 非空时画多通道叠加曲线（items 列表），否则画单通道 res。"""
        self._res, self._view, self._multi = res, view, (multi if multi else None)
        self._dirty = True
        if self.is_visible():
            self._redraw()

    def _redraw(self):
        try:
            if self._multi:
                render_fft_axes_multi(self.ax, self._multi, self._view or {})
            else:
                render_fft_axes(self.ax, self._res, self._view or {})
            self.canvas.draw_idle()
            self._dirty = False
        except Exception:
            pass


# =====================================
# 悬停提示 / 功能说明窗口
# =====================================
class _Tooltip:
    """轻量悬停提示（鼠标停留约 0.6 秒出现）。"""

    def __init__(self, widget, text: str):
        self.widget, self.text = widget, text
        self.tip = None
        self._after = None
        widget.bind("<Enter>", self._schedule, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<ButtonPress>", self._hide, add="+")

    def _schedule(self, _e=None):
        self._cancel()
        try:
            self._after = self.widget.after(550, self._show)
        except Exception:
            pass

    def _cancel(self):
        if self._after is not None:
            try:
                self.widget.after_cancel(self._after)
            except Exception:
                pass
            self._after = None

    def _show(self):
        if self.tip is not None:
            return
        try:
            x = self.widget.winfo_rootx() + 8
            y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        except Exception:
            return
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")
        tk.Label(self.tip, text=self.text, justify="left", bg="#16222f", fg=FG,
                 font=("Microsoft YaHei UI", 9), relief="solid", bd=1, padx=8, pady=5,
                 wraplength=380).pack()

    def _hide(self, _e=None):
        self._cancel()
        if self.tip is not None:
            try:
                self.tip.destroy()
            except Exception:
                pass
            self.tip = None


class HelpWindow:
    """可滚动“功能说明”窗口：逐项解释界面每个控件与数据文件的作用。"""

    def __init__(self, root: tk.Tk):
        self.top = tk.Toplevel(root)
        self.top.title("AQ6375 监测程序 · 功能说明")
        self.top.geometry("920x760")
        self.top.configure(bg=BG)
        self.top.minsize(680, 480)
        wrap = ttk.Frame(self.top, padding=10)
        wrap.pack(fill="both", expand=True)
        self.txt = tk.Text(wrap, bg=FIELD, fg=FG, insertbackground=FG, relief="flat",
                           highlightthickness=1, highlightbackground=BORDER, highlightcolor=BORDER,
                           font=("Microsoft YaHei UI", 10), wrap="word", padx=12, pady=10,
                           selectbackground="#264f78", bd=0, spacing1=1, spacing3=2)
        sb = ttk.Scrollbar(wrap, orient="vertical", command=self.txt.yview)
        self.txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.txt.pack(side="left", fill="both", expand=True)
        self.txt.insert("1.0", HELP_TEXT)
        self.txt.configure(state="disabled")
        self.top.protocol("WM_DELETE_WINDOW", self.close)

    def show(self):
        self.top.deiconify()
        self.top.lift()

    def close(self):
        self.top.withdraw()


class _ScrollFrame(ttk.Frame):
    """可纵向滚动的标签页容器：内容超出高度时自动显示滚动条，支持鼠标滚轮。"""

    def __init__(self, parent, padding=8):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0, bd=0)
        self.vsb = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas, padding=padding)
        self._win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=self.vsb.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self._need_scroll = False

    def _apply_wrap(self, event=None):
        """按画布实际宽度重设所有 TLabel 的 wraplength（只增宽/收窄，不反复触发滚动条）。"""
        try:
            w = int(self.canvas.winfo_width())
        except Exception:
            w = 0
        if event is not None:
            try:
                w = max(w, int(event.width))
            except Exception:
                pass
        if w < 10:
            return
        wrap = max(120, w - 24)
        cur = getattr(self, "_wrap_cur", None)
        if cur is not None and abs(cur - wrap) < 2:
            return
        self._wrap_cur = wrap
        for lab in getattr(self, "wrap_labels", []):
            try:
                lab.configure(wraplength=wrap)
            except Exception:
                pass

    def _on_inner(self, _event=None):
        try:
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        except Exception:
            pass
        self._update_scrollbar()

    def _on_canvas(self, event):
        try:
            self.canvas.itemconfigure(self._win, width=event.width)
        except Exception:
            pass
        self._apply_wrap(event)
        self._update_scrollbar()

    def _update_scrollbar(self):
        try:
            need = self.inner.winfo_reqheight() > self.canvas.winfo_height() + 2
        except Exception:
            return
        if need and not self._need_scroll:
            self._need_scroll = True
            self.vsb.pack(side="right", fill="y")
            self.canvas.pack_configure(side="left", fill="both", expand=True)
        elif not need and self._need_scroll:
            self._need_scroll = False
            self.vsb.pack_forget()
            self.canvas.yview_moveto(0)

    def scroll_wheel(self, delta):
        if not self._need_scroll:
            return
        step = -3 if delta > 0 else 3
        self.canvas.yview_scroll(step, "units")

    def bind_events(self):
        self.inner.bind("<Configure>", self._on_inner)
        self.canvas.bind("<Configure>", self._on_canvas)


# =====================================
# 图形界面
# =====================================
class MonitorApp:
    def __init__(self, root: tk.Tk, worker: AQ6375Worker):
        self.root = root
        self.w = worker
        self.frame = None
        self.last_seq = -1
        self.live = False
        self._params_filled = False
        self._last_status = None
        self._last_overlay_ver = -1
        self._last_marker_ver = -1
        self._last_analysis_ver = -1
        self._last_yaxis_ver = -1
        self.yaxis = {"ok": False}
        self.overlays = {}
        self.markers = {"items": [], "msg": ""}
        self.analysis = None
        self.legend = None
        self._auto_count = 0
        self._auto_last = 0.0
        self.stab = {"active": False, "file": None, "wr": None, "t0": 0.0, "rows": [], "win": None, "path": ""}
        # ---- 批量扫描界面状态 ----
        self.batch_running = False
        self.batch_jobs = []
        self.batch_dir = None
        self.batch_summary_path = None
        self.batch_total = 0
        self.batch_done = 0
        self.batch_rows = []
        self.batch_start_time = 0.0
        self._batch_last_phase = ""
        # ---- 文件管理界面状态 ----
        self.mmem_drive = "INT"
        self.mmem_state = {"ok": False, "drive": "", "dir": "", "free": 0, "count": 0,
                           "files": [], "error": "", "time": ""}
        self.mmem_files = []
        self.mmem_downloading = False
        self.mmem_dest = None
        self._last_mmem_ver = -1
        self._mmem_iid_map = {}
        self._mmem_log = []
        # ---- 仪器屏幕截图界面状态 ----
        self.screen_busy = False
        self.screen_last = None
        self.screen_win = None
        # ---- 马弗炉程序联动（第 17 项）界面状态 ----
        self.temp_active = False
        self.temp_program = None
        self.temp_plan = []
        self.temp_seg_vars = {}         # {段号: (BooleanVar, Checkbutton)}
        self.temp_start_epoch = 0.0
        self.temp_capture = None        # 正在等待采集帧：{"item","live_was","base_seq","trigger_epoch","deadline"}
        self.temp_out_dir = None
        self.temp_history = []          # 最近一次运行的汇总（用于停止后显示）
        self.temp_tree_iids = {}
        self.temp_preview_key = ""
        self.temp_log_lines = []
        self.temp_idle_text = ""
        self._temp_ui_key = ""
        self._temp_tree_status_cache = {}
        # ---- 第二梯队界面状态 ----
        self._last_center_ver = -1
        self._last_diff_ver = -1
        self.diff = None
        self._last_binary_ver = -1
        self.binary_state = ""
        self.x_unit = "nm"
        self.y_unit = "dBm"
        self.lm = {"l1": None, "l2": None}      # 软件线标记（nm）
        self.zoom_xlim = None                  # 缩放区间 (lo, hi) nm，None=全跨度
        # ---- 软件端分析界面状态 ----
        self.soft_res = None                   # 最近一次软件端分析结果（含 mode/params/帧信息）
        self.soft_ann = []                     # 最近一次图上标注的峰 [(wl_nm, p_dbm, label, color)]
        # ---- FFT 实时分析界面状态 ----
        self.fft_res = None                    # 最近一次 FFT 计算结果
        self.fft_view = None                   # 最近一次绘图视图（坐标/范围/标题）
        self.fft_win = None
        self.fft_multi = None                  # 多通道 FFT 对比结果列表（items）
        self.fft_multi_view = None             # 多通道对比绘图视图
        self.w_fft_traces = {}                 # worker 最近一次读到的各通道当前数据
        self._last_fft_ver = -1
        self.ip_win = None                     # “IP 设置…”对话框
        self._ip_refs = None                   # 对话框控件引用（top/ip/port/err）
        self._last_dev_target = None           # 已连接的 (ip, port)，变化时重新回填测量条件
        self.help_win = None
        self.tips = []
        # ---- 保存反馈（醒目标记→toast / 按钮变色 / 防连点重复保存）----
        self._toast = None
        self._toast_after = None
        self._save_btn_after = None
        self._last_save = {}
        self._wrap_labels = []
        self._wrap_base = {}
        self._build_style()
        self._build_ui()
        if DATA_ROOT_NOTE:
            self._set_msg(DATA_ROOT_NOTE)
        self._bind_keys()
        self.root.after(80, self._poll)

    # ---------- 样式 ----------
    def _build_style(self):
        st = ttk.Style(self.root)
        st.theme_use("clam")
        self.root.configure(bg=BG)
        st.configure(".", background=BG, foreground=FG, font=("Microsoft YaHei UI", 10))
        st.configure("TFrame", background=BG)
        st.configure("TLabel", background=BG, foreground=FG)
        st.configure("Title.TLabel", font=("Microsoft YaHei UI", 14, "bold"), foreground=FG)
        st.configure("Section.TLabel", font=("Microsoft YaHei UI", 10, "bold"), foreground="#c9d7e6")
        st.configure("Muted.TLabel", foreground=MUTED, font=("Microsoft YaHei UI", 9))
        flat = dict(bordercolor=BORDER, lightcolor="#1c2a3a", darkcolor="#1c2a3a", focuscolor="#1c2a3a")
        st.configure("TButton", background="#1c2a3a", foreground=FG, padding=(9, 5), relief="flat", **flat)
        st.map("TButton", background=[("active", "#26384c"), ("disabled", "#16212e")],
               foreground=[("disabled", "#5b6b7c")])
        st.configure("Accent.TButton", background=ACCENT, foreground=ACCENT_FG, padding=(12, 5), relief="flat",
                     bordercolor=ACCENT, lightcolor=ACCENT, darkcolor=ACCENT, focuscolor=ACCENT,
                     font=("Microsoft YaHei UI", 10, "bold"))
        st.map("Accent.TButton", background=[("active", "#4a92ff"), ("disabled", "#1d3f6b")])
        # 保存反馈样式：成功（绿）/ 失败（红）/ 提示（琥珀）
        for _name, _bg, _active, _pressed in (("Saved.TButton", "#238636", "#2ea043", "#1a6e2e"),
                                              ("Fail.TButton", "#b62324", "#cf2f30", "#8c1b1c"),
                                              ("Warn.TButton", "#9a6700", "#b27a00", "#7a5200")):
            st.configure(_name, background=_bg, foreground="#ffffff", padding=(12, 5), relief="flat",
                         bordercolor=_bg, lightcolor=_bg, darkcolor=_bg, focuscolor=_bg,
                         font=("Microsoft YaHei UI", 10, "bold"))
            st.map(_name, background=[("active", _active), ("pressed", _pressed)],
                   foreground=[("active", "#ffffff")])
        st.configure("TEntry", fieldbackground=FIELD, foreground=FG, insertcolor=FG, padding=3,
                     bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER)
        st.configure("TCombobox", fieldbackground=FIELD, background="#1c2a3a", foreground=FG,
                     arrowcolor=MUTED, padding=3, bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER)
        st.map("TCombobox", fieldbackground=[("readonly", FIELD)], foreground=[("readonly", FG)])
        st.configure("TCheckbutton", background=BG, foreground=FG, indicatorcolor=FIELD, padding=(2, 2))
        st.map("TCheckbutton", background=[("active", BG)], foreground=[("active", FG)],
               indicatorcolor=[("selected", ACCENT)])
        st.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(2, 2, 2, 0))
        st.configure("TNotebook.Tab", background="#16222f", foreground=MUTED, padding=(10, 6),
                     borderwidth=0, font=("Microsoft YaHei UI", 10))
        st.map("TNotebook.Tab", background=[("selected", "#22364a")], foreground=[("selected", FG)])
        st.configure("Treeview", background=FIELD, fieldbackground=FIELD, foreground=FG,
                     bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER, borderwidth=0, rowheight=20)
        st.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "#ffffff")])
        st.configure("Treeview.Heading", background="#16222f", foreground=FG, relief="flat",
                     bordercolor=BORDER, lightcolor="#16222f", darkcolor="#16222f", padding=(4, 3))
        st.map("Treeview.Heading", background=[("active", "#22364a")])
        st.configure("TScrollbar", background="#1c2a3a", troughcolor=BG, bordercolor=BORDER,
                     arrowcolor=MUTED, darkcolor="#1c2a3a", lightcolor="#1c2a3a")
        st.map("TScrollbar", background=[("active", "#26384c")])
        self.root.option_add("*TCombobox*Listbox.background", "#16222f")
        self.root.option_add("*TCombobox*Listbox.foreground", FG)
        self.root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)

    # ---------- 小部件工具 ----------
    def _wrap_reg(self, wdg, base):
        """登记带固定 wraplength 的标签，供 _ScrollFrame 在宽度变化时按实际宽度重算，防止文字被截断。"""
        try:
            wdg.configure(wraplength=base)
            self._wrap_labels.append(wdg)
        except Exception:
            pass
        return wdg

    def _new_tab(self, text: str):
        """创建可滚动标签页并返回内部内容框。"""
        sf = _ScrollFrame(self.nb, padding=8)
        sf.bind_events()
        self.nb.add(sf, text=text)
        sf.wrap_labels = self._wrap_labels
        self._scroll_frames = getattr(self, "_scroll_frames", []) + [sf]
        return sf.inner

    def _sync_wraps(self, width=None):
        """窗口/侧栏尺寸变化后，按画布宽度重算所有标签的换行宽度。"""
        for sf in getattr(self, "_scroll_frames", []):
            try:
                sf._apply_wrap()
            except Exception:
                pass

    def _tip(self, widget, text: str):
        """给控件挂悬停提示（详细作用）。"""
        self.tips.append(_Tooltip(widget, text))

    def _mk_label(self, parent, **kw):
        """创建 ttk.Label；若带 wraplength 则登记为随侧栏宽度自适应（不截断）。"""
        wl = kw.pop("wraplength", None)
        if wl is None:
            wl = kw.pop("wrap", None)
        lab = ttk.Label(parent, **kw)
        if wl is not None and wl > 0:
            self._wrap_reg(lab, wl)
        return lab

    def _make_text(self, parent, height):
        t = tk.Text(parent, width=1, height=height, bg=FIELD, fg=FG, insertbackground=FG, relief="flat",
                    highlightthickness=1, highlightbackground=BORDER, highlightcolor=BORDER,
                    font=("Consolas", 9), wrap="word", padx=6, pady=5, state="disabled",
                    selectbackground="#264f78", bd=0)
        return t

    @staticmethod
    def _set_text(widget: tk.Text, text: str):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")

    @staticmethod
    def _fill_entry(entry, value: str):
        entry.delete(0, "end")
        entry.insert(0, value)

    # ---------- 布局 ----------
    def _build_ui(self):
        root = self.root
        root.title(f"AQ6375 实时光谱监测 · {self.w.ip}")
        # 按屏幕自适应窗口大小（DPI 感知下本机为 1920x1080 -> 1500x940，全部内容可见；小屏可用滚动条）
        _sw, _sh = root.winfo_screenwidth(), root.winfo_screenheight()
        _win_w = min(1500, max(1120, _sw - 80))
        _win_h = min(960, max(680, _sh - 120))
        root.geometry(f"{_win_w}x{_win_h}")
        root.minsize(1100, 680)

        # 顶栏：标题 + 连接状态
        head = ttk.Frame(root, padding=(14, 10, 14, 2))
        head.pack(fill="x")
        left = ttk.Frame(head)
        left.pack(side="left")
        ttk.Label(left, text="AQ6375 实时光谱监测", style="Title.TLabel").pack(anchor="w")
        self.lbl_sub = ttk.Label(left, text=f"{self.w.ip}:{self.w.port} · 等待连接", style="Muted.TLabel")
        self.lbl_sub.pack(anchor="w")
        right = ttk.Frame(head)
        right.pack(side="right")
        self.dot = tk.Canvas(right, width=12, height=12, bg=BG, highlightthickness=0)
        self.dot.pack(side="left", padx=(0, 6))
        self.dot_id = self.dot.create_oval(1, 1, 11, 11, fill="#e0a400", outline="")
        self.lbl_conn = ttk.Label(right, text="正在连接 ...", style="Muted.TLabel")
        self.lbl_conn.pack(side="left")
        self.btn_ipcfg = ttk.Button(right, text="IP 设置…", command=self.show_ip_dialog)
        self.btn_ipcfg.pack(side="left", padx=(10, 0))

        # 工具栏
        bar = ttk.Frame(root, padding=(14, 6, 14, 4))
        bar.pack(fill="x")
        self.btn_live = ttk.Button(bar, text="开始实时 (空格)", command=self.toggle_live)
        self.btn_live.pack(side="left")
        self.btn_once = ttk.Button(bar, text="单次扫描 (F5)", command=self.single_now)
        self.btn_once.pack(side="left", padx=(6, 0))
        self.btn_save = ttk.Button(bar, text="保存快照 (Ctrl+S)", style="Accent.TButton", command=self.save_snapshot)
        self.btn_save.pack(side="left", padx=(6, 0))
        name_box = ttk.Frame(bar)
        name_box.pack(side="left", padx=(8, 0))
        ttk.Label(name_box, text="文件名", style="Muted.TLabel").pack(side="left", padx=(0, 4))
        self.e_fname = ttk.Entry(name_box, width=18)
        self.e_fname.pack(side="left")
        self.btn_dest = ttk.Button(bar, text="保存位置…", command=self.choose_data_root)
        self.btn_dest.pack(side="left", padx=(6, 0))
        self.btn_help = ttk.Button(bar, text="功能说明 (F1)", command=self.show_help)
        self.btn_help.pack(side="left", padx=(6, 0))
        trace_box = ttk.Frame(bar)
        trace_box.pack(side="right")
        ttk.Label(trace_box, text="读取轨迹", style="Muted.TLabel").pack(side="left", padx=(0, 6))
        self.var_trace = tk.StringVar(value="")
        self.c_trace = ttk.Combobox(trace_box, textvariable=self.var_trace, values=TRACES, width=5, state="readonly")
        self.c_trace.pack(side="left")
        self.c_trace.bind("<<ComboboxSelected>>", self._on_trace)
        ttk.Label(trace_box, text="轨迹属性", style="Muted.TLabel").pack(side="left", padx=(10, 6))
        self.var_attr = tk.StringVar(value="")
        self.c_attr = ttk.Combobox(trace_box, textvariable=self.var_attr, values=ATTRS, width=6, state="readonly")
        self.c_attr.pack(side="left")
        self.c_attr.bind("<<ComboboxSelected>>", self._on_attr)

        # 测量条件行
        pf = ttk.Frame(root, padding=(14, 2, 14, 6))
        pf.pack(fill="x")

        def add_field(text, width, cls, **kw):
            box = ttk.Frame(pf)
            box.pack(side="left", padx=(0, 10))
            ttk.Label(box, text=text, style="Muted.TLabel").pack(side="left", padx=(0, 5))
            wdg = cls(box, width=width, **kw)
            wdg.pack(side="left")
            return wdg

        self.e_center = add_field("中心 nm", 8, ttk.Entry)
        self.e_span = add_field("跨度 nm", 8, ttk.Entry)
        self.c_rbw = add_field("分辨率 nm", 5, ttk.Combobox, values=RBW_OPTS, state="readonly")
        self.c_sens = add_field("灵敏度", 6, ttk.Combobox, values=SENS_OPTS, state="readonly")
        self.e_points = add_field("采样点数", 7, ttk.Entry)
        self.btn_apply = ttk.Button(pf, text="应用并扫描", command=self.apply_params)
        self.btn_apply.pack(side="right")

        # 状态栏先固定在底部（后 pack 的主体不会把它挤出窗口）
        sb = ttk.Frame(root, padding=(14, 2, 14, 6))
        sb.pack(side="bottom", fill="x")
        self.lbl_msg = ttk.Label(sb, text=f"快照保存目录：{SNAP_DIR}", style="Muted.TLabel")
        self.lbl_msg.pack(side="left")
        self.lbl_peak = ttk.Label(sb, text="", style="Muted.TLabel")
        self.lbl_peak.pack(side="right")

        # 主体：左绘图 + 右侧功能面板
        body = ttk.Frame(root)
        body.pack(fill="both", expand=True)

        # ---- 右侧 Notebook ----
        nb_wrap = ttk.Frame(body, padding=(6, 2, 12, 6), width=SIDEBAR_WIDTH)
        nb_wrap.pack(side="right", fill="y")
        nb_wrap.pack_propagate(False)
        self.nb = ttk.Notebook(nb_wrap)
        self.nb.pack(fill="both", expand=True)
        self._build_tab_analysis()
        self._build_tab_markers()
        self._build_tab_display()
        self._build_tab_processing()
        self._build_tab_fft()
        self._build_tab_stability()
        self._build_tab_batch()
        self._build_tab_files()
        self._build_tab_temp()

        # ---- 左绘图区 ----
        wrap = ttk.Frame(body, padding=(14, 2, 2, 4))
        wrap.pack(side="left", fill="both", expand=True)
        self.fig = Figure(figsize=(9.4, 5.4), dpi=100, facecolor=PLOT_BG)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor(PLOT_BG)
        self.fig.subplots_adjust(left=0.075, right=0.985, top=0.925, bottom=0.115)
        self.ax.grid(True, color=GRID, linewidth=0.6)
        self.ax.tick_params(colors=MUTED, labelsize=8.5)
        self.ax.set_xlabel("波长 Wavelength (nm)", color=MUTED, fontsize=9)
        self.ax.set_ylabel("功率 Power (dBm)", color=MUTED, fontsize=9)
        for sp in self.ax.spines.values():
            sp.set_color(BORDER)
        self.ax.set_xlim(1520, 1620)
        self.ax.set_ylim(-120, -40)
        self.ov_lines = {}
        for tr in TRACES:
            ln = Line2D([], [], color=OVERLAY_COLORS[tr], linewidth=1.0, visible=False, zorder=3)
            self.ax.add_line(ln)
            self.ov_lines[tr] = ln
        (self.smooth_line,) = self.ax.plot([], [], color="#56d4dd", linewidth=1.0, visible=False, zorder=6)
        (self.diff_line,) = self.ax.plot([], [], color="#f778ba", linewidth=1.0, visible=False, zorder=6)
        (self.line,) = self.ax.plot([], [], color=TRACE_YELLOW, linewidth=1.15, solid_joinstyle="round", zorder=5)
        (self.peak_dot,) = self.ax.plot([], [], marker="o", markersize=4.5, color="#ffffff",
                                        markeredgecolor="#ffffff", linestyle="none", zorder=7)
        # 软件线标记 L1 / L2 图元
        self.lm_lines, self.lm_txts = {}, {}
        for _key, _color in (("l1", "#39c5cf"), ("l2", "#ff9e64")):
            _vl = Line2D([0, 0], [0, 1], transform=self.ax.get_xaxis_transform(), color=_color,
                         linewidth=1.1, linestyle="-", visible=False, zorder=4)
            self.ax.add_line(_vl)
            _tx = self.ax.text(0.5, 0.012, "", transform=self.ax.transAxes, color=_color, fontsize=8,
                               ha="left", va="bottom", visible=False, zorder=9,
                               bbox=dict(facecolor=PLOT_BG, edgecolor="none", alpha=0.72, pad=1.5))
            self.lm_lines[_key], self.lm_txts[_key] = _vl, _tx
        # 标记图元
        self.mk_lines, self.mk_dots, self.mk_txts = {}, {}, {}
        for n in (0, 1, 2):
            vl = Line2D([0, 0], [0, 1], transform=self.ax.get_xaxis_transform(), color=MARKER_COLORS[n],
                        linewidth=1.0, linestyle=(0, (4, 3)), visible=False, zorder=6)
            self.ax.add_line(vl)
            (dot,) = self.ax.plot([], [], marker="v", markersize=6, color=MARKER_COLORS[n],
                                  markeredgecolor="#0b131c", linestyle="none", visible=False, zorder=8)
            txt = self.ax.text(0.5, 0.9, "", transform=self.ax.transAxes, color=MARKER_COLORS[n], fontsize=8,
                               ha="left", va="top", visible=False, zorder=9,
                               bbox=dict(facecolor=PLOT_BG, edgecolor="none", alpha=0.72, pad=1.5))
            self.mk_lines[n], self.mk_dots[n], self.mk_txts[n] = vl, dot, txt
        self.title_txt = self.ax.set_title("等待第一帧数据 ...（点“开始实时”或按空格）", loc="left",
                                           color=FG, fontsize=10.5, pad=8)
        self.peak_txt = self.ax.text(0.995, 0.975, "", transform=self.ax.transAxes, ha="right", va="top",
                                     color=FG, fontsize=10.5, fontweight="bold", zorder=9,
                                     bbox=dict(facecolor=PLOT_BG, edgecolor="none", alpha=0.72, pad=2.5))
        # 软件端峰标注图元（橙色三角 + 文本，上限 SOFT_PEAK_ANNOT_MAX；SMSR 用前 2 个）
        self.soft_dots, self.soft_txts = [], []
        for _ in range(SOFT_PEAK_ANNOT_MAX):
            (dot_s,) = self.ax.plot([], [], marker="^", markersize=5.5, color="#ff9e64",
                                    markeredgecolor="#0b131c", linestyle="none", visible=False, zorder=8)
            txt_s = self.ax.text(0.5, 0.9, "", transform=self.ax.transData, color="#ffb86c", fontsize=7.5,
                                 ha="center", va="bottom", visible=False, zorder=9, clip_on=True,
                                 bbox=dict(facecolor=PLOT_BG, edgecolor="none", alpha=0.65, pad=1.2))
            self.soft_dots.append(dot_s)
            self.soft_txts.append(txt_s)
        self.canvas = FigureCanvasTkAgg(self.fig, master=wrap)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.canvas.mpl_connect("button_press_event", self._on_plot_click)
        self.canvas.draw()

        self._attach_top_tips()

    def _attach_top_tips(self):
        items = [
            (self.btn_live, "开始/暂停实时刷新（空格）：开启后循环「单次扫描 → 读激活轨迹 → 刷新曲线/叠加/差值/平滑/分析」。"),
            (self.btn_once, "单次扫描（F5）：立即扫描一次并刷新；FIX 轨迹不会扫描。"),
            (self.btn_save, "保存快照（Ctrl+S）：保存 CSV（原始 nm/dBm）+ PNG（当前显示）+ JSON（元数据与备注）到 snapshots\\，并写测量日志；"
                            "若勾选了 FFT 分析，还会在同一文件夹同步保存 FFT 数据/图（<主干>_FFT.csv/.png，多通道对比再带 _FFT_多通道.csv/.png），"
                            "自动保存同样适用；仪器屏幕随后自动截取为 <主干>_仪器屏幕.png。成功弹绿色提示卡+按钮变绿“✓ 已保存”；1.5 秒内同一帧重复点击不会生成重复文件。文件名取右侧“文件名”框，留空自动命名。"),
            (self.e_fname, "自定义保存文件名（不含扩展名，可留空）：留空 = 自动 aq6375_日期_时间_轨迹；"
                           "可写中文/空格；支持占位符 {time}={日期_时间}、{date}={日期}、{trace}=轨迹、{seq}=帧序号；"
                           "会自动去掉误粘贴的 .csv/.png/.json、替换 Windows 非法字符；同名不覆盖，自动加 _2/_3。只作用于手动保存快照（Ctrl+S）。"),
            (self.btn_dest, f"选择数据保存位置（当前：{DATA_ROOT}）：快照在其下 snapshots\\，仪器下载在其下 instrument_files\\；"
                            f"设置会记住，下次启动沿用。也可在“显示”页输入框直接填路径，或点“打开快照文件夹”。"),
            (self.btn_help, "打开“功能说明”窗口（F1）：逐项解释界面所有功能、数据单位与公式。"),
            (self.c_trace, "读取轨迹 TRA~TRG：切换仪器当前激活轨迹，保留它在仪器上的原有属性（不自动改为 WRITE）。"),
            (self.c_attr, "轨迹属性：WRITE 正常写入 / FIX 冻结(只读不扫描) / MAX 最大值保持 / MIN 最小值保持 / RAVG 重复平均。选后立即写入并回读。"),
            (self.e_center, "扫描中心波长 nm（1200~2400）。改完点“应用并扫描”；峰值居中/自动跟踪也会更新它。"),
            (self.e_span, "扫描跨度 nm（0~1200）。跨度 + 中心决定起止波长；改完点“应用并扫描”。"),
            (self.c_rbw, "分辨率带宽 RBW nm（0.05/0.1/0.2/0.5/1/2）。越小越精细但扫描越慢；dBm/nm 显示与能量相关也用它。"),
            (self.c_sens, "灵敏度：NORM 最快；MID 常用；HIGH1~3 更慢更适合弱信号/精确谱；NAUT/NHLD 自动/保持。"),
            (self.e_points, "采样点数 101~50001。点数越多越精细，扫描与传输时间越长；二进制取数在大点数时更快。"),
            (self.btn_apply, "应用并扫描：把中心/跨度/分辨率/灵敏度/点数写入仪器并自动触发一次扫描。"),
            (self.btn_ipcfg, "设置仪器 IP 与端口并立即重连（默认 192.168.1.9:10001）：校验后保存到程序目录 aq6375_settings.json（下次启动沿用），"
                             "同时更新窗口标题与连接状态。对话框下半部分还能设置本机电脑有线网卡的静态 IP（需管理员/UAC，只改所选网卡）。"),
        ]
        for wd, text in items:
            self._tip(wd, text)

    # ---- 侧栏 Tab：分析 ----
    def _build_tab_analysis(self):
        tab = self._new_tab("分析")

        ttk.Label(tab, text="仪器内置分析", style="Section.TLabel").pack(anchor="w")
        self.var_cat = tk.StringVar(value=ANALYSIS_CATS[0][1])
        self.c_cat = ttk.Combobox(tab, textvariable=self.var_cat, values=[lbl for _, lbl in ANALYSIS_CATS],
                                  state="readonly")
        self.c_cat.pack(fill="x", pady=(4, 3))
        self.c_cat.bind("<<ComboboxSelected>>", self._on_cat_changed)
        self._tip(self.c_cat, "选择仪器内置分析类别。每类分析的详细作用见下方说明与“功能说明 (F1)”。")

        self.lbl_cat_desc = self._mk_label(tab, text=CAT_DESC.get("SWTHresh", ""), style="Muted.TLabel", wraplength=345)
        self.lbl_cat_desc.pack(anchor="w", pady=(0, 5))

        row = ttk.Frame(tab)
        row.pack(fill="x")
        self.btn_analyze = ttk.Button(row, text="执行分析", command=self.run_analysis)
        self.btn_analyze.pack(side="left")
        self._tip(self.btn_analyze, "让仪器对当前激活轨迹执行所选分析（:CALCulate:CATegory → :CALCulate → :CALCulate:DATA?），\n"
                                    "结果显示在下方并自动导出到 snapshots\\analysis\\*.csv。只对 WRITE 轨迹有效。")
        self.var_auto_an = tk.BooleanVar(value=False)
        self.chk_auto_an = ttk.Checkbutton(row, text="随扫描自动刷新", variable=self.var_auto_an,
                                           command=self._on_auto_an)
        self.chk_auto_an.pack(side="left", padx=(8, 0))
        self._tip(self.chk_auto_an, "开启后每次扫描完成都自动执行一次当前选择的仪器分析并刷新结果（FIX 轨迹不执行）。")

        self.txt_an = self._make_text(tab, 16)
        self.txt_an.pack(fill="both", expand=True, pady=(6, 4))
        self._set_text(self.txt_an, "选择分析类别后点“执行分析”。\n"
                                    "结果按横河 AQ6370 远程手册 7.7 的格式解析显示，并导出到 snapshots\\analysis\\。\n\n"
                                    "每类分析测什么：把鼠标移到上方类别下拉框，或按 F1 查看“功能说明”。\n"
                                    "提示：仪器端分析只对属性为 WRITE 的激活轨迹执行；部分分析（SMSR / DFB-LD）\n"
                                    "会自动在仪器上摆放固定标记 M1/M2，界面会同步显示。")

        self.lbl_an_state = self._mk_label(tab, text="", style="Muted.TLabel", wraplength=345)
        self.lbl_an_state.pack(anchor="w", pady=(0, 2))

        # ---- 软件端分析（参数可自定义，纯电脑计算） ----
        ttk.Separator(tab, orient="horizontal").pack(fill="x", pady=(10, 6))
        ttk.Label(tab, text="软件端分析（自定义参数，纯电脑计算）", style="Section.TLabel").pack(anchor="w")
        self._mk_label(tab, text="直接对当前主轨迹数据计算：不改仪器状态，FIX 轨迹也能用。"
                                 "阈值 dB 用于谱宽/各峰宽度；峰间距/突出度/最小峰高/峰数用于峰分析；边模间隔用于 SMSR；"
                                 "平滑窗口 >0 先做移动平均降噪；范围可选全谱或线标记 L1–L2 区间。",
                  style="Muted.TLabel", wraplength=345, justify="left").pack(anchor="w", pady=(2, 4))

        r1 = ttk.Frame(tab)
        r1.pack(fill="x", pady=(2, 0))
        ttk.Label(r1, text="内容", style="Muted.TLabel").pack(side="left")
        self.var_soft_mode = tk.StringVar(value=SOFT_MODES[0][1])
        self.c_soft_mode = ttk.Combobox(r1, textvariable=self.var_soft_mode, values=[lbl for _, lbl in SOFT_MODES],
                                        state="readonly", width=15)
        self.c_soft_mode.pack(side="left", padx=(4, 8))
        self.c_soft_mode.bind("<<ComboboxSelected>>", self._on_soft_mode)
        self._tip(self.c_soft_mode, "软件端分析内容：\n"
                                   "• 谱宽/总览：峰值、@阈值宽度（线性插值交点）、功率重心、RMS(2σ) 宽度、积分/平均功率、底噪估计；\n"
                                   "• 峰分析：找局部峰并按 突出度 / 最小峰高 / 最小峰间距 筛选，列出前 N 个峰的波长、功率、相对主峰、宽度、突出度；\n"
                                   "• SMSR 边模抑制比：主模与主模 ±边模间隔之外最高边模的 Δ波长 与 电平差。")
        ttk.Label(r1, text="范围", style="Muted.TLabel").pack(side="left")
        self.var_soft_range = tk.StringVar(value=SOFT_RANGES[0])
        self.c_soft_range = ttk.Combobox(r1, textvariable=self.var_soft_range, values=SOFT_RANGES,
                                         state="readonly", width=9)
        self.c_soft_range.pack(side="left", padx=(4, 0))
        self.c_soft_range.bind("<<ComboboxSelected>>", self._on_soft_mode)
        self._tip(self.c_soft_range, "软件分析的数据范围：\n"
                                    "• 全谱：整条轨迹；\n"
                                    "• L1–L2 区间：只统计线标记 L1~L2 之间的数据（需先在标记页/图上放置 L1 与 L2，或手动输入波长）。")
        ttk.Label(r1, text="阈值 dB", style="Muted.TLabel").pack(side="left", padx=(8, 3))
        self.e_so_thr = ttk.Entry(r1, width=5)
        self.e_so_thr.insert(0, "3.0")
        self.e_so_thr.pack(side="left")
        self._tip(self.e_so_thr, "阈值宽度基准（dB，相对峰值，默认 3.0，可填 0.5~120）：\n"
                                "谱宽/总览算峰值下降该 dB 的宽度；峰分析算每个峰自身下降该 dB 的宽度（3=半高全宽 FWHM，10=-10 dB 宽度…）。")

        r2 = ttk.Frame(tab)
        r2.pack(fill="x", pady=(5, 0))
        ttk.Label(r2, text="最小间距 nm", style="Muted.TLabel").pack(side="left", padx=(0, 3))
        self.e_so_dist = ttk.Entry(r2, width=5)
        self.e_so_dist.insert(0, "0")
        self.e_so_dist.pack(side="left")
        self._tip(self.e_so_dist, "峰分析的最小峰间距（nm）：两峰间距小于该值时只保留较高的那个；0 = 不限制（默认）。")
        ttk.Label(r2, text="突出度 dB", style="Muted.TLabel").pack(side="left", padx=(8, 3))
        self.e_so_prom = ttk.Entry(r2, width=4)
        self.e_so_prom.insert(0, "3.0")
        self.e_so_prom.pack(side="left")
        self._tip(self.e_so_prom, "峰分析的最小地形突出度（dB，默认 3.0）：峰顶比两侧鞍部至少高这么多 dB 才算一个峰；调大只保留明显峰。")
        ttk.Label(r2, text="最小峰高 dB", style="Muted.TLabel").pack(side="left", padx=(8, 3))
        self.e_so_pkh = ttk.Entry(r2, width=4)
        self.e_so_pkh.insert(0, "20")
        self.e_so_pkh.pack(side="left")
        self._tip(self.e_so_pkh, "峰分析的最小峰高（dB，相对最高峰，默认 20）：低于“最高峰 − 该值”的峰不列出；填 0 = 不限。")
        ttk.Label(r2, text="峰数", style="Muted.TLabel").pack(side="left", padx=(8, 3))
        self.e_so_topn = ttk.Entry(r2, width=3)
        self.e_so_topn.insert(0, "8")
        self.e_so_topn.pack(side="left")
        self._tip(self.e_so_topn, "峰分析最多列出多少个峰（1~50，默认 8；图上标注最多 12 个）；按峰值从高到低取前 N 个。")

        r3 = ttk.Frame(tab)
        r3.pack(fill="x", pady=(5, 0))
        ttk.Label(r3, text="平滑窗口 点", style="Muted.TLabel").pack(side="left", padx=(0, 3))
        self.e_so_smooth = ttk.Entry(r3, width=4)
        self.e_so_smooth.insert(0, "0")
        self.e_so_smooth.pack(side="left")
        self._tip(self.e_so_smooth, "分析前对数据做居中移动平均的窗口点数（0 = 不平滑，默认）：噪声大、小尖峰多时填 3/5/7/9 可让峰检测与宽度更稳定；仅分析使用，不改原始曲线/保存数据。")
        ttk.Label(r3, text="边模间隔 nm", style="Muted.TLabel").pack(side="left", padx=(8, 3))
        self.e_so_sgap = ttk.Entry(r3, width=5)
        self.e_so_sgap.insert(0, "0.3")
        self.e_so_sgap.pack(side="left")
        self._tip(self.e_so_sgap, "SMSR 用的边模最小间隔（nm，默认 0.3）：主模 ±该间隔以内的峰不当作边模（避免把主峰肩部/旁瓣当边模）。")
        ttk.Label(r3, text="（0=不平滑）", style="Muted.TLabel").pack(side="left", padx=(6, 0))

        r4 = ttk.Frame(tab)
        r4.pack(fill="x", pady=(7, 0))
        self.btn_soft_run = ttk.Button(r4, text="执行软件分析", command=self.soft_run_clicked)
        self.btn_soft_run.pack(side="left")
        self._tip(self.btn_soft_run, "按上方参数对当前帧做主轨迹的软件端分析，结果显示在下方文本框（同时按当前设置刷新图上峰标注）。")
        self.var_soft_auto = tk.BooleanVar(value=False)
        self.chk_soft_auto = ttk.Checkbutton(r4, text="随扫描自动刷新", variable=self.var_soft_auto,
                                             command=self._on_soft_auto)
        self.chk_soft_auto.pack(side="left", padx=(7, 0))
        self._tip(self.chk_soft_auto, "勾选后每来一帧新光谱都按当前内容/参数自动重算软件端分析并刷新读数（不自动导出 CSV）；FIX 冻结帧也可算。")
        self.var_soft_mark = tk.BooleanVar(value=False)
        self.chk_soft_mark = ttk.Checkbutton(r4, text="图上标注峰", variable=self.var_soft_mark,
                                             command=self._on_soft_mark)
        self.chk_soft_mark.pack(side="left", padx=(4, 0))
        self._tip(self.chk_soft_mark, "勾选后在主光谱图上用橙色三角标注软件端峰分析找到的峰（内容=峰分析）；内容=SMSR 时标注主模/边模。"
                                      "条件与上方参数一致（范围/平滑/突出度/峰高/间距），随每帧刷新。")
        self.btn_soft_export = ttk.Button(r4, text="导出 CSV", command=self.soft_export)
        self.btn_soft_export.pack(side="left", padx=(4, 0))
        self._tip(self.btn_soft_export, "把最近一次软件端分析结果导出到 snapshots\\analysis\\soft_<模式>_日期_时间_轨迹.csv（UTF-8-sig，含条件参数与结果）。")

        self.txt_soft = self._make_text(tab, 13)
        self.txt_soft.pack(fill="both", expand=True, pady=(6, 3))
        self._set_text(self.txt_soft,
                       "软件端分析（不依赖仪器端分析，FIX 轨迹也能算）：\n"
                       "  1. 选“内容”（谱宽/总览、峰分析、SMSR）与“范围”（全谱 / L1–L2 区间）；\n"
                       "  2. 按需修改 阈值 dB / 最小间距 / 突出度 / 最小峰高 / 峰数 / 平滑窗口 / 边模间隔；\n"
                       "  3. 点“执行软件分析”，或勾选“随扫描自动刷新”每帧自动算；\n"
                       "  4. 需要时勾选“图上标注峰”，点“导出 CSV”保存结果。\n"
                       "提示：-210 dBm 无效点自动忽略；峰间距/突出度/峰高越小、峰数越多越容易列出小峰。")
        self.lbl_soft_state = self._mk_label(tab, text="软件端分析：等待光谱数据 ...", style="Muted.TLabel",
                                             wraplength=345)
        self.lbl_soft_state.pack(anchor="w", pady=(0, 2))

    # ---- 侧栏 Tab：标记 ----
    def _build_tab_markers(self):
        tab = self._new_tab("标记")

        ttk.Label(tab, text="仪器标记（M0 移动 / M1 / M2）", style="Section.TLabel").pack(anchor="w")
        ttk.Label(tab, text="峰/谷搜索把移动标记 M0 放到当前轨迹最高/最低点；也可在左边图表上点击任意位置，"
                            "直接放置下方“点图放置”选中的标记。",
                  style="Muted.TLabel", wraplength=345).pack(anchor="w", pady=(3, 5))

        r = ttk.Frame(tab)
        r.pack(fill="x")
        b_max = ttk.Button(r, text="峰搜索", command=lambda: self._marker("max"))
        b_max.pack(side="left")
        self._tip(b_max, "仪器执行 :CALCulate:MARKer:MAXimum：把移动标记 M0 移到当前轨迹的最高峰，并刷新读数。")
        b_min = ttk.Button(r, text="谷搜索", command=lambda: self._marker("min"))
        b_min.pack(side="left", padx=(6, 0))
        self._tip(b_min, "仪器执行 :CALCulate:MARKer:MINimum：把移动标记 M0 移到当前轨迹的最低谷。")
        b_clr = ttk.Button(r, text="清除标记", command=lambda: self._marker("clear"))
        b_clr.pack(side="left", padx=(6, 0))
        self._tip(b_clr, "仪器执行 :CALCulate:MARKer:AOFF：清除全部仪器标记（M0/M1/M2）。")

        r2 = ttk.Frame(tab)
        r2.pack(fill="x", pady=(7, 0))
        ttk.Label(r2, text="点图放置", style="Muted.TLabel").pack(side="left", padx=(0, 4))
        self.var_place = tk.StringVar(value="固定 M1")
        self.c_place = ttk.Combobox(r2, textvariable=self.var_place,
                                    values=["移动 M0", "固定 M1", "固定 M2", "线标记 L1", "线标记 L2"],
                                    width=10, state="readonly")
        self.c_place.pack(side="left")
        self._tip(self.c_place, "选择在图表上左键单击时要放置的对象：\n"
                                "• 移动 M0 / 固定 M1 / 固定 M2 —— 仪器标记（需 WRITE 轨迹）；\n"
                                "• 线标记 L1 / L2 —— 软件区间分析的两条竖线（不改变仪器状态，任意轨迹可用）。")

        r3 = ttk.Frame(tab)
        r3.pack(fill="x", pady=(6, 0))
        b_m1 = ttk.Button(r3, text="M1 ← 移动标记位置", command=lambda: self._marker("copy", dst=1))
        b_m1.pack(side="left")
        self._tip(b_m1, "把固定标记 M1 放到移动标记 M0 当前所在的波长（常用于复制峰位置做对比）。")
        b_m2 = ttk.Button(r3, text="M2 ← 移动标记位置", command=lambda: self._marker("copy", dst=2))
        b_m2.pack(side="left", padx=(6, 0))
        self._tip(b_m2, "把固定标记 M2 放到移动标记 M0 当前所在的波长。")

        self.txt_mk = self._make_text(tab, 6)
        self.txt_mk.pack(fill="x", pady=(6, 3))
        self._refresh_marker_text()

        self.lbl_mk_state = self._mk_label(tab, text="", style="Muted.TLabel", wraplength=345)
        self.lbl_mk_state.pack(anchor="w", pady=(0, 2))

        # ---- 线标记 L1/L2 区间分析（软件端） ----
        ttk.Label(tab, text="线标记 L1 / L2 区间分析（软件端）", style="Section.TLabel").pack(anchor="w", pady=(6, 2))
        self._mk_label(tab, text="把“点图放置”选为“线标记 L1/L2”后，在图表上点击两条竖线；程序只取两线之间数据统计。",
                  style="Muted.TLabel", wraplength=345).pack(anchor="w", pady=(0, 4))
        r4 = ttk.Frame(tab)
        r4.pack(fill="x")
        b_zoom = ttk.Button(r4, text="缩放到 L1–L2", command=self.zoom_to_interval)
        b_zoom.pack(side="left")
        self._tip(b_zoom, "把绘图横轴范围限制在 L1~L2 之间（放大观察区间细节）；数据本身不变。")
        b_unzoom = ttk.Button(r4, text="取消缩放", command=self.clear_zoom)
        b_unzoom.pack(side="left", padx=(5, 0))
        self._tip(b_unzoom, "取消 L1~L2 缩放，恢复显示整条光谱的起止波长。")
        b_lmclear = ttk.Button(r4, text="清除线标记", command=self.clear_line_markers)
        b_lmclear.pack(side="left", padx=(5, 0))
        self._tip(b_lmclear, "删除线标记 L1、L2（含手动输入框）并取消缩放，清空下方区间统计。")

        r5 = ttk.Frame(tab)
        r5.pack(fill="x", pady=(6, 0))
        ttk.Label(r5, text="L1 nm", style="Muted.TLabel").pack(side="left", padx=(0, 3))
        self.e_l1 = ttk.Entry(r5, width=8)
        self.e_l1.pack(side="left")
        self.e_l1.bind("<Return>", lambda _e: self.apply_line_markers())
        self._tip(self.e_l1, "手动输入线标记 L1 波长（nm，如 1550.5）；填完按回车或点“应用 L1/L2”。与在图上点击放置等效；留空=取消该线。")
        ttk.Label(r5, text="L2 nm", style="Muted.TLabel").pack(side="left", padx=(8, 3))
        self.e_l2 = ttk.Entry(r5, width=8)
        self.e_l2.pack(side="left")
        self.e_l2.bind("<Return>", lambda _e: self.apply_line_markers())
        self._tip(self.e_l2, "手动输入线标记 L2 波长（nm）；填完按回车或点“应用 L1/L2”。")
        b_lmapply = ttk.Button(r5, text="应用 L1/L2", command=self.apply_line_markers)
        b_lmapply.pack(side="left", padx=(8, 0))
        self._tip(b_lmapply, "把输入框的 L1/L2 波长设为线标记并刷新图上竖线与区间统计；两个都留空等于清除。")

        r6 = ttk.Frame(tab)
        r6.pack(fill="x", pady=(5, 0))
        ttk.Label(r6, text="统计阈值 dB", style="Muted.TLabel").pack(side="left", padx=(0, 3))
        self.e_lm_thr = ttk.Entry(r6, width=5)
        self.e_lm_thr.insert(0, "3.0")
        self.e_lm_thr.pack(side="left")
        self.e_lm_thr.bind("<Return>", lambda _e: self._update_interval_text())
        self.e_lm_thr.bind("<FocusOut>", lambda _e: self._update_interval_text())
        self._tip(self.e_lm_thr, "区间统计阈值宽度基准（dB，相对区间峰值，默认 3.0 = FWHM）：\n"
                                "填 10 / 20 即统计峰值下降 10 / 20 dB 处的宽度；回车或离开输入框生效。")

        self.txt_lm = self._make_text(tab, 8)
        self.txt_lm.pack(fill="x", pady=(5, 0))
        self._update_interval_text()

    # ---- 侧栏 Tab：显示 ----
    def _build_tab_display(self):
        tab = self._new_tab("显示")

        ttk.Label(tab, text="显示单位（软件显示换算）", style="Section.TLabel").pack(anchor="w")
        g0 = ttk.Frame(tab)
        g0.pack(fill="x", pady=(4, 2))
        ttk.Label(g0, text="横轴", style="Muted.TLabel").pack(side="left")
        self.var_xunit = tk.StringVar(value="nm")
        self.c_xunit = ttk.Combobox(g0, textvariable=self.var_xunit, values=X_UNITS, width=6, state="readonly")
        self.c_xunit.pack(side="left", padx=(4, 10))
        self.c_xunit.bind("<<ComboboxSelected>>", self._on_units)
        self._tip(self.c_xunit, "横轴显示单位：nm（波长）/ THz（频率 f=c/λ）/ cm⁻¹（波数 10000000/λ_nm）。\n"
                                "只换算绘图与峰值/标记显示；原始数据和保存的 CSV 始终是 nm。")
        ttk.Label(g0, text="纵轴", style="Muted.TLabel").pack(side="left")
        self.var_yunit = tk.StringVar(value="dBm")
        self.c_yunit = ttk.Combobox(g0, textvariable=self.var_yunit, values=Y_UNITS, width=8, state="readonly")
        self.c_yunit.pack(side="left", padx=(4, 0))
        self.c_yunit.bind("<<ComboboxSelected>>", self._on_units)
        self._tip(self.c_yunit, "纵轴显示单位：\n"
                                "• dBm：原始功率电平；\n"
                                "• dBm/nm：功率谱密度 = P_dBm − 10·log10(RBW_nm)，用当前分辨率带宽换算；\n"
                                "• W：线性功率（W）= 10^((P_dBm−30)/10)，纵轴改为线性刻度并按当前数据自动量程。\n"
                                "仅显示换算；保存的 CSV/JSON 原始数值始终是 dBm。")

        ttk.Label(tab, text="纵轴量程（仪器主刻度 Y1）", style="Section.TLabel").pack(anchor="w", pady=(8, 2))
        g = ttk.Frame(tab)
        g.pack(fill="x", pady=(2, 2))
        ttk.Label(g, text="参考电平 dBm", style="Muted.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 4))
        self.e_ref = ttk.Entry(g, width=8)
        self.e_ref.grid(row=0, column=1, sticky="w", padx=(0, 10))
        self._tip(self.e_ref, "仪器 Y 轴参考电平（:DISPlay:TRACe:Y1:RLEVel，dBm），例如 -44.3。")
        ttk.Label(g, text="dB/格", style="Muted.TLabel").grid(row=0, column=2, sticky="w", padx=(0, 4))
        self.e_pdiv = ttk.Entry(g, width=5)
        self.e_pdiv.grid(row=0, column=3, sticky="w")
        self._tip(self.e_pdiv, "仪器 Y 轴每格刻度（:DISPlay:TRACe:Y1:PDIV，dB/格），范围 0.1~10。")
        ttk.Label(g, text="参考位置（自底，格）", style="Muted.TLabel").grid(row=1, column=0, sticky="w", pady=(5, 0))
        self.e_rpos = ttk.Entry(g, width=5)
        self.e_rpos.grid(row=1, column=1, sticky="w", pady=(5, 0))
        self._tip(self.e_rpos, "参考电平所在的格位置（:DISPlay:TRACe:Y1:RPOSition），从底部起算，0~总格数（通常 8）。")
        self.lbl_div = ttk.Label(g, text="总格数 --", style="Muted.TLabel")
        self.lbl_div.grid(row=1, column=2, columnspan=2, sticky="w", pady=(5, 0))
        row = ttk.Frame(tab)
        row.pack(fill="x", pady=(5, 0))
        b_yap = ttk.Button(row, text="应用 Y 轴到仪器", command=self.apply_yaxis)
        b_yap.pack(side="left")
        self._tip(b_yap, "把上面的参考电平 / dB/格 / 参考位置写入仪器（同时切回 LOG 对数刻度、dBm 单位），并回读校验。")
        self._mk_label(tab, text="纵轴范围同仪器面板：参考电平 ± 格数×dB/格。",
                  style="Muted.TLabel", wraplength=345).pack(anchor="w", pady=(3, 0))

        ttk.Label(tab, text="叠加对比轨迹（同屏多条）", style="Section.TLabel").pack(anchor="w", pady=(8, 3))
        ov = ttk.Frame(tab)
        ov.pack(fill="x")
        self.var_overlays = {}
        for tr in TRACES:
            v = tk.BooleanVar(value=False)
            self.var_overlays[tr] = v
            cb = ttk.Checkbutton(ov, text=tr, variable=v, command=self._on_overlays)
            cb.pack(side="left", padx=(0, 1))
            self._tip(cb, f"勾选后把 {tr} 也画到主图上（图例标注其属性 [WRITE]/[FIX]/[MAX]…）；每个新帧后自动刷新。")
        self._mk_label(tab, text="勾选后同屏叠加其它轨迹；图例标注各轨迹属性。",
                  style="Muted.TLabel", wraplength=345).pack(anchor="w", pady=(2, 0))

        ttk.Label(tab, text="自动保存与测量日志", style="Section.TLabel").pack(anchor="w", pady=(8, 3))
        r = ttk.Frame(tab)
        r.pack(fill="x")
        self.var_autosave = tk.BooleanVar(value=False)
        chk_as = ttk.Checkbutton(r, text="自动保存", variable=self.var_autosave, command=self._on_autosave)
        chk_as.pack(side="left")
        self._tip(chk_as, "开启后按右侧规则自动保存当前光谱（CSV+PNG+JSON）到 snapshots\\auto\\，并追加测量日志。")
        self.var_auto_mode = tk.StringVar(value="每隔 N 秒")
        self.c_auto_mode = ttk.Combobox(r, textvariable=self.var_auto_mode, values=["每隔 N 秒", "每 N 次扫描"],
                                        width=10, state="readonly")
        self.c_auto_mode.pack(side="left", padx=(6, 4))
        self._tip(self.c_auto_mode, "自动保存触发方式：按时间间隔（秒）或按完成的扫描帧数。")
        self.e_autonum = ttk.Entry(r, width=5)
        self.e_autonum.insert(0, "60")
        self.e_autonum.pack(side="left")
        self._tip(self.e_autonum, "N 的数值：每隔 N 秒或每 N 次扫描保存一次（仅在产生新数据的扫描帧触发；FIX 冻结帧不算）。")
        ttk.Label(tab, text="自动快照存 snapshots\\auto\\；手动与自动保存都会向 snapshots\\测量日志.csv 追加："
                            "时间、类型、轨迹、属性、起止波长、点数、峰值、峰值波长、积分总功率、文件。",
                  style="Muted.TLabel", wraplength=345).pack(anchor="w", pady=(3, 0))

        ttk.Label(tab, text="快照备注 / 元数据", style="Section.TLabel").pack(anchor="w", pady=(8, 3))
        self.e_note = ttk.Entry(tab)
        self.e_note.pack(fill="x")
        self._tip(self.e_note, "给接下来保存的快照写备注（例如样品/条件/激光电流）；写入同名 .json 元数据的 note 字段，不改变 CSV 数据。")
        ttk.Label(tab, text="每次保存另写同名 .json：仪器型号/IP、全部测量条件、轨迹与属性、显示单位、平滑/差值设置、"
                            "仪器标记与线标记、峰值、积分总功率、备注。",
                  style="Muted.TLabel", wraplength=345).pack(anchor="w", pady=(3, 0))

        ttk.Label(tab, text="保存位置（数据根目录）", style="Section.TLabel").pack(anchor="w", pady=(8, 3))
        r_root = ttk.Frame(tab)
        r_root.pack(fill="x")
        self.e_root = ttk.Entry(r_root)
        self.e_root.insert(0, str(DATA_ROOT))
        self.e_root.pack(side="left", fill="x", expand=True)
        self.e_root.bind("<Return>", lambda _e: self.apply_root_entry())
        self._tip(self.e_root, "数据保存根目录（默认=程序目录）。其下自动建 snapshots\\（手动/自动/批量/温控/分析/截图/稳定性/日志）"
                               "与 instrument_files\\（仪器下载）。改完按回车或点“应用路径”；填相对路径按程序目录解析。")
        self.btn_root_browse = ttk.Button(r_root, text="浏览…", command=self.choose_data_root)
        self.btn_root_browse.pack(side="left", padx=(4, 0))
        self._tip(self.btn_root_browse, "弹出文件夹选择框，选择新的保存位置（可直接在对话框新建文件夹）。")
        r_root2 = ttk.Frame(tab)
        r_root2.pack(fill="x", pady=(4, 0))
        self.btn_root_apply = ttk.Button(r_root2, text="应用路径", command=self.apply_root_entry)
        self.btn_root_apply.pack(side="left")
        self.btn_root_default = ttk.Button(r_root2, text="恢复默认", command=self.reset_data_root)
        self.btn_root_default.pack(side="left", padx=(4, 0))
        self.btn_root_open = ttk.Button(r_root2, text="打开快照文件夹", command=self.open_snap_dir)
        self.btn_root_open.pack(side="left", padx=(4, 0))
        self._tip(self.btn_root_apply, "把输入框里的路径设为保存位置：校验并创建 snapshots 子目录、确认可写后生效，并记住供下次启动使用。")
        self._tip(self.btn_root_default, "恢复为默认保存位置：程序所在目录（快照在 程序目录\\snapshots\\）。")
        self._tip(self.btn_root_open, "在资源管理器中打开当前快照目录（<数据根目录>\\snapshots\\：快照/自动保存/分析/稳定性/日志/批量/截图）。")
        self.lbl_root = self._mk_label(tab, text="", style="Muted.TLabel", wraplength=345, justify="left")
        self.lbl_root.pack(anchor="w", pady=(3, 0))
        self._refresh_root_label()

    # ---- 侧栏 Tab：处理（第二梯队） ----
    def _build_tab_processing(self):
        tab = self._new_tab("处理")

        ttk.Label(tab, text="曲线运算：A − B（差值谱）", style="Section.TLabel").pack(anchor="w")
        r = ttk.Frame(tab)
        r.pack(fill="x", pady=(4, 0))
        self.var_diff_on = tk.BooleanVar(value=False)
        chk_diff = ttk.Checkbutton(r, text="启用", variable=self.var_diff_on, command=self._on_diff)
        chk_diff.pack(side="left")
        self._tip(chk_diff, "开启后在主图叠加 A − B 差值曲线（紫红色），每次新扫描帧后更新。")
        ttk.Label(r, text="A", style="Muted.TLabel").pack(side="left", padx=(8, 3))
        self.var_diff_a = tk.StringVar(value="TRA")
        self.c_diff_a = ttk.Combobox(r, textvariable=self.var_diff_a, values=TRACES, width=5, state="readonly")
        self.c_diff_a.pack(side="left")
        self.c_diff_a.bind("<<ComboboxSelected>>", self._on_diff)
        self._tip(self.c_diff_a, "被减数轨迹 A。结果曲线定义在 A 的波长网格上。")
        ttk.Label(r, text="−", style="Muted.TLabel").pack(side="left", padx=(7, 3))
        self.var_diff_b = tk.StringVar(value="TRB")
        self.c_diff_b = ttk.Combobox(r, textvariable=self.var_diff_b, values=TRACES, width=5, state="readonly")
        self.c_diff_b.pack(side="left")
        self.c_diff_b.bind("<<ComboboxSelected>>", self._on_diff)
        self._tip(self.c_diff_b, "减数轨迹 B。程序自动读取 B 的谱并线性插值到 A 的波长网格。")
        self.lbl_diff = ttk.Label(tab, text="结果 = A − B（dB，即两谱功率电平差 / 比值）；B 插值到 A 的网格；"
                                            "任一侧为 -210 dBm 无效点处断开（NaN）；纵轴为 W 时差值曲线不显示。",
                                 style="Muted.TLabel", wraplength=345)
        self.lbl_diff.pack(anchor="w", pady=(3, 8))

        ttk.Label(tab, text="软件平滑（仅显示，不改原始数据）", style="Section.TLabel").pack(anchor="w")
        r2 = ttk.Frame(tab)
        r2.pack(fill="x", pady=(4, 0))
        self.var_smooth = tk.BooleanVar(value=False)
        chk_sm = ttk.Checkbutton(r2, text="显示平滑曲线", variable=self.var_smooth, command=self._on_smooth)
        chk_sm.pack(side="left")
        self._tip(chk_sm, "在主图上叠加一条青色平滑曲线（移动平均），用于降噪观察；原始黄色曲线和保存数据不受影响。")
        ttk.Label(r2, text="窗口 N 点", style="Muted.TLabel").pack(side="left", padx=(8, 3))
        self.e_smooth = ttk.Entry(r2, width=5)
        self.e_smooth.insert(0, "5")
        self.e_smooth.pack(side="left")
        self.e_smooth.bind("<Return>", lambda _e: self._on_smooth())
        self.e_smooth.bind("<FocusOut>", lambda _e: self._on_smooth())
        self._tip(self.e_smooth, "移动平均窗口点数 N（建议奇数 3~15；会限制在当前点数内）。回车或失去焦点生效。")
        ttk.Label(tab, text="对当前主轨迹做居中移动平均；-210 dBm 无效点先按有效点线性插值补齐再平滑；"
                            "仅叠加显示（青色线），不修改保存的原始数据。",
                  style="Muted.TLabel", wraplength=345).pack(anchor="w", pady=(3, 8))

        ttk.Label(tab, text="峰值居中 / 自动跟踪", style="Section.TLabel").pack(anchor="w")
        r3 = ttk.Frame(tab)
        r3.pack(fill="x", pady=(4, 0))
        self.btn_center = ttk.Button(r3, text="峰值居中一次", command=self.center_peak_once)
        self.btn_center.pack(side="left")
        self._tip(self.btn_center, "读取当前帧的最高峰波长（忽略 -210 无效点），把仪器扫描中心设到该波长（只改中心、跨度不变），随后扫描一帧。")
        self.var_auto_center = tk.BooleanVar(value=False)
        self.chk_auto_center = ttk.Checkbutton(r3, text="每次扫描后自动居中跟踪", variable=self.var_auto_center,
                                              command=self._on_auto_center)
        self.chk_auto_center.pack(side="left", padx=(8, 0))
        self._tip(self.chk_auto_center, "开启后每次扫描完成都求最高峰并把扫描中心移到该波长（偏差 > 0.01 nm 才重设），实现峰值跟踪；"
                                        "仅对 WRITE 轨迹生效，FIX 轨迹不执行。")
        ttk.Label(tab, text="“峰值居中一次”把最高峰移到扫描中心；开启自动跟踪后每帧自动重设中心并继续扫描"
                            "（仅 WRITE 轨迹；中心输入框会自动更新）。",
                  style="Muted.TLabel", wraplength=345).pack(anchor="w", pady=(3, 8))

        ttk.Label(tab, text="高速取数（二进制 REAL,64）", style="Section.TLabel").pack(anchor="w")
        r4 = ttk.Frame(tab)
        r4.pack(fill="x", pady=(4, 0))
        self.var_binary = tk.BooleanVar(value=True)
        chk_bin = ttk.Checkbutton(r4, text="使用二进制高速取数（推荐）", variable=self.var_binary, command=self._on_binary)
        chk_bin.pack(side="left")
        self._tip(chk_bin, "读取主轨迹时临时切换 :FORMat:DATA REAL,64，用 IEEE-488.2 定长块（小端 double）直接读 X/Y，读完切回 ASCII；\n"
                           "点数越多（如 50001 点）比 ASCII 文本越快。若读取失败自动回退 ASCII 并重连，可再次勾选重试。")
        self.lbl_bin = self._mk_label(tab, text="当前：等待首次读取", style="Muted.TLabel", wraplength=345)
        self.lbl_bin.pack(anchor="w", pady=(3, 0))
        self._mk_label(tab, text="仅主轨迹取数使用二进制；叠加/差值/分析仍用 ASCII。保存数据与 ASCII 完全一致（IEEE double 精度）。",
                  style="Muted.TLabel", wraplength=345).pack(anchor="w", pady=(2, 0))

    # ---- 侧栏 Tab：FFT（光谱 FFT 实时分析） ----
    def _build_tab_fft(self):
        tab = self._new_tab("FFT")
        ttk.Label(tab, text="光谱 FFT 实时分析（单边幅度谱）", style="Section.TLabel").pack(anchor="w")
        ttk.Label(tab, text="对当前主轨迹的线性功率做 去趋势 → 加窗 → FFT，实时提取光谱里的周期性结构"
                            "（标准具/FP 腔纹波、拍频等）。每来一帧新扫描自动重算；点“FFT 曲线窗口”看曲线。"
                            "勾选下方“对比通道”可同时叠加多条轨迹（TRA~TRG）对比 FFT。",
                  style="Muted.TLabel", wraplength=345, justify="left").pack(anchor="w", pady=(3, 6))

        r = ttk.Frame(tab)
        r.pack(fill="x")
        self.var_fft_on = tk.BooleanVar(value=True)
        self.chk_fft_on = ttk.Checkbutton(r, text="启用实时 FFT", variable=self.var_fft_on,
                                          command=self._on_fft_toggle)
        self.chk_fft_on.pack(side="left")
        self._tip(self.chk_fft_on, "勾选后每收到一帧新光谱（实时/单次/批量/温控采集帧）自动重算当前主轨迹 FFT 并刷新读数与 FFT 窗口；"
                                   "并且保存快照（手动 Ctrl+S / 自动保存）时会同步存 <主干>_FFT.csv + <主干>_FFT.png 到快照同目录；"
                                   "取消勾选只暂停自动更新与随存，已算结果保留，改动下方参数或点开窗口仍会重算一次。")
        self.btn_fft_win = ttk.Button(r, text="FFT 曲线窗口", command=self.show_fft_window)
        self.btn_fft_win.pack(side="left", padx=(8, 0))
        self._tip(self.btn_fft_win, "打开/置顶深色 FFT 曲线窗口：显示单边幅度谱并标注最强峰（f、周期）；关闭窗口只是隐藏，"
                                    "再次点击会按当前帧与当前设置重画。")
        self.btn_fft_export = ttk.Button(r, text="导出 CSV+PNG", command=self.fft_export)
        self.btn_fft_export.pack(side="left", padx=(6, 0))
        self._tip(self.btn_fft_export, "把当前 FFT 全部频点单独导出到 snapshots\\analysis\\fft_日期_时间_轨迹.csv（UTF-8-sig，可直接 Excel 打开）"
                                       "和同名 .png（当前横轴/纵轴/范围/峰值标注）；重名自动加 _2/_3。"
                                       "保存快照时若勾选“启用实时 FFT”，程序已自动随存 <主干>_FFT.csv/.png 到快照同目录，无需再点此按钮。")

        def add_row(label_text):
            row = ttk.Frame(tab)
            row.pack(fill="x", pady=(5, 0))
            ttk.Label(row, text=label_text, style="Muted.TLabel").pack(side="left", padx=(0, 6))
            return row

        r_win = add_row("窗函数")
        self.c_fft_winfunc = ttk.Combobox(r_win, values=[l for l, _ in FFT_WINDOW_OPTS], state="readonly", width=15)
        self.c_fft_winfunc.set(FFT_WINDOW_OPTS[0][0])
        self.c_fft_winfunc.pack(side="left")
        self.c_fft_winfunc.bind("<<ComboboxSelected>>", self._on_fft_opt)
        self._tip(self.c_fft_winfunc, "FFT 窗函数（默认汉宁 Hann）：汉宁/汉明/布莱克曼压低截断旁瓣、减少假峰，布莱克曼旁瓣最低；"
                                      "矩形不加窗主瓣最窄、频率分辨最好但旁瓣泄漏大。切换立即重算。")

        r_det = add_row("去趋势")
        self.c_fft_detrend = ttk.Combobox(r_det, values=[l for l, _ in FFT_DETREND_OPTS], state="readonly", width=15)
        self.c_fft_detrend.set(FFT_DETREND_OPTS[0][0])
        self.c_fft_detrend.pack(side="left")
        self.c_fft_detrend.bind("<<ComboboxSelected>>", self._on_fft_opt)
        self._tip(self.c_fft_detrend, "FFT 前去趋势：去均值=减掉平均功率（去直流）；线性去趋势=再减最小二乘直线，"
                                      "能压低整体倾斜/宽峰包络造成的低频残留；不去除=原始线性功率直接 FFT。")

        r_x = add_row("横轴")
        self.c_fft_x = ttk.Combobox(r_x, values=[l for l, _ in FFT_X_OPTS], state="readonly", width=15)
        self.c_fft_x.set(FFT_X_OPTS[0][0])
        self.c_fft_x.pack(side="left")
        self.c_fft_x.bind("<<ComboboxSelected>>", self._on_fft_opt)
        self._tip(self.c_fft_x, "FFT 图横轴：空间频率 f (1/nm，f=k/(N·Δλ)) / 等效光程差 OPD (µm，λ0²·f，λ0=跨度中点波长) / "
                                "周期 Δλ (nm，对数横轴)。三者一一对应；选“周期”时用对数横轴避免小周期区被压缩。")

        r_y = add_row("纵轴")
        self.c_fft_y = ttk.Combobox(r_y, values=[l for l, _ in FFT_Y_OPTS], state="readonly", width=15)
        self.c_fft_y.set(FFT_Y_OPTS[0][0])
        self.c_fft_y.pack(side="left")
        self.c_fft_y.bind("<<ComboboxSelected>>", self._on_fft_opt)
        self._tip(self.c_fft_y, "FFT 图纵轴：相对峰值 dB（默认，峰值 0 dB，看弱峰最清楚）/ "
                                "幅度 dBm（20log10(A/1mW)）/ 线性幅度 mW。")

        r_rng = add_row("动态范围 dB")
        self.e_fft_range = ttk.Entry(r_rng, width=5)
        self.e_fft_range.insert(0, "80")
        self.e_fft_range.pack(side="left")
        self.e_fft_range.bind("<Return>", self._on_fft_opt)
        self.e_fft_range.bind("<FocusOut>", self._on_fft_opt)
        self._tip(self.e_fft_range, "对数纵轴显示范围 10~200 dB（默认 80）：峰值下方显示多少 dB；回车或离开输入框生效。")

        r_fr = add_row("频率范围 1/nm")
        self.e_fft_fmin = ttk.Entry(r_fr, width=6)
        self.e_fft_fmin.insert(0, "0")
        self.e_fft_fmin.pack(side="left")
        ttk.Label(r_fr, text="~", style="Muted.TLabel").pack(side="left", padx=(4, 4))
        self.e_fft_fmax = ttk.Entry(r_fr, width=6)
        self.e_fft_fmax.pack(side="left")
        ttk.Label(r_fr, text="（上限空=自动）", style="Muted.TLabel").pack(side="left", padx=(4, 0))
        self.e_fft_fmin.bind("<Return>", self._on_fft_opt)
        self.e_fft_fmin.bind("<FocusOut>", self._on_fft_opt)
        self.e_fft_fmax.bind("<Return>", self._on_fft_opt)
        self.e_fft_fmax.bind("<FocusOut>", self._on_fft_opt)
        self._tip(self.e_fft_fmin, "FFT 显示频率下限 f_min (1/nm)，默认 0；回车或离开输入框生效。")
        self._tip(self.e_fft_fmax, "FFT 显示频率上限 f_max (1/nm)；留空=自动：min(Nyquist=1/(2Δλ), 1/(2×分辨率RBW))，"
                                   "即不超过光谱仪光学分辨率对应的频率。回车或离开输入框生效。")

        # ---- 多通道 FFT 对比（TRA~TRG 叠加）----
        ttk.Label(tab, text="多通道 FFT 对比（同时叠加多条轨迹）", style="Section.TLabel").pack(anchor="w", pady=(9, 1))
        self.var_fft_tr = {}
        r_c1 = ttk.Frame(tab)
        r_c1.pack(fill="x", pady=(1, 0))
        ttk.Label(r_c1, text="对比通道", style="Muted.TLabel").pack(side="left", padx=(0, 5))
        r_c2 = ttk.Frame(tab)
        r_c2.pack(fill="x", pady=(2, 0))
        ttk.Label(r_c2, text="（可多选）", style="Muted.TLabel").pack(side="left", padx=(0, 5))
        for i, tr in enumerate(TRACES):
            v = tk.BooleanVar(value=False)
            self.var_fft_tr[tr] = v
            parent = r_c1 if i < 4 else r_c2
            cb = ttk.Checkbutton(parent, text=tr, variable=v, command=self._on_fft_multi_change)
            cb.pack(side="left", padx=(0, 4))
            self._tip(cb, f"勾选 {tr} 参与多通道 FFT 对比：勾选后立即读取该轨迹当前数据并计算；"
                          "之后每来一帧新光谱自动重读各通道并叠加到同一张 FFT 图（FIX 属性读到的是冻结数据）；"
                          "保存快照时会随存 <主干>_FFT_多通道.csv/.png 到快照同目录。")
        r_ftm = ttk.Frame(tab)
        r_ftm.pack(fill="x", pady=(4, 0))
        self.btn_fft_grab = ttk.Button(r_ftm, text="抓取并对比", command=self.fft_multi_grab)
        self.btn_fft_grab.pack(side="left")
        self._tip(self.btn_fft_grab, "立即从仪器读取已勾选通道的当前数据（只读 :TRACe:X?/:Y?，不切换 ACTive、不改属性），"
                                     "按当前窗函数/去趋势分别计算 FFT 并叠加显示。")
        self.btn_fft_multi_export = ttk.Button(r_ftm, text="导出对比 CSV+PNG", command=self.fft_multi_export)
        self.btn_fft_multi_export.pack(side="left", padx=(5, 0))
        self._tip(self.btn_fft_multi_export, "把多通道 FFT 叠加结果单独导出到 snapshots\\analysis\\fft_multi_日期_时间.csv（长表：每通道每频点一行）"
                                              "和同名 .png（叠加曲线+图例）；重名自动加 _2/_3。"
                                              "保存快照时若已勾选对比通道，程序已自动随存 <主干>_FFT_多通道.csv/.png 到快照同目录。")
        self.lbl_fft_multi = self._mk_label(tab, text="多通道对比：未勾选通道（勾选 TRA~TRG 启用随帧叠加）",
                                       style="Muted.TLabel", wraplength=345, justify="left")
        self.lbl_fft_multi.pack(anchor="w", pady=(4, 0))

        self.lbl_fft_state = self._mk_label(tab, text="FFT：等待光谱数据 ...", style="Muted.TLabel",
                                       wraplength=345, justify="left")
        self.lbl_fft_state.pack(anchor="w", pady=(7, 2))

        self.txt_fft = self._make_text(tab, 20)
        self.txt_fft.pack(fill="both", expand=True, pady=(2, 4))
        self._set_text(self.txt_fft,
                       "启用实时 FFT 后，每收到一帧光谱会自动计算单边幅度谱，并在这里列出最强周期峰。\n"
                       "点“FFT 曲线窗口”查看曲线；点“导出 CSV+PNG”把当前 FFT 结果单独存到 snapshots\\analysis\\。\n"
                       "保存快照（Ctrl+S / 自动保存）时若勾选了“启用实时 FFT”/“对比通道”，会同步在快照同目录同主干存："
                       "<主干>_FFT.csv + <主干>_FFT.png（单通道）；多通道再加 <主干>_FFT_多通道.csv + <主干>_FFT_多通道.png。\n"
                       "多通道对比：勾选 TRA~TRG（可多选）后自动叠加各通道 FFT（每帧自动刷新）；"
                       "点“抓取并对比”立即读取各通道当前数据，点“导出对比 CSV+PNG”单独保存长表+叠加图。\n"
                       "横轴/纵轴/窗函数/去趋势等参数一改立即按当前帧重算。")

        ttk.Label(tab, text="原理：P=10^(dBm/10)（-210 dBm 无效点按 0）→ 去趋势 → 乘窗 → FFT；"
                            "单边幅度 A(f)=2|X(f)|/Σw，f=k/(N·Δλ)。周期 Δλ=1/f；等效光程差 OPD=λ0²·f（λ0=跨度中点波长，µm）；"
                            "若为 FP 标准具纹波：OPD=λ²/Δλ，腔长 L=OPD/(2·n_g)。只做电脑端计算，不改仪器；"
                            "保存快照时按勾选情况把 FFT 数据/图随光谱一起存入快照同目录。",
                  style="Muted.TLabel", wraplength=345, justify="left").pack(anchor="w", pady=(2, 0))

    # ---- 侧栏 Tab：稳定性 ----
    def _build_tab_stability(self):
        tab = self._new_tab("稳定性")
        ttk.Label(tab, text="稳定性时间序列记录", style="Section.TLabel").pack(anchor="w")
        ttk.Label(tab, text="每个新扫描帧记录一次：峰值功率、峰值波长、积分总功率（FIX 冻结帧不记录）。"
                            "CSV 保存在 snapshots 目录，曲线显示在独立窗口。",
                  style="Muted.TLabel", wraplength=345).pack(anchor="w", pady=(4, 6))
        r = ttk.Frame(tab)
        r.pack(fill="x")
        self.btn_stab_start = ttk.Button(r, text="开始记录", command=self.start_stability)
        self.btn_stab_start.pack(side="left")
        self._tip(self.btn_stab_start, "新建 snapshots\\stability_时间.csv 并开始记录：每个新扫描帧追加一行，同时打开三通道曲线窗口。")
        self.btn_stab_stop = ttk.Button(r, text="停止记录", command=self.stop_stability, state="disabled")
        self.btn_stab_stop.pack(side="left", padx=(5, 0))
        self._tip(self.btn_stab_stop, "停止记录并关闭 CSV 文件（已写入的样本保留），窗口中的历史曲线仍可查看。")
        b_win = ttk.Button(r, text="曲线窗口", command=self.show_stability_window)
        b_win.pack(side="left", padx=(5, 0))
        self._tip(b_win, "显示/置前稳定性曲线窗口：上=峰值功率、中=峰值波长、下=积分总功率随时间变化。")
        self.txt_stab = self._make_text(tab, 12)
        self.txt_stab.pack(fill="x", pady=(6, 0))
        self._set_text(self.txt_stab, "尚未开始记录。\n点“开始记录”后，每来一帧新扫描数据自动累加一个样本。")

    # ---- 侧栏 Tab：批量扫描 ----
    def _build_tab_batch(self):
        tab = self._new_tab("批量")
        ttk.Label(tab, text="批量扫描（按条件列表自动测量）", style="Section.TLabel").pack(anchor="w")
        ttk.Label(tab, text="每行一组条件：程序依次「改测量条件 → 扫描 → 保存 CSV/PNG/JSON」→ 下一组，"
                            "结束后生成汇总表。仅 WRITE 轨迹可批量扫描（FIX 冻结不扫描）；"
                            "批量期间自动暂停实时并暂时忽略其它操作；结束时仪器保留最后一组条件。",
                  style="Muted.TLabel", wraplength=345, justify="left").pack(anchor="w", pady=(3, 4))
        ttk.Label(tab, text="每行格式（逗号/制表符分隔，标签可省略，# 开头忽略）：\n"
                            "标签, 中心nm, 跨度nm, 分辨率nm, 灵敏度, 点数[, 重复次数]\n"
                            "示例：\n"
                            "1565粗扫, 1565, 20, 0.2, NORM, 2001\n"
                            "1565精扫, 1565, 20, 0.05, MID, 10001, 2",
                  style="Muted.TLabel", wraplength=345, justify="left").pack(anchor="w", pady=(0, 4))

        box = ttk.Frame(tab)
        box.pack(fill="x", pady=(0, 4))
        box.columnconfigure(0, weight=1)
        box.rowconfigure(0, weight=1)
        self.txt_batch_in = tk.Text(box, height=7, width=1, bg=FIELD, fg=FG, insertbackground=FG,
                                    relief="flat", highlightthickness=1, highlightbackground=BORDER,
                                    highlightcolor=BORDER, font=("Consolas", 9), wrap="none",
                                    selectbackground="#264f78", bd=0, padx=4, pady=3)
        self.txt_batch_in.grid(row=0, column=0, sticky="nsew")
        vsb = ttk.Scrollbar(box, orient="vertical", command=self.txt_batch_in.yview)
        vsb.grid(row=0, column=1, sticky="ns")
        hsb = ttk.Scrollbar(box, orient="horizontal", command=self.txt_batch_in.xview)
        hsb.grid(row=1, column=0, sticky="ew")
        self.txt_batch_in.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self._tip(self.txt_batch_in, "批量条件列表：每行一组（标签可省略，重复次数默认 1）。可从 Excel 复制粘贴（制表符分隔），\n"
                                     "也可点“导入列表…”。开始前会逐行校验并在下方提示错误行号。")

        r1 = ttk.Frame(tab)
        r1.pack(fill="x")
        b_fill = ttk.Button(r1, text="填入当前条件", command=self._batch_fill_current)
        b_fill.pack(side="left")
        self._tip(b_fill, "把上方“测量条件行”当前的中心/跨度/分辨率/灵敏度/点数追加为列表最后一行（标签“当前条件”）。")
        b_imp = ttk.Button(r1, text="导入列表…", command=self._batch_import)
        b_imp.pack(side="left", padx=(5, 0))
        self._tip(b_imp, "从文本/CSV 文件读入条件列表到编辑框（支持逗号或制表符分隔，每行一组）。")
        b_exp = ttk.Button(r1, text="导出列表…", command=self._batch_export)
        b_exp.pack(side="left", padx=(5, 0))
        self._tip(b_exp, "把编辑框里的条件列表保存为文本文件，方便下次导入。")

        r2 = ttk.Frame(tab)
        r2.pack(fill="x", pady=(4, 0))
        b_clr = ttk.Button(r2, text="清空", command=self._batch_clear)
        b_clr.pack(side="left")
        self._tip(b_clr, "清空条件列表编辑框。")
        self.var_batch_png = tk.BooleanVar(value=True)
        chk_png = ttk.Checkbutton(r2, text="每组保存 PNG 曲线图", variable=self.var_batch_png)
        chk_png.pack(side="left", padx=(10, 0))
        self._tip(chk_png, "勾选：每组另存一张带标题（条件/峰值）的曲线图 PNG；取消则只存 CSV 与 JSON（更快、占空间更小）。")

        r3 = ttk.Frame(tab)
        r3.pack(fill="x", pady=(4, 0))
        self.btn_batch_start = ttk.Button(r3, text="开始批量", style="Accent.TButton", command=self.start_batch)
        self.btn_batch_start.pack(side="left")
        self._tip(self.btn_batch_start, "校验条件列表 → 暂停实时 → 依次对每组改测量条件、扫描、保存 CSV/PNG/JSON，"
                                        "并实时写入 snapshots\\batch_时间\\汇总.csv。")
        self.btn_batch_stop = ttk.Button(r3, text="停止批量", command=self.stop_batch, state="disabled")
        self.btn_batch_stop.pack(side="left", padx=(5, 0))
        self._tip(self.btn_batch_stop, "停止批量：向仪器发送 :ABORt 中止当前扫描，已完成的结果与汇总保留，未执行的组跳过。")
        self.btn_batch_dir = ttk.Button(r3, text="打开批量文件夹", command=self.open_batch_dir)
        self.btn_batch_dir.pack(side="left", padx=(5, 0))
        self._tip(self.btn_batch_dir, "在资源管理器中打开最近一次批量扫描输出目录（snapshots\\batch_时间\\）。")

        self.pb_batch = ttk.Progressbar(tab, mode="determinate", maximum=1, value=0)
        self.pb_batch.pack(fill="x", pady=(6, 2))
        self.lbl_batch = self._mk_label(tab, text="空闲", style="Muted.TLabel", wraplength=345, justify="left")
        self.lbl_batch.pack(anchor="w")
        self.txt_batch_out = self._make_text(tab, 10)
        self.txt_batch_out.pack(fill="x", pady=(4, 0))
        self._set_text(self.txt_batch_out, "尚未运行批量扫描。\n编辑上方条件列表后点“开始批量”。\n"
                                           "输出：snapshots\\batch_日期_时间\\（每组 CSV/PNG/JSON + 汇总.csv）")

    # ---- 侧栏 Tab：仪器文件（第 15 项）----
    def _build_tab_files(self):
        tab = self._new_tab("文件")
        ttk.Label(tab, text="仪器文件管理（内部内存 / USB）", style="Section.TLabel").pack(anchor="w")
        ttk.Label(tab, text="浏览 AQ6375 内部存储器或 USB 存储器里的文件并批量下载到电脑。"
                            "下载的是仪器上的原始文件字节；同名文件已存在时自动加 _2/_3，不覆盖。"
                            "只读操作：不删除、不改名、不上传。",
                  style="Muted.TLabel", wraplength=345, justify="left").pack(anchor="w", pady=(3, 4))
        r1 = ttk.Frame(tab)
        r1.pack(fill="x")
        ttk.Label(r1, text="存储器", style="Muted.TLabel").pack(side="left", padx=(0, 4))
        self.var_mmem_drive = tk.StringVar(value="内部内存 INT")
        self.c_mmem_drive = ttk.Combobox(r1, textvariable=self.var_mmem_drive, width=13, state="readonly",
                                         values=["内部内存 INT", "USB 存储器 EXT"])
        self.c_mmem_drive.pack(side="left")
        self.c_mmem_drive.bind("<<ComboboxSelected>>", self._on_mmem_drive)
        self._tip(self.c_mmem_drive, "选择要浏览的存储器：INT=仪器内部内存；EXT=USB 存储器（需插入 FAT32 格式 U 盘，未插入时会提示）。")
        self.btn_mmem_refresh = ttk.Button(r1, text="刷新列表", command=self.mmem_refresh)
        self.btn_mmem_refresh.pack(side="left", padx=(6, 0))
        self._tip(self.btn_mmem_refresh, "读取所选存储器的文件列表与剩余空间（:MMEMory:CDRive → :MMEMory:CATalog?）。")

        r2 = ttk.Frame(tab)
        r2.pack(fill="x", pady=(4, 0))
        ttk.Label(r2, text="显示", style="Muted.TLabel").pack(side="left", padx=(0, 4))
        self.var_mmem_filter = tk.StringVar(value="全部")
        self.c_mmem_filter = ttk.Combobox(r2, textvariable=self.var_mmem_filter, width=6, state="readonly",
                                          values=["全部", "CSV", "BMP", "其他"])
        self.c_mmem_filter.pack(side="left")
        self.c_mmem_filter.bind("<<ComboboxSelected>>", self._on_mmem_filter)
        self._tip(self.c_mmem_filter, "按扩展名筛选列表显示（只影响显示与“下载全部”，不改变仪器上的文件）。")
        self.lbl_mmem_info = ttk.Label(r2, text="尚未读取列表", style="Muted.TLabel")
        self.lbl_mmem_info.pack(side="left", padx=(8, 0))

        lbf = ttk.Frame(tab)
        lbf.pack(fill="x", pady=(4, 0))
        lbf.columnconfigure(0, weight=1)
        self.tree_mmem = ttk.Treeview(lbf, columns=("name", "type"), show="headings", height=9,
                                      selectmode="extended")
        self.tree_mmem.heading("name", text="文件名（可 Ctrl/Shift 多选）")
        self.tree_mmem.heading("type", text="类型")
        self.tree_mmem.column("name", width=230, anchor="w")
        self.tree_mmem.column("type", width=55, anchor="center", stretch=False)
        self.tree_mmem.grid(row=0, column=0, sticky="nsew")
        vsb = ttk.Scrollbar(lbf, orient="vertical", command=self.tree_mmem.yview)
        vsb.grid(row=0, column=1, sticky="ns")
        self.tree_mmem.configure(yscrollcommand=vsb.set)
        self.tree_mmem.bind("<Double-1>", self._on_mmem_double)
        self._tip(self.tree_mmem, "仪器上的文件列表：单击选中，Ctrl/Shift 可多选；双击可下载选中的文件。")

        r3 = ttk.Frame(tab)
        r3.pack(fill="x", pady=(4, 0))
        self.btn_mmem_dl_sel = ttk.Button(r3, text="下载选中", command=self.mmem_download_selected)
        self.btn_mmem_dl_sel.pack(side="left")
        self._tip(self.btn_mmem_dl_sel, "把列表里选中的文件逐个下载到 instrument_files\\INT（或 EXT）\\，保留原始字节。")
        self.btn_mmem_dl_all = ttk.Button(r3, text="下载全部", command=self.mmem_download_all)
        self.btn_mmem_dl_all.pack(side="left", padx=(5, 0))
        self._tip(self.btn_mmem_dl_all, "下载当前列表显示的全部文件（受“显示”筛选影响，例如选 CSV 就只下 CSV）；同名不覆盖，自动加 _2。")
        self.btn_mmem_dir = ttk.Button(r3, text="打开文件夹", command=self.open_mmem_dir)
        self.btn_mmem_dir.pack(side="left", padx=(5, 0))
        self._tip(self.btn_mmem_dir, "在资源管理器中打开下载目录 instrument_files\\。")

        self.lbl_mmem_status = self._mk_label(tab, text="目的文件夹：instrument_files\\INT", style="Muted.TLabel", wraplength=345)
        self.lbl_mmem_status.pack(anchor="w", pady=(4, 0))
        self.txt_mmem = self._make_text(tab, 9)
        self.txt_mmem.pack(fill="x", pady=(4, 0))
        self._set_text(self.txt_mmem, "尚未读取文件列表。\n选好存储器后点“刷新列表”；支持批量下载，单个文件上限约 1 MB。\n"
                                      "输出目录：程序目录 instrument_files\\INT（或 EXT）\\")

    # ---- 侧栏 Tab：马弗炉程序联动（第 17 项）----
    def _build_tab_temp(self):
        tab = self._new_tab("温控")
        ttk.Label(tab, text="马弗炉程序联动（第 17 项：到点自动采集）", style="Section.TLabel").pack(anchor="w")
        ttk.Label(tab,
                  text="按炉子 CTC 温度程序推算各段时刻，到所选保温段中点自动做一次单次扫描并保存 CSV/PNG/JSON"
                       "（按电脑时钟计时，非炉温反馈；控件作用见 F1“功能说明·九”）。",
                  style="Muted.TLabel", wraplength=345, justify="left").pack(anchor="w", pady=(3, 3))

        ttk.Label(tab, text="只填数字（照说明书从上到下，每行两个：温度 时间）：\n"
                            "  例：0 45 / 450 20 / 450 65 / 1100 30 / 1100 60 / 500 -121\n"
                            "  相邻温度相同=保温段；最后时间填负数(如 -121)=结束码。",
                  style="Muted.TLabel", wraplength=345, justify="left").pack(anchor="w", pady=(0, 3))

        box = ttk.Frame(tab)
        box.pack(fill="x", pady=(0, 4))
        box.columnconfigure(0, weight=1)
        self.txt_temp_in = tk.Text(box, height=6, width=1, bg=FIELD, fg=FG, insertbackground=FG,
                                   relief="flat", highlightthickness=1, highlightbackground=BORDER,
                                   highlightcolor=BORDER, font=("Consolas", 9), wrap="none",
                                   selectbackground="#264f78", bd=0, padx=4, pady=3)
        self.txt_temp_in.grid(row=0, column=0, sticky="nsew")
        vsb = ttk.Scrollbar(box, orient="vertical", command=self.txt_temp_in.yview)
        vsb.grid(row=0, column=1, sticky="ns")
        self.txt_temp_in.configure(yscrollcommand=vsb.set)
        self.txt_temp_in.insert("1.0", TEMP_PROGRAM_EXAMPLE)
        self._tip(self.txt_temp_in, "炉子温度程序：按说明书顺序只填数字，每行两个（折点温度 SP、该段运行时间 T 分钟，T 单位分钟），"
                                     "例如 0 45 / 450 20 / 450 65 ...；也可每行一个数或全用空格/逗号隔开（顺序固定 SP1,T1,SP2,T2,...），"
                                     "也可兼容带提示符写法 SP1=0 T1=45 ...（顺序任意）。相邻温度相同判为保温段；最后一个 T 为负数（如 -121）是结束码。"
                                     "改完点“解析程序”。")

        r_btn = ttk.Frame(tab)
        r_btn.pack(fill="x")
        self.btn_temp_parse = ttk.Button(r_btn, text="解析程序", command=self._on_temp_parse)
        self.btn_temp_parse.pack(side="left")
        self._tip(self.btn_temp_parse, "解析炉子程序 → 计算每段起止分钟/升温速率/保温段 → 重建可勾选的段列表与采集计划；有错会列出原因。")
        self.btn_temp_example = ttk.Button(r_btn, text="填入示例", command=self._temp_fill_example)
        self.btn_temp_example.pack(side="left", padx=(5, 0))
        self._tip(self.btn_temp_example, "把说明书里的示例程序（0→450 保温 20min→1100 保温 30min→500，T6=-121）填入编辑框并解析。")
        self.btn_temp_clear = ttk.Button(r_btn, text="清空", command=self._temp_clear)
        self.btn_temp_clear.pack(side="left", padx=(5, 0))
        self._tip(self.btn_temp_clear, "清空炉子程序编辑框（同时清空段勾选与采集计划）。")

        self.lbl_temp_prog = self._mk_label(tab, text="", style="Muted.TLabel", wraplength=345, justify="left")
        self.lbl_temp_prog.pack(anchor="w", pady=(4, 2))
        self.temp_seg_frame = ttk.Frame(tab)
        self.temp_seg_frame.pack(fill="x", pady=(0, 2))

        r_pos = ttk.Frame(tab)
        r_pos.pack(fill="x", pady=(2, 0))
        ttk.Label(r_pos, text="取点位置", style="Muted.TLabel").pack(side="left", padx=(0, 3))
        self.e_temp_pos = ttk.Entry(r_pos, width=4)
        self.e_temp_pos.insert(0, "50")
        self.e_temp_pos.pack(side="left")
        ttk.Label(r_pos, text="% (中点)", style="Muted.TLabel").pack(side="left", padx=(3, 10))
        self._tip(self.e_temp_pos, "在选中的程序段内按段时长百分比取点：50=段中点（默认，适合保温段）；例如 80 表示段进行到 80% 时采集。范围 1~99。")
        self._tip(r_pos, "段内取点位置（%）：50 为段中点；适用于所有勾选的段。改完回车或点“解析程序”刷新计划。")

        ttk.Label(r_pos, text="启动时刻", style="Muted.TLabel").pack(side="left", padx=(0, 3))
        self.e_temp_start = ttk.Entry(r_pos, width=9)
        self.e_temp_start.pack(side="left")
        self._tip(self.e_temp_start, "炉子实际启动的时钟时刻（HH:MM:SS 或 HH:MM），留空 = 点“开始联动”的此刻。"
                                     "填未来时刻会等到点后按计划执行；填今天已过去的时刻按程序已运行量计算（若按程序算已结束则改按明天该时刻）。")

        r_ctl = ttk.Frame(tab)
        r_ctl.pack(fill="x", pady=(5, 0))
        self.btn_temp_start = ttk.Button(r_ctl, text="开始联动", style="Accent.TButton", command=self.start_temp_link)
        self.btn_temp_start.pack(side="left")
        self._tip(self.btn_temp_start, "开始温控联动：先校验程序/勾选段/轨迹属性（须为 WRITE），自动暂停实时；"
                                       "到每个采集点自动触发单次扫描并保存 CSV/PNG/JSON，同时实时更新采集记录.csv。")
        self.btn_temp_stop = ttk.Button(r_ctl, text="停止联动", command=self.stop_temp_link, state="disabled")
        self.btn_temp_stop.pack(side="left", padx=(5, 0))
        self._tip(self.btn_temp_stop, "停止温控联动：未执行的采集点标为已取消；正在等待的采集标为已停止（那一帧扫描若已完成仍会显示在主图，但不保存）。")
        self.btn_temp_dir = ttk.Button(r_ctl, text="打开输出文件夹", command=self.open_temp_dir)
        self.btn_temp_dir.pack(side="left", padx=(5, 0))
        self._tip(self.btn_temp_dir, "在资源管理器中打开最近一次温控输出目录 snapshots\\temp_日期_时间\\（单点 CSV/PNG/JSON、程序段.csv、采集记录.csv）。")

        self.pb_temp = ttk.Progressbar(tab, mode="determinate", maximum=100.0, value=0)
        self.pb_temp.pack(fill="x", pady=(6, 2))
        self.lbl_temp_run = self._mk_label(tab, text="尚未开始：先解析炉子程序并勾选要采集的段。", style="Muted.TLabel",
                                      wraplength=345, justify="left")
        self.lbl_temp_run.pack(anchor="w")

        tf = ttk.Frame(tab)
        tf.pack(fill="x", pady=(4, 0))
        tf.columnconfigure(0, weight=1)
        self.tree_temp = ttk.Treeview(tf, columns=("no", "seg", "cond", "point", "clock", "status"),
                                      show="headings", height=5)
        for col, txt, wdt, anc in (("no", "#", 22, "center"), ("seg", "段", 26, "center"),
                                   ("cond", "程序段条件", 130, "w"), ("point", "取点min", 46, "center"),
                                   ("clock", "计划时刻", 56, "center"), ("status", "状态", 54, "center")):
            self.tree_temp.heading(col, text=txt)
            self.tree_temp.column(col, width=wdt, anchor=anc, stretch=False)
        self.tree_temp.grid(row=0, column=0, sticky="nsew")
        vsb2 = ttk.Scrollbar(tf, orient="vertical", command=self.tree_temp.yview)
        vsb2.grid(row=0, column=1, sticky="ns")
        self.tree_temp.configure(yscrollcommand=vsb2.set)
        self._tip(self.tree_temp, "采集计划与状态：每行一个采集点（序号 # 与输出文件名前缀一致）；“计划时刻”=炉子启动时刻 + 程序累计分钟；"
                                  "状态：待执行/采集中/已保存/跳过（错过所在段）/失败/已取消。")

        self.txt_temp_log = self._make_text(tab, 6)
        self.txt_temp_log.pack(fill="x", pady=(5, 0))
        self._set_text(self.txt_temp_log,
                       "尚未开始联动。\n"
                       "1) 照炉子说明书从上到下只填数字（每行：温度 时间）→ 点“解析程序”，勾选要采集的段（默认勾选全部保温段）；\n"
                       "2) 启动炉子程序时（或“启动时刻”填实际启动的 HH:MM:SS）点“开始联动”；\n"
                       "3) 到点自动单次扫描并保存到 snapshots\\temp_日期_时间\\：001_段2_保温_450C.csv/.png/.json + 采集记录.csv。")
        self.e_temp_pos.bind("<Return>", lambda e: self._temp_update_plan_preview())
        self.e_temp_pos.bind("<FocusOut>", lambda e: self._temp_update_plan_preview())
        self.e_temp_start.bind("<Return>", lambda e: self._temp_update_plan_preview())
        self.e_temp_start.bind("<FocusOut>", lambda e: self._temp_update_plan_preview())
        self._on_temp_parse(silent=True)

    # ---------- 快捷键 ----------
    def _is_text_input(self, wdg) -> bool:
        """该控件是否是可编辑的文字输入框（只有这种情况下空格应作为普通字符输入）。"""
        if wdg is None:
            return False
        try:
            cls = wdg.winfo_class()
        except Exception:
            return False
        if cls in ("Entry", "TEntry", "Text", "Spinbox", "TSpinbox", "TCombobox"):
            try:
                state = str(wdg.cget("state"))
            except Exception:
                state = "normal" if cls in ("Entry", "TEntry", "Text", "Spinbox", "TSpinbox") else "readonly"
            return state not in ("readonly", "disabled")
        return False

    def _typing(self) -> bool:
        try:
            wdg = self.root.focus_get()
        except Exception:
            return False
        return self._is_text_input(wdg)

    def _walk_widgets(self, wdg):
        yield wdg
        try:
            children = wdg.winfo_children()
        except Exception:
            return
        for c in children:
            yield from self._walk_widgets(c)

    def _on_space(self, event=None):
        """空格统一触发 开始/暂停实时；仅当事件来自可编辑输入框时放行给输入框。"""
        wdg = getattr(event, "widget", None)
        if wdg is not None and wdg is not self.root and self._is_text_input(wdg):
            return None
        self.toggle_live()
        return "break"

    def _bind_keys(self):
        self.root.bind("<space>", self._on_space)
        # 按钮 / 只读下拉框 / 复选框 / 画布等控件自身会用空格触发默认动作（按钮按下、展开下拉等），
        # 在控件级抢先拦截并 "break"，保证空格只切换一次实时开关，不会和控件默认动作叠加或失效。
        for w in self._walk_widgets(self.root):
            try:
                cls = w.winfo_class()
            except Exception:
                continue
            if w is self.root or cls not in ("TButton", "Button", "TCheckbutton", "Checkbutton",
                                              "TRadiobutton", "Radiobutton", "TCombobox",
                                              "Canvas", "TNotebook", "Treeview"):
                continue
            w.bind("<space>", self._on_space, add="+")
        self.root.bind("<Control-s>", lambda e: self.save_snapshot())
        self.root.bind("<Control-S>", lambda e: self.save_snapshot())
        self.root.bind("<F5>", lambda e: self.single_now())
        self.root.bind("<F1>", lambda e: self.show_help())
        self.root.bind_all("<MouseWheel>", self._on_mousewheel)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        # 窗口尺寸变化（含首次映射/最大化）：按侧栏实际宽度重算标签换行宽度，防止文字被截断
        self._wrap_after = None
        self._wrap_last_size = (0, 0)

        def _do_sync_wraps():
            self._wrap_after = None
            try:
                self._sync_wraps()
            except Exception:
                pass

        def _on_root_cfg(event=None):
            try:
                size = (int(event.width), int(event.height))
            except Exception:
                size = None
            if size is not None and size == self._wrap_last_size:
                return
            if size is not None:
                self._wrap_last_size = size
            if self._wrap_after is not None:
                return
            self._wrap_after = self.root.after(80, _do_sync_wraps)

        self._do_sync_wraps = _do_sync_wraps
        self.root.bind("<Configure>", _on_root_cfg, add="+")
        self.root.after(150, _do_sync_wraps)

    def _on_mousewheel(self, event):
        try:
            x, y = self.root.winfo_pointerxy()
            nx, ny = self.nb.winfo_rootx(), self.nb.winfo_rooty()
            if nx <= x <= nx + self.nb.winfo_width() and ny <= y <= ny + self.nb.winfo_height():
                tab = self.nb.nametowidget(self.nb.select())
                if hasattr(tab, "scroll_wheel"):
                    tab.scroll_wheel(event.delta)
        except Exception:
            pass

    # ---------- 操作：连接 / 测量 ----------
    def _set_msg(self, text):
        self.lbl_msg.configure(text=text)

    def toggle_live(self):
        if self.batch_running:
            self._set_msg("批量扫描运行中：请等批量结束，或先到“批量”页点“停止批量”，再开始实时")
            return
        self.live = not self.live
        self.w.set_live(self.live)
        if self.live:
            self.btn_live.configure(text="暂停实时 (空格)")
            self._set_msg("实时监测中：每完成一次扫描自动刷新曲线；按 Ctrl+S 或点“保存快照”随时保存")
        else:
            self.btn_live.configure(text="开始实时 (空格)")
            self._set_msg("已暂停刷新（仪器仍保持远程连接；可单次扫描或保存当前快照，关闭窗口即释放仪器）")

    def single_now(self):
        if self._batch_busy():
            return
        self.w.request_single()
        self._set_msg("已请求单次扫描 ...")

    def _on_trace(self, _event=None):
        if self.batch_running:
            if self.frame and self.frame[2]:
                self.var_trace.set(self.frame[2])
            self._set_msg("批量扫描运行中：不能切换轨迹；请等批量结束或先停止批量")
            return
        tr = self.var_trace.get()
        if tr:
            self.w.set_trace(tr)
            self._set_msg(f"正在切换轨迹 {tr}：设为激活轨迹，保留其原有属性（不自动修改）...")

    def _on_attr(self, _event=None):
        if self.batch_running:
            if self.frame and self.frame[3] in ATTRS:
                self.var_attr.set(self.frame[3])
            self._set_msg("批量扫描运行中：不能修改轨迹属性；请等批量结束或先停止批量")
            return
        val = self.var_attr.get()
        if val:
            self.w.set_attr(val)
            self._set_msg(f"正在将当前轨迹属性设为 {val} ...")

    def apply_params(self):
        if self._batch_busy():
            return
        try:
            center = float(self.e_center.get().strip())
            span = float(self.e_span.get().strip())
            rbw = float(self.c_rbw.get().strip())
            points = int(float(self.e_points.get().strip()))
        except ValueError:
            self._set_msg("测量条件里有无法解析的数字，请检查输入")
            return
        if not (1200 <= center <= 2400):
            self._set_msg("中心波长需在 1200 ~ 2400 nm 之间")
            return
        if not (0 < span <= 1200):
            self._set_msg("跨度需在 (0, 1200] nm 之间")
            return
        if not (101 <= points <= 50001):
            self._set_msg("采样点数需在 101 ~ 50001 之间")
            return
        sens = self.c_sens.get().strip() or "MID"
        params = types.SimpleNamespace(start=None, stop=None, center=center, span=span,
                                       rbw=rbw, sens=sens, points=points)
        self.w.apply(params)
        self._set_msg(f"已下发测量条件：中心 {center:g} nm / 跨度 {span:g} nm / 分辨率 {rbw:g} nm / 灵敏度 {sens} / {points} 点")

    # ---------- 操作：Y 轴 / 叠加 ----------
    def apply_yaxis(self):
        if self._batch_busy():
            return
        try:
            ref = float(self.e_ref.get().strip())
            pdiv = float(self.e_pdiv.get().strip())
            rpos = int(round(float(self.e_rpos.get().strip())))
        except ValueError:
            self._set_msg("Y 轴参数里有无法解析的数字")
            return
        div = int(self.yaxis.get("div", 8)) if isinstance(self.yaxis, dict) and self.yaxis.get("ok") else 8
        if not (-120.0 <= ref <= 40.0):
            self._set_msg("参考电平需在 -120 ~ 40 dBm 之间")
            return
        if not (0.1 <= pdiv <= 10.0):
            self._set_msg("dB/格需在 0.1 ~ 10 dB 之间")
            return
        if not (0 <= rpos <= div):
            self._set_msg(f"参考位置需在 0 ~ {div} 格之间")
            return
        self.w.set_yaxis(ref, pdiv, rpos)
        self._set_msg(f"已下发 Y 轴：参考电平 {ref:g} dBm / {pdiv:g} dB/格 / 参考位置 {rpos} 格 ...")

    def _on_overlays(self):
        sel = {tr for tr, v in self.var_overlays.items() if v.get()}
        self.w.set_overlays(sel)
        if sel:
            active = self.frame[2] if self.frame else ""
            others = sorted(t for t in sel if t != active)
            self._set_msg("叠加轨迹：" + ("、".join(others) if others else "仅勾选了当前主轨迹，无其它轨迹可叠加"))
        else:
            self._set_msg("已关闭叠加轨迹")

    # ---------- 操作：显示单位 / 第二梯队 ----------
    def _on_units(self, _event=None):
        self.x_unit = self.var_xunit.get() or "nm"
        self.y_unit = self.var_yunit.get() or "dBm"
        if self.frame:
            self._render(*self.frame)
        self._set_msg(f"显示单位已切换：横轴 {self.x_unit}，纵轴 {self.y_unit}（仅显示换算；保存的 CSV/JSON 原始数据仍为 nm / dBm）")

    def _on_diff(self, _event=None):
        if self.var_diff_on.get():
            a, b = self.var_diff_a.get(), self.var_diff_b.get()
            if a == b:
                self.var_diff_on.set(False)
                self.w.set_diff(None, None)
                self._set_msg("曲线运算 A 与 B 不能是同一轨迹，已关闭")
            else:
                self.w.set_diff(a, b)
                self._set_msg(f"已请求曲线运算 {a} − {b}（差值 dB）；B 自动插值到 A 的波长网格")
        else:
            self.w.set_diff(None, None)
            self._set_msg("已关闭曲线运算")

    def _on_smooth(self, _event=None):
        on = self.var_smooth.get()
        if self.frame:
            self._render(*self.frame)
        if on:
            raw = self.e_smooth.get().strip()
            self._set_msg(f"软件平滑已开启：移动平均 N = {raw} 点（仅叠加显示，原始数据与保存不变）")
        else:
            self._set_msg("软件平滑已关闭")

    def center_peak_once(self):
        if self._batch_busy():
            return
        frame = self.frame
        if not frame:
            self._set_msg("还没有光谱数据，无法居中")
            return
        x, y = frame[4], frame[5]
        pk = None
        for i, v in enumerate(y):
            if v > -200.0 and (pk is None or v > y[pk]):
                pk = i
        if pk is None:
            self._set_msg("当前数据全是 -210 dBm 无效点，无法找峰")
            return
        wl = float(x[pk])
        self.w.center_on(wl)
        self._set_msg(f"请求峰值居中：{wl:.3f} nm（峰值 {y[pk]:.2f} dBm）；下一帧生效，FIX 轨迹不会重新扫描")

    def _on_auto_center(self):
        if self.batch_running:
            self.var_auto_center.set(False)
            self._set_msg("批量扫描运行中：不能开启峰值自动居中跟踪；请等批量结束或先停止批量")
            return
        on = self.var_auto_center.get()
        self.w.set_auto_center(on)
        if on:
            self._set_msg("已请求开启峰值自动居中跟踪：每帧扫描后把扫描中心移到最高峰（仅 WRITE 轨迹）")
        else:
            self._set_msg("已请求关闭峰值自动居中跟踪")

    def _on_binary(self):
        on = self.var_binary.get()
        self.w.set_binary(on)
        self._set_msg("已请求开启二进制高速取数（REAL,64，失败自动回退 ASCII）" if on else "已请求切换为 ASCII 文本取数")

    # ---------- 操作：FFT 实时分析（光谱单边幅度谱） ----------
    def _fft_config(self):
        """读取 FFT 标签页当前设置。"""
        cfg = {"window": "hann", "detrend": "mean", "xunit": "freq", "yunit": "rel_db",
               "range_db": 80.0, "fmin": 0.0, "fmax": None}
        try:
            cfg["window"] = dict(FFT_WINDOW_OPTS).get(self.c_fft_winfunc.get(), "hann")
            cfg["detrend"] = dict(FFT_DETREND_OPTS).get(self.c_fft_detrend.get(), "mean")
            cfg["xunit"] = dict(FFT_X_OPTS).get(self.c_fft_x.get(), "freq")
            cfg["yunit"] = dict(FFT_Y_OPTS).get(self.c_fft_y.get(), "rel_db")
        except Exception:
            pass
        try:
            v = float(self.e_fft_range.get().strip())
            if math.isfinite(v):
                cfg["range_db"] = min(200.0, max(10.0, v))
        except Exception:
            pass
        for key, ent, default in (("fmin", self.e_fft_fmin, 0.0), ("fmax", self.e_fft_fmax, None)):
            raw = ent.get().strip()
            if raw == "":
                cfg[key] = default
                continue
            try:
                v = float(raw)
                if math.isfinite(v) and v >= 0:
                    cfg[key] = v
            except Exception:
                pass
        return cfg

    def _fft_build_view(self, res, cfg):
        """由 FFT 结果与界面设置生成绘图视图（频率显示范围、坐标类型、标题）。"""
        f = res["freq"]
        rbw = float(getattr(self, "_rbw_nm", 0.05) or 0.05)
        fmax_auto = min(float(res["f_nyq"]), 1.0 / (2.0 * max(rbw, 1e-9)))
        fmin = max(0.0, float(cfg.get("fmin", 0.0)))
        fmax = cfg.get("fmax")
        auto = fmax is None
        if auto or not (float(fmax) > fmin):
            fmax = fmax_auto
            auto = True
        fmax = min(float(fmax), float(res["f_nyq"]))
        df = float(res["df_per_nm"])
        fmin = min(fmin, max(0.0, fmax - df))
        mask = (f >= fmin - 1e-12) & (f <= fmax + 1e-12)
        if not mask.any():
            mask = np.ones(f.shape, dtype=bool)
            fmin, fmax = float(f[0]), float(f[-1])
        win_label = res.get("window_label") or _opt_label(FFT_WINDOW_OPTS, res.get("window", "hann"))
        title = (f"光谱 FFT 单边幅度谱   {res.get('trace', '')} [{res.get('attr', '')}]   {res.get('time', '')}   "
                 f"{res.get('n', 0)} 点   Δλ {res.get('dx_nm', 0):.4g} nm   窗 {win_label}")
        return {"xunit": cfg.get("xunit", "freq"), "yunit": cfg.get("yunit", "rel_db"),
                "range_db": float(cfg.get("range_db", 80.0)), "fmin": fmin, "fmax": fmax,
                "fmax_auto": auto, "fmax_auto_val": fmax_auto, "mask": mask, "title": title,
                "empty": "等待光谱数据 ..."}

    def _fft_format_report(self, res, view) -> str:
        """把 FFT 结果整理成侧栏读数文本。"""
        if not res.get("ok"):
            return f"FFT 计算失败：{res.get('error', '未知错误')}"
        lines = [f"轨迹 {res.get('trace', '')} [{res.get('attr', '')}]   帧 #{res.get('seq', '')}   "
                 f"时刻 {res.get('time', '')}   {res.get('n', 0)} 点"]
        lines.append(f"Δλ步长 {res['dx_nm']:.6g} nm | Δf {res['df_per_nm']:.6g} /nm | "
                     f"Nyquist {res['f_nyq']:.6g} /nm")
        lines.append(f"周期范围 {res['min_period_nm']:.4g} ~ {res['max_period_nm']:.4g} nm | "
                     f"λ0 {res['lambda0_nm']:.3f} nm（OPD 换算基准）")
        lines.append(f"窗 {res.get('window_label', '')} | 去趋势 {res.get('detrend_label', '')} | "
                     f"有效点 {res['n_valid']}/{res['n']}")
        lines.append(f"平均功率 {res['mean_dbm']:.2f} dBm | 显示频率 {view.get('fmin', 0):.4g} ~ "
                     f"{view.get('fmax', 0):.4g} /nm" + ("（上限自动）" if view.get("fmax_auto") else ""))
        for w in res.get("warnings") or []:
            lines.append("⚠ " + w)
        lines.append("─" * 34)
        peaks = res.get("peaks") or []
        if not peaks:
            lines.append("未发现明显局部峰：谱线可能过于平坦，或只有整体单峰包络"
                         "（可试“线性去趋势”或“矩形”窗）。")
        else:
            lines.append(f"最强周期峰（前 {len(peaks)} 个局部峰，按幅度从大到小）：")
            for idx, p in enumerate(peaks, 1):
                mod = f"{p['mod_pct']:.2f} %" if p.get("mod_pct") is not None else "—"
                lines.append(f"#{idx} f={p['freq']:.5g} /nm  Δλ={p['period']:.5g} nm  OPD={p['opd_um']:.5g} µm")
                lines.append(f"   幅度 {p['amp_mw']:.4g} mW ({p['amp_dbm']:.2f} dBm)  相对 {p['rel_db']:.2f} dB  "
                             f"调制深度 {mod}")
        lines.append("提示：最低频（周期接近整段跨度）的强峰多为整体包络/基线残留，不是周期纹波。")
        return "\n".join(lines)

    # ---------- 多通道 FFT 对比 ----------
    def _selected_fft_traces(self):
        """当前勾选的多通道 FFT 对比轨迹（按 TRA~TRG 顺序）。"""
        out = []
        try:
            for tr in TRACES:
                v = (self.var_fft_tr or {}).get(tr)
                if v is not None and v.get():
                    out.append(tr)
        except Exception:
            pass
        return out

    def _fft_update_multi_label(self, text=None):
        lbl = getattr(self, "lbl_fft_multi", None)
        if lbl is None:
            return
        if text is not None:
            lbl.configure(text=text)
            return
        sel = self._selected_fft_traces()
        if not sel:
            lbl.configure(text="多通道对比：未勾选通道（勾选 TRA~TRG 启用随帧叠加）")
            return
        items = self.fft_multi or []
        nok = sum(1 for it in items if (it.get("res") or {}).get("ok"))
        lbl.configure(text=f"多通道对比：{'、'.join(sel)}（{len(sel)} 条选中，{nok} 条有效；每帧自动刷新）")

    def _fft_multi_state_text(self):
        items = self.fft_multi or []
        ok = sum(1 for it in items if (it.get("res") or {}).get("ok"))
        parts = "、".join(str(it.get("trace", "")) for it in items) or "—"
        s = f"FFT 多通道对比：{parts}（{ok}/{len(items)} 条有效）"
        if not self.var_fft_on.get():
            s += " · 实时已暂停"
        return s

    def _fft_multi_build_view(self, items, cfg):
        """多通道对比绘图视图：频率范围取各通道 Nyquist 的最小值作为自动上限。"""
        ok = [it for it in items if (it.get("res") or {}).get("ok")]
        fmin = max(0.0, float(cfg.get("fmin", 0.0)))
        fmax_cfg = cfg.get("fmax")
        auto = fmax_cfg is None
        rbw = float(getattr(self, "_rbw_nm", 0.05) or 0.05)
        fmax_auto = 0.0
        if ok:
            f_nyq_min = min(float(it["res"]["f_nyq"]) for it in ok)
            fmax_auto = min(f_nyq_min, 1.0 / (2.0 * max(rbw, 1e-9)))
            if auto or not (float(fmax_cfg) > fmin):
                fmax = fmax_auto
                auto = True
            else:
                fmax = min(float(fmax_cfg), f_nyq_min)
            if fmin >= fmax:
                fmin = 0.0
        else:
            fmax = fmin + 1.0 if fmax_cfg is None or float(fmax_cfg) <= fmin else float(fmax_cfg)
        win_label = next((it["res"].get("window_label", "") for it in ok), "")
        det_label = next((it["res"].get("detrend_label", "") for it in ok), "")
        shown = ok if ok else items
        traces = "/".join(str(it.get("trace", "")) for it in shown)
        head_time = f"帧 #{self.frame[0]} {self.frame[1]}" if self.frame else ""
        title = f"多通道 FFT 对比   {traces}   {head_time}   窗 {win_label} | 去趋势 {det_label}"
        return {"xunit": cfg.get("xunit", "freq"), "yunit": cfg.get("yunit", "rel_db"),
                "range_db": float(cfg.get("range_db", 80.0)), "fmin": fmin, "fmax": fmax,
                "fmax_auto": auto, "fmax_auto_val": fmax_auto,
                "title": title, "empty": "等待多通道数据 ..."}

    def _fft_multi_report(self, items, view):
        """多通道对比的读数文本：逐通道列出属性、点数/Δλ/λ0 与前 3 个最强峰。"""
        lines = []
        ok_items = [it for it in items if (it.get("res") or {}).get("ok")]
        head = f"多通道 FFT 对比：已选 {len(items)} 条，有效 {len(ok_items)} 条"
        if self.frame:
            head += f"   主帧 #{self.frame[0]} {self.frame[1]}"
        lines.append(head)
        if ok_items:
            r0 = ok_items[0]["res"]
            lines.append(f"窗 {r0.get('window_label', '')} | 去趋势 {r0.get('detrend_label', '')} | "
                         f"显示频率 {view.get('fmin', 0):.4g} ~ {view.get('fmax', 0):.4g} /nm"
                         + ("（上限自动）" if view.get("fmax_auto") else ""))
        lines.append("─" * 34)
        for it in items:
            tr, attr, res = it.get("trace", ""), it.get("attr", ""), it.get("res") or {}
            if not res.get("ok"):
                lines.append(f"{tr} [{attr or '?'}]  ✗ {res.get('error', '无法计算')}")
                continue
            extra = "  （FIX 冻结旧数据）" if attr == "FIX" else ""
            lines.append(f"{tr} [{attr or '?'}]{extra}  {res.get('time', '') or it.get('time', '')}  "
                         f"{res.get('n', 0)} 点  Δλ步长 {res['dx_nm']:.4g} nm  λ0 {res['lambda0_nm']:.2f} nm")
            peaks = res.get("peaks") or []
            if not peaks:
                lines.append("    无明显局部峰（谱线平坦或只有整体包络）")
            else:
                for idx, p in enumerate(peaks[:3], 1):
                    mod = f"{p['mod_pct']:.1f}%" if p.get("mod_pct") is not None else "—"
                    lines.append(f"    #{idx} f={p['freq']:.5g} /nm  Δλ={p['period']:.5g} nm  "
                                 f"OPD={p['opd_um']:.4g} µm  幅度 {p['amp_mw']:.4g} mW  相对 {p['rel_db']:.2f} dB  调制 {mod}")
            for w in res.get("warnings") or []:
                lines.append("    ⚠ " + w)
        lines.append("提示：多通道按同一频率范围叠加；纵轴“相对峰值 dB”以各通道自身最强峰为 0 dB；"
                     "FIX 通道为冻结数据（时刻可能较早）；只做电脑端计算，不改仪器。")
        return "\n".join(lines)

    def _fft_multi_compute(self, frame=None, primary_res=None):
        """按当前勾选通道计算多通道 FFT 对比；返回 items 列表或 None（未勾选）。"""
        sel = self._selected_fft_traces()
        if not sel:
            self.fft_multi = None
            self.fft_multi_view = None
            return None
        frame = frame or self.frame
        cfg = self._fft_config()
        main_trace = frame[2] if frame else ""
        items = []
        for tr in sel:
            color = OVERLAY_COLORS.get(tr, "#39c5cf")
            if frame and tr == main_trace:
                _seq, tstr, _tr, attr, x, y, _el = frame
                if primary_res is not None and primary_res.get("trace") == tr:
                    res = primary_res
                else:
                    try:
                        res = compute_spectrum_fft(x, y, window=cfg["window"], detrend=cfg["detrend"])
                    except Exception as e:  # noqa: BLE001
                        res = {"ok": False, "error": f"{type(e).__name__}: {e}", "freq": np.array([]),
                               "peaks": [], "warnings": []}
                    res.update({"seq": _seq, "time": tstr, "trace": tr, "attr": attr})
                item = {"trace": tr, "attr": attr, "res": res, "color": color, "primary": True}
            else:
                bundle = dict((self.w_fft_traces or {}).get(tr) or {})
                attr = bundle.get("attr", "")
                if bundle.get("error"):
                    res = {"ok": False, "error": bundle["error"], "freq": np.array([]),
                           "peaks": [], "warnings": []}
                    res.update({"trace": tr, "attr": attr, "time": bundle.get("time", "")})
                elif bundle.get("x") and bundle.get("y"):
                    try:
                        res = compute_spectrum_fft(bundle["x"], bundle["y"],
                                                   window=cfg["window"], detrend=cfg["detrend"])
                    except Exception as e:  # noqa: BLE001
                        res = {"ok": False, "error": f"{type(e).__name__}: {e}", "freq": np.array([]),
                               "peaks": [], "warnings": []}
                    res.update({"time": bundle.get("time", ""), "trace": tr, "attr": attr})
                else:
                    res = {"ok": False, "error": "尚无数据（点“抓取并对比”或等下一帧）",
                           "freq": np.array([]), "peaks": [], "warnings": []}
                    res.update({"trace": tr, "attr": attr})
                item = {"trace": tr, "attr": attr, "res": res, "color": color, "primary": False}
            label = f"{tr} [{item['attr'] or '?'}]"
            r = item["res"]
            if r.get("ok") and r.get("peaks"):
                p0 = r["peaks"][0]
                label += f"\nf={p0['freq']:.4g}/nm  Δλ={p0['period']:.4g}nm"
            item["label"] = label
            items.append(item)
        view = self._fft_multi_build_view(items, cfg)
        self.fft_multi = items
        self.fft_multi_view = view
        return items

    def _fft_state_text(self) -> str:
        res = self.fft_res
        if not res:
            return "FFT：等待光谱数据 ..."
        if not res.get("ok"):
            return f"FFT 失败：{res.get('error', '')}"
        state = (f"FFT：{res.get('trace', '')} [{res.get('attr', '')}] {res.get('time', '')} · "
                 f"{res.get('n', 0)} 点 → {res['freq'].size} 个频点")
        if res.get("peaks"):
            p = res["peaks"][0]
            state += f" · 最强峰 f={p['freq']:.4g} /nm（Δλ={p['period']:.4g} nm）"
        if not self.var_fft_on.get():
            state += " · 实时已暂停"
        return state

    def _fft_compute(self, frame=None, quiet: bool = False):
        """对给定帧（默认当前帧）计算 FFT（单通道 + 已勾选的多通道对比）并刷新读数/状态/窗口。"""
        frame = frame or self.frame
        sel = self._selected_fft_traces()
        if not frame:
            self.fft_res = None
            if sel and (self.w_fft_traces or {}):
                items = self._fft_multi_compute(None) or []
                mview = self.fft_multi_view or {}
                self._set_text(self.txt_fft, self._fft_multi_report(items, mview))
                self.lbl_fft_state.configure(text=self._fft_multi_state_text(), foreground=MUTED)
                self._fft_update_multi_label()
                if self.fft_win is not None:
                    self.fft_win.update_fft(None, mview, multi=items)
                return None
            self.fft_multi = None
            self.fft_multi_view = None
            self._set_text(self.txt_fft, "尚无光谱数据：请先点“开始实时”或按 F5 单次扫描，再查看 FFT。")
            self.lbl_fft_state.configure(text="FFT：等待光谱数据 ...", foreground=MUTED)
            self._fft_update_multi_label()
            if self.fft_win is not None:
                self.fft_win.update_fft(None, {"empty": "等待光谱数据 ..."})
            return None
        _seq, tstr, trace, attr, x, y, _elapsed = frame
        cfg = self._fft_config()
        try:
            res = compute_spectrum_fft(x, y, window=cfg["window"], detrend=cfg["detrend"])
        except Exception as e:  # noqa: BLE001
            res = {"ok": False, "error": f"{type(e).__name__}: {e}", "freq": np.array([]),
                   "peaks": [], "warnings": []}
        res.update({"seq": _seq, "time": tstr, "trace": trace, "attr": attr})
        self.fft_res = res
        if res.get("ok"):
            view = self._fft_build_view(res, cfg)
        else:
            view = {"xunit": cfg["xunit"], "yunit": cfg["yunit"], "range_db": cfg["range_db"],
                    "title": f"光谱 FFT   {trace} [{attr}]   {tstr}",
                    "empty": res.get("error", "FFT 计算失败")}
        self.fft_view = view

        if sel:
            items = self._fft_multi_compute(frame, primary_res=res) or []
            mview = self.fft_multi_view or {"empty": "等待多通道数据 ..."}
            self._set_text(self.txt_fft, self._fft_multi_report(items, mview))
            self.lbl_fft_state.configure(text=self._fft_multi_state_text(), foreground=MUTED)
            self._fft_update_multi_label()
            if self.fft_win is not None:
                self.fft_win.update_fft(None, mview, multi=items)
            return res

        self.fft_multi = None
        self.fft_multi_view = None
        self._fft_update_multi_label()
        if res.get("ok"):
            self._set_text(self.txt_fft, self._fft_format_report(res, view))
            self.lbl_fft_state.configure(text=self._fft_state_text(), foreground=MUTED)
        else:
            self._set_text(self.txt_fft, self._fft_format_report(res, view))
            self.lbl_fft_state.configure(text=f"FFT 失败：{res.get('error', '')}", foreground="#e0a400")
        if self.fft_win is not None:
            self.fft_win.update_fft(res, view)
        return res

    def _on_fft_multi_change(self):
        """勾选/取消多通道对比通道：集合发给 worker 立即读取，并按当前数据先算一次。"""
        sel = self._selected_fft_traces()
        try:
            self.w.set_fft_traces(sel, grab=True)
        except Exception:
            pass
        if not sel:
            self.fft_multi = None
            self.fft_multi_view = None
            self._fft_update_multi_label()
            if self.frame is not None:
                self._fft_compute(self.frame)
            else:
                self._set_text(self.txt_fft, "已取消多通道对比，恢复单通道 FFT。")
            self._set_msg("已关闭多通道 FFT 对比（恢复只显示当前主轨迹）")
            return
        self._set_msg(f"多通道 FFT 对比：已勾选 {'、'.join(sel)}，正在读取各通道当前数据并叠加…")
        self._fft_update_multi_label(f"多通道对比：{'、'.join(sel)}（正在读取各通道数据…）")
        if self.frame is not None or self.w_fft_traces:
            self._fft_compute(self.frame)

    def fft_multi_grab(self):
        """立即从仪器读取已勾选通道的当前数据并重算多通道 FFT 对比。"""
        sel = self._selected_fft_traces()
        if not sel:
            self._set_msg("⚠ 请先勾选要对比的轨迹（TRA~TRG），再点“抓取并对比”")
            self._show_toast("⚠ 未选择对比通道",
                             "在 FFT 页“多通道 FFT 对比”里勾选至少一条轨迹（TRA~TRG），再点“抓取并对比”。",
                             kind="warn", ms=2400)
            return
        try:
            self.w.fft_grab(sel)
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"✗ 请求抓取多通道数据失败：{e}")
            return
        self._set_msg(f"已请求读取 {'、'.join(sel)} 的当前数据（只读，不切 ACTive、不改属性）并计算 FFT 对比…")
        self._fft_update_multi_label(f"多通道对比：{'、'.join(sel)}（正在读取各通道数据…）")

    def _fft_update_from_frame(self, frame):
        """每收到一帧新光谱时调用：启用实时 FFT 时自动重算。"""
        if not self.var_fft_on.get():
            return
        self._fft_compute(frame)

    def _on_fft_toggle(self):
        if self.var_fft_on.get():
            self._set_msg("已开启 FFT 实时分析：每帧新光谱自动计算单边幅度谱（仅电脑端计算，不改仪器）")
            if self.frame is not None:
                self._fft_compute()
        else:
            self._set_msg("已暂停 FFT 实时分析（已算结果保留，重新勾选即可继续随帧更新）")
            if self._selected_fft_traces() and self.fft_multi:
                self.lbl_fft_state.configure(text=self._fft_multi_state_text(), foreground=MUTED)
            else:
                self.lbl_fft_state.configure(text=self._fft_state_text(), foreground=MUTED)

    def _fft_has_data(self):
        return self.frame is not None or bool(self._selected_fft_traces() and self.w_fft_traces)

    def _on_fft_opt(self, _event=None):
        """FFT 参数（窗/去趋势/坐标/范围）变化：立即按当前数据重算（未启用实时也能看一次）。"""
        if self._fft_has_data():
            self._fft_compute(self.frame)
            self._set_msg("FFT 设置已更新：已按当前帧重算（窗函数/去趋势/横纵轴/显示范围）")
        else:
            self.lbl_fft_state.configure(text="FFT：等待光谱数据 ...", foreground=MUTED)

    def show_fft_window(self):
        if self.fft_win is None:
            self.fft_win = FFTWindow(self.root)
        if self._fft_has_data():
            self._fft_compute(self.frame)
        self.fft_win.show()

    # ---------- FFT 文件输出（独立导出与快照随存共用） ----------
    @staticmethod
    def _fft_meta_peaks(res):
        """FFT 最强峰 → 可写入 JSON 的纯数值列表（None 表示该项无值）。"""
        out = []
        for p in (res.get("peaks") or []):
            row = {}
            for k in ("freq", "period", "opd_um", "amp_mw", "amp_dbm", "rel_db", "mod_pct"):
                v = p.get(k)
                if v is None:
                    row[k] = None
                    continue
                try:
                    fv = float(v)
                    row[k] = fv if math.isfinite(fv) else None
                except Exception:  # noqa: BLE001
                    row[k] = None
            out.append(row)
        return out

    @staticmethod
    def _write_fft_single_files(res, view, csv_path, png_path) -> int:
        """写单通道 FFT 文件：CSV（全部频点，UTF-8-sig）+ PNG（按 view 的横纵轴/范围/峰值标注）。返回频点数。"""
        csv_path, png_path = Path(csv_path), Path(png_path)
        fr, pe, od = res["freq"], res["period"], res["opd_um"]
        am, ad, ar = res["amp_mw"], res["amp_dbm"], res["amp_rel_db"]
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            wr = csv.writer(f)
            wr.writerow(["frequency_1_per_nm", "period_nm", "opd_um",
                         "amplitude_mW", "amplitude_dBm", "relative_dB"])
            for i in range(fr.size):
                wr.writerow([f"{float(fr[i]):.6f}", f"{float(pe[i]):.6f}", f"{float(od[i]):.4f}",
                             f"{float(am[i]):.6e}", f"{float(ad[i]):.4f}", f"{float(ar[i]):.4f}"])
        fig = Figure(figsize=(9.4, 5.6), dpi=120, facecolor=PLOT_BG)
        FigureCanvasAgg(fig)
        ax = fig.add_subplot(111)
        render_fft_axes(ax, res, view)
        fig.subplots_adjust(left=0.10, right=0.975, top=0.90, bottom=0.14)
        fig.savefig(png_path, dpi=120, facecolor=PLOT_BG)
        fig.clear()
        return int(fr.size)

    @staticmethod
    def _write_fft_multi_csv(items, csv_path) -> int:
        """写多通道 FFT 对比长表（每通道每频点一行；只写计算成功的通道）。返回数据行数。"""
        nrows = 0
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as fh:
            wr = csv.writer(fh)
            wr.writerow(["trace", "attr", "time", "n", "dx_nm", "lambda0_nm",
                         "frequency_1_per_nm", "period_nm", "opd_um",
                         "amplitude_mW", "amplitude_dBm", "relative_dB"])
            for it in items:
                res = it.get("res") or {}
                if not res.get("ok"):
                    continue
                tr, attr, tstr = it.get("trace", ""), it.get("attr", ""), res.get("time", "")
                fr, pe, od = res["freq"], res["period"], res["opd_um"]
                am, ad, ar = res["amp_mw"], res["amp_dbm"], res["amp_rel_db"]
                npts = int(res.get("n", 0))
                dx, lam0 = res["dx_nm"], res["lambda0_nm"]
                for i in range(fr.size):
                    wr.writerow([tr, attr, tstr, npts, f"{dx:.6g}", f"{lam0:.4f}",
                                 f"{float(fr[i]):.6f}", f"{float(pe[i]):.6f}", f"{float(od[i]):.4f}",
                                 f"{float(am[i]):.6e}", f"{float(ad[i]):.4f}", f"{float(ar[i]):.4f}"])
                    nrows += 1
        return nrows

    @classmethod
    def _write_fft_multi_files(cls, items, view, csv_path, png_path) -> int:
        """写多通道 FFT 对比文件：长表 CSV + 叠加曲线 PNG。返回 CSV 数据行数。"""
        csv_path, png_path = Path(csv_path), Path(png_path)
        nrows = cls._write_fft_multi_csv(items, csv_path)
        fig = Figure(figsize=(9.4, 5.6), dpi=120, facecolor=PLOT_BG)
        FigureCanvasAgg(fig)
        ax = fig.add_subplot(111)
        render_fft_axes_multi(ax, items, view)
        fig.subplots_adjust(left=0.10, right=0.975, top=0.90, bottom=0.14)
        fig.savefig(png_path, dpi=120, facecolor=PLOT_BG)
        fig.clear()
        return nrows

    def _snapshot_fft_files(self, frame, folder: Path, stem: str):
        """保存快照时，按当前 FFT 勾选把 FFT 数据与 FFT 图同步存到数据同目录、同主干：

          · “启用实时 FFT”勾选   → <stem>_FFT.csv + <stem>_FFT.png（单通道，当前保存的这一帧）；
          · 多通道对比勾选了通道 → 再加 <stem>_FFT_多通道.csv + <stem>_FFT_多通道.png（长表 + 叠加图）；
          · 两者都没勾选          → 返回 None（不生成 FFT 文件）。

        返回写入 <stem>.json 的 fft 元数据（全部为可 JSON 序列化的数值/字符串）。
        """
        var_on = bool(getattr(self, "var_fft_on", None) is not None and self.var_fft_on.get())
        sel = self._selected_fft_traces()
        if not var_on and not sel:
            return None
        seq, tstr, trace, attr, x, y, _el = frame
        cfg = self._fft_config()

        def _lbl(opts, key):
            try:
                return _opt_label(opts, key)
            except Exception:
                return str(key)

        info = {
            "enabled": True,
            "config": {
                "window": cfg["window"], "window_label": _lbl(FFT_WINDOW_OPTS, cfg["window"]),
                "detrend": cfg["detrend"], "detrend_label": _lbl(FFT_DETREND_OPTS, cfg["detrend"]),
            },
            "frame": {"seq": seq, "time": tstr, "trace": trace, "attr": attr, "points": len(x)},
            "single": None,
            "multi": None,
        }
        res = None
        if var_on or sel:
            try:
                res = compute_spectrum_fft(x, y, window=cfg["window"], detrend=cfg["detrend"])
            except Exception as e:  # noqa: BLE001
                res = {"ok": False, "error": f"{type(e).__name__}: {e}", "freq": np.array([]),
                       "peaks": [], "warnings": []}
            res.update({"seq": seq, "time": tstr, "trace": trace, "attr": attr})

        if var_on:
            if res is not None and res.get("ok"):
                try:
                    view = self._fft_build_view(res, cfg)
                    csv_p = folder / f"{stem}_FFT.csv"
                    png_p = folder / f"{stem}_FFT.png"
                    self._write_fft_single_files(res, view, csv_p, png_p)
                    info["single"] = {
                        "ok": True, "csv": csv_p.name, "png": png_p.name,
                        "n_points": int(res.get("n", 0)), "n_freq": int(res["freq"].size),
                        "dx_nm": float(res["dx_nm"]), "lambda0_nm": float(res["lambda0_nm"]),
                        "f_nyquist": float(res["f_nyq"]),
                        "f_display_min": float(view.get("fmin", 0.0)),
                        "f_display_max": float(view.get("fmax", 0.0)),
                        "fmax_auto": bool(view.get("fmax_auto")),
                        "peaks": self._fft_meta_peaks(res),
                    }
                except Exception as e:  # noqa: BLE001
                    info["single"] = {"ok": False, "error": f"{type(e).__name__}: {e}"}
            else:
                info["single"] = {"ok": False, "error": (res or {}).get("error", "FFT 计算失败")}

        if sel:
            try:
                items = self._fft_multi_compute(
                    frame, primary_res=(res if (res is not None and res.get("ok")) else None)) or []
                view_m = self.fft_multi_view or self._fft_multi_build_view(items, cfg)
                ok_any = any((it.get("res") or {}).get("ok") for it in items)
                traces_meta = []
                for it in items:
                    r = it.get("res") or {}
                    row = {"trace": it.get("trace", ""), "attr": it.get("attr", ""), "ok": bool(r.get("ok"))}
                    if r.get("ok"):
                        row["n_points"] = int(r.get("n", 0))
                        row["n_freq"] = int(r["freq"].size) if r.get("freq") is not None else 0
                        row["time"] = str(r.get("time", ""))
                        row["peaks"] = self._fft_meta_peaks(r)
                    else:
                        row["error"] = str(r.get("error", "") or "无数据")
                    traces_meta.append(row)
                if ok_any:
                    csv_p = folder / f"{stem}_FFT_多通道.csv"
                    png_p = folder / f"{stem}_FFT_多通道.png"
                    nrows = self._write_fft_multi_files(items, view_m, csv_p, png_p)
                    info["multi"] = {"ok": True, "csv": csv_p.name, "png": png_p.name,
                                     "rows": int(nrows), "channels": list(sel), "traces": traces_meta}
                else:
                    info["multi"] = {"ok": False, "error": "所选通道均无可用 FFT 结果", "traces": traces_meta}
            except Exception as e:  # noqa: BLE001
                info["multi"] = {"ok": False, "error": f"{type(e).__name__}: {e}"}
        return info

    def fft_export(self):
        """导出当前 FFT 全部频点为 CSV，并保存当前设置的 FFT 曲线 PNG 到 snapshots\\analysis\\。"""
        res = self.fft_res
        if self.frame is not None and (not res or not res.get("ok")):
            res = self._fft_compute()
        if not res or not res.get("ok"):
            self._set_msg("⚠ 无法导出 FFT：还没有可用的 FFT 结果，请先获取光谱数据（开始实时或按 F5）")
            self._show_toast("⚠ 尚无可导出的 FFT 结果",
                             "请先开始实时或按 F5 单次扫描，等光谱与 FFT 结果出来后，再点“导出 CSV+PNG”。",
                             kind="warn", ms=2600)
            return
        try:
            ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
            stamp = time.strftime("%Y%m%d_%H%M%S")
            base_stem = f"fft_{stamp}_{safe_local_filename(str(res.get('trace', 'trace')))}"
            stem = base_stem
            k = 1
            while (ANALYSIS_DIR / f"{stem}.csv").exists() or (ANALYSIS_DIR / f"{stem}.png").exists():
                k += 1
                stem = f"{base_stem}_{k}"
            csv_path = ANALYSIS_DIR / f"{stem}.csv"
            png_path = ANALYSIS_DIR / f"{stem}.png"
            cfg = self._fft_config()
            view = self._fft_build_view(res, cfg)
            nfreq = self._write_fft_single_files(res, view, csv_path, png_path)
            self._set_msg(f"FFT 已导出：{self._saved_path_text(csv_path)} 与同名 .png"
                          f"（{nfreq} 个频点，CSV 为 UTF-8-sig 可直接 Excel 打开）")
            self._show_toast("✓ FFT 结果已导出",
                             f"CSV：{self._saved_path_text(csv_path)}\nPNG：{self._saved_path_text(png_path)}",
                             kind="ok", ms=2800)
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"✗ FFT 导出失败：{e}")
            self._show_toast("✗ FFT 导出失败", str(e), kind="err", ms=3000)

    def fft_multi_export(self):
        """导出多通道 FFT 对比：长表 CSV（每通道每频点一行）+ 叠加曲线 PNG 到 snapshots\\analysis\\。"""
        items = self.fft_multi
        if not items or not any((it.get("res") or {}).get("ok") for it in items):
            self._set_msg("⚠ 无法导出多通道对比：请先勾选通道并等待读取/计算完成")
            self._show_toast("⚠ 尚无多通道对比结果",
                             "先勾选至少一条轨迹并点“抓取并对比”（或等下一帧），结果出来后再点“导出对比 CSV+PNG”。",
                             kind="warn", ms=2600)
            return
        try:
            ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
            stamp = time.strftime("%Y%m%d_%H%M%S")
            base_stem = f"fft_multi_{stamp}"
            stem = base_stem
            k = 1
            while (ANALYSIS_DIR / f"{stem}.csv").exists() or (ANALYSIS_DIR / f"{stem}.png").exists():
                k += 1
                stem = f"{base_stem}_{k}"
            csv_path = ANALYSIS_DIR / f"{stem}.csv"
            png_path = ANALYSIS_DIR / f"{stem}.png"
            cfg = self._fft_config()
            view = self.fft_multi_view or self._fft_multi_build_view(items, cfg)
            nrows = self._write_fft_multi_files(items, view, csv_path, png_path)
            self._set_msg(f"多通道 FFT 对比已导出：{self._saved_path_text(csv_path)} 与同名 .png（{nrows} 行）")
            self._show_toast("✓ 多通道 FFT 对比已导出",
                             f"CSV：{self._saved_path_text(csv_path)}\nPNG：{self._saved_path_text(png_path)}",
                             kind="ok", ms=2800)
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"✗ 多通道 FFT 导出失败：{e}")
            self._show_toast("✗ 多通道 FFT 导出失败", str(e), kind="err", ms=3000)

    # ---------- 线标记 L1/L2 区间分析（软件端） ----------
    def zoom_to_interval(self):
        l1, l2 = self.lm.get("l1"), self.lm.get("l2")
        if l1 is None or l2 is None:
            self._set_msg("请先把“点图放置”选为“线标记 L1/L2”，在图表上点击放置两条竖线")
            return
        lo, hi = sorted((float(l1), float(l2)))
        if hi - lo <= 1e-9:
            self._set_msg("L1 与 L2 位置相同，无法缩放")
            return
        self.zoom_xlim = (lo, hi)
        if self.frame:
            self._render(*self.frame)
        self._set_msg(f"横轴已缩放到 L1–L2：{lo:.3f} – {hi:.3f} nm（数据不变）")

    def clear_zoom(self):
        self.zoom_xlim = None
        if self.frame:
            self._render(*self.frame)
        self._set_msg("已取消缩放，恢复整条光谱显示")

    def clear_line_markers(self):
        self.lm = {"l1": None, "l2": None}
        self.zoom_xlim = None
        for _e in (getattr(self, "e_l1", None), getattr(self, "e_l2", None)):
            try:
                _e.delete(0, "end")
            except Exception:
                pass
        if self.frame:
            self._render(*self.frame)
        self._update_interval_text()
        self._set_msg("已清除线标记 L1 / L2 并取消缩放")

    def apply_line_markers(self):
        """把标记页“L1 nm / L2 nm”输入框的值设为线标记（留空=取消该线）。"""
        vals = {}
        for key, entry in (("l1", self.e_l1), ("l2", self.e_l2)):
            raw = entry.get().strip()
            if not raw:
                vals[key] = None
                continue
            try:
                v = float(raw)
                if not math.isfinite(v):
                    raise ValueError
            except Exception:
                self._set_msg(f"⚠ L{key[-1].upper()} 波长无效：请输入数字（nm），如 1550.5")
                self._show_toast("⚠ 线标记输入无效", f"L{key[-1].upper()} 需为数字（nm），如 1550.5", kind="warn", ms=2200)
                return
            vals[key] = v
        self.lm = vals
        self._render_line_markers()
        self._update_interval_text()
        if self.frame:
            self.canvas.draw()
        if vals["l1"] is not None and vals["l2"] is not None:
            self._set_msg(f"已应用线标记：L1={vals['l1']:.3f} nm，L2={vals['l2']:.3f} nm（软件区间统计，不改仪器状态）")
        elif vals["l1"] is not None or vals["l2"] is not None:
            only = "L1" if vals["l1"] is not None else "L2"
            self._set_msg(f"已应用线标记 {only} = {vals[only.lower()]:.3f} nm；再填另一条即可统计区间")
        else:
            self._set_msg("已清除线标记 L1 / L2（两个输入框均留空）")

    def _render_line_markers(self):
        items = self.lm
        if not self.frame:
            for key in ("l1", "l2"):
                self.lm_lines[key].set_visible(False)
                self.lm_txts[key].set_visible(False)
            return
        cur_lo, cur_hi = sorted(self.ax.get_xlim())
        span_d = max(cur_hi - cur_lo, 1e-12)
        for key in ("l1", "l2"):
            pos = items.get(key)
            if pos is None:
                self.lm_lines[key].set_visible(False)
                self.lm_txts[key].set_visible(False)
                continue
            tx = float(x_to_display([pos], self.x_unit)[0])
            if tx < cur_lo - 1e-12 or tx > cur_hi + 1e-12:
                self.lm_lines[key].set_visible(False)
                self.lm_txts[key].set_visible(False)
                continue
            self.lm_lines[key].set_xdata([tx, tx])
            self.lm_lines[key].set_visible(True)
            fx = (tx - cur_lo) / span_d
            txt = self.lm_txts[key]
            tx_pos = fx + 0.004 if fx < 0.80 else fx - 0.004
            txt.set_position((tx_pos, 0.012 if key == "l1" else 0.050))
            txt.set_ha("left" if fx < 0.80 else "right")
            txt.set_text(f"{key.upper()} {fmt_x(pos, self.x_unit)}")
            txt.set_visible(True)

    def _interval_threshold_db(self) -> float:
        try:
            v = float(self.e_lm_thr.get().strip())
            if not math.isfinite(v):
                return 3.0
            return min(max(v, 0.1), 120.0)
        except Exception:
            return 3.0

    def _update_interval_text(self):
        l1, l2 = self.lm.get("l1"), self.lm.get("l2")
        if l1 is None and l2 is None:
            self._set_text(self.txt_lm, "尚未放置线标记。\n把“点图放置”选为“线标记 L1/L2”在图表上点击，或直接在下方“L1 nm / L2 nm”输入波长后点“应用 L1/L2”。")
            return
        if l1 is None or l2 is None:
            only = "L1" if l1 is not None else "L2"
            val = l1 if l1 is not None else l2
            self._set_text(self.txt_lm, f"已放置线标记 {only} @ {val:.3f} nm\n请再放置/输入另一条线标记。")
            return
        if not self.frame:
            self._set_text(self.txt_lm, f"线标记 L1={l1:.3f} nm，L2={l2:.3f} nm（尚无光谱数据）")
            return
        x, y = self.frame[4], self.frame[5]
        thr = self._interval_threshold_db()
        try:
            st = compute_interval_stats(x, y, l1, l2, threshold_db=thr)
        except Exception as e:  # noqa: BLE001
            self._set_text(self.txt_lm, f"区间统计失败：{type(e).__name__}: {e}")
            return
        lines = [f"区间 {st['lo']:.3f} – {st['hi']:.3f} nm    有效点 {st['n']}/{len(x)}    阈值 {thr:g} dB"]
        if st["n"]:
            lines.append(f"峰值 {st['peak_p']:.2f} dBm @ {st['peak_wl']:.3f} nm    最小 {st['min_p']:.2f} dBm @ {st['min_wl']:.3f} nm")
            lines.append(f"平均功率 {st['avg_p']:.2f} dBm（线性平均）    积分总功率 {st['total_p']:.2f} dBm    峰谷差(纹波) {st.get('ripple_db', 0.0):.2f} dB")
            if st.get("thr_width") is not None:
                lines.append(f"峰值 {thr:g} dB 宽度 {st['thr_width']:.4f} nm（左 {st['thr_left']:.3f} / 右 {st['thr_right']:.3f} nm）")
            else:
                lines.append(f"峰值 {thr:g} dB 宽度 —（区间内未形成完整 ±{thr:g} dB 交点）")
            if abs(thr - 3.0) > 1e-9 and st.get("fwhm3") is not None:
                lines.append(f"（参考）峰值 3 dB 宽度 {st['fwhm3']:.4f} nm")
            lines.append(f"RMS 宽度(2σ) {st['rms2']:.4f} nm    功率重心波长 {st['mean_wl']:.4f} nm")
        else:
            lines.append("区间内无有效数据点（可能全是 -210 dBm 或超出当前数据范围）")
        self._set_text(self.txt_lm, "\n".join(lines))

    # ---------- IP 设置对话框（仪器地址 + 电脑有线网卡 IP） ----------
    def show_ip_dialog(self):
        """右上角“IP 设置…”：修改仪器 IP/端口并立即重连；同时可设置本机电脑有线网卡的静态 IP。"""
        try:
            if self.ip_win is not None and self.ip_win.winfo_exists():
                self.ip_win.deiconify()
                self.ip_win.lift()
                self.ip_win.focus_force()
                return
        except Exception:
            pass
        top = tk.Toplevel(self.root)
        self.ip_win = top
        top.title("IP 设置（仪器与电脑网卡）")
        top.configure(bg=BG)
        top.resizable(False, False)
        top.transient(self.root)
        body = ttk.Frame(top, padding=14)
        body.pack(fill="both", expand=True)
        ttk.Label(body, text="AQ6375 仪器地址", style="Section.TLabel").pack(anchor="w")
        ttk.Label(body, text="光谱仪网络参数：IP 192.168.1.9，掩码 255.255.255.0，网关 192.168.1.1（端口 10001）。\n"
                             "电脑网卡需与仪器同网段（如电脑 192.168.1.20 / 255.255.255.0 / 网关 192.168.1.1）。批量/温控运行中切换会等当前任务结束后生效。",
                  style="Muted.TLabel", justify="left", wraplength=560).pack(anchor="w", pady=(4, 10))
        form = ttk.Frame(body)
        form.pack(fill="x")
        ttk.Label(form, text="仪器 IP", style="Muted.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        e_ip = ttk.Entry(form, width=22)
        e_ip.grid(row=0, column=1, sticky="w", pady=4)
        e_ip.insert(0, str(self.w.ip))
        ttk.Label(form, text="端口", style="Muted.TLabel").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        e_port = ttk.Entry(form, width=8)
        e_port.grid(row=1, column=1, sticky="w", pady=4)
        e_port.insert(0, str(self.w.port))
        lbl_err = ttk.Label(body, text="", style="Muted.TLabel", foreground="#e0a400", wraplength=560, justify="left")
        lbl_err.pack(anchor="w", pady=(6, 0))
        refs = {"top": top, "ip": e_ip, "port": e_port, "err": lbl_err}
        self._ip_refs = refs
        btns = ttk.Frame(body)
        btns.pack(fill="x", pady=(10, 0))

        # ---- 电脑有线网卡 IP（本机） ----
        ttk.Separator(body, orient="horizontal").pack(fill="x", pady=(12, 9))
        ttk.Label(body, text="电脑有线网卡 IP（本机）", style="Section.TLabel").pack(anchor="w")
        ttk.Label(body, text="调用随包 setup_pc_network.ps1（与独立“配置网卡”bat 同一套逻辑）：自动识别连接仪器的有线网卡，"
                             "设为静态 IPv4 + 默认网关，不改 Wi-Fi。应用时弹出管理员（UAC）确认。",
                  style="Muted.TLabel", justify="left", wraplength=560).pack(anchor="w", pady=(3, 6))
        pc_ip_row = ttk.Frame(body)
        pc_ip_row.pack(fill="x", pady=(4, 0))
        ttk.Label(pc_ip_row, text="电脑 IP", style="Muted.TLabel").pack(side="left", padx=(0, 5))
        e_pc_ip = ttk.Entry(pc_ip_row, width=14)
        e_pc_ip.insert(0, PC_IP_DEFAULT)
        e_pc_ip.pack(side="left")
        ttk.Label(pc_ip_row, text="子网掩码", style="Muted.TLabel").pack(side="left", padx=(12, 5))
        e_pc_mask = ttk.Entry(pc_ip_row, width=13)
        e_pc_mask.insert(0, PC_MASK_DEFAULT)
        e_pc_mask.pack(side="left")
        pc_gw_row = ttk.Frame(body)
        pc_gw_row.pack(fill="x", pady=(4, 0))
        ttk.Label(pc_gw_row, text="默认网关", style="Muted.TLabel").pack(side="left", padx=(0, 5))
        e_pc_gw = ttk.Entry(pc_gw_row, width=14)
        e_pc_gw.insert(0, PC_GATEWAY_DEFAULT)
        e_pc_gw.pack(side="left")
        ttk.Label(pc_gw_row, text="（留空=不设网关）", style="Muted.TLabel").pack(side="left", padx=(5, 0))
        pc_btn_row = ttk.Frame(body)
        pc_btn_row.pack(fill="x", pady=(7, 0))
        btn_pc_apply = ttk.Button(pc_btn_row, text="应用电脑 IP（需管理员）", command=lambda: _apply_pc())
        btn_pc_apply.pack(side="left")
        lbl_pc_stat = ttk.Label(body, text="", style="Muted.TLabel", wraplength=560, justify="left")
        lbl_pc_stat.pack(anchor="w", pady=(5, 0))
        refs.update({"pc_ip": e_pc_ip, "pc_mask": e_pc_mask, "pc_gw": e_pc_gw,
                     "pc_btn_apply": btn_pc_apply, "pc_stat": lbl_pc_stat})

        def _pc_set_buttons(enabled: bool):
            """应用按钮的启用/禁用（同时设置 state 标志与配置，确保立刻生效）。"""
            try:
                btn_pc_apply.configure(state=("normal" if enabled else "disabled"))
            except Exception:
                pass
            try:
                btn_pc_apply.state(["!disabled"] if enabled else ["disabled"])
            except Exception:
                pass

        def _apply_pc(_event=None):
            ip = e_pc_ip.get().strip()
            mask = e_pc_mask.get().strip()
            if not valid_pc_ipv4(ip):
                lbl_pc_stat.configure(text="⚠ 电脑 IP 格式无效：请输入 IPv4 单播地址（如 192.168.1.20）",
                                      foreground="#e0a400")
                return "break"
            prefix = mask_to_prefix(mask)
            if prefix is None:
                lbl_pc_stat.configure(text="⚠ 子网掩码无效：请输入连续掩码（如 255.255.255.0 → /24）",
                                      foreground="#e0a400")
                return "break"
            gw = e_pc_gw.get().strip()
            if gw:
                if not valid_pc_ipv4(gw):
                    lbl_pc_stat.configure(text="⚠ 默认网关格式无效：请输入 IPv4 地址（如 192.168.1.1）或留空",
                                          foreground="#e0a400")
                    return "break"
                if gw == ip:
                    lbl_pc_stat.configure(text="⚠ 默认网关不能与电脑 IP 相同", foreground="#e0a400")
                    return "break"
                if not ip_in_same_subnet(ip, prefix, gw):
                    lbl_pc_stat.configure(
                        text="⚠ 默认网关需与电脑 IP 在同一子网（如电脑 192.168.1.20/24 → 网关 192.168.1.1），或留空",
                        foreground="#e0a400")
                    return "break"
            instr_ip = e_ip.get().strip()
            if ip == instr_ip:
                lbl_pc_stat.configure(text="⚠ 电脑 IP 不能与仪器 IP 相同，请为电脑选同网段的其它地址",
                                      foreground="#e0a400")
                return "break"
            _pc_set_buttons(False)
            lbl_pc_stat.configure(text="正在请求管理员权限，请在弹出的 Windows 窗口中点“是”...", foreground=MUTED)
            try:
                top.update_idletasks()
            except Exception:
                pass
            launched, msg, res_file = launch_pc_network_script(ip, prefix, gateway=gw)
            refs["pc_result_file"] = res_file
            if not launched:
                _pc_set_buttons(True)
                lbl_pc_stat.configure(text="✗ " + msg, foreground="#f85149")
                return "break"
            lbl_pc_stat.configure(text=msg, foreground=MUTED)
            try:
                top.after(300, lambda: _poll_pc_result(0))
            except Exception as e:  # noqa: BLE001
                _pc_set_buttons(True)
                lbl_pc_stat.configure(text=f"✗ 启动结果轮询失败：{e}", foreground="#f85149")
            return "break"

        def _pc_btn_reenable():
            _pc_set_buttons(True)

        def _reconnect_after_pc_ip(instr_ip):
            """电脑网卡 IP 修改后，按当前仪器 IP 触发一次重连。"""
            ip_now = instr_ip
            try:
                ip_now = self.w.ip if self.ip_win is None else e_ip.get().strip()
            except Exception:
                pass
            if not valid_instrument_host(ip_now):
                ip_now = str(self.w.ip)
            try:
                self.w.set_target(ip_now, int(self.w.port))
                self._set_msg(f"电脑网卡 IP 已变更，正在重新连接仪器 {ip_now}:{self.w.port} ...")
            except Exception:
                pass

        def _poll_pc_result(n=0):
            try:
                if not (self.ip_win is top and top.winfo_exists()):
                    return
            except Exception:
                return
            res_file = refs.get("pc_result_file") or PC_IP_RESULT_FILE
            parsed = parse_pc_ip_result(res_file)
            if parsed is None:
                if n >= 120:
                    _pc_btn_reenable()
                    lbl_pc_stat.configure(
                        text="⚠ 等待管理员脚本结果超时（请确认 UAC 弹窗是否已点“是”；可查看 Windows 网卡 IPv4 设置确认）",
                        foreground="#e0a400")
                    return
                try:
                    top.after(300, lambda: _poll_pc_result(n + 1))
                except Exception:
                    pass
                return
            ok, detail = parsed
            _pc_btn_reenable()
            if ok:
                raw = detail or ""
                if "|" in raw:
                    ips_part, gw_part = raw.split("|", 1)
                else:
                    ips_part, gw_part = raw, ""
                ips_part, gw_part = ips_part.strip(), gw_part.strip()
                ip = e_pc_ip.get().strip()
                prefix = mask_to_prefix(e_pc_mask.get().strip()) or 24
                instr_ip = e_ip.get().strip()
                try:
                    ipaddress.IPv4Address(instr_ip)
                    instr_is_ip = True
                except Exception:
                    instr_is_ip = False
                note = ""
                if instr_is_ip and not ip_in_same_subnet(ip, prefix, instr_ip):
                    note = f"；注意：与仪器 IP {instr_ip} 不在同一子网，可能连不上仪器"
                ip_txt = ips_part or (ip + '/' + str(prefix))
                gw_txt = gw_part or e_pc_gw.get().strip()
                head = f"✓ 电脑网卡 IP 已设置：{ip_txt}"
                if gw_txt:
                    head += f"，网关 {gw_txt}"
                text = head + note
                lbl_pc_stat.configure(text=text, foreground="#3fb950")
                self._set_msg(text)
                # 网卡地址变了：自动重连仪器（等待 1.5 秒让网卡生效）
                try:
                    top.after(1500, lambda: _reconnect_after_pc_ip(instr_ip))
                except Exception:
                    pass
            else:
                lbl_pc_stat.configure(text="✗ 设置电脑 IP 失败：" + (detail or "未知错误"), foreground="#f85149")
                self._set_msg("设置电脑 IP 失败：" + (detail or "未知错误"))

        def _reset_default():
            e_ip.delete(0, "end")
            e_ip.insert(0, "192.168.1.9")
            e_port.delete(0, "end")
            e_port.insert(0, "10001")
            e_pc_ip.delete(0, "end")
            e_pc_ip.insert(0, PC_IP_DEFAULT)
            e_pc_mask.delete(0, "end")
            e_pc_mask.insert(0, PC_MASK_DEFAULT)
            e_pc_gw.delete(0, "end")
            e_pc_gw.insert(0, PC_GATEWAY_DEFAULT)
            lbl_err.configure(text="已填入默认仪器地址 192.168.1.9:10001 与电脑默认 IP 192.168.1.20/24、网关 192.168.1.1；点对应按钮生效")

        def _close(_event=None):
            try:
                top.destroy()
            except Exception:
                pass
            self.ip_win = None
            self._ip_refs = None

        def _apply(_event=None):
            ip = e_ip.get().strip()
            port_raw = e_port.get().strip()
            if not valid_instrument_host(ip):
                lbl_err.configure(text="IP 地址格式无效：请输入 IPv4 地址（如 192.168.1.9）或合法主机名")
                return "break"
            try:
                port = int(port_raw)
                if not (1 <= port <= 65535):
                    raise ValueError
            except Exception:
                lbl_err.configure(text="端口需为 1~65535 的整数（AQ6375 默认 10001）")
                return "break"
            ok = configure_instrument_target(ip, port, persist=True)
            self.w.set_target(ip, port)
            self._params_filled = False
            self._last_dev_target = None
            try:
                self.lbl_sub.configure(text=f"{ip}:{port} · 正在切换仪器地址 ...")
                self.root.title(f"AQ6375 实时光谱监测 · {ip}:{port}")
            except Exception:
                pass
            extra = "" if ok else "（设置文件写入失败，本次仅临时生效）"
            self._set_msg(f"仪器地址已设为 {ip}:{port}，正在断开旧连接并重连{extra}")
            _close()
            return "break"

        def _on_return(_event=None):
            try:
                w = top.focus_get()
            except Exception:
                w = None
            if w in (e_pc_ip, e_pc_mask, e_pc_gw):
                return _apply_pc()
            return _apply()

        e_pc_ip.bind("<Return>", _apply_pc)
        e_pc_mask.bind("<Return>", _apply_pc)
        e_pc_gw.bind("<Return>", _apply_pc)
        ttk.Button(btns, text="恢复默认", command=_reset_default).pack(side="left")
        ttk.Button(btns, text="取消", command=_close).pack(side="right")
        ttk.Button(btns, text="保存并重连", style="Accent.TButton", command=_apply).pack(side="right", padx=(0, 6))
        top.bind("<Return>", _on_return)
        top.bind("<Escape>", lambda e: _close())
        top.protocol("WM_DELETE_WINDOW", _close)
        top.update_idletasks()
        try:
            x = self.root.winfo_rootx() + max(40, (self.root.winfo_width() - top.winfo_reqwidth()) // 2)
            y = self.root.winfo_rooty() + max(40, (self.root.winfo_height() - top.winfo_reqheight()) // 3)
            top.geometry(f"+{x}+{y}")
        except Exception:
            pass
        e_ip.focus_set()
        e_ip.select_range(0, "end")
        lbl_pc_stat.configure(
            text="默认：电脑 192.168.1.20 / 255.255.255.0 / 网关 192.168.1.1（光谱仪 IP 192.168.1.9 / 255.255.255.0 / 网关 192.168.1.1）；修改后点“应用电脑 IP（需管理员）”。",
            foreground=MUTED)

    # ---------- 功能说明窗口 ----------
    def show_help(self):
        if self.help_win is None:
            self.help_win = HelpWindow(self.root)
        self.help_win.show()

    # ---------- 操作：仪器分析 / 标记 ----------
    def _current_cat(self) -> str:
        return CAT_LABEL_TO_KEY.get(self.var_cat.get(), "SWTHresh")

    def run_analysis(self):
        if self._batch_busy():
            return
        cat = self._current_cat()
        self.w.analyze(cat)
        self._set_msg(f"已请求仪器分析：{CAT_TITLE.get(cat, cat)}（如正在扫描，将在本帧扫描结束后执行）")

    def _on_cat_changed(self, _event=None):
        cat = self._current_cat()
        self.lbl_cat_desc.configure(text=CAT_DESC.get(cat, ""))
        if self.var_auto_an.get():
            self.w.set_auto_analysis(cat)
            self._set_msg(f"随扫描自动分析已切换为：{CAT_TITLE.get(cat, '')}")

    def _on_auto_an(self):
        if self.batch_running:
            self.var_auto_an.set(False)
            self._set_msg("批量扫描运行中：不能开启随扫描自动分析；请等批量结束或先停止批量")
            return
        if self.var_auto_an.get():
            self.w.set_auto_analysis(self._current_cat())
            self._set_msg(f"已开启随扫描自动分析：{CAT_TITLE.get(self._current_cat(), '')}")
        else:
            self.w.set_auto_analysis(None)
            self._set_msg("已关闭随扫描自动分析")

    def _marker(self, op, **kw):
        if self._batch_busy():
            return
        self.w.marker_cmd(op, **kw)
        if op == "max":
            self._set_msg("请求峰搜索：移动标记 M0 → 当前轨迹最高峰 ...")
        elif op == "min":
            self._set_msg("请求谷搜索：移动标记 M0 → 当前轨迹最低谷 ...")
        elif op == "clear":
            self._set_msg("请求清除全部标记 ...")
        elif op == "copy":
            self._set_msg(f"请求把 M{kw.get('dst', '?')} 放到移动标记 M0 当前位置 ...")

    def _on_plot_click(self, event):
        if event.inaxes is not self.ax or event.xdata is None or not self.frame:
            return
        x_nm = float(x_from_display(event.xdata, self.x_unit))
        lo, hi = sorted((float(self.frame[4][0]), float(self.frame[4][-1])))
        if not math.isfinite(x_nm):
            return
        wl = min(max(x_nm, lo), hi)
        target = self.var_place.get()
        if target.startswith("线标记"):
            key = "l1" if target.endswith("L1") else "l2"
            self.lm[key] = wl
            try:
                _entry = self.e_l1 if key == "l1" else self.e_l2
                _entry.delete(0, "end")
                _entry.insert(0, f"{wl:.3f}")
            except Exception:
                pass
            self._render_line_markers()
            self._update_interval_text()
            self.canvas.draw()
            self._set_msg(f"已放置线标记 {key.upper()} @ {wl:.3f} nm（软件统计，不改变仪器状态）")
            return
        n = {"移动 M0": 0, "固定 M1": 1, "固定 M2": 2}.get(target, 0)
        if self._batch_busy():
            return
        self.w.marker_cmd("place", marker=n, wl=wl)
        self._set_msg(f"正在放置 M{n} @ {wl:.2f} nm ...")

    # ---------- 操作：自动保存 ----------
    def _on_autosave(self):
        self._auto_count = 0
        self._auto_last = time.time()
        if self.var_autosave.get():
            self._set_msg(f"已开启自动保存：{self.var_auto_mode.get()}，N = {self.e_autonum.get().strip()}（输出到 snapshots\\auto\\）")
        else:
            self._set_msg("已关闭自动保存")

    # ---------- 操作：稳定性 ----------
    def _ensure_stab_window(self):
        if self.stab["win"] is None:
            self.stab["win"] = StabilityWindow(self.root)
        return self.stab["win"]

    def show_stability_window(self):
        win = self._ensure_stab_window()
        win.show()
        win.update(self.stab["rows"])

    def start_stability(self):
        if self._batch_busy():
            return
        if self.stab["active"]:
            return
        if not self.frame:
            self._set_msg("还没有光谱数据，无法开始稳定性记录")
            return
        try:
            SNAP_DIR.mkdir(exist_ok=True)
            stamp = time.strftime("%Y%m%d_%H%M%S")
            path = SNAP_DIR / f"stability_{stamp}.csv"
            k = 1
            while path.exists():
                k += 1
                path = SNAP_DIR / f"stability_{stamp}_{k}.csv"
            f = open(path, "w", newline="", encoding="utf-8-sig")
            wr = csv.writer(f)
            wr.writerow(["时间", "相对秒", "轨迹", "属性", "峰值功率_dBm", "峰值波长_nm", "积分总功率_dBm", "点数"])
            f.flush()
            self.stab.update({"active": True, "file": f, "wr": wr, "t0": time.time(), "rows": [], "path": str(path)})
            self.btn_stab_start.configure(state="disabled")
            self.btn_stab_stop.configure(state="normal")
            win = self._ensure_stab_window()
            win.show()
            win.reset()
            self._update_stab_text()
            self._set_msg(f"已开始稳定性记录：{path.name}（每个新扫描帧记一次）")
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"无法开始稳定性记录：{e}")

    def stop_stability(self):
        if not self.stab["active"]:
            return
        try:
            self.stab["file"].close()
        except Exception:
            pass
        self.stab.update({"active": False, "file": None, "wr": None})
        self.btn_stab_start.configure(state="normal")
        self.btn_stab_stop.configure(state="disabled")
        self._set_msg(f"已停止稳定性记录，共 {len(self.stab['rows'])} 个样本：snapshots\\{Path(self.stab['path']).name}")
        self._update_stab_text()

    def _add_stability_sample(self, frame):
        seq, _tstr, trace, attr, x, y, _elapsed = frame
        peak_i = max(range(len(y)), key=y.__getitem__)
        now = time.time()
        pw = float(y[peak_i])
        wl = float(x[peak_i])
        tp = total_power_dbm(y)
        rel = now - self.stab["t0"]
        row = {"rel": rel, "power": pw, "wl": wl, "total": tp, "trace": trace, "attr": attr}
        self.stab["rows"].append(row)
        try:
            self.stab["wr"].writerow([time.strftime("%Y-%m-%d %H:%M:%S"), f"{rel:.3f}", trace, attr,
                                      f"{pw:.4f}", f"{wl:.6f}", f"{tp:.4f}", len(x)])
            self.stab["file"].flush()
        except Exception:
            pass
        self._update_stab_text()
        if self.stab["win"] is not None:
            self.stab["win"].update(self.stab["rows"])

    def _update_stab_text(self):
        rows = self.stab["rows"]
        lines = []
        if not rows:
            lines.append("尚未记录样本。" + ("正在等待新扫描帧 ..." if self.stab["active"] else ""))
            if self.stab.get("path"):
                lines.append("CSV: snapshots\\" + Path(self.stab["path"]).name)
            self._set_text(self.txt_stab, "\n".join(lines))
            return
        dur = rows[-1]["rel"] - rows[0]["rel"] if len(rows) > 1 else 0.0
        lines.append(f"状态: {'记录中' if self.stab['active'] else '已停止'}    样本数: {len(rows)}    时长: {dur:.1f} s")
        lines.append("CSV: snapshots\\" + Path(self.stab["path"]).name)

        def stats(vals):
            n = len(vals)
            mean = sum(vals) / n
            if n > 1:
                var = sum((v - mean) ** 2 for v in vals) / (n - 1)
                sd = math.sqrt(var)
            else:
                sd = 0.0
            return mean, sd, max(vals) - min(vals)

        specs = [("峰值功率", "power", "dBm", "{:.3f}"), ("峰值波长", "wl", "nm", "{:.4f}"),
                 ("积分总功率", "total", "dBm", "{:.3f}")]
        for name, key, unit, fmt in specs:
            vals = [r[key] for r in rows]
            if any(isinstance(v, float) and math.isnan(v) for v in vals):
                vals = [v for v in vals if not (isinstance(v, float) and math.isnan(v))]
                if not vals:
                    lines.append(f"{name} ({unit}): 无有效数据")
                    continue
            m, sd, pp = stats(vals)
            lines.append(f"{name} ({unit})\n  均值 {fmt.format(m)}  标准差 {fmt.format(sd)}  峰峰值 {fmt.format(pp)}")
        self._set_text(self.txt_stab, "\n".join(lines))

    # ---------- 批量扫描 ----------
    def _batch_busy(self) -> bool:
        if self.batch_running:
            self._set_msg("批量扫描运行中：请等批量结束，或先到“批量”页点“停止批量”")
            return True
        return False

    def _batch_fill_current(self):
        try:
            center = self.e_center.get().strip()
            span = self.e_span.get().strip()
            rbw = self.c_rbw.get().strip()
            sens = self.c_sens.get().strip()
            points = self.e_points.get().strip()
        except Exception:
            return
        if not (center and span and rbw and sens and points):
            self._set_msg("当前“测量条件行”不完整，无法填入批量列表")
            return
        line = f"当前条件, {center}, {span}, {rbw}, {sens}, {points}"
        cur = self.txt_batch_in.get("1.0", "end").rstrip("\r\n")
        self.txt_batch_in.delete("1.0", "end")
        self.txt_batch_in.insert("1.0", (cur + "\n" if cur.strip() else "") + line + "\n")
        self._set_msg(f"已把当前测量条件追加到批量列表：{line}")

    def _batch_import(self):
        try:
            path = filedialog.askopenfilename(
                title="导入批量扫描条件列表",
                filetypes=[("文本/CSV 文件", "*.txt *.csv *.tsv"), ("所有文件", "*.*")])
        except Exception:
            path = ""
        if not path:
            return
        data = None
        for enc in ("utf-8-sig", "gbk", "utf-8"):
            try:
                data = Path(path).read_text(encoding=enc)
                break
            except UnicodeDecodeError:
                continue
            except Exception as e:  # noqa: BLE001
                self._set_msg(f"读取列表失败：{e}")
                return
        if data is None:
            self._set_msg("读取列表失败：无法识别文件编码")
            return
        lines = data.splitlines()
        if lines:
            low = lines[0].lower()
            if any(k in low for k in ("中心", "center")) and any(k in low for k in ("跨度", "span")):
                lines = lines[1:]      # 自动跳过表头
        body = [ln for ln in lines if ln.strip() and not ln.strip().startswith(("#", "//"))]
        self.txt_batch_in.delete("1.0", "end")
        self.txt_batch_in.insert("1.0", "\n".join(lines).rstrip() + "\n")
        self._set_msg(f"已导入批量列表：{Path(path).name}（{len(body)} 行，开始前会校验）")

    def _batch_export(self):
        try:
            path = filedialog.asksaveasfilename(
                title="导出批量扫描条件列表", defaultextension=".txt",
                initialfile=f"batch_conditions_{time.strftime('%Y%m%d_%H%M%S')}.txt",
                filetypes=[("文本文件", "*.txt"), ("CSV 文件", "*.csv")])
        except Exception:
            path = ""
        if not path:
            return
        try:
            Path(path).write_text(self.txt_batch_in.get("1.0", "end").rstrip() + "\n", encoding="utf-8-sig")
            self._set_msg(f"已导出批量条件列表：{Path(path).name}")
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"导出失败：{e}")

    def _batch_clear(self):
        self.txt_batch_in.delete("1.0", "end")
        self._set_msg("已清空批量条件列表")

    def start_batch(self):
        if self.batch_running:
            self._set_msg("批量扫描正在运行")
            return
        if self.temp_active:
            self._set_msg("温控联动运行中：请先在“温控”页点“停止联动”，再开始批量扫描")
            return
        jobs, errors = parse_batch_text(self.txt_batch_in.get("1.0", "end"))
        if errors:
            msg_lines = ["批量条件有误，请修正后再开始："]
            for ln, why in errors[:12]:
                msg_lines.append(f"  第 {ln} 行：{why}" if ln else f"  {why}")
            if len(errors) > 12:
                msg_lines.append(f"  …… 共 {len(errors)} 处错误")
            self._set_text(self.txt_batch_out, "\n".join(msg_lines))
            self.lbl_batch.configure(text=f"列表校验失败：共 {len(errors)} 处错误")
            self._set_msg("批量条件有误，详情见“批量”页下方提示")
            return
        trace = self.frame[2] if self.frame else (self.var_trace.get() or "")
        attr = self.frame[3] if self.frame else (self.var_attr.get() or "")
        if attr == "FIX":
            msg = f"当前轨迹 {trace} 属性为 FIX（冻结），扫描不会写入，不能批量扫描；请先在工具栏把“轨迹属性”设为 WRITE"
            self._set_text(self.txt_batch_out, "批量扫描未执行：\n" + msg)
            self.lbl_batch.configure(text="未开始：轨迹属性为 FIX")
            self._set_msg(msg)
            return
        # 批量先暂停实时刷新
        if self.live:
            self.toggle_live()
        # 清理上一次遗留事件
        while True:
            try:
                self.w.batch_q.get_nowait()
            except queue.Empty:
                break
        self.w.batch_cancel.clear()
        SNAP_DIR.mkdir(exist_ok=True)
        stamp = time.strftime("%Y%m%d_%H%M%S")
        bdir = SNAP_DIR / f"batch_{stamp}"
        k = 1
        while bdir.exists():
            k += 1
            bdir = SNAP_DIR / f"batch_{stamp}_{k}"
        bdir.mkdir(parents=True, exist_ok=True)
        self.batch_dir = bdir
        self.batch_jobs = jobs
        self.batch_total = len(jobs)
        self.batch_done = 0
        self.batch_rows = []
        self.batch_start_time = time.time()
        self._batch_last_phase = ""
        self._batch_summary_init()
        self.batch_running = True
        self.pb_batch.configure(maximum=max(1, self.batch_total), value=0)
        self.btn_batch_start.configure(state="disabled")
        self.btn_batch_stop.configure(state="normal")
        self.btn_batch_dir.configure(state="normal")
        self.lbl_batch.configure(text=f"准备开始：共 {self.batch_total} 组 → snapshots\\{bdir.name}\\")
        self._set_text(self.txt_batch_out,
                       f"批量任务已提交：共 {self.batch_total} 组，轨迹 {trace or '当前'}，输出目录 snapshots\\{bdir.name}\\\n"
                       "等待仪器响应（如正在扫描，会在当前这一帧结束后开始）...")
        self._set_msg(f"批量扫描开始：共 {self.batch_total} 组，输出 snapshots\\{bdir.name}\\")
        self.w.batch_start(jobs)

    def stop_batch(self):
        if not self.batch_running:
            return
        self.w.batch_stop()
        self.lbl_batch.configure(text="正在停止：中止当前扫描，已完成的结果会保留 ...")
        self._set_msg("已请求停止批量扫描：正在中止当前扫描 ...")

    def open_batch_dir(self):
        try:
            if self.batch_dir and Path(self.batch_dir).exists():
                os.startfile(str(self.batch_dir))
            else:
                self._set_msg("还没有批量扫描输出目录（先在“批量”页运行一次）")
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"无法打开批量文件夹：{e}")

    def _batch_summary_init(self):
        self.batch_summary_path = self.batch_dir / "汇总.csv"
        try:
            with open(self.batch_summary_path, "w", newline="", encoding="utf-8-sig") as f:
                csv.writer(f).writerow(BATCH_SUMMARY_HEADER)
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"无法创建批量汇总表：{e}")

    def _batch_summary_append(self, row):
        try:
            with open(self.batch_summary_path, "a", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(row)
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"写入批量汇总表失败：{e}")

    @staticmethod
    def _batch_fnum(d, key, fmt=".6g"):
        try:
            v = d.get(key)
            if v is None or v == "":
                return ""
            return format(float(v), fmt)
        except Exception:
            return ""

    def _batch_save_png(self, path, idx, total, job, trace, x, y, peak_i, elapsed):
        fig = Figure(figsize=(8.0, 4.5), dpi=130, facecolor=PLOT_BG)
        FigureCanvasAgg(fig)
        ax = fig.add_subplot(111)
        ax.set_facecolor(PLOT_BG)
        ax.plot(x, y, color=TRACE_YELLOW, linewidth=1.05, zorder=3)
        ax.grid(True, color=GRID, linewidth=0.6)
        ax.tick_params(colors=MUTED, labelsize=8.5)
        for sp in ax.spines.values():
            sp.set_color(BORDER)
        ax.set_xlabel("波长 Wavelength (nm)", color=MUTED, fontsize=9)
        ax.set_ylabel("功率 Power (dBm)", color=MUTED, fontsize=9)
        label = job.get("label", "")
        title = (f"#{idx}/{total} {label} · {trace}\n"
                 f"中心 {float(job.get('center', 0)):g} nm · 跨度 {float(job.get('span', 0)):g} nm · "
                 f"分辨率 {float(job.get('rbw', 0)):g} nm · {job.get('sens', '')} · {job.get('points', '')} 点")
        ax.set_title(title, loc="left", color=FG, fontsize=9.5, pad=8)
        if x and y:
            ax.text(0.995, 0.965, f"峰值 {float(y[peak_i]):.3f} dBm @ {float(x[peak_i]):.4f} nm\n耗时 {elapsed:.2f} s",
                    transform=ax.transAxes, ha="right", va="top", color=FG, fontsize=8.5,
                    bbox=dict(facecolor=PLOT_BG, edgecolor="none", alpha=0.72, pad=2))
        fig.tight_layout()
        fig.savefig(path, facecolor=PLOT_BG)
        fig.clear()

    def _batch_meta(self, idx, job, frame, actual, csv_path, png_name, json_name, peak_i, tot, elapsed,
                    screen_info=None):
        _seq, _tstr, trace, attr, x, y, _e = frame

        def jnum(v):
            try:
                fv = float(v)
                return fv if math.isfinite(fv) else None
            except Exception:
                return None

        actual = actual if isinstance(actual, dict) else {}
        return {
            "schema": "aq6375_monitor.batch_item/1",
            "saved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "save_type": "批量",
            "batch": {"index": idx, "total": self.batch_total, "label": job.get("label", ""),
                      "dir": self.batch_dir.name if self.batch_dir else ""},
            "requested_conditions": {
                "center_nm": jnum(job.get("center")), "span_nm": jnum(job.get("span")),
                "resolution_nm": jnum(job.get("rbw")), "sensitivity": job.get("sens", ""),
                "points": job.get("points"),
            },
            "actual_conditions": {
                "center_nm": jnum(actual.get("center")), "span_nm": jnum(actual.get("span")),
                "resolution_nm": jnum(actual.get("rbw")), "sensitivity": actual.get("sens", ""),
                "points": actual.get("points"),
            },
            "trace": trace,
            "trace_attribute": attr,
            "data_axis": {
                "wavelength_unit": "nm", "power_unit": "dBm",
                "start_wavelength_nm": jnum(x[0]) if x else None,
                "stop_wavelength_nm": jnum(x[-1]) if x else None,
                "points": len(x),
            },
            "peak": {"wavelength_nm": jnum(x[peak_i]) if x else None,
                     "power_dbm": jnum(y[peak_i]) if y else None},
            "integrated_power_dbm": jnum(tot),
            "scan_elapsed_s": round(float(elapsed), 3),
            "instrument_screen": screen_info if isinstance(screen_info, dict)
                                  else self._screen_info_failed("未包含仪器屏幕结果"),
            "files": {"csv": csv_path.name, "png": png_name or "", "json": json_name},
        }

    def _batch_handle_item(self, payload):
        try:
            idx = int(payload.get("index", 0))
            job = payload.get("job", {}) or {}
            actual = payload.get("actual", {}) or {}
            frame = payload.get("frame")
            if frame is None:
                return
            _seq, _tstr, trace, attr, x, y, elapsed = frame
            folder = self.batch_dir
            label = job.get("label", f"#{idx}")
            safe = safe_filename(label, f"item{idx:03d}")
            stem = f"{idx:03d}_{safe}_{trace}"
            base_stem = stem
            k = 1
            while (folder / f"{stem}.csv").exists():
                k += 1
                stem = f"{base_stem}_{k}"
            csv_path = folder / f"{stem}.csv"
            png_path = folder / f"{stem}.png"
            json_path = folder / f"{stem}.json"
            with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(["wavelength_nm", "power_dbm"])
                for a, b in zip(x, y):
                    w.writerow([f"{a:.6f}", f"{b:.4f}"])
            peak_i = None
            for i2, v in enumerate(y):
                if v > -200.0 and (peak_i is None or v > y[peak_i]):
                    peak_i = i2
            if peak_i is None:
                peak_i = max(range(len(y)), key=y.__getitem__) if y else 0
            peak_wl = float(x[peak_i]) if x else float("nan")
            peak_pw = float(y[peak_i]) if y else float("nan")
            tot = total_power_dbm(y)
            png_name = ""
            if self.var_batch_png.get():
                try:
                    self._batch_save_png(png_path, idx, self.batch_total, job, trace, x, y, peak_i, elapsed)
                    png_name = png_path.name
                except Exception as e:  # noqa: BLE001
                    self._set_msg(f"批量第 {idx} 组 PNG 保存失败：{e}")
            json_name = ""
            screen_info = self._save_screen_bytes_from_res(payload.get("screen"), folder, stem)
            try:
                meta = self._batch_meta(idx, job, frame, actual, csv_path, png_name, json_path.name,
                                        peak_i, tot, elapsed, screen_info)
                json_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
                json_name = json_path.name
            except Exception:  # noqa: BLE001
                pass
            row = [
                idx, label, trace, attr,
                self._batch_fnum(job, "center", "g"), self._batch_fnum(job, "span", "g"),
                self._batch_fnum(job, "rbw", "g"), job.get("sens", ""), job.get("points", ""),
                self._batch_fnum(actual, "center", "g"), self._batch_fnum(actual, "span", "g"),
                self._batch_fnum(actual, "rbw", "g"), actual.get("sens", ""), actual.get("points", ""),
                f"{x[0]:.4f}" if x else "", f"{x[-1]:.4f}" if x else "", len(x),
                f"{peak_pw:.3f}", f"{peak_wl:.4f}", f"{tot:.3f}",
                f"{elapsed:.2f}", time.strftime("%Y-%m-%d %H:%M:%S"),
                csv_path.name, png_name, json_name, "",
            ]
            self._batch_summary_append(row)
            # 同步界面测量条件行与中心值（以仪器回读为准，回读缺失时用设定值）
            try:
                self._fill_entry(self.e_center, f"{float(actual.get('center', job.get('center'))):g}")
                self._fill_entry(self.e_span, f"{float(actual.get('span', job.get('span'))):g}")
                self.c_rbw.set(f"{float(actual.get('rbw', job.get('rbw'))):g}")
                self.c_sens.set(str(actual.get("sens", job.get("sens", ""))))
                self._fill_entry(self.e_points, str(int(float(actual.get("points", job.get("points"))))))
            except Exception:
                pass
            lines = [
                f"[{idx:02d}/{self.batch_total}] {label} · 中心 {job.get('center', 0):g} nm / 跨度 {job.get('span', 0):g} nm"
                f" / 分辨率 {job.get('rbw', 0):g} nm / {job.get('sens', '')} / {job.get('points', '')} 点",
                f"    峰值 {peak_pw:.3f} dBm @ {peak_wl:.4f} nm · 积分总功率 {tot:.3f} dBm · 耗时 {elapsed:.2f} s",
                f"    保存：{csv_path.name}" + (f" + {png_name}" if png_name else "")
                + (f" + {json_name}" if json_name else "")
                + (f" + 仪器屏幕 {self._screen_file_of(screen_info)}" if screen_info.get("ok") else
                   f"（仪器屏幕失败：{screen_info.get('error', '未知')}，数据已保存）"),
            ]
            self.batch_rows.extend(lines)
            self.batch_done = max(self.batch_done, idx)
            self.pb_batch.configure(value=min(self.batch_total, self.batch_done))
            self._set_text(self.txt_batch_out, "\n".join(self.batch_rows))
            self._set_msg(f"批量 {idx}/{self.batch_total} 已保存：snapshots\\{folder.name}\\{csv_path.name}（并写入汇总.csv）")
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"批量结果保存失败：{type(e).__name__}: {e}")

    def _batch_handle_error(self, payload):
        idx = int(payload.get("index", 0))
        job = payload.get("job", {}) or {}
        err = payload.get("error", "")
        label = job.get("label", f"#{idx}")
        trace = self.frame[2] if self.frame else ""
        attr = self.frame[3] if self.frame else ""
        row = [
            idx, label, trace, attr,
            self._batch_fnum(job, "center", "g"), self._batch_fnum(job, "span", "g"),
            self._batch_fnum(job, "rbw", "g"), job.get("sens", ""), job.get("points", ""),
            "", "", "", "", "", "", "", "",
            "", "", "", "", time.strftime("%Y-%m-%d %H:%M:%S"),
            "", "", "", f"失败：{err}",
        ]
        self._batch_summary_append(row)
        self.batch_rows.append(f"[{idx:02d}/{self.batch_total}] {label} · 失败：{err}")
        self.batch_done = max(self.batch_done, idx)
        self.pb_batch.configure(value=min(self.batch_total, self.batch_done))
        self._set_text(self.txt_batch_out, "\n".join(self.batch_rows))
        self._set_msg(f"批量第 {idx} 组失败：{err}（已记入汇总，继续下一组）")

    def _batch_handle_done(self, payload):
        self.batch_running = False
        self.btn_batch_start.configure(state="normal")
        self.btn_batch_stop.configure(state="disabled")
        err = payload.get("error") or ""
        total = int(payload.get("total", self.batch_total) or 0)
        completed = int(payload.get("completed", self.batch_done) or 0)
        aborted = bool(payload.get("aborted", False))
        dur = time.time() - self.batch_start_time if self.batch_start_time else 0.0
        if total == 0 and err:
            # 开始前被拒绝（如 FIX 轨迹 / 空列表）
            self.lbl_batch.configure(text="未开始：" + err)
            self._set_text(self.txt_batch_out, "批量扫描未执行：\n" + err)
            self._set_msg("批量扫描未执行：" + err)
            return
        if err:
            word = "连接/超时中断"
        elif aborted:
            word = "已停止"
        else:
            word = "完成"
        lines = list(self.batch_rows)
        lines.append("")
        lines.append(f"=== 批量结束：{word} · 完成 {completed}/{total} 组 · 用时 {dur:.1f} s ===")
        if err:
            lines.append(f"中断原因：{err}")
        if self.batch_dir:
            lines.append(f"输出目录：snapshots\\{self.batch_dir.name}\\    汇总表：汇总.csv")
        self._set_text(self.txt_batch_out, "\n".join(lines))
        self.lbl_batch.configure(text=f"{word}：{completed}/{total} 组 · 用时 {dur:.1f} s")
        summary = f"snapshots\\{self.batch_dir.name}\\汇总.csv" if self.batch_dir else "汇总.csv"
        self._set_msg(f"批量扫描{word}：完成 {completed}/{total} 组，汇总表 {summary}")

    def _poll_batch(self, progress):
        while True:
            try:
                kind, payload = self.w.batch_q.get_nowait()
            except queue.Empty:
                break
            if not self.batch_running:
                continue
            if kind == "item":
                self._batch_handle_item(payload)
            elif kind == "error":
                self._batch_handle_error(payload)
            elif kind == "done":
                self._batch_handle_done(payload)
        if self.batch_running and isinstance(progress, dict):
            phase = progress.get("phase", "")
            cur = int(progress.get("cur", 0) or 0)
            total = int(progress.get("total", self.batch_total) or self.batch_total or 0)
            label = progress.get("label", "")
            key = f"{phase}|{cur}|{label}|{self.batch_done}"
            if key != self._batch_last_phase:
                self._batch_last_phase = key
                if cur:
                    self.lbl_batch.configure(
                        text=f"运行中 {cur}/{total} · {label} · {phase}（已完成 {self.batch_done} 组）")
                else:
                    self.lbl_batch.configure(text=f"运行中 · {phase}（已完成 {self.batch_done} 组）")

    # ---------- 仪器文件管理（内部内存 / USB，第 15 项） ----------
    def _mmem_drive_code(self) -> str:
        return "EXT" if "EXT" in self.var_mmem_drive.get().upper() else "INT"

    def _mmem_dest_dir(self) -> Path:
        return DATA_ROOT / "instrument_files" / self._mmem_drive_code()

    def _append_mmem_log(self, line: str, keep_lines: int = 400):
        self._mmem_log.append(line)
        if len(self._mmem_log) > keep_lines:
            self._mmem_log = self._mmem_log[-keep_lines:]
        self._set_text(self.txt_mmem, "\n".join(self._mmem_log))

    def _on_mmem_drive(self, _event=None):
        drive = self._mmem_drive_code()
        self.mmem_dest = DATA_ROOT / "instrument_files" / drive
        self.mmem_state = {"ok": False, "drive": drive, "dir": "", "free": 0, "count": 0,
                           "files": [], "error": "", "time": ""}
        self.lbl_mmem_status.configure(text=f"目的文件夹：instrument_files\\{drive}")
        self.mmem_refresh()

    def _on_mmem_filter(self, _event=None):
        if isinstance(self.mmem_state, dict) and self.mmem_state.get("ok") \
                and self.mmem_state.get("drive") == self._mmem_drive_code():
            self._fill_mmem_tree(self.mmem_state)

    def mmem_refresh(self):
        if self._batch_busy():
            return
        if self.mmem_downloading:
            self._set_msg("文件正在下载，请等待完成后再刷新")
            return
        drive = self._mmem_drive_code()
        self.mmem_dest = DATA_ROOT / "instrument_files" / drive
        self.lbl_mmem_info.configure(text="读取中 ...")
        self.lbl_mmem_status.configure(text=f"目的文件夹：instrument_files\\{drive}    正在读取列表 ...")
        try:
            self.tree_mmem.delete(*self.tree_mmem.get_children())
        except Exception:
            pass
        self._mmem_iid_map.clear()
        self._set_msg(f"正在读取仪器 {drive} 文件列表（如正在扫描/实时刷新，会在当前帧结束后读取）...")
        self.w.mmem_list(drive)

    def _fill_mmem_tree(self, res):
        try:
            self.tree_mmem.delete(*self.tree_mmem.get_children())
        except Exception:
            pass
        self._mmem_iid_map.clear()
        if not isinstance(res, dict) or not res.get("ok"):
            self.mmem_files = []
            err = (res or {}).get("error", "") if isinstance(res, dict) else ""
            self.lbl_mmem_info.configure(text="读取失败")
            if err:
                self._append_mmem_log(f"读取 {(res or {}).get('drive', '')} 文件列表失败：{err}")
                self._set_msg(f"读取仪器文件列表失败：{err}")
            return
        self.mmem_files = list(res.get("files") or [])
        flt = (self.var_mmem_filter.get() or "全部").upper()
        shown = 0
        for i, name in enumerate(self.mmem_files):
            ext = Path(str(name).strip()).suffix.lstrip(".").upper() or "无扩展名"
            if flt != "全部":
                if flt == "其他":
                    if ext in ("CSV", "BMP"):
                        continue
                elif ext != flt:
                    continue
            iid = f"f{i}"
            self._mmem_iid_map[iid] = name
            self.tree_mmem.insert("", "end", iid=iid, values=(name, ext))
            shown += 1
        try:
            free_kb = float(res.get("free", 0) or 0)
        except Exception:
            free_kb = 0.0
        # :MMEMory:CATalog? 的可用空间单位是 KB（手册；实测 604272 KB ≈ 590 MB）
        if free_kb >= 1048576:
            free_txt = f"{free_kb / 1048576:.2f} GB"
        elif free_kb >= 1024:
            free_txt = f"{free_kb / 1024:.1f} MB"
        else:
            free_txt = f"{free_kb:.0f} KB"
        drive = res.get("drive", "INT")
        cdir = str(res.get("dir") or "").strip() or f"{drive}:\\"
        self.lbl_mmem_info.configure(text=f"{drive} · {shown}/{len(self.mmem_files)} 个 · 余 {free_txt}")
        self.lbl_mmem_status.configure(text=f"目的文件夹：instrument_files\\{drive}    仪器目录：{cdir}")
        self._append_mmem_log(f"[{res.get('time', '')}] 已读取 {drive} 列表：共 {len(self.mmem_files)} 个，显示 {shown} 个，可用 {free_txt}")
        self._set_msg(f"已读取仪器 {drive} 文件列表：共 {len(self.mmem_files)} 个，显示 {shown} 个，可用 {free_txt}")

    def _mmem_selected_names(self):
        return [self._mmem_iid_map[iid] for iid in self.tree_mmem.selection() if iid in self._mmem_iid_map]

    def _on_mmem_double(self, _event=None):
        if self._mmem_selected_names():
            self.mmem_download_selected()
        return "break"

    def mmem_download_selected(self):
        if self.mmem_downloading:
            self._set_msg("已有文件正在下载，请等待完成")
            return
        names = self._mmem_selected_names()
        if not names:
            self._set_msg("请先在文件列表里选中要下载的文件（Ctrl/Shift 可多选）")
            return
        self._start_mmem_download(names)

    def mmem_download_all(self):
        if self.mmem_downloading:
            self._set_msg("已有文件正在下载，请等待完成")
            return
        if not isinstance(self.mmem_state, dict) or not self.mmem_state.get("ok"):
            self._set_msg("还没有文件列表：请先点“刷新列表”")
            return
        names = [self._mmem_iid_map[iid] for iid in self.tree_mmem.get_children() if iid in self._mmem_iid_map]
        if not names:
            self._set_msg("当前列表显示为空（可能被“显示”筛选过滤），没有可下载的文件")
            return
        self._start_mmem_download(names)

    def _start_mmem_download(self, names):
        if self._batch_busy():
            return
        drive = self._mmem_drive_code()
        folder = DATA_ROOT / "instrument_files" / drive
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"无法创建下载文件夹：{e}")
            return
        self.mmem_downloading = True
        self.mmem_dest = folder
        for b in (self.btn_mmem_dl_sel, self.btn_mmem_dl_all, self.btn_mmem_refresh):
            b.configure(state="disabled")
        try:
            self.c_mmem_drive.configure(state="disabled")
        except Exception:
            pass
        self._append_mmem_log(f"开始下载 {len(names)} 个文件（{drive}）→ {folder}\\ ...")
        self.lbl_mmem_status.configure(text=f"正在下载 0/{len(names)} ... → instrument_files\\{drive}\\")
        self._set_msg(f"开始下载 {len(names)} 个文件到 instrument_files\\{drive}\\（如正在实时扫描，会在当前帧结束后开始）")
        self.w.mmem_download(drive, names, str(folder))

    def _poll_mmem_events(self):
        while True:
            try:
                kind, payload = self.w.mmem_q.get_nowait()
            except queue.Empty:
                break
            if kind == "progress":
                self.lbl_mmem_status.configure(
                    text=f"正在下载 {payload.get('i', 0)}/{payload.get('total', 0)}：{payload.get('name', '')}"
                         f" → instrument_files\\{payload.get('drive', self._mmem_drive_code())}\\")
            elif kind == "item":
                i, tot = payload.get("i", 0), payload.get("total", 0)
                name = payload.get("name", "")
                if payload.get("ok"):
                    size = int(payload.get("size", 0) or 0)
                    size_txt = f"{size / 1048576:.2f} MB" if size >= 1048576 else f"{size / 1024:.1f} KB"
                    self._append_mmem_log(f"[{i}/{tot}] 完成：{name} → {payload.get('local', '')}（{size_txt}）")
                else:
                    self._append_mmem_log(f"[{i}/{tot}] 失败：{name} —— {payload.get('error', '')}")
                    self._set_msg(f"文件下载失败：{name} —— {payload.get('error', '')}")
            elif kind == "done":
                self.mmem_downloading = False
                if payload.get("folder"):
                    self.mmem_dest = Path(payload["folder"])
                self.btn_mmem_dl_sel.configure(state="normal")
                self.btn_mmem_dl_all.configure(state="normal")
                self.btn_mmem_refresh.configure(state="normal")
                try:
                    self.c_mmem_drive.configure(state="readonly")
                except Exception:
                    pass
                ok_n = int(payload.get("ok", 0) or 0)
                err_n = int(payload.get("err", 0) or 0)
                total = int(payload.get("total", 0) or 0)
                drive = payload.get("drive", self._mmem_drive_code())
                extra = payload.get("error") or ""
                word = "中止" if payload.get("aborted") else "完成"
                self._append_mmem_log(f"=== 下载{word}：成功 {ok_n} / 失败 {err_n} / 共 {total} 个 → instrument_files\\{drive}\\ ==="
                                      + (f"（{extra}）" if extra else ""))
                self.lbl_mmem_status.configure(text=f"下载{word}：成功 {ok_n} 个，失败 {err_n} 个 → instrument_files\\{drive}\\")
                self._set_msg(f"文件下载{word}：成功 {ok_n} 个，失败 {err_n} 个，保存到 instrument_files\\{drive}\\")

    def open_mmem_dir(self):
        try:
            folder = self.mmem_dest if self.mmem_dest else self._mmem_dest_dir()
            folder.mkdir(parents=True, exist_ok=True)
            os.startfile(str(folder))
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"无法打开下载文件夹：{e}")

    # ---------- 自动仪器屏幕截图（随每次保存数据自动进行） ----------
    @staticmethod
    def _screen_file_of(info) -> str:
        """仪器屏幕结果里的实际文件名（新版为 file；兼容旧的 png/bmp 字段）。"""
        if not isinstance(info, dict):
            return ""
        return str(info.get("file") or info.get("png") or info.get("bmp") or "")

    @staticmethod
    def _screen_info_pending():
        return {"status": "pending", "ok": None, "file": "", "captured_at": "",
                "error": "", "note": "数据已保存；正在自动截取仪器屏幕（PNG），完成后回填本字段"}

    @staticmethod
    def _screen_info_failed(error="", file="", captured_at=""):
        return {"status": "failed", "ok": False, "file": file,
                "captured_at": captured_at, "error": str(error or "未知错误"),
                "note": "保存数据时自动截取仪器屏幕失败；数据 CSV/PNG/JSON 不受影响"}

    @classmethod
    def _screen_info_from_res(cls, res):
        if not isinstance(res, dict):
            return cls._screen_info_failed("未收到仪器屏幕结果")
        if not res.get("ok"):
            return cls._screen_info_failed(res.get("error", "未知错误"), captured_at=str(res.get("time", "")))
        info = {"status": "saved", "ok": True,
                "file": str(res.get("file") or res.get("png") or res.get("bmp") or ""),
                "captured_at": str(res.get("time", "")), "error": "",
                "note": "保存数据时自动截取仪器屏幕（只存一张 PNG，与数据保存在同一文件夹）"}
        if res.get("warn"):
            info["warn"] = str(res["warn"])
        return info

    @staticmethod
    def _patch_json_screen(json_path, info):
        try:
            p = Path(json_path)
            if not p.exists():
                return False
            data = json.loads(p.read_text(encoding="utf-8"))
            data["instrument_screen"] = info
            tmp = p.with_name(p.name + ".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            os.replace(tmp, p)
            return True
        except Exception:
            return False

    def _request_auto_screen(self, folder, data_stem: str, json_path, kind: str, **extra) -> bool:
        """数据保存后自动排队截取仪器屏幕：写到数据同一文件夹 <数据文件名>_仪器屏幕.png（只存一张图），完成后回填 JSON。"""
        screen_stem = f"{data_stem}_仪器屏幕"
        tag = {"kind": kind, "data_stem": data_stem, "json_path": str(json_path),
               "csv_name": f"{data_stem}.csv", "folder": str(folder)}
        tag.update(extra)
        self._patch_json_screen(json_path, self._screen_info_pending())
        try:
            self.w.screen_capture(str(folder), screen_stem, tag)
            return True
        except Exception as e:  # noqa: BLE001
            self._patch_json_screen(json_path, self._screen_info_failed(f"无法排队截取：{e}"))
            return False

    def _save_screen_bytes_from_res(self, res, folder: Path, data_stem: str):
        """批量：把 worker 同步截取回来的仪器屏幕（BMP 字节）转成一张 PNG 写入数据同目录。"""
        if not isinstance(res, dict):
            return self._screen_info_failed("未收到仪器屏幕结果")
        if not res.get("ok"):
            return self._screen_info_failed(res.get("error", "未知错误"), captured_at=str(res.get("time", "")))
        data = res.get("bmp_bytes")
        if not data:
            return self._screen_info_failed("截屏结果缺少 BMP 数据", captured_at=str(res.get("time", "")))
        try:
            folder.mkdir(parents=True, exist_ok=True)
            base = f"{safe_local_filename(data_stem, 'data')}_仪器屏幕"
            png_path = folder / f"{base}.png"
            k = 1
            while png_path.exists():
                k += 1
                png_path = folder / f"{base}_{k}.png"
            info = {"status": "saved", "ok": True, "file": png_path.name,
                    "captured_at": str(res.get("time", "")), "error": "",
                    "note": "保存数据时自动截取仪器屏幕（只存一张 PNG，与数据保存在同一文件夹）"}
            try:
                from PIL import Image
                import io
                with Image.open(io.BytesIO(data)) as im:
                    im.load()
                    im.save(png_path, format="PNG")
            except Exception as e:  # noqa: BLE001
                bmp_path = png_path.with_suffix(".bmp")
                k2 = 1
                while bmp_path.exists():
                    k2 += 1
                    bmp_path = folder / f"{png_path.stem}_{k2}.bmp"
                bmp_path.write_bytes(data)
                info.update({"file": bmp_path.name,
                             "warn": f"PNG 转换失败，已保留 BMP 原件：{type(e).__name__}: {e}"})
            return info
        except Exception as e:  # noqa: BLE001
            return self._screen_info_failed(f"写入仪器屏幕文件失败：{type(e).__name__}: {e}",
                                            captured_at=str(res.get("time", "")))

    def _poll_screen_events(self):
        while True:
            try:
                kind, payload = self.w.screen_q.get_nowait()
            except queue.Empty:
                break
            if kind == "done":
                self._handle_screen_done(payload)

    def _handle_screen_done(self, res):
        """自动截屏完成：回填同名 JSON；手动快照给醒目标记，自动/温控写状态日志。"""
        if not isinstance(res, dict):
            return
        tag = res.get("tag")
        if not isinstance(tag, dict) or not tag:
            return
        info = self._screen_info_from_res(res)
        json_path = tag.get("json_path") or ""
        if json_path:
            self._patch_json_screen(json_path, info)
        kind = tag.get("kind", "")
        csv_name = tag.get("csv_name") or f"{tag.get('data_stem', '')}.csv"
        folder_txt = tag.get("folder") or ""
        if kind == "manual":
            if info.get("ok"):
                screen_txt = self._screen_file_of(info)
                self._set_msg(f"✓ 快照与仪器屏幕已保存：{csv_name} + {screen_txt}（JSON 已回填，已写测量日志）")
                self._show_toast(f"✓ 快照与仪器屏幕已全部保存：{csv_name}",
                                 f"仪器屏幕：{screen_txt}\n位置：{folder_txt} · {info.get('captured_at', '')} · JSON 元数据已回填",
                                 kind="ok", ms=3200)
            else:
                err = info.get("error", "未知错误")
                self._set_msg(f"⚠ 快照已保存，但自动截取仪器屏幕失败：{err}")
                self._show_toast("⚠ 数据已保存，但仪器屏幕截取失败",
                                 f"{err}\nCSV/PNG/JSON 数据不受影响；失败原因已写入同名 JSON 的 instrument_screen 字段",
                                 kind="warn", ms=3800)
        elif kind == "auto":
            if info.get("ok"):
                self._set_msg(f"已自动保存快照与仪器屏幕：{csv_name}（同名 {self._screen_file_of(info)}，JSON 已回填）")
            else:
                self._set_msg(f"⚠ 已自动保存快照，但仪器屏幕截取失败：{info.get('error', '')}（JSON 已记录）")
        elif kind == "temp":
            seq = tag.get("item_seq", "")
            if info.get("ok"):
                screen_txt = self._screen_file_of(info)
                self._temp_log(f"  ↳ #{seq} 仪器屏幕已随数据保存：{screen_txt}（JSON 已回填）")
                try:
                    item = next((it for it in self.temp_plan if it.get("seq") == seq), None)
                    if item is not None:
                        item.setdefault("result", {})["screen_file"] = screen_txt
                except Exception:
                    pass
            else:
                self._temp_log(f"  ↳ #{seq} 仪器屏幕截取失败（数据已保存）：{info.get('error', '')}")

    # ---------- 马弗炉程序联动（第 17 项） ----------
    @staticmethod
    def _temp_seg_title(seg) -> str:
        if seg.get("hold"):
            return f"第{seg['index']}段 保温 {seg['end']:g}℃ · {seg['dur']:g} min（程序 {seg['start_min']:g}→{seg['end_min']:g} min）"
        return f"第{seg['index']}段 {seg['kind']} {seg['start']:g}→{seg['end']:g}℃ · {seg['dur']:g} min"

    @staticmethod
    def _temp_fmt_full(epoch) -> str:
        if not epoch:
            return ""
        return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(float(epoch)))

    @staticmethod
    def _temp_fmt_epoch(epoch, base_epoch=None) -> str:
        if not epoch:
            return "—"
        lt = time.localtime(float(epoch))
        if base_epoch and time.strftime("%Y%m%d", time.localtime(float(base_epoch))) == time.strftime("%Y%m%d", lt):
            return time.strftime("%H:%M:%S", lt)
        return time.strftime("%m-%d %H:%M:%S", lt)

    def _temp_clock(self, epoch) -> str:
        return self._temp_fmt_epoch(epoch, self.temp_start_epoch or None)

    def _temp_set_editing(self, enabled: bool):
        state = "normal" if enabled else "disabled"
        for w in (self.txt_temp_in, self.e_temp_pos, self.e_temp_start,
                  self.btn_temp_parse, self.btn_temp_example, self.btn_temp_clear):
            try:
                w.configure(state=state)
            except Exception:
                pass
        for _var, cb in self.temp_seg_vars.values():
            try:
                cb.configure(state=state)
            except Exception:
                pass

    def _temp_selected_segments(self):
        return [idx for idx in sorted(self.temp_seg_vars) if self.temp_seg_vars[idx][0].get()]

    def _temp_pct(self):
        s = self.e_temp_pos.get().strip()
        try:
            pct = float(s)
        except Exception:
            return None, "段内取点位置应为 1~99 的数字（50=中点）"
        if not (1.0 <= pct <= 99.0):
            return None, "段内取点位置需在 1~99% 之间（50=中点）"
        return pct, ""

    def _temp_resolve_start_epoch(self, prog):
        """由“炉子启动时刻”输入框解析启动时间戳；返回 (epoch, 说明, 错误)。留空=现在。"""
        now = time.time()
        s = self.e_temp_start.get().strip()
        if not s:
            return now, "留空：以点击“开始联动”的时刻作为炉子启动时刻", ""
        m = re.fullmatch(r"(\d{1,2})[:：](\d{2})(?:[:：](\d{2}))?", s)
        if not m:
            return 0.0, "", "炉子启动时刻格式应为 HH:MM:SS（例如 14:30:00，或 14:30）；留空表示此刻"
        hh, mm, ss = int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)
        if not (0 <= hh <= 23 and 0 <= mm <= 59 and 0 <= ss <= 59):
            return 0.0, "", "炉子启动时刻超出范围（时 0~23，分/秒 0~59）"
        lt = time.localtime(now)
        t0 = time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, hh, mm, ss, 0, 0, -1))
        total_s = float(prog.get("total_min", 0.0)) * 60.0
        if t0 - now > 1.0:
            note = f"今天 {hh:02d}:{mm:02d}:{ss:02d} 启动，还有 {fmt_span(t0 - now)}（请在该时刻启动炉子程序）"
        elif t0 + total_s + 60.0 < now:
            t0 += 86400.0
            note = f"今天 {hh:02d}:{mm:02d}:{ss:02d} 按程序时长已结束 → 按明天该时刻计划"
        else:
            note = f"今天 {hh:02d}:{mm:02d}:{ss:02d} 启动（按程序已运行 {fmt_span(now - t0)}）"
        return t0, note, ""

    def _temp_refresh_tree(self):
        try:
            self.tree_temp.delete(*self.tree_temp.get_children())
        except Exception:
            pass
        self.temp_tree_iids = {}
        self._temp_tree_status_cache = {}
        for it in self.temp_plan:
            iid = self.tree_temp.insert("", "end", values=self._temp_tree_values(it))
            self.temp_tree_iids[it["seq"]] = iid
            self._temp_tree_status_cache[it["seq"]] = it.get("status")

    def _temp_tree_values(self, it):
        cond = f"{it['kind']} {it['end']:g}℃ {it['dur']:g}min"
        ptxt = f"{it['plan_min']:.1f}"
        clk = self._temp_clock(it["epoch"]) if it.get("epoch") else "—"
        return (it["seq"], f"段{it['seg_index']}", cond, ptxt, clk, it.get("status", "计划"))

    def _temp_update_tree_row(self, item):
        iid = self.temp_tree_iids.get(item.get("seq"))
        if not iid:
            return
        try:
            self.tree_temp.item(iid, values=self._temp_tree_values(item))
            self._temp_tree_status_cache[item["seq"]] = item.get("status")
        except Exception:
            pass

    def _temp_log(self, line: str):
        self.temp_log_lines.append(f"[{time.strftime('%H:%M:%S')}] {line}")
        if len(self.temp_log_lines) > 500:
            self.temp_log_lines = self.temp_log_lines[-500:]
        self._set_text(self.txt_temp_log, "\n".join(self.temp_log_lines))

    def _temp_update_plan_preview(self):
        """按当前勾选段/取点位置/启动时刻刷新计划预览（未开始联动时）。"""
        if self.temp_active:
            return
        prog = self.temp_program
        if not prog:
            self.temp_plan = []
            self.temp_start_epoch = 0.0
            self._temp_refresh_tree()
            self.pb_temp.configure(value=0)
            return
        selected = self._temp_selected_segments()
        pct, perr = self._temp_pct()
        t0, note, terr = self._temp_resolve_start_epoch(prog)
        base = f"共 {len(prog['segments'])} 段（保温 {prog['hold_count']} 段），总时长 {prog['total_min']:g} min"
        if prog.get("end_code") is not None:
            base += f"；T{prog['n_points']}={prog['end_code']:g} 为结束码（自然降温）"
        self.lbl_temp_prog.configure(text=base)
        if perr or terr:
            self.temp_plan = []
            self.temp_start_epoch = 0.0
            self._temp_refresh_tree()
            self.lbl_temp_run.configure(text=f"参数有误：{perr or terr}")
            self.pb_temp.configure(value=0)
            return
        self.temp_start_epoch = t0
        self.temp_plan = temp_build_plan(prog, selected, pct, t0)
        for it in self.temp_plan:
            it["status"] = "计划"
        self._temp_refresh_tree()
        self.pb_temp.configure(value=0, maximum=100.0)
        if not self.temp_plan:
            self.lbl_temp_run.configure(text="尚未勾选任何程序段：默认勾选保温段；请至少勾选 1 段作为采集点。")
            return
        parts = []
        for it in self.temp_plan[:4]:
            parts.append(f"#{it['seq']} 段{it['seg_index']} {it['kind']}{it['end']:g}℃ · 第 {it['plan_min']:.1f} min"
                         + (f"（{self._temp_clock(it['epoch'])}）" if it.get("epoch") else ""))
        more = f" 等共 {len(self.temp_plan)} 个采集点" if len(self.temp_plan) > 4 else ""
        label = "计划：" + "；".join(parts) + more + "\n" + note
        self.lbl_temp_run.configure(text=label)

    def _on_temp_parse(self, silent: bool = False):
        if self.temp_active:
            self._set_msg("温控联动运行中：不能重新解析程序，请先在“温控”页点“停止联动”")
            return None
        prog, errors = parse_furnace_program(self.txt_temp_in.get("1.0", "end"))
        for w in self.temp_seg_frame.winfo_children():
            w.destroy()
        self.temp_seg_vars = {}
        if errors:
            self.temp_program = None
            self.temp_plan = []
            self.temp_start_epoch = 0.0
            self.lbl_temp_prog.configure(
                text="程序有误，请修正：\n" + "\n".join(f"· {e}" for e in errors[:6])
                     + (f"\n· …… 共 {len(errors)} 处" if len(errors) > 6 else ""))
            self.lbl_temp_run.configure(text="程序有误，尚未生成采集计划；修正后点“解析程序”。")
            self.pb_temp.configure(value=0)
            self._temp_refresh_tree()
            if not silent:
                self._temp_log("程序解析失败：" + "；".join(errors[:4]))
                self._set_msg("温控程序解析失败：详情见“温控”页")
            return None
        self.temp_program = prog
        for seg in prog["segments"]:
            var = tk.BooleanVar(value=bool(seg["hold"]))
            cb = ttk.Checkbutton(self.temp_seg_frame, text=self._temp_seg_title(seg), variable=var,
                                 command=self._temp_update_plan_preview)
            cb.pack(anchor="w")
            self.temp_seg_vars[seg["index"]] = (var, cb)
            self._tip(cb, "勾选=该段作为采集点；取消=不采集。默认勾选全部保温段（SP 前后相同），在其段内“取点位置”百分比处采集（50%=中点）。"
                          "也可勾选升温/降温段，在段时长的同一百分比位置采集（温度按程序线性变化）。")
        if not silent:
            end_txt = f"，T{prog['n_points']}={prog['end_code']:g} 结束码（返回第一段并 STOP、自然降温）" if prog.get("end_code") is not None else ""
            self._temp_log(f"已解析炉子程序：{len(prog['segments'])} 段（保温 {prog['hold_count']} 段），总时长 {prog['total_min']:g} min{end_txt}")
            self._set_msg(f"温控程序已解析：{len(prog['segments'])} 段，总时长 {prog['total_min']:g} min；请勾选要采集的段")
        self._temp_update_plan_preview()
        return prog

    def _temp_fill_example(self):
        if self.temp_active:
            self._set_msg("温控联动运行中：不能修改程序；请先停止联动")
            return
        self.txt_temp_in.delete("1.0", "end")
        self.txt_temp_in.insert("1.0", TEMP_PROGRAM_EXAMPLE)
        self.temp_log_lines = []
        self._on_temp_parse()
        self._temp_log("已填入说明书示例（只填数字，每行：温度 时间）：0 45.0；450 20.0；450 65.0；1100 30.0；1100 60.0；500 -121（结束码）")

    def _temp_clear(self):
        if self.temp_active:
            self._set_msg("温控联动运行中：不能清空程序；请先停止联动")
            return
        self.txt_temp_in.delete("1.0", "end")
        for w in self.temp_seg_frame.winfo_children():
            w.destroy()
        self.temp_seg_vars = {}
        self.temp_program = None
        self.temp_plan = []
        self.temp_start_epoch = 0.0
        self.temp_log_lines = []
        self._temp_refresh_tree()
        self.lbl_temp_prog.configure(text="编辑框已清空：填入炉子程序后点“解析程序”。")
        self.lbl_temp_run.configure(text="尚未开始：没有程序与采集计划。")
        self.pb_temp.configure(value=0)
        self.temp_idle_text = ""
        self._temp_ui_key = ""
        self._set_text(self.txt_temp_log, "已清空炉子程序。\n填好程序 → 点“解析程序”→ 勾选要采集的段 → 点“开始联动”。")
        self._set_msg("已清空炉子程序与采集计划")

    def _temp_seg_by_index(self, idx):
        for seg in (self.temp_program or {}).get("segments", []):
            if seg["index"] == idx:
                return seg
        return None

    def _temp_write_program_csv(self):
        if not (self.temp_out_dir and self.temp_program):
            return
        t0 = self.temp_start_epoch
        sel = {it["seg_index"]: it for it in self.temp_plan}
        try:
            with open(self.temp_out_dir / "程序段.csv", "w", newline="", encoding="utf-8-sig") as f:
                wr = csv.writer(f)
                wr.writerow(["段号", "起始温度_C", "目标温度_C", "类型", "时长_min", "速率_C_per_min",
                             "段起始_min", "段结束_min", "开始时刻", "结束时刻",
                             "是否采集", "取点位置_%", "计划取点_min", "计划时刻"])
                for seg in self.temp_program["segments"]:
                    it = sel.get(seg["index"])
                    wr.writerow([
                        seg["index"], f"{seg['start']:g}", f"{seg['end']:g}", seg["kind"], f"{seg['dur']:g}",
                        f"{seg['rate']:.4g}", f"{seg['start_min']:g}", f"{seg['end_min']:g}",
                        self._temp_fmt_full(t0 + seg["start_min"] * 60.0),
                        self._temp_fmt_full(t0 + seg["end_min"] * 60.0),
                        "是" if it else "否", f"{it['pct']:g}" if it else "",
                        f"{it['plan_min']:.2f}" if it else "",
                        self._temp_fmt_full(it["epoch"]) if it and it.get("epoch") else "",
                    ])
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"写入程序段.csv 失败：{e}")

    def _temp_write_summary(self):
        path = getattr(self, "temp_summary_path", None)
        if not path:
            return

        def fnum(v, fmt=".4f"):
            try:
                if v is None or v == "":
                    return ""
                fv = float(v)
                return format(fv, fmt) if math.isfinite(fv) else ""
            except Exception:
                return ""

        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                wr = csv.writer(f)
                wr.writerow(TEMP_SUMMARY_HEADER)
                for it in self.temp_plan:
                    r = it.get("result") or {}
                    cond = r.get("conditions") or {}
                    done_delay = ""
                    if it.get("done_epoch") is not None and it.get("epoch"):
                        done_delay = fnum(it["done_epoch"] - it["epoch"], ".2f")
                    wr.writerow([
                        it["seq"], it["seg_index"], it["kind"], f"{it['end']:g}",
                        f"{it['start_min']:g}", f"{it['end_min']:g}", f"{it['pct']:g}", f"{it['plan_min']:.2f}",
                        self._temp_fmt_full(it.get("epoch")),
                        self._temp_fmt_full(it.get("trigger_epoch")),
                        self._temp_fmt_full(it.get("done_epoch")),
                        fnum(it.get("delay_s"), ".2f"), done_delay,
                        it.get("status", ""), r.get("trace", ""), r.get("attr", ""),
                        fnum(cond.get("center"), "g"), fnum(cond.get("span"), "g"), fnum(cond.get("rbw"), "g"),
                        cond.get("sens", ""), cond.get("points", ""),
                        fnum(r.get("peak_pw"), ".3f"), fnum(r.get("peak_wl"), ".4f"), fnum(r.get("tot"), ".3f"),
                        fnum(r.get("elapsed"), ".2f"),
                        r.get("csv", ""), r.get("png", ""), r.get("json", ""),
                        it.get("note", ""),
                    ])
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"写入温控采集记录.csv 失败：{e}")

    def _set_live_soft(self, on: bool):
        """只改实时开关状态并同步按钮文字（供温控采集临时暂停/恢复，不弹提示）。"""
        self.live = bool(on)
        self.w.set_live(self.live)
        try:
            self.btn_live.configure(text="暂停实时 (空格)" if self.live else "开始实时 (空格)")
        except Exception:
            pass

    def _temp_restore_after_capture(self, cap):
        if cap and cap.get("live_was") and not self.live:
            self._set_live_soft(True)
            self._temp_log("已恢复实时刷新（联动前正在实时监测）")

    def start_temp_link(self):
        if self.temp_active:
            self._set_msg("温控联动已在运行中")
            return
        if self._batch_busy():
            return
        if not self._params_filled:
            self._set_msg("尚未连接仪器：等连接成功后再开始温控联动")
            return
        prog, errors = parse_furnace_program(self.txt_temp_in.get("1.0", "end"))
        if errors:
            self.lbl_temp_prog.configure(
                text="程序有误，请修正：\n" + "\n".join(f"· {e}" for e in errors[:6])
                     + (f"\n· …… 共 {len(errors)} 处" if len(errors) > 6 else ""))
            self._set_msg("温控程序有误，无法开始联动：详见“温控”页")
            return
        if self.temp_program != prog or not self.temp_seg_vars:
            # 文本有改动或尚未解析：按新程序重建勾选项（默认勾选保温段）
            if self._on_temp_parse(silent=True) is None:
                self._set_msg("温控程序解析失败，无法开始联动")
                return
        selected = self._temp_selected_segments()
        if not selected:
            self._set_msg("未勾选任何程序段：请在“温控”页至少勾选 1 段作为采集点")
            return
        pct, perr = self._temp_pct()
        if perr:
            self._set_msg("无法开始联动：" + perr)
            return
        # 轨迹必须可扫描（WRITE 等，不能是 FIX 冻结）
        trace_now = self.frame[2] if self.frame else (self.var_trace.get() or "")
        attr_now = self.frame[3] if self.frame else (self.var_attr.get() or "")
        with self.w.lock:
            ta = getattr(self.w, "trace_attr", "") or ""
        if attr_now == "FIX" or ta == "FIX":
            msg = (f"当前轨迹 {trace_now or ''} 属性为 FIX（冻结）：扫描不会更新轨迹，无法自动采集；"
                   "请先在工具栏“轨迹属性”手动设为 WRITE")
            self._temp_log("无法开始：" + msg)
            self._set_msg(msg)
            return
        t0, note, terr = self._temp_resolve_start_epoch(prog)
        if terr:
            self._set_msg("无法开始联动：" + terr)
            return
        plan = temp_build_plan(prog, selected, pct, t0)
        if not plan:
            self._set_msg("没有可执行的采集点：请检查勾选与取点位置")
            return
        now = time.time()
        try:
            SNAP_DIR.mkdir(exist_ok=True)
            stamp = time.strftime("%Y%m%d_%H%M%S")
            out = SNAP_DIR / f"temp_{stamp}"
            k = 1
            while out.exists():
                k += 1
                out = SNAP_DIR / f"temp_{stamp}_{k}"
            out.mkdir(parents=True, exist_ok=True)
            self.temp_out_dir = out
            self.temp_summary_path = out / "采集记录.csv"
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"无法创建温控输出目录：{e}")
            return
        self.temp_program = prog
        self.temp_plan = plan
        self.temp_start_epoch = t0
        self.temp_capture = None
        self.temp_active = True
        self.temp_log_lines = []
        self.temp_idle_text = ""
        self._temp_ui_key = ""
        self.btn_temp_start.configure(state="disabled")
        self.btn_temp_stop.configure(state="normal")
        self.btn_temp_dir.configure(state="normal")
        self._temp_set_editing(False)
        self._temp_refresh_tree()
        self._temp_write_program_csv()
        self._temp_write_summary()
        self.pb_temp.configure(maximum=100.0, value=0)
        past_due = sum(1 for it in plan if it["epoch"] <= now)
        self._temp_log(f"=== 开始温控联动：计划 {len(plan)} 个采集点，取点位置 {pct:g}%（50=中点），轨迹 {trace_now} ===")
        self._temp_log(f"炉子启动时刻：{self._temp_fmt_full(t0)} —— {note}")
        self._temp_log(f"输出目录：snapshots\\{out.name}\\（单点 CSV/PNG/JSON + 程序段.csv + 采集记录.csv）")
        for it in plan:
            due_txt = "（已到点/已过，立即补采）" if it["epoch"] <= now else ""
            self._temp_log(f"  计划 #{it['seq']}：段{it['seg_index']} {it['kind']} {it['end']:g}℃ {it['dur']:g} min → "
                           f"程序第 {it['plan_min']:.1f} min（{self._temp_clock(it['epoch'])}）{due_txt}")
        if t0 > now + 1.0:
            msg = f"温控联动已就绪：等待炉子启动时刻 {time.strftime('%H:%M:%S', time.localtime(t0))}（{fmt_span(t0 - now)} 后），计划 {len(plan)} 个采集点"
        elif past_due:
            msg = f"温控联动已开始：{len(plan)} 个采集点（其中 {past_due} 个已到点将立即补采/按段判断跳过），输出 snapshots\\{out.name}\\"
        else:
            msg = f"温控联动已开始：计划 {len(plan)} 个采集点，首个采集 {self._temp_clock(plan[0]['epoch'])}（{fmt_span(plan[0]['epoch'] - now)} 后）"
        self._set_msg(msg)
        self._temp_update_run_ui(now, force=True)

    def stop_temp_link(self):
        if not self.temp_active:
            self._set_msg("温控联动尚未开始")
            return
        now = time.time()
        cap = self.temp_capture
        self.temp_capture = None
        if cap is not None:
            it = cap["item"]
            it["status"] = "已停止"
            it["note"] = "手动停止联动（此时扫描可能仍在进行，但结果不保存）"
            it["done_epoch"] = None
            self._temp_update_tree_row(it)
            self._temp_restore_after_capture(cap)
        cancel = 0
        for it in self.temp_plan:
            if it["status"] == "待执行":
                it["status"] = "已取消"
                it["note"] = "手动停止联动，未到采集时刻"
                cancel += 1
                self._temp_update_tree_row(it)
        self.temp_active = False
        self._temp_set_editing(True)
        self.btn_temp_start.configure(state="normal")
        self.btn_temp_stop.configure(state="disabled")
        self._temp_write_summary()
        saved = sum(1 for it in self.temp_plan if it["status"] == "已保存")
        failed = sum(1 for it in self.temp_plan if it["status"] == "失败")
        skipped = sum(1 for it in self.temp_plan if it["status"] == "跳过")
        total = len(self.temp_plan)
        stopped_cap = 1 if cap is not None else 0
        self.temp_idle_text = (
            f"已手动停止：已保存 {saved}/{total} 个采集点"
            + (f"，失败 {failed}" if failed else "") + (f"，跳过 {skipped}" if skipped else "")
            + (f"，取消未执行 {cancel}" if cancel else "") + (f"，停止时采集中 {stopped_cap}" if stopped_cap else "")
            + (f"\n输出：snapshots\\{self.temp_out_dir.name}\\" if self.temp_out_dir else "")
        )
        self._temp_log(f"=== 手动停止联动：已保存 {saved}/{total}，失败 {failed}，跳过 {skipped}，取消 {cancel} ===")
        self._set_msg(f"温控联动已停止：已保存 {saved}/{total} 个采集点（详情见“温控”页日志）")
        self._temp_ui_key = ""
        self._temp_update_run_ui(now, force=True)

    def _temp_finish_link(self):
        self.temp_active = False
        self.temp_capture = None
        self._temp_set_editing(True)
        self.btn_temp_start.configure(state="normal")
        self.btn_temp_stop.configure(state="disabled")
        self._temp_write_summary()
        plan = self.temp_plan
        total = len(plan)
        saved = sum(1 for it in plan if it["status"] == "已保存")
        failed = sum(1 for it in plan if it["status"] == "失败")
        skipped = sum(1 for it in plan if it["status"] == "跳过")
        if total and saved == total:
            word = "完成"
        elif saved == 0 and failed == 0 and skipped == total and total:
            word = "结束（全部错过：采集时刻所在段已结束）"
        else:
            word = "结束"
        out_txt = f"snapshots\\{self.temp_out_dir.name}\\" if self.temp_out_dir else ""
        self.temp_idle_text = (
            f"联动{word}：已保存 {saved}/{total} 个采集点"
            + (f"，失败 {failed}" if failed else "") + (f"，跳过 {skipped}" if skipped else "")
            + (f"\n输出：{out_txt}（程序段.csv / 采集记录.csv / 各点 CSV+PNG+JSON）" if out_txt else "")
        )
        self._temp_log(f"=== 联动{word}：计划 {total} 个，已保存 {saved}，失败 {failed}，跳过 {skipped} ===")
        self._set_msg(f"温控联动{word}：已保存 {saved}/{total} 个采集点"
                      + (f"，失败 {failed}" if failed else "") + (f"，跳过 {skipped}" if skipped else "")
                      + (f" → {out_txt}" if out_txt else ""))
        self._temp_ui_key = ""
        self.pb_temp.configure(value=100.0 if saved else 0.0)
        self._temp_update_run_ui(time.time(), force=True)

    def open_temp_dir(self):
        try:
            if self.temp_out_dir and Path(self.temp_out_dir).exists():
                os.startfile(str(self.temp_out_dir))
            else:
                self._set_msg("还没有温控联动输出目录（先在“温控”页开始一次联动）")
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"无法打开温控输出文件夹：{e}")

    def _temp_trigger_capture(self, item, now):
        if not self._params_filled:
            self._temp_finish_capture_failed(item, "尚未连接仪器")
            return
        with self.w.lock:
            ta = getattr(self.w, "trace_attr", "") or ""
            latest = self.w.latest
        base_seq = latest[0] if latest else 0
        if ta == "FIX":
            self._temp_finish_capture_failed(item, "当前轨迹属性为 FIX（冻结），扫描不会执行")
            return
        live_was = bool(self.live)
        if live_was:
            self._set_live_soft(False)      # 先暂停实时，让本次采集独占一帧
        item["trigger_epoch"] = now
        item["delay_s"] = now - item["epoch"]
        item["status"] = "采集中"
        self._temp_update_tree_row(item)
        self.temp_capture = {"item": item, "live_was": live_was, "base_seq": base_seq,
                             "trigger_epoch": now, "deadline": now + 200.0}
        delay = item["delay_s"]
        delay_txt = f"偏差 {delay:+.1f} s" if abs(delay) >= 0.5 else "准点"
        self._temp_log(f"到点触发 #{item['seq']}（段{item['seg_index']} {item['kind']} {item['end']:g}℃）："
                       f"计划 {self._temp_clock(item['epoch'])}，触发 {time.strftime('%H:%M:%S', time.localtime(now))}"
                       f"（{delay_txt}）" + ("；已临时暂停实时刷新" if live_was else ""))
        self.w.request_single()

    def _temp_finish_capture_failed(self, item, reason: str):
        cap = self.temp_capture
        self.temp_capture = None
        item["status"] = "失败"
        item["note"] = reason
        item["done_epoch"] = time.time()
        self._temp_update_tree_row(item)
        self._temp_write_summary()
        self._temp_log(f"#{item['seq']} 采集失败（段{item['seg_index']} {item['kind']} {item['end']:g}℃）：{reason}")
        more = any(it["status"] == "待执行" for it in self.temp_plan)
        self._set_msg(f"温控联动：#{item['seq']} 采集失败：{reason}" + ("（后续采集点会继续尝试）" if more else ""))
        if cap is not None:
            self._temp_restore_after_capture(cap)
        self._temp_update_run_ui(time.time(), force=True)

    def _temp_save_png(self, path, item, frame, peak_i, tot):
        _seq, _tstr, trace, _attr, x, y, elapsed = frame
        fig = Figure(figsize=(8.0, 4.5), dpi=130, facecolor=PLOT_BG)
        FigureCanvasAgg(fig)
        ax = fig.add_subplot(111)
        ax.set_facecolor(PLOT_BG)
        ax.plot(x, y, color=TRACE_YELLOW, linewidth=1.05, zorder=3)
        ax.grid(True, color=GRID, linewidth=0.6)
        ax.tick_params(colors=MUTED, labelsize=8.5)
        for sp in ax.spines.values():
            sp.set_color(BORDER)
        ax.set_xlabel("波长 Wavelength (nm)", color=MUTED, fontsize=9)
        ax.set_ylabel("功率 Power (dBm)", color=MUTED, fontsize=9)
        trig = time.strftime("%H:%M:%S", time.localtime(item.get("trigger_epoch") or time.time()))
        title = (f"温控联动 #{item['seq']}/{len(self.temp_plan)} · 第{item['seg_index']}段 {item['kind']} {item['end']:g}℃\n"
                 f"计划 {self._temp_clock(item['epoch'])}（启动后 {item['plan_min']:.1f} min，取点 {item['pct']:g}%）· "
                 f"实际触发 {trig}（偏差 {item.get('delay_s', 0.0):+.1f} s）· {trace}")
        ax.set_title(title, loc="left", color=FG, fontsize=9.5, pad=8)
        if x and y:
            ax.text(0.995, 0.965,
                    f"峰值 {float(y[peak_i]):.3f} dBm @ {float(x[peak_i]):.4f} nm\n积分 {tot:.3f} dBm · 扫描 {elapsed:.2f} s",
                    transform=ax.transAxes, ha="right", va="top", color=FG, fontsize=8.5,
                    bbox=dict(facecolor=PLOT_BG, edgecolor="none", alpha=0.72, pad=2))
        fig.tight_layout()
        fig.savefig(path, facecolor=PLOT_BG)
        fig.clear()

    def _temp_meta(self, item, frame, csv_path, png_name, json_name, peak_i, tot, live_was):
        _seq, _tstr, trace, attr, x, y, elapsed = frame

        def jnum(v):
            try:
                fv = float(v)
                return fv if math.isfinite(fv) else None
            except Exception:
                return None

        with self.w.lock:
            dev = dict(self.w.device) if isinstance(self.w.device, dict) else {}
        prog = self.temp_program or {}
        try:
            prog_text = self.txt_temp_in.get("1.0", "end").strip()
        except Exception:
            prog_text = ""
        segs = []
        for s in prog.get("segments", []):
            segs.append({k: s.get(k) for k in ("index", "start", "end", "dur", "kind", "hold",
                                               "rate", "start_min", "end_min")})
        done_epoch = item.get("done_epoch")
        return {
            "schema": "aq6375_monitor.templink/1",
            "saved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "save_type": "温控联动采集",
            "note": "马弗炉无通信接口：按炉子程序的时间推算到点自动采集，非温度反馈闭环；炉内实际温度由炉子程序决定",
            "furnace_program": {
                "input": prog_text,
                "start_time": self._temp_fmt_full(self.temp_start_epoch),
                "total_min": prog.get("total_min"),
                "end_code": prog.get("end_code"),
                "hold_count": prog.get("hold_count"),
                "segments": segs,
            },
            "capture": {
                "seq": item["seq"], "total": len(self.temp_plan),
                "segment_index": item["seg_index"], "segment_kind": item["kind"],
                "segment_start_temp_C": item["start"], "segment_end_temp_C": item["end"],
                "segment_duration_min": item["dur"], "position_pct": item["pct"],
                "scheduled_min_from_start": item["plan_min"],
                "scheduled_time": self._temp_fmt_full(item.get("epoch")),
                "trigger_time": self._temp_fmt_full(item.get("trigger_epoch")),
                "trigger_delay_s": jnum(item.get("delay_s")),
                "scan_done_time": self._temp_fmt_full(done_epoch),
                "done_delay_s": jnum(done_epoch - item["epoch"]) if done_epoch and item.get("epoch") else None,
                "live_was_running": bool(live_was),
            },
            "instrument": {"manufacturer_model": dev.get("idn", ""), "ip": dev.get("ip", self.w.ip),
                           "port": dev.get("port", self.w.port)},
            "measurement_conditions": {
                "center_nm": jnum(dev.get("center")), "span_nm": jnum(dev.get("span")),
                "resolution_nm": jnum(dev.get("rbw")), "sensitivity": dev.get("sens", ""),
                "points": dev.get("points"),
            },
            "trace": trace,
            "trace_attribute": attr,
            "data_axis": {
                "wavelength_unit": "nm", "power_unit": "dBm",
                "start_wavelength_nm": jnum(x[0]) if x else None,
                "stop_wavelength_nm": jnum(x[-1]) if x else None,
                "points": len(x),
            },
            "peak": {"wavelength_nm": jnum(x[peak_i]) if x else None,
                     "power_dbm": jnum(y[peak_i]) if y else None},
            "integrated_power_dbm": jnum(tot),
            "scan_elapsed_s": round(float(elapsed), 3),
            "files": {"csv": csv_path.name, "png": png_name, "json": json_name},
        }

    def _temp_save_capture(self, item, frame, cap):
        seq, _tstr, trace, attr, x, y, elapsed = frame
        folder = self.temp_out_dir
        folder.mkdir(parents=True, exist_ok=True)
        label = safe_filename(f"段{item['seg_index']}_{item['kind']}_{item['end']:g}C", f"seg{item['seg_index']}")
        stem = f"{item['seq']:03d}_{label}"
        base = stem
        k = 1
        while (folder / f"{stem}.csv").exists():
            k += 1
            stem = f"{base}_{k}"
        csv_path = folder / f"{stem}.csv"
        png_path = folder / f"{stem}.png"
        json_path = folder / f"{stem}.json"
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["wavelength_nm", "power_dbm"])
            for a, b in zip(x, y):
                w.writerow([f"{a:.6f}", f"{b:.4f}"])
        peak_i = None
        for i2, v in enumerate(y):
            if v > -200.0 and (peak_i is None or v > y[peak_i]):
                peak_i = i2
        if peak_i is None:
            peak_i = max(range(len(y)), key=y.__getitem__) if y else 0
        peak_wl = float(x[peak_i]) if x else float("nan")
        peak_pw = float(y[peak_i]) if y else float("nan")
        tot = total_power_dbm(y)
        warn = ""
        png_name = ""
        try:
            self._temp_save_png(png_path, item, frame, peak_i, tot)
            png_name = png_path.name
        except Exception as e:  # noqa: BLE001
            warn = f"PNG 保存失败：{type(e).__name__}: {e}"
        json_name = json_path.name
        try:
            done_probe = time.time()
            item["done_epoch"] = done_probe
            meta = self._temp_meta(item, frame, csv_path, png_name, json_name, peak_i, tot,
                                   cap.get("live_was", False))
            json_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:  # noqa: BLE001
            json_name = ""
            warn = (warn + "；" if warn else "") + f"JSON 保存失败：{type(e).__name__}: {e}"
        done_epoch = time.time()
        dev_cond = {}
        try:
            with self.w.lock:
                dev = dict(self.w.device) if isinstance(self.w.device, dict) else {}
            dev_cond = {"center": dev.get("center"), "span": dev.get("span"), "rbw": dev.get("rbw"),
                        "sens": dev.get("sens", ""), "points": dev.get("points")}
        except Exception:
            pass
        item.update({
            "status": "已保存", "note": warn, "done_epoch": done_epoch,
            "result": {"trace": trace, "attr": attr, "conditions": dev_cond,
                       "peak_wl": peak_wl, "peak_pw": peak_pw, "tot": tot, "elapsed": elapsed,
                       "csv": csv_path.name, "png": png_name, "json": json_name},
        })
        screen_queued = self._request_auto_screen(folder, stem, json_path, "temp", item_seq=item["seq"])
        if screen_queued:
            item["result"].update({"screen_file": ""})
        self._temp_update_tree_row(item)
        self._temp_write_summary()
        try:
            self._append_log(f"温控#{item['seq']}(段{item['seg_index']}{item['kind']}{item['end']:g}C)", frame, csv_path)
        except Exception:
            pass
        actual_delay = done_epoch - item["epoch"]
        self._temp_log(f"已保存 #{item['seq']}：{csv_path.name}"
                       + (f" + {png_name}" if png_name else "") + (f" + {json_name}" if json_name else "")
                       + f" · 峰值 {peak_pw:.3f} dBm @ {peak_wl:.4f} nm · 扫描 {elapsed:.2f} s"
                       + f" · 完成偏差 {actual_delay:+.1f} s" + (f" · 注意：{warn}" if warn else "")
                       + (" · 仪器屏幕截取中…" if screen_queued else " · 仪器屏幕启动失败（详见 JSON）"))
        self._set_msg(f"温控联动 #{item['seq']}/{len(self.temp_plan)} 已保存 → snapshots\\{folder.name}\\{csv_path.name}"
                      f"（峰值 {peak_pw:.2f} dBm @ {peak_wl:.3f} nm）")
        self._temp_update_run_ui(done_epoch, force=True)

    def _temp_consume_frame(self, frame):
        """温控联动的自动采集帧：匹配到正在等待的采集请求时保存并返回 True。"""
        cap = self.temp_capture
        if cap is None or not self.temp_active:
            return False
        seq, _tstr, _trace, attr, x, y, elapsed = frame
        if seq <= cap["base_seq"]:
            return False
        if attr == "FIX" or elapsed <= 0 or not x or not y:
            return False
        item = cap["item"]
        self.temp_capture = None
        try:
            self._temp_save_capture(item, frame, cap)
        except Exception as e:  # noqa: BLE001
            item["status"] = "失败"
            item["note"] = f"保存失败：{type(e).__name__}: {e}"
            item["done_epoch"] = time.time()
            self._temp_update_tree_row(item)
            self._temp_write_summary()
            self._temp_log(f"#{item['seq']} 保存失败：{type(e).__name__}: {e}")
            self._set_msg(f"温控联动 #{item['seq']} 保存失败：{type(e).__name__}: {e}")
        self._temp_restore_after_capture(cap)
        self._temp_update_run_ui(time.time(), force=True)
        return True

    def _temp_update_run_ui(self, now=None, force: bool = False):
        now = time.time() if now is None else now
        if not self.temp_active:
            text = self.temp_idle_text or "尚未开始：先解析炉子程序并勾选要采集的段。"
            if force or text != self._temp_ui_key:
                self._temp_ui_key = text
                self.lbl_temp_run.configure(text=text)
            return
        if not force and now - getattr(self, "_temp_ui_ts", 0.0) < 0.25:
            return
        self._temp_ui_ts = now
        plan = self.temp_plan
        total = len(plan)
        saved = sum(1 for it in plan if it["status"] == "已保存")
        failed = sum(1 for it in plan if it["status"] == "失败")
        skipped = sum(1 for it in plan if it["status"] == "跳过")
        done = saved + failed + skipped
        t0 = self.temp_start_epoch
        prog = self.temp_program or {}
        total_min = float(prog.get("total_min", 0.0) or 0.0)
        lines = []
        if now < t0 - 0.5:
            lines.append(f"等待炉子启动时刻：{self._temp_fmt_full(t0)}（还有 {fmt_span(t0 - now)}）")
            lines.append(f"已就绪：计划 {total} 个采集点；到点后按程序时刻自动采集。")
        elif total_min > 0 and now > t0 + total_min * 60.0:
            lines.append(f"联动进行中：程序总时长 {total_min:g} min 已走完（按程序应已自然降温）")
        else:
            elapsed_min = max(0.0, (now - t0) / 60.0)
            cur = None
            for seg in prog.get("segments", []):
                if seg["start_min"] <= elapsed_min < seg["end_min"]:
                    cur = seg
                    break
            if cur is None and prog.get("segments"):
                cur = prog["segments"][-1]
            if cur is not None:
                frac = (elapsed_min - cur["start_min"]) / cur["dur"] if cur["dur"] > 0 else 0.0
                est = cur["start"] + (cur["end"] - cur["start"]) * max(0.0, min(1.0, frac))
                lines.append(f"已运行 {elapsed_min:.1f}/{total_min:g} min · 按程序：第{cur['index']}段 {cur['kind']} "
                             f"{cur['start']:g}→{cur['end']:g}℃ · 估算 {est:.0f}℃（非实测）")
        if self.temp_capture is not None:
            it = self.temp_capture["item"]
            lines.append(f"采集中：#{it['seq']} 段{it['seg_index']} {it['kind']} {it['end']:g}℃"
                         f"（{time.strftime('%H:%M:%S', time.localtime(self.temp_capture['trigger_epoch']))} 触发）· 等待扫描完成 ...")
        else:
            nxt = next((it for it in plan if it["status"] == "待执行"), None)
            if nxt is not None:
                rem = nxt["epoch"] - now
                when = "即将触发" if rem <= 0 else f"{fmt_span(rem)} 后"
                lines.append(f"下次采集：#{nxt['seq']} 段{nxt['seg_index']} {nxt['kind']} {nxt['end']:g}℃ · "
                             f"程序第 {nxt['plan_min']:.1f} min · {self._temp_clock(nxt['epoch'])}（{when}）")
        if done:
            lines.append(f"进度：已保存 {saved}/{total}"
                         + (f" · 失败 {failed}" if failed else "") + (f" · 跳过 {skipped}" if skipped else ""))
        text = "\n".join(lines)
        if force or text != self._temp_ui_key:
            self._temp_ui_key = text
            self.lbl_temp_run.configure(text=text)
        if total_min > 0:
            el = max(0.0, (now - t0) / 60.0)
            try:
                self.pb_temp.configure(value=max(0.0, min(100.0, 100.0 * el / total_min)))
            except Exception:
                pass

    def _poll_temp(self):
        if not self.temp_active:
            return
        now = time.time()
        cap = self.temp_capture
        if cap is not None:
            item = cap["item"]
            with self.w.lock:
                ta = getattr(self.w, "trace_attr", "") or ""
            if ta == "FIX":
                self._temp_finish_capture_failed(item, "当前轨迹属性为 FIX（冻结），扫描不会执行")
            elif now > cap["deadline"]:
                self._temp_finish_capture_failed(
                    item, f"等待扫描完成超时（{int(cap['deadline'] - cap['trigger_epoch'])} s）")
        else:
            ui_dirty = False
            for item in self.temp_plan:
                if item["status"] != "待执行":
                    continue
                ep = item.get("epoch")
                if ep is None:
                    continue
                if now < ep:
                    break
                seg = self._temp_seg_by_index(item["seg_index"])
                seg_end_ep = self.temp_start_epoch + (seg["end_min"] if seg else item["end_min"]) * 60.0
                if now > seg_end_ep + 0.5:
                    # 已到/已过取点时刻，且所在段整个结束 → 跳过（比如电脑休眠/程序启动晚填了启动时刻）
                    item["status"] = "跳过"
                    item["note"] = f"已错过：所在段已于 {time.strftime('%H:%M:%S', time.localtime(seg_end_ep))} 结束"
                    ui_dirty = True
                    self._temp_update_tree_row(item)
                    self._temp_write_summary()
                    self._temp_log(f"跳过 #{item['seq']}（段{item['seg_index']} {item['kind']} {item['end']:g}℃）：{item['note']}")
                    continue
                self._temp_trigger_capture(item, now)
                ui_dirty = True
                break
            if self.temp_active and self.temp_capture is None and not any(
                    it["status"] == "待执行" for it in self.temp_plan):
                self._temp_finish_link()
                return
            self._temp_update_run_ui(now, force=ui_dirty)
            return
        self._temp_update_run_ui(now)

    # ---------- 保存快照 / 日志 ----------
    def _write_snapshot(self, frame, folder: Path, log_type: str, name_pattern: str = None):
        seq, _tstr, trace, attr, x, y, _elapsed = frame
        folder.mkdir(parents=True, exist_ok=True)
        base = make_snapshot_stem(name_pattern or "", trace, seq)
        stem = base
        k = 1
        # 主干唯一性：普通三件套与 FFT / 仪器屏幕等随存文件任一已存在就换下一个序号
        while any((folder / f"{stem}.{ext}").exists() for ext in ("csv", "png", "json")) \
                or any((folder / f"{stem}{suf}.{ext}").exists()
                       for suf in ("_FFT", "_FFT_多通道", "_仪器屏幕") for ext in ("csv", "png")):
            k += 1
            stem = f"{base}_{k}"
        csv_path = folder / f"{stem}.csv"
        png_path = folder / f"{stem}.png"
        json_path = folder / f"{stem}.json"
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            wr = csv.writer(f)
            wr.writerow(["wavelength_nm", "power_dbm"])
            for a, b in zip(x, y):
                wr.writerow([f"{a:.6f}", f"{b:.4f}"])
        self.fig.savefig(png_path, dpi=150, facecolor=self.fig.get_facecolor())
        # FFT 同步随存：勾选了 FFT 分析（实时 FFT / 多通道对比）时，把 FFT 数据与 FFT 图写进同一文件夹、同一主干
        fft_info = None
        try:
            fft_info = self._snapshot_fft_files(frame, folder, stem)
        except Exception as e:  # noqa: BLE001
            fft_info = {"enabled": True, "error": f"{type(e).__name__}: {e}"}
        try:
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(self._build_snapshot_meta(frame, log_type, csv_path, png_path, fft_info=fft_info), f,
                          ensure_ascii=False, indent=2)
        except Exception:
            pass
        self._append_log(log_type, frame, csv_path)
        return csv_path, png_path, json_path, fft_info

    def _build_snapshot_meta(self, frame, log_type, csv_path: Path, png_path: Path, fft_info=None) -> dict:
        """生成同名 .json 元数据：仪器、测量条件、轨迹属性、显示设置、标记、备注等。"""
        _seq, _tstr, trace, attr, x, y, _elapsed = frame

        def jnum(v):
            try:
                fv = float(v)
                return fv if math.isfinite(fv) else None
            except Exception:
                return None

        valid = [i for i, v in enumerate(y) if v > -200.0]
        peak_i = max(valid, key=lambda i: y[i]) if valid else max(range(len(y)), key=y.__getitem__)
        dev = {}
        try:
            with self.w.lock:
                if isinstance(self.w.device, dict):
                    dev = dict(self.w.device)
        except Exception:
            pass
        try:
            note = self.e_note.get().strip()
        except Exception:
            note = ""
        smooth_on = bool(getattr(self, "var_smooth", None) and self.var_smooth.get())
        smooth_win = ""
        if smooth_on:
            try:
                smooth_win = self.e_smooth.get().strip()
            except Exception:
                smooth_win = ""
        diff_on = bool(getattr(self, "var_diff_on", None) and self.var_diff_on.get())
        return {
            "schema": "aq6375_monitor.snapshot/1",
            "saved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "save_type": log_type,
            "note": note,
            "instrument": {
                "manufacturer_model": dev.get("idn", ""),
                "ip": dev.get("ip", self.w.ip),
                "port": dev.get("port", self.w.port),
            },
            "measurement_conditions": {
                "center_nm": jnum(dev.get("center")),
                "span_nm": jnum(dev.get("span")),
                "resolution_nm": jnum(dev.get("rbw")),
                "sensitivity": dev.get("sens", ""),
                "points": dev.get("points"),
            },
            "trace": trace,
            "trace_attribute": attr,
            "data_axis": {
                "wavelength_unit": "nm",
                "power_unit": "dBm",
                "start_wavelength_nm": jnum(x[0]) if x else None,
                "stop_wavelength_nm": jnum(x[-1]) if x else None,
                "points": len(x),
            },
            "peak": {
                "wavelength_nm": jnum(x[peak_i]) if x else None,
                "power_dbm": jnum(y[peak_i]) if y else None,
            },
            "integrated_power_dbm": jnum(total_power_dbm(y)),
            "display_at_save": {
                "x_unit": self.x_unit,
                "y_unit": self.y_unit,
                "smoothing_visible": smooth_on,
                "smoothing_window_points": smooth_win,
                "smoothing_note": "PNG 中青色平滑线仅为显示；CSV 为原始未平滑数据",
                "diff": ({"enabled": True, "a": self.var_diff_a.get(), "b": self.var_diff_b.get(),
                          "definition": "diff_dB = yA - yB (B interpolated onto A grid)"}
                         if diff_on else {"enabled": False}),
            },
            "instrument_markers": [
                {"name": f"M{int(n)}", "type": "移动" if int(n) == 0 else "固定",
                 "wavelength_nm": jnum(mx), "power_dbm": jnum(my)}
                for n, mx, my in (self.markers.get("items") or [])
            ],
            "line_markers": {
                "L1_nm": jnum(self.lm.get("l1")),
                "L2_nm": jnum(self.lm.get("l2")),
                "zoom_nm": [jnum(v) for v in self.zoom_xlim] if self.zoom_xlim else None,
            },
            "y_axis": {k: self.yaxis.get(k) for k in ("ref", "pdiv", "rpos", "div")
                       if isinstance(self.yaxis, dict) and self.yaxis.get("ok")},
            "files": {"csv": csv_path.name, "png": png_path.name, "json": csv_path.with_suffix(".json").name},
            "fft": (fft_info if isinstance(fft_info, dict) else {"enabled": False}),
        }

    def _append_log(self, kind: str, frame, csv_path: Path):
        _seq, _tstr, trace, attr, x, y, _elapsed = frame
        try:
            SNAP_DIR.mkdir(parents=True, exist_ok=True)
            new = not LOG_PATH.exists()
            peak_i = max(range(len(y)), key=y.__getitem__)
            try:
                rel_txt = str(csv_path.relative_to(DATA_ROOT))
            except Exception:
                rel_txt = str(csv_path)
            with open(LOG_PATH, "a", newline="", encoding="utf-8-sig" if new else "utf-8") as f:
                wr = csv.writer(f)
                if new:
                    wr.writerow(["时间", "类型", "轨迹", "属性", "起始波长_nm", "终止波长_nm", "点数",
                                 "峰值功率_dBm", "峰值波长_nm", "积分总功率_dBm", "文件"])
                wr.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), kind, trace, attr,
                             f"{x[0]:.4f}", f"{x[-1]:.4f}", len(x),
                             f"{y[peak_i]:.3f}", f"{x[peak_i]:.4f}", f"{total_power_dbm(y):.3f}",
                             rel_txt])
        except Exception:
            pass

    # ---------- 保存反馈（醒目标记 + 按钮变色 + 防连点重复保存） ----------
    def _hide_toast(self):
        if self._toast_after is not None:
            try:
                self.root.after_cancel(self._toast_after)
            except Exception:
                pass
            self._toast_after = None
        if self._toast is not None:
            try:
                self._toast.destroy()
            except Exception:
                pass
            self._toast = None

    def _show_toast(self, title: str, detail: str = "", kind: str = "ok", ms: int = 3000):
        """在主窗口上方居中弹出醒目的保存结果提示卡（自动消失，点击可关闭）。"""
        try:
            self._hide_toast()
            colors = {
                "ok": ("#1f7a3d", "#d7ffe3"),
                "err": ("#a4262c", "#ffd7d7"),
                "info": ("#1f4e79", "#d6ecff"),
                "warn": ("#8a5a00", "#ffe9b8"),
            }
            bg, subfg = colors.get(kind, colors["ok"])
            top = tk.Toplevel(self.root)
            top.overrideredirect(True)
            try:
                top.attributes("-topmost", True)
            except Exception:
                pass
            card = tk.Frame(top, bg=bg, padx=18, pady=12, highlightthickness=2, highlightbackground="#ffffff")
            card.pack()
            lbl1 = tk.Label(card, text=title, bg=bg, fg="#ffffff",
                            font=("Microsoft YaHei UI", 14, "bold"), justify="left")
            lbl1.pack(anchor="w")
            labels = [top, card, lbl1]
            if detail:
                lbl2 = tk.Label(card, text=detail, bg=bg, fg=subfg, font=("Microsoft YaHei UI", 10),
                                justify="left", wraplength=660)
                lbl2.pack(anchor="w", pady=(3, 0))
                labels.append(lbl2)
            for wdg in labels:
                wdg.bind("<Button-1>", lambda _e: self._hide_toast())
            self.root.update_idletasks()
            rw, rh = self.root.winfo_width(), self.root.winfo_height()
            rx, ry = self.root.winfo_rootx(), self.root.winfo_rooty()
            tw, th = card.winfo_reqwidth(), card.winfo_reqheight()
            x = rx + max(8, (rw - tw) // 2)
            y = ry + max(100, int(rh * 0.16))
            top.geometry(f"+{x}+{y}")
            self._toast = top
            self._toast_after = self.root.after(max(600, int(ms)), self._hide_toast)
        except Exception:
            pass

    def _reset_save_button(self):
        self._save_btn_after = None
        try:
            self.btn_save.configure(text="保存快照 (Ctrl+S)", style="Accent.TButton")
        except Exception:
            pass

    def _flash_save_button(self, text: str, style: str = "Saved.TButton", hold_ms: int = 1600):
        try:
            if self._save_btn_after is not None:
                try:
                    self.root.after_cancel(self._save_btn_after)
                except Exception:
                    pass
            self.btn_save.configure(text=text, style=style)
            self._save_btn_after = self.root.after(max(400, int(hold_ms)), self._reset_save_button)
        except Exception:
            pass

    def save_snapshot(self):
        frame = self.frame
        if not frame:
            self._set_msg("⚠ 无法保存：还没有收到光谱数据（请先开始实时或按 F5 单次扫描）")
            self._show_toast("⚠ 无法保存：还没有光谱数据",
                             "请先点“开始实时”或按 F5 单次扫描，等曲线出来后按 Ctrl+S 保存", kind="warn", ms=2600)
            self._flash_save_button("⚠ 暂无数据", "Warn.TButton", 1400)
            return
        raw_name = ""
        try:
            raw_name = self.e_fname.get().strip()
        except Exception:
            raw_name = ""
        note = ""
        try:
            note = self.e_note.get().strip()
        except Exception:
            pass
        # 防连点：同一帧 + 同一文件名 + 同一备注 在 1.5 s 内重复点击只保存一次（继续点击会顺延冷却）
        now = time.time()
        key = (int(frame[0]), raw_name, note, str(SNAP_DIR))
        last = self._last_save if isinstance(self._last_save, dict) else {}
        if last.get("key") == key and now - float(last.get("t", 0.0)) < 1.5:
            last["t"] = now
            saved_name = last.get("file", "")
            self._set_msg(f"↺ 这一帧刚刚已保存过：{saved_name}（未重复生成文件；如需另存一份请停 1.5 秒后再点）")
            self._show_toast("↺ 这一帧刚刚已保存",
                             f"未重复生成文件（{saved_name}）\n连续点击不会产生重复文件；如需再存一份，请停 1.5 秒后再点",
                             kind="info", ms=2200)
            self._flash_save_button("↺ 刚刚已存", "Warn.TButton", 1400)
            return
        try:
            csv_path, png_path, json_path, fft_info = self._write_snapshot(frame, SNAP_DIR, "手动", raw_name)
            self._last_save = {"key": key, "t": time.time(), "file": csv_path.name}
            screen_queued = self._request_auto_screen(csv_path.parent, csv_path.stem, json_path, "manual")
            fft_single, fft_multi, fft_errors = self._snapshot_fft_summary(fft_info)
            fft_note = ""
            if fft_single:
                fft_note += f"；FFT：{fft_single}"
            if fft_multi:
                fft_note += f"；多通道 FFT：{fft_multi}"
            if fft_errors:
                fft_note += f"；FFT 失败：{'；'.join(fft_errors)}"
            prefix = "已按自定义文件名保存快照" if raw_name else "已保存快照"
            self._set_msg(f"✓ {prefix}：{self._saved_path_text(csv_path)} + {png_path.name} + {json_path.name}"
                          + fft_note
                          + (f"（备注：{note}）" if note else "")
                          + ("（仪器屏幕自动截取中…）" if screen_queued else "（仪器屏幕启动失败，详见 JSON）")
                          + "（已写入测量日志）")
            # 强反馈：绿色提示卡 + 按钮变绿并显示“已保存” 1.6 秒
            pos = str(csv_path.parent)
            if pos and not pos.endswith(("\\", "/")):
                pos += "\\"
            detail = f"{png_path.name} + {json_path.name} 同时保存"
            if note:
                detail += f" · 备注：{note}"
            if fft_single:
                detail += f"\nFFT：{fft_single}"
            if fft_multi:
                detail += f"\n多通道 FFT：{fft_multi}"
            if fft_errors:
                detail += f"\n⚠ FFT 失败：{'；'.join(fft_errors)}（光谱数据不受影响）"
            detail += (f"\n保存位置：{pos}\n{time.strftime('%H:%M:%S')} · 已写入测量日志 · "
                       + ("仪器屏幕自动截取中…" if screen_queued else "仪器屏幕启动失败")
                       + " · 连续点击不会重复保存")
            self._show_toast(f"✓ 快照已保存：{csv_path.name}", detail, kind="ok", ms=3000)
            self._flash_save_button("✓ 已保存", "Saved.TButton", 1600)
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"✗ 保存失败：{type(e).__name__}: {e}")
            self._show_toast("✗ 快照保存失败", f"{type(e).__name__}: {e}\n请检查保存位置/磁盘空间；旧文件未受影响", kind="err", ms=4200)
            self._flash_save_button("✗ 保存失败", "Fail.TButton", 2200)

    @staticmethod
    def _snapshot_fft_summary(fft_info):
        """把 _snapshot_fft_files 的元数据整理成 (单通道文件名串, 多通道文件名串, 错误列表)。"""
        single_txt, multi_txt, errors = "", "", []
        if not isinstance(fft_info, dict) or not fft_info.get("enabled"):
            return single_txt, multi_txt, errors
        if fft_info.get("error"):
            errors.append(str(fft_info["error"]))
        for key, label in (("single", ""), ("multi", "多通道 ")):
            item = fft_info.get(key)
            if not isinstance(item, dict):
                continue
            if item.get("ok"):
                names = [str(item.get(k, "")) for k in ("csv", "png") if item.get(k)]
                if names:
                    txt = " + ".join(names)
                    if key == "single":
                        single_txt = txt
                    else:
                        multi_txt = txt
            elif item.get("error"):
                errors.append(f"{label}{item['error']}")
        return single_txt, multi_txt, errors

    def _auto_save_now(self, frame):
        try:
            csv_path, _png, json_path, _fft = self._write_snapshot(frame, AUTO_DIR, "自动")
            self._request_auto_screen(csv_path.parent, csv_path.stem, json_path, "auto")
            return csv_path
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"自动保存失败：{type(e).__name__}: {e}")
            return None

    def open_snap_dir(self):
        try:
            SNAP_DIR.mkdir(parents=True, exist_ok=True)
            os.startfile(str(SNAP_DIR))  # Windows
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"无法打开文件夹：{e}")

    # ---------- 保存位置（数据根目录） ----------
    def _refresh_root_label(self):
        try:
            self._fill_entry(self.e_root, str(DATA_ROOT))
            self.lbl_root.configure(
                text=f"当前根目录：{DATA_ROOT}\n快照：{SNAP_DIR}\n"
                     f"仪器文件：{DATA_ROOT / 'instrument_files'}\n"
                     "改位置后新建的文件写入新位置（旧文件不移动）；设置自动记住，下次启动沿用。")
            for tip in getattr(self, "tips", []):
                if getattr(tip, "widget", None) is getattr(self, "btn_dest", None):
                    tip.text = (f"选择数据保存位置（当前：{DATA_ROOT}）：快照在其下 snapshots\\，仪器下载在其下 instrument_files\\；"
                                f"设置会记住，下次启动沿用。也可在“显示”页输入框直接填路径。")
        except Exception:
            pass

    def set_data_root(self, raw):
        """切换保存位置：校验/创建目录并持久化；失败保持原位置不变。"""
        try:
            p = configure_data_root(raw, persist=True, create=True)
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"保存位置设置失败：{type(e).__name__}: {e}（仍使用 {DATA_ROOT}）")
            return False
        self._refresh_root_label()
        extra = ""
        if self.batch_running or self.temp_active:
            extra += "；注意：当前进行中的批量/温控任务仍写原文件夹，新任务才用新位置"
        if self.stab.get("active"):
            extra += "；正在记录的稳定性文件仍写原文件"
        self._set_msg(f"保存位置已改为：{p} → 快照在 {SNAP_DIR}，仪器文件在 {DATA_ROOT / 'instrument_files'}"
                      f"（已记住，下次启动沿用）{extra}")
        return True

    def choose_data_root(self):
        init = str(DATA_ROOT if DATA_ROOT.exists() else APP_DIR)
        try:
            path = filedialog.askdirectory(parent=self.root, initialdir=init, mustexist=False,
                                           title="选择数据保存位置（其下保存 snapshots 与 instrument_files）")
        except Exception:
            try:
                path = filedialog.askdirectory(parent=self.root, initialdir=init, title="选择数据保存位置")
            except Exception as e:  # noqa: BLE001
                self._set_msg(f"无法打开文件夹选择框：{e}")
                return
        if path:
            self.set_data_root(path)

    def apply_root_entry(self):
        self.set_data_root(self.e_root.get())

    def reset_data_root(self):
        self.set_data_root(str(APP_DIR))

    def open_data_root(self):
        try:
            DATA_ROOT.mkdir(parents=True, exist_ok=True)
            os.startfile(str(DATA_ROOT))
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"无法打开目录：{e}")

    @staticmethod
    def _saved_path_text(p: Path) -> str:
        """默认位置用相对路径（snapshots\\...）；自定义根目录时显示完整路径，便于确认落盘位置。"""
        try:
            if DATA_ROOT == APP_DIR:
                return str(p.relative_to(DATA_ROOT))
            return str(p)
        except Exception:
            return str(p)

    # ---------- 轮询后台线程状态并刷新界面 ----------
    def _poll(self):
        w = self.w
        with w.lock:
            status = w.status
            latest = w.latest
            device = w.device
            overlays = w.overlays
            overlay_ver = w.overlay_ver
            markers = w.markers
            marker_ver = w.marker_ver
            analysis = w.analysis
            analysis_ver = w.analysis_ver
            yaxis = dict(w.yaxis) if isinstance(w.yaxis, dict) else w.yaxis
            yaxis_ver = w.yaxis_ver
            diff = w.diff
            diff_ver = w.diff_ver
            binary_state = w.binary_state
            binary_ver = w.binary_ver
            center_val = w.center_val
            center_ver = w.center_ver
            batch_progress = dict(w.batch_progress) if isinstance(w.batch_progress, dict) else {}
            mmem = w.mmem
            mmem_ver = w.mmem_ver
            fft_traces = w.fft_traces
            fft_ver = w.fft_ver

        if status != self._last_status:
            self._last_status = status
            text, kind = status
            self.lbl_conn.configure(text=text)
            color = {"ok": "#3fb950", "warn": "#e0a400", "err": "#f85149", "info": "#58a6ff"}.get(kind, "#e0a400")
            self.dot.itemconfigure(self.dot_id, fill=color)

        if device:
            dev_target = (str(device.get("ip", "")), device.get("port"))
            if dev_target != self._last_dev_target:
                self._last_dev_target = dev_target
                self._params_filled = False      # 换了仪器/地址：重新回填测量条件与轨迹
                self.lbl_sub.configure(text=f"{dev_target[0]}:{dev_target[1]} · {device.get('idn', '')}")
                try:
                    self.root.title(f"AQ6375 实时光谱监测 · {dev_target[0]}:{dev_target[1]}")
                except Exception:
                    pass
        if device and not self._params_filled:
            self._params_filled = True
            if device.get("active_trace"):
                self.var_trace.set(device["active_trace"])
            if device.get("trace_attr") in ATTRS:
                self.var_attr.set(device["trace_attr"])
            if "center" in device:
                self._fill_entry(self.e_center, f"{device['center']:g}")
            if "span" in device:
                self._fill_entry(self.e_span, f"{device['span']:g}")
            if "rbw" in device:
                v = f"{device['rbw']:g}"
                if v in RBW_OPTS:
                    self.c_rbw.set(v)
            if device.get("sens") in SENS_OPTS:
                self.c_sens.set(device["sens"])
            if "points" in device:
                self._fill_entry(self.e_points, f"{int(device['points'])}")

        # Y 轴信息更新
        if yaxis_ver != self._last_yaxis_ver:
            self._last_yaxis_ver = yaxis_ver
            self.yaxis = yaxis if isinstance(yaxis, dict) else {"ok": False}
            if self.yaxis.get("ok"):
                self._fill_entry(self.e_ref, f"{self.yaxis['ref']:g}")
                self._fill_entry(self.e_pdiv, f"{self.yaxis['pdiv']:g}")
                self._fill_entry(self.e_rpos, f"{self.yaxis['rpos']}")
                note = f"总格数 {self.yaxis.get('div', 8)}"
                if self.yaxis.get("spacing") not in (None, "0") or self.yaxis.get("unit") not in (None, "0"):
                    note += "（当前非 dBm 对数刻度；点应用会切回 LOG dBm）"
                self.lbl_div.configure(text=note)
                if self.yaxis.get("msg"):
                    self._set_msg(self.yaxis["msg"])
            elif self.yaxis.get("err"):
                self._set_msg(f"Y 轴设置失败：{self.yaxis['err']}")
            elif self.yaxis:
                self.lbl_div.configure(text="未读到 Y 轴（绘图自动量程）")

        # 二进制取数状态
        if binary_ver != self._last_binary_ver:
            self._last_binary_ver = binary_ver
            self.binary_state = binary_state
            self.lbl_bin.configure(text=f"当前：{binary_state}")

        # 峰值居中后更新中心输入框
        if center_ver != self._last_center_ver:
            self._last_center_ver = center_ver
            if center_val is not None:
                self._fill_entry(self.e_center, f"{float(center_val):g}")

        # 叠加轨迹更新
        if overlay_ver != self._last_overlay_ver:
            self._last_overlay_ver = overlay_ver
            self.overlays = overlays
            if self.frame:
                self._render(*self.frame)

        # 多通道 FFT 对比：worker 读到各通道当前数据后重算
        if fft_ver != self._last_fft_ver:
            self._last_fft_ver = fft_ver
            self.w_fft_traces = fft_traces or {}
            if self._selected_fft_traces():
                try:
                    self._fft_compute(self.frame)
                except Exception:
                    pass

        # 差值曲线更新
        if diff_ver != self._last_diff_ver:
            self._last_diff_ver = diff_ver
            self.diff = diff
            if self.frame:
                self._render(*self.frame)

        # 新帧
        if latest is not None and latest[0] != self.last_seq:
            self.last_seq = latest[0]
            self.frame = latest
            if latest[3] in ATTRS and self.var_attr.get() != latest[3]:
                self.var_attr.set(latest[3])       # 属性以仪器回读为准
            self._render(*latest)
            self._handle_new_frame(latest)
            try:
                self._fft_update_from_frame(latest)      # FFT 实时分析：随每帧新光谱重算
            except Exception:
                pass
            if getattr(self, "var_soft_auto", None) is not None and self.var_soft_auto.get():
                try:
                    self._soft_run(auto=True)            # 软件端分析：勾选“随扫描自动刷新”时随帧重算
                except Exception:
                    pass

        # 标记更新
        if marker_ver != self._last_marker_ver:
            self._last_marker_ver = marker_ver
            self.markers = markers
            self._refresh_marker_text()
            if self.frame:
                self._render_markers()
                self.canvas.draw()

        # 分析结果更新
        if analysis_ver != self._last_analysis_ver:
            self._last_analysis_ver = analysis_ver
            self.analysis = analysis
            self._show_analysis()

        # 批量扫描进度与结果
        self._poll_batch(batch_progress)

        # 仪器文件列表更新与下载事件
        if mmem_ver != self._last_mmem_ver:
            self._last_mmem_ver = mmem_ver
            if isinstance(mmem, dict):
                self.mmem_state = mmem
                if mmem.get("drive") == self._mmem_drive_code():
                    self._fill_mmem_tree(mmem)
        self._poll_mmem_events()
        # 仪器屏幕截图结果
        self._poll_screen_events()
        # 温控联动（第 17 项）：到点触发采集与倒计时刷新
        self._poll_temp()

        self.root.after(80, self._poll)

    def _handle_new_frame(self, frame):
        if self.batch_running:
            return      # 批量扫描帧由批量流程单独保存与记录，不触发自动保存/稳定性记录
        seq, _tstr, trace, attr, x, y, elapsed = frame
        fresh = (attr != "FIX") and (elapsed > 0)
        if not fresh:
            return
        if self._temp_consume_frame(frame):
            # 温控联动触发的自动采集帧已由温控流程保存：不再触发自动保存；稳定性记录照常
            if self.stab["active"]:
                self._add_stability_sample(frame)
            return
        # 自动保存
        if self.var_autosave.get():
            try:
                n = max(1, int(float(self.e_autonum.get().strip())))
            except ValueError:
                n = 60
            mode = self.var_auto_mode.get()
            trigger = False
            if mode == "每 N 次扫描":
                self._auto_count += 1
                if self._auto_count >= n:
                    trigger = True
                    self._auto_count = 0
            else:
                now = time.time()
                if self._auto_last == 0.0:
                    self._auto_last = now
                elif now - self._auto_last >= n:
                    trigger = True
                    self._auto_last = now
            if trigger:
                p = self._auto_save_now(frame)
                if p is not None:
                    self._set_msg(f"已自动保存快照：snapshots\\auto\\{p.name}（同名 _仪器屏幕 自动截取中…并写入测量日志）")
        # 稳定性记录
        if self.stab["active"]:
            self._add_stability_sample(frame)

    def _render(self, seq, tstr, trace, attr, x, y, elapsed):
        xu, yu = self.x_unit, self.y_unit
        rbw = 0.05
        try:
            dev = self.w.device
            if isinstance(dev, dict) and dev.get("rbw"):
                rbw = float(dev["rbw"])
        except Exception:
            pass
        self._rbw_nm = rbw

        # 峰值（忽略 -210 dBm 无效点）
        peak_i = None
        for i, v in enumerate(y):
            if v > -200.0 and (peak_i is None or v > y[peak_i]):
                peak_i = i
        if peak_i is None:
            peak_i = max(range(len(y)), key=y.__getitem__)
        wl_p, pw_p = float(x[peak_i]), float(y[peak_i])

        xd = x_to_display(x, xu)
        yd = y_to_display(y, yu, rbw)
        self.line.set_data(xd, yd)
        self.line.set_label(f"{trace} [{attr or '?'}]")

        # 横轴范围（L1–L2 缩放或全跨度）
        if self.zoom_xlim:
            xlo_nm, xhi_nm = sorted((float(self.zoom_xlim[0]), float(self.zoom_xlim[1])))
        else:
            xlo_nm, xhi_nm = sorted((float(x[0]), float(x[-1])))
        xlim_d = sorted(float(v) for v in x_to_display([xlo_nm, xhi_nm], xu))
        if xlim_d[1] - xlim_d[0] > 1e-12:
            self.ax.set_xlim(xlim_d[0], xlim_d[1])

        # 纵轴范围（随显示单位换算；W 为线性刻度）
        def _auto_ylim_linear():
            fin = [float(v) for v in yd if math.isfinite(float(v)) and float(v) > 0.0]
            if not fin:
                return
            lo, hi = min(fin), max(fin)
            if hi <= 0:
                return
            pad = max((hi - lo) * 0.08, hi * 0.03)
            self.ax.set_ylim(max(0.0, lo - pad), hi + pad)

        ya = self.yaxis
        if yu == "W":
            # 线性 W 刻度：按当前数据自动量程，避免被仪器 dB 量程压缩到贴近 0
            _auto_ylim_linear()
        elif isinstance(ya, dict) and ya.get("ok"):
            pdiv = float(ya["pdiv"])
            ref = float(ya["ref"])
            rpos = int(ya["rpos"])
            div = int(ya.get("div", 8))
            bottom = ref - rpos * pdiv
            top = bottom + div * pdiv
            if yu == "dBm":
                self.ax.set_ylim(bottom, top)
            else:
                off = 10.0 * math.log10(max(rbw, 1e-9))
                self.ax.set_ylim(bottom - off, top - off)
        else:
            finite = [float(v) for v in yd if math.isfinite(float(v))]
            if finite:
                lo, hi = min(finite), max(finite)
                top = math.ceil((hi + 2.0) / 10.0) * 10.0
                self.ax.set_ylim(top - 80.0, top)

        # 轴标题与刻度格式
        self.ax.set_xlabel({"nm": "波长 Wavelength (nm)", "THz": "频率 Frequency (THz)",
                            "cm⁻¹": "波数 Wavenumber (cm^-1)"}.get(xu, f"横轴 ({xu})"),
                           color=MUTED, fontsize=9)
        self.ax.set_ylabel({"dBm": "功率 Power (dBm)", "dBm/nm": "功率密度 Power density (dBm/nm)",
                            "W": "功率 Power (W)"}.get(yu, "功率"), color=MUTED, fontsize=9)
        try:
            if yu == "W":
                self.ax.ticklabel_format(axis="y", style="sci", scilimits=(-3, 3), useMathText=False)
            else:
                self.ax.ticklabel_format(axis="y", style="plain", useOffset=False)
        except Exception:
            pass

        # 峰值点与峰值文字
        pk_x = float(x_to_display([wl_p], xu)[0])
        pk_y = float(y_to_display([pw_p], yu, rbw)[0])
        self.peak_dot.set_data([pk_x], [pk_y])
        self.peak_txt.set_text(f"峰值 {fmt_y(pw_p, yu, rbw)} @ {fmt_x(wl_p, xu)}")

        if attr == "FIX":
            self.title_txt.set_text(
                f"轨迹 {trace} [FIX 冻结·不随扫描更新]    {tstr}    {len(x)} 点")
        else:
            self.title_txt.set_text(
                f"轨迹 {trace} [{attr or '?'}]    {tstr}    扫描耗时 {elapsed:.2f} s    {len(x)} 点")

        # 软件平滑曲线（仅显示）
        smooth_on = bool(getattr(self, "var_smooth", None) and self.var_smooth.get())
        if smooth_on and len(y) > 2:
            try:
                win = int(float(self.e_smooth.get().strip()))
            except Exception:
                win = 5
            win = max(2, min(win, len(y)))
            ys = smooth_moving_average(y, win)
            self.smooth_line.set_data(xd, y_to_display(ys, yu, rbw))
            self.smooth_line.set_label(f"{trace} 平滑({win}点)")
            self.smooth_line.set_visible(True)
        else:
            self.smooth_line.set_data([], [])
            self.smooth_line.set_visible(False)

        # 曲线运算 A − B（dB）
        if self.diff and self.diff.get("x") and yu != "W":
            try:
                self.diff_line.set_data(x_to_display(self.diff["x"], xu),
                                        np.asarray(self.diff["y"], dtype=float))
                self.diff_line.set_label(f"{self.diff.get('a', 'A')}−{self.diff.get('b', 'B')} (dB)")
                self.diff_line.set_visible(True)
            except Exception:
                self.diff_line.set_data([], [])
                self.diff_line.set_visible(False)
        else:
            self.diff_line.set_data([], [])
            self.diff_line.set_visible(False)

        # 叠加轨迹 + 图例
        handles = [self.line]
        labels = [self.line.get_label()]
        if self.smooth_line.get_visible():
            handles.append(self.smooth_line)
            labels.append(self.smooth_line.get_label())
        if self.diff_line.get_visible():
            handles.append(self.diff_line)
            labels.append(self.diff_line.get_label())
        for tr, ln in self.ov_lines.items():
            data = self.overlays.get(tr) if tr != trace else None
            if data:
                ox, oy, oattr = data
                ln.set_data(x_to_display(ox, xu), y_to_display(oy, yu, rbw))
                ln.set_label(f"{tr} [{oattr or '?'}]")
                ln.set_visible(True)
                handles.append(ln)
                labels.append(ln.get_label())
            else:
                ln.set_data([], [])
                ln.set_visible(False)
        if self.legend is not None:
            try:
                self.legend.remove()
            except Exception:
                pass
            self.legend = None
        if len(handles) > 1:
            self.legend = self.ax.legend(handles=handles, labels=labels, loc="upper left", fontsize=8,
                                         framealpha=0.72, facecolor=PLOT_BG, edgecolor=BORDER,
                                         labelcolor=FG, handlelength=1.8)
            self.legend.set_zorder(10)

        self._render_soft_peaks(x, y, rbw)
        self._render_markers()
        self._render_line_markers()
        self._update_interval_text()
        self.canvas.draw()
        self.lbl_peak.configure(text=f"峰值 {fmt_y(pw_p, yu, rbw)} @ {fmt_x(wl_p, xu)}    {len(x)} 点")
        self._update_hint(trace, attr)

    def _update_hint(self, trace, attr):
        if attr == "FIX":
            msg = (f"当前轨迹 {trace} [FIX 冻结]：仪器端分析与标记不执行；需先把“轨迹属性”改为 WRITE（或切到 WRITE 轨迹）。"
                   f"下方“软件端分析”与线标记区间统计不受影响，FIX 冻结数据也能算。")
            self.lbl_an_state.configure(text=msg, foreground="#e0a400")
            self.lbl_mk_state.configure(text=msg, foreground="#e0a400")
        else:
            msg = f"当前轨迹 {trace} [{attr}]：可执行仪器分析与标记；下方软件端分析对任意轨迹可用。"
            self.lbl_an_state.configure(text=msg, foreground=MUTED)
            self.lbl_mk_state.configure(text=msg, foreground=MUTED)

    def _render_markers(self):
        if not self.frame:
            return
        xu, yu = self.x_unit, self.y_unit
        rbw = getattr(self, "_rbw_nm", 0.05)
        cur_lo, cur_hi = sorted(float(v) for v in self.ax.get_xlim())
        span = max(cur_hi - cur_lo, 1e-12)
        items = {int(n): (float(mx), float(my)) for n, mx, my in (self.markers.get("items") or [])}
        for n in (0, 1, 2):
            vl, dot, txt = self.mk_lines[n], self.mk_dots[n], self.mk_txts[n]
            if n in items:
                mx_nm, my_dbm = items[n]
                tx = float(x_to_display([mx_nm], xu)[0])
                ty = float(y_to_display([my_dbm], yu, rbw)[0])
                fx = (tx - cur_lo) / span
                if fx < -1e-9 or fx > 1 + 1e-9:
                    vl.set_visible(False)
                    dot.set_visible(False)
                    txt.set_visible(False)
                    continue
                vl.set_xdata([tx, tx])
                vl.set_visible(True)
                dot.set_data([tx], [ty])
                dot.set_visible(True)
                yfrac = 0.90 - 0.075 * n
                if fx > 0.78:
                    txt.set_position((0.985, yfrac))
                    txt.set_ha("right")
                else:
                    txt.set_position((max(fx, 0.015), yfrac))
                    txt.set_ha("left")
                txt.set_text(f"M{n} {fmt_x(mx_nm, xu)} {fmt_y(my_dbm, yu, rbw)}")
                txt.set_visible(True)
            else:
                vl.set_visible(False)
                dot.set_visible(False)
                txt.set_visible(False)

    def _refresh_marker_text(self):
        items = {int(n): (float(mx), float(my)) for n, mx, my in (self.markers.get("items") or [])}
        lines = []
        for n in (0, 1, 2):
            if n in items:
                mx, my = items[n]
                tag = "移动" if n == 0 else "固定"
                lines.append(f"M{n} {tag}   {mx:9.3f} nm   {my:8.2f} dBm")
            else:
                lines.append(f"M{n}      —    未放置")
        pair = None
        for a, b, lbl in [(1, 2, "M2−M1"), (0, 1, "M1−M0"), (0, 2, "M2−M0")]:
            if a in items and b in items:
                pair = (a, b, lbl)
                break
        if pair:
            a, b, lbl = pair
            dx = items[b][0] - items[a][0]
            dy = items[b][1] - items[a][1]
            lines.append(f"Δ({lbl})   {dx:+8.2f} nm   {dy:+7.2f} dB")
        if self.markers.get("msg"):
            lines.append("状态: " + self.markers["msg"])
        self._set_text(self.txt_mk, "\n".join(lines))

    def _show_analysis(self):
        a = self.analysis
        if not a:
            return
        lines = [f"{a['title']}    轨迹 {a['trace']} [{a['attr']}]    {a['time']}", "─" * 34]
        for k, v in a.get("lines", []):
            lines.append(f"{k}: {v}")
        if a.get("path"):
            try:
                rel = str(Path(a["path"]).relative_to(DATA_ROOT))
            except Exception:
                rel = a["path"]
            lines.append(f"已导出: {rel}")
        self._set_text(self.txt_an, "\n".join(lines))

    # ---------- 软件端分析（参数可自定义；纯电脑计算） ----------
    def _soft_mode(self) -> str:
        return SOFT_MODE_BY_LABEL.get(self.var_soft_mode.get(), "overview")

    def _on_soft_mode(self, _event=None):
        if self.frame is not None:
            self._render(*self.frame)        # 切换内容/范围后立即刷新图上标注
        if self.var_soft_auto.get():
            self._soft_run(auto=True)
        elif self.frame is None:
            self.lbl_soft_state.configure(text="软件端分析：等待光谱数据 ...", foreground=MUTED)

    def _on_soft_auto(self):
        if self.var_soft_auto.get():
            if self.frame is not None:
                self._soft_run(auto=True)
            else:
                self.lbl_soft_state.configure(text="软件端分析：已开启随扫描自动刷新，等待光谱数据 ...", foreground=MUTED)
            self._set_msg("已开启软件端分析随扫描自动刷新（按当前内容与参数，每帧重算，不自动导出）")
        else:
            if self.soft_res:
                self.lbl_soft_state.configure(text=self._soft_state_text(self.soft_res), foreground=MUTED)
            self._set_msg("已关闭软件端分析随扫描自动刷新（已显示的结果保留）")

    def _on_soft_mark(self):
        if self.frame is not None:
            self._render(*self.frame)
        if self.var_soft_mark.get():
            if self._soft_mode() == "overview":
                self._set_msg("已勾选图上标注峰：当前内容为“谱宽/总览”（主峰已有白色圆点）；切到“峰分析”或“SMSR”可标注多个峰/主边模")
            else:
                self._set_msg("已勾选图上标注峰：按当前参数标注软件端分析找到的峰（随每帧刷新）")
        else:
            self._set_msg("已取消图上标注峰")

    def _soft_params(self) -> dict:
        def _num(entry, default, lo, hi):
            try:
                v = float(str(entry.get()).strip())
                if not math.isfinite(v):
                    return default
            except Exception:
                return default
            return min(max(v, lo), hi)
        return {
            "threshold_db": _num(self.e_so_thr, 3.0, 0.05, 120.0),
            "smooth_win": int(round(_num(self.e_so_smooth, 0, 0, 501))),
            "min_distance_nm": _num(self.e_so_dist, 0.0, 0.0, 1000.0),
            "min_prominence_db": _num(self.e_so_prom, 3.0, 0.0, 200.0),
            "min_peak_height_db": _num(self.e_so_pkh, 20.0, 0.0, 300.0),
            "top_n": int(round(_num(self.e_so_topn, 8, 1, 50))),
            "smsr_gap_nm": _num(self.e_so_sgap, 0.3, 0.0, 100.0),
        }

    def _soft_range(self):
        """按“范围”下拉框返回 (lo, hi, label, missing_lines)；选 L1–L2 但未放齐线标记时 missing_lines=True。"""
        if self.var_soft_range.get() == SOFT_RANGES[1]:
            l1, l2 = self.lm.get("l1"), self.lm.get("l2")
            if l1 is None or l2 is None:
                return None, None, "L1–L2 区间", True
            lo, hi = sorted((float(l1), float(l2)))
            return lo, hi, f"L1–L2（{lo:.3f}–{hi:.3f} nm）", False
        return None, None, "全谱", False

    def _soft_state_text(self, res) -> str:
        if not res:
            return "软件端分析：等待光谱数据 ..."
        if not res.get("ok"):
            return f"软件端分析失败：{res.get('error', '')}"
        label = SOFT_MODE_LABEL.get(res.get("mode", ""), res.get("mode", ""))
        base = (f"软件端分析：{label}（{res.get('range_label', '全谱')}） · 帧 {res.get('seq', '?')} "
                f"{res.get('time', '')} · {res.get('trace', '')}[{res.get('attr', '')}]")
        if self.var_soft_auto.get():
            base += " · 随扫描自动刷新中"
        return base

    def _soft_run(self, auto: bool = False):
        """执行软件端分析（谱宽/总览、峰分析、SMSR），结果显示在 txt_soft 并记录到 self.soft_res。"""
        mode = self._soft_mode()
        params = self._soft_params()
        frame = self.frame
        if not frame:
            if not auto:
                self.soft_res = None
                self._set_text(self.txt_soft, "尚无光谱数据：请先点“开始实时”或按 F5 单次扫描，再做软件端分析。")
                self.lbl_soft_state.configure(text="软件端分析：等待光谱数据 ...", foreground=MUTED)
            return None
        seq, tstr, trace, attr, x, y, _elapsed = frame
        lo, hi, rlabel, missing = self._soft_range()
        if missing:
            if auto:
                return None        # 自动刷新时线标记尚未放齐：保持上次结果，不反复刷警告
            msg = "已选“L1–L2 区间”但还没有两条线标记：请在“标记”页输入 L1/L2，或在图上点击放置（点图放置选 线标记 L1/L2）"
            self._set_text(self.txt_soft, msg)
            self.lbl_soft_state.configure(text="⚠ " + msg, foreground="#e0a400")
            self._set_msg("⚠ " + msg)
            return None
        try:
            if mode == "peaks":
                res = find_soft_peaks(x, y, threshold_db=params["threshold_db"],
                                      min_distance_nm=params["min_distance_nm"],
                                      min_prominence_db=params["min_prominence_db"],
                                      min_peak_height_db=params["min_peak_height_db"],
                                      top_n=params["top_n"], smooth_win=params["smooth_win"],
                                      range_lo=lo, range_hi=hi)
            elif mode == "smsr":
                res = analyze_smsr_soft(x, y, gap_nm=params["smsr_gap_nm"], smooth_win=params["smooth_win"],
                                        range_lo=lo, range_hi=hi)
            else:
                res = analyze_spectrum_soft(x, y, threshold_db=params["threshold_db"],
                                            smooth_win=params["smooth_win"], range_lo=lo, range_hi=hi)
        except Exception as e:  # noqa: BLE001
            res = {"ok": False, "error": f"{type(e).__name__}: {e}"}
        res.update({"mode": mode, "seq": seq, "time": tstr, "trace": trace, "attr": attr,
                    "range_label": rlabel, "params": dict(params)})
        self.soft_res = res
        if res.get("ok"):
            self._set_text(self.txt_soft, "\n".join(format_soft_report(mode, res, trace, attr, tstr)))
            self.lbl_soft_state.configure(text=self._soft_state_text(res), foreground=MUTED)
        else:
            self._set_text(self.txt_soft, f"软件端分析失败：{res.get('error', '未知错误')}")
            self.lbl_soft_state.configure(text=f"软件端分析失败：{res.get('error', '')}", foreground="#e0a400")
        if not auto:
            label = SOFT_MODE_LABEL.get(mode, mode)
            if res.get("ok"):
                self._set_msg(f"软件端分析完成：{label}（{rlabel}） · 帧 {seq} {tstr} · {trace}[{attr}]")
            else:
                self._set_msg(f"✗ 软件端分析失败：{res.get('error', '')}")
        return res

    def soft_run_clicked(self):
        self._soft_run(auto=False)

    def soft_export(self):
        """导出最近一次软件端分析结果到 snapshots\\analysis\\soft_<模式>_时间_轨迹.csv。"""
        res = self.soft_res
        if not res or not res.get("ok"):
            self._set_msg("⚠ 还没有可导出的软件端分析结果：请先点“执行软件分析”")
            self._show_toast("没有可导出的软件分析结果", "请先点“执行软件分析”生成结果", kind="warn", ms=2400)
            return
        try:
            ANALYSIS_DIR.mkdir(parents=True, exist_ok=True)
            stamp = time.strftime("%Y%m%d_%H%M%S")
            mode = str(res.get("mode") or "soft")
            trace = str(res.get("trace") or "TR")
            path = ANALYSIS_DIR / f"soft_{mode}_{stamp}_{trace}.csv"
            k = 1
            while path.exists():
                k += 1
                path = ANALYSIS_DIR / f"soft_{mode}_{stamp}_{trace}_{k}.csv"
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                wr = csv.writer(f)
                for row in soft_result_rows(res):
                    wr.writerow(row)
            self._set_msg(f"软件端分析结果已导出：{self._saved_path_text(path)}")
            self._show_toast("✓ 软件端分析已导出", self._saved_path_text(path), kind="ok", ms=2500)
        except Exception as e:  # noqa: BLE001
            self._set_msg(f"✗ 软件端分析导出失败：{e}")
            self._show_toast("✗ 软件端分析导出失败", str(e), kind="err", ms=3000)

    def _hide_soft_annot(self):
        for dot in getattr(self, "soft_dots", []):
            dot.set_data([], [])
            dot.set_visible(False)
        for txt in getattr(self, "soft_txts", []):
            txt.set_visible(False)

    def _render_soft_peaks(self, x, y, rbw):
        """按“图上标注峰”开关与当前软件分析参数，在主图上标注峰（峰分析）或主/边模（SMSR）。"""
        try:
            on = bool(getattr(self, "var_soft_mark", None) and self.var_soft_mark.get())
        except Exception:
            on = False
        if not on or not x or len(x) < 3:
            self._hide_soft_annot()
            return
        mode = self._soft_mode()
        if mode == "overview":
            self._hide_soft_annot()
            return
        params = self._soft_params()
        lo, hi, _rl, missing = self._soft_range()
        if missing:
            lo = hi = None      # 线标记未放齐时标注按全谱计算
        items = []
        try:
            if mode == "smsr":
                r = analyze_smsr_soft(x, y, gap_nm=params["smsr_gap_nm"], smooth_win=params["smooth_win"],
                                      range_lo=lo, range_hi=hi)
                if r.get("ok"):
                    items.append((r["main_wl"], r["main_p"], "主模", "#ffd21f"))
                    if r.get("side_wl") is not None:
                        items.append((r["side_wl"], r["side_p"], "边模", "#ff9e64"))
            else:
                r = find_soft_peaks(x, y, threshold_db=params["threshold_db"],
                                    min_distance_nm=params["min_distance_nm"],
                                    min_prominence_db=params["min_prominence_db"],
                                    min_peak_height_db=params["min_peak_height_db"],
                                    top_n=min(params["top_n"], SOFT_PEAK_ANNOT_MAX),
                                    smooth_win=params["smooth_win"], range_lo=lo, range_hi=hi)
                if r.get("ok"):
                    for k, p in enumerate(r.get("peaks") or []):
                        items.append((p["wl_nm"], p["power_dbm"], f"#{k + 1}", "#ff9e64"))
        except Exception:
            items = []
        self.soft_ann = items
        xu, yu = self.x_unit, self.y_unit
        cur_lo, cur_hi = sorted(float(v) for v in self.ax.get_xlim())
        y_lo, y_hi = sorted(float(v) for v in self.ax.get_ylim())
        y_span = max(y_hi - y_lo, 1e-12)
        n_draw = min(len(items), len(self.soft_dots))
        for idx in range(len(self.soft_dots)):
            dot, txt = self.soft_dots[idx], self.soft_txts[idx]
            if idx >= n_draw:
                dot.set_data([], [])
                dot.set_visible(False)
                txt.set_visible(False)
                continue
            wl, pw, label, color = items[idx]
            tx = float(x_to_display([wl], xu)[0])
            ty = float(y_to_display([pw], yu, rbw)[0])
            if not (math.isfinite(tx) and math.isfinite(ty)) or tx < cur_lo - 1e-9 or tx > cur_hi + 1e-9:
                dot.set_data([], [])
                dot.set_visible(False)
                txt.set_visible(False)
                continue
            dot.set_data([tx], [ty])
            dot.set_color(color)
            dot.set_visible(True)
            fx = (tx - cur_lo) / max(cur_hi - cur_lo, 1e-12)
            ha = "left" if fx < 0.05 else ("right" if fx > 0.95 else "center")
            step = 0.055 + 0.075 * (idx % 2)
            y_txt = ty + (step + 0.035 * (idx // 2 % 2)) * y_span
            va = "bottom"
            if y_txt > y_hi - 0.02 * y_span:
                y_txt = ty - step * y_span
                va = "top"
            y_txt = min(max(y_txt, y_lo + 0.01 * y_span), y_hi - 0.01 * y_span)
            txt.set_position((tx, y_txt))
            txt.set_ha(ha)
            txt.set_va(va)
            txt.set_color(color)
            txt.set_text(f"{label} {fmt_x(wl, xu)}")
            txt.set_visible(True)

    def on_close(self):
        try:
            if getattr(self, "temp_active", False):
                self.stop_temp_link()
        except Exception:
            pass
        try:
            self.stop_stability()
        except Exception:
            pass
        try:
            self.w.stop()
            self.w.join(timeout=4.0)
        except Exception:
            pass
        self.root.destroy()


def main():
    import argparse

    ap = argparse.ArgumentParser(description="AQ6375 实时光谱监测窗口（GUI）")
    ap.add_argument("--ip", default=None,
                    help=f"仪器 IP；优先级：--ip > 环境变量 AQ6375_IP > 设置文件 aq6375_settings.json > 默认 {DEFAULT_IP}")
    ap.add_argument("--port", type=int, default=None,
                    help=f"仪器端口；默认用设置文件保存的端口或 {DEFAULT_PORT}")
    ap.add_argument("--user", default="anonymous")
    ap.add_argument("--password", default="anonymous")
    ap.add_argument("--live", action="store_true", help="启动后立即开始实时刷新（默认先暂停，点按钮或按空格开始）")
    args = ap.parse_args()

    try:
        target_ip, target_port = resolve_instrument_target(args.ip, args.port)
    except ValueError as e:
        sys.exit(str(e))

    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)   # 高分屏字体清晰
        except Exception:
            pass
    try:
        root = tk.Tk()
    except tk.TclError as e:
        sys.exit(f"无法创建图形界面（当前 Python 可能缺少 tkinter）：{e}")

    worker = AQ6375Worker(target_ip, target_port, args.user, args.password)
    app = MonitorApp(root, worker)
    if args.live:
        app.toggle_live()
    worker.start()
    root.mainloop()


if __name__ == "__main__":
    main()
