# 📒 Kamus data · Follow the Contracts

Dibuat otomatis dari isi folder `data/` pada 11 Des 2026 20:06 WIB dengan `python -m src.kamus_data`. 6 berkas data, 72 kolom, 2.220 baris. Jenis kolom: 3 angka bulat, 9 angka desimal, 10 tanggal, 1 boolean, 21 kategori, 28 teks.

| Berkas | Baris | Kolom | Jenis kolom |
|---|---:|---:|---|
| `as_idv.csv` | 37 | 13 | 1 angka bulat, 2 angka desimal, 2 tanggal, 5 kategori, 3 teks |
| `as_kontrak.csv` | 447 | 15 | 2 angka desimal, 2 tanggal, 6 kategori, 5 teks |
| `as_transaksi.csv` | 1.681 | 18 | 1 angka bulat, 1 angka desimal, 1 tanggal, 6 kategori, 9 teks |
| `kurs_gbp_usd.csv` | 13 | 2 | 1 angka bulat, 1 angka desimal |
| `momen_penting.csv` | 12 | 6 | 1 tanggal, 2 kategori, 3 teks |
| `uk_kontrak.csv` | 30 | 18 | 3 angka desimal, 4 tanggal, 1 boolean, 2 kategori, 8 teks |

## `as_idv.csv`

37 baris · 13 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `award_id` | teks | 37 | 37 |  |  | HQ085926DE464 · FA865624DB001 · W519TC25D0039 |
| `penerima` | kategori | 37 | 2 |  |  | PALANTIR TECHNOLOGIES INC. · PALANTIR USG INC |
| `instansi` | kategori | 37 | 9 |  |  | Department of Defense · Department of Health and Human Services · Department of Justice |
| `sub_instansi` | kategori | 37 | 18 |  |  | Department of the Army · National Institutes of Health · Department of the Air Force |
| `mulai` | tanggal | 37 | 37 | 2007-11-14 | 2026-09-30 | 2025-12-29 · 2024-01-12 · 2025-07-31 |
| `batas_pesan` | tanggal | 37 | 36 | 2013-09-08 | 2035-12-28 | 2035-12-28 · 2031-09-09 · 2035-07-31 |
| `deskripsi` | teks | 37 | 36 |  |  | THE CONTRACTOR SHALL PROVIDE ALL NECESS… · SECOND ON-RAMP FOR EGLIN WIDE AGILE ACQ… · CONSOLIDATED ENTERPRISE AGREEMENT FOR P… |
| `jenis` | kategori | 37 | 6 |  |  | INDEFINITE DELIVERY / INDEFINITE QUANTI… · BPA · FSS |
| `id_usaspending` | teks | 37 | 37 |  |  | CONT_IDV_HQ085926DE464_9700 · CONT_IDV_FA865624DB001_9700 · CONT_IDV_W519TC25D0039_9700 |
| `plafon_usd` | angka desimal | 37 | 34 | 0 | 151000000000 | 151000000000 · 46000000000 · 10000000000 |
| `diikat_usd` | angka desimal | 37 | 36 | 0 | 1.522e+09 | 500 · 1000 · 1.522e+09 |
| `jumlah_pesanan` | angka bulat | 37 | 19 | 0 | 158 | 1 · 47 · 2 |
| `tipe_award` | kategori | 37 | 2 |  |  | SINGLE AWARD · MULTIPLE AWARD |

## `as_kontrak.csv`

