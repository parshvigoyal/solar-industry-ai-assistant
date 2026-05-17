# 🌞 Solar Industry AI Assistant

> ### AI-Powered Rooftop Solar Analysis & Financial Estimation Platform  
> Built using **OpenCV, PVGIS, Streamlit, and Generative AI**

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

## 3️⃣ Rooftop Segmentation (OpenCV)

The system:

- Converts image to grayscale
- Detects rooftop edges
- Extracts rooftop contours
- Generates rooftop segmentation mask
- Estimates usable rooftop area

---

## 4️⃣ PVGIS Solar Irradiance Analysis

Using latitude & longitude, the project fetches:

☀️ Location-based hourly solar irradiance data  
from:

### PVGIS (Photovoltaic Geographical Information System)

This helps estimate realistic solar generation.

---

## 5️⃣ Solar Energy Estimation

Using:

- Usable rooftop area
- Irradiance data
- Solar panel assumptions

the system estimates:

✅ Annual Solar Energy Generation (kWh)  
✅ Possible Solar System Size (kWp)

---

## 6️⃣ Financial Analysis

The project calculates:

💰 Installation Cost  
📈 Annual Savings  
⏳ ROI Payback Period

to evaluate solar feasibility.

---

## 7️⃣ AI Recommendation Engine

Using Hugging Face AI integration, the system generates:

🤖 Installation Recommendations  
🛠️ Maintenance Suggestions  
📊 Financial Insights  
☀️ Solar Deployment Guidance

---

## 8️⃣ Interactive Visualization & Report

The application displays:

✅ Uploaded Rooftop Image  
✅ Rooftop Segmentation Mask  
✅ Solar Suitability Insights  
✅ Financial Summary  
✅ ROI Visualization Charts

through an interactive Streamlit dashboard.

---

# ⚡ Key Features

## 🏠 Automated Rooftop Segmentation
Uses OpenCV image processing to detect rooftop regions and estimate usable solar area automatically.

---

## ☀️ PVGIS-Based Solar Irradiance Integration
Fetches real solar irradiance data using geographic coordinates for realistic energy estimation.

---

## 📊 Solar Potential Estimation
Calculates:

- Annual solar generation
- Estimated system capacity
- Solar suitability metrics

---

## 💰 Financial & ROI Analysis
Provides:

- Installation cost estimation
- Annual electricity savings
- ROI payback analysis

---

## 🤖 AI-Driven Recommendations
Generates intelligent recommendations using Hugging Face AI APIs.

---

## 🖥️ Interactive Streamlit Dashboard
User-friendly interface for:
- Image upload
- Rooftop analysis
- Result visualization
- Financial insights

---

## 📈 ROI Visualization
Displays graphical ROI and solar performance insights for better decision making.

---

# 🧠 Technologies Used

## 👨‍💻 Core Technologies

- Python 3
- Streamlit
- OpenCV
- NumPy
- PVLib
- PVGIS API
- Hugging Face API
- Matplotlib
- Git & GitHub

---

# 🧠 AI & Data Technologies

| Technology | Purpose |
|---|---|
| OpenCV | Rooftop segmentation |
| PVGIS | Solar irradiance analysis |
| Hugging Face | AI recommendations |
| Streamlit | Web application |
| PVLib | PVGIS integration |

---

# 📊 Core Calculations

## ☀️ Annual Solar Energy

```text
Annual Solar Energy =
PVGIS Irradiance × Usable Rooftop Area × Panel Efficiency
```

---

## 💰 Installation Cost

```text
Installation Cost =
Installed kWp × 1000 × System Cost per Watt
```

---

## 📈 Annual Savings

```text
Annual Savings =
Annual Solar Energy × Electricity Cost
```

---

## ⏳ ROI Payback

```text
ROI =
Installation Cost ÷ Annual Savings
```

---

# 🚀 Future Improvements

- 🧠 Deep Learning Rooftop Segmentation (U-Net / SAM)
- 🌍 Multi-language Interface
- ☁️ Better Satellite Image Calibration
- 📱 Mobile Responsive Dashboard
- 🛰️ Advanced GIS Mapping
- ☀️ Shadow & Orientation Analysis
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

> Solar Industry AI Assistant is an AI-powered rooftop solar analysis platform that combines OpenCV-based rooftop segmentation, PVGIS solar irradiance integration, financial ROI modeling, and AI-generated recommendations to help users evaluate rooftop solar installation potential through an interactive Streamlit dashboard.