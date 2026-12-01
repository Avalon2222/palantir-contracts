"""
src/analisis.py - Hitungan inti dashboard
=========================================
Semua fungsi menerima DataFrame dan mengembalikan DataFrame/angka, tanpa Streamlit.
"""

from __future__ import annotations

import pandas as pd

from src.sektor import URUTAN_SEKTOR

# Nama negara di USAspending -> kode ISO-3 untuk peta dunia.
ISO3 = {
    "UNITED STATES": "USA", "UNITED STATES OF AMERICA": "USA", "USA": "USA",
    "AFGHANISTAN": "AFG", "GERMANY": "DEU", "KOREA, SOUTH": "KOR", "SOUTH KOREA": "KOR", "IRAQ": "IRQ",
    "UNITED KINGDOM": "GBR", "JAPAN": "JPN", "ITALY": "ITA", "BELGIUM": "BEL", "KUWAIT": "KWT", "QATAR": "QAT",
    "BAHRAIN": "BHR", "UKRAINE": "UKR", "POLAND": "POL", "AUSTRALIA": "AUS", "CANADA": "CAN", "ISRAEL": "ISR",
}
NAMA_NEGARA = {"USA": "Amerika Serikat", "AFG": "Afganistan", "DEU": "Jerman", "KOR": "Korea Selatan",
               "IRQ": "Irak", "GBR": "Inggris", "JPN": "Jepang", "ITA": "Italia", "BEL": "Belgia", "KWT": "Kuwait",
               "QAT": "Qatar", "BHR": "Bahrain", "UKR": "Ukraina", "POL": "Polandia", "AUS": "Australia",
               "CAN": "Kanada", "ISR": "Israel"}


# (batas, jumlah desimal, akhiran) dari satuan terkecil ke terbesar
SATUAN = [(1, 0, ""), (1e3, 0, " rb"), (1e6, 1, " jt"), (1e9, 2, " M")]


def format_usd(x: float) -> str:
    """1_234_567_890 -> '$1,23 M' (miliar), 45_600_000 -> '$45,6 jt'. Gaya angka Indonesia."""
    if pd.isna(x) or x in (float("inf"), float("-inf")):
        return "-"  # tanpa ini hasilnya "$nan" atau "$inf M" (mis. rasio dibagi nol)
    tanda = "-" if x < 0 else ""
    x = abs(x)
    i = max((j for j, (batas, _, _) in enumerate(SATUAN) if x >= batas), default=0)
    # Naik satuan kalau pembulatan menghasilkan 1000 (999.999.999 -> "$1,00 M", bukan "$1.000,0 jt").
    while i < len(SATUAN) - 1 and round(x / SATUAN[i][0], SATUAN[i][1]) >= 1000:
        i += 1
    batas, desimal, akhiran = SATUAN[i]
    if round(x / batas, desimal) == 0:
        tanda = ""  # koreksi kecil seperti -0,40 dolar dibulatkan jadi "$0", bukan "-$0"
    teks = f"{x / batas:,.{desimal}f}{akhiran}"
    return tanda + "$" + teks.replace(",", "#").replace(".", ",").replace("#", ".")


def format_gbp(x: float) -> str:
    return format_usd(x).replace("$", "£")


def per_tahun_sektor(trx: pd.DataFrame, kolom_tahun: str = "tahun") -> pd.DataFrame:
    """Tabel panjang: tahun x sektor -> total obligasi (USD). Semua sektor selalu muncul (nilai 0 bila kosong)."""
    if trx.empty:
        return pd.DataFrame(columns=[kolom_tahun, "sektor", "nilai_usd"])
    tabel = trx.pivot_table(index=kolom_tahun, columns="sektor", values="nilai_usd", aggfunc="sum", fill_value=0.0)
    # Sektor di luar URUTAN_SEKTOR ditaruh di belakang, bukan dibuang (total harus tetap sama).
    lain = [s for s in tabel.columns if s not in URUTAN_SEKTOR]
    tabel = tabel.reindex(columns=URUTAN_SEKTOR + lain, fill_value=0.0)
    return tabel.reset_index().melt(id_vars=kolom_tahun, var_name="sektor", value_name="nilai_usd")


