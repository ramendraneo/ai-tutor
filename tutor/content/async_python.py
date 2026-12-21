"""Content: Async Python for Lead Engineers & AI Architects."""

TOPIC_KEY = "async"
EMOJI = "⚡"
COLOR = "#f59e0b"
TITLE = "Async Python"
SUBTITLE = "Non-blocking Concurrency, Event Loops, TaskGroups & Enterprise I/O"

LESSONS = [
    {
        "id": "event_loop",
        "title": "The Event Loop & Cooperative Multitasking",
        "xp": 10,
        "content": """
Python's `asyncio` is built on a **single-threaded, cooperative event loop**.
Unlike preemptive OS multi-threading where the OS kernel interrupts threads arbitrarily, coroutines yield control **voluntarily** at each `await` statement.

**Architectural Mental Model:**
- `async def` defines a coroutine function. Calling it does not run code; it returns a coroutine object.
- `await <awaitable>` pauses execution of the current coroutine and hands control back to the event loop to run other scheduled tasks.
- If a coroutine executes CPU-heavy math or blocking system calls (`time.sleep`, `requests.get`), the **entire event loop stalls**, freezing all concurrent user requests.
""",
        "code": """
import asyncio
import time

async def fetch_customer_profile(customer_id: str) -> dict:
    print(f"  [START] Fetching profile for {customer_id}...")
    await asyncio.sleep(0.3)  # Non-blocking IO simulation (relinquishes event loop)
    print(f"  [DONE] Profile ready for {customer_id}")
    return {"id": customer_id, "tier": "Enterprise"}

async def main():
    start = time.perf_counter()
    # Schedule 3 I/O calls concurrently
    results = await asyncio.gather(
        fetch_customer_profile("cust_001"),
        fetch_customer_profile("cust_002"),
        fetch_customer_profile("cust_003"),
    )
    elapsed = time.perf_counter() - start
    print(f"Completed {len(results)} concurrent requests in {elapsed:.2f}s (vs 0.90s sequential)!")

asyncio.run(main())
""",
        "tip": "Never invoke blocking libraries inside an async loop. If you must use a synchronous SDK (like legacy boto3 or requests), offload it using `await asyncio.to_thread(sync_func, *args)`.",
    },
    {
        "id": "task_groups",
        "title": "Structured Concurrency with TaskGroup (Python 3.11+)",
        "xp": 10,
        "content": """
Prior to Python 3.11, developers relied on `asyncio.gather()`, which suffered from **unstructured concurrency**: if one task failed, other spawned tasks kept running silently as orphaned background leaks.

**Python 3.11+ `asyncio.TaskGroup`:**
- Guarantees **structured lifecycle**: all child tasks must complete or abort before the context exits.
- If any child task raises an exception, the remaining tasks are automatically **cancelled**.
- Gathers multiple concurrent errors cleanly into an `ExceptionGroup`, caught via `except*`.
""",
        "code": """
import asyncio

async def fetch_service_a():
    await asyncio.sleep(0.1)
    return "Service A OK"

async def fetch_service_b():
    await asyncio.sleep(0.05)
    raise ConnectionResetError("Remote gateway disconnected")

async def fetch_service_c():
    try:
        await asyncio.sleep(1.0)
        return "Service C OK"
    except asyncio.CancelledError:
        print("  -> Service C cleanly cancelled by TaskGroup because B crashed!")
        raise

async def run_resilient_subsystem():
    try:
        async with asyncio.TaskGroup() as tg:
            t1 = tg.create_task(fetch_service_a())
            t2 = tg.create_task(fetch_service_b())
            t3 = tg.create_task(fetch_service_c())
    except* ConnectionResetError as eg:
        print(f"Caught handled exception group: {eg.exceptions}")

asyncio.run(run_resilient_subsystem())
""",
        "tip": "Always re-raise `asyncio.CancelledError` in coroutines! Suppressing cancellation causes tasks to become zombies that refuse to terminate on timeout.",
    },
    {
        "id": "rate_limiting",
        "title": "Rate Limiting with Semaphores & Async Queues",
        "xp": 10,
        "content": """
In production LLM and data enrichment pipelines, firing 10,000 unbounded concurrent requests triggers downstream rate limits (`HTTP 429`) or exhausts operating system file descriptors (`Too many open files`).

**The Solution:**
- `asyncio.Semaphore(K)`: Restricts maximum concurrent executions to $K$ slots.
- `asyncio.Queue(maxsize=N)`: Implements producer-consumer architectures with backpressure so slow workers prevent producers from exhausting RAM.
""",
        "code": """
import asyncio
import httpx

async def call_llm_with_rate_limit(client: httpx.AsyncClient, prompt: str, sem: asyncio.Semaphore) -> str:
    async with sem:  # Enforce concurrency throttle
        response = await client.post("https://api.example.com/v1/chat", json={"prompt": prompt})
        return response.text

async def bulk_inference_pipeline(prompts: list[str], max_concurrency: int = 10):
    sem = asyncio.Semaphore(max_concurrency)
    async with httpx.AsyncClient(timeout=10.0) as client:
        tasks = [call_llm_with_rate_limit(client, p, sem) for p in prompts]
        return await asyncio.gather(*tasks, return_exceptions=True)
""",
        "tip": "Combine `asyncio.Semaphore` with token-bucket algorithms when dealing with strict RPM (requests per minute) and TPM (tokens per minute) quotas on OpenAI or Azure OpenAI.",
    },
    {
        "id": "async_generators",
        "title": "Async Generators & Real-Time Token Streaming",
        "xp": 10,
        "content": """
An **async generator** (`async def` with `yield`) lets you stream real-time events, Kafka messages, or LLM token deltas as they arrive from network sockets.

Use `async for item in async_generator()` to process records without waiting for the full transmission to finish.
""",
        "code": """
import asyncio

async def mock_llm_token_stream(query: str):
    tokens = ["Thinking", "...", "The", " optimal", " architecture", " is", " event", "-driven."]
    for token in tokens:
        await asyncio.sleep(0.08)  # Network chunk delay
        yield token

async def render_realtime_chat():
    print("AI Response: ", end="", flush=True)
    async for token in mock_llm_token_stream("What is the best architecture?"):
        print(token, end="", flush=True)
    print()

asyncio.run(render_realtime_chat())
""",
        "tip": "In FastAPI or Streamlit backends, return an `async generator` wrapped in `StreamingResponse` to push real-time Server-Sent Events (SSE) directly to client browsers.",
    },
]

