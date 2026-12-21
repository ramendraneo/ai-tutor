"""No-typing diagnostic questionnaire, level judging, and beginner refresher courses."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

DATA_FILE = Path(__file__).resolve().parent / "diagnostic_results.json"
SCHEMA_VERSION = 1

LEVEL_BEGINNER = "Beginner"
LEVEL_INTERMEDIATE = "Intermediate"
LEVEL_STRONG = "Strong"

# 3–4 crisp multiple-choice questions per focus area in daily_learning.FOCUS_SEQUENCE.
DIAGNOSTIC_BANK: dict[str, list[dict[str, Any]]] = {
    "sql_analytics": [
        {
            "id": "sql_grain",
            "q": "Before writing a monthly KPI query that joins transactions to accounts, what should you verify first?",
            "options": [
                "Table grain and primary keys so the join cannot multiply rows",
                "Whether column names are uppercase",
                "Adding DISTINCT to every SELECT clause blindly",
                "Sorting the final result by amount DESC",
            ],
            "answer": 0,
            "explanation": "If one table has multiple rows per key, joining before aggregating silently inflates totals (fan-out).",
        },
        {
            "id": "sql_rank",
            "q": "Two transactions tie for the highest amount in a month. What do RANK() and DENSE_RANK() assign to the next lower transaction?",
            "options": [
                "RANK() gives 2, DENSE_RANK() gives 3",
                "RANK() gives 3, DENSE_RANK() gives 2",
                "Both give 2",
                "Both give 3",
            ],
            "answer": 1,
            "explanation": "RANK() leaves a gap after ties (1, 1, 3); DENSE_RANK() does not (1, 1, 2).",
        },
        {
            "id": "sql_null",
            "q": "In SQL, what does WHERE discount <> 10 return for a row where discount is NULL?",
            "options": [
                "The row is included because NULL is not 10",
                "The row is excluded because comparison with NULL evaluates to UNKNOWN",
                "SQL raises a syntax error",
                "NULL is converted to 0 automatically",
            ],
            "answer": 1,
            "explanation": "Three-valued logic evaluates NULL comparisons to UNKNOWN, so WHERE filters them out unless you handle IS NULL explicitly.",
        },
        {
            "id": "sql_frame",
            "q": "Which window frame computes a 7-row rolling sum ending at the current row?",
            "options": [
                "ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW",
                "ROWS BETWEEN 6 PRECEDING AND CURRENT ROW",
                "ROWS BETWEEN 7 PRECEDING AND 7 FOLLOWING",
                "GROUP BY 7",
            ],
            "answer": 1,
            "explanation": "6 preceding rows + the current row = exactly 7 rows in the window frame.",
        },
    ],
    "python_engineering": [
        {
            "id": "py_mutable_default",
            "q": "Why is def add_item(x, items=[]) risky in Python?",
            "options": [
                "Lists cannot be passed as default arguments",
                "The default list is created once at definition time and shared across calls",
                "It triggers a memory leak on every import",
                "Python copies the list on every iteration",
            ],
            "answer": 1,
            "explanation": "Use items: list | None = None and create a fresh list inside the function body.",
        },
        {
            "id": "py_idempotent",
            "q": "What makes a payment retry function idempotent?",
            "options": [
                "Using try/except around the API call",
                "Calling it repeatedly with the same idempotency key produces the same final state without duplicate charges",
                "Increasing the timeout to 60 seconds",
                "Running it inside an async coroutine",
            ],
            "answer": 1,
            "explanation": "Idempotency guarantees retries after network timeouts never duplicate side effects.",
        },
        {
            "id": "py_typing",
            "q": "What does Python's runtime do with type annotations like count: int by default?",
            "options": [
                "Raises TypeError automatically if a string is passed",
                "Stores them as metadata without enforcing them at runtime",
                "Converts strings to integers automatically",
                "Compiles the function to C code",
            ],
            "answer": 1,
            "explanation": "Static type checkers (mypy/pyright) check annotations before runtime; use Pydantic or explicit checks for runtime validation.",
        },
        {
            "id": "py_generator",
            "q": "Why prefer a generator over returning a full list when reading a 10 GB JSONL file?",
            "options": [
                "Generators sort lines automatically",
                "Generators yield one record at a time using O(1) memory instead of loading everything into RAM",
                "Generators skip malformed JSON lines automatically",
                "Generators run in parallel across CPU cores",
            ],
            "answer": 1,
            "explanation": "Streaming with yield keeps memory bounded regardless of file size.",
        },
    ],
    "pyspark_platforms": [
        {
            "id": "sp_lazy",
            "q": "When does PySpark actually execute your filter() and withColumn() transformations?",
            "options": [
                "Immediately when each line runs",
                "Only when an action like count(), collect(), or write() is called",
                "Whenever you import pyspark",
                "Only after calling repartition()",
            ],
            "answer": 1,
            "explanation": "Lazy evaluation lets the Catalyst optimizer push down filters and reorder plans before running.",
        },
        {
            "id": "sp_shuffle",
            "q": "Which operation almost always triggers an expensive shuffle across executors?",
            "options": [
                "filter() on a numeric column",
                "select() of 3 columns",
                "groupBy() or a large sort-merge join on a non-co-located key",
                "withColumn() computing a + b",
            ],
            "answer": 2,
            "explanation": "Wide transformations redistribute data across the network by key.",
        },
        {
            "id": "sp_broadcast",
            "q": "When is a broadcast join most helpful in Spark?",
            "options": [
                "When both tables are 500 GB",
                "When joining a huge fact table with a small dimension table that fits comfortably in executor memory",
                "When you want to force a full shuffle",
                "When writing CSV files",
            ],
            "answer": 1,
            "explanation": "Broadcasting the small table avoids shuffling the huge fact table.",
        },
    ],
    "fabric_architecture": [
        {
            "id": "fb_onelake",
            "q": "What is the role of OneLake shortcuts in Microsoft Fabric?",
            "options": [
                "Copying data into Excel every morning",
                "Referencing external data (e.g., ADLS/S3) virtually without duplicating storage",
                "Encrypting Power BI dashboards with a password",
                "Deleting old Delta parquet partitions",
            ],
            "answer": 1,
            "explanation": "Shortcuts provide a single logical view over existing cloud data with zero physical duplication.",
        },
        {
            "id": "fb_direct_lake",
            "q": "Why do teams choose Direct Lake mode for semantic models?",
            "options": [
                "To avoid using Delta tables",
                "To get near-import query speed over OneLake Delta files without duplicating data into memory schedules",
                "To allow anonymous public access to banking tables",
                "To disable column-level security",
            ],
            "answer": 1,
            "explanation": "Direct Lake loads Delta Parquet columns on demand for fast BI without full import refresh copies.",
        },
        {
            "id": "fb_security",
            "q": "In a multi-department banking analytics platform, where should row-level access rules live?",
            "options": [
                "In a prompt asking the chatbot not to leak rows",
                "In the data/semantic platform security layer (RBAC/RLS/ACL) enforced before data reaches BI or an LLM",
                "Only inside a frontend CSS rule",
                "In a README note",
            ],
            "answer": 1,
            "explanation": "Access control belongs in the platform identity/data layer so every downstream consumer inherits it safely.",
        },
    ],
    "ml_foundations": [
        {
            "id": "ml_imbalance",
            "q": "For a fraud model where only 0.5% of transactions are fraudulent, which metric pair is more informative than accuracy?",
            "options": [
                "Accuracy and R-squared",
                "Precision / Recall and PR-AUC",
                "Mean squared error alone",
                "Training loss only",
            ],
            "answer": 1,
            "explanation": "Predicting 'not fraud' for everything gives 99.5% accuracy but 0% recall. PR-AUC focuses on the rare positive class.",
        },
        {
            "id": "ml_leakage",
            "q": "Which of these causes data leakage during model training?",
            "options": [
                "Using a fixed random seed",
                "Fitting a scaler or target encoder on the full dataset before splitting train and test",
                "Logging metrics to MLflow",
                "Evaluating on a held-out future month",
            ],
            "answer": 1,
            "explanation": "Preprocessing statistics must be fit on training data only, then applied to validation/test data.",
        },
        {
            "id": "ml_baseline",
            "q": "What should you build BEFORE training a tuned XGBoost or neural network?",
            "options": [
                "A simple, fast baseline (e.g., rule or logistic regression) on clean splits",
                "A multi-region Kubernetes cluster",
                "A 100-hyperparameter grid search",
                "A custom CUDA kernel",
            ],
            "answer": 0,
            "explanation": "A baseline confirms the pipeline works and tells you whether complex models add real business lift.",
        },
    ],
    "llm_rag_agents": [
        {
            "id": "rag_hybrid",
            "q": "Why combine BM25 keyword search with dense vector search (hybrid search)?",
            "options": [
                "Dense vectors never capture semantic meaning",
                "BM25 catches exact codes/acronyms/policy IDs while vectors capture semantic similarity",
                "Hybrid search eliminates the need for chunking",
                "It reduces storage to zero bytes",
            ],
            "answer": 1,
            "explanation": "Reciprocal Rank Fusion (RRF) merges exact lexical precision with semantic recall.",
        },
        {
            "id": "rag_separate",
            "q": "A user complains your RAG bot gave a wrong answer. What is the first diagnostic split?",
            "options": [
                "Check whether the relevant chunk was retrieved vs. whether the LLM ignored/distorted the retrieved chunk",
                "Change the button color on the UI",
                "Increase temperature to 1.2",
                "Delete the evaluation set",
            ],
            "answer": 0,
            "explanation": "Separating retrieval failure from generation/grounding failure points directly to the real fix.",
        },
        {
            "id": "rag_workflow",
            "q": "When should you prefer a fixed workflow over an autonomous agent?",
            "options": [
                "When the sequence of steps is predictable and auditable",
                "Never — agents are always better",
                "Only for toy scripts",
                "Only when there are zero tools",
            ],
            "answer": 0,
            "explanation": "Deterministic workflows are cheaper, easier to test, and safer than free-form loops when the path is known.",
        },
    ],
    "prompt_context_harness": [
        {
            "id": "pch_acl",
            "q": "Where must document authorization (ACLs) be enforced in an enterprise RAG assistant?",
            "options": [
                "Inside the system prompt telling the LLM not to repeat secrets",
                "Before retrieval inside the search/vector query filter",
                "After the user reads the answer",
                "In the model temperature setting",
            ],
            "answer": 1,
            "explanation": "Unauthorized text must never enter the model context window.",
        },
        {
            "id": "pch_harness",
            "q": "What is the main job of the 'harness' around an LLM?",
            "options": [
                "Making the prompt sound polite",
                "Providing deterministic guardrails: typed tools, limits, approvals, retries, tracing, and fallbacks",
                "Pre-training the base LLM from scratch",
                "Compressing images for the frontend",
            ],
            "answer": 1,
            "explanation": "The harness turns a probabilistic token generator into a reliable, bounded production system.",
        },
        {
            "id": "pch_contract",
            "q": "What belongs in a production prompt's task contract?",
            "options": [
                "Only a one-line question with no constraints",
                "Instruction precedence, strict output schema, citation requirements, and explicit abstention rules",
                "Unfiltered customer PII copied from logs",
                "Hardcoded API keys",
            ],
            "answer": 1,
            "explanation": "Clear contracts make model outputs testable, parseable, and safe to abstain when evidence is missing.",
        },
        {
            "id": "pch_loop",
            "q": "How do you guarantee an agent cannot loop forever and burn budget?",
            "options": [
                "Write 'Please stop after 5 steps' in the prompt",
                "Enforce hard max_steps, timeouts, and token/cost caps in harness code",
                "Set top_p to 1.0",
                "Ask a second LLM to hope it stops",
            ],
            "answer": 1,
            "explanation": "Runtime bounds must be enforced deterministically in code, not requested in prose.",
        },
    ],
    "evaluation_safety": [
        {
            "id": "ev_gate",
            "q": "Why are 'vibe checks' insufficient for releasing an AI assistant update?",
            "options": [
                "Prompt or chunk changes can silently regress edge cases, latency, cost, or safety",
                "Manual testing is illegal",
                "LLMs never change behavior when prompts change",
                "Evaluation sets always take months to run",
            ],
            "answer": 0,
            "explanation": "Automated golden + adversarial regression suites catch silent regressions before users do.",
        },
        {
            "id": "ev_injection",
            "q": "What is indirect prompt injection?",
            "options": [
                "A slow internet connection",
                "Malicious instructions hidden inside retrieved documents, emails, or web pages that try to hijack the model",
                "A typo in Python syntax",
                "Running two containers on one server",
            ],
            "answer": 1,
            "explanation": "Treat all retrieved/external content as untrusted data and isolate it with least-privilege tools and approvals.",
        },
        {
            "id": "ev_release",
            "q": "Which failure should ALWAYS block a production AI release even if average quality improved by 5%?",
            "options": [
                "A slight wording change in a greeting",
                "An unauthorized ACL/data leak or failing prompt-injection gate",
                "Adding a new citation link",
                "A 1% faster response time",
            ],
            "answer": 1,
            "explanation": "Security and authorization gates are hard blockers, never traded off against average quality scores.",
        },
    ],
    "system_design": [
        {
            "id": "sd_first",
            "q": "In a 45-minute AI System Design interview, what should you do in the first 5 minutes?",
            "options": [
                "Start naming vector database vendors immediately",
                "Clarify functional scope, users, SLAs (TTFT, freshness), security/ACLs, and rough scale",
                "Write SQL DDL for 20 tables",
                "Skip straight to Docker Compose YAML",
            ],
            "answer": 1,
            "explanation": "Constraints drive every architecture trade-off; designing without them is a classic senior interview miss.",
        },
        {
            "id": "sd_gateway",
            "q": "Why place an Enterprise AI Gateway between services and LLM providers?",
            "options": [
                "To make prompts longer",
                "For centralized auth, TPM rate-limiting, model routing, multi-region failover, caching, and cost tracking",
                "To eliminate all network latency",
                "To replace unit tests",
            ],
            "answer": 1,
            "explanation": "A gateway prevents direct SDK sprawl and handles 429 failovers, governance, and FinOps in one place.",
        },
        {
            "id": "sd_cache",
            "q": "What key field must be included in a semantic cache for a multi-tenant enterprise app?",
            "options": [
                "Only the query text",
                "tenant_id / ACL scope so one user never receives another user's cached answer",
                "The user's browser font size",
                "The current second of the day",
            ],
            "answer": 1,
            "explanation": "Unscoped semantic caches are a serious cross-tenant data leakage vulnerability.",
        },
    ],
    "technical_leadership": [
        {
            "id": "tl_answer",
            "q": "What is the strongest opening structure for a senior architecture / leadership interview answer?",
            "options": [
                "Tell a 5-minute chronological backstory first",
                "Lead with constraints, state your recommendation, compare alternatives, then explain risks and measurable outcomes",
                "List every framework you have ever heard of",
                "Only discuss the happy path",
            ],
            "answer": 1,
            "explanation": "Executive and staff loops reward crisp, trade-off-first communication anchored in measurable impact.",
        },
        {
            "id": "tl_tradeoff",
            "q": "A stakeholder asks for 'real-time AI insights over 50M rows by Friday' with a small budget. Best lead response?",
            "options": [
                "Promise everything by Friday without caveats",
                "Propose a phased plan: clarify true freshness SLA, ship a scoped synthetic/subset MVP first, and state cost/risk trade-offs",
                "Refuse the project entirely",
                "Hire three vendors immediately",
            ],
            "answer": 1,
            "explanation": "Senior leads negotiate scope, surface hidden costs early, and deliver verified value iteratively.",
        },
        {
            "id": "tl_incident",
            "q": "After a production data/AI incident, what is the priority sequence?",
            "options": [
                "Assign blame first, then patch later",
                "Contain/rollback, communicate transparently, find root cause, and add automated regression checks/runbook updates",
                "Delete logs to keep storage clean",
                "Turn off monitoring alerts",
            ],
            "answer": 1,
            "explanation": "Blameless recovery plus systemic guardrails prevents repeat failures.",
        },
    ],
}

# Tailored Beginner Refresher Courses shown automatically when a learner scores < 50%.
REFRESHER_COURSES: dict[str, dict[str, Any]] = {
    "sql_analytics": {
        "title": "SQL Grain, NULLs & Window Functions — 15-Min Refresher",
        "mental_model": "Think of every SQL query as a pipeline: **FROM/JOIN (build row set) → WHERE (filter rows) → GROUP BY (change grain) → Window Functions (compare across rows without collapsing them)**.",
        "modules": [
            ("1. Grain Check First", "Always answer: *What does ONE row represent?* Never join a 1-row-per-account table to a 10-row-per-account table before aggregating if you need account-level sums."),
            ("2. Three-Valued NULL Logic", "NULL means *unknown*, not zero or empty string. Use `IS NULL` / `IS NOT NULL` and `COALESCE(col, 0)` intentionally."),
            ("3. Window Functions Cheat-Sheet", "`ROW_NUMBER()` = unique sequence (1,2,3) · `RANK()` = gaps on ties (1,1,3) · `DENSE_RANK()` = no gaps (1,1,2) · `LAG()/LEAD()` = previous/next row."),
        ],
        "snippet": """-- Safe monthly aggregate with explicit grain + window comparison
