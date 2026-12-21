"""Content: Python Core — Intermediate & Advanced for Lead Analytics Consultants & Architects."""

TOPIC_KEY = "python_core"
EMOJI = "🐍"
COLOR = "#10b981"
TITLE = "Python Core"
SUBTITLE = "Intermediate & Advanced Python Architecture for 13+ Year Leads & Architects"

LESSONS = [
    {
        "id": "closures",
        "title": "Closures & Variable Scoping Mechanics",
        "xp": 10,
        "content": """
As an experienced tech lead refreshing Python, you already know basic syntax. What interviewers test in Lead/Architect rounds is **CPython scoping rules (LEGB)** and the underlying memory model.

**The LEGB Resolution Order:**
1. **Local (L):** Defined inside the current function block.
2. **Enclosing (E):** In the local scope of any enclosing functions (closures).
3. **Global (G):** Defined at top-level module scope.
4. **Built-in (B):** Preloaded Python builtins (`len`, `range`, `zip`).

**Closure Binding Trap:**
Python closures capture variables by **reference binding**, not value snapshot. If an inner function assigns to an outer variable without `nonlocal`, Python treats it as a newly created local identifier, raising `UnboundLocalError` if referenced prior to assignment.
""",
        "code": """
# ── Enterprise Metric Tracker Factory ──
def create_telemetry_collector(metric_name: str, baseline: float = 0.0):
    current_val = baseline
    samples: list[float] = []

    def record_sample(val: float) -> dict:
        nonlocal current_val  # Required to rebind the outer float primitive
        current_val += val
        samples.append(val)   # Lists are mutable, so no nonlocal needed for append!
        return {
            "metric": metric_name,
            "current_total": current_val,
            "sample_count": len(samples),
            "p50_approx": sorted(samples)[len(samples) // 2]
        }

    return record_sample

collector = create_telemetry_collector("pipeline_latency_ms", baseline=10.0)
print(collector(5.0))  # {'metric': 'pipeline_latency_ms', 'current_total': 15.0, ...}
print(collector(12.0)) # {'metric': 'pipeline_latency_ms', 'current_total': 27.0, ...}
""",
        "tip": "Mutable collections (`list`, `dict`, `set`) inside closures can be mutated in-place without `nonlocal`. You only need `nonlocal` when reassigning the identifier (`current_val = ...`).",
    },
    {
        "id": "decorators",
        "title": "Parametric Decorators & Metaprogramming",
        "xp": 10,
        "content": """
Decorators are the primary vehicle for injecting cross-cutting architectural concerns in Python: distributed tracing, auth validation, circuit breakers, and database transactions.

**Production Checklist for Architects:**
1. **Preserve Introspection:** Always apply `@functools.wraps(func)`. Without it, OpenAPI generators (FastAPI), Sphinx doc tools, and debugging profilers lose the original function's name and signature.
2. **Three-Tier Closure for Arguments:** To accept parameters (`@retry(max_tries=3)`), you need: `decorator_factory(params) -> decorator(func) -> wrapper(*args, **kwargs)`.
3. **Handle Both Sync & Async Callables:** In modern Python architectures, inspect `inspect.iscoroutinefunction(func)` to dynamically wrap async vs sync callables cleanly.
""",
        "code": """
import functools, time, logging

def enterprise_retry(max_attempts: int = 3, backoff: float = 2.0, exceptions=(Exception,)):
    \"\"\"Production exponential backoff decorator for cloud IO resilience.\"\"\"
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            delay = 0.5
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as err:
                    if attempt == max_attempts:
                        logging.error(f"[CIRCUIT_OPEN] {func.__name__} failed after {max_attempts} attempts: {err}")
                        raise
                    sleep_time = delay * (backoff ** (attempt - 1))
                    logging.warning(f"[RETRY] {func.__name__} attempt {attempt} in {sleep_time:.2f}s due to: {err}")
                    time.sleep(sleep_time)
        return wrapper
    return decorator

@enterprise_retry(max_attempts=3, backoff=2.0, exceptions=(ConnectionResetError,))
def sync_gold_dimension_table(dimension_name: str):
    return f"Synced {dimension_name} successfully"
""",
        "tip": "Stacked decorators execute **bottom-up at definition time**, and **top-down (outer-to-inner) at runtime**. If you stack `@auth_required` above `@cache_result`, authorization runs before the cache is queried.",
    },
    {
        "id": "generators",
        "title": "Generators, Itertools & Zero-Memory Streaming",
        "xp": 10,
        "content": """
In big data analytics, loading a 20GB CSV or JSONL file directly into memory with `pd.read_csv()` crashes your Kubernetes pod or Azure Container Instance with an Out-of-Memory (OOM) kill.

**Generators provide lazy evaluation:**
- `yield`: Suspends the stack frame and returns an element to the consumer. Memory footprint is strictly $O(1)$ regardless of whether you process 10 rows or 10 billion rows.
- `yield from`: Transparently delegates iteration to a sub-generator, flattening nested data structures with zero overhead.
- `itertools.islice`, `pairwise`, and `compress`: Zero-copy iterator primitives.
""",
        "code": """
import itertools
from typing import Iterator

def stream_jsonl_batches(filepath: str, batch_size: int = 1000) -> Iterator[list[str]]:
    \"\"\"Stream multi-gigabyte log files in constant O(1) RAM.\"\"\"
    batch = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            batch.append(line.rstrip('\\n'))
            if len(batch) >= batch_size:
                yield batch
                batch = []
        if batch:
            yield batch

# Sliding 3-element window over an infinite or massive event stream
def stream_rolling_window(iterable, n=3):
    it = iter(iterable)
    win = tuple(itertools.islice(it, n))
    if len(win) == n:
        yield win
    for elem in it:
        win = win[1:] + (elem,)
        yield win
""",
        "tip": "Generators are **single-pass**. Once exhausted, they cannot be reset. If multiple downstream services need to consume the same stream independently, use `itertools.tee(stream, 2)` to create independent forks.",
    },
    {
        "id": "dataclasses",
        "title": "Dataclasses, Immutability & Structural Protocols",
        "xp": 10,
        "content": """
Modern enterprise Python replaces boilerplate domain classes and raw dictionaries with `@dataclass`.

**Architectural Sizing & Contracts:**
- `frozen=True`: Guarantees immutability, thread-safety, and automatic hashability (safe to use in sets and dict keys).
- `slots=True`: Prevents creation of instance `__dict__`, reducing memory footprint by up to 40% and accelerating attribute access.
- `typing.Protocol`: Structural subtyping (compile-time duck typing) decoupling consumer contracts from concrete implementations without inheritance hierarchies.
""",
        "code": """
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

# Immutable, memory-optimized domain model
@dataclass(frozen=True, slots=True)
class PipelineJobConfig:
    job_id: str
    stage: str
    timeout_sec: int = 300
    tags: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self):
        if self.timeout_sec <= 0:
            raise ValueError("timeout_sec must be positive")

# Structural contract: no inheritance required
@runtime_checkable
class VectorSearchEngine(Protocol):
    def query(self, embedding: list[float], top_k: int = 5) -> list[str]: ...
    def count(self) -> int: ...

class PineconeAdapter:
    def query(self, embedding: list[float], top_k: int = 5) -> list[str]:
        return ["doc_1", "doc_2"]
    def count(self) -> int:
        return 100_000

adapter = PineconeAdapter()
print(isinstance(adapter, VectorSearchEngine))  # True! Fully verified by mypy/pyright
""",
        "tip": "Always prefer `Protocol` over abstract base classes (`abc.ABC`) when writing libraries or microservices, as it decouples callers from your package's type hierarchy.",
    },
    {
        "id": "contextmanagers",
        "title": "Context Managers & Transactional Safety",
        "xp": 10,
        "content": """
Context managers (`with` statement) enforce deterministic resource acquisition and release (RAII pattern).
Essential for database transactions, thread locks, cloud bucket handles, and temp file sandboxes.

**The `__exit__` contract:**
- Receives `(exc_type, exc_val, exc_tb)`.
- If an exception occurred and `__exit__` returns `True`, the exception is swallowed.
- If it returns `False` or `None`, the exception bubbles up normally.
""",
        "code": """
from contextlib import contextmanager
import time

@contextmanager
def execution_telemetry(operation: str):
    start = time.perf_counter()
    status = "SUCCESS"
    try:
        yield
    except Exception as err:
        status = f"FAILED ({type(err).__name__})"
        raise  # Re-raise so callers can handle or crash
    finally:
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"[{operation}] completed with status={status} in {elapsed_ms:.2f}ms")

# Usage:
with execution_telemetry("etl_silver_transform"):
    total = sum(x**2 for x in range(100_000))
""",
        "tip": "Use `contextlib.AsyncExitStack` when managing a dynamic, variable number of async context managers simultaneously.",
    },
    {
        "id": "typing",
        "title": "Advanced Typing — Generics, ParamSpec & Variance",
        "xp": 10,
        "content": """
Advanced static typing in Python allows building expressive, self-documenting libraries verified by `mypy` or `pyright`.

**Key Concepts:**
- `TypeVar('T')`: Parameterizes generic data structures and algorithms.
- `ParamSpec('P')`: Captures exact function argument signatures in higher-order decorators.
- `TypeVar('T', covariant=True)`: Covariance allows `Sequence[Dog]` to be treated as `Sequence[Animal]`.
""",
        "code": """
from typing import TypeVar, ParamSpec, Callable, Generic

T = TypeVar('T')
P = ParamSpec('P')

class CircularBuffer(Generic[T]):
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.items: list[T] = []

    def push(self, item: T) -> None:
        if len(self.items) >= self.capacity:
            self.items.pop(0)
        self.items.append(item)

    def latest(self) -> T | None:
        return self.items[-1] if self.items else None

# Typed decorator preserving exact parameters and return type
def audit_logged(func: Callable[P, T]) -> Callable[P, T]:
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
        print(f"Auditing call to {func.__name__}")
        return func(*args, **kwargs)
    return wrapper
""",
        "tip": "Use `typing.TypeAlias` or Python 3.12's `type` keyword (`type UserId = int`) to declare explicit domain aliases.",
    },
]

