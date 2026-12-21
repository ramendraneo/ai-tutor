"""
Content: Credit Risk Analytics, Scorecards & Basel / IFRS 9
==========================================================
Separate detailed module covering:
- Core Credit Risk Equation: EL = PD * LGD * EAD (+ Unexpected Loss & Capital)
- Credit Scorecards: Weight of Evidence (WOE), Information Value (IV), Points Scaling
- Basel III/IV IRB vs Standardized & IFRS 9 3-Stage Provisioning
- Calibration, Through-the-Cycle (TTC) vs Point-in-Time (PIT), Reject Inference & Vintage Analysis
"""

TOPIC_KEY = "credit_risk"
EMOJI = "💳"
COLOR = "#2563eb"
TITLE = "Credit Risk Analytics & Basel"
SUBTITLE = "PD / LGD / EAD, Scorecards (WOE & IV), IFRS 9, Basel IRB & Reject Inference"

LESSONS = [
    {
        "id": "credit_el_basel",
        "title": "The Credit Risk Trio: PD, LGD, EAD, Expected Loss & Unexpected Loss",
        "xp": 15,
        "content": """
Har lending business (Credit Cards, Personal Loans, Mortgages, BNPL) 3 core parameters par chalta hai:

- **PD (Probability of Default):** Agle 12 mahine (ya lifetime) mein borrower ke 90+ DPD (Days Past Due) default hone ki probability (0% to 100%).
- **LGD (Loss Given Default):** Agar borrower default kar gaya, toh recovery/collateral bechne ke baad kitna % paisa permanently doobega ($1 - \\text{Recovery Rate}$).
- **EAD (Exposure at Default):** Default ke exact waqt kitna outstanding balance baaki hoga (Credit cards mein **CCF — Credit Conversion Factor** lagta hai unused limit par!).

**Core Formula:**
$$\\text{Expected Loss (EL)} = \\text{PD} \\times \\text{LGD} \\times \\text{EAD}$$

- **EL** loan pricing aur **IFRS 9 Loan Loss Provisions** mein cover hota hai.
- **Unexpected Loss (UL)** — extreme recession spikes — **Regulatory Capital (Basel III/IV)** mein hold kiya jaata hai!
""",
        "code": """
# ── Credit Portfolio Expected Loss & Revolving Credit EAD Engine ──
from dataclasses import dataclass

@dataclass
class LoanAccount:
    account_id: str
    drawn_balance: float
    credit_limit: float
    ccf: float   # Credit Conversion Factor for undrawn limit (e.g. 0.75 on cards)
    pd: float    # 12-month Probability of Default
    lgd: float   # Loss Given Default

    @property
    def ead(self) -> float:
        undrawn = max(0.0, self.credit_limit - self.drawn_balance)
        return self.drawn_balance + (self.ccf * undrawn)

    @property
    def expected_loss(self) -> float:
        return round(self.pd * self.lgd * self.ead, 2)

card = LoanAccount("CC-901", drawn_balance=40_000, credit_limit=100_000, ccf=0.75, pd=0.04, lgd=0.65)
print(f"EAD: ₹{card.ead:,.0f} | 12m Expected Loss: ₹{card.expected_loss:,.2f}")
""",
        "tip": "Credit cards / revolving lines mein log `EAD = drawn_balance` bolke galti karte hain — default se pehle distressed customers baaki limit bhi draw kar lete hain, isliye **CCF (Credit Conversion Factor)** zaruri hai!",
    },
    {
        "id": "credit_woe_iv",
        "title": "Regulatory Scorecards: Weight of Evidence (WOE) & Information Value (IV)",
        "xp": 15,
        "content": """
Banking mein XGBoost har jagah direct approve nahi hota kyunki regulators **monotonicity & transparent reason codes** maangte hain! Isliye Logistic Regression + **WOE Binning** gold standard hai.

**1. Weight of Evidence (WOE) per bin $i$:**
$$\\text{WOE}_i = \\ln\\left(\\frac{\\%\\text{ of Non-Events (Goods)}_i}{\\%\\text{ of Events (Bads)}_i}\\right)$$
- Outliers aur missing values ko cleanly handle karta hai (missing ka alag WOE bin!).
- Logistic regression features ke saath linear relationship banata hai.

**2. Information Value (IV) — Feature Selection Metric:**
$$\\text{IV} = \\sum_i (\\%\\text{Good}_i - \\%\\%\\text{Bad}_i) \\times \\text{WOE}_i$$
- `IV < 0.02`: Useless predictor
- `0.02 - 0.10`: Weak
- `0.10 - 0.30`: Medium (Strong scorecard feature)
- `0.30 - 0.50`: Strong
- `IV > 0.50`: **Suspicious!** Target leakage check karo!
""",
        "code": """
# ── WOE & Information Value (IV) Calculator ──
import numpy as np

def compute_woe_iv(good_counts: np.ndarray, bad_counts: np.ndarray):
    total_good, total_bad = good_counts.sum(), bad_counts.sum()
    dist_good = np.clip(good_counts / total_good, 1e-6, None)
    dist_bad = np.clip(bad_counts / total_bad, 1e-6, None)
    woe = np.log(dist_good / dist_bad)
    iv = float(np.sum((dist_good - dist_bad) * woe))
    return np.round(woe, 4), round(iv, 4)

# Example: Income brackets (Low, Mid, High)
goods = np.array([300, 1200, 2500])
bads  = np.array([150,  180,   70])
woe_vals, iv_score = compute_woe_iv(goods, bads)
print(f"WOE by bin: {woe_vals} | Feature IV: {iv_score}")
""",
        "warning": "Agar kisi feature ka `IV > 0.50` aaye (jaise `collection_agency_assigned`), toh almost pakka **post-default target leakage** hai!",
    },
    {
        "id": "credit_ifrs9_reject",
        "title": "IFRS 9 Staging (PIT vs TTC), Vintage Analysis & Reject Inference",
        "xp": 15,
        "content": """
Lead Credit Risk interviews mein yeh 3 topics differentiate karte hain junior vs senior candidates ko:

1. **PIT (Point-in-Time) vs TTC (Through-the-Cycle) PD:**
   - **TTC PD:** Economic cycles ke across long-run average default risk — **Basel Regulatory Capital** mein use hota hai taaki recession mein capital abruptly spike na kare.
   - **PIT PD:** Current macroeconomic state (unemployment, inflation, GDP) reflect karta hai — **IFRS 9 Accounting Provisions** mein mandatory hai!
2. **IFRS 9 3-Stage Impairment:**
   - **Stage 1 (Performing):** 12-month ECL.
   - **Stage 2 (SICR — Significant Increase in Credit Risk, e.g. 30+ DPD or PD doubled):** **Lifetime ECL**! (Huge provision jump!)
   - **Stage 3 (Credit-Impaired / 90+ DPD):** Lifetime ECL on net carrying amount.
3. **Reject Inference (Selection Bias):**
   - Hum sirf *approved* applicants ka repayment outcome dekhte hain; *rejected* applicants ka label unknown hota hai! Is bias ko fix karne ke liye **Parceling**, **Fuzzy Augmentation**, ya **Bureau-matched performance** use hota hai.
""",
        "code": """
# ── IFRS 9 Staging & Lifetime vs 12m ECL Router ──
def compute_ifrs9_ecl(dpd: int, orig_pd: float, curr_pit_pd_12m: float, lifetime_pd: float, lgd: float, ead: float) -> dict:
    # SICR trigger: 30+ DPD OR current PD >= 2x origination PD
    if dpd >= 90:
        stage, ecl = 3, 1.0 * lgd * ead
    elif dpd >= 30 or curr_pit_pd_12m >= 2.0 * orig_pd:
        stage, ecl = 2, lifetime_pd * lgd * ead
    else:
        stage, ecl = 1, curr_pit_pd_12m * lgd * ead
    return {"stage": f"Stage {stage}", "ecl": round(ecl, 2)}

print(compute_ifrs9_ecl(dpd=35, orig_pd=0.02, curr_pit_pd_12m=0.05, lifetime_pd=0.14, lgd=0.55, ead=200_000))
""",
        "tip": "Scorecard discrimination measure karne ke liye **Gini Coefficient (`2 * AUC - 1`)** aur **KS Statistic** (max separation between Good & Bad cumulative distributions) standard hain.",
    },
]

QUIZZES = [
    {
        "difficulty": "Medium",
        "question": "Ek credit card customer ka current drawn balance ₹50,000 hai aur total credit limit ₹1,50,000 hai. Agar Credit Conversion Factor (CCF) 0.70 hai, toh Exposure at Default (EAD) kitna hoga?",
        "options": [
            "₹50,000",
            "₹1,20,000 (`50,000 + 0.70 * 1,00,000` undrawn limit)",
            "₹1,50,000",
            "₹70,000",
        ],
        "correct": 1,
        "explanation": "$\\text{EAD} = \\text{Drawn} + \\text{CCF} \\times (\\text{Limit} - \\text{Drawn}) = 50,000 + 0.70 \\times 100,000 = 120,000$.",
    },
    {
        "difficulty": "Medium",
        "question": "Credit Scorecard building mein kisi feature ka Information Value (IV) 0.78 aa raha hai. Aapka pehla step kya hona chahiye?",
        "options": [
            "Turant production mein deploy kar do kyunki yeh magic feature hai",
            "Target leakage / post-origination data check karo (IV > 0.50 aksar leakage ya look-ahead bias indicate karta hai)",
            "Feature ko drop karke random noise daal do",
            "LGD ko zero kar do",
        ],
        "correct": 1,
        "explanation": "Real-world origination features rarely exceed IV 0.50; very high IV almost always signals post-origination or future-outcome leakage.",
    },
    {
        "difficulty": "Hard",
        "question": "IFRS 9 accounting mein jab ek performing borrower ka loan Stage 1 se Stage 2 (SICR — Significant Increase in Credit Risk) mein move hota hai, toh Provision (ECL) calculation mein kya change aata hai?",
        "options": [
            "Provision zero ho jaata hai",
            "Provision 12-month Expected Credit Loss se jump karke **Lifetime Expected Credit Loss** ban jaata hai",
            "Sirf EAD double hota hai",
            "LGD 0% ho jaata hai",
        ],
        "correct": 1,
        "explanation": "Stage 1 = 12-month ECL; Stage 2 (SICR, e.g. 30+ DPD ya PD spike) triggers Lifetime ECL, causing a major cliff in bank provisions.",
    },
    {
        "difficulty": "Hard",
        "question": "Basel Regulatory Capital ke liye **TTC (Through-the-Cycle) PD** kyun prefer hota hai whereas IFRS 9 ke liye **PIT (Point-in-Time) PD** chahiye hota hai?",
        "options": [
            "Dono bilkul same hain",
            "TTC PD macro cycles smooth karta hai taaki downturn mein bank capital pro-cyclicality se crash na kare; PIT PD current macro outlook reflect karta hai accurate quarterly loss provisioning ke liye",
            "PIT PD bina data ke chalta hai",
            "TTC PD sirf mortgages ke liye hai",
        ],
        "correct": 1,
        "explanation": "Pro-cyclical regulatory capital would force banks to stop lending during recessions; TTC stabilizes capital while PIT keeps accounting reserves timely.",
    },
    {
        "difficulty": "Expert",
        "question": "Aap ek naya origination credit scorecard sirf historically *approved* loans par train karte ho. Production mein har applicant par chalane par model underestimation dikha raha hai. Is bias ka naam aur cure kya hai?",
        "options": [
            "Overfitting; cure = L1 regularization",
            "**Selection Bias / Reject Inference** (rejected applicants ke default labels missing hain); cure = Credit-bureau performance tracking on rejects, **Parceling**, ya **Fuzzy Augmentation** with inverse propensity weighting",
            "Multicollinearity; cure = PCA",
            "Class imbalance; cure = accuracy metric",
        ],
        "correct": 1,
        "explanation": "Approved population is truncated (low-risk skewed). Ignoring the rejected 'through-the-door' population systematically biases PD downward on risky segments.",
    },
    {
        "difficulty": "Expert",
        "question": "Vintage Analysis mein agar 2025 Q4 cohort ka 6-months-on-book (MOB 6) cumulative 90+ DPD rate pichle saal ke Q4 cohort se 1.8x zyada dikh raha hai (despite same origination bureau scores), toh root causes kya ho sakte hain?",
        "options": [
            "Sirf SQL query galat hai",
            "Unobserved underwriting drift (e.g. promo channel shift, income verification relaxation, ya macro inflation shock) jo bureau scores mein capture nahi hua — macro/channel overlay aur cutoff tightening zaruri hai",
            "Gini coefficient 1.0 ho gaya hai",
            "CCF kam ho gaya hai",
        ],
        "correct": 1,
        "explanation": "Vintage curves isolate cohort quality at identical Months-On-Book (MOB), revealing adverse selection or macro deterioration early before portfolio-level delinquency spikes.",
    },
]

YOUTUBE_RESOURCES = [
    ("YouTube search", "YouTube search: PD LGD EAD WOE IV credit risk scorecard", "https://www.youtube.com/results?search_query=PD+LGD+EAD+WOE+IV+credit+risk+scorecard", "Opens YouTube search results for this topic; select a result whose title, channel and content match the lesson. This is a search page, not a guaranteed single video."),
]

EBOOK_RESOURCES = [
    ("Basel Framework — Calculation of RWA for Credit Risk (CRE)", "Bank for International Settlements (Free)", "https://www.bis.org/basel_framework/", "• Reference chapters on Standardized vs IRB (PD/LGD/EAD/CCF) credit risk."),
]

ARCHITECT_EXTRACT = """
### 🏛️ Lead Credit Risk Architect Extract

#### Credit Risk Modeling Lifecycle
```
[ Raw Origination + Bureau + Txn Data ]
        │
        ▼ (WOE Binning + IV Leak Check + Reject Inference)
[ PD / LGD / EAD Models ] ──► Calibration (Brier / Hosmer-Lemeshow)
        │
        ├──► Basel IRB (TTC PD) ──► Regulatory Capital (Unexpected Loss)
        └──► IFRS 9 (PIT PD)    ──► Stage 1 (12m) / Stage 2-3 (Lifetime) ECL
```
"""
