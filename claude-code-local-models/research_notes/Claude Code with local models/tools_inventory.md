# Open-source tools for frontier-agent + local-model delegation in coding: verified inventory (checked 2026-12-07)

How to read these notes:
- **GitHub facts were checked on 2026-12-07 with the GitHub CLI.** Commands: `gh api repos/OWNER/REPO` (full_name to catch renames, license SPDX id, stars, archived flag) and `gh api repos/OWNER/REPO/releases/latest`. The last commit date is the newest commit on the default branch (`gh api repos/OWNER/REPO/commits?per_page=1`). The source for these facts is the repo URL in each row.
- **Licenses.** Where GitHub reports `NOASSERTION`, I read the LICENSE file and name the real license. Star counts are rounded.
- **Known issues.** "Known issues" are the top tracker issues by reactions (`gh search issues <keyword> --repo X --sort reactions`), plus title searches where noted.
- **Pattern legend used in the tables:**
  - **P1 swap:** Claude Code's whole agent loop runs on a local model through an Anthropic-API shim.
  - **P2 tier routing:** the frontier model runs the main loop. The Haiku/background tier or subagents go to a local or cheap model.
  - **P3 consult/delegate:** the frontier agent calls a local model as a tool for bounded tasks. The reader's plugin is P3.
  - **P4 retrieval/context reduction:** a local index or embeddings, so less raw text enters the frontier context.
  - **P5 output compression:** filters or a sandbox shrink tool output. No model is needed.
  - **P6 alternative agent** with first-class local-model support.
  - **P7 scriptable local-model CLI.**
- **"All-local" column meaning.** It asks whether the *local-model leg* (and the tool itself) can run with nothing leaving the machine, and what else leaves if not. In P2/P3 setups the frontier leg (Anthropic) is remote by design.

## 1. Routers, proxies and Anthropic-API shims in front of Claude Code, and which request types they can route

### Takeaway
You no longer need a proxy to run Claude Code fully on a local model (P1). Several local inference servers now speak the Anthropic Messages API natively:
- Ollama, since v0.14.0 (2026-01-10)
- LM Studio, since 0.4.1
- llama.cpp server
- mlx-lm server_v2

A router (Claude Code Router v3, LiteLLM, ccproxy, opencodex) is only needed for P2: keeping Sonnet for the main loop while sending the Haiku/background tier or subagents to a local model. There are two caveats:
- Anthropic says it "doesn't support routing Claude Code to non-Claude models through any gateway".
- Ollama's Anthropic API lacks prompt caching, `count_tokens` and `tool_choice`.

### Cited Findings

**Inventory table (GitHub facts checked 2026-12-07)**

| Tool | URL | What it does / pattern | Wiring | License (SPDX) | Latest release (date) / last commit | Stars | Works with Claude Code? | All-local? (what leaves) | Known issues |
|---|---|---|---|---|---|---|---|---|---|
| Ollama Anthropic API + `ollama launch` | https://github.com/ollama/ollama | Local server exposes `/v1/messages`; `ollama launch claude` configures and starts Claude Code. P1 | Built-in API shim + launcher CLI | MIT | v0.40.21 (2026-12-04) | ~189k | Yes, natively | Yes with local models. `:cloud` models, Ollama web search/fetch and the ollama.com endpoint are remote. Claude Code's own telemetry also leaves unless disabled | #13949, #15390, #13939, #17906, #18431, #15287 (below) |
| LM Studio `/v1/messages` | https://lmstudio.ai/docs/integrations/claude-code (CLI: https://github.com/lmstudio-ai/lms) | Desktop app's local server with Anthropic-compatible endpoint. P1 | API shim in app; `lms` CLI | App: not open source (inferred, no app repo); `lms` CLI: MIT | `lms`: no GitHub releases; last commit 2026-12-03 | `lms` ~5.5k | Yes | Yes for inference (inferred) | bug-tracker #1590, #1319, #1342 |
| llama.cpp server | https://github.com/ggml-org/llama.cpp | `llama-server` with `/v1/messages` and `/v1/messages/count_tokens`. P1 | API shim | MIT | v1.1.1 (2026-12-04) | ~138k | Yes (tool use needs `--jinja`) | Yes | not checked |
| mlx-lm `server_v2` | https://github.com/ml-explore/mlx-lm | Experimental Apple-silicon server, OpenAI- and Anthropic-compatible. P1 | API shim | MIT | v0.32.2 (2026-10-16); last commit 2026-12-01 | ~7.9k | Yes (documented env vars) | Yes | not checked |
| Claude Code Router (CCR) | https://github.com/musistudio/claude-code-router | v3 is a desktop "local model gateway and control plane" for many agents. P2 (also P1) | API proxy/router + desktop app + `ccr` CLI | MIT | v3.1.6 (2026-11-21); v3.0.0 was 2026-06-25 | ~38.5k | Yes (CLI and App profiles) | Possible if only local providers are configured (inferred); telemetry not verified | #820, #407 |
| LiteLLM proxy | https://github.com/BerriAI/litellm | Self-hosted gateway translating Anthropic Messages to other providers. P1/P2 | API proxy | MIT outside `litellm/enterprise/` (GitHub: NOASSERTION) | v1.112.2 (2026-12-04) | ~64.7k | Yes (vendor tutorials) | Yes if upstream is local (inferred) | **#47826 supply-chain compromise of 1.107.0**; #20743 |
| ccproxy (starbaser) | https://github.com/starbaser/ccproxy | Claude Code proxy with regex routing rules and a LiteLLM-compatible config, without the LiteLLM runtime. P2 | API proxy (`localhost:4000`) | AGPL-3.0 or commercial dual license (GitHub: NOASSERTION) | v1.2.0 (2025-12-06); last commit 2026-08-10 | ~360 | Yes | Possible (inferred) | not checked |
| opencodex (lidge-jun) | https://github.com/lidge-jun/opencodex | Local gateway that lets Codex, Claude Code and Claude Desktop use other providers, incl. Ollama. P1/P2 | API proxy + launcher (`ocx claude`), dashboard on `localhost:10100` | MIT | v2.100.16 (2026-12-07); created 2026-06-18 | ~18.9k | Yes | Possible with an Ollama upstream (inferred); telemetry not verified | not checked |
| claude-code-proxy (fuergaosi233) | https://github.com/fuergaosi233/claude-code-proxy | Anthropic-to-OpenAI-format proxy; maps haiku/sonnet/opus names to SMALL/MIDDLE/BIG models; supports Ollama. P1/P2 by tier | API proxy (`localhost:8082`) | MIT | no releases; last commit 2026-03-12 | ~2.8k | Yes | Yes with an Ollama upstream (inferred) | not checked |
| claude-code-proxy (1rgs) | https://github.com/1rgs/claude-code-proxy | LiteLLM-based; haiku maps to SMALL_MODEL, sonnet to BIG_MODEL; targets OpenAI, Gemini and Anthropic | API proxy (`localhost:8082`) | **No license file** (GitHub: none) | no releases; last commit 2026-06-23 | ~3.8k | Yes | No local provider in the README | not checked |
| y-router | https://github.com/luohy15/y-router | **ARCHIVED** | — | MIT | no releases; last commit 2026-01-11 | ~380 | — | — | — |
| anthropic-proxy (maxnowack) | https://github.com/maxnowack/anthropic-proxy | **ARCHIVED.** Converted Anthropic requests to OpenAI format for OpenRouter | API proxy | No license | last commit 2025-04-28 | ~420 | — | No (OpenRouter) | — |
| anthropic-proxy-rs | https://github.com/m0n0x41d/anthropic-proxy-rs | Rust Anthropic-to-OpenAI-compatible proxy | API proxy | MIT | v1.2.0 (2026-05-29) | ~100 | Yes (per description) | Possible (inferred) | not checked |
| ccglass | https://github.com/jianshuo/ccglass | Local proxy + web dashboard showing what Claude Code, Codex or Kimi send to the model. Observability, not routing | API proxy | MIT | no releases; last commit 2026-10-11 | ~1.0k | Yes (per description) | Yes (inferred) | not checked |

