# CCS4600 Data Mining — Pair Assignment (15%)
## Klang Valley Public Transport Ridership Analytics & Demand Projection

- **Members:** CHEN SHUAIPENG (`228163`), PING WENCHAO (`226969`)
- **Lecturer:** Ts. Dr. Raihani Mohamed (Semester 1, 2026/2027 — FSKTM, UPM)
- **Stakeholder:** Operations Planning Manager, Prasarana Malaysia Berhad (Rapid KL)
- **Live Interactive Dashboard (Streamlit Cloud):** [Rapid KL Ridership Dashboard](https://ccs4600-klang-valley-transit-analytics-fjrclumbe4dqnqfv8ktxhs.streamlit.app/)
- **Datasets:**
  1. **Primary:** Daily Public Transport Ridership (`ridership_headline`) — Ministry of Transport Malaysia / [data.gov.my](https://data.gov.my/data-catalogue/ridership_headline) (CC BY 4.0)
  2. **Secondary (Integrated Weather):** Klang Valley Historical Daily Weather (Kuala Lumpur: 3.1390°N, 101.6869°E) — [Open-Meteo Archive API](https://open-meteo.com/en/docs/historical-weather-api) (CC BY 4.0)

---

## Core Deliverables Structure

```text
CCS4600_PA_228163_226969/
├── data/
│   ├── raw/
│   │   ├── ridership_headline_raw.csv        # Immutable raw ridership snapshot
│   │   └── klang_valley_weather_raw.csv      # Immutable raw KL weather snapshot
│   └── processed/
│       ├── ridership_weather_cleaned.csv     # Cleaned daily dataset (for Dashboard)
│       ├── monthly_validation.csv            # Hold-out validation series (for Dashboard)
│       ├── monthly_forecast_6m.csv           # 6-month projection & 80% bounds (for Dashboard)
│       └── summary_metrics.json              # KPI summary metrics (for Dashboard)
├── notebooks/
│   └── CCS4600_PA_Analysis.ipynb             # Final reproducible Google Colab notebook
├── dashboard/
│   └── dashboard.py                          # Final 2-tab Streamlit + Plotly dashboard
├── report/
│   ├── CCS4600_PA_Report.pdf                 # Final Pair Assignment Report (PDF, 11 pages)
│   ├── CCS4600_PA_Report.docx                # Editable Word source of the Report
│   ├── CCS4600_PA_Poster.pdf                 # 1-page widescreen poster for 3–5 min presentation + live demo (PDF)
│   ├── CCS4600_PA_Poster.png                 # High-resolution 4K poster image (PNG)
│   ├── CCS4600_PA_Poster.pptx                # Editable 1-page PowerPoint poster (with 4-min speaker script)
│   ├── CCS4600_PA_Slides.pdf                 # Backup 7-slide presentation deck (PDF)
│   └── CCS4600_PA_Slides.pptx                # Backup editable PowerPoint slides
└── requirements.txt
```

---

## How to Reproduce

### 1. Re-run the Analysis Notebook in Google Colab (Tasks 1–4)
1. Upload `notebooks/CCS4600_PA_Analysis.ipynb` to Google Colab.
2. Open the **Files** panel (left sidebar) and upload both raw CSV files from `data/raw/`:
   - `ridership_headline_raw.csv`
   - `klang_valley_weather_raw.csv`
3. Click **Runtime → Restart session and run all** (all libraries are pre-installed in Google Colab; no `pip install` required). The final cell automatically exports all four dashboard input files to `data/processed/`.

### 2. Launch the Interactive Dashboard (Task 5 — Live Demo)
- **Online Live Demo (No Setup Needed):** Open [https://ccs4600-klang-valley-transit-analytics-fjrclumbe4dqnqfv8ktxhs.streamlit.app/](https://ccs4600-klang-valley-transit-analytics-fjrclumbe4dqnqfv8ktxhs.streamlit.app/) directly in any browser (also accessible via the QR code on `report/CCS4600_PA_Poster.pdf`).
- **Local Execution (macOS & Windows):** Works on both macOS and Windows (Python 3.9+, `pandas >= 2.2`). All four required inputs for the dashboard are already included under `data/processed/`.

First, navigate into the unzipped project root (`cd CCS4600_PA_228163_226969`), then run:

- **Standard (macOS Terminal / Windows CMD or PowerShell):**
  ```bash
  pip install -r requirements.txt
  streamlit run dashboard/dashboard.py
  ```
- **Windows fallback** (if `pip` or `streamlit` is not on `PATH`):
  ```powershell
  py -m pip install -r requirements.txt
  py -m streamlit run dashboard/dashboard.py
  ```
- **macOS fallback** (inside a virtual environment if system Python blocks global installs):
  ```bash
  python3 -m venv .venv && source .venv/bin/activate
  python3 -m pip install -r requirements.txt
  python3 -m streamlit run dashboard/dashboard.py
  ```

Open the local URL (default `http://localhost:8501`) in your browser.

---

## Key Verified Results (2019-01-01 to 2026-10-31; 2,861 Daily Records)
- **Multi-Source Integration:** 100% 1-to-1 date join (`validate="one_to_one"`), UTC+8 alignment, 0 post-merge duplicates, identical LRT Kelana Jaya total (`542,855,420`).
- **Cleaning & Outliers:** Converted 321 disguised zeros in `bus_rkn` to `NaN`; mapped 8 WMO codes into 5 weather categories; demonstrated Z-score masking on rainfall (`48` plain Z vs `127` IQR / `142` Modified Z); Isolation Forest independently flagged the **Dec 17–18, 2021 Klang Valley Flood**.
- **Filtering & PCA:** Removed 5 high-missing (>40%) columns, 1 near-constant flag (`iso_anomaly_flag`), and 5 collinear (`|r| > 0.90`) columns (incl. `rain_sum` `r = 1.000`); **4 principal components retain 81.52% variance** from 13 non-redundant numeric features.
- **Descriptive Analytics & K-Means Clustering:** Urban rail carries **80.0%** of Klang Valley transit (2022–2026); median weekday core rail is **+51.7%** above weekends; heavy rain cuts median weekday core rail by **−9.9%** (`−4.4%` Rapid Bus KL), with lowest seasonal median during Northeast Monsoon (`712,651`); K-Means (`k = 4`) segments 4 externally validated operating-day regimes.
- **Projection (Option B — Holt-Winters):** On a strict chronological 80/20 hold-out split (Nov 2025 – Oct 2026), damped additive Holt-Winters (`damping_trend = 0.80`, scaled to millions) achieves **2.74% MAPE** (`MAE = 636,738`), cutting forecast error by **25.9%** vs. Seasonal Naive (`3.68%` MAPE), projecting **21.50M–24.21M** monthly core rail trips through Apr 2027 (80% range `±1.28 SD`: `20.38M–25.33M`).
