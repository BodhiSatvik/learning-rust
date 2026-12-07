# Verification of the highest-stakes claims in the research notes

All checks ran on **2026-12-07** against primary sources: the Markdown versions of the Anthropic and Claude Code docs pages, Ollama docs, the GitHub REST API via `gh api`, PyPI's JSON API, the vals.ai page HTML and the arXiv abstract page. Evidence below is paraphrased, and figures, setting names and API fields are copied exactly. There is one direct quote: the LLM-gateway wording, because the brief asked for its exact text. "Inferred" marks conclusions that no source states.

Corrections the final report should use:
1. **Subagent cache TTL** is 5 minutes *by default*, not always. `subagentPromptCacheTtl` / `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` (v2.1.242+) or subagent `cacheTtl` frontmatter (v2.1.248+) can change it.
2. **`CLAUDE_CODE_ATTRIBUTION_HEADER=0`.** Unsloth's reason for it is out of date. Since Claude Code v2.1.181 the attribution block stays the same for a whole conversation behind a custom base URL, so prefix caching within a conversation works without the setting. The block changed on every request only before v2.1.181.
3. **Ollama release dates.** GitHub dates v0.14.0 (Anthropic API) to 2026-01-10 and v0.15.0 (`ollama launch`) to 2026-01-21. The notes' "16 Jan" and "23 Jan" dates appear to be blog-post dates.
4. **Aider.** "No release since 2025-08-09" is true only of GitHub Releases. Tag v0.86.2 and PyPI `aider-chat` 0.86.2 are dated 2026-02-12.
5. **IT-ticket paper.** AUROC 0.500 is reported for GPT-4o-mini few-shot only, not for LLM confidence in general.

Every other claim checked was confirmed.

## 1. Anthropic API prices: Sonnet 5.5, Opus 5.5, Haiku 5.5

### Takeaway
Confirmed on every figure. One nit: "Opus 5.5 is exactly 2× Sonnet 5.5 on every line" holds for standard and Batch prices. Fast mode is priced for Opus 5.5 only, so it has no Sonnet line to compare.

