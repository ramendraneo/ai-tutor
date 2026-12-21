"""
Content: Risk Management (ERM, Model Risk & AI Governance)
=========================================================
Separate detailed module covering:
- Enterprise Risk Management (COSO, ISO 31000, Three Lines of Defense)
- Risk Appetite, KRIs, Risk Registers & Mitigation Matrices
- Model Risk Management (SR 11-7, NIST AI RMF, EU AI Act)
- Quantitative VaR / Expected Shortfall (CVaR) & Stress Testing
"""

TOPIC_KEY = "risk_management"
EMOJI = "⚖️"
COLOR = "#f97316"
TITLE = "Risk Management (ERM & AI Governance)"
SUBTITLE = "COSO / ISO 31000, 3 Lines of Defense, SR 11-7 Model Risk, VaR & AI RMF"

LESSONS = [
    {
        "id": "erm_foundations",
        "title": "Enterprise Risk Management (ERM): COSO, ISO 31000 & 3 Lines of Defense",
        "xp": 15,
        "content": """
Banking, FinTech, Insurance aur Enterprise Consulting mein **Risk Management** board-level discipline hai:

**1. Three Lines of Defense (3LoD) Model:**
- **1st Line (Business / Engineering Owners):** Jo risk create aur daily manage karte hain (e.g., Product, ML Engineers, Credit Origination).
- **2nd Line (Risk & Compliance Oversight):** Independent challenge, policy setting, Model Risk Validation (MRM), CISO/CRO teams.
- **3rd Line (Internal Audit):** Independent assurance to the Board ki 1st aur 2nd line properly kaam kar rahi hain.

**2. Risk Response Strategies (4 T's):**
- **Terminate (Avoid):** High-risk product/feature band kar do.
- **Treat (Mitigate):** Controls lagao (MFA, circuit breakers, collateral, guardrails) taaki *Inherent Risk* → *Residual Risk* kam ho.
- **Transfer:** Insurance, hedging, ya third-party SLA contracts.
- **Tolerate (Accept):** Agar residual risk **Risk Appetite** ke andar hai toh formal sign-off lekar accept karo.
""",
        "code": """
# ── Risk Register Scoring & Mitigation Tracker (Inherent vs Residual Risk) ──
from dataclasses import dataclass

@dataclass
class RiskItem:
    risk_id: str
    domain: str
    likelihood: int       # 1 (Rare) to 5 (Almost Certain)
    impact: int           # 1 (Minor) to 5 (Catastrophic)
    control_effectiveness: float  # 0.0 (No control) to 0.85 (Strong automated control)

    @property
    def inherent_score(self) -> int:
        return self.likelihood * self.impact

    @property
    def residual_score(self) -> float:
        return round(self.inherent_score * (1.0 - self.control_effectiveness), 2)

    @property
    def status(self) -> str:
        if self.residual_score >= 12:
            return "🔴 CRITICAL (Escalate to CRO)"
        if self.residual_score >= 6:
            return "🟡 MODERATE (Monitor KRI)"
        return "🟢 WITHIN APPETITE"

r1 = RiskItem("RISK-01", "LLM Hallucination in Loan Advice", likelihood=4, impact=5, control_effectiveness=0.75)
print(f"{r1.risk_id}: Inherent={r1.inherent_score} -> Residual={r1.residual_score} | {r1.status}")
""",
        "tip": "Interview mein **Inherent Risk** (controls ke bina) aur **Residual Risk** (controls lagane ke baad) ka difference hamesha clearly batao!",
    },
    {
        "id": "model_risk_ai_act",
        "title": "Model Risk Management (SR 11-7), NIST AI RMF & EU AI Act",
        "xp": 15,
        "content": """
2026 ke Job Market mein **AI Governance & Model Risk Management (MRM)** sabse fast-growing leadership skill stack hai!

**1. Federal Reserve SR 11-7 (Gold Standard for Model Risk):**
- **3 Pillars:**
  1. **Model Development & Documentation:** Conceptual soundness, assumptions, limitations, data lineage.
  2. **Effective Challenge (Independent Validation):** 2nd line validator model ko challenge kare — sensitivity analysis, backtesting, out-of-time validation, challenger models.
  3. **Governance & Ongoing Monitoring:** Model Inventory (Tier 1 High Materiality vs Tier 3 Low), quarterly performance & drift tracking.

**2. NIST AI RMF (`Govern -> Map -> Measure -> Manage`) & EU AI Act:**
- **EU AI Act Risk Tiers:**
  - *Unacceptable Risk (Banned):* Social scoring, manipulative subliminal AI.
  - *High Risk (Strict Compliance):* **Credit Scoring**, **HR Recruitment/Promotion AI**, Biometric ID — mandatory human oversight, bias audits, technical docs, aur logging chahiye!
""",
        "code": """
# ── SR 11-7 Model Tiering & Validation Gate Policy ──
def classify_model_tier(annual_financial_exposure_usd: float, regulatory_or_hr_impact: bool) -> dict:
    \"\"\"Materiality + regulatory impact ke hisab se validation rigor assign karta hai.\"\"\"
    if regulatory_or_hr_impact or annual_financial_exposure_usd >= 10_000_000:
        return {
            "tier": "Tier 1 (High Risk)",
            "validation_freq": "Annual + Pre-Deployment Independent MRM Sign-off",
            "requirements": ["Challenger Model", "Fairness/Bias Audit", "PSI Monthly", "Human-in-Loop"],
        }
    if annual_financial_exposure_usd >= 1_000_000:
        return {"tier": "Tier 2 (Medium)", "validation_freq": "Every 18-24 Months", "requirements": ["Backtest", "PSI Quarterly"]}
    return {"tier": "Tier 3 (Low)", "validation_freq": "Self-Attestation + Monitoring", "requirements": ["Smoke Tests"]}

print(classify_model_tier(2_000_000, regulatory_or_hr_impact=True))
""",
        "warning": "Same team jo model banati hai (1st Line) woh khud usse final validate/approve nahi kar sakti — SR 11-7 **Independent Effective Challenge** mandatory maanta hai!",
    },
    {
        "id": "quant_var_stress",
        "title": "Quantitative Risk: VaR, Expected Shortfall (CVaR) & Stress Testing",
        "xp": 15,
        "content": """
Tail risk measure karne ke liye sirf standard deviation ($\sigma$) kaafi nahi hota — kyunki crashes fat-tailed hote hain!

- **Value at Risk (VaR 99%):** *"Normal market mein 99% confidence hai ki 10-day loss $X$ se zyada nahi hoga."*
  - **VaR ki Biggest Weakness:** VaR yeh nahi batata ki agar 1% worst-case breach hua toh loss kitna bada hoga! (Not sub-additive!)
- **Expected Shortfall / CVaR (Conditional VaR):** Worst 1% tail events ka **average loss**! Basel III ne trading book ke liye VaR ko replace karke **Expected Shortfall (97.5%)** mandatory kar diya hai.
- **Stress Testing & Reverse Stress Testing:** Historical shocks (2008 GFC, COVID) + hypothetical macro scenarios (+300 bps rate hike) simulate karna.
""",
        "code": """
# ── Monte Carlo Portfolio VaR & Expected Shortfall (CVaR) ──
import numpy as np

def monte_carlo_var_cvar(portfolio_val: float, mu: float, sigma: float, sims: int = 50_000, alpha: float = 0.99):
    rng = np.random.default_rng(7)
    returns = rng.normal(mu, sigma, sims)
    losses = -portfolio_val * returns  # Positive number = loss
    var_threshold = np.percentile(losses, alpha * 100)
    cvar = losses[losses >= var_threshold].mean()  # Tail average beyond VaR
    return float(var_threshold), float(cvar)

var99, cvar99 = monte_carlo_var_cvar(10_000_000, mu=0.0002, sigma=0.015)
print(f"99% 1-Day VaR: ${var99:,.0f} | Expected Shortfall (CVaR): ${cvar99:,.0f}")
""",
        "tip": "Interview punchline: 'VaR answers *how bad can a normal bad day get*, while Expected Shortfall (CVaR) answers *if things blow up beyond VaR, how bad is the average crash?*' ",
    },
]

