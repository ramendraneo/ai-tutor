# 🎓 6-Month AI Mastery Roadmap: From Foundations to Autonomous Agents

**Target Goal**: Master Statistics $\to$ Classical ML $\to$ Transformers $\to$ RAG $\to$ Agentic AI with Async Python, Redis, and Streamlit/Flask deployment.  
**Capstone Project**: **"Vani / Saheli" — An Interactive AI English Tutor for a Hindi Speaker** (Built iteratively across all 6 months).  
**Assumed Background**: Strong Python foundations (skipping basic syntax, jumping straight into async paradigms, math intuitions, algorithms from scratch, and production engineering).

---

## 🐍 Phase Zero: Python-First 8-Week Foundation

This is the first learning phase. Do not start ML, RAG, or agent orchestration until this foundation is stable.

| Week | Core concepts | Build | Interview evidence |
|---|---|---|---|
| 1 | Scope, closures, nonlocal, references, mutability, itertools | CLI telemetry and metric tracker | Explain reference semantics and closure binding |
| 2 | Dataclasses, Protocol, generics, ParamSpec, static typing | Typed configuration and adapter engine | Defend static types versus runtime validation |
| 3 | Generators, yield, yield from, context managers, streaming | O(1)-memory JSONL batch processor | Estimate memory and failure behavior |
| 4 | Decorators, wraps, retry, tracing, sync/async wrappers | Typed retry and telemetry decorator | Explain retries, cancellation, and observability |
| 5 | Event loop, TaskGroup, cancellation, semaphores, queues | Concurrent API data aggregator | Prevent blocking and unmanaged tasks |
| 6 | FastAPI, Pydantic, logging, exceptions, secrets, test doubles | Resilient asynchronous service | Define API contracts, timeout, and degradation |
| 7 | pytest, fixtures, mocking, coverage, profiling, benchmarks | Test and optimize the async service | Debug a slow or flaky workload |
| 8 | Python code review, SQL integration, system design, STAR stories | Portfolio repository and mock interview | Implement, test, explain, and defend a trade-off |

### Daily 90-Minute Loop
1. **10 min — Recall:** Explain yesterday's 3 concepts without notes.
2. **25 min — Learn:** Read one lesson or one focused official reference section.
3. **35 min — Build:** Implement from scratch, then add one edge-case test.
4. **10 min — Drill:** Answer one technical and one leadership question aloud.
5. **10 min — Reflect:** Save the entry in AXIOM's **Daily Notes** page.

### Advance Gate
Advance to the next week only when you can:
- write the core implementation from memory;
- test success, failure, cancellation, and boundary cases;
- explain memory/time complexity;
- name a better and worse alternative;
- communicate the result to a technical and executive audience.

---

## 🏗️ Capstone Project Architecture: "English Tutor for Hindi Speaker"

Your capstone is not an afterthought—it evolves through **6 progressive phases**:

```
Month 1: Phase 1 ──► Async Bilingual Vocabulary & Idiom Cache (AsyncIO + Redis)
Month 2: Phase 2 ──► Hindi Learner Level Classifier & Interactive Diagnostic Web App (Streamlit)
Month 3: Phase 3 ──► Transformer-Powered Hindi-English Grammar Explainer & Correction Engine
Month 4: Phase 4 ──► Curated Bilingual Knowledge Base RAG (Hybrid Search + Redis Semantic Cache)
Month 5: Phase 5 ──► Autonomous Multi-Agent Role-Play Tutor with Voice (Whisper STT + TTS)
Month 6: Phase 6 ──► Full Production Deployment (Flask API Backend + Streamlit UI + Docker)
```

---

## 📅 The 6-Month Week-by-Week Curriculum

```
MONTH 1: Probability, Statistics, Async Python & Redis Architecture
MONTH 2: Classical Machine Learning from Scratch, Metrics & Streamlit UIs
MONTH 3: Deep Learning, PyTorch & Transformer Architectures (Attention Deep-Dive)
MONTH 4: Production RAG, Embeddings, Vector Search & Redis Caching
MONTH 5: Agentic AI, ReAct Loops, Tool-Use & Multi-Agent Orchestration
MONTH 6: Production Hardening, Evals, Flask API Deployment & Capstone Launch
```

---

### 🗓️ MONTH 1: Probability, Intuitive Stats, Async Python & Redis

