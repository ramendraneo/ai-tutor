"""
Content: System Design & AI Architecture — Senior Analytics and Enterprise AI Track
=============================================================================================
Interview scenarios reflect common senior analytics, data-platform, and applied-AI design challenges.
See the hiring signals in the repository's CURRICULUM.md for market context.

Covers:
- 4-Phase Staff/Architect System Design Framework + Back-of-the-Envelope Capacity Math
- Enterprise AI Gateway (Multi-Region Failover, TPM Budgets, Semantic Cache, SSE Streaming)
- Lakehouse CDC-to-Vector Sync & Pre-Filtered Document-Level Security (DLS / ACLs)
- FDE Field Patterns: Air-Gapped VPCs, Legacy ERP Bridges, MCP Tools & Durable Agent Loops
"""

TOPIC_KEY = "system_design"
EMOJI = "🏗️"
COLOR = "#be123c"
TITLE = "System Design & AI Architecture"
SUBTITLE = "Lead Architect & FDE Loops: AI Gateways, Lakehouse CDC, Security ACLs, Scale Math & Trade-offs"

LESSONS = [
    {
        "id": "sys_4phase",
        "title": "The 4-Phase Architect System Design Framework & Capacity Math",
        "xp": 15,
        "content": """
In **Lead Analytics Consultant, AI Architect, and Forward Deployed Engineer (FDE)** loops, jumping straight into drawing boxes without anchoring constraints is the #1 fail signal.

**Follow the 4-Phase Blueprint (45-Min Interview Pacing):**
1. **Phase 1 — Clarify Scope, SLAs & Scale (Min 0–6):**
   - Functional scope: Query types (Hybrid RAG, Text-to-SQL, Agent tool execution), multi-tenancy, auditability.
   - Non-functional SLAs: Peak QPS, P99 Time-to-First-Token (**TTFT < 1.5s**), freshness SLA (nightly batch vs < 60s CDC), compliance (SOC2 / HIPAA / Entra ID ACLs).
2. **Phase 2 — Back-of-the-Envelope Capacity Math (Min 6–10):**
   - **QPS & Token Throughput:** `5,000 DAU * 20 queries/day = 100k queries/day` (~1.2 avg QPS, ~6–10 peak QPS). At 2,500 input+output tokens/query -> `25,000 tokens/sec` peak quota needed!
   - **Vector RAM Math:** `N_vectors * dim * 4 bytes * 1.5 (HNSW graph overhead)`. Example: 10M chunks * 1536 dims * 4 bytes * 1.5 = **~92 GB RAM** (or compress 8x with `int8` / Product Quantization -> **~12 GB RAM**).
3. **Phase 3 — Left-to-Right Layered Blueprint (Min 10–28):**
   - `Client (SSE)` → `Enterprise AI Gateway` → `Agent Orchestrator (LangGraph/Temporal)` → `Hybrid RAG + Lakehouse (Spark/Fabric)` → `Model Serving / Cloud APIs`.
4. **Phase 4 — Bottlenecks, Failure Modes & FinOps (Min 28–45):**
   - Address 429 rate-limit storms, stale vector indexes, prompt-injection blast radius, and cost per 1k queries.
""",
        "code": """# ── Architect's Back-of-the-Envelope Capacity & Cost Estimator ──
def estimate_ai_system_footprint(
    daily_active_users: int = 10_000,
    queries_per_user: int = 15,
    peak_factor: float = 5.0,
    avg_tokens_per_query: int = 2_500,
    num_doc_chunks: int = 20_000_000,
    embedding_dim: int = 1536,
    quantized_int8: bool = True,
) -> dict:
    daily_queries = daily_active_users * queries_per_user
    avg_qps = daily_queries / 86_400
    peak_qps = avg_qps * peak_factor
    peak_tokens_per_min = peak_qps * 60 * avg_tokens_per_query

    bytes_per_dim = 1 if quantized_int8 else 4
    hnsw_overhead = 1.5
    vector_ram_gb = (num_doc_chunks * embedding_dim * bytes_per_dim * hnsw_overhead) / (1024 ** 3)

    return {
        "daily_queries": daily_queries,
        "peak_qps": round(peak_qps, 2),
        "required_tpm_quota": int(peak_tokens_per_min),
        "vector_index_ram_gb": round(vector_ram_gb, 1),
    }

print(estimate_ai_system_footprint())
""",
        "tip": "Always state <b>peak QPS = 3x–5x average QPS</b> and compute <b>Tokens Per Minute (TPM)</b> explicitly. Azure OpenAI and AWS Bedrock throttle by TPM/RPM first, long before CPU saturates!",
    },
    {
        "id": "sys_gateway",
        "title": "Enterprise AI Gateway: Semantic Caching, Routing & Multi-Region Failover",
        "xp": 15,
        "content": """
At enterprise scale, microservices **must never call LLM vendor SDKs directly** without a centralized **AI Control Plane (Gateway)** such as LiteLLM Proxy, Azure APIM, or Kong AI Gateway.

**5 Responsibilities of an Enterprise AI Gateway:**
1. **Model Routing & Tiering:** Classify intent fast—route simple extraction/classification to SLMs (Llama-3-8B / GPT-4o-mini / Haiku) and complex reasoning to frontier models. Slashes LLM spend by **50–70%**.
2. **Multi-Region Active-Passive Failover:** When `eastus` returns `HTTP 429 Too Many Requests` or `503`, trip a short circuit breaker and immediately failover to `swedencentral` or a fallback provider.
3. **Tenant-Scoped Semantic Caching:** Store `(tenant_id, query_embedding, response)` in Redis Stack / Qdrant. If cosine similarity >= `0.94` for the **same tenant/ACL scope**, return in **< 25 ms** ($0 LLM cost).
4. **Per-Team TPM/RPM Quotas & FinOps Attribution:** Enforce token budgets per department (`cost_center_id`) so one rogue batch script cannot exhaust production quota.
5. **Streaming Backpressure (SSE):** Stream chunks via Server-Sent Events to reduce perceived latency from 6 seconds down to **< 800 ms TTFT**.
""",
        "code": """# ── Production AI Gateway Router with Failover & Bounded Concurrency ──
import asyncio
from dataclasses import dataclass

@dataclass
class EndpointPool:
    name: str
    region: str
    healthy: bool = True

class EnterpriseAIGateway:
    def __init__(self, endpoints: list[EndpointPool], max_concurrent: int = 50):
        self.endpoints = endpoints
        self.semaphore = asyncio.Semaphore(max_concurrent)

    async def route_completion(self, tenant_id: str, prompt: str, call_fn) -> dict:
        async with self.semaphore:
            last_error = None
            for ep in self.endpoints:
                if not ep.healthy:
                    continue
                try:
                    # Timeout protects caller threads from hung upstream sockets
                    result = await asyncio.wait_for(call_fn(ep, prompt), timeout=12.0)
                    return {"tenant": tenant_id, "region": ep.region, "payload": result}
                except (TimeoutError, ConnectionError) as exc:
                    last_error = exc
                    ep.healthy = False  # Trip circuit breaker (background probe resets)
            raise RuntimeError(f"All AI Gateway regions exhausted: {last_error}")
""",
        "warning": "Never share a global Semantic Cache across different users or tenants without including the user's <b>permission/ACL hash</b> in the cache key—otherwise User B could receive cached answers derived from User A's confidential HR/Finance documents!",
    },
    {
        "id": "sys_cdc_dls",
        "title": "Lakehouse CDC-to-Vector Sync & Document-Level Security (DLS)",
        "xp": 15,
        "content": """
Senior AI Architect and Databricks/Fabric job descriptions often test the **bridge between the Data Plane (Lakehouse) and AI Plane (Vector Store)**. Two silent failures ruin production RAG:

**1. Stale Vector Indexes (The Sync Lag Problem):**
- Re-embedding 10 million SharePoint/Confluence PDFs nightly wastes compute and leaves deleted/edited policies active for 24 hours.
- **Architect Solution:** Enable **Delta Lake Change Data Feed (`delta.enableChangeDataFeed = true`)** in Spark/Fabric. A Spark Structured Streaming job reads only `insert`, `update_postimage`, and `delete` rows, re-chunks modified files, and upserts/deletes vector IDs incrementally within **< 60 seconds**.

**2. Document-Level Security (DLS / Entitlement Enforcement):**
- **Anti-Pattern (Broken!):** Retrieve Top-5 chunks globally, then drop unauthorized chunks in Python -> leaves 0–1 chunks and leaks existence!
- **Architect Pattern (Pre-Filtering):** Tag every chunk at ingestion with `allowed_groups: list[str]`. At query time, extract the user's Entra ID / Okta groups from their verified JWT and pass an **exact metadata pre-filter** into the vector index (`HNSW` filtered search) BEFORE ranking Top-K!
""",
        "code": """# ── PySpark Delta Change Data Feed (CDF) -> Incremental Vector Sync ──
from pyspark.sql import functions as F

def build_incremental_vector_sync_stream(spark, delta_table: str, checkpoint_dir: str):
    # Read only changed rows (inserts, updates, deletes) since last checkpoint
    cdf_stream = (
        spark.readStream
        .format("delta")
        .option("readChangeFeed", "true")
        .option("startingVersion", 0)
        .table(delta_table)
    )

    deletes = cdf_stream.filter(F.col("_change_type") == "delete")
    upserts = cdf_stream.filter(F.col("_change_type").isin("insert", "update_postimage"))
    return deletes, upserts

# ── Pre-Filtered Vector Query with Verified User ACLs ──
def secure_vector_filter(jwt_claims: dict) -> dict:
    user_groups = jwt_claims.get("groups", [])
    tenant_id = jwt_claims["tid"]
    return {
        "must": [
            {"key": "tenant_id", "match": {"value": tenant_id}},
            {"key": "allowed_groups", "match": {"any": user_groups}},
        ]
    }
""",
        "tip": "Always store <code>source_doc_id</code> and <code>content_hash</code> in vector metadata. Before calling an expensive embedding API during CDC sync, compare hashes so metadata-only edits don't trigger redundant embedding billing!",
    },
    {
        "id": "sys_fde_agents",
        "title": "FDE Field Patterns: Air-Gapped VPCs, Legacy Bridges & Bounded Agents",
        "xp": 15,
        "content": """
Forward Deployed Engineer (FDE) & Principal Consulting system design rounds focus on **messy enterprise reality**, not clean greenfield startups:

**Scenario A — Restricted / Air-Gapped Bank VPC:**
- Customer forbids public internet egress for sensitive data.
- **Design:** Deploy workloads inside private subnets using **AWS PrivateLink / Azure Private Endpoint**. Host open-weights SLMs (`vLLM` on GPU node pools) or private Bedrock/Azure OpenAI endpoints inside the VPC boundary, log prompts/responses to immutable internal blob storage (never vendor SaaS telemetry), and place a local PII scrubber (Presidio) inline.

**Scenario B — 15-Year-Old On-Prem Legacy ERP Integration:**
- Client has an ancient SQL Server/Oracle DB with no REST APIs and fragile read performance.
- **Design:** Never let an AI Agent fire unconstrained dynamic SQL directly at production OLTP! Use **Read-Only Replicas + CDC (Debezium / ADF)** into a Bronze/Silver Lakehouse, expose **parameterized MCP / OpenAPI tools** (whitelisted queries only), and enforce strict query timeouts + circuit breakers.

**Scenario C — Bounded Durable Agent Loops (LangGraph / Temporal):**
- Agents can enter infinite retry loops or call destructive tools (`refund_order`, `send_email`).
- **Design:** Enforce `max_iterations <= 6`, assign **idempotency keys** to every external tool call, and require a **Human-in-the-Loop (HITL) approval interrupt** for high-blast-radius writes.
""",
        "code": """# ── Bounded Agentic Execution Guard with Idempotency & Blast-Radius Gate ──
from dataclasses import dataclass

HIGH_RISK_TOOLS = {"issue_refund", "delete_record", "send_external_email"}

@dataclass
class AgentExecutionGuard:
    max_steps: int = 6
    token_budget: int = 20_000
    steps_taken: int = 0
    tokens_used: int = 0

    def authorize_tool_call(self, tool_name: str, idempotency_key: str, human_approved: bool = False) -> str:
        self.steps_taken += 1
        if self.steps_taken > self.max_steps:
            raise RuntimeError("ABORT: Agent exceeded max_steps bound (infinite loop prevented).")
        if self.tokens_used > self.token_budget:
            raise RuntimeError("ABORT: Per-request token budget exceeded.")
        if tool_name in HIGH_RISK_TOOLS and not human_approved:
            return f"HITL_PAUSE::Approve `{tool_name}` (idempotency_key={idempotency_key})?"
        return f"EXECUTE::{tool_name}::{idempotency_key}"
""",
        "tip": "In FDE interviews, say this sentence verbatim: <b>'Agents get read-only parameterized tools by default; any state-mutating action requires an idempotency key and a Human-in-the-Loop confirmation gate.'</b>",
    },
]

