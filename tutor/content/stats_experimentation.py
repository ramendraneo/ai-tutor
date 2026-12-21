"""
Content: Statistics, Probability & Experimentation — Lead AI & Risk Track
========================================================================
Hinglish mein complete Statistics module:
- Conditional Probability, Bayes Theorem & False Positive Paradox
- Distributions, Entropy & KL Divergence
- A/B Testing, Power Analysis, CUPED Variance Reduction & Multiple Testing
- Production Drift Statistics (PSI, KS Test, Chi-Square)
"""

TOPIC_KEY = "stats"
EMOJI = "📉"
COLOR = "#14b8a6"
TITLE = "Statistics & Experimentation"
SUBTITLE = "Bayes, Distributions, A/B Testing, Power Analysis, Causal Inference & Drift Stats"

LESSONS = [
    {
        "id": "stats_bayes",
        "title": "Conditional Probability, Bayes Theorem & False Positive Paradox",
        "xp": 15,
        "content": """
Data Science, Credit Risk, Fraud, aur Cyber Detection mein sabse common trap hai **Base Rate Neglect (False Positive Paradox)**!

**Bayes Theorem:**
$$P(A|B) = \\frac{P(B|A) \\cdot P(A)}{P(B)}$$

- **Prior $P(A)$:** Disease, Fraud, ya Cyber Attack hone ki actual baseline probability (e.g., 0.1%).
- **Likelihood $P(B|A)$:** Agar event sach mein hua, toh alert fire hone ki probability (Sensitivity / Recall, e.g., 99%).
- **Posterior $P(A|B)$:** Alert fire hone ke baad *sach mein* fraud/attack hone ki probability (Precision).

**Shocking Reality:** Agar fraud rate sirf 0.1% hai aur aapka detector 99% accurate (1% false positive rate) hai, toh 1,000 alerts mein se **sirf ~9% hi real fraud honge**! Baki 91% false alarms honge!
""",
        "code": """
# ── Bayesian Sequential Belief Updater (Fraud / Cyber Alert ke liye) ──
def bayesian_update(prior: float, sensitivity: float, false_positive_rate: float) -> float:
    \"\"\"Alert trigger hone ke baad updated posterior probability nikalta hai.\"\"\"
    p_alert_given_fraud = sensitivity
    p_alert_given_clean = false_positive_rate
    evidence = (p_alert_given_fraud * prior) + (p_alert_given_clean * (1.0 - prior))
    return (p_alert_given_fraud * prior) / evidence

# Base rate = 0.5% fraud, Detector sensitivity = 95%, FPR = 2%
p1 = bayesian_update(prior=0.005, sensitivity=0.95, false_positive_rate=0.02)
# Agar ek aur independent signal (e.g. device mismatch) bhi fire ho jaye:
p2 = bayesian_update(prior=p1, sensitivity=0.85, false_positive_rate=0.05)

print(f"After 1st alert: {p1:.1%} | After 2nd independent alert: {p2:.1%}")
""",
        "tip": "Interview mein hamesha bolo: 'Low base-rate problems (fraud/cyber/rare disease) mein single alert par block mat karo — sequential Bayesian evidence ya multi-signal confirmation use karo!'",
    },
    {
        "id": "stats_ab_testing",
        "title": "A/B Testing, Power Analysis, Peeking Trap & CUPED",
        "xp": 15,
        "content": """
Product Analytics, HR Experiments aur LLM Prompt A/B Testing mein 4 concepts sabse zyada puche jaate hain:

1. **Type I Error ($\\alpha$, False Positive):** Sahi null hypothesis ko galat reject karna (usually $\\alpha = 0.05$).
2. **Type II Error ($\\beta$) & Power ($1 - \\beta$):** Real effect ko detect kar paane ki capability (standard Power = 80%).
3. **Sample Size Formula:** Variance $\\sigma^2$ badhne par sample size badhta hai; Minimum Detectable Effect (**MDE**) chhota hone par sample size $1 / \\text{MDE}^2$ se explode hota hai!
4. **Peeking Problem:** Har roz p-value dekh kar test jaldi rokne se False Positive Rate 5% se **25-30%** tak pahunch jaata hai! Fix: Pre-commit sample size, ya **Sequential Testing (mSPRT)** / **Bayesian A/B** use karo.
5. **CUPED (Variance Reduction):** Pre-experiment covariate (e.g. user ka pichle mahine ka spend) subtract karke variance kam karte hain — test 30-50% jaldi khatam hota hai!
""",
        "code": """
# ── Sample Size Calculator (Two-Proportion Z-Test for Conversion A/B Test) ──
import math

def ab_sample_size_per_variant(p_baseline: float, mde_abs: float, alpha: float = 0.05, power: float = 0.80) -> int:
    \"\"\"Approx sample size per group using normal approximation (Z_alpha/2=1.96, Z_beta=0.84).\"\"\"
    z_alpha = 1.96 if alpha == 0.05 else 2.576
    z_beta = 0.8416 if power == 0.80 else 1.2816
    p2 = p_baseline + mde_abs
    pooled_var = p_baseline * (1 - p_baseline) + p2 * (1 - p2)
    n = ((z_alpha + z_beta) ** 2 * pooled_var) / (mde_abs ** 2)
    return math.ceil(n)

# Baseline 10% conversion, 1% absolute lift (+10% relative) detect karna hai:
print("Users needed per variant:", ab_sample_size_per_variant(0.10, 0.01))
""",
        "warning": "Agar ek saath 20 metrics test kar rahe ho (Multiple Comparisons), toh $\\alpha = 0.05$ par 1 metric sirf luck se significant dikhega! **Benjamini-Hochberg (FDR)** ya **Bonferroni** correction lagao.",
    },
    {
        "id": "stats_distributions_drift",
        "title": "Distributions, Central Limit Theorem & Production Data Drift (PSI / KS)",
        "xp": 15,
        "content": """
Models sirf code se fail nahi hote — woh **data drift** se silently fail hote hain!

**Key Distributions & Theorems:**
- **Central Limit Theorem (CLT):** Chahe underlying distribution skewed ho (income, latency, claim size), sample means ka distribution large $n$ par Normal ho jaata hai — isliye t-test aur confidence intervals kaam karte hain!
- **Heavy-Tailed Distributions (Pareto / Lognormal):** Operational losses, cyber breach damages, aur transaction amounts skewed hote hain — yahan Mean misleading hota hai, **p95/p99** aur **Median** dekho!

**Production Drift Metrics (Risk & ML Monitoring):**
- **PSI (Population Stability Index):** Credit Risk aur MLOps ka industry standard!
  - `PSI < 0.10`: No significant drift (Green)
  - `0.10 <= PSI < 0.25`: Moderate drift — investigate karo (Amber)
  - `PSI >= 0.25`: Major drift — model retrain/recalibrate karo (Red!)
- **KS Test (Kolmogorov-Smirnov):** Continuous distributions ke max CDF gap check karta hai.
""",
        "code": """
# ── Population Stability Index (PSI) Calculator for Feature/Score Drift ──
import numpy as np

def calculate_psi(expected: np.ndarray, actual: np.ndarray, bins: int = 10) -> float:
    \"\"\"Baseline vs Production distribution shift measure karta hai.\"\"\"
    breakpoints = np.quantile(expected, np.linspace(0, 1, bins + 1))
    breakpoints[0], breakpoints[-1] = -np.inf, np.inf

    exp_counts, _ = np.histogram(expected, bins=breakpoints)
    act_counts, _ = np.histogram(actual, bins=breakpoints)

    # Zero-division aur log(0) se bachne ke liye small epsilon clip
    exp_pct = np.clip(exp_counts / len(expected), 1e-4, None)
    act_pct = np.clip(act_counts / len(actual), 1e-4, None)

    return float(np.sum((act_pct - exp_pct) * np.log(act_pct / exp_pct)))

rng = np.random.default_rng(42)
train_scores = rng.normal(680, 40, 5000)
prod_shifted = rng.normal(645, 50, 5000)
print(f"Credit Score PSI: {calculate_psi(train_scores, prod_shifted):.3f} (>= 0.25 means major shift!)")
""",
        "tip": "Credit Risk aur Banking mein **PSI** sirf input features par nahi, balki predicted PD scores par bhi har mahine track hota hai.",
    },
]