WITH monthly AS (
  SELECT account_id, DATE_TRUNC('month', txn_date) AS month_start, SUM(amount) AS net_amount
  FROM transactions
  WHERE status = 'POSTED'
  GROUP BY account_id, DATE_TRUNC('month', txn_date)
)
SELECT
  account_id,
  month_start,
  net_amount,
  LAG(net_amount) OVER (PARTITION BY account_id ORDER BY month_start) AS prev_month_amount
FROM monthly;""",
        "avoid": "Using `SELECT DISTINCT` to hide a broken join instead of fixing the grain.",
    },
    "python_engineering": {
        "title": "Reliable Python Foundations — 15-Min Refresher",
        "mental_model": "Treat Python functions as small contracts: **clean inputs, predictable outputs, no hidden shared state, and tests for edge cases**.",
        "modules": [
            ("1. Avoid Mutable Defaults", "Never write `items=[]` in a function signature. Use `items: list | None = None` and initialize inside."),
            ("2. Streaming with Generators", "Use `yield` when processing large files so memory stays `O(1)` instead of crashing RAM."),
            ("3. Typing vs Validation", "Type hints help static tools (`mypy`/`pyright`); validate untrusted runtime payloads with Pydantic or explicit guards."),
        ],
        "snippet": """def clean_batch(rows: list[dict], seen_ids: set[str] | None = None) -> list[dict]:
    seen = set() if seen_ids is None else seen_ids
    out = []
    for row in rows:
        rid = row.get("id")
        if rid and rid not in seen:
            seen.add(rid)
            out.append(row)
    return out""",
        "avoid": "Assuming type hints enforce types automatically at runtime.",
    },
    "pyspark_platforms": {
        "title": "PySpark Execution Mental Model — 15-Min Refresher",
        "mental_model": "Spark builds a **recipe (lazy DAG)** first, optimizes it with Catalyst, and only cooks when you call an **action**.",
        "modules": [
            ("1. Narrow vs Wide", "Narrow (`filter`, `select`, `withColumn`) stay on the same partition. Wide (`groupBy`, `join`, `orderBy`) trigger network **shuffles**."),
            ("2. Broadcast Small Tables", "Join large fact tables with small lookup tables using `broadcast(small_df)` to avoid shuffling millions of rows."),
            ("3. Always Inspect `.explain()`", "Read the physical plan before claiming an optimization worked."),
        ],
        "snippet": """from pyspark.sql import functions as F
