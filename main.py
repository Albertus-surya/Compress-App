import customtkinter as ctk
from tkinter import filedialog, messagebox
from tkinterdnd2 import TkinterDnD, DND_FILES
import subprocess
import os
import threading
import sys


class CTkWithDnD(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)


ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# Warna
BG_MAIN     = "#1e1e1e"
BG_CARD     = "#2b2b2b"
BG_CARD2    = "#252525"
BORDER_IDLE = "#3a3a3a"
BORDER_ACT  = "#4db8ff"
ACCENT      = "#1f6aa5"
ACCENT_HOV  = "#1a5a8f"
SUCCESS     = "#2ecc71"
WARNING     = "#f39c12"
DANGER      = "#e74c3c"
TEXT_MAIN   = "#eeeeee"
TEXT_SUB    = "#999999"
TEXT_HINT   = "#666666"


class PDFCompressorApp(CTkWithDnD):
    def __init__(self):
        super().__init__()
        self.title("PDF Compressor")
        self.geometry("520x570")
        self.resizable(False, False)
        self.configure(fg_color=BG_MAIN)

        self.input_file  = None
        self._processing = False

        # Path Ghostscript — handle single EXE (PyInstaller ekstrak ke _MEIPASS)
        if getattr(sys, "frozen", False):
            # Single EXE: file diekstrak ke folder temp _MEIPASS
            base = sys._MEIPASS
        else:
            # Development: file ada di samping main.py
            base = os.path.dirname(os.path.abspath(__file__))
        self.gs_path = os.path.join(base, "gswin64c.exe")

        self._build_ui()
        self._check_gs()

    # ── Build UI ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        # Header
        hdr = ctk.CTkFrame(self, fg_color=BG_CARD2, corner_radius=0, height=62)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        ctk.CTkLabel(
            hdr, text="PDF Compressor",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=TEXT_MAIN,
        ).place(x=20, rely=0.5, anchor="w")

        self.gs_badge = ctk.CTkLabel(
            hdr, text="",
            font=ctk.CTkFont(size=11),
            corner_radius=6, padx=8, pady=3,
        )
        self.gs_badge.place(relx=1.0, x=-16, rely=0.5, anchor="e")

        # Body
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=16)

        # Drop zone
        self.drop_frame = ctk.CTkFrame(
            body, height=130, corner_radius=12,
            fg_color=BG_CARD, border_width=2, border_color=BORDER_IDLE,
        )
        self.drop_frame.pack(fill="x", pady=(0, 10))
        self.drop_frame.pack_propagate(False)

        self.icon_lbl = ctk.CTkLabel(
            self.drop_frame, text="PDF",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=TEXT_HINT,
        )
        self.icon_lbl.place(relx=0.5, rely=0.32, anchor="center")

        self.file_lbl = ctk.CTkLabel(
            self.drop_frame,
            text="Tarik & lepas file PDF ke sini",
            font=ctk.CTkFont(size=13),
            text_color=TEXT_SUB,
        )
        self.file_lbl.place(relx=0.5, rely=0.60, anchor="center")

        self.size_lbl = ctk.CTkLabel(
            self.drop_frame, text="",
            font=ctk.CTkFont(size=11),
            text_color=TEXT_HINT,
        )
        self.size_lbl.place(relx=0.5, rely=0.82, anchor="center")

        self.drop_frame.drop_target_register(DND_FILES)
        self.drop_frame.dnd_bind("<<Drop>>", self._handle_drop)

        # Tombol pilih file
        self.btn_select = ctk.CTkButton(
            body, text="Pilih File PDF",
            command=self._select_file,
            height=36, corner_radius=8,
            fg_color=BG_CARD, hover_color="#333333",
            border_width=1, border_color=BORDER_IDLE,
            font=ctk.CTkFont(size=13),
            text_color=TEXT_MAIN,
        )
        self.btn_select.pack(fill="x", pady=(0, 16))

        # Divider
        ctk.CTkFrame(body, height=1, fg_color=BORDER_IDLE).pack(fill="x", pady=(0, 14))

        # Level kompresi
        ctk.CTkLabel(
            body, text="Level Kompresi",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=TEXT_SUB, anchor="w",
        ).pack(fill="x", pady=(0, 8))

        self.levels = ["Tinggi", "Menengah", "Rendah"]
        self.level_info = {
            "Tinggi":   "Kualitas tinggi untuk cetak  (200 DPI) — kompresi ringan",
            "Menengah": "Seimbang, cocok untuk arsip & email  (150 DPI) — disarankan",
            "Rendah":   "Ukuran terkecil untuk layar & sharing  (96 DPI)",
        }
        self.kompresi_var = ctk.StringVar(value="Menengah")

        self.seg = ctk.CTkSegmentedButton(
            body, values=self.levels,
            variable=self.kompresi_var,
            command=self._on_level,
            height=36, corner_radius=8,
            font=ctk.CTkFont(size=13),
        )
        self.seg.pack(fill="x", pady=(0, 6))

        self.level_desc = ctk.CTkLabel(
            body,
            text=self.level_info["Menengah"],
            font=ctk.CTkFont(size=11),
            text_color=TEXT_HINT, anchor="w",
        )
        self.level_desc.pack(fill="x", pady=(0, 14))

        # Divider
        ctk.CTkFrame(body, height=1, fg_color=BORDER_IDLE).pack(fill="x", pady=(0, 14))

        # Tombol Kompres
        self.btn_compress = ctk.CTkButton(
            body, text="Kompres PDF",
            command=self._start_compress,
            state="disabled",
            height=46, corner_radius=10,
            fg_color=ACCENT, hover_color=ACCENT_HOV,
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="white",
        )
        self.btn_compress.pack(fill="x", pady=(0, 10))

        # Progress bar
        self.progress = ctk.CTkProgressBar(body, height=5, corner_radius=3)
        self.progress.set(0)
        self.progress.pack(fill="x", pady=(0, 8))
        self.progress.pack_forget()

        # Status
        self.status_lbl = ctk.CTkLabel(
            body, text="",
            font=ctk.CTkFont(size=12),
            text_color=TEXT_SUB,
            wraplength=460, justify="center",
        )
        self.status_lbl.pack(fill="x")

    # ── GS check ──────────────────────────────────────────────────────────────

    def _check_gs(self):
        if os.path.exists(self.gs_path):
            self.gs_badge.configure(
                text="  GS Aktif  ",
                text_color=SUCCESS, fg_color="#1a3320",
            )
        else:
            self.gs_badge.configure(
                text="  GS Tidak Ditemukan  ",
                text_color=WARNING, fg_color="#3a2800",
            )
            messagebox.showwarning(
                "Engine Tidak Ditemukan",
                f"gswin64c.exe tidak ditemukan di:\n{os.path.dirname(self.gs_path)}\n\n"
                "Pastikan gswin64c.exe dan gsdll64.dll ada di folder yang sama dengan aplikasi ini."
            )

    # ── Event handlers ────────────────────────────────────────────────────────

    def _on_level(self, val):
        self.level_desc.configure(text=self.level_info.get(val, ""))

    def _handle_drop(self, event):
        path = event.data.strip().strip("{}")
        if path.lower().endswith(".pdf"):
            self._set_file(path)
        else:
            messagebox.showwarning("Format Salah", "Hanya file PDF yang didukung.")

    def _select_file(self):
        path = filedialog.askopenfilename(
            title="Pilih file PDF",
            filetypes=[("PDF", "*.pdf")],
        )
        if path:
            self._set_file(path)

    def _set_file(self, path):
        if not os.path.isfile(path):
            self._set_status("File tidak ditemukan.", DANGER)
            return

        size = os.path.getsize(path)
        if size < 100:
            self._set_status("File terlalu kecil atau rusak.", DANGER)
            return

        # Validasi header PDF
        try:
            with open(path, "rb") as f:
                if not f.read(8).startswith(b"%PDF"):
                    messagebox.showerror("Bukan PDF", "File ini bukan PDF yang valid.")
                    return
        except Exception as e:
            messagebox.showerror("Error", f"Tidak bisa membaca file:\n{e}")
            return

        self.input_file = path
        name     = os.path.basename(path)
        size_mb  = size / 1_048_576
        size_str = f"{size_mb:.2f} MB" if size_mb >= 0.1 else f"{size/1024:.0f} KB"
        disp     = name if len(name) <= 44 else name[:41] + "..."

        self.icon_lbl.configure(text="PDF", text_color=BORDER_ACT)
        self.file_lbl.configure(text=disp, text_color=BORDER_ACT)
        self.size_lbl.configure(text=size_str)
        self.drop_frame.configure(border_color=BORDER_ACT)
        self.btn_compress.configure(state="normal")
        self._set_status("File siap dikompres.", TEXT_SUB)

    # ── Kompresi ──────────────────────────────────────────────────────────────

    def _start_compress(self):
        if not self.input_file or self._processing:
            return
        if not os.path.exists(self.gs_path):
            messagebox.showerror(
                "Engine Tidak Ada",
                "gswin64c.exe tidak ditemukan.\n"
                "Pastikan file tersebut ada di folder yang sama dengan aplikasi."
            )
            return

        default_name = os.path.splitext(os.path.basename(self.input_file))[0] + "_compressed.pdf"
        out_path = filedialog.asksaveasfilename(
            title="Simpan hasil sebagai",
            initialfile=default_name,
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
        )
        if not out_path:
            return

        if os.path.abspath(out_path) == os.path.abspath(self.input_file):
            messagebox.showerror(
                "Tidak Bisa",
                "File output tidak boleh sama dengan file input.\nPilih nama atau lokasi berbeda."
            )
            return

        level = self.kompresi_var.get()
        self._lock_ui(True)
        self._set_status("Sedang memproses, mohon tunggu...", WARNING)
        self.progress.pack(fill="x", pady=(0, 8))
        self.progress.configure(mode="indeterminate")
        self.progress.start()

        threading.Thread(
            target=self._run_gs,
            args=(self.input_file, out_path, level),
            daemon=True,
        ).start()

    def _run_gs(self, inp, out, level):
        level_cfg = {
            "Tinggi":   {"preset": "/printer", "color_dpi": 200, "gray_dpi": 200, "mono_dpi": 400},
            "Menengah": {"preset": "/ebook",   "color_dpi": 150, "gray_dpi": 150, "mono_dpi": 300},
            "Rendah":   {"preset": "/screen",  "color_dpi": 96,  "gray_dpi": 96,  "mono_dpi": 200},
        }
        cfg    = level_cfg.get(level, level_cfg["Menengah"])
        preset = cfg["preset"]
        try:
            cmd = [
                self.gs_path,
                "-dBATCH", "-dNOPAUSE", "-dQUIET", "-dSAFER",
                "-sDEVICE=pdfwrite",
                "-dCompatibilityLevel=1.5",
                f"-dPDFSETTINGS={preset}",
                f"-dColorImageResolution={cfg['color_dpi']}",
                f"-dGrayImageResolution={cfg['gray_dpi']}",
                f"-dMonoImageResolution={cfg['mono_dpi']}",

                # ── Kompresi stream & halaman ──────────────────────────
                "-dCompressPages=true",          # kompres content stream tiap halaman
                "-dUseFlateCompression=true",    # paksa Flate/zlib untuk semua stream
                "-dASCII85EncodePages=false",     # pakai binary, bukan ASCII85 (lebih kecil)

                # ── Gambar ─────────────────────────────────────────────
                "-dDownsampleColorImages=true",
                "-dDownsampleGrayImages=true",
                "-dDownsampleMonoImages=true",
                "-dColorImageDownsampleType=/Bicubic",
                "-dGrayImageDownsampleType=/Bicubic",
                "-dMonoImageDownsampleType=/Subsample",
                "-dPassThroughJPEGImages=false",  # re-encode semua JPEG, jangan lewati
                "-dPassThroughJPXImages=false",   # re-encode JPEG2000 juga

                # ── Font ───────────────────────────────────────────────
                "-dSubsetFonts=true",            # hapus karakter font yang tidak dipakai
                "-dCompressFonts=true",
                "-dEmbedAllFonts=true",

                # ── Struktur PDF ───────────────────────────────────────
                "-dDetectDuplicateImages=true",  # hapus gambar duplikat
                "-dOptimize=true",
                "-dFastWebView=false",           # linearize menambah ukuran, matikan
                "-dPrinted=false",               # tidak ditandai untuk cetak
                "-dCannotEmbedFontPolicy=/Warning",

                f"-sOutputFile={out}",
                inp,
            ]

            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW

            proc = subprocess.run(cmd, startupinfo=si, capture_output=True, text=True)

            if proc.returncode != 0:
                raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or f"Exit code {proc.returncode}")

            if not os.path.exists(out):
                raise RuntimeError("File output tidak terbentuk.")

            orig = os.path.getsize(inp)
            new  = os.path.getsize(out)

            if new >= orig:
                os.remove(out)
                self.after(0, self._cb_no_gain, orig)
            else:
                pct = (1 - new / orig) * 100
                self.after(0, self._cb_success, orig, new, pct, out)

        except Exception as e:
            if os.path.exists(out):
                try: os.remove(out)
                except: pass
            self.after(0, self._cb_error, str(e))

    # ── Callbacks ─────────────────────────────────────────────────────────────

    def _cb_success(self, orig, new, pct, out):
        self._stop_progress()
        self._lock_ui(False)
        self._set_status(
            f"Berhasil!   {orig/1_048_576:.2f} MB  →  {new/1_048_576:.2f} MB  (hemat {pct:.1f}%)\n"
            f"Disimpan: {os.path.basename(out)}",
            SUCCESS,
        )

    def _cb_no_gain(self, orig):
        self._stop_progress()
        self._lock_ui(False)
        self._set_status(
            f"File sudah optimal ({orig/1_048_576:.2f} MB).\nTidak ada pengurangan yang bisa dilakukan.",
            TEXT_SUB,
        )

    def _cb_error(self, msg):
        self._stop_progress()
        self._lock_ui(False)
        self._set_status("Gagal memproses file.", DANGER)
        messagebox.showerror("Gagal", f"Tidak dapat mengompresi file ini.\n\nDetail:\n{msg[:400]}")

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _set_status(self, text, color):
        self.status_lbl.configure(text=text, text_color=color)

    def _stop_progress(self):
        self.progress.stop()
        self.progress.pack_forget()

    def _lock_ui(self, locked):
        self._processing = locked
        state = "disabled" if locked else "normal"
        self.btn_select.configure(state=state)
        self.seg.configure(state=state)
        if not locked:
            self.icon_lbl.configure(text="PDF", text_color=TEXT_HINT)
            self.file_lbl.configure(text="Tarik & lepas file PDF ke sini", text_color=TEXT_SUB)
            self.size_lbl.configure(text="")
            self.drop_frame.configure(border_color=BORDER_IDLE)
            self.input_file = None
            self.btn_compress.configure(state="disabled")


if __name__ == "__main__":
    app = PDFCompressorApp()
    app.mainloop()