"""Tes src/laporan.py: cek kualitas, laporan Markdown, teks bagikan."""
import pandas as pd

from src import analisis, laporan
from tests.test_analisis import trx_contoh, uk_contoh


def _idx(hasil: pd.DataFrame) -> pd.DataFrame:
    return hasil.set_index("pemeriksaan")


def _idv():
    return pd.DataFrame({"award_id": ["X1"], "plafon_usd": [1000.0], "diikat_usd": [250.0], "multi_vendor": [False],
                         "sektor": ["Militer & pertahanan"]})


def test_cek_kualitas_contoh():
    hasil = _idx(laporan.cek_kualitas(trx_contoh(), uk_contoh()))
    assert hasil.loc["Transaksi AS", "nilai"] == "6"
    assert hasil.loc["Transaksi tanpa award_id", "status"] == "ok"
    assert hasil.loc["Tahun tidak cocok dengan tanggal", "status"] == "ok"
    assert hasil.loc["Transaksi bernilai negatif (de-obligasi)", "nilai"] == "1 (17%)"
    assert hasil.loc["Tanpa negara bagian", "nilai"] == "1 (17%)" and hasil.loc["Tanpa negara bagian", "status"] == "ok"
    assert hasil.loc["Kontrak Inggris", "nilai"] == "3" and hasil.loc["Kontrak Inggris tanpa nilai", "status"] == "ok"


def test_cek_kualitas_menangkap_masalah():
    trx, uk = trx_contoh(), uk_contoh()
    trx.loc[0, "award_id"] = ""
    trx.loc[1, "tahun"] = 1999
    trx.loc[2, "nilai_usd"] = float("nan")
    trx.loc[3, "sektor"] = "Antariksa"
    uk.loc[0, "nilai_gbp"] = 0.0
    uk.loc[1, "tahun"] = None
    hasil = _idx(laporan.cek_kualitas(trx, uk))
    assert hasil.loc["Transaksi tanpa award_id", "nilai"] == "1"
    assert hasil.loc["Tahun tidak cocok dengan tanggal", "nilai"] == "1"
    assert hasil.loc["Nilai USD kosong", "nilai"] == "1"
    assert hasil.loc["Sektor di luar daftar", "nilai"] == "1"
    assert hasil.loc["Kontrak Inggris tanpa nilai", "nilai"] == "1"
    assert hasil.loc["Kontrak Inggris tanpa tahun", "nilai"] == "1"


def test_cek_kualitas_kosong():
    hasil = _idx(laporan.cek_kualitas(trx_contoh().iloc[0:0], uk_contoh().iloc[0:0]))
    assert list(hasil.index) == ["Transaksi AS", "Kontrak Inggris"] and (hasil["status"] == "perhatian").all()


def test_laporan_markdown_lengkap():
    trx, uk = trx_contoh(), uk_contoh()
    teks = laporan.laporan_markdown(trx, uk, _idv(), (2020, 2022))
    T = analisis.temuan_utama(trx, uk, _idv())
    assert teks.startswith("# Palantir Contracts: kontrak pemerintah AS dan Inggris 2020–2022")
    assert f"Obligasi federal AS: **{analisis.format_usd(T['total_as'])}** dari **4** kontrak" in teks
    assert "Kontrak Inggris (non-framework): **2**" in teks
    assert "## Porsi sektor (AS)" in teks and "| Militer & pertahanan |" in teks
    assert "## Instansi teratas (AS)" in teks


def test_laporan_markdown_kosong():
    teks = laporan.laporan_markdown(trx_contoh().iloc[0:0], uk_contoh().iloc[0:0], _idv(), (2020, 2022))
    assert "Tidak ada kontrak" in teks


def test_teks_bagikan_lengkap_dan_dipotong():
    trx, uk = trx_contoh(), uk_contoh()
    teks = laporan.teks_bagikan(trx, uk, _idv(), (2020, 2022))
    assert teks.startswith("Palantir Contracts 2020–2022: pemerintah AS mengikat ")
    assert "lewat 4 kontrak" in teks and "Inggris: 2 kontrak" in teks
    assert teks.endswith("#Palantir #OpenData") and len(teks) <= 280
    pendek = laporan.teks_bagikan(trx, uk, _idv(), (2020, 2022), batas=40)
    assert len(pendek) <= 40 and pendek.endswith("…")


def test_teks_bagikan_kosong():
    assert "tidak ada kontrak" in laporan.teks_bagikan(trx_contoh().iloc[0:0], uk_contoh().iloc[0:0], _idv(), (2020, 2022))
