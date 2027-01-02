"""
app.py - Follow the Contracts
=============================
Jalankan dengan:   streamlit run app.py

Alur besar file ini (baca dari atas ke bawah):
  1. Import library + konfigurasi halaman
  2. Muat data kontrak AS (USAspending) dan Inggris (Contracts Finder) dari folder data/
  3. Sidebar: rentang tahun, basis tahun, sektor, learning mode
  4. Angka ringkasan di bagian atas
  5. Tab: Peta / Timeline / Per instansi / Plafon vs realisasi / Inggris / Cari kontrak / Data & sumber / Cara kerja

Semua hitungan ada di src/ (bisa diuji dengan pytest); file ini hanya mengatur tampilan.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import (
    aksesibel, analisis, cuplikan, dua_periode, ekspor_excel, gabung_berkas, glosarium, halaman_cetak,
    kamus_data, kesegaran, klasemen, konsentrasi, korelasi, laporan, muat_data, mulai_cepat, paket_data,
    panduan, pencarian, penyaring, sebaran, sektor, sitasi, tabel_silang, tautan, tren_periode,
)
from src.analisis import format_gbp, format_usd
from src.sektor import URUTAN_SEKTOR, WARNA_SEKTOR

# ----------------------------------------------------------------------------
# 0. KONFIGURASI HALAMAN
# ----------------------------------------------------------------------------
st.set_page_config(page_title="Follow the Contracts", page_icon="🔮", layout="wide")

TEMPLATE = "plotly_dark"
WARNA_UTAMA = "#fb923c"
WARNA_AS, WARNA_UK = "#fb923c", "#38bdf8"
DISCLAIMER = (
    "ℹ️ Seluruh angka berasal dari **catatan pengadaan resmi** yang dibuka untuk publik: USAspending.gov (pemerintah "
    "federal AS) dan Contracts Finder (sektor publik Inggris). Kontrak rahasia (mis. badan intelijen) tidak tercatat, "
    "jadi angka di sini adalah **batas bawah**. Proyek edukatif dan portofolio pribadi, tidak berafiliasi dengan "
    "Palantir atau instansi mana pun."
)

st.markdown(
    """
    <style>
    [data-testid="stMetricValue"] {font-size: 1.65rem;}
    .kartu {border:1px solid #262c38; border-left:4px solid #fb923c; border-radius:8px; padding:0.7rem 0.9rem;
            margin-bottom:0.6rem; background:#11151c;}
    .kartu b {color:#fb923c;}
    .kecil {color:#9aa3b2; font-size:0.85rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


def rapikan(fig: go.Figure, tinggi: int = 430) -> go.Figure:
    """Gaya seragam untuk semua grafik Plotly: latar gelap transparan, grid tipis, legenda di atas."""
    fig.update_layout(
        template=TEMPLATE, height=tinggi,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=20, t=90, b=10),
        title=dict(y=0.98, yanchor="top", x=0, xanchor="left", font=dict(size=15)),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title=None),
        font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif"),
        hoverlabel=dict(font_size=13),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#262c38", zeroline=False)
    return fig


def belajar(judul: str, isi: str, kode: str | None = None) -> None:
    """Kotak penjelasan yang hanya muncul saat Learning mode aktif."""
    if not mode_belajar:
        return
    with st.expander(f"🎓 {judul}", expanded=True):
        st.markdown(isi)
        if kode:
            st.code(kode, language="python")


def md(teks: str) -> str:
    """Streamlit membaca $...$ sebagai rumus LaTeX; tanda dolar di teks biasa harus di-escape."""
    return teks.replace("$", "\\$")


def label_juta(nilai: pd.Series) -> pd.Series:
    return (nilai / 1e6).round(1)


# ----------------------------------------------------------------------------
# 1. MUAT DATA
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner="Memuat semua berkas data…")
def muat_tabel_pencarian():
    """Semua berkas tabel di data/ sebagai teks, dimuat sekali untuk kotak 🔍 Cari di semua data."""
    return pencarian.muat_semua()


@st.cache_data(show_spinner="Memuat berkas data berwaktu…")
def muat_tabel_periode():
    """Berkas data yang punya kolom waktu, dimuat sekali untuk 📆 Bandingkan dua periode dan 📈 Tren per periode."""
    return dua_periode.muat_berkas_waktu()

@st.cache_data(show_spinner="Memuat berkas data berkategori…")
def muat_tabel_klasemen():
    """Berkas data yang punya kolom kategori, dimuat sekali untuk 🏆 Klasemen."""
    return klasemen.muat_berkas_kategori()


@st.cache_data(show_spinner="Memuat berkas data untuk disaring…")
def muat_tabel_penyaring():
    """Berkas data yang punya kolom yang bisa disaring, dimuat sekali untuk 🎛️ Saring tabel per kolom."""
    return penyaring.muat_berkas_tabel()

@st.cache_data(show_spinner="Memuat berkas data untuk tabel silang…")
def muat_tabel_silang():
    """Berkas data yang punya minimal dua sumbu kategori, dimuat sekali untuk 🧮 Tabel silang."""
    return tabel_silang.muat_berkas_silang()


@st.cache_data(show_spinner="Memuat berkas data untuk korelasi…")
def muat_tabel_korelasi():
    """Berkas data yang punya pasangan kolom angka, dimuat sekali untuk 🔗 Korelasi dua kolom."""
    return korelasi.muat_berkas_korelasi()


@st.cache_data(show_spinner="Memuat berkas data untuk sebaran…")
def muat_tabel_sebaran():
    """Berkas data yang punya kolom angka, dimuat sekali untuk 📐 Sebaran & pencilan."""
    return sebaran.muat_berkas_sebaran()


@st.cache_data(show_spinner="Menyiapkan paket data…")
def muat_paket_data(tanda: tuple) -> tuple[list, bytes]:
    """Daftar isi + ZIP paket data; dihitung ulang hanya kalau ``paket_data.tanda_isi()`` berubah."""
    isi = paket_data.daftar_isi()
    return isi, paket_data.buat_zip(isi)


@st.cache_data(show_spinner="Memuat berkas data…")
def muat_tabel_cetak(tanda: tuple) -> dict[str, pd.DataFrame]:
    """Semua berkas tabel di data/ untuk 🖨️ Halaman cetak dan 🧩 Gabung; ``tanda`` berubah begitu isi foldernya berubah."""
    return ekspor_excel.muat_tabel_semua()


@st.cache_data(show_spinner="Mencari kolom yang cocok…", max_entries=50)
def saran_kunci_gabung(tanda: tuple, utama: str, pelengkap: str) -> list:
    """Pasangan kolom yang isinya cocok di dua berkas, untuk 🧩 Gabung dua berkas."""
    tabel = muat_tabel_cetak(tanda)
    return gabung_berkas.saran_kunci(tabel[utama], tabel[pelengkap])


@st.cache_data(show_spinner="Menggabungkan berkas…", max_entries=10)
def susun_gabungan(tanda: tuple, utama: str, pelengkap: str, kolom_utama: str, kolom_pelengkap: str, cara: str) -> tuple:
    """Hasil gabungan dua berkas beserta CSV-nya, supaya tidak dihitung ulang di setiap klik."""
    tabel = muat_tabel_cetak(tanda)
    hasil = gabung_berkas.gabung(tabel[utama], tabel[pelengkap], kolom_utama, kolom_pelengkap, cara, pelengkap)
    return hasil, gabung_berkas.csv_gabungan(hasil)


@st.cache_data(show_spinner="Menyusun halaman cetak…", max_entries=20)
def susun_halaman_cetak(tanda: tuple, berkas: str, kolom: tuple[str, ...], baris: int, tanggal) -> str:
    """HTML halaman cetak; disimpan supaya ringkasan kolomnya tidak dihitung ulang di setiap klik."""
    return halaman_cetak.buat_html(berkas, muat_tabel_cetak(tanda)[berkas], list(kolom), baris, tanggal)


@st.cache_data(show_spinner="Menyusun buku kerja Excel…")
def muat_ekspor_excel(tanda: tuple) -> tuple[list, bytes]:
    """Daftar isi + buku kerja Excel semua tabel; dihitung ulang hanya kalau ``paket_data.tanda_isi()`` berubah."""
    tabel = ekspor_excel.muat_tabel_semua()
    return ekspor_excel.daftar_isi(tabel), ekspor_excel.buat_excel(tabel)


@st.cache_data(show_spinner="Menyusun kamus data…")
def muat_kamus_data():
    """Ringkasan setiap kolom di semua berkas data, dibuat sekali untuk 📒 Kamus data."""
    return kamus_data.buat_kamus()


@st.cache_data(show_spinner="Membaca data kontrak...")
def muat_semua():
    return (muat_data.muat_transaksi_as(), muat_data.muat_kontrak_as(), muat_data.muat_idv_as(),
            muat_data.muat_kontrak_uk(), muat_data.muat_momen(), muat_data.muat_meta())


trx_semua, kontrak_semua, idv_semua, uk_semua, momen, meta = muat_semua()
TAHUN_MIN, TAHUN_MAKS = int(trx_semua["tahun"].min()), int(trx_semua["tahun"].max())

# ----------------------------------------------------------------------------
# 2. SIDEBAR
# ----------------------------------------------------------------------------
with st.sidebar:
    # APA: nilai awal filter bisa datang dari URL, dibaca sekali per sesi. MENGAPA: tautan yang dibagikan
    # membuka tampilan yang sama, dan URL rusak cukup diabaikan.
    if "params_awal" not in st.session_state:
        st.session_state.params_awal = st.query_params.to_dict()
    params_url = st.session_state.params_awal

    st.title("🔮 Follow the Contracts")
    st.caption("Ke mana uang pemerintah mengalir ke Palantir: dari Pentagon, ICE, sampai NHS.")

    st.subheader("Filter")
    rentang = st.slider("Rentang tahun", TAHUN_MIN, TAHUN_MAKS,
                        tautan.baca_rentang(params_url, "tahun", TAHUN_MIN, TAHUN_MAKS, (TAHUN_MIN, TAHUN_MAKS)))
    basis = st.radio("Basis tahun (data AS)", ["Kalender", "Fiskal AS"], horizontal=True,
                     index=1 if tautan.baca_pilihan(params_url, "basis", ["kalender", "fiskal"], "kalender") == "fiskal" else 0,
                     help="Tahun fiskal federal AS dimulai 1 Oktober. Contoh: transaksi 15 Okt 2025 masuk FY2026.")
    sektor_pilih = st.multiselect("Sektor", URUTAN_SEKTOR, default=tautan.baca_daftar(params_url, "sektor", URUTAN_SEKTOR, URUTAN_SEKTOR),
                                  help="Setiap instansi dipetakan ke satu sektor dengan aturan di src/sektor.py.")
    # APA: filter aktif ditulis ke URL. MENGAPA: alamat halaman bisa disalin untuk membagikan tampilan ini;
    # nilai bawaan tidak ditulis supaya tautan tetap pendek.
    nilai_url = {"tahun": rentang, "basis": "fiskal" if basis == "Fiskal AS" else "kalender", "sektor": sektor_pilih}
    bawaan_url = {"tahun": (TAHUN_MIN, TAHUN_MAKS), "basis": "kalender", "sektor": URUTAN_SEKTOR}
    tautan.terapkan(st.query_params, tautan.buat_params(nilai_url, bawaan_url), list(bawaan_url))
    st.caption("🔗 Filter tersimpan di alamat halaman. Salin URL untuk membagikan tampilan ini.")

    mode_belajar = st.toggle("🎓 Learning mode", value=False,
                             help="Tampilkan penjelasan istilah, rumus, dan potongan kode di setiap bagian.")
    st.caption(
        f"Data: {meta.get('transaksi_as', len(trx_semua)):,} transaksi AS".replace(",", ".") + f", {len(uk_semua)} pengumuman Inggris. "
        f"Diperbarui {str(meta.get('diperbarui', '-'))[:10]}. Perbarui dengan `python scripts/kumpulkan_data.py`."
    )

KOLOM_TAHUN = "tahun" if basis == "Kalender" else "tahun_fiskal"
trx = trx_semua.copy()
trx["tahun"] = trx[KOLOM_TAHUN]  # semua hitungan memakai kolom 'tahun' sesuai basis yang dipilih
trx = trx[trx["tahun"].between(*rentang) & trx["sektor"].isin(sektor_pilih)]
kontrak = kontrak_semua[kontrak_semua["sektor"].isin(sektor_pilih)]
idv = idv_semua[idv_semua["sektor"].isin(sektor_pilih)]
uk = uk_semua[uk_semua["tahun"].between(*rentang) & uk_semua["sektor"].isin(sektor_pilih)]

if trx.empty:
    st.warning("Tidak ada transaksi untuk filter ini. Longgarkan rentang tahun atau pilih sektor lain.")
    st.stop()

T = analisis.temuan_utama(trx, uk, idv)
TAHUN_BERJALAN = TAHUN_MAKS  # tahun terakhir di data belum selesai

# ----------------------------------------------------------------------------
# 3. HEADER + ANGKA RINGKASAN
# ----------------------------------------------------------------------------
st.title("🔮 Follow the Contracts")
st.markdown("##### Palantir menjual software untuk *melihat semuanya*. Dashboard ini melihat balik: siapa yang membayar, "
            "berapa, dan untuk apa.")
st.caption(DISCLAIMER)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Dana federal AS ke Palantir", format_usd(T["total_as"]),
          help="Total obligasi (dana yang sudah diikat secara hukum) di semua kontrak, sesuai filter.")
