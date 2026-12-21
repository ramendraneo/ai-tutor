"""
Content: Cloud Architecture (Azure, GCP & AWS) — Lead AI Architect Track
========================================================================
Is module mein Cloud Architecture ko detail mein cover kiya gaya hai:
- Compute choices (App Service vs Container Apps vs AKS / Cloud Run / ECS)
- Security & Networking (Managed Identity, Private Link, Key Vault, APIM)
- AI Data & Cache (OneLake/ADLS, Azure AI Search Hybrid RAG, Redis Semantic Cache)
- FinOps & Multi-Region DR + Vani/Saheli Capstone Deployment Blueprint
"""

TOPIC_KEY = "cloud"
EMOJI = "☁️"
COLOR = "#0ea5e9"
TITLE = "Cloud Architecture (Azure, GCP & AWS)"
SUBTITLE = "Production AI Hosting, Security, Hybrid Vector Search, FinOps & Multi-Cloud Design"

LESSONS = [
    {
        "id": "cloud_compute",
        "title": "Compute & AI Hosting: App Service vs Container Apps vs AKS (Multi-Cloud)",
        "xp": 15,
        "content": """
Cloud interview mein sabse pehla sawaal yahi hota hai: *"Apne AI API / Vani backend ko kahan deploy karoge aur kyun?"*

**3 Core Compute Tiers samjho:**
1. **PaaS Web App (Azure App Service / AWS Elastic Beanstalk):** Simple FastAPI/Flask APIs ke liye best jab tumhe zero Kubernetes headache chahiye. Built-in TLS, deployment slots (blue-green), autoscale.
2. **Serverless Containers (Azure Container Apps / GCP Cloud Run / AWS Fargate):** **Modern AI microservices ke liye sweet spot!** Scale-to-zero support karta hai (student credits bachte hain!), KEDA event-driven scaling (queue length dekh ke scale), aur sidecar/Dapr support deta hai.
3. **Managed Kubernetes (AKS / GKE / EKS):** Jab tumhe custom GPU node pools (vLLM / TGI serving), service mesh (Istio), multi-team isolation, ya strict network policies chahiye. Operational overhead sabse zyada hota hai.

**Vani / Saheli Capstone Choice:** FastAPI backend + Whisper/TTS worker ke liye **Azure Container Apps** (scale-to-zero + background queues) ya **GCP Cloud Run** best ROI deta hai!
""",
        "code": """
# ── Production Multi-Stage Dockerfile (FastAPI AI Service ke liye) ──
# Chhota image size (<150MB) = fast cold starts on Container Apps / Cloud Run!
DOCKERFILE_EXAMPLE = '''
# Stage 1: Builder (dependencies compile karne ke liye)
FROM python:3.12-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /wheels -r requirements.txt

# Stage 2: Runtime (non-root user + sirf runtime wheels, zero build tools!)
FROM python:3.12-slim AS runtime
RUN useradd --create-home appuser
WORKDIR /app
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels
COPY ./app ./app

USER appuser
EXPOSE 8000
# Workers = 1 rakho jab async FastAPI ko Kubernetes/ACA horizontal scale par chalao
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
'''
print("Container image ready for Azure Container Apps / GCP Cloud Run!")
""",
        "tip": "Container Apps / Cloud Run par `uvicorn` mein 1 worker per container rakho aur scaling container replicas se karwao — isse memory predictability aur KEDA autoscaling clean rehti hai.",
    },
    {
        "id": "cloud_security",
        "title": "Zero-Secret Security: Managed Identity, Key Vault & Private Link",
        "xp": 15,
        "content": """
Production cloud mein `.env` file mein API keys rakhna ya hardcoded secrets commit karna **instant interview rejection** hai!

**Enterprise Zero-Trust AI Security Stack:**
- **Managed Identity / Workload Identity (IAM Roles):** Aapka container Azure AD (Entra ID) / GCP IAM se cryptographic token leta hai — **koi static password ya API key store hi nahi hoti!**
- **Key Vault / Secret Manager:** Agar third-party key (jaise Gemini ya Twilio key) rakhni hi pade, toh startup par Key Vault se fetch karo aur rotate karo.
- **VNet + Private Endpoint (PrivateLink):** Azure OpenAI aur Redis traffic public internet par nahi jaata — pura traffic Microsoft backbone ke andar private IP par rehta hai.
- **API Management (APIM) / Cloud Gateway:** Token-based rate limiting (TPM quotas per user/tenant), prompt-injection WAF rules, aur centralized JWT validation yahin lagta hai.
""",
        "code": """
# ── Zero-Secret Azure OpenAI + Key Vault Client (Managed Identity) ──
# Local dev mein `az login` aur Cloud mein Managed Identity automatically kaam karti hai!
from azure.identity.aio import DefaultAzureCredential, get_bearer_token_provider
from openai import AsyncAzureOpenAI

async def build_secure_azure_openai_client(endpoint: str) -> AsyncAzureOpenAI:
    # DefaultAzureCredential chain: Env -> Managed Identity -> Azure CLI
    credential = DefaultAzureCredential()
    token_provider = get_bearer_token_provider(
        credential,
        "https://cognitiveservices.azure.com/.default",
    )
    # Dekho: Yahan koi `api_key="..."` pass nahi hua — 100% passwordless auth!
    return AsyncAzureOpenAI(
        azure_endpoint=endpoint,
        azure_ad_token_provider=token_provider,
        api_version="2024-10-21",
        max_retries=3,  # Transient 429/503 par exponential backoff
    )
""",
        "warning": "Container cold-start ke waqt har request par `DefaultAzureCredential()` naya create mat karna! Isko FastAPI `lifespan` mein singleton banao warna har call par IMDS metadata server hit hoga aur latency badhegi.",
    },
    {
        "id": "cloud_data_rag",
        "title": "Cloud Storage, Vector Search & Redis Semantic Caching",
        "xp": 15,
        "content": """
Enterprise AI systems ka 70% performance aur cost **Data + Retrieval + Caching layer** se decide hota hai:

1. **Object Storage & Lakehouse:**
   - **Azure Blob / ADLS Gen2 + Fabric OneLake** (AWS S3 / GCP GCS): Raw PDFs, audio recordings (Vani voice notes), aur Delta Lake bronze/silver/gold tables yahin rehte hain.
   - **Rule:** Lifecycle policies lagao (Hot -> Cool -> Archive) taaki 90 din purane logs par sasta storage lage.
2. **Managed Hybrid Vector Search:**
   - **Azure AI Search** (AWS OpenSearch / GCP Vertex Vector Search): Sirf vector cosine similarity kaafi nahi hoti! Exact Hindi-English words, SKU codes, aur names ke liye **BM25 Keyword + Vector + RRF (Reciprocal Rank Fusion) + Semantic Reranker** use karo.
   - **Document-Level ACLs:** Har chunk ke metadata mein `allowed_groups` store karke search filter lagao taaki user sirf apne permitted docs dekhe.
3. **Distributed Caching (`Azure Cache for Redis`):**
   - Session memory (last 10 turns), rate-limit sliding windows, aur **Semantic Cache** (similar query aane par LLM call skip -> 50ms latency, $0 token cost!).
""",
        "code": """
# ── Async Redis Semantic/Exact Cache Pattern for Vani AI Tutor ──
import hashlib, json
from redis.asyncio import Redis

async def cached_tutor_reply(redis: Redis, user_query: str, level: str, llm_fn) -> dict:
    # Step 1: Normalized cache key banao (query + learner level)
    norm = f"{level.lower()}::{user_query.strip().lower()}"
    cache_key = "vani:reply:" + hashlib.sha256(norm.encode()).hexdigest()

    # Step 2: Redis check (sub-2ms hit!)
    hit = await redis.get(cache_key)
    if hit:
        data = json.loads(hit)
        data["cache_hit"] = True
        return data

    # Step 3: Cache miss -> Async LLM call + 24h TTL ke saath store
    answer = await llm_fn(user_query, level)
    payload = {"answer": answer, "cache_hit": False}
    await redis.set(cache_key, json.dumps(payload), ex=86400)
    return payload
""",
        "tip": "Redis mein `ex` (TTL) hamesha set karo aur `maxmemory-policy allkeys-lru` enable rakho, warna cache full hone par writes fail hone lagenge!",
    },
    {
        "id": "cloud_finops",
        "title": "FinOps, GPU Serving & Token Cost Engineering",
        "xp": 15,
        "content": """
Lead Architect interview mein **cost math** pucha hi jaata hai: *"Agar 100k daily active users Vani app use karein, toh monthly cloud + LLM bill kaise 60% kam karoge?"*

**5 High-Impact FinOps Levers:**
1. **Model Tiering (Smart Router):** Har simple grammar fix ke liye GPT-4o / Pro mat chalao! Lightweight classifier ya Flash-Lite/Mini model pe 80% easy queries route karo, aur sirf complex reasoning flagship model ko bhejo (**10x cost drop**).
2. **Prompt Caching:** System prompt + static curriculum context ko prefix mein rakho taaki Azure OpenAI / Gemini Prompt Caching 50-75% input token discount de.
3. **PTU vs Pay-As-You-Go (PAYG):** Predictable high-volume traffic par Provisioned Throughput Units (PTU) sasta padta hai aur guaranteed latency deta hai; spiky traffic par PAYG + multi-region fallback.
4. **Spot / Preemptible GPUs:** Batch embeddings, fine-tuning (QLoRA), aur offline evals hamesha Spot VMs par chalao (**60-80% savings** with checkpointing!).
5. **Audio Bandwidth Optimization:** Voice tutor mein 16kHz mono Opus/WebM bhejo instead of uncompressed WAV — 10x kam egress & Whisper upload latency.
""",
        "code": """
# ── FinOps Smart Model Router (Complexity + Budget Aware) ──
from dataclasses import dataclass

@dataclass(frozen=True)
class ModelRoute:
    model_name: str
    cost_per_1m_input: float
    max_tokens: int

FAST_TIER = ModelRoute("gemini-2.5-flash", cost_per_1m_input=0.15, max_tokens=512)
PRO_TIER  = ModelRoute("gpt-4o",           cost_per_1m_input=2.50, max_tokens=1500)

def route_request(query: str, needs_deep_grammar_analysis: bool) -> ModelRoute:
    # Simple greetings, vocabulary lookup, short queries -> Fast Tier (16x cheaper!)
    if not needs_deep_grammar_analysis and len(query.split()) < 25:
        return FAST_TIER
    return PRO_TIER

print("Short Hindi doubt ->", route_request("What is 'abundant' meaning?", False))
print("Essay review      ->", route_request("Check tenses in my 5-paragraph story...", True))
""",
        "tip": "Interview mein hamesha numbers bolo: e.g. 'Model routing + Redis semantic cache + prompt caching milake per-user monthly inference cost $0.80 se $0.18 tak la sakte hain.'",
    },
    {
        "id": "cloud_resilience",
        "title": "Multi-Region Resilience, Circuit Breakers & OpenTelemetry",
        "xp": 15,
        "content": """
Cloud mein har cheez kabhi na kabhi fail hoti hai (region outage, `HTTP 429` quota exhaustion, Redis timeout). Architect ka kaam hai **graceful degradation**.

**Production Reliability Checklist:**
- **Multi-Region LLM Failover:** Primary region (e.g., `East US`) par 429/503 aaye toh APIM ya `AsyncAzureOpenAI` wrapper automatically Secondary region (`Sweden Central`) ya fallback provider (Gemini Flash) par shift kare.
- **Observability (The 3 Pillars):**
  - **Metrics:** p50/p95/p99 TTFT (Time To First Token), error rate, cache hit %, tokens/sec.
  - **Traces (OpenTelemetry):** End-to-end `trace_id` jo FastAPI -> Redis -> Vector Search -> LLM call ko ek waterfall mein dikhaye.
  - **Structured JSON Logs:** PII redact karke log karo (phone/email kabhi plaintext log mein mat daalna!).
- **DR Metrics:** **RPO** (kitna data loss tolerate hoga, e.g., 5 min) aur **RTO** (kitni der mein service wapas up hogi, e.g., 15 min).
""",
        "code": """
# ── Multi-Region / Multi-Provider Failover Pattern ──
import asyncio, logging

async def call_primary_llm(prompt: str) -> str:
    raise TimeoutError("Azure East US 429 Rate Limit Hit!")

async def call_secondary_llm(prompt: str) -> str:
    await asyncio.sleep(0.05)
    return "[Fallback Gemini/Sweden Region] Hinglish reply ready!"

async def resilient_generate(prompt: str) -> str:
    try:
        # Strict 4s SLA timeout on primary region
        return await asyncio.wait_for(call_primary_llm(prompt), timeout=4.0)
    except (TimeoutError, ConnectionError) as err:
        logging.warning(f"Primary region degraded ({err}); failing over to secondary...")
        return await call_secondary_llm(prompt)

print(asyncio.run(resilient_generate("Explain present perfect tense in Hindi")))
""",
        "tip": "Hamesha `asyncio.wait_for(..., timeout=...)` lagao har external cloud call par. Unbounded waits thread/socket exhaustion kar dete hain.",
    },
]

