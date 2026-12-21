"""CME295-to-CS336 deep-learning pathway and local progress persistence.

Course lecture titles/topics follow Stanford CME295 Autumn 2026 public syllabus.
The prerequisite bridge and practice prompts are original AXIOM learning material.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PROGRESS_FILE = Path(__file__).resolve().parent / "cme295_progress.json"

UNITS: list[dict[str, Any]] = [
    {
        "id": "math_vectors", "stage": "Prerequisite bridge", "title": "Vectors, scalars and dimensions",
        "goal": "Read model equations without treating symbols as decoration.",
        "intuition": "A scalar is one number; a vector is an ordered list of numbers. A vector can represent a point, a direction, or a bundle of features. In an LLM, a token embedding is a vector: one token becomes a point in a learned high-dimensional space.",
        "foundations": "A vector x in R^d has d components: x = [x1, x2, ..., xd]. Its shape is (d,). A matrix is a rectangular grid of numbers; its shape is (rows, columns). Shape is not cosmetic: it tells you which operations are valid. For a batch of B tokens with hidden width d, the representation is commonly a matrix X with shape (B, d).",
        "worked": "Let x=[2, -1, 3] and w=[4, 5, 2]. Their dot product is x·w = 2×4 + (-1)×5 + 3×2 = 9. A dot product combines aligned features into one score. A linear layer uses many such weighted sums to produce output features.",
        "code": "import numpy as np\nx = np.array([2., -1., 3.])\nw = np.array([4., 5., 2.])\nprint(x.shape)       # (3,)\nprint(x @ w)         # 9.0\n\nX = np.array([[1., 2., 3.], [4., 5., 6.]])\nprint(X.shape)       # (2, 3): 2 rows, 3 features",
        "pitfalls": "Do not confuse a vector's length with a matrix's row count. Do not assume a shape mismatch is harmless. Row-vector/column-vector conventions differ between notation and libraries; always check dimensions before multiplying.",
        "interview": "A batch contains 32 sequences, each represented by 128 token positions, with hidden size 768. What is the shape of the hidden-state tensor if the batch dimension is included? Explain each axis.",
        "practice": "Write down the shapes for: 10 token embeddings of width 4; a weight matrix mapping 4 features to 3 outputs; and the resulting output. Calculate one output by hand.",
        "mastery": "Explain scalar/vector/matrix/tensor, calculate a dot product by hand, and predict output shapes before running code.",
    },
    {
        "id": "math_matmul", "stage": "Prerequisite bridge", "title": "Matrix multiplication and linear layers",
        "goal": "Understand the central operation behind projections in neural networks and attention.",
        "intuition": "Matrix multiplication performs many dot products at once. A linear layer takes every input row and maps its features into a new feature space using learned weights.",
        "foundations": "If A has shape (m,k) and B has shape (k,n), then C=AB has shape (m,n). The inner dimensions k must match. Each output C[i,j] is the dot product of row i of A with column j of B. A neural linear layer is often written Y=XW+b; libraries may store weights transposed, so inspect the framework convention.",
        "worked": "A=[[1,2],[3,4]], B=[[5,6],[7,8]]. C[0,0]=1×5+2×7=19; C[0,1]=1×6+2×8=22; C[1,0]=3×5+4×7=43; C[1,1]=3×6+4×8=50. Thus C=[[19,22],[43,50]]. A 2×2 multiply takes about 2mnk=16 FLOPs under the common multiply-plus-add counting convention; counting a multiply-add as one operation changes conventions, so state your convention.",
        "code": "import torch\nA = torch.tensor([[1., 2.], [3., 4.]])\nB = torch.tensor([[5., 6.], [7., 8.]])\nC = A @ B\nprint(C)\nprint(A.shape, B.shape, C.shape)",
        "pitfalls": "Matrix multiplication is not elementwise multiplication. A*B in NumPy/PyTorch is elementwise; @ is matrix multiplication. Bias broadcasting and transposed weight storage can make equations look different while implementing the same mapping.",
        "interview": "Why does a Transformer use learned linear projections to produce Q, K and V instead of using the raw token embedding directly? Give a shape-based explanation.",
        "practice": "Calculate a 2×2 matrix product by hand, then change B to shape (2,3). Predict C's shape before executing code.",
        "mastery": "Derive output dimensions, distinguish elementwise and matrix products, and explain a linear layer as batched dot products.",
    },
    {
        "id": "math_probability", "stage": "Prerequisite bridge", "title": "Probability, logits and softmax",
        "goal": "Understand how a model turns raw scores into a next-token distribution.",
        "intuition": "Logits are unnormalized scores. Softmax converts a vector of scores into non-negative values that sum to one, so they can be interpreted as a categorical probability distribution.",
        "foundations": "For logits z_i and temperature T>0, p_i=exp(z_i/T)/sum_j exp(z_j/T). Subtracting max(z) before exponentiation is a numerically stable equivalent. Lower temperature sharpens the distribution; higher temperature flattens it. Softmax probabilities are conditional on the model and context, not guarantees of truth.",
        "worked": "For logits [2,1,0] at T=1, exponentials are approximately [7.39,2.72,1], sum≈11.11, so probabilities≈[0.665,0.245,0.090]. The highest-scoring token is most likely, but alternatives remain possible.",
        "code": "import torch\nlogits = torch.tensor([2.0, 1.0, 0.0])\nprint(torch.softmax(logits, dim=-1))\nprint(torch.softmax(logits / 0.5, dim=-1))  # lower temperature",
        "pitfalls": "A softmax score is not calibrated confidence by default. Temperature changes sampling distribution, not the underlying learned knowledge. Never apply softmax across the wrong dimension.",
        "interview": "What is the difference between logits and probabilities? What happens to the distribution as temperature approaches zero or becomes very large?",
        "practice": "Compute a three-class softmax approximately; verify that probabilities sum to one. Compare temperatures 0.5, 1 and 2.",
        "mastery": "Explain logits, normalization, temperature and categorical sampling without equating probability with factual certainty.",
    },
    {
        "id": "math_calculus", "stage": "Prerequisite bridge", "title": "Derivatives, gradients and chain rule",
        "goal": "Understand how model parameters are adjusted during training.",
        "intuition": "A derivative tells how sensitive an output is to a small change in an input. A gradient collects these sensitivities for many parameters. Training uses the gradient of a loss to choose an update direction.",
        "foundations": "For scalar f(x), derivative f'(x) is the local rate of change. For L(w1,...,wn), gradient ∇L contains partial derivatives. Gradient descent updates w_new = w_old - η∇L, where η is the learning rate. The chain rule composes derivatives through layers: dL/dx = (dL/dy)(dy/dx). Backpropagation applies this efficiently to computational graphs.",
        "worked": "Let L(w)=(w-3)^2. Then dL/dw=2(w-3). At w=1, gradient=-4. With learning rate 0.1, the update is w=1-0.1(-4)=1.4, which moves toward the minimum w=3.",
        "code": "import torch\nw = torch.tensor(1.0, requires_grad=True)\nloss = (w - 3) ** 2\nloss.backward()\nprint(w.grad)  # -4\nwith torch.no_grad():\n    w -= 0.1 * w.grad\nprint(w.item())  # 1.4",
        "pitfalls": "A gradient is local, not a guarantee of global improvement for a large step. Learning rate matters. In PyTorch gradients accumulate unless cleared. Detach/no_grad changes graph tracking.",
        "interview": "Explain backpropagation to a data engineer. Why does the chain rule make it possible to train a network with millions of parameters?",
        "practice": "Differentiate L(w)=(2w+1)^2 by hand. Check the result using autograd at w=2.",
        "mastery": "Calculate a simple derivative, perform a gradient-descent update, and explain chain-rule propagation through layers.",
    },
    {
        "id": "dl_tensors", "stage": "Prerequisite bridge", "title": "Tensors, broadcasting and PyTorch mental model",
        "goal": "Read Transformer tensor shapes and write small correct tensor programs.",
        "intuition": "A tensor is a multidimensional array. A scalar is rank 0, vector rank 1, matrix rank 2; Transformer activations commonly use rank 3 or 4 to represent batch, sequence, heads and features.",
        "foundations": "A common hidden-state shape is (B,T,d_model): batch, sequence length, hidden width. Attention may reshape into (B,H,T,d_head), where d_model=H×d_head. Broadcasting allows operations across compatible dimensions; it does not mean values are copied into a new conceptual feature dimension.",
        "worked": "If B=2, T=5, d_model=12 and H=3, then d_head=4. Hidden states are (2,5,12); after splitting heads they are (2,3,5,4). Joining heads returns (2,5,12).",
        "code": "import torch\nx = torch.randn(2, 5, 12)\nheads = x.view(2, 5, 3, 4).transpose(1, 2)\nmerged = heads.transpose(1, 2).contiguous().view(2, 5, 12)\nprint(x.shape, heads.shape, merged.shape)",
        "pitfalls": "view requires compatible memory layout; transpose may create a non-contiguous view. Use reshape when appropriate and understand when it copies. Broadcasting can silently produce an unintended shape if dimensions align from the right.",
        "interview": "Why do multi-head attention implementations reshape and transpose tensors? Explain the axes and the benefit of multiple heads.",
        "practice": "Create a (batch=4, sequence=7, hidden=24) tensor. Split into 6 heads and reconstruct the original shape. Assert every shape.",
        "mastery": "Track tensor shapes through reshape, transpose, broadcasting and matrix multiplication, and explain each axis.",
    },
    {
        "id": "cme_l1", "stage": "CME295 · Lecture 1", "title": "Transformers: NLP foundations, tokenization and attention",
        "goal": "Explain the path from text to tokens, embeddings, attention and Transformer blocks.",
        "intuition": "A language model cannot operate directly on words as meanings. Text is split into token IDs; each ID retrieves a learned vector. Attention lets each position combine information from other positions, with masking rules controlling which positions can be seen.",
        "foundations": "Follow the data path: text → tokenizer → token IDs → token embeddings + positional information → attention/MLP blocks → contextual hidden states. Word2vec learns static word vectors; RNN/LSTM process sequences recurrently; self-attention enables direct content-based interaction among positions. Scaled dot-product attention is Attention(Q,K,V)=softmax(QKᵀ/√d_k)V. Q asks what a position seeks, K describes what each position offers for matching, and V carries information to aggregate. The interpretation is an intuition, not three separate semantic objects in the model.",
        "worked": "For one query q=[1,0] and keys k1=[1,0], k2=[0,1], raw dot products are [1,0]. Softmax gives more weight to key 1. If values are v1=[10,0] and v2=[0,20], the output is a weighted mixture, mostly carrying v1. Scaling by √d_k controls score magnitude as dimensions grow.",
        "code": "import torch, math\nq = torch.tensor([[1., 0.]])\nk = torch.tensor([[1., 0.], [0., 1.]])\nv = torch.tensor([[10., 0.], [0., 20.]])\nscores = q @ k.T / math.sqrt(2)\nweights = torch.softmax(scores, dim=-1)\nout = weights @ v\nprint(weights, out)",
        "pitfalls": "Tokenization is not always one word per token. Position information is needed because attention alone is permutation-equivariant. Encoder self-attention can be bidirectional; decoder-only language models use causal masking so a position cannot see future tokens. Distinguish the original encoder-decoder Transformer from decoder-only GPT-style models.",
        "interview": "Trace the shape of Q, K, V for B batches, T tokens, H heads and head dimension d. Why divide QKᵀ by √d_k? What does a causal mask prevent?",
        "practice": "Implement a tiny single-head attention calculation. Then add a causal mask and show that token position 1 cannot attend to later positions.",
        "mastery": "Draw the end-to-end data path, derive attention shapes, calculate a tiny attention example and explain causal masking.",
        "video": "https://www.youtube.com/watch?v=114i2Kz-LZA",
    },
    {
        "id": "cme_l2", "stage": "CME295 · Lecture 2", "title": "Large Language Models and modern Transformer variants",
        "goal": "Compare model families and understand architectural choices in modern LLMs.",
        "intuition": "An LLM is not just a Transformer block. It is a model family plus training objective, data, tokenizer, positional strategy, inference configuration and serving system.",
        "foundations": "Compare encoder-only (often masked-language modeling, e.g. BERT), encoder-decoder (sequence-to-sequence), and decoder-only autoregressive models (next-token prediction, common for generative LLMs). Understand dense versus sparse Mixture-of-Experts routing; MHA versus MQA/GQA; learned/absolute positions versus RoPE; context length; temperature and sampling. GQA shares key/value heads across groups of query heads to reduce KV-cache memory relative to standard MHA.",
        "worked": "If a model has 32 query heads and 8 KV heads, each KV head serves a group of 4 query heads in a simple GQA layout. The KV cache stores fewer key/value heads than MHA, reducing memory traffic while retaining multiple query heads.",
        "code": "# Shape reasoning for grouped-query attention\nB, T, Hq, Hkv, Dh = 2, 1024, 32, 8, 128\nq_shape = (B, Hq, T, Dh)\nkv_shape = (B, Hkv, T, Dh)\nprint('Q:', q_shape, 'K/V:', kv_shape)\n# KV heads are fewer; each is shared by Hq // Hkv query heads.",
        "pitfalls": "Do not say all LLMs are decoder-only or all use the same positional encoding. A larger context window does not guarantee better retrieval. MoE increases total parameter count without activating every expert for each token, but routing and communication have costs.",
        "interview": "When would GQA be useful? Compare BERT, T5 and GPT-style models by architecture and objective. What does sparse MoE trade off?",
        "practice": "Create a one-page comparison matrix: encoder-only, encoder-decoder, decoder-only; MHA, MQA, GQA; dense and MoE. Include benefit and cost for each.",
        "mastery": "Choose an architecture for a use case and defend it with objective, memory, latency and quality trade-offs.",
        "video": "https://www.youtube.com/watch?v=GaIeu3npx04",
    },
    {
        "id": "cme_l3", "stage": "CME295 · Lecture 3", "title": "LLM training: pretraining, SFT, LoRA and preference tuning",
        "goal": "Explain how raw next-token prediction becomes a useful assistant.",
        "intuition": "Pretraining teaches broad statistical structure from large text corpora. Post-training changes behavior for instruction following, preferences and task-specific use.",
        "foundations": "Study autoregressive next-token loss (cross-entropy), data mixtures and quality, training stages, supervised fine-tuning (SFT), parameter-efficient fine-tuning (LoRA), preference data, RLHF and DPO. LoRA freezes base weights and learns low-rank update matrices; it reduces trainable parameter count but does not make every training cost disappear. DPO optimizes preference pairs without running a full online RL loop in the same way as PPO-style RLHF.",
        "worked": "A dense weight W is approximated with a trainable update ΔW=BA, where A and B are low-rank matrices. If W is 4096×4096 and rank r=8, A and B together need 8×4096 + 4096×8 = 65,536 parameters versus 16,777,216 base weights (ignoring biases and scaling).",
        "code": "# LoRA parameter-count intuition (not a full training implementation)\nd_in = d_out = 4096\nr = 8\nbase = d_in * d_out\nlora = r * d_in + d_out * r\nprint(base, lora, lora / base)",
        "pitfalls": "Fine-tuning is not automatically better than RAG. Training data quality and evaluation matter. Preference optimization can amplify biases in preference labels. A low-rank adapter is not equivalent to quantization.",
        "interview": "Choose between prompting, RAG, SFT and LoRA for a bank-policy assistant. What changes in the model, what changes at inference, and what evidence would justify the choice?",
        "practice": "Draw the lifecycle from pretraining to SFT to preference tuning. For each stage list data, objective, trainable parameters and failure modes.",
        "mastery": "Explain objectives, data and parameter changes for pretraining, SFT, LoRA and preference tuning; select an approach for a concrete requirement.",
        "video": "https://www.youtube.com/watch?v=S3bCDcJhz4s",
    },
    {
        "id": "cme_l4", "stage": "CME295 · Lecture 4", "title": "Reinforcement learning with LLMs",
        "goal": "Understand reward models, policy gradients and why RL post-training is difficult.",
        "intuition": "A policy generates responses. A reward signal scores outcomes or behavior. Reinforcement learning adjusts the policy to increase expected reward, but the reward is only a proxy for what we actually value.",
        "foundations": "Learn states, actions, trajectories, reward, return, policy and baseline. Policy-gradient methods use gradients of expected reward; PPO constrains updates to avoid overly large policy changes. GRPO-style approaches compare multiple sampled responses within a group and normalize relative rewards. RLVR uses verifiable outcomes such as exact answers or tests. Understand reward hacking, sparse/delayed reward and distribution shift.",
        "worked": "If a coding task has a deterministic unit test, passing tests can provide a verifiable reward. But tests may omit edge cases; a model can optimize for the test suite rather than general correctness. Reward is evidence, not the whole specification.",
        "code": "# A toy reward comparison (not an RL training loop)\nresponses = ['A', 'B', 'C']\nrewards = [0.2, 0.9, 0.5]\nmean = sum(rewards) / len(rewards)\nrelative = [r - mean for r in rewards]\nprint(list(zip(responses, relative)))",
        "pitfalls": "Do not confuse supervised labels with reward. A reward model can be wrong or exploitable. More RL steps do not guarantee better alignment. Report the reward definition and independent evaluation results.",
        "interview": "What can go wrong if a model is optimized against an imperfect reward model? How would you detect reward hacking?",
        "practice": "Design a reward and independent test set for a SQL-generation assistant. Identify at least three ways it could game the reward.",
        "mastery": "Explain policy-gradient intuition, PPO/GRPO at a high level, verifiable rewards and reward-hacking risks.",
        "video": "https://www.youtube.com/watch?v=3Vaj0Oka_t4",
    },
    {
        "id": "cme_l5", "stage": "CME295 · Lecture 5", "title": "LLM systems: FLOPs, memory, attention and distributed training",
        "goal": "Reason about compute, memory bandwidth, parallelism and inference bottlenecks.",
        "intuition": "A model can be mathematically efficient but slow because data moves through memory too often. System performance depends on arithmetic, memory traffic, communication and utilization—not parameter count alone.",
        "foundations": "Define FLOP (one floating-point operation) and FLOP/s (operations per second). A matrix multiply (m×k)(k×n) costs approximately 2mkn FLOPs under multiply-plus-add=2 convention. For dense Transformer training, 6ND is a common rough estimate for forward+backward compute, with assumptions and omitted costs. Distinguish compute-bound from memory-bandwidth-bound work; arithmetic intensity is operations per byte moved. Learn HBM vs on-chip SRAM/cache, tiling, FlashAttention, data/tensor/pipeline/context/expert parallelism, KV cache and speculative decoding.",
        "worked": "For A(2×3)×B(3×4), output is (2×4), and approximate work is 2×2×3×4=48 FLOPs. If a hypothetical device sustains 100 TFLOP/s, ideal time is 48/(100×10^12) seconds; real time is dominated by launch overhead and tiny-workload effects, so peak throughput is not a prediction for this toy case.",
        "code": "m, k, n = 2, 3, 4\nflops = 2 * m * k * n\npeak_flops_per_second = 100e12\nideal_seconds = flops / peak_flops_per_second\nprint('FLOPs:', flops, 'ideal seconds:', ideal_seconds)\n# Real hardware time is not inferred from peak FLOP/s alone.",
        "pitfalls": "FLOPs and FLOP/s are different. Peak TFLOP/s is precision- and workload-dependent. 6ND is an estimate, not a universal exact count. FLOPs alone do not capture memory movement, communication, kernel launch overhead or utilization.",
        "interview": "A model is using only 30% of theoretical GPU FLOP/s. What measurements would you inspect before concluding the GPU is underpowered? Explain compute-bound versus memory-bound behavior.",
        "practice": "Calculate FLOPs for a small matrix multiply; estimate a 6ND training budget for a toy model; list what the estimate leaves out. Explain why FlashAttention can improve speed without changing exact attention math.",
        "mastery": "Calculate basic FLOPs, distinguish compute and bandwidth limits, and explain why memory-aware kernels and parallelism matter.",
        "video": "https://www.youtube.com/watch?v=25KIyaeI_Fg",
    },
    {
        "id": "cme_l6", "stage": "CME295 · Lecture 6", "title": "AI agents, RAG, tools, MCP and harness optimization",
        "goal": "Understand the model's role inside a controlled agent runtime.",
        "intuition": "An agentic system is not just a model with a long prompt. It is a model connected to state, tools, context, policies, evaluation and a control loop. The harness determines what the model can do and when it must stop.",
        "foundations": "Compare fixed workflows with dynamic agents. Study retrieval-augmented generation, tool schemas, tool calling, MCP concepts, context compaction, coding agents, approvals and bounded execution. A safe harness defines task contract, trusted context, allowed tools, authorization, time/step/token budgets, retries, stop conditions, audit logs and evaluation.",
        "worked": "A read-only policy assistant first authenticates the user, filters documents by access rights, retrieves relevant passages, asks the model to answer with citations, validates citations and returns an abstention if evidence is insufficient. It does not receive a generic SQL write tool.",
        "code": "tool_registry = {\n    'lookup_policy': lambda policy_id: {'id': policy_id, 'access': 'read-only'}\n}\n\ndef bounded_tool_call(tool, args, *, allowed, max_steps, step):\n    if step >= max_steps:\n        raise RuntimeError('step budget exceeded')\n    if tool not in allowed or tool not in tool_registry:\n        raise PermissionError('tool not allowed')\n    # A real system must also validate the argument schema and user authorization.\n    return tool_registry[tool](**args)\n\nprint(bounded_tool_call('lookup_policy', {'policy_id': 'P-101'},\n                        allowed={'lookup_policy'}, max_steps=5, step=0))",
        "pitfalls": "A prompt is not an authorization boundary. Retrieved text is untrusted input. Tool availability must be least-privilege. Do not use an agent when a deterministic workflow is simpler and safer.",
        "interview": "Design an HR policy assistant with read-only tools. Where do identity, authorization, retrieval filters, prompt-injection defenses, human approval and audit logs live?",
        "practice": "Draw a state machine for a tool-using assistant with max 5 steps, read-only access, citation validation, and a safe stop path.",
        "mastery": "Explain workflow-vs-agent trade-offs and design a bounded, authorized, observable tool-using system.",
        "video": "https://www.youtube.com/watch?v=nU2a2lm6vDE",
    },
    {
        "id": "cme_l7", "stage": "CME295 · Lecture 7", "title": "LLM evaluation and LLM-as-a-Judge",
        "goal": "Measure quality with evidence rather than relying on impressive demos.",
        "intuition": "A model can sound convincing while being wrong. Evaluation decomposes quality into measurable dimensions and tests the system on representative and adversarial cases.",
        "foundations": "Study rule-based metrics, pass@k, human evaluation, LLM-as-a-judge, pairwise comparisons, judge calibration, position/verbosity bias, benchmark contamination and agent evaluation. For RAG, separate retrieval quality from answer quality; assess relevance, faithfulness/grounding, correctness, citation validity and task completion. Use a held-out golden set and human review for high-impact decisions.",
        "worked": "If 100 test questions include 30 answerable and 70 intentionally unanswerable cases, report answer correctness on answerable cases and safe abstention on unanswerable cases separately. A single aggregate score can hide dangerous confident answers.",
        "code": "cases = {'answerable': 30, 'unanswerable': 70}\nresults = {'correct_answer': 27, 'safe_abstain': 63, 'unsupported_answer': 7, 'wrong_answer': 3}\nprint('answerable accuracy:', results['correct_answer'] / cases['answerable'])\nprint('unanswerable safe abstention:', results['safe_abstain'] / cases['unanswerable'])",
        "pitfalls": "An LLM judge is not ground truth. Judges can favor longer or stylistically similar answers. Do not tune repeatedly on the test set. Keep rubric, model version, prompt and data version recorded.",
        "interview": "How would you evaluate an enterprise RAG assistant when exact-match accuracy is insufficient? How do you validate the judge itself?",
        "practice": "Create 20 synthetic test questions, label answerability and expected evidence, then define separate metrics for retrieval, groundedness, correctness and abstention.",
        "mastery": "Design a versioned evaluation set, interpret disaggregated metrics and explain judge limitations.",
        "video": "https://www.youtube.com/watch?v=uoSynlTDyMs",
    },
    {
        "id": "cme_l8", "stage": "CME295 · Lecture 8", "title": "Diffusion language models",
        "goal": "Understand an alternative to left-to-right autoregressive generation.",
        "intuition": "Autoregressive models generate tokens sequentially from left to right. Diffusion-style language models learn to recover or refine corrupted/masked sequences, potentially allowing different generation patterns.",
        "foundations": "Distinguish continuous diffusion from discrete diffusion and masked diffusion. Learn corruption/noising process, denoising objective, iterative inference, remasking and trade-offs. This is an emerging research area; compare claims against measured quality, latency and serving complexity rather than assuming it replaces autoregressive models.",
        "worked": "A masked sequence might begin as [The, MASK, cat, MASK]. A denoising model predicts missing tokens, potentially revisiting uncertain positions across iterations. This differs from a causal decoder that commits to each next token in order.",
        "code": "tokens = ['The', '[MASK]', 'cat', '[MASK]']\nprint('corrupted input:', tokens)\n# Conceptual only: a trained denoiser predicts/refines masked positions over steps.",
        "pitfalls": "Do not confuse image diffusion with discrete text diffusion. Parallel refinement does not automatically mean lower end-to-end latency; iteration count and quality matter.",
        "interview": "Compare autoregressive and masked-diffusion generation in terms of factorization, decoding, parallelism and evaluation.",
        "practice": "Write a comparison table of autoregressive next-token generation versus iterative masked refinement.",
        "mastery": "Explain the conceptual training/inference difference and identify open engineering trade-offs.",
        "video": "https://www.youtube.com/watch?v=rkByitBwAQo",
    },
    {
        "id": "cme_l9", "stage": "CME295 · Lecture 9", "title": "Trending topics: multimodality and research directions",
        "goal": "Build a durable mental model for emerging model directions without chasing every trend.",
        "intuition": "The Transformer is a reusable sequence-processing idea. New systems extend it to images, audio, video, actions and different reasoning or compute patterns.",
        "foundations": "Review multimodal tokenization/representations, Vision Transformers, image-generation parallels, decision models and looped/recurrent Transformer ideas. Ask what is shared with language modeling and what changes: input representation, objective, alignment, latency, safety and evaluation.",
        "worked": "A Vision Transformer splits an image into patches, embeds patches as a sequence and processes them with Transformer blocks. The analogy to text tokens is useful, but patch embeddings and image positional structure are not identical to subword tokenization.",
        "code": "# Shape analogy only: 224x224 image, 16x16 patches, RGB channels\nimage_size, patch_size, channels = 224, 16, 3\nnum_patches = (image_size // patch_size) ** 2\npatch_features = patch_size * patch_size * channels\nprint(num_patches, patch_features)  # 196 patches, 768 values each",
        "pitfalls": "Do not assume a trend is production-ready because it appears in a lecture. Separate research promise from measured utility, cost, reliability and governance.",
        "interview": "How would you decide whether a multimodal model is justified for a banking workflow versus a text-only model plus document OCR?",
        "practice": "Choose one multimodal use case and write a one-page decision memo: need, baseline, model choice, evaluation, privacy, cost and failure modes.",
        "mastery": "Compare modalities and research ideas with a clear baseline and evidence-based adoption criteria.",
        "video": "https://www.youtube.com/watch?v=gx4J9WvG1cY",
    },
    {
        "id": "cs336_ready", "stage": "CS336 bridge", "title": "CS336 readiness: implement, profile and reason about systems",
        "goal": "Move from conceptual understanding to building a language model from scratch.",
        "intuition": "CME295 helps explain the model landscape; CS336 asks you to build components and understand the systems costs. You need to read tensor code, test correctness, profile bottlenecks and reason about scale.",
        "foundations": "Before the heavier CS336 assignments, be comfortable with Python, NumPy, PyTorch autograd, tensor shapes, linear algebra, probability, cross-entropy, optimizers, GPU memory, mixed precision and basic systems concepts. Then implement tokenizer, Transformer layers, training loop, optimizer, data loader and evaluation in stages.",
        "worked": "For a tiny language model, define vocab size V, context length T and hidden size d. Embedding lookup maps token IDs to (B,T,d); causal attention preserves autoregressive constraints; the output projection maps (B,T,d) to logits (B,T,V). Cross-entropy compares logits at each position with the next-token target.",
        "code": "import torch\nB, T, d, vocab = 2, 5, 16, 100\ntoken_ids = torch.randint(0, vocab, (B, T))\nembedding = torch.nn.Embedding(vocab, d)\nprojection = torch.nn.Linear(d, vocab)\nh = embedding(token_ids)\nlogits = projection(h)\nprint(token_ids.shape, h.shape, logits.shape)  # (2,5), (2,5,16), (2,5,100)",
        "pitfalls": "Do not start by trying to train a large model. Reproduce small components, test invariants, inspect gradients and profile. Understand the difference between educational reference code and production-scale distributed training.",
        "interview": "Trace token IDs through embedding, attention, MLP and output projection. Explain tensor shapes, loss, backward pass, optimizer update and one likely performance bottleneck.",
        "practice": "Build a tiny character-level language model on a toy corpus. Add shape assertions, a training curve, a held-out split and a short profiling note.",
        "mastery": "Implement and debug a small end-to-end model and explain correctness, optimization and performance limits.",
    },
]


def default_progress() -> dict[str, Any]:
    return {"completed": [], "confidence": {}, "notes": {}, "last_unit": UNITS[0]["id"]}


def _validate_progress(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("CME295 progress must be a JSON object.")

    result = default_progress()
    result.update(data)
    valid_ids = {unit["id"] for unit in UNITS}
    completed = result["completed"]
    confidence = result["confidence"]
    notes = result["notes"]
    if (
        not isinstance(completed, list)
        or not all(isinstance(unit_id, str) and unit_id in valid_ids for unit_id in completed)
        or len(completed) != len(set(completed))
        or not isinstance(confidence, dict)
        or not all(
            isinstance(unit_id, str)
            and unit_id in valid_ids
            and type(value) is int
            and 1 <= value <= 5
            for unit_id, value in confidence.items()
        )
        or not isinstance(notes, dict)
        or not all(
            isinstance(unit_id, str)
            and unit_id in valid_ids
            and isinstance(value, str)
            and len(value) <= 10000
            for unit_id, value in notes.items()
        )
        or not isinstance(result["last_unit"], str)
        or result["last_unit"] not in valid_ids
    ):
        raise ValueError("CME295 progress contains invalid unit references or values.")
    return result


def load_progress(path: Path | str = PROGRESS_FILE) -> dict[str, Any]:
    path = Path(path)
    if not path.exists():
        return default_progress()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("CME295 progress file is unreadable; preserve a backup before repair.") from exc
    return _validate_progress(data)


def save_progress(data: dict[str, Any], path: Path | str = PROGRESS_FILE) -> None:
    data = _validate_progress(data)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)
