"""
AXIOM Deep Learning Engine
Provides a consistent, textbook-style expansion for every lesson and story chapter.
The engine is deterministic, offline, and uses the lesson's existing content/code as source material.
"""
from __future__ import annotations

from typing import Any
import re

DOMAIN_GUIDES: dict[str, dict[str, str]] = {
    "sql": {
        "mental": """Think of a SQL query as a precise specification of a relation, not as a sequence of English-like commands. Every query has an implicit contract: input row grain, output row grain, duplicate policy, NULL policy, ordering requirements and time semantics. Before reading syntax, write: 'One output row represents ___'. Most serious SQL defects are violations of that contract rather than spelling mistakes.""",
        "mechanics": """SQL is declarative: you describe the result and the database chooses a physical strategy. The logical stages are conceptually FROM/JOIN, WHERE, GROUP BY, HAVING, SELECT, DISTINCT, ORDER BY and row limiting; the optimiser is free to transform the physical plan while preserving semantics. A join combines row sets. If a key occurs m times on the left and n times on the right, that key can produce m×n rows. Aggregation changes grain. Window functions calculate across a related row set while retaining each input row. NULL introduces three-valued logic: a comparison can be TRUE, FALSE or UNKNOWN, and WHERE retains only TRUE.""",
        "worked": """Worked investigation: imagine an `accounts` table with one row per account and a `transactions` table with one row per transaction. Account A has three transactions and account B has none. An inner join returns three rows and loses B. A left join returns four rows, with B's transaction columns NULL. If you then sum account-level balances after the join, A's balance is repeated three times. The safe design is to aggregate transactions to account grain first, then join the one-row-per-account result to accounts. Verify row counts before and after every join and compare totals at the same grain.""",
        "failure": """Failure modes to test: duplicate dimension keys; NULL join keys; unmatched records; many-to-many joins; filtering the nullable side of a LEFT JOIN in WHERE (which can turn it into an effective inner join); ties in ranking; non-deterministic ordering; window frames that default to RANGE when ROWS was intended; time-zone and inclusive/exclusive date boundaries; and aggregation after a grain-expanding join. Use adversarial fixtures, not only happy-path sample data.""",
        "tradeoff": """Design choices: window function versus grouped subquery; EXISTS versus JOIN; CTE versus derived table; materialisation versus recomputation; exact distinct counts versus approximate sketches; and engine-specific syntax. Decide from required semantics first, then inspect the execution plan and measure. A readable query is not automatically fast, and a fast plan is not correct if it changes grain or NULL semantics.""",
        "lab": """Create a tiny dataset containing duplicate keys, a missing dimension row, a NULL value, two tied timestamps and one entity with no events. Predict the result before executing the query. Record input and output grain, row counts, unmatched counts and aggregate reconciliation. Then change one assumption at a time and explain why the output changed.""",
        "interview": """Interview defence: explain the grain of every input and output; prove join cardinality; explain NULL behaviour; identify whether ordering is deterministic; show how you would validate totals; and only then discuss indexes, partition pruning, join algorithms and query plans. A lead-level answer includes correctness tests and operational monitoring, not just a syntactically valid query."""
    },
    "python": {
        "mental": """Treat Python as a runtime with object identity, references, namespaces and protocols—not merely as a scripting language. A variable name is a binding to an object. Assignment usually creates another binding, not a copy. Function calls create frames; iterators expose values over time; generators suspend and resume execution; decorators transform callables; and exceptions are part of the control-flow contract.""",
        "mechanics": """At runtime, names are resolved through LEGB (local, enclosing, global, built-in). Objects have identity, type and value. Mutability determines whether an operation changes an object visible through other references. Iteration follows the iterator protocol: `iter(x)` obtains an iterator and `next(it)` advances it until StopIteration. A generator function returns a suspended generator object; each `yield` emits a value and preserves local execution state. Decorators are higher-order callables that receive and return callables, often using closures to retain configuration.""",
        "worked": """Worked investigation: set `a = [1, 2]`, then `b = a`, then append to `b`. Both names observe the change because they refer to the same list. By contrast, `b = a.copy()` creates a shallow outer copy; nested mutable objects can still be shared. For streaming, compare building a list of one million transformed rows with yielding one row at a time. The list retains all results; the generator retains only its current execution state plus whatever the consumer holds. Measure memory with representative data rather than assuming every generator is automatically faster.""",
        "failure": """Failure modes: mutable default arguments shared across calls; late binding in closures; shallow-copy aliasing; generators exhausted after one pass; swallowed exceptions; broad `except Exception`; unbounded queues; forgotten file/context-manager cleanup; decorator metadata loss; and hidden global state. Test repeated calls, empty inputs, exceptions, cancellation and large inputs.""",
        "tradeoff": """Choose list versus generator based on reuse, random access, memory and latency. Choose threads for overlapping I/O, processes for CPU-bound Python work when process overhead is justified, and asyncio for large numbers of cooperative I/O tasks. A decorator can centralise cross-cutting behaviour but can obscure call signatures and stack traces unless `functools.wraps` is used. Prefer explicit interfaces and bounded resource use in production pipelines.""",
        "lab": """Build a small pipeline that reads synthetic JSONL records, validates each record, yields clean records and counts rejected records. Add a decorator that records duration without changing the wrapped function's metadata. Test empty files, malformed JSON, duplicate IDs, a large input and a failure halfway through. Explain which objects remain in memory and why.""",
        "interview": """Interview defence: explain object identity versus equality, shallow versus deep copy, iterator protocol, generator suspension, closure binding, decorator composition and exception boundaries. For performance, describe measurement, memory complexity and backpressure rather than claiming a language feature is always faster."""
    },
    "data_engineering": {
        "mental": """A data pipeline is a stateful system that moves business facts across boundaries. The central design problem is not merely transforming rows; it is preserving meaning while data arrives late, repeats, changes schema, fails halfway and must be replayed. Define source of truth, grain, watermark, ownership and recovery before selecting tools.""",
        "mechanics": """A robust pipeline separates ingestion, durable landing, validation, transformation, serving and observability. Batch processing works over bounded input; streaming processes an unbounded sequence using windows and state. CDC captures inserts, updates and deletes, but consumers must understand ordering, tombstones and transaction boundaries. Idempotency means repeating an operation has the same intended effect as applying it once. A watermark is an operational statement about event-time completeness, not proof that no later event can arrive. Data contracts define schema and semantic expectations between producers and consumers.""",
        "worked": """Worked investigation: a daily employee snapshot is loaded twice because an orchestration retry occurs after the write succeeds but before the success marker is recorded. An append-only design doubles headcount. An idempotent design uses a stable business key plus snapshot date, stages the batch, validates uniqueness, and atomically replaces or merges the affected partition. A run ledger records source watermark, row counts, checksum, status and code/config version. Replaying the same input should produce the same target state.""",
        "failure": """Failure modes: partial writes, duplicate delivery, out-of-order CDC, late events, schema drift, null business keys, silently dropped columns, timezone mismatch, skewed partitions, unbounded retries, poison records and missing lineage. Define dead-letter handling, replay policy, reconciliation and alert thresholds. Never equate 'pipeline succeeded' with 'data is correct'.""",
        "tradeoff": """Choose batch, micro-batch or streaming from freshness requirements, volume, event-time complexity, cost and operational maturity. Choose merge/upsert versus partition overwrite based on source semantics and target layout. Metadata-driven frameworks reduce duplication but can become opaque; keep configuration typed, validated and observable. Exactly-once end-to-end behaviour is usually a composition of source guarantees, transactional sinks and idempotent processing—not a magic checkbox.""",
        "lab": """Design a metadata-driven daily snapshot pipeline for synthetic employee data. Include config validation, schema checks, duplicate detection, quarantine, idempotent write, run metadata, retry behaviour and reconciliation. Simulate a retry after the data write but before the completion marker. Prove that the second run does not duplicate records.""",
        "interview": """Interview defence: state freshness and correctness SLOs; define the grain and keys; explain incremental strategy; describe replay and idempotency; show how schema evolution is governed; quantify partitioning and compute; and explain how operations detects and recovers from silent data-quality failures."""
    },
    "statistics": {
        "mental": """Statistics is a language for reasoning under uncertainty. A sample is evidence about a population, not the population itself. Every estimate depends on a sampling process, measurement definition and assumptions. Statistical significance, practical importance and causal validity are different questions.""",
        "mechanics": """A random variable maps outcomes to values; a distribution describes their probabilities. The expectation is a long-run average, variance measures squared dispersion, and standard error describes estimator variability across repeated samples. A confidence interval is produced by a procedure with a long-run coverage property under assumptions; it is not a probability statement about a fixed parameter after observing one interval. Bayes' theorem updates prior odds using a likelihood ratio. In experiments, random assignment supports causal comparison by balancing confounders in expectation, while power depends on effect size, variance, sample size and significance threshold.""",
        "worked": """Worked investigation: a screening model flags 1% of applicants as genuinely risky. Suppose sensitivity is 90% and specificity is 95%. In 10,000 applicants, about 100 are truly risky: 90 are true positives. Of 9,900 non-risky applicants, 495 are false positives. Precision is 90/(90+495), roughly 15.4%, despite 90% sensitivity. The base rate changes the interpretation dramatically. Always build the confusion matrix from the population prevalence before presenting a model's alert quality.""",
        "failure": """Failure modes: confusing correlation with causation; base-rate neglect; multiple testing; peeking at experiments; survivorship and selection bias; non-independent observations; non-representative samples; p-hacking; Simpson's paradox; and drift between training and production populations. Check assumptions, denominators, missingness and subgroup effects.""",
        "tradeoff": """Choose a frequentist or Bayesian framework based on the decision and available prior information, not fashion. Choose a test based on outcome type, design and assumptions. Report effect sizes and uncertainty, not p-values alone. For drift, PSI and KS detect different kinds of distribution change and neither proves model performance has degraded; pair them with outcome-based monitoring when labels arrive.""",
        "lab": """Create a synthetic population with a rare positive class. Calculate precision, recall, specificity and false-positive volume. Then change prevalence while keeping sensitivity and specificity fixed. For an A/B test, calculate the minimum detectable effect and discuss what happens if you inspect results daily or test many segments.""",
        "interview": """Interview defence: state the estimand, sampling unit, assignment mechanism and assumptions. Explain uncertainty, power, multiple comparisons and practical impact. For a risk model, translate rates into expected operational workload and customer impact, not just a single metric."""
    },
    "ml": {
        "mental": """Machine learning is empirical function fitting under finite data and imperfect measurement. The goal is not to memorise the training set; it is to minimise expected loss on future examples drawn from the deployment population. Generalisation depends on data quality, hypothesis capacity, regularisation, validation design and distribution stability.""",
        "mechanics": """A model maps features x to prediction y-hat using parameters learned by minimising an objective. Training loss measures fit to training examples; validation estimates model selection performance; a final test set estimates generalisation only if it remains untouched. Bias reflects systematic underfitting; variance reflects sensitivity to sample fluctuations. Regularisation adds a penalty or constraint to discourage overly complex solutions. Leakage occurs when information unavailable at prediction time enters features, labels or preprocessing.""",
        "worked": """Worked investigation: suppose a bank predicts 90-day delinquency. A feature `days_past_due_next_30` appears highly predictive, but it is populated after the prediction date. The validation score is excellent because the feature leaks future information. Remove it, rebuild the point-in-time feature set, split by time, and evaluate on a later period. Compare performance by product, geography and vintage. A lower but honest AUC is more valuable than an inflated score that cannot exist at decision time.""",
        "failure": """Failure modes: random splitting time-dependent data; preprocessing before splitting; target leakage; duplicate entities across train/test; class imbalance; optimising the wrong threshold; calibration failure; unstable labels; feedback loops; and drift. Track feature availability timestamps and build point-in-time joins. Evaluate calibration and decision costs as well as ranking metrics.""",
        "tradeoff": """Choose model complexity against data volume, interpretability, latency, operational constraints and governance. Regularisation may improve generalisation but can underfit. AUC measures ranking, not calibration or business value. Thresholds should reflect asymmetric costs and policy constraints. Champion/challenger deployment requires monitoring, rollback and documented approval.""",
        "lab": """Build a synthetic binary classification workflow. Split chronologically, fit preprocessing only on training data, compare a simple baseline with a regularised model, inspect calibration, choose a threshold from explicit costs, and report subgroup metrics. Introduce a deliberately leaked feature and demonstrate why random validation can mislead.""",
        "interview": """Interview defence: define prediction time and label horizon; explain leakage controls; justify the split; compare baseline and candidate; discuss calibration, threshold and subgroup performance; and describe monitoring, retraining triggers, approval and rollback."""
    },
    "transformers": {
        "mental": """A language model converts discrete token IDs into vectors, repeatedly mixes information across positions, and predicts a distribution over the next token. The transformer is a content-dependent communication system: queries ask what a position needs, keys advertise what positions contain, and values carry the information to be mixed.""",
        "mechanics": """Tokenisation maps text to token IDs; an embedding table maps IDs to vectors. Self-attention projects hidden states into Q, K and V. Scaled dot-product attention computes softmax(QKᵀ/√d_k)V. The scale controls the magnitude of dot products as dimension grows. Multiple heads learn different projections; residual connections and normalisation support stable deep computation; feed-forward blocks transform each position. Autoregressive masks prevent a position from seeing future tokens. During generation, the KV cache stores prior keys and values to avoid recomputing them for every new token.""",
        "worked": """Worked investigation: with a single query q and three keys k1,k2,k3, calculate each dot product, divide by √d_k, apply softmax to obtain weights that sum to one, then form the weighted sum of values. If weights are [0.7, 0.2, 0.1], the output is dominated by v1 but still includes information from v2 and v3. Change the query and observe how the distribution changes. This is content-based retrieval inside the network, not a database lookup.""",
        "failure": """Failure modes: confusing token count with word count; ignoring positional information; omitting the causal mask; shape/transposition mistakes; unstable softmax; assuming attention weights are explanations; context-window truncation; and KV-cache memory growth with batch size, layers, sequence length and head dimensions. Check tensor shapes at every projection.""",
        "tradeoff": """Attention offers flexible token-to-token interaction but has quadratic sequence-length cost in the standard full-attention formulation. KV caching reduces repeated computation during autoregressive decoding but consumes memory. Grouped-query or multi-query attention reduces cache size. Quantization lowers memory/bandwidth needs but may affect quality. Architectural choices depend on context length, throughput, latency and hardware.""",
        "lab": """Implement a tiny scaled dot-product attention calculation with a hand-written 3-token example. Print Q, K, V shapes, attention logits, weights and output. Add a causal mask and prove that changing a future token cannot change an earlier position's output. Then estimate KV-cache memory for a small hypothetical model.""",
        "interview": """Interview defence: derive the attention equation; explain why scaling and masking are needed; trace tensor shapes; distinguish training from autoregressive inference; explain KV caching and its memory cost; and discuss long-context and throughput trade-offs."""
    },
    "rag": {
        "mental": """RAG is a retrieval system connected to a generative model. The model does not magically know the contents of your private corpus: the application selects evidence, places it into context and asks the model to answer under constraints. Retrieval quality, evidence coverage and citation integrity often matter more than choosing a larger generator.""",
        "mechanics": """An ingestion pipeline extracts text, preserves metadata and access controls, splits content into chunks, embeds chunks and indexes vectors plus searchable fields. At query time, the system may rewrite the query, apply metadata/ACL filters, retrieve candidates using vector and lexical search, rerank them, assemble a bounded context and generate an answer. Chunk size controls semantic completeness versus retrieval precision. Similarity search retrieves candidates; reranking uses a stronger relevance model to order them. Evaluation separates retrieval metrics from answer faithfulness and usefulness.""",
        "worked": """Worked investigation: a policy document says an expense claim must be submitted within 30 calendar days, while an appendix defines a 15-day exception for a particular region. A generic chunk may retrieve the 30-day rule but miss the exception. Preserve headings, section IDs, effective dates and region metadata; retrieve with the user's region filter; rerank the relevant chunks; and require the answer to cite the exception. If no authoritative chunk is found, the assistant should abstain rather than invent a policy.""",
        "failure": """Failure modes: bad PDF extraction; chunks split mid-table or mid-rule; stale documents; duplicate versions; missing metadata; ACL filters applied after retrieval; low-recall retrieval; top-k filled with near-duplicates; prompt injection inside retrieved text; and citations that do not support claims. Treat retrieved documents as untrusted data, enforce access before evidence reaches the model, and test freshness/version rules.""",
        "tradeoff": """Choose chunk size/overlap from document structure and query type, not a universal number. Vector search handles semantic similarity; lexical search helps exact identifiers and rare terms; hybrid search combines both. Reranking improves ordering but adds latency/cost. Parent-child retrieval can restore broader context. More context is not always better because irrelevant passages dilute evidence and consume the context budget.""",
        "lab": """Build a mini corpus of 10 synthetic policy pages with conflicting dates and region-specific exceptions. Compare fixed-size chunks with heading-aware chunks. Measure Recall@k, MRR or nDCG for known queries, then score answer faithfulness and citation support. Add an ACL test proving that a user cannot retrieve another department's document.""",
        "interview": """Interview defence: explain ingestion, chunking, metadata, embeddings, retrieval, reranking and generation separately. Define evaluation datasets and metrics for each stage. Discuss ACL enforcement, document freshness, prompt injection, abstention, latency and cost. Diagnose whether a bad answer came from retrieval or generation before changing the model."""
    },
    "agents": {
        "mental": """An agent is a controlled software loop in which a model selects actions from an allowed tool set, observes results and decides what to do next. It is not simply a chatbot with a persona. The application must define authority, state, termination, budgets, validation and recovery. A deterministic workflow is often better than an open-ended agent when the steps are known.""",
        "mechanics": """A typical loop receives a goal and context, asks the model for either a final response or a tool call, validates the proposed call against a schema and policy, executes it, appends the observation to state and repeats until a stop condition or budget is reached. Tool schemas constrain syntax but do not guarantee safe intent. Durable agents persist state and checkpoints so interrupted work can resume. Human approval should gate consequential actions such as sending messages, changing records or moving money.""",
        "worked": """Worked investigation: an analytics assistant receives 'Explain why attrition increased'. It should not immediately query every table. It clarifies the period and population, calls a read-only schema tool, proposes an aggregate SQL query, validates that the query is read-only and within row/time limits, executes it, checks totals and sample sizes, and then summarises evidence with caveats. If the query fails, it can revise within a retry budget. It must never silently expand its permissions.""",
        "failure": """Failure modes: infinite loops; repeated tool calls; malformed arguments; prompt injection from tool output; privilege escalation; stale state; duplicate side effects after retry; tool timeout; partial completion; and hallucinated success. Use allowlists, typed schemas, idempotency keys, timeouts, retry limits, audit logs, output validation and explicit human approval for irreversible actions.""",
        "tradeoff": """Use a fixed workflow for predictable, auditable tasks; use an agent when tool choice or next steps genuinely depend on observations. Single-agent systems are easier to debug than multi-agent systems. More autonomy increases flexibility but expands the failure and security surface. Measure task success, tool error rate, latency, cost, policy violations and human intervention—not just conversational quality.""",
        "lab": """Build a single-agent workflow with two read-only tools: `get_schema` and `run_aggregate_query`. Validate arguments, reject non-SELECT statements, enforce a row limit, log each action and stop after a fixed number of steps. Simulate malformed arguments, tool failure, repeated calls and a malicious instruction embedded in returned data.""",
        "interview": """Interview defence: justify why an agent is needed; define its state machine; describe tools and permissions; explain retries, idempotency and checkpoints; identify human approval boundaries; and show how you measure reliability, safety, cost and task completion."""
    },
    "spark": {
        "mental": """Spark is a distributed execution engine. A DataFrame expression describes a computation; an action asks Spark to execute it. The driver plans work, executors process partitions, and shuffle boundaries redistribute data across the cluster. The key to performance is understanding where data moves, how much state is retained and whether work is balanced.""",
        "mechanics": """Transformations build a logical plan lazily. Catalyst analyses and optimises the plan, then Spark selects physical operators. Narrow dependencies can be pipelined within a stage; wide dependencies require shuffle and create stage boundaries. A shuffle redistributes records by key, typically involving serialization, network transfer, sorting/aggregation and disk spill. Partition count, key distribution, file layout, join strategy and executor memory influence runtime. Delta Lake adds a transaction log over data files to provide atomic table versions and metadata-driven operations.""",
        "worked": """Worked investigation: join a 500-million-row fact table to a 20-thousand-row dimension. If the dimension is genuinely small enough, broadcasting it can avoid shuffling the large fact side. If one customer key owns 30% of all records, a hash partition by customer can create a hot partition even when the total partition count is high. Inspect the physical plan, shuffle read/write, spill, task duration distribution and skew. Optimise only after identifying the bottleneck.""",
        "failure": """Failure modes: collecting large datasets to the driver; too many tiny files; too few or too many partitions; skewed keys; accidental Cartesian joins; repeated actions causing recomputation; caching data that is not reused; Python UDFs blocking optimiser visibility; and assuming a successful job means a correct output. Validate counts, duplicates, nulls and business totals.""",
        "tradeoff": """Broadcast joins trade executor memory for reduced shuffle. Repartitioning improves distribution but itself shuffles; coalesce can reduce partitions without a full shuffle but may create imbalance. Cache only reused expensive intermediates. AQE can adapt some plans at runtime but does not eliminate the need to understand data distribution. Choose file sizes and partition columns based on query patterns and cardinality.""",
        "lab": """Create skewed synthetic data, run a join, inspect `explain()` and Spark UI metrics, then compare a normal join, broadcast join and salting strategy. Record shuffle bytes, spill, longest task and total duration. Explain why the fastest result is not automatically the safest production design.""",
        "interview": """Interview defence: trace driver-to-executor execution; distinguish logical and physical plans; explain stages and shuffle; diagnose skew and spill; justify join strategy and partition count; and describe data validation and file-layout maintenance."""
    },
    "fabric": {
        "mental": """Fabric is an integrated analytics SaaS estate, not simply a Spark notebook with a new name. Architecture decisions span storage, compute, orchestration, semantic modelling, security, capacity and operational ownership. OneLake provides a common logical data lake foundation, but shared storage does not remove the need for data contracts, lifecycle management or workload governance.""",
        "mechanics": """A lakehouse combines files and table metadata for data engineering and analytics; a warehouse provides a SQL-centric managed analytical experience. Medallion layers organise data by refinement and trust, not merely by folder naming. Shortcuts expose data without necessarily copying it. Direct Lake can query supported Delta data through the semantic model path, subject to feature and fallback constraints. Pipelines orchestrate dependencies; notebooks and SQL engines execute transformations. Capacity is a shared resource that requires workload management and monitoring.""",
        "worked": """Worked investigation: HR source files arrive daily in a landing area. Bronze preserves source fidelity and ingestion metadata; Silver standardises types, resolves duplicates and applies data-quality rules; Gold publishes business-grain facts and dimensions for semantic models. A failed Silver run should not corrupt the previous Gold snapshot. Record source version, pipeline run ID, row counts and quality outcomes, then publish only after validation.""",
        "failure": """Failure modes: unclear ownership of OneLake data; uncontrolled shortcuts; duplicate copies; ambiguous medallion semantics; semantic model measures that disagree; capacity contention; excessive small files; incorrect permissions; and assumptions that Direct Lake always avoids fallback. Check current product limits and regional availability before committing architecture.""",
        "tradeoff": """Choose lakehouse versus warehouse based on workload, team skills, SQL needs, file interoperability, governance and performance. Choose Direct Lake versus Import/DirectQuery based on freshness, model size, supported features and capacity. Shared capacity simplifies administration but can create noisy-neighbour effects. Avoid designing around preview features without an explicit risk decision.""",
        "lab": """Design a small Fabric HR analytics estate with source landing, Bronze/Silver/Gold tables, a star schema, quality gates, orchestration and a semantic model. Define owners, workspace boundaries, sensitivity labels, access paths, recovery and capacity alerts. Draw the data flow and identify where data is copied versus referenced.""",
        "interview": """Interview defence: explain OneLake, lakehouse, warehouse, Delta, medallion, semantic model and capacity in relation to workload needs. Defend storage and serving choices, security boundaries, cost controls, lineage and recovery. Separate product capabilities from assumptions that must be verified in the target tenant."""
    },
    "architecture": {
        "mental": """System design begins with a decision and its constraints, not a diagram of fashionable services. A design is a set of trade-offs across latency, throughput, availability, consistency, security, cost, operability and team capability. Requirements must be measurable before architecture can be defended.""",
        "mechanics": """Translate functional requirements into interfaces and data flows; translate non-functional requirements into SLOs and capacity assumptions. Estimate request rate, data volume, storage growth, concurrency and peak-to-average ratio. Identify trust boundaries, failure domains and state ownership. Design for retries, idempotency, backpressure, observability, deployment and recovery. Use architecture decision records to capture alternatives and consequences.""",
        "worked": """Worked investigation: a bank analytics API serves 100 requests per second on average, with 5× peaks. If each request triggers three downstream calls, downstream demand is 300 calls/s average and 1,500 at peak before retries. A 2% retry rate with two attempts adds load exactly when a dependency may be unhealthy. Add bounded retries with jitter, concurrency limits, queueing or load shedding, and define a degraded response. Capacity estimates expose hidden amplification.""",
        "failure": """Failure modes: unbounded fan-out; retry storms; single points of failure; hot partitions; stale caches; secrets in code; missing tenant isolation; no rollback; noisy-neighbour capacity; weak observability; and unclear data ownership. Model partial failure explicitly. A component being highly available does not make the end-to-end system highly available.""",
        "tradeoff": """Prefer the simplest architecture that meets measurable requirements. Strong consistency may increase latency or reduce availability under partitions; asynchronous processing improves decoupling but introduces eventual consistency and reconciliation. Caching improves latency but adds invalidation and staleness. Multi-region designs improve resilience but add replication, data-residency and operational complexity.""",
        "lab": """Write functional and non-functional requirements for an enterprise analytics assistant. Estimate peak load, token usage, retrieval volume and storage. Draw trust boundaries and failure modes. Compare a synchronous design with a queued design. Include a failure table with detection, user impact, mitigation and recovery owner.""",
        "interview": """Interview defence: clarify scope; quantify load; define SLOs; draw interfaces and data flows; identify state and trust boundaries; explain bottlenecks and failure modes; compare alternatives; and close with cost, monitoring, deployment and recovery. State assumptions openly and revise the design when requirements change."""
    },
    "bi": {
        "mental": """A semantic model is a governed business contract between data and decisions. A dashboard is only trustworthy when its grain, relationships, measures, filter behaviour, time logic and security semantics are explicit. Visual polish cannot repair an ambiguous metric definition.""",
        "mechanics": """Dimensional models organise facts around declared grain and dimensions. Measures aggregate facts under filter context; calculated columns are evaluated at refresh/row context, while measures are evaluated at query time. Relationships propagate filters according to cardinality and direction. Time intelligence depends on a valid date table and consistent calendar definitions. Row-level security filters model data for a user, but must be tested through effective identity and role behaviour.""",
        "worked": """Worked investigation: a headcount measure should count active employees at a point in time, not sum daily employee rows across a month. Define the snapshot grain and effective-date rule. If an employee transfers departments mid-month, decide whether the report shows month-end department, average daily allocation or movement events. Each is a different metric. Encode the policy in the model and display its definition.""",
        "failure": """Failure modes: double-counted facts; bidirectional filter ambiguity; many-to-many relationships without a bridge; implicit measures; inconsistent date tables; misleading averages; incorrect totals; RLS gaps; and visuals that hide small denominators. Validate measures against hand-calculated examples and test totals at multiple drill levels.""",
        "tradeoff": """Choose star schema over a highly normalised reporting model when usability and predictable filter propagation matter. Use measures for context-sensitive calculations and columns for row-level attributes. Keep business logic centralised where possible, but avoid a single overloaded semantic model that mixes incompatible grains and security domains.""",
        "lab": """Create a small headcount snapshot fact and employee, department and date dimensions. Define month-end headcount, hires, exits and average headcount. Test a transfer, rehire, missing department and partial month. Reconcile every measure to a manually calculated result.""",
        "interview": """Interview defence: state fact grain; explain relationship cardinality and filter direction; distinguish row context and filter context; define measure semantics; demonstrate reconciliation and RLS testing; and explain how the model prevents inconsistent business definitions."""
    },
    "async": {
        "mental": """Async Python is cooperative concurrency for operations that spend time waiting. It does not make CPU-heavy Python code parallel by itself. The event loop runs tasks until they reach an await point, then schedules other ready tasks. Good async design makes waiting explicit and bounds concurrency.""",
        "mechanics": """Calling an async function creates a coroutine object; awaiting it drives execution until completion or suspension. The event loop schedules tasks and resumes them when awaited operations become ready. Structured concurrency groups child tasks under a lexical scope so cancellation and failures are managed together. Semaphores bound in-flight work; queues provide backpressure. Cancellation is delivered as an exception and should normally propagate after cleanup.""",
        "worked": """Worked investigation: 1,000 API calls each spend 200 ms waiting. Sequential execution takes roughly 200 seconds plus overhead. Running all 1,000 simultaneously may overwhelm the API or exhaust sockets. A semaphore of 20 limits concurrency; idealised waiting time becomes about 10 waves, roughly 2 seconds plus overhead and rate-limit delays. The correct limit comes from dependency capacity, not from maximising task count.""",
        "failure": """Failure modes: blocking calls inside async functions; unbounded task creation; swallowed cancellation; missing timeouts; shared mutable state; connection-pool exhaustion; retry storms; and fire-and-forget tasks whose exceptions are lost. Ensure every task is awaited or supervised and every external call has a timeout and resource limit.""",
        "tradeoff": """Use async for high-concurrency I/O, threads for blocking I/O libraries when async alternatives are unavailable, and processes/native vectorised code for CPU-bound work. Structured concurrency improves lifecycle management but requires clear cancellation semantics. A bounded queue can reduce throughput under overload while protecting the system from collapse.""",
        "lab": """Write an async client against a mock service with variable latency, occasional 429 responses and failures. Compare sequential, unbounded and semaphore-limited execution. Record throughput, p95 latency, error rate and peak in-flight calls. Add timeout, cancellation and retry-with-jitter tests.""",
        "interview": """Interview defence: explain coroutine versus task; event-loop scheduling; cooperative suspension; cancellation; backpressure; and why async does not equal CPU parallelism. Defend concurrency limits with measured dependency capacity and tail-latency behaviour."""
    },
    "polars_dask": {
        "mental": """Choose a compute engine based on data size, execution shape, locality, operational overhead and ecosystem. A single-node columnar engine can outperform a cluster when the data fits locally; a distributed engine is justified when parallelism, scale or fault tolerance outweigh coordination and shuffle costs.""",
        "mechanics": """Columnar engines operate on batches and can use vectorised CPU instructions, parallel threads and predicate/projection pushdown. Lazy APIs build query plans that can be optimised before execution. Dask represents work as a task graph and schedules tasks across threads, processes or distributed workers. Partition size, graph overhead, data movement and memory pressure determine whether parallel execution helps.""",
        "worked": """Worked investigation: a 5GB Parquet dataset fits comfortably on a workstation. A lazy Polars scan can push filters and selected columns into the scan, avoiding cluster startup and network shuffle. If the dataset grows to multiple terabytes across object storage and must be joined with distributed tables, Spark or Dask may be more appropriate. Benchmark the same semantics, not different amounts of work.""",
        "failure": """Failure modes: loading all data eagerly; excessive tiny partitions; task graphs with millions of tiny tasks; network-heavy joins; memory oversubscription; skew; and assuming a benchmark from warm cache represents production. Measure wall time, peak memory, I/O, CPU utilisation and data movement.""",
        "tradeoff": """Polars is compelling for fast single-node analytical workloads; Dask provides Python-native parallel/distributed task graphs; Spark offers mature distributed SQL/data engineering semantics. The right answer depends on scale, workload, deployment, governance and team capability—not a universal benchmark ranking.""",
        "lab": """Benchmark one transformation across pandas, Polars and Spark on the same synthetic Parquet data. Include filter, projection, group-by and join. Test both warm and cold runs, measure peak memory and inspect plans. Increase dataset size until the best engine changes and explain why.""",
        "interview": """Interview defence: describe workload size and shape, memory budget, data locality, partitioning and failure tolerance. Explain lazy optimisation and task-graph overhead. Defend the smallest engine that meets scale and reliability requirements."""
    },
    "huggingface": {
        "mental": """The model repository is only one part of reproducible inference. A usable model includes architecture configuration, weights, tokenizer, generation settings, dependencies, license and provenance. A model card is a claim and documentation surface, not a guarantee of quality or safety.""",
        "mechanics": """A tokenizer maps text to IDs and decodes IDs back to text. The model configuration defines architecture dimensions and special tokens; weights hold learned parameters. A pipeline wraps preprocessing, model execution and postprocessing, while lower-level APIs expose batching, device placement, generation parameters and streaming. Dataset and model revisions should be pinned for reproducibility. Quantization changes numeric representation and memory use, with quality and hardware trade-offs.""",
        "worked": """Worked investigation: two models with similar parameter counts produce different outputs because their tokenizers, chat templates, training data, instruction tuning and generation defaults differ. Compare the same exact prompt after applying each model's documented chat template. Record model revision, tokenizer revision, quantization, context length, sampling parameters and hardware. Without these details, a benchmark is not reproducible.""",
        "failure": """Failure modes: using an incompatible chat template; truncating prompts silently; loading untrusted custom code; ignoring license restrictions; mixing tokenizer/model revisions; comparing different generation settings; and assuming a quantised model is numerically identical to full precision. Verify provenance and security before loading third-party artifacts.""",
        "tradeoff": """Use high-level pipelines for quick experiments and lower-level model/tokenizer APIs for control. Quantization reduces memory and can improve throughput but may degrade sensitive tasks. Smaller models can be easier to deploy but may require more workflow constraints. Choose by measured task quality, latency, memory, license and support requirements.""",
        "lab": """Load a small permitted model in a controlled environment. Inspect its model card, config, tokenizer and chat template. Run a fixed evaluation set under pinned generation settings. Compare full precision and a quantized variant if hardware permits, recording output quality and resource use.""",
        "interview": """Interview defence: explain model artifact components, tokenization, chat templates, revision pinning, quantization and reproducibility. Discuss license, provenance, supply-chain security and task-specific evaluation before deployment."""
    },
    "ai_tools": {
        "mental": """AI tools are not interchangeable brands; they are interfaces with different strengths, permissions, data handling, context limits and workflow integration. Select a tool by task, risk and verification cost. The durable skill is designing a workflow that remains reliable when the model or vendor changes.""",
        "mechanics": """A productive AI workflow specifies objective, context, constraints, output schema, allowed tools and acceptance tests. Research tools need source verification; coding agents need repository boundaries and tests; document assistants need evidence traceability; image tools need visual review. Reusable instructions help consistency but should not replace task-specific context. Keep sensitive data within approved boundaries.""",
        "worked": """Worked investigation: compare two assistants on the same synthetic SQL task. Give each the same schema, sample rows, dialect and expected output. Execute both queries against a local test database, test NULLs and duplicates, inspect plans and record corrections. A fluent answer that fails tests is inferior to a less polished answer that is correct and explainable.""",
        "failure": """Failure modes: trusting generated code without execution; accepting citations without opening sources; sharing confidential content; over-delegating broad repository changes; failing to inspect diffs; and confusing a product feature with an underlying model capability. Treat all outputs as proposals until verified.""",
        "tradeoff": """Choose hosted versus local tools based on data sensitivity, latency, cost, quality and governance. Choose chat versus coding agent based on whether repository access and multi-step actions are needed. Human review remains important for high-impact decisions and external side effects.""",
        "lab": """Create a tool-selection matrix for research, coding, data analysis, document Q&A and image generation. Evaluate one synthetic task with two tools, define acceptance tests, record failure modes and estimate verification effort. Draft a safe-use policy for a banking analytics team.""",
        "interview": """Interview defence: describe the task, model/tool selection criteria, data boundary, evaluation method, permission model and fallback. Explain how you prevent vendor lock-in and how you measure productivity without sacrificing quality or security."""
    },
    "risk": {
        "mental": """Risk analytics converts uncertain events into governed decisions. The model output is only one input: definitions, data lineage, controls, policy, thresholds, overrides and evidence determine whether a decision is defensible. A control that passes a technical check can still fail the business risk it was meant to mitigate.""",
        "mechanics": """Credit risk commonly separates probability of default (PD), loss given default (LGD) and exposure at default (EAD); a simplified expected-loss expression is PD×LGD×EAD over a defined horizon and portfolio basis. Operational risk combines event taxonomy, scenario analysis, control effectiveness and loss data. Model risk governance covers conceptual soundness, data, implementation, outcomes analysis, independent validation and change control. Metrics require explicit population, time horizon and denominator.""",
        "worked": """Worked investigation: a portfolio has 2% one-year PD, 40% LGD and ₹10 crore EAD. Simplified expected loss is ₹8 lakh (0.02×0.40×₹10 crore). This is an expectation across many exposures, not a prediction that exactly ₹8 lakh will be lost on this one account. If EAD changes with utilisation or LGD varies by collateral and recovery conditions, the simple calculation must be segmented and assumptions documented.""",
        "failure": """Failure modes: inconsistent default definitions; stale or biased data; survivorship bias; overrides without evidence; model drift; double-counted losses; control evidence that does not prove control operation; and metric thresholds without ownership. Reconcile source-to-report, document lineage and distinguish model uncertainty from data-quality uncertainty.""",
        "tradeoff": """Choose model complexity in proportion to materiality, data availability and explainability requirements. A conservative rule may be easier to govern but less risk-sensitive. Statistical performance must be balanced with stability, fairness, operational burden and regulatory expectations. Independent validation should challenge assumptions rather than merely reproduce development results.""",
        "lab": """Build a synthetic portfolio with PD, LGD and EAD. Calculate expected loss by segment, stress PD and LGD, and explain sensitivity. Add a control register with owner, frequency, evidence, failure condition and remediation. Reconcile aggregate losses to source events.""",
        "interview": """Interview defence: define the risk measure and horizon; explain data lineage and assumptions; quantify sensitivity; describe validation and monitoring; identify control ownership and evidence; and explain how model output enters a governed business decision."""
    },
    "cme_cs336": {
        "mental": """Deep learning becomes easier when equations are treated as operations on shaped objects. Every tensor has dimensions, every parameter participates in a computation, and training is repeated application of the chain rule to reduce an objective. The aim is to connect mathematical notation to code and measured behaviour.""",
        "mechanics": """A scalar is a single value, a vector is an ordered one-dimensional array, a matrix is a two-dimensional linear map and a tensor generalises these structures. Matrix multiplication requires compatible inner dimensions. A neural network composes affine transformations and nonlinearities. Backpropagation applies the chain rule through this composition; optimisers update parameters using gradients. Transformer training adds tokenisation, embeddings, attention, residual pathways, normalisation, a language-modelling objective and large-scale data/compute systems.""",
        "worked": """Worked investigation: for y = wx + b and squared loss L=(y-t)^2, the derivative with respect to w is 2(y-t)x. If x=3, w=2, b=1 and target t=10, prediction y=7, loss is 9 and gradient is -18. A gradient-descent update w := w - η(-18) increases w for positive learning rate. This tiny example is the same chain-rule logic used in much larger networks.""",
        "failure": """Failure modes: shape mismatches; confusing row and column vectors; incorrect gradient signs; exploding or vanishing gradients; data leakage; unstable learning rates; non-deterministic experiments; and reporting training loss without held-out evaluation. Track seeds, versions, data, hardware, precision and checkpoints.""",
        "tradeoff": """Mathematical depth should be built progressively: linear algebra and calculus first, then probability and optimisation, then neural networks and transformers. Full reproduction of large-scale training is not required on a small laptop; tiny models and profiling exercises teach the mechanics, while cloud/GPU resources are used for larger experiments.""",
        "lab": """Implement a single-neuron regression model with NumPy. Print tensor shapes, forward-pass values, loss and gradients. Compare analytic gradients with finite differences. Change the learning rate and observe convergence or divergence. Then map each operation to the corresponding part of a tiny transformer block.""",
        "interview": """Interview defence: state tensor shapes; derive a simple gradient; explain the chain rule and optimisation; connect attention equations to implementation; and distinguish conceptual understanding from the compute required to train a production-scale model."""
    },
}