k2.metric("Kontrak Inggris", format_gbp(T["total_uk_gbp"]),
          help="Nilai kontrak yang diumumkan di Contracts Finder (tanpa framework multi-pemasok).")
k3.metric("Porsi militer (AS)", f"{T['persen_militer']:.0f}%", help="Department of Defense: Army, Air Force, SOCOM, Navy, dll.")
k4.metric(f"Dua tahun terakhir", f"{T['persen_dua_tahun_terakhir']:.0f}%",
          help="Persentase seluruh dana pada rentang terpilih yang jatuh di dua tahun terakhir rentang itu.")
k5.metric("Top-5 instansi", f"{T['konsentrasi_top5']:.0f}%",
          help="Persentase dana dari lima sub-instansi terbesar. Makin tinggi, makin bergantung pada sedikit klien.")

# APA: tanggal terakhir tiap dataset + umurnya, ringkasannya tampil di sidebar.
# MENGAPA: pembaca langsung tahu seberapa baru data yang dilihat, dan pipeline pembaruan
# yang macet cepat terlihat.
KESEGARAN = [
    kesegaran.ringkas_dataset("Transaksi kontrak AS (USAspending)", trx_semua["tanggal"], "bulanan"),
    kesegaran.ringkas_dataset("Kontrak Inggris (Contracts Finder)", uk_semua["diumumkan"], "bulanan"),
    kesegaran.ringkas_dataset("Momen penting (kurasi)", momen["tanggal"], "statis"),
]
st.sidebar.caption(kesegaran.teks_lencana(KESEGARAN[0]))
tampil_tips = st.sidebar.toggle("💡 Tips per tab", value=True,
                                 help="Satu tips singkat di atas setiap tab, berganti setiap hari.")


def tampilkan_tip(label: str) -> None:
    """Satu tips singkat di atas tab, berganti setiap hari (lihat src/panduan.py)."""
    tip = panduan.tip_hari_ini(label) if tampil_tips else None
    if tip:
        st.caption(panduan.teks_tip(tip))


LABEL_TAB = ["🗺️ Peta", "📈 Timeline", "🏛️ Per instansi", "💰 Plafon vs realisasi", "🇬🇧 Inggris",
             "🔎 Cari kontrak", "🧾 Data & sumber", "⚙️ Cara kerja"]
# APA: tiga langkah pertama untuk pengunjung baru (lihat src/mulai_cepat.py). MENGAPA: aplikasi ini punya
# banyak tab; pengunjung yang baru datang langsung tahu harus mulai dari mana.
with st.expander(mulai_cepat.JUDUL, expanded=False):
    st.markdown(mulai_cepat.teks_mulai(LABEL_TAB))
tab_peta, tab_waktu, tab_instansi, tab_plafon, tab_uk, tab_cari, tab_data, tab_cara = st.tabs(LABEL_TAB)

# ----------------------------------------------------------------------------
# TAB 1. PETA
# ----------------------------------------------------------------------------
with tab_peta:
    tampilkan_tip(LABEL_TAB[0])
    st.subheader("Di mana kontraknya dikerjakan")
    st.markdown(
        f"<div class='kartu'>Sejak {rentang[0]}, pemerintah AS mengikat <b>{format_usd(T['total_as'])}</b> untuk Palantir "
        f"lewat <b>{T['jumlah_kontrak_as']}</b> kontrak di <b>{T['jumlah_instansi']}</b> instansi. Klien terbesar: "
        f"<b>{T['instansi_teratas']}</b> ({T['persen_instansi_teratas']:.0f}% dari total). Rekor tahunan terjadi pada "
        f"<b>{T['tahun_rekor'] or '-'}</b> dengan <b>{format_usd(T['nilai_rekor'])}</b>"
        f"{' (dan tahunnya belum selesai)' if T['tahun_rekor'] == TAHUN_BERJALAN else ''}.</div>",
        unsafe_allow_html=True,
    )

    negara = analisis.per_negara(trx, uk)
    fig = px.scatter_geo(
        negara.dropna(subset=["iso3"]), locations="iso3", size="nilai_usd", color="sumber", hover_name="negara", size_max=60,
        color_discrete_map={"Kontrak federal AS": WARNA_AS, "Kontrak sektor publik Inggris": WARNA_UK},
        custom_data=["kontrak", "nilai_usd"], projection="natural earth",
        title="Lokasi pelaksanaan kontrak (ukuran gelembung = nilai, skala akar)",
    )
    fig.update_traces(hovertemplate="<b>%{hovertext}</b><br>%{customdata[0]} kontrak<br>$%{customdata[1]:,.0f}<extra></extra>",
                      marker=dict(line=dict(width=0.5, color="#0a0c10"), opacity=0.85))
    fig.update_geos(bgcolor="rgba(0,0,0,0)", showland=True, landcolor="#1a1f29", showocean=True, oceancolor="#0d1117",
                    showcountries=True, countrycolor="#2f3644", showcoastlines=False, showframe=False,
                    lataxis_range=[-35, 75], lonaxis_range=[-140, 150])
    fig = rapikan(fig, 540)
    fig.update_layout(margin=dict(l=0, r=0, t=70, b=0))
    aksesibel.tampilkan_grafik(st, "g1", fig, width="stretch")
    luar_negeri = negara[~negara["iso3"].isin(["USA", "GBR"])]
    if not luar_negeri.empty:
        st.caption(md("Di luar AS dan Inggris, place of performance mencatat pekerjaan di: "
                      + ", ".join(f"{r.negara} ({format_usd(r.nilai_usd)})" for r in luar_negeri.itertuples())
                      + ". Hampir semuanya kontrak Army di zona operasi militer AS."))

    kiri, kanan = st.columns([3, 2])
    with kiri:
        bagian = analisis.per_negara_bagian(trx)
        fig = px.choropleth(bagian, locations="negara_bagian", locationmode="USA-states", scope="usa",
                            color="nilai_usd", color_continuous_scale=["#1f2430", "#7c2d12", "#fb923c", "#fed7aa"],
                            custom_data=["kontrak"], title="Amerika Serikat per negara bagian (place of performance)")
        fig.update_traces(hovertemplate="<b>%{location}</b><br>$%{z:,.0f}<br>%{customdata[0]} kontrak<extra></extra>",
                          marker_line_color="#0a0c10")
        fig.update_geos(bgcolor="rgba(0,0,0,0)", lakecolor="#0d1117", landcolor="#1a1f29", showlakes=True)
        fig.update_layout(coloraxis_colorbar=dict(title="USD", tickformat="$.2s"))
        aksesibel.tampilkan_grafik(st, "g2", rapikan(fig, 420), width="stretch")
    with kanan:
        top = bagian.head(8).copy()
        top["Nilai"] = top["nilai_usd"].map(format_usd)
        top["Porsi"] = (100 * top["nilai_usd"] / bagian["nilai_usd"].sum()).round(1).astype(str) + "%"
        st.markdown("**Negara bagian teratas**")
        st.dataframe(top[["negara_bagian", "Nilai", "Porsi", "kontrak"]].rename(
            columns={"negara_bagian": "Negara bagian", "kontrak": "Kontrak"}), hide_index=True, width="stretch")
        st.caption("Catatan: *place of performance* sering kali kantor Palantir sendiri (Palo Alto CA, Washington DC, "
                   "Denver CO, McLean VA), bukan lokasi instansi pembeli. Peta ini menunjukkan di mana pekerjaan "
                   "dicatat, bukan di mana data diproses.")

    belajar("Kenapa gelembung, bukan warna?",
            "Untuk peta dunia, nilai AS (miliaran) dan negara lain (jutaan) berbeda ribuan kali lipat. Bila diwarnai, "
            "semua negara selain AS akan tampak sama gelap. Gelembung memakai **luas** sebanding nilai, sehingga "
            "perbedaan tetap terbaca. Kode negara diubah ke ISO-3 dengan kamus kecil di `src/analisis.py`.",
            "negara = analisis.per_negara(trx, uk)   # kolom iso3, nilai_usd, sumber\n"
            "px.scatter_geo(negara, locations='iso3', size='nilai_usd', color='sumber')")

