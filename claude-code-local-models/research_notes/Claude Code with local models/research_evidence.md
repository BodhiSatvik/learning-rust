# Research evidence: cost/quality trade-offs of pairing small (local) models with frontier models (local-remote collaboration, cascades, routers, context compression, planner/executor pairs, verification)

Notes date: 2026-12-07. Source labels: [peer-reviewed] = conference/journal paper; [preprint] = arXiv only; [lab blog] / [vendor] = company or lab post; [practitioner, low-weight] = single-author blog or social post; [excerpt only] = number taken from a search-result excerpt of the paper, not checked in the fetched text. "Inferred" marks conclusions with no direct source. Model names in 2026 papers (e.g., "Claude Opus 5", "GPT-5.6 Sol", "Qwen 3.8 27B", "Opus 5.5 / Haiku 5.5") are as the papers state them.

Reader context used in the transfer notes: frontier agent = Claude Code (mostly Sonnet, ~$120/month); local = Ollama, ~20-30B model, Apple M4 Pro with 48 GB; all local data must stay on the machine; work is Go, Terraform, Kubernetes/Argo CD, GitHub Actions CI logs, customer-facing Markdown docs, and Slack-thread ticket triage; an existing plugin hook blocks large file reads, sends file plus one question to the local model (short cited answer), and can write boilerplate from a reference file.

## 1. Minions / MinionS (Hazy Research, Stanford, 2025): protocols, results, failures, follow-ups, Ollama write-up, code/MCP

### Takeaway
MinionS is the best-measured local-remote protocol: with GPT-4o as the remote model and Llama-3.1-8B local, it kept 97.9% of remote-only accuracy at 5.7x lower remote cost on long-document QA (finance, medical, science papers). The naive "chat" protocol (Minion) was 30.4x cheaper but kept only 87%. The gain comes from the remote model breaking work into short, single-step extraction jobs over small chunks, because small models failed at multi-step instructions and long contexts. Minions never evaluated code, and Hazy's own May 2026 retrospective says "coding tasks still favor the cloud".

