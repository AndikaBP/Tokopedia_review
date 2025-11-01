
import os
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Tokopedia Reviews — 2019 Dashboard", page_icon="🛒", layout="wide")

# =====================
# THEME SWITCHER
# =====================
THEMES = {
    "Dark Neon": {
        "bg":"#0b1220","panel":"#0f172a","text":"#e2e8f0","muted":"#94a3b8","primary":"#10b981","accent":"#f59e0b",
        "grad1":"rgba(16,185,129,0.12)","grad2":"rgba(245,158,11,0.08)","border":"#1f2a44","card":"#0e1730"
    },
    "Glass Light": {
        "bg":"#f6f8fb","panel":"rgba(255,255,255,0.55)","text":"#0f172a","muted":"#475569","primary":"#2563eb","accent":"#22c55e",
        "grad1":"rgba(37,99,235,0.10)","grad2":"rgba(34,197,94,0.10)","border":"rgba(15,23,42,0.12)","card":"rgba(255,255,255,0.65)"
    },
    "Pastel Mint": {
        "bg":"#f1fff9","panel":"#ffffff","text":"#0b1b1b","muted":"#3f6b6b","primary":"#0ea5a5","accent":"#f59e0b",
        "grad1":"rgba(14,165,165,0.12)","grad2":"rgba(245,158,11,0.08)","border":"#cfe9e6","card":"#ffffff"
    },
    "Monochrome Clean": {
        "bg":"#f7f7f7","panel":"#ffffff","text":"#111827","muted":"#6b7280","primary":"#111827","accent":"#4b5563",
        "grad1":"rgba(0,0,0,0.04)","grad2":"rgba(0,0,0,0.03)","border":"#e5e7eb","card":"#ffffff"
    }
}

with st.sidebar:
    st.markdown("### 🎨 Theme")
    theme_name = st.selectbox("Pilih style", list(THEMES.keys()), index=0)
    t = THEMES[theme_name]

st.markdown(f"""
<style>
:root{{ --bg:{t['bg']}; --panel:{t['panel']}; --text:{t['text']}; --muted:{t['muted']}; --primary:{t['primary']}; --accent:{t['accent']}; --border:{t['border']}; --card:{t['card']}; }}
html, body, [data-testid="stAppViewContainer"]{{
  background:
    radial-gradient(60% 100% at 100% 0%, {t['grad1']}, transparent 40%),
    radial-gradient(60% 100% at 0% 100%, {t['grad2']}, transparent 40%),
    var(--bg) !important;
  color: var(--text);
}}
.block-container{{ padding-top:1rem; padding-bottom:3rem; }}
h1,h2,h3,h4,h5,h6{{ color:var(--text); }}
hr{{ border-color:var(--border); }}
.header-card{{
  backdrop-filter: blur(10px);
  background: linear-gradient(135deg, var(--panel), rgba(0,0,0,0));
  border: 1px solid var(--border); border-radius:18px; padding:18px 20px; box-shadow: 0 10px 25px rgba(0,0,0,0.10);
}}
.subtle{{ color: var(--muted); font-size:0.92rem; }}
.kpi{{ background: var(--card); border:1px solid var(--border); padding:14px 16px; border-radius:16px; }}
.card{{ background: var(--card); border:1px solid var(--border); padding:12px 14px; border-radius:16px; }}
a{{ color:var(--primary); text-decoration:none }}
a:hover{{ text-decoration:underline }}
[data-testid="stMetricDelta"] span{{ color: var(--primary)!important; }}
</style>
""", unsafe_allow_html=True)

# =====================
# DATA LOADER
# =====================
@st.cache_data(show_spinner=False)
def load_data(path: str) -> pd.DataFrame:
    encodings = ["utf-8", "latin-1"]
    last_err = None
    for enc in encodings:
        try:
            df = pd.read_csv(path, encoding=enc)
            break
        except Exception as e:
            last_err = e
    else:
        raise last_err
    rename_map = {c: c.strip().lower().replace(" ", "_") for c in df.columns}
    df = df.rename(columns=rename_map)
    if "rating" in df.columns: df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    if "sold"   in df.columns: df["sold"]   = pd.to_numeric(df["sold"], errors="coerce")
    if "category" in df.columns: df["category"] = df["category"].astype(str)
    if "text"     in df.columns: df["text"]     = df["text"].astype(str)
    df = df.dropna(subset=["rating"])
    return df

DEFAULT_PATH = "tokopedia-product-reviews-2019.csv"
data_path = st.sidebar.text_input("CSV path / filename", value=DEFAULT_PATH, help="Letakkan file CSV di folder yang sama saat deploy.")
df = load_data(data_path)

