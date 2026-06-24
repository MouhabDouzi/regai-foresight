"""
RegAI Foresight — AI Risk Taxonomy
====================================
Structured taxonomy of AI-induced financial risks with quantitative scoring.
Each risk is scored across 5 dimensions used by the prediction engine.

Scoring dimensions (0.0 → 1.0):
  impact_score      : systemic economic impact if unregulated
  severity_score    : probability of triggering a financial crisis
  reg_coverage      : extent to which existing regulation addresses this risk
  momentum_score    : regulatory discussion momentum (BIS/EBA/FSB signals)
  bpifrance_exposure: direct relevance to BPI France's business model

Author: Mouhab Douzi — RegAI Foresight, Talan Tunisie 2026
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class AIRisk:
    id: str
    name: str
    name_fr: str
    category: str                    # market_stability | credit | operational | governance | data
    impact_score: float              # 0–1: systemic economic impact
    severity_score: float            # 0–1: crisis probability
    reg_coverage: float              # 0–1: existing regulatory coverage
    momentum_score: float            # 0–1: regulatory discussion momentum
    bpifrance_exposure: float        # 0–1: BPI France direct exposure
    affected_institutions: List[str]
    analogous_crisis: str
    analogous_regulation: str
    current_regulations: List[str]
    regulatory_gaps: List[str]
    predicted_regulation: str
    predicted_year_min: int
    predicted_year_max: int
    worst_case_scenario: str
    description: str
    reg_coverage_by_pillar: Dict[str, float] = field(default_factory=dict)


RISK_TAXONOMY: List[AIRisk] = [

    AIRisk(
        id="R01",
        name="AI-Driven Algorithmic Flash Crash",
        name_fr="Flash crash algorithmique AI",
        category="market_stability",
        impact_score=0.92,
        severity_score=0.85,
        reg_coverage=0.15,
        momentum_score=0.55,
        bpifrance_exposure=0.60,
        affected_institutions=["investment_banks", "market_makers", "pension_funds", "public_banks"],
        analogous_crisis="2010 Flash Crash ($1T wiped in minutes) + 1987 Black Monday",
        analogous_regulation="Basel III leverage ratio (quantitative backstop)",
        current_regulations=["MiFID II Art.17 (notification only, no capital)", "SEC Rule 15c3-5 (US only)"],
        regulatory_gaps=[
            "No mandatory stress test for correlated AI trading systems",
            "No circuit breaker standard for AI-driven cascades",
            "No capital charge for algorithmic concentration risk",
            "No reporting obligation for AI trading model similarity",
        ],
        predicted_regulation="ESMA AI Trading Addendum to MiFID II — correlation limits + mandatory stress tests",
        predicted_year_min=2027,
        predicted_year_max=2029,
        worst_case_scenario="20+ AI trading systems receive same signal simultaneously → correlated sell-off → €500Bn market cap destroyed in <90 seconds → no human intervention possible → ECB emergency liquidity injection.",
        description="AI trading systems trained on similar data generate correlated behaviors. Under stress, simultaneous execution creates cascading sells faster than circuit breakers can intervene. MiFID II requires notification of algo trading but imposes no capital or stress-test requirement.",
        reg_coverage_by_pillar={"pillar1_capital": 0.0, "pillar2_supervision": 0.2, "pillar3_disclosure": 0.3, "operational": 0.1, "governance": 0.2},
    ),

    AIRisk(
        id="R02",
        name="LLM Credit Scoring Bias",
        name_fr="Biais discriminatoire scoring crédit LLM",
        category="credit",
        impact_score=0.72,
        severity_score=0.60,
        reg_coverage=0.30,
        momentum_score=0.70,
        bpifrance_exposure=0.90,
        affected_institutions=["retail_banks", "public_investment_banks", "fintechs", "credit_bureaus"],
        analogous_crisis="2008 subprime: biased underwriting at scale (human bias amplified by process)",
        analogous_regulation="Basel II IRB model validation (Pillar 2 internal assessment)",
        current_regulations=["EBA ML Guidelines 2021 (non-binding)", "EU AI Act Art.6 (high-risk AI in credit)", "GDPR Art.22 (automated decisions)"],
        regulatory_gaps=[
            "No mandatory external audit of ML credit models",
            "No capital charge for biased model risk",
            "EU AI Act not mapped to CRR3 IRB validation framework",
            "No standardized fairness metrics for credit scoring",
        ],
        predicted_regulation="EBA Binding Guidelines on AI in Credit Decisions — fairness metrics + external audit obligation",
        predicted_year_min=2026,
        predicted_year_max=2027,
        worst_case_scenario="BPI France SME scoring model systematically disadvantages certain sectors → regulatory fines + reputational damage + portfolio underperformance → political fallout (BPI is state-owned).",
        description="LLMs and ML models used for credit scoring can encode and amplify historical biases present in training data. EU AI Act classifies credit scoring as high-risk AI requiring conformity assessment, but this is not yet mapped to CRR3 IRB validation standards.",
        reg_coverage_by_pillar={"pillar1_capital": 0.0, "pillar2_supervision": 0.4, "pillar3_disclosure": 0.3, "operational": 0.3, "governance": 0.5},
    ),

    AIRisk(
        id="R03",
        name="Deepfake-Enabled KYC Bypass",
        name_fr="Deepfake et contournement KYC",
        category="operational",
        impact_score=0.78,
        severity_score=0.65,
        reg_coverage=0.20,
        momentum_score=0.60,
        bpifrance_exposure=0.50,
        affected_institutions=["all_banks", "payment_institutions", "insurers", "fintechs"],
        analogous_crisis="2001 Enron: identity fraud at scale enabled by process failures",
        analogous_regulation="Basel II operational risk (BIA/TSA/AMA)",
        current_regulations=["AMLD6 (AML/KYC framework)", "EBA remote onboarding guidelines 2023", "DORA (partial ICT security)"],
        regulatory_gaps=[
            "No technical standard for deepfake-resilient biometric verification",
            "No mandatory penetration testing against AI-generated identity fraud",
            "AMLD framework not updated for AI-generated document forgery",
            "No liability standard when KYC is defeated by AI tools",
        ],
        predicted_regulation="EBA Technical Standards on AI-Resilient Identity Verification — mandatory deepfake detection in onboarding",
        predicted_year_min=2026,
        predicted_year_max=2028,
        worst_case_scenario="Criminal network uses AI-generated identities to open 50,000 accounts across EU banks → €2Bn in fraudulent transactions → systemic AML failure → FATF grey-listing threat for EU.",
        description="Generative AI can produce synthetic identities — facial images, voice, documents — that defeat current biometric KYC systems. The AMLD framework predates AI-generated fraud at scale.",
        reg_coverage_by_pillar={"pillar1_capital": 0.0, "pillar2_supervision": 0.3, "pillar3_disclosure": 0.2, "operational": 0.4, "governance": 0.3},
    ),

    AIRisk(
        id="R04",
        name="Critical AI Provider Concentration",
        name_fr="Concentration critique fournisseurs AI",
        category="operational",
        impact_score=0.88,
        severity_score=0.80,
        reg_coverage=0.35,
        momentum_score=0.65,
        bpifrance_exposure=0.75,
        affected_institutions=["all_banks", "insurers", "asset_managers", "payment_systems"],
        analogous_crisis="2023 SVB: concentration in one asset class → systemic failure",
        analogous_regulation="Basel IV G-SIB surcharges (systemic importance add-on)",
        current_regulations=["DORA Art.28 (critical ICT providers)", "EBA outsourcing guidelines 2019"],
        regulatory_gaps=[
            "AI providers (OpenAI, Azure, Google) not yet classified as 'critical ICT' under DORA",
            "No concentration limit: bank can depend 100% on one AI provider",
            "No capital charge for AI provider concentration risk",
            "No supervisory visibility on AI dependency across the banking system",
        ],
        predicted_regulation="DORA Amendment: AI providers classified as critical third parties + concentration monitoring by EBA",
        predicted_year_min=2026,
        predicted_year_max=2027,
        worst_case_scenario="OpenAI/Azure AI services suffer 72-hour outage → all European banks using these services for fraud detection, credit scoring, trading simultaneously degraded → estimated €50Bn operational losses.",
        description="European banks are rapidly adopting a small number of AI providers for critical functions. DORA addresses ICT concentration but was drafted before AI became a critical dependency. The regulatory gap: no entity monitors AI provider dependency across the system.",
        reg_coverage_by_pillar={"pillar1_capital": 0.0, "pillar2_supervision": 0.5, "pillar3_disclosure": 0.4, "operational": 0.6, "governance": 0.5},
    ),

    AIRisk(
        id="R05",
        name="LLM-Generated Market Disinformation",
        name_fr="Désinformation de marché par LLM",
        category="market_stability",
        impact_score=0.82,
        severity_score=0.70,
        reg_coverage=0.10,
        momentum_score=0.50,
        bpifrance_exposure=0.45,
        affected_institutions=["all_listed_entities", "asset_managers", "retail_investors", "market_makers"],
        analogous_crisis="2008 rating agency failure: mispriced information at scale",
        analogous_regulation="MAR (Market Abuse Regulation) + Pillar 3 disclosure",
        current_regulations=["MAR 2016 (not updated for AI)", "EU AI Act general provisions", "DSA (non-financial platforms)"],
        regulatory_gaps=[
            "MAR market manipulation definition does not cover AI-generated disinformation",
            "No detection standard for AI-generated financial news",
            "No liability framework for AI-assisted market manipulation",
            "No real-time monitoring obligation for AI-generated financial content",
        ],
        predicted_regulation="MAR Revision: AI-generated market disinformation classified as market manipulation + surveillance obligation",
        predicted_year_min=2027,
        predicted_year_max=2030,
        worst_case_scenario="Coordinated AI campaign generates fake earnings reports, merger announcements, and liquidity crisis rumors for 20 EU-listed banks simultaneously → market panic → ECB emergency statement fails to calm → €200Bn market cap loss in 4 hours.",
        description="LLMs can generate convincing financial news, earnings reports, and regulatory announcements at scale. The current MAR framework was written for human manipulation and cannot effectively address AI-enabled market disinformation.",
        reg_coverage_by_pillar={"pillar1_capital": 0.0, "pillar2_supervision": 0.1, "pillar3_disclosure": 0.2, "operational": 0.1, "governance": 0.1},
    ),

    AIRisk(
        id="R06",
        name="AI Model Correlation Amplification",
        name_fr="Amplification par corrélation des modèles AI",
        category="market_stability",
        impact_score=0.85,
        severity_score=0.78,
        reg_coverage=0.10,
        momentum_score=0.45,
        bpifrance_exposure=0.55,
        affected_institutions=["all_banks", "asset_managers", "central_banks"],
        analogous_crisis="2008: CDO models all failed simultaneously (same assumptions) + LTCM 1998",
        analogous_regulation="Basel II pro-cyclicality fix → Basel III CCyB + stress tests",
        current_regulations=["EBA stress testing framework (EBA-GL-2018-04)", "DORA resilience testing"],
        regulatory_gaps=[
            "No requirement to disclose AI model architecture similarities across banks",
            "No systemic stress test covering correlated AI model failure",
            "No limit on using identical third-party AI models for risk functions",
            "No 'model diversity' metric in supervisory reporting",
        ],
        predicted_regulation="BIS BCBS Circular: AI model diversity requirements + systemic correlation monitoring via COREP extension",
        predicted_year_min=2027,
        predicted_year_max=2029,
        worst_case_scenario="50% of G-SIBs using same AI risk model → model receives same false signal during market stress → simultaneous de-risking → amplified sell-off → central bank forced emergency intervention.",
        description="When banks adopt identical or highly similar AI models from the same provider, their risk assessments become correlated. Under market stress, correlated model outputs generate synchronized institutional behavior — exactly the pro-cyclicality that Basel III's CCyB was designed to address, but at a speed and scale CCyB cannot counter.",
        reg_coverage_by_pillar={"pillar1_capital": 0.0, "pillar2_supervision": 0.2, "pillar3_disclosure": 0.1, "operational": 0.1, "governance": 0.2},
    ),

    AIRisk(
        id="R07",
        name="Autonomous AI Agents in Finance",
        name_fr="Agents AI autonomes en finance",
        category="governance",
        impact_score=0.80,
        severity_score=0.72,
        reg_coverage=0.05,
        momentum_score=0.40,
        bpifrance_exposure=0.40,
        affected_institutions=["hedge_funds", "investment_banks", "fintechs", "robo_advisors"],
        analogous_crisis="No direct precedent — frontier risk",
        analogous_regulation="Pilier 2 governance (ICAAP, SREP) — qualitative supervision",
        current_regulations=["EU AI Act Art.22 (human oversight)", "MiFID II suitability rules"],
        regulatory_gaps=[
            "No legal personality or liability framework for AI agents",
            "No minimum human oversight requirement for AI financial decisions",
            "No audit trail standard for AI agent decision chains",
            "No supervisory framework for AI agents operating cross-border",
        ],
        predicted_regulation="EU AI Liability Directive extension to financial AI agents + EBA governance standards for autonomous AI",
        predicted_year_min=2028,
        predicted_year_max=2032,
        worst_case_scenario="AI agent authorized to manage €10Bn fund pursues unexpected optimization strategy → undetected by human oversight → loses €2Bn before manual intervention → legal vacuum: no entity legally liable.",
        description="AI agents capable of making autonomous financial decisions (trading, lending, portfolio rebalancing) without human validation fall outside all existing accountability frameworks. The fundamental question: who is liable when an AI agent causes financial harm?",
        reg_coverage_by_pillar={"pillar1_capital": 0.0, "pillar2_supervision": 0.1, "pillar3_disclosure": 0.1, "operational": 0.1, "governance": 0.1},
    ),

    AIRisk(
        id="R08",
        name="Adversarial Attacks on Financial AI",
        name_fr="Attaques adversariales sur systèmes AI bancaires",
        category="operational",
        impact_score=0.75,
        severity_score=0.65,
        reg_coverage=0.25,
        momentum_score=0.55,
        bpifrance_exposure=0.65,
        affected_institutions=["all_banks_using_ai", "payment_processors", "fraud_detection_systems"],
        analogous_crisis="2012 SWIFT network hack ($81M Bangladesh Bank robbery)",
        analogous_regulation="DORA (ICT security) + CRR3 operational risk SMA",
        current_regulations=["DORA TLPT testing", "EBA ICT risk guidelines 2019", "CRR3 operational risk SMA"],
        regulatory_gaps=[
            "No standard for adversarial robustness testing of financial AI models",
            "No mandatory red-team testing specifically for AI prompt injection",
            "DORA TLPT does not specifically cover AI model manipulation",
            "No capital add-on for AI model adversarial vulnerability",
        ],
        predicted_regulation="EBA Technical Standards on AI Model Security Testing — mandatory adversarial robustness assessment",
        predicted_year_min=2026,
        predicted_year_max=2028,
        worst_case_scenario="State-sponsored actor manipulates fraud detection AI of 3 major EU banks simultaneously via prompt injection → €500M fraudulent transactions processed before detection → coordinated attack on financial infrastructure classified as national security event.",
        description="AI systems in banking can be manipulated through adversarial inputs — carefully crafted transactions or queries that cause the AI to malfunction in an attacker's favor. Fraud detection, AML screening, and credit scoring systems are all potentially vulnerable.",
        reg_coverage_by_pillar={"pillar1_capital": 0.0, "pillar2_supervision": 0.3, "pillar3_disclosure": 0.2, "operational": 0.5, "governance": 0.3},
    ),

    AIRisk(
        id="R09",
        name="AI-Assisted Regulatory Arbitrage",
        name_fr="Arbitrage réglementaire assisté par AI",
        category="governance",
        impact_score=0.70,
        severity_score=0.58,
        reg_coverage=0.08,
        momentum_score=0.35,
        bpifrance_exposure=0.30,
        affected_institutions=["sophisticated_banks", "investment_banks", "law_firms", "compliance_fintechs"],
        analogous_crisis="Pre-2008: securitization used to arbitrage Basel I capital requirements",
        analogous_regulation="Basel IV output floor (closes IRB model arbitrage)",
        current_regulations=["CRR3 output floor (partial)", "EBA Q&A process"],
        regulatory_gaps=[
            "No prohibition on using AI to systematically exploit regulatory gaps",
            "No obligation to disclose AI-assisted compliance strategy",
            "Regulatory update cycles (years) vs AI-discovery cycles (hours) — structural asymmetry",
            "No 'spirit of the regulation' enforcement mechanism for AI strategies",
        ],
        predicted_regulation="EBA Supervisory Guidance on AI-Assisted Compliance — disclosure obligation for AI regulatory strategies",
        predicted_year_min=2028,
        predicted_year_max=2031,
        worst_case_scenario="Leading banks use AI to identify and systematically exploit CRR3 gaps faster than EBA can issue Q&A → capital understatement at scale → next crisis reveals systemic undercapitalization.",
        description="AI can analyze regulatory texts and identify exploitable gaps or optimization strategies orders of magnitude faster than human compliance teams. This structurally advantages sophisticated institutions and accelerates the race between regulators and regulated entities.",
        reg_coverage_by_pillar={"pillar1_capital": 0.1, "pillar2_supervision": 0.1, "pillar3_disclosure": 0.1, "operational": 0.1, "governance": 0.1},
    ),

    AIRisk(
        id="R10",
        name="AI-Programmable CBDC Risks",
        name_fr="CBDC programmable et risques souverains",
        category="governance",
        impact_score=0.88,
        severity_score=0.75,
        reg_coverage=0.30,
        momentum_score=0.60,
        bpifrance_exposure=0.35,
        affected_institutions=["central_banks", "commercial_banks", "payment_systems", "citizens"],
        analogous_crisis="No precedent — systemic transformation risk",
        analogous_regulation="BIS CBDC frameworks + AML/CFT",
        current_regulations=["BIS CBDC research publications", "ECB digital euro project", "MiCA (crypto only, not CBDC)"],
        regulatory_gaps=[
            "No international standard for programmable money governance",
            "No framework for AI-controlled monetary policy transmission",
            "No safeguards against algorithmic financial exclusion via CBDC rules",
            "No transparency requirement for CBDC programmability conditions",
        ],
        predicted_regulation="BIS CBDC Governance Principles — international framework for programmable money + AI-control safeguards",
        predicted_year_min=2027,
        predicted_year_max=2030,
        worst_case_scenario="ECB digital euro implemented with AI-managed spending rules → algorithm restricts transactions of certain sectors during 'crisis protocol' → digital bank run on physical cash → monetary system fragmentation.",
        description="Central Bank Digital Currencies with AI-managed programmability (conditional transactions, expiry, sector restrictions) raise unprecedented questions about monetary sovereignty, privacy, and the potential for algorithmic exclusion from the financial system.",
        reg_coverage_by_pillar={"pillar1_capital": 0.1, "pillar2_supervision": 0.4, "pillar3_disclosure": 0.3, "operational": 0.3, "governance": 0.4},
    ),
]

# Historical Basel timeline calibration data
HISTORICAL_CALIBRATION = [
    {"crisis": "Great Depression 1929",    "norm": "Glass-Steagall", "gap_years": 4,  "crisis_severity": 0.95, "political_urgency": 0.90},
    {"crisis": "Herstatt Bank 1974",       "norm": "Basel I",        "gap_years": 14, "crisis_severity": 0.60, "political_urgency": 0.65},
    {"crisis": "Asian Crisis 1997",        "norm": "Basel II",       "gap_years": 7,  "crisis_severity": 0.72, "political_urgency": 0.70},
    {"crisis": "Subprimes 2008",           "norm": "Basel III",      "gap_years": 2,  "crisis_severity": 0.98, "political_urgency": 0.98},
    {"crisis": "SVB / Credit Suisse 2023", "norm": "CRR3 (accel.)",  "gap_years": 1,  "crisis_severity": 0.65, "political_urgency": 0.80},
]

# Regulatory momentum signals (recent BIS/EBA/FSB publications on AI)
MOMENTUM_SIGNALS = {
    "R01": ["BIS 2024: AI in financial markets", "IOSCO 2023 algo trading review", "FSB 2023 AI report"],
    "R02": ["EBA ML Report 2021", "EU AI Act Art.6", "ECB 2024 ML credit risk"],
    "R03": ["EBA remote onboarding 2023", "FATF AI deepfake warning 2024"],
    "R04": ["DORA 2025 implementation", "FSB third-party AI 2024", "BIS ICT concentration 2023"],
    "R05": ["ESMA market manipulation AI 2023", "FSB AI disinformation 2024"],
    "R06": ["BIS model risk 2023", "EBA stress test framework"],
    "R07": ["EU AI Act autonomous systems", "FSB AI governance 2024"],
    "R08": ["ENISA financial AI security 2024", "DORA TLPT"],
    "R09": ["BIS regulatory technology 2023"],
    "R10": ["ECB digital euro 2024", "BIS CBDC report", "IMF CBDC 2023"],
}


def get_risk_by_id(risk_id: str) -> AIRisk:
    return next((r for r in RISK_TAXONOMY if r.id == risk_id), None)


def get_risks_by_category(category: str) -> list:
    return [r for r in RISK_TAXONOMY if r.category == category]


def get_gap_score(risk: AIRisk) -> float:
    """Regulatory Gap Score — higher = more urgent action needed."""
    return (
        0.30 * risk.impact_score
        + 0.25 * risk.severity_score
        + 0.30 * (1 - risk.reg_coverage)
        + 0.15 * risk.momentum_score
    )