### Cited Findings
- **Sonnet 5.5.** Notes: $2 input / $10 output, $2.50 for a 5-minute write, $4 for a 1-hour write, $0.10 cache read (0.05×). **Verdict: confirmed.** The pricing table row lists $2 / $2.50 / $4 / $0.10 / $10 per MTok. Footnote 2 prices cache hits and refreshes on Opus 5.5 and Sonnet 5.5 at 0.05× base input. — [Pricing](https://platform.claude.com/docs/en/about-claude/pricing), checked 2026-12-07
- **Opus 5.5 = 2× Sonnet 5.5.** **Verdict: confirmed** for standard and Batch pricing. Standard: $4 / $5 / $8 / $0.20 / $20 per MTok. Batch: Opus 5.5 $2 / $10 vs Sonnet 5.5 $1 / $5. The fast-mode table lists Opus 5.5 at $8 / $40. Fast mode is offered for Fable 5.2, Mythos 5.2, Opus 5.5 and Opus 5, not Sonnet 5.5. — [Pricing](https://platform.claude.com/docs/en/about-claude/pricing), checked 2026-12-07
  - Use: "Opus 5.5 costs exactly 2× Sonnet 5.5 at standard and Batch rates. Fast mode is Opus-only, at $8 / $40."
- **Haiku 5.5.** Notes: $0.10 / $0.50, with every price 5× higher once a prompt passes 100K tokens, counting cache reads. **Verdict: confirmed.**
  - Prompts up to 100,000 tokens: $0.10 / $0.125 / $0.20 / $0.01 / $0.50.
  - Prompts over 100,000 tokens: $0.50 / $0.625 / $1 / $0.05 / $2.50, which is exactly 5× each.
  - Prompt length counts all input tokens, including cache reads and cache writes, and each request is priced on its own.
  - The US-only 1.1× multiplier also applies to the higher tier.
  - — [Pricing](https://platform.claude.com/docs/en/about-claude/pricing), checked 2026-12-07
- **Break-even points** (supports the notes' multipliers): a 5-minute (1.25×) write pays off after one cache read, and a 1-hour (2×) write after two. — [Pricing](https://platform.claude.com/docs/en/about-claude/pricing), checked 2026-12-07

### Inferences
- None needed. Every figure is stated on the page.

### Gaps
- I did not cross-check claude.com/pricing. The platform docs pricing page was taken as authoritative.

## 2. Claude Code: default model, cost guidance, prompt-cache TTL by billing

### Takeaway
- **Default model:** Opus 5.5, as the notes say. The exception is Microsoft Foundry, which defaults to Sonnet 5.5.
- **Cost figures:** confirmed verbatim. They are enterprise-deployment averages.
- **Cache TTL:** confirmed, except that "subagents always 5-minute" overstates it. Five minutes is only the default.

### Cited Findings
- **Default model.** Notes: Opus 5.5, not Sonnet. **Verdict: confirmed.**
  - `default` resolves to Opus 5.5 for Pro, Max, Ultra, Team, Enterprise and the Anthropic API. It also resolves to Opus 5.5 on Claude Platform on AWS, Claude Models on Google Cloud, Bedrock and Google Cloud's Agent Platform.
  - On Microsoft Foundry it resolves to Sonnet 5.5.
  - Before v2.1.280, Pro and Team Standard defaulted to Sonnet 5.
  - An organization default model or `ANTHROPIC_DEFAULT_MODEL` (v2.1.236+) overrides the account-type default.
  - — [Model configuration](https://code.claude.com/docs/en/model-config), checked 2026-12-07
- **Cost guidance.** Notes: about $13 per developer per active day, $150–250 per month, and under $30 per day for 90% of users. **Verdict: confirmed.** The costs page gives exactly these numbers, framed as averages across enterprise deployments. The same page names "Opus left as the default model" as a usual cause of high API spend. — [Costs](https://code.claude.com/docs/en/costs), checked 2026-12-07
- **Prompt-cache TTL by billing.** **Verdict: confirmed, with one correction.** The TTL table has two buckets:
  - The main conversation gets one hour on a subscription within plan usage. It gets five minutes on usage credits, an API key or a cloud provider.
  - "Everything else" gets five minutes. That covers subagents, workflows, teammates, forks, compaction and session titles. On a subscription, a few server-controlled helper requests get one hour.
  - Once a subscriber draws on usage credits, the main conversation drops to five minutes.
  - Subagents get five minutes even on a subscription until you choose a longer TTL.
  - Overrides: `promptCacheTtl` / `CLAUDE_CODE_PROMPT_CACHE_TTL` and `subagentPromptCacheTtl` / `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` (v2.1.242+), and subagent frontmatter `cacheTtl` (v2.1.248+).
  - An API-key user can set `promptCacheTtl: 1h`.
  - — [Prompt caching](https://code.claude.com/docs/en/prompt-caching), checked 2026-12-07
  - Use: "Subagents and other side requests default to the 5-minute TTL under every billing type. You can raise them to 1 hour with `subagentPromptCacheTtl`."

### Inferences
- None beyond restating the docs.

### Gaps
- None for these claims.

## 3. Claude Code LLM-gateway statement

### Takeaway
Confirmed verbatim. It is a support-policy statement in the doc's opening, not a description of a technical block.

### Cited Findings
- **Verdict: confirmed.** The doc's intro says any gateway exposing a supported API format works. The same sentence says Anthropic doesn't endorse, maintain or audit third-party gateway products, and that it "doesn't support routing Claude Code to non-Claude models through any gateway". — [LLM gateway](https://code.claude.com/docs/en/llm-gateway), checked 2026-12-07

### Inferences
- (inferred) Because this is a support statement, pointing Claude Code at Ollama through `ANTHROPIC_BASE_URL` still works technically, but Anthropic does not support it. The report should frame it that way, not as "blocked".

### Gaps
- None.

## 4. Claude Code hooks: `updatedInput`, deny reasons, `updatedToolOutput`

### Takeaway
All three confirmed. PostToolUse `updatedToolOutput` replaces the output of built-in tools such as Bash and Read, not only MCP tools. `updatedMCPToolOutput` is the field that is MCP-only.

### Cited Findings
- **PreToolUse `updatedInput`.** **Verdict: confirmed.** It sits under `hookSpecificOutput` and replaces a tool's arguments before the tool runs.
  - Caveat (v2.1.314+): for shell commands started through the Monitor tool, a `Bash` matcher's `allow` and `updatedInput` have no effect.
  - — [Hooks](https://code.claude.com/docs/en/hooks), checked 2026-12-07
- **Deny reason shown to Claude.** **Verdict: confirmed.** How `permissionDecisionReason` is used depends on the decision:
  - For `"deny"`, Claude sees it.
  - For `"ask"`, it appears in the user's permission prompt.
  - For `"allow"` and `"defer"`, it goes to the debug log only.
  - — [Hooks](https://code.claude.com/docs/en/hooks), checked 2026-12-07
- **PostToolUse `updatedToolOutput`.** **Verdict: confirmed, and it covers built-in tools.**
  - It replaces the tool's output before Claude sees it, and the value must match the tool's output shape.
  - The docs describe `updatedMCPToolOutput` as MCP-only and recommend `updatedToolOutput` because it also works for built-in tools.
  - In a Cowork cloud session both fields are ignored for some tools, such as `AskUserQuestion` and `ExitPlanMode`.
  - — [Hooks](https://code.claude.com/docs/en/hooks), checked 2026-12-07

### Inferences
- (inferred) A PostToolUse hook can therefore shrink a Bash or Read result before it enters context. It must return the same output shape, for example Bash's `stdout`, `stderr`, `interrupted` and `isImage` fields as the notes describe. The tool has already run by then.

### Gaps
- I did not re-check the notes' claims about OTel spans recording the original output or about `decision: "block"` behaviour.

## 5. Claude Code tool-output limits and auto-compaction

### Takeaway
Every figure is confirmed: 30K characters inline for Bash with a 2,000-character preview, 25K tokens and a 256 KB whole-file limit for Read, a 25K-token MCP cap, and compaction near 400K since v2.1.334.

### Cited Findings
- **Bash.** **Verdict: confirmed.**
  - A valid result stays inline up to roughly 30,000 characters by default. Beyond that, Claude gets a path to a file in the session directory plus a preview of up to 2,000 characters. The file is truncated past 64 MiB.
  - `BASH_MAX_OUTPUT_LENGTH` (default 30,000, max 150,000) sets only the read-back window.
  - `bashOutputMaxChars` (up to 128,000, v2.1.261+) sets both the inline ceiling and the read-back window.
  - — [Tools reference](https://code.claude.com/docs/en/tools-reference), checked 2026-12-07
- **Read.** **Verdict: confirmed.**
  - By default one call returns at most 25,000 tokens (`CLAUDE_CODE_FILE_READ_MAX_OUTPUT_TOKENS`) and refuses a whole file over 256 KB, so larger files are read in pages.
  - `allow_large: true` (v2.1.296+) reads a whole file, sized against the remaining context.
  - — [Tools reference](https://code.claude.com/docs/en/tools-reference), checked 2026-12-07
- **MCP output.** **Verdict: confirmed.**
  - `MAX_MCP_OUTPUT_TOKENS` defaults to 25,000, and a warning appears above 10,000 tokens.
  - Text results over 50,000 characters are saved to a file.
  - A tool can raise that threshold with `anthropic/maxResultSizeChars`, up to 500,000.
  - — [MCP](https://code.claude.com/docs/en/mcp); [Environment variables](https://code.claude.com/docs/en/env-vars), checked 2026-12-07
- **Auto-compaction on 1M-context models.** **Verdict: confirmed.**
  - On current native-1M models (Fable, Sonnet 5+, Haiku 5.5, Opus 4.7+), the `auto` window is 400K. Compaction runs at about 367K tokens, or later in some cases. `/autocompact 1m` opts out. — [Model configuration](https://code.claude.com/docs/en/model-config)
  - The v2.1.334 changelog entry sets `auto` near 400K on most current 1M models, including `-p` and SDK runs. It is rolling out, and already on for third-party providers or when telemetry is off. — [CHANGELOG](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md), checked 2026-12-07

### Inferences
- (inferred) If the setup turns telemetry off or uses `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` with a third-party base URL, the 400K default is already active rather than still rolling out.

### Gaps
- None for these claims.

## 6. Ollama: latest release, Anthropic API, `ollama launch`, cloud switch, context, unsupported features

### Takeaway
- **Confirmed:** latest stable version, the version numbers, the cloud-disable switch, context tiers and unsupported features.
- **Corrected:** the release dates for v0.14.0 and v0.15.0.

### Cited Findings
- **Latest stable.** Notes: v0.40.21, 4 Dec 2026. **Verdict: confirmed.**
  - API: `tag_name v0.40.21`, `published_at 2026-12-04T03:20:31Z`, `prerelease false`.
  - The next release is a pre-release whose tag is actually `v0.40.22-rc0`, published 2026-12-05.
  - Repo: MIT, 189,501 stars, not archived.
  - — [ollama/ollama releases](https://github.com/ollama/ollama/releases), checked 2026-12-07
- **Anthropic Messages API since v0.14.0.** **Verdict: version confirmed, date corrected.**
  - The v0.14.0 release notes list Anthropic API compatibility via `/v1/messages`.
  - API: `published_at 2026-01-10T08:33:45Z`. `created_at` is 2026-01-13, which suggests the tag was moved after publishing (inferred).
  - — [v0.14.0 release](https://github.com/ollama/ollama/releases/tag/v0.14.0), checked 2026-12-07
  - Use: "v0.14.0, released on GitHub on 10 Jan 2026." The notes' 16 Jan date is probably the blog post (not re-checked).
- **`ollama launch` in v0.15.** **Verdict: version confirmed, date corrected.**
  - The v0.15.0 notes introduce `ollama launch` for Claude Code, Codex, OpenCode and Droid.
  - API: `published_at 2026-01-21T22:40:42Z`.
  - — [v0.15.0 release](https://github.com/ollama/ollama/releases/tag/v0.15.0), checked 2026-12-07
  - Use: "v0.15.0, released 21 Jan 2026."
- **Cloud-disable switch.** **Verdict: confirmed.**
  - The FAQ section on disabling Ollama's cloud features gives two ways: `"disable_ollama_cloud": true` in `~/.ollama/server.json`, or `OLLAMA_NO_CLOUD=1`.
  - Restart Ollama afterwards. The logs then show `Ollama cloud disabled: true`.
  - You lose cloud models and web search.
  - — [Ollama FAQ](https://docs.ollama.com/faq), checked 2026-12-07
- **Default context and the 64000 recommendation.** **Verdict: confirmed.**
  - Defaults by VRAM: 4k context under 24 GiB, 32k for 24–48 GiB, and 256k at 48 GiB or more.
  - Web search, agents and coding tools should be set to at least 64000 tokens, for example with `OLLAMA_CONTEXT_LENGTH=64000`.
  - The Claude Code integration page also asks for a 64k+ context window.
  - — [Context length](https://docs.ollama.com/context-length); [Claude Code integration](https://docs.ollama.com/integrations/claude-code), checked 2026-12-07
- **Unsupported Anthropic features.** **Verdict: confirmed.** The "Not supported" table lists:
  - `/v1/messages/count_tokens`
  - `tool_choice`
  - prompt caching (`cache_control` blocks)
  - URL images (base64 images work)
  - — [Anthropic compatibility](https://docs.ollama.com/api/anthropic-compatibility), checked 2026-12-07

### Inferences
- (inferred) The tiers are by "VRAM". On Apple silicon, the amount Ollama counts may be the GPU-wired budget, not total RAM, so a 48 GB Mac may land in the 32k tier. Set `OLLAMA_CONTEXT_LENGTH` explicitly rather than rely on the default.

### Gaps
- I did not check which Ollama version introduced `OLLAMA_NO_CLOUD`; the notes also found none.
- I did not check whether the "Not supported" table also lists batches and citations, as the notes say.

## 7. `CLAUDE_CODE_ATTRIBUTION_HEADER` (Unsloth) and `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`

### Takeaway
- **Attribution header:** Unsloth does make the claim, but its explanation is outdated for current Claude Code. Since v2.1.181 the attribution block is stable for a whole conversation behind a custom base URL. Setting it to `0` is harmless and removes the block entirely.
- **Nonessential traffic:** the docs' list of what this setting covers matches the notes, and it does not cover the WebFetch domain check.

### Cited Findings
- **Unsloth's claim.** **Verdict: confirmed that Unsloth says it.**
  - Unsloth says Claude Code prepends an attribution header whose value changes on every request. It says this invalidates the KV cache and makes local inference about 90% slower.
  - Its fix is `"CLAUDE_CODE_ATTRIBUTION_HEADER": "0"` in the `env` block of `~/.claude/settings.json`. It notes that recent builds also honour a shell `export`.
  - — [Unsloth: Claude Code](https://unsloth.ai/docs/basics/claude-code), checked 2026-12-07
- **Claude Code's own account.** **Verdict: corrected.**
  - The block holds the client version and a fingerprint derived from the conversation. `api.anthropic.com` strips it, so first-party caching is unaffected, but any other upstream receives it as part of the prompt.
  - From v2.1.181, the block stays the same for the whole conversation when requests go through a custom base URL, so a request-body prompt cache works without disabling it.
  - Before v2.1.181 it carried a per-request token. On those versions the docs recommend setting `0` for gateways that cache on the request body.
  - The variable exists for gateway and third-party caching compatibility, not for privacy.
  - — [LLM gateway protocol](https://code.claude.com/docs/en/llm-gateway-protocol); [Environment variables](https://code.claude.com/docs/en/env-vars), checked 2026-12-07
  - Use: "On Claude Code v2.1.181+, the attribution block no longer changes per request behind a custom base URL, so prefix caching within a conversation works without the setting. Setting `CLAUDE_CODE_ATTRIBUTION_HEADER=0` removes the block entirely. Unsloth recommends it, and it is required on older versions."
- **What `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` covers.** **Verdict: confirmed, matching the notes.**
  - Disabled: auto-updates, telemetry, error reporting, `/feedback`, Claude-drafted feedback, release notes, PR/MR status-badge checks, and availability checks such as the fast-mode check. It also stops background runs of plugin `command` sources; that env-vars row continues past the part I captured.
  - The data-usage page adds that it also disables session-quality surveys and feature-flag evaluation, which can make Remote Control unavailable.
  - The WebFetch domain safety check sends the hostname to `api.anthropic.com` regardless of provider and this setting. Turning it off needs `skipWebFetchPreflight: true`.
  - — [Environment variables](https://code.claude.com/docs/en/env-vars); [Data usage](https://code.claude.com/docs/en/data-usage), checked 2026-12-07

### Inferences
- (inferred) The fingerprint is derived from the conversation, so the block differs between sessions. Setting `0` may still help a local server reuse the shared system-prompt and tools prefix *across* sessions. No source measures this.

### Gaps
- I did not reproduce the "90% slower" figure. It is Unsloth's own claim, with no hardware or version given on the page.

## 8. LiteLLM issue BerriAI/litellm#47826

### Takeaway
Confirmed. The compromised release was `litellm==1.107.0`: all seven PyPI wheels, plus Docker `latest`, `main-latest` and `main-stable` tags. PyPI no longer serves 1.107.0, the Docker tags were re-pointed, and the issue was closed on 2026-11-10.

### Cited Findings
- **Issue metadata.** **Verdict: confirmed.**
  - API: `created_at 2026-10-21T12:06:41Z`, `state closed`, `state_reason completed`, `closed_at 2026-11-10T12:42:04Z`, 34 comments.
  - The title calls 1.107.0 compromised: a `cook.pth` credential stealer plus a `sitecustomize` RCE loader. It says the release was built from the lookalike repo `Berri-AI/litellm`, and that the PyPI release and Docker latest/main-stable tags were removed.
  - — [Issue #47826](https://github.com/BerriAI/litellm/issues/47826), checked 2026-12-07
- **Affected artifacts.** Per the issue body:
  - All 7 `litellm-1.107.0` wheels contained `cook.pth`, `cook.py` and `sitecustomize.py`. The sdist had no payload files but carried a tampered `pyproject.toml`.
  - The `v1.107.0` git tag was clean.
  - Docker `latest`, `main-latest` and `main-stable` on `ghcr.io/berriai/litellm` (plus the `-database` and `-non_root` variants) and on `docker.io/litellm/litellm` pointed to the 1.107.0 image. A status update at 2026-10-21 17:13Z says they were yanked.
  - The reporters say they did not inspect the Docker images themselves.
  - Versions 1.103.6 through 1.106.2, and 1.107.0rc1 and rc2, were checked and found clean. Advice: pin 1.106.2.
  - — [Issue #47826](https://github.com/BerriAI/litellm/issues/47826), checked 2026-12-07
- **Current status.** **Verdict: confirmed as removed.** PyPI's JSON API returns HTTP 404 for `litellm/1.107.0`, 1.107.0 is absent from the release list, and the latest version is 1.112.2. — [PyPI litellm](https://pypi.org/project/litellm/), checked 2026-12-07

### Inferences
- (inferred) Anyone who installed 1.107.0, or pulled those Docker tags between release and the yank on 2026-10-21, should treat their credentials as exposed. Pin by version or digest.

### Gaps
- I did not read all 34 comments or any maintainer post-mortem. I did not check whether a CVE or GHSA exists.

## 9. GitHub repo facts (`gh api`, 2026-12-07)

### Takeaway
All repo facts match the notes except Aider's "last release". Roo Code is archived, and PAL MCP's default branch has had no commit since 2025-12-15.

### Cited Findings
| Repo | Notes say | GitHub API on 2026-12-07 | Verdict |
|---|---|---|---|
| [musistudio/claude-code-router](https://github.com/musistudio/claude-code-router) | MIT; v3.1.6 (2026-11-21); ~38.5k stars | MIT; latest v3.1.6 published 2026-11-21; 38,516 stars; archived false; pushed 2026-11-21 | Confirmed |
| [rtk-ai/rtk](https://github.com/rtk-ai/rtk) | GitHub Apache-2.0, README Apache-2.0 + BUSL-1.1; v1.3.0 (2026-11-30); ~89k; telemetry off by default | SPDX Apache-2.0; v1.3.0 published 2026-11-30; 89,043 stars; archived false; default branch `develop`. README license table: `rtk` = Apache-2.0 + BUSL-1.1, `rtk-oss` = Apache-2.0 only, `rtk-proxy` = BUSL-1.1. README: telemetry anonymous and off by default; opt in with `rtk telemetry enable` | Confirmed |
| [headroomlabs-ai/headroom](https://github.com/headroomlabs-ai/headroom) | Apache-2.0; v0.45.0 (2026-11-22); ~81.7k; telemetry on by default | Apache-2.0; v0.45.0 published 2026-11-22; 81,676 stars; archived false. README Telemetry section: an anonymous beacon is on by default; opt out with `HEADROOM_BEACON=off`, `HEADROOM_TELEMETRY=off`, `DO_NOT_TRACK=1` or `HEADROOM_OFFLINE=1` | Confirmed |
| [RooCodeInc/Roo-Code](https://github.com/RooCodeInc/Roo-Code) | Archived; shut down 2026-05-15; last release v3.54.0 | `archived: true`; latest v3.54.0 published 2026-05-15T17:52Z; pushed 2026-05-15T18:08Z; Apache-2.0 | Confirmed: the archived flag and the dates match. I did not re-read the shutdown notice |
| [Aider-AI/aider](https://github.com/Aider-AI/aider) | Last release 2025-08-09 | Latest GitHub Release v0.86.0, 2025-08-09. Tags v0.86.1 (commit 2025-08-13), v0.86.2 (commit 2026-02-12) and v0.86.3.dev exist. [PyPI aider-chat](https://pypi.org/project/aider-chat/) latest is 0.86.2, uploaded 2026-02-12. Pushed 2026-05-22; Apache-2.0; 50,392 stars | **Corrected** |
| [houtini-ai/houtini-lm](https://github.com/houtini-ai/houtini-lm) (`houtini-ai/lm` redirects here) | Apache-2.0; v2.8.0 (2026-03-18); last commit 2026-10-25; ~125 stars | Apache-2.0; v2.8.0 published 2026-03-18; last default-branch commit 2026-10-25; 125 stars; pushed 2026-12-05 | Confirmed |
| [BeehiveInnovations/pal-mcp-server](https://github.com/BeehiveInnovations/pal-mcp-server) | Apache-2.0 per LICENSE file (GitHub: NOASSERTION); v9.8.2 (2025-12-15); no default-branch commit since 2025-12-15 | SPDX NOASSERTION, but the LICENSE file is Apache License 2.0; v9.8.2 published 2025-12-15; latest `main` commit 7afc7c1 at 2025-12-15T17:07:31Z; repo `pushed_at` 2026-11-23, from non-default-branch activity (inferred); 11,888 stars | Confirmed |
| [ollama/ollama](https://github.com/ollama/ollama) | MIT; v0.40.21 (2026-12-04); ~189k | MIT; v0.40.21 published 2026-12-04; 189,501 stars; archived false | Confirmed |

- Aider, use instead: "Aider's latest GitHub Release is v0.86.0 (2025-08-09). v0.86.2 shipped on PyPI on 2026-02-12, and the repo was last pushed on 2026-05-22. Releases are rare, not stopped." — [Aider-AI/aider](https://github.com/Aider-AI/aider); [PyPI aider-chat](https://pypi.org/project/aider-chat/), checked 2026-12-07

### Inferences
- (inferred) PAL's 2026-11-23 `pushed_at` does not contradict the notes, because the last commit on `main` is still 2025-12-15.

### Gaps
- I did not check the Roo Code shutdown blog post, or which version of Aider's changelog covers v0.86.2.

## 10. vals.ai Terminal-Bench 2.1 scores

### Takeaway
All three scores are confirmed on the vals.ai page (Terminus 2 harness, page updated 10/1/2026).

### Cited Findings
- **Scores.** **Verdict: confirmed.**
  - Claude Opus 5.5 is ranked 1st at 87.64%.
  - Claude Sonnet 5.5 is 7th at 83.15%.
  - Qwen 3.8 27B is 42nd at 58.43%.
  - All three use the Terminus 2 harness. The page compares 73 models and shows "Updated 10/1/2026".
  - — [vals.ai Terminal-Bench 2.1](https://www.vals.ai/benchmarks/terminal-bench-2-1), checked 2026-12-07

### Inferences
- None.

### Gaps
- I did not confirm the notes' remark that the page is archived and superseded by Terminal-Bench 4.0.

## 11. IT-ticket classification paper (Oct 2026)

### Takeaway
The accuracy figures are confirmed. The AUROC 0.500 figure is narrower than the notes' takeaway: it applies to one configuration, GPT-4o-mini few-shot.

### Cited Findings
- **Paper and accuracy.** **Verdict: confirmed.**
  - "Cost-Aware Abstention for LLM-Based IT Ticket Classification", arXiv 2610.31657, submitted 22 Oct 2026. The arXiv comments mention ICTAI 2026.
  - Data: 47,837 tickets, eight classes. Four trained non-LLM classifiers are compared with four LLMs, zero- and few-shot.
  - The strongest prompted configuration reaches 0.477 accuracy on a stratified 1,000-ticket subset, against 0.879 for fine-tuned DistilBERT.
  - — [arXiv 2610.31657](https://arxiv.org/abs/2610.31657), checked 2026-12-07
- **AUROC 0.500.** **Verdict: corrected (narrowed).**
  - The abstract reports correctness AUROC 0.500 for GPT-4o-mini few-shot, which gives one confidence value before and after recalibration.
  - At the 0.80 break-even probability, seven prompted configurations defer every ticket. Haiku few-shot routes only 19 of 1,000.
  - — [arXiv 2610.31657](https://arxiv.org/abs/2610.31657), checked 2026-12-07
  - Use: "GPT-4o-mini few-shot confidence was uninformative (correctness AUROC 0.500, a single confidence value). Prompted LLMs' confidence was generally too weak to route at the 0.80 break-even point."

### Inferences
- (inferred) The finding concerns hosted LLMs (GPT-4o-mini, Haiku), not local models, so it supports only by analogy the notes' advice to measure local classifiers on your own labelled data.

### Gaps
- I read the abstract only. I did not check the 38.1% cost cut or the 15.3% → 3.5% wrong-route figures in the paper body.