447 baris · 15 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `award_id` | teks | 447 | 424 |  |  | W9128Z26FA001 · W911QX24F0053 · H9222216C0078 |
| `penerima` | kategori | 447 | 3 |  |  | PALANTIR TECHNOLOGIES INC. · PALANTIR USG INC · PALANTIR USA INC. |
| `nilai_usd` | angka desimal | 447 | 398 | 0 | 7.43e+08 | 7.43e+08 · 2.927e+08 · 2.76e+08 |
| `dibayar_usd` | angka desimal | 233 (52.1%) | 131 | 0 | 1.491e+08 | 0 · 1.719e+06 · 6400000 |
| `instansi` | kategori | 447 | 18 |  |  | Department of Defense · Department of Health and Human Services · Department of Justice |
| `sub_instansi` | teks | 447 | 44 |  |  | Department of the Army · U.S. Special Operations Command · Department of the Air Force |
| `mulai` | tanggal | 447 | 355 | 2008-07-03 | 2026-11-06 | 2025-10-15 · 2024-06-18 · 2016-05-24 |
| `selesai` | tanggal | 447 | 354 | 2009-09-02 | 2035-12-28 | 2029-05-31 · 2026-05-31 · 2021-05-25 |
| `deskripsi` | teks | 447 | 415 |  |  | CDAO MSS TASK ORDER OFF OF CONTRACT W51… · TASK ORDER #1 FOR MAVEN SMART SYSTEM -… · PALANTIR GOTHAM MONTHLY TERM LICENSES |
| `jenis` | kategori | 447 | 6 |  |  | DELIVERY ORDER · BPA CALL · PURCHASE ORDER |
| `negara_bagian` | kategori | 439 (98.2%) | 13 |  |  | CA · CO · DC |
| `kode_negara` | kategori | 447 | 5 |  |  | USA · DEU · KOR |
| `deskripsi_psc` | teks | 447 | 60 |  |  | IT AND TELECOM - IT MANAGEMENT TOOLS/PR… · NATIONAL DEFENSE R&D SVCS; DEFENSE-RELA… · INFORMATION TECHNOLOGY SOFTWARE |
| `deskripsi_naics` | kategori | 447 | 12 |  |  | SOFTWARE PUBLISHERS · CUSTOM COMPUTER PROGRAMMING SERVICES · RESEARCH AND DEVELOPMENT IN THE PHYSICA… |
| `id_usaspending` | teks | 447 | 447 |  |  | CONT_AWD_W9128Z26FA001_9700_W519TC25D00… · CONT_AWD_W911QX24F0053_9700_W911QX24D00… · CONT_AWD_H9222216C0078_9700_-NONE-_-NON… |

## `as_transaksi.csv`

1.681 baris · 18 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `tanggal` | tanggal | 1.681 | 1.160 | 2008-07-07 | 2026-12-03 | 2008-07-07 · 2009-05-19 · 2009-07-09 |
| `award_id` | teks | 1.681 | 424 |  |  | N0024408C0025 · H9222209F0093 · HC102109F2009 |
| `penerima` | kategori | 1.681 | 3 |  |  | PALANTIR TECHNOLOGIES INC. · PALANTIR USG INC · PALANTIR USA INC. |
| `nilai_usd` | angka desimal | 1.681 | 942 | -3.825e+07 | 2.27e+08 | 119784 · 19911 · 1.239e+06 |
| `instansi` | kategori | 1.681 | 18 |  |  | Department of Defense · Department of Justice · Department of Health and Human Services |
| `sub_instansi` | teks | 1.681 | 45 |  |  | Department of the Navy · U.S. Special Operations Command · Defense Information Systems Agency |
| `instansi_pendana` | kategori | 1.680 (99.9%) | 19 |  |  | Department of Defense · Department of Justice · Department of Health and Human Services |
| `sub_instansi_pendana` | teks | 1.680 (99.9%) | 52 |  |  | Department of the Navy · U.S. Special Operations Command · Department of Defense |
| `deskripsi` | teks | 1.681 | 924 |  |  | PT-PG-NPS01 · PALANTIR TOOLS · PALANTIR AND RAPTOR LICESNE |
| `modifikasi` | teks | 1.681 | 76 |  |  | 0 · P00001 · 1 |
| `jenis_aksi` | kategori | 1.235 (73.5%) | 13 |  |  | M · C · G |
| `negara_bagian` | kategori | 1.648 (98%) | 13 |  |  | CA · DC · VA |
| `negara_pelaksanaan` | kategori | 1.681 | 6 |  |  | UNITED STATES · AFGHANISTAN · GERMANY |
| `kota_pelaksanaan` | teks | 1.648 (98%) | 45 |  |  | PALO ALTO · HYATTSVILLE · ALEXANDRIA |
| `kode_psc` | teks | 1.681 | 60 |  |  | 7030 · R426 · 7010 |
| `deskripsi_psc` | teks | 1.681 | 69 |  |  | ADP SOFTWARE · COMMUNICATIONS SERVICES · ADPE SYSTEM CONFIGURATION |
| `kode_naics` | angka bulat | 1.681 | 12 | 332993 | 927110 | 511210 · 541199 · 541519 |
| `id_usaspending` | teks | 1.681 | 447 |  |  | CONT_AWD_N0024408C0025_9700_-NONE-_-NON… · CONT_AWD_H9222209F0093_9700_GS35F0086U_… · CONT_AWD_HC102109F2009_9700_GS35F0086U_… |

