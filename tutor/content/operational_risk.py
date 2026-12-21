"""
Content: Operational Risk, RCSA, LDA & Operational Resilience (DORA)
====================================================================
Separate detailed module covering:
- Basel Operational Risk & SMA (Standardized Measurement Approach)
- RCSA (Risk & Control Self-Assessment), Loss Event Taxonomy & KRIs
- Loss Distribution Approach (LDA): Frequency (Poisson) x Severity (Lognormal) Monte Carlo
- Third-Party, Cyber-OpRisk, Fraud/AML Controls & DORA Resilience
"""

TOPIC_KEY = "operational_risk"
EMOJI = "⚙️"
COLOR = "#dc2626"
TITLE = "Operational Risk & Resilience"
SUBTITLE = "RCSA, KRIs, Basel SMA, Loss Distribution Monte Carlo (LDA) & DORA"

LESSONS = [
    {
        "id": "oprisk_rcsa_kri",
        "title": "Operational Risk Taxonomy, RCSA & Key Risk Indicators (KRIs)",
        "xp": 15,
        "content": """
Credit aur Market risk mein aap return ke liye risk lete ho, par **Operational Risk** woh risk hai jo failed internal processes, people, systems, ya external events (cyber/fraud/outage) se aata hai!

**1. Basel 7 Loss Event Categories:**
- Internal Fraud, External Fraud, Employment Practices/Workplace Safety, Clients/Products/Business Practices, Damage to Physical Assets, Business Disruption & System Failures, Execution/Delivery/Process Management.

**2. The Operational Risk Toolkit:**
- **RCSA (Risk & Control Self-Assessment):** Har business unit workshop karke apna *Inherent Risk*, *Control Design/Operating Effectiveness*, aur *Residual Risk* assess karti hai.
- **KRIs (Key Risk Indicators — Leading!) vs KPIs:**
  - *Lagging Loss:* "$2M wire fraud loss hua."
  - *Leading KRI:* "Unpatched critical CVEs > 7 days", "Manual spreadsheet overrides %", "Maker-Checker bypasses". KRI breach hote hi red/amber threshold action trigger karta hai!
""",
        "code": """
# ── Automated KRI Threshold Monitor (Leading Early-Warning System) ──
def evaluate_kris(metrics: dict) -> list[str]:
    rules = {
        "unpatched_critical_cves": (0, 2, "Critical vulnerabilities > SLA"),
        "failed_backup_drills_pct": (0.0, 5.0, "DR recovery test failure rate"),
        "manual_ledger_overrides": (5, 20, "Manual overrides bypassing Maker-Checker"),
    }
    alerts = []
    for k, (amber, red, desc) in rules.items():
        val = metrics.get(k, 0)
        if val > red:
            alerts.append(f"🔴 RED KRI [{k}={val}]: {desc} — Immediate Escalation!")
        elif val > amber:
            alerts.append(f"🟡 AMBER KRI [{k}={val}]: {desc} — Action Plan Needed")
        else:
            alerts.append(f"🟢 GREEN [{k}={val}]")
    return alerts

for line in evaluate_kris({"unpatched_critical_cves": 3, "failed_backup_drills_pct": 0.0, "manual_ledger_overrides": 12}):
    print(line)
""",
        "tip": "Interview mein hamesha **Leading KRIs** (jo loss hone se pehle warn karein) aur **Lagging Loss Data** ka fark batao!",
    },
    {
        "id": "oprisk_lda_sma",
        "title": "Loss Distribution Approach (LDA Monte Carlo) & Basel SMA",
        "xp": 15,
        "content": """
Operational losses mein **High-Frequency Low-Impact (HFLI)** (jaise chhote card chargebacks) aur **Low-Frequency High-Impact (LFHI)** (jaise massive cyber breach ya rogue trading) dono hote hain!

**1. Loss Distribution Approach (LDA):**
- **Frequency Distribution:** Saal mein kitni baar loss event hoga $\\sim \\text{Poisson}(\\lambda)$.
- **Severity Distribution:** Har event ka dollar loss $\\sim \\text{Lognormal}(\\mu, \\sigma)$ ya Generalized Pareto (EVT — Extreme Value Theory) tail ke liye!
- **Compound Annual Loss:** 100,000 Monte Carlo years simulate karke **99.9th percentile** par **OpVaR (Operational Risk Capital)** nikalte hain!

**2. Basel III Standardized Measurement Approach (SMA):**
- Regulators ne internal AMA (LDA) ko replace karke standardized **BIC (Business Indicator Component)** $\\times$ **ILM (Internal Loss Multiplier — based on 10-year historical losses)** laaya taaki banks capital gaming na kar sakein (par internal LDA abhi bhi ICAAP/Stress Testing mein use hota hai!).
""",
        "code": """
# ── Operational Risk LDA Monte Carlo Simulator (Poisson x Lognormal -> 99.9% OpVaR) ──
import numpy as np

def simulate_op_risk_capital(lam_freq: float, sev_mu: float, sev_sigma: float, years: int = 20_000) -> dict:
    rng = np.random.default_rng(101)
    annual_losses = np.zeros(years)
    counts = rng.poisson(lam_freq, size=years)
    for yr in range(years):
        if counts[yr] > 0:
            severities = rng.lognormal(mean=sev_mu, sigma=sev_sigma, size=counts[yr])
            annual_losses[yr] = severities.sum()
    return {
        "expected_annual_loss": round(float(annual_losses.mean()), 2),
        "op_var_99_9": round(float(np.percentile(annual_losses, 99.9)), 2),
    }

print(simulate_op_risk_capital(lam_freq=12.0, sev_mu=10.0, sev_sigma=1.4))
""",
        "warning": "Operational risk mein **Near-Misses** (events jahan control ne last second loss bacha liya) log karna mandatory hai — woh future catastrophic LFHI loss ke free warning signals hote hain!",
    },
    {
        "id": "oprisk_dora_tprm",
        "title": "Third-Party Risk (TPRM), Cyber-OpRisk & DORA Operational Resilience",
        "xp": 15,
        "content": """
Aaj ke cloud + AI era mein **Operational Risk = Third-Party & Tech Resilience Risk**!

- **TPRM (Third-Party Risk Management):** Cloud providers, LLM APIs, payment gateways par **Fourth-Party / Concentration Risk** assess karna, SOC 2 Type II reports check karna, aur exit plans banana.
- **DORA (EU Digital Operational Resilience Act):** Financial entities ke liye strict mandates:
  - Critical Business Services ke liye **Impact Tolerance (Max Tolerable Downtime / RTO)** define karo.
  - ICT Incident Reporting timelines (hours mein!).
  - Threat-Led Penetration Testing (TLPT) aur multi-vendor resilience drills.
""",
        "code": """
# ── Third-Party Vendor Tiering & Resilience Score ──
def vendor_criticality(supports_core_payment_or_ai: bool, stores_pii: bool, single_point_of_failure: bool) -> str:
    score = (3 if supports_core_payment_or_ai else 0) + (2 if stores_pii else 0) + (3 if single_point_of_failure else 0)
    if score >= 6:
        return "🔴 TIER 1 CRITICAL: Requires SOC2 Type II, Annual DR Test, & Multi-Vendor Exit Plan"
    if score >= 3:
        return "🟡 TIER 2 IMPORTANT: Annual Security Questionnaire + SLA Review"
    return "🟢 TIER 3 STANDARD"

print(vendor_criticality(True, True, True))
""",
        "tip": "Operational Resilience mein mindset shift samjho: Pehle hum sochte the 'Fail hone se kaise rokein?', ab DORA kehta hai **'Assume breach/outage WILL happen — kitni jaldi aur safely recover karoge within Impact Tolerance?'**",
    },
]