def porsi_sektor(trx: pd.DataFrame) -> pd.DataFrame:
    """Total dan persentase per sektor, urut dari terbesar."""
    tot = trx.groupby("sektor", as_index=False)["nilai_usd"].sum()
    # Nilai seri diurutkan menurut nama sektor (mergesort stabil), bukan acak dari quicksort.
    tot = tot[tot["nilai_usd"] > 0].sort_values(["nilai_usd", "sektor"], ascending=[False, True], kind="mergesort")
    tot["persen"] = 100 * tot["nilai_usd"] / tot["nilai_usd"].sum()
    return tot.reset_index(drop=True)


def per_instansi(trx: pd.DataFrame, n: int | None = None) -> pd.DataFrame:
    """Total per sub-instansi (Army, ICE, IRS, ...), dengan tahun pertama dan terakhir dapat kontrak.

    Baris dengan sub-instansi kosong tetap dihitung (dropna=False), supaya persen dan
    konsentrasi tidak diam-diam kehilangan sebagian dana.
    """
    g = trx.groupby(["sektor", "instansi", "sub_instansi", "nama_pendek"], as_index=False, dropna=False).agg(
        nilai_usd=("nilai_usd", "sum"), transaksi=("nilai_usd", "size"),
        kontrak=("award_id", "nunique"), tahun_pertama=("tahun", "min"), tahun_terakhir=("tahun", "max"))
    # Nilai seri diurutkan menurut nama pendek, supaya "instansi teratas" dan grafik tidak acak.
    g = g[g["nilai_usd"] > 0].sort_values(["nilai_usd", "nama_pendek"], ascending=[False, True],
                                          kind="mergesort").reset_index(drop=True)
    g["persen"] = 100 * g["nilai_usd"] / g["nilai_usd"].sum()
    # n=0 berarti nol baris; hanya None yang berarti tanpa batas.
    return g if n is None else g.head(max(n, 0))


def konsentrasi(trx: pd.DataFrame, n: int = 5) -> float:
    """Persentase dana dari n sub-instansi terbesar. Tinggi = Palantir bergantung pada sedikit klien."""
    g = per_instansi(trx)
    # head(-n) menjumlahkan hampir semua instansi; n negatif dianggap nol.
    return float(g["persen"].head(max(n, 0)).sum()) if not g.empty else 0.0


def pertumbuhan(trx: pd.DataFrame, awal: int, akhir: int) -> float | None:
    """Rasio total tahun akhir terhadap tahun awal (2,0 = dua kali lipat). None bila tahun awal nol."""
    per_th = trx.groupby("tahun")["nilai_usd"].sum()
    a, b = per_th.get(awal, 0.0), per_th.get(akhir, 0.0)
    return None if a <= 0 else float(b / a)


def cagr(trx: pd.DataFrame, awal: int, akhir: int) -> float | None:
    """Compound annual growth rate: rata-rata pertumbuhan per tahun antara dua tahun."""
    rasio = pertumbuhan(trx, awal, akhir)
    if rasio is None or akhir <= awal or rasio <= 0:
        return None
    return rasio ** (1 / (akhir - awal)) - 1


