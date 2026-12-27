# 💳 CreditPulse Risk & Collections

> **From 1.05M raw repayment rows to borrower risk segments, default scoring, and collections ROI analysis — engineered for business decision-makers.**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![DuckDB](https://img.shields.io/badge/SQL-DuckDB-FFF000?logo=duckdb&logoColor=black)
![Apache Parquet](https://img.shields.io/badge/Storage-Parquet-50ABF1?logo=apache&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/ML-Scikit--Learn-F7931E?logo=scikitlearn&logoColor=white)
![Seaborn](https://img.shields.io/badge/Viz-Seaborn%20%26%20Matplotlib-4C72B0)
![Excel](https://img.shields.io/badge/Excel-CFO%20Sensitivity%20Model-217346?logo=microsoftexcel&logoColor=white)
![Dashboards](https://img.shields.io/badge/Dashboards-3--Page%20Preview-F2C811?logo=powerbi&logoColor=black)

---

## 📌 Business Problem & Objective

Lending teams lose money on **two fronts**:
1. **Unseen credit risk:** Not knowing *which borrower segments* are most likely to hit 60+ Days Past Due (DPD) default.
2. **Wasted collections spend:** Sending expensive field visits to low-risk accounts while under-serving high-exposure accounts.

**CreditPulse Risk & Collections** is an end-to-end **Data Analytics & Risk Reporting** project that turns **438,557 borrower applications** and **1,048,575 monthly repayment records** into clean analytical tables, business KPIs, default risk scores, expected-value collections recommendations, and presentation-ready visuals — designed to feed directly into **Power BI dashboards** and **Excel sensitivity models**.

---

## 📊 Executive KPI Snapshot *(Observed Local Run)*

| Metric | Value | Business Context |
| :--- | :---: | :--- |
| **Raw Applications Loaded** | **438,557** | Stored in `dim_borrower.parquet` |
| **Monthly Credit Records** | **1,048,575** | Stored in `fact_monthly_loan_perf.parquet` (45,985 credit accounts) |
| **Matched Borrowers Analyzed** | **36,457** | Accounts with both application data & repayment history |
| **Ever 60+ DPD Bad Borrowers** | **616 (1.69%)** | Default flag: status codes `2`–`5` (`60+` days past due) |
| **Total Modeled Exposure (EAD)** | **₹1,467.71M** *(₹146.77 Cr)* | Avg **₹40,259** per borrower (bounded ₹25K–₹350K) |
| **EAD Tied to Defaulted Borrowers** | **₹24.67M** *(₹2.47 Cr)* | Principal exposure of the 616 defaulted accounts |
| **PD Scorecard Performance** | **0.6645 ROC-AUC** | `47%` default recall on 7,292 unseen test borrowers |

> **Note:** EAD (Exposure at Default), LGD (`75%`), APR (`24%`), and collections tier costs are illustrative INR assumptions configured in [`config/unit_economics.yaml`](config/unit_economics.yaml) for analytical modeling — not live bank figures.

---

## 🎯 Key Business Questions Answered

1. **Portfolio Health:** What is the overall 60+ DPD default rate and how much estimated exposure sits behind each borrower segment?
2. **Segment Risk Drivers:** Which income types, education levels, and housing categories exhibit elevated default rates?
3. **Default Risk Scoring:** Can a clean, reproducible ML pipeline separate higher-risk borrowers from lower-risk borrowers on imbalanced data (`1.69%` positive rate)?
4. **Collections Resource Allocation:** Given outreach cost and recovery lift assumptions, how does an expected-value simulator assign accounts to outreach tiers — and what modeling pitfall must analysts catch before acting on raw scores?

---

## 🔍 Analytical Findings & Insights

### 1. Risk by Income Type *(from `income_risk_summary.csv`)*

| Income Type | Borrowers | Bad (60+ DPD) | Bad Rate | Total EAD (INR) |
| :--- | ---: | ---: | :---: | ---: |
| **Pensioner** | 6,152 | 130 | **2.11%** | ₹207.90M |
| **Commercial associate** | 8,490 | 143 | **1.68%** | ₹391.34M |
| **Working** | 18,819 | 306 | **1.63%** | ₹737.65M |
| **State servant** | 2,985 | 37 | **1.24%** | ₹130.46M |
| **Student** | 11 | 0 | **0.00%** | ₹0.36M |

- **Highest Relative Risk:** **Pensioner** accounts show the highest observed default rate (**2.11%**) — **70% higher** than **State servant** accounts (**1.24%**).
- **Largest Dollar/INR Exposure:** **Working** borrowers account for **50.3%** of total modeled EAD (**₹737.65M**) and nearly half of all defaults (**306 / 616**), making small risk improvements here the highest-leverage lever.

### 2. Education & Housing Risk Signals *(from `borrower_risk_table.csv`)*
- **Education:** `Lower secondary` (**2.67%**, 10/374) and `Incomplete higher` (**2.34%**, 33/1,410) default at higher rates than `Secondary / secondary special` (**1.62%**, 402/24,777) and `Higher education` (**1.73%**, 171/9,864). *(Smaller segments should be read cautiously due to lower sample sizes.)*
- **Housing:** `Office apartment` (**3.44%**, 9/262) and `Municipal apartment` (**2.66%**, 30/1,128) trend above the portfolio average (**1.69%**), while `Rented apartment` (**1.39%**, 8/575) and `With parents` (**1.46%**, 26/1,776) trend lower.

### 3. Repayment Status Distribution *(1,048,575 Monthly Rows)*
Over **98.5%** of monthly observations are healthy/closed/no-loan (`C`: 442,031 · `0`: 383,120 · `X`: 209,230), while delinquency tails off across `1` (11,090), `2` (868), `3` (320), `4` (223), and `5` (1,693). That sharp imbalance makes **recall, ROC-AUC, and calibration** far more informative than raw accuracy.

### 4. Critical Analytical Callout — Why Model Calibration Matters!
On the stratified 80/20 test set (`7,292` rows: `7,169` good, `123` bad), the balanced `RandomForestClassifier` achieved:
- **ROC-AUC:** `0.6645` (separates defaulted vs. non-defaulted borrowers above random guessing: avg score `0.5597` for bad vs `0.4268` for good)
- **Class 1 (Default) Recall:** `0.47` (`Precision: 0.04`, `Accuracy: 0.79`)

**Important Analyst Caveat:** Because `class_weight="balanced"` reweights the rare default class (`1.69%`), raw `predict_proba` outputs average **`0.429`** — dramatically higher than the real `1.69%` base rate! When fed uncalibrated into the collections simulator, those inflated probabilities make almost every account look profitable for expensive outreach (`35,957` assigned to `tier_3_field_visit` and `500` to `tier_2_tele_calling`).  
* **Planned Improvement:** Calibrating probabilities (e.g., Platt scaling / isotonic regression via `CalibratedClassifierCV`) before running ROI policy decisions will turn this into a realistic, budget-constrained outreach allocation.

---

## 🏗️ End-to-End Analytics Architecture

```text
data/raw/ (Kaggle CSVs)
  ├── application_record.csv    (438,557 rows)
  └── credit_record.csv         (1,048,575 rows)
           │
           ▼  01_ingest_and_build_warehouse.py   [DuckDB + Parquet]
data/processed/
  ├── dim_borrower.parquet              (age, cleaned tenure, bounded EAD)
  ├── dim_origination_cohort.parquet    (min/max month index & observed span)
  └── fact_monthly_loan_perf.parquet    (1,048,575 rows: MOB, DPD 60+/90+ flags)
           │
           ▼  02_run_sql_analytics.py            [DuckDB SQL]
data/exports/
  ├── income_risk_summary.csv           (5 income segments)
  └── borrower_risk_table.csv           (36,457 matched borrowers)
           │
           ▼  03_train_pd_scorecard.py           [Scikit-Learn Pipeline]
models/pd_scorecard.joblib              (Imputer → Scaler/OHE → RandomForest)
data/exports/scored_borrowers.csv       (+ predicted_pd column)
           │
           ▼  04_collections_roi_simulator.py    [YAML Unit Economics]
data/exports/collections_policy_summary.csv
           │
           ▼  05_generate_charts.py              [Seaborn + Matplotlib]
assets/charts/                          (static report visuals)
           │
           ▼  (BI & Excel Reporting Layer)
assets/dashboard_screenshots/  &  excel/  (3-page dashboard previews & CFO sensitivity model)
```

---

## 📈 Visual Reports

### 1. Data Warehouse Schema
![Star Schema Diagram](docs/star_schema_diagram.png)

### 2. Observed 60+ DPD Bad Rate by Income Type
![Bad Rate by Income Type](assets/charts/01_income_bad_rate.png)

### 3. Predicted Default Score Distribution & Simulated Collections Benefit
![PD and Collections ROI](assets/charts/02_pd_and_collections_roi.png)

---

## 🖥️ Executive Dashboard Previews (3 Pages)

> **Honesty Note:** The three screenshots below are **illustrative layout previews** demonstrating the target executive BI experience (portfolio overview, delinquency roll-rate, and collections ROI policy design). Their sample figures are illustrative mockups and are **separate** from the observed local DuckDB/Python run metrics reported in the tables above (`36,457` matched borrowers, `₹146.77 Cr` EAD).

### Page 1 — Executive Portfolio Overview
![Executive Portfolio Overview](assets/dashboard_screenshots/01_page1_portfolio_vintage_overview.png)

### Page 2 — Delinquency & Markov Roll-Rate
![Delinquency & Markov Roll-Rate](assets/dashboard_screenshots/02_page2_delinquency_roll_rate.png)

### Page 3 — Collections ROI & Policy Benchmark
![Collections ROI & Policy Benchmark](assets/dashboard_screenshots/03_page3_collections_roi_simulator.png)

---

## 📑 Excel CFO Sensitivity Model

Download and explore **[`excel/CreditPulse_CFO_Sensitivity_Model.xlsx`](excel/CreditPulse_CFO_Sensitivity_Model.xlsx)** — a 6-tab financial modeling and sensitivity workbook:

| Sheet Tab | What It Contains |
| :--- | :--- |
| **`Executive_Dashboard`** | High-level summary view of portfolio KPIs and scenario comparisons |
| **`Assumptions_Controls`** | Editable input assumptions (rates, LGD, costs, recovery lift) |
| **`PnL_Waterfall_Model`** | Interest income, funding cost, credit losses & net P&L bridge |
| **`Sensitivity_Matrices`** | What-if stress tables testing changes across key risk parameters |
| **`Collections_EV_Simulator`** | Expected-value comparison across outreach tiers |
| **`Export_Staging_Backtest`** | Staging table supporting backtest & export calculations |

---

## 📚 Project Documentation

Every assumption, schema field, and data quirk is documented transparently:

| Document | What It Covers |
| :--- | :--- |
| **[Data Dictionary](docs/data_dictionary.md)** | Raw inputs, warehouse table grains, and exact CSV export schemas |
| **[Data Cleaning & Audit Log](docs/data_cleaning_audit_log.md)** | Exact row/status counts, transformation rules, and known pipeline gaps |
| **[Methodology & Assumptions](docs/methodology_and_assumptions.md)** | Default definition, EAD formula, model setup, EV math & config notes |
| **[Executive Summary Memo](docs/executive_summary_memo.pdf)** | Stakeholder-friendly PDF summary of findings & limitations |

---

## 🛠️ Tech Stack

- **Data Analysis & Modeling:** Python 3, Pandas, NumPy, Scikit-Learn (`Pipeline`, `ColumnTransformer`, `RandomForestClassifier`), Joblib
- **Data Storage & SQL:** DuckDB, Apache Parquet (`pyarrow`), SQL (`CTEs`, `FILTER`, `GROUP BY`, window functions)
- **Visualization & Reporting:** Matplotlib, Seaborn · *Power BI & Excel layer upcoming*
- **Engineering Hygiene:** YAML config (`config/unit_economics.yaml`), `pytest` automated data-integrity & config tests, modular `run_pipeline.py` orchestrator

---

## 📁 Repository Structure

```text
CreditPulse-Risk-Collections/
├── config/
│   └── unit_economics.yaml              # INR economics, DPD rules & outreach tiers
├── data/
│   ├── raw/                             # Local Kaggle CSV inputs (git-ignored)
│   ├── processed/                       # DuckDB warehouse & Parquet tables
│   └── exports/                         # BI-ready & ML-scored CSV outputs
├── docs/                                # Dictionary, audit log, memo & schema PNG
├── sql/
│   ├── 01_schema_and_ingestion/         # 4 SQL scripts building Parquet tables
│   ├── 02_data_quality_audit/           # Orphan, status & right-censoring checks
│   └── 03_risk_analytics/               # Income risk & borrower risk table queries
├── src/
│   ├── config_loader.py                 # YAML config loader
│   ├── 01_ingest_and_build_warehouse.py
│   ├── 02_run_sql_analytics.py
│   ├── 03_train_pd_scorecard.py
│   ├── 04_collections_roi_simulator.py
│   └── 05_generate_charts.py
├── assets/
│   ├── charts/                          # Generated analytical PNG charts
│   └── dashboard_screenshots/           # 3-page executive dashboard layout previews
├── excel/
│   └── CreditPulse_CFO_Sensitivity_Model.xlsx  # 6-tab CFO sensitivity workbook
├── tests/                               # pytest config & data-integrity checks
├── run_pipeline.py                      # One-command pipeline runner
├── requirements.txt
└── README.md
```

---

## 🚀 How to Reproduce Locally

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Add source data:** Place Kaggle's `application_record.csv` and `credit_record.csv` inside `data/raw/`.
3. **Run the complete 5-step pipeline:**
   ```bash
   python run_pipeline.py
   ```
4. **Verify data quality & config with automated tests:**
   ```bash
   python -m pytest tests/test_config_loader.py tests/test_data_integrity.py -q
   ```

---

## 🔮 Roadmap (Next Iterations)

- [ ] Add **probability calibration** (`CalibratedClassifierCV`) so collections ROI tiering reflects true default rates (~1.69%) instead of balanced-weight scores
- [ ] Replace the 3 illustrative dashboard layout previews with live Power BI Desktop exports connected directly to `data/exports/`
- [ ] Sync `excel/CreditPulse_CFO_Sensitivity_Model.xlsx` inputs directly with the live calibrated pipeline outputs
- [ ] Integrate `sql/02_data_quality_audit/` checks directly into `run_pipeline.py`

---

## 👤 Author

**Akshay Anand** — Aspiring Data Analyst & Data Engineer  
[![GitHub](https://img.shields.io/badge/GitHub-Akshay09--DS-181717?logo=github)](https://github.com/Akshay09-DS)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Akshay%20Anand-0A66C2?logo=linkedin)](https://www.linkedin.com/in/akshay-anand001/)
