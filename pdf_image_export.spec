# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

import os
base_path = os.path.abspath('.')


a = Analysis(
    ['test.py'],
    pathex=[base_path],
    binaries=[],
    datas=[],  # Add data tuples here if needed: [('relative/path', 'target_folder')]
    hiddenimports=[],
    hookspath=[],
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
    [],
    exclude_binaries=True,
    name='PDFImageExtractor',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # GUI 앱이므로 콘솔 숨김
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    name='PDFImageExtractor'
)
