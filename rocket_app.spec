# rocket_app.spec  –  PyInstaller build spec
# Run:  pyinstaller rocket_app.spec

import sys
from pathlib import Path

ROOT = Path(SPECPATH)

a = Analysis(
    ['app.py'],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        ('hover.jpg',    '.'),
        ('landing.jpg',  '.'),
        ('assets',       'assets'),
    ],
    hiddenimports=[
        'PyQt6.QtSvg',
        'PyQt6.QtSvgWidgets',
        'pyqtgraph',
        'pyqtgraph.graphicsItems',
        'cv2',
        'numpy',
        'torch',
        'matplotlib',
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=['tkinter', 'PySide6', 'PySide2'],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='RocketRecycling',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,                      # no terminal window
    windowed=True,
    icon=str(ROOT / 'assets' / 'rocket.ico'),
    version_file=None,
)
