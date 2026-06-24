"""
RegAI Foresight — REST API
===========================
FastAPI endpoints exposing the prediction engine.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from regai_foresight.models.risk_taxonomy import RISK_TAXONOMY, get_gap_score
from regai_foresight.models.prediction_engine import RegulatoryPredictionEngine

app = FastAPI(
    title="RegAI Foresight API",
    description="Predictive regulatory intelligence for AI-induced financial risks.",
    version="1.0.0",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
engine = RegulatoryPredictionEngine()

@app.get("/api/v1/risks", tags=["taxonomy"])
def get_all_risks():
    return [{"id": r.id, "name_fr": r.name_fr, "category": r.category,
             "gap_score": round(get_gap_score(r), 3), "reg_coverage": r.reg_coverage} for r in RISK_TAXONOMY]

@app.get("/api/v1/risks/{risk_id}", tags=["taxonomy"])
def get_risk(risk_id: str):
    r = next((r for r in RISK_TAXONOMY if r.id == risk_id), None)
    if not r: return {"error": "Risk not found"}
    return {"id": r.id, "name": r.name, "name_fr": r.name_fr, "description": r.description,
            "impact": r.impact_score, "severity": r.severity_score, "coverage": r.reg_coverage,
            "gap_score": round(get_gap_score(r), 3), "worst_case": r.worst_case_scenario,
            "predicted_regulation": r.predicted_regulation, "gaps": r.regulatory_gaps}

@app.get("/api/v1/predictions", tags=["predictions"])
def get_all_predictions():
    return [{"id": p.risk_id, "name_fr": p.risk_name_fr, "gap_score": p.gap_score,
             "baseline": f"{p.baseline_year_min}–{p.baseline_year_max}",
             "probability_2030": p.baseline_probability, "capital_charge": p.capital_charge_likely,
             "predicted_body": p.predicted_body} for p in engine.predict_all()]

@app.get("/api/v1/portfolio/bpi-france", tags=["analysis"])
def bpi_france_analysis():
    return engine.portfolio_analysis("public_investment_bank")

@app.get("/api/v1/scenarios", tags=["analysis"])
def scenario_comparison():
    return engine.scenario_comparison()

@app.get("/api/v1/health", tags=["system"])
def health():
    return {"status": "operational", "risks_loaded": len(RISK_TAXONOMY), "version": "1.0.0"}
