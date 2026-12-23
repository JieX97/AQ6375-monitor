# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller 打包配置（Windows 单文件、无控制台窗口）。

在仓库根目录执行：
    python -m PyInstaller packaging/AQ6375Monitor.spec --noconfirm --clean
输出：
    dist/AQ6375Monitor.exe
"""
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).resolve().parent

hiddenimports = collect_submodules("pyvisa_py") + collect_submodules("pyvisa.resources")
datas = list(collect_data_files("pyvisa_py"))
datas.append((str(ROOT / "setup_pc_network.ps1"), "."))   # 界面“应用电脑 IP”复用的随包网卡脚本（内嵌进 exe）

a = Analysis(
    [str(ROOT / "aq6375_monitor.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "pytest",
        "IPython",
        "jupyter",
        "notebook",
        "pypdf",
        "serial",
        "tkinter.test",
        "matplotlib.tests",
        "numpy.tests",
        "PIL.ImageQt",
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="AQ6375Monitor",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(ROOT / "assets" / "aq6375.ico"),
    version=str(ROOT / "packaging" / "version_info.txt"),
)
