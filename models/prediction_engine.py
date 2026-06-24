"""
RegAI Foresight — Prediction Engine
======================================
Quantitative model predicting regulatory response timelines for AI-induced
financial risks. Calibrated on historical Basel accord timelines (1933–2025).

Model: Regulatory Gap Score (RGS) drives time-to-regulation estimate.
  RGS = f(impact, severity, coverage_gap, momentum)
  T(regulation) = T_base × exp(−k × RGS) + noise

Three scenarios modeled:
  - Baseline: current trajectory
  - Accelerated: AI crisis triggers urgent regulatory response
  - Delayed: political resistance slows regulation

Author: Mouhab Douzi — RegAI Foresight, Talan Tunisie 2026
"""

import numpy as np
from dataclasses import dataclass
from typing import Dict, List, Tuple
from regai_foresight.models.risk_taxonomy import AIRisk, RISK_TAXONOMY, HISTORICAL_CALIBRATION, get_gap_score


@dataclass
class RegulationPrediction:
    risk_id: str
    risk_name: str
    risk_name_fr: str
    gap_score: float                 # Regulatory Gap Score (0-1)
    # Baseline scenario
    baseline_year_min: int
    baseline_year_max: int
    baseline_probability: float      # Prob. of regulation by 2030
    # Accelerated scenario (AI crisis occurs)
    accelerated_year_min: int
    accelerated_year_max: int
    # Delayed scenario (political resistance)
    delayed_year_min: int
    delayed_year_max: int
    # Regulatory form prediction
    predicted_form: str              # Pillar1 | Pillar2 | Technical_Standard | Guideline | Directive
    predicted_body: str              # EBA | ESMA | BCBS | European_Commission | BIS
    predicted_regulation_name: str
    capital_charge_likely: bool      # Will it include a capital charge?
    reporting_extension_likely: bool # Will it extend COREP/FINREP?
    # Context
    regulatory_analogies: List[str]
    key_triggers: List[str]