# ----------------------------------------------------------------------------
# TAB 2. TIMELINE
# ----------------------------------------------------------------------------
with tab_waktu:
    tampilkan_tip(LABEL_TAB[1])
    st.subheader("Dari startup kecil ke kontraktor perang")
    per_th = analisis.per_tahun_sektor(trx)
    per_th = per_th[per_th["sektor"].isin(sektor_pilih)]
    per_th["juta"] = label_juta(per_th["nilai_usd"])
    fig = px.bar(per_th, x="tahun", y="nilai_usd", color="sektor", color_discrete_map=WARNA_SEKTOR,
                 category_orders={"sektor": URUTAN_SEKTOR}, custom_data=["sektor", "juta"],
                 title=f"Dana federal AS ke Palantir per tahun {basis.lower()}, menurut sektor")
    fig.update_traces(hovertemplate="<b>%{x}</b> · %{customdata[0]}<br>$%{customdata[1]:,.1f} juta<extra></extra>")
    fig.update_layout(barmode="relative", yaxis_title=None, xaxis_title=None, yaxis_tickformat="$.2s",
                      bargap=0.18)
    if TAHUN_BERJALAN <= rentang[1]:
        fig.add_annotation(x=TAHUN_BERJALAN, y=1.0, yref="paper", text="berjalan", showarrow=False,
                           font=dict(color="#9aa3b2", size=11), yanchor="bottom")
    aksesibel.tampilkan_grafik(st, "g3", rapikan(fig, 460), width="stretch")

    rasio = analisis.pertumbuhan(trx, max(rentang[0], 2020), min(rentang[1], 2025))
    laju = analisis.cagr(trx, max(rentang[0], 2016), min(rentang[1], 2025))
    c1, c2, c3 = st.columns(3)
    c1.metric("2025 vs 2020", f"{rasio:.1f}×" if rasio else "-", help="Total tahun 2025 dibagi total tahun 2020.")
    c2.metric("Pertumbuhan rata-rata 2016–2025", f"{laju * 100:.0f}% / tahun" if laju else "-",
              help="CAGR: (nilai akhir / nilai awal)^(1/jumlah tahun) - 1.")
    c3.metric("Transaksi negatif (de-obligasi)", f"{(trx['nilai_usd'] < 0).sum()} baris",
              help="Dana yang ditarik kembali (pembatalan, koreksi). Ikut dihitung agar total sesuai USAspending.")

    baru = analisis.klien_baru_per_tahun(trx)
    if not baru.empty:
        fig = px.bar(baru, x="tahun", y="klien_baru", text="klien_baru", custom_data=["nama"],
                     color_discrete_sequence=[WARNA_UTAMA], title="Instansi yang pertama kali membayar Palantir, per tahun")
        fig.update_traces(hovertemplate="<b>%{x}</b>: %{y} klien baru<br>%{customdata[0]}<extra></extra>",
                          textposition="outside", cliponaxis=False)
        fig.update_layout(yaxis_title="sub-instansi", xaxis_title=None)
        aksesibel.tampilkan_grafik(st, "g4", rapikan(fig, 320), width="stretch")
        st.caption("Dihitung dalam rentang tahun dan sektor yang dipilih: instansi yang sudah jadi klien sebelum "
                   "rentang ini akan terhitung baru di tahun pertama rentang.")

    st.markdown("#### Momen penting")
    tampil_momen = st.checkbox("Tandai momen penting di grafik kumulatif", value=True)
    kum = analisis.kumulatif(trx)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=kum["tanggal"], y=kum["kumulatif_usd"], mode="lines", name="Kumulatif AS",
                             line=dict(color=WARNA_UTAMA, width=3), fill="tozeroy", fillcolor="rgba(251,146,60,0.12)",
                             hovertemplate="%{x|%b %Y}<br>Total berjalan $%{y:,.0f}<extra></extra>"))
    if tampil_momen:
        m = momen[momen["tanggal"].dt.year.between(*rentang)].copy()
        m["y"] = [kum.loc[kum["tanggal"] <= t, "kumulatif_usd"].max() if (kum["tanggal"] <= t).any() else 0
                  for t in m["tanggal"]]
        m["y"] = m["y"].fillna(0)
        for negara_m, warna in [("AS", "#fef3c7"), ("UK", WARNA_UK)]:
            mm = m[m["negara"] == negara_m]
            fig.add_trace(go.Scatter(
                x=mm["tanggal"], y=mm["y"], mode="markers", name=f"Momen ({negara_m})",
                marker=dict(size=12, color=warna, symbol="diamond", line=dict(width=1, color="#0a0c10")),
                customdata=mm[["judul", "keterangan"]].values,
                hovertemplate="<b>%{customdata[0]}</b><br>%{x|%d %b %Y}<br>%{customdata[1]}<extra></extra>"))
    fig.update_layout(title="Total berjalan dana federal AS (hover berlian untuk cerita di baliknya)",
                      yaxis_tickformat="$.2s", hovermode="closest")
    aksesibel.tampilkan_grafik(st, "g5", rapikan(fig, 440), width="stretch")

    for r in momen[momen["tanggal"].dt.year.between(*rentang)].iloc[::-1].itertuples():
        bendera = "🇺🇸" if r.negara == "AS" else "🇬🇧"
        st.markdown(f"<div class='kartu'>{bendera} <b>{r.tanggal:%d %b %Y} · {r.judul}</b><br>{r.keterangan} "
                    f"<a href='{r.sumber}' target='_blank'>sumber ↗</a></div>", unsafe_allow_html=True)

    belajar("Obligasi, bukan pembayaran",
            "Setiap baris USAspending adalah **aksi kontrak**: award baru, tambahan dana, opsi yang diambil, atau koreksi. "
            "Kolom `Transaction Amount` adalah **obligasi**, yaitu dana yang sudah diikat secara hukum untuk kontrak itu. "
            "Uang yang benar-benar dibayar (*outlay*) bisa datang belakangan. Grafik ini menjumlahkan obligasi per tahun.",
            "per_th = trx.pivot_table(index='tahun', columns='sektor', values='nilai_usd', aggfunc='sum')\n"
            "kumulatif = trx.set_index('tanggal')['nilai_usd'].resample('MS').sum().cumsum()")

# ----------------------------------------------------------------------------
# TAB 3. PER INSTANSI
# ----------------------------------------------------------------------------
with tab_instansi:
    tampilkan_tip(LABEL_TAB[2])
    st.subheader("Siapa pelanggan terbesarnya")
    inst = analisis.per_instansi(trx)
    kiri, kanan = st.columns([1, 1])
    with kiri:
        porsi = analisis.porsi_sektor(trx)
        fig = px.bar(porsi.iloc[::-1], x="nilai_usd", y="sektor", orientation="h", color="sektor",
                     color_discrete_map=WARNA_SEKTOR, text=porsi.iloc[::-1]["persen"].map(lambda p: f"{p:.1f}%"),
                     title="Porsi dana per sektor")
        fig.update_traces(hovertemplate="<b>%{y}</b><br>$%{x:,.0f}<extra></extra>", textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False, xaxis_tickformat="$.2s", yaxis_title=None, xaxis_title=None,
                          xaxis_range=[0, porsi["nilai_usd"].max() * 1.2])
        aksesibel.tampilkan_grafik(st, "g6", rapikan(fig, 400), width="stretch")
    with kanan:
        fig = px.treemap(inst, path=[px.Constant("Pemerintah AS"), "sektor", "nama_pendek"], values="nilai_usd",
                         color="sektor", color_discrete_map={**WARNA_SEKTOR, "(?)": "#1a1f29"},
                         title="Peta pohon: sektor → instansi")
        fig.update_traces(hovertemplate="<b>%{label}</b><br>$%{value:,.0f}<extra></extra>", root_color="#11151c",
                          marker=dict(line=dict(color="#0a0c10", width=1)))
        aksesibel.tampilkan_grafik(st, "g7", rapikan(fig, 400), width="stretch")

    n_top = st.slider("Jumlah instansi di grafik", 5, min(30, len(inst)), min(15, len(inst)))
    top = inst.head(n_top).iloc[::-1]
    fig = px.bar(top, x="nilai_usd", y="nama_pendek", orientation="h", color="sektor", color_discrete_map=WARNA_SEKTOR,
                 custom_data=["sub_instansi", "kontrak", "tahun_pertama", "tahun_terakhir"],
                 title=f"{n_top} instansi dengan dana terbesar")
    fig.update_traces(hovertemplate="<b>%{customdata[0]}</b><br>$%{x:,.0f}<br>%{customdata[1]} kontrak, "
                                    "%{customdata[2]}–%{customdata[3]}<extra></extra>")
    fig.update_layout(yaxis_title=None, xaxis_title=None, xaxis_tickformat="$.2s",
                      yaxis_categoryorder="total ascending")
    aksesibel.tampilkan_grafik(st, "g8", rapikan(fig, 140 + 28 * n_top), width="stretch")

    st.markdown("#### Kapan setiap instansi mulai membeli")
    teratas = inst.head(14)["sub_instansi"].tolist()
    panas = (trx[trx["sub_instansi"].isin(teratas)].pivot_table(index="nama_pendek", columns="tahun", values="nilai_usd",
                                                                aggfunc="sum", fill_value=0.0))
    panas = panas.loc[[sektor.singkat(s) for s in teratas]].clip(lower=0)
    # Dinormalisasi per baris: setiap instansi dibandingkan dengan dirinya sendiri, supaya Army tidak menenggelamkan yang lain.
    persen = panas.div(panas.sum(axis=1), axis=0) * 100
    fig = px.imshow(persen, aspect="auto", color_continuous_scale=["#11151c", "#7c2d12", "#fb923c", "#fff7ed"],
                    labels=dict(color="% dana<br>instansi", x="", y=""),
                    title="Sebaran dana tiap instansi per tahun (% dari total instansi itu)")
    fig.update_traces(customdata=(panas / 1e6).values, xgap=2, ygap=2,
                      hovertemplate="<b>%{y}</b> · %{x}<br>%{z:.0f}% dana instansi ini<br>$%{customdata:,.1f} juta<extra></extra>")
    aksesibel.tampilkan_grafik(st, "g9", rapikan(fig, 480), width="stretch")
    st.caption("Pola yang terlihat: pelanggan awal Palantir adalah SOCOM, FBI, dan DOJ (puncak 2014–2018). NIH melonjak "
               "sejak pandemi 2020, Air Force masuk besar mulai 2021, lalu Army, ICE, State Department, dan VA meledak "
               "setelah 2024. Dua tahun terakhir saja menyumbang lebih dari separuh seluruh dana.")

    pilihan_banding = st.multiselect("Bandingkan instansi dari tahun ke tahun", inst["nama_pendek"].dropna().tolist(),
                                     default=inst["nama_pendek"].dropna().head(2).tolist(), max_selections=5, key="banding_instansi")
    if pilihan_banding:
        banding = analisis.bandingkan_instansi(trx, pilihan_banding)
        fig = px.line(banding, x="tahun", y="nilai_usd", color="nama_pendek", markers=True,
                      title="Dana per tahun untuk instansi yang dipilih")
        fig.update_traces(hovertemplate="%{x}: $%{y:,.0f}<extra></extra>")
        fig.update_layout(yaxis_title=None, xaxis_title=None, yaxis_tickformat="$.2s", legend_title=None)
        aksesibel.tampilkan_grafik(st, "g10", rapikan(fig, 360), width="stretch")

    st.markdown("#### Sedikit kontrak raksasa atau banyak kontrak kecil?")
    ukuran = analisis.sebaran_ukuran(kontrak)
    fig = go.Figure()
    fig.add_bar(x=ukuran["kelas"], y=ukuran["kontrak"], name="Jumlah kontrak", marker_color="#475569",
                hovertemplate="%{x}<br>%{y} kontrak<extra></extra>")
    fig.add_bar(x=ukuran["kelas"], y=ukuran["persen_dana"], name="% dana", marker_color=WARNA_UTAMA, yaxis="y2",
                hovertemplate="%{x}<br>%{y:.1f}% dana<extra></extra>")
    fig.update_layout(barmode="group", yaxis_title="Jumlah kontrak",
                      yaxis2=dict(title="% dana", overlaying="y", side="right", showgrid=False, ticksuffix="%"),
                      title="Kontrak per kelas ukuran: jumlah vs porsi dana")
    aksesibel.tampilkan_grafik(st, "g11", rapikan(fig, 400), width="stretch")

    durasi = analisis.durasi_per_sektor(kontrak)
    if not durasi.empty:
        fig = px.bar(durasi.iloc[::-1], x="median_tahun", y="sektor", orientation="h", color="sektor",
                     color_discrete_map=WARNA_SEKTOR, text="median_tahun", custom_data=["kontrak", "terpanjang_tahun"],
                     title="Median lama kontrak per sektor (tahun, dari mulai sampai selesai)")
        fig.update_traces(texttemplate="%{text:.1f} th", textposition="outside", cliponaxis=False,
                          hovertemplate="<b>%{y}</b><br>median %{x:.1f} tahun<br>%{customdata[0]} kontrak, "
                                        "terpanjang %{customdata[1]:.1f} tahun<extra></extra>")
        fig.update_layout(showlegend=False, yaxis_title=None, xaxis_title=None,
                          xaxis_range=[0, durasi["median_tahun"].max() * 1.25 + 0.1])
        aksesibel.tampilkan_grafik(st, "g12", rapikan(fig, 340), width="stretch")

    st.markdown("#### Kontrak yang segera berakhir")
    hari = st.select_slider("Berakhir dalam", options=[90, 180, 365, 730], value=365,
                            format_func=lambda h: f"{h} hari")
    akan_habis = analisis.segera_berakhir(kontrak, pd.Timestamp.today(), hari)
    if akan_habis.empty:
        st.caption("Tidak ada kontrak yang berakhir dalam rentang ini.")
    else:
        st.caption(md(f"{len(akan_habis)} kontrak senilai {format_usd(akan_habis['nilai_usd'].sum())} habis masa "
                      "berlakunya. Biasanya ini titik perpanjangan atau tender ulang."))
        tampil = akan_habis[["award_id", "url", "nama_pendek", "nilai_usd", "selesai", "sisa_hari", "deskripsi"]].copy()
        tampil["selesai"] = tampil["selesai"].dt.strftime("%Y-%m-%d")
        st.dataframe(tampil, hide_index=True, width="stretch", column_config={
            "award_id": "Kontrak", "nama_pendek": "Instansi", "selesai": "Berakhir", "sisa_hari": "Sisa hari",
            "nilai_usd": st.column_config.NumberColumn("Diikat (USD)", format="dollar"),
            "deskripsi": st.column_config.TextColumn("Deskripsi", width="large"),
            "url": st.column_config.LinkColumn("USAspending", display_text="buka ↗")})

    belajar("Peta sektor dibuat dengan aturan, bukan model",
            "USAspending hanya punya nama instansi. `src/sektor.py` berisi daftar aturan regex yang dicek berurutan: "
            "Department of Defense → Militer, ICE/CBP/USCIS → Imigrasi, sisa DHS + DOJ → Keamanan dalam negeri & hukum, "
            "HHS + VA → Kesehatan, Treasury/SEC → Keuangan, State/USAID → Diplomasi, sisanya → Sipil lainnya. "
            "Aturan seperti ini mudah diperiksa dan diuji, cocok untuk data yang jumlah instansinya puluhan saja.",
            "def sektor_as(instansi, sub_instansi=''):\n"
            "    for p_inst, p_sub, nama in ATURAN_AS:\n"
            "        if cocok(p_inst, instansi) and cocok(p_sub, sub_instansi):\n"
            "            return nama\n"
            "    return 'Sipil lainnya'")

# ----------------------------------------------------------------------------
# TAB 4. PLAFON VS REALISASI
# ----------------------------------------------------------------------------
with tab_plafon:
    tampilkan_tip(LABEL_TAB[3])
    st.subheader("Plafon miliaran, realisasi berapa?")
    st.markdown("Berita sering menulis *“Palantir dapat kontrak \\$10 miliar”*. Angka itu biasanya **plafon** kontrak payung "
                "(IDV): batas atas pesanan yang *boleh* dibuat, bukan uang yang sudah keluar. Grafik ini membandingkan "
                "plafon dengan dana yang benar-benar sudah diikat lewat pesanan.")
    multi = st.toggle("Sertakan kontrak multi-vendor", value=False,
                      help="Plafon kontrak multi-vendor dibagi dengan puluhan perusahaan lain (mis. MDA SHIELD \\$151 miliar), "
                           "sehingga sangat menyesatkan bila dibaca sebagai milik Palantir.")
    pv = analisis.plafon_vs_diikat(idv, termasuk_multi=multi).head(15)
    if pv.empty:
        st.info("Tidak ada kontrak payung untuk sektor terpilih.")
    else:
        pv["label"] = pv["award_id"] + " · " + pv["nama_pendek"]
        pv["judul_pendek"] = pv["deskripsi"].str.slice(0, 70)
        urut = pv.iloc[::-1]
        fig = go.Figure()
        fig.add_trace(go.Bar(x=urut["plafon_usd"], y=urut["label"], orientation="h", name="Plafon",
                             marker_color="#2f3644", customdata=urut[["judul_pendek"]].values,
                             hovertemplate="<b>%{y}</b><br>%{customdata[0]}<br>Plafon $%{x:,.0f}<extra></extra>"))
        fig.add_trace(go.Bar(x=urut["diikat_usd"], y=urut["label"], orientation="h", name="Sudah diikat lewat pesanan",
                             marker_color=WARNA_UTAMA, customdata=urut[["terpakai_persen"]].values,
                             hovertemplate="<b>%{y}</b><br>Diikat $%{x:,.0f} (%{customdata[0]:.0f}% plafon)<extra></extra>"))
        fig.update_layout(barmode="overlay", xaxis_tickformat="$.2s", yaxis_title=None,
                          xaxis_type="log" if multi else "linear",
                          title="Plafon kontrak payung vs dana yang sudah diikat" + (" (skala log)" if multi else ""))
        aksesibel.tampilkan_grafik(st, "g13", rapikan(fig, 140 + 30 * len(pv)), width="stretch")

        tot_plafon, tot_diikat = pv["plafon_usd"].sum(), pv["diikat_usd"].sum()
        c1, c2, c3 = st.columns(3)
        c1.metric("Total plafon (grafik)", format_usd(tot_plafon))
        c2.metric("Sudah diikat", format_usd(tot_diikat))
        c3.metric("Terpakai", f"{100 * tot_diikat / tot_plafon:.0f}%")
        tabel = pv[["award_id", "nama_pendek", "mulai", "batas_pesan", "plafon_usd", "diikat_usd", "terpakai_persen",
                    "jumlah_pesanan", "tipe_award", "deskripsi", "url"]].copy()
        tabel["mulai"] = tabel["mulai"].dt.strftime("%Y-%m-%d")
        tabel["batas_pesan"] = tabel["batas_pesan"].dt.strftime("%Y-%m-%d")
        st.dataframe(tabel, hide_index=True, width="stretch", column_config={
            "award_id": "Kontrak", "nama_pendek": "Instansi", "mulai": "Mulai", "batas_pesan": "Batas pesan",
            "plafon_usd": st.column_config.NumberColumn("Plafon", format="dollar"),
            "diikat_usd": st.column_config.NumberColumn("Diikat", format="dollar"),
            "terpakai_persen": st.column_config.ProgressColumn("Terpakai", format="%.0f%%", min_value=0, max_value=100),
            "jumlah_pesanan": "Pesanan", "tipe_award": "Tipe", "deskripsi": "Deskripsi",
            "url": st.column_config.LinkColumn("USAspending", display_text="buka ↗")})
        st.caption("Persentase bisa lebih dari 100% pada kontrak lama: plafon awalnya kecil lalu dinaikkan lewat modifikasi "
                   "yang tidak selalu tercermin di kolom plafon terbaru.")

    belajar("Tiga angka yang sering tertukar",
            "- **Plafon** (*ceiling*, `base_and_all_options`): batas atas nilai kontrak bila semua opsi diambil.\n"
            "- **Obligasi** (*obligated*): dana yang sudah diikat secara hukum, angka utama dashboard ini.\n"
            "- **Outlay**: uang yang benar-benar sudah dibayarkan ke rekening Palantir.\n\n"
            "Plafon diambil dari `GET /api/v2/awards/{id}/`, total pesanan dari `GET /api/v2/idvs/amounts/{id}/`.")

# ----------------------------------------------------------------------------
# TAB 5. INGGRIS
# ----------------------------------------------------------------------------
with tab_uk:
    tampilkan_tip(LABEL_TAB[4])
    st.subheader("Inggris: dari pandemi ke NHS dan Kementerian Pertahanan")
    uk_inti = uk[~uk["framework"]]
    if uk_inti.empty:
        st.info("Tidak ada kontrak Inggris untuk filter ini.")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Nilai kontrak", format_gbp(uk_inti["nilai_gbp"].sum()), help="Nilai yang diumumkan, bukan pembayaran.")
        porsi_uk = uk_inti.groupby("sektor")["nilai_gbp"].sum()
        c2.metric("Porsi kesehatan", f"{100 * porsi_uk.get(sektor.KESEHATAN, 0) / porsi_uk.sum():.0f}%")
        c3.metric("Pembeli berbeda", uk_inti["pembeli_rapi"].nunique())

        kiri, kanan = st.columns([1, 1])
        with kiri:
            peta = uk_inti.dropna(subset=["lat", "lon"]).copy()
            peta["ukuran"] = peta["nilai_gbp"].clip(lower=50_000) ** 0.5
            peta["nilai_teks"] = peta["nilai_gbp"].map(format_gbp)
            fig = px.scatter_map(peta, lat="lat", lon="lon", size="ukuran", color="sektor", color_discrete_map=WARNA_SEKTOR,
                                 hover_name="pembeli_rapi", custom_data=["judul", "nilai_teks", "tahun"],
                                 zoom=4.6, center=dict(lat=53.4, lon=-2.0), map_style="carto-darkmatter", size_max=38,
                                 title="Kantor pembeli (kode pos pengumuman)")
            fig.update_traces(hovertemplate="<b>%{hovertext}</b><br>%{customdata[0]}<br>%{customdata[1]} · %{customdata[2]}<extra></extra>")
            aksesibel.tampilkan_grafik(st, "g14", rapikan(fig, 520), width="stretch")
        with kanan:
            per_pembeli = (uk_inti.groupby(["pembeli_rapi", "sektor"], as_index=False)["nilai_gbp"].sum()
                           .sort_values("nilai_gbp").tail(12))
            per_pembeli["pembeli_rapi"] = per_pembeli["pembeli_rapi"].map(lambda n: n if len(n) <= 34 else n[:32] + "…")
            fig = px.bar(per_pembeli, x="nilai_gbp", y="pembeli_rapi", orientation="h", color="sektor",
                         color_discrete_map=WARNA_SEKTOR, title="Pembeli terbesar (GBP)")
            fig.update_traces(hovertemplate="<b>%{y}</b><br>£%{x:,.0f}<extra></extra>")
            fig.update_layout(yaxis_title=None, xaxis_title=None, xaxis_tickprefix="£", xaxis_tickformat=".2s",
                              showlegend=False, yaxis_categoryorder="total ascending")
            aksesibel.tampilkan_grafik(st, "g15", rapikan(fig, 520), width="stretch")

        gab = analisis.gabung_as_uk(trx, uk)
        fig = px.bar(gab, x="tahun", y="nilai_usd", color="negara", barmode="group",
                     color_discrete_map={"Amerika Serikat": WARNA_AS, "Inggris": WARNA_UK},
                     title="AS vs Inggris per tahun (USD; Inggris dikonversi dengan kurs rata-rata tahunan)")
        fig.update_traces(hovertemplate="%{x}<br>$%{y:,.0f}<extra></extra>")
        fig.update_layout(yaxis_tickformat="$.2s", xaxis_title=None, yaxis_title=None)
        aksesibel.tampilkan_grafik(st, "g16", rapikan(fig, 380), width="stretch")

        tabel = uk.sort_values("tanggal", ascending=False)[
            ["tanggal", "pembeli_rapi", "judul", "nilai_gbp", "sektor", "framework", "url"]].copy()
        tabel["tanggal"] = tabel["tanggal"].dt.strftime("%Y-%m-%d")
        st.dataframe(tabel, hide_index=True, width="stretch", column_config={
            "tanggal": "Tanggal", "pembeli_rapi": "Pembeli", "judul": "Judul",
            "nilai_gbp": st.column_config.NumberColumn("Nilai (GBP)", format="localized"),
            "sektor": "Sektor", "framework": st.column_config.CheckboxColumn("Framework"),
            "url": st.column_config.LinkColumn("Contracts Finder", display_text="buka ↗")})
        st.caption("Framework (mis. CCS Back Office Software £1,2 miliar) adalah daftar pemasok bersama puluhan perusahaan, "
                   "jadi tidak dihitung dalam total. Contracts Finder juga tidak memuat kontrak NHS lokal yang di bawah "
                   "ambang pelaporan.")

    belajar("Kenapa angka Inggris tidak bisa langsung dijumlah dengan AS",
            "Contracts Finder mencatat **nilai kontrak saat diumumkan** (sering untuk beberapa tahun sekaligus), "
            "sedangkan USAspending mencatat **obligasi per transaksi**. Karena itu grafik AS vs Inggris hanya untuk "
            "melihat skala, bukan perbandingan apel dengan apel. Kurs GBP→USD memakai rata-rata tahunan kurs ECB "
            "(Frankfurter API).",
            "uk['nilai_usd'] = uk['nilai_gbp'] * uk['tahun'].map(kurs_tahunan)")

