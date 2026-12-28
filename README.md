# Deteksi sepeda diparkir dan dikendarai

Noval Rianda | 310123023818 | Studi kasus 17

Eksperimen membandingkan tampak samping, depan, dan belakang pada 32 gambar. YOLO11n memakai bobot COCO tanpa pelatihan ulang. Ambang confidence resmi adalah 0,25.

## Instalasi di Windows

Buka PowerShell di folder proyek. Siapkan Python dan koneksi internet untuk instalasi serta unduhan awal bobot model.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

## Dashboard Streamlit

~~~powershell
.\.venv\Scripts\python.exe cli.py web
~~~

Buka [dashboard lokal](http://127.0.0.1:8501). Pilih **Unggah gambar**, masukkan JPG atau PNG hingga 10 MB per foto, lalu klik **Mulai deteksi**. Opsi ini bisa digunakan tanpa dataset asli.

- Atur ambang confidence dan kelas objek untuk menyaring hasil.
- Pilih **Bandingkan keduanya** untuk melihat hasil YOLO11n dan YOLO11s pada foto yang sama.
- Grafik menunjukkan jumlah kotak deteksi. Jumlah kotak saja tidak mengukur akurasi.
- Unduh CSV untuk melihat satu baris per gambar dan model. Riwayat tersimpan lokal di `eksperimen/riwayat.jsonl`.

## API FastAPI

Jalankan perintah berikut di terminal kedua.

~~~powershell
.\.venv\Scripts\python.exe cli.py api
~~~

Buka [Swagger UI](http://127.0.0.1:8000/docs). Aset Swagger tersedia secara lokal.

- `GET /health` memeriksa status layanan.
- `POST /detect` menerima JPG atau PNG, model `yolo11n` atau `yolo11s`, ambang `conf` dari 0.01 sampai 1, dan filter `classes`. Respons JSON memuat waktu inferensi dalam milidetik, kelas, confidence, dan koordinat piksel `xyxy`.

## Reproduksi dan pengujian

Foto asli, gambar anotasi dan bukti tersedia dalam paket LMS. Untuk mengulangi eksperimen dan menjalankan seluruh tes, salin folder `foto/` dari paket tersebut. Tes integrasi memerlukan 32 PNG asli termasuk `18.png` serta kedua model.

~~~powershell
.\.venv\Scripts\python.exe cli.py test
~~~

Jalankan deteksi pada salinan proyek agar CSV resmi tetap utuh. Perintah pertama memproses seluruh dataset. Perintah kedua menjalankan demo satu foto dengan ambang berbeda.

~~~powershell
.\.venv\Scripts\python.exe deteksi.py
.\.venv\Scripts\python.exe deteksi.py --foto foto/23.png --conf 0.30
~~~

Ambang selain 0,25 menghasilkan nama folder dan CSV terpisah. CSV rekap menyimpan jumlah dan rata-rata per kelas per foto. CSV detail menyimpan kelas, confidence dan koordinat setiap kotak. Waktu eksekusi baru akan berbeda dari bukti asli.

## Hasil dan bukti

- foto/ memuat 24 gambar bernomor dan 8 bukti NIM. Sumber tercatat di sumber_foto.txt. Sebagian gambar berasal dari rekaman video sendiri.
- bukti/eksekusi_1.png merekam satu eksekusi pada 26 Desember 2026 pukul 01.03.44.
- hasil/ berisi salinan PNG dari JPG beranotasi di runs/detect/hasil pada komputer eksperimen. Piksel hasil dekode dipertahankan. Tidak ada inferensi ulang saat konversi.
- Dari 32 gambar, 28 memuat deteksi bicycle. Ada 29 kotak bicycle karena 08.png menghasilkan dua kotak. Empat gambar tanpa deteksi bicycle adalah 18, 20, 21, dan bukti 2. Pada 22.png, bicycle dan motorcycle terdeteksi bersamaan.

## Catatan perhitungan kondisi A

Enam foto parkir tampak samping adalah 07, 08, 15, 16, bukti 7 dan bukti 8. Pada 08.png terdapat dua nilai bicycle, yaitu 0,91 pada sepeda utama dan 0,35 di tepi kanan. Keduanya tetap tercatat dalam data.

Angka 0,88 di jurnal dapat direproduksi dengan mengambil confidence bicycle tertinggi per foto, yaitu (0,92 + 0,91 + 0,94 + 0,92 + 0,69 + 0,92) / 6 = 0,8833. Jika memakai rata-rata per foto dari CSV, nilai foto 08 menjadi 0,63 dan rata-rata kondisi A menjadi 0,8367 atau 0,84. Kedua angka menggunakan cara agregasi berbeda. Untuk perbandingan berbasis rekap CSV gunakan 0,84.