QUIZZES = [
    # ── MEDIUM (White Goti) ──
    {
        "difficulty": "Medium",
        "question": "In a 45-minute Lead AI Architect / FDE System Design interview, what should you establish in the first 5 minutes before drawing architecture boxes?",
        "options": [
            "Pick your favorite vector database logo immediately",
            "Clarify functional scope, scale (DAU, peak QPS, TPM), latency SLAs (TTFT), data freshness requirements, and security/ACL compliance constraints",
            "Write full React frontend components on the whiteboard",
            "Memorize Kubernetes YAML syntax",
        ],
        "correct": 1,
        "explanation": "Anchoring QPS, token throughput, latency SLAs, data freshness (batch vs streaming), and Document-Level Security up front drives every subsequent architecture decision and proves senior engineering judgment.",
    },
    {
        "difficulty": "Medium",
        "question": "Why must Document-Level Security (ACL / Entra ID group permissions) in Enterprise RAG be applied as a PRE-FILTER inside the vector database rather than post-filtering in Python?",
        "options": [
            "Python cannot filter lists",
            "Post-filtering Top-K global results drops unauthorized docs after ranking—leaving zero results for authorized users when top matches belong to restricted departments, and wasting retrieval budget",
            "Pre-filtering automatically translates Hindi to English",
            "Post-filtering deletes rows from the database",
        ],
        "correct": 1,
        "explanation": "If you fetch Top-10 globally and 9 of them belong to an Executive-only folder, post-filtering leaves only 1 chunk (or 0!). Pre-filtering restricts HNSW traversal to chunks where `allowed_groups` intersects the caller's verified JWT claims, guaranteeing Top-K valid chunks.",
    },
    {
        "difficulty": "Medium",
        "question": "What is the primary goal of an Enterprise AI Gateway sitting between internal applications and LLM providers (OpenAI / Bedrock / vLLM)?",
        "options": [
            "To convert Python code into Java",
            "Centralized auth, per-team TPM/RPM rate-limiting, semantic caching, PII guardrails, and automatic multi-region failover on 429/503 errors",
            "To replace SQL databases completely",
            "To train foundation models from scratch",
        ],
        "correct": 1,
        "explanation": "Direct SDK calls scatter API keys and lack governance. An AI Gateway acts as the Control Plane for FinOps quotas, model tier routing, semantic caching, security scanning, and active-passive region failover.",
    },
    # ── HARD (Black Goti) ──
    {
        "difficulty": "Hard",
        "question": "An enterprise customer complains that newly updated HR policies in their Databricks/Fabric Lakehouse take 24 hours to appear in their RAG chatbot, and deleted documents still show up. What is the clean architectural fix?",
        "options": [
            "Run a full re-index of all 20 million PDFs every 10 minutes",
            "Enable Delta Lake Change Data Feed (CDF) and run a Spark Structured Streaming job that processes only insert/update/delete events to upsert or purge vector IDs incrementally",
            "Disable the vector database and scan raw PDFs at query time",
            "Tell users to wait 24 hours",
        ],
        "correct": 1,
        "explanation": "Delta CDF tracks row-level inserts, post-update images, and deletes efficiently. Streaming CDF deltas (plus content-hash checks) keeps the vector index synchronized within seconds/minutes without re-embedding unchanged documents.",
    },
    {
        "difficulty": "Hard",
        "question": "During a product launch, one region of Azure OpenAI / AWS Bedrock starts returning HTTP 429 rate-limit errors. Multiple app pods blindly retry immediately, making the outage worse. How do you fix this?",
        "options": [
            "Increase retry count to 100 with zero delay",
            "Implement Exponential Backoff with Full Jitter, a Circuit Breaker that routes traffic to a secondary healthy region/model fallback, and a bounded asyncio.Semaphore",
            "Switch from JSON to XML",
            "Turn off logging",
        ],
        "correct": 1,
        "explanation": "Synchronized retries create a 'thundering herd' that prolongs 429 outages. Full jitter spreads retries, circuit breakers shed load to healthy standby regions, and semaphores cap in-flight concurrency.",
    },
    {
        "difficulty": "Hard",
        "question": "You are designing an autonomous support agent with access to internal CRM/Billing tools. How do you prevent infinite loops and accidental destructive writes (e.g. duplicate refunds)?",
        "options": [
            "Ask the LLM politely in the system prompt not to make mistakes",
            "Enforce deterministic max_steps & token budgets in the orchestrator, attach idempotency keys to tool calls, and trigger Human-in-the-Loop (HITL) approval gates for high-blast-radius writes",
            "Set LLM temperature to 2.0",
            "Give the agent direct root SQL write access",
        ],
        "correct": 1,
        "explanation": "Prompt instructions alone are probabilistic and bypassable. Production agents need hard orchestrator loop caps, idempotent API execution, and mandatory HITL checkpoints for state-mutating operations.",
    },
    # ── EXPERT (Red Queen + Cover) ──
    {
        "difficulty": "Expert",
        "question": "A client has 50 Million 1536-dim chunks in Qdrant/Milvus and wants P99 retrieval < 50ms without spending a fortune on RAM. Full float32 + HNSW takes ~460 GB RAM. Which trade-off preserves recall best while cutting RAM by ~75–85%?",
        "options": [
            "Truncate every document to 1 word",
            "Apply Scalar Quantization (int8) or Binary Quantization + asymmetric oversampling (retrieve top 100 compressed candidates, then rescore top 20 with full float32/Cross-Encoder)",
            "Store all vectors in CSV files on blob storage",
            "Reduce HNSW completely to brute-force scan on disk",
        ],
        "correct": 1,
        "explanation": "int8 Scalar Quantization cuts vector RAM by 4x (~115 GB) with ~99% recall retention; oversampling compressed candidates and rescoring with full-precision vectors or a Cross-Encoder recovers near-exact ranking at a fraction of memory cost!",
    },
    {
        "difficulty": "Expert",
        "question": "FDE Case: A Fortune 100 bank runs a 15-year-old on-prem Oracle ERP with strict air-gapped VPC rules (zero external internet) and wants an AI Copilot for inventory & policy lookup without slowing down live ERP transactions. What is the winning architecture?",
        "options": [
            "Connect public ChatGPT directly to the production Oracle primary database via public IP",
            "Stream read-only CDC snapshots from an Oracle replica into a private VPC Lakehouse/Delta store, expose whitelisted parameterized MCP/API queries (no free-form agent SQL on prod OLTP), run self-hosted vLLM/private endpoint via PrivateLink, and enforce JWT ACL pre-filters",
            "Export Oracle tables manually to email attachments daily",
            "Let an autonomous agent run `SELECT *` dynamically on production ERP during peak hours",
        ],
        "correct": 1,
        "explanation": "This solves every real-world FDE constraint simultaneously: OLTP isolation via replica+CDC, deterministic parameterized tools instead of risky arbitrary SQL on prod, PrivateLink/self-hosted VPC inference for air-gapped compliance, and pre-filtered ACLs.",
    },
]

