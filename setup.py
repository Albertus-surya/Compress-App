import sys
import os
from cx_Freeze import setup, Executable
import tkinterdnd2

# Path tkdnd library
tkdnd_path = os.path.join(os.path.dirname(tkinterdnd2.__file__), "tkdnd")

# File yang ikut di-bundle bersama EXE
include_files = [
    os.path.abspath("gswin64c.exe"),   # Ghostscript executable
    os.path.abspath("gsdll64.dll"),    # Ghostscript DLL
    (tkdnd_path, "lib/tkinterdnd2/tkdnd"),
]

build_exe_options = {
    "packages": [
        "customtkinter",
        "tkinterdnd2",
        "os",
        "subprocess",
        "threading",
        "sys",
    ],
    "include_files": include_files,
    "include_msvcr": True,
    "optimize": 2,
    "silent": True,
}

msi_options = {
    "upgrade_code":       "{B1C2D3E4-F5A6-7890-BCDE-F12345678901}",
    "add_to_path":        False,
    "initial_target_dir": r"[ProgramFilesFolder]\KompresorPDF",
    "summary_data": {
        "author":   "IT-Infra",
        "comments": "Tool kompresi PDF",
    },
}

setup(
    name="KompresorPDF",
    version="1.0.0",
    description="Tool Kompresi PDF",
    options={
        "build_exe": build_exe_options,
        "bdist_msi": msi_options,
    },
    executables=[
        Executable(
            "main.py",
            base="gui",
            target_name="KompresorPDF.exe",
            # icon="icon.ico",  # uncomment kalau punya icon
        )
    ],
)