# Subject-to-domain routing for every AXIOM module and Meridian story track.
DOMAIN_ALIASES = {
    "sql": "sql", "sql_foundations": "sql", "SQL": "sql",
    "python": "python", "python_core": "python",
    "data-model": "data_engineering", "data_engineering": "data_engineering",
    "statistics": "statistics", "stats_experimentation": "statistics",
    "ml": "ml", "machine_learning": "ml",
    "transformers": "transformers", "llm": "transformers", "huggingface": "huggingface", "hf": "huggingface",
    "genai": "rag", "rag": "rag", "agents": "agents", "context-harness": "agents", "guardrails": "agents", "llm_eval": "rag",
    "spark": "spark", "pyspark": "spark",
    "fabric": "fabric",
    "architecture": "architecture", "system_design": "architecture", "cloud_architecture": "architecture",
    "bi": "bi", "async": "async", "async_python": "async",
    "polars-dask": "polars_dask", "polars": "polars_dask", "dask": "polars_dask",
    "ai-tools": "ai_tools", "ai_tools": "ai_tools",
    "risk": "risk", "risk_management": "risk", "credit_risk": "risk", "operational_risk": "risk",
    "cme-cs336": "cme_cs336", "cme295": "cme_cs336", "cs336": "cme_cs336",
}

