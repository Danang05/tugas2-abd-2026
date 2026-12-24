
import os
import plotly.express as px
import streamlit as st
from src import queries as q

# ============================================================
# KONFIGURASI
# ============================================================

SUMBER = os.environ.get(
    "DATA_URL",
    "hf://datasets/ekadanang/cuaca-global/cuaca.parquet"
)

st.set_page_config(
    page_title="Weather Analytics | 16 Negara",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CUSTOM CSS - MODERN DARK DASHBOARD
# ============================================================

st.markdown("""
<style>

/* Background utama */
.stApp {
    background: linear-gradient(135deg, #0b1120 0%, #111827 55%, #0f172a 100%);
    color: #e5e7eb;
}

/* Area konten */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827 0%, #0b1120 100%);
    border-right: 1px solid #263449;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] label {
    color: #e2e8f0 !important;
}

/* Header */
.hero {
    background: linear-gradient(120deg, #172554, #0f766e);
    padding: 30px;
    border-radius: 22px;
    border: 1px solid rgba(56, 189, 248, 0.25);
    margin-bottom: 25px;
    box-shadow: 0 10px 35px rgba(0, 0, 0, 0.25);
}

.hero-title {
    font-size: 36px;
    font-weight: 800;
    color: #f8fafc;
    margin-bottom: 8px;
}

.hero-subtitle {
    color: #cbd5e1;
    font-size: 15px;
}

.hero-badge {
    display: inline-block;
    background: rgba(34, 211, 238, 0.15);
    color: #67e8f9;
    padding: 7px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 12px;
}

/* KPI Cards */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #1e293b, #172033);
    border: 1px solid #334155;
    padding: 20px;
    border-radius: 18px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.15);
    transition: all 0.25s ease;
}

[data-testid="stMetric"]:hover {
    border-color: #38bdf8;
    transform: translateY(-3px);
    box-shadow: 0 10px 25px rgba(14, 165, 233, 0.12);
}

[data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
    font-size: 14px !important;
}

[data-testid="stMetricValue"] {
    color: #f8fafc !important;
    font-size: 28px !important;
    font-weight: 800 !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
    border-bottom: 1px solid #334155;
}

.stTabs [data-baseweb="tab"] {
    background: #1e293b;
    border-radius: 12px 12px 0 0;
    color: #94a3b8;
    padding: 12px 20px;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    background: #164e63 !important;
    color: #67e8f9 !important;
}

/* Chart container */
[data-testid="stPlotlyChart"] {
    background: linear-gradient(145deg, #111c2e, #162033);
    padding: 12px;
    border-radius: 18px;
    border: 1px solid #263449;
}

/* Info box */
[data-testid="stAlert"] {
    border-radius: 12px;
}

/* Section title */
.section-title {
    font-size: 23px;
    font-weight: 750;
    color: #f1f5f9;
    margin-top: 12px;
    margin-bottom: 5px;
}

.section-desc {
    color: #94a3b8;
    font-size: 14px;
    margin-bottom: 18px;
}

/* Divider */
hr {
    border-color: #334155 !important;
}

/* Footer */
.footer {
    text-align: center;
    color: #64748b;
    font-size: 12px;
    padding: 25px 0 5px 0;
}

</style>
""", unsafe_allow_html=True)

# ============================================================
# HEADER
# ============================================================

st.markdown("""
<div class="hero">
    <div class="hero-badge">🌍 GLOBAL WEATHER ANALYTICS</div>
    <div class="hero-title">Weather Intelligence Dashboard</div>
    <div class="hero-subtitle">
        Eksplorasi data cuaca dari 16 negara selama periode 2015–2024.
        Analisis tren suhu, kelembapan, kecepatan angin, pola temporal,
        distribusi wilayah, dan evaluasi model prediksi.
    </div>
</div>
""", unsafe_allow_html=True)

# ============================================================
# DATABASE & CACHE
# ============================================================

@st.cache_resource
def buka():
    return q.koneksi(SUMBER)


@st.cache_data
def ambil(grup, provinsi, tahun):
    return q.agregasi(
        buka().cursor(),
        list(grup),
        list(provinsi),
        tahun
    )


@st.cache_data
def semua_negara():
    return q.daftar_negara(buka().cursor())


@st.cache_data
def model():
    return q.evaluasi_model(buka().cursor())


# ============================================================
# SIDEBAR FILTER
# ============================================================

st.sidebar.markdown("""
<div style="
    background:linear-gradient(135deg,#164e63,#172554);
    padding:18px;
    border-radius:16px;
    margin-bottom:20px;">
    <h2 style="color:#f8fafc;margin:0;">🌦️ Weather Control</h2>
    <p style="color:#cbd5e1;font-size:13px;margin-top:8px;">
        Atur parameter analisis cuaca
    </p>
</div>
""", unsafe_allow_html=True)

opsi = semua_negara()

prov = st.sidebar.multiselect(
    "🌍 Pilih Negara",
    opsi,
    help="Kosongkan untuk menampilkan seluruh negara."
)

th = st.sidebar.slider(
    "📅 Rentang Tahun",
    2015,
    2024,
    (2015, 2024)
)

METRIK = {
    "🌡️ Suhu rata-rata (°C)": "suhu",
    "💧 Kelembapan (%)": "lembap",
    "💨 Kecepatan angin (m/s)": "angin"
}

label = st.sidebar.selectbox(
    "📊 Pilih Metrik Analisis",
    list(METRIK.keys())
)

m = METRIK[label]

p, t = tuple(prov or opsi), th

st.sidebar.markdown("---")

st.sidebar.markdown("""
<div style="color:#64748b;font-size:12px;">
    <b>DATA SOURCE</b><br>
    NOAA GHCNh<br>
    Global Weather Dataset<br>
    2015–2024
</div>
""", unsafe_allow_html=True)

# ============================================================
# DATA
# ============================================================

total = ambil((), p, t)

if total["jumlah"][0] == 0:
    st.warning("⚠️ Tidak ada data untuk filter yang dipilih.")
    st.stop()

# ============================================================
# KPI CARDS
# ============================================================

st.markdown("""
<div class="section-title">📌 Ringkasan Statistik</div>
<div class="section-desc">
    Gambaran umum data cuaca berdasarkan filter yang dipilih.
</div>
""", unsafe_allow_html=True)

k = st.columns(4)

k[0].metric(
    "📊 Jumlah Observasi",
    f"{total['jumlah'][0]:,}"
)

k[1].metric(
    "🌡️ Suhu Rata-rata",
    f"{total['suhu'][0]:.1f} °C"
)

k[2].metric(
    "🔥 Suhu Tertinggi",
    f"{total['suhu_maks'][0]:.1f} °C"
)

k[3].metric(
    "🌍 Negara Terpilih",
    len(p)
)

st.markdown("---")

# ============================================================
# FUNGSI GRAFIK
# ============================================================

def tampil(fig, narasi):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color="#cbd5e1",
            size=12
        ),
        title=dict(
            font=dict(
                size=18,
                color="#f8fafc"
            ),
            x=0.02,
            xanchor="left"
        ),
        margin=dict(
            l=30,
            r=25,
            t=65,
            b=35
        ),
        hoverlabel=dict(
            bgcolor="#1e293b",
            font_color="#f8fafc"
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)"
        )
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(148,163,184,0.10)",
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(148,163,184,0.10)",
        zeroline=False
    )

    st.plotly_chart(
        fig,
        width="stretch",
        config={
            "displayModeBar": True,
            "displaylogo": False,
            "responsive": True
        }
    )

    st.info(f"💡 {narasi}")