QUIZZES = [
    {
        "difficulty": "Medium",
        "question": "Operational Risk mein **KRI (Key Risk Indicator)** aur **Loss Event** mein kya difference hai?",
        "options": [
            "Dono bilkul same hain",
            "KRI ek **leading** metric hai jo control weakness ya badhte risk ko loss hone se pehle signal karta hai; Loss Event ek **lagging** historical outcome hai",
            "KRI sirf HR department use karta hai",
            "Loss Event hamesha future predict karta hai",
        ],
        "correct": 1,
        "explanation": "Leading KRIs (e.g. unpatched critical CVEs, reconciliation backlog) enable proactive intervention before financial loss occurs.",
    },
    {
        "difficulty": "Medium",
        "question": "Loss Distribution Approach (LDA) Monte Carlo simulation mein typically Frequency aur Severity ke liye kaunsi distributions pair ki jaati hain?",
        "options": [
            "Uniform Frequency + Uniform Severity",
            "Poisson (ya Negative Binomial) Frequency + Heavy-Tailed Lognormal / Generalized Pareto Severity",
            "Normal Frequency + Bernoulli Severity",
            "Exponential Frequency + Binomial Severity",
        ],
        "correct": 1,
        "explanation": "Count of discrete operational incidents follows Poisson/NegBin, while dollar loss severity is heavily right-skewed (Lognormal / EVT Pareto).",
    },
    {
        "difficulty": "Hard",
        "question": "RCSA (Risk & Control Self-Assessment) mein ek process ka **Inherent Risk** High (20/25) hai, aur team ke paas ek manual spreadsheet check hai par pichle 6 mahine mein 3 baar bypass ho chuka hai. **Residual Risk** kaisa rate hona chahiye?",
        "options": [
            "Low, kyunki control document mein likha hua hai",
            "High — kyunki control ka **Operating Effectiveness** weak hai (design paper par hone se residual risk kam nahi hota jab tak execution reliable na ho)",
            "Zero",
            "Negative",
        ],
        "correct": 1,
        "explanation": "Risk reduction depends on BOTH Control Design AND Operating Effectiveness. Broken manual controls leave Residual Risk near Inherent Risk!",
    },
    {
        "difficulty": "Hard",
        "question": "Basel III ne banks ke internal AMA (LDA) ko regulatory capital ke liye **SMA (Standardized Measurement Approach)** se replace kyun kiya?",
        "options": [
            "LDA bahut fast tha",
            "Internal AMA models banks ke beech incomparable the aur assumptions tweak karke regulatory capital artificially kam karne (model gaming) ka risk tha; SMA Business Indicator + 10-year Loss Multiplier se standardized transparency deta hai",
            "Operational risk khatam ho gaya",
            "SMA bina data ke random number deta hai",
        ],
        "correct": 1,
        "explanation": "SMA enforces comparability across banks via Business Indicator Component (BIC) adjusted by actual 10-year historical operational loss experience (ILM).",
    },
    {
        "difficulty": "Expert",
        "question": "Severe tail operational risk (LFHI events jaise rogue trading ya systemic cyber outage) ko sirf standard Lognormal severity se model karne par 99.9th percentile OpVaR underestimate kyun ho sakta hai, aur mathematical fix kya hai?",
        "options": [
            "Sample size 100 rakhne se fix ho jaata hai",
            "Lognormal body ko fit karte hue extreme tail ko under-weight kar sakta hai; **Extreme Value Theory (EVT — Peaks Over Threshold / Generalized Pareto Distribution)** + **Scenario Analysis workshops** se tail shape ($\\xi$) separately fit karte hain",
            "Mean use karne se fix ho jaata hai",
            "Poisson lambda zero kar do",
        ],
        "correct": 1,
        "explanation": "Body-fitting distorts the 99.9% tail. Spliced severity models (Lognormal body + GPD/EVT above threshold $u$) plus expert scenario analysis capture catastrophic tails.",
    },
    {
        "difficulty": "Expert",
        "question": "DORA (Digital Operational Resilience Act) ke under ek cloud-hosted AI payment platform ke liye **Concentration Risk + Impact Tolerance** audit pass karne ke liye kaunsa evidence required hai?",
        "options": [
            "Sirf vendor ka marketing brochure",
            "Important Business Services (IBS) mapping, quantified Max Tolerable Downtime (RTO/RPO), active tested multi-region/exit strategy, fourth-party dependency register, aur live chaos/DR drill logs",
            "Ek annual password change policy",
            "Single-region VM snapshot",
        ],
        "correct": 1,
        "explanation": "Operational resilience demands end-to-end service mapping, tested recovery within Impact Tolerance, and credible exit/substitutability plans for critical ICT third parties.",
    },
]

