# Local LLMs (Ollama or similar) for platform-engineering tasks: what exists, how it is wired, how good it is, and what must stay deterministic or human-verified

Method note: license / latest-release / last-push data for every open-source tool below was pulled from the GitHub REST API on 2026-12-07 (the "today" of this brief). "Computed" means I derived the number from raw published data myself. "Low-weight" marks vendor posts, SEO-style posts and personal blogs. "Not opened" means the claim comes from a search-result summary, not from reading the page.

## 1. Kubernetes and Argo CD: K8sGPT, kubectl-ai, HolmesGPT with local backends (what works with ~20–30B models, accuracy/limits, license, latest release; Argo CD-specific options)

### Takeaway
K8sGPT is the best fit for a small local model: its deterministic analyzers find the problems, and the LLM only explains short findings, with no tool calling. kubectl-ai and HolmesGPT are tool-calling agents, and 20–30B open models trail frontier models badly on them. In Google's k8s-ai-bench raw data (computed), Qwen3-Coder-30B-A3B succeeded in 66.7% of runs and gpt-oss-20b in 40.8%, against 95–96% for Gemini 2.5 Pro and 3 Pro. HolmesGPT's own docs call Ollama support "experimental". For Argo CD there are two specific pieces: HolmesGPT's read-only Argo CD toolset, and the argoproj-labs MCP server, which has a read-only switch. I found no evaluation of local models on Argo CD troubleshooting.

### Cited Findings

#### License / release snapshot (GitHub API, 2026-12-07)
- K8sGPT: Apache-2.0; latest release v0.4.41 (2026-10-21); pushed 2026-12-07; ~8.4k stars — [GitHub k8sgpt-ai/k8sgpt](https://github.com/k8sgpt-ai/k8sgpt/releases). CNCF Sandbox: "accepted to CNCF on December 19, 2023 at the Sandbox maturity level" — [CNCF project page](https://www.cncf.io/projects/k8sgpt/)
- kubectl-ai: the repo moved from GoogleCloudPlatform/kubectl-ai to **gke-labs/kubectl-ai**; Apache-2.0. The latest GitHub release is **v0.0.31 (2026-03-27)**, but commits continue (pushed 2026-12-05), so releases lag development — [GitHub gke-labs/kubectl-ai](https://github.com/gke-labs/kubectl-ai/releases)
- Name collision, flagged as unmaintained: **sozercan/kubectl-ai** (MIT) is a different, older project. Its last release was v0.0.13 (2024-08-05) and its last push 2025-01-27 — [GitHub sozercan/kubectl-ai](https://github.com/sozercan/kubectl-ai)
- HolmesGPT: the repo moved from robusta-dev to the **HolmesGPT/holmesgpt** org; **Apache-2.0** (not MIT); latest release 0.49.0 (2026-11-30) — [GitHub HolmesGPT/holmesgpt](https://github.com/HolmesGPT/holmesgpt/releases). Accepted as a CNCF Sandbox project on 2025-10-08 — [CNCF project page](https://www.cncf.io/projects/holmesgpt/); [CNCF blog, 2026-01-07](https://www.cncf.io/blog/2026/01/07/holmesgpt-agentic-troubleshooting-built-for-the-cloud-native-era/)
- k8s-ai-bench (benchmark split out of kubectl-ai): Apache-2.0; pushed 2026-09-02 — [GitHub gke-labs/k8s-ai-bench](https://github.com/gke-labs/k8s-ai-bench)
- mcp-for-argocd: akuity/argocd-mcp redirects to **argoproj-labs/mcp-for-argocd**; Apache-2.0; latest release v0.9.0 (2026-08-11); pushed 2026-11-24 — [GitHub argoproj-labs/mcp-for-argocd](https://github.com/argoproj-labs/mcp-for-argocd)
- kubeconform (deterministic manifest validation): Apache-2.0; v0.8.0 (2026-06-04). Self-description: "A FAST Kubernetes manifests validator, with support for Custom Resources!" — [GitHub yannh/kubeconform](https://github.com/yannh/kubeconform)

#### K8sGPT (how it is wired, and its limits)
- Backends include native `ollama` (`k8sgpt auth add --backend ollama --model llama2 --baseurl http://localhost:11434`) and `localai` pointed at Ollama's OpenAI-compatible API — [K8sGPT docs: AI backends](https://docs.k8sgpt.ai/reference/providers/backend). SUPPORTED_MODELS.md lists the Ollama model as user-configurable, default `llama3` — [SUPPORTED_MODELS.md](https://github.com/k8sgpt-ai/k8sgpt/blob/main/SUPPORTED_MODELS.md)
- Privacy model (doc last changed 2024-02-01). K8sGPT collects analyzer output (container status message, pod name, namespace, event message). It sends that data to the AI backend **only** when you use `--explain`. `--anonymize` obfuscates, for example, a Deployment's name and namespace. It does not collect logs. The doc calls OpenAI "our default AI backend" — [K8sGPT privacy doc](https://github.com/k8sgpt-ai/docs/blob/main/docs/reference/guidelines/privacy.md). README example: `k8sgpt analyze --explain --filter=Service --output=json --anonymize` — [K8sGPT README](https://github.com/k8sgpt-ai/k8sgpt)
- MCP server: `k8sgpt serve --mcp` (stdio) or `k8sgpt serve --mcp --mcp-http --mcp-port 8089`. It exposes cluster analysis, resource queries, pod logs and events, and analyzer-filter management — [K8sGPT MCP.md](https://github.com/k8sgpt-ai/k8sgpt/blob/main/MCP.md). Claude Desktop integration needs v0.4.14 or later — [K8sGPT README](https://github.com/k8sgpt-ai/k8sgpt)
- Community tutorials for K8sGPT with Ollama exist but publish no accuracy numbers (low-weight): [SUSE Rancher blog](https://suse.com/c/rancher_blog/debugging-your-rancher-kubernetes-cluster-the-genai-way-with-k8sgpt-ollama-rancher-desktop); [Addo Zhang, DEV](https://dev.to/addozhang/k8sgpt-ollama-a-free-kubernetes-automated-diagnostic-solution-3c8o); [Opstree](https://opstree.com/blog/running-k8sgpt-with-local-llm/)
- Integration bugs (evidence of limits): issue #1229 (2024-08-16, closed), Ollama provider error "unmarshal: invalid character 'p' after top-level value" — [k8sgpt#1229](https://github.com/k8sgpt-ai/k8sgpt/issues/1229); issue #1524 (2025-06-06, closed), "k8sgpt operator is not working with localai" — [k8sgpt#1524](https://github.com/k8sgpt-ai/k8sgpt/issues/1524)

#### kubectl-ai (how it is wired, and measured accuracy)
- Supports `ollama` and `llama.cpp` locally. The README example is `kubectl-ai --llm-provider ollama --model gemma3:12b-it-qat --enable-tool-use-shim`, with the comment "enable-tool-use-shim because models require special prompting to enable tool calling". A `modelserving` directory has llama.cpp serving images (Gemma 3 12B). kubectl-ai can run as an MCP server (`mcpServer`) or an MCP client (`--mcp-client`, since v0.0.12) — [kubectl-ai README (last changed 2026-12-04)](https://github.com/gke-labs/kubectl-ai)
- k8s-ai-bench method: the leaderboard reports Pass@1, Pass@5 ("at least once in 5 attempts") and Pass^5 ("every single time", i.e. reliability) — [k8s-ai-bench README](https://github.com/gke-labs/k8s-ai-bench). Each model gets 120 execution runs — [k8s-ai-bench site](https://gke-labs.github.io/k8s-ai-bench/). The raw data has 24 distinct tasks (24 × 5 = 120 runs, computed).
- **Per-model success over all 120 runs (computed from raw [combined_results.jsonl](https://github.com/gke-labs/k8s-ai-bench/blob/main/site/combined_results.jsonl), last committed 2025-12-18).** All models ran with native tool calling (`shim_disabled`) through an OpenAI-compatible provider. Serving stack, quantization and hardware are **not recorded**.
  - gemini-3-pro-preview 115/120 = **95.8%**; gemini-2.5-pro 114/120 = **95.0%**
  - zai-org/GLM-4.5 110/120 = 91.7%; GLM-4.6 107/120 = 89.2%; Qwen3-Coder-480B-A35B 107/120 = 89.2%
  - Qwen3-Next-80B-A3B 101/120 = 84.2%; gemini-2.5-flash 98/120 = 81.7%
  - **Qwen3-Coder-30B-A3B-Instruct 80/120 = 66.7%** (39 fail, 1 error). This is the model in the reader's ~30B class.
  - openai/gpt-oss-120b 75/120 = 62.5%
  - **openai/gpt-oss-20b 49/120 = 40.8%** (62 fail, 7 error, 2 empty). Also in the reader's class.
- An earlier kubectl-ai README snapshot (2025, 10 tasks) showed gemma-3-27b-it at 8/10 against 10/10 for the Gemini models. That table is superseded by k8s-ai-bench and is no longer in the current README (not re-verified; per search summary) — [kubectl-ai repo](https://github.com/GoogleCloudPlatform/kubectl-ai)
- Open issues documenting limits with local models:
  - #422 (2025-07-18): "with ollama and --enable-tool-use-shim kubectl-ai is not working good" — [kubectl-ai#422](https://github.com/gke-labs/kubectl-ai/issues/422)
  - #432 (2025-07-22): feature request to use structured outputs to make ReAct parsing reliable under the tool shim — [kubectl-ai#432](https://github.com/gke-labs/kubectl-ai/issues/432)
  - #314 (2025-06-05): JSON parse error on Ollama streaming responses — [kubectl-ai#314](https://github.com/gke-labs/kubectl-ai/issues/314)
  - #490 and #504 (Aug 2025): "Initialize not yet implemented for ollama" — [kubectl-ai#490](https://github.com/gke-labs/kubectl-ai/issues/490)
  - #661 (2026-04-14): "Ollama Gemma4 support" — [kubectl-ai#661](https://github.com/gke-labs/kubectl-ai/issues/661)
  - #678 (2026-07-21, open, no replies): kubectl-ai's `gollm` library pins the ollama **Go client** at v0.6.5, and its ollama provider no longer compiles against the ollama ≥ 0.20 Go API. This blocks consumers who bump the dependency. It is a build-time issue, not necessarily a runtime break — [kubectl-ai#678](https://github.com/gke-labs/kubectl-ai/issues/678)

#### HolmesGPT (how it is wired, and its limits)
- Ollama doc (last changed 2026-11-02) carries a warning: "Ollama support is experimental… We recommend trying HolmesGPT with a hosted model first… Tool-calling capabilities are limited and may produce inconsistent results. Only LiteLLM supported Ollama models work". It is wired through LiteLLM (`--model="ollama_chat/<model>"`, `OLLAMA_API_BASE`), with Ollama's OpenAI-compatible `/v1` as a fallback (`openai/<model>`) — [HolmesGPT Ollama doc](https://github.com/HolmesGPT/holmesgpt/blob/master/docs/ai-providers/ollama.md)
- If a model name isn't in LiteLLM's registry, HolmesGPT falls back to a **200K context / 64K output** budget, "whatever the model really accepts". If the real limits are smaller, investigations fail. Set `custom_args.max_context_size` and `max_tokens`, or `OVERRIDE_MAX_CONTENT_SIZE` / `OVERRIDE_MAX_OUTPUT_TOKEN` — [HolmesGPT model-limits doc](https://github.com/HolmesGPT/holmesgpt/blob/master/docs/ai-providers/model-limits.md)
- The published weekly benchmark pages (generated 2026-01-05, judge gpt-4.1) list **only sonnet-4.5**: 1/1 pass, $0.19, 47.8 s on the fast suite. No local-model results are published. A guide shows how to benchmark your own model with `./run_benchmarks_local.py --models your-new-model,...` — [fast results](https://github.com/HolmesGPT/holmesgpt/blob/master/docs/development/evaluations/fast-benchmark-results.md); [benchmarking guide](https://github.com/HolmesGPT/holmesgpt/blob/master/docs/development/evaluations/benchmarking-new-models.md)
- Issues showing local-model failure modes:
  - #2317 (2026-07-24, open): a strict `response_format` JSON schema applied on every tool-loop iteration makes tool-call tokens unreachable on grammar-constrained providers (Ollama → llama.cpp GBNF). Observed with holmes 0.36.0, Ollama 0.32.1, qwen2.5:7b-instruct: "zero tool executions" — [holmesgpt#2317](https://github.com/HolmesGPT/holmesgpt/issues/2317)
  - #1169 (2025-12-06, closed): "agent just return a json content and do nothing" with qwen3:8b / llama3.1:8b / deepseek-r1:8b — [holmesgpt#1169](https://github.com/HolmesGPT/holmesgpt/issues/1169)
  - #1079 (2025-10-27): "Ollama deepseek-r1 or qwen3 not work" — [holmesgpt#1079](https://github.com/HolmesGPT/holmesgpt/issues/1079)
  - #278 (2025-02-12): with local LLMs, failed-pod queries return only suggestions to run kubectl manually, i.e. no tool use — [holmesgpt#278](https://github.com/HolmesGPT/holmesgpt/issues/278)
- General local tool-calling evals (not HolmesGPT-specific; not opened): Docker's evaluation names Qwen3 14B/8B as the best local tool callers and reports a quantized 8B model with tool-selection F1 of 0.484 — [Docker blog](https://www.docker.com/blog/local-llm-tool-calling-a-practical-evaluation/). An Elastic write-up says Ollama enables tool calling per model through baked-in chat templates (low-weight) — [DEV/Elastic](https://dev.to/alexey_sokolov_10deecd763/your-llm-is-ignoring-its-tools-a-field-guide-to-on-prem-tool-calling-with-elastic-agent-builder-28nm)

#### Argo CD-specific
- HolmesGPT's ArgoCD toolset fetches "status, deployment history, and configuration of ArgoCD applications". It needs `ARGOCD_AUTH_TOKEN`, and the doc gives a **read-only RBAC policy** (applications get/manifests/resources, projects/repositories/clusters get) — [HolmesGPT ArgoCD toolset doc](https://github.com/HolmesGPT/holmesgpt/blob/master/docs/data-sources/builtin-toolsets/argocd.md)
- mcp-for-argocd:
  - Its tools include resource tree, managed resources, events and resource actions, plus **mutating tools** `sync_application`, `delete_application`, `create_application` and `run_resource_action`.
  - `MCP_READ_ONLY=true` prevents modification.
  - The API token is read only from the transport layer, never from tool arguments, so it never enters model context.
  - HTTP/SSE transports bind loopback by default.
  - Source: [mcp-for-argocd README](https://github.com/argoproj-labs/mcp-for-argocd)
- Deterministic first: `argocd app diff` "is the most useful starting point. It shows you exactly which fields cause the application to appear out of sync" — [AWS EKS Argo CD troubleshooting](https://docs.aws.amazon.com/eks/latest/userguide/argocd-troubleshooting.md). Tools that add the `app.kubernetes.io/instance` label (e.g. Kustomize common labels) can conflict with Argo CD — [Argo CD FAQ](https://argo-cd.readthedocs.io/en/latest/faq/)
- Commercial option, not local: OpsMX Argonaut 2.0 is an Argo CD chat assistant that proposes a command plus an explanation, or gives a final summary — [OpsMX blog](https://www.opsmx.com/blog/tame-argocd-chaos-opsmx-argonaut-2-0-the-ai-sre-in-your-chat/)

### Inferences
- (inferred) On a 48 GB M4 Pro, the reliable local pattern is: K8sGPT analyzers, or `kubectl`/`argocd app diff`/kubeconform output, produce findings deterministically. A local 20–30B model then explains or summarizes that short text. Multi-step agentic investigations (kubectl-ai/HolmesGPT style) go to a frontier model, given the 66.7% / 40.8% vs 95% gap above.
- (inferred) The bench numbers come from an OpenAI-compatible endpoint with native tool calling, probably not Q4 on Ollama. A local quantized run is unlikely to do better; rerun k8s-ai-bench or HolmesGPT's harness against the exact Ollama tag before trusting either agent.
- (inferred) Don't combine structured-output enforcement with tool loops on Ollama (holmesgpt#2317). Apply JSON schemas only to the final, non-tool call.
- (inferred) Keep every Argo CD/K8s integration read-only (HolmesGPT RBAC policy, `MCP_READ_ONLY=true`). Sync, delete or run-action steps need human approval.

### Gaps
- No published accuracy for K8sGPT `--explain` with any local model.
- No published HolmesGPT results for local models; their public pages show only one hosted model.
- k8s-ai-bench raw data lacks quantization and hardware details and stops at 2025-12-18. It has no Gemma 3/4, Devstral or newer Qwen runs, and no Mac/Ollama runs.
- No Argo CD-specific evaluation of any local model found.

## 2. GitHub Actions CI log triage: tools and write-ups that summarize failing logs with local models, and the deterministic pre-filters that cut most of the noise

### Takeaway
Deterministic reduction does most of the work, and measured studies support it. `gh run view --log-failed` limits output to failed steps. In LogDx-CI (May 2026), hybrid grep+tail reducers matched standalone grep's diagnostic quality at 4.5× fewer tokens. In LogSieve (Jan 2026), task-aware reduction cut ~40% of tokens with minimal semantic loss. Developers rated LLM failure explanations positively (>80%) only for simple or small logs. The local-model tools that exist are hobby projects with no measured accuracy.

### Cited Findings
- `gh run view --log-failed` shows the log for failed steps only, and `--job JOB_ID --log-failed` scopes it to one job — [GitHub CLI manual](https://cli.github.com/manual/gh_run_view)
- Valenzuela-Toledo et al., "Explaining GitHub Actions Failures with LLMs" (arXiv 2501.16495, submitted 2025-01-27, accepted at ICPC 2025):
  - "over 80% of developers rated LLM explanations positively in terms of correctness for simpler/small logs"
  - "improved reasoning abilities are needed to support more complex CI/CD scenarios"
  - seasoned developers prefer concise summaries
  - The abstract doesn't name the models used — [arXiv 2501.16495](https://arxiv.org/abs/2501.16495)
- LogSieve (Barnes, Ghaleb, Hassan; arXiv 2601.20148, Jan 2026) is task-aware CI log reduction, tested on GitHub Actions logs from 20 open-source Android projects. It averaged a **42% reduction in lines and 40% in tokens with minimal semantic loss** (per search summary) — [arXiv 2601.20148](https://arxiv.org/abs/2601.20148)
- LogDx-CI (Qin; arXiv 2605.28876, 2026-05-26) — [arXiv 2605.28876](https://arxiv.org/abs/2605.28876):
  - Setup: 35 real GitHub Actions failures; median log 5k lines, max 200k. Eleven reducers: raw, tail, grep, three "RTK" modes, two LLM map-reduce summarizers, three hybrid routers. Debuggers: Claude Haiku 4.5, Sonnet 4.6 and gpt-5-mini, all hosted; no local model tested.
  - Single-shot: hybrid grep+tail routers dominate the cost/quality frontier, scoring 0.670 and 0.666 at about $0.03 per case. That is "same-ballpark quality as standalone grep at 4.5× fewer tokens".
  - Agent loop: the quality spread across reducers shrinks from 0.42 to 0.059. Weak contexts still cost 2–4× more tool calls.
  - Best agent-loop method: a gpt-5-mini summarizer at 0.749, with 0.37 tool calls per case.
  - Caveat: the authors say not to extrapolate beyond single-call or 5-turn diagnosis of a single log.
- RTK ("Rust Token Killer"), a deterministic output compressor wired as a Claude Code hook:
  - License: Apache-2.0 per the GitHub API; the README badge says "Apache-2.0 + BUSL-1.1" editions.
  - v1.3.0 (2026-11-30); ~89k stars.
  - Claims (vendor): "reduces LLM token consumption by 60-90% on common dev commands". `rtk init -g` registers a Claude Code hook, so `git status` becomes `rtk git status` and the agent reads a 3-line summary instead of 40 lines. Demo: `rtk cargo test` saved 94.2%.
  - Warning: another project named "rtk" exists on crates.io.
  - Source: [GitHub rtk-ai/rtk](https://github.com/rtk-ai/rtk)
- gotestsum: Apache-2.0; v1.13.0 (2025-09-11). It "runs tests using `go test -json`, prints formatted test output". It has `--format` (compact to verbose), `--jsonfile` (full test2json stream kept on disk while stdout stays compact), `--junitfile`, and `--rerun-fails` for flaky tests — [GitHub gotestyourself/gotestsum](https://github.com/gotestyourself/gotestsum)
- actionlint: MIT; v1.7.12 (2026-03-30). A "static checker for GitHub Actions workflow files", so workflow-syntax failures need no LLM — [GitHub rhysd/actionlint](https://github.com/rhysd/actionlint)
- Hobby and community write-ups (low-weight, not opened):
  - A tool fetches failed runs via the GitHub API, extracts error sections and the workflow YAML, and sends them to local Ollama — [DEV, vijaya_bollu](https://dev.to/vijaya_bollu/how-i-built-an-ai-that-diagnoses-github-actions-failures-automatically-2d7j)
  - Running the model on the runner so "sensitive debug logs never leave the secure environment" — [Salesforce Ben](https://www.salesforceben.com/debug-apex-with-open-source-ai-models-and-github-actions/); see also [DEV, Private LLMs for GitHub Actions](https://dev.to/mcasperson/private-llms-for-github-actions-4nfa)
  - Local log analysis: most local models have 8k–128k context; Qwen 2.5 1.5B turns stack traces into plain English "reliably" — [DEV, devopsstart](https://dev.to/devopsstart/local-llm-for-log-analysis-privacy-first-debugging-with-ollama-361o)
  - A team retrospective titled "AIIR: our small AI experiment that didn't work out" — [Medium, stefma](https://stefma.medium.com/aiir-our-small-ai-experiment-that-didnt-work-out-9a05f5446df7)
- Industrial LLM CI/CD root-cause framework (not local; not opened): LogSage — [arXiv 2506.03691](https://arxiv.org/html/2506.03691v2)

### Inferences
- (inferred) A sensible pipeline for the reader:
  1. `gh run view <id> --log-failed`
  2. Strip timestamps and ANSI codes, then keep a grep window around error lines plus the tail. This is the hybrid shape that won in LogDx-CI.
  3. For Go jobs, rerun locally with `gotestsum --format testname --jsonfile` and pass only failing tests' output.
  4. A local model classifies the failure (infra/flaky/dependency/code/workflow-syntax) and writes a 5-line summary with quoted log lines.
  5. Escalate to Claude only when it is classed as code or ambiguous.
  6. Run actionlint before any LLM sees a workflow-syntax failure.
- (inferred) The reader's existing hook (block large reads → local model answers one question) is the same shape as RTK's hook plus LogDx-CI's "summarizer" role. LogDx-CI suggests that in agent loops the reduction mostly saves cost and tool calls rather than raising answer quality.
- (inferred) Complex, multi-job or cross-service failures should go to the frontier model or a human, per the ICPC 2025 finding that explanations degrade on complex logs.

### Gaps
- No study measures 20–30B local models on CI-failure diagnosis; LogDx-CI used hosted models only.
- No primary source found on using GitHub's `##[error]` log markers as a filter, so that idea is inferred.

## 3. Terraform plan review: tools that summarize `terraform plan` with LLMs (local-capable), documented risks (missed destroys/replacements), and deterministic checks to pair with them

### Takeaway
Every credible source makes the plan JSON the ground truth. Deterministically extract every `delete`, including both replace orderings, with `terraform show -json` plus jq or OPA/conftest. Let an LLM explain only that short list (data at risk, why it is replaced). A human approves every destroy or replacement. I found no mature open-source local-first plan reviewer. Practitioners report LLM reviewers both missing and over-flagging lifecycle issues, and no one publishes miss rates.

### Cited Findings
- HashiCorp JSON format:
  - Get JSON with `terraform show -json <PLAN FILE>`.
  - `resource_changes` is the list of per-instance actions; each element's `change.actions` holds the action list.
  - `action_reason` codes such as `delete_because_no_resource_config` and `delete_because_count_index` explain deletes.
  - Consumers should check the format version and ignore unknown properties.
  - Source: [HashiCorp: JSON Output Format](https://developer.hashicorp.com/terraform/internals/json-format)
- Practitioner pipeline (James Joyner, DevOps AI ToolKit on DEV; "Jul 3", year not shown):
  - Filter: `jq '[.resource_changes[] | select(.change.actions | contains(["delete"])) | {address, type, actions: .change.actions}]' plan.json`. This catches pure deletes and replacements (`["delete","create"]`).
  - The LLM is asked, per resource: what data is at risk (none / state but not data / data + state); the replacement trigger, found by comparing `change.before` and `change.after`; and the recommended action (proceed, snapshot first, or block).
  - Checkov runs for deterministic policy. A human remains responsible.
  - The model is hosted Claude. A commenter's question about running Mistral on Ollama went unanswered. No measurements.
  - Source: [DEV: The right way to pair AI with Terraform plans](https://dev.to/devopsaitoolkit/the-right-way-to-pair-ai-with-terraform-plans-3i1c)
- Documented risks:
  - Renaming resources without `moved` blocks plans a destroy-and-recreate even though the code diff looks harmless. Treat the plan as ground truth and review every delete and replacement, because summaries can omit the attribute that makes a replacement dangerous — [Scalr learning center](https://scalr.com/learning-center/how-to-review-ai-generated-terraform-code)
  - A `-/+` replacement of a production database is easy to overlook in a long plan (low-weight) — [Techfusionist](https://techfusionist.substack.com/p/12-ways-ai-makes-infrastructure-code)
  - One team's AI reviewer flagged a legitimate `prevent_destroy` block as suspicious and blocked PRs, but caught missing lifecycle protection on stateful resources when asked explicitly (low-weight) — [DEV, Kuryzhev](https://dev.to/oleksandr_kuryzhev_42873f/ai-code-review-for-terraform-prs-ci-checklist-and-automation-5pk)
  - Reports of agents running `terraform destroy` against production — [Gruntwork blog](https://www.gruntwork.io/blog/thinking-of-using-ai-with-terraform). Suggested guardrails: `prevent_destroy`, provider deletion protection, and denying destroy permissions in production IAM — [Medium, DevSecOps-AI](https://medium.com/devsecops-ai/when-ai-gets-root-access-e6204089f194)
- Deterministic tools (GitHub API, 2026-12-07):
  - tf-summarize (no LLM): MIT; v0.3.20 (2026-03-04) — [GitHub dineshba/tf-summarize](https://github.com/dineshba/tf-summarize)
  - conftest (OPA/Rego tests on config files, including plan JSON): Apache-2.0 per LICENSE; v0.71.1 (2026-10-06) — [GitHub open-policy-agent/conftest](https://github.com/open-policy-agent/conftest)
  - HashiCorp terraform-mcp-server: MPL-2.0; v1.4.1 (2026-10-23). Gives agents Terraform/registry context, not plan review; feature list not re-verified here — [GitHub hashicorp/terraform-mcp-server](https://github.com/hashicorp/terraform-mcp-server)
- Local-capable LLM plan tools (all low-weight, not opened, Ollama support unverified):
  - inframate: TUI with "AI plan summary" — [PyPI](https://pypi.org/project/inframate/)
  - Kuzco: Go; requires Ollama — [GitHub](https://github.com/rust4u/Kuzco)
  - Glyphra: explains plans with flan-t5; Ollama on its roadmap as of 2025-04-23 — [Glyphra](https://danny-molnar.github.io/glyphra/2025/04/23/summary.html)
  - tfrev: "AI-Powered Terraform Plan Reviewer" — [PyPI](https://pypi.org/project/tfrev)
  - terraform-plan-summary: non-LLM — [PyPI](https://pypi.org/project/terraform-plan-summary/)
- Stale: aiac (IaC *generator*, not a reviewer): Apache-2.0; last release v5.3.0 (2024-10-29) — [GitHub gofireflyio/aiac](https://github.com/gofireflyio/aiac)
- Commercial, not local: Harness blast-radius agent — [Harness docs](https://developer.harness.io/docs/infra-as-code-management/pipelines/blast-radius-agent); Terracotta AI — [YC launch](https://www.ycombinator.com/launches/NlW-terracotta-ai-ai-agents-for-infrastructure-as-code-workflows)

### Inferences
- (inferred) Count the jq-extracted deletes and replacements, and fail the job if the LLM summary's count doesn't match. This turns the LLM into an explainer that cannot silently drop a destroy.
- (inferred) A local 20–30B model is adequate for explaining a short, pre-filtered list of changes, including `action_reason` and the before/after attribute that forces replacement. It should never be the only gate. A human must verify every delete or replacement on stateful resources (databases, buckets, disks, DNS, IAM). Escalate to a frontier model only for cross-module reasoning.

### Gaps
- No measured miss or false-alarm rates for LLM plan summaries, local or frontier.
- I could not verify Ollama support or maintenance status of the candidate LLM plan tools.

## 4. Customer-facing Markdown docs: LLM-assisted review alongside Vale/markdownlint; evidence on LLM style-check reliability; docs-as-code teams' write-ups

### Takeaway
Docs-as-code practitioners converge on "deterministic first; the LLM filters or judges second":
- Vale, markdownlint and Codespell find issues cheaply and reproducibly.
- The LLM handles judgment calls with narrow, example-based rules and structured output, and stays silent when unsure.

The best-documented case (Apollo, Mar 2026, hosted Gemini Flash) found whole-style-guide prompting produced false positives that "effectively made the output useless". It became useful only after the guide was rewritten as do/don't patterns and reviewed one line at a time. I found no rigorous precision/recall study of LLM prose-style checks, and no local-model docs-review write-up.

### Cited Findings
- Vale: MIT; v3.30.0 (2026-12-05) — [GitHub vale-cli/vale](https://github.com/vale-cli/vale). Vale is "much more similar to code linters" than grammar checkers and works 100% offline — [Vale docs](https://vale.sh/docs/vale-cli/overview). Thoughtworks Radar: Vale's checks are "deterministic word and pattern matches". They catch surface habits but miss weak reasoning or invented detail, and Vale's role has grown with LLM-drafted docs (radar date not captured) — [Thoughtworks Radar: Vale](https://www.thoughtworks.com/radar/tools/vale)
- markdownlint-cli2: MIT; no GitHub releases; latest tag v0.24.2; last commit 2026-11-20 — [GitHub DavidAnson/markdownlint-cli2](https://github.com/DavidAnson/markdownlint-cli2)
- Apollo GraphQL, "How we taught an AI to nitpick docs" (2026-03-16, Daniel Abdelsamed) — [Apollo blog](https://www.apollographql.com/blog/how-we-taught-an-ai-to-nitpick-docs):
  - Vale "caught the patterns I told them to catch and nothing else".
  - Model: hosted gemini-3-flash-preview, moved down from 3 Pro.
  - Whole-guide prompt → unusable false positives. Fixes: rewrite the guide as a do/don't pattern library ("the way you encode knowledge for an AI can matter more than the model you choose"), review one line with ±5 lines of context, JSON output, skip code blocks.
  - Large commits reviewed in under 60 s, down from up to 15 min; costliest run about $0.10; 30 parallel reviews.
  - Automated PR comments were too noisy at volume. Accuracy is described as a "drastic improvement" but not quantified. The team reviewed and edited every AI rewrite.
- passo.uno, "What I've learned designing agentic workflows for docs" (2026-05-11). This is Fabrizio Ferri-Benedetti's blog; the author name is not shown in the fetched text — [passo.uno](https://passo.uno/agentic-workflows-for-docs/):
  - Vale, Lychee, Codespell and git log run first as pre-steps. "The agent's job is to filter rather than find things."
  - "When the agent can't verify a finding with confidence, it silently ends."
  - Deterministic tools detect certain issues "far more reliably and a thousand times more cheaply".
  - "The mix of deterministic and probabilistic approaches in the same workflow is superior."
  - Orchestration is GitHub Agentic Workflows with a docs MCP server; the model is not named.
- CI severity practice: only error-level Vale alerts exit 1. Promote a rule to error only when it has no false positives on current docs (vendor, Oct 2026) — [Fern guide](https://buildwithfern.com/post/automate-style-checks-vale). GitLab uses error for branding/rendering rules and warning for general style — [GitLab docs: Vale tests](https://docs.gitlab.com/development/documentation/testing/vale)
- Reliability evidence is indirect:
  - Checkstyle+ (arXiv 2510.23068, Oct 2025) pairs rule-based linting with an LLM for *code* style and asks how non-determinism affects reliability. The hybrid beat plain Checkstyle on "semantically nuanced rules" — [arXiv 2510.23068](https://arxiv.org/html/2510.23068v1)
  - Vendor claim for an LLM prose linter (VectorLint): reliability comes from low temperature, structured prompts and severity levels. Low-weight, unmeasured — [DEV](https://dev.to/osho_klinsmann_3121f39187/why-you-need-an-ai-prose-linter-in-your-documentation-workflow-4omn)
  - An LLM reviewer on every docs MR is strong when claims can be checked against written sources. For novel content, confident AI corrections can be hallucinations (low-weight, not opened) — [DEV](https://dev.to/eduard_golovachuk_88420f4/i-put-an-llm-reviewer-on-every-docs-merge-request-heres-what-it-actually-catches-nl8)
  - Redocly: "~40% of flagged issues get fixed" (sales page; low-weight) — [Redocly reviewer](https://redocly.com/reviewer)
- Scale context: Datadog's on-call writer reviews 40+ PRs per day with Vale in the loop (post date not captured) — [Datadog engineering blog](https://datadoghq.com/blog/engineering/how-we-use-vale-to-improve-our-documentation-editing-process)

### Inferences
- (inferred) For a local model, the "filter, don't find" shape works best. Run `vale --output=JSON` and markdownlint-cli2 first. Pass each finding with its sentence to the local model to (a) drop false positives and (b) propose a rewrite. Add a small do/don't pattern list for judgment rules Vale can't express. Run it on changed lines only.
- (inferred) The technical accuracy of customer-facing docs (commands, flags, API behavior, version claims) needs a frontier model with repo access, or a human SME. LLM style checks can't verify facts, and novel content has no source to check against.

### Gaps
- No published precision/recall or run-to-run consistency numbers for LLM prose-style checks, local or hosted.
- No docs-team write-up using a *local* model for review.

## 5. Support triage from Slack threads: classification and summaries with local models (fixed taxonomies, structured output, missing-information checklists), accuracy reports, privacy-preserving setups

### Takeaway
The mechanics are well supported: a small fixed taxonomy with an explicit "other" class, Ollama's `format` JSON-schema output, and a human queue for low-confidence cases. The accuracy evidence is sobering. On an 8-class, 47,837-ticket IT dataset (Oct 2026), the best prompted LLM configuration reached 0.477 accuracy against 0.879 for fine-tuned DistilBERT. LLM confidence was uninformative (AUROC 0.500), and a calibrated TF-IDF + logistic-regression abstention policy cut wrong routes from 15.3% to 3.5%. Measure on your own labelled threads before trusting a local LLM classifier. I found no engineering blog describing end-to-end Slack-thread triage on a local model.

### Cited Findings
- Ollama structured outputs: `format: "json"`, or a JSON schema object (Pydantic `model_json_schema()` / Zod). Tips: lower the temperature (e.g. 0), and "also pass the JSON schema as a string in the prompt to ground the model's response". Validate with the same schema. Works through the OpenAI-compatible API via `response_format`. "Ollama's cloud currently does not support structured outputs" — [Ollama docs: structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
- Caution: grammar-constrained JSON on Ollama suppresses tool calls when applied inside a tool loop — [holmesgpt#2317](https://github.com/HolmesGPT/holmesgpt/issues/2317)
- "Cost-Aware Abstention for LLM-Based IT Ticket Classification" (Gupta; arXiv 2610.31657, 2026-10-22; ICTAI 2026) — [arXiv 2610.31657](https://arxiv.org/abs/2610.31657):
  - Data: 47,837 tickets, 8 classes; test on a stratified 1,000-ticket subset.
  - Four hosted LLMs, zero/few-shot (named: GPT-4o-mini, Haiku). Best prompted accuracy **0.477**, against fine-tuned DistilBERT **0.879**.
  - GPT-4o-mini few-shot correctness AUROC **0.500**. At the 0.80 break-even probability, seven prompted configurations defer every ticket.
  - A TF-IDF + logistic regression policy (threshold 0.60) cut cost 38.1% (95% CI 35.7–40.4%) and wrong routes from 15.3% to 3.5%.
- Vendor guidance on local classification (WZ-IT, 2026-09-29, updated 2026-10-12; low-weight) — [WZ-IT blog](https://wz-it.com/en/blog/email-classification-local-ai/):
  - Always include an "other / no matching option" class, or models force unrelated requests into the nearest class.
  - Use a JSON schema with enumerated values.
  - Set routing thresholds on your own labelled set (model "confidence" is not accuracy). Send uncertain cases to a review queue.
  - Ollama's API has **no built-in authentication**, so put it behind a reverse proxy or isolate it.
  - Classification should only set fields, never send replies or trigger actions, because of prompt injection. Strip quoted threads and signatures before classifying.
  - Vendor-reported mean accuracy over 13 public human-labelled datasets (3,880 decisions): "Nimble 9B" 75.7%, "Tev1 4B" 73.3%, "Tev1 0.8B" 63.5%, against a cloud API at 76.0%. Hardware not stated. I could not independently verify these model names or the Ollama "decision model" endpoint the post describes.
- Fine-tuned tiny local model: Qwen2.5-0.5B-Instruct reached ~92% intent and ~89% category accuracy on ~1,000 **synthetic** tickets (self-promotional; low-weight) — [DEV](https://dev.to/__1bea7786c7/i-built-a-support-ticket-classifier-with-a-fine-tuned-llm-for-10month-323l)
- Slack-channel triage pattern (personal project; not local; low-weight): top-level messages go to the classifier, thread replies to a reclassification step. Categories: bug / question / feature request / incident — [ticket-assist](https://aviz92.github.io/posts/ticket-assist)
- Taxonomy size and privacy (low-weight): keep 6–10 categories. Ticket bodies contain "whatever the customer decided to paste", e.g. card numbers, passwords and IDs — [howaiworks](https://howaiworks.ai/use-cases/ai-for-support-ticket-triage)

### Inferences
- (inferred) The schema for a missing-information checklist can be enforced the same way: e.g. `{"category": enum[..., "other"], "severity": enum, "missing": [enum: "version","cluster","timestamps","request_id","repro_steps","customer_impact"], "summary": string ≤ 60 words, "quotes": [string]}`. Compute "missing" deterministically where possible (regex for versions and request IDs), and let the model fill only the rest.
- (inferred) Given the 0.477 vs 0.879 gap, a fully local alternative may beat prompting: local embeddings (e.g. Qwen3-Embedding or embeddinggemma, both on Ollama) plus a logistic-regression classifier trained on a few hundred labelled threads, with abstention. Use the local LLM only for the summary and missing-info list.
- (inferred) Keeping data on the machine means binding Ollama to localhost, avoiding `-cloud` model tags, and not logging thread text outside the machine. Customer-facing replies drafted from triage output need human review.

### Gaps
- No engineering-blog write-up of Slack support-thread triage with local models.
- No accuracy numbers for 20–30B local models on a support taxonomy.
- No source evaluates "missing-information checklists".

## 6. Commit messages, PR descriptions and changelogs with local models; code completion with small local models (Continue, Zed, Tabby, llama.vscode) and recommended sizes

### Takeaway
Commit and PR text is a mature, low-risk local use. OpenCommit and aicommits support Ollama natively, Aider routes commit messages to its `--weak-model`, and research finds humans often prefer LLM messages. Pair them with git-cliff (deterministic changelog). For completion, every vendor recommends **small FIM models**:
- Continue: Qwen2.5-Coder 1.5B/7B.
- llama.vscode: 7B at >16 GB VRAM, 30B only at >64 GB.
- Zed: Ollama edit predictions (example `qwen2.5-coder:7b-base`, or Zeta 2).
- Tabby: still lists Qwen2.5-Coder 0.5B–14B, but its releases have slowed.

### Cited Findings

#### Commit / PR / changelog
- Aider `--weak-model`: "Specify the model to use for commit messages and chat history summarization" (`AIDER_WEAK_MODEL`) — [Aider options doc](https://github.com/Aider-AI/aider/blob/main/aider/website/docs/config/options.md). For Ollama, the `ollama_chat/` prefix is recommended over `ollama/` — [Aider Ollama doc](https://aider.chat/docs/llms/ollama.html)
- **Flag:** Aider (Apache-2.0) has its latest GitHub release at v0.86.0 (2025-08-09), tags only up to v0.86.2 / v0.86.3.dev, and its last push on 2026-05-22. Its release cadence has stalled — [GitHub Aider-AI/aider](https://github.com/Aider-AI/aider)
- OpenCommit: MIT; v4.0.0 (2026-11-30). Setup is `oco config set OCO_AI_PROVIDER='ollama' OCO_MODEL='llama3:8b'`. "OpenCommit has no default model for Ollama"; `OCO_API_URL` sets a remote endpoint — [GitHub di-sukharev/opencommit](https://github.com/di-sukharev/opencommit)
- aicommits: MIT; v5.0.1 (2026-10-27) — [GitHub Nutlope/aicommits](https://github.com/Nutlope/aicommits):
  - Providers include Ollama (local), LM Studio (local) and any OpenAI-compatible endpoint. Formats: plain, conventional, conventional+body, gitmoji, subject+body. `aicommits pr` writes PR text.
  - It has an "agentic generation path", and LM Studio "falls back when a local model does not submit the required tool call".
  - The recommended default provider is a hosted API (Together AI), so local use must be configured explicitly.
- git-cliff (deterministic changelog): Apache-2.0 per the GitHub API; v2.14.2 (2026-09-18) — [GitHub orhun/git-cliff](https://github.com/orhun/git-cliff)
- Simon Willison's `llm` CLI (Apache-2.0; 0.38, 2026-11-17) with the `llm-ollama` plugin (Apache-2.0; 0.20.0, 2026-11-13) is a generic pipe target, e.g. for diffs or logs — [GitHub simonw/llm](https://github.com/simonw/llm); [GitHub taketwo/llm-ollama](https://github.com/taketwo/llm-ollama)
- Research:
  - Wu et al. (arXiv 2502.18904, Feb 2025): with in-context learning, the best LLMs (GPT-3.5-Turbo, DeepSeek-V2-Chat) outperform the fine-tuned SOTA (COME) in human and LLM-based evaluation. LLM-based evaluation correlates better with human judgment than BLEU-style metrics — [arXiv 2502.18904](https://arxiv.org/abs/2502.18904)
  - Zhang et al. (arXiv 2401.05926, 2024): human participants judged the LLM message (ChatGPT or Llama 2) best in 78% of 366 samples — [arXiv 2401.05926](https://arxiv.org/pdf/2401.05926)
  - LLM-as-evaluator for commit messages with CoT plus few-shot reaches "near human-level" evaluation (arXiv 2507.10906, Jul 2025; ICSE '26) — [arXiv 2507.10906](https://arxiv.org/html/2507.10906v1)

#### Code completion / edit prediction
- Continue: Apache-2.0; latest GitHub release tag v2.0.0-vscode (2026-06-19); pushed 2026-12-03 — [GitHub continuedev/continue](https://github.com/continuedev/continue). Its model recommendations (snippet on main, read 2026-12-07) — [ModelRecommendations.jsx](https://github.com/continuedev/continue/blob/main/docs/snippets/ModelRecommendations.jsx); [Continue docs](https://docs.continue.dev/ide-extensions/autocomplete/model-setup):
  - Autocomplete, open: **QwenCoder2.5 1.5B and 7B** (Ollama). Closed: Codestral, Mercury Coder.
  - Embeddings: Nomic Embed Text, Qwen3 Embedding. Reranker: Qwen3 Reranker.
  - Agent/chat, open: Qwen3 Coder 30B, Devstral 27B, gpt-oss 20B.
- llama.vscode: MIT; v0.0.80 (2026-11-30); README changed 2026-10-26 — [GitHub ggml-org/llama.vscode](https://github.com/ggml-org/llama.vscode):
  - FIM presets by VRAM: >64 GB `llama serve --fim-qwen-30b-default`; >16 GB `--fim-qwen-7b-default`; <16 GB 3B; <8 GB 1.5B. Requires FIM-compatible models.
  - Its "Llama Agent works with local models — gpt-oss 20B is the best choice for now". Shows speculative FIM running on an M2 Studio.
- Zed: v1.31.0 (2026-12-02); license files LICENSE-GPL and LICENSE-APACHE — [GitHub zed-industries/zed](https://github.com/zed-industries/zed):
  - Edit predictions can use `"provider": "ollama"` with `"model": "qwen2.5-coder:7b-base"`, `"prompt_format": "infer"`, `"max_output_tokens": 512`. Zeta 2 works via Ollama (`"model": "zeta2"`). Any OpenAI-completion-format server also works (vLLM, llama.cpp server, LocalAI) — [Zed docs: edit prediction](https://zed.dev/docs/ai/edit-prediction)
  - Ollama edit-prediction support was announced Feb 2026 — [Zed blog: Choose Your Edit Prediction Provider](https://zed.dev/blog/edit-prediction-providers)
- Tabby — [Tabby models doc](https://github.com/TabbyML/tabby/blob/main/website/docs/models/index.mdx):
  - Licensing is mixed: core is Apache-2.0, and anything under `ee/` uses its own license — [Tabby LICENSE](https://github.com/TabbyML/tabby/blob/main/LICENSE). Latest release v0.32.0 (2026-01-25); last push 2026-06-30. **Activity has slowed; verify maintenance.**
  - Hardware guidance: 1B–3B models need at least a T4 or 10/20-series GPU, or Apple Silicon such as M1. 7B–13B models are recommended on V100/A100/30/40-series.
  - The model list includes Qwen2.5-Coder 0.5B/1.5B/3B/7B/14B (Apache-2.0), StarCoder2 3B/7B and DeepSeekCoder 1.3B/6.7B.

### Inferences
- (inferred) On a 48 GB unified-memory M4 Pro, the vendor guidance maps to a 7B FIM model, Qwen2.5-Coder-7B (llama.vscode's ">16 GB" tier). Drop to 1.5–3B if latency is felt, and keep a 20–30B model for chat. Running both at once competes for memory and bandwidth.
- (inferred) Feed commit and PR tools the staged diff plus a diffstat. Keep them to a fixed format (Conventional Commits), let git-cliff build changelogs deterministically, and have a human edit before pushing customer-visible release notes.

### Gaps
- No measured latency or acceptance-rate numbers for local completion models on M4-class Macs in vendor docs.
- No study evaluates 20–30B local models specifically for commit or PR text in 2025–2026.

## 7. Local embeddings and semantic search (Ollama embedding models + MCP or CLI) to cut how much a frontier agent reads; measured savings

### Takeaway
Measured savings exist, but none use a fully local stack:
- claude-context: −39.4% tokens and −36.3% tool calls at equal retrieval F1 (GPT-4o-mini, 30 SWE-bench instances, Aug 2025).
- Cursor: semantic search plus grep gave +12.5% QA accuracy (Nov 2025).

Claude Code's own team chose grep/glob agentic search over embedding RAG, on mostly qualitative grounds. qmd (MIT) is the strongest fully local option for internal docs: BM25 + vectors + reranking on small GGUF models, with an MCP server.

### Cited Findings
- claude-context (zilliztech): MIT; no GitHub releases (npm); pushed 2026-11-24 — [GitHub zilliztech/claude-context](https://github.com/zilliztech/claude-context). Evaluation (README changed 2025-08-26) — [evaluation README](https://github.com/zilliztech/claude-context/blob/master/evaluation/README.md):
  - Setup: 30 SWE-bench Verified instances (15–60 min problems with 2-file edits), GPT-4o-mini, LangGraph ReAct, 3 runs per method.
  - F1 0.40 vs 0.40; average tokens **73,373 → 44,449 (−39.4%)**; tool calls 8.3 → 5.3 (−36.3%).
  - Tested on `claude-context-mcp@0.1.0`. Whether a local embedding model plus a local vector DB keeps all data on-machine was not verified here.
- Cursor, "Improving agent with semantic search" (Nov 2025) — [Cursor blog](https://cursor.com/blog/semsearch):
  - On average 12.5% higher accuracy answering questions (6.5%–23.5% by model) on Cursor Context Bench.
  - Production A/B: code retention +0.3% overall, +2.6% on codebases of 1,000+ files. Dissatisfied follow-ups rose 2.2% without semantic search.
  - Best results come from grep plus semantic search together. Cursor uses its own embedding model trained from agent sessions (hosted, not local).
- Claude Code's choice:
  - Anthropic indexed the codebase with Voyage embeddings and off-the-shelf RAG, then settled on agentic search. Boris Cherny reportedly called the evidence "mostly vibes" (secondary source) — [OfficeChai](https://officechai.com/ai/claude-researcher-explains-how-agentic-search-performed-better-than-rag-for-code-generation/)
  - Agentic search "is really just glob and grep, and it outperformed RAG" — [Pragmatic Engineer](https://newsletter.pragmaticengineer.com/p/building-claude-code-with-boris-cherny)
  - A Japanese summary attributes to Cherny's Feb 2026 X post the reasons of simplicity, security, privacy and freshness (secondary) — [aquallc.jp](https://www.aquallc.jp/claude-code-agentic-search-rag/)
  - An AI Engineer Europe 2026 talk benchmarks semantic code retrieval on Claude and argues the result doesn't generalize to every agent (not opened) — [AI Engineer talk](https://ai.engineer/talks/zKk7sDMGDEQ-benchmarking-semantic-code-retrieval-on-claude)
- qmd (Tobi Lütke): MIT; v2.9.0 (2026-11-18); ~31.9k stars — [GitHub tobi/qmd](https://github.com/tobi/qmd):
  - "BM25 full-text search, vector semantic search, and LLM re-ranking—all running locally via node-llama-cpp with GGUF models."
  - Default models: `embeddinggemma-300M-Q8_0` (~300 MB), `qwen3-reranker-0.6b-q8_0` (~640 MB), `qmd-query-expansion-1.7B-q4_k_m` (~1.1 GB). Switch to Qwen3-Embedding-0.6B for multilingual text.
  - MCP over stdio, or `qmd mcp --http` on localhost:8181 (binds localhost by default). Can be configured in `~/.claude/settings.json`.
  - No token-savings measurement published in the README.
- Other local semantic-grep CLIs:
  - ck: "Local first semantic and hybrid BM25 grep / search tool for use by AI and humans"; Apache-2.0; 0.8.1 (2026-10-11) — [GitHub BeaconBay/ck](https://github.com/BeaconBay/ck)
  - semtools (LlamaIndex): "Semantic search and document parsing tools for the command line"; MIT; v3.0.1 (2026-03-11) — [GitHub run-llama/semtools](https://github.com/run-llama/semtools)
  - Serena (LSP-based symbol retrieval, not embeddings): v2.1.0 (2026-10-19). Its SolidLSP component is MIT, and the Serena application is GPL-3.0-or-later — [GitHub oraios/serena](https://github.com/oraios/serena)
- Continue lists Nomic Embed Text and Qwen3 Embedding as embedding models, and Qwen3 Reranker as a reranker — [ModelRecommendations.jsx](https://github.com/continuedev/continue/blob/main/docs/snippets/ModelRecommendations.jsx)

### Inferences
- (inferred) The ~40% claude-context saving was measured with a weak model on code localization. Savings for Claude Code on internal Markdown docs are plausible but unmeasured. The reader should A/B test their own plugin (tokens per task, with and without qmd), the way claude-context's harness does.
- (inferred) The reader's hook already does "retrieve locally, answer briefly". Adding qmd or ck as the retrieval step before the local model answers would add BM25 + vector recall without sending text off-machine.

### Gaps
- No measured token savings for Claude Code with a fully local embedding stack (Ollama embeddings + local vector store).
- I did not verify whether claude-context can run with only local Milvus and Ollama embeddings.

## 8. Bulk "free" jobs on local models (test-case generation, docstrings, data labeling, translation) and how quality is gated

### Takeaway
The best-documented gating recipe is Meta's TestGen-LLM, which keeps only tests that build, then pass repeatedly, then add coverage. The funnel ran 75% built → 57% passed reliably → 25% added coverage, and engineers accepted 73% of the survivors. That pattern transfers directly to local models generating Go tests. For labeling and translation, the documented gates are:
- validation against a human-labelled sample
- random per-batch spot checks
- extra checks because LLM judges can miss omissions

I found few credible write-ups specifically about running local models in bulk "because it's free".

### Cited Findings
- Meta TestGen-LLM (arXiv 2402.09171, Feb 2024; pre-2025 but canonical) — [arXiv 2402.09171](https://arxiv.org/abs/2402.09171):
  - Filters, in order: builds → passes reliably → increases coverage.
  - Reels & Stories evaluation: 75% built, 57% passed reliably, 25% increased coverage.
  - Test-a-thons: improved 11.5% of classes; engineers accepted 73% of recommendations.
- LLM-assisted corpus annotation pipeline (arXiv 2510.12306, Oct 2025): post-hoc validation against a human-labelled sample. The optimal batch size is "the largest that maintains target accuracy (95%+), with errors distributed randomly" (per search summary) — [arXiv 2510.12306](https://arxiv.org/pdf/2510.12306)
- Spot-check pattern: one annotation pipeline reviewed 10 randomly selected items per batch (per search summary) — [TukaBench, arXiv 2606.01322](https://arxiv.org/pdf/2606.01322)
- Vendor claim (low-weight): 7B instruction-tuned models give "90–95% of the accuracy of larger models at 2–3x the throughput" for classification/extraction labeling — [Ertas blog](https://www.ertas.ai/blog/optimize-local-llm-inference-data-labeling)
- Translation QE is hard for models too, per the 2026 paper title "Humans and Models Are Both Challenged" — [arXiv 2610.10918](https://arxiv.org/pdf/2610.10918). Search summaries also report that LLM judges can be biased and miss omissions, and that teams pair them with non-neural metrics and length-ratio checks. The exact paper was not identified, so treat this as unverified.

### Inferences
- (inferred) Gates for the reader's stack:
  - Go tests: `go build`/`go vet` → run with `-count=5` (stability) → coverage delta > 0 (`go test -coverprofile`). Optionally run mutation testing on a sample.
  - Docstrings: require the AST to be unchanged apart from comments, gofmt-clean, and spot-check N per batch.
  - Labels: hold out a human-labelled set, track agreement per batch, and send disagreements or low-confidence cases to a human or frontier model.
  - Translations of customer docs: length-ratio or round-trip checks plus human review before publishing.
- (inferred) "Free" local runs still cost wall-clock time and machine heat. Running them overnight or in batches through the Ollama API with structured output, then auto-gating as above, is the practical shape. Nothing found measures this on Apple Silicon.

### Gaps
- No credible engineering write-up of overnight/bulk local-model jobs (docstrings, translation, labeling) with measured quality on Apple Silicon.
- No measured docstring-quality study for local models.