def ujung(df, kolom, nilai):
    s = df.drop_nulls(nilai).sort(nilai)

    return (
        f"📈 Tertinggi: **{s[kolom][-1]}** "
        f"({s[nilai][-1]:,.1f}). "
        f"📉 Terendah: **{s[kolom][0]}** "
        f"({s[nilai][0]:,.1f})."
    )


# ============================================================
# TABS
# ============================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Tren",
    "🌍 Wilayah",
    "🕒 Pola",
    "🤖 Model"
])

# ============================================================
# TAB 1 - TREN
# ============================================================

with tab1:

    st.markdown("""
    <div class="section-title">📈 Analisis Tren Cuaca</div>
    <div class="section-desc">
        Perubahan kondisi cuaca berdasarkan waktu.
    </div>
    """, unsafe_allow_html=True)

    d = ambil(("tahun",), p, t)

    fig1 = px.line(
        d,
        x="tahun",
        y=m,
        markers=True,
        title=f"Tren Tahunan: {label}",
        labels={
            m: label,
            "tahun": "Tahun"
        },
        color_discrete_sequence=["#38bdf8"]
    )

    fig1.update_traces(
        line=dict(width=3),
        marker=dict(size=9)
    )

    tampil(
        fig1,
        ujung(d, "tahun", m)
    )

    b = ambil(("tahun", "bulan"), p, t)

    heatmap = (
        b.pivot(
            on="bulan",
            index="tahun",
            values=m
        )
        .to_pandas()
        .set_index("tahun")
    )

    fig2 = px.imshow(
        heatmap,
        aspect="auto",
        color_continuous_scale="Turbo",
        title=f"Heatmap Tahun × Bulan: {label}",
        labels={
            "x": "Bulan",
            "y": "Tahun",
            "color": label
        }
    )

    tampil(
        fig2,
        ujung(
            ambil(("bulan",), p, t),
            "bulan",
            m
        )
    )

# ============================================================
# TAB 2 - WILAYAH
# ============================================================