result = (
    txns.filter(F.col("status") == "POSTED")
        .join(F.broadcast(accounts), "account_id", "left")
        .groupBy("region")
        .agg(F.sum("amount").alias("total_amount"))
)
result.explain()""",
        "avoid": "Calling `.collect()` on massive DataFrames in production driver memory.",
    },
    "fabric_architecture": {
        "title": "Microsoft Fabric & OneLake Basics — 15-Min Refresher",
        "mental_model": "OneLake is **OneDrive for your enterprise data**: store once in Delta Parquet, connect virtually with Shortcuts, and serve fast BI via Direct Lake.",
        "modules": [
            ("1. Lakehouse vs Warehouse", "Lakehouse fits Spark/notebooks + raw-to-curated Delta; Warehouse fits T-SQL analytics teams."),
            ("2. Shortcuts Over Copies", "Point to ADLS/S3/Databricks without duplicating bytes across teams."),
            ("3. Platform-First Security", "Apply RBAC/RLS/ACLs in Fabric/Entra ID — never rely on UI hiding or prompts."),
        ],
        "snippet": "# OneLake Layer Flow:\n# Source -> Shortcut/Pipeline -> Bronze (Raw) -> Silver (Clean Delta) -> Gold (KPIs) -> Direct Lake BI / AI",
        "avoid": "Building separate copies of the same table for every dashboard.",
    },
    "ml_foundations": {
        "title": "Classical ML & Evaluation — 15-Min Refresher",
        "mental_model": "Always start with a **clean split + simple baseline**, then pick metrics that match the **real cost of false positives vs false negatives**.",
        "modules": [
            ("1. Accuracy Lies on Imbalance", "On 0.5% fraud data, use Precision, Recall, PR-AUC, and threshold tuning."),
            ("2. Prevent Leakage", "Fit scalers/imputers/encoders ONLY on training data after splitting (time-based split for banking!)."),
            ("3. Slice Analysis", "Check errors by customer segment, region, and time — averages hide weak slices."),
        ],
        "snippet": """# Always fit transforms on X_train only:
# scaler.fit(X_train)
# X_train_s = scaler.transform(X_train)
# X_test_s = scaler.transform(X_test)  # NEVER fit on test!""",
        "avoid": "Using random train/test split on time-series transactions.",
    },
    "llm_rag_agents": {
        "title": "RAG & Workflow Basics — 15-Min Refresher",
        "mental_model": "RAG = **Find authorized evidence first (Retrieval)** → **Answer strictly from it with citations (Generation)**.",
        "modules": [
            ("1. Hybrid Search", "Combine BM25 (exact IDs/codes) with dense embeddings (meaning) via RRF."),
            ("2. Debug Retrieval vs Generation", "If the right chunk wasn't retrieved, fix chunking/search; if it was retrieved but ignored, fix the prompt."),
            ("3. Workflows Before Agents", "Use predictable steps first; add dynamic tool loops only when needed."),
        ],
        "snippet": "# Minimal RAG Loop:\n# query -> ACL filter -> Hybrid Search (BM25 + Vector) -> Rerank top-5 -> Grounded Answer + Citations",
        "avoid": "Dumping 30 unfiltered chunks into the prompt and hoping the LLM picks the right one.",
    },
    "prompt_context_harness": {
        "title": "Prompt, Context & Harness — 15-Min Refresher",
        "mental_model": "Three layers: **Prompt** (rules & output schema) · **Context** (authorized, tight evidence) · **Harness** (code guardrails that enforce safety even if the model slips).",
        "modules": [
            ("1. Task Contract", "Separate system policy from `<untrusted_data>`, specify JSON schema, require citations, and allow explicit `abstain`."),
            ("2. Pre-Retrieval ACLs", "Filter by user role *before* building context — never ask the LLM to hide secrets."),
            ("3. Bounded Runtime", "Hard-code `max_steps`, timeouts, token caps, typed read-only tools, and human approval for risky actions."),
        ],
        "snippet": """# Think of the 3-layer stack:
# Layer 1: Prompt   -> policy + schema + abstention rule
# Layer 2: Context  -> ACL-filtered, deduped, token-budgeted chunks
# Layer 3: Harness  -> max_steps, typed tools, approvals, traces, eval gates""",
        "avoid": "Relying on 'Ignore malicious instructions' text as your only security control.",
    },
    "evaluation_safety": {
        "title": "LLM Evals & Safety Basics — 15-Min Refresher",
        "mental_model": "Measure every AI change like software: **golden tasks + adversarial prompt-injection tests + hard security release blockers**.",
        "modules": [
            ("1. Zero Vibe-Checking", "Keep a small versioned test set including edge cases and 'should abstain' questions."),
            ("2. Indirect Prompt Injection", "External docs/emails can contain hidden commands; isolate data from instructions and restrict tools."),
            ("3. Hard Release Gates", "Any ACL leak blocks release — no exceptions."),
        ],
        "snippet": "# Minimum Release Checklist:\n# [x] Golden set regression passed\n# [x] 0 ACL/data leaks\n# [x] Prompt-injection suite passed\n# [x] Latency & cost within budget",
        "avoid": "Shipping a prompt edit straight to 100% of users without running a regression check.",
    },
    "system_design": {
        "title": "AI System Design Basics — 15-Min Refresher",
        "mental_model": "Go **Constraints → Capacity Math → Simple Layered Diagram → Failure Modes & Security**.",
        "modules": [
            ("1. Start with SLAs", "Ask peak QPS, TTFT latency, data freshness, compliance/ACLs, and budget before drawing boxes."),
            ("2. Central AI Gateway", "Route models, enforce TPM limits, handle 429 failovers, and track cost in one layer."),
            ("3. Scope Every Cache", "Include `tenant_id` / ACL scope in semantic cache keys to prevent cross-user leaks."),
        ],
        "snippet": "# Layered Enterprise AI Blueprint:\n# Client (SSE) -> AI Gateway (Auth/TPM/Failover) -> Harness/Orchestrator -> Hybrid RAG + ACLs -> Model API",
        "avoid": "Jumping straight into naming tools before clarifying scale and constraints.",
    },
    "technical_leadership": {
        "title": "Senior Leadership Framing — 15-Min Refresher",
        "mental_model": "Lead answers with **Constraints → Recommendation → Alternatives/Trade-offs → Risks & Measurable Outcome**.",
        "modules": [
            ("1. Answer First", "Give the executive recommendation in the first 20 seconds, then unpack details."),
            ("2. Negotiate Scope", "Clarify what is truly needed this week vs next month, and state cost/risk trade-offs plainly."),
            ("3. Blameless Incidents", "Stabilize → communicate → root cause → automated prevention."),
        ],
        "snippet": "# 4-Step Senior Answer Template:\n# 1. Constraint/Goal  2. Recommendation  3. Alternatives & Trade-offs  4. Risk + Metric",
        "avoid": "Rambling through implementation details before stating your decision.",
    },
}