# =====================
# HEADER
# =====================
st.markdown('<div class="header-card">', unsafe_allow_html=True)
st.markdown(f"### 🛒 Tokopedia Product Reviews — 2019  ·  <span class='subtle'>{theme_name}</span>", unsafe_allow_html=True)
st.markdown('<div class="subtle">Dashboard interaktif untuk mengeksplor rating, kategori, dan penjualan berdasarkan ulasan pengguna.</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)
st.write("")

# =====================
# FILTERS
# =====================
st.sidebar.markdown("### 🔎 Filter")
cats = sorted(df["category"].dropna().unique().tolist()) if "category" in df.columns else []
cat_sel = st.sidebar.multiselect("Kategori", options=cats, default=cats[:5] if cats else [])
rating_range = st.sidebar.slider("Rentang Rating", min_value=float(np.nanmin(df["rating"])), max_value=float(np.nanmax(df["rating"])), value=(float(np.nanmin(df["rating"])), float(np.nanmax(df["rating"]))))
q = st.sidebar.text_input("Cari kata di teks ulasan", "")

df_f = df.copy()
if cat_sel:
    df_f = df_f[df_f["category"].isin(cat_sel)]
df_f = df_f[(df_f["rating"] >= rating_range[0]) & (df_f["rating"] <= rating_range[1])]
if q.strip():
    df_f = df_f[df_f["text"].str.contains(q, case=False, na=False)]

# =====================
# KPI
# =====================
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown('<div class="kpi">', unsafe_allow_html=True)
    st.metric("Total Ulasan", f"{len(df_f):,}")
    st.markdown('</div>', unsafe_allow_html=True)
with col2:
    st.markdown('<div class="kpi">', unsafe_allow_html=True)
    st.metric("Rata-rata Rating", f"{df_f['rating'].mean():.2f}")
    st.markdown('</div>', unsafe_allow_html=True)
with col3:
    st.markdown('<div class="kpi">', unsafe_allow_html=True)
    st.metric("Total Terjual (sum)", f"{int(np.nansum(df_f['sold'])):,}" if "sold" in df_f.columns else "—")
    st.markdown('</div>', unsafe_allow_html=True)
with col4:
    st.markdown('<div class="kpi">', unsafe_allow_html=True)
    st.metric("Kategori Aktif", f"{df_f['category'].nunique() if 'category' in df_f.columns else 0}")
    st.markdown('</div>', unsafe_allow_html=True)

st.write("")

# =====================
# VIS 1: Histogram
# =====================
st.subheader("Distribusi Rating")
hist = px.histogram(
    df_f, x="rating", nbins=5, marginal="rug",
    hover_data=["category", "product_name"] if "product_name" in df_f.columns else ["category"]
)
st.plotly_chart(hist, use_container_width=True)
st.markdown("> **Insight:** Lihat sebaran rating untuk mendeteksi bias (mis. dominan bintang 5) dan outlier bintang rendah.")

# =====================
# VIS 2: Avg rating per kategori
# =====================
if "category" in df_f.columns:
    st.subheader("Rata-rata Rating per Kategori")
    agg = df_f.groupby("category", as_index=False)["rating"].mean().sort_values("rating", ascending=False)
    bar = px.bar(agg, x="category", y="rating", hover_data={"category":True, "rating":":.2f"})
    bar.update_layout(xaxis_title="", yaxis_title="Avg Rating")
    st.plotly_chart(bar, use_container_width=True)
    st.markdown("> **Insight:** Kategori dengan rata-rata rating tinggi mengindikasikan kepuasan pelanggan yang konsisten.")

# =====================
# VIS 3: Total sold per kategori
# =====================
if "sold" in df_f.columns and "category" in df_f.columns:
    st.subheader("Total Terjual per Kategori")
    agg_sold = df_f.groupby("category", as_index=False)["sold"].sum().sort_values("sold", ascending=False)
    bar2 = px.bar(agg_sold, x="category", y="sold", hover_data={"category":True, "sold":":,"})
    bar2.update_layout(xaxis_title="", yaxis_title="Units Sold (sum)")
    st.plotly_chart(bar2, use_container_width=True)
    st.markdown("> **Insight:** Kategori dengan penjualan tertinggi bisa diprioritaskan untuk stok dan promosi.")

# =====================
# VIS 4: Scatter rating vs sold
# =====================
if "sold" in df_f.columns:
    st.subheader("Hubungan Rating vs Terjual (per Produk)")
    scatter = px.scatter(
        df_f, x="rating", y="sold",
        hover_data=[c for c in ["product_name","category","product_id","shop_id","product_url"] if c in df_f.columns],
        trendline="ols"
    )
    st.plotly_chart(scatter, use_container_width=True)
    st.markdown("> **Insight:** Cek apakah rating berkorelasi dengan jumlah terjual; titik outlier layak dievaluasi (produk laris meski rating rendah).")

# =====================
# VIS 5: Pie kategori
# =====================
if "category" in df_f.columns:
    st.subheader("Proporsi Ulasan per Kategori")
    pie = px.pie(df_f, names="category")
    st.plotly_chart(pie, use_container_width=True)
    st.markdown("> **Insight:** Menunjukkan fokus utama ulasan pengguna di kategori mana.")

# =====================
# RAW & DOWNLOAD
# =====================
with st.expander("Lihat Data Mentah (filtered)"):
    st.dataframe(df_f.head(1000), use_container_width=True)

@st.cache_data
def to_csv_bytes(df_in: pd.DataFrame) -> bytes:
    return df_in.to_csv(index=False).encode("utf-8")

st.download_button("⬇️ Download data terfilter (CSV)", data=to_csv_bytes(df_f), file_name="tokopedia_reviews_filtered.csv", mime="text/csv")

st.caption("Built with Streamlit + Plotly.")