QUIZZES = [
    # ── MEDIUM (White Goti) ──
    {
        "difficulty": "Medium",
        "question": "What happens if a developer calls `time.sleep(5)` inside a FastAPI async route handler?",
        "options": [
            "FastAPI automatically spawns a background thread for it",
            "The event loop is completely blocked for 5 seconds, causing all concurrent requests on the worker to stall",
            "Asyncio skips the call and moves to the next instruction",
            "It raises an AsyncTimeoutError",
        ],
        "correct": 1,
        "explanation": "`time.sleep()` is a synchronous OS-blocking call. In a single-threaded event loop, it blocks the main thread completely, preventing any other coroutine from executing until the 5 seconds expire. Always use `await asyncio.sleep()` or `asyncio.to_thread()`.",
    },
    {
        "difficulty": "Medium",
        "question": "When should an architect recommend `asyncio` over `multiprocessing`?",
        "options": [
            "For heavy image transformation and numerical matrix multiplication",
            "For I/O-bound workloads (thousands of network calls, HTTP scraping, database pooling)",
            "When running PySpark jobs on a single machine",
            "When bypassing the Global Interpreter Lock (GIL) is required",
        ],
        "correct": 1,
        "explanation": "`asyncio` excels at scaling I/O-bound workloads (10,000+ open sockets with minimal RAM). `multiprocessing` is required for CPU-bound computations (ML training, image manipulation) to bypass the GIL.",
    },
    # ── HARD (Black Goti) ──
    {
        "difficulty": "Hard",
        "question": "Why is `asyncio.TaskGroup` superior to `asyncio.gather()` for production enterprise microservices?",
        "options": [
            "TaskGroup runs using Rust threads under the hood",
            "TaskGroup provides structured concurrency: if one task fails, all sibling tasks are cancelled and errors grouped",
            "TaskGroup eliminates the need for `await`",
            "TaskGroup can only be used with GPU tasks",
        ],
        "correct": 1,
        "explanation": "`asyncio.gather()` leaves orphan tasks running if one task crashes, which leaks sockets, memory, and database locks. `TaskGroup` guarantees structured concurrency where no task escapes the scope unmanaged.",
    },
    {
        "difficulty": "Hard",
        "question": "Agar ek async coroutine `except Exception:` likh kar `asyncio.CancelledError` ko catch/swallow kar le (aur re-raise na kare), toh kya problem hogi?",
        "options": [
            "Python 3.11+ mein `CancelledError` `BaseException` se inherit karta hai, par agar `except:`/`BaseException` se swallow kiya toh task cancel hi nahi hoga aur zombie ban kar memory leak karega",
            "Event loop automatically task ko kill kar deta hai 1ms mein",
            "Coroutine turant faster run hone lagta hai",
            "Garbage collector script exit kar deta hai",
        ],
        "correct": 0,
        "explanation": "`CancelledError` cleanup hooks chalane ke baad hamesha `raise` hona chahiye. Agar swallow ho gaya toh shutdown timeouts ya `TaskGroup` cancellation hang ho jaati hai.",
    },
    # ── EXPERT (Red Queen + Cover) ──
    {
        "difficulty": "Expert",
        "question": "Aap `asyncio.create_task(bg_job())` fire-and-forget style mein call karte ho bina reference save kiye. Production mein kabhi-kabhi task bina run hue gayab ho jaata hai. Kyun?",
        "options": [
            "Asyncio mein max 5 background tasks ka limit hota hai",
            "Event loop sirf weak references rakhta hai — agar strong reference (`background_tasks.add(task)`) na rakho toh GC chalte hue task ko destroy kar sakta hai",
            "Create_task sirf synchronous functions ke liye hota hai",
            "Windows par create_task disabled hota hai",
        ],
        "correct": 1,
        "explanation": "Official Python asyncio docs ka famous gotcha: event loop task ka sirf weakref hold karta hai! Hamesha ek `set()` mein strong reference store karo aur `task.add_done_callback(tasks.discard)` lagao.",
    },
    {
        "difficulty": "Expert",
        "question": "10,000 LLM prompts ko rate-limited API par stream karna hai. `asyncio.gather(*[call(p) for p in 10_000])` vs bounded `asyncio.Queue` + worker pool — memory aur backpressure ke hisab se kaunsa sahi hai?",
        "options": [
            "10,000 coroutines ek saath gather karna better hai kyunki RAM free hoti hai",
            "Bounded `asyncio.Queue(maxsize=100)` + fixed `N` worker tasks memory ko O(N) rakhta hai aur upstream producer par natural backpressure lagata hai",
            "Semaphore ke bina gather karne se API faster respond karti hai",
            "Queue mein `await` ki zarurat nahi hoti",
        ],
        "correct": 1,
        "explanation": "10,000 tasks + HTTP payloads ek saath RAM mein allocate karne se OOM ho sakta hai. Bounded `Queue` + fixed workers RAM cap karte hain aur producer ko throttle karte hain jab workers busy hon.",
    },
]

