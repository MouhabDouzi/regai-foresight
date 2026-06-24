# 🔮 RegAI Foresight — Predictive Regulatory Intelligence

> **Mapping AI-induced financial risks and predicting the next wave of prudential regulation.**
> Built at Talan Tunisie × BPI France. Answers the question Basel never had to: *what comes after CRR3?*

[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green?logo=fastapi)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)
[![Talan × BPI France](https://img.shields.io/badge/Built_for-Talan_×_BPI_France-navy)](https://talan.com)

---

## The Problem

The Basel accords were built **crisis by crisis** — every lacuna revealed by a financial failure produced a new norm. The 2008 subprime crisis produced Basel III. SVB 2023 accelerated CRR3.

**AI is generating 10 new systemic risks in finance that have no regulatory response yet.**

No capital charge. No COREP template. No supervisory framework. The gaps are structural — and they will close, one crisis at a time, unless someone maps them first.

## What RegAI Foresight Does

1. **Taxonomizes** 10 AI-induced financial risks with quantitative scoring across 5 dimensions
2. **Predicts** when and how each risk will be regulated — calibrated on historical Basel timelines
3. **Models** 3 scenarios: baseline, accelerated (AI crisis), delayed (political resistance)
4. **Analyzes** BPI France's specific exposure to each risk
5. **Visualizes** all of the above in an interactive Streamlit dashboard

---

## Architecture

```
regai_foresight/
├── models/
│   ├── risk_taxonomy.py      10 AI risks · quantitative scoring · worst-case scenarios
│   └── prediction_engine.py  RGS model · Basel-calibrated timelines · scenario modeling
├── api/
│   └── main.py               FastAPI · 6 endpoints
├── dashboard/
│   └── app.py                Streamlit · 5 pages · Plotly visualizations
└── requirements.txt
```

---

## Quickstart

```bash
git clone https://github.com/MouhabDouzi/regai-foresight.git
cd regai-foresight
python -m venv venv && source venv/bin/activate  # or .\venv\Scripts\Activate.ps1 on Windows
pip install -r requirements.txt

# Dashboard
streamlit run dashboard/app.py

# API
$env:PYTHONPATH="C:\Users\user\Desktop"  # Windows
uvicorn regai_foresight.api.main:app --port 8001
# Docs: http://localhost:8001/docs
```

---

## The 10 AI Risks — Summary

| ID | Risk | Category | Gap Score | Predicted Regulation |
|----|------|----------|-----------|---------------------|
| R01 | Flash crash algorithmique AI | Market stability | **0.72** | ESMA MiFID II Addendum 2027–2029 |
| R02 | Biais scoring crédit LLM | Credit | 0.63 | EBA Binding Technical Standard 2026–2027 |
| R03 | Deepfake KYC bypass | Operational | 0.62 | EBA Identity Verification ITS 2026–2028 |
| R04 | Concentration fournisseurs AI | Operational | **0.68** | DORA Amendment 2026–2027 |
| R05 | Désinformation marché LLM | Market stability | **0.67** | MAR Revision 2027–2030 |
| R06 | Corrélation modèles AI | Market stability | **0.70** | BIS BCBS Circular 2027–2029 |
| R07 | Agents autonomes | Governance | 0.65 | EU AI Liability Directive ext. 2028–2032 |
| R08 | Attaques adversariales | Operational | 0.60 | EBA AI Security Standards 2026–2028 |
| R09 | Arbitrage réglementaire AI | Governance | 0.55 | EBA Supervisory Guidance 2028–2031 |
| R10 | CBDC + AI programmable | Governance | 0.62 | BIS CBDC Governance Principles 2027–2030 |

---

## The Prediction Model

Regulatory Gap Score (RGS) for each risk:
```
RGS = 0.30 × impact + 0.25 × severity + 0.30 × (1 − coverage) + 0.15 × momentum
```

Time to regulation calibrated on historical data:
- Glass-Steagall 1933: 4 years at 0.95 severity
- Basel I 1988: 14 years at 0.60 severity  
- Basel III 2010: 2 years at 0.98 severity

AI era acceleration factor: **−35%** vs historical (faster political response, pre-positioned frameworks).

---

## Commercial Relevance for BPI France

BPI France faces a unique dual exposure:
- **Lender**: finances AI startups → exposed to AI credit scoring bias (R02), concentration risk (R04)
- **Investor**: manages bond portfolio → exposed to flash crash (R01), model correlation (R06)
- **Regulator target**: subject to CRR3 + DORA + CSRD + incoming AI regulation simultaneously

RegAI Foresight gives BPI France's risk team **anticipatory intelligence** — not just compliance, but preparation for what's coming.

---

## Companion Projects

| Project | Focus | Status |
|---------|-------|--------|
| **RegPulse** | Basel IV monitoring · COREP/FINREP visualization | Live |
| **RiskSense** | AI credit scoring · CRR3 capital engine | Live on GitHub |
| **RegAI Foresight** | AI risk prediction · next regulatory wave | **This project** |

---

**Author:** Mouhab Douzi — SKEMA BBA Global Management, Corporate Finance Track  
**Stage:** Talan Tunisie · Direction des Risques / Conformité / DSI · 2026  
**GitHub:** [MouhabDouzi](https://github.com/MouhabDouzi)