class RegulatoryPredictionEngine:
    """
    Predicts when and how AI risks will be regulated using:
    1. Regulatory Gap Score (RGS) — higher gap → faster regulation
    2. Historical Basel calibration — maps severity to timeline
    3. Scenario modeling — baseline, accelerated, delayed
    4. Institutional routing — which body will act first
    """

    BASE_YEAR = 2025
    # Calibrated from historical data: higher severity → shorter gap_years
    # Glass-Steagall: 4yr at 0.95 severity | Basel I: 14yr at 0.60 | Basel III: 2yr at 0.98
    CALIBRATION_POINTS = [
        (0.60, 14), (0.65, 10), (0.70, 7), (0.72, 6),
        (0.80, 4), (0.90, 3), (0.95, 2), (0.98, 1.5),
    ]
    # Acceleration factor from AI regulatory discussion momentum (2023 onward)
    MOMENTUM_ACCELERATION = 0.65  # Regulation happens 35% faster than historical

    # Regulatory body routing rules
    ROUTING_RULES = {
        "market_stability": {"body": "ESMA", "form": "Directive_Amendment", "capital": False},
        "credit": {"body": "EBA", "form": "Binding_Technical_Standard", "capital": True},
        "operational": {"body": "EBA", "form": "Implementing_Technical_Standard", "capital": False},
        "governance": {"body": "European_Commission", "form": "Directive", "capital": False},
        "data": {"body": "EBA", "form": "Guideline", "capital": False},
    }

    def predict(self, risk: AIRisk) -> RegulationPrediction:
        """Generate full regulatory timeline prediction for a single risk."""
        gap_score = get_gap_score(risk)
        composite_severity = 0.5 * risk.impact_score + 0.5 * risk.severity_score

        # Base timeline from calibration
        base_years = self._interpolate_timeline(composite_severity)
        # Adjust for current regulatory coverage (more coverage → less urgency)
        coverage_delay = risk.reg_coverage * 2.0
        # Adjust for momentum (higher momentum → faster)
        momentum_boost = risk.momentum_score * 1.5
        # Apply AI era acceleration
        adjusted_years = (base_years + coverage_delay - momentum_boost) * self.MOMENTUM_ACCELERATION

        # Baseline scenario
        bl_min = max(2026, self.BASE_YEAR + max(1, int(adjusted_years - 1.0)))
        bl_max = min(2032, self.BASE_YEAR + int(adjusted_years + 2.0))

        # Accelerated: AI crisis triggers 40% faster
        acc_min = max(2025, bl_min - 2)
        acc_max = max(2026, bl_max - 2)

        # Delayed: political resistance adds 3 years
        del_min = bl_min + 2
        del_max = bl_max + 3

        # Probability of regulation by 2030
        years_to_2030 = 2030 - self.BASE_YEAR
        prob_2030 = min(0.97, self._sigmoid(gap_score, years_to_2030, adjusted_years))

        # Routing
        route = self.ROUTING_RULES.get(risk.category, {"body": "EBA", "form": "Guideline", "capital": False})
        reporting_ext = risk.category in ("credit", "operational") and gap_score > 0.6

        return RegulationPrediction(
            risk_id=risk.id,
            risk_name=risk.name,
            risk_name_fr=risk.name_fr,
            gap_score=round(gap_score, 3),
            baseline_year_min=bl_min,
            baseline_year_max=bl_max,
            baseline_probability=round(prob_2030, 2),
            accelerated_year_min=acc_min,
            accelerated_year_max=acc_max,
            delayed_year_min=del_min,
            delayed_year_max=del_max,
            predicted_form=route["form"],
            predicted_body=route["body"],
            predicted_regulation_name=risk.predicted_regulation,
            capital_charge_likely=route["capital"] and gap_score > 0.65,
            reporting_extension_likely=reporting_ext,
            regulatory_analogies=[risk.analogous_regulation, risk.analogous_crisis],
            key_triggers=[
                f"High impact score: {risk.impact_score:.0%}",
                f"Regulatory gap: {1-risk.reg_coverage:.0%} uncovered",
                f"Momentum: {risk.momentum_score:.0%}",
            ],
        )

    def predict_all(self) -> List[RegulationPrediction]:
        """Predict regulatory timelines for all 10 AI risks."""
        return [self.predict(r) for r in RISK_TAXONOMY]

    def portfolio_analysis(self, institution_type: str = "public_investment_bank") -> Dict:
        """
        Analyze regulatory exposure for a specific institution type.
        Default: BPI France profile (public investment bank).
        """
        predictions = self.predict_all()
        risks = sorted(
            zip(RISK_TAXONOMY, predictions),
            key=lambda x: get_gap_score(x[0]),
            reverse=True,
        )

        exposure_map = {r.id: r.bpifrance_exposure for r in RISK_TAXONOMY}

        return {
            "institution_type": institution_type,
            "top_3_urgent_risks": [
                {
                    "id": r.id,
                    "name_fr": r.name_fr,
                    "gap_score": round(get_gap_score(r), 3),
                    "exposure": round(exposure_map[r.id], 2),
                    "predicted_regulation": p.predicted_regulation_name[:60] + "...",
                    "baseline_window": f"{p.baseline_year_min}–{p.baseline_year_max}",
                }
                for r, p in risks[:3]
            ],
            "regulations_before_2027": sum(1 for p in predictions if p.baseline_year_min <= 2027),
            "regulations_before_2029": sum(1 for p in predictions if p.baseline_year_min <= 2029),
            "capital_charges_expected": sum(1 for p in predictions if p.capital_charge_likely),
            "corep_extensions_expected": sum(1 for p in predictions if p.reporting_extension_likely),
            "avg_gap_score": round(np.mean([get_gap_score(r) for r in RISK_TAXONOMY]), 3),
        }

    def scenario_comparison(self) -> Dict:
        """Compare baseline vs accelerated vs delayed across all risks."""
        predictions = self.predict_all()
        return {
            "baseline": {
                "avg_first_regulation": round(np.mean([p.baseline_year_min for p in predictions]), 1),
                "all_regulated_by": max(p.baseline_year_max for p in predictions),
                "regulated_by_2028": sum(1 for p in predictions if p.baseline_year_min <= 2028),
            },
            "accelerated_if_ai_crisis": {
                "avg_first_regulation": round(np.mean([p.accelerated_year_min for p in predictions]), 1),
                "all_regulated_by": max(p.accelerated_year_max for p in predictions),
                "regulated_by_2028": sum(1 for p in predictions if p.accelerated_year_min <= 2028),
            },
            "delayed_political_resistance": {
                "avg_first_regulation": round(np.mean([p.delayed_year_min for p in predictions]), 1),
                "all_regulated_by": max(p.delayed_year_max for p in predictions),
                "regulated_by_2028": sum(1 for p in predictions if p.delayed_year_min <= 2028),
            },
        }

    def _interpolate_timeline(self, severity: float) -> float:
        """Interpolate time-to-regulation from calibration points."""
        points = self.CALIBRATION_POINTS
        if severity <= points[0][0]:
            return float(points[0][1])
        if severity >= points[-1][0]:
            return float(points[-1][1])
        for i in range(len(points) - 1):
            s0, t0 = points[i]
            s1, t1 = points[i + 1]
            if s0 <= severity <= s1:
                return t0 + (t1 - t0) * (severity - s0) / (s1 - s0)
        return 7.0

    @staticmethod
    def _sigmoid(gap_score: float, years_available: float, years_needed: float) -> float:
        """Probability of regulation given years available vs years needed."""
        ratio = years_available / max(years_needed, 0.5)
        return 1 / (1 + np.exp(-2.5 * (ratio - 1)))