def kumulatif(trx: pd.DataFrame) -> pd.DataFrame:
    """Total berjalan per bulan, untuk garis 'sudah berapa banyak sejak awal'."""
    # resample membuang baris bertanggal NaT, jadi totalnya diam-diam lebih kecil dari total_as.
    # Transaksi tanpa tanggal tapi bertahun ditaruh di awal tahunnya; yang tanpa keduanya dilewati.
    tanggal = pd.to_datetime(trx["tanggal"], errors="coerce")
    if "tahun" in trx:
        dari_tahun = pd.to_datetime(pd.to_numeric(trx["tahun"], errors="coerce").astype("Int64").astype("string") + "-01-01",
                                    errors="coerce")
        tanggal = tanggal.fillna(dari_tahun)
    d = trx.assign(tanggal=tanggal).dropna(subset=["tanggal"])
    bulanan = (d.set_index("tanggal")["nilai_usd"].resample("MS").sum().rename("nilai_usd").reset_index())
    bulanan["kumulatif_usd"] = bulanan["nilai_usd"].cumsum()
    return bulanan


def _kunci_negara(negara: pd.Series) -> pd.Series:
    """Nama negara pelaksanaan -> kode ISO-3 bila dikenal, selain itu nama huruf besar. Kosong = AS."""
    # Spasi ganda dirapikan, dan sel berisi spasi saja juga dianggap kosong (= AS), bukan negara "".
    nama = negara.fillna("").astype(str).str.split().str.join(" ").str.upper().replace("", "UNITED STATES")
    # "U.S.", "U.S.A." dan "US" dari suntingan manual dulu jadi negara tersendiri di samping Amerika Serikat.
    nama = nama.replace({"U.S.": "UNITED STATES", "U.S.A.": "UNITED STATES", "US": "UNITED STATES"})
    return nama.map(ISO3).fillna(nama)


def per_negara_bagian(trx: pd.DataFrame) -> pd.DataFrame:
    """Total per negara bagian tempat pekerjaan dilaksanakan (place of performance)."""
    d = trx.dropna(subset=["negara_bagian"]).copy()
    # Kode negara bagian dirapikan: " ca" dan "CA" adalah satu negara bagian, sel kosong dibuang.
    d["negara_bagian"] = d["negara_bagian"].astype(str).str.strip().str.upper()
    d = d[d["negara_bagian"] != ""]
    # Normalisasi sama dengan per_negara: " United States " tetap dihitung sebagai AS.
    d = d[_kunci_negara(d["negara_pelaksanaan"]).eq("USA")]
    g = d.groupby("negara_bagian", as_index=False).agg(nilai_usd=("nilai_usd", "sum"),
                                                      kontrak=("award_id", "nunique"))
    # Nilai seri diurutkan menurut kode negara bagian supaya tabel dan grafik tidak acak.
    g = g[g["nilai_usd"] > 0].sort_values(["nilai_usd", "negara_bagian"], ascending=[False, True], kind="mergesort")
    return g.reset_index(drop=True)


def per_negara(trx: pd.DataFrame, uk: pd.DataFrame | None = None) -> pd.DataFrame:
    """
    Total per negara pelaksanaan. Kontrak AS memakai place of performance; kontrak Inggris dihitung di GBR
    (dikonversi ke USD dengan kurs rata-rata tahunan). Kolom 'sumber' membedakan keduanya.

    Negara yang belum ada di ``ISO3`` tetap tampil dengan namanya sendiri (iso3 kosong), tidak
    ikut dijumlahkan ke Amerika Serikat. Lokasi kosong dianggap Amerika Serikat.
    """
    d = trx.copy()
    d["kunci"] = _kunci_negara(d["negara_pelaksanaan"])
    g = d.groupby("kunci", as_index=False).agg(nilai_usd=("nilai_usd", "sum"), kontrak=("award_id", "nunique"))
    g["iso3"] = g["kunci"].where(g["kunci"].isin(set(ISO3.values())))
    g["nama_asli"] = g["kunci"].str.title()
    g = g.drop(columns="kunci")
    g["sumber"] = "Kontrak federal AS"
    if uk is not None and not uk.empty:
        u = uk[~uk["framework"]]
        g = pd.concat([g, pd.DataFrame([{"iso3": "GBR", "nilai_usd": u["nilai_usd"].sum(), "kontrak": len(u),
                                         "sumber": "Kontrak sektor publik Inggris"}])], ignore_index=True)
    g["negara"] = g["iso3"].map(NAMA_NEGARA).fillna(g["iso3"]).fillna(g["nama_asli"])
    g = g.drop(columns="nama_asli")
    g = g[g["nilai_usd"] > 0].sort_values(["nilai_usd", "negara"], ascending=[False, True], kind="mergesort")
    return g.reset_index(drop=True)


