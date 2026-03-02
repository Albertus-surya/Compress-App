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

# Menggunakan tema yang lebih netral untuk standar aplikasi kantor
ctk.set_appearance_mode("Dark") 
ctk.set_default_color_theme("blue")

class PDFCompressorApp(CTkWithDnD):
    def __init__(self):
        super().__init__()

        self.title("PDF Compressor")
        self.geometry("500x420")
        self.resizable(False, False)

        self.input_file = None

        if getattr(sys, 'frozen', False):
            application_path = os.path.dirname(sys.executable)
        else:
            application_path = os.path.dirname(os.path.abspath(__file__))
            
        self.gs_path = os.path.join(application_path, "gswin64c.exe")

        # -- Header --
        self.title_label = ctk.CTkLabel(self, text="Compress PDF", font=ctk.CTkFont(size=20, weight="bold"))
        self.title_label.pack(pady=(20, 5))

        # -- Area Drop Zone --
        self.drop_frame = ctk.CTkFrame(self, width=420, height=110, corner_radius=10, fg_color="#2b2b2b", border_width=1, border_color="#555555")
        self.drop_frame.pack(pady=10)
        self.drop_frame.pack_propagate(False)
        
        self.file_label = ctk.CTkLabel(self.drop_frame, text="Tarik dan lepas file PDF ke area ini", font=ctk.CTkFont(size=13), text_color="#aaaaaa")
        self.file_label.place(relx=0.5, rely=0.5, anchor="center")

        self.drop_frame.drop_target_register(DND_FILES)
        self.drop_frame.dnd_bind('<<Drop>>', self.handle_drop)

        # -- Tombol Alternatif --
        self.btn_select = ctk.CTkButton(self, text="atau Pilih File", command=self.select_file, fg_color="#3b3b3b", hover_color="#4b4b4b", width=120)
        self.btn_select.pack(pady=5)

        # -- Pilihan Kualitas --
        self.level_label = ctk.CTkLabel(self, text="Kualitas Hasil:", font=ctk.CTkFont(size=12))
        self.level_label.pack(pady=(15, 5))
        
        # Penamaan level yang lebih natural untuk user biasa
        self.levels = ["Tinggi (Untuk Cetak)", "Menengah (Standar)", "Rendah (Ukuran Terkecil)"]
        self.kompresi_var = ctk.StringVar(value=self.levels[1])
        self.level_selector = ctk.CTkSegmentedButton(self, values=self.levels, variable=self.kompresi_var, width=400)
        self.level_selector.pack(pady=5)

        # -- Tombol Eksekusi --
        self.btn_compress = ctk.CTkButton(self, text="Mulai Kompresi", command=self.start_compression_thread, state="disabled", font=ctk.CTkFont(weight="bold"), fg_color="#1f538d")
        self.btn_compress.pack(pady=20)

        # -- Notifikasi Status --
        self.status_label = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=12))
        self.status_label.pack(pady=0)

    def handle_drop(self, event):
        file_path = event.data.strip("{}") 
        if file_path.lower().endswith(".pdf"):
            self.set_file(file_path)
        else:
            messagebox.showwarning("Format Tidak Sesuai", "Mohon masukkan file dengan format PDF.")

    def select_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Dokumen PDF", "*.pdf")])
        if file_path:
            self.set_file(file_path)

    def set_file(self, file_path):
        self.input_file = file_path
        filename = os.path.basename(file_path)
        file_size = os.path.getsize(file_path) / (1024 * 1024)
        
        # Tampilan saat file siap
        self.file_label.configure(text=f"Siap diproses:\n{filename} ({file_size:.2f} MB)", text_color="#4db8ff")
        self.drop_frame.configure(border_color="#4db8ff")
        self.btn_compress.configure(state="normal")
        self.status_label.configure(text="")

    def start_compression_thread(self):
        if not os.path.exists(self.gs_path):
            messagebox.showerror("Sistem Error", "Komponen inti tidak ditemukan. Hubungi tim IT.")
            return

        output_file = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("Dokumen PDF", "*.pdf")],
            title="Simpan File Sebagai"
        )
        
        if output_file:
            level = self.kompresi_var.get()
            self.lock_ui(True)
            self.status_label.configure(text="Sedang memproses dokumen, mohon tunggu...", text_color="#f39c12")
            
            thread = threading.Thread(target=self.compress_with_ghostscript, args=(self.input_file, output_file, level))
            thread.start()

    def compress_with_ghostscript(self, input_path, output_path, level):
        try:
            if "Tinggi" in level:
                gs_preset = "/printer" 
            elif "Menengah" in level:
                gs_preset = "/ebook"
            else:
                gs_preset = "/screen" 

            args = [
                self.gs_path,
                "-sDEVICE=pdfwrite",
                "-dCompatibilityLevel=1.4",
                f"-dPDFSETTINGS={gs_preset}",
                "-dNOPAUSE",
                "-dQUIET",
                "-dBATCH",
                f"-sOutputFile={output_path}",
                input_path
            ]

            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

            process = subprocess.run(args, startupinfo=startupinfo, capture_output=True, text=True)

            if process.returncode != 0:
                raise Exception("Proses dibatalkan oleh sistem.")

            original_size = os.path.getsize(input_path)
            new_size = os.path.getsize(output_path)
            
            # Mencegah error pembagian jika ukuran file 0 byte
            reduction = 0
            if original_size > 0:
                reduction = (1 - (new_size / original_size)) * 100

            self.after(0, self.compression_success, new_size, reduction)

        except Exception as e:
            self.after(0, self.compression_failed, str(e))

    def compression_success(self, new_size, reduction):
        new_size_mb = new_size / (1024 * 1024)
        
        # Pesan sukses yang lebih ringkas
        if reduction > 0:
            msg = f"Berhasil disimpan. Ukuran baru: {new_size_mb:.2f} MB (Lebih kecil {reduction:.1f}%)"
        else:
            msg = f"Berhasil disimpan. Ukuran baru: {new_size_mb:.2f} MB"
            
        self.status_label.configure(text=msg, text_color="#2ecc71")
        self.lock_ui(False)

    def compression_failed(self, error_msg):
        self.status_label.configure(text="Gagal memproses dokumen.", text_color="#e74c3c")
        messagebox.showerror("Gagal", f"Tidak dapat mengompresi file ini.\nInfo: {error_msg}")
        self.lock_ui(False)

    def lock_ui(self, is_locked):
        state = "disabled" if is_locked else "normal"
        self.btn_select.configure(state=state)
        self.btn_compress.configure(state=state)
        self.level_selector.configure(state=state)
        
        if not is_locked:
            self.file_label.configure(text="Tarik dan lepas file PDF ke area ini", text_color="#aaaaaa")
            self.drop_frame.configure(border_color="#555555")
            self.input_file = None
            self.btn_compress.configure(state="disabled")

if __name__ == "__main__":
    app = PDFCompressorApp()
    app.mainloop()