#### Week 1: Probability Foundations & Bayesian Thinking
- **Topics**: Sample spaces, axioms, conditional probability, Law of Total Probability. Bayes' Theorem, Priors, Likelihoods, Posteriors. The False Positive Paradox.
- **ML & Agent Connection**: Naive Bayes, Bayesian belief state updating in agents when tool calls fail.
- **Reading**:
  - *Information Theory, Inference, and Learning Algorithms* (David MacKay) — Chapters 1 & 2.
  - *Think Bayes* (Allen Downey) — Chapters 1-3.
- **Assignment 1.1**: Write a Bayesian inference simulator calculating updated disease/spam probability across sequential tests.

#### Week 2: Distributions & Information Theory
- **Topics**: Discrete (Bernoulli, Binomial, Poisson). Continuous (Uniform, Gaussian, Exponential, Beta distribution as prior over probabilities). Shannon Entropy, Cross-Entropy, KL Divergence.
- **ML & Agent Connection**: Cross-entropy loss derivation, temperature sampling in LLMs, perplexity.
- **Reading**:
  - *Deep Learning* (Goodfellow et al.) — Chapter 3: Probability and Information Theory.
  - *Visual Information Theory* (Chris Olah's Blog).
- **Assignment 1.2**: Implement Shannon Entropy, Cross-Entropy, and KL Divergence from scratch in NumPy.

#### Week 3: Estimation, Hypothesis Testing & Limit Theorems
- **Topics**: Mean, Variance, Covariance, Correlation. Law of Large Numbers (LLN), Central Limit Theorem (CLT). Maximum Likelihood Estimation (MLE) vs Maximum A Posteriori (MAP). Hypothesis testing, p-values, Type I/II errors.
- **ML & Agent Connection**: OLS and Logistic Regression as MLE; A/B testing prompt variants for LLM agents.
- **Reading**:
  - *All of Statistics* (Larry Wasserman) — Chapters 5 & 9.
- **Assignment 1.3**: Simulate CLT by sampling non-normal distributions; write an analytical MLE solver for normal distribution parameters.

#### Week 4: Async Python (`asyncio`) & Redis Fundamentals
- **Topics**: The Python Event Loop, coroutines, `async`/`await`, `asyncio.gather()`, `asyncio.Queue`, async context managers. Redis data structures: Strings, Hashes, Lists, Sets, Sorted Sets, TTL keys, pub/sub.
- **ML & Agent Connection**: Asynchronous LLM streaming, parallel tool calling in agents, in-memory conversational session caching.
- **Reading**:
  - *Using Asyncio in Python* (Caleb Hattingh) — Chapters 1-3.
  - *Redis in Action* (Josiah Carlson) — Chapters 1 & 2.
- **🚀 Capstone Milestone Phase 1**:
  - Build an async service that fetches English-Hindi vocabulary definitions and idioms, with a Redis cache layer for $O(1)$ sub-millisecond retrieval and session TTL.

---

### 🗓️ MONTH 2: Classical Machine Learning & Streamlit UIs

#### Week 5: Linear Models & Optimization Geometry
- **Topics**: Linear Regression (Normal Equation vs Gradient Descent). Logistic Regression (MLE derivation, Sigmoid, Decision Boundary). Regularization geometry: Why L1 gives diamond-corner sparsity while L2 gives spherical weight shrinkage.
- **Reading**:
  - *An Introduction to Statistical Learning (ISLR)* — Chapters 3 & 4.
- **Assignment 2.1**: Implement vectorized Logistic Regression with L1/L2 penalties from scratch in NumPy.

#### Week 6: Tree-Based Models & Ensembles
- **Topics**: Decision Trees (CART, Gini Impurity, Entropy, Pruning). Bagging: Random Forests (feature subspace sampling, Out-Of-Bag error). Boosting: GBDT (pseudo-residuals), XGBoost (2nd order Taylor expansion & Hessian), LightGBM (Histogram + GOSS).
- **Reading**:
  - *Elements of Statistical Learning (ESL)* — Chapter 10: Boosting and Additive Trees.
  - Chen & Guestrin, *XGBoost: A Scalable Tree Boosting System* (Original Paper).
- **Assignment 2.2**: Implement a Gini impurity best-split finder and a minimal 2-stage Gradient Boosting regressor in NumPy.

#### Week 7: Distance Models, Clustering & Evaluation Metrics
- **Topics**: KNN and Curse of Dimensionality. K-Means++, DBSCAN (density reachability). PCA (Covariance matrix eigendecomposition vs SVD). Metrics: ROC-AUC vs PR-AUC for imbalanced data, F-beta, Calibration curves (Brier score).
- **Reading**:
  - *ISLR* — Chapter 12: Unsupervised Learning.
  - Google Developers: *Classification: ROC Curve and AUC*.
- **Assignment 2.3**: Code K-Means++ clustering from scratch and plot ROC vs PR curves on a simulated imbalanced dataset.

#### Week 8: Rapid Prototyping with Streamlit
- **Topics**: Streamlit architecture: session state (`st.session_state`), reactive reruns, caching (`@st.cache_data`, `@st.cache_resource`), layout components, audio widgets.
- **Reading**:
  - Official Streamlit Documentation & State Management Guide.
- **🚀 Capstone Milestone Phase 2**:
  - Build a responsive Streamlit diagnostic web app for your wife: A 10-question adaptive English assessment test (Grammar, Vocabulary, Hindi-to-English translation) with instant feedback and score tracking.

---

### 🗓️ MONTH 3: Deep Learning, PyTorch & Transformers

#### Week 9: Deep Learning Foundations & PyTorch Mechanics
- **Topics**: Multi-Layer Perceptrons, computational graphs, Autograd in PyTorch, custom `nn.Module`, Loss functions, Optimizers (SGD with momentum, Adam, AdamW weight decay).
- **Reading**:
  - *Deep Learning with PyTorch* (Stevens et al.) — Chapters 3-5.
  - Karpathy's *Micrograd* video & walkthrough.
- **Assignment 3.1**: Build a neural net autograd engine or train a custom PyTorch model for text classification.

#### Week 10: Sequence Models to Attention
- **Topics**: Limitations of RNNs/LSTMs (vanishing gradient, sequential bottleneck). The Attention mechanism intuition. Scaled Dot-Product Attention:
  $$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$
- **Reading**:
  - Vaswani et al., *Attention Is All You Need* (2017).
  - *The Illustrated Transformer* by Jay Alammar.
- **Assignment 3.2**: Code Scaled Dot-Product Attention and Multi-Head Attention from scratch using pure PyTorch tensors.

#### Week 11: The Complete Transformer Architecture
- **Topics**: Tokenization (Byte-Pair Encoding, WordPiece). Positional Encodings (Sinusoidal, RoPE - Rotary Position Embeddings). LayerNorm vs RMSNorm. Encoders (BERT), Decoders (GPT), Encoder-Decoder (T5).
- **Reading**:
  - *Speech and Language Processing* (Jurafsky & Martin) — Chapter on Transformers & LLMs.
  - Karpathy's *Let's build GPT: from scratch, in code*.
- **Assignment 3.3**: Assemble a mini-decoder Transformer in PyTorch capable of character-level or token-level generation.

#### Week 12: Modern LLM Foundations & Fine-Tuning
- **Topics**: Pre-training, Supervised Fine-Tuning (SFT), Parameter-Efficient Fine-Tuning (PEFT, LoRA, QLoRA). Prompt engineering patterns (Few-shot, Chain-of-Thought).
- **Reading**:
  - Hu et al., *LoRA: Low-Rank Adaptation of Large Language Models*.
  - Wei et al., *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models*.
- **🚀 Capstone Milestone Phase 3**:
  - Build a Hindi-to-English Grammar Explainer engine: Takes an incorrect English sentence written by a Hindi speaker (e.g. *"I am having two brothers"* or *"She did not came yesterday"*), explains the error in clear Hindi, and provides the corrected version with an audio phonetics guide.

---

### 🗓️ MONTH 4: Production RAG & Vector Systems (Azure AI Search + Redis)

#### Week 13: Ingestion, Chunking & Embeddings
- **Topics**: Chunking strategies (Fixed, Recursive character, Semantic chunking, Document hierarchy). Embedding models (Sentence-Transformers, Azure OpenAI text-embedding-3-small, multilingual English/Hindi). Vector distance metrics (Cosine, Dot-Product, L2).
- **Cloud Tool**: Azure AI Search index setup / local Redis Vector Store.
- **Reading**:
  - Pinecone / Weaviate: *Chunking Strategies for LLM Applications*.
  - MTEB (Massive Text Embedding Benchmark) Leaderboard.
- **Assignment 4.1**: Benchmark 3 chunking strategies on a 50-page English grammar reference book and evaluate retrieval precision.

#### Week 14: Vector Indexing & Hybrid Search
- **Topics**: Vector indexing: Flat vs IVF (Inverted File) vs HNSW (Hierarchical Navigable Small World). Hybrid Search: Combining Dense Semantic Vectors with Sparse Lexical BM25 search with Reciprocal Rank Fusion (RRF). Azure AI Search semantic ranker mechanics.
- **Reading**:
  - Malkov & Yashunin, *Efficient and robust approximate nearest neighbor search using HNSW*.
  - LangChain / LlamaIndex Hybrid Search Whitepapers.
- **Assignment 4.2**: Implement BM25 + Dense vector search with Reciprocal Rank Fusion (RRF) from scratch.

#### Week 15: Advanced RAG Patterns & Re-ranking
- **Topics**: Cross-Encoder Re-ranking (Cohere / BGE-Reranker). Contextual Compression, Query Expansion, HyDE (Hypothetical Document Embeddings).
- **Reading**:
  - Yan et al., *Corrective Retrieval Augmented Generation (CRAG)*.
  - Asai et al., *Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection*.
- **Assignment 4.3**: Build a Cross-Encoder re-ranking pipeline and measure the reduction in irrelevant context passed to the LLM.

#### Week 16: Redis Semantic Caching & Microsoft Fabric Lakehouse Integration
- **Topics**: Redis as a Vector Database (RediSearch). Semantic caching (caching LLM responses based on query embedding similarity $> 0.92$). Connecting data assets via Microsoft Fabric / OneLake for offline evaluation and analytics.
- **Cloud Tool**: Azure Cache for Redis + Microsoft Fabric Delta Tables.
- **Reading**:
  - Redis Official Guide: *Vector Search and Semantic Caching with Redis*.
  - Microsoft Learn: *Microsoft Fabric OneLake Architecture & Delta Parquet*.
- **🚀 Capstone Milestone Phase 4**:
  - Construct the English Tutor's Bilingual Knowledge Base: Ingest curated Hindi-English grammar rules, colloquial phrases, and common Indian English false-friends. Add Redis semantic caching so repeated questions return in $<5\text{ms}$ with zero LLM API costs.

---

### 🗓️ MONTH 5: Agentic AI, ReAct Loops & Multi-Agent Teams

#### Week 17: The Core Agent Loop from Scratch
- **Topics**: The anatomy of an Agent: `Thought ➔ Action (Tool Call) ➔ Observation ➔ Reflection`. ReAct framework. Tool definition using JSON Schemas. Writing a raw ReAct loop in pure Async Python without any frameworks.
- **Reading**:
  - Yao et al., *ReAct: Synergizing Reasoning and Acting in Language Models*.
  - OpenAI / Anthropic Function Calling API Specifications.
- **Assignment 5.1**: Code an async CLI ReAct agent from scratch with 3 tools (Dictionary Lookup, Calculator, Weather) with full error recovery.

#### Week 18: Agent Memory & Planning
- **Topics**: Memory architectures: Short-term buffer, summary memory, vector long-term memory, Entity Memory. Planning: Plan-and-Solve, Tree-of-Thoughts (ToT) search, Reflexion (self-critique and backtracking).
- **Reading**:
  - Shinn et al., *Reflexion: Language Agents with Verbal Reinforcement Learning*.
  - Yao et al., *Tree of Thoughts: Deliberate Problem Solving with Large Language Models*.
- **Assignment 5.2**: Implement a self-correcting agent that detects its own syntax or grammatical errors and retries before returning an answer.

#### Week 19: Multi-Agent Orchestration & State Machines
- **Topics**: Multi-Agent topologies: Hierarchical Supervisor-Worker, Peer Debate / Consensus. State machines for agents: Nodes, conditional edges, cyclic loops, Human-in-the-Loop approvals (LangGraph / AutoGen architecture principles).
- **Reading**:
  - Wu et al., *AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation*.
  - LangGraph Conceptual Architecture Guides.
- **Assignment 5.3**: Build a 2-agent debate system (Tutor Agent + Grammar Critic Agent) verifying and scoring an essay.

#### Week 20: Speech Interface & Audio Integration
- **Topics**: Audio pipeline: OpenAI Whisper (Speech-to-Text), Text-to-Speech (TTS with natural pacing and pronunciation guides). Streaming audio chunks asynchronously.
- **Reading**:
  - Radford et al., *Robust Speech Recognition via Large-Scale Weak Supervision (Whisper Paper)*.
- **🚀 Capstone Milestone Phase 5**:
  - Assemble the Autonomous Multi-Agent English Tutor:
    - **Voice Ear**: Listens to your wife speaking English via Whisper.
    - **Tutor Agent**: Analyzes grammar, pronunciation, and flow.
    - **Hindi Explainer Agent**: Explains subtle mistakes in conversational Hindi.
    - **Role-Play Agent**: Simulates scenarios (e.g. "Ordering at a Café in London", "Parent-Teacher Meeting", "Job Interview").

---

### 🗓️ MONTH 6: Production Hardening, Azure Deployment, Bash/DevOps & Lead Role Polish

#### Week 21: Production Flask / FastAPI Backend & Pragmatic Bash
- **Topics**: Designing production async endpoints: Server-Sent Events (SSE) for streaming LLM tokens, WebSockets for live voice chat. Rate limiting with Redis Token Bucket.
- **Lead DevOps / Bash Skills**: Writing bulletproof bash entrypoint scripts (`set -euo pipefail`), process monitoring (`ps aux`, `kill`, `htop`, `systemctl`), log diagnostics (`grep`, `awk`, `sed`, `jq`), curl testing scripts.
- **Reading**:
  - Flask 3.x / FastAPI async documentation.
  - *Bash Guide for Beginners & Production Shell Scripting Best Practices*.
- **Assignment 6.1**: Build an async REST API with SSE streaming, Redis rate-limiting, and an automated bash test suite using `curl` and `jq`.

#### Week 22: LLM & Agent Evaluation Harnesses
- **Topics**: Why vibe-checking fails. RAG Triad (Faithfulness, Answer Relevance, Context Precision). LLM-as-a-judge with structured evaluation rubrics. Benchmarking agent trajectory accuracy and loop termination.
- **Reading**:
  - TruLens & Ragas Evaluation Framework Documentation.
  - Chip Huyen, *Building LLM applications for production*.
- **Assignment 6.2**: Write an automated test suite evaluating the English Tutor on 50 standard Hindi-English translation and grammar edge cases.

#### Week 23: Guardrails, Azure Cloud Deployment & Containerization
- **Topics**: Jailbreak prevention, prompt injection defenses, PII masking. Dockerizing Python + Redis + Streamlit/Flask with multi-stage builds.
- **Cloud Deployment**: Deploying the containerized app to **Azure Container Apps** or **Azure App Service** using Azure CLI (`az containerapp up`) under the Azure Student subscription.
- **Reading**:
  - OWASP Top 10 for Large Language Model Applications.
  - Microsoft Learn: *Deploy containerized apps to Azure Container Apps*.
- **Assignment 6.3**: Write a Dockerfile and an automated bash deployment script to publish your image and deploy to Azure.

#### Week 24: Final Capstone Launch & Lead Interview Portfolio
- **Topics**: End-to-end integration, performance optimization, live testing session with your wife, vocabulary mastery tracking dashboard, error trend analysis over time.
- **Lead Role Interview Preparation**: System design walkthroughs ("Design a real-time multilingual AI voice agent at scale"), answering trade-off questions (Latency vs Cost, Dense vs Hybrid search, Local vs Cloud models).
- **🚀 Final Capstone Deliverable**:
  - **Complete "Vani / Saheli" English Tutor Application**:
    - Live audio conversation + text chat.
    - Real-time Hindi explanations of English idioms and grammar.
    - Interactive Streamlit frontend backed by an Async Flask + Redis service hosted live on Azure!

---

## 📂 Workspace Project Structure

```
ai/
├── CURRICULUM.md                     # This 6-Month Master Blueprint
├── notes/                            # Theoretical notes & derivations
│   ├── 01_stats_and_async/
│   ├── 02_classical_ml/
│   ├── 03_transformers/
│   ├── 04_rag_systems/
│   ├── 05_agentic_ai/
│   └── 06_production_deployment/
├── assignments/                      # Weekly hands-on code challenges
└── capstone_english_tutor/           # The 6-Phase Capstone Application
    ├── phase1_async_vocab_cache/
    ├── phase2_diagnostic_app/
    ├── phase3_grammar_engine/
    ├── phase4_rag_knowledge_base/
    ├── phase5_multi_agent_tutor/
    └── phase6_production_app/
```
