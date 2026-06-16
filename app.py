import streamlit as st
import pandas as pd
import joblib
import plotly.express as px
import os
import streamlit.components.v1 as components
 
# ================================
# CONFIG
# ================================
st.set_page_config(
    page_title="HydroInsight | Water Quality Analytics",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)
 
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
 
        html, body, [class*="css"], .stApp {
            font-family: 'Inter', sans-serif;
            background-color: #FFF0F3 !important;
            color: #4C0519 !important;
        }
 
        [data-testid="stSidebar"] {
            background-color: #FFE4E6 !important;
            border-right: 2px solid #FDA4AF !important;
            box-shadow: 4px 0 24px rgba(225, 29, 72, 0.05) !important;
        }
 
        .stSelectbox div[data-baseweb="select"] {
            background-color: #FFF1F2 !important;
            border: 2px solid #FBCFE8 !important;
            border-radius: 10px !important;
        }
        .stSelectbox div[data-baseweb="select"] > div {
            background-color: #FFF1F2 !important;
            color: #4C0519 !important;
        }
        ul[role="listbox"] { background-color: #FFF1F2 !important; border: 2px solid #FBCFE8 !important; }
        li[role="option"] { background-color: #FFF1F2 !important; color: #4C0519 !important; }
        li[role="option"]:hover { background-color: #FCE7F3 !important; color: #DB2777 !important; }
        .stSelectbox label p { color: #9D174D !important; font-weight: 600 !important; }
 
        .stNumberInput div[data-baseweb="input"] {
            background-color: #FFF1F2 !important;
            border: 2px solid #FBCFE8 !important;
            border-radius: 10px !important;
        }
        .stNumberInput input {
            color: #4C0519 !important;
            font-weight: 600 !important;
            background-color: #FFF1F2 !important;
            -webkit-text-fill-color: #4C0519 !important;
        }
        .stNumberInput button { background-color: #FFE4E6 !important; color: #9D174D !important; border: none !important; }
        .stNumberInput label p { color: #9D174D !important; font-weight: 600 !important; }
 
        .custom-card {
            background: #FFFFFF;
            border: 2px solid #FBCFE8;
            border-radius: 16px;
            padding: 24px;
            box-shadow: 0 4px 6px -1px rgba(225, 29, 72, 0.02);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            height: 100%;
        }
        .custom-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 15px -3px rgba(225, 29, 72, 0.1);
            border-color: #F472B6;
        }
        .card-label { font-size: 13px; font-weight: 600; color: #9D174D !important; text-transform: uppercase; letter-spacing: 0.05em; }
        .card-value { font-size: 32px; font-weight: 700; color: #4C0519 !important; margin-top: 8px; display: flex; align-items: center; gap: 10px; }
        .card-icon { font-size: 24px; padding: 8px; border-radius: 12px; }
 
        .stButton>button {
            width: 100%;
            background: linear-gradient(135deg, #EC4899 0%, #DB2777 100%) !important;
            color: #FFFFFF !important;
            border-radius: 10px !important;
            padding: 12px 24px !important;
            font-weight: 600 !important;
            font-size: 16px !important;
            border: none !important;
            box-shadow: 0 4px 12px rgba(236, 72, 153, 0.3) !important;
            transition: all 0.2s ease-in-out !important;
        }
        .stButton>button:hover {
            background: linear-gradient(135deg, #DB2777 0%, #BE185D 100%) !important;
            box-shadow: 0 6px 20px rgba(236, 72, 153, 0.4) !important;
            transform: translateY(-1px);
        }
 
        hr { margin: 32px 0 !important; border: 0 !important; border-top: 2px solid #FBCFE8 !important; }
        .stAlert { border-radius: 12px !important; border: 1px solid #FBCFE8 !important; }
 
        /* Perbaiki warna tab */
        .stTabs [data-baseweb="tab-list"] { background-color: #FFE4E6; border-radius: 10px; padding: 4px; }
        .stTabs [data-baseweb="tab"] { color: #9D174D !important; font-weight: 600; }
        .stTabs [aria-selected="true"] { background-color: #FFFFFF !important; border-radius: 8px; }
    </style>
""", unsafe_allow_html=True)
 
# ================================
# SIDEBAR
# ================================
st.sidebar.markdown("""
    <div style='padding: 10px 0; margin-bottom: 10px;'>
        <h2 style='color: #DB2777; font-weight: 700; font-size: 24px; letter-spacing: -0.02em; margin:0;'>💧 HydroInsight</h2>
        <p style='color: #9D174D; font-size: 13px; margin: 4px 0 0 0;'>Water Quality Analytics Platform</p>
    </div>
""", unsafe_allow_html=True)
st.sidebar.markdown("---")
 
menu = st.sidebar.selectbox(
    "📌 Navigasi Menu",
    ["Dashboard Platform", "Sistem Prediksi", "Informasi Project"]
)
 
# ================================
# FIX 1: LOAD MODEL DENGAN CACHING (tidak reload setiap interaksi)
# ================================
@st.cache_resource
def load_model():
    """Load model sekali, simpan di cache Streamlit."""
    required_files = ["model.pkl", "encoder.pkl", "target.pkl"]
    missing = [f for f in required_files if not os.path.exists(f)]
    if missing:
        return None, None, None, None
    model = joblib.load("model.pkl")
    encoder = joblib.load("encoder.pkl")
    target = joblib.load("target.pkl")
    # Load feature columns kalau ada (dari train_model.py versi baru)
    feature_cols = joblib.load("feature_columns.pkl") if os.path.exists("feature_columns.pkl") else None
    return model, encoder, target, feature_cols
 
@st.cache_data  # FIX 2: Cache data juga agar tidak re-read Excel tiap interaksi
def load_data():
    """Load dan preprocess data Excel sekali."""
    if not os.path.exists("data-kualitas-air-sungai-tahun-2023-komponen-data.xlsx"):
        return None
    df = pd.read_excel("data-kualitas-air-sungai-tahun-2023-komponen-data.xlsx")
    data = df.copy()
    # FIX 3: Konsisten dengan train_model.py — tambah .str.strip()
    data.columns = data.columns.str.strip().str.lower().str.replace(" ", "_")
    data["baku_mutu"] = pd.to_numeric(data["baku_mutu"], errors="coerce")
    data["hasil_pengukuran"] = pd.to_numeric(data["hasil_pengukuran"], errors="coerce")
    data = data.dropna(subset=["baku_mutu", "hasil_pengukuran"])
 
    def buat_status(row):
        if row["hasil_pengukuran"] <= row["baku_mutu"]:
            return "Aman"
        elif row["hasil_pengukuran"] <= row["baku_mutu"] * 2:
            return "Cemar Ringan"
        elif row["hasil_pengukuran"] <= row["baku_mutu"] * 5:
            return "Cemar Sedang"
        else:
            return "Cemar Berat"
 
    data["status_mutu_air"] = data.apply(buat_status, axis=1)
    return data
 
# Load semua resource
model, encoder, target, feature_cols = load_model()
data = load_data()
 
# FIX 4: Error handling global — tampilkan pesan jelas kalau file tidak ada
if data is None:
    st.error("⚠️ File data Excel tidak ditemukan. Pastikan file `data-kualitas-air-sungai-tahun-2023-komponen-data.xlsx` ada di direktori yang sama.")
    st.stop()
 
# Palet warna
color_discrete_map = {
    'Aman': '#22C55E',
    'Cemar Ringan': '#F472B6',
    'Cemar Sedang': '#D946EF',
    'Cemar Berat': '#881337'
}

def rapihin_grafik(fig):
    fig.update_layout(
        plot_bgcolor="#FFF0F3",
        paper_bgcolor="#FFF0F3",
        font=dict(color="#4C0519", size=13),
        title_font=dict(color="#9D174D", size=18),
        legend=dict(
            font=dict(color="#4C0519", size=13),
            title_font=dict(color="#4C0519", size=13)
        )
    )

    fig.update_xaxes(
        title_font=dict(color="#4C0519", size=14),
        tickfont=dict(color="#4C0519", size=12),
        gridcolor="#FBCFE8",
        zerolinecolor="#9D174D"
    )

    fig.update_yaxes(
        title_font=dict(color="#4C0519", size=14),
        tickfont=dict(color="#4C0519", size=12),
        gridcolor="#FBCFE8",
        zerolinecolor="#9D174D"
    )

    return fig
 
# ================================
# DASHBOARD
# ================================
if menu == "Dashboard Platform":
    st.markdown("<h1 style='color: #4C0519; font-weight: 700; letter-spacing: -0.02em; margin-bottom: 4px;'>📊 Dashboard Analisis Kualitas Air</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #9D174D; font-size: 15px;'>Pemantauan parameter fisikokimia dan sebaran geografis status mutu aliran sungai.</p>", unsafe_allow_html=True)
    st.markdown("---")
 
    # Metric Cards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""<div class="custom-card">
            <div class="card-label">Total Sampel</div>
            <div class="card-value"><span class="card-icon" style="background:#FCE7F3;color:#DB2777;">📊</span>{len(data):,}</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        aman_pct = round(len(data[data["status_mutu_air"] == "Aman"]) / len(data) * 100, 1)
        st.markdown(f"""<div class="custom-card">
            <div class="card-label">Sampel Aman</div>
            <div class="card-value"><span class="card-icon" style="background:#DCFCE7;color:#16A34A;">✅</span>{aman_pct}%</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div class="custom-card">
            <div class="card-label">Rerata Pengukuran</div>
            <div class="card-value"><span class="card-icon" style="background:#FEF3C7;color:#D97706;">🧪</span>{round(data["hasil_pengukuran"].mean(), 2)}</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        jumlah_sungai = data["nama_sungai"].nunique()
        st.markdown(f"""<div class="custom-card">
            <div class="card-label">Jumlah Sungai</div>
            <div class="card-value"><span class="card-icon" style="background:#EDE9FE;color:#7C3AED;">🌊</span>{jumlah_sungai}</div>
        </div>""", unsafe_allow_html=True)
 
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")
 
    # ── FILTER AREA ──────────────────────────────────────────────────────────
    st.markdown("<h4 style='font-weight: 600; color: #4C0519; margin-bottom: 12px;'>🔍 Filter Data</h4>", unsafe_allow_html=True)
 
    NAMA_BULAN = {
        1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
        5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
        9: "September", 10: "Oktober", 11: "November", 12: "Desember"
    }
    TAHUN_DATA = 2023  # Sesuai nama file dataset
 
    fcol1, fcol2 = st.columns(2)
 
    with fcol1:
        sungai = st.selectbox("💧 Pilih Sungai:", sorted(data["nama_sungai"].unique()))
 
    # Hitung bulan mana saja yang ada datanya (di seluruh dataset, bukan hanya sungai ini)
    # Kita filter per-sungai dulu untuk info jumlah sampel per bulan
    data_sungai_semua = data[data["nama_sungai"] == sungai]
    bulan_ada_data = sorted(
        data_sungai_semua["bulan_sampling"].dropna().unique().astype(int)
    )
    semua_bulan = list(range(1, 13))
    bulan_tidak_ada = [b for b in semua_bulan if b not in bulan_ada_data]
 
    with fcol2:
        # Opsi dropdown: hanya bulan yang ADA datanya + "Semua Bulan"
        # Label lengkap: nama bulan + tahun + jumlah sampel
        jumlah_per_bulan = (
            data_sungai_semua.groupby("bulan_sampling").size().to_dict()
        )
        bulan_options_label = ["🗓️ Semua Bulan 2023"] + [
            f"{NAMA_BULAN[b]} {TAHUN_DATA}  ({jumlah_per_bulan.get(b, 0)} sampel)"
            for b in bulan_ada_data
        ]
        bulan_options_nilai = [None] + bulan_ada_data  # mapping ke angka bulan
 
        bulan_sel_label = st.selectbox("📅 Filter Periode Sampling:", bulan_options_label)
        bulan_sel_num = bulan_options_nilai[bulan_options_label.index(bulan_sel_label)]
 
    # Info box: jelaskan bulan yang tidak ada datanya
    if bulan_tidak_ada:
        nama_bulan_kosong = ", ".join([f"**{NAMA_BULAN[b]}**" for b in bulan_tidak_ada])
        st.info(
            f"ℹ️ **Mengapa tidak semua bulan tersedia?**  \n"
            f"Dataset ini adalah hasil program **sampling periodik 2023** — pengambilan sampel air "
            f"sungai tidak dilakukan setiap bulan, melainkan hanya pada periode tertentu sesuai jadwal "
            f"pemantauan lingkungan Dinas terkait.  \n"
            f"Bulan yang **tidak ada data sampling** untuk sungai **{sungai}**: {nama_bulan_kosong}."
        )
 
    # Visual kalender ketersediaan sampling (12 kotak, hijau = ada data, abu = tidak ada)
    kotak_html = ""
    for b in semua_bulan:
        ada = b in bulan_ada_data
        aktif = bulan_sel_num == b
        bg = "#22C55E" if ada else "#E5E7EB"
        border = "3px solid #DB2777" if aktif else ("2px solid #16A34A" if ada else "2px solid #D1D5DB")
        warna_teks = "#FFFFFF" if ada else "#9CA3AF"
        singkatan = NAMA_BULAN[b][:3]
        jml = jumlah_per_bulan.get(b, 0)
        tooltip = f"{NAMA_BULAN[b]} {TAHUN_DATA}: {jml} sampel" if ada else f"{NAMA_BULAN[b]}: tidak ada data"
        kotak_html += f"""
            <div title="{tooltip}" style="
                display:inline-flex; flex-direction:column; align-items:center; justify-content:center;
                width:70px; height:60px; background:{bg}; border:{border}; border-radius:10px;
                margin:4px; cursor:{'pointer' if ada else 'not-allowed'}; opacity:{'1' if ada else '0.45'};
            ">
                <span style="font-size:11px; font-weight:700; color:{warna_teks};">{singkatan}</span>
                <span style="font-size:10px; color:{warna_teks}; margin-top:2px;">{'✓ '+str(jml) if ada else '—'}</span>
            </div>"""
 
    kalender_html = f"""
        <div style="margin: 12px 0 4px 0; font-family: Inter, sans-serif;">
            <p style="font-size:13px; color:#9D174D; font-weight:600; margin-bottom:8px;">
                📆 Kalender Ketersediaan Data Sampling 2023 — Sungai {sungai}
                <span style="color:#9CA3AF; font-weight:400;"> (hijau = ada data, abu = tidak ada)</span>
            </p>
            <div style="display:flex; flex-wrap:wrap; gap:2px;">
                {kotak_html}
            </div>
        </div>
    """
    components.html(kalender_html, height=110)
 
    st.markdown("<br>", unsafe_allow_html=True)
 
    # Terapkan filter data
    data_filter = data_sungai_semua.copy()
    if bulan_sel_num is not None:
        data_filter = data_filter[data_filter["bulan_sampling"] == bulan_sel_num]
 
    if data_filter.empty:
        st.warning(f"⚠️ Tidak ada data untuk Sungai **{sungai}** pada periode yang dipilih.")
        st.stop()
 
    # Banner periode aktif
    if bulan_sel_num is not None:
        st.markdown(f"""
            <div style="background:#FFF1F2; border:2px solid #FBCFE8; border-radius:12px;
                        padding:12px 20px; margin-bottom:8px; display:flex; align-items:center; gap:12px;">
                <span style="font-size:22px;">📅</span>
                <div>
                    <span style="font-weight:700; color:#9D174D; font-size:15px;">
                        Menampilkan data: {NAMA_BULAN[bulan_sel_num]} {TAHUN_DATA}
                    </span>
                    <span style="color:#4C0519; font-size:13px; margin-left:12px;">
                        {len(data_filter):,} sampel dari total {len(data_sungai_semua):,} sampel sungai ini
                    </span>
                </div>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div style="background:#FFF1F2; border:2px solid #FBCFE8; border-radius:12px;
                        padding:12px 20px; margin-bottom:8px; display:flex; align-items:center; gap:12px;">
                <span style="font-size:22px;">📅</span>
                <div>
                    <span style="font-weight:700; color:#9D174D; font-size:15px;">
                        Menampilkan semua data tahun 2023
                    </span>
                    <span style="color:#4C0519; font-size:13px; margin-left:12px;">
                        {len(data_filter):,} sampel · {len(bulan_ada_data)} periode sampling aktif
                    </span>
                </div>
            </div>
        """, unsafe_allow_html=True)
 
    st.markdown("---")
 
    col_g1, col_g2 = st.columns(2)
 
    with col_g1:
        st.markdown("<h4 style='font-weight: 600; color: #9D174D; margin-bottom: 15px;'>Distribusi Tingkat Mutu Air</h4>", unsafe_allow_html=True)
        
        fig = px.histogram(
            data_filter,
            x="status_mutu_air",
            color="status_mutu_air",
            color_discrete_map=color_discrete_map,
            category_orders={"status_mutu_air": ["Aman", "Cemar Ringan", "Cemar Sedang", "Cemar Berat"]}
        )

        fig.update_layout(
            plot_bgcolor="#FFF0F3",
            paper_bgcolor="#FFF0F3",
            xaxis_title="Klasifikasi Status",
            yaxis_title="Jumlah Sampel",
            showlegend=False,
            font=dict(family="Inter", size=13, color="#4C0519"),
            margin=dict(t=10, b=10, l=10, r=10)
        )

        fig.update_xaxes(
            title_font=dict(color="#4C0519", size=14),
            tickfont=dict(color="#4C0519", size=12),
            gridcolor="#FBCFE8"
        )

        fig.update_yaxes(
            title_font=dict(color="#4C0519", size=14),
            tickfont=dict(color="#4C0519", size=12),
            gridcolor="#FBCFE8"
        )

        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
 
    with col_g2:
        st.markdown("<h4 style='font-weight: 600; color: #9D174D; margin-bottom: 15px;'>Korelasi Baku Mutu vs Aktual</h4>", unsafe_allow_html=True)
        
        fig2 = px.scatter(
            data_filter,
            x="baku_mutu",
            y="hasil_pengukuran",
            color="status_mutu_air",
            color_discrete_map=color_discrete_map,
            hover_data=["nama_sungai", "parameter", "titik_sampel"]
        )

        fig2.update_layout(
            plot_bgcolor="#FFF0F3",
            paper_bgcolor="#FFF0F3",
            xaxis_title="Standar Baku Mutu",
            yaxis_title="Hasil Pengukuran",
            font=dict(family="Inter", size=13, color="#4C0519"),
            legend=dict(
                font=dict(color="#4C0519", size=13),
                title_font=dict(color="#4C0519", size=13)
            ),
            margin=dict(t=10, b=10, l=10, r=10)
        )

        fig2.update_xaxes(
            title_font=dict(color="#4C0519", size=14),
            tickfont=dict(color="#4C0519", size=12),
            gridcolor="#FBCFE8",
            zerolinecolor="#9D174D"
        )

        fig2.update_yaxes(
            title_font=dict(color="#4C0519", size=14),
            tickfont=dict(color="#4C0519", size=12),
            gridcolor="#FBCFE8",
            zerolinecolor="#9D174D"
        )

        st.plotly_chart(fig2, use_container_width=True, config={'displayModeBar': False})


    if bulan_sel_num is None:
        st.markdown("---")
        st.markdown("<h4 style='font-weight: 600; color: #9D174D; margin-bottom: 15px;'>📅 Tren Rata-rata Pengukuran per Bulan (2023)</h4>", unsafe_allow_html=True)
        
        tren = data_filter.groupby("bulan_sampling")["hasil_pengukuran"].mean().reset_index()
        tren["bulan_sampling"] = tren["bulan_sampling"].astype(int).map(NAMA_BULAN)
        
        fig_tren = px.line(
            tren,
            x="bulan_sampling",
            y="hasil_pengukuran",
            markers=True,
            line_shape="spline",
            color_discrete_sequence=["#EC4899"]
        )

        fig_tren.update_layout(
            plot_bgcolor="#FFF0F3",
            paper_bgcolor="#FFF0F3",
            xaxis_title="Bulan",
            yaxis_title="Rata-rata Hasil Pengukuran",
            font=dict(family="Inter", size=13, color="#4C0519"),
            margin=dict(t=10, b=10, l=10, r=10)
        )

        fig_tren.update_xaxes(
            title_font=dict(color="#4C0519", size=14),
            tickfont=dict(color="#4C0519", size=12),
            gridcolor="#FBCFE8",
            zerolinecolor="#9D174D"
        )

        fig_tren.update_yaxes(
            title_font=dict(color="#4C0519", size=14),
            tickfont=dict(color="#4C0519", size=12),
            gridcolor="#FBCFE8",
            zerolinecolor="#9D174D"
        )

        st.plotly_chart(fig_tren, use_container_width=True, config={'displayModeBar': False})
 
    st.markdown("---")
    st.markdown("<h4 style='font-weight: 600; color: #4C0519; margin-bottom: 15px;'>🗺️ Pemetaan Spasial Titik Sampling</h4>", unsafe_allow_html=True)

    # Copy data khusus untuk map supaya data asli tidak berubah
    map_filter = data_filter.copy()

    offset_lat = {
        "Aman": 0.0006,
        "Cemar Ringan": 0.0000,
        "Cemar Sedang": -0.0006,
        "Cemar Berat": 0.0000
    }

    offset_lon = {
        "Aman": 0.0000,
        "Cemar Ringan": 0.0006,
        "Cemar Sedang": 0.0000,
        "Cemar Berat": -0.0006
    }

    map_filter["lat_map"] = map_filter["lintang_selatan"] + map_filter["status_mutu_air"].map(offset_lat).fillna(0)
    map_filter["lon_map"] = map_filter["bujur_timur"] + map_filter["status_mutu_air"].map(offset_lon).fillna(0)

    fig_map = px.scatter_mapbox(
        map_filter,
        lat="lat_map",
        lon="lon_map",
        color="status_mutu_air",
        color_discrete_map=color_discrete_map,
        hover_name="nama_sungai",
        hover_data={
            "parameter": True,
            "status_mutu_air": True,
            "hasil_pengukuran": True,
            "lintang_selatan": True,
            "bujur_timur": True,
            "lat_map": False,
            "lon_map": False
        },
        zoom=11,
        height=550
    )

    fig_map.update_traces(
        marker=dict(size=12, opacity=0.75)
    )

    fig_map.update_layout(
        mapbox_style="open-street-map",
        margin={"r": 0, "t": 0, "l": 0, "b": 0},
        font=dict(family="Inter", size=13, color="#4C0519"),
        legend=dict(
            bgcolor="rgba(255, 240, 243, 0.95)",
            bordercolor="#FBCFE8",
            borderwidth=1,
            font=dict(color="#4C0519", size=13),
            title_font=dict(color="#4C0519", size=13)
        )
    )

    st.caption("Catatan: Marker pada peta diberi sedikit pergeseran visual agar beberapa status mutu air pada titik sampling yang sama tetap terlihat. Koordinat asli tetap ditampilkan pada detail data.")

    st.plotly_chart(fig_map, use_container_width=True, config={'displayModeBar': False})

    st.markdown("---")
    st.markdown("<h4 style='font-weight: 600; color: #9D174D; margin-bottom: 15px;'>📄 Lembar Data Terfilter</h4>", unsafe_allow_html=True)
    st.dataframe(data_filter, use_container_width=True)
    
# ================================
# PREDIKSI
# ================================
elif menu == "Sistem Prediksi":
    st.markdown("<h1 style='color: #4C0519; font-weight: 700; letter-spacing: -0.02em;'>🔮 Sistem Prediksi Kualitas Air</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #9D174D; font-size: 15px;'>Klasifikasi otomatis tingkat pencemaran air menggunakan model Random Forest.</p>", unsafe_allow_html=True)
    st.markdown("---")
 
    # FIX 7: Error handling untuk model yang belum dilatih
    if model is None:
        st.error("⚠️ File model tidak ditemukan. Jalankan `train_model.py` terlebih dahulu untuk melatih model.")
        st.stop()
 
    st.markdown("<h4 style='font-weight: 600; color: #4C0519;'>📋 Input Parameter</h4>", unsafe_allow_html=True)
    
    # FIX 8: Input prediksi yang NYATA — semua field bisa diisi user, bukan hardcode
    col1, col2 = st.columns(2)
    with col1:
        nama_sungai_pred = st.selectbox("🌊 Nama Sungai", sorted(data["nama_sungai"].unique()))
        jenis_param_pred = st.selectbox("🔬 Jenis Parameter", sorted(data["jenis_parameter"].unique()))
        bulan_pred = st.selectbox("📅 Bulan Sampling", list(range(1, 13)),
                                   format_func=lambda x: ["Jan","Feb","Mar","Apr","Mei","Jun",
                                                           "Jul","Agu","Sep","Okt","Nov","Des"][x-1])
 
    with col2:
        # Filter titik sampel berdasarkan sungai yang dipilih
        titik_options = sorted(data[data["nama_sungai"] == nama_sungai_pred]["titik_sampel"].unique())
        titik_pred = st.selectbox("📍 Titik Sampel", titik_options)
        
        # Filter parameter berdasarkan jenis yang dipilih
        param_options = sorted(data[data["jenis_parameter"] == jenis_param_pred]["parameter"].unique())
        param_pred = st.selectbox("🧪 Parameter", param_options)
 
    st.markdown("<br>", unsafe_allow_html=True)
    col3, col4 = st.columns(2)
    with col3:
        baku_mutu_pred = st.number_input("📏 Batas Baku Mutu (Standar)", min_value=0.0, value=1.0, step=0.1)
    with col4:
        hasil_pred_input = st.number_input("🔭 Hasil Pengukuran Aktual", min_value=0.0, value=1.0, step=0.1)
 
    # Ambil koordinat otomatis dari data (rata-rata titik sampel tersebut)
    koordinat = data[
        (data["nama_sungai"] == nama_sungai_pred) &
        (data["titik_sampel"] == titik_pred)
    ][["lintang_selatan", "bujur_timur"]].mean()
 
    st.markdown("<br>", unsafe_allow_html=True)
    tombol_prediksi = st.button("🚀 Jalankan Komputasi Klasifikasi")
 
    if tombol_prediksi:
        # FIX 9: Validasi input sebelum prediksi
        if baku_mutu_pred == 0:
            st.warning("⚠️ Nilai Baku Mutu tidak boleh 0.")
        else:
            data_baru = pd.DataFrame({
                "bulan_sampling": [bulan_pred],
                "nama_sungai": [nama_sungai_pred],
                "titik_sampel": [titik_pred],
                "lintang_selatan": [koordinat.get("lintang_selatan", -6.2)],
                "bujur_timur": [koordinat.get("bujur_timur", 106.8)],
                "jenis_parameter": [jenis_param_pred],
                "parameter": [param_pred],
                "baku_mutu": [baku_mutu_pred],
                "hasil_pengukuran": [hasil_pred_input]
            })
 
            # FIX 10: Tangani nilai yang tidak dikenal encoder dengan aman
            for col in data_baru.select_dtypes(include="object").columns:
                if col in encoder:
                    try:
                        data_baru[col] = encoder[col].transform(data_baru[col].astype(str))
                    except ValueError as e:
                        st.error(f"⚠️ Nilai '{data_baru[col].iloc[0]}' pada kolom '{col}' tidak dikenal oleh model. Gunakan nilai dari data training.")
                        st.stop()
 
            with st.spinner("⚙️ Menghitung probabilitas kelas..."):
                pred = model.predict(data_baru)
                # Tampilkan probabilitas tiap kelas kalau model support
                try:
                    proba = model.predict_proba(data_baru)[0]
                    proba_dict = dict(zip(target.classes_, proba))
                except Exception:
                    proba_dict = None
 
            hasil_pred = target.inverse_transform(pred)
 
            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown("<h4 style='font-weight: 600; color: #4C0519;'>📋 Hasil Inferensi Model</h4>", unsafe_allow_html=True)
 
            if hasil_pred[0] == "Aman":
                st.markdown("""
                    <div style="background-color: #E8F5E9; border-left: 6px solid #4CAF50; padding: 20px; border-radius: 12px;">
                        <h3 style="color: #2E7D32; margin: 0 0 8px 0; font-weight:700;">✅ Kondisi: Aman (Memenuhi Standar)</h3>
                        <p style="color: #1B5E20; margin: 0; font-size:15px;">Sampel berada di bawah batas ambang. Ekosistem sungai dalam kondisi sehat.</p>
                    </div>
                """, unsafe_allow_html=True)
            elif hasil_pred[0] == "Cemar Ringan":
                st.markdown("""
                    <div style="background-color: #FFFDE7; border-left: 6px solid #FBC02D; padding: 20px; border-radius: 12px;">
                        <h3 style="color: #F57F17; margin: 0 0 8px 0; font-weight:700;">⚠️ Kondisi: Tercemar Ringan</h3>
                        <p style="color: #E65100; margin: 0; font-size:15px;">Indikator melebihi standar baku mutu. Diperlukan pengawasan berkala.</p>
                    </div>
                """, unsafe_allow_html=True)
            elif hasil_pred[0] == "Cemar Sedang":
                st.markdown("""
                    <div style="background-color: #FFF3E0; border-left: 6px solid #FF6D00; padding: 20px; border-radius: 12px;">
                        <h3 style="color: #E65100; margin: 0 0 8px 0; font-weight:700;">🔶 Kondisi: Tercemar Sedang</h3>
                        <p style="color: #BF360C; margin: 0; font-size:15px;">Konsentrasi polutan signifikan di atas batas. Perlu tindakan penanganan segera.</p>
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                    <div style="background-color: #FFF1F2; border-left: 6px solid #F43F5E; padding: 20px; border-radius: 12px;">
                        <h3 style="color: #9F1239; margin: 0 0 8px 0; font-weight:700;">❌ Kondisi: {hasil_pred[0]}</h3>
                        <p style="color: #4C0519; margin: 0; font-size:15px;">Pencemaran ekstrem! Dibutuhkan intervensi teknis dan evaluasi ketat sumber limbah.</p>
                    </div>
                """, unsafe_allow_html=True)
 
            # FIX 11: Tampilkan probabilitas tiap kelas (insight tambahan)
            if proba_dict:
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("<h4 style='font-weight: 600; color: #4C0519;'>📊 Probabilitas Tiap Kelas</h4>", unsafe_allow_html=True)
                proba_df = pd.DataFrame({
                    "Status": list(proba_dict.keys()),
                    "Probabilitas (%)": [round(v * 100, 2) for v in proba_dict.values()]
                }).sort_values("Probabilitas (%)", ascending=False)
 
                fig_proba = px.bar(
                    proba_df, x="Status", y="Probabilitas (%)",
                    color="Status", color_discrete_map=color_discrete_map,
                    text="Probabilitas (%)"
                )
                fig_proba.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    showlegend=False, font=dict(family="Inter", size=12, color="#4C0519"),
                    margin=dict(t=20, b=10, l=10, r=10)
                )
                fig_proba.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
                st.plotly_chart(fig_proba, use_container_width=True, config={'displayModeBar': False})
 
# ================================
# INFORMASI
# ================================
elif menu == "Informasi Project":
    st.markdown("<h1 style='color: #4C0519; font-weight: 700; letter-spacing: -0.02em;'>📖 Informasi & Dokumentasi Sistem</h1>", unsafe_allow_html=True)
    st.markdown("---")
 
    st.markdown("""
    Sistem monitoring ini mengotomatisasi evaluasi baku mutu air permukaan menggunakan algoritma 
    **Random Forest** untuk klasifikasi multi-kelas tingkat pencemaran.
 
    ### 🚀 Fitur Sistem:
    * **Dashboard Analitik** — Visualisasi distribusi, korelasi, dan tren bulanan kualitas air.
    * **Filter Interaktif** — Filter berdasarkan sungai dan bulan sampling.
    * **Peta GIS** — Visualisasi spasial titik sampling berbasis OpenStreetMap.
    * **Prediksi Real-time** — Input parameter aktual untuk klasifikasi instan dengan probabilitas kelas.
 
    ### 🏷️ Skala Status Kualitas Air:
    """)
 
    st.markdown("""
    <table style="width:100%; border-collapse: collapse; margin-top: 16px; background: #FFFFFF; border: 2px solid #FBCFE8; border-radius: 12px; overflow: hidden;">
      <thead>
        <tr style="background-color: #FFE4E6; border-bottom: 2px solid #FBCFE8;">
          <th style="padding: 16px; text-align: left; font-weight: 600; color: #9D174D;">Klasifikasi</th>
          <th style="padding: 16px; text-align: left; font-weight: 600; color: #9D174D;">Kondisi</th>
          <th style="padding: 16px; text-align: left; font-weight: 600; color: #9D174D;">Rentang Nilai</th>
        </tr>
      </thead>
      <tbody>
        <tr style="border-bottom: 1px solid #FBCFE8;">
          <td style="padding: 16px; font-weight: 700; color: #22C55E;">✅ Aman</td>
          <td style="padding: 16px; color: #4C0519;">Memenuhi standar baku mutu</td>
          <td style="padding: 16px; color: #4C0519;">Aktual ≤ Baku Mutu</td>
        </tr>
        <tr style="border-bottom: 1px solid #FBCFE8;">
          <td style="padding: 16px; font-weight: 700; color: #F472B6;">⚠️ Cemar Ringan</td>
          <td style="padding: 16px; color: #4C0519;">Sedikit melebihi standar</td>
          <td style="padding: 16px; color: #4C0519;">Baku Mutu < Aktual ≤ 2× Baku Mutu</td>
        </tr>
        <tr style="border-bottom: 1px solid #FBCFE8;">
          <td style="padding: 16px; font-weight: 700; color: #D946EF;">🔶 Cemar Sedang</td>
          <td style="padding: 16px; color: #4C0519;">Signifikan di atas standar</td>
          <td style="padding: 16px; color: #4C0519;">2× < Aktual ≤ 5× Baku Mutu</td>
        </tr>
        <tr>
          <td style="padding: 16px; font-weight: 700; color: #881337;">❌ Cemar Berat</td>
          <td style="padding: 16px; color: #4C0519;">Pencemaran ekstrem</td>
          <td style="padding: 16px; color: #4C0519;">Aktual > 5× Baku Mutu</td>
        </tr>
      </tbody>
    </table>
    """, unsafe_allow_html=True)