# ── QUIZZES: 3 Difficulty Sections (Medium, Hard, Expert) ──
QUIZZES = [
    # MEDIUM (3)
    {
        "difficulty": "Medium",
        "question": "Aap ek FastAPI AI microservice deploy kar rahe ho jisme spiky traffic hai aur raat ko zero users hote hain. Kaunsi Azure/GCP compute service best cost + autoscaling degi?",
        "options": [
            "Dedicated 3-node AKS Kubernetes cluster with static GPU VMs",
            "Azure Container Apps ya GCP Cloud Run (scale-to-zero support ke saath)",
            "Ek manual Windows VM jisme RDP se uvicorn chalaya jaye",
            "Azure Blob Storage static website hosting",
        ],
        "correct": 1,
        "explanation": "Serverless container platforms (Azure Container Apps / GCP Cloud Run) idle time par 0 replicas tak scale down ho jaate hain aur traffic aane par fast autoscale karte hain — spiky workloads aur student/startup budgets ke liye ideal!",
    },
    {
        "difficulty": "Medium",
        "question": "Azure Container Apps ya AKS se Azure OpenAI call karne ke liye sabse secure authentication tarika kaunsa hai?",
        "options": [
            "API key ko `.env` file mein daal kar GitHub par push karna",
            "API key ko Python code ke upar constant string mein likhna",
            "Managed Identity + `DefaultAzureCredential` (passwordless Entra ID tokens)",
            "Key ko URL query parameter `?api_key=...` mein bhejna",
        ],
        "correct": 2,
        "explanation": "Managed Identity zero-secret authentication deta hai: koi static API key code, env file, ya repo mein store nahi hoti. Short-lived tokens automatically rotate hote hain.",
    },
    {
        "difficulty": "Medium",
        "question": "Vani AI Tutor mein user ki conversation history aur repeated grammar queries ko sub-5ms mein serve karne ke liye kaunsi cloud service use karoge?",
        "options": [
            "Azure Cache for Redis (in-memory key-value + TTL)",
            "Azure Archive Blob Storage",
            "SQLite local file inside ephemeral container",
            "Batch PySpark job",
        ],
        "correct": 0,
        "explanation": "Redis in-memory sub-millisecond reads/writes aur automatic TTL expiry deta hai. Ephemeral container ke andar local SQLite pod restart hote hi udd jayega!",
    },
    # HARD (3)
    {
        "difficulty": "Hard",
        "question": "Azure AI Search mein enterprise PDFs aur Hindi-English mixed documents par sirf dense vector search lagane par exact product codes aur proper nouns miss ho rahe hain. Best fix kya hai?",
        "options": [
            "Chunk size badha kar 10,000 tokens kar do",
            "Hybrid Search (BM25 keyword + Vector) with Reciprocal Rank Fusion (RRF) aur Semantic Reranker enable karo",
            "Temperature 1.5 par set kar do",
            "Vector database delete karke `LIKE '%word%'` SQL chalao",
        ],
        "correct": 1,
        "explanation": "Dense vectors semantic meaning samajhte hain par exact codes/names par weak hote hain. Hybrid search (BM25 + Vector) RRF se dono ke best results merge karta hai aur Semantic Reranker top-k precision boost karta hai.",
    },
    {
        "difficulty": "Hard",
        "question": "Ek production FastAPI service har request ke andar `DefaultAzureCredential()` aur `httpx.AsyncClient()` naya instantiate kar rahi hai. p99 latency 1.8s aa rahi hai. Root cause kya hai?",
        "options": [
            "Python 3.12 ka `async` keyword slow hai",
            "Har request par naya TLS handshake aur metadata token fetch ho raha hai; FastAPI lifespan mein singleton reuse chahiye",
            "Redis ko GPU ki zarurat hai",
            "Docker multi-stage build use karne se CPU slow ho gaya",
        ],
        "correct": 1,
        "explanation": "Connection pools aur credential caches ko app startup (`lifespan`) par ek baar create karke reuse karna chahiye. Per-request client creation TCP/TLS sockets aur auth cache waste karta hai.",
    },
    {
        "difficulty": "Hard",
        "question": "Aapko 50,000 audio/PDF files ko nightly batch mein embed aur fine-tune karna hai jisme checkpointing enabled hai. Cloud bill 70% kam karne ka best tarika kya hai?",
        "options": [
            "Pay-as-you-go on-demand A100 nodes 24x7 running rakhna",
            "Spot / Preemptible GPU VMs with automatic checkpoint resume on Azure Blob / S3",
            "Sab kuch browser JavaScript mein run karna",
            "PTU (Provisioned Throughput Units) kharidna sirf raat ke 2 ghante ke job ke liye",
        ],
        "correct": 1,
        "explanation": "Fault-tolerant batch training aur embedding jobs ke liye Spot/Preemptible VMs 60-80% saste hote hain. Checkpoints durable object storage (Blob/S3) par save hone se preemption par zero work waste hota hai.",
    },
    # EXPERT (3)
    {
        "difficulty": "Expert",
        "question": "Enterprise RAG platform par Finance aur HR dono teams ke docs ek hi Azure AI Search index mein hain. HR employee ko Finance salaries nahi dikhni chahiye — post-filtering kyun dangerous hai aur right architecture kya hai?",
        "options": [
            "Post-filtering slow hai; LLM prompt mein likh do 'Please hide Finance docs'",
            "Post-filtering se top-k empty ho sakta hai ya prompt leak risk rehta hai; document chunks par ACL security metadata store karke search-time pre-filter (`$filter`) lagao",
            "Har employee ke liye alag Kubernetes cluster banao",
            "Saare documents public blob container mein daal do",
        ],
        "correct": 1,
        "explanation": "Agar vector search ke baad filter karoge aur top-5 results unauthorized hue, toh LLM ko 0 chunks milenge! Pre-filtering (index query ke andar Entra ID group filter) strictly enforces zero-leak authorization before ranking.",
    },
    {
        "difficulty": "Expert",
        "question": "Aapka multi-region GenAI gateway `East US` Azure OpenAI par `HTTP 429` (TPM quota full) hit kar raha hai. Low-latency graceful failover architecture kaise design karoge?",
        "options": [
            "User ko 5 minute `time.sleep()` karke wait karao",
            "Azure APIM GenAI Gateway par circuit-breaker + priority load balancing lagao jo 429/5xx par turant Secondary region (`Sweden Central`) ya fallback model par route kare",
            "Container restart karke naya pod banao",
            "Redis cache flush kar do",
        ],
        "correct": 1,
        "explanation": "APIM (ya LiteLLM proxy) mein retry-after header aur circuit breaker ke saath multi-region backend pool rakhne se 429 aane par agla request milliseconds mein healthy secondary region par shift ho jaata hai.",
    },
    {
        "difficulty": "Expert",
        "question": "Aap 100k DAU wale AI Tutor (Vani) ka monthly LLM spend $40k se $10k ke niche laana chahte ho bina quality giraye. Kaunsa combined FinOps architecture sabse effective hoga?",
        "options": [
            "Saari queries sirf GPT-4o par bhejo aur max_tokens=4000 rakho",
            "3-layer funnel: Redis Semantic Cache (exact/near-dup hits) + Lightweight Model Router (80% easy queries to Flash/Mini) + Static System Prompt Caching",
            "Users ko din mein sirf 1 message allow karo",
            "Logging aur OpenTelemetry band kar do",
        ],
        "correct": 1,
        "explanation": "Semantic Cache repeated doubts par LLM call hi skip karta hai (~25-35% hits), Smart Router 80% simple turns ko 15x saste Flash/Mini model par bhejta hai, aur Prompt Caching shared instructions par 50%+ input token cost bachata hai.",
    },
]