with tab2:

    st.markdown("""
    <div class="section-title">🌍 Analisis Wilayah</div>
    <div class="section-desc">
        Perbandingan karakteristik cuaca antarnegara dan lokasi stasiun.
    </div>
    """, unsafe_allow_html=True)

    w = ambil(("negara",), p, t).sort(m)

    fig3 = px.bar(
        w,
        x=m,
        y="negara",
        orientation="h",
        title=f"Perbandingan Antarnegara: {label}",
        labels={
            m: label,
            "negara": "Negara"
        },
        color=m,
        color_continuous_scale="Teal"
    )

    tampil(
        fig3,
        ujung(w, "negara", m)
    )

    s = ambil(
        ("stasiun", "latitude", "longitude"),
        p,
        t
    ).drop_nulls(m)

    fig4 = px.scatter_geo(
        s,
        lat="latitude",
        lon="longitude",
        color=m,
        hover_name="stasiun",
        title=f"Distribusi Stasiun Cuaca: {label}",
        labels={
            m: label
        },
        color_continuous_scale="Turbo"
    )

    fig4.update_geos(
        showcountries=True,
        countrycolor="#334155",
        showland=True,
        landcolor="#172033",
        showocean=True,
        oceancolor="#0b1120",
        showcoastlines=True,
        coastlinecolor="#475569"
    )

    tampil(
        fig4,
        ujung(s, "stasiun", m)
    )

# ============================================================
# TAB 3 - POLA
# ============================================================

with tab3:

    st.markdown("""
    <div class="section-title">🕒 Analisis Pola Temporal</div>
    <div class="section-desc">
        Identifikasi pola cuaca berdasarkan jam pengamatan dan kategori suhu.
    </div>
    """, unsafe_allow_html=True)

    j = ambil(("jam",), p, t)

    fig5 = px.line(
        j,
        x="jam",
        y=m,
        markers=True,
        title=f"Pola Cuaca per Jam (UTC): {label}",
        labels={
            m: label,
            "jam": "Jam UTC"
        },
        color_discrete_sequence=["#a78bfa"]
    )

    fig5.update_traces(
        line=dict(width=3),
        marker=dict(size=7)
    )

    tampil(
        fig5,
        ujung(j, "jam", m)
    )

    c = ambil(("kategori",), p, t)

    top = c.sort("jumlah")

    fig6 = px.pie(
        c,
        names="kategori",
        values="jumlah",
        hole=0.55,
        title="Komposisi Kategori Suhu (°C)",
        color_discrete_sequence=[
            "#38bdf8",
            "#818cf8",
            "#a78bfa",
            "#34d399",
            "#fbbf24",
            "#fb7185"
        ]
    )

    fig6.update_traces(
        textposition="inside",
        textinfo="percent+label",
        marker=dict(
            line=dict(
                color="#0f172a",
                width=3
            )
        )
    )

    tampil(
        fig6,
        f"Kategori terbanyak: **{top['kategori'][-1]}** "
        f"({100 * top['jumlah'][-1] / top['jumlah'].sum():.1f}%)."
    )

# ============================================================
# TAB 4 - MODEL
# ============================================================

with tab4:

    st.markdown("""
    <div class="section-title">🤖 Evaluasi Model Prediksi</div>
    <div class="section-desc">
        Perbandingan performa model prediksi suhu dengan baseline.
    </div>
    """, unsafe_allow_html=True)

    if t != (2015, 2024):
        st.caption(
            "ℹ️ Evaluasi model selalu menggunakan data latih "
            "2015–2023 dan data uji 2024."
        )

    semua = model()

    e = semua.filter(
        semua["negara"].is_in(p)
    )

    a = e["rmse_model"].mean()
    z = e["rmse_baseline"].mean()

    fig7 = px.bar(
        e,
        x="negara",
        y=[
            "rmse_model",
            "rmse_baseline"
        ],
        barmode="group",
        title="Perbandingan RMSE Prakiraan Suhu Tahun 2024",
        labels={
            "value": "RMSE (°C)",
            "negara": "Negara",
            "variable": "Jenis Model"
        },
        color_discrete_map={
            "rmse_model": "#38bdf8",
            "rmse_baseline": "#fb7185"
        }
    )

    tampil(
        fig7,
        f"Rata-rata RMSE antarnegara: "
        f"Model **{a:.2f} °C** vs Baseline **{z:.2f} °C** "
        f"({100 * (z - a) / z:.0f}% lebih kecil)."
    )

    # KPI model
    st.markdown("### 📊 Ringkasan Evaluasi Model")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "RMSE Model",
        f"{a:.2f} °C"
    )

    col2.metric(
        "RMSE Baseline",
        f"{z:.2f} °C"
    )

    col3.metric(
        "Perbaikan Model",
        f"{100 * (z - a) / z:.1f}%"
    )

# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.markdown("""
<div class="footer">
    🌦️ Weather Intelligence Dashboard |
    Data NOAA GHCNh |
    Global Weather Analytics 2015–2024
    <br><br>
    Developed with Python, Streamlit, Plotly & Polars
</div>
""", unsafe_allow_html=True)
