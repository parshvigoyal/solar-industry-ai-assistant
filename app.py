import math

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from PIL import Image

from utils import rooftop_analysis, solar_calculator, solar_data

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------

st.set_page_config(
    page_title="🌞 Solar Industry AI Assistant",
    layout="wide",
    page_icon="☀️"
)

# ---------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------

st.markdown("""
<style>

html, body, [class*="css"] {
    font-family: 'Segoe UI', sans-serif;
}

.main {
    background: linear-gradient(to bottom right, #0B1120, #111827);
    color: white;
}

h1, h2, h3, h4 {
    color: white;
}

.hero-box {
    background: linear-gradient(135deg, #1E3A8A, #059669);
    padding: 30px;
    border-radius: 25px;
    color: white;
    box-shadow: 0px 4px 20px rgba(0,0,0,0.4);
    margin-bottom: 25px;
}

.info-card {
    background-color: #161B22;
    padding: 20px;
    border-radius: 20px;
    border: 1px solid #30363D;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.3);
    margin-bottom: 20px;
}

.metric-card {
    background: linear-gradient(135deg, #111827, #1F2937);
    padding: 20px;
    border-radius: 18px;
    text-align: center;
    border: 1px solid #374151;
    box-shadow: 0px 4px 12px rgba(0,0,0,0.3);
}

.sidebar .sidebar-content {
    background-color: #111827;
}

.highlight {
    color: #34D399;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------
# HERO SECTION
# ---------------------------------------------------

st.markdown("""
<div class="hero-box">

# 🌞 Solar Industry AI Assistant

### ⚡ AI-Powered Rooftop Solar Intelligence Platform

Transform rooftop satellite imagery into:

 🏠 Rooftop & Obstacle Detection (OpenCV)  
 🔲 Real Panel Layout & Capacity  
 ☀️ PVGIS Solar Irradiance Analysis  
 💰 ROI & Financial Forecasting  
 🤖 AI-Based Solar Recommendations  
 📊 Smart Energy Insights  

</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------
# HOW TO USE
# ---------------------------------------------------

with st.expander("📘 How To Use The Solar Analysis Platform", expanded=False):

    st.markdown("""
### 🛰️ Step 1 — Upload a top-down rooftop image
A satellite or drone screenshot with the roof roughly in the centre and a
little ground around it works best.

### 📏 Step 2 — Set the image scale
Areas are only as accurate as the scale. Enter the ground resolution in
metres per pixel, or work it out from the map zoom level in the sidebar.

### ⚙️ Step 3 — Location and costs
Latitude and longitude fetch the solar yield from PVGIS. Tariff and
installed cost drive the savings and payback.

### 🔍 What the analysis does
- Separates the roof from its surroundings by colour (k-means in Lab)
- Marks skylights, tanks, stair rooms and shadows as obstacles, while
  ignoring harmless stains
- Keeps an edge walkway and a gap around obstacles
- Fits real panels on the remaining area, aligned with the roof
""")

# ---------------------------------------------------
# SIDEBAR
# ---------------------------------------------------

st.sidebar.markdown("# ⚙️ Solar Configuration")

st.sidebar.markdown("### 📍 Location")
latitude = st.sidebar.number_input(
    "Latitude", value=23.2513, format="%.6f",
    help="Rooftop latitude (default: Bhopal)")
longitude = st.sidebar.number_input(
    "Longitude", value=77.5250, format="%.6f",
    help="Rooftop longitude (default: Bhopal)")

st.sidebar.markdown("### 📏 Image scale")
scale_mode = st.sidebar.radio(
    "How do you know the scale?",
    ["Map zoom level", "Metres per pixel"],
    help="Google Maps, Bing and OpenStreetMap screenshots: use the zoom "
         "level. Drone images or other sources: enter metres per pixel.")
if scale_mode == "Map zoom level":
    zoom = st.sidebar.slider("Zoom level", 16.0, 22.0, 20.0, 0.5,
                             help="Visible in the map URL, e.g. ...,19z")
    dpr = st.sidebar.selectbox(
        "Screen scaling", [1.0, 1.25, 1.5, 2.0], index=0,
        help="Your display scaling when the screenshot was taken "
             "(Retina/HiDPI screens are usually 2).")
    m_per_px = rooftop_analysis.zoom_to_m_per_px(zoom, latitude, dpr)
    st.sidebar.caption(f"≈ {m_per_px:.3f} m per pixel")
else:
    m_per_px = st.sidebar.number_input(
        "Metres per pixel", value=0.10, min_value=0.005, max_value=2.0,
        step=0.01, format="%.3f")

st.sidebar.markdown("### 💰 Costs")
electricity_cost = st.sidebar.number_input(
    "⚡ Electricity Cost (₹/kWh)", value=8.0, step=0.1,
    help="Electricity tariff per kWh")
system_cost = st.sidebar.number_input(
    "🏗️ System Cost (₹/Watt)", value=55.0, step=1.0,
    help="Installed cost per watt peak")

with st.sidebar.expander("🔧 Advanced layout settings"):
    setback_m = st.number_input("Edge walkway (m)", 0.0, 3.0, 0.6, 0.1)
    obstacle_gap_m = st.number_input("Gap around obstacles (m)",
                                     0.0, 3.0, 0.5, 0.1)
    row_gap_m = st.number_input("Gap between panel rows (m)",
                                0.0, 3.0, 0.4, 0.1)
    panel_watt = st.number_input("Panel rating (Wp)", 200, 800, 550, 10)
    panel_len = st.number_input("Panel length (m)", 1.0, 3.0, 2.278, 0.01)
    panel_wid = st.number_input("Panel width (m)", 0.5, 2.0, 1.134, 0.01)
    system_loss = st.number_input("System losses (%)", 0.0, 40.0, 14.0, 1.0,
                                  help="Wiring, inverter, soiling, mismatch")

uploaded_file = st.file_uploader(
    "📷 Upload Rooftop Image", type=["png", "jpg", "jpeg"])

# ---------------------------------------------------
# NUMBER FORMATS (short, so metrics never get cut off)
# ---------------------------------------------------

def inr(x):
    """₹ in Indian units: ₹2.09 Cr, ₹46.9 L, ₹8,500."""
    if abs(x) >= 1e7:
        return f"₹{x / 1e7:,.2f} Cr"
    if abs(x) >= 1e5:
        return f"₹{x / 1e5:,.1f} L"
    return f"₹{x:,.0f}"


def energy(kwh):
    """kWh below 100,000, MWh above."""
    return f"{kwh / 1000:,.0f} MWh" if kwh >= 1e5 else f"{kwh:,.0f} kWh"


# ---------------------------------------------------
# CACHED WORK
# ---------------------------------------------------


@st.cache_data(show_spinner=False)
def run_analysis(image_bytes, m_per_px, setback_m, obstacle_gap_m,
                 panel_size, panel_watt, row_gap_m):
    import io
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    return rooftop_analysis.analyze_rooftop(
        img, m_per_px=m_per_px, setback_m=setback_m,
        obstacle_gap_m=obstacle_gap_m, panel_size_m=panel_size,
        panel_watt=panel_watt, row_gap_m=row_gap_m)


@st.cache_data(show_spinner=False, ttl=24 * 3600)
def fetch_yield(lat, lon, loss):
    return solar_data.get_pvgis_yield(round(lat, 4), round(lon, 4), loss)


# ---------------------------------------------------
# RECOMMENDATIONS (rule-based, from the measured numbers)
# ---------------------------------------------------

def build_recommendations(r, fin, pv):
    lines = []
    usable_share = r.usable_m2 / r.footprint_m2 if r.footprint_m2 else 0

    lines.append("### 🏠 Roof")
    if usable_share >= 0.55:
        lines.append(f"- {usable_share:.0%} of the roof is usable: a good "
                     "candidate for a large array.")
    elif usable_share >= 0.3:
        lines.append(f"- {usable_share:.0%} of the roof is usable. Obstacles "
                     "and edges take a fair share; check whether any can be "
                     "moved or raised structures used.")
    else:
        lines.append(f"- Only {usable_share:.0%} of the roof is usable. "
                     "Consider elevated mounting over obstacles, or check the "
                     "image scale and crop.")
    if r.obstacle_count:
        lines.append(f"- {r.obstacle_count} obstacles cover "
                     f"{r.obstacle_m2:.0f} m². Tall ones (tanks, stair rooms) "
                     "cast longer shadows in winter; keep panels clear of "
                     "them on the north side.")

    lines.append("### 🔲 System")
    lines.append(f"- {r.panel_count} × {int(panel_watt)} Wp panels = "
                 f"**{r.capacity_kwp:.1f} kWp**.")
    if pv:
        az = pv["azimuth"]
        facing = "south" if abs(az) <= 10 else (
            f"{abs(az)}° {'west' if az > 0 else 'east'} of south")
        lines.append(f"- Best fixed angle here: **{pv['tilt']}° tilt**, "
                     f"facing {facing}. Lower tilts (10–15°) need less row "
                     "spacing and wind load for a small loss in yield.")
    if r.capacity_kwp > 10:
        lines.append("- Above 10 kW, net-metering approval and a structural "
                     "check of the slab are usually required.")

    if fin:
        lines.append("### 💰 Money")
        pb = fin["payback_years"]
        if math.isfinite(pb):
            verdict = ("strong" if pb <= 5 else
                       "reasonable" if pb <= 8 else "slow")
            lines.append(f"- Payback in **{pb:.1f} years** ({verdict}).")
        lines.append(f"- About {inr(fin['lifetime_savings'])} saved over "
                     "25 years at today's tariff.")
        lines.append("- PM Surya Ghar and state subsidies can cut the "
                     "upfront cost for homes; check eligibility.")

    lines.append("### 🧹 Upkeep")
    lines.append("- Clean panels every 2–4 weeks in dusty months; dust can "
                 "cut output noticeably in central India's dry season.")
    lines.append("- Inspect wiring and inverter once a year.")
    return "\n".join(lines)


# ---------------------------------------------------
# MAIN ANALYSIS
# ---------------------------------------------------

if uploaded_file:

    image_bytes = uploaded_file.getvalue()
    with st.spinner("Analysing rooftop…"):
        r = run_analysis(image_bytes, float(m_per_px), float(setback_m),
                         float(obstacle_gap_m),
                         (float(panel_len), float(panel_wid)),
                         float(panel_watt), float(row_gap_m))

    for note in r.notes:
        st.warning(note)

    st.markdown("## 🛰️ Rooftop Analysis")
    c1, c2 = st.columns(2)
    with c1:
        st.image(r.overlay, caption="Panel layout on the roof",
                 width="stretch")
    with c2:
        st.image(r.zone_map, caption="Zones", width="stretch")
    st.markdown(
        "🟩 usable &nbsp; 🟥 obstacle &nbsp; 🟨 walkway / clearance &nbsp; "
        "⬛ outside roof &nbsp; 🟦 panels")

    a1, a2, a3, a4 = st.columns(4)
    a1.metric("🏠 Roof area", f"{r.footprint_m2:,.0f} m²")
    a2.metric("🚧 Obstacles", f"{r.obstacle_m2:,.0f} m²")
    a2.caption(f"{r.obstacle_count} found")
    a3.metric("✅ Usable area", f"{r.usable_m2:,.0f} m²")
    a4.metric("🔲 Panels", f"{r.panel_count}")
    a4.caption(f"{r.capacity_kwp:.1f} kWp")

    # ---------------------------------------------------
    # PVGIS + FINANCIALS
    # ---------------------------------------------------

    with st.spinner("Fetching solar data from PVGIS…"):
        pv = fetch_yield(latitude, longitude, float(system_loss))

    if pv is None:
        st.warning("⚠️ PVGIS could not be reached. Using a typical Indian "
                   "yield of 1,450 kWh per kWp per year instead.")
        specific_yield = 1450.0
    else:
        specific_yield = pv["specific_yield"]

    fin = solar_calculator.calc_financials(
        r.capacity_kwp, specific_yield, electricity_cost, system_cost)

    st.markdown("## ⚡ Solar Potential & Financial Insights")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("☀️ Annual energy", energy(fin["annual_kwh"]))
    m1.caption(f"{specific_yield:,.0f} kWh per kWp")
    m2.metric("💰 Installation cost", inr(fin["total_cost"]))
    m3.metric("📈 Annual savings", inr(fin["annual_savings"]))
    pb = fin["payback_years"]
    m4.metric("⏳ Payback", f"{pb:.1f} years" if math.isfinite(pb) else "—")

    # ---------------------------------------------------
    # CHARTS
    # ---------------------------------------------------

    if r.capacity_kwp > 0:
        g1, g2 = st.columns(2)
        months = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
        with g1:
            st.markdown("#### 📅 Monthly generation")
            fig, ax = plt.subplots(figsize=(6, 3))
            if pv:
                monthly = np.array(pv["monthly_kwh"]) * r.capacity_kwp
                ax.bar(range(12), monthly, color="#34D399")
                ax.set_xticks(range(12), months)
                ax.set_ylabel("kWh")
            else:
                ax.text(0.5, 0.5, "Monthly data needs PVGIS",
                        ha="center", va="center", transform=ax.transAxes)
                ax.set_axis_off()
            ax.spines[["top", "right"]].set_visible(False)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)
        with g2:
            st.markdown("#### 📈 Payback")
            fig, ax = plt.subplots(figsize=(6, 3))
            cum = np.cumsum(fin["yearly_savings"]) - fin["total_cost"]
            years = np.arange(1, len(cum) + 1)
            ax.plot(years, cum / 1e5, color="#34D399", lw=2)
            ax.axhline(0, color="#9CA3AF", lw=1)
            ax.set_xlabel("Year")
            ax.set_ylabel("Net position (₹ lakh)")
            ax.spines[["top", "right"]].set_visible(False)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

    # ---------------------------------------------------
    # RECOMMENDATIONS
    # ---------------------------------------------------

    recs = build_recommendations(r, fin, pv)
    st.markdown("## 🤖 Solar Recommendations")
    st.markdown(recs)

    # ---------------------------------------------------
    # REPORT
    # ---------------------------------------------------

    pv_line = (f"{specific_yield:,.0f} kWh/kWp/year (PVGIS, "
               f"{pv['database']}, tilt {pv['tilt']}°)" if pv else
               f"{specific_yield:,.0f} kWh/kWp/year (typical value; "
               "PVGIS unavailable)")
    report = f"""SOLAR INDUSTRY AI ASSISTANT REPORT
----------------------------------

Location: {latitude:.5f}, {longitude:.5f}
Image scale: {m_per_px:.3f} m per pixel

ROOF
Roof area:            {r.footprint_m2:,.1f} m²
Obstacles:            {r.obstacle_m2:,.1f} m² ({r.obstacle_count} found)
Usable area:          {r.usable_m2:,.1f} m²
Edge walkway:         {setback_m} m, obstacle gap: {obstacle_gap_m} m

SYSTEM
Panels:               {r.panel_count} x {int(panel_watt)} Wp ({panel_len} x {panel_wid} m)
Capacity:             {r.capacity_kwp:,.2f} kWp
Solar yield:          {pv_line}
Annual energy:        {fin['annual_kwh']:,.0f} kWh

FINANCIALS
Installation cost:    ₹{fin['total_cost']:,.0f}
Annual savings:       ₹{fin['annual_savings']:,.0f}
Payback:              {f"{pb:.1f} years" if math.isfinite(pb) else "n/a"}
25-year savings:      ₹{fin['lifetime_savings']:,.0f}

RECOMMENDATIONS
{recs.replace('### ', '').replace('**', '')}
"""

    st.download_button("📥 Download Full Solar Analysis Report", report,
                       "solar_report.txt", "text/plain")

else:

    st.info("📷 Upload a rooftop image to begin the analysis. "
            "Sample images are in the repository (e.g. Hostel LNCT.png).")
