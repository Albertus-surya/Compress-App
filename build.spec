# build.spec — Single EXE PyInstaller
# Jalankan: pyinstaller build.spec --noconfirm --clean

from PyInstaller.utils.hooks import collect_data_files

ctk_datas   = collect_data_files("customtkinter")
tkdnd_datas = collect_data_files("tkinterdnd2")

a = Analysis(
    ["main.py"],
    pathex=["."],
    binaries=[
        ("gswin64c.exe", "."),
        ("gsdll64.dll",  "."),
    ],
    datas=ctk_datas + tkdnd_datas,
    hiddenimports=[
        "customtkinter",
        "tkinterdnd2",
    ],
    hookspath=[],
    excludes=["numpy", "scipy", "matplotlib", "PIL", "pandas"],
    noarchive=False,
)

pyz = PYZ(a.pure)

# ── Single file EXE ───────────────────────────────────────────
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,      # semua binary masuk ke dalam 1 file
    a.datas,         # semua data masuk ke dalam 1 file
    name="KompresorPDF",
    debug=False,
    strip=False,
    upx=False,
    console=False,
    runtime_tmpdir=None,
    # icon="icon.ico",
)
