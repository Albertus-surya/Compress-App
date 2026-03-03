# KompresorPDF

Aplikasi kompresi PDF offline untuk Windows.
Dibuat dengan Python + Ghostscript.

---

## Cara Pakai (User)

1. Jalankan `KompresorPDF.exe`
2. Drag & drop file PDF ke area drop, atau klik **Pilih File PDF**
3. Pilih level kompresi:
   - **Tinggi** — kualitas baik, untuk dokumen yang akan dicetak
   - **Menengah** — seimbang, cocok untuk arsip dan email *(disarankan)*
   - **Rendah** — ukuran terkecil, untuk sharing via chat/email
4. Klik **Kompres PDF**
5. Pilih lokasi simpan → selesai

---

## Cara Kerja

### 1. Validasi Input
Sebelum diproses, app melakukan 3 pengecekan:
- File benar-benar ada di disk
- Ukuran file lebih dari 100 bytes (bukan file kosong)
- Header file dimulai dengan `%PDF` (memastikan ini benar-benar PDF, bukan file lain yang diganti ekstensinya)

### 2. Engine: Ghostscript
Seluruh proses kompresi dikerjakan oleh **Ghostscript** (`gswin64c.exe`) —
engine PDF open source yang sudah digunakan industri sejak 1988.
Ghostscript di-bundle langsung di dalam EXE, user tidak perlu install apapun.

Ghostscript bekerja dengan cara **me-render ulang seluruh PDF dari nol**, bukan sekadar mengubah setting kompresi. Hasilnya jauh lebih efektif dibanding tool yang hanya mengubah metadata.

Yang dilakukan Ghostscript saat kompresi:

| Teknik | Penjelasan |
|--------|------------|
| **Font Subsetting** | Menghapus karakter font yang tidak dipakai di dokumen. Misalnya font Helvetica punya 500+ karakter, tapi dokumen hanya pakai 60 — sisanya dibuang |
| **Image Downsampling** | Menurunkan resolusi gambar ke DPI target per level (200/150/96 DPI). Gambar scan 300 DPI tidak perlu lebih dari 150 DPI untuk dibaca di layar |
| **Stream Recompression** | Semua stream konten (teks, gambar, vektor) dikompress ulang dengan Flate/zlib level 9 |
| **Duplicate Detection** | Gambar yang sama muncul lebih dari sekali hanya disimpan sekali |
| **Flatten Transparency** | Layer transparansi digabung menjadi satu layer solid |
| **Remove Unused Resources** | Font, gambar, dan resource lain yang tidak terpakai dihapus dari file |

### 3. Konfigurasi per Level

| Level | GS Preset | Color DPI | Mono DPI | Cocok untuk |
|-------|-----------|-----------|----------|-------------|
| Tinggi | /printer | 200 | 400 | Dokumen untuk dicetak |
| Menengah | /ebook | 150 | 300 | Arsip digital, email |
| Rendah | /screen | 96 | 200 | Sharing chat, upload |

### 4. Safety Net
Jika hasil kompresi ternyata **lebih besar** dari file asli
(bisa terjadi pada PDF yang sudah sangat terkompresi),
app otomatis membatalkan dan menghapus file output,
lalu memberi tahu user. File asli tidak disentuh sama sekali.

### 5. Threading
Proses Ghostscript dijalankan di **background thread** agar UI tidak freeze
saat memproses file besar. Progress bar animated ditampilkan selama proses berlangsung.

---

## Struktur File (Development)

```
AppCompressPDF/
├── main.py          # Seluruh logika app + UI
├── build.spec       # Konfigurasi PyInstaller untuk build EXE
├── gswin64c.exe     # Ghostscript executable (wajib ada)
├── gsdll64.dll      # Ghostscript DLL (wajib ada)
├── venv/            # Virtual environment Python
└── README.md        # File ini
```

---

## Setup Development

```powershell
# Buat virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install customtkinter tkinterdnd2 pyinstaller
```

Jalankan tanpa build:
```powershell
python main.py
```

---

## Build EXE

```powershell
pyinstaller build.spec --noconfirm --clean
```

Hasil: `dist\KompresorPDF.exe` — satu file, siap didistribusikan.

---

## Dependencies

| Library | Versi | Fungsi |
|---------|-------|--------|
| customtkinter | latest | UI modern dark theme |
| tkinterdnd2 | latest | Drag & drop file |
| pyinstaller | latest | Build ke EXE |
| Ghostscript | 10.x | Engine kompresi PDF |

---

## Catatan Teknis

- **Ghostscript** di-bundle ke dalam EXE via PyInstaller (`binaries` di `build.spec`).
  Saat EXE dijalankan, PyInstaller mengekstrak semua file ke folder temp `_MEIPASS`.
  App membaca path GS dari `sys._MEIPASS` bukan dari lokasi EXE.
- Proses kompresi berjalan dengan flag `-dSAFER` yang membatasi akses Ghostscript
  hanya ke file yang ditentukan — tidak bisa baca/tulis file lain di sistem.
- Tidak ada koneksi internet sama sekali. Semua proses 100% lokal.