# ----------------------------------------------------------------------------
# TAB 6. CARI KONTRAK
# ----------------------------------------------------------------------------
with tab_cari:
    tampilkan_tip(LABEL_TAB[5])
    st.subheader("Cari kontrak")
    c1, c2 = st.columns([3, 1])
    kata = c1.text_input("Kata kunci (deskripsi, instansi, nomor kontrak)", placeholder="contoh: Maven, Vantage, ICE, COVID")
    sumber_cari = c2.radio("Sumber", ["AS", "Inggris"], horizontal=True)
    if sumber_cari == "AS":
        hasil = analisis.cari(kontrak, kata, ["award_id", "deskripsi", "instansi", "sub_instansi", "nama_pendek"])
        hasil = hasil.sort_values("nilai_usd", ascending=False)
        st.caption(md(f"{len(hasil):,} kontrak · total {format_usd(hasil['nilai_usd'].sum())}".replace(",", ".", 1)))
        tampil = hasil[["award_id", "url", "nama_pendek", "nilai_usd", "mulai", "deskripsi", "sektor", "jenis", "selesai"]].copy()
        tampil["mulai"] = tampil["mulai"].dt.strftime("%Y-%m-%d")
        tampil["selesai"] = tampil["selesai"].dt.strftime("%Y-%m-%d")
        st.dataframe(tampil, hide_index=True, width="stretch", height=520, column_config={
            "award_id": "Kontrak", "mulai": "Mulai", "selesai": "Selesai", "nama_pendek": "Instansi", "sektor": "Sektor",
            "nilai_usd": st.column_config.NumberColumn("Diikat (USD)", format="dollar"), "jenis": "Jenis",
            "deskripsi": st.column_config.TextColumn("Deskripsi", width="large"),
            "url": st.column_config.LinkColumn("USAspending", display_text="buka ↗")})
        st.download_button("⬇️ Unduh hasil (CSV)", hasil.drop(columns=["url"]).to_csv(index=False).encode("utf-8"),
                           "kontrak_palantir_as.csv", "text/csv")
    else:
        hasil = analisis.cari(uk_semua[uk_semua["sektor"].isin(sektor_pilih)], kata, ["judul", "deskripsi", "pembeli"])
        st.caption(f"{len(hasil):,} pengumuman")
        tampil = hasil[["tanggal", "url", "pembeli_rapi", "judul", "nilai_gbp", "deskripsi"]].copy()
        tampil["tanggal"] = tampil["tanggal"].dt.strftime("%Y-%m-%d")
        st.dataframe(tampil, hide_index=True, width="stretch", height=520, column_config={
            "tanggal": "Tanggal", "pembeli_rapi": "Pembeli", "judul": "Judul",
            "nilai_gbp": st.column_config.NumberColumn("Nilai (GBP)", format="localized"),
            "deskripsi": st.column_config.TextColumn("Deskripsi", width="large"),
            "url": st.column_config.LinkColumn("Contracts Finder", display_text="buka ↗")})
    belajar("Pencarian sederhana",
            "Tidak ada mesin pencari khusus: semua kolom teks digabung jadi satu string per baris, lalu dicari dengan "
            "`str.contains` yang tidak peka huruf besar-kecil.",
            "gabungan = df[kolom].fillna('').astype(str).agg(' '.join, axis=1)\n"
            "df[gabungan.str.contains(kata, case=False, regex=False)]")

# ----------------------------------------------------------------------------
# TAB 7. DATA & SUMBER
# ----------------------------------------------------------------------------
with tab_data:
    tampilkan_tip(LABEL_TAB[6])
    st.subheader("Data & sumber")
    st.markdown(
        f"""
| File | Isi | Baris |
|---|---|---|
| `data/as_transaksi.csv` | Setiap aksi kontrak federal AS ke Palantir Technologies Inc., Palantir USG Inc., dan Palantir USA Inc. | {len(trx_semua):,} |
| `data/as_kontrak.csv` | Ringkasan per kontrak (award): instansi, tanggal, deskripsi, total diikat | {len(kontrak_semua):,} |
| `data/as_idv.csv` | Kontrak payung (IDV/BPA) dengan plafon dan total pesanan | {len(idv_semua):,} |
| `data/uk_kontrak.csv` | Pengumuman kontrak Inggris yang dimenangkan Palantir | {len(uk_semua):,} |
| `data/kurs_gbp_usd.csv` | Rata-rata kurs GBP→USD per tahun (ECB) | - |
| `data/momen_penting.csv` | Momen penting yang dikurasi manual, masing-masing dengan tautan sumber | {len(momen)} |

**Sumber**
- [USAspending.gov API](https://api.usaspending.gov/) (Department of the Treasury), endpoint `search/spending_by_transaction`,
  `search/spending_by_award`, `awards/{{id}}`, `idvs/amounts/{{id}}`. Domain publik.
- [Contracts Finder API](https://www.contractsfinder.service.gov.uk/apidocumentation) (Cabinet Office),
  Open Government Licence v3.0.
- [Frankfurter](https://frankfurter.dev/) untuk kurs referensi ECB.

**Batasan yang perlu diingat**
1. Kontrak rahasia (CIA, NSA, NRO, sebagian SOCOM) tidak muncul di USAspending, jadi semua angka AS adalah batas bawah.
2. Penjualan lewat reseller atau integrator (mis. sub-kontrak di bawah perusahaan lain) tercatat atas nama perusahaan itu.
3. Contracts Finder hanya memuat kontrak di atas ambang pelaporan dan sejak 2015; Skotlandia dan Wales punya portal sendiri.
4. Pemetaan sektor dibuat dengan aturan sederhana dan bisa diperdebatkan (mis. Coast Guard dimasukkan ke keamanan dalam negeri).
        """
    )
    c1, c2, c3 = st.columns(3)
    c1.download_button("⬇️ Transaksi AS", trx_semua.drop(columns=["url"]).to_csv(index=False).encode("utf-8"),
                       "as_transaksi.csv", "text/csv")
    c2.download_button("⬇️ Kontrak payung AS", idv_semua.drop(columns=["url"]).to_csv(index=False).encode("utf-8"),
                       "as_idv.csv", "text/csv")
    c3.download_button("⬇️ Kontrak Inggris", uk_semua.to_csv(index=False).encode("utf-8"), "uk_kontrak.csv", "text/csv")
    st.download_button("📝 Unduh laporan Markdown", laporan.laporan_markdown(trx, uk, idv, rentang).encode("utf-8"),
                       f"laporan_palantir_{rentang[0]}_{rentang[1]}.md", "text/markdown",
                       help="Angka utama, porsi sektor, instansi teratas, dan kontrak Inggris sesuai filter dalam format Markdown.")
    with st.expander("📣 Teks ringkas untuk dibagikan"):
        st.caption("Satu paragraf (maks. 280 karakter) yang merangkum filter saat ini. Salin dari kotak di bawah.")
        st.code(laporan.teks_bagikan(trx, uk, idv, rentang), language=None)
    with st.expander("🩺 Cek kualitas data (sesuai filter)"):
        st.caption("Pemeriksaan otomatis: award_id atau tanggal kosong, tahun tidak cocok, nilai kosong, sektor di luar daftar, "
                   "kontrak Inggris tanpa nilai. Baris berstatus *perhatian* perlu dicek sebelum angka dikutip.")
        st.dataframe(laporan.cek_kualitas(trx, uk), width="stretch", hide_index=True)

