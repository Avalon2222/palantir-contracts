"""Glosarium istilah kontrak pemerintah.

APA: daftar istilah yang sering muncul di aplikasi beserta penjelasan singkatnya, plus pencarian yang
tidak peka huruf besar dan aksen. MENGAPA: banyak singkatan teknis di grafik dan tabel; pembaca baru
bisa langsung mencari artinya tanpa meninggalkan aplikasi.
"""
from __future__ import annotations

import unicodedata
from collections.abc import Mapping

GLOSARIUM: dict[str, str] = {
    'USAspending': (
        'Situs resmi pemerintah AS yang mencatat semua kontrak dan hibah federal.'
    ),
    'Contracts Finder': (
        'Portal pengadaan pemerintah Inggris; sumber kontrak UK di aplikasi ini.'
    ),
    'Obligasi': (
        'Dana yang sudah diikat secara hukum untuk dibayar dalam sebuah kontrak.'
    ),
    'Deobligasi': (
        'Pengurangan dana yang sudah diikat, sehingga nilainya bisa negatif di satu tahun.'
    ),
    'Kontrak payung (IDV)': (
        'Indefinite Delivery Vehicle: kontrak induk dengan batas atas, isinya dipesan bertahap lewat task order.'
    ),
    'Plafon': (
        'Batas atas nilai kontrak payung; bukan uang yang sudah dibayar.'
    ),
    'Task order': (
        'Pesanan konkret di bawah kontrak payung.'
    ),
    'Tahun fiskal AS': (
        'Tahun anggaran federal yang berjalan 1 Oktober sampai 30 September.'
    ),
    'Instansi': (
        'Lembaga pemerintah pemberi kontrak, misalnya Angkatan Darat AS atau NHS England.'
    ),
    'Sektor': (
        'Kelompok instansi menurut bidangnya, misalnya militer, intelijen, kesehatan.'
    ),
    'Multi-vendor': (
        'Kontrak payung yang dimenangkan banyak perusahaan sekaligus, sehingga plafonnya dibagi.'
    ),
}


def normalkan(teks: str) -> str:
    """Huruf kecil, tanpa aksen, spasi dirapikan: "  Café " -> "cafe"."""
    teks = unicodedata.normalize("NFKD", str(teks or ""))
    teks = "".join(c for c in teks if not unicodedata.combining(c))
    return " ".join(teks.casefold().split())


def cari_istilah(kueri: str, glosarium: Mapping[str, str] | None = None) -> list[tuple[str, str]]:
    """Istilah yang cocok dengan kueri, sebagai daftar (istilah, penjelasan).

    Cocok di nama istilah didahulukan, lalu cocok di penjelasan; masing-masing urut abjad.
    Kueri kosong mengembalikan seluruh glosarium dalam urutan abjad.
    """
    glosarium = GLOSARIUM if glosarium is None else glosarium
    urut = sorted(glosarium.items(), key=lambda kv: normalkan(kv[0]))
    k = normalkan(kueri)
    if not k:
        return urut
    di_nama = [kv for kv in urut if k in normalkan(kv[0])]
    di_arti = [kv for kv in urut if k not in normalkan(kv[0]) and k in normalkan(kv[1])]
    return di_nama + di_arti