def gabung_as_uk(trx: pd.DataFrame, uk: pd.DataFrame) -> pd.DataFrame:
    """Total tahunan AS (obligasi) dan Inggris (nilai kontrak, USD) berdampingan."""
    a = trx.groupby("tahun", as_index=False)["nilai_usd"].sum().assign(negara="Amerika Serikat")
    u = uk[~uk["framework"]].groupby("tahun", as_index=False)["nilai_usd"].sum().assign(negara="Inggris")
    return pd.concat([a, u], ignore_index=True).sort_values(["tahun", "negara"]).reset_index(drop=True)


def plafon_vs_diikat(idv: pd.DataFrame, termasuk_multi: bool = False) -> pd.DataFrame:
    """
    Kontrak payung: plafon (batas atas) vs dana yang sudah diikat lewat pesanan.
    Kontrak multi-vendor disaring secara bawaan karena plafonnya dibagi dengan banyak perusahaan lain.
    """
    d = idv if termasuk_multi else idv[~idv["multi_vendor"]]
    d = d[d["plafon_usd"] > 0].copy()
    # Dana diikat bisa negatif setelah deobligasi; dulu jadi "terpakai -20%" dan sisa melebihi plafon.
    diikat = d["diikat_usd"].clip(lower=0)
    d["terpakai_persen"] = (100 * diikat / d["plafon_usd"]).clip(upper=999)
    d["sisa_usd"] = (d["plafon_usd"] - diikat).clip(lower=0)
    # Plafon seri (banyak IDV berplafon bulat sama) diurutkan menurut award_id supaya tabel tidak acak.
    return d.sort_values(["plafon_usd", "award_id"], ascending=[False, True], kind="mergesort").reset_index(drop=True)