KEYWORD_FOCUS = [
    (("prompt", "few-shot", "zero-shot", "instruction", "structured output"), "Prompt-engineering focus: separate instruction, context, input data, constraints and output contract. Examples condition the model on demonstrations; they do not guarantee correctness. Test prompt variants against a fixed evaluation set and measure both quality and failure rate."),
    (("context engineering", "context window", "context budget", "memory", "compression"), "Context-engineering focus: the model can only use what is represented in its current context. Select evidence, order it, preserve provenance, budget tokens and remove irrelevant material. Long context is not equivalent to reliable recall; test retrieval, truncation and conflicting evidence."),
    (("evaluation", "llm-as-a-judge", "ragas", "faithfulness", "benchmark"), "Evaluation focus: define the task and rubric before comparing systems. Separate retrieval recall, answer correctness, faithfulness, citation support, safety, latency and cost. Calibrate automated judges against human-reviewed examples and inspect disagreement rather than relying on one aggregate score."),
    (("window", "lag", "lead", "ranking", "frame"), "Window-function focus: distinguish the partition (which rows belong together), ordering (which row is before/after), and frame (which subset contributes to the current result). A deterministic order needs a tie-breaker. LAG/LEAD access a relative row; running aggregates depend on the frame. Test ties, NULLs and missing periods."),
    (("join", "grain", "key", "null", "cardinality"), "Relational focus: declare the grain before joining. Check uniqueness on the intended one-side key, count unmatched rows, and calculate expected multiplicity. NULL is not equal to NULL in ordinary equality joins, and NULL predicates evaluate to UNKNOWN."),
    (("shuffle", "partition", "catalyst", "executor", "spark"), "Distributed-compute focus: locate the shuffle boundary, identify which keys determine partition distribution, and inspect task-size skew. The driver coordinates; executors perform partition work. More partitions do not automatically solve a hot key."),
    (("attention", "query", "key", "value", "kv cache"), "Transformer focus: write down tensor shapes before calculating. QKᵀ produces attention logits, scaling controls magnitude, masking removes forbidden positions, softmax produces weights, and the weighted V sum mixes information."),
    (("chunk", "retrieval", "embedding", "rerank", "vector"), "Retrieval focus: evaluate candidate recall before generation. A reranker can reorder retrieved candidates but cannot recover a relevant document that the first-stage retriever never returned. Preserve metadata and access-control filters."),
    (("agent", "tool", "harness", "context", "workflow"), "Agent-system focus: distinguish model decision, policy validation, tool execution and observation. Treat tool output as untrusted input. Bound steps, time, tokens and permissions; make side effects idempotent and auditable."),
    (("risk", "credit", "pd", "lgd", "ead", "var", "control"), "Risk focus: define population, horizon, event and denominator. Distinguish expected value from an individual outcome, model output from policy, and control design from evidence that the control actually operated."),
    (("fabric", "onelake", "lakehouse", "warehouse", "direct lake"), "Fabric focus: separate storage, compute, orchestration, semantic serving, security and capacity. Verify current tenant capabilities and limits; product labels alone do not define workload behaviour."),
    (("async", "event loop", "semaphore", "coroutine", "backpressure"), "Concurrency focus: distinguish coroutine creation from task scheduling, and concurrency from parallel CPU execution. Bound in-flight work and ensure cancellation, timeout and cleanup are explicit."),
]

