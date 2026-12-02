"""Laporan dan pemeriksaan kualitas data kontrak Palantir.

Fungsi murni (tanpa Streamlit) supaya mudah diuji: memeriksa kesehatan tabel transaksi AS dan kontrak Inggris,
menyusun laporan Markdown, dan membuat teks ringkas yang siap dibagikan.
"""
from __future__ import annotations

import pandas as pd

from src import analisis
from src.analisis import format_gbp, format_usd
from src.sektor import URUTAN_SEKTOR


def cek_kualitas(trx: pd.DataFrame, uk: pd.DataFrame) -> pd.DataFrame:
    """Pemeriksaan kualitas transaksi AS dan kontrak Inggris: kolom pemeriksaan, nilai, status ("ok" / "perhatian")."""
    baris: list[tuple[str, str, str]] = []

    def catat(nama: str, nilai: int | float | str, bermasalah: bool) -> None:
        baris.append((nama, str(nilai), "perhatian" if bermasalah else "ok"))

    catat("Transaksi AS", len(trx), len(trx) == 0)
    if not trx.empty:
        tanpa_award = int(trx["award_id"].fillna("").astype(str).str.strip().eq("").sum())
        catat("Transaksi tanpa award_id", tanpa_award, tanpa_award > 0)
        tanggal = pd.to_datetime(trx["tanggal"], errors="coerce")
        tanggal_kosong = int(tanggal.isna().sum())
        catat("Tanggal transaksi kosong", tanggal_kosong, tanggal_kosong > 0)
        tahun = pd.to_numeric(trx["tahun"], errors="coerce")
        tahun_beda = int((tanggal.notna() & (tanggal.dt.year != tahun)).sum())
        catat("Tahun tidak cocok dengan tanggal", tahun_beda, tahun_beda > 0)
        nilai = pd.to_numeric(trx["nilai_usd"], errors="coerce")
        nilai_kosong = int(nilai.isna().sum())
        catat("Nilai USD kosong", nilai_kosong, nilai_kosong > 0)
        negatif = int((nilai < 0).sum())
        catat("Transaksi bernilai negatif (de-obligasi)", f"{negatif} ({negatif / len(trx) * 100:.0f}%)", negatif / len(trx) > 0.2)
        if "sektor" in trx.columns:
            sektor_asing = int((~trx["sektor"].isin(URUTAN_SEKTOR)).sum())
            catat("Sektor di luar daftar", sektor_asing, sektor_asing > 0)
        tanpa_negara_bagian = int(trx["negara_bagian"].fillna("").astype(str).str.strip().eq("").sum())
        catat("Tanpa negara bagian", f"{tanpa_negara_bagian} ({tanpa_negara_bagian / len(trx) * 100:.0f}%)", tanpa_negara_bagian / len(trx) > 0.3)

    catat("Kontrak Inggris", len(uk), len(uk) == 0)
    if not uk.empty:
        gbp = pd.to_numeric(uk["nilai_gbp"], errors="coerce")
        gbp_aneh = int((gbp.isna() | (gbp <= 0)).sum())
        catat("Kontrak Inggris tanpa nilai", gbp_aneh, gbp_aneh > 0)
        if "tahun" in uk.columns:
            tahun_uk = pd.to_numeric(uk["tahun"], errors="coerce")
            tahun_kosong = int(tahun_uk.isna().sum())
            catat("Kontrak Inggris tanpa tahun", tahun_kosong, tahun_kosong > 0)

    return pd.DataFrame(baris, columns=["pemeriksaan", "nilai", "status"])


def laporan_markdown(trx: pd.DataFrame, uk: pd.DataFrame, idv: pd.DataFrame, rentang: tuple[int, int], n_teratas: int = 5) -> str:
    """Laporan Markdown: angka utama, porsi sektor, instansi teratas, dan kontrak Inggris."""
    baris = [f"# Palantir Contracts: kontrak pemerintah AS dan Inggris {rentang[0]}–{rentang[1]}", ""]
    if trx.empty and uk.empty:
        baris.append("_Tidak ada kontrak yang cocok dengan filter._")
        return "\n".join(baris)
    T = analisis.temuan_utama(trx, uk, idv)
    baris += [
        f"- Obligasi federal AS: **{format_usd(T['total_as'])}** dari **{T['jumlah_kontrak_as']:,}** kontrak di **{T['jumlah_instansi']}** sub-instansi",
        f"- Porsi militer & pertahanan: **{T['persen_militer']:.0f}%**; dua tahun terakhir: **{T['persen_dua_tahun_terakhir']:.0f}%** dari total",
        f"- Instansi teratas: **{T['instansi_teratas']}** ({T['persen_instansi_teratas']:.0f}%); konsentrasi 5 teratas **{T['konsentrasi_top5']:.0f}%**",
        f"- Kontrak Inggris (non-framework): **{T['jumlah_kontrak_uk']:,}** senilai **{format_gbp(T['total_uk_gbp'])}**",
    ]
    if T["tahun_rekor"] is not None:
        baris.append(f"- Tahun rekor AS: **{T['tahun_rekor']}** ({format_usd(T['nilai_rekor'])})")
    if not trx.empty:
        porsi = analisis.porsi_sektor(trx)
        baris += ["", "## Porsi sektor (AS)", "", "| Sektor | Obligasi | Porsi |", "|---|---|---|"]
        baris += [f"| {p.sektor} | {format_usd(p.nilai_usd)} | {p.persen:.0f}% |" for p in porsi.itertuples()]
        instansi = analisis.per_instansi(trx).head(n_teratas)
        baris += ["", "## Instansi teratas (AS)", "", "| Instansi | Sektor | Obligasi |", "|---|---|---|"]
        baris += [f"| {i.nama_pendek} | {i.sektor} | {format_usd(i.nilai_usd)} |" for i in instansi.itertuples()]
    if not uk.empty and "pembeli" in uk.columns:
        pembeli = uk[~uk["framework"]].groupby("pembeli")["nilai_gbp"].sum().sort_values(ascending=False, kind="mergesort").head(n_teratas)
        baris += ["", "## Pembeli teratas (Inggris)", "", "| Pembeli | Nilai |", "|---|---|"]
        baris += [f"| {nama} | {format_gbp(v)} |" for nama, v in pembeli.items()]
    baris += ["", "_Sumber: USAspending.gov dan Contracts Finder; diolah di Palantir Contracts._"]
    return "\n".join(baris)


def teks_bagikan(trx: pd.DataFrame, uk: pd.DataFrame, idv: pd.DataFrame, rentang: tuple[int, int], batas: int = 280) -> str:
    """Satu paragraf pendek (maks. `batas` karakter) yang merangkum filter saat ini, siap ditempel ke media sosial."""
    if trx.empty and uk.empty:
        return f"Palantir Contracts {rentang[0]}–{rentang[1]}: tidak ada kontrak yang cocok dengan filter."
    T = analisis.temuan_utama(trx, uk, idv)
    teks = (
        f"Palantir Contracts {rentang[0]}–{rentang[1]}: pemerintah AS mengikat {format_usd(T['total_as'])} ke Palantir lewat "
        f"{T['jumlah_kontrak_as']:,} kontrak, {T['persen_militer']:.0f}% untuk militer & pertahanan. Instansi teratas {T['instansi_teratas']}. "
        f"Inggris: {T['jumlah_kontrak_uk']} kontrak, {format_gbp(T['total_uk_gbp'])}. #Palantir #OpenData"
    )
    if len(teks) > batas:
        teks = teks[: batas - 1].rstrip() + "…"
    return teks