QUIZZES = [
    # ── MEDIUM (White Goti) ──
    {
        "difficulty": "Medium",
        "question": "What happens when an inner function modifies an outer variable without using `nonlocal`?",
        "options": [
            "It mutates the outer variable automatically",
            "It raises UnboundLocalError if read before assignment, or creates an independent local variable",
            "It promotes the variable to global scope",
            "It throws a SyntaxError during code compilation",
        ],
        "correct": 1,
        "explanation": "Without `nonlocal`, any assignment `=` inside a function marks that identifier as local to the inner function. If you try to read it before assignment (e.g. `count += 1`), Python raises UnboundLocalError.",
    },
    {
        "difficulty": "Medium",
        "question": "In Python dataclasses, what is the exact benefit of `slots=True`?",
        "options": [
            "It encrypts the fields in memory",
            "It eliminates the per-instance `__dict__` hashmap, saving memory and speeding up attribute access",
            "It prevents inheritance from the dataclass",
            "It automatically makes all fields read-only",
        ],
        "correct": 1,
        "explanation": "`slots=True` uses CPython's `__slots__` descriptor mechanism, storing attributes in fixed-size array slots instead of dynamic heap dictionaries. This saves 30-40% RAM when creating millions of domain instances.",
    },
    # ── HARD (Black Goti) ──
    {
        "difficulty": "Hard",
        "question": "What does returning `True` from a context manager's `__exit__` method do?",
        "options": [
            "Suppresses the exception so it does not propagate up the call stack",
            "Indicates that the operation succeeded without any errors",
            "Forces the `with` block to retry execution",
            "Triggers immediate garbage collection of the context object",
        ],
        "correct": 0,
        "explanation": "If `__exit__` returns a truthy value (`True`), Python catches and swallows any active exception raised inside the `with` block. Returning `False` or `None` allows the exception to propagate.",
    },
    {
        "difficulty": "Hard",
        "question": "What is the primary architectural purpose of `typing.ParamSpec` introduced in Python 3.10?",
        "options": [
            "To speed up function calls using JIT compilation",
            "To capture and propagate parameter signatures in decorators so type-checkers don't lose argument types",
            "To validate JSON payloads against a schema at runtime",
            "To define database table schemas in ORMs",
        ],
        "correct": 1,
        "explanation": "Before `ParamSpec`, typing a decorator as `Callable[..., T]` caused IDEs and type checkers to lose all argument hints for the wrapped function. `ParamSpec` captures `P.args` and `P.kwargs` perfectly.",
    },
    {
        "difficulty": "Hard",
        "question": "Why is `itertools.groupby` often misused on unsorted datasets?",
        "options": [
            "It crashes with a TypeError on unsorted data",
            "It only groups consecutive matching elements, so unsorted data creates fragmented duplicate groups",
            "It sorts data automatically using quicksort, causing an unexpected O(N log N) slowdown",
            "It only works on numerical sequences",
        ],
        "correct": 1,
        "explanation": "`itertools.groupby` operates as a single-pass streaming chunker. If identical keys are not adjacent, it creates a new group every time the key switches. Always sort by the grouping key first!",
    },
    # ── EXPERT (Red Queen + Cover) ──
    {
        "difficulty": "Expert",
        "question": "Loop ke andar `funcs = [lambda: i for i in range(3)]` likhne par teeno functions call karne par `2` kyun return karte hain, aur exact fix kya hai?",
        "options": [
            "CPython list comprehensions cache the last return value; use a tuple instead",
            "Closures late-bind to the loop variable `i` by reference; default argument `lambda i=i: i` early-binds the value per iteration",
            "Lambdas share global namespace; use `nonlocal i` inside lambda",
            "Range iterator exhausts lazily; convert `range(3)` to `list` first",
        ],
        "correct": 1,
        "explanation": "Python closures capture cell references, not snapshot values. Loop khatam hone par `i` ki value `2` hoti hai, toh sabhi lambdas wahi cell padhte hain. `lambda i=i: i` default argument definition time par evaluate hokar value freeze kar deta hai.",
    },
    {
        "difficulty": "Expert",
        "question": "Ultra-low-latency ML scoring service mein reference cycles zero hone par bhi random 40ms latency spikes aa rahe hain. CPython memory internals ke hisab se kaunsa fix safest aur fastest hai?",
        "options": [
            "Set `sys.setrecursionlimit(10000)`",
            "Use `gc.freeze()` after startup warmup (ya `gc.disable()` + periodic manual `gc.collect()` on idle) taaki Gen-2 cyclic GC stop-the-world pauses na maare",
            "Replace all tuples with lists",
            "Disable reference counting completely",
        ],
        "correct": 1,
        "explanation": "CPython reference counting immediate cleanup karta hai, par Gen-2 cyclic GC bade object graphs scan karte waqt latency spikes deta hai. `gc.freeze()` startup objects (models/caches) ko Gen-2 scan se permanent exempt kar deta hai!",
    },
]