def _focus(title: str, lesson_text: str) -> str:
    haystack = f"{title} {lesson_text}".lower()
    for words, explanation in KEYWORD_FOCUS:
        if any(w in haystack for w in words):
            return explanation
    return "Concept focus: identify the input, transformation, output contract and assumptions. Trace one concrete example from raw input to final result, then vary one assumption and predict how the result changes."

def explain_code_line(line: str, subject: str = "") -> str:
    """Give a useful first-pass explanation for common SQL/Python/data-engineering constructs."""
    raw = line.strip()
    low = raw.lower()
    if not raw or raw.startswith(("#", "--")):
        return "Comment/documentation: it communicates intent but does not execute. Check whether the comment still matches the implementation."
    rules = [
        (r"^(select|with)\b", "Begins a declarative SQL query/CTE. Trace the input relations and state the intended output grain before interpreting the selected expressions."),
        (r"^from\b", "Identifies the source relation in SQL. Confirm the table's grain, filters applied upstream and whether this source can contain duplicate business keys."),
        (r"^where\b", "Filters individual rows before grouping. Check NULL/UNKNOWN behaviour and whether a predicate on the right side of an outer join accidentally removes unmatched rows."),
        (r"^group by\b", "Changes the result grain to one row per grouping-key combination. Every selected non-aggregate expression must be compatible with that grain."),
        (r"^having\b", "Filters groups after aggregation. Compare with WHERE: HAVING can reference aggregate results, while WHERE reduces input rows first."),
        (r"^order by\b", "Defines presentation or window ordering. Add a stable tie-breaker when row position must be deterministic."),
        (r"^over\s*\(", "Defines a window context. Separate PARTITION BY, ORDER BY and frame boundaries; they control different aspects of the calculation."),
        (r"^(async\s+)?def\b", "Defines a callable; the body is not executed at definition time. Inspect parameters, return contract, exceptions and captured state."),
        (r"^class\b", "Defines a type and its namespace. Inspect invariants, lifecycle, mutable state and public interface."),
        (r"^return\b", "Exits the current function and hands a value to the caller. Check whether all code paths return a compatible shape/type."),
        (r"^yield\b", "Suspends a generator and emits one value. Local execution state is retained until the consumer requests another item."),
        (r"^await\b", "Suspends the current coroutine until the awaited operation completes, allowing the event loop to run other ready tasks."),
        (r"^for\b", "Iterates over an iterable. Check whether it is streaming or materialised, whether it can be exhausted, and the time/memory complexity."),
        (r"^try\b", "Starts an exception boundary. Ensure only expected failures are caught and cleanup/retry behaviour is explicit."),
        (r"^except\b", "Handles a matching exception. Avoid swallowing errors; preserve context and distinguish retryable from permanent failures."),
        (r"\.filter\s*\(", "Filters rows/records. In lazy query engines this may be a plan transformation; inspect whether predicates can be pushed to the source."),
        (r"\.select\s*\(", "Projects columns or expressions. Selecting early can reduce I/O and memory, but ensure later calculations do not need omitted fields."),
        (r"\.groupby\s*\(|\.group_by\s*\(", "Groups rows by keys. This often requires aggregation and, in distributed engines, may trigger data redistribution/shuffle."),
        (r"\.join\s*\(|\bjoin\b", "Combines relations. Verify join type, key uniqueness, null handling and expected row multiplication before aggregating."),
        (r"\.withcolumn\s*\(|\.with_columns\s*\(", "Adds or replaces derived columns. Check expression type, null propagation and whether the operation is lazy or materialised."),
        (r"\.collect\s*\(", "Triggers execution/materialisation in many lazy or distributed APIs. In Spark it can move all returned rows to the driver; bound the result size."),
        (r"\.explain\s*\(", "Requests a logical/physical plan. Use it to inspect scans, projections, filters, joins, exchanges and expensive operators."),
        (r"softmax|attention", "Normalises scores into weights or combines token representations. Check axis, scaling, masking and tensor dimensions."),
        (r"embedding", "Maps a discrete identifier to a learned dense vector. Confirm vocabulary/index range, embedding dimension and padding/unknown-token behaviour."),
        (r"tokeniz", "Converts text into model-specific token IDs. Never assume one word equals one token; inspect special tokens and truncation."),
        (r"json\.loads|json\.load", "Parses JSON into Python objects. Validate schema and handle malformed input, missing fields and unexpected types."),
        (r"raise\b", "Signals failure to the caller. Choose an exception that communicates the violated contract and avoid hiding the original cause."),
    ]
    for pattern, explanation in rules:
        if re.search(pattern, low):
            return explanation
    if raw.endswith(":"):
        return "Opens a Python compound-statement block. Read the indented body as the control-flow branch or loop; identify the conditions under which it runs."
    if "=" in raw and not any(op in raw for op in ("==", ">=", "<=", "!=")):
        return "Binds or assigns a value. Determine whether this creates a new object, aliases an existing object, mutates state or builds a lazy expression."
    return "Trace the expression's inputs and output type. Identify side effects, exceptions, resource use and how its result is consumed by the next operation."


