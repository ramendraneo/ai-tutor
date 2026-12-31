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
SUBTITLE = "10-Lesson Beginner-to-Architect Path: Requirements, Components, Scale, Storage, Reliability, Consistency & Enterprise AI"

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
        "worked": "For 10,000 daily users with 15 queries per user, calculate 150,000 daily queries. Divide by 86,400 seconds and multiply by a 5x peak factor to estimate peak QPS. Then estimate tokens per minute.",
        "lab": "Create the capacity table for a 2,000-user banking assistant. Include average QPS, peak QPS, TPM, cache hit rate and document-index memory.",
        "interview": "Explain why peak traffic, not average traffic, drives provider quota. State one assumption and describe how you revise the estimate.",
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
        "worked": "At 100 peak RPS, cap concurrent calls at 50. Route 70% of simple prompts to a smaller model and reserve frontier model capacity for complex intents.",
        "lab": "Draw an AI gateway with cache, ACL key, model router, quota, timeout and circuit-breaker decisions. Simulate a 429 from one region.",
        "interview": "Why is a global cache unsafe across tenants? How does a gateway reduce cost without weakening data isolation?",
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
        "worked": "A policy document changes. CDF emits update_postimage for the source row. Compare content_hash; if changed, re-chunk and upsert vectors. If deleted, purge all IDs for source_doc_id.",
        "lab": "Create one insert, one update and one delete event. Define how the vector index handles each and verify that unchanged documents are not re-embedded.",
        "interview": "What is the difference between filtering documents after retrieval and pre-filtering by ACL?",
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
            "worked": "A refund agent reaches a refund tool. The guard records a step, checks the step budget and finds that the tool is high-risk. It pauses for human approval and carries an idempotency key into the approved retry.",
            "lab": "Design an FDE architecture for an air-gapped bank. Draw the private network boundary, replica/CDC path, private model endpoint and HITL approval gate.",
            "interview": "How do you protect an on-prem ERP? Why are dynamic agent SQL and public vendor endpoints unsafe in this scenario?",
        "tip": "In FDE interviews, say this sentence verbatim: <b>'Agents get read-only parameterized tools by default; any state-mutating action requires an idempotency key and a Human-in-the-Loop confirmation gate.'</b>",
    },
    {
        "id": "sys_beginner_requirements",
        "title": "Begin Here: Turn a Vague Request into Testable Requirements",
        "xp": 12,
        "content": """
A system design begins by turning a vague sentence into measurable requirements. Do not start by naming a database or cloud service.

**Functional requirements** describe what the system allows:
- Upload and search documents.
- Calculate customer activity.
- Generate an answer.

**Non-functional requirements** describe how well it must operate:
- 100 requests per second at peak.
- P99 latency under two seconds.
- 99.9% availability.
- Seven-year audit retention.
- Users see only documents their role permits.

Ask about users, actions, scale, latency, freshness, consistency, security and failure. A 45-minute interview becomes manageable when you write constraints beside the architecture.
""",
        "worked": "Request: 'Build an internal HR assistant.' Clarify that 500 employees submit 2,000 questions/day, answers must cite HR documents, document updates should appear in under 15 minutes, and only managers can see restricted policy sections.",
        "code": """daily_requests = 2000
seconds_per_day = 86400
average_qps = daily_requests / seconds_per_day
peak_qps = average_qps * 5

print(f"Average QPS: {average_qps:.4f}")
print(f"Estimated peak QPS: {peak_qps:.2f}")
""",
        "lab": "Write functional and non-functional requirements for a banking transaction search. Include peak QPS, P99 latency, freshness, retention, availability and access policy.",
        "interview": "How do you clarify an ambiguous system-design problem? Which assumptions need a question before the architecture can proceed?",
        "tip": "Never invent scale. State an assumption, calculate from it, and invite the interviewer to revise the number.",
    },
    {
        "id": "sys_beginner_components",
        "title": "Read an Architecture: Clients, APIs, Services, Data and Queues",
        "xp": 12,
        "content": """
Most systems are a flow of data through a few standard components:

`Client -> Load Balancer -> API Service -> Cache/Database -> Response`

- **Client:** Browser, mobile app or scheduled job.
- **Load balancer:** distributes requests and detects unhealthy instances.
- **API/service:** validates requests and applies business rules.
- **Database:** stores durable source data.
- **Cache:** stores recent or expensive results.
- **Queue:** separates a producer from a slower consumer.
- **Object store:** holds files, PDFs or large blobs.

Draw arrows and label data ownership. An arrow means a network call, not merely a relationship. Every arrow has latency, retry, timeout and failure behaviour.
""",
        "worked": "A document upload has no need to block on vector indexing. The API validates the file, writes metadata and the original blob, then publishes an indexing event to a queue. A worker chunks and embeds the document later.",
        "code": """# Logical data flow
# Upload API -> Object Store -> Queue -> Index Worker -> Vector Store
#
# API responsibilities
upload = "validate file + create document metadata"
storage = "store original file"
event = "publish document_created"
worker = "chunk, validate ACL, embed, upsert"

print(upload, storage, event, worker)
""",
        "lab": "Draw a URL-shortener architecture. Mark the read path, write path, durable source, cache and failure boundary.",
        "interview": "Which component owns source truth? What happens if the cache is empty or stale?",
        "tip": "Use boxes for stateful components and arrows for data or control flow.",
    },
    {
        "id": "sys_beginner_scaling",
        "title": "Scaling from One Server to Peak Traffic",
        "xp": 12,
        "content": """
Scaling is not only 'add more servers'. First identify the bottleneck:

- CPU: computation or model inference.
- Memory: cache, vector index or JVM heap.
- Network: large responses or cross-region transfer.
- Disk I/O: logs, object reads or database queries.
- Database connections: too many callers competing for pools.

Horizontal scaling adds instances behind a load balancer. It works best for stateless services. Stateful components need replication, partitioning or a managed service.

Back-of-envelope capacity should include average and peak traffic. A peak factor of 3–5x is common only when it matches evidence.
""",
        "worked": "A service receives 20 average requests/s and peaks at 100. Four 25-request/s instances handle peak, but one instance can be lost. A minimum of six instances creates 40% spare head for failures.",
        "code": """average_rps = 20
peak_rps = 100
capacity_per_instance = 25

instances_for_peak = (peak_rps + capacity_per_instance - 1) // capacity_per_instance
instances_with_one_failure = ((peak_rps * 2) + capacity_per_instance - 1) // capacity_per_instance

print(instances_for_peak, instances_with_one_failure)
""",
        "lab": "Estimate capacity for 30,000 daily requests with 5x peak and 20 RPS per instance. Include one-instance-failure headroom.",
        "interview": "What is the difference between scaling application servers and scaling a database?",
        "tip": "Scaling a database is usually more complex than scaling a stateless API.",
    },
    {
        "id": "sys_beginner_storage",
        "title": "Choose Storage: SQL, Cache, Object Store and Queue",
        "xp": 12,
        "content": """
Storage is chosen from access pattern, consistency and durability:

- **Relational SQL:** transactions, joins and typed relationships.
- **Key-value store:** fast lookup by a known key.
- **Document store:** flexible JSON entities.
- **Object store:** large immutable files.
- **Queue:** asynchronous work delivery.
- **Search/vector index:** text or semantic retrieval.
- **Cache:** fast copy of a derived or frequently read result.

Never use a cache as source truth unless you define durability and rebuild behaviour. Never put large PDFs in a relational row when object storage is designed for them.
""",
        "worked": "A loan application stores applicant metadata in SQL, the signed PDF in object storage, a document hash in SQL, and a vector chunk entry in a search index. Each store has a different job.",
        "code": """application = {"applicant_id": "A101", "status": "Submitted"}
object_key = "loan-applications/A101/application.pdf"
document_index = {"document_id": "A101-PDF", "object_key": object_key}

print(application)
print(document_index)
""",
        "lab": "Design storage for an employee document portal: metadata, file contents, search, permissions and audit history.",
        "interview": "Why would you not store a PDF and its millions of text chunks in the same SQL table?",
        "tip": "First identify the source-of-truth store; replicas and caches come later.",
    },
    {
        "id": "sys_beginner_reliability",
        "title": "Reliability Basics: Timeouts, Retries and Circuit Breakers",
        "xp": 12,
        "content": """
A distributed call can succeed, fail quickly or wait indefinitely. Reliability code must make all three cases explicit.

- **Timeout:** maximum waiting time.
- **Retry:** repeat only a retryable failure.
- **Backoff:** wait longer between retries.
- **Jitter:** randomize retry timing to avoid a thundering herd.
- **Circuit breaker:** stop calls to a dependency that is clearly unhealthy.
- **Bulkhead/semaphore:** cap concurrent calls.

Retries amplify load. A request with 3 downstream calls and 2 retry attempts can create far more traffic than the user made.
""",
        "worked": "A 500 ms timeout plus two retries adds roughly one second of retry waiting plus jitter. Retrying HTTP 400 is wrong; retrying HTTP 429 or 503 may be appropriate.",
        "code": """import random

def retry_delay(attempt: int) -> float:
    base = min(2 ** attempt, 8)
    return random.uniform(0, base)

for attempt in range(4):
    print(attempt, round(retry_delay(attempt), 2))
""",
        "lab": "Draw one API call with timeout, retry, jitter, circuit breaker and concurrency limit. Explain an HTTP 400 and 503 differently.",
        "interview": "Why can retries make an outage worse? What should be idempotent before retrying?",
        "tip": "Use finite retry budgets and never retry indefinitely.",
    },
    {
        "id": "sys_beginner_consistency",
        "title": "Consistency, Replication and Eventual State",
        "xp": 12,
        "content": """
Consistency defines what users are allowed to observe after a change.

- **Strong consistency:** after an acknowledged write, a subsequent read should see it.
- **Eventual consistency:** reads may temporarily return old or missing data.
- **Replication:** copies data to more than one place for availability or read scale.
- **Replication lag:** delay between a source write and replica visibility.

Every read can be routed to a primary or replica. Financial writes and authoritative decisions often need strong or well-bounded consistency.
""",
        "worked": "A profile update succeeds in the primary database. A read replica may still show the old name for several seconds. The UI can show the user a pending/saving state or read that profile from the primary.",
        "code": """# Consistency rules
write_path = "Primary database"
read_profile = "Primary for the latest own-profile record"
read_feed = "Replica or cache for a slightly older view"

print(write_path, read_profile, read_feed)
""",
        "lab": "For a banking balance: decide which operations require primary reads and which dashboard metrics can tolerate replicas.",
        "interview": "When is eventual consistency acceptable? How would you explain stale data safely to a user?",
        "tip": "Strong consistency is a trade-off, not always the correct default.",
    },
]

# Teach the sequence from beginner foundations to advanced enterprise patterns.
_LESSON_BY_ID = {lesson["id"]: lesson for lesson in LESSONS}
LESSONS = [
    _LESSON_BY_ID["sys_beginner_requirements"],
    _LESSON_BY_ID["sys_beginner_components"],
    _LESSON_BY_ID["sys_beginner_scaling"],
    _LESSON_BY_ID["sys_beginner_storage"],
    _LESSON_BY_ID["sys_beginner_reliability"],
    _LESSON_BY_ID["sys_beginner_consistency"],
    _LESSON_BY_ID["sys_4phase"],
    _LESSON_BY_ID["sys_gateway"],
    _LESSON_BY_ID["sys_cdc_dls"],
    _LESSON_BY_ID["sys_fde_agents"],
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