# EXACT HIGH-YIELD VIDEOS (NO FLUFF)
YOUTUBE_RESOURCES = [
    ("YouTube search", "YouTube search: Python asyncio TaskGroup structured concurrency Python 3.11", "https://www.youtube.com/results?search_query=Python+asyncio+TaskGroup+structured+concurrency+Python+3.11", "Opens YouTube search results for this topic; select a result whose title, channel and content match the lesson. This is a search page, not a guaranteed single video."),
    ("YouTube search", "YouTube search: ArjanCodes asyncio Python when not to use async", "https://www.youtube.com/results?search_query=ArjanCodes+asyncio+Python+when+not+to+use+async", "Opens YouTube search results for this topic; select a result whose title, channel and content match the lesson. This is a search page, not a guaranteed single video."),
    ("Łukasz Langa", "import asyncio — learn Python asyncio from the Python core team", "https://www.youtube.com/watch?v=Xbl7XjFYsN4", "Referenced by the official Python documentation as an asyncio tutorial series; covers the event loop, coroutines, tasks and scheduling."),
]

# EXACT CHAPTERS TO READ (SKIP THE REST!)
EBOOK_RESOURCES = [
    ("Python Concurrency with asyncio — READ ONLY CHAPTERS 2 & 5", "Matthew Fowler (Manning)", "https://www.manning.com/books/python-concurrency-with-asyncio", "• Ch 2: asyncio Basics (coroutines, tasks, event loop lifecycle).\n• Ch 5: Non-blocking HTTP and Database Connections (pooling, timeouts). Skip chapters 7-12 (threading/multiprocessing)!"),
    ("Python asyncio Documentation — READ CONCEPTUAL GUIDES", "Python Software Foundation (Official)", "https://docs.python.org/3/library/asyncio.html", "Read: Task lifecycle, synchronization primitives, queues, cancellation, and subprocesses. Use it as the implementation reference, not a long-form tutorial."),
]

ARCHITECT_EXTRACT = """
### 🏛️ Lead Analytics Consultant & Architect's Executive Extract: Async Python

#### 1. Concurrency Decision Framework for Enterprise AI & Data
| Paradigm | Underlying Mechanism | Optimal Workload | Bottleneck / Limitation |
|---|---|---|---|
| **AsyncIO** | Single thread + Epoll/Kqueue multiplexing | High-throughput API gateway, Vector DB querying, Web scraping | Any CPU-heavy computation blocks the entire server |
| **Threading** | OS Threads (preemptive) + GIL | Legacy I/O libraries (e.g. `boto3`, `requests`) | Thread switching overhead, memory per stack (~8MB), race conditions |
| **Multiprocessing** | Separate OS processes + IPC | CPU-bound batch feature engineering, model training | High IPC serialization cost (pickle), high RAM per process |
| **Celery / Temporal** | Distributed task queue + Redis/RabbitMQ | Long-running asynchronous batch workflows, fault-tolerant DAGs | Infrastructure overhead, broker management, eventual consistency |

#### 2. Enterprise Production Checklist for Asynchronous Systems
- **Switch to `uvloop` on Linux:** Replace the default CPython event loop with `uvloop` (`uvloop.install()`), a Cython wrapper around `libuv` (Node.js engine) that speeds up I/O throughput by 2x-4x.
- **Connection Reuse:** Never instantiate `httpx.AsyncClient()` inside an async function per-request. Always create a single shared singleton client at startup to reuse TCP connections and TLS handshakes.
- **Circuit Breaker Pattern:** Combine semaphores with circuit breakers to fail fast when downstream services (e.g. OpenAI API, Snowflake) degrade.
"""