# EXACT HIGH-YIELD VIDEOS (NO FLUFF)
YOUTUBE_RESOURCES = [
    ("ArjanCodes", "ArjanCodes — Python software design and architecture channel", "https://www.youtube.com/@ArjanCodes", "Channel link for Python design, architecture, testing and maintainability lessons."),
    ("Raymond Hettinger", "Super considered super! — Python MRO and cooperative multiple inheritance", "https://www.youtube.com/watch?v=EiOglTERPEo", "Verified PyCon talk focused on super(), method resolution order and cooperative multiple inheritance; it is not a concurrency talk."),
    ("mCoding", "mCoding — Python and computer science channel", "https://www.youtube.com/channel/UCaiL2GDNpLYH6Wokkk1VNcg", "Channel link. Search within the channel for typing, protocols, decorators, generators and Python internals."),
    ("YouTube search", "YouTube search: Corey Schafer Python OOP decorators closures", "https://www.youtube.com/results?search_query=Corey+Schafer+Python+OOP+decorators+closures", "Opens YouTube search results for this topic; select a result whose title, channel and content match the lesson. This is a search page, not a guaranteed single video."),
]

# EXACT CHAPTERS TO READ (SKIP THE REST OF THE 500 PAGES!)
EBOOK_RESOURCES = [
    ("Fluent Python 2nd Edition — READ ONLY CHAPTERS 9 & 16", "Luciano Ramalho (O'Reilly Preview & Code)", "https://github.com/fluentpython/example-code-2e", "• Ch 9: Decorators & Closures (Scoping rules, @functools.wraps, parameterized wrappers).\n• Ch 16: Generators & Itertools (yield from, streaming pipelines). Skip chapters 1-8 and 18-21 for now!"),
    ("Cosmic Python (Architecture Patterns) — READ ONLY CHAPTERS 1 & 2", "Percival & Gregory (Free Online)", "https://www.cosmicpython.com/book/preface.html", "• Ch 1: Domain Modeling & Dataclasses.\n• Ch 2: The Repository Pattern (decoupling storage adapters from data analytics logic). Skip the REST API chapters!"),
    ("CPython Internals — READ ONLY: Object Model & Memory Lifecycle", "Real Python & CPython Dev Team", "https://docs.python.org/3/c-api/intro.html#objects-types-and-reference-counts", "• Read PyObject header, ob_refcnt, and tp_dealloc. Understand why reference counting enables immediate cleanup while cyclic GC handles circular references."),
]

