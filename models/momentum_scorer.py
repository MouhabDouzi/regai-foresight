"""
RegAI Foresight — Live Momentum Scorer
=======================================
Converts real-time regulatory signals (RSS cache) into a live momentum
score per AIRisk, blended with the hand-calibrated static score.

    momentum_final = BLEND_STATIC * static + BLEND_LIVE * live

Keeps the model stable when feeds are quiet, makes it reactive when
regulators start talking about a risk.

Drop-in location : regai_foresight/models/momentum_scorer.py
Test             : python -m regai_foresight.models.momentum_scorer

Author: Mouhab Douzi — RegAI Foresight, Talan Tunisie 2026
"""

from __future__ import annotations

import math
import re
from datetime import datetime, timezone
from typing import Dict, List

from regai_foresight.data.ingestion import (Article, fetch_all,
                                            recent_articles, LOOKBACK_DAYS)
from regai_foresight.models.risk_taxonomy import AIRisk

BLEND_STATIC = 0.5     # weight of the calibrated static score
BLEND_LIVE = 0.5       # weight of the live signal
HALF_LIFE_DAYS = 30.0  # recency decay: an article loses half its weight every 30 days
SATURATION = 6.0       # weighted-hit level at which live score ≈ 0.86 (tanh scale)

# Generic AI vocabulary — an article must ALSO touch AI to count for these risks
AI_TERMS = ["artificial intelligence", " ai ", "machine learning", "algorithm",
            "deep learning", "generative", "large language model", "llm", "model risk"]

# Per-risk keyword overrides (extend freely — falls back to auto-extraction)
RISK_KEYWORDS: Dict[str, List[str]] = {
    "R01": ["algorithmic trading", "flash crash", "market volatility", "circuit breaker",
            "high-frequency", "trading system", "market stability"],
    "R02": ["credit scoring", "creditworthiness", "lending decision", "bias",
            "fairness", "irb", "internal model", "discrimination"],
    "R03": ["deepfake", "identity verification", "kyc", "onboarding",
            "biometric", "anti-money laundering", "aml", "fraud"],
}

_STOP = set("the and for with from this that have will been are was were into "
            "under over between risk risks financial regulation regulatory bank "
            "banks banking model models data system systems".split())


def _auto_keywords(risk: AIRisk) -> List[str]:
    """Derive keywords from the risk's own name + description (no hardcoding)."""
    words = re.findall(r"[a-z]{4,}", f"{risk.name} {risk.description}".lower())
    seen, out = set(), []
    for w in words:
        if w not in _STOP and w not in seen:
            seen.add(w)
            out.append(w)
    return out[:12]


def _keywords_for(risk: AIRisk) -> List[str]:
    return RISK_KEYWORDS.get(risk.id, _auto_keywords(risk))


def _decay(article: Article) -> float:
    age_days = max(0.0, (datetime.now(timezone.utc) - article.published).days)
    return 0.5 ** (age_days / HALF_LIFE_DAYS)


def live_momentum(risk: AIRisk, articles: List[Article]) -> Dict:
    """Score one risk against the article window. Returns score + evidence."""
    kws = _keywords_for(risk)
    weighted, evidence = 0.0, []
    for a in articles:
        hits = sum(1 for k in kws if k in a.text)
        if hits == 0:
            continue
        ai_related = any(t in a.text for t in AI_TERMS)
        contribution = a.weight * _decay(a) * min(hits, 3) * (1.0 if ai_related else 0.4)
        weighted += contribution
        if len(evidence) < 5:
            evidence.append({"source": a.source, "title": a.title[:110],
                             "date": a.published.date().isoformat(), "link": a.link})
    score = math.tanh(weighted / SATURATION)           # → 0..1, saturating
    return {"live_score": round(score, 3), "weighted_hits": round(weighted, 2),
            "evidence": evidence}


def apply_live_momentum(taxonomy: List[AIRisk], refresh: bool = True) -> Dict:
    """
    Refresh feeds (optional), rescore every risk, and MUTATE
    risk.momentum_score in place with the blended value.
    Returns a full report for the API / dashboard.
    """
    fetch_report = fetch_all() if refresh else {"skipped": True}
    articles = recent_articles()
    per_risk = {}
    for r in taxonomy:
        if not hasattr(r, "_static_momentum"):        # remember original calibration
            r._static_momentum = r.momentum_score
        live = live_momentum(r, articles)
        blended = round(BLEND_STATIC * r._static_momentum
                        + BLEND_LIVE * live["live_score"], 3)
        per_risk[r.id] = {"name_fr": r.name_fr,
                          "static": r._static_momentum,
                          "live": live["live_score"],
                          "blended": blended,
                          "evidence": live["evidence"]}
        r.momentum_score = blended                    # ← the engine now uses this
    report = {"refreshed_at": datetime.now(timezone.utc).isoformat(),
              "articles_analyzed": len(articles),
              "window_days": LOOKBACK_DAYS,
              "sources_ok": fetch_report.get("sources_ok", []),
              "sources_failed": fetch_report.get("sources_failed", []),
              "risks": per_risk}
    return report


if __name__ == "__main__":
    from regai_foresight.models.risk_taxonomy import RISK_TAXONOMY
    print("RegAI Foresight — live momentum test\n")
    rep = apply_live_momentum(RISK_TAXONOMY)
    print(f"Articles analyzed : {rep['articles_analyzed']} "
          f"(sources OK: {', '.join(rep['sources_ok']) or 'none'})\n")
    for rid, d in rep["risks"].items():
        arrow = "↑" if d["blended"] > d["static"] else ("↓" if d["blended"] < d["static"] else "=")
        print(f"  {rid} {d['name_fr'][:45]:<47} static {d['static']:.2f} | "
              f"live {d['live']:.2f} | blended {d['blended']:.2f} {arrow}")