YOUTUBE_RESOURCES = [
    ("ByteByteGo", "ByteByteGo — system design and distributed-systems channel", "https://www.youtube.com/@ByteByteGo", "Channel link. Search for API gateways, rate limiting, caching, sharding, streaming and distributed systems."),
    ("YouTube search", "YouTube search: compound AI systems production LLM architecture router retrieval guardrails evaluation", "https://www.youtube.com/results?search_query=compound+AI+systems+production+LLM+architecture+router+retrieval+guardrails+evaluation", "Opens YouTube search results for this topic; select a result whose title, channel and content match the lesson. This is a search page, not a guaranteed single video."),
    ("YouTube search", "YouTube search: Jordan Has No Life system design deep dive caching CDC sharding", "https://www.youtube.com/results?search_query=Jordan+Has+No+Life+system+design+deep+dive+caching+CDC+sharding", "Opens YouTube search results for this topic; select a result whose title, channel and content match the lesson. This is a search page, not a guaranteed single video."),
]

EBOOK_RESOURCES = [
    ("Designing Data-Intensive Applications (DDIA) — READ ONLY CHAPTERS 1, 5 & 11", "Martin Kleppmann (O'Reilly)", "https://dataintensive.net/", "• Ch 1: Reliable, Scalable & Maintainable Applications (Tail latency P99 vs mean).\n• Ch 5: Replication (Read replicas, replication lag traps).\n• Ch 11: Stream Processing & CDC (Change Data Capture patterns). Skip Chapters 2–4 & 6–10 for now!"),
    ("Azure AI Architecture Center — READ ONLY: Enterprise RAG & AI Gateway Patterns", "Microsoft Cloud Architecture Team", "https://learn.microsoft.com/en-us/azure/architecture/ai-ml/architecture/baseline-openai-e2e-chat", "• Read: Private Endpoints, APIM AI Gateway throttling, and Hybrid Azure AI Search reference blueprint. Skip Bicep/Terraform script appendices!"),
]

