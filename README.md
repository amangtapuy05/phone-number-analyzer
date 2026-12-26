<div align="center">

# Phone Number Analyzer

**Periksa nomor telepon, samakan format, dan temukan duplikat dari terminal.**

![Python 3.10 atau lebih baru](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Analisis offline](https://img.shields.io/badge/Analisis-Offline-087F71)
![Ekspor JSON, CSV dan TXT](https://img.shields.io/badge/Ekspor-JSON%20%C2%B7%20CSV%20%C2%B7%20TXT-475569)

[Instalasi](#instalasi) · [Cara pakai](#cara-pakai) · [Latihan](#latihan-dengan-file-contoh) · [16 menu](#daftar-menu) · [Bantuan](#bantuan)

</div>

Apakah `0812345678` dan `+62812345678` merujuk ke nomor yang sama? Dengan pengaturan Indonesia, aplikasi mengubah keduanya ke format **E.164** yang sama. Kamu bisa menggunakan hasil ini untuk membersihkan daftar kontak sebelum mengimpornya ke aplikasi lain.

| Contoh masukan | E.164 | Jenis | Operator asal | Wilayah |
|---|---|---|---|---|
| `0812345678` | `+62812345678` | Seluler | Telkomsel | Indonesia |
| `0218350123` | `+62218350123` | Telepon tetap | — | Jabodetabek |

> [!NOTE]
> Analisis berjalan di perangkatmu tanpa kunci API. Hasil **valid** berarti pola nomor sesuai aturan penomoran. Status SIM, identitas pemilik, dan lokasi terkini tidak dapat ditentukan dari hasil ini.

## Instalasi

### Kali Linux dan WSL

Buka terminal Kali. Jika menggunakan WSL, jalankan perintah berikut di terminal distribusi Linux yang kamu gunakan.

**1. Siapkan Git dan Python 3.10 atau lebih baru.** Jika keduanya sudah tersedia, langsung ke langkah 2.

```bash
sudo apt update
sudo apt install -y git python3
python3 --version
```

**2. Unduh proyek ke direktori home dan jalankan aplikasi.**

```bash
cd ~
git clone https://github.com/amangtapuy05/phone-number-analyzer.git
cd phone-number-analyzer
python3 Nomor.pyz
```

Saat menu muncul, pilih `01`, tekan Enter, lalu masukkan `0812345678`. Analisis pertama bisa memerlukan beberapa detik untuk memuat metadata. Ketik `00` untuk keluar.

**3. Buka kembali setelah terminal ditutup.**

```bash
cd ~/phone-number-analyzer
python3 Nomor.pyz
```

<details>
<summary><strong>Alternatif tanpa Git atau pip</strong></summary>

[Unduh Nomor.pyz](https://github.com/amangtapuy05/phone-number-analyzer/raw/refs/heads/main/Nomor.pyz) dan jalankan dengan Python 3.10 atau lebih baru. Paket sudah menyertakan pustaka dan metadata. Unduh juga [contoh.txt](./contoh.txt) jika ingin mengikuti latihan.

Jika file tersimpan di folder Downloads Windows, ganti `NAMA_USER` dengan nama folder akun Windows milikmu, lalu jalankan di WSL.

```bash
cd "/mnt/c/Users/NAMA_USER/Downloads"
python3 Nomor.pyz
```

</details>

## Cara pakai

### Menu interaktif

Jalankan `python3 Nomor.pyz` tanpa argumen. Ketik nomor menu dan tekan Enter. Negara awal adalah Indonesia (`ID`). Untuk membaca nomor lokal negara lain, pilih `R`, lalu ketik kode dua huruf seperti `MY` atau `US`. Untuk nomor internasional, sertakan tanda `+` dan kode panggilan negara.

Menu menyesuaikan lebar terminal. Setelah analisis, ketik nomor pilihan berikutnya atau tekan `M` maupun Enter untuk menampilkan kembali menu lengkap tanpa menghapus hasil. Pintasan `14`, `15`, dan `16` langsung menyimpan laporan dalam format yang dipilih.

Untuk tampilan tanpa warna, jalankan `python3 Nomor.pyz --no-color`. Aplikasi juga menghormati variabel lingkungan `NO_COLOR`.

### Perintah langsung

Jalankan dari folder yang berisi `Nomor.pyz`. Gunakan tanda kutip jika nomor mengandung spasi atau tanda kurung.

```bash
# Periksa dua nomor sekaligus
python3 Nomor.pyz 0812345678 "(021) 8350123"

# Baca nomor lokal Amerika Serikat
python3 Nomor.pyz --region US 2025550123

# Lihat opsi yang tersedia
python3 Nomor.pyz --help
```

Mode ini mencetak hasil lalu keluar. Gunakan menu interaktif untuk mengekspor laporan atau menghindari penyimpanan nomor di riwayat perintah shell.

### Membaca hasil

| Kolom | Arti |
|---|---|
| `Valid` dan `Panjang` | `IS_POSSIBLE` berarti panjangnya memungkinkan. Periksa juga `Valid` untuk mengetahui apakah polanya sesuai. |
| `Operator asal` | Operator yang mendapat alokasi awal nomor. Operator saat ini bisa berbeda jika nomor dipindahkan. |
| `Wilayah`, `Zona`, `Waktu` | Wilayah dan kemungkinan zona waktu berdasarkan metadata. Jam dihitung dari waktu sistem. |
| `Trunk`, `Area`, `NDC` | Awalan panggilan nasional, kode area, dan kode tujuan nasional. Contohnya, `021` terdiri dari trunk `0` dan kode area `21`. |
| `Awalan` | Empat digit pertama format nasional. Panjang kode operator dapat berbeda. |

## Latihan dengan file contoh

Gunakan [contoh.txt](./contoh.txt) untuk mencoba alur berikut tanpa memakai kontak pribadi.

| Langkah | Tindakan di menu | Hasil yang diharapkan |
|---|---|---|
| 1 | Pilih `02`, masukkan `contoh.txt` | 3 baris valid dan 2 tidak valid |
| 2 | Pilih `15`, masukkan `validasi` | Laporan lima baris data tersimpan di `validasi.csv` |
| 3 | Pilih `08`, masukkan `contoh.txt` | Baris 1 dan 2 terdeteksi sebagai duplikat karena E.164 dan ekstensinya sama |
| 4 | Pilih `14`, masukkan `duplikat` | Satu kelompok duplikat tersimpan di `duplikat.json` |

Untuk memakai daftar sendiri, simpan file TXT dalam UTF-8 dengan **satu nomor per baris tanpa judul**. Baris kosong dilewati. Pencarian duplikat hanya memproses nomor valid.

> [!TIP]
> Ekspor sebelum memilih analisis lain atau mengganti negara. Aplikasi menyimpan hasil terakhir dalam memori. Layar menampilkan hingga 10 hasil, sedangkan ekspor mencakup semuanya.

Tekan Enter saat diminta nama file untuk membuat nama otomatis. Aplikasi menampilkan lokasi penyimpanan dan menolak menimpa file yang sudah ada. CSV dapat menambahkan tanda petik tunggal untuk melindungi nilai saat dibuka di spreadsheet. Pilih JSON untuk mempertahankan data asli.

## Daftar menu

| Menu | Fungsi | Menu | Fungsi |
|:---:|---|:---:|---|
| `01` | Analisis lengkap satu nomor | `09` | Aturan penomoran dan contoh per negara |
| `02` | Validasi daftar TXT | `10` | Nomor darurat dan kode pendek lokal |
| `03` | Operator asal | `11` | Jenis nomor |
| `04` | Negara dan wilayah | `12` | Perbandingan dua nomor |
| `05` | Zona dan waktu lokal | `13` | Analisis awalan nomor lengkap |
| `06` | Format nasional, internasional, E.164 dan RFC3966 | `14` | Ekspor JSON |
| `07` | Ekstraksi nomor dari satu baris teks | `15` | Ekspor CSV |
| `08` | Pencarian duplikat dalam TXT | `16` | Ekspor TXT |
| `R` | Ganti negara | `00` | Keluar |

Untuk nomor darurat, selalu ikuti informasi resmi setempat. Metadata bisa berubah.

## Bantuan

<details>
<summary><strong>Terminal menampilkan “can't open file”</strong></summary>

Jalankan `pwd` dan `ls` untuk memeriksa folder aktif. Pastikan nama file persis `Nomor.pyz`, termasuk huruf kapital. Jika mengikuti instalasi Git, jalankan `cd ~/phone-number-analyzer`.

</details>

<details>
<summary><strong>Bagaimana cara memperbarui dan menguji aplikasi?</strong></summary>

Jika menggunakan Git, jalankan perintah berikut dari folder proyek.

```bash
git pull --ff-only
python3 tes.py Nomor.pyz
```

Tes menjalankan 16 menu dengan data contoh di folder sementara. Jika berhasil, terminal menampilkan `OK 16 menu`. Jika hanya mengunduh paket, unduh kembali versi terbaru untuk memperbaruinya.

</details>

<details>
<summary><strong>Bagaimana cara menjalankan kode sumber?</strong></summary>

Gunakan lingkungan virtual untuk mengubah [nomor.py](./nomor.py). Instalasi dependensi memerlukan internet.

```bash
sudo apt install -y python3-venv
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python nomor.py
.venv/bin/python tes.py nomor.py
```

Perubahan pada `nomor.py` tidak otomatis memperbarui `Nomor.pyz`. Jalankan file yang sedang kamu kembangkan.

</details>

---

Aplikasi ini menggunakan [python-phonenumbers 9.0.46](https://github.com/daviddrysdale/python-phonenumbers/tree/ae2c84b), port Python dari [Google libphonenumber](https://github.com/google/libphonenumber). Lihat [lisensi Apache 2.0 untuk pustaka](./LICENSE-phonenumbers).

[ Laporkan masalah ](https://github.com/amangtapuy05/phone-number-analyzer/issues) · Gunakan data contoh dan samarkan nomor pribadi saat melaporkan masalah.
