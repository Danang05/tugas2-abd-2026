import os
import plotly.express as px
import streamlit as st
from src import queries as q

# Ganti USERNAME setelah dataset diunggah ke HuggingFace.
SUMBER = os.environ.get("DATA_URL", "hf://datasets/USERNAME/cuaca-global/cuaca.parquet")

st.set_page_config(page_title="Cuaca 16 Negara", page_icon="🌦️", layout="wide")
st.title("🌦️ Dashboard Cuaca Stasiun di 16 Negara, 2015–2024")
st.caption("Sumber: NOAA GHCNh, subset modifikasi fmichonneau/hourly-weather. Waktu dalam UTC.")


@st.cache_resource
def buka():
    return q.koneksi(SUMBER)


@st.cache_data
def ambil(grup, provinsi, tahun):
    return q.agregasi(buka().cursor(), list(grup), list(provinsi), tahun)


@st.cache_data
def semua_negara():
    return q.daftar_negara(buka().cursor())


@st.cache_data
def model():
    return q.evaluasi_model(buka().cursor())


opsi = semua_negara()
prov = st.sidebar.multiselect("Negara (kosong = semua)", opsi)
th = st.sidebar.slider("Rentang tahun", 2015, 2024, (2015, 2024))
METRIK = {"Suhu rata-rata (°C)": "suhu", "Kelembapan (%)": "lembap", "Kecepatan angin (m/s)": "angin"}
label = st.sidebar.selectbox("Metrik", list(METRIK))
m = METRIK[label]
p, t = tuple(prov or opsi), th

total = ambil((), p, t)
if total["jumlah"][0] == 0:
    st.warning("Tidak ada data untuk filter ini.")
    st.stop()

k = st.columns(4)
k[0].metric("Jumlah observasi", f"{total['jumlah'][0]:,}")
k[1].metric("Suhu rata-rata", f"{total['suhu'][0]:.1f} °C")
k[2].metric("Suhu tertinggi", f"{total['suhu_maks'][0]:.1f} °C")
k[3].metric("Negara dipilih", len(p))


def tampil(fig, narasi):
    st.plotly_chart(fig, width="stretch")
    st.info(narasi)


def ujung(df, kolom, nilai):
    s = df.drop_nulls(nilai).sort(nilai)
    return (f"Tertinggi: **{s[kolom][-1]}** ({s[nilai][-1]:,.1f}). "
            f"Terendah: **{s[kolom][0]}** ({s[nilai][0]:,.1f}).")


tab1, tab2, tab3, tab4 = st.tabs(["Tren", "Wilayah", "Pola", "Model"])
with tab1:
    d = ambil(("tahun",), p, t)
    tampil(px.line(d, x="tahun", y=m, markers=True, title=f"Tren tahunan: {label}",
                   labels={m: label, "tahun": "Tahun"}), ujung(d, "tahun", m))
    b = ambil(("tahun", "bulan"), p, t)
    tampil(px.imshow(b.pivot(on="bulan", index="tahun", values=m).to_pandas().set_index("tahun"), aspect="auto",
                     title=f"Tahun × bulan: {label}", labels={"x": "Bulan", "y": "Tahun", "color": label}),
           ujung(ambil(("bulan",), p, t), "bulan", m))
with tab2:
    w = ambil(("negara",), p, t).sort(m)
    tampil(px.bar(w, x=m, y="negara", orientation="h", title=f"Peringkat negara: {label}",
                  labels={m: label, "negara": "Negara"}), ujung(w, "negara", m))
    s = ambil(("stasiun", "latitude", "longitude"), p, t).drop_nulls(m)
    tampil(px.scatter_geo(s, lat="latitude", lon="longitude", color=m, hover_name="stasiun",
                          title=f"Peta stasiun: {label}", labels={m: label}), ujung(s, "stasiun", m))
with tab3:
    j = ambil(("jam",), p, t)
    tampil(px.line(j, x="jam", y=m, markers=True, title=f"Pola per jam (UTC): {label}",
                   labels={m: label, "jam": "Jam UTC"}), ujung(j, "jam", m))
    c = ambil(("kategori",), p, t)
    top = c.sort("jumlah")
    tampil(px.pie(c, names="kategori", values="jumlah", hole=0.4, title="Komposisi kategori suhu (°C)"),
           f"Kategori terbanyak: **{top['kategori'][-1]}** ({100 * top['jumlah'][-1] / top['jumlah'].sum():.1f}%).")
with tab4:
    if t != (2015, 2024):
        st.caption("Evaluasi model selalu memakai latih 2015–2023 dan uji 2024.")
    semua = model()
    e = semua.filter(semua["negara"].is_in(p))
    a, z = e["rmse_model"].mean(), e["rmse_baseline"].mean()
    tampil(px.bar(e, x="negara", y=["rmse_model", "rmse_baseline"], barmode="group",
                  title="Galat prakiraan suhu tahun 2024", labels={"value": "RMSE (°C)", "negara": "Negara"}),
           f"Rata-rata RMSE antarnegara: model {a:.2f} °C vs baseline {z:.2f} °C ({100 * (z - a) / z:.0f}% lebih kecil).")
