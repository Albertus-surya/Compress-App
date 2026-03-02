import sys
import os
from cx_Freeze import setup, Executable
import tkinterdnd2

# Path tkdnd
tkdnd_path = os.path.join(os.path.dirname(tkinterdnd2.__file__), "tkdnd")

# Include files (PAKAI PATH ABSOLUTE BIAR AMAN)
include_files = [
    os.path.abspath("gswin64c.exe"),
    os.path.abspath("gsdll64.dll"),
    (tkdnd_path, "lib/tkinterdnd2/tkdnd")
]

build_exe_options = {
    "packages": ["customtkinter", "tkinterdnd2", "os", "subprocess", "threading"],
    "include_files": include_files,
    "include_msvcr": True
}

base = "gui" if sys.platform == "win32" else None

setup(
    name="KompresorPDF",
    version="1.0",
    description="Tool Kompresi PDF",
    options={
        "build_exe": build_exe_options,
        "bdist_msi": {
            "initial_target_dir": r"[ProgramFilesFolder]\KompresorPDF"
        }
    },
    executables=[
        Executable("main.py", base=base, target_name="KompresorPDF.exe")
    ]
)