QUIZZES = [
    {
        "difficulty": "Medium",
        "question": "Ek cyber intrusion detector 99% attacks pakadta hai aur 1% false positive rate rakhta hai. Agar real traffic mein sirf 0.1% packets malicious hain, toh ek alert aane par packet ke sach mein malicious hone ki probability kitni hogi?",
        "options": [
            "99% pakka malicious hoga",
            "Sirf ~9% (Base Rate / False Positive Paradox ke karan 91% alerts false alarms honge)",
            "50% exact",
            "0.01%",
        ],
        "correct": 1,
        "explanation": "100,000 packets mein ~100 malicious hain (99 caught), par 99,900 clean packets mein 1% = ~999 false positives! So Precision = 99 / (99 + 999) ≈ 9%.",
    },
    {
        "difficulty": "Medium",
        "question": "A/B test mein Minimum Detectable Effect (MDE) 2% se ghata kar 1% karne par required sample size par kya asar padega?",
        "options": [
            "Sample size aadha ho jayega",
            "Sample size lagbhag 4x badh jayega (kyunki $n \\propto 1/\\text{MDE}^2$)",
            "Sample size same rahega",
            "Sirf p-value change hoga",
        ],
        "correct": 1,
        "explanation": "Chhote effect size ko noise se alag dikhane ke liye standard error aadha karna padta hai, jiske liye $4\\times$ observations chahiye.",
    },
    {
        "difficulty": "Hard",
        "question": "Aapke credit model ka production Population Stability Index (PSI) 0.32 aa raha hai. Iska exact operational meaning kya hai?",
        "options": [
            "Model accuracy 32% hai",
            "Major distribution shift ($\\text{PSI} \\ge 0.25$) — training aur live population alag ho chuki hain; immediate investigation aur recalibration/retraining chahiye",
            "Koi drift nahi hai, sab green hai",
            "Feature scaling double ho gayi hai",
        ],
        "correct": 1,
        "explanation": "Standard banking PSI rule of thumb: <0.10 stable, 0.10-0.25 moderate shift, >=0.25 significant shift requiring action.",
    },
    {
        "difficulty": "Hard",
        "question": "Product team har subah A/B test ka p-value check kar rahi hai aur jaise hi Day 4 par $p < 0.05$ dikhta hai, test stop kar deti hai. Is practice ka sabse bada statistical flaw kya hai?",
        "options": [
            "Power 100% ho jaati hai",
            "Peeking / Optional Stopping bias ke karan actual False Positive Rate (Type I error) 5% se badh kar 25-30% ho jaata hai",
            "Sample mean biased ho jaata hai zero ki taraf",
            "CUPED break ho jaata hai",
        ],
        "correct": 1,
        "explanation": "Multiple peeks inflate family-wise Type I error drastically. Either wait for fixed sample horizon or use always-valid sequential p-values (mSPRT).",
    },
    {
        "difficulty": "Expert",
        "question": "Network effects wale marketplace (jaise rider-driver matching ya social feed) par random user-level A/B test biased kyun ho jaata hai aur solution kya hai?",
        "options": [
            "Normal distribution fail ho jaati hai",
            "SUTVA violation (Spillover / Interference — treatment users control users se shared supply chheen lete hain); fix via **Cluster Randomization (geo/market)** ya **Switchback Experiments**",
            "Bonferroni correction lagane se fix ho jaata hai",
            "Sirf sample size badhana kaafi hai",
        ],
        "correct": 1,
        "explanation": "Stable Unit Treatment Value Assumption (SUTVA) tootne par control group contaminate hota hai. Geo-clustering ya time-based switchback designs interference isolate karte hain.",
    },
    {
        "difficulty": "Expert",
        "question": "A/B test mein **CUPED** (Controlled-experiment Using Pre-Experiment Data) variance kam kaise karta hai bina bias laaye?",
        "options": [
            "Outliers delete karke",
            "Har user ke metric $Y_i$ mein se $\\theta (X_i - \\bar{X})$ subtract karke jahan $X_i$ strictly pre-experiment covariate hai aur $\\theta = \\frac{\\text{Cov}(Y, X)}{\\text{Var}(X)}$",
            "Control group ka sample size 2x karke",
            "p-value ko 2 se divide karke",
        ],
        "correct": 1,
        "explanation": "Kyunki pre-experiment $X_i$ treatment assignment se independent hai, $\\mathbb{E}[X_{\\text{treat}}] = \\mathbb{E}[X_{\\text{ctrl}}]$ — so estimator strictly unbiased rehta hai while removing pre-existing user variance!",
    },
]

YOUTUBE_RESOURCES = [
    ("StatQuest with Josh Starmer", "StatQuest — official statistics and machine-learning channel", "https://www.youtube.com/user/joshstarmer", "Channel link. Search for probability, p-values, statistical power, distributions, Bayes and hypothesis testing."),
    ("YouTube search", "YouTube search: Ronny Kohavi AB Testing CUPED", "https://www.youtube.com/results?search_query=Ronny+Kohavi+AB+Testing+CUPED", "Opens YouTube search results for this topic; select a result whose title, channel and content match the lesson. This is a search page, not a guaranteed single video."),
]

EBOOK_RESOURCES = [
    ("Think Bayes 2nd Edition (Free Online)", "Allen B. Downey", "https://allendowney.github.io/ThinkBayes2/", "• Read Chapters 1-4: Computational Bayesian updating with Python."),
    ("NIST Engineering Statistics Handbook", "NIST (Free Official)", "https://www.itl.nist.gov/div898/handbook/", "• Reference for distributions, ANOVA, power, and process control."),
]

ARCHITECT_EXTRACT = """
### 🏛️ Lead Analytics & Experimentation Architect Extract

#### Experimentation & Drift Decision Matrix
| Problem | Wrong Approach | Production Standard |
|---|---|---|
| Rare event alert (0.1% fraud) | Single threshold alert | Sequential Bayesian updating + cost-matrix threshold |
| Early A/B test decision | Daily p-value peeking | Fixed horizon + CUPED or mSPRT sequential boundaries |
| Marketplace interference | User-level randomization | Geo-cluster or time Switchback design |
| Silent ML degradation | Wait for complaints | Automated PSI + KS + Calibration Brier monitoring |
"""