def build_deep_lesson(
    subject: str,
    title: str,
    lesson_text: str = "",
    code: str = "",
    worked: str = "",
    lab: str = "",
    interview: str = "",
    quiz: dict[str, Any] | None = None,
) -> dict[str, str]:
    """Return a substantial, subject-aware set of deep-learning sections."""
    domain = DOMAIN_ALIASES.get(subject, subject)
    guide = DOMAIN_GUIDES.get(domain, DOMAIN_GUIDES["data_engineering"])
    focus = _focus(title, lesson_text)
    core = (lesson_text or "").strip()
    worked_source = (worked or "").strip()
    code_source = (code or "").strip()
    quiz = quiz or {}
    code_lines = [line for line in code_source.splitlines() if line.strip()][:12]
    code_walk = "\n".join(
        f"{i+1}. `{line.strip()}` — {explain_code_line(line, subject)}"
        for i, line in enumerate(code_lines)
    )
    if not code_walk:
        code_walk = "Write the smallest executable example that isolates the concept. Annotate each operation with its input shape/type, output shape/type, side effects and expected failure behaviour."
    quiz_text = ""
    if quiz:
        opts = quiz.get("options", [])
        quiz_text = f"\n\nExisting check: {quiz.get('q','')}\n\nOptions: " + " · ".join(str(x) for x in opts)
        quiz_text += "\n\nDo not memorise the answer. Explain why the correct choice follows from the mechanism and why each distractor fails."
    return {
        "mental_model": guide["mental"] + "\n\n**Lesson-specific lens:** " + focus,
        "first_principles": guide["mechanics"] + (("\n\n**Connect this to the chapter:**\n\n" + core) if core else ""),
        "worked_derivation": (worked_source + "\n\n" if worked_source else "") + guide["worked"],
        "implementation": ("**Existing lesson implementation to inspect:**\n\n```text\n" + code_source + "\n```\n\n" if code_source else "") + "**Code-reading protocol:**\n\n" + code_walk + "\n\nFor every line, explain what it consumes, what it returns, whether it mutates state, and what happens on empty, malformed, duplicated or unusually large input.",
        "failure_modes": guide["failure"],
        "architecture_tradeoffs": guide["tradeoff"],
        "deep_lab": (lab + "\n\n" if lab else "") + guide["lab"],
        "interview_defence": (interview + "\n\n" if interview else "") + guide["interview"] + quiz_text,
        "mastery_rubric": """A chapter is mastered only when you can: (1) explain the concept without notes; (2) derive or trace its key mechanism; (3) complete a fresh worked problem; (4) implement or inspect a working example; (5) test at least three edge cases; (6) identify a failure mode and a design trade-off; and (7) defend the decision in a realistic enterprise scenario. Reading time, XP and video completion are not evidence of mastery.""",
    }