**Ollama**
- **Release history.** v0.14.0 (published 2026-01-10) added "Anthropic API compatibility: support for the `/v1/messages` API" — [v0.14.0 release](https://github.com/ollama/ollama/releases/tag/v0.14.0). v0.15.0 (2026-01-21) added "A new `ollama launch` command to use Ollama's models with Claude Code, Codex, OpenCode, and Droid without separate configuration" — [v0.15.0 release](https://github.com/ollama/ollama/releases/tag/v0.15.0).
- **Supported Anthropic features:** messages, streaming, system prompts, multi-turn, vision, tools and tool results, thinking, `defer_loading`/`tool_reference` (client-side tool search) and `output_config.effort` — [Ollama Anthropic compatibility doc](https://github.com/ollama/ollama/blob/HEAD/docs/api/anthropic-compatibility.mdx).
- **Not supported:** `/v1/messages/count_tokens`, `tool_choice`, `metadata`, prompt caching (`cache_control`) and the Batches API. "Token counts are approximations based on the underlying model's tokenizer" — [same doc](https://github.com/ollama/ollama/blob/HEAD/docs/api/anthropic-compatibility.mdx).
- **Manual Claude Code setup:** `ANTHROPIC_AUTH_TOKEN=ollama`, `ANTHROPIC_API_KEY=""`, `ANTHROPIC_BASE_URL=http://localhost:11434`. For tools that need default Anthropic model names, alias a model with `ollama cp qwen3-coder claude-3-5-sonnet` — [same doc](https://github.com/ollama/ollama/blob/HEAD/docs/api/anthropic-compatibility.mdx); [Claude Code integration doc](https://github.com/ollama/ollama/blob/HEAD/docs/integrations/claude-code.mdx).
- **Integration doc details** ([Claude Code integration doc](https://github.com/ollama/ollama/blob/HEAD/docs/integrations/claude-code.mdx)):
  - For local models: "Choose a model and set a 64k+ context window."
  - Scripting form: `ollama launch claude --model gemma4:cloud --yes -- -p "..."`. Note the example uses a *cloud* model.
  - Listed capabilities include Subagents, plus Web search and Web fetch "through Ollama".
- **`ollama launch` targets** documented in the repo: `claude`, `codex`, `opencode`, `cline`, `droid`, `pi` — [docs/integrations](https://github.com/ollama/ollama/tree/HEAD/docs/integrations).
- **Open tracker issues on the Claude Code / Anthropic path** (title search):
  - [#13949](https://github.com/ollama/ollama/issues/13949), opened 2026-01-28: "Ollama API Compatibility Issue with Claude Code / Anthropic CLI"
  - [#15390](https://github.com/ollama/ollama/issues/15390), 2026-04-07: "Invalid tool parameters & CPU Fallback"
  - [#13939](https://github.com/ollama/ollama/issues/13939), 2026-01-27: "Timeout Error when running ollama with claude code using qwen3-coder:30b"
  - [#17906](https://github.com/ollama/ollama/issues/17906), 2026-08-21: `/v1/messages` "maps xhigh to high, breaking Qwen3.8 chat templates"
  - [#18431](https://github.com/ollama/ollama/issues/18431), 2026-09-13: system-role messages "hoisted into the system block"
  - [#15287](https://github.com/ollama/ollama/issues/15287), 2026-04-03: compat endpoint "always enables thinking"
  - [#15727](https://github.com/ollama/ollama/issues/15727), 2026-04-21: image blocks dropped for cloud models
- **Closed issues:** [#17961](https://github.com/ollama/ollama/issues/17961) (2026-08-23, "Qwen3.8:27B on Ollama + Claude Code setup having incomplete responses") and [#13997](https://github.com/ollama/ollama/issues/13997) (2026-01-31, `ollama launch` with kimi k2.5 error).

**LM Studio**
- LM Studio 0.4.1 added an Anthropic-compatible `/v1/messages` endpoint. The changelog is dated January 30, 2026 in the search listing; I did not open the changelog page — [LM Studio 0.4.1 changelog](https://lmstudio.ai/changelog/lmstudio-v0.4.1).
- Official Claude Code setup: `lms server start --port 1234`, then `ANTHROPIC_BASE_URL=http://localhost:1234`, `ANTHROPIC_AUTH_TOKEN=lmstudio`, `CLAUDE_CODE_ATTRIBUTION_HEADER=0`, then `claude --model openai/gpt-oss-20b`. The doc advises a model "with more than ~25k context length" and offers LM Link for running the model on a separate rig — [LM Studio Claude Code docs](https://lmstudio.ai/docs/integrations/claude-code).
- **Open issues** on the LM Studio bug tracker:
  - [#1590](https://github.com/lmstudio-ai/lmstudio-bug-tracker/issues/1590), 2026-03-02: 400 error with an image attachment in Claude Code
  - [#1319](https://github.com/lmstudio-ai/lmstudio-bug-tracker/issues/1319), 2025-12-19: "KV Caching broken for MLX on Mac LM Studio 0.3.35"
  - [#1342](https://github.com/lmstudio-ai/lmstudio-bug-tracker/issues/1342), 2025-12-31: Jinja template errors for Qwen3 Coder
- Low-weight third-party claim, unverified: Claude Code's `xhigh` effort is rejected with HTTP 400 by local Anthropic-compatible servers including LM Studio — [mforce/claudely](https://github.com/mforce/claudely). It is consistent with Ollama issue [#17906](https://github.com/ollama/ollama/issues/17906).

**llama.cpp and mlx-lm**
- **llama.cpp:** the server README lists "Anthropic Messages API compatible chat completions" with `POST /v1/messages` and `POST /v1/messages/count_tokens`. It says "Tool use requires `--jinja` flag" and that "no strong claims of compatibility with the Anthropic API spec are made" — [llama.cpp server README](https://github.com/ggml-org/llama.cpp/blob/HEAD/tools/server/README.md).
- **mlx-lm:** `mlx_lm.server_v2` is "an experimental OpenAI- and Anthropic-compatible server". It serves `/v1/messages` and `/v1/messages/count_tokens`. "For Claude Code, set `ANTHROPIC_BASE_URL=http://127.0.0.1:8080`, any `ANTHROPIC_AUTH_TOKEN`, and `CLAUDE_CODE_DISABLE_STRUCTURED_OUTPUTS=1`" — [mlx-lm SERVER_V2.md](https://github.com/ml-explore/mlx-lm/blob/HEAD/mlx_lm/SERVER_V2.md).

**Claude Code Router (CCR) v3: what it can route**
- **Product shape.** CCR is now "a local model gateway and control plane for coding agents" for Claude Code (CLI and App), Codex, Grok CLI, Kimi CLI, Kilo Code, OpenCode, Pi and others. It supports OpenAI Chat/Responses, Anthropic Messages, Gemini and "custom compatible providers". The recommended install is a desktop app — [CCR README](https://github.com/musistudio/claude-code-router). v3.0.0 was published 2026-06-25 — [CCR releases](https://github.com/musistudio/claude-code-router/releases).
- **Main requests and tiers.** A built-in Claude Code route sends **main requests** to the profile's model. Per-profile **Fable / Opus / Sonnet / Haiku model** fields "override each tier individually". There is also a "CCR managed compact" toggle — [CCR Claude Code config doc](https://github.com/musistudio/claude-code-router/blob/HEAD/docs/src/content/docs/en/configuration/agents/claude-code.md).
- **Subagent and workflow auto-routing.** CCR injects configured models and their Descriptions into the `Agent`/`Task` tool description, so Claude Code writes `<CCR-SUBAGENT-MODEL>provider/model</CCR-SUBAGENT-MODEL>` into a spawned agent's prompt. CCR then strips the tag and routes that request. It is enabled only when at least one model has a Description. The doc's example description: "Good for code search, file triage, summaries, small edits, and low-cost parallel Subagents" — [CCR routing doc](https://github.com/musistudio/claude-code-router/blob/HEAD/docs/src/content/docs/en/configuration/routing.md).
- **Custom rules.** Conditions on `request.header` or `request.body`, with request rewrites and per-rule fallback. Node.js script rules receive `input.tokenCount` ("CCR's estimated input token count") and `input.summary.hasImage` — [same doc](https://github.com/musistudio/claude-code-router/blob/HEAD/docs/src/content/docs/en/configuration/routing.md).
- **Open issues** (top by reactions for "ollama"): [#820](https://github.com/musistudio/claude-code-router/issues/820) (2025-09-15, "Cannot read properties of undefined (reading 'image')") and [#407](https://github.com/musistudio/claude-code-router/issues/407) (2025-08-01, provider request).

**LiteLLM**
- **License.** Content under `litellm/enterprise/` uses a separate license; everything else "is available under the MIT license" — [LiteLLM LICENSE](https://github.com/BerriAI/litellm/blob/HEAD/LICENSE).
- **Non-Anthropic models tutorial** ([LiteLLM tutorial](https://docs.litellm.ai/docs/tutorials/claude_non_anthropic_models)):
  - Uses `model_list` aliases.
  - Claude Code's `/model` picker "only keeps gateway models whose id contains `claude` or `anthropic`". Discovery is opt-in with `CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY=1` (Claude Code v2.1.129+).
  - Warns that with a smaller real window "the client will keep filling context the provider will then reject".
  - The page's provider list does not mention Ollama.
- LiteLLM publishes a Claude Code feature-compatibility matrix that it says is regenerated daily. This is from a search snippet; I did not open the page — [LiteLLM Claude Code compatibility](https://docs.litellm.ai/docs/claude_code_compatibility).
- **Security incident** — [LiteLLM issue #47826](https://github.com/BerriAI/litellm/issues/47826):
  - Issue #47826 (2026-10-21, closed): "the `litellm==1.107.0` wheels on PyPI contain a credential stealer".
  - The Docker tags `latest`, `main-latest` and `main-stable` pointed to "the v1.107.0 stealer image" until they were yanked.
  - Stated root cause: "the release was built from the lookalike repo `Berri-AI/litellm`".
  - Interim advice: "Pin `v1.106.2` by digest".
- Bug [#20743](https://github.com/BerriAI/litellm/issues/20743) (2026-02-09, closed): "Claude Code not working with Vercel models due to 'thinking' error".

**Other proxies**
- **fuergaosi233/claude-code-proxy** supports "OpenAI, Azure OpenAI, local models (Ollama), and any OpenAI-compatible API". Mapping: "haiku" goes to `SMALL_MODEL`, "sonnet" to `MIDDLE_MODEL`, "opus" to `BIG_MODEL`. Launch with `ANTHROPIC_BASE_URL=http://localhost:8082 claude` — [README](https://github.com/fuergaosi233/claude-code-proxy).
- **1rgs/claude-code-proxy** runs "all via LiteLLM". `BIG_MODEL` and `SMALL_MODEL` map sonnet and haiku to OpenAI or Gemini models — [README](https://github.com/1rgs/claude-code-proxy).
- **ccproxy:** "CCProxy is dual-licensed under the GNU Affero General Public License v3.0 (AGPLv3) for open source use and a commercial license" — [ccproxy LICENSE](https://github.com/starbaser/ccproxy/blob/HEAD/LICENSE). It uses `ANTHROPIC_BASE_URL=http://localhost:4000`, "regex-matched override rules", and "LiteLLM itself is not a runtime dependency" — [ccproxy README](https://github.com/starbaser/ccproxy).
- **opencodex:** "a lightweight local gateway between your coding tools and your model providers". It lists Ollama among providers; `ocx claude` "starts the proxy if needed and launches Claude Code through it" — [opencodex README](https://github.com/lidge-jun/opencodex).

**Claude Code side: what decides routing and what leaves the machine**
- **Anthropic's stance.** "Anthropic doesn't endorse, maintain, or audit third-party gateway products, and doesn't support routing Claude Code to non-Claude models through any gateway." Also: "a gateway that doesn't forward [new capabilities] breaks the corresponding features" — [Claude Code LLM gateway doc](https://code.claude.com/docs/en/llm-gateway).
- **Pinning the endpoint.** Managed settings can set `allowedProviders: ["customEndpoint"]`, so Claude Code "refuses a session pointed anywhere else" (requires v2.1.285+) — [same doc](https://code.claude.com/docs/en/llm-gateway).
- **Gateway protocol requirements.** The Anthropic Messages format needs `/v1/messages`, with `/v1/messages/count_tokens` optional. The gateway must forward `anthropic-beta` and `anthropic-version` headers. Claude Code prepends an attribution block (client version + conversation fingerprint) to the system prompt. "From Claude Code v2.1.181, the block is stable for the lifetime of a conversation when requests route through a custom base URL" — [Claude Code gateway protocol doc](https://code.claude.com/docs/en/llm-gateway-protocol).
- **Tier variables.** `ANTHROPIC_DEFAULT_HAIKU_MODEL` is the "Model ID that the `haiku` alias resolves to, also used for background functionality". `ANTHROPIC_SMALL_FAST_MODEL` is "[DEPRECATED]" — [Claude Code env-vars reference](https://code.claude.com/docs/en/env-vars).
- **Other model variables** ([Claude Code model config doc](https://code.claude.com/docs/en/model-config)):
  - `ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL`, `ANTHROPIC_DEFAULT_FABLE_MODEL` and `CLAUDE_CODE_SUBAGENT_MODEL` exist.
  - Subagents inherit the session model unless `model` is set in their definition.
  - "`ANTHROPIC_BASE_URL` changes where requests are sent, not which model answers them".
- **Claude Code telemetry** ([Claude Code data-usage doc](https://code.claude.com/docs/en/data-usage)):
  - Metrics are "Default on" for the Claude API column; opt out with `DISABLE_TELEMETRY=1`. Metrics "never include your code, prompts, or file paths".
  - `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` disables all non-essential traffic at once.
  - Session quality surveys and the WebFetch domain safety check default on for every provider. Disable them with `CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY=1` and `skipWebFetchPreflight: true`.
  - The defaults table has no column for a custom `ANTHROPIC_BASE_URL`.

### Inferences
- **Swap mode cannot be partial.** With `ANTHROPIC_BASE_URL` pointed straight at Ollama, LM Studio, llama.cpp or mlx-lm, *every* request goes to the local server: main loop, Haiku/background and subagents. Keeping Sonnet for the main loop while moving background work or subagents local needs a router that sends different tiers to different upstreams (CCR v3, LiteLLM, ccproxy, opencodex, fuergaosi233's proxy). That puts Anthropic traffic through a third-party proxy, which Anthropic does not support for non-Claude models.
- **CCR's description-driven subagent routing** is the most direct P2 mechanism for Claude Code today. Sonnet picks a model per spawned subagent from descriptions you write.
- **Long-context and image routing** in CCR v3 needs a Node.js script rule (`tokenCount`, `hasImage`); there is no named setting for it.
- **Ollama lacks prompt caching** (`cache_control`). On a laptop, every turn re-processes Claude Code's large system prompt and tool list, which fits the timeout and incomplete-response issues above (#13939, #17961). Ollama's own "64k+ context" advice points the same way.
- **Swap mode still sends some data to Anthropic.** It is not automatically "all data local": Claude Code still makes non-essential calls (metrics, surveys, WebFetch preflight) unless `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` and the related settings are set. Also, Ollama's `launch` examples default to cloud models and Ollama web search. Both need explicit pinning to local models and env flags to satisfy an "Ollama only if all data stays local" rule.
- **Proxies are high-value supply-chain targets** because they hold provider credentials. The LiteLLM 1.107.0 incident argues for pinning by digest or version and preferring single-binary or no-dependency shims, such as the native server endpoints, when only P1 is needed.
- **ccglass can audit egress.** Putting it in front of Claude Code would show exactly what a given setup sends.

### Gaps
- **Pre-v3 CCR routing keys unconfirmed.** The `Router` keys from v1/v2 (`background`, `think`, `longContext`, `longContextThreshold`, `webSearch`, `image`) appeared neither in the README at the last pre-v3 README commit (2026-06-19) nor in v3 docs. I could not confirm whether they still work.
- **Telemetry defaults not checked** for CCR, LiteLLM, opencodex and ccproxy.
- **LM Studio app license:** no license page was fetched, so the app's license status is inferred.
- **LiteLLM's Ollama provider** was not verified this session; the Claude Code tutorial page doesn't mention Ollama.
- **Claude Code metrics with a non-Anthropic base URL:** whether metrics default on in that case is not stated in the data-usage table.
- **Docker Model Runner and LMDeploy** also publish Claude Code guides (seen only in search results: https://docs.docker.com/guides/claude-code-model-runner/, https://lmdeploy.readthedocs.io/en/latest/intergration/claude_code.html); I did not verify them.

## 2. MCP servers and plugins that let Claude Code consult another (local) model (P3)

### Takeaway
The closest public analogs to the reader's plugin are:
- **houtini-lm:** an MCP server. Files are read by the server and "never enter Claude's context window". The author measured 93.3% savings over one session.
- **local-llm-mcp:** a tiny, new, MCP-based "intern".
- **RTK pipelines:** "Hand big file reads to a cheaper model you choose", the only hook-based analog. RTK says this works in Claude Code "with your API key"; I found no evidence it can target a local Ollama model.

Other findings:
- PAL MCP supports Ollama via `CUSTOM_API_URL`, but its default branch has had no commit since 2025-12-15.
- gemini-mcp-tool is cloud-only and uses a non-commercial license.
- No Minions MCP server exists; the Minions repo's MCP code is an MCP *client*.

### Cited Findings

**Inventory table (GitHub facts checked 2026-12-07)**

| Tool | URL | What it does / pattern | Wiring | License (SPDX) | Latest release (date) / last commit | Stars | Works with Claude Code? | All-local? (what leaves) | Known issues |
|---|---|---|---|---|---|---|---|---|---|
| houtini-lm | https://github.com/houtini-ai/houtini-lm | Delegates bounded tasks (review, explain, boilerplate) to local or cloud LLMs; `code_task_files` reads files server-side. P3 | MCP server (Node 22.5+) | Apache-2.0 | GitHub release v2.8.0 (2026-03-18); last commit 2026-10-25 | ~125 | Yes | Yes with a local endpoint only (also supports OpenAI, OpenRouter, cloud) | #47 (open), #9 |
| local-llm-mcp (HenryLinyy) | https://github.com/HenryLinyy/local-llm-mcp | "senior model decides, local model types"; text-only intern plus a RAM valve. P3 | MCP server; `setup.sh` registers it with Claude Code and Codex | MIT | no releases; created 2026-06-30, last commit 2026-07-01 | 3 | Yes | Yes (Ollama / LM Studio) | none |
| PAL MCP Server (formerly zen-mcp-server) | https://github.com/BeehiveInnovations/pal-mcp-server (old zen-mcp-server URL redirects) | Multi-model consult, review and planning tools; `clink` bridges to other AI CLIs. P3 | MCP server (uvx) | Apache-2.0 (LICENSE file; GitHub: NOASSERTION) | v9.8.2 (2025-12-15); **last default-branch commit 2025-12-15** | ~11.9k | Yes | Yes only if configured with nothing but `CUSTOM_API_URL=http://localhost:11434/v1` | #381, #145, #185 |
| LMStudio-MCP | https://github.com/infinitimeless/LMStudio-MCP | Health check, chat/text completions and embeddings against LM Studio (`localhost:1234/v1`). P3 | MCP server | MIT | v1.2.1 (2026-11-09) | ~175 | Yes (built for Claude) | Yes | not checked |
| ollama-mcp (rawveg) | https://github.com/rawveg/ollama-mcp | Exposes the full Ollama SDK as 14 MCP tools; hybrid local + Ollama Cloud (web search/fetch via cloud). P3 | MCP server | **AGPL-3.0** | v2.1.0 (2025-11-10); last commit 2026-08-13 | ~180 | Yes (any MCP client) | Yes if cloud tools are unused | not checked |
| Ollama-mcp (NightTrek) | https://github.com/NightTrek/Ollama-mcp | Ollama MCP server | MCP server | **No license** | no releases; last commit 2026-11-09 | ~75 | Yes (MCP) | Yes (inferred) | — |
| mcp-ollama (emgeee) | https://github.com/emgeee/mcp-ollama | Ollama MCP server | MCP server | MIT | no releases; **last commit 2025-02-05 (stale)** | ~35 | Yes (MCP) | Yes (inferred) | — |
| gemini-mcp-tool | https://github.com/jamubc/gemini-mcp-tool | Lets Claude call Gemini CLI, now defaulting to Antigravity CLI (`agy`) for its large context. P3 (cloud) | MCP server (`npx`) | **"MIT License (Non-Commercial)"**, custom (GitHub: NOASSERTION) | v1.1.8 (2026-06-18) | ~2.3k | Yes: `claude mcp add gemini-cli -- npx -y gemini-mcp-tool` | **No:** prompts and files go to Google | — |
| consult-llm (formerly consult-llm-mcp) | https://github.com/raine/consult-llm | Consult other frontier models via API keys or CLI backends (Gemini CLI, Codex CLI, Cursor CLI...). P3 (cloud) | Skills + CLI (repo renamed from `-mcp`) | MIT | v3.0.42 (2026-12-04) | ~150 | Yes | No local backend found in README | — |
| codex-mcp-server (tuannvm) | https://github.com/tuannvm/codex-mcp-server | Wraps Codex CLI as an MCP server. P3 | MCP server | **No license** | v1.4.10 (2026-04-10) | ~650 | Yes | Only if Codex runs `--oss` (inferred, unverified) | — |
| Minions (HazyResearch) | https://github.com/HazyResearch/minions | Protocol + library: a small local model reads long context, a cloud model supervises. P3 variant | Python library/apps; **not** an MCP server for Claude Code | MIT | no releases; last commit 2026-03-12 | ~1.4k | No direct integration found | Local leg local; remote leg is a cloud API | — |
| Suber-Agent-Team | https://github.com/stephenpham68/Suber-Agent-Team | "offloads Claude Code sub-agents to a cheap model (Haiku / any OpenAI- or Anthropic-compatible...)" | MCP server | MIT | no releases; last commit 2026-06-05 | 4 | Yes (per description) | Depends on endpoint | — |
| aider-mcp-server (disler) | https://github.com/disler/aider-mcp-server | Delegates coding to Aider | MCP server | **No license** | **last commit 2025-05-21 (stale)** | ~310 | Yes | Only if Aider uses local models (inferred) | — |

Reverse-direction bridges such as [patruff/ollama-mcp-bridge](https://github.com/patruff/ollama-mcp-bridge) (~980 stars, MIT, last push 2025-04-20) and [jonigl/ollama-mcp-bridge](https://github.com/jonigl/ollama-mcp-bridge) give Ollama models access to MCP tools. They do not let Claude Code delegate to Ollama (descriptions from GitHub search, 2026-12-07).

**houtini-lm** (all from the [houtini-lm README](https://github.com/houtini-ai/houtini-lm))
- **Purpose:** "an MCP server that lets Claude (or any MCP client) hand bounded work to another model - a local LLM on your GPU, OpenAI's latest GPT models, a LiteLLM router, OpenRouter or a cheap cloud API".
- **Mechanism:** "When Claude delegates a review with `code_task_files`, the source files are read by the houtini-lm process and sent straight to the other model, so they never enter Claude's context window at all."
- **Author-measured savings** (direct read vs delegated, tokens):

  | Task | Direct | Delegated | Saved |
  |---|---|---|---|
  | Code review, 1,352 lines | 14,466 | 769 | 95% |
  | Architecture review, 2,022 lines | 20,014 | 983 | 95% |
  | External repo review, 581 lines | 5,344 | 741 | 86% |
  | Code explanation, 833 lines | 8,678 | 744 | 91% |

  "That averages out at 93.3% saved across the session." Small tasks save little because "the tool call overhead (around 250 tokens)" is comparable.
- **Backends:** LM Studio, Ollama, vLLM, SGLang, llama.cpp, a LiteLLM router or cloud APIs. It looks for LM Studio on `localhost:1234` first.
- **Open issue** [#47](https://github.com/houtini-ai/houtini-lm/issues/47) (2026-11-02): "json_schema fallback doesn't trigger on Ollama's 'structured output is unavailable' (501)". Closed: [#9](https://github.com/houtini-ai/houtini-lm/issues/9) (auto-router sent requests to a deleted model).

**local-llm-mcp (HenryLinyy)** — [local-llm-mcp README](https://github.com/HenryLinyy/local-llm-mcp)
- Built for a 24 GB Mac where "local models cheerfully ate all of it". It adds a "RAM valve that refuses a local call" when memory is short.
- "The intern only ever returns text — it can't read your repo, edit a file, or run a command."
- `bash setup.sh` registers it with Claude Code and Codex, with Ollama or LM Studio as backends.

**PAL MCP**
- Providers listed: "Gemini · OpenAI · Anthropic · Grok · Azure · Ollama · OpenRouter · DIAL · On-Device Model". It advertises "Local Model Support - Run Llama, Mistral, or other models locally for complete privacy and zero API costs" and the `clink` tool that "connects external AI CLIs" — [PAL README](https://github.com/BeehiveInnovations/pal-mcp-server).
- `.env.example`: `CUSTOM_API_URL=http://localhost:11434/v1  # Ollama example`, `CUSTOM_API_KEY=` "Empty for Ollama", with longer timeouts "when pointing at localhost" — [PAL .env.example](https://github.com/BeehiveInnovations/pal-mcp-server/blob/HEAD/.env.example).
- **Issues:**
  - Open [#381](https://github.com/BeehiveInnovations/pal-mcp-server/issues/381) (2026-01-03): "How to set up pal mcp server with local ollama gpt-oss:20b"
  - Open [#145](https://github.com/BeehiveInnovations/pal-mcp-server/issues/145): "Support Multiple Custom API Endpoints"
  - Closed [#185](https://github.com/BeehiveInnovations/pal-mcp-server/issues/185): `.env` not loaded when run via uvx

**gemini-mcp-tool** (from the [gemini-mcp-tool README](https://github.com/jamubc/gemini-mcp-tool) and [LICENSE](https://github.com/jamubc/gemini-mcp-tool/blob/HEAD/LICENSE))
- The README states that "On **2026-06-18**, Google retired the Gemini CLI for free, Google AI Pro, and Google AI Ultra users". The tool "now defaults to Antigravity CLI (`agy`)", whose backend is "experimental".
- "tool execution isn't sandboxed in `-p`".
- The LICENSE heading is "MIT License (Non-Commercial)".

**Minions**
- "Minions is a communication protocol that enables small on-device models to collaborate with frontier models in the cloud. By only reading long contexts locally, we can reduce cloud costs". It supports `lemonade`, `ollama` and `tokasaurus` local servers — [Minions README](https://github.com/HazyResearch/minions).
- `minions/minions_mcp.py` imports `mcp.ClientSession` and `stdio_client`, so it is an MCP *client* that gives the local minion tools — [minions_mcp.py](https://github.com/HazyResearch/minions/blob/HEAD/minions/minions_mcp.py).

**RTK pipelines (hook-based P3)** — [RTK README](https://github.com/rtk-ai/rtk)
- Pipelines can "Hand big file reads to a cheaper model you choose. The file never enters your agent's context (Claude Code, with your API key)".
- "A pipeline can rewrite commands and send content to the models it declares, so read its file before you install it."

### Inferences
- **What sets the reader's plugin apart.** It intercepts large reads *automatically* with a hook and enforces a short, cited answer. houtini-lm, local-llm-mcp, LMStudio-MCP and PAL all depend on Claude *choosing* to call an MCP tool. RTK pipelines are the only hook-based delegation found, and their documented target is an API model.
- **Config drift risk.** houtini-lm and PAL can mix local and cloud backends. Under an "all data local" rule, a misconfigured key or alias could send code to a cloud API; the configuration needs pinning.
- **Licensing red flags for employer use:** no-license repos (NightTrek Ollama-mcp, codex-mcp-server, aider-mcp-server, 1rgs proxy), gemini-mcp-tool's non-commercial terms, and rawveg/ollama-mcp's AGPL-3.0.
- **PAL's maintenance status is uncertain.** It has ~11.9k stars but no default-branch commit or release for ~12 months as of 2026-12-07 (pushed_at 2026-11-23 suggests activity on other branches only).

### Gaps
- **No Minions MCP server for Claude Code was found.** GitHub repo search for "minions mcp local model" returned nothing, and the HazyResearch MCP code is client-side.
- **RTK pipelines and local models:** a code search of rtk-ai/rtk for "ollama" matched only `src/filters/ollama.toml`, which is a filter for the `ollama` CLI's output, not a pipeline backend.
- **houtini-lm versions:** GitHub Releases (v2.8.0) lag the README's 3.x features. The npm version and date were not checked.
- **No independent benchmark** of P3 delegation savings or answer quality was found beyond the authors' own numbers.

## 3. Context reducers usable with local models (P4)

### Takeaway
- **Serena** (LSP symbols, no model needed) and **code-index-mcp** (tree-sitter, Go supported) can run fully local today.
- **claude-context** can use Ollama embeddings, but its documented quickstart uses Zilliz Cloud and OpenAI keys, and a "fully offline install guide" request has been open since 2025-08-15.
- **Published token-saving numbers are few.** claude-context claims "~40% token reduction" at equal retrieval quality. Serena publishes qualitative agent testimonials, not a percentage.

### Cited Findings

**Inventory table (GitHub facts checked 2026-12-07)**

| Tool | URL | What it does / pattern | Wiring | License (SPDX) | Latest release (date) / last commit | Stars | Works with Claude Code? | All-local? (what leaves) | Known issues |
|---|---|---|---|---|---|---|---|---|---|
| claude-context (Zilliz) | https://github.com/zilliztech/claude-context | Semantic code search; embeddings via OpenAI, VoyageAI, Ollama or Gemini; vector DB is Milvus or Zilliz Cloud. P4 | MCP server | MIT | no releases; last commit 2026-11-24 | ~12.8k | Yes (`claude mcp add claude-context ...`) | Only with Ollama embeddings + a self-hosted Milvus. The documented default sends code chunks to embedding and vector-DB clouds | #162 (open), #226, #215 (open) |
| Serena (Oraios) | https://github.com/oraios/serena | LSP-backed symbol retrieval and symbolic editing for 40+ languages (or a JetBrains backend). P4 | MCP server | GPL-3.0-or-later (app) + MIT (SolidLSP component) (GitHub: NOASSERTION) | v2.1.0 (2026-10-19); last commit 2026-12-04 | ~32k | Yes (Claude Code, Codex, OpenCode, Gemini CLI named) | Yes (no LLM needed; language servers run locally; inferred) | #494 (closed), #802 |
| code-index-mcp | https://github.com/johnhuang316/code-index-mcp | Tree-sitter indexing for 10 languages incl. Go; fallback for 50+ file types. P4 | MCP server | MIT | v2.17.1 (2026-07-27) | ~1.0k | Yes (`~/.claude.json` config shown) | Yes (inferred; no embeddings or cloud) | not checked |
| mcp-local-rag | https://github.com/shinpr/mcp-local-rag | Local RAG over PDF, DOCX, Markdown and text. P4 | MCP server | MIT | v0.23.5 (2026-12-07) | ~440 | Yes (Claude Code config in README) | Yes after first install (downloads npm package + embedding model) | not checked |
| probe (probelabs) | https://github.com/probelabs/probe | Local code search (details not verified) | CLI/MCP (not verified) | Apache-2.0 | v0.6.0-rc347 (2026-11-11) | ~750 | not verified | not verified | not checked |
| ast-grep-mcp | https://github.com/ast-grep/ast-grep-mcp | Structural code search via ast-grep (details not verified) | MCP server | MIT | no releases; last commit 2026-11-05 | ~500 | not verified | Yes (inferred) | not checked |

**claude-context** (from the [claude-context README](https://github.com/zilliztech/claude-context))
- "Claude Context needs a vector database. You can sign up on Zilliz Cloud to get an API key." Quickstart examples use `MILVUS_ADDRESS=your-zilliz-cloud-public-endpoint` and `OPENAI_API_KEY`.
- "Embedding Providers: OpenAI, VoyageAI, Ollama, Gemini".
- "Claude Context MCP achieves ~40% token reduction under the condition of equivalent retrieval quality."
- **Issues:**
  - Open [#162](https://github.com/zilliztech/claude-context/issues/162) (2025-08-15): "Update Docs: Fully offline install guide"
  - Closed [#226](https://github.com/zilliztech/claude-context/issues/226): "search_code fails despite successful indexing"
  - Open [#215](https://github.com/zilliztech/claude-context/issues/215): "Indexing error: Error validating collection creation"

**Serena**
- **License:** "SolidLSP under the MIT License and the Serena application under GPL-3.0-or-later … any distribution that combines both … is as a whole subject to the terms of GPL-3.0-or-later" — [Serena LICENSE](https://github.com/oraios/serena/blob/HEAD/LICENSE).
- **Evaluation:** an "~20 routine coding tasks" prompt, reported as agent quotes such as "Opus 4.6 (high) in Claude Code on a large Python codebase". The quote says cross-file renames, moves and reference lookups that "would cost me 8–12 careful, error-prone steps collapse into one atomic call". Full methodology is in the docs — [Serena README](https://github.com/oraios/serena); [Serena evaluation docs](https://oraios.github.io/serena/04-evaluation/000_evaluation-intro.html).
- **Issues:** [#494](https://github.com/oraios/serena/issues/494) "Failed to connect in Claude code" (closed 2025-08-18); [#802](https://github.com/oraios/serena/issues/802) "Claude skill for Serena, token-efficient MCP tool handling" (closed 2025-12-02).
- **Headroom registers Serena.** `headroom wrap claude` registers Serena "as a `local`-scope MCP server in `~/.claude.json`" for the wrapped project — [Headroom README](https://github.com/headroomlabs-ai/headroom).

**code-index-mcp and mcp-local-rag**
- code-index-mcp: "Tree-sitter AST Parsing: Python, JavaScript, TypeScript, Java, Kotlin, C#, Go, Objective-C, Zig, Rust" — [code-index-mcp README](https://github.com/johnhuang316/code-index-mcp).
- mcp-local-rag "indexes PDF, DOCX, Markdown, and text files on your machine", and "text ingestion and search work offline". It needs "Internet access on first use to download the npm package and embedding model" — [mcp-local-rag README](https://github.com/shinpr/mcp-local-rag).

### Inferences
- **Go services:** Serena (gopls-backed, inferred) and code-index-mcp (Go tree-sitter) cut "read whole file to find one function" traffic without any model.
- **Customer-facing Markdown docs:** mcp-local-rag fits as a local retrieval layer.
- **claude-context all-local** means running Milvus locally (e.g., Docker) plus Ollama embeddings: more moving parts than Serena.
- **The ~40% and 93% figures aren't comparable.** claude-context measures retrieval vs grep-style exploration; houtini-lm measures delegation vs direct reads.

### Gaps
- Serena's Terraform/HCL language-server support was not verified.
- probe and ast-grep-mcp capabilities were not verified beyond repo metadata.
- No independent measurement of Serena token savings was found.

## 4. Hook-based or wrapper tools that shrink tool output before it reaches the agent (P5)

### Takeaway
Three tools dominate, all model-free compression that complements local-model delegation:
- **RTK:** a Claude Code PreToolUse hook that rewrites shell commands; about 89k stars.
- **context-mode:** a Claude Code plugin with hooks + MCP + a SQLite sandbox; ELv2 license; zero telemetry.
- **Headroom:** a local proxy/wrapper; anonymous telemetry **on by default**.

Their claims (RTK "60-90%"/"up to 90% less command output", context-mode "99.4% of output bytes saved", Headroom "21–57% fewer input tokens") measure different things. RTK itself warns that a 90% cut in command output "is not a 90% cut in cost".

### Cited Findings

**Inventory table (GitHub facts checked 2026-12-07)**

| Tool | URL | What it does / pattern | Wiring | License (SPDX) | Latest release (date) / last commit | Stars | Works with Claude Code? | All-local? (what leaves) | Known issues |
|---|---|---|---|---|---|---|---|---|---|
| RTK ("Rust Token Killer") | https://github.com/rtk-ai/rtk | Compresses output of 100+ dev commands (62 TOML filters + Rust command modules incl. `go`, `golangci-lint`, `gh`, `helm`, `terraform plan`, `tofu`); optional pipelines and a separate `rtk-proxy`. P5 (+P3 via pipelines) | PreToolUse hook (`rtk init -g`) that rewrites Bash commands; hooks or rules files for 18 agents | GitHub: Apache-2.0. README: `rtk` download is **Apache-2.0 + BUSL-1.1**; `rtk-proxy` is **BUSL-1.1** | v1.3.0 (2026-11-30); created 2026-01-22 | ~89k | Yes | Yes for filters (telemetry off by default, opt-in). Pipelines "send content to the models it declares" | #845, #1812, #3463 (agent-support requests) |
| context-mode | https://github.com/mksglu/context-mode | Runs tool work in a local sandbox, keeps full output in a SQLite FTS5 index and returns only what the agent asks for. P5 | Claude Code plugin: hooks + MCP + skills (also 10 other agents) | **Elastic-2.0 (ELv2, source-available)** (GitHub: NOASSERTION) | v2.2.7 (2026-12-04); created 2026-02-23 | ~35k | Yes | Yes: "Zero telemetry"; 4 network calls, all started by the user | #967, #592 |
| Headroom (formerly chopratejas/headroom) | https://github.com/headroomlabs-ai/headroom | Compresses tool outputs, logs, files and RAG chunks; reversible (originals cached locally); cross-agent memory; `headroom learn`. P5 | Local proxy, `headroom wrap claude`, MCP server, library | Apache-2.0 | v0.45.0 (2026-11-22); created 2026-01-07 | ~81.7k | Yes (`headroom wrap claude`) | Compression is local, but an **anonymous telemetry beacon is on by default** | #1734, #74 |

**RTK** (from the [RTK README](https://github.com/rtk-ai/rtk) unless noted)
- **Claims and mechanism:**
  - Repo description: "CLI proxy that reduces LLM token consumption by 60-90% on common dev commands. Single Rust binary, zero dependencies".
  - README: "up to 90% less command output … 100+ commands, under 25 ms per command".
  - Claude Code install is `rtk init -g` (hook). "The hook rewrites shell commands. Built-in tools such as `Read`, `Grep` and `Glob` pass through untouched out of the box; in Claude Code, a pipeline compresses them too."
- **Measurement caveat:** "a 90% cut in command output is not a 90% cut in cost". Token counts are estimated as `bytes / 4`. `rtk gain` shows savings. "The best [pipeline] listed today cuts total cost by 20.2% in its author's benchmark."
- **Licensing:** the `rtk-<target>` download is "Apache-2.0 + BUSL-1.1" (hook core, filters, pipeline engine), and `rtk-proxy` is "BUSL-1.1". "Production use is free"; the BUSL grant excludes "offering RTK or a derivative to third parties as a commercial product or service".
- **Telemetry:** "RTK collects no command content and no file contents. Telemetry is anonymous and off by default."
- **Filters present** (repo tree on default branch `develop`, checked 2026-12-07): `src/filters/helm.toml`, `terraform-plan.toml`, `tofu-plan.toml`, `tofu-init.toml`, `tofu-validate.toml`, `tofu-fmt.toml`, plus `src/cmds/go/go_cmd.rs`, `golangci_cmd.rs` and `src/cmds/git/gh_cmd.rs`. No `kubectl`, `argocd` or `docker` filter file was found by filename — [RTK filters directory](https://github.com/rtk-ai/rtk/tree/develop/src/filters).
- **Top issues are requests for more agents:** [#845](https://github.com/rtk-ai/rtk/issues/845) kiro-cli (open), [#1812](https://github.com/rtk-ai/rtk/issues/1812) Codex PreToolUse (closed 2026-05-09), [#3463](https://github.com/rtk-ai/rtk/issues/3463) opencode v2 plugin (closed).

**context-mode** (from the [context-mode README](https://github.com/mksglu/context-mode) unless noted)
- "Bench of 2026-11-01: 99.4% of output bytes saved (median of 36 rows with 10 KB or more of raw output)."
- On 2026-02-28 the Hacker News post "MCP server that reduces Claude Code context consumption by 98%" reached the front page with 570+ points.
- "Zero telemetry … It uses the network for four calls, each one started by you or your agent": a version check, an upgrade, a debug report via `gh issue create`, and install. A guard test scans the source for new network calls.
- Caveat: "Code from `ctx_execute` runs on your host as your user, with your files, your network". Here "sandbox" means output staging, not isolation.
- **License:** "Elastic License 2.0 (ELv2) … a source-available license" — [context-mode LICENSE](https://github.com/mksglu/context-mode/blob/HEAD/LICENSE). A separate hosted "Context Mode Gateway" is a paid service.
- **Issues:**
  - [#967](https://github.com/mksglu/context-mode/issues/967) (closed 2026-07-17): "Auto-mode permission classifier denies ~40% of subagent spawns due to injected `<context_window_protection>` block"
  - [#592](https://github.com/mksglu/context-mode/issues/592) (closed): Claude Code adapter tools "go stale after idle shutdown"

**Headroom** (from the [Headroom README](https://github.com/headroomlabs-ai/headroom) unless noted)
- "Measured: 21–57% fewer input tokens on four agent scenarios, 90%+ on repeated JSON arrays and log…". Repo description: "20% fewer tokens for coding agents, 60-95% fewer tokens for JSON".
- `headroom wrap claude` "starts a local proxy and launches the agent configured to route through" it. "Headroom (runs locally — your data stays here)."
- "An anonymous beacon is **on by default**". Turn it off with `HEADROOM_BEACON=off`, `HEADROOM_TELEMETRY=off`, `DO_NOT_TRACK=1` or `HEADROOM_OFFLINE=1`.
- **Issues:** [#1734](https://github.com/headroomlabs-ai/headroom/issues/1734) (closed 2026-07-03): "Claude Code disables Remote Control under a custom ANTHROPIC[_BASE_URL]"; [#74](https://github.com/headroomlabs-ai/headroom/issues/74) (wrap opencode feature, closed).

**Claude Code hook mechanics these tools rely on**
- A PreToolUse hook can return `updatedInput` (how RTK rewrites a Bash command) or `additionalContext`. `additionalContext`, `systemMessage` and plain stdout "are capped at 10,000 characters" — [Claude Code hooks reference](https://code.claude.com/docs/en/hooks).

### Inferences
- **Complementary, not overlapping.** RTK covers Bash output (go test, terraform/tofu plan, helm, gh CI checks). The reader's plugin covers large `Read`s, which RTK's hook passes through untouched by default. Running both should cut different token streams.
- **For GitHub Actions CI logs,** RTK's `gh` module (with `gh pr checks` failure tests in the repo) is the nearest built-in. context-mode's sandbox + search pattern suits very large logs.
- **License and policy:** context-mode (ELv2) and RTK's pipeline engine (BUSL-1.1) are source-available, not OSI open source. Headroom's default-on beacon must be disabled under an "all data local" rule.
- **Star counts** (RTK ~89k, Headroom ~82k, both created in January 2026) are popularity signals, not evidence of savings.

### Gaps
- No independent, third-party measurement of RTK, context-mode or Headroom savings on real Claude Code sessions was found. All numbers are from maintainers.
- Headroom's beacon field list and RTK's pipeline catalogue were not reviewed.

## 5. Agents with first-class local-model support (P6), and Cursor's limits

### Takeaway
- **Actively maintained, open-source agents with documented local-model paths** (as of 2026-12-07):
  - OpenCode (`ollama launch opencode`)
  - Codex CLI (`--oss` with Ollama or LM Studio)
  - Cline (Ollama / LM Studio)
  - Kilo Code (Ollama and LM Studio provider docs)
  - Goose (in-process local models)
  - Qwen Code (Ollama / vLLM)
  - Crush (local models, FSL license)
  - Zed (local model docs)
  - Nanocoder (local-first, no telemetry)
- **Retired or slowing:** Roo Code was **shut down on 2026-05-15** (repo archived). Continue shipped a "final" 2.0.0 release. Aider has had no release since 2025-08-09.
- **Cursor can't reach a local endpoint.** "Localhost isn't supported directly. All BYOK requests go through Cursor's servers", so data leaves the machine.

### Cited Findings

**Inventory table (GitHub facts checked 2026-12-07)**

| Tool | URL | Local-model support (pattern P6) | Wiring | License (SPDX) | Latest release (date) / last commit | Stars | Relation to Claude Code | All-local? (what leaves) | Known issues |
|---|---|---|---|---|---|---|---|---|---|
| OpenCode (renamed from sst/opencode) | https://github.com/anomalyco/opencode | `ollama launch opencode`; OpenAI-compatible providers | Standalone agent (TUI/app) | MIT | v2.4.5 (2026-12-04) | ~232k | Alternative | Possible with local provider; telemetry not verified | #6231 |
| Aider | https://github.com/Aider-AI/aider | "can connect to almost any LLM, including local models" | Standalone CLI agent | Apache-2.0 | v0.86.0 (**2025-08-09**); last commit 2026-05-22 | ~50k | Alternative | Yes; analytics opt-in only | #172, #4058 |
| Codex CLI | https://github.com/openai/codex | `codex --oss` (Ollama or LM Studio), `--local-provider`, `oss_provider` in `~/.codex/config.toml`; `ollama launch codex` | Standalone CLI agent | Apache-2.0 | rust-v0.174.0 (2026-12-04) | ~138k | Alternative | Possible; telemetry not verified | no relevant top issue found |
| Cline | https://github.com/cline/cline | "Ollama / LM Studio — Run local models on your machine"; `ollama launch cline` | VS Code extension + CLI | Apache-2.0 | v4.1.28 (2026-11-26) | ~72k | Alternative | Possible; telemetry default not verified | #1418, #1157 |
| Roo Code | https://github.com/RooCodeInc/Roo-Code | — | VS Code extension | Apache-2.0 | v3.54.0 (2026-05-15); **ARCHIVED, shut down 2026-05-15** | ~24k | — | — | — |
| Kilo Code | https://github.com/Kilo-Org/kilocode | Ollama and LM Studio provider docs | VS Code extension, CLI, Desktop | MIT | v7.8.40 (2026-11-27) | ~28k | Alternative (CCR also lists Kilo) | Possible; **product telemetry on by default** in CLI/Desktop | #10558, #4331 |
| Goose (renamed from block/goose) | https://github.com/aaif-goose/goose | "Load local models directly inside goose, without a separate model server", plus 85+ providers | Standalone agent (CLI/desktop) | Apache-2.0 | v1.62.0 (2026-12-04) | ~57k | Alternative | Possible; telemetry not verified | #4197 |
| Continue | https://github.com/continuedev/continue | LM Studio and custom-provider docs | IDE extension + CLI | Apache-2.0 | v2.1.0-vscode (2026-06-19; GitHub marks v2.0.0-vscode "latest"); last commit 2026-07-21 | ~37k | Alternative (**final release**) | Yes (anonymous telemetry removed) | — |
| Crush (Charm) | https://github.com/charmbracelet/crush | Model picker includes "local models" | Standalone TUI agent | **FSL-1.1-MIT** (source-available; GitHub: NOASSERTION) | v0.105.0 (2026-12-03) | ~29k | Alternative | Possible; metrics documented, default not verified | #453, #254 |
| Qwen Code | https://github.com/QwenLM/qwen-code | "Any third-party provider or local model (Ollama / vLLM)" | Standalone CLI agent (+ desktop) | Apache-2.0 | v0.29.6 (2026-12-07) | ~31k | Alternative | Yes; usage statistics off unless enabled | #176, #187, #3203 |
| Zed | https://github.com/zed-industries/zed | "Use a local model" and LLM-provider docs | Editor | Multiple license files (API returned LICENSE-APACHE; GitHub: NOASSERTION) | v1.31.0 (2026-12-02) | ~97k | Alternative | Possible after disabling client telemetry; hosted AI features send data | #15968 |
| OpenHands (renamed from All-Hands-AI) | https://github.com/OpenHands/OpenHands | local LLM support not verified this session | Agent platform | MIT | v1.50.0 (2026-12-07) | ~95k | Alternative | not verified | not checked |
| Nanocoder | https://github.com/Nano-Collective/nanocoder | `nanocoder --provider ollama --model llama3.1` | Standalone CLI agent | MIT (LICENSE.md; GitHub: NOASSERTION) | v1.32.0 (2026-11-04) | ~2.6k | Alternative | Yes, "no telemetry" | not checked |
| Cursor (proprietary) | https://forum.cursor.com/t/connecting-local-ai-server-to-cursor-does-not-work/152940 | BYOK via "Override OpenAI Base URL" only; localhost not reachable | Editor | Proprietary | — | — | — | **No:** requests route through Cursor's servers; workaround is a public tunnel | forum threads below |

**Per-agent evidence**
- **OpenCode:** the `ollama launch opencode` integration is documented by Ollama — [Ollama OpenCode doc](https://github.com/ollama/ollama/blob/HEAD/docs/integrations/opencode.mdx). Closed issue [#6231](https://github.com/anomalyco/opencode/issues/6231) (2025-12-27): "Auto-discover models from OpenAI-compatible provider endpoints".
- **Aider:**
  - Works with "almost any LLM, including local models" — [Aider README](https://github.com/Aider-AI/aider).
  - Analytics: "Analytics are only collected if you agree and opt-in" — [Aider analytics doc](https://github.com/Aider-AI/aider/blob/HEAD/aider/website/docs/more/analytics.md).
  - Maintenance (from the gh check above): last release v0.86.0 (2025-08-09); last commit 2026-05-22.
- **Codex CLI:**
  - Per search-result summaries of [LM Studio's Codex doc](https://lmstudio.ai/docs/integrations/codex) and [Ollama's Codex doc](https://docs.ollama.com/integrations/codex): `codex --oss` talks to a local Ollama or LM Studio server, defaults to gpt-oss-20b, and the provider is chosen with `--local-provider` or `oss_provider`. Pages not opened; low-to-medium weight.
  - `ollama launch codex` is confirmed in [Ollama's repo doc](https://github.com/ollama/ollama/blob/HEAD/docs/integrations/codex.mdx).
  - A community report (low weight) says gpt-oss-20b in LM Studio failed to create files — [OpenAI community thread](https://community.openai.com/t/how-can-codex-cli-be-used-with-oss-models-in-lm-studio/1356708).
- **Cline:** the README lists "Ollama / LM Studio | Run local models on your machine" — [Cline README](https://github.com/cline/cline). Issues: [#1418](https://github.com/cline/cline/issues/1418) "Cline + deepseek R1 on local ollama cannot use tools" (closed 2025-01-23); [#1157](https://github.com/cline/cline/issues/1157) "API Request loading indefinitely" (closed).
- **Roo Code:** "The Roo Code Extension was shut down on May 15th." The repo is archived; the last release is v3.54.0 (2026-05-15) — [Roo Code repo](https://github.com/RooCodeInc/Roo-Code).
- **Kilo Code:**
  - Provider docs exist at `packages/kilo-docs/pages/ai-providers/ollama.md` and `lmstudio.md` — [Kilo Ollama doc](https://github.com/Kilo-Org/kilocode/blob/HEAD/packages/kilo-docs/pages/ai-providers/ollama.md).
  - "Product telemetry is enabled by default in the standalone CLI and Kilo Desktop. In VS Code, Kilo follows the editor's telemetry preference" — [Kilo telemetry doc](https://github.com/Kilo-Org/kilocode/blob/HEAD/packages/kilo-docs/pages/getting-started/settings/product-telemetry.md).
  - Open [#10558](https://github.com/Kilo-Org/kilocode/issues/10558) (2026-05-25): "The model hit its output limit while reasoning and produced no actionable output".
- **Goose:** "Run models in-process. Load supported local models directly, without Ollama or a separate inference server" — [Goose README](https://github.com/aaif-goose/goose). The repo moved from block/goose to aaif-goose/goose (gh check 2026-12-07).
- **Continue:** "We polished Continue and did a final 2.0.0 release of the VS Code extension, CLI, and JetBrains plugin. This included removing anonymous telemetry, pulling out authentication" — [Continue README](https://github.com/continuedev/continue).
- **Crush:**
  - The license is "Functional Source License, Version 1.1, MIT Future License (FSL-1.1-MIT)" — [Crush LICENSE.md](https://github.com/charmbracelet/crush/blob/HEAD/LICENSE.md).
  - The README mentions "local models" in the model picker and "metrics" under the Advanced docs — [Crush README](https://github.com/charmbracelet/crush).
  - Issues: [#453](https://github.com/charmbracelet/crush/issues/453) "Offline Mode" (closed 2025-08-01); [#254](https://github.com/charmbracelet/crush/issues/254) "should not create a `.crush` folder" (open).
- **Qwen Code:**
  - "Multi-protocol … Any third-party provider or local model (Ollama / vLLM)" — [Qwen Code README](https://github.com/QwenLM/qwen-code).
  - "Usage statistics are off unless `privacy.usageStatisticsEnabled` is set to `true`" — [packages/qwen/README.md](https://github.com/QwenLM/qwen-code/blob/HEAD/packages/qwen/README.md).
  - Issues: [#176](https://github.com/QwenLM/qwen-code/issues/176) "Tool calling does not work with local model qwen3-30b-a3b" (closed 2025-08-01); [#187](https://github.com/QwenLM/qwen-code/issues/187) "ollama qwen coder model support" (open); [#3203](https://github.com/QwenLM/qwen-code/issues/3203) "Qwen OAuth Free Tier Policy Adjustment" (2026-04-13, 150 comments).
- **Zed:**
  - Local-model docs exist at `docs/src/ai/use-a-local-model.md` — [Zed local model doc](https://github.com/zed-industries/zed/blob/HEAD/docs/src/ai/use-a-local-model.md).
  - Telemetry: client-side "Usage metrics and crash reports. You can disable these in settings". Server-side data is "Collected when using hosted services like AI or Collaboration" — [Zed telemetry doc](https://github.com/zed-industries/zed/blob/HEAD/docs/src/telemetry.md).
- **Nanocoder:** "There are no paid tiers, no telemetry quietly shipping your prompts somewhere"; `nanocoder --provider ollama --model llama3.1` — [Nanocoder README](https://github.com/Nano-Collective/nanocoder).

**Cursor**
- **Localhost is unreachable.** Forum reply on 2026-02-25 (poster's role not shown): "Localhost isn't supported directly. All BYOK requests go through Cursor's servers to build prompts". It suggests exposing Ollama via ngrok or Cloudflare Tunnel. The original poster objected that his customers had security concerns about routing through Cursor's servers — [Cursor forum thread 152940](https://forum.cursor.com/t/connecting-local-ai-server-to-cursor-does-not-work/152940).
- **Tunnel how-to:** ngrok publishes a how-to for exposing a local LLM to Cursor (search result; not opened) — [ngrok Cursor local LLM doc](https://ngrok.com/docs/gateway/examples/cursor-local-llm).
- **Scope of the override.** A community post (2026-09-13, by a gateway vendor, relaying staff) says "the custom endpoint applies to Chat and Agent, not Cursor Tab/autocomplete". It also says "The base URL override isn't isolated to an individual custom model" — [Cursor forum post 171497](https://forum.cursor.com/t/how-to-use-a-custom-openai-compatible-api-in-cursor-setup-limits-and-tips/171497).

### Inferences
- **Cursor:** a local model there requires a public tunnel, and prompts pass through Cursor's servers. It fails an "all data stays on the machine" rule by design.
- **Cleanest all-local agents on paper** (telemetry off by default or absent): Qwen Code, Aider (opt-in analytics), Nanocoder and Continue (telemetry removed, but at end of life). Kilo needs telemetry switched off; Zed needs client telemetry disabled and hosted AI unused.
- **Codex `--oss` and `ollama launch`** give the shortest path to running a second agent on Ollama for bounded tasks while Claude Code stays on Sonnet.
- **Local tool-calling reliability** is a recurring theme across Cline, Qwen Code, Ollama + Claude Code and the Codex community report. Model choice, chat templates and context size matter as much as the agent.

### Gaps
- Telemetry defaults for OpenCode, Codex CLI, Goose, Cline and Crush were not verified.
- OpenHands' local-LLM docs were not checked.
- Zed's full license set (GPL/AGPL per crate) was not verified beyond the API pick of LICENSE-APACHE.
- No official Cursor documentation page stating the localhost limit was found. The evidence is a forum reply and ngrok docs.

## 6. CLIs that make local models scriptable from Claude Code's Bash tool (P7)

### Takeaway
Simon Willison's `llm` with the `llm-ollama` plugin, both Apache-2.0 and released in November 2026, is the maintained general-purpose option. `ollama run` and the non-interactive `ollama launch claude --yes -- -p` also work. Charm's `mods` is archived and `aichat` is slowing. These CLIs make delegation possible but do not intercept reads by themselves. Claude must be told to use them (CLAUDE.md, a skill or a hook).

### Cited Findings

**Inventory table (GitHub facts checked 2026-12-07)**

| Tool | URL | What it does (P7) | Wiring | License (SPDX) | Latest release (date) / last commit | Stars | Claude Code use | All-local? | Known issues |
|---|---|---|---|---|---|---|---|---|---|
| llm (Simon Willison) | https://github.com/simonw/llm | Prompt any model from the shell; plugins for local models; OpenAI-compatible endpoints such as LM Studio | CLI + Python library | Apache-2.0 | 0.38 (2026-11-17) | ~13k | Via the Bash tool | Yes with local plugins (inferred) | via llm-ollama below |
| llm-ollama | https://github.com/taketwo/llm-ollama | `llm` plugin for models on an Ollama server | `llm` plugin | Apache-2.0 | 0.20.0 (2026-11-13) | ~375 | Via the Bash tool | Yes | #73 (open), #76 |
| Ollama CLI (`ollama run`, `ollama launch`) | https://github.com/ollama/ollama | One-shot prompts; headless Claude Code on a local model | CLI | MIT | v0.40.21 (2026-12-04) | ~189k | Via the Bash tool, or as the launcher | Yes with local models | see Q1 |
| aichat | https://github.com/sigoden/aichat | All-in-one LLM CLI | CLI | Apache-2.0 | v0.30.0 (**2025-07-06**); last commit 2026-02-23 | ~10.6k | Via the Bash tool | not verified | — |
| mods (Charm) | https://github.com/charmbracelet/mods | Pipe-friendly LLM CLI | CLI | MIT | v1.8.1 (2025-07-10); **ARCHIVED**, last commit 2026-03-09 | ~4.5k | — | — | — |
| Fabric | https://github.com/danielmiessler/Fabric | Prompt-pattern CLI | CLI | MIT | v1.4.595 (2026-12-07) | ~45k | Via the Bash tool | local support not verified | — |

**Evidence**
- **llm:** the README says you can run prompts "against an arbitrary OpenAI-compatible Chat Completions endpoint, such as LM Studio", and install a plugin for local models: `llm install llm-ollama`, then `ollama pull llama3.2:latest` — [llm README](https://github.com/simonw/llm).
- **llm-ollama issues:** open [#73](https://github.com/taketwo/llm-ollama/issues/73) (2026-08-03): "Ollama fails with latest homebrew llm and install llm-ollama". Closed [#76](https://github.com/taketwo/llm-ollama/issues/76) (2026-09-03): "Zero-parameter tools get a phantom `kwargs` parameter".
- **Headless Claude Code on Ollama:** "Use `--yes` for scripts, Docker, or CI … The `--yes` flag skips selectors, pulls the model when needed, and requires `--model`. Arguments after `--` are passed directly to Claude Code" — [Ollama Claude Code doc](https://github.com/ollama/ollama/blob/HEAD/docs/integrations/claude-code.mdx).

### Inferences
- **Minimal "ask the local model about a file" path.** From Claude Code's Bash tool, pipe the file into `llm -m <ollama-model> "<question>"` (inferred standard usage). The answer comes back as Bash output, so only the short answer enters Claude's context. This is the reader's plugin without the automatic hook.
- **The reader's plugin adds two things over a bare CLI:** a hook that *forces* delegation for large reads, and output constraints (short, cited answers).
- **Ollama's homebrew packaging.** llm-ollama #73 suggests pinning the `llm` and plugin versions in a project-local virtualenv rather than relying on homebrew.

### Gaps
- `llm`'s fragments and attachments features (`-f`) were not verified this session.
- Fabric and aichat local-model setups were not verified.
- Model quality and speed on a 48 GB M4 Pro are out of scope for this inventory.
