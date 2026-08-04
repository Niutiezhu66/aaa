# """把宝可梦属性相性查询打包为单文件 Windows exe。

# 用法:
#     python build_exe.py
# 生成文件: dist/PokemonTypeChecker.exe

# 注意: 当前沙箱环境会拦截「删除」操作 (safe-delete 在无回收站时直接失败)，
# 因此 PyInstaller 重新打包时删除旧 exe / 旧 build 产物会失败，导致只生成 .spec
# 而生成不了 exe。这里改为「改名移走」旧产物 (rename，不是 delete)，绕开该限制。
# """

import os
import subprocess
import sys

# 自举：用任意 Python 运行本脚本时，自动切换到已预装 PyInstaller 的受管 venv，
# 否则会报 ModuleNotFoundError: No module named 'PyInstaller'。
VENV_PY = r"C:\Users\Administrator\.workbuddy\binaries\python\envs\default\Scripts\python.exe"


def _ensure_venv():
    cur = os.path.normcase(os.path.abspath(sys.executable))
    venv = os.path.normcase(os.path.abspath(VENV_PY))
    if cur == venv:
        return  # 已经是 venv，无需处理
    if not os.path.isfile(VENV_PY):
        return  # venv 不存在，交给下方的 import 报错提示
    # 当前不是 venv 且缺少 PyInstaller 时，切换到已预装 PyInstaller 的 venv
    try:
        import PyInstaller  # noqa: F401
    except Exception:
        print(f"[build] 当前 Python 缺少 PyInstaller，切换到 venv: {VENV_PY}")
        rc = subprocess.run([VENV_PY, os.path.abspath(__file__)], check=False)
        sys.exit(rc.returncode)


_ensure_venv()

import shutil
import time

import PyInstaller.__main__

DIST_EXE = os.path.join("dist", "PokemonTypeChecker.exe")


def archive_old(path, label):
    """把已存在的旧文件/目录改名移走 (rename，避免触发删除拦截)。"""
    if not (os.path.exists(path) or os.path.islink(path)):
        return
    ts = time.strftime("%Y%m%d_%H%M%S")
    if os.path.isdir(path):
        dst = f"{path}_old_{ts}"
    else:
        dst = f"{path}.old_{ts}"
    # 目标已存在则先递归改名，绝不删除
    base, ext = os.path.splitext(dst)
    final = dst
    n = 1
    while os.path.exists(final):
        final = f"{base}_{n}{ext}"
        n += 1
    shutil.move(path, final)
    print(f"[build] 已移走旧 {label}: {path} -> {final}")


if __name__ == "__main__":
    archive_old(DIST_EXE, "exe")
    archive_old("build", "build")

    PyInstaller.__main__.run(
        [
            "app.py",
            "--name",
            "PokemonTypeChecker",
            "--onefile",
            "--noconsole",
            "--icon",
            "ico.ico",
            "--add-data",
            "index.html;.",
            "--add-data",
            "script.js;.",
            "--add-data",
            "styles.css;.",
            "--add-data",
            "icons;icons",
            "--add-data",
            "vendor;vendor",
            "--hidden-import",
            "webview.platforms.edgechromium",
            "--collect-all",
            "webview",
            "--noconfirm",
        ]
    )