ARCHITECT_EXTRACT = """
### 🏛️ Lead Analytics Consultant & Architect's Executive Extract: Python Core

#### 1. CPython Execution & Memory Architecture
- **Global Interpreter Lock (GIL):** A mutex that protects CPython object memory from concurrent access. CPU-bound Python threads serialize on one core. In Python 3.13+, free-threaded Python (PEP 703) is disabling the GIL, but for IO-bound concurrency, `asyncio` or `threading` remains standard; for CPU-bound data transformation, use multi-process workers (`multiprocessing`), C-extensions (`numpy`, `polars`), or Rust-backed engines.
- **Garbage Collection (GC):** CPython uses **reference counting** for immediate deallocation, supplemented by a **3-generation cyclic garbage collector** (`gc.collect()`) to detect circular references. In ultra-low-latency real-time scoring endpoints, engineers frequently call `gc.disable()` during hot paths and run GC during idle windows.

#### 2. Clean Architecture Pattern in Enterprise Python
```
[ Presentation / API Layer (FastAPI, Streamlit) ]
                    ↓
[ Application Service / Orchestrator Layer (Commands & Queries) ]
                    ↓
[ Domain Layer: Pure Business Logic, Dataclasses, Protocols ]
                    ↓
[ Infrastructure Layer: DB Adapters, Object Stores, Spark Connect ]
```
- **Rule of Dependency:** Outer layers depend inward on Domain Protocols (`typing.Protocol`). The Domain never imports from FastAPI, SQLAlchemy, or Spark.

#### 3. Lead Consultant Interview Drill & Gotchas
- **Q: Why prefer Composition over Inheritance in data pipelines?**
  *Answer:* Deep inheritance hierarchies create tight coupling, brittle MRO conflicts, and unexpected side effects when base classes update. Composition via structural protocols (`typing.Protocol`) allows plugging in mock databases, local file lakes, or remote Azure storage without subclassing.
- **Q: When should you use `__slots__`?**
  *Answer:* In high-volume event stream ingestion where millions of record objects are instantiated in memory. Omitting `__dict__` cuts overhead from ~150 bytes to ~50 bytes per instance.
"""
