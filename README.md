# Phone Number Analyzer untuk Kali Linux WSL

Gunakan Python 3.10 atau lebih baru. Paket Nomor.pyz sudah memuat phonenumbers 9.0.46 dari https://github.com/daviddrysdale/python-phonenumbers (ae2c84b, Apache 2.0). Lisensi ada di dalam arsip. Tidak perlu pip, API key, atau koneksi internet.

Unduh atau kloning repositori ke folder Downloads Windows. Dari terminal Kali, masuk ke folder hasil ekstraksi, lalu jalankan perintah berikut. Gunakan nama folder akun Windows kamu untuk menggantikan NAMA.

```bash
cd "/mnt/c/Users/NAMA/Downloads/phone-number-analyzer"
python3 Nomor.pyz
```

Untuk menjalankan di direktori Linux dan menyimpan laporan di sana, salin Nomor.pyz dan contoh.txt ke folder kerja di direktori home. Analisis pertama bisa memerlukan beberapa detik saat memuat metadata.

## Coba sendiri

- Pilih 01 dan masukkan 0812345678. Pilih 03–06 untuk operator, wilayah, zona waktu, atau format. Menu 11 menampilkan jenis nomor.
- Pilih 02 dan ketik contoh.txt. Satu nomor per baris, UTF-8 tanpa judul. Hasil yang diharapkan adalah 3 valid dan 2 tidak valid.
- Pilih 14, 15 atau 16 untuk menyimpan hasil terakhir ke JSON, CSV atau TXT. Tekan Enter untuk nama otomatis. File yang sudah ada tidak ditimpa. Pratinjau dibatasi 10 baris, ekspor mencakup semuanya. CSV memberi tanda petik tunggal pada nilai tertentu untuk menghindari evaluasi rumus. Pakai JSON untuk mempertahankan data asli.
- Pilih 07 untuk mengekstrak nomor valid dari satu baris teks. Pilih 08 dengan contoh.txt untuk menemukan duplikat pada baris 1 dan 2. Duplikat dihitung berdasarkan E.164 dan ekstensi untuk nomor valid saja.
- Pilih 09 untuk aturan negara, 10 untuk nomor pendek dan darurat lokal, 12 untuk membandingkan dua nomor. EXACT_MATCH berarti kedua nomor cocok setelah diurai.
- Menu 13 menerima nomor lengkap. Awalan adalah empat digit pertama format nasional. Trunk adalah prefiks panggilan nasional. NDC adalah kode tujuan nasional. Kode area ditampilkan tanpa trunk jika tersedia.
- R mengganti negara untuk input lokal dan menghapus hasil terakhir. Gunakan +kode negara untuk input internasional. 00 keluar.

## Terminal dan pengembangan

```bash
python3 Nomor.pyz 0812345678 0218350123
python3 Nomor.pyz --region US +12025550123
python3 tes.py Nomor.pyz
python3 -m zipfile -e Nomor.pyz sumber
python3 sumber
```

Edit sumber/__main__.py untuk mengubah menu. Jalankan python3 sumber untuk memakai versi yang diedit.

Validitas hanya menunjukkan kesesuaian pola. Operator asal, wilayah, dan kemungkinan zona waktu berasal dari metadata. Jam dihitung dari waktu sistem. Aplikasi tidak memeriksa status SIM atau lokasi perangkat. Data kode darurat mungkin berubah, ikuti informasi resmi setempat. Simpan laporan di lokasi privat dan gunakan menu interaktif untuk menghindari riwayat perintah shell.

## Kode sumber

Untuk mengembangkan nomor.py di lingkungan virtual, jalankan perintah berikut. Instalasi dependensi memerlukan internet.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python nomor.py
.venv/bin/python tes.py nomor.py
```
