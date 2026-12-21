# AXIOM Meridian Technical Library — Teaching Standard

This library is available in the Streamlit app under **Meridian Technical Library**. Progress is stored locally in the Git-ignored `tutor/story_library_progress.json` file. A correct knowledge-check answer alone does not complete a chapter: save a lab/teach-back note and confirm that the practical lab was completed.

## Purpose
AXIOM is now designed as a long-form technical reading library with an ongoing banking/enterprise story. The story is a teaching device; it does not replace technical depth.

## Subject coverage
The library currently has 17 tracks and 85 chapters:

1. SQL — relational fundamentals, grain, joins, NULL, aggregates, CTEs, window functions, LAG/LEAD, ranking, frames, cohorts, sessionisation, performance.
2. Python — object model, mutability, scope, closures, generators, memory, decorators, typing, testing and production engineering.
3. Data modelling and engineering — star schema, fact grain, dimensions, SCD, CDC, data contracts, idempotency, streaming.
4. Statistics — distributions, sampling, confidence intervals, hypothesis tests, experimentation and causal reasoning.
5. Machine learning — generalization, leakage, validation, metrics, model lifecycle and governance.
6. NLP/Transformers — tokenization, embeddings, attention, tensor shapes, KV cache, training and inference.
7. Applied GenAI — RAG, hybrid retrieval, reranking, evaluation, agents, context/harness engineering, guardrails, MCP and LLMOps.
8. PySpark — lazy execution, stages, shuffles, skew, joins, memory, Delta Lake and performance.
9. Microsoft Fabric — OneLake, Lakehouse/Warehouse, Data Factory, notebooks, semantic models, security and capacity.
10. Architecture — system design, capacity estimation, cloud IAM, resilience, APIs and operational trade-offs.
11. BI — semantic models, DAX context, metric definitions and executive communication.
12. Async Python — event loop, tasks, cancellation, queues, timeouts and backpressure.
13. Polars/Dask — lazy columnar execution, task graphs and engine selection.
14. Hugging Face — model cards, tokenizers, datasets, inference and reproducibility.
15. AI tools — 19 product/workflow-specific field guides.
16. Banking risk — credit, operational, technology-control and market/tail-risk analytics.
17. CME295 → CS336 — mathematical foundations and implementation of a tiny language model.

## Chapter format
Every chapter includes:
- A Meridian case narrative with recurring characters and realistic stakes.
- First-principles explanation and precise terminology.
- A worked example or investigation.
- Code/query or a technical artefact to inspect.
- A practical lab and definition of done.
- An objective knowledge check with an explanation.
- An interview defence prompt.
- Locally persisted reading notes and mastery state.

## Learning rules
- Do not mark a chapter mastered merely because it was opened. Complete the lab and save evidence.
- Use synthetic/public data in personal tools. Never paste employer/customer/employee data, credentials or internal source code into unapproved services.
- SQL syntax and execution plans vary by engine. Validate against the target database.
- Cloud and AI product features change. Recheck official documentation before applying a specific interface or feature in production.
- A quiz checks recall; practical evidence and explanation establish mastery.