## `kurs_gbp_usd.csv`

13 baris · 2 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `tahun` | angka bulat | 13 | 13 | 2014 | 2026 | 2014 · 2015 · 2016 |
| `gbp_ke_usd` | angka desimal | 13 | 13 | 1.24 | 1.56 | 1.56 · 1.53 · 1.35 |

## `momen_penting.csv`

12 baris · 6 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `tanggal` | tanggal | 12 | 12 | 2016-10-31 | 2026-03-18 | 2016-10-31 · 2019-03-29 · 2020-09-30 |
| `negara` | kategori | 12 | 2 |  |  | AS · UK |
| `judul` | teks | 12 | 12 |  |  | Palantir menang gugatan melawan US Army · Menang kontrak DCGS-A dari Army · Palantir melantai di NYSE |
| `keterangan` | teks | 12 | 12 |  |  | Pengadilan Federal Claims memerintahkan… · Tiga tahun setelah menggugat, Palantir… · Direct listing dengan kode PLTR. Sejak… |
| `jenis` | kategori | 12 | 4 |  |  | Kontrak besar · Hukum & kebijakan · Kontroversi |
| `sumber` | teks | 12 | 12 |  |  | https://www.bostonglobe.com/business/20… · https://www.defensenews.com/land/2019/0… · https://www.sec.gov/cgi-bin/browse-edga… |

## `uk_kontrak.csv`

30 baris · 18 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `id` | teks | 30 | 30 |  |  | c7318468-7e5e-4162-ae10-e738010d35b8 · 4ed62690-cefb-4dbd-b364-cff788883ea0 · c66036ee-a63e-4452-bafe-2410e9b51587 |
| `id_pengumuman` | teks | 30 | 30 |  |  | WP990 · FLEET/00709 · AGEMCSU/TRANS/20/872 |
| `diumumkan` | tanggal | 30 | 30 | 2015-10-27 | 2026-11-12 | 2015-10-27 · 2018-06-12 · 2020-08-26 |
| `tanggal_award` | tanggal | 30 | 28 | 2015-09-01 | 2026-10-09 | 2015-09-01 · 2018-05-11 · 2020-06-12 |
| `mulai` | tanggal | 30 | 28 | 2015-09-01 | 2026-10-09 | 2015-09-01 · 2018-05-14 · 2020-06-12 |
| `selesai` | tanggal | 30 | 29 | 2017-08-31 | 2031-10-08 | 2017-08-31 · 2020-05-13 · 2020-12-11 |
| `pembeli` | teks | 30 | 19 |  |  | GDS · MINISTRY OF DEFENCE · NHS ARDEN AND GREATER EAST MIDLANDS COM… |
| `judul` | teks | 30 | 30 |  |  | Palantir · Software Licence PT-SOL-LEV2 · Provision of Data Management Platform |
| `deskripsi` | teks | 30 | 30 |  |  | Enterprise Analytical Platform and Inte… · Procurement of Data Science Services Pi… · Purchase of Palantir Foundry Data Manag… |
| `pemasok` | kategori | 30 | 10 |  |  | PALANTIR TECHNOLOGIES UK, LTD. · Palantir Technologies UK Ltd · Palantir Technologies UK, Ltd. |
| `nilai_gbp` | angka desimal | 30 | 28 | 0 | 1200000000 | 734834 · 1666000 · 1500000 |
| `framework` | boolean | 30 | 2 |  |  | False · True |
| `cpv` | teks | 30 | 21 |  |  | IT services: consulting, software devel… · Public security services · Software package and information systems |
| `kode_pos` | teks | 8 (26.7%) | 6 |  |  | SW1H 0EU · DH1 3YG · LS2 7UE |
| `lat` | angka desimal | 30 | 7 | 0 | 55.04 | 0 · 51.5 · 54.78 |
| `lon` | angka desimal | 30 | 7 | -1.55 | 0 | 0 · -0.13 · -1.55 |
| `wilayah` | kategori | 29 (96.7%) | 10 |  |  | North East,North West,Yorkshire and The… · London · South East |
| `url` | teks | 30 | 30 |  |  | https://www.contractsfinder.service.gov… · https://www.contractsfinder.service.gov… · https://www.contractsfinder.service.gov… |