def count_deep_words(sections: dict[str, str]) -> int:
    return sum(len(value.split()) for value in sections.values())


DEEP_STUDY_STEPS: tuple[tuple[str, str], ...] = (
    ("mental_model", "Mental model"),
    ("first_principles", "First principles"),
    ("worked_derivation", "Worked derivation"),
    ("implementation", "Implementation"),
    ("failure_modes", "Failure modes"),
    ("architecture_tradeoffs", "Architecture trade-offs"),
    ("deep_lab", "Deep lab"),
    ("interview_defence", "Interview defence"),
    ("mastery_rubric", "Mastery"),
)


def build_step_quizzes(
    subject: str,
    title: str,
    step_key: str,
) -> list[dict[str, Any]]:
    """Build three recall checks for one deep-study step."""
    subject_name = subject.replace("_", " ").replace("-", " ").strip() or "this subject"
    templates: dict[str, list[tuple[str, list[str], int, str]]] = {
        "mental_model": [
            ("Before solving the problem, what is the strongest first question?",
             ["What does one input/output row or state represent?", "What colour should the interface use?", "Which external book is most popular?"], 0,
             "A mental model starts with the system contract and unit of meaning."),
            ("What must you identify before applying syntax or a formula?",
             ["Assumptions and the output contract", "Only the final answer", "The vendor's marketing page"], 0,
             "Assumptions determine which operations and interpretations are valid."),
            ("What makes an explanation reusable?",
             ["It connects a concrete example to a general mechanism", "It repeats a definition", "It depends on memorising a reference"], 0,
             "Reusable understanding explains mechanism and can be applied to a changed example."),
        ],
        "first_principles": [
            ("What is the best way to verify a first-principles explanation?",
             ["Trace one concrete input through the mechanism", "Read only the summary", "Search for a longer reference"], 0,
             "Tracing a small example exposes assumptions and incorrect mental shortcuts."),
            ("A principle is useful only if it can:",
             ["Predict what changes when one assumption changes", "Be quoted verbatim", "Replace working examples"], 0,
             "A principle predicts behaviour, not just a labelled fact."),
            ("Which statement is safest in an uncertain implementation?",
             ["Name the assumption explicitly and test it", "Assume the framework handles it", "Hide the uncertainty"], 0,
             "Explicit assumptions create testable and reviewable decisions."),
        ],
        "worked_derivation": [
            ("What should a worked derivation show?",
             ["Each state/input, transformation and result", "Only the final number", "Only source-code syntax"], 0,
             "The intermediate trace is what makes the derivation teachable."),
            ("If the result changes under a small input change, what should you do?",
             ["Identify the assumption or step that caused the change", "Ignore the exception", "Copy another answer"], 0,
             "Edge and sensitivity checks reveal whether the reasoning is robust."),
            ("What proves the trace is correct?",
             ["A hand calculation plus an independent check", "A confident explanation", "A single unverified example"], 0,
             "Independent checks catch arithmetic, code and interpretation errors."),
        ],
        "implementation": [
            ("What should you record for every implementation line?",
             ["Input, output, side effects and failure behaviour", "Only the line number", "Only its similarity to a book example"], 0,
             "Implementation understanding includes contracts and failure boundaries."),
            ("Which result is strongest evidence of an implementation?",
             ["Reproducible input/output tests with edge cases", "Code that has many comments", "A successful demo with no verification"], 0,
             "Tests and recorded evidence show whether the implementation meets the contract."),
            ("What is the safest response to malformed input?",
             ["Validate it and report or reject it explicitly", "Ignore it", "Return a plausible answer anyway"], 0,
             "Hidden or silent malformed-input handling creates unreliable systems."),
        ],
        "failure_modes": [
            ("When should edge cases be tested?",
             ["Before and after the happy path, in every relevant step", "Only after production incidents", "Never, if the main example works"], 0,
             "Pre-emptive adversarial testing exposes defects before they become operational failures."),
            ("What is a strong failure-mode analysis?",
             ["A trigger, expected impact and detection/recovery test", "A list of tool errors", "A warning that failures are rare"], 0,
             "Useful analysis connects a trigger to observable impact and recovery."),
            ("If a hidden assumption fails, the first priority is:",
             ["Detect the invalid state and stop or degrade safely", "Continue confidently", "Hide the error in the UI"], 0,
             "Safe failure prevents incorrect data or decisions from propagating."),
        ],
        "architecture_tradeoffs": [
            ("How should a trade-off be evaluated?",
             ["Against measurable constraints and explicit alternatives", "Only by popularity", "Only by implementation simplicity"], 0,
             "Trade-offs need requirements, alternatives and consequences."),
            ("Which choice is defensible in production?",
             ["The simplest design that satisfies measured requirements", "The largest possible architecture", "A tool chosen before requirements exist"], 0,
             "A design should be proportional to measurable workload and risk."),
            ("What should accompany an architecture decision?",
             ["Benefits, costs, failure modes and a rollback or review trigger", "Only a diagram", "Only estimated latency"], 0,
             "Production decisions need ownership and reversible evidence."),
        ],
        "deep_lab": [
            ("What should a deep lab definition of done include?",
             ["A reproducible result plus edge-case evidence", "A screenshot alone", "Copying a reference solution"], 0,
             "Reproducibility and edge-case evidence demonstrate practice."),
            ("What is the strongest lab conclusion?",
             ["It states what was tested and what remains uncertain", "It claims mastery after one success", "It contains only the result"], 0,
             "A precise conclusion separates demonstrated evidence from unknowns."),
            ("What should you change between lab runs?",
             ["One assumption or input at a time", "Everything simultaneously", "Only the output label"], 0,
             "Controlled variation identifies causality and isolates failure."),
        ],
        "interview_defence": [
            ("What makes an interview answer strong?",
             ["It gives the mechanism, a trade-off and a validation method", "It lists many tools", "It uses jargon without evidence"], 0,
             "Strong defence combines explanation, decisions and proof."),
            ("How should you handle an interviewer challenge?",
             ["Name assumptions and propose a test or measurement", "Invent certainty", "Change the subject"], 0,
             "Explicit assumptions keep technical discussion falsifiable."),
            ("What is the best close to a technical design answer?",
             ["State the residual risk and how it would be monitored", "Claim the design is perfect", "Stop at the happy path"], 0,
             "Residual risk and monitoring demonstrate production judgement."),
        ],
        "mastery_rubric": [
            ("Which combination demonstrates mastery of " + title + "?",
             ["Explain it, trace it, test it and defend a trade-off", "Read every reference once", "Complete a quiz without understanding"], 0,
             "Mastery requires explanation, execution, testing and judgement."),
            ("What should happen after a correct multiple-choice answer?",
             ["Teach the mechanism back from memory and test an edge case", "Stop the study session", "Move directly to a new book"], 0,
             "Recognition is weaker evidence than recall and application."),
            ("Which evidence is strongest for " + subject_name + "?",
             ["A reproducible artifact or note plus independent verification", "A high XP total", "A completed reading count"], 0,
             "Evidence is strongest when it can be reproduced and checked."),
        ],
    }
    selected = templates.get(step_key, templates["mental_model"])
    return [
        {
            "question": question,
            "options": options,
            "answer": answer,
            "why": why,
        }
        for question, options, answer, why in selected
    ]