def kontrak_terbesar(kontrak: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    # mergesort: kontrak bernilai sama tetap dalam urutan aslinya, bukan diacak quicksort.
    urut = kontrak.sort_values("nilai_usd", ascending=False, kind="mergesort")
    return urut.head(max(n, 0)).reset_index(drop=True)


KELAS_UKURAN = [(0, 1e6, "< $1 jt"), (1e6, 1e7, "$1–10 jt"), (1e7, 1e8, "$10–100 jt"), (1e8, float("inf"), "≥ $100 jt")]


def sebaran_ukuran(kontrak: pd.DataFrame) -> pd.DataFrame:
    """Jumlah kontrak dan total dana per kelas ukuran. Menunjukkan apakah dana datang dari sedikit kontrak raksasa
    atau banyak kontrak kecil. Kontrak bernilai nol atau negatif (koreksi) tidak dihitung."""
    nilai = pd.to_numeric(kontrak["nilai_usd"], errors="coerce")
    baris = []
    for bawah, atas, label in KELAS_UKURAN:
        pilih = (nilai > 0) & (nilai >= bawah) & (nilai < atas)
        baris.append({"kelas": label, "kontrak": int(pilih.sum()), "nilai_usd": float(nilai[pilih].sum())})
    hasil = pd.DataFrame(baris)
    total = hasil["nilai_usd"].sum()
    hasil["persen_dana"] = hasil["nilai_usd"] / total * 100 if total > 0 else 0.0
    return hasil


def segera_berakhir(kontrak: pd.DataFrame, acuan: pd.Timestamp, hari: int = 365) -> pd.DataFrame:
    """Kontrak yang masa berlakunya habis dalam `hari` ke depan dari tanggal acuan, yang paling dekat di atas.

    Kontrak seperti ini biasanya sedang menuju perpanjangan atau tender ulang, jadi menarik dipantau.
    """
    selesai = pd.to_datetime(kontrak["selesai"], errors="coerce")
    acuan = pd.Timestamp(acuan).normalize()
    batas = acuan + pd.Timedelta(days=max(hari, 0))
    hasil = kontrak[(selesai >= acuan) & (selesai <= batas)].copy()
    hasil["sisa_hari"] = (pd.to_datetime(hasil["selesai"]) - acuan).dt.days
    return hasil.sort_values(["sisa_hari", "nilai_usd"], ascending=[True, False], kind="mergesort").reset_index(drop=True)


def cari(df: pd.DataFrame, kata: str, kolom: list[str]) -> pd.DataFrame:
    """Pencarian teks sederhana (tidak peka huruf besar) di beberapa kolom sekaligus."""
    # Spasi ganda (di kata kunci atau di deskripsi kontrak) dirapikan jadi satu, supaya "army  vantage"
    # tetap menemukan "Army Vantage".
    kata = " ".join((kata or "").split())
    if not kata:
        return df
    if df.empty:
        return df
    # Kolom yang tidak ada di tabel (mis. tabel Inggris tanpa kolom deskripsi_psc) dilewati; dulu
    # satu nama kolom yang tidak cocok menggagalkan pencarian dengan KeyError.
    kolom = [k for k in kolom if k in df.columns]
    if not kolom:
        return df.iloc[0:0]
    gabungan = df[kolom].fillna("").astype(str).agg(" ".join, axis=1).str.split().str.join(" ")
    return df[gabungan.str.contains(kata, case=False, regex=False)]


def temuan_utama(trx: pd.DataFrame, uk: pd.DataFrame, idv: pd.DataFrame) -> dict:
    """Angka-angka kunci untuk kartu ringkasan dan README."""
    porsi = porsi_sektor(trx).set_index("sektor")["persen"]
    per_th = trx.groupby("tahun")["nilai_usd"].sum()
    total = float(per_th.sum())
    # Hasil filter bisa kosong; jangan sampai int(NaN) atau bagi nol membuat dashboard crash.
    th_akhir = int(trx["tahun"].max()) if not per_th.empty else None
    dua_th = per_th.loc[[t for t in per_th.index if t >= th_akhir - 1]].sum() if th_akhir is not None else 0.0
    instansi = per_instansi(trx)
    plafon = plafon_vs_diikat(idv)
    ada_rekor = not per_th.empty and per_th.max() > 0
    return {
        "total_as": float(trx["nilai_usd"].sum()),
        "total_uk_gbp": float(uk.loc[~uk["framework"], "nilai_gbp"].sum()),
        "jumlah_kontrak_as": int(trx["award_id"].nunique()),
        "jumlah_kontrak_uk": int((~uk["framework"]).sum()),
        "jumlah_instansi": int(instansi["sub_instansi"].nunique()),
        "persen_militer": float(porsi.get("Militer & pertahanan", 0.0)),
        "persen_dua_tahun_terakhir": float(100 * dua_th / total) if total > 0 else 0.0,
        # Kalau semua tahun nol atau negatif (hanya koreksi obligasi), tidak ada tahun yang pantas disebut rekor.
        "tahun_rekor": int(per_th.idxmax()) if ada_rekor else None,
        # Nilai ikut kosong (0) kalau tidak ada tahun rekor; dulu tampil "- dengan -$3".
        "nilai_rekor": float(per_th.max()) if ada_rekor else 0.0,
        "instansi_teratas": instansi.iloc[0]["nama_pendek"] if not instansi.empty else "-",
        "persen_instansi_teratas": float(instansi.iloc[0]["persen"]) if not instansi.empty else 0.0,
        "konsentrasi_top5": konsentrasi(trx, 5),
        "plafon_aktif": float(plafon["plafon_usd"].sum()),
    }


def klien_baru_per_tahun(trx: pd.DataFrame) -> pd.DataFrame:
    """Berapa sub-instansi yang pertama kali mendapat dana dari Palantir di tiap tahun, dan siapa saja.

    Tahun pertama dihitung dari transaksi bernilai positif; instansi yang hanya punya koreksi (nilai negatif)
    belum dianggap klien. Tahun tanpa klien baru tetap muncul dengan 0.
    """
    kolom = ["tahun", "klien_baru", "nama"]
    d = trx[(trx["nilai_usd"] > 0) & trx["tahun"].notna()]
    if d.empty:
        return pd.DataFrame(columns=kolom)
    nama = d["nama_pendek"].fillna("(?)")
    pertama = d.assign(nama_pendek=nama).groupby("nama_pendek")["tahun"].min().astype(int)
    semua = range(int(d["tahun"].min()), int(d["tahun"].max()) + 1)
    baris = []
    for t in semua:
        daftar = sorted(pertama[pertama == t].index)
        baris.append({"tahun": t, "klien_baru": len(daftar), "nama": ", ".join(daftar)})
    return pd.DataFrame(baris, columns=kolom)


def durasi_per_sektor(kontrak: pd.DataFrame) -> pd.DataFrame:
    """Lama kontrak (tahun, dari mulai sampai selesai) per sektor: jumlah kontrak, median, dan yang terpanjang.

    Kontrak tanpa tanggal mulai/selesai, atau yang selesainya sebelum mulai (data rusak), dilewati.
    Diurutkan dari median terpanjang; seri menurut nama sektor.
    """
    kolom = ["sektor", "kontrak", "median_tahun", "terpanjang_tahun"]
    mulai = pd.to_datetime(kontrak["mulai"], errors="coerce")
    selesai = pd.to_datetime(kontrak["selesai"], errors="coerce")
    tahun = (selesai - mulai).dt.days / 365.25
    d = kontrak.assign(durasi=tahun)[tahun >= 0]
    if d.empty:
        return pd.DataFrame(columns=kolom)
    g = d.groupby("sektor").agg(kontrak=("durasi", "size"), median_tahun=("durasi", "median"),
                                terpanjang_tahun=("durasi", "max")).reset_index()
    g[["median_tahun", "terpanjang_tahun"]] = g[["median_tahun", "terpanjang_tahun"]].round(1)
    return g.sort_values(["median_tahun", "sektor"], ascending=[False, True], kind="mergesort").reset_index(drop=True)[kolom]


def bandingkan_instansi(trx: pd.DataFrame, instansi: list[str]) -> pd.DataFrame:
    """Dana per tahun untuk beberapa instansi (nama pendek) berdampingan, dalam bentuk panjang untuk grafik garis.

    Semua tahun dari data yang diberikan muncul untuk tiap instansi (0 bila tidak ada transaksi), supaya garisnya
    tidak melompati tahun kosong. Nama yang tidak ada di data ditolak.
    """
    kolom = ["tahun", "nama_pendek", "nilai_usd"]
    asing = [n for n in instansi if n not in set(trx["nama_pendek"].dropna())]
    if asing:
        raise ValueError(f"Instansi tidak ada di data: {', '.join(asing)}")
    if trx.empty or not instansi:
        return pd.DataFrame(columns=kolom)
    semua = range(int(trx["tahun"].min()), int(trx["tahun"].max()) + 1)
    d = trx[trx["nama_pendek"].isin(instansi)]
    tabel = d.pivot_table(index="tahun", columns="nama_pendek", values="nilai_usd", aggfunc="sum", fill_value=0.0)
    tabel = tabel.reindex(index=semua, columns=list(dict.fromkeys(instansi)), fill_value=0.0)
    return tabel.rename_axis("tahun").reset_index().melt(id_vars="tahun", var_name="nama_pendek", value_name="nilai_usd")[kolom]
