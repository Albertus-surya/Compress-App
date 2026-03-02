# PDF Compressor - Internal Enterprise Tool

Aplikasi desktop berbasis Windows untuk mengompresi file PDF secara offline guna menjaga keamanan dan privasi data perusahaan. Aplikasi ini menggunakan mesin Ghostscript untuk optimasi ukuran file secara maksimal.

## Fitur Utama
* **Privasi Terjamin**: Proses kompresi dilakukan 100% lokal tanpa unggah ke internet.
* **3 Level Kompresi**: 
    * Tinggi (Kualitas Cetak)
    * Menengah (Rekomendasi/E-book)
    * Rendah (Ukuran Terkecil/Screen)
* **Antarmuka Modern**: Mendukung fitur *Drag & Drop* untuk kemudahan penggunaan.
* **Format Installer**: Tersedia dalam bentuk `.msi` untuk instalasi resmi di lingkungan Windows.

## Persyaratan Sistem
* Windows 10/11 (64-bit).
* Mesin Ghostscript (`gswin64c.exe` & `gsdll64.dll`) harus berada di folder aplikasi.

## Panduan Pengembangan (Developer)

### Persiapan Lingkungan
1. Buat virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate