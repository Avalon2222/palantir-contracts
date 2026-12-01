"""Tes tambahan untuk src/analisis.py: konsentrasi klien, kumulatif bulanan, kontrak terbesar, dan pencarian."""

import pandas as pd
import pytest

from src import analisis


def _trx():
    return pd.DataFrame({
        "tanggal": pd.to_datetime(["2024-01-05", "2024-01-20", "2024-03-02", "2024-03-30"]),
        "tahun": [2024, 2024, 2024, 2024],
        "award_id": ["A", "A", "B", "C"],
        "nilai_usd": [100.0, 50.0, 30.0, -10.0],
        "sektor": ["Militer", "Militer", "Imigrasi", "Kesehatan"],
        "instansi": ["DoD", "DoD", "DHS", "HHS"],
        "sub_instansi": ["Army", "Army", "ICE", "CDC"],
        "nama_pendek": ["Army", "Army", "ICE", "CDC"],
    })


def test_per_instansi_buang_total_negatif_dan_persen_100():
    g = analisis.per_instansi(_trx())
    assert g["sub_instansi"].tolist() == ["Army", "ICE"]          # CDC totalnya negatif (koreksi), tidak ditampilkan
    assert g.loc[0, "transaksi"] == 2 and g.loc[0, "kontrak"] == 1
    assert abs(g["persen"].sum() - 100) < 1e-9


def test_konsentrasi_satu_klien_dan_kosong():
    assert abs(analisis.konsentrasi(_trx(), n=1) - 150 / 180 * 100) < 1e-9
    assert analisis.konsentrasi(_trx().iloc[0:0]) == 0.0


def test_kumulatif_isi_bulan_kosong_dengan_nol():
    k = analisis.kumulatif(_trx())
    assert k["tanggal"].dt.month.tolist() == [1, 2, 3]
    assert k["nilai_usd"].tolist() == [150.0, 0.0, 20.0]
    assert k["kumulatif_usd"].tolist() == [150.0, 150.0, 170.0]


def test_kontrak_terbesar_urut_dan_dibatasi():
    k = pd.DataFrame({"award_id": list("abcd"), "nilai_usd": [5.0, 50.0, 1.0, 20.0]})
    assert analisis.kontrak_terbesar(k, n=2)["award_id"].tolist() == ["b", "d"]


def test_cari_tidak_peka_huruf_dan_aman_dari_regex():
    df = pd.DataFrame({"judul": ["Gotham (Army)", "Foundry NHS", None], "instansi": ["DoD", "UK", "C++ team"]})
    assert analisis.cari(df, "army", ["judul", "instansi"]).index.tolist() == [0]
    assert analisis.cari(df, "c++", ["judul", "instansi"]).index.tolist() == [2]   # bukan dibaca sebagai regex
    assert len(analisis.cari(df, "   ", ["judul"])) == 3


def test_format_gbp_pakai_simbol_pound():
    assert analisis.format_gbp(1_500_000) == "£1,5 jt"
    assert analisis.format_gbp(2.3e9) == "£2,30 M"


def test_per_instansi_tidak_membuang_sub_instansi_kosong():
    trx = pd.DataFrame({
        "sektor": ["Militer", "Militer"], "instansi": ["DoD", "DoD"],
        "sub_instansi": ["Army", None], "nama_pendek": ["Army", None],
        "nilai_usd": [10.0, 5.0], "award_id": ["a", "b"], "tahun": [2020, 2021],
    })
    g = analisis.per_instansi(trx)
    assert g["nilai_usd"].sum() == 15.0
    assert g["persen"].iloc[0] == pytest.approx(100 * 10 / 15)


def test_per_negara_lokasi_spasi_saja_dianggap_as():
    trx = pd.DataFrame({"negara_pelaksanaan": ["", "   ", "UNITED  STATES", None, "Germany"],
                        "nilai_usd": [1.0, 2.0, 3.0, 4.0, 5.0], "award_id": ["a", "b", "c", "d", "e"]})
    hasil = analisis.per_negara(trx).set_index("negara")["nilai_usd"].to_dict()
    assert hasil == {"Amerika Serikat": 10.0, "Jerman": 5.0}


def test_kumulatif_transaksi_tanpa_tanggal_tidak_hilang():
    trx = pd.DataFrame({"tanggal": pd.to_datetime(["2024-01-05", None, "2024-03-01", None]),
                        "tahun": [2024, 2024, 2024, None], "nilai_usd": [1.0, 2.0, 3.0, 4.0]})
    hasil = analisis.kumulatif(trx)
    assert hasil["kumulatif_usd"].iloc[-1] == 6.0   # baris tanpa tanggal dan tahun saja yang dilewati
    assert hasil.loc[hasil["tanggal"] == pd.Timestamp("2024-01-01"), "nilai_usd"].item() == 3.0


def test_cari_spasi_ganda_tetap_ketemu():
    df = pd.DataFrame({"deskripsi": ["Army  Vantage data platform", "Maven Smart System"], "instansi": ["Army", "DoD"]})
    assert analisis.cari(df, "army vantage", ["deskripsi"])["instansi"].tolist() == ["Army"]
    assert analisis.cari(df, "maven   smart", ["deskripsi"])["instansi"].tolist() == ["DoD"]
    assert analisis.cari(df.iloc[0:0], "maven", ["deskripsi"]).empty


def test_per_negara_ejaan_singkat_amerika_ikut_dijumlahkan():
    trx = pd.DataFrame({
        "negara_pelaksanaan": ["UNITED STATES", "U.S.", "U.S.A.", "US", " us ", "USA", "GERMANY"],
        "nilai_usd": [1.0] * 7,
        "award_id": list("abcdefg"),
    })
    hasil = analisis.per_negara(trx).set_index("iso3")["nilai_usd"]
    assert hasil["USA"] == 6.0
    assert hasil["DEU"] == 1.0
    assert len(hasil) == 2


def test_cari_lewati_kolom_yang_tidak_ada():
    df = pd.DataFrame({"award_id": ["A1", "A2"], "deskripsi": ["Army Vantage", "Gotham ICE"]})
    hasil = analisis.cari(df, "vantage", ["deskripsi", "deskripsi_psc"])
    assert hasil["award_id"].tolist() == ["A1"]
    assert analisis.cari(df, "vantage", ["kolom_hantu"]).empty


def test_segera_berakhir_urut_dari_yang_paling_dekat():
    kontrak = pd.DataFrame({
        "award_id": ["A", "B", "C", "D"],
        "nilai_usd": [10.0, 20.0, 30.0, 40.0],
        "selesai": pd.to_datetime(["2026-03-01", "2026-01-15", "2025-12-31", "2027-06-01"]),
    })
    hasil = analisis.segera_berakhir(kontrak, pd.Timestamp("2026-01-01 14:30"), hari=180)
    assert hasil["award_id"].tolist() == ["B", "A"]   # C sudah lewat, D terlalu jauh
    assert hasil["sisa_hari"].tolist() == [14, 59]


def test_sebaran_ukuran_kelas_dan_persen():
    kontrak = pd.DataFrame({"nilai_usd": [5e5, 2e6, 3e6, 5e8, 0.0, -1e6]})
    hasil = analisis.sebaran_ukuran(kontrak).set_index("kelas")
    assert hasil["kontrak"].tolist() == [1, 2, 0, 1]      # nol dan negatif tidak dihitung
    assert hasil.loc["$1–10 jt", "nilai_usd"] == 5e6
    assert hasil["persen_dana"].sum() == pytest.approx(100)


def test_klien_baru_per_tahun_abaikan_koreksi_dan_isi_tahun_kosong():
    trx = pd.DataFrame({
        "tahun": [2020, 2020, 2022, 2022, 2022, 2023],
        "nilai_usd": [10.0, 5.0, 7.0, 3.0, -2.0, 4.0],
        "nama_pendek": ["Army", "Army", "ICE", "Army", "CDC", "CDC"],
    })
    k = analisis.klien_baru_per_tahun(trx)
    assert k["tahun"].tolist() == [2020, 2021, 2022, 2023]
    assert k["klien_baru"].tolist() == [1, 0, 1, 1]             # CDC baru dihitung saat ada dana positif (2023)
    assert k.loc[2, "nama"] == "ICE" and k.loc[1, "nama"] == ""
    assert analisis.klien_baru_per_tahun(trx.iloc[0:0]).empty


def test_durasi_per_sektor_lewati_tanggal_rusak():
    kontrak = pd.DataFrame({
        "sektor": ["Militer", "Militer", "Militer", "Imigrasi", "Imigrasi"],
        "mulai": ["2020-01-01", "2020-01-01", "2022-01-01", "2023-01-01", None],
        "selesai": ["2021-01-01", "2025-01-01", "2021-01-01", "2024-07-02", "2025-01-01"],
    })
    d = analisis.durasi_per_sektor(kontrak)
    assert d["sektor"].tolist() == ["Militer", "Imigrasi"]
    militer = d.set_index("sektor").loc["Militer"]
    assert militer["kontrak"] == 2                          # selesai sebelum mulai dilewati
    assert militer["median_tahun"] == 3.0 and militer["terpanjang_tahun"] == 5.0
    assert d.set_index("sektor").loc["Imigrasi", "median_tahun"] == 1.5
    assert analisis.durasi_per_sektor(kontrak.iloc[0:0]).empty


def test_bandingkan_instansi_isi_tahun_kosong_dan_tolak_nama_asing():
    trx = pd.DataFrame({
        "tahun": [2020, 2020, 2022, 2021],
        "nilai_usd": [10.0, 5.0, 7.0, 3.0],
        "nama_pendek": ["Army", "Army", "ICE", "VA"],
    })
    b = analisis.bandingkan_instansi(trx, ["ICE", "Army"])
    assert b["nama_pendek"].tolist() == ["ICE"] * 3 + ["Army"] * 3
    assert b["tahun"].tolist() == [2020, 2021, 2022] * 2
    assert b["nilai_usd"].tolist() == [0.0, 0.0, 7.0, 15.0, 0.0, 0.0]
    with pytest.raises(ValueError, match="FBI"):
        analisis.bandingkan_instansi(trx, ["Army", "FBI"])
    assert analisis.bandingkan_instansi(trx, []).empty