QUIZZES = [
    {
        "difficulty": "Medium",
        "question": "Three Lines of Defense (3LoD) framework mein Model Risk Validation (independent model challenge) aur Risk Policy setting kis line ki responsibility hoti hai?",
        "options": [
            "1st Line (Business & ML Developers)",
            "2nd Line (Risk Management & Compliance Oversight)",
            "3rd Line (External Customers)",
            "Marketing Team",
        ],
        "correct": 1,
        "explanation": "1st Line risk own aur operate karti hai; 2nd Line (Risk/MRM/Compliance) policies aur independent challenge deti hai; 3rd Line Internal Audit board ko assurance deta hai.",
    },
    {
        "difficulty": "Medium",
        "question": "EU AI Act ke hisab se Credit Scoring aur HR Recruitment/Promotion ke liye use hone wale ML/AI systems kis category mein aate hain?",
        "options": [
            "Minimal Risk (Zero compliance needed)",
            "High-Risk AI Systems (mandatory risk management, bias audit, transparency, human oversight & logging)",
            "Unacceptable Risk (Completely banned)",
            "Entertainment AI",
        ],
        "correct": 1,
        "explanation": "Creditworthiness assessment aur employment/HR decisioning EU AI Act Annex III ke under High-Risk AI hain.",
    },
    {
        "difficulty": "Hard",
        "question": "Risk quantification mein Expected Shortfall (CVaR) ko Value-at-Risk (VaR) se mathematically aur practically superior kyun maana jaata hai?",
        "options": [
            "VaR compute karne mein 100x slow hai",
            "VaR tail severity ignore karta hai aur coherent (sub-additive) nahi hai, jabki Expected Shortfall tail losses ka conditional mean deta hai aur diversification rewards properly capture karta hai",
            "VaR sirf negative numbers deta hai",
            "CVaR mein probability 100% hoti hai",
        ],
        "correct": 1,
        "explanation": "Basel III shifted to Expected Shortfall specifically because VaR can penalize diversification (fails sub-additivity) and hides extreme tail blowups.",
    },
    {
        "difficulty": "Hard",
        "question": "Ek bank ne apni hi Credit ML modeling team ko bola ki woh apne model ka SR 11-7 validation sign-off khud kar dein taaki launch fast ho. Regulator isse reject kyun karega?",
        "options": [
            "SR 11-7 sirf Python 2.7 allow karta hai",
            "SR 11-7 requires **Effective Challenge** by an independent 2nd-line validator with organizational stature and incentives separate from model developers",
            "Validation sirf cloud vendor karta hai",
            "Models ko kabhi validate nahi karte",
        ],
        "correct": 1,
        "explanation": "Independence of validation is the cornerstone of SR 11-7; self-review violates effective challenge.",
    },
    {
        "difficulty": "Expert",
        "question": "**Reverse Stress Testing** traditional Stress Testing se kaise alag hota hai aur board risk committees isse kyun pasand karti hain?",
        "options": [
            "Yeh sirf historical data replay karta hai",
            "Traditional stress test ek macro shock assume karke impact nikalta hai; Reverse Stress Testing pehle business-failure point define karta hai (e.g. capital insolvency) aur backward trace karta hai ki kaunse combined shocks wahan pahuncha sakte hain",
            "Yeh risks ko ignore karta hai",
            "Yeh sirf equity prices check karta hai",
        ],
        "correct": 1,
        "explanation": "Reverse stress testing uncovers hidden 'blind-spot' correlated vulnerabilities and non-linear break points that standard forward shocks miss.",
    },
    {
        "difficulty": "Expert",
        "question": "Enterprise mein Third-Party LLM API vendor (e.g., external GenAI provider) par **Concentration + Model Drift Risk** mitigate karne ka complete ERM control design kya hoga?",
        "options": [
            "Vendor ke saath email par trust agreement likh lo",
            "Multi-provider abstraction gateway (failover), pinned model snapshots + CI/CD golden eval gates (detect silent vendor updates), contractual SLA/DPA + zero-retention, aur fallback open-weights model readiness",
            "Saare logs delete kar do",
            "Sirf 1st line developer se review karwao",
        ],
        "correct": 1,
        "explanation": "External LLM APIs can silently change weights/behavior (model drift) or go down (concentration risk). Technical decoupling + continuous evals + legal DPA cover both operational and model risk.",
    },
]

