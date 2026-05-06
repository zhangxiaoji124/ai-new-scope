# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller 规格文件：在 ai-news-hub 目录执行 pyinstaller build_exe.spec"""

import os

from PyInstaller.utils.hooks import collect_submodules

spec_dir = os.path.dirname(os.path.abspath(SPEC))

dist_frontend = os.path.join(spec_dir, "frontend", "dist")
if not os.path.isdir(dist_frontend):
    raise SystemExit(
        f"缺少前端构建目录：{dist_frontend}\n请先执行：cd frontend && npm ci && npm run build"
    )

block_cipher = None

backend_hidden = [
    m for m in collect_submodules("backend") if not m.startswith("backend.tests")
]

datas = [(dist_frontend, "web/dist")]

a = Analysis(
    [os.path.join(spec_dir, "desktop_entry.py")],
    pathex=[spec_dir],
    binaries=[],
    datas=datas,
    hiddenimports=backend_hidden
    + [
        "uvicorn.logging",
        "uvicorn.loops.auto",
        "uvicorn.loops.asyncio",
        "uvicorn.protocols.http.auto",
        "uvicorn.protocols.http.httptools_impl",
        "uvicorn.protocols.websockets.auto",
        "uvicorn.protocols.websockets.websockets_impl",
        "websockets",
        "anyio._backends._asyncio",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="AI-News-Hub",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