### Cited Findings
Paper, protocols, headline numbers
- Narayan et al., "Minions: Cost-efficient Collaboration Between On-device and Cloud Language Models", arXiv 2502.15964, v1 21 Feb 2025 (only version listed); published at ICML 2025 (PMLR vol. 267) [peer-reviewed] — [arXiv](https://arxiv.org/abs/2502.15964); [PMLR](https://proceedings.mlr.press/v267/narayan25a.html)
- Minion (naive protocol: the remote model and one local model chat freely) cuts remote costs 30.4x but "recovers only 87%" of frontier-model performance. MinionS (the remote model splits the task into subtasks over shorter chunks, the local model runs them in parallel, and the remote model aggregates) cuts costs 5.7x on average and recovers 97.9% — [arXiv abstract](https://arxiv.org/abs/2502.15964)
- Per-protocol cost reduction for Minion: 38.13x (FinanceBench), 31.3x (LongHealth), 20.9x (QASPER). With an 8B local model, Minion trails remote-only by 9.4 accuracy points on average — [arXiv HTML v1](https://arxiv.org/html/2502.15964v1)
- Table 1 (macro accuracy, $ per query; remote model GPT-4o): remote-only 0.724 ($0.233); MinionS + Llama-8B 0.709 ($0.042); MinionS + Llama-3B 0.662 ($0.052); MinionS + Qwen-3B 0.676 ($0.039); Minion + Llama-8B 0.630 ($0.008); Minion + Llama-3B 0.518 ($0.010); Minion + Qwen-3B 0.236 ($0.028). Local-only: Llama-8B 0.444, Llama-3B 0.213, Qwen-3B 0.140, Llama-1B 0.038 — [arXiv HTML v1](https://arxiv.org/html/2502.15964v1)
- Per dataset, MinionS + Llama-8B vs remote-only: FinanceBench 0.804 vs 0.826; LongHealth 0.740 vs 0.748; QASPER 0.582 vs 0.598. Datasets: FinanceBench (numerical-reasoning subset, 64 samples, ~142.9K tokens average context), LongHealth (400 problems, ~120.1K tokens, with 10 other patients' records added as distractors), QASPER (500 problems, with 10 other papers added) — [arXiv HTML v1](https://arxiv.org/html/2502.15964v1)
- Internal discrepancy: the text says the 3B local model keeps 93.4% of performance at 16.6% of cloud cost, but Table 1 implies ~91.4% at ~22% of cost. The text also mentions a "33B parameter model scale" and an "11B scale" although only 1B/3B/8B models were tested. Treat the 3B and scale claims with caution — [arXiv HTML v1](https://arxiv.org/html/2502.15964v1)
- The Hazy Research blog (24 Feb 2025) reports that local models below 3B parameters were not effective in these protocols [excerpt only] — [Hazy blog](https://hazyresearch.stanford.edu/blog/2025-02-24-minions)

Documented failure modes and cost/quality knobs
- Small local models struggle with (a) multi-step instructions: splitting sub-parts into separate requests gave a 56-point improvement; (b) long contexts: going from <1K to >65K tokens of context "can decrease performance by 13%" on a simple extraction instruction. The authors conclude smaller LMs "are currently better equipped to answer simple queries on shorter contexts" — [arXiv HTML v1](https://arxiv.org/html/2502.15964v1)
- Knobs (MinionS): tasks per round 1→16 gives up to +14 points but doubles remote prefill cost, and performance drops above 16. Samples per task 1→32 gives ~+7.4 points at 5x remote prefill, dropping above 16. Chunk size 100→5 pages gives +11.7 points at 2.41x remote prefill. Minion rounds 1→5 give +8.5 points (~$0.006 per query per extra round for ~4.2 points) — [arXiv HTML v1](https://arxiv.org/html/2502.15964v1)
- Local compute is treated as free, so the reported costs exclude hardware and energy. Latency can be "at most 4.75x" slower than remote-only in the appendix example (Llama-8B on a single consumer GPU, Llama-405B on 8xH100). A full latency study is left to future work. The authors "do not address privacy concerns" — [arXiv HTML v1](https://arxiv.org/html/2502.15964v1)
- On BooookScore-style long-document summarization, MinionS reached near-parity with GPT-4o-only (judged by claude-3.5-sonnet; qualitative) with 9.3x token efficiency (11,500 vs 108,185 tokens). On FinanceBench, RAG "may overlook nuanced financial signals across sections" — [arXiv HTML v1](https://arxiv.org/html/2502.15964v1)
- Code: the remote model writes Python to orchestrate the decomposition, but the paper has no code-task evaluation — [arXiv HTML v1](https://arxiv.org/html/2502.15964v1)

Ollama write-up, open-source code, MCP
- Ollama blog (25 Feb 2025) restates 30.4x/87% (Minion) and 5.7x/97.9% (MinionS). The example uses `llama3.2` via Ollama and GPT-4o via the OpenAI API with `max_rounds=2`; MinionS gives the local model a Pydantic structured-output schema. There is no limitations section [vendor] — [Ollama blog](https://ollama.com/blog/minions)
- GitHub `HazyResearch/minions`: local backends are Ollama (recommended without NVIDIA/AMD GPUs), Lemonade (AMD), Tokasaurus (NVIDIA), llama-cpp-python (GGUF), MLX-LM, Cartesia-MLX (Apple Silicon only) and Docker Model Runner. Remote providers include Anthropic, OpenAI, Together, OpenRouter, Gemini, Groq, Mistral, DeepSeek and Azure OpenAI. The repo has an `mcp.json` and a "Tools Comparison" app ("MCP tools performance comparison"), but no documented MCP server and no Claude Code integration. It was tested on Mac/Ubuntu with Python 3.10–3.11 and states no minimum local model size — [GitHub](https://github.com/HazyResearch/minions)

Follow-up work
- Secure Minions (blog dated 12 May 2025): the remote side runs in an H100 confidential-computing enclave, so "even root users on the cloud side cannot read plaintext". The repo lists end-to-end encryption, attestation verification, forward secrecy and replay protection — [Hazy retrospective](https://hazyresearch.stanford.edu/blog/2026-05-15-minions-to-openjarvis-retrospective); [Secure Minions post](https://hazyresearch.stanford.edu/blog/2025-05-12-security); [GitHub](https://github.com/HazyResearch/minions)
- Hazy retrospective (15 May 2026): quotes Minion as "87.9%" accuracy at 30.4x lower cost (the paper says 87%; discrepancy). Partners were Ollama (same-day integration), AMD (Ryzen AI via Lemonade) and Docker (MinionS in Compose/Model Runner), with no metrics given. It states that "browser-based agentic tasks and coding tasks still favor the cloud", that open-weight 4B–32B models were "genuinely capable for personal AI workloads" by late 2025, and that they trail frontier models by 6–12 months on most personal-AI tasks [lab blog] — [Hazy retrospective](https://hazyresearch.stanford.edu/blog/2026-05-15-minions-to-openjarvis-retrospective)
- OpenJarvis v1.0 (successor stack): engines are Ollama, vLLM, SGLang and llama.cpp locally plus OpenAI, Anthropic, Gemini, OpenRouter and MiniMax in the cloud. It does per-query routing via a query-complexity analyzer and includes a CodeAct-style coder agent. No measured results are reported and no MCP integration is described [lab blog] — [Hazy retrospective](https://hazyresearch.stanford.edu/blog/2026-05-15-minions-to-openjarvis-retrospective); [GitHub](https://github.com/open-jarvis/OpenJarvis)
- Intelligence per Watt (Saad-Falcon, Narayan, ... Ré; arXiv 2511.07885 v2, 14 Nov 2025; Stanford and Together AI) [preprint]:
  - Coverage: best-of-local routing (local models up to 20B active parameters) answers 88.7% of single-turn chat and reasoning queries; the best single local model, gpt-oss-120b, covers ~71.3%; technical fields such as Architecture & Engineering are ~68%; creative tasks exceed 90%.
  - Hardware: the B200 delivers ~1.40x the intelligence per watt of an Apple M4 Max and 1.6–2.3x the intelligence per joule.
  - Hybrid routing vs. sending everything to Qwen3-235B (simulated): cost savings are 73.8% with an oracle router, 59.0% with a router that is 80% accurate and 44.5% at 60% accuracy; misrouted queries default to the cloud.
  - Internal inconsistencies: 80.7% vs 88.7% local coverage, and 40–65% vs 60–80% savings, in different sections.
  — [arXiv HTML](https://arxiv.org/html/2511.07885v2); [Hazy blog](https://hazyresearch.stanford.edu/blog/2025-11-11-ipw)
- The retrospective reports a best-of-local win rate against frontier models of 23.2% (2023) → 71.3% (2025), and IPW up 5.3x in two years (~3.1x from models, ~1.7x from hardware) — [Hazy retrospective](https://hazyresearch.stanford.edu/blog/2026-05-15-minions-to-openjarvis-retrospective)

### Inferences
- Transfer: the existing hook (whole file plus one question, one answer) is structurally a single-shot Minion call. The paper's evidence says retention rises from ~87% toward ~98% when the remote model (here Claude) issues narrow, single-step questions over small chunks, optionally with several samples, and aggregates the answers. For very large files or CI logs, chunking plus "extract and quote" sub-questions should beat one big question (inferred).
- Transfer: local-only accuracy scaled steeply with size (1B 0.038 → 3B 0.213 → 8B 0.444 macro), so a 20–30B model should sit above the paper's 8B results. However, there is no code, Terraform/YAML or log evidence in Minions, so the gain for these file types is unmeasured (inferred).
- Transfer: Minions counts only remote-token dollars. On a laptop, the real local cost is wall-clock time (up to ~4.75x in the paper's setup, which used a desktop GPU rather than Apple Silicon) and battery, so interactive Claude Code use will feel the latency before the bill (inferred).
- Transfer/privacy: Minions keeps raw documents local and sends only local outputs to the cloud. In the reader's setup, the local leg satisfies "data stays on the machine", but whatever the local model returns to Claude Code still goes to Anthropic. It is less data than a raw file read, but not zero (inferred).
- Superseded: the 3–8B local models used in Feb 2025 are far weaker than 2025–2026 20–30B open models (retrospective, IPW). No newer Minions-style benchmark with ~30B local models or coding tasks was found, so the 97.9% figure should not be assumed for coding (inferred).

### Gaps
- No Minions evaluation on code, repositories, logs or agentic tool use; no published numbers for Minions with Claude as the remote model or with 20–30B local models.
- What `mcp.json` in the Minions repo configures is undocumented; no Claude Code integration was found.
- A search excerpt attributed to the IPW paper said local LMs lag frontier models "by up to 45 percentage points" on agentic, long-horizon and long-document tasks; this was not found in the fetched text, so it is unverified.
- No measurement on an M4 Pro (IPW profiled the M4 Max).

## 2. Cascades and routers (FrugalGPT, RouteLLM, Hybrid LLM, AutoMix, and 2025–2026 agentic/SWE routing): savings and where routing fails

### Takeaway
The 2023–2024 single-turn routers and cascades report 40–98% savings on QA and chat benchmarks. 2026 studies show three problems:
- **Accuracy:** routers plateau 10–30 pp below an oracle and pick the wrong model 5.3–12.1x more often on hard queries.
- **Heuristics:** they lean on category cues, for example sending all coding queries to the strongest model.
- **Agentic coding:** a small-first cascade saved only 16.4% of GPU-hours on SWE-bench Verified while lengthening wall time by 57–103%. Efficient→capable hand-offs rarely save money.

The best-supported savings for coding agents come from capable→efficient hand-offs after a validated artifact exists (−42.9% to −84.5% cost) and from a small "scout" model writing a verified hand-off (same solve count at ~1/5 the cost per solve).

### Cited Findings
Classic routers and cascades (2023–2024; single-turn; superseded for agentic use by the 2026 work below)
- FrugalGPT (Chen, Zaharia, Zou; arXiv May 2023): can match the best individual LLM (GPT-4) "with up to 98% cost reduction or improve the accuracy over GPT-4 by 4% with the same cost" — [arXiv](https://arxiv.org/abs/2305.05176)
- Hybrid LLM (Ding et al.; ICLR 2024; arXiv 22 Apr 2024) [peer-reviewed]: routes on predicted query difficulty to a small (edge) or large (cloud) model, giving "up to 40% fewer calls to the large model, with no drop in response quality". The models are not named in the abstract — [arXiv](https://arxiv.org/abs/2404.14618)
- AutoMix (NeurIPS 2024) [peer-reviewed]: the small model's few-shot self-verification decides escalation, and because self-verification "can be noisy" a POMDP router is added. Across 5 models and 5 datasets it reduces "computational cost by over 50% for comparable performance". The AutoMix paper reports that FrugalGPT and Hybrid LLM underperform it in almost all scenarios — [arXiv](https://arxiv.org/abs/2310.12963)
- RouteLLM (LMSYS blog, 1 Jul 2024):
  - Savings: cost cuts of "over 85% on MT Bench, 45% on MMLU, and 35% on GSM8K" vs GPT-4-only, at 95% of GPT-4 performance (strong GPT-4 Turbo, weak Mixtral 8x7B). On MT Bench the matrix-factorization router needs 26% GPT-4 calls (14% with LLM-judge augmentation).
  - Failure case: routers trained only on Arena data were near random on MMLU (out of distribution) until ~1,500 MMLU samples (<2% of training data) were added.
  - It claims >40% cheaper than Martian/Unify at matched performance. Coding was not evaluated.
  — [LMSYS blog](https://lmsys.org/blog/2024-07-01-routellm/)

Where routers fail (2025–2026)
- "The Routing Plateau" (arXiv 2606.07587; 27 May 2026, v2 28 Sep 2026) [preprint]:
  - Scope: 21 routers (including kNN, HybridLLM, IRT-Router, RouterDC, EmbedLLM) on RouterBench, Nine-by-30k, EmbedLLM, R2-Bench and CARROT/SPROUT. None is coding-specific.
  - Accuracy: the best configurations are 10.6–29.4 pp below the oracle. "The rate of selecting an incorrect model is 5.3–12.1 times as high on hard queries as on easy ones", and hard queries account for 53.3–80.7% of the oracle gap.
  - Fixes tried: more data, larger encoders and fine-tuning add only +1.24 pp on average. The authors point to the root cause, that routers predict correctness before seeing any model output, and suggest "partial output trajectories" as the remedy.
  — [arXiv HTML](https://arxiv.org/html/2606.07587)
- "How Robust Are Router-LLMs?" (Kassem, Schölkopf, Jin; arXiv 2504.07113, 2025; EACL 2026) [peer-reviewed]: routers make category-driven decisions, and "a BERT-based router directs all math and coding queries to the strongest LLM" even for deliberately simple (LeetCode-easy) items. Routing jailbreak attempts to weaker models is a safety risk; a random baseline is competitive [excerpt only] — [arXiv](https://arxiv.org/abs/2504.07113); [ACL Anthology](https://aclanthology.org/2026.eacl-long.351)
- "When Routing Collapses" (arXiv 2602.03478, Feb 2026): routers increasingly over-use the strongest model as the budget grows, which the authors trace to an objective–decision mismatch [excerpt only] — [arXiv](https://arxiv.org/html/2602.03478v1)
- "Rerouting LLM Routers" (arXiv 2501.01818, Jan 2025): adversarial inputs can push queries to expensive models [excerpt only] — [arXiv](https://arxiv.org/pdf/2501.01818)
- In the IPW simulation, local-vs-cloud routing savings fall from 73.8% (oracle) to 59.0% (80% router accuracy) to 44.5% (60%) — [arXiv HTML](https://arxiv.org/html/2511.07885v2)

Agentic / software-engineering routing, cascades and hand-offs (2025–2026)
- "Reducing Inference Cost of Coding Agents with Timeout Cascades" (Zhou, Sviridov, Ustiugov, Javaid; AMD Singapore / NTU; arXiv 2611.24324, 18 Nov 2026) [preprint]:
  - Setup: 36 open-weight models evaluated on SWE-bench Verified with mini-swe-agent. The cascade runs GLM-4.7-Flash (30B) first and GLM-4.7 (355B) as fallback. It escalates on timeout, empty patch, syntax error or failing tests, and the large model restarts from scratch.
  - Accuracy: large-only resolves 71.2%; the cascade resolves 73.4%, the same as an oracle router.
  - Cost: GPU-hours fall 2,585 → 2,160 (−16.4%) on all tasks (oracle −17.9%) and 821 → 546 (−33.5%) on easy tasks.
  - Small model by difficulty: 62% of easy, 36% of medium and 2% of hard tasks.
  - Latency: mean task time rises from 41.6 min to 65.5 min (30-min timeout) or 84.5 min (120-min timeout).
  - Qwen3.5-35B-A3B scored 61.2%, the best sub-40B result.
  - Limitations: single runs, one model pair and one benchmark; authors call it "less suitable for interactive use".
  — [arXiv abstract](https://arxiv.org/abs/2611.24324); [arXiv HTML](https://arxiv.org/html/2611.24324)
- "Scrouting" / SuperScout (Bhola et al.; arXiv 2608.04804, 5 Aug 2026, v2 18 Nov 2026) [preprint]:
  - Method: a 7B searcher explores the repo and writes a structured hand-off whose reproduction claims are checked in a sandbox (false claims removed). A router then picks one of four frontier "fixers".
  - Result: on the SWE-bench Pro Python slice (266 tasks) it solved 159 vs 158 for the best single model at about one-fifth of the total cost per solve.
  - Ablation: always using the cheapest fixer with the hand-off matched the routed system, so the gain is from the hand-off, not the routing.
  - Caveat: the hand-off helped the three cheaper fixers and slightly hurt the strongest (N=99, directional only).
  - The searcher costs <$0.005 of GPU per task. Routers that read only the issue text lack repository information.
  — [arXiv](https://arxiv.org/abs/2608.04804)
- AgentBaton (Li et al.; HKUST/UIUC per page; arXiv 2610.35959, 25 Oct 2026) [preprint]:
  - Setup: 11 capable/efficient model pairs on Terminal-Bench 2.1 and DeepSWE v1.1.
  - Efficient→capable hand-offs (cheap first) "generally underperform capable-only execution" with little saving. Example: Qwen→GPT-5.6 Sol at 30% progress scored 70.8% vs 68.1%, but cost only ~6% less ($5.00 vs $5.32); Qwen→GLM cost more than GLM alone on Terminal-Bench.
  - Capable→efficient hand-offs: average API cost −65.9%, accuracy up to +8.8 pp; 12 of 22 settings improve or lose <5%.
  - Local-size model: Qwen 3.8 27B (self-hosted, $0.00) scores 29.2% on DeepSWE and 69.7% on Terminal-Bench alone, vs 60.2–73.5% and 82.2–87.6% for the API models. Capable→Qwen-27B hand-offs give relative accuracy changes of −1.2% to −11.6% on DeepSWE at −72.9% to −84.5% cost, and −6.5% to +3.9% on Terminal-Bench at −50.0% to −73.5% cost. For example, Claude Opus 5→Qwen 27B: DeepSWE 61.9% (−8.0%) at $2.61 (−73.7%); Terminal-Bench 87.6% (+3.9%) at $1.13 (−60.1%).
  - Timing: hand-offs work once the capable model has produced a substantive artifact, received task-relevant feedback and left localized work. "Investigation, a plan, or an unexecuted code sketch alone is insufficient." Detected hand-off points sit at 26.6–41.1% of the trajectory (DeepSWE) and 55.6–68.9% (Terminal-Bench).
  - Failures: a too-early hand-off failed because the small model lacked understanding (Raman-fitting case). Prompt-only self-hand-off barely happens: Kimi K3 never handed off and GLM-5.3 did on 6 of 113 tasks. A query-level router collapsed to capable-only. A fixed-turn hand-off lost accuracy (54.9% vs 58.4%).
  - Context transfer: either "in-context" (full history) or "logfile" (history written to .jsonl that the receiver greps). Logfile matched or beat in-context for efficient→capable hand-offs.
  — [arXiv abstract](https://arxiv.org/abs/2610.35959); [arXiv HTML](https://arxiv.org/html/2610.35959)
- SWE-Protégé (Kon et al.; arXiv 2602.22124, 25 Feb 2026) [preprint]: Qwen2.5-Coder-7B stays the decision-maker and learns to ask a strong expert sparingly (~4 calls per task, ~11% of total tokens). It reaches 42.4% Pass@1 on SWE-bench Verified (+25.4% over the prior small-model SOTA). The targeted small-model failure modes are "action looping and low resolution rates" — [arXiv](https://arxiv.org/abs/2602.22124)
- Strong–weak collaboration for repo-level code generation (Gandhi, Naik, Xie, Rose; arXiv 2505.20182, 26 May 2025) [preprint]: the best strategy matches the strong model at 40% lower cost on GitHub issue resolution, and pipeline- and context-based strategies are most efficient. A search excerpt adds that weak-first is optimal at low budgets and strong-first dominates as the budget increases. Models are not named in the abstract — [arXiv](https://arxiv.org/abs/2505.20182)
- "The Coordination Tax and the Heterogeneity Dividend" (Zettl, Gosmar; arXiv 2610.37700, 25 Oct 2026; Claude Opus 5.5 strong / Haiku 5.5 cheap; 135 HumanEval+ClassEval tasks) [preprint]: an oracle per-task choice between the two single calls solves 94.3% of runs at half the strong call's cost per solved task. The savings came from per-task model choice, not from splitting a task across agents (details in Q4) — [arXiv](https://arxiv.org/abs/2610.37700)
- Practitioner/vendor claims [low-weight, unverified]:
  - The escalation rate is the decisive metric; 1–3% escalation "can erase most cascade savings" once worst-case latency and judge miscalibration are counted — [LinkedIn post](https://de.linkedin.com/in/oakile)
  - A semantic-cache + classifier + confidence-gate stack took cost per task from $8.20 to $2.44, with a latency-stacking warning — [DEV post](https://dev.to/neilton_rocha_dev/llm-routing-how-to-cut-ai-infrastructure-costs-by-70-without-losing-quality-3d0m)
  - "40–80% cost cut with <1% quality loss" (vendor, unsourced) — [mittwald docs](https://developer.mittwald.de/docs/v2/platform/aihosting/examples/cascade-routing/)
  - 2,415 agent turns routed across 6 models for $76.77 vs an estimated $1,273 GPT-only (own estimate) — [Substack](https://tylerfolkman.substack.com/p/i-tested-6-ai-models-across-3-providers)
  - "Is Escalation Worth It?" (arXiv 2605.06350): a cascade is not automatically cheaper than calling the top tier directly; one threshold matched GPT-OSS-20B-medium's 91.2% at −17% cost [excerpt only] — [arXiv](https://arxiv.org/pdf/2605.06350)

### Inferences
- Transfer: per-query routing of coding prompts between Claude and the local model based on prompt text is the weakest-supported design. Routers fail most on hard queries, use category heuristics, and need out-of-distribution data. Routing by operation type (large-file read, extraction from logs, boilerplate cloning) with deterministic rules, as the current hook does, avoids the router-accuracy problem (inferred).
- Transfer: local-first then escalate for whole coding tasks (let the 27B model try, fall back to Claude) has poor support. The SWE-bench cascade saved only 16.4% GPU-hours with +57–103% wall time. AgentBaton shows cheap-first hand-offs save little and can cost more because the capable model redoes the work. With ~2% hard-task success for a 30B model, wasted attempts concentrate exactly on the tasks a developer escalates to Claude Code (inferred).
- Transfer: the capable→efficient direction matches the plugin's "write boilerplate from a reference file". AgentBaton's timing evidence suggests delegating only after Claude has produced and validated a reference artifact (e.g., one working Terraform module or K8s manifest, one Go handler that compiles and passes tests), not after a plan alone (inferred).
- Transfer: Scrouting is the closest analog to the read-delegation hook (a small model explores and hands the frontier model a verified, structured summary). Its results suggest the cost win is large but the quality effect depends on the receiver: helpful for cheaper models, slightly negative for the strongest. For Sonnet/Opus the case is mainly cost and context-window relief, not accuracy (inferred).
- Transfer: AgentBaton's "logfile" transfer, where the receiving model greps a file instead of getting the history inline, maps onto writing local-model output to a file that Claude can grep or read by line range (inferred).

### Gaps
- No routing study targets Claude Code-style interactive sessions or IaC/DevOps tasks (Terraform, K8s, CI logs).
- The Routing Plateau's coding-domain breakdown was not visible; Hybrid LLM's model names are not in its abstract; the EACL router-fragility numbers come from excerpts only.
- Timeout cascades used one model pair and single runs; Scrouting's per-fixer effects are directional (N=99); AgentBaton has no cache-cost analysis.
- No production (company engineering blog) routing or cascade results with rigorous methodology were found; the production-style numbers above are practitioner or vendor claims.

## 3. Context reduction by small models for agents (LLMLingua family, observation masking vs summarization, summarizing tool outputs or files before the frontier model sees them)

### Takeaway
For coding agents, the evidence favors query-conditioned extractive reduction (keep verbatim lines) and simple observation masking over abstractive LLM summaries:
- **Extractive skimming:** a 0.6B skimmer cut Claude Sonnet 4.5's tokens 23.1% and raised SWE-bench Verified resolution 70.6% → 72.0%.
- **Abstractive summaries:** an LLM-summarize baseline dropped success from 62% to 56%, and LLMLingua-2 to 54%.
- **Masking vs summarizing:** JetBrains found plain masking matches LLM summarization at roughly 50% cost reduction, and summaries lengthened trajectories by 13–15%.
- **Trajectory pruning:** cheaper-LLM pruning works (−21% to −36% total cost) only if the pruning model is good enough; a weak one lost 5 points.
- **Prose compressors:** LLMLingua-style token compressors break code.

### Cited Findings
Prose prompt compressors (2023–2024; superseded for code by the code-specific work below)
- LLMLingua (EMNLP 2023): "up to 20x compression with minimal performance loss" using GPT-2-small or LLaMA-7B as the compressor. LongLLMLingua (ACL 2024): improves RAG performance "by up to 21.4% using only 1/4 of the tokens". LLMLingua-2 (ACL 2024 Findings): a BERT-level encoder (XLM-RoBERTa-large / mBERT) distilled from GPT-4 labels, 3x–6x faster than LLMLingua. The README's latest news item is Dec 2024 — [GitHub README](https://github.com/microsoft/LLMLingua)

Code-specific compression
- LongCodeZip (arXiv 2510.00446, Oct 2025; ASE 2025) [peer-reviewed]: up to 5.6x compression without degrading code completion, summarization or QA. General text compressors like LLMLingua "often break code structure". On RepoQA, one LLMLingua row averages 2.5 at 3.6x vs 38.3 uncompressed, and another 8.7 at 4.1x vs 86.0 (column headers garbled in the extraction) — [arXiv](https://arxiv.org/abs/2510.00446); [arXiv HTML](https://arxiv.org/html/2510.00446v1)
- SWE-Pruner (Wang et al.; arXiv 2601.16746, 23 Jan 2026, v4 7 May 2026) [preprint]:
  - Token profile: with Claude Sonnet 4.5 in mini-SWE-agent on SWE-bench Verified, read operations (cat, grep, head) are 76.1% of tokens (execute 12.1%, edit 11.8%); with GLM-4.6, 67.5%.
  - Design: the agent passes a goal hint (`context_focus_question`) on file tools; a 0.6B skimmer (Qwen3-Reranker-0.6B backbone) keeps lines scoring >0.5; with no hint the output is unpruned.
  - Sonnet 4.5 results: tokens −23.1% (0.911M → 0.701M), rounds 51.0 → 41.7, solved 353 → 360 (70.6% → 72.0%). GLM-4.6: tokens −38.3%, rounds 49.3 → 36.6, 55.4% → 56.6%.
  - Baselines on a 50-task subset: vanilla agent 62% at 0.972M tokens; SWE-Pruner 64% at 0.670M; LLM Summarize 56%; LLMLingua-2 54%; LongCodeZip 54%; RAG 50%.
  - On SWE-QA, token reductions were ~9–54%, but rounds sometimes rose: by ~29–41% for GLM-4.6 on some repositories (the fetched extraction also says "up to ~37%"), as the agent explored more files. One GLM result dropped slightly (8.37 → 8.23). The implementation is Python-focused and adds marginal latency.
  — [arXiv](https://arxiv.org/abs/2601.16746); [arXiv HTML v4](https://arxiv.org/html/2601.16746v4)

Observation masking vs LLM summarization (JetBrains Research)
- "The Complexity Trap" (Lindenbauer, Slinko, Felder, Bogomolov, Zharov; JetBrains Research + TUM; arXiv 2508.21433, v3 27 Oct 2025; workshop "Deep Learning for Code in the Agentic Era"; JetBrains blog Dec 2025) [preprint/workshop]:
  - Setup: SWE-agent on SWE-bench Verified (500), 250-turn limit; masking keeps the last M=10 observations; summary mode summarizes N=21 turns and keeps M=10.
  - Qwen3-Coder-480B: raw 53.4% at $1.29/instance; masking 54.8% at $0.61 (−52.7%); summary 53.8% at $0.64 (−50.4%).
  - Gemini 2.5 Flash: raw 32.8% at $0.41; masking 35.6% at $0.18 (−56.1%); summary 36.0% at $0.24 (−41.5%).
  - Qwen3-32B: raw 17.0% at $1.12; masking 15.0% at $0.55; summary 16.0% at $0.50.
  - Gemini 2.5 Flash (thinking): raw 40.4%; masking 36.4%; summary 31.4% (both drops significant).
  — [arXiv HTML v3](https://arxiv.org/html/2508.21433v3); [JetBrains blog (fetch returned 403)](https://blog.jetbrains.com/research/2025/12/efficient-context-management/)
- Version discrepancy: a search-result summary of the abstract describes masking as improving Qwen3-Coder-480B from "53.8% (raw agent) to 54.8%", but the v3 table gives raw 53.4% and summary 53.8%. Use the v3 table — [arXiv abstract](https://arxiv.org/abs/2508.21433)
- Further results from the same paper:
  - Observations are ~84% of an average SWE-agent turn's tokens.
  - Summary runs were 13–15% longer: Qwen3-Coder-480B +15% vs raw and +13% vs masking; Gemini Flash 52 turns vs 44 (masking) vs 50 (raw). The authors attribute this to summaries acting as a signal to keep going.
  - Summary-generation calls cost 0.65–7.20% of instance cost; with that subtracted, the efficiency gap between summary and masking "largely disappears".
  - Hybrid (v3; SWE-bench Verified-50): +2.6 pp over raw, −7% cost vs masking and −11% vs summary.
  - On OpenHands, M=10 "degraded performance badly" and M=58 was needed.
  - Limitations: software engineering only, fixed triggers, and Qwen pricing not distinguishing cache hits.
  — [arXiv HTML v3](https://arxiv.org/html/2508.21433v3)

Cheaper-LLM trajectory reduction and compaction
- AgentDiet (Xiao, Gao, Peng, Xiong; Peking University + ByteDance; PACMSE/FSE, arXiv v2 15 Mar 2026) [peer-reviewed]:
  - Setup: Trae Agent with Claude 4 Sonnet or Gemini 2.5 Pro as the agent; GPT-5 mini (~12x cheaper than Claude 4 Sonnet) removes "useless, redundant, and expired" content.
  - Savings: input tokens −39.9% to −59.7%; total cost including the reducer −21.1% to −35.9%; reducer overhead ~7–12% of original cost.
  - Pass rates: SWE-bench Verified Claude 64.5 → 66.5, Gemini 50.5 → 52.0; Multi-SWE-bench Flash Claude 40.0 → 39.0, Gemini 21.7 → 22.7.
  - Token profile: the average trajectory is 48.4K tokens, of which tool messages are 30.4K.
  - Failures: Claude 3.5 Haiku as the reducer gave Pass% 60 vs 65 and kept only 14.4% of content; naive deletion gave 58 vs 65 with +14% steps; LLMLingua-2 was worse than the LLM variants; agents ignored an explicit "erase" tool.
  - Limitations: modifying a step "invalidates the KV cache" for later tokens; only Trae Agent was tested.
  - The paper notes that Claude Code and Cursor apply LLM compaction only when the context is full or the user asks.
  — [arXiv HTML v2](https://arxiv.org/html/2509.23586v2)
- CliffCompaction (Nguyen, Cho, Chen, Dettmers; arXiv 2609.26779, 22 Sep 2026) [preprint]: only truncates or drops content and "never rephrases" it. It reduces cost "by up to 50% under a bounded context" and adds >10 pp on Terminal-Bench for less than the cost of two full-context runs — [arXiv](https://arxiv.org/abs/2609.26779)
- TraceLite (arXiv 2610.28612, Oct 2026): no auxiliary LLM calls; 78.25% resolved on SWE-bench Verified with input tokens −33.05% and API cost −21.30% [excerpt only] — [arXiv](https://arxiv.org/pdf/2610.28612)
- CORVUS (arXiv 2607.22711, Jul 2026): 9–50% average input-token reduction on SWE-PolyBench Verified and SWE-bench Pro [excerpt only] — [arXiv](https://arxiv.org/pdf/2607.22711)
- Anthropic context editing (Claude Developer Platform announcement; date not verified, believed late Sep 2025) [vendor]: clearing stale tool calls and results cut token consumption by 84% in a 100-turn web-search eval. In an internal agentic-search eval, context editing alone gave +29% and with the memory tool +39%. Methodology is not public — [Anthropic news](https://www.anthropic.com/news/context-management); [Claude blog](https://claude.com/blog/context-management)

### Inferences
- Transfer (strongest support for the reader's idea): file reads are the dominant token sink for Claude Sonnet 4.5 in a SWE agent (76.1%), and goal-conditioned reduction at read time raised both efficiency and success. That supports targeting large reads with a "file + question" hook (inferred).
- Transfer (main caution): the measured win came from extractive line retention by a trained 0.6B model, while the abstractive "LLM Summarize" baseline lost 6 points. The plugin's "short cited answer" sits closer to the losing baseline unless the answer includes verbatim snippets with line numbers that Claude can then read narrowly. The local model should return file:line ranges and quoted lines, not paraphrase (inferred).
- Transfer: summaries can make agents run longer (+13–15% turns), so the hook should be judged on whole-session cost and turns, not per-read tokens (inferred).
- Transfer: for verbose, low-information outputs (GitHub Actions logs, `terraform plan`, `kubectl describe`), deterministic masking, truncation or grep-first filtering captures most of the savings at zero model cost (JetBrains, CliffCompaction). The local LLM adds value only when relevance can't be found by pattern matching (inferred).
- Transfer: reducer quality matters. A weaker reducer (Claude 3.5 Haiku in AgentDiet) removed too much and cost 5 points, so the 20–30B local model's relevance judgments need a small eval on the reader's own Go/HCL/YAML files before trusting it (inferred).
- Transfer: do not apply prose compressors (LLMLingua/LLMLingua-2) to Go, HCL or YAML; LongCodeZip and SWE-Pruner show they break code (inferred from cited results).
- Magnitude (inferred): benchmark context-reduction methods cut frontier spend by roughly 20–55% (SWE-Pruner −23% tokens; AgentDiet −21% to −36% cost; JetBrains ~−50%; CliffCompaction up to −50%). On ~$120/month of API usage the plausible ceiling is tens of dollars per month. On a flat subscription, the gain shows up as rate-limit and context headroom rather than dollars.

### Gaps
- Which model the SWE-Pruner "LLM Summarize" baseline used is not stated in the fetched text.
- No study evaluates a general 20–30B chat model (vs. trained small rerankers/scouts) as the file-QA or summarization front end for a frontier coding agent, or on Go, Terraform, K8s YAML or CI logs.
- The JetBrains blog itself was not readable (HTTP 403); the figures above come from the arXiv v3 paper.
- No independent check of Anthropic's 84% context-editing figure.

## 4. Planner/executor (architect/editor) model pairs for code outside Aider

### Takeaway
Evidence outside Aider is recent and mixed. Heterogeneous teams can match strong teams more cheaply (AgentCARD: up to 12x lower per-task cost with hybrid API+self-hosted deployment; strong–weak repo-level study: 40% lower cost). But a controlled 2026 study with Claude Opus 5.5/Haiku 5.5 found that planner–coder–reviewer decomposition cost 3.22x a single strong call without solving more tasks, and that cheap roles still left the pipeline costlier and less accurate. A practitioner benchmark found forced delegation from Opus to cheaper executors cut quality by 5–7 points without saving money. Pairing pays when the executor does token-heavy, low-dependency work, or when the hand-off is capable→efficient after a validated artifact exists.

### Cited Findings
- AgentCARD, "Specialize Roles, Mix Deployments" (Jiang et al.; arXiv 2606.20629, 28 May 2026) [preprint]: heterogeneous teams improve accuracy by up to 44% over cost-equivalent homogeneous teams. With hybrid (API + self-hosted) deployment they match the strongest homogeneous team at up to 12x lower per-task cost. The best role assignment depends on the domain: some domains are planner-bottlenecked and others executor-bottlenecked. Coding is not named in the abstract — [arXiv](https://arxiv.org/abs/2606.20629)
- A secondary blog summary claims AgentCARD found the executor reads ~200x more input tokens than the planner emits. This was not found in the abstract, so it is unverified [low-weight] — [Codex blog summary](https://codex.danielvaughan.com/2026/07/05/specialize-roles-mix-deployments-heterogeneous-agent-teams-codex-cli-custom-agents-model-routing-cost-accuracy/)
- Strong–weak repo-level code generation (arXiv 2505.20182, May 2025): the most effective strategy matches the strong model at 40% lower cost; pipeline- and context-based strategies are most efficient — [arXiv](https://arxiv.org/abs/2505.20182)
- "The Coordination Tax and the Heterogeneity Dividend" (Zettl, Gosmar; arXiv 2610.37700, 25 Oct 2026; Claude Opus 5.5 strong / Haiku 5.5 cheap; 135 HumanEval+ClassEval tasks, 2,430 runs, six architectures) [preprint]:
  - All-strong planner–coder–reviewer costs 3.22x and takes 3.24x the time of a single strong call, with no increase in tasks solved.
  - Putting the planner and reviewer on the cheap model cuts cost to 0.39x of the all-strong pipeline (≈1.26x the single strong call, derived) but changes pass@1 by −6.7 points. The pipeline stays "dearer, slower, and less accurate" than the single call.
  - The break-even forecast missed by −19% "because cheap roles inflate token volume". Protocol overhead was negligible (7.2 ms per hand-off).
  - An oracle per-task choice of model solves 94.3% of runs at half the cost per solved task.
  — [arXiv](https://arxiv.org/abs/2610.37700)
- AgentBaton (Oct 2026; see Q2): direction matters. Capable→efficient hand-offs after a substantive artifact plus feedback cut cost −42.9% to −84.5% with mixed accuracy, while "investigation, a plan, or an unexecuted code sketch alone is insufficient" as the point of hand-off — [arXiv HTML](https://arxiv.org/html/2610.35959)
- Reverse pairs (small model in charge):
  - SWE-Protégé: a 7B decision-maker with sparse expert calls (~4 per task, 11% of tokens) reaches 42.4% on SWE-bench Verified — [arXiv](https://arxiv.org/abs/2602.22124)
  - Advisor Models (Asawa, Zhu, O'Neill, Zaharia, Dimakis, Gonzalez; arXiv 2510.02453, 2 Oct 2025, v3 15 May 2026; ICML 2026 per listing): small open-weight "advisors" give per-instance advice to black-box frontier models. Results: Gemini 3 Pro takes 24.6% fewer steps on SWE agent tasks; GPT-5.2 gains +27.4% on RuleArena (Taxes). Advisor size and cost figures are not in the abstract — [arXiv](https://arxiv.org/abs/2510.02453)
  - ToolOrchestra (Su et al., incl. Kautz and Molchanov; arXiv 2511.21689, 26 Nov 2025): an 8B orchestrator scores 37.1% on HLE vs GPT-5's 35.1% at "2.5x" efficiency, and beats GPT-5 on tau2-Bench and FRAMES at ~30% of the cost. No coding benchmarks are in the abstract — [arXiv](https://arxiv.org/abs/2511.21689)
- Practitioner benchmark (AkitaOnRails, 25 Apr 2026; one greenfield Rails 8 app, 0–100 rubric) [practitioner, medium-low weight]:
  - Baseline: solo Opus 4.7 in opencode scored 97 in 18 min (~$1.10–$4; the article's own figures are inconsistent).
  - Opus as planner never delegated voluntarily (0 delegations across 7 variants).
  - Forced delegation: Opus+Sonnet 4.6 scored 92 ($5.77, 25 min); Opus+Haiku 4.5 90 ($3.49); Opus+GLM 5.1 93 (~$0.50 plus subscription, 13 min); Opus+Kimi K2.6 (manual) 97 but slower and pricier. Hidden planner cost was ~$11 across two manual runs.
  - Executor failures: truncated final summaries (Qwen 3.6 Plus, 3 of 9 dispatches); a hallucinated API/DSL (GLM 5.1, fixed by prompts naming the real API); a silent API error where a fallback agent wrote the files (DeepSeek V4 Pro contributed zero lines).
  - The author's conclusion: orchestration helps most when the executor is weak, and under a subscription the marginal-cost argument mostly disappears.
  — [blog](https://akitaonrails.com/en/2026/04/25/llm-benchmarks-vale-a-pena-misturar-2-modelos/)
- PaT (arXiv 2605.07248, May 2026): a formal cost model where a large planner plus small generator can be asymptotically cheaper for sufficiently complex tasks, conditional on the decomposition cost [excerpt only] — [arXiv](https://arxiv.org/pdf/2605.07248)
- Minions is itself a planner/executor pair (the remote model decomposes and writes orchestration code, the local model executes extraction). It is efficient for document QA but untested on code — [arXiv HTML v1](https://arxiv.org/html/2502.15964v1)

### Inferences
- Transfer: with Claude Code as planner and a 20–30B local executor, decomposition overhead (Claude writing the instruction, then reading and checking the result) can exceed the savings. It pays when the executor's job is token-heavy and loosely coupled: reading a big file to answer one question, or cloning a validated reference file with variations. It does not pay for interdependent edits across a Go service or a Terraform stack (inferred from Coordination Tax, AgentCARD and AkitaOnRails).
- Transfer: frontier models rarely delegate on their own, so a hook that forces delegation (as the plugin does) is the right mechanism for read-heavy work. Forcing delegation of coupled coding work degraded quality in the practitioner test (inferred).
- Transfer: the executor failure modes seen (truncation, hallucinated APIs, silent errors masked by fallbacks) argue for the plugin returning explicit error states and never silently substituting content (inferred).
- Transfer: on a Claude subscription (vs. API billing), the dollar case for local executors is weak; the case is context-window and rate-limit relief plus keeping raw data local (inferred, supported by the AkitaOnRails subscription remark).

### Gaps
- No peer-reviewed study of a strong planner with a ~20–30B local executor on SWE-bench-like tasks reporting dollar cost was found (AgentCARD's models and domains were not visible in the abstract).
- Aider's architect/editor results were out of scope and not re-checked here.

## 5. Verification: does a frontier verifier or critic recover small-model quality, and at what cost? LLM-as-judge reliability for code; test-based verification

### Takeaway
For code, execution- or test-based checks are the reliable lever. LLM-as-judge for code correctness stays noisy even with strong judges (significant randomness, sensitivity to which model wrote the code), though LLM judges are more reliable for judging summaries. Hybrid verification beats either kind alone (SWE-bench Verified: ~42–43% each vs 51% combined). Verification compute can be large (10–128x per query) but distills well (a 400M verifier keeps 98.7% of accuracy). Direct evidence of a frontier model reviewing a small model's code and recovering quality, with costs, was not found. The closest evidence is cascades that escalate on test failure, and hand-offs whose claims are sandbox-verified.

### Cited Findings
- CodeJudgeBench (Jiang et al.; arXiv 2507.10535, Jul 2025; ACL 2026) [peer-reviewed]:
  - Scope: 5,352 curated pairs across code generation, repair and unit-test generation; 26 LLM judges.
  - Thinking models significantly outperform non-thinking ones; Qwen3-8B (thinking) beats specially trained judges up to 70B.
  - Reliability: judges show "significant randomness", and judgments shift with which LLM produced the code. All judges score substantially lower than on earlier benchmarks.
  - Prompting: pairwise comparison beats pointwise scoring, and keeping full responses (comments, reasoning) helps.
  — [arXiv](https://arxiv.org/abs/2507.10535); [ACL Anthology](https://aclanthology.org/2026.acl-long.888/)
- "On the Effectiveness of LLM-as-a-judge for Code Generation and Summarization" (arXiv 2507.16587, Jul 2025): GPT-4-turbo "frequently fails" to assess code correctness but is a reliable judge of code-summary quality [excerpt only] — [arXiv](https://arxiv.org/pdf/2507.16587)
- CJ-Eval (arXiv 2408.10718, Aug 2024): GPT-4o and Claude-3.5-Sonnet outperform open models as code judges, but even their best macro-F1 scores were modest [excerpt only] — [arXiv](https://arxiv.org/pdf/2408.10718)
- Large Language Monkeys (Brown, Juravsky, ..., Ré, Mirhoseini; arXiv 2407.21787, Jul 2024, v3 Dec 2024): with DeepSeek-Coder-V2, SWE-bench Lite rises from 15.9% (1 sample) to 56% (250 samples), vs a 43% single-sample SOTA. Domains with automatic verifiers turn coverage into accuracy; without them, "majority voting and reward models plateau beyond several hundred samples" — [arXiv](https://arxiv.org/abs/2407.21787)
- Weaver (Saad-Falcon et al., Stanford; arXiv 2506.18203, Jun 2025; NeurIPS 2025) [peer-reviewed]:
  - A Llama 3.3 70B generator with combined weak verifiers averages 87.7% vs GPT-4o's 69.0% (o3-mini level; reasoning and math tasks), +13.5% over majority voting.
  - Verification can require ~10x–128x inference compute per query.
  - A distilled 400M cross-encoder keeps 98.7% of Weaver's accuracy while cutting verification compute by up to 99.97%.
  — [arXiv](https://arxiv.org/abs/2506.18203); [NeurIPS poster](https://neurips.cc/virtual/2025/loc/san-diego/poster/117007)
- R2E-Gym (Jain et al.; arXiv 2504.07164, Apr 2025; COLM 2025) [peer-reviewed]: a 32B agent scores 34.4% pass@1 on SWE-bench Verified. Execution-based verifiers have "low distinguishability", and execution-free (LLM) verifiers are biased toward stylistic features. Each alone plateaus at ~42–43%; the hybrid reaches 51% — [arXiv](https://arxiv.org/abs/2504.07164v1); [GitHub](https://github.com/ServiceNow/R2E-Gym)
- AutoMix: small-model self-verification is "noisy" and needs a learned (POMDP) router on top — [arXiv](https://arxiv.org/abs/2310.12963)
- Timeout cascades: escalating on mechanical signals (timeout, empty patch, syntax error, failed tests) reached 73.4% vs large-only 71.2% — [arXiv HTML](https://arxiv.org/html/2611.24324)
- Scrouting: the 7B scout's reproduction claims are executed in a sandbox and false claims removed before the frontier fixer sees them; that verified hand-off is what made the cheapest fixer competitive — [arXiv](https://arxiv.org/abs/2608.04804)
- In Minions, more remote verification and aggregation costs remote tokens: e.g., 1→32 samples per task gives +7.4 points at 5x remote prefill — [arXiv HTML v1](https://arxiv.org/html/2502.15964v1)

### Inferences
- Transfer: for local-model boilerplate (Go files, Terraform modules, K8s/Argo CD manifests, GitHub Actions workflows), the first verifier should be deterministic and free: compile, vet, test, schema and lint validators, `terraform validate`, and similar. Claude reviewing the diff comes second. Claude judging correctness by reading alone is the least reliable and spends frontier tokens (inferred from CodeJudgeBench, R2E-Gym, Large Language Monkeys and timeout cascades).
- Transfer: for file-QA answers, a mechanical citation check (the quoted lines exist at the cited file:line) is a cheap analog of Scrouting's sandbox check and catches fabricated citations before Claude sees them (inferred).
- Transfer: having Claude judge a local model's summary is better supported than having it judge code correctness by reading (inferred from the Jul 2025 study excerpt).
- Transfer: if Claude has to re-read the whole file to verify the local answer, the savings vanish. Verification should be narrow (cited ranges only) or deterministic (inferred).

### Gaps
- No study measured "small model drafts code, frontier model critiques/fixes" vs "frontier model writes it" on coding tasks with cost accounting.
- Per-model judge accuracies from CodeJudgeBench were not extracted; the 2507.16587 and CJ-Eval findings are from excerpts.

## 6. Cross-reference: prompt-caching economics and how much agent cost is re-reading context vs new tokens

### Takeaway
Agentic coding cost is dominated by input tokens re-sent every turn, and tool observations and file reads make up most of them: ~84% of an SWE-agent turn, 76.1% of Claude Sonnet 4.5's tokens are read operations, and 30.4K of 48.4K tokens in an average Trae Agent trajectory are tool messages. Prompt caching cuts long-horizon agent costs 41–80%, so token share overstates dollar share. Editing earlier history to compress it invalidates the cache from that point on.

### Cited Findings
- "How Do AI Agents Spend Your Money?" (Bai, Huang, Wang, Sun, Mihalcea, Brynjolfsson, Pentland, Pei; arXiv 2604.22750, 24 Apr 2026, v3 2 Oct 2026; NeurIPS 2026 listing):
  - Scope: 8 frontier LLMs on SWE-bench Verified. Agentic tasks use ~1000x more tokens than code reasoning or code chat, and input tokens drive most of the cost.
  - Runs of the same task vary up to 30x in tokens. Higher token use does not mean higher accuracy; accuracy often peaks at intermediate cost.
  - Kimi-K2 and Claude-Sonnet-4.5 use >1.5M more tokens on average than GPT-5.
  - Models predict their own usage poorly (correlation ≤0.39) and systematically underestimate it.
  — [arXiv](https://arxiv.org/abs/2604.22750); [NeurIPS listing](https://neurips.cc/virtual/2026/170688)
- Microsoft Research's page for the same paper attributes the input-token dominance to each round re-feeding the full trajectory [excerpt only] — [Microsoft Research](https://www.microsoft.com/en-us/research/?p=1170556)
- Tokenomics (Salim et al.; arXiv 2601.14470, Jan 2026): in 30 ChatDev runs with a GPT-5 reasoning model, the code-review phase used 59.4% of tokens on average and input tokens 53.9% (single framework, 30 tasks; preliminary) — [arXiv](https://arxiv.org/abs/2601.14470v1)
- "Don't Break the Cache" (Lumer et al.; arXiv 2601.06007, Jan 2026) [preprint]:
  - Setup: 3 providers, 4 flagship models, DeepResearchBench, 500 sessions with 10K-token system prompts.
  - Results: cost savings of 41–80%; time-to-first-token improvements of 13–31%.
  - Strategy: caching only the system prompt was most consistent, and full-context caching can increase latency. Benefits are linear across 500–50,000-token prompts and 3–50 tool calls once the provider's minimum is met.
  - A secondary alphaXiv overview gives ~80% savings for GPT-5.2 and Claude Sonnet 4.5 (unverified).
  — [arXiv HTML](https://arxiv.org/html/2601.06007); [alphaXiv overview](https://www.alphaxiv.org/overview/2601.06007)
- Observation tokens are ~84% of an average SWE-agent turn; Alibaba's Qwen pricing does not distinguish cache hits, which inflates reported costs — [arXiv HTML v3](https://arxiv.org/html/2508.21433v3)
- Read operations are 76.1% of tokens (Claude Sonnet 4.5, mini-SWE-agent) — [arXiv HTML v4](https://arxiv.org/html/2601.16746v4)
- The average Trae Agent trajectory is 48.4K tokens, of which tool messages are 30.4K; modifying a past step invalidates the KV cache for later tokens — [arXiv HTML v2](https://arxiv.org/html/2509.23586v2)
- CliffCompaction notes that cache-hit accounting varies substantially across providers, a caveat for comparing studies [excerpt only] — [arXiv](https://arxiv.org/pdf/2609.26779)

### Inferences
- Transfer: in Claude Code, a large file read is paid once at full or cache-write price and then carried as cheaper cached input on every later turn until compaction. Blocking it at the source saves both. Because the hook stops the content entering the context (instead of editing history later), it does not break the prompt cache, unlike mid-trajectory pruning (inferred from AgentDiet's KV-cache note and the caching studies).
- Transfer: token-share figures (76–84%) overstate dollar share when most re-reads are cache hits. Savings should be estimated from the reader's own usage breakdown (cache reads vs cache writes vs uncached input vs output) (inferred).

### Gaps
- Claude-specific cache pricing ratios and Claude Code's own cache-hit rates were not fetched here (left for the pricing/caching researcher).
- No study splits Claude Code session cost into "re-reading cached context" vs "new tokens" directly.