YOUTUBE_RESOURCES = [
    ("YouTube search", "YouTube search: Bionic Turtle FRM operational market credit risk", "https://www.youtube.com/results?search_query=Bionic+Turtle+FRM+operational+market+credit+risk", "Opens YouTube search results for this topic; select a result whose title, channel and content match the lesson. This is a search page, not a guaranteed single video."),
    ("YouTube search", "YouTube search: NIST AI RMF overview", "https://www.youtube.com/results?search_query=NIST+AI+RMF+overview", "Opens YouTube search results for this topic; select a result whose title, channel and content match the lesson. This is a search page, not a guaranteed single video."),
]

EBOOK_RESOURCES = [
    ("Federal Reserve SR 11-7 Guidance on Model Risk Management", "Federal Reserve (Free Official)", "https://www.federalreserve.gov/supervisionreg/srletters/sr1107.htm", "• The foundational 20-page document every Risk & AI Governance lead must read."),
    ("NIST AI Risk Management Framework (AI RMF 1.0)", "NIST (Free Official PDF)", "https://www.nist.gov/itl/ai-risk-management-framework", "• Practical playbook for trustworthy, auditable enterprise AI."),
]

ARCHITECT_EXTRACT = """
### 🏛️ Lead Risk & AI Governance Architect Extract

#### Enterprise Risk & AI Control Architecture
```
[ 1st Line: ML / Product Teams ] ──► Model Card + Lineage + Automated Eval Gates
               │
               ▼ (Independent Challenge)
[ 2nd Line: MRM / CRO / CISO ]   ──► SR 11-7 Validation + Bias Audit + Risk Appetite KRIs
               │
               ▼ (Assurance)
[ 3rd Line: Internal Audit ]     ──► Control Effectiveness Testing & Board Reporting
```
"""