YOUTUBE_RESOURCES = [
    ("YouTube search", "YouTube search: Bionic Turtle operational risk LDA Basel SMA RCSA", "https://www.youtube.com/results?search_query=Bionic+Turtle+operational+risk+LDA+Basel+SMA+RCSA", "Opens YouTube search results for this topic; select a result whose title, channel and content match the lesson. This is a search page, not a guaranteed single video."),
]

EBOOK_RESOURCES = [
    ("Basel III: Finalising Post-Crisis Reforms — Operational Risk (OPE)", "BIS (Free Official)", "https://www.bis.org/basel_framework/standard/OPE.htm", "• Official Standardized Measurement Approach (SMA) & Principles for Sound Management of Operational Risk."),
]

ARCHITECT_EXTRACT = """
### 🏛️ Lead Operational Risk & Resilience Extract

#### 4 Pillars of Modern Operational Risk
1. **RCSA + Risk Register:** Inherent Risk → Control Design & Operating Testing → Residual Risk.
2. **Leading KRIs:** Real-time alerts *before* loss happens (CVEs, manual overrides, queue backlogs).
3. **Capital & Stressing:** Basel SMA + Internal LDA (Poisson × Lognormal/EVT) + Scenario Analysis.
4. **DORA / ICT Resilience:** Third-party concentration governance + Impact Tolerance drills.
"""
