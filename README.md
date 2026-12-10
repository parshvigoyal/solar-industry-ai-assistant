# 🌞 Solar Industry AI Assistant

> ### AI-Powered Rooftop Solar Analysis & Financial Estimation Platform  
> Built using **OpenCV, PVGIS and Streamlit**

**Live app:** [parshvigoyal-solar-ai.streamlit.app](https://parshvigoyal-solar-ai.streamlit.app/)

This is the first version of SolarIQ, rebuilt with classical OpenCV (no deep-learning model). The newer version, [SolarIQ Pro](https://github.com/parshvigoyal/solarIQ-pro-by-parshvi), lets you click a roof and segments it with MobileSAM.

---

## 🧭 Overview

**Solar Industry AI Assistant** is an intelligent web-based application that analyzes rooftop satellite images to estimate:

✅ Usable Rooftop Area  
✅ Annual Solar Energy Generation  
✅ Installation Cost  
✅ Annual Savings  
✅ ROI Payback Period  

The project combines:

- 🖼️ Computer Vision (OpenCV)
- ☀️ PVGIS Solar Irradiance Data
- 📊 Financial Modeling
- 🤖 AI-Powered Recommendations
- 🌐 Interactive Streamlit Dashboard

to deliver a complete rooftop solar analysis platform.

This system is mainly designed for:

🏫 Colleges  
🏢 Office Buildings  
🏬 Small Organizations  
🏠 Medium-Scale Rooftops  

rather than large city-scale GIS systems.

---

# 🎯 Project Goal

The goal of this project is to simplify rooftop solar assessment using AI and satellite imagery.

The system helps users:

- Detect rooftop regions automatically
- Estimate usable solar deployment area
- Analyze solar energy potential
- Calculate installation cost & savings
- Estimate ROI payback period
- Generate AI-powered solar recommendations

---

# ⚙️ System Workflow

## 1️⃣ Upload Rooftop Image
Upload a clear rooftop satellite/aerial image.

---

## 2️⃣ Enter Location & Cost Parameters

Users provide:

📍 Latitude & Longitude  
→ Used to fetch PVGIS solar irradiance data

⚡ Electricity Cost (₹/kWh)  
→ Used for annual savings calculation

💰 System Cost (₹/Watt)  
→ Used for installation cost estimation

---

## 3️⃣ Set the Image Scale

Areas are only as good as the scale, so the app asks for it:

📏 **Map zoom level** (Google Maps / Bing / OpenStreetMap screenshots)  
→ converted to metres per pixel for your latitude and screen scaling

📏 **Metres per pixel** (drone or other imagery)

---

## 4️⃣ Rooftop & Obstacle Detection (OpenCV)

A classical computer-vision pipeline, no deep-learning model:

1. **Edge-preserving smoothing** (bilateral filter) so concrete texture and stains stop looking like edges
2. **Colour clustering** (k-means in CIE Lab): the cluster that dominates the centre of the image is the roof material; similar colours are merged in
3. **Roof outline**: the main connected roof region with holes filled
4. **Obstacles vs. stains**: anything inside the outline that is not roof material is tested on colour contrast and edge sharpness. Skylights, water tanks, stair rooms and shadows become obstacles; soft, similar-coloured stains stay usable
5. **Usable area**: roof minus an edge walkway and a clearance gap around every obstacle, with slivers too thin for a panel removed
6. **Panel layout**: real-size modules (default 550 Wp, 2.278 × 1.134 m) packed on a grid aligned with the roof's main direction (found with `minAreaRect`), with row gaps for shading and cleaning

Output: a panel-layout overlay, a colour-coded zone map, and roof / obstacle / usable areas in m².

---

## 5️⃣ PVGIS Solar Yield

Using latitude & longitude, the app calls the **PVGIS PVcalc API** (EU Joint Research Centre), which returns:

☀️ Annual and monthly output per kWp at the optimal tilt and azimuth, with temperature and system losses included

If PVGIS cannot be reached, a typical Indian value of 1,450 kWh/kWp/year is used and the app says so.

---

## 6️⃣ Financial Analysis

All figures come from one number, the installed capacity from the panel layout:

💰 Installation Cost  
📈 Annual Savings  
⏳ Payback (with 0.5%/year panel degradation)  
💵 25-year Savings

---

## 7️⃣ Recommendations

Rule-based recommendations built from the measured results: how much of the roof is usable, obstacles, the best tilt for the location, payback, and upkeep.

---

## 8️⃣ Interactive Visualization & Report

✅ Panel layout overlay and zone map  
✅ Roof, obstacle and usable areas  
✅ Monthly generation chart  
✅ Payback chart  
✅ Downloadable text report

---

# 🧠 Technologies Used

| Technology | Purpose |
|---|---|
| OpenCV | Roof segmentation, obstacle detection, panel packing |
| NumPy | Image maths |
| PVGIS API | Location-based solar yield |
| Streamlit | Web application |
| Matplotlib | Charts |

---

# 📊 Core Calculations

```text
Capacity (kWp)      = Panels that fit × Panel rating (Wp) ÷ 1000
Annual Energy (kWh) = Capacity × PVGIS yield (kWh per kWp per year)
Installation Cost   = Capacity × 1000 × System cost per Wp
Annual Savings      = Annual Energy × Electricity tariff
Payback             = Year when cumulative savings reach the installation cost
```

---

# 🚀 Future Improvements

- 🧠 Deep Learning Rooftop Segmentation (U-Net / SAM)
- 🌍 Multi-language Interface
- ☁️ Better Satellite Image Calibration
- 📱 Mobile Responsive Dashboard
- 🛰️ Advanced GIS Mapping
- ☀️ Shadow casting from obstacle heights
- 📄 PDF Report Generation

---

# 👩‍💻 Author

## **Parshvi Goyal**

🎓 AIML Engineering Student  
☀️ AI Project Enthusiast

### 🔗 GitHub
https://github.com/parshvigoyal/solar-industry-ai-assistant

### 🌐 Streamlit Deployment
https://parshvigoyal-solar-ai.streamlit.app/

---

# ⭐ Final Project Summary

> Solar Industry AI Assistant is an AI-powered rooftop solar analysis platform that combines OpenCV rooftop and obstacle detection, real panel layout, PVGIS solar yield data, financial ROI modeling and data-driven recommendations to help users evaluate rooftop solar installation potential through an interactive Streamlit dashboard.