YOUTUBE_RESOURCES = [
    ("John Savill's Technical Training", "John Savill — official Azure and cloud architecture channel", "https://www.youtube.com/@NTFAQGuy", "Channel link. Search within it for Azure architecture, identity, networking, Container Apps and platform design."),
    ("YouTube search", "YouTube search: ByteByteGo system design cloud architecture load balancing caching", "https://www.youtube.com/results?search_query=ByteByteGo+system+design+cloud+architecture+load+balancing+caching", "Opens YouTube search results for this topic; select a result whose title, channel and content match the lesson. This is a search page, not a guaranteed single video."),
    ("Google Cloud Tech", "Google Cloud Tech — official technical channel", "https://www.youtube.com/@googlecloudtech", "Verified Google Cloud technical channel with developer tutorials, demos, architecture and product guidance."),
]

EBOOK_RESOURCES = [
    ("Azure Architecture Center — AI & ML Reference Architectures", "Microsoft Learn (Free Official)", "https://learn.microsoft.com/azure/architecture/ai-ml/", "• Read: Baseline OpenAI end-to-end chat architecture, Private Endpoints, and APIM GenAI Gateway pattern."),
    ("Microsoft Well-Architected Framework (AI Workloads)", "Microsoft Learn (Free Official)", "https://learn.microsoft.com/azure/well-architected/ai/", "• Focus on Reliability, Security, and Cost Optimization checklists for production LLM apps."),
    ("Google Cloud Architecture Framework", "Google Cloud (Free Official)", "https://cloud.google.com/architecture/framework", "• Multi-region DR, Cloud Run concurrency tuning, and observability blueprints."),
]

ARCHITECT_EXTRACT = """
### 🏛️ Lead Cloud & AI Architect's Executive Extract

#### 1. Multi-Cloud AI Service Mapping (Interview Cheat Table)
<table class="architect-table">
  <thead>
    <tr><th>Layer</th><th>Microsoft Azure (Your Stack)</th><th>Google Cloud (GCP)</th><th>AWS</th></tr>
  </thead>
  <tbody>
    <tr><td><b>Serverless Containers</b></td><td>Azure Container Apps (ACA)</td><td>Cloud Run</td><td>AWS App Runner / ECS Fargate</td></tr>
    <tr><td><b>Managed Kubernetes</b></td><td>AKS (Azure Kubernetes Service)</td><td>GKE (Autopilot / Standard)</td><td>EKS</td></tr>
    <tr><td><b>Managed Foundation Models</b></td><td>Azure OpenAI / AI Foundry</td><td>Vertex AI / Gemini API</td><td>Amazon Bedrock</td></tr>
    <tr><td><b>Hybrid Vector Search</b></td><td>Azure AI Search</td><td>Vertex AI Vector Search</td><td>OpenSearch Serverless / Kendra</td></tr>
    <tr><td><b>In-Memory Cache</b></td><td>Azure Cache for Redis</td><td>Memorystore for Redis</td><td>Amazon ElastiCache</td></tr>
    <tr><td><b>Lakehouse & Storage</b></td><td>ADLS Gen2 + Fabric OneLake</td><td>GCS + BigQuery</td><td>Amazon S3 + Lake Formation</td></tr>
    <tr><td><b>Secrets & Identity</b></td><td>Managed Identity + Key Vault</td><td>Workload Identity + Secret Mgr</td><td>IAM Roles + Secrets Manager</td></tr>
  </tbody>
</table>

#### 2. "Vani / Saheli" Production Cloud Topology
```
[ User Browser / Mobile (Hindi + English Voice/Text) ]
                        │ HTTPS / WebSocket
                        ▼
[ Azure API Management (JWT Auth + Per-User TPM Rate Limit + WAF) ]
                        │
                        ▼
[ Azure Container Apps: FastAPI Async Orchestrator (Managed Identity) ]
        ├──► [ Azure Cache for Redis ]  (Session State + Semantic Cache)
        ├──► [ Azure AI Search ]        (Hybrid BM25 + Vector + ACL Pre-filter)
        ├──► [ Azure OpenAI / Gemini ]  (Primary + Secondary Region Failover)
        └──► [ ADLS Gen2 / OneLake ]    (Audio Logs + Evals -> Fabric Analytics)
```
"""