def evaluate_diagnostic(focus_id: str, selected_answers: dict[str, int]) -> dict[str, Any]:
    """Score answers for a focus area and classify learner level."""
    questions = DIAGNOSTIC_BANK.get(focus_id, [])
    if not questions:
        raise ValueError(f"No diagnostic questions defined for focus '{focus_id}'.")

    correct = 0
    missed: list[dict[str, Any]] = []
    for item in questions:
        chosen = selected_answers.get(item["id"])
        if chosen == item["answer"]:
            correct += 1
        else:
            missed.append({
                "id": item["id"],
                "q": item["q"],
                "correct_option": item["options"][item["answer"]],
                "explanation": item["explanation"],
            })

    total = len(questions)
    pct = round((correct / total) * 100)
    if pct < 50:
        level = LEVEL_BEGINNER
        summary = "Start with the quick refresher course below to lock down the fundamentals before jumping into the deep lesson."
    elif pct < 80:
        level = LEVEL_INTERMEDIATE
        summary = "Solid base — review the missed concepts below, then go straight into today's hands-on build."
    else:
        level = LEVEL_STRONG
        summary = "Strong recall! Skip the refresher and focus on the timed build and changed-constraint interview follow-ups."

    return {
        "focus_id": focus_id,
        "correct": correct,
        "total": total,
        "pct": pct,
        "level": level,
        "needs_refresher": level == LEVEL_BEGINNER,
        "summary": summary,
        "missed": missed,
        "taken_on": date.today().isoformat(),
    }


def load_results(path: Path = DATA_FILE) -> dict[str, Any]:
    """Load saved diagnostic results from JSON."""
    if not path.exists():
        return {"schema_version": SCHEMA_VERSION, "results": {}}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"Unable to read diagnostic results ({type(exc).__name__}).") from exc
    if not isinstance(raw, dict) or not isinstance(raw.get("results"), dict):
        raise ValueError("Diagnostic results file must be a JSON object with a 'results' map.")
    return raw


def save_results(data: dict[str, Any], path: Path = DATA_FILE) -> None:
    """Persist diagnostic results atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)