# ----------------------------------------------------------------------------
# TAB 8. CARA KERJA
# ----------------------------------------------------------------------------
with tab_cara:
    tampilkan_tip(LABEL_TAB[7])
    # APA: cakupan dan umur setiap dataset. MENGAPA: rincian dari lencana 🕒 di sidebar.
    with st.expander("📅 Cakupan & kesegaran data"):
        st.caption("Tanggal terakhir tiap dataset dibanding hari ini. Status mengikuti jadwal pembaruan sumbernya: "
                   "🟢 sesuai jadwal, 🟡 mulai terlambat, 🔴 jauh lewat jadwal, ⚪ arsip yang memang tidak diperbarui.")
        st.dataframe(kesegaran.tabel_kesegaran(KESEGARAN), hide_index=True, width="stretch")
    # APA: kamus data per berkas dan kolom. MENGAPA: jenis, isi kosong, dan rentang tiap kolom kelihatan tanpa membuka
    # berkasnya; dokumen Markdown-nya bisa diunduh.
    with st.expander(kamus_data.JUDUL):
        st.caption(kamus_data.PENGANTAR)
        kamus = muat_kamus_data()
        if not kamus:
            st.info(kamus_data.TANPA_DATA)
        else:
            st.caption(kamus_data.teks_ringkasan(kamus))
            st.dataframe(pd.DataFrame(kamus_data.tabel_berkas(kamus)), hide_index=True, width="stretch")
            pilihan_kamus = st.selectbox("Berkas", [b.nama for b in kamus], key="kamus_berkas")
            berkas_kamus = next(b for b in kamus if b.nama == pilihan_kamus)
            st.dataframe(pd.DataFrame(kamus_data.tabel_kolom(berkas_kamus)), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh kamus data (.md)", kamus_data.teks_markdown(kamus),
                               kamus_data.NAMA_BERKAS, "text/markdown", key="unduh_kamus")
    # APA: korelasi dua kolom angka. MENGAPA: "apakah X naik kalau Y naik?" sering dijawab dengan perasaan; dua ukuran yang
    # berdampingan plus diagram pencarnya menunjukkan kapan jawabannya kuat dan kapan hanya ditarik satu nilai ekstrem.
    with st.expander(korelasi.JUDUL):
        st.caption(korelasi.PENGANTAR)
        kr_tabel = muat_tabel_korelasi()
        if not kr_tabel:
            st.info(korelasi.TANPA_DATA)
        else:
            kr_nama = list(kr_tabel)
            kr_berkas = st.selectbox(
                "Berkas data", kr_nama, key="korelasi_berkas",
                index=kr_nama.index(korelasi.BERKAS_CONTOH) if korelasi.BERKAS_CONTOH in kr_nama else 0,
            )
            kr_df = kr_tabel[kr_berkas]
            kr_pasangan = korelasi.semua_pasangan(kr_df, korelasi.kolom_angka(kr_df))
            kr_opsi = [k.label for k in kr_pasangan]
            kr_contoh = " × ".join(korelasi.CONTOH)
            kr_pilihan = st.selectbox("Pasangan kolom (paling erat di atas)", kr_opsi, key="korelasi_pasangan",
                                      index=kr_opsi.index(kr_contoh) if kr_contoh in kr_opsi else 0)
            kr_hasil = kr_pasangan[kr_opsi.index(kr_pilihan)]
            st.caption(korelasi.teks_ringkasan(kr_hasil))
            aksesibel.tampilkan_grafik(st, "korelasi", korelasi.grafik(kr_df, kr_hasil, template=TEMPLATE),
                                       deskripsi=korelasi.deskripsi(kr_df, kr_hasil), width="stretch",
                                       key="grafik_korelasi")
            st.dataframe(pd.DataFrame(korelasi.tabel_pasangan(kr_pasangan)), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh semua pasangan (.csv)", korelasi.csv_pasangan(kr_pasangan),
                               "korelasi_pasangan.csv", "text/csv", key="unduh_korelasi")
    # APA: sebaran satu kolom angka dan baris yang menyimpang. MENGAPA: satu nilai ekstrem cukup untuk menggeser rata-rata
    # dan skala grafik; median, kuartil, dan daftar pencilan menunjukkan baris mana yang perlu dicek lebih dulu.
    with st.expander(sebaran.JUDUL):
        st.caption(sebaran.PENGANTAR)
        sb_tabel = muat_tabel_sebaran()
        if not sb_tabel:
            st.info(sebaran.TANPA_DATA)
        else:
            sb_nama = list(sb_tabel)
            sb_berkas = st.selectbox(
                "Berkas data", sb_nama, key="sebaran_berkas",
                index=sb_nama.index(sebaran.BERKAS_CONTOH) if sebaran.BERKAS_CONTOH in sb_nama else 0,
            )
            sb_df = sb_tabel[sb_berkas]
            sb_opsi = sebaran.kolom_angka(sb_df)
            sb_awal = sebaran.kolom_bawaan(sb_df)
            sb_kiri, sb_kanan = st.columns(2)
            sb_kolom = sb_kiri.selectbox("Kolom angka", sb_opsi, key="sebaran_kolom",
                                         index=sb_opsi.index(sb_awal) if sb_awal in sb_opsi else 0)
            sb_pengali = sb_kanan.radio("Batas pencilan", sebaran.PILIHAN_PENGALI, horizontal=True,
                                        key="sebaran_pengali", format_func=sebaran.format_pengali)
            sb_hasil = sebaran.ringkas(sb_df, sb_kolom, sb_pengali)
            st.caption(sebaran.teks_ringkasan(sb_hasil))
            aksesibel.tampilkan_grafik(st, "sebaran", sebaran.grafik(sb_df, sb_hasil, template=TEMPLATE),
                                       width="stretch", key="grafik_sebaran")
            st.dataframe(pd.DataFrame(sebaran.tabel_statistik(sb_hasil)), hide_index=True, width="stretch")
            sb_luar = sebaran.pencilan(sb_df, sb_hasil)
            if sb_luar.empty:
                st.info(sebaran.TANPA_PENCILAN)
            else:
                st.dataframe(sb_luar, hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh baris pencilan (.csv)", sebaran.csv_pencilan(sb_df, sb_hasil),
                                   sebaran.nama_berkas_csv(sb_berkas, sb_hasil), "text/csv", key="unduh_pencilan")
    # APA: tabel silang dua kolom kategori. MENGAPA: "berapa per X per Y?" butuh dua sumbu sekaligus, dan di spreadsheet
    # ini berarti pivot table manual yang mudah salah; di sini jumlah di tepi selalu utuh walau kategorinya dilipat.
    with st.expander(tabel_silang.JUDUL):
        st.caption(tabel_silang.PENGANTAR)
        ts_tabel = muat_tabel_silang()
        if not ts_tabel:
            st.info(tabel_silang.TANPA_DATA)
        else:
            ts_nama = list(ts_tabel)
            ts_berkas = st.selectbox(
                "Berkas data", ts_nama, key="silang_berkas",
                index=ts_nama.index(tabel_silang.BERKAS_CONTOH) if tabel_silang.BERKAS_CONTOH in ts_nama else 0,
            )
            ts_df = ts_tabel[ts_berkas]
            ts_baris_awal, ts_kolom_awal, ts_ukuran_awal, ts_angka_awal = tabel_silang.bawaan(ts_df)
            ts_sumbu = tabel_silang.kolom_silang(ts_df)
            ts_kiri, ts_kanan = st.columns(2)
            ts_baris = ts_kiri.selectbox("Baris", ts_sumbu, key="silang_baris", index=ts_sumbu.index(ts_baris_awal))
            ts_opsi_kolom = [s for s in ts_sumbu if s != ts_baris]
            ts_kolom = ts_kanan.selectbox("Kolom", ts_opsi_kolom, key="silang_kolom",
                                          index=ts_opsi_kolom.index(ts_kolom_awal) if ts_kolom_awal in ts_opsi_kolom else 0)
            ts_opsi_ukuran = tabel_silang.ukuran_tersedia(ts_df)
            ts_ukuran = ts_kiri.selectbox("Isi sel", ts_opsi_ukuran, key="silang_ukuran",
                                          index=ts_opsi_ukuran.index(ts_ukuran_awal))
            ts_angka = None
            if ts_ukuran != tabel_silang.BARIS:
                ts_opsi_angka = tabel_silang.kolom_angka(ts_df)
                ts_angka = ts_kanan.selectbox("Kolom angka", ts_opsi_angka, key="silang_angka",
                                              index=ts_opsi_angka.index(ts_angka_awal) if ts_angka_awal in ts_opsi_angka else 0)
            ts_maks = st.radio("Kategori per sumbu", tabel_silang.PILIHAN_MAKS, horizontal=True, key="silang_maks",
                               index=tabel_silang.PILIHAN_MAKS.index(tabel_silang.MAKS_KATEGORI))
            ts_hasil = tabel_silang.hitung(ts_df, ts_baris, ts_kolom, ts_ukuran, ts_angka, ts_maks)
            st.caption(tabel_silang.teks_ringkasan(ts_hasil))
            ts_mode = st.radio("Tampilan", tabel_silang.tampilan_tersedia(ts_hasil), horizontal=True, key="silang_tampilan")
            st.dataframe(tabel_silang.tabel_teks(ts_hasil, ts_mode), hide_index=True, width="stretch")
            if ts_hasil.jumlah_data:
                aksesibel.tampilkan_grafik(st, "silang", tabel_silang.grafik(ts_hasil, template=TEMPLATE),
                                           width="stretch", key="grafik_silang")
            st.download_button("⬇️ Unduh tabel silang (.csv)", tabel_silang.csv_silang(ts_hasil, ts_mode),
                               tabel_silang.nama_berkas_csv(ts_berkas, ts_hasil, ts_mode), "text/csv", key="unduh_silang")
    # APA: saring baris satu berkas data dengan syarat per kolom. MENGAPA: "tunjukkan hanya baris yang ..." adalah langkah
    # pertama sebelum menghitung apa pun, dan hasilnya harus bisa dibawa pulang sebagai CSV, bukan hanya dilihat di layar.
    with st.expander(penyaring.JUDUL):
        st.caption(penyaring.PENGANTAR)
        ps_tabel = muat_tabel_penyaring()
        if not ps_tabel:
            st.info(penyaring.TANPA_DATA)
        else:
            ps_nama = list(ps_tabel)
            ps_berkas = st.selectbox(
                "Berkas data", ps_nama, key="saring_berkas",
                index=ps_nama.index(penyaring.BERKAS_CONTOH) if penyaring.BERKAS_CONTOH in ps_nama else 0,
            )
            ps_df = ps_tabel[ps_berkas]
            ps_jenis = penyaring.jenis_kolom(ps_df)
            ps_kolom = st.multiselect("Kolom yang disaring", list(ps_jenis), key="saring_kolom",
                                      placeholder="pilih satu kolom atau lebih")
            ps_syarat = []
            for ps_k in ps_kolom:
                ps_seri = ps_df[ps_k]
                if ps_jenis[ps_k] == penyaring.ANGKA:
                    ps_bawah, ps_atas = penyaring.rentang(ps_seri)
                    if penyaring.bulat(ps_seri):
                        ps_bawah, ps_atas = int(ps_bawah), int(ps_atas)
                    if ps_bawah == ps_atas:
                        st.caption(f"{ps_k}: semua nilainya {penyaring.format_angka(ps_bawah)}, tidak perlu disaring.")
                        continue
                    ps_pilih = st.slider(f"{ps_k} (angka)", ps_bawah, ps_atas, (ps_bawah, ps_atas),
                                         key=f"saring_nilai_{ps_k}")
                    ps_syarat.append(penyaring.syarat_rentang(ps_k, *ps_pilih))
                elif ps_jenis[ps_k] == penyaring.KATEGORI:
                    ps_pilih = st.multiselect(f"{ps_k} (kategori)", penyaring.pilihan(ps_seri),
                                              key=f"saring_nilai_{ps_k}", placeholder="semua nilai")
                    if ps_pilih:
                        ps_syarat.append(penyaring.syarat_pilihan(ps_k, ps_pilih))
                else:
                    ps_kata = st.text_input(f"{ps_k} (teks)", key=f"saring_nilai_{ps_k}", placeholder="potongan kata")
                    if ps_kata.strip():
                        ps_syarat.append(penyaring.syarat_teks(ps_k, ps_kata))
            ps_hasil = penyaring.terapkan(ps_df, ps_syarat)
            st.caption(penyaring.teks_ringkasan(len(ps_df), len(ps_hasil), ps_syarat))
            if ps_syarat:
                st.dataframe(pd.DataFrame(penyaring.tabel_syarat(ps_syarat)), hide_index=True, width="stretch")
            st.dataframe(penyaring.tabel_tampil(ps_hasil), hide_index=True, width="stretch")
            if len(ps_hasil) > penyaring.MAKS_TAMPIL:
                st.caption(f"Hanya {penyaring.MAKS_TAMPIL} baris pertama yang tampil; berkas unduhannya memuat semua baris.")
            st.download_button("⬇️ Unduh hasil saringan (.csv)", penyaring.csv_hasil(ps_hasil),
                               penyaring.nama_berkas_csv(ps_berkas, ps_syarat), "text/csv", key="unduh_saringan")
    # APA: seberapa terpusat satu ukuran di segelintir kategori. MENGAPA: klasemen menunjukkan siapa yang terbesar, tetapi
    # belum menjawab apakah yang terbesar itu menguasai semuanya; diagram Pareto dan HHI menjawabnya dengan angka.
    with st.expander(konsentrasi.JUDUL):
        st.caption(konsentrasi.PENGANTAR)
        ks_tabel = muat_tabel_klasemen()
        if not ks_tabel:
            st.info(konsentrasi.TANPA_DATA)
        else:
            ks_nama = list(ks_tabel)
            ks_berkas = st.selectbox(
                "Berkas data", ks_nama, key="konsentrasi_berkas",
                index=ks_nama.index(konsentrasi.BERKAS_CONTOH) if konsentrasi.BERKAS_CONTOH in ks_nama else 0,
            )
            ks_df = ks_tabel[ks_berkas]
            ks_kategori_awal, ks_ukuran_awal, ks_angka_awal = konsentrasi.bawaan(ks_df)
            ks_opsi_kategori = klasemen.kolom_kategori(ks_df)
            ks_opsi_ukuran = [u for u in konsentrasi.UKURAN if u in klasemen.ukuran_tersedia(ks_df)]
            ks_kiri, ks_kanan = st.columns(2)
            ks_kategori = ks_kiri.selectbox("Kolom kategori", ks_opsi_kategori, key="konsentrasi_kategori",
                                            index=ks_opsi_kategori.index(ks_kategori_awal))
            ks_ukuran = ks_kanan.selectbox("Ukuran", ks_opsi_ukuran, key="konsentrasi_ukuran",
                                           index=ks_opsi_ukuran.index(ks_ukuran_awal))
            ks_angka = None
            if ks_ukuran == konsentrasi.TOTAL:
                ks_opsi_angka = klasemen.kolom_angka(ks_df)
                ks_angka = st.selectbox("Kolom angka", ks_opsi_angka, key="konsentrasi_angka",
                                        index=ks_opsi_angka.index(ks_angka_awal) if ks_angka_awal in ks_opsi_angka else 0)
            ks_target = st.radio("Target pangsa kumulatif (%)", konsentrasi.PILIHAN_TARGET, horizontal=True,
                                 key="konsentrasi_target", index=konsentrasi.PILIHAN_TARGET.index(konsentrasi.TARGET))
            try:
                ks_hasil = konsentrasi.hitung(ks_df, ks_kategori, ks_ukuran, ks_angka, ks_target)
            except ValueError as e:
                st.info(f"Konsentrasi tidak bisa dihitung: {e}.")
            else:
                st.caption(konsentrasi.teks_ringkasan(ks_hasil))
                aksesibel.tampilkan_grafik(st, "konsentrasi", konsentrasi.grafik(ks_hasil, template=TEMPLATE),
                                           deskripsi=konsentrasi.deskripsi(ks_hasil), width="stretch",
                                           key="grafik_konsentrasi")
                st.dataframe(pd.DataFrame(konsentrasi.tabel_kunci(ks_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh semua kategori (.csv)", konsentrasi.csv_konsentrasi(ks_hasil),
                                   "konsentrasi.csv", "text/csv", key="unduh_konsentrasi")
    # APA: klasemen kategori menurut satu ukuran. MENGAPA: "siapa yang paling besar?" adalah pertanyaan pertama pada
    # tabel apa pun, dan jawabannya tidak boleh bergantung pada pengurutan manual di spreadsheet.
    with st.expander(klasemen.JUDUL):
        st.caption(klasemen.PENGANTAR)
        kl_tabel = muat_tabel_klasemen()
        if not kl_tabel:
            st.info(klasemen.TANPA_DATA)
        else:
            kl_nama = list(kl_tabel)
            kl_berkas = st.selectbox(
                "Berkas data", kl_nama, key="klasemen_berkas",
                index=kl_nama.index(klasemen.BERKAS_CONTOH) if klasemen.BERKAS_CONTOH in kl_nama else 0,
            )
            kl_df = kl_tabel[kl_berkas]
            kl_kategori_awal, kl_ukuran_awal, kl_angka_awal = klasemen.bawaan(kl_df)
            kl_opsi_kategori = klasemen.kolom_kategori(kl_df)
            kl_opsi_ukuran = klasemen.ukuran_tersedia(kl_df)
            kl_kiri, kl_kanan = st.columns(2)
            kl_kategori = kl_kiri.selectbox("Kolom kategori", kl_opsi_kategori, key="klasemen_kategori",
                                            index=kl_opsi_kategori.index(kl_kategori_awal))
            kl_ukuran = kl_kanan.selectbox("Ukuran", kl_opsi_ukuran, key="klasemen_ukuran",
                                           index=kl_opsi_ukuran.index(kl_ukuran_awal))
            kl_angka = None
            if kl_ukuran != klasemen.BARIS:
                kl_opsi_angka = klasemen.kolom_angka(kl_df)
                kl_angka = st.selectbox("Kolom angka", kl_opsi_angka, key="klasemen_angka",
                                        index=kl_opsi_angka.index(kl_angka_awal) if kl_angka_awal in kl_opsi_angka else 0)
            kl_kiri, kl_kanan = st.columns(2)
            kl_n = kl_kiri.radio("Tampilkan", klasemen.PILIHAN_N, horizontal=True, key="klasemen_n",
                                 index=klasemen.PILIHAN_N.index(klasemen.N_BAWAAN))
            kl_arah = kl_kanan.radio("Urutan", klasemen.ARAH, horizontal=True, key="klasemen_arah")
            kl_hasil = klasemen.susun(kl_df, kl_kategori, kl_ukuran, kl_angka, kl_n, kl_arah)
            st.caption(klasemen.teks_ringkasan(kl_hasil))
            if kl_hasil.baris:
                aksesibel.tampilkan_grafik(st, "klasemen", klasemen.grafik(kl_hasil, template=TEMPLATE),
                                           width="stretch", key="grafik_klasemen")
                st.dataframe(pd.DataFrame(klasemen.tabel_klasemen(kl_hasil)), hide_index=True, width="stretch")
    # APA: naik turunnya satu ukuran dari periode pertama sampai terakhir. MENGAPA: membandingkan dua periode bisa
    # menyesatkan kalau salah satunya kebetulan ekstrem; di sini kelihatan juga jeda data dan periode yang belum penuh.
    with st.expander(tren_periode.JUDUL):
        st.caption(tren_periode.PENGANTAR)
        tp_tabel = muat_tabel_periode()
        if not tp_tabel:
            st.info(tren_periode.TANPA_DATA)
        else:
            tp_nama = list(tp_tabel)
            tp_berkas = st.selectbox(
                "Berkas data", tp_nama, key="tren_berkas",
                index=tp_nama.index(tren_periode.BERKAS_CONTOH) if tren_periode.BERKAS_CONTOH in tp_nama else 0,
            )
            tp_df = tp_tabel[tp_berkas]
            tp_jenis = dua_periode.kolom_waktu(tp_df)
            tp_ukuran_awal, tp_angka_awal = tren_periode.bawaan(tp_df)
            tp_kiri, tp_kanan = st.columns(2)
            tp_waktu = tp_kiri.selectbox("Kolom waktu", list(tp_jenis), key="tren_waktu")
            tp_opsi_ukuran = tren_periode.ukuran_tersedia(tp_df)
            tp_ukuran = tp_kanan.selectbox("Ukuran", tp_opsi_ukuran, key="tren_ukuran",
                                           index=tp_opsi_ukuran.index(tp_ukuran_awal))
            tp_angka = None
            if tp_ukuran != tren_periode.BARIS:
                tp_opsi_angka = dua_periode.kolom_angka(tp_df)
                tp_angka = st.selectbox("Kolom angka", tp_opsi_angka, key="tren_angka",
                                        index=tp_opsi_angka.index(tp_angka_awal) if tp_angka_awal in tp_opsi_angka else 0)
            tp_kelompok, tp_isi = tren_periode.KELOMPOK_BAWAAN.get(tp_berkas, (tren_periode.SEMUA, None))
            tp_opsi_kelompok = [tren_periode.SEMUA, *klasemen.kolom_kategori(tp_df)]
            tp_kiri, tp_kanan = st.columns(2)
            tp_kelompok = tp_kiri.selectbox("Persempit menurut", tp_opsi_kelompok, key="tren_kelompok",
                                            index=tp_opsi_kelompok.index(tp_kelompok))
            if tp_kelompok != tren_periode.SEMUA:
                tp_opsi_isi = tren_periode.nilai_kelompok(tp_df, tp_kelompok)
                tp_isi = tp_kanan.selectbox("Hanya", tp_opsi_isi, key="tren_isi",
                                            index=tp_opsi_isi.index(tp_isi) if tp_isi in tp_opsi_isi else 0)
                tp_df = tren_periode.pilih_kelompok(tp_df, tp_kelompok, tp_isi)
            tp_satuan_awal = dua_periode.satuan_bawaan(dua_periode.ke_waktu(tp_df[tp_waktu], tp_jenis[tp_waktu]),
                                                       tp_jenis[tp_waktu])
            tp_opsi_satuan = tren_periode.satuan_tersedia(tp_jenis[tp_waktu])
            tp_kiri, tp_kanan = st.columns(2)
            tp_satuan = tp_kiri.radio("Satuan periode", tp_opsi_satuan, horizontal=True, key="tren_satuan",
                                      index=tp_opsi_satuan.index(tp_satuan_awal))
            tp_jendela = tp_kanan.radio("Rata-rata bergerak (periode)", tren_periode.PILIHAN_JENDELA, horizontal=True,
                                        key="tren_jendela", index=tren_periode.PILIHAN_JENDELA.index(tren_periode.JENDELA),
                                        help="1 berarti tanpa rata-rata bergerak")
            try:
                tp_hasil = tren_periode.susun(tp_df, tp_waktu, tp_satuan, tp_ukuran, tp_angka, tp_jendela)
            except ValueError as e:
                st.info(f"Tren tidak bisa dihitung: {e}.")
            else:
                st.caption(tren_periode.teks_ringkasan(tp_hasil))
                aksesibel.tampilkan_grafik(st, "tren_periode", tren_periode.grafik(tp_hasil, template=TEMPLATE),
                                           deskripsi=tren_periode.deskripsi(tp_hasil), width="stretch",
                                           key="grafik_tren_periode")
                st.dataframe(pd.DataFrame(tren_periode.tabel_tren(tp_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh semua periode (.csv)", tren_periode.csv_tren(tp_hasil),
                                   "tren_per_periode.csv", "text/csv", key="unduh_tren")
    # APA: dua periode dari satu berkas data berdampingan. MENGAPA: pertanyaan "dibanding periode sebelumnya naik
    # atau turun?" bisa dijawab langsung dari data yang ada, tanpa mengunduh dan mengolahnya di spreadsheet.
    with st.expander(dua_periode.JUDUL):
        st.caption(dua_periode.PENGANTAR)
        bp_tabel = muat_tabel_periode()
        if not bp_tabel:
            st.info(dua_periode.TANPA_DATA)
        else:
            bp_nama = list(bp_tabel)
            bp_berkas = st.selectbox(
                "Berkas data", bp_nama, key="periode_berkas",
                index=bp_nama.index(dua_periode.BERKAS_CONTOH) if dua_periode.BERKAS_CONTOH in bp_nama else 0,
            )
            bp_df = bp_tabel[bp_berkas]
            bp_jenis = dua_periode.kolom_waktu(bp_df)
            bp_kolom = st.selectbox("Kolom waktu", list(bp_jenis), key="periode_kolom")
            bp_waktu = dua_periode.ke_waktu(bp_df[bp_kolom], bp_jenis[bp_kolom])
            bp_satuan = st.radio(
                "Satuan periode", dua_periode.SATUAN, horizontal=True, key="periode_satuan",
                index=dua_periode.SATUAN.index(dua_periode.satuan_bawaan(bp_waktu, bp_jenis[bp_kolom])),
            )
            bp_daftar = dua_periode.daftar_periode(bp_waktu, bp_satuan)
            bp_bawaan = dua_periode.periode_bawaan(bp_daftar)
            if bp_bawaan is None:
                st.info(dua_periode.TANPA_DATA)
            else:
                bp_label = [p.label for p in bp_daftar]
                bp_kiri, bp_kanan = st.columns(2)
                bp_a = dua_periode.cari_periode(bp_daftar, bp_kiri.selectbox(
                    "Periode A", bp_label, index=bp_label.index(bp_bawaan[0].label), key="periode_a"))
                bp_b = dua_periode.cari_periode(bp_daftar, bp_kanan.selectbox(
                    "Periode B", bp_label, index=bp_label.index(bp_bawaan[1].label), key="periode_b"))
                bp_baris = dua_periode.bandingkan(bp_df, bp_kolom, bp_a, bp_b)
                st.caption(dua_periode.teks_ringkasan(bp_baris, bp_a.label, bp_b.label))
                st.dataframe(pd.DataFrame(dua_periode.tabel_banding(bp_baris, bp_a.label, bp_b.label)),
                             hide_index=True, width="stretch")
    # APA: satu kotak pencarian untuk semua berkas data. MENGAPA: pertanyaan "kata ini ada di berkas mana?" tidak perlu
    # membuka berkas satu per satu.
    with st.expander(pencarian.JUDUL):
        st.caption(pencarian.PENGANTAR)
        kata_cari = st.text_input("Kata kunci", placeholder=f"contoh: {pencarian.CONTOH}", key="cari_data")
        if kata_cari.strip():
            tabel_cari = muat_tabel_pencarian()
            hasil_cari = pencarian.cari(tabel_cari, kata_cari)
            (st.success if hasil_cari else st.info)(pencarian.teks_ringkasan(hasil_cari, kata_cari, len(tabel_cari)))
            if hasil_cari:
                st.dataframe(pd.DataFrame(pencarian.tabel_hasil(hasil_cari)), hide_index=True, width="stretch")
                for cocokan in hasil_cari:
                    st.markdown(pencarian.contoh_markdown(cocokan, kata_cari))
    with st.expander(cuplikan.JUDUL):
        st.caption(cuplikan.PENGANTAR)
        cuplikan_lama = cuplikan.muat_cuplikan()
        if cuplikan_lama is None:
            st.info(cuplikan.TANPA_CUPLIKAN)
        else:
            daftar_perubahan = cuplikan.bandingkan(cuplikan_lama, cuplikan.buat_cuplikan())
            pesan = st.warning if cuplikan.ada_perubahan(daftar_perubahan) else st.success
            pesan(cuplikan.teks_ringkasan(daftar_perubahan, cuplikan_lama.get("dibuat")))
            st.dataframe(pd.DataFrame(cuplikan.tabel_perubahan(daftar_perubahan)), hide_index=True, width="stretch")

    # APA: kolom dari satu berkas data ditambahkan ke berkas lain lewat kode yang sama. MENGAPA: datanya terpecah ke
    # beberapa berkas, dan menggabungkannya di spreadsheet mudah menghilangkan atau melipatgandakan baris diam-diam.
    with st.expander(gabung_berkas.JUDUL):
        st.caption(gabung_berkas.PENGANTAR)
        gb_nama = list(muat_tabel_cetak(paket_data.tanda_isi()))
        if len(gb_nama) < 2:
            st.info(gabung_berkas.TANPA_DATA)
        else:
            gb_atas_kiri, gb_atas_kanan = st.columns(2)
            gb_utama = gb_atas_kiri.selectbox("Berkas utama", gb_nama, key="gabung_utama",
                                              index=gb_nama.index(gabung_berkas.BERKAS_KIRI))
            gb_opsi = [n for n in gb_nama if n != gb_utama]
            gb_pelengkap = gb_atas_kanan.selectbox(
                "Berkas pelengkap", gb_opsi, key="gabung_pelengkap",
                index=gb_opsi.index(gabung_berkas.BERKAS_KANAN) if gabung_berkas.BERKAS_KANAN in gb_opsi else 0,
            )
            gb_saran = {k.label: k for k in saran_kunci_gabung(paket_data.tanda_isi(), gb_utama, gb_pelengkap)}
            if not gb_saran:
                st.info(gabung_berkas.TANPA_KUNCI)
            else:
                gb_kunci = gb_saran[st.selectbox("Kolom yang dicocokkan (utama = pelengkap)", list(gb_saran),
                                                 key="gabung_kunci")]
                gb_cara = st.radio("Baris yang disimpan", gabung_berkas.CARA, horizontal=True, key="gabung_cara")
                try:
                    gb_hasil, gb_csv = susun_gabungan(paket_data.tanda_isi(), gb_utama, gb_pelengkap, gb_kunci.kiri,
                                                      gb_kunci.kanan, gb_cara)
                except ValueError as e:
                    st.info(f"Kedua berkas tidak bisa digabung: {e}.")
                else:
                    st.caption(gabung_berkas.teks_ringkasan(gb_hasil))
                    st.dataframe(gb_hasil.tabel.head(gabung_berkas.MAKS_TAMPIL), hide_index=True, width="stretch")
                    st.download_button("⬇️ Unduh hasil gabungan (.csv)", gb_csv,
                                       gabung_berkas.nama_berkas_csv(gb_utama, gb_pelengkap), "text/csv",
                                       key="unduh_gabungan")

    # APA: satu berkas data sebagai halaman HTML A4 yang siap dicetak. MENGAPA: mencetak aplikasinya langsung ikut
    # membawa menu dan tombol, dan tabelnya terpotong di tepi layar.
    with st.expander(halaman_cetak.JUDUL):
        st.caption(halaman_cetak.PENGANTAR)
        tabel_cetak = muat_tabel_cetak(paket_data.tanda_isi())
        if not tabel_cetak:
            st.info(halaman_cetak.TANPA_DATA)
        else:
            hc_nama = list(tabel_cetak)
            hc_berkas = st.selectbox(
                "Berkas data", hc_nama, key="cetak_berkas",
                index=hc_nama.index(halaman_cetak.BERKAS_CONTOH) if halaman_cetak.BERKAS_CONTOH in hc_nama else 0,
            )
            hc_df = tabel_cetak[hc_berkas]
            hc_kolom = st.multiselect("Kolom yang dicetak", list(hc_df.columns), halaman_cetak.kolom_bawaan(hc_df),
                                      key="cetak_kolom")
            hc_baris = st.radio("Baris pertama yang dicetak", halaman_cetak.PILIHAN_BARIS, horizontal=True,
                                index=halaman_cetak.PILIHAN_BARIS.index(halaman_cetak.BARIS_BAWAAN), key="cetak_baris")
            try:
                hc_cetak = halaman_cetak.siapkan(hc_df, hc_kolom, hc_baris)
            except ValueError as e:
                st.info(f"Halaman belum bisa dibuat: {e}.")
            else:
                st.caption(halaman_cetak.teks_ringkasan(hc_df, hc_cetak))
                st.download_button("⬇️ Unduh halaman cetak (.html)",
                                   susun_halaman_cetak(paket_data.tanda_isi(), hc_berkas, tuple(hc_kolom), hc_baris,
                                                       sitasi.hari_ini()),
                                   halaman_cetak.nama_berkas_html(hc_berkas), "text/html", key="unduh_cetak")

    # APA: semua berkas tabel di data/ dalam satu buku kerja Excel, satu lembar per berkas plus lembar Daftar isi.
    # MENGAPA: banyak orang lebih nyaman mengolah angka di spreadsheet daripada membuka belasan CSV satu per satu.
    with st.expander(ekspor_excel.JUDUL):
        st.caption(ekspor_excel.PENGANTAR)
        daftar_excel, buku_excel = muat_ekspor_excel(paket_data.tanda_isi())
        st.caption(ekspor_excel.teks_ringkasan(daftar_excel))
        if daftar_excel:
            st.dataframe(ekspor_excel.tabel_daftar(daftar_excel), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh semua tabel (.xlsx)", buku_excel, ekspor_excel.nama_berkas_excel(),
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key="unduh_excel")

    # APA: semua berkas data plus kamus, sumber, sitasi, dan lisensi dalam satu ZIP. MENGAPA: orang yang ingin
    # mengolah ulang angkanya cukup mengunduh sekali, lalu bisa mengecek keasliannya lewat MANIFEST.csv.
    with st.expander(paket_data.JUDUL):
        st.caption(paket_data.PENGANTAR)
        isi_paket, zip_paket = muat_paket_data(paket_data.tanda_isi())
        st.caption(paket_data.teks_ringkasan(isi_paket))
        st.dataframe(pd.DataFrame(paket_data.tabel_isi(isi_paket)), hide_index=True, width="stretch")
        if isi_paket:
            st.download_button("⬇️ Unduh paket data (.zip)", zip_paket, paket_data.nama_berkas_zip(), "application/zip",
                               key="unduh_paket_data")

    # APA: glosarium yang bisa dicari. MENGAPA: banyak singkatan teknis; pembaca baru bisa langsung mencari artinya.
    with st.expander(sitasi.JUDUL):
        st.markdown(sitasi.PENGANTAR)
        gaya_sitasi = st.radio("Gaya kutipan", sitasi.GAYA, horizontal=True, key="gaya_sitasi")
        tanggal_akses = sitasi.hari_ini()
        st.code(sitasi.sitasi_proyek(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.markdown("**Sumber data asli**")
        st.dataframe(pd.DataFrame(sitasi.tabel_sumber()), hide_index=True, width="stretch",
                     column_config={"Tautan": st.column_config.LinkColumn("Tautan")})
        st.code(sitasi.sitasi_sumber(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.download_button("⬇️ Unduh semua kutipan (.bib)", sitasi.berkas_bib(tanggal_akses),
                           sitasi.nama_berkas_bib(), "application/x-bibtex", key="unduh_bib")
    with st.expander("💡 Semua tips"):
        st.caption("Tips yang sama tampil bergiliran di atas setiap tab, satu per hari.")
        st.markdown(panduan.tips_markdown(LABEL_TAB))
    with st.expander("📖 Glosarium istilah"):
        kueri_istilah = st.text_input("Cari istilah", placeholder="contoh: plafon", key="cari_istilah")
        hasil_istilah = glosarium.cari_istilah(kueri_istilah)
        if not hasil_istilah:
            st.caption("Istilah tidak ditemukan. Coba kata lain.")
        for istilah, arti in hasil_istilah:
            st.markdown(f"**{istilah}**: {arti}")

    st.subheader("Cara kerja")
    st.markdown(
        """
```
USAspending API ──┐                                   ┌── src/sektor.py      instansi → sektor (aturan regex)
Contracts Finder ─┼─► scripts/kumpulkan_data.py ─► data/*.csv ─► src/muat_data.py ─► src/analisis.py ─► app.py
Frankfurter (ECB)─┘        (sekali seminggu via GitHub Actions)        kolom turunan      agregasi         Plotly + Streamlit
```

1. **Kumpulkan.** `scripts/kumpulkan_data.py` memanggil API pencarian USAspending dengan teks penerima "Palantir",
   lalu menyaring hanya entitas resmi Palantir (daftar putih nama). Pencarian teks juga menemukan perusahaan lain
   seperti *Palantir.net Inc* atau *Lonely Mountain Palantir Enterprises*, jadi penyaringan ini penting.
2. **Inggris.** Contracts Finder dicari dengan kata kunci "Palantir" untuk kontrak berstatus *Awarded*, lalu disaring:
   pemenangnya harus Palantir. Kontrak yang hanya *menyebut* Palantir (mis. migrasi keluar dari Palantir) dibuang.
3. **Rapikan.** `src/muat_data.py` menambahkan tahun kalender dan tahun fiskal AS, sektor, nama pendek instansi,
   tautan ke halaman resmi, dan konversi GBP→USD.
4. **Hitung.** `src/analisis.py` berisi fungsi murni (tanpa Streamlit) untuk agregasi per tahun, sektor, instansi,
   negara bagian, plafon vs realisasi, dan angka ringkasan. Semuanya diuji di `tests/`.
5. **Tampilkan.** `app.py` hanya mengatur tata letak dan grafik.
        """
    )
    aturan = pd.DataFrame([{"Instansi (regex)": a or "apa saja", "Sub-instansi (regex)": b or "apa saja", "Sektor": s}
                           for a, b, s in sektor.ATURAN_AS] + [{"Instansi (regex)": "lainnya", "Sub-instansi (regex)": "-",
                                                                "Sektor": sektor.SIPIL}])
    st.markdown("**Aturan sektor untuk instansi AS** (dicek dari atas, aturan pertama yang cocok menang)")
    st.dataframe(aturan, hide_index=True, width="stretch")
    belajar("Memanggil API USAspending sendiri",
            "API ini gratis dan tanpa key. Hasilnya dibagi per halaman (100 baris); `page_metadata.hasNext` memberi tahu "
            "apakah masih ada halaman berikutnya.",
            "import requests\n"
            "payload = {\n"
            "    'filters': {'recipient_search_text': ['Palantir'], 'award_type_codes': ['A', 'B', 'C', 'D']},\n"
            "    'fields': ['Action Date', 'Award ID', 'Transaction Amount', 'Awarding Sub Agency'],\n"
            "    'limit': 100, 'page': 1,\n"
            "}\n"
            "r = requests.post('https://api.usaspending.gov/api/v2/search/spending_by_transaction/', json=payload)\n"
            "r.json()['results'][:3]")