def build_handwritten_notes(
    subject: str,
    title: str,
    sections: dict[str, str],
) -> str:
    """Render a downloadable note page that makes reading additional books optional."""
    lines = [
        f"# ✍️ {title} — Handwritten Deep-Dive Notes",
        "",
        f"**Subject:** {subject}",
        "",
        "## How to use these notes",
        "Close external books. Read one step, explain it in your own words, trace one example, complete the three recall checks, and write a failure case.",
        "",
    ]
    for field, step_title in DEEP_STUDY_STEPS:
        lines.extend([
            f"## {step_title}",
            "",
            "### Core note",
            sections.get(field, ""),
            "",
            "### My explanation",
            "_Write the idea in 3–5 lines without looking at the note._",
            "",
            "### Memory cue",
            "_Write one diagram, equation, query, or cause-and-effect chain._",
            "",
            "### Test myself",
            "_Choose one changed input or edge case. Predict the result before checking it._",
            "",
        ])
    lines.extend([
        "## Final Mastery Defence",
        "",
        "1. Explain the concept from memory.",
        "2. Derive or trace one fresh example.",
        "3. Implement or work through the example.",
        "4. Test at least three edge cases.",
        "5. Explain one trade-off.",
        "6. State one failure mode and recovery.",
        "7. Defend the decision in an enterprise scenario.",
        "",
    ])
    return "\n".join(lines)