ARCHITECT_EXTRACT = """
### 🏛️ Lead Analytics Consultant & FDE System Design Executive Extract

#### 1. P99 Latency Budget for Enterprise AI (< 1.5s TTFT Target)
| Pipeline Hop | Target Latency | Optimization Lever |
|---|---|---|
| **Edge Auth + JWT ACL Decode** | ~5 ms | Stateless RS256/JWKS cached public key |
| **Gateway Semantic Cache Lookup** | ~15–25 ms | Redis Vector / exact SHA-256 tenant-scoped hit |
| **Input Guardrails (PII + Injection)** | ~20–30 ms | Run Presidio + compact classifier in **parallel** (`asyncio.gather`) |
| **Hybrid Search (BM25 + HNSW + ACL Filter)** | ~40–60 ms | `int8` quantized HNSW + pre-filtered metadata |
| **Cross-Encoder Reranker (Top 25 -> 5)** | ~60–90 ms | Lightweight ONNX/GPU reranker (`bge-reranker-base`) |
| **LLM Prefill -> First Token (SSE)** | ~350–500 ms | Prompt caching + smaller routed model for simple intents |
| **Total Time-To-First-Token (TTFT)** | **~500–700 ms** | Well under 1.5s enterprise SLA! |

#### 2. High-Frequency "What If?" Interview Pushbacks & Winning Answers
- **Q: "What if your Vector DB and Lakehouse fall out of sync after a compliance deletion?"**
  *Answer:* "We enforce **soft-delete flags + Delta CDF streaming**. Deletion events carry highest queue priority so the vector ID is purged within seconds, and our retrieval gateway verifies `is_deleted == False`."
- **Q: "What if a user asks an analytical question requiring exact sums across 50M rows instead of text search?"**
  *Answer:* "Vector RAG fails at global arithmetic (`SUM`/`COUNT`). Our AI Gateway router classifies analytical intent and dispatches it to a **Parameterized Text-to-SQL / Semantic Layer tool** (Fabric Direct Lake / Databricks SQL Warehouse) instead of vector chunks."
- **Q: "How do you prevent noisy neighbors from burning all LLM TPM quota?"**
  *Answer:* "Enforce **per-tenant token buckets at the AI Gateway** (e.g. Redis sliding window on estimated + actual `usage.total_tokens`), queue batch jobs onto separate background capacity / provisioned throughput (PTU), and shed batch before interactive traffic."
"""
