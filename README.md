# 🔮 Follow the Contracts

[![tests](https://github.com/Avalon2222/palantir-contracts/actions/workflows/tests.yml/badge.svg)](https://github.com/Avalon2222/palantir-contracts/actions/workflows/tests.yml) [![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://palantir-contracts.streamlit.app)

> Peta dan timeline **kontrak pemerintah Palantir** dari catatan pengadaan resmi: **$6,14 miliar** dana federal AS
> (2008–2026, 1.807 transaksi, 42 instansi) dan **£376 juta** kontrak sektor publik Inggris. Dipecah per instansi dan
> sektor (militer, imigrasi, kesehatan, pajak), lengkap dengan perbandingan plafon kontrak vs dana yang benar-benar
> diikat. Python, pandas, Plotly, Streamlit.

## 🇬🇧 In English

**They see everything. Now see who pays.** Palantir sells software built to connect every dot. This dashboard
connects the dots on Palantir itself: every federal contract action in USAspending (2008–2026, $6.14B obligated across
42 agencies) and every UK public-sector award in Contracts Finder (£376M), mapped by agency, sector and year.

- **Trace** $6.14B of US federal obligations by sector: 64% defense, with the Army alone at 43%.
- **Watch** the curve bend: 2025 was 4.8× 2020, and the last two years hold more than half of all money ever obligated.
- **Separate** headline ceilings from real money: the Army's "$10 billion" enterprise agreement is 16% obligated so far.
- **Search** 439 US contracts and 29 UK notices, each linked back to its official record.

**Built with:** Python, pandas, Plotly, Streamlit  
**Data:** USAspending.gov API (US Treasury), UK Contracts Finder API (Cabinet Office), ECB rates via Frankfurter  
**Engineering:** pytest suite with CI on GitHub Actions and a weekly workflow that refreshes all data from the APIs

*The rest of this README is in Indonesian.*

**🚀 Coba langsung di browser:** [palantir-contracts.streamlit.app](https://palantir-contracts.streamlit.app)

![Peta](docs/screenshots/01_peta.png)

> ℹ️ **Disclaimer.** Seluruh angka berasal dari **catatan pengadaan resmi** yang dibuka untuk publik. Kontrak rahasia
> (badan intelijen dan sebagian operasi khusus) tidak tercatat, jadi semua angka di sini adalah **batas bawah**.
> Proyek edukatif dan portofolio pribadi, tidak berafiliasi dengan Palantir atau instansi mana pun.

## Latar belakang

Palantir dikenal sebagai perusahaan yang membuat software untuk "melihat semuanya": menyatukan data intelijen,
logistik perang, catatan imigrasi, sampai data pasien rumah sakit. Namanya sering muncul di berita dengan angka besar
seperti *"kontrak $10 miliar dari Army"* atau *"£330 juta dari NHS"*. Pertanyaannya: **berapa sebenarnya uang
pemerintah yang mengalir ke Palantir, dari instansi mana, dan sejak kapan?**

Jawabannya ternyata tersedia untuk publik. Pemerintah federal AS wajib mencatat setiap aksi kontrak di
[USAspending.gov](https://www.usaspending.gov/), dan sektor publik Inggris mengumumkan kontraknya di
[Contracts Finder](https://www.contractsfinder.service.gov.uk/). Proyek ini mengumpulkan semua catatan itu lewat API,
membersihkannya, lalu menyajikannya sebagai peta, timeline, dan tabel yang bisa ditelusuri. Ironinya disengaja:
software pengawasan diawasi balik dengan data terbuka.

## Temuan utama

| | |
|---|---|
| 💵 **$6,14 miliar** | Total obligasi federal AS ke Palantir Technologies, Palantir USG, dan Palantir USA (Jul 2008 – Okt 2026) |
| 🪖 **64% militer** | Department of Defense mendominasi. US Army sendiri 43%, disusul Air Force (12%) dan ICE (7%) |
| 🚀 **Ledakan 2025–2026** | $1,45 miliar pada 2025 dan $1,87 miliar pada 2026 (tahun belum selesai). Dua tahun ini = 54% dari seluruh dana sejak 2008 |
| 🛂 **ICE $450 juta** | Imigrasi & bea cukai AS; lebih dari separuhnya ($245 juta) jatuh sejak 2025 |
| 🧾 **Plafon ≠ uang** | Army Enterprise Agreement berplafon $10 miliar, yang sudah diikat baru $1,59 miliar (16%) |
| 🇬🇧 **£376 juta di Inggris** | 65% dari sektor kesehatan (NHS, termasuk Federated Data Platform £182 juta) dan 25% dari Kementerian Pertahanan |
| 📍 **63% "dikerjakan" di California** | Place of performance sering kali kantor Palantir sendiri, bukan lokasi instansi pembeli |

## 🚀 Mulai dari sini

**Instansi mana yang paling banyak membayar Palantir, dan untuk apa?** Buka aplikasinya, lalu coba tiga langkah ini:

1. **📈 Timeline**: Lihat kapan nilai kontrak Palantir melonjak dan peristiwa di baliknya.
2. **🏛️ Per instansi**: Bandingkan belanja beberapa instansi untuk Palantir dari tahun ke tahun.
3. **🔎 Cari kontrak**: Ketik kata kunci seperti Army atau NHS untuk menemukan kontrak tertentu.

Langkah yang sama juga tampil di aplikasi, di expander **🚀 Mulai dari sini** di atas deretan tab.

## Fitur

| Tab | Isi |
|---|---|
| 🗺️ Peta | Gelembung dunia per negara pelaksanaan (termasuk kontrak Army di Afganistan, Irak, Jerman, Korea Selatan) dan choropleth negara bagian AS |
| 📈 Timeline | Dana per tahun menurut sektor (tahun kalender atau tahun fiskal AS), pertumbuhan 2025 vs 2020, CAGR, dan grafik kumulatif dengan **12 momen penting** yang masing-masing punya tautan sumber |
| 🏛️ Per instansi | Porsi sektor, treemap sektor → instansi, ranking instansi, dan heatmap "kapan setiap instansi mulai membeli" |
| 💰 Plafon vs realisasi | Kontrak payung (IDV/BPA): plafon yang sering jadi judul berita vs dana yang sudah diikat lewat pesanan. Kontrak multi-vendor disembunyikan secara bawaan agar tidak menyesatkan |
| 🇬🇧 Inggris | Peta kantor pembeli, pembeli terbesar, perbandingan AS vs Inggris dalam USD, dan tabel pengumuman |
| 🔎 Cari kontrak | Pencarian teks di semua kontrak (mis. *Maven*, *Vantage*, *COVID*) dengan tautan ke catatan resmi dan unduhan CSV |
| 🧾 Data & sumber | Daftar file, sumber, lisensi, dan batasan data |
| ⚙️ Cara kerja | Alur data dan tabel aturan pemetaan sektor |
| 🎓 Learning mode | Toggle di sidebar: setiap tab menampilkan penjelasan istilah, rumus, dan potongan kode |

![Timeline](docs/screenshots/03_timeline.png)
![Momen penting](docs/screenshots/04_momen.png)
![Per instansi](docs/screenshots/05_instansi.png)
![Plafon vs realisasi](docs/screenshots/07_plafon.png)
![Inggris](docs/screenshots/08_inggris.png)

## Cara menjalankan

```bash
git clone https://github.com/Avalon2222/palantir-contracts.git
cd palantir-contracts
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`. Jalankan pengujian dengan `python -m pytest tests/ -v` (26 tes, tanpa internet).

Memperbarui data (sekitar 1 menit, tanpa API key):

```bash
python scripts/kumpulkan_data.py
```

Workflow GitHub Actions `perbarui-data.yml` menjalankan skrip ini setiap Senin, menguji hasilnya, dan melakukan
commit bila ada kontrak baru.

## Cara kerja (ringkas)

```mermaid
flowchart LR
    A[USAspending API<br/>transaksi · kontrak · IDV] --> K[scripts/kumpulkan_data.py<br/>saring entitas Palantir]
    B[Contracts Finder API<br/>pengumuman Inggris] --> K
    F[Frankfurter<br/>kurs GBP→USD] --> K
    K --> D[data/*.csv]
    D --> M[src/muat_data.py<br/>tahun fiskal · sektor · tautan]
    S[src/sektor.py<br/>aturan instansi → sektor] --> M
    M --> N[src/analisis.py<br/>agregasi murni pandas]
    N --> APP[app.py<br/>Plotly + Streamlit]
```

Beberapa keputusan penting:

1. **Daftar putih nama penerima.** Pencarian teks "Palantir" di USAspending juga menemukan *Palantir.net Inc*,
   *PalantirIII LLC*, dan *Lonely Mountain Palantir Enterprises*. Hanya `PALANTIR TECHNOLOGIES`, `PALANTIR USG`, dan
   `PALANTIR USA` yang dihitung.
2. **Obligasi, bukan plafon.** Angka utama adalah `Transaction Amount` (dana yang diikat secara hukum). Plafon kontrak
   payung ditampilkan terpisah di tab *Plafon vs realisasi*.
3. **Multi-vendor dipisahkan.** Kontrak seperti MDA SHIELD (plafon $151 miliar) dibagi dengan ratusan perusahaan,
   sehingga tidak dihitung sebagai milik Palantir.
4. **Inggris disaring dua kali.** Kontrak yang hanya menyebut Palantir (mis. migrasi keluar dari Palantir) dibuang,
   dan framework multi-pemasok tidak dijumlahkan.
5. **Sektor dengan aturan yang bisa dibaca.** `src/sektor.py` memetakan instansi ke 7 sektor dengan regex berurutan,
   bukan model ML, supaya mudah diperiksa dan diuji.

## Struktur folder

```
palantir-contracts/
├── app.py                     # tampilan Streamlit (8 tab)
├── src/
│   ├── sektor.py              # instansi → sektor, nama pendek, warna
│   ├── muat_data.py           # baca CSV + kolom turunan
│   └── analisis.py            # agregasi dan angka ringkasan
├── scripts/
│   ├── kumpulkan_data.py      # ambil data dari API
│   └── tangkap_layar.py       # screenshot README (Playwright)
├── data/                      # snapshot CSV + SUMBER_DATA.md
├── tests/                     # pytest
└── docs/
    ├── BELAJAR.md             # panduan belajar langkah demi langkah
    ├── LATIHAN.md             # latihan bertingkat
    └── screenshots/
```

## Data & sumber

Rincian setiap kolom ada di [data/SUMBER_DATA.md](data/SUMBER_DATA.md).

- **USAspending.gov API** (U.S. Department of the Treasury). Domain publik.
- **Contracts Finder API** (UK Cabinet Office). Open Government Licence v3.0.
- **Frankfurter** (kurs referensi European Central Bank).
- Momen penting dikurasi manual dari pemberitaan dan catatan resmi; setiap baris punya tautan sumber.

## Batasan

- Kontrak rahasia dan penjualan lewat reseller tidak tercatat atas nama Palantir.
- Nilai Inggris adalah nilai kontrak saat diumumkan (sering multi-tahun), bukan pembayaran per tahun seperti data AS.
- Contracts Finder hanya mencakup Inggris (bukan Skotlandia/Wales) dan kontrak di atas ambang pelaporan sejak 2015.
- Tahun terakhir pada data selalu tahun berjalan.

## Rencana berikutnya

- Tambah sumber Uni Eropa (TED) dan negara lain yang memakai Palantir.
- Bandingkan dengan pendapatan pemerintah di laporan tahunan Palantir (10-K) untuk mengukur porsi yang tidak terlihat.
- Analisis teks deskripsi kontrak untuk mengelompokkan produk (Gotham, Foundry, AIP, Maven).

## 📒 Kamus data

Setiap kolom di berkas CSV dan JSON folder `data/` dirangkum otomatis: jenis (angka bulat, angka desimal, tanggal,
boolean, kategori, atau teks), jumlah baris terisi, nilai unik, nilai terkecil dan terbesar, serta beberapa contoh.
Bagian **📒 Kamus data** di tab penjelasan menampilkannya per berkas dan bisa diunduh sebagai Markdown; salinan
yang sudah dibuat tersimpan di [`docs/KAMUS_DATA.md`](docs/KAMUS_DATA.md). Jenisnya ditebak dari isinya, jadi
kolom berisi `ya/tidak` tercatat sebagai boolean dan kolom tanggal berformat ISO 8601 tercatat sebagai tanggal.

Setelah data berubah, perbarui kamusnya:

```bash
python -m src.kamus_data          # tulis ulang docs/KAMUS_DATA.md
python -m src.kamus_data --cek    # pastikan berkas dan kolomnya masih sama (keluar 1 kalau beda)
```

## 🔗 Korelasi dua kolom

Di tab penjelasan ada ekspander **🔗 Korelasi dua kolom**. Pilih satu berkas data lalu satu pasangan kolom angka;
hasilnya diagram pencar dengan garis tren dan dua ukuran sekaligus. **Pearson** mengukur hubungan garis lurus dan mudah
tertarik satu nilai ekstrem, **Spearman** memakai peringkat sehingga lebih tahan. Kalau keduanya jauh berbeda, ringkasannya
mengingatkan untuk melihat grafiknya dulu. Semua pasangan di berkas itu diurutkan dari yang paling erat dan bisa diunduh
sebagai CSV.

Dari terminal:

```bash
python -m src.korelasi                                  # berkas dan kolom contoh
python -m src.korelasi data/as_kontrak.csv   # semua pasangan kolom angka
python -m src.korelasi data/as_kontrak.csv nilai_usd dibayar_usd
```

Semua logikanya murni di `src/korelasi.py` dan diuji di `tests/test_korelasi.py`. Hanya baris yang kedua kolomnya terisi
yang dihitung, dan jumlah baris yang dilewati selalu disebut. Korelasi tidak membuktikan sebab-akibat: dua kolom bisa
searah hanya karena sama-sama dipengaruhi hal lain, misalnya waktu atau ukuran.

## 📐 Sebaran & pencilan

Di tab penjelasan ada ekspander **📐 Sebaran & pencilan**. Pilih satu berkas data dan satu kolom angka; ringkasannya
memakai minimum, kuartil 1, median, kuartil 3, dan maksimum, yang tidak mudah tergeser satu nilai ekstrem seperti
rata-rata. Baris yang nilainya di bawah `Q1 - k × IQR` atau di atas `Q3 + k × IQR` (aturan Tukey, `k` = 1,5 untuk
pencilan umum atau 3 untuk pencilan ekstrem) ditandai sebagai pencilan, diurutkan dari yang paling jauh dari median,
dan bisa diunduh sebagai CSV untuk dicek satu per satu. Histogramnya menandai median dan kedua pagar.

Dari terminal:

```bash
python -m src.sebaran                                   # berkas dan kolom contoh
python -m src.sebaran data/as_kontrak.csv nilai_usd   # kolom lain di berkas mana pun
python -m src.sebaran data/as_kontrak.csv nilai_usd --pengali 3
```

Semua logikanya murni di `src/sebaran.py` dan diuji di `tests/test_sebaran.py`. Kuartil dihitung dengan interpolasi
linear seperti bawaan pandas, nilai yang tepat di pagar tidak dihitung sebagai pencilan, dan sel yang kosong atau bukan
angka tidak ikut dihitung tetapi jumlahnya selalu disebut di ringkasan. Pencilan bukan berarti salah: bisa salah ketik,
kejadian luar biasa, atau memang begitu datanya.

## 🧮 Tabel silang

Di tab penjelasan ada ekspander **🧮 Tabel silang**. Pilih satu berkas data lalu dua kolom kategori, satu untuk baris
dan satu untuk kolom; tiap sel berisi jumlah baris, total, atau rata-rata satu kolom angka untuk pasangan kategori itu.
Kolom tanggal ikut ditawarkan sebagai sumbu tahun. Paling banyak 6, 12, atau 25 kategori per sumbu yang dipertahankan;
sisanya dilipat menjadi satu baris atau kolom "lainnya" supaya jumlah di tepi tabel tetap utuh. Angkanya bisa dibaca
sebagai persen dari total, per baris, atau per kolom, digambar sebagai peta panas, dan diunduh sebagai CSV.

Dari terminal:

```bash
python -m src.tabel_silang                      # berkas contoh dengan pasangan kolom contoh
python -m src.tabel_silang data/as_kontrak.csv instansi jenis  # jumlah baris per pasangan kategori
python -m src.tabel_silang data/as_kontrak.csv instansi jenis total nilai_usd
python -m src.tabel_silang data/as_kontrak.csv instansi jenis --persen baris
```

Semua logikanya murni di `src/tabel_silang.py` dan diuji di `tests/test_tabel_silang.py`. Sumbu kategori memakai
aturan yang sama dengan 🏆 Klasemen, ditambah kolom angka bulat dengan sedikit nilai berbeda (tahun, kuartal). Sumbu
angka diurutkan menaik dan yang dilipat adalah nilai-nilai paling awal; sumbu lain diurutkan dari jumlah terbesar.
Baris yang salah satu kategorinya kosong tidak dihitung, tetapi jumlahnya selalu disebut di ringkasan.

## 🎛️ Saring tabel per kolom

Di tab penjelasan ada ekspander **🎛️ Saring tabel per kolom**. Pilih satu berkas data lalu kolom yang ingin disaring:
kolom angka disaring dengan penggeser rentang, kolom kategori dengan daftar nilai, dan kolom teks dengan potongan kata.
Semua syarat berlaku sekaligus, jumlah baris yang lolos selalu dilaporkan (juga kalau nol), dan hasilnya bisa diunduh
sebagai CSV lengkap walau layar hanya menampilkan 200 baris pertama.

Dari terminal, syarat ditulis sebagai teks pendek: `kolom=a..b` (rentang angka), `kolom=a|b` (salah satu nilai), dan
`kolom~kata` (mengandung potongan teks):

```bash
python -m src.penyaring                      # berkas contoh dengan syarat contoh
python -m src.penyaring data/as_kontrak.csv  # tanpa syarat: jenis dan isi tiap kolom
python -m src.penyaring data/as_kontrak.csv "instansi=Department of Defense" "nilai_usd=1000000..1000000000"
```

Semua logikanya murni di `src/penyaring.py` dan diuji di `tests/test_penyaring.py`. Jenis kolom dikenali dari isinya
(angka kalau 80 % selnya terbaca sebagai angka, kategori kalau nilai berbedanya 30 atau kurang, selebihnya teks), sel
kosong tidak pernah lolos syarat, dan pencocokan teks tidak peka huruf besar maupun aksen, sama seperti pencarian
global.

## ⚖️ Konsentrasi

Di tab penjelasan ada ekspander **⚖️ Konsentrasi**. Klasemen menunjukkan siapa yang terbesar, bagian ini menjawab
seberapa besar kendalinya: berapa kategori yang cukup untuk mencapai 80 % dari total (targetnya bisa diganti 50 atau 90 %),
lengkap dengan diagram Pareto dan unduh CSV. Sebarannya dirangkum dengan indeks Herfindahl-Hirschman (HHI), yaitu jumlah
kuadrat pangsa, dari mendekati 0 (tersebar) sampai 10.000 (semuanya milik satu kategori).

Dari terminal:

```bash
python -m src.konsentrasi                                # berkas dan ukuran bawaan
python -m src.konsentrasi data/uk_kontrak.csv pembeli   # menurut jumlah baris
python -m src.konsentrasi data/uk_kontrak.csv --target 50
```

Semua logikanya murni di `src/konsentrasi.py` dan diuji di `tests/test_konsentrasi.py`. Sebutan "tersebar" (di bawah
1.000), "cukup terpusat", dan "terpusat" (1.800 ke atas) mengikuti patokan pedoman merger Amerika Serikat edisi 2023,
jadi untuk data selain pasar anggap sebagai gambaran kasar. Angkanya hanya menggambarkan isi berkas data di repo ini:
kategori yang tidak tercatat tentu tidak ikut terhitung.

## 🏆 Klasemen

Di tab penjelasan ada ekspander **🏆 Klasemen**. Pilih satu berkas data, kolom kategorinya (misalnya negara atau
provinsi), dan ukurannya: total, rata-rata, atau maksimum satu kolom angka, atau sekadar jumlah baris. Kategori lalu
diurutkan dari yang terbesar (atau terkecil) dalam grafik batang dan tabel, lengkap dengan pangsanya terhadap total;
kategori di luar daftar dilipat menjadi satu baris supaya totalnya tetap utuh.
Bawaannya `penerima` menurut total `nilai_usd` pada `as_kontrak.csv`, sepuluh teratas.

Dari terminal:

```bash
python -m src.klasemen                       # berkas contoh, kategori dan ukuran bawaan, 10 teratas
python -m src.klasemen data/as_kontrak.csv penerima "jumlah baris" - 5 terbawah
```

Semua logikanya murni di `src/klasemen.py` dan diuji di `tests/test_klasemen.py`. Kolom kategori dikenali dari isinya
(teks dengan 2–500 nilai berbeda; tautan, pengenal, dan keterangan panjang dilewati), peringkat memakai aturan
kompetisi (nilai sama berbagi posisi dan posisi berikutnya dilompati), dan baris tanpa kategori dihitung lalu
dilaporkan, bukan dibuang diam-diam.

## 📈 Tren per periode

Di tab penjelasan ada ekspander **📈 Tren per periode**. Membandingkan dua periode bisa menyesatkan kalau salah satunya
kebetulan ekstrem, jadi bagian ini menampilkan seluruh perjalanannya: total, rata-rata, atau jumlah baris untuk setiap
tahun, bulan, minggu, hari, atau jam, lengkap dengan rata-rata bergerak dan unduh CSV. Datanya bisa dipersempit ke satu
kelompok saja. Bawaannya total `nilai_usd` per tahun pada `as_transaksi.csv`.

Dari terminal:

```bash
python -m src.tren_periode                     # berkas dan ukuran bawaan
python -m src.tren_periode data/as_transaksi.csv tanggal --ukuran "jumlah baris" --jendela 5
python -m src.tren_periode data/as_transaksi.csv --hanya "penerima=PALANTIR TECHNOLOGIES INC."
```

Semua logikanya murni di `src/tren_periode.py` dan diuji di `tests/test_tren_periode.py`. Periode tanpa baris tetap
ditampilkan: nilainya 0 untuk total dan jumlah baris, kosong untuk rata-rata. Kalau data periode terakhir belum sampai
ujung periodenya, periode itu digambar pucat dan tidak ikut dibandingkan, supaya tahun yang baru berjalan tidak terbaca
sebagai penurunan. Untuk kolom yang hanya berisi tahun, penuh tidaknya tahun terakhir tidak bisa diketahui dari datanya.

## 📆 Bandingkan dua periode

Di tab penjelasan ada ekspander **📆 Bandingkan dua periode**. Pilih satu berkas data, kolom waktunya, dan satuan
periode (tahun, bulan, minggu, hari, atau jam), lalu dua periode ditampilkan berdampingan: jumlah baris serta total
dan rata-rata tiap kolom angka, dengan selisih dan persentase perubahannya. Bawaannya dua periode terakhir yang ada
datanya, misalnya `2025` dan `2026` pada `as_transaksi.csv`.

Dari terminal:

```bash
python -m src.dua_periode                      # berkas contoh, dua periode terakhir
python -m src.dua_periode data/as_transaksi.csv tanggal tahun 2025 2026
```

Semua logikanya murni di `src/dua_periode.py` dan diuji di `tests/test_dua_periode.py`. Kolom waktu dikenali dari
isinya (tanggal ISO, tahun, atau stempel waktu Unix), kolom pengenal seperti id, kode, IMO, dan MMSI serta koordinat
sengaja tidak dijumlahkan, dan periode yang kosong tidak ditawarkan supaya perbandingannya selalu punya isi.

## 🔍 Cari di semua data

Pertanyaan yang paling sering muncul saat membuka folder `data/` adalah "kata ini ada di berkas mana?". Bagian
**🔍 Cari di semua data** di tab penjelasan menjawabnya dengan satu kotak: ketik kata atau angka (minimal 2
karakter), lalu semua berkas CSV dan JSON di `data/` diperiksa sekaligus tanpa peka huruf besar maupun aksen.
Hasilnya berupa tabel berkas yang cocok (jumlah baris cocok, total baris, kolom tempat kata itu muncul) dan
beberapa contoh baris dengan kata kuncinya ditebalkan.

Logikanya ada di `src/pencarian.py` dan bisa dipakai langsung dari Python:

```python
from src import pencarian

for cocokan in pencarian.cari_di_data("Palantir"):
    print(cocokan.berkas, cocokan.baris_cocok, cocokan.nama_kolom)
```

## 🔄 Apa yang berubah sejak cuplikan terakhir

Berkas di `data/` bisa berubah tanpa terasa, apalagi yang diperbarui otomatis. `data/cuplikan_data.json`
menyimpan cuplikan setiap berkas data pada satu titik waktu: jumlah baris, daftar kolom, ukuran, dan sidik
SHA-256 isinya. Bagian **🔄 Apa yang berubah sejak cuplikan terakhir** di tab penjelasan membandingkan data
yang sedang dipakai aplikasi dengan cuplikan itu, lalu menandai berkas yang baru, hilang, bertambah atau
berkurang baris, dan kolom yang berubah.

Setelah data baru diperiksa, perbarui cuplikannya:

```bash
python -m src.cuplikan          # tulis cuplikan baru
python -m src.cuplikan --cek    # hanya tampilkan perbedaan (keluar 1 kalau ada yang berubah)
```

## 🧩 Gabung dua berkas

Data di folder `data/` terpecah ke beberapa berkas yang saling merujuk lewat kode. Bagian **🧩 Gabung dua berkas**
menambahkan kolom dari satu berkas ke berkas lain. Contoh bawaannya melengkapi setiap transaksi dengan nilai total dan
masa berlaku kontraknya. Pasangan kolom yang cocok dicari dari isinya, dan hasilnya bisa diunduh sebagai CSV.

Dari terminal:

```bash
python -m src.gabung_berkas data/as_transaksi.csv data/as_kontrak.csv
python -m src.gabung_berkas data/as_transaksi.csv data/as_kontrak.csv --kunci award_id=award_id --irisan --keluar gabungan.csv
```

Perintah pertama hanya menampilkan ringkasannya:

```text
as_transaksi.csv + as_kontrak.csv lewat id_usaspending = id_usaspending
1.700 dari 1.700 baris mendapat pasangan (100,0 %).
```

Ringkasannya selalu menyebutkan baris yang tidak mendapat pasangan dan baris yang berlipat karena kuncinya berulang,
dua hal yang mudah terlewat saat menggabungkan di spreadsheet. Kunci kosong tidak pernah dianggap cocok. Logikanya ada
di `src/gabung_berkas.py` dan diuji di `tests/test_gabung_berkas.py`.

## 🖨️ Halaman cetak

Mencetak aplikasinya langsung dari peramban ikut membawa menu dan tombol. Bagian **🖨️ Halaman cetak** menyusun satu
berkas data menjadi halaman A4 yang bersih: ringkasan setiap kolom, tabel dengan judul kolom yang berulang di setiap
lembar, dan sumber datanya. Kolom dan jumlah barisnya bisa dipilih, dan kertasnya otomatis mendatar untuk tabel lebar.
Unduh berkas `.html`-nya, buka di peramban, lalu cetak atau simpan sebagai PDF.

Dari terminal:

```bash
python -m src.halaman_cetak data/as_transaksi.csv
python -m src.halaman_cetak data/as_transaksi.csv --kolom "tanggal,award_id,penerima" --baris 50 --keluar cetak.html
```

Kalau hanya sebagian baris atau kolom yang dicetak, halamannya menyebutkan berapa dari keseluruhannya. Logikanya ada di
`src/halaman_cetak.py` dan diuji di `tests/test_halaman_cetak.py`.

## 📗 Ekspor ke Excel

Lebih nyaman mengolah angka di spreadsheet? Bagian **📗 Ekspor ke Excel** di aplikasi menyediakan satu buku kerja
`.xlsx` berisi semua berkas tabel di `data/`: lembar **Daftar isi** di depan (nama lembar, berkas asal, jumlah baris
dan kolom, lengkap dengan tautan ke tiap lembar), lalu satu lembar per berkas dengan baris judul yang dibekukan dan
lebar kolom yang disesuaikan. Isi JSON bersarang ditulis sebagai teks, dan tabel yang melebihi batas baris Excel
dipotong dengan catatan di daftar isi. Isi yang sama selalu menghasilkan berkas yang sama persis.

Buku kerja yang sama bisa dibuat dan diperiksa dari terminal:

```bash
python -m src.ekspor_excel                       # tulis palantir-contracts-semua-tabel.xlsx
python -m src.ekspor_excel --cek palantir-contracts-semua-tabel.xlsx   # cocokkan isi lembar dengan data/ saat ini
```

## 📦 Paket data lengkap

Ingin mengolah ulang angkanya sendiri? Bagian **📦 Paket data lengkap** di aplikasi menyediakan satu ZIP berisi
semua berkas di `data/`, ditambah `docs/KAMUS_DATA.md`, `data/SUMBER_DATA.md`, `CITATION.cff`, dan `LICENSE`.
Di dalamnya ada `BACA_DULU.txt` dan `MANIFEST.csv` yang mencatat jumlah baris, ukuran, dan sidik SHA-256 setiap
berkas. Isi yang sama selalu menghasilkan ZIP yang sama persis, jadi dua unduhan mudah dibandingkan.

Paket yang sama bisa dibuat dan diperiksa dari terminal:

```bash
python -m src.paket_data                     # tulis palantir-contracts-paket-data.zip
python -m src.paket_data --cek palantir-contracts-paket-data.zip   # cocokkan isi ZIP dengan MANIFEST.csv
```

## 📚 Cara mengutip

Kalau angka, grafik, atau kode dari proyek ini kamu pakai di tulisan, presentasi, atau laporan, kutip seperti ini (gaya APA):

> Avalon2222. (2026). Follow the Contracts [Perangkat lunak]. GitHub. https://github.com/Avalon2222/palantir-contracts. Aplikasi web: https://palantir-contracts.streamlit.app.

Versi BibTeX, kutipan untuk setiap sumber data, dan tombol unduh `.bib` ada di aplikasi, bagian **📚 Cara mengutip** (satu tempat dengan glosarium). GitHub juga membaca [`CITATION.cff`](CITATION.cff), jadi tombol **Cite this repository** di sidebar repo langsung memberi format APA dan BibTeX.

Yang paling penting tetap sumber aslinya. Sebutkan juga:

- [USAspending.gov API](https://api.usaspending.gov/), U.S. Department of the Treasury. Lisensi: Domain publik
- [Contracts Finder API](https://www.contractsfinder.service.gov.uk/), UK Cabinet Office. Lisensi: Open Government Licence v3.0
- [Frankfurter API (kurs referensi European Central Bank)](https://www.frankfurter.app/), Frankfurter

## 🔢 Format angka ringkas

Angka besar lebih enak dibaca dalam bentuk ringkas. Modul `src/angka_singkat.py` menyediakan helper kecil
yang bisa dipakai di mana saja:

| Fungsi | Contoh | Hasil |
|---|---|---|
| `singkat(nilai)` | `singkat(2_500_000)` | `2,5 jt` |
| `ribuan(nilai, desimal)` | `ribuan(1234.5, 2)` | `1.234,50` |
| `persen_dari(bagian, total)` | `persen_dari(25, 200)` | `12,5%` |
| `format_tabel(df)` | semua kolom angka | teks siap tampil |

Satuan yang dipakai: `rb` (ribu), `jt` (juta), `M` (miliar), `T` (triliun). Nilai kosong ditampilkan sebagai `–`.
Coba langsung dari terminal:

```bash
python -m src.angka_singkat 1234567
# 1,2 jt	1.234.567
```

## Lisensi

MIT. Lihat [LICENSE](LICENSE).
