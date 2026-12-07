# Practitioner patterns: a frontier coding agent paired with local or cheaper models

Research date: 2026-12-07. Labels used: "(search summary)" means the claim comes from a search-engine summary of the cited page, not from a full fetch of it. "Low-weight" marks vendor marketing, SEO pages or anecdotal posts. "Inferred" marks a conclusion with no direct source.

## 1. Aider: architect/editor mode, --weak-model, published benchmarks, and Ollama guidance

### Takeaway
Aider's architect/editor mode is the most thoroughly benchmarked "strong model plans, second model writes the edits" pattern. It set two state-of-the-art results: 85.0% on the 2024 code-editing benchmark (o1-preview as architect with o1-mini or DeepSeek as editor) and 64.0% on the polyglot benchmark (R1 + Sonnet, $13.29, 14x cheaper than o1). Every winning pair used a strong cloud editor. The only fully local pair on the leaderboard (QwQ-32B + Qwen2.5-Coder) scored 26.2%. Aider's own Ollama tests show the old 2k default context silently dropping Qwen2.5-Coder-32B from 71.4% to 51.9%. Aider has been in maintenance mode since August 2025, so the leaderboard stops at November 2025 models.

### Cited Findings
**How the split works**
- Architect mode sends two requests. The main model, acting as architect, proposes how to solve the task. A second request goes to an "editor" model, which turns that proposal into file edits. The cost: "this uses two LLM requests, which can take longer and increase costs." Aider recommends the `editor-diff` and `editor-whole` formats for the editor (`--editor-model`, `--editor-edit-format`). — [Aider docs: chat modes](https://aider.chat/docs/usage/modes.html)
- Motivation: o1 models "are strong at reasoning, but often fail to output properly formatted code editing instructions," so the architect describes the solution freely and the editor handles the formatting. — [Aider blog, 2024-09-26](https://aider.chat/2024/09/26/architect.html)
- `--weak-model`: "Specify the model to use for commit messages and chat history summarization (default depends on –model)". `--auto-accept-architect` defaults to True. `--cache-prompts` defaults to False. — [Aider options reference](https://aider.chat/docs/config/options.html)

**Benchmarks (exact)**
- 2024-09-26, Aider code-editing benchmark (pass rate): o1-preview + o1-mini (whole) 85.0%; o1-preview + DeepSeek (whole) 85.0%; o1-preview + claude-3.5-sonnet (diff) 82.7%; o1-preview solo 79.7%. Sonnet + Sonnet 80.5% vs Sonnet solo 77.4%. Sonnet + DeepSeek 78.9%. GPT-4o + GPT-4o 75.2% vs solo 71.4%. o1-mini + DeepSeek (whole) 71.4% vs o1-mini solo 61.1%. gpt-4o-mini + gpt-4o-mini 60.2% vs solo 55.6%. Aider called the top "whole" pairings "quite slow, so probably not practical for interactive use." No cost figures were given. — [Aider blog, 2024-09-26](https://aider.chat/2024/09/26/architect.html)
- 2025-01-24, polyglot benchmark (percent correct / percent correct edit format / total cost): R1 + Sonnet 64.0% / 100.0% / $13.29; o1 61.7% / 91.5% / $186.5; R1 alone 56.9% / 96.9% / $5.42; Sonnet alone 51.6% / 99.6% / $14.41; DeepSeek V3 48.4% / 98.7% / $0.34. Command: `aider --architect --model r1 --editor-model sonnet`. R1's thinking tokens were not passed to the editor; results that used them "appear to be worse." Other editors did not improve o1 or R1 over their solo scores (o1 + Sonnet did not beat o1). — [Aider blog, 2025-01-24](https://aider.chat/2025/01/24/r1-sonnet.html)
- Polyglot leaderboard (last updated 2025-11-20), all architect pairs: o3 (high) + gpt-4.1 78.2% at $17.55 (2025-06-27); DeepSeek R1 + claude-3-5-sonnet-20241022 64.0% at $13.29 (2025-01-23); **QwQ-32B + Qwen 2.5 Coder Instruct 26.2% at $0 (2025-03-07)**. Solo for comparison: gpt-5 (high) 88.0% at $29.08; o3 (high) 81.3% at $21.23. Open-weight solo entries: Qwen3 235B A22B (diff, no think) 59.6%; Qwen3 32B 40.0% at $0.76; gpt-oss-120b (high) 41.8% at $0.74; DeepSeek-V3.2-Exp (Reasoner) 74.2% at $1.3. Qwen3-Coder and Devstral are not listed. — [Aider leaderboards](https://aider.chat/docs/leaderboards/)

**Ollama and local models**
- Docs: "Ollama uses a 2k context window by default" and silently drops input beyond it. Aider now sets Ollama's context per request to fit the request plus 8k tokens reserved for the reply. It recommends the `ollama_chat/` prefix, `OLLAMA_CONTEXT_LENGTH=8192 ollama serve`, or `num_ctx` in `.aider.model.settings.yml`. The page has no date. — [Aider docs: Ollama](https://aider.chat/docs/llms/ollama.html)
- 2024-11-21, Qwen2.5-Coder-32B-Instruct on Aider's benchmark (completed / correct edit format): Ollama fp16 with 2k default context 51.9% / **46.2%**; Ollama fp16 with 8k+ context 71.4% / 90.2%; Ollama q4_K_M (8k+) 66.9% / 94.0%; Ollama q2_K (8k+) 61.7% / 91.7%; mlx-community 4bit 72.2% / 88.7%; mlx-community 8bit 72.2% / 92.5%; Deepinfra BF16 72.2% / 94.7%. Ollama "silently truncates" by discarding the oldest messages, with "catastrophic effects on performance, without throwing obvious hard errors." Aider has defaulted Ollama to 8k since v0.65.0. Each result is a single run (about ±1-2%). — [Aider blog, 2024-11-21](https://aider.chat/2024/11/21/quantization.html)

**Maintenance status (superseded-risk flag)**
- Third-party trackers report v0.86.0 (2025-08-09) as the last feature release, with only a 0.86.2 patch on 2026-02-12, and a community fork, aider-ce ("cecli"), on PyPI. Low-weight: not checked against GitHub directly. — [rywalker.com research note](https://rywalker.com/research/aider); [PyPI aider-ce](https://pypi.org/project/aider-ce/0.92.0/)

### Inferences
- The data supports "cheap editor" only when the editor is a capable cloud model. A weak or local editor lowers the result: compare the local QwQ + Qwen2.5 pair at 26.2% with Qwen3 32B solo at 40.0% (inferred from the leaderboard; the models differ, so this is not a controlled comparison).
- On the polyglot run, the cost win came from a cheap architect (R1) plus a capable editor (Sonnet), not from a cheap editor. Reading it as "frontier plans, cheap model edits" over-reads the evidence (inferred).
- For the reader's 48 GB M4 Pro, the MLX 4-bit and 8-bit results (72.2%) suggest quantization costs little on Apple Silicon for a 32B coder, provided context is large enough (inferred from 2024 data; newer models are not benchmarked).

### Gaps
- No Aider benchmark of a frontier architect with a *local* 30B-class editor (e.g., Sonnet + Qwen3-Coder-30B). The leaderboard has no Qwen3-Coder entry.
- No wall-clock timings were published for architect pairs.
- Aider's model-warnings page (edit-format compliance warnings for unknown models) was not fetched.

## 2. Cline, Roo Code, Kilo Code: per-mode models, orchestrator subtasks, and local-model guidance

### Takeaway
Cline officially supports separate Plan and Act models, with examples such as Opus plan + Sonnet act. For local models it recommends Qwen3 Coder 30B A3B with a "compact prompt" (about 10% of the full system prompt, at the cost of losing MCP tools and other features). Roo Code's per-mode "sticky models" and Orchestrator/Boomerang subtasks were the clearest "orchestrator delegates to cheaper workers" design in IDE agents, but Roo Code shut down on 2026-05-15. Kilo Code (a Roo fork) and the community fork Zoo Code carry the design forward. None of the three publishes measured savings for mixed-model setups.

### Cited Findings
**Cline**
- Plan/Act split: enable "Use different models for Plan and Act." The docs describe the idea as "a stronger reasoning model for planning and a faster model for implementation." Example configurations: cost optimization (Plan GLM 4.6, Act Grok Code Fast); maximum quality (Plan Claude Opus, Act Claude Sonnet); speed (Plan Gemini 3 Flash, Act Cerebras). Conversation history carries across modes. No savings are quantified. — [Cline docs: Plan & Act](https://docs.cline.bot/core-workflows/plan-and-act)
- Local-model blog (Nick Baumann, 2025-08-28): recommends Qwen3 Coder 30B A3B Instruct (256k native context), MLX build on Apple Silicon, 4-bit for most users (5/6-bit with spare memory). Run on a "36B RAM Mac" (likely 36 GB). Set LM Studio and Cline context to 262,144. Leave KV-cache quantization off because it "can persist context between tasks." "Use compact prompt" is about 10% of the full system prompt but loses MCP tools, Focus Chain and MTP. Without compact prompt the model can become unresponsive. The post recommends cloud models for very large repos and multi-hour refactors. No tokens/sec or quality numbers. — [Cline blog: local models](https://cline.bot/blog/local-models)
- Official local-model overview (undated): enable "Use Compact Prompt" under Settings → Features. RAM tiers: 16-32GB "Small/quantized models", 32-64GB "Mid-size coding models", 64GB+ larger models and context. "Start a new task when context gets too large." — [Cline docs: running models locally](https://docs.cline.bot/running-models-locally/overview)
- Cline's AMD guide: 32 GB RAM → Qwen3 Coder 30B 4-bit, 32K context, compact prompt ON; 64 GB → 8-bit, 128K, compact OFF (search summary). — [Cline blog: local models on AMD](https://cline.bot/blog/local-models-amd)
- Cline's Ollama docs note that Ollama models often default to a 2048-token context, "insufficient for many Cline requests" (search summary). — [Cline docs: Ollama](https://docs.cline.bot/provider-config/ollama)

**Roo Code (shut down; superseded)**
- Roo Code announced its shutdown on 2026-04-21/22. The shutdown took effect 2026-05-15: Cloud and Router were shut down, the extension repo was archived, and the company pivoted to the cloud agent "Roomote." Successors named: Zoo Code (community fork) and Cline. Kilo Code is an earlier fork (search summary). — [Roo Code blog: sunsetting](https://roocode.com/blog/sunsetting-roo-code-extension-cloud-and-router); [Kilo comparison page (vendor, low-weight)](https://kilo.ai/compare/roo-code-shutdown-roomote)
- Per-mode models: Roo docs said each mode could use a different model and Roo switched models when modes changed (example: Gemini for Architect, Claude Sonnet for Code). "Sticky Models" remembered the last model per mode (search summary). — [Roo docs: using modes](https://docs.roocode.com/basic-usage/using-modes); [Roo docs: custom modes](https://docs.roocode.com/features/custom-modes)
- Orchestrator/Boomerang (archived docs): the parent pauses and starts a subtask in another mode via `new_task`. The subtask gets only the `message` text ("It does not automatically inherit the parent's context") and returns only the `attempt_completion` result summary. By default the Orchestrator cannot read or write files, call MCP tools or run commands, to avoid "context poisoning." The page gives no guidance on cheaper models per subtask. — [Roo docs (archived mirror): Boomerang tasks](https://roocodeinc.github.io/Roo-Code/features/boomerang-tasks)

**Kilo Code**
- Official local-model page: local models "often do not support advanced features such as prompt caching, computer use, and others." "The performance of local models can vary significantly." The page gives no specific model recommendations. — [Kilo docs: using local models](https://kilo.ai/docs/advanced-usage/local-models)
- For custom and local models, set `limit.context` and `limit.output`. Without them "automatic context management is disabled" (search summary). — [Kilo docs: custom models](https://kilo.ai/docs/code-with-ai/agents/custom-models)
- The Ollama provider docs say smaller models may be enough for secondary features such as Enhance Prompt or commit-message generation, and context is set via "Context Window Size (num_ctx)" (search summary). — [Kilo docs: Ollama](https://kilo.ai/docs/providers/ollama)

### Inferences
- Cline's Plan/Act split is a clean way to keep planning on a frontier model and run Act on local Qwen3-Coder. But the compact prompt that local models need removes MCP tools, so a local Act model loses the integrations a platform engineer relies on (inferred from the Cline blog).
- Roo/Kilo-style orchestrators pass only a short instruction down and a summary back. That is the same context-isolation property as Claude Code subagents, but the summary is the only verification surface (inferred).

### Gaps
- No measured cost or quality data for Cline Plan(cloud)+Act(local), Roo per-mode mixes, or Kilo orchestrator mixes.
- Zoo Code's current docs and Kilo's orchestrator-with-cheaper-model guidance were not fetched.
- No Cline issue-tracker evidence was gathered on local-model failures (a dev.to post reports a Qwen2.5-Coder JSON tool-call loop with Cline + Ollama; not fetched, low-weight).

## 3. Goose (Block, now under the Agentic AI Foundation): lead/worker, toolshim, measured local results

### Takeaway
Goose shipped the most explicit "lead plans, worker executes" multi-model setting and an Ollama "toolshim" (a small local model that converts text into tool calls). Block's own March 2025 benchmark found native tool calling beat toolshims in every size class. The best local model, qwen2.5-coder:32b, scored 0.80 against 1.00 for Claude 3.5 Sonnet. Lead/worker has since been removed, and so has the Planning Mode that replaced it.

### Cited Findings
- Lead/worker (superseded): the lead model handles "planning, decision-making, and big-picture direction" and the worker handles execution. Suggested pairings include "GPT-4o + local models: Privacy-focused builds where data stays in-house." No measured results. The page is now marked outdated: "Lead/Worker mode has been removed, and the Planning Mode that replaced it has also been removed"; it points to a multi-model guide. — [Goose blog, Ebony Louis, 2025-08-11](https://goose-docs.ai/blog/2025/08/11/llm-tag-team-lead-worker-model)
- Env-var reference: `GOOSE_LEAD_TURNS` = "Number of initial turns using the lead model before switching to the worker model," default 3. Fallback defaults: 2 consecutive failures, then 2 turns back on the lead. Timeouts, auth errors and outages are retried without triggering fallback (search summary). This conflicts with the 2025-08-11 blog, which describes the turns setting as "How many attempts the worker model gets before pulling in the lead." — [Goose env vars](https://block.github.io/goose/docs/guides/environment-variables)
- Toolshim (experimental): `GOOSE_TOOLSHIM=true`. The interpreter defaults to `mistral-nemo` on Ollama, overridable via `GOOSE_TOOLSHIM_OLLAMA_MODEL`. It recommends `OLLAMA_CONTEXT_LENGTH=32768`. `<think>` tags can break parsing (search summary). — [Goose docs: tool shim](https://goose-docs.ai/docs/guides/tool-shim)
- "Goose Vibe Check" benchmark (Alice Hau, 2025-03-31): 8 tasks × 3 runs, single-turn. Scores: claude-3-5-sonnet 1.00; claude-3-7-sonnet 0.94; claude-3-5-haiku 0.91; gpt-4o 0.81; **qwen2.5-coder:32b (Ollama, local) 0.80**; qwq (local) 0.77; qwen2.5:32b 0.64; qwen2.5-coder:14b 0.51; llama3.3:70b q4_K_M 0.47; the best toolshimmed model 0.48 (deepseek-r1 + mistral-nemo shim). Findings: "Closed models currently lead". Native tool calling beat toolshims in every size class. Toolshimmed models "invoke fewer tool calls," so shims are "not sufficient in their current implementation." Ollama's 2048 default context is insufficient (the system prompt alone is about 1,000 tokens); try `OLLAMA_CONTEXT_LENGTH=28672` and 8-bit quantization for tool use. Internal conflict: the text says toolshim models never exceeded 41%, while the table shows 0.48. — [Goose blog, 2025-03-31](https://goose-docs.ai/blog/2025/03/31/goose-benchmark)
- Follow-up: newer models (Llama 4, DeepSeek V3 0324) again showed "challenges with effective tool calling performance" (search summary). — [Goose blog: finetuning toolshim, 2025-04-11](https://goose-docs.ai/blog/2025/04/11/finetuning-toolshim)
- 2026 direction: built-in local inference (llama.cpp), with tool calling either native (e.g., Gemma 4) or emulated via the toolshim (search summary). — [Goose blog, 2026-04-24](https://goose-docs.ai/blog/2026/04/24/use-goose-with-built-in-local-inference)

### Inferences
- Goose's removal of lead/worker (and then of Planning Mode) is evidence that turn-count model switching was not a durable product pattern. The page gives no reason, so the cause is unknown (inferred).
- Toolshims add a second local model with its own failure surface. Block's own data shows they lower tool-call counts and scores (directly supported). For Claude Code, the equivalent risk is routing tool-heavy turns to a local model.

### Gaps
- No measured cost or quality data for lead/worker. No published reason for its removal.
- The current Goose multi-model guide was not fetched.

## 4. OpenCode, Codex CLI, Continue, Zed, VS Code Copilot BYOK: which splits each supports and what the docs warn

### Takeaway
Most harnesses now offer some per-task model setting: per-agent models (OpenCode, Zed subagent and compaction models), utility-model overrides (VS Code `chat.utilityModel`), or per-role models (Continue chat/autocomplete/embed). Codex runs fully local with `--oss` but needs a context window of at least 64k. The shared warnings are context length, tool-calling support, and that inline completions or hosted features don't run on BYOK or local setups. The most mature "local does B" split is still Continue-style local autocomplete and embeddings beside cloud chat.

### Cited Findings
**OpenCode**
- Built-in agents: Build (primary, "Default coding agent"), Plan (primary, read-only planning), General and Explore (subagents), plus hidden `compaction`, `title` and `summary` agents. Any agent can set `model: provider/model#variant`. "A subagent uses its configured model, or inherits the parent session's model when none is configured." The docs give no guidance on cheaper models. — [OpenCode docs: agents](https://opencode.ai/docs/agents/)
- Local providers: Ollama (127.0.0.1:11434), LM Studio (127.0.0.1:1234) and vLLM are auto-discovered. "Discovered models advertise text input and output, but not vision or tools". For vLLM, tool calling depends on `--enable-auto-tool-choice`/`--tool-call-parser`. Custom models fall back to an assumed 200,000-token context and 32,000-token output limit unless `limit` is set. — [OpenCode docs: models](https://opencode.ai/docs/models/)
- The `small_model` option (historically used for titles and summaries) did not appear on the current config or models pages. Its status is unverified, possibly replaced by the hidden title/summary agents (inferred). — [OpenCode docs: config](https://opencode.ai/docs/config/)

**Codex CLI**
- `codex --oss` runs against a local provider. `--local-provider lmstudio|ollama` or the `oss_provider` config setting picks Ollama or LM Studio (search summary). — [OpenAI Codex docs: advanced config](https://developers.openai.com/codex/config-advanced)
- Ollama's Codex integration: `ollama launch codex`, or `codex --oss -m gpt-oss:120b`. "Use a context window of at least 64k tokens for Codex." Web search through the Ollama profile "is executed by Ollama" and needs `ollama signin`; it can be disabled with `-c 'web_search="disabled"'`. — [Ollama docs: Codex](https://docs.ollama.com/integrations/codex)
- LM Studio serves Codex via its OpenAI-compatible `POST /v1/responses` (search summary). One forum report of an LM Studio + gpt-oss-20b config producing no response (anecdotal, low-weight). — [LM Studio docs: Codex](https://lmstudio.ai/docs/integrations/codex); [OpenAI community thread](https://community.openai.com/t/how-can-codex-cli-be-used-with-oss-models-in-lm-studio/1356708)

**Continue**
- Roles in `config.yaml`: chat, edit, apply, autocomplete, embed, rerank (the default for an entry is chat/edit/apply/summarize). One file can mix a cloud chat model with a local autocomplete model (search summary). — [Continue docs: model roles](https://docs.continue.dev/customize/model-roles/intro)
- Autocomplete: Qwen2.5-Coder 1.5B and 7B (via Ollama) are the recommended open models. Codestral is the recommended hosted option, and "Closed models are slightly better than open models." Chat models like GPT-5 or Claude "are not trained with this prompt format" and "won't generate useful completions." Thinking models are not recommended (use `think: false` for Qwen3). — [Continue docs: autocomplete](https://docs.continue.dev/customize/deep-dives/autocomplete)

**Zed**
- Per-feature models: `agent.subagent_model` (subagents otherwise inherit the parent's model) and `agent.compaction_model` ("should have a context window at least as large as the thread's primary model"). `agent.inline_assistant_model`, `agent.commit_message_model` and `agent.thread_summary_model` are listed without descriptions. — [Zed docs: agent settings](https://zed.dev/docs/ai/agent-settings)
- Local providers: llama.cpp, LM Studio, Ollama and generic OpenAI-compatible servers. Edit Prediction has its own provider setup. For Ollama, "By default, Zed uses `4096` tokens." — [Zed docs: use a local model](https://zed.dev/docs/ai/use-a-local-model)

**VS Code Copilot BYOK (page dated 12/2/2026)**
- The built-in Ollama provider is deprecated; install the official Ollama extension. "BYOK applies to the chat experience and utility tasks only." You "cannot currently connect a local model for inline suggestions". "For a model to be available when using agents in chat, it must support tool calling". `chat.utilityModel` and `chat.utilitySmallModel` can point utility tasks (titles, commit messages) at a local model. "Local models might not use the same safety filters" as Copilot's cloud models. Business/Enterprise admins can disable BYOK. The Local harness will be removed in February 2027. — [VS Code docs: model providers](https://code.visualstudio.com/docs/agent-customization/model-providers)

### Inferences
- Across these tools, a local model is most trusted for low-stakes, latency-tolerant side tasks: autocomplete, titles, commit messages, compaction or summaries. Full agentic Act/Build loops on local models come with the most caveats (inferred from the docs above).
- Several harnesses (OpenCode, VS Code utility models, Zed compaction) let you send summarization to a separate model. That is the same slot Claude Code reserves for its Haiku-class background model (inferred).

### Gaps
- No vendor in this group publishes measured cost or quality data for its mixed-model settings.
- Codex has no documented "local model for subagents" setting in the pages fetched.
- Continue's current product status (CLI/hub pivot) and its embeddings recommendation were not verified.

## 5. Claude Code: every documented way to send work to another model, practitioner add-ons, and comparison with the reader's plugin

### Takeaway
Officially, Claude Code routes work to other *Claude* models through subagent `model` fields, `CLAUDE_CODE_SUBAGENT_MODEL`, `opusplan`, the advisor tool, skill/command `model` frontmatter, and prompt-type hooks. Anthropic says it "doesn't support routing Claude Code to non-Claude models through any gateway." Local and non-Anthropic models get in by three other routes:
- replacing the whole backend (`ANTHROPIC_BASE_URL` → Ollama ≥0.14, or claude-code-router);
- MCP servers that call another model (Houtini LM, PAL, gemini-mcp-tool, OpenAI's Codex plugin);
- hooks that block or rewrite tool calls (deny with a reason Claude sees, `updatedInput`, PostToolUse `updatedToolOutput`).

The reader's plugin (a PreToolUse hook that blocks large reads and returns a local model's cited answer) matches the best-evidenced pattern here: keep bulky input out of the frontier context, the "Minion" and Houtini `code_task_files` shape. Full-backend replacement with small local models has repeated failure reports.

### Cited Findings
**Built-in model routing (Claude models only)**
- Subagent `model`: `sonnet`/`opus`/`haiku`/`fable`, a full model ID, or `inherit`. Resolution order: per-invocation `model` parameter → the definition's `model` → `CLAUDE_CODE_SUBAGENT_MODEL` → the parent's model. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (v2.1.257+) forces one model on every subagent. Built-ins: Explore runs on the parent model (on subscriptions, the `opus` alias) and "is not fixed to Haiku"; override it by defining a subagent named `Explore` with `model: haiku`. `claude-code-guide` and `web-fetch` run on Haiku. "Control costs by routing tasks to faster, lower-cost models like Haiku." Subagents "return only the summary." A subagent's context window is "sized by its own model, not the parent's." — [Claude Code docs: subagents](https://code.claude.com/docs/en/sub-agents)
- `opusplan`: "uses `opus` during plan mode, then switches to `sonnet` for execution." Alias env vars: `ANTHROPIC_DEFAULT_{OPUS,SONNET,HAIKU,FABLE}_MODEL`. "`ANTHROPIC_BASE_URL` changes where requests are sent, not which model answers them." — [Claude Code docs: model config](https://code.claude.com/docs/en/model-config)
- `ANTHROPIC_SMALL_FAST_MODEL` is described as "deprecated." The `haiku` alias is the background model, set via `ANTHROPIC_DEFAULT_HAIKU_MODEL`. — [Claude Code docs: prompt caching](https://code.claude.com/docs/en/prompt-caching)
- Advisor tool (experimental; Anthropic API, Claude Platform on AWS, or Anthropic-managed Google Cloud only): a cheaper main model consults a stronger advisor "before committing to an approach, when an error keeps recurring, and before declaring a task done." Enable it with `/advisor opus`, the `advisorModel` setting or `--advisor`. Suggested pairings include "Haiku main + Opus advisor" and "Sonnet main + Opus advisor." The advisor must rank at or above the main model. Toggling `/advisor` does not invalidate the main prompt cache, but "Each advisor call processes the full transcript anew." — [Claude Code docs: advisor](https://code.claude.com/docs/en/advisor)
- Advisor measurements (Anthropic blog, 2026-04-09). Sonnet + Opus advisor: +2.7 points on SWE-bench Multilingual, with an 11.9% lower "cost per agentic task." Haiku + Opus advisor: 41.2% on BrowseComp vs 19.7% solo, costing "85% less per task" than Sonnet but trailing Sonnet solo by 29% in score. Thinking was off in the BrowseComp and Terminal-Bench runs. Beta header `advisor-tool-2026-03-01`. Anthropic presents it as the inverse of an orchestrator that delegates to cheaper workers. — [Claude blog: the advisor strategy](https://claude.com/blog/the-advisor-strategy)
- Prompt-type hooks send a prompt "to a Claude model for single-turn evaluation"; `model` defaults to "the model Claude Code uses for background functionality." Agent hooks (experimental) spawn a verifying subagent. HTTP hooks POST the event JSON to a URL and accept the same JSON decision schema. — [Claude Code docs: hooks](https://code.claude.com/docs/en/hooks)

**Hooks that preprocess, deny with a reason, or rewrite**
- PreToolUse `permissionDecision`: allow/deny/ask/defer. `permissionDecisionReason`: "For `"deny"`, shown to Claude." `updatedInput` "Replaces the entire input object" (permission rules are re-checked against it). `additionalContext` adds text beside the tool result. Exit code 2 feeds stderr to Claude as the block reason. — [Claude Code docs: hooks](https://code.claude.com/docs/en/hooks)
- PostToolUse `updatedToolOutput` "Replaces the tool's output with the provided value before it is sent to Claude," for built-in and MCP tools (`updatedMCPToolOutput` covers MCP only). Caveats: the tool has already run, telemetry captures the original output, and a shape mismatch can deliver the original result. — [Claude Code docs: hooks](https://code.claude.com/docs/en/hooks)
- The costs page recommends hook preprocessing: "Instead of Claude reading a 10,000-line log file to find errors, a hook can grep for `ERROR`… reducing context from tens of thousands of tokens to hundreds". It includes a PreToolUse `updatedInput` example that pipes `npm test|pytest|go test` through `tail -n 100`. It also says "Delegate verbose operations to subagents" and "specify `model: haiku`" for simple subagent tasks. Enterprise average: "around $13 per developer per active day and $150-250 per developer per month," under $30/active day for 90% of users. Agent teams use "approximately 7x more tokens than standard sessions" when teammates run in plan mode. — [Claude Code docs: costs](https://code.claude.com/docs/en/costs)

**Prompt caching when models change**
- "Each model has its own cache. Switching models recomputes the entire request even when the content is identical." Every `opusplan` plan-mode toggle "is a model switch and starts a fresh cache." A skill or command whose `model` differs from the session's makes that turn a model switch (with `context: fork` it goes to a subagent with its own cache instead). Subagents build their own cache, with a 5-minute TTL by default even on subscriptions. A gateway that strips `cache_control` markers bills "your entire conversation history… as uncached input on every turn." — [Claude Code docs: prompt caching](https://code.claude.com/docs/en/prompt-caching)

**Gateways and full-backend replacement**
- "Anthropic doesn't endorse, maintain, or audit third-party gateway products, and doesn't support routing Claude Code to non-Claude models through any gateway." `allowedProviders: ["customEndpoint"]` (v2.1.285+) pins a managed machine to one gateway. — [Claude Code docs: LLM gateway](https://code.claude.com/docs/en/llm-gateway)
- Ollama v0.14.0+ implements the Anthropic Messages API (blog 2026-01-16; secondary sources give a 2026-01-12 release date). It lists tool calling, streaming, extended thinking and vision. Recommended local models: `gpt-oss:20b` and `qwen3-coder`. Context: at least 32K in the blog vs "64k+" in the integration docs (conflict). — [Ollama blog](https://ollama.com/blog/claude); [Ollama docs: Claude Code](https://docs.ollama.com/integrations/claude-code)
- Ollama setup: `ollama launch claude`, or `ANTHROPIC_AUTH_TOKEN=ollama`, `ANTHROPIC_API_KEY=""`, `ANTHROPIC_BASE_URL=http://localhost:11434`. "Hosted WebSearch and advanced tool controls are not fully supported." **Data-locality warning:** the same docs show `ANTHROPIC_BASE_URL=https://ollama.com` and `:cloud` model tags, which send prompts to Ollama's cloud. — [Ollama docs: Claude Code](https://docs.ollama.com/integrations/claude-code)
- claude-code-router: "a local model gateway and control plane for coding agents" on `127.0.0.1:3456`, with conditional routing, rewrites, retries and fallback models. 38.5k stars, v3.1.6. The per-request-type route keys (background/think/longContext) were not visible on the landing page. — [GitHub: claude-code-router](https://github.com/musistudio/claude-code-router)

**MCP servers and plugins that call other models (practitioner add-ons)**
- Houtini LM: Claude is "the architect" and the other model (local LM Studio/Ollama/vLLM, or cloud) "the drafter." Suggested delegation: reviews, second opinions, test stubs, docstrings, boilerplate, commit messages, format conversion, mock data. Claude keeps architecture, file I/O, tests and multi-file refactors. `code_task_files` reads files itself "so the source never enters Claude's context." Self-reported savings on real TypeScript files: 95% on a code review (1,352 lines: 14,466 → 769 tokens); 95% on an architecture review (2,022 lines); 86% on an external repo review (581 lines); 91% on a code explanation (833 lines). The headline "93.3%" doesn't match its own table average (91.75%). Caveats: local inference is "typically 3-30x slower"; MCP clients often time out around 60 s, so it recommends roughly 500–900 output tokens per call; `<think>` blocks are stripped; model loads take "minutes," so it suggests rather than swaps models; a fallback to OpenRouter is optional (data-locality risk). — [Houtini LM README](https://raw.githubusercontent.com/houtini-ai/lm/HEAD/README.md)
- Practitioner write-up on building it: routing matters because the right model may not be loaded, and think-block stripping is required (search summary). — [dev.to, Richard Baxter](https://dev.to/richardbaxter/making-a-local-llm-mcp-server-deterministic-model-routing-think-block-stripping-and-the-problems-5bmj)
- PAL MCP (formerly Zen MCP, 11.9k stars) connects Claude Code to Gemini, OpenAI, Grok, OpenRouter and Ollama ("Local models (free)"). Tools: `consensus`, `codereview`, `planner`, and `clink`, which calls other agent CLIs (Gemini CLI, Codex CLI, Claude Code) as subagents that return "only final results." "Context revival" lets other models "remind" Claude after a reset. No measured savings. — [GitHub: pal-mcp-server](https://github.com/BeehiveInnovations/pal-mcp-server)
- gemini-mcp-tool (2.3k stars) lets Claude Code send large files and directories (via `@` paths) to Gemini's large context "to save tokens"; no measured numbers. **Superseded flag:** its README says Google retired the Gemini CLI for free/AI Pro/Ultra users on 2026-06-18, and the tool now defaults to the experimental Antigravity CLI (`agy`). This sends code to Google, not a local model. — [GitHub: gemini-mcp-tool](https://github.com/jamubc/gemini-mcp-tool)
- OpenAI's official Codex plugin for Claude Code (released around 2026-03-30/31) adds `/codex:review`, `/codex:adversarial-review` and `/codex:rescue` (delegation). It calls the local `@openai/codex` binary, and reviews run on OpenAI's infrastructure (search summary). — [codex-plugin-cc README](https://raw.githubusercontent.com/openai/codex-plugin-cc/HEAD/README.md); [Gigazine, 2026-03-31](https://www.gigazine.net/gsc_news/en/20260331-claude-code-codex-plugin)
- Other local-delegation MCP servers have the same "senior model plans, local model types" shape: local-llm-mcp, mcp-local-llm, local-llm-delegation-mcp (LiteLLM), helix-agent (Ollama; Claude reviews the local draft). No independent benchmarks (search summary; low-weight). — [Glama: local-llm-mcp](https://glama.ai/mcp/servers/rxa30twyvv); [dev.to: helix-agent](https://dev.to/tsunamayo7/stop-burning-api-tokens-auto-route-claude-code-tasks-to-local-ollama-models-31o9)

### Inferences
- **Comparison with the reader's plugin:**
  - The plugin (PreToolUse deny on large Read → the local model answers one question with citations) is a hook-based version of Hazy Research's "Minion" protocol, where the local model holds the long document and the cloud model asks questions. It is also close to Houtini's `code_task_files`, whose self-reported savings are 86–95% on reviews and explanations of 581–2,022-line files. Neither source measured this exact wiring (inferred).
  - It already uses the two documented hook levers: a deny reason that Claude sees, and keeping raw content out of context. It runs a model outside Claude, which prompt-type hooks cannot do (inferred from the hook docs).
  - Design alternatives the docs support:
    - **PostToolUse `updatedToolOutput`:** let the Read run, then replace its output with a local summary. This skips the extra deny turn, but the hook doesn't know Claude's question, so the answer can't be targeted (inferred).
    - **HTTP hook to a localhost service** wrapping Ollama, instead of a command hook (inferred).
    - **PreToolUse `updatedInput`** on Bash to pre-filter CI logs, `terraform plan` or `kubectl` output, as in the docs' test-output example (inferred).
  - What it does not cover that others do:
    - Minions-style decompose → parallel local subtasks → aggregate, for very long inputs. Hazy reports local models degrade with long context and multi-step instructions (Section 6).
    - Advisor or `opusplan` escalation within Claude models.
    - A cheap-Claude tier: a Haiku subagent can run read-heavy exploration without leaving Anthropic's data path. That is cheaper than Sonnet but not local, so the employer's data rule would not apply (inferred).
  - The "boilerplate from a reference file" feature matches Houtini's recommended delegation list (boilerplate, test stubs) and the Böckeler finding that local models do best on small, pre-planned tasks. Keep the frontier model as reviewer (inferred).
- **Cost logic for a ~$120/month, mostly-Sonnet user:**
  - Savings come from fewer input tokens per turn, because cached history is re-read every turn. Prefer offloads that keep bulky text out of the main context permanently over mid-session model switches, which invalidate the cache (inferred from the prompt-caching and costs docs).
  - The two-turn pattern (deny → Claude asks the MCP/local tool) adds requests but each is small. It pays off for large files and logs, not small files. Houtini reports about 250 tokens of tool-call overhead that wipes out savings on tiny tasks (inferred plus cited).
- **Full-backend replacement** (`ANTHROPIC_BASE_URL` → Ollama) is officially unsupported, and repeated reports say small local models fail on Claude Code's large tool set (Section 7). The routing decision should stay at the tool or hook level, not the API level (inferred).
- **Employer data rule:** several add-ons can silently egress — Ollama `:cloud` tags or `ANTHROPIC_BASE_URL=https://ollama.com`, Codex web search via the Ollama profile, Houtini's OpenRouter fallback, PAL's cloud providers, and gemini-mcp-tool. Pin local endpoints and models explicitly (inferred from the cited docs).

### Gaps
- No published, measured A/B of Claude Code with vs without a local-model offload hook or MCP. All savings numbers are vendor or self-reported (Houtini) or about other systems (Minions).
- claude-code-router's per-request-type routing (background/think/longContext, subagent model tags) could not be verified from the fetched page; the docs live at ccrdesk.top (not fetched).
- No Anthropic statement found on running the Haiku/background slot against a local model while the main model stays on Anthropic (mixed-provider sessions). Issue reports (Section 7) show the background Haiku calls 404 when the whole backend is Ollama.

## 6. Named engineers, research groups, and conference talks on hybrid local + frontier workflows

### Takeaway
Through late 2026, the most-cited engineers either do not use local models to drive coding agents (Simon Willison, December 2025: no local model handled Bash tool calls reliably enough to trust) or blame runtime and harness polish more than model quality (Armin Ronacher, May 2026). Thoughtworks practitioners find local models usable only for small, pre-planned tasks, often planned by a bigger model. The only measured local+cloud savings come from research outside coding: Hazy Research's Minions (97.9% of cloud accuracy at 17.5% of cost on long-document QA). Hazy itself says cloud models still lead on coding. Amp, a commercial agent, shows the "cheap executor + strong reviewer" pattern working but losing on complex tasks.

### Cited Findings
**Simon Willison**
- 2025-12-31: "local models got good, but cloud models got even better." Coding agents need "a reasoning model that can perform reliable tool calling invocations dozens if not hundreds of times." "I have yet to try a local model that handles Bash tool calls reliably enough for me to trust that model" (to operate a coding agent); hosted frontier models remain his daily drivers. — [simonwillison.net, 2025-12-31](https://simonwillison.net/2025/Dec/31/the-year-in-llms/)
- 2026-09-27: Qwen 3.8 27B (August 2026, a 17 GB download) was "the first time I ran a model on my laptop which felt almost competitive with what was going on on the frontier." Its default "high" reasoning took 21 minutes for one pelican drawing ("a terrible default"). His agentic projects in 2026 still used frontier models (Claude Fable 5 in Claude Code; GPT-5.6 in Codex). No hybrid workflow is described. — [simonwillison.net, 2026-09-27](https://simonwillison.net/2026/Sep/27/2026-in-llms-so-far/)
- Subagents guide (undated): subagents can run "potentially also using faster and cheaper models such as Claude Haiku." He warns against going "overboard" with dozens of specialist subagents: "Your root coding agent is perfectly capable of debugging or reviewing its own output." — [Agentic Engineering Patterns: subagents](https://simonwillison.net/guides/agentic-engineering-patterns/subagents/)
- 2025-07-31: Qwen3-Coder-30B-A3B in LM Studio called a "very solid choice" for a local coding model (search summary). — [simonwillison.net, 2025-07-31](https://simonwillison.net/2025/Jul/31/qwen3-coder-flash/)

**Armin Ronacher**
- 2026-05-08, "Pushing Local Models With Focus And Polish." Local agents fall short on polish, not model quality: no tool-parameter streaming in most local runtimes (you can't see an edit or bash command until the call completes), uncertain chat templates, reasoning-token handling, tool-call parsing, whether advertised context is real, whether KV/prompt caching works for agent workloads, quantization choice, and fragmentation across llama.cpp/Ollama/LM Studio/MLX/Transformers/vLLM. Recommendation: pick one model, one serving path and one hardware configuration and polish it. He built pi-ds4 (DeepSeek V4 Flash via ds4.c, Macs with 128 GB+). No measurements. — [lucumr.pocoo.org, 2026-05-08](https://lucumr.pocoo.org/2026/5/8/local-models/)

**Mario Zechner (pi coding agent)**
- 2025-11-30: llama.cpp, Ollama, vLLM and LM Studio each interpret the Completions API differently. "While some harnesses like opencode support self-hosted models, it usually doesn't work well" (he blames the tool-calling layer). Cross-provider handoff is "best-effort": Anthropic thinking traces become `<thinking>`-tagged text, and providers "insert signed blobs… you have to replay," even when switching models within one provider. "Spawning multiple sub-agents to implement various features in parallel is an anti-pattern in my book and doesn't work." — [mariozechner.at, 2025-11-30](https://mariozechner.at/posts/2025-11-30-pi-coding-agent/)

**Thoughtworks / martinfowler.com**
- Birgitta Böckeler, "Experiences with local models for coding" (undated in the fetched text; it references Qwen3.6 and an M5 Pro, so 2026, inferred). Hardware: M3 Max 48 GB and M5 Pro 64 GB, plus a colleague on a 48 GB MacBook. Models via LM Studio: qwen3.6-35b-a3b Q4_K_M, gemma-4-26b/31b 4-bit MLX, qwen3-coder-next Q4_K_M. Harnesses: OpenCode and Pi. "Claude Sonnet planned a game that the local model then coded." Automated evals: Qwen3.6 35B 2/2 on one task but failed 5 of 7 runs on another. The model never called the browser tool it was given for self-checking. Qwen Coder Next crashed on a follow-up message. Local models are "not a plug-and-play type of experience yet." Her default setup: qwen3.6-35b-a3b 4-bit with reasoning disabled, maximum context, used for "small, straightforward tasks, often pre-planned by a larger model." Her colleague's takeaway: "code review is super important." — [martinfowler.com: experiences](https://martinfowler.com/articles/exploring-gen-ai/local-models-for-coding-experiences.html)
- Draft memo, 2026-06-16 (no byline in fetched text): context "has to be set to at least 32K, if not 64K." Keep models around 15–25 GB "for comfort" on 48 GB. Claude Code was avoided because it "would burden the context window." Malformed tool calls are common (e.g., `file.path` instead of `filePath`); models loop in reasoning; JavaScript fails more than Python. "small models are definitely a lot more viable for auto complete than agentic use." — [martinfowler.com: local models for coding](https://martinfowler.com/articles/exploring-gen-ai/local-models-for-coding.html)
- Rahul Garg, "The Orchestrator's Tax" (2026-07-16): "the real value of a subagent is what it keeps out of that context, not how fast it runs." Costs: context pollution from pulling transcripts, duplicated orientation when agents split work that needs the same knowledge, and coordination. One session's four subagents finished in about 12 min of wall-clock vs about 25 if serialized (a hypothetical estimate). He had no per-call token accounting. Two to four agents per wave were calibrated on Claude Sonnet 5. — [martinfowler.com, 2026-07-16](https://martinfowler.com/articles/orchestrator-tax.html)
- Thoughtworks Technology Radar Vol. 35 (2026-11-04), "Subagents for better context management": ring **Trial**. "We've used cheaper models for subagents handling narrow tasks such as research." It is in Trial because the benefit "hasn't been measured systematically"; the evidence is "practitioners' accounts… without detailed token accounting." — [Thoughtworks Radar](https://www.thoughtworks.com/radar/techniques/subagents-for-better-context-management)

**Hazy Research (Stanford) and Ollama: Minions**
- 2025-02-24 (Avanika Narayan, Sabri Eyuboglu, Dan Biderman). In Minion, a local 1–8B model holds the long document and chats with the cloud model, and the document never goes to the cloud: "3.3% of the cloud cost while maintaining 87%" of performance. In MinionS, the cloud model decomposes the task and writes chunking code, the local model runs subtasks in parallel, and the cloud model aggregates: "97.9% of the accuracy of remote-only solutions while costing just 17.5% as much" (5.7x). Benchmarks: FinanceBench, LongHealth, QASPER. Local models below 3B were not effective. Failure modes: long context and "complex, multipart instructions." — [Hazy Research blog, 2025-02-24](https://hazyresearch.stanford.edu/blog/2025-02-24-minions)
- 2026-05-15 retrospective (Jon Saad-Falcon, Avanika Narayan). Local and cloud are "complements." Minion reached 87.9% at 30.4x lower cost. A hybrid local-cloud router cut energy, compute and cost by 60–80% vs a batched cloud baseline. 88.7% of single-turn chat and reasoning queries were answerable by some local LM with ≤20B active parameters. "cloud models still hold an edge on coding tasks," and coding "wants a specific collaboration protocol." Ollama, AMD and Docker integrated the protocol. No MCP or coding-agent integration is described. — [Hazy Research retrospective, 2026-05-15](https://hazyresearch.stanford.edu/blog/2026-05-15-minions-to-openjarvis-retrospective)

**Conference talks**
- AI Engineer World's Fair 2026 panel "State of the Union: Why Local, Why Now" (Nader Khalil, Alex Cheema/EXO Labs, Matthew Berman, Ahmad Osman, Joseph Nelson/Roboflow). Berman's own mix: a top model (Fable), "Sonnet as a workhorse," and local models for work "less sensitive to latency." The page suggests the strongest model plans while smaller or local models take coding subtasks. Cheema: use frontier models "during the transition." Osman: collect traces to decide which recurring tasks to move to which model. No coding-specific measurements. — [ai.engineer talk page](https://www.ai.engineer/talks/KB41dTlX1Uc-state-union-why-local-why-now)

**Amp (Sourcegraph; Thorsten Ball's team)**
- 2025-11-07, rush mode (Haiku 4.5): "Token-by-token, it's 67% cheaper and 50% faster than `smart`." One small task took 37 s and $0.12 (44% faster, 77% cheaper). A complex refactor took rush "2x longer" and was only 19% cheaper; on complex tasks it "may not reach a solution at all." The oracle and other subagents work in rush. — [Amp news: rush mode](https://ampcode.com/news/rush-mode)
- 2026-05-21, rush 2.0 replaced Haiku 4.5 with GPT-5.5 (no reasoning). Internal evals: 44% success vs 39%, $0.58 vs $0.44 per task, 1:32 vs 2:59 average time; deep mode solved 58%. The old rush "made more mistakes and required more attempts." Recommended pattern: "use rush to build, and use the oracle to plan, criticize, or review." — [Amp news: rush 2.0](https://ampcode.com/news/rush-2.0)
- Superseded: Amp later replaced smart/deep/rush/large with "low, medium, high, ultra," each with an oracle (search summary). — [Amp news: the dial](https://ampcode.com/news/the-dial)

**Geoffrey Huntley**
- He proposed subagents as fresh, cloned context windows and reported Claude 3.7 output quality "clips at the 147k-152k mark" of its 200k window (search summary; not fetched). No source found where he recommends cheaper or local models for subagents. — [ghuntley.com/subagents](https://ghuntley.com/subagents/)

### Inferences
- The engineers converge on what a local model is for: small, bounded, pre-planned edits; autocomplete; and summarizing or extracting from bulky inputs. None of them reports running a local model as the agent's main tool-calling loop day to day (inferred from Willison, Böckeler, the June 2026 memo, Ronacher and Zechner).
- The most transferable measured result for the reader's use case (big file + one question → short answer) is Minion/MinionS. It was measured on financial, medical and scientific documents with GPT-4o-era cloud models, not on code or logs (inferred).
- Amp's two rush generations are the clearest production evidence that a cheaper executor loses its savings on complex work because it needs more attempts. The same risk applies to delegating Go or Terraform changes to a local model (inferred).

### Gaps
- Hamel Husain: no source found on hybrid local+frontier coding workflows; a hamel.dev note on Amp exists but was not fetched.
- Thorsten Ball's own essay "Agents for the agent" (2025-06-10) was not fetched; Amp posts are company posts, not bylined in the fetched text.
- No conference recording with measured hybrid coding results was found; the World's Fair panel page has no numbers.
- No Ollama-team talk on hybrid coding workflows was found.

## 7. Failure modes reported across patterns

### Takeaway
The recurring failures:
- Silent context truncation in Ollama defaults.
- Tool calls emitted as text, or malformed (worse with toolshims and small models).
- Claude Code's tool and system-prompt load swamping small models (about 11k tokens of tool definitions; 259 tools in one report).
- Slow local inference running into tool timeouts.
- Cheap executors needing more attempts on complex work (hidden re-verification cost).
- Prompt-cache invalidation when the model changes mid-session.

### Cited Findings
**Context truncation**
- The Ollama 2k default "silently truncates," cutting Aider's correct-edit-format rate to 46.2%. — [Aider, 2024-11-21](https://aider.chat/2024/11/21/quantization.html)
- Goose found the 2048 default insufficient (its system prompt is about 1k tokens). — [Goose, 2025-03-31](https://goose-docs.ai/blog/2025/03/31/goose-benchmark)
- The defaults have since changed and the docs disagree. Ollama's context-length page lists VRAM tiers (4k under 24 GiB, 32k for 24–48 GiB, and a fragment saying 256k at ≥48 GiB), while the FAQ says 4096. Zed defaults Ollama to 4096 (search summary for the Ollama pages). — [Ollama docs: context length](https://docs.ollama.com/context-length); [Ollama FAQ](https://docs.ollama.com/faq); [Zed docs](https://zed.dev/docs/ai/use-a-local-model)
- Minimums asked for by harnesses: Codex ≥64k ([Ollama docs](https://docs.ollama.com/integrations/codex)); Claude Code 64k+ ([Ollama docs](https://docs.ollama.com/integrations/claude-code)) vs ≥32K ([Ollama blog](https://ollama.com/blog/claude)); "at least 32K, if not 64K" ([martinfowler.com memo, 2026-06-16](https://martinfowler.com/articles/exploring-gen-ai/local-models-for-coding.html)).

**Tool calling**
- Claude Code issue #25857 (2026-02-15; Claude Code 2.1.42, Ollama 0.15.6, qwen3:8b): the model "outputs plain text instead of tool_use blocks." It works with one tool directly against Ollama, but Claude Code sent 259 tools (17 built-in + 242 MCP). Token counting hit a hardcoded `claude-haiku-4-5-20251001` and returned 404 ("~9+ errors per MCP server"). Closed 2026-02-18 as a duplicate of #7328 (MCP tool filtering), with no fix described. — [GitHub #25857](https://github.com/anthropics/claude-code/issues/25857)
- Classmethod test (2026-01-25; M4 32 GB, Ollama v0.15.1, Claude Code v2.1.15). Tool definitions are "roughly 11,000 tokens." gemma3:4b returned a 400 error ("does not support tools"). qwen2.5-coder 1.5b and 14b printed tool calls as JSON text and created no files. llama3.1:8b got confused by a complex CLAUDE.md. Conclusion: "Claude Code + local models is not practical at this point"; Sonnet-level accuracy is "Impossible with 8B or smaller." — [DevelopersIO](https://dev.classmethod.jp/en/articles/claude-code-ollama-local/)
- Other reports: Claude Code hangs with local Ollama on trivial prompts while direct `/v1/messages` works (#51239); startup hangs over 60 s tied to MCP fetching (#25412); qwen3.5:9b printing tool calls, worked around by pinning Ollama 0.17.5 (search summary). — [GitHub #51239](https://github.com/anthropics/claude-code/issues/51239); [GitHub #25412](https://github.com/anthropics/claude-code/issues/25412); [Ollama #14745](https://github.com/ollama/ollama/issues/14745)
- Malformed calls: wrong parameter names (`file.path` vs `filePath`) were common with local models. — [martinfowler.com memo](https://martinfowler.com/articles/exploring-gen-ai/local-models-for-coding.html)
- A local model never called the browser tool it was given for self-checking. — [Böckeler](https://martinfowler.com/articles/exploring-gen-ai/local-models-for-coding-experiences.html)
- Toolshims lowered tool-call counts and scores. — [Goose, 2025-03-31](https://goose-docs.ai/blog/2025/03/31/goose-benchmark)

**Runtime polish**
- No tool-argument streaming, template and reasoning handling problems, and unknown KV-cache reuse in local runtimes. — [Ronacher, 2026-05-08](https://lucumr.pocoo.org/2026/5/8/local-models/)
- Provider differences in the Completions API; signed reasoning blobs make cross-model handoff "best-effort." — [Zechner, 2025-11-30](https://mariozechner.at/posts/2025-11-30-pi-coding-agent/)
- Cline: KV-cache quantization "can persist context between tasks"; long sessions degrade; no compact prompt → unresponsive. — [Cline blog, 2025-08-28](https://cline.bot/blog/local-models)

**Speed and timeouts**
- Local inference is "3-30x slower" than frontier; MCP clients time out around 60 s. — [Houtini README](https://raw.githubusercontent.com/houtini-ai/lm/HEAD/README.md)
- Böckeler gave up after 8–12 minutes on chart tasks, and Qwen3.6 35B and Gemma 4 31B needed about 15 minutes of back-and-forth on one fix. — [Böckeler](https://martinfowler.com/articles/exploring-gen-ai/local-models-for-coding-experiences.html)
- A default "high" reasoning setting took 21 minutes for a single drawing. — [Willison, 2026-09-27](https://simonwillison.net/2026/Sep/27/2026-in-llms-so-far/)
- Aider's top "whole" architect pairs were "not practical for interactive use." — [Aider, 2024-09-26](https://aider.chat/2024/09/26/architect.html)

**Hidden cost of re-verification and retries**
- Amp rush on a complex refactor took 2x longer and was only 19% cheaper. — [Amp, 2025-11-07](https://ampcode.com/news/rush-mode)
- The old rush "made more mistakes and required more attempts." — [Amp, 2026-05-21](https://ampcode.com/news/rush-2.0)
- Haiku + Opus advisor still trails Sonnet solo by 29%. — [Claude blog, 2026-04-09](https://claude.com/blog/the-advisor-strategy)
- Subagent benefits remain unmeasured. — [Thoughtworks Radar Vol. 35](https://www.thoughtworks.com/radar/techniques/subagents-for-better-context-management)
- Orchestrators pay a context "tax" when they pull transcripts back in. — [Garg, 2026-07-16](https://martinfowler.com/articles/orchestrator-tax.html)

**Prompt-cache invalidation**
- Switching models, `opusplan` toggles, skills with a different `model`, effort changes on most models, and fast-mode toggles all force uncached turns. Toggling the advisor does not. — [Claude Code docs: prompt caching](https://code.claude.com/docs/en/prompt-caching)
- Local providers "often do not support… prompt caching." — [Kilo docs](https://kilo.ai/docs/advanced-usage/local-models)
- Gateways that strip `cache_control` make every turn uncached. — [Claude Code docs: prompt caching](https://code.claude.com/docs/en/prompt-caching)

**Quality drift by language and long sessions**
- JavaScript tasks failed more often than Python. — [martinfowler.com memo](https://martinfowler.com/articles/exploring-gen-ai/local-models-for-coding.html)
- Local models produced a "text wall of doom" and crashes on follow-up turns. — [Böckeler](https://martinfowler.com/articles/exploring-gen-ai/local-models-for-coding-experiences.html)

### Inferences
- For a hook or MCP offload like the reader's, most of the full-agent failure modes do not apply, because the local model makes no tool calls. The remaining risks are context truncation (set `num_ctx` explicitly), slow responses against hook or MCP timeouts, and answer accuracy. A citation-bearing answer that the frontier model can spot-check helps with accuracy (inferred).
- Go and Terraform/YAML may behave differently from the JavaScript and Python tasks tested in these sources. No source measures local-model accuracy on Terraform plans, Kubernetes manifests or CI logs (inferred).

### Gaps
- No source quantifies the re-verification overhead (extra frontier tokens spent checking local output) for any coding offload pattern.
- No failure data specific to Apple M4 Pro or 48 GB runs of Claude Code + local models was found. The closest are a 32 GB M4 (Classmethod) and a 48 GB M3 Max (Thoughtworks).

## 8. Pattern catalog: "frontier model does A, local or cheap model does B"

### Takeaway
Eleven documented patterns, ordered from most to least evidence for the reader's setup:
1. Local model reads bulky input and returns an extract (Minion, Houtini, the reader's hook). Measured outside coding; self-reported for coding.
2. Hook preprocessing with no model at all (Claude Code docs). Cheapest and deterministic.
3. Cheap Claude-tier subagents, advisor and `opusplan` (official; advisor has measured data).
4. Architect/editor (Aider; strong measured data, cloud editors only).
5. Plan/Act per-mode models (Cline; no data).
6. Local autocomplete and embeddings beside cloud chat (Continue; documented, no numbers).
7. Utility and background-task models (VS Code, Zed, OpenCode; no data).
8. Second-opinion or review MCPs (PAL, Codex plugin; no data, cloud egress).
9. Large-context offload to another cloud model (gemini-mcp-tool; superseded backend).
10. Full-backend replacement with a local model (Ollama, claude-code-router; repeated failure reports).
11. Turn-based lead/worker (Goose; removed).

### Cited Findings
- **P1 Bulky input to a local reader.** Frontier A: asks a narrow question, decomposes, aggregates, verifies. Local B: reads the long document or file and answers from it. Wiring: protocol code (Minions), an MCP tool that reads files itself (Houtini `code_task_files`), or a PreToolUse deny hook (the reader). Evidence: MinionS 97.9% accuracy at 17.5% cost; Minion 87% at 3.3% cost (long-document QA, 2025-02-24). Houtini self-reports 86–95% Claude-token savings on reviews and explanations of 581–2,022-line files. Failure modes: long context and multi-step instructions hurt small models; 3–30x slower; MCP timeouts around 60 s. — [Hazy Research](https://hazyresearch.stanford.edu/blog/2025-02-24-minions); [Houtini README](https://raw.githubusercontent.com/houtini-ai/lm/HEAD/README.md)
- **P2 Deterministic preprocessing hooks (no second model).** Frontier A: reasons over the filtered output. B: grep or tail inside a hook. Wiring: PreToolUse `updatedInput` (pipe through `tail -n 100`) or a grep for `ERROR`. Evidence: "reducing context from tens of thousands of tokens to hundreds" (Anthropic's claim, no benchmark). — [Claude Code docs: costs](https://code.claude.com/docs/en/costs)
- **P3 Cheap Claude-tier delegation.** A: Opus or Sonnet plans or advises. B: Sonnet or Haiku executes, explores or runs subagents. Wiring: subagent `model: haiku`, `CLAUDE_CODE_SUBAGENT_MODEL(_FORCE)`, `opusplan`, `/advisor`. Evidence: advisor results of +2.7 points and −11.9% cost (Sonnet + Opus), and 41.2% vs 19.7% on BrowseComp (Haiku + Opus), from 2026-04-09. Failure modes: model switches invalidate the cache (`opusplan` toggles); Haiku + advisor trails Sonnet by 29%. — [Claude Code docs: subagents](https://code.claude.com/docs/en/sub-agents); [Claude Code docs: advisor](https://code.claude.com/docs/en/advisor); [Claude blog](https://claude.com/blog/the-advisor-strategy); [Claude Code docs: prompt caching](https://code.claude.com/docs/en/prompt-caching)
- **P4 Architect/editor.** A: reasons about the change. B: emits edit-format diffs. Wiring: Aider `--architect --editor-model`. Evidence: R1 + Sonnet 64.0% at $13.29 vs o1 61.7% at $186.5 (2025-01-24); local QwQ-32B + Qwen2.5-Coder 26.2% (2025-03-07). Failure modes: two requests (slower, costs more); weak editors hurt. — [Aider blog](https://aider.chat/2025/01/24/r1-sonnet.html); [Aider leaderboards](https://aider.chat/docs/leaderboards/)
- **P5 Plan/Act or per-mode models.** A: Plan mode. B: Act mode. Wiring: Cline's "Use different models for Plan and Act"; Roo sticky models (Roo shut down 2026-05-15). Evidence: none measured. Failure mode: local Act requires the compact prompt, which drops MCP tools. — [Cline docs](https://docs.cline.bot/core-workflows/plan-and-act); [Cline blog](https://cline.bot/blog/local-models)
- **P6 Local autocomplete and embeddings, cloud chat.** A: chat and agent work. B: FIM autocomplete (Qwen2.5-Coder 1.5B/7B) and embeddings. Wiring: Continue roles in `config.yaml`. Evidence: "Closed models are slightly better than open models" for autocomplete; no numbers. Note: VS Code BYOK cannot use local models for inline suggestions. — [Continue docs](https://docs.continue.dev/customize/deep-dives/autocomplete); [VS Code docs](https://code.visualstudio.com/docs/agent-customization/model-providers)
- **P7 Utility and background tasks on a small model.** A: main agent. B: titles, commit messages, summaries, compaction. Wiring: Aider `--weak-model`; VS Code `chat.utilityModel`/`chat.utilitySmallModel`; Zed `agent.compaction_model`, `commit_message_model`, `thread_summary_model`; OpenCode hidden title/summary/compaction agents; Claude Code's Haiku alias (`ANTHROPIC_DEFAULT_HAIKU_MODEL`). Evidence: none measured. Failure modes: Zed says the compaction model needs a context window at least as large as the main model's; with a fully local backend, Claude Code's hardcoded Haiku token-counting calls return 404 (#25857). — [Aider options](https://aider.chat/docs/config/options.html); [Zed docs](https://zed.dev/docs/ai/agent-settings); [GitHub #25857](https://github.com/anthropics/claude-code/issues/25857)
- **P8 Second-opinion, review or delegation MCPs and plugins.** A: Claude orchestrates and decides. B: another model reviews, plans or implements (PAL `consensus`/`codereview`/`clink`; OpenAI Codex plugin `/codex:review`, `/codex:rescue`; Houtini review tasks). Evidence: none independent. Failure mode: data leaves the machine unless the provider is local. — [PAL MCP](https://github.com/BeehiveInnovations/pal-mcp-server); [Codex plugin README](https://raw.githubusercontent.com/openai/codex-plugin-cc/HEAD/README.md)
- **P9 Large-context offload to another cloud model.** A: Claude asks a question. B: Gemini reads the whole codebase. Wiring: gemini-mcp-tool. Evidence: none measured. Superseded: the Gemini CLI was retired for free/Pro/Ultra users on 2026-06-18 (per the README). Not compatible with a local-only data rule. — [gemini-mcp-tool](https://github.com/jamubc/gemini-mcp-tool)
- **P10 Full-backend replacement.** A: none, or a frontier model only via routing. B: a local model runs the whole agent loop. Wiring: `ANTHROPIC_BASE_URL` → Ollama ≥0.14 (`ollama launch claude`), claude-code-router, `codex --oss`. Evidence: no success metrics; failure reports at 8B–14B (#25857, Classmethod). Thoughtworks avoided Claude Code with local models because of context load. Officially unsupported for non-Claude models. — [Ollama blog](https://ollama.com/blog/claude); [Claude Code docs: LLM gateway](https://code.claude.com/docs/en/llm-gateway); [DevelopersIO](https://dev.classmethod.jp/en/articles/claude-code-ollama-local/); [martinfowler.com memo](https://martinfowler.com/articles/exploring-gen-ai/local-models-for-coding.html)
- **P11 Turn-based lead/worker.** A: the first N turns, plus fallback after failures. B: the remaining turns. Wiring: Goose `GOOSE_LEAD_*` env vars. Evidence: none. Superseded: removed, and its replacement Planning Mode was removed too. — [Goose blog](https://goose-docs.ai/blog/2025/08/11/llm-tag-team-lead-worker-model)
- **Commercial cheap-executor + strong-reviewer reference (cloud only).** Amp: rush builds and the oracle plans and reviews. Rush (Haiku 4.5) was 67% cheaper and 50% faster token-by-token, but 2x slower on a complex refactor. Rush 2.0 (GPT-5.5, no reasoning): 44% success vs 58% for deep. — [Amp: rush mode](https://ampcode.com/news/rush-mode); [Amp: rush 2.0](https://ampcode.com/news/rush-2.0)

### Inferences
- Fit with the reader's constraints (Ollama only if data stays on the machine):
  - P1, P2, P6, plus P7 limited to local-capable harness slots, are compatible.
  - P3 is compatible only because it stays inside the reader's existing Anthropic data path.
  - P8 and P9 are compatible only with local backends.
  - P10 is technically local but the least proven.
- Likely high-value targets (inferred; no source measures these workloads):
  - GitHub Actions CI logs and `terraform plan` output: P2 deterministic filters first, then P1 local Q&A for what filters can't reduce.
  - Slack-thread ticket triage: P1-style summarize/classify with frontier review. Hazy's 88.7% figure covers single-turn queries in general, not this domain.
  - Go/Terraform boilerplate from a reference file: local drafting with frontier review, per Houtini's delegation list and Böckeler's "pre-planned by a larger model."
  - Customer-facing Markdown docs: keep final wording on the frontier model, given local models' instruction-following failures.
- On a 48 GB M4 Pro, 30–35B MoE models at 4-bit (about 17–21 GB) fit the "15–25 GB for comfort" guidance (inferred from the memo and Willison's file sizes). Context must be set explicitly. On Apple Silicon the GPU-visible memory is below 48 GiB, so Ollama's VRAM-tier default is uncertain (inferred).

### Gaps
- No controlled study compares P1 (local reader) with P3 (Haiku subagent reader) on cost, latency and answer quality for code or logs.
- No measured data exists for P5–P11 in coding settings.
- No source reports wall-clock impact of the deny → re-ask turn in hook-based offloading.
