# Claude Code cost composition: re-reading context vs tool output, and what reduces each

Research date: 2026-12-07. Anthropic docs pages are undated. They were fetched on 2026-12-07 and are labeled "docs, fetched 2026-12-07". Claude Code version numbers (v2.1.xxx) are the minimum versions the docs give for a behavior. Prices are Anthropic first-party API list prices. Bedrock and Vertex prices were not checked.

Model landscape on the fetch date: Sonnet 5.5, Opus 5.5, Haiku 5.5 and Fable 5.2 are current. In Claude Code on the Anthropic API, the `sonnet` alias resolves to Sonnet 5.5 (since v2.1.284) and `haiku` resolves to Haiku 5.5 (since v2.1.293). The default model for Pro, Max, Ultra, Team, Enterprise and the Anthropic API is **Opus 5.5**, not Sonnet. Source: [Model config](https://code.claude.com/docs/en/model-config) (docs, fetched 2026-12-07).

---

## Q1. Current API prices, prompt-cache multipliers, long-context tier, subscription vs API billing, and how Claude Code uses prompt caching

### Takeaway
- **Sonnet 5.5** costs $2 input and $10 output per million tokens. A 5-minute cache write costs $2.50 and a 1-hour write $4.00. A cache read costs **$0.10**, which is 0.05× base input, half the usual 0.1× read multiplier.
- **Opus 5.5** is exactly 2× Sonnet 5.5 on every line.
- **Haiku 5.5** is $0.10 / $0.50, but every price rises 5× once a prompt exceeds 100K tokens, and that count includes cache reads.
- **How Claude Code caches:** it caches by exact prefix match. Order is system prompt and tools, then CLAUDE.md and memory, then the conversation.
- **Default cache lifetime (TTL):** 5 minutes for the main conversation on an API key. 1 hour on a subscription within plan usage, where cache writes cost 2×.

### Cited Findings

**Price table (per million tokens; [Pricing](https://platform.claude.com/docs/en/about-claude/pricing), docs, fetched 2026-12-07)**

| Model | Input | 5m cache write | 1h cache write | Cache hit / refresh | Output |
|---|---|---|---|---|---|
| Sonnet 5.5 | $2 | $2.50 | $4 | $0.10 (0.05×) | $10 |
| Sonnet 5 | $2 | $2.50 | $4 | $0.20 (0.1×) | $10 |
| Sonnet 4.6 | $3 | $3.75 | $6 | $0.30 | $15 |
| Opus 5.5 | $4 | $5 | $8 | $0.20 (0.05×) | $20 |
| Opus 5 / 4.8 / 4.7 / 4.6 / 4.5 | $5 | $6.25 | $10 | $0.50 | $25 |
| Haiku 5.5, prompt ≤100K tokens | $0.10 | $0.125 | $0.20 | $0.01 | $0.50 |
| Haiku 5.5, prompt >100K tokens | $0.50 | $0.625 | $1 | $0.05 | $2.50 |
| Haiku 4.5 | $1 | $1.25 | $2 | $0.10 | $5 |
| Fable 5.2 | $8 | $10 | $16 | $0.20 (0.025×) | $40 |

- **Multipliers:** relative to base input, a 5-minute cache write is 1.25×, a 1-hour write is 2×, and a cache read is 0.1× "on most models". The exceptions are 0.05× on Opus 5.5 and Sonnet 5.5, and 0.025× on Fable 5.2/5.1 and Mythos 5.2/5.1. The multipliers stack with the Batch discount and data residency. Caching pays off "after one cache read" at 5 minutes and "after two cache reads" at 1 hour. — [Pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- **Superseded:** Sonnet 5's $2/$10 was "introductory pricing through August 31, 2026" and is now standard. The scheduled rise to $3/$15 on September 1, 2026 "will not occur." — [Pricing](https://platform.claude.com/docs/en/about-claude/pricing), footnote 3
- **Tokenizer:** Claude 4.7 and later models use a tokenizer that "produces approximately 30% more tokens for the same text." Per-token price comparisons with Sonnet 4.6 or older therefore understate the change in real cost. — [Pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- **Long context:** Claude 4.6 and later models (except Haiku 5.5) get the full 1M-token window at standard pricing: "A 900k-token request is billed at the same per-token rate as a 9k-token request."
  - Haiku 5.5 is priced by prompt length. The prompt "counts all of its input tokens, including cache reads and cache writes", and a request over 100,000 tokens pays the higher price "even when part of its prompt is a cache hit." — [Pricing](https://platform.claude.com/docs/en/about-claude/pricing)
  - Claude Code docs confirm there is no premium beyond 200K on the Anthropic API, except Haiku 5.5. — [Model config](https://code.claude.com/docs/en/model-config)
- **Other modifiers:**
  - Batch API: 50% off. Interactive Claude Code does not use it (inferred).
  - US-only inference (`inference_geo: "us"`): 1.1× on 4.6+ models. Claude Code applies this 1.1× in its `/usage` cost figure.
  - Fast mode on Opus 5.5: $8 / $40.
  - Sources: [Pricing](https://platform.claude.com/docs/en/about-claude/pricing); [Claude Code costs](https://code.claude.com/docs/en/costs)
- **Per-request tool overhead (API level):**
  - The tool-use system prompt adds 286 tokens on Sonnet 5.5, Opus 5.5 and Haiku 5.5.
  - The bash tool definition adds 325 tokens on Claude 4.7+.
  - The text editor tool `text_editor_20250728` adds 974 tokens on 4.7+.
  - Source: [Pricing](https://platform.claude.com/docs/en/about-claude/pricing). These are API tools. Claude Code's own tool definitions are not published in tokens.
- **Minimum cacheable prefix:** 512 tokens for Sonnet 5.5, Opus 5.5 and Haiku 5.5. Shorter prefixes are processed uncached without error. — [Prompt caching (API)](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- **TTL rules:**
  - A read refreshes the TTL at no cost.
  - Lifetime counts "from the start of the request that writes or reads the cache entry, not from the end of its response."
  - There are at most 4 breakpoints, and each breakpoint looks back 20 positions.
  - The API docs say "cache hits are not deducted against your rate limit."
  - Source: [Prompt caching (API)](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)

**Subscription vs API billing as it affects Claude Code**
- **How usage is charged:** "Claude Code charges by API token consumption."
  - For Pro, Max and Ultra subscribers, usage is included. The `/usage` Session cost "isn't relevant for billing purposes."
  - Team and Enterprise seats draw on an allowance that "resets on a rolling five-hour window and a weekly window", shared with Claude chat and Cowork.
  - Past the allowance, usage credits apply.
  - Source: [Claude Code costs](https://code.claude.com/docs/en/costs) (docs, fetched 2026-12-07)
- **Re-reads count against limits too:** "a one-line question in a session that has been open all day still draws usage for the whole conversation", because Claude Code "re-reads that history at the cached token rate." — [Claude Code costs](https://code.claude.com/docs/en/costs)
- **Default TTL by billing type:**

  | Request bucket | Subscription, within plan usage | Usage credits, API key, or cloud provider |
  |---|---|---|
  | Main conversation | 1 hour | 5 minutes |
  | Subagents, workflows, compaction, etc. | 5 minutes | 5 minutes |

  - Once a subscriber draws on usage credits, the main conversation drops to 5 minutes.
  - Overrides (v2.1.242+): `promptCacheTtl` / `CLAUDE_CODE_PROMPT_CACHE_TTL`, and `subagentPromptCacheTtl` / `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL`. Also `ENABLE_PROMPT_CACHING_1H=1` and `FORCE_PROMPT_CACHING_5M=1`.
  - To verify: `claude -p "hello" --output-format json` reports `ephemeral_1h_input_tokens` vs `ephemeral_5m_input_tokens`.
  - Source: [Claude Code prompt caching](https://code.claude.com/docs/en/prompt-caching) (docs, fetched 2026-12-07)
- **API credits on plans:** Max, Ultra and Team plans include monthly API credits that can be claimed. — [Pricing FAQ](https://platform.claude.com/docs/en/about-claude/pricing)
- **Effort defaults in Claude Code:** Opus 5.5, Sonnet 5.5, Haiku 5.5 and Fable 5.2 default to `medium`. Opus 4.7 defaults to `xhigh`; other models default to `high`. — [Model config](https://code.claude.com/docs/en/model-config)

**How Claude Code uses prompt caching**
- **Every request re-sends everything:** each message is a new API request that re-sends "the system prompt, your project context, every prior message and tool result, and your new message."
  - The cache matches the prefix exactly: "There is no per-file or per-segment caching."
  - Source: [Claude Code prompt caching](https://code.claude.com/docs/en/prompt-caching)
- **Cache layers:**

  | Layer | Content | Changes when |
  |---|---|---|
  | System prompt | Core instructions and tool definitions | The tool set changes |
  | Project context | CLAUDE.md, auto memory, unscoped rules | Session start, `/clear`, `/compact` |
  | Conversation | Messages and tool results | Every turn |

  - Model and effort level also scope the cache.
  - Source: [Claude Code prompt caching](https://code.claude.com/docs/en/prompt-caching)
- **Cache scope:** effectively one machine and one directory. Parallel sessions in the same directory can share a cache. — [Claude Code prompt caching](https://code.claude.com/docs/en/prompt-caching)
- **Gateways:** a gateway that "removes the markers while returning success" makes "your entire conversation history bill as uncached input on every turn." This matters if any proxy is put in front of Claude Code (inferred relevance). — [Claude Code prompt caching](https://code.claude.com/docs/en/prompt-caching)
- **Design rationale (Thariq Shihipar, Claude Code team, Apr 30, 2026):** "Lessons from building Claude Code: Prompt caching is everything".
  - The team runs alerts on cache hit rate and "declare[s] SEVs if they're too low."
  - "A few percentage points of cache miss rate can dramatically affect cost and latency."
  - Prompt layout: static system prompt and tools, then CLAUDE.md, then session context, then messages.
  - Past cache-breaking bugs: a timestamp in the system prompt, and tool definitions shuffled in a different order each request.
  - Source: [Claude blog](https://claude.com/blog/lessons-from-building-claude-code-prompt-caching-is-everything) (redirects to claude.dev)
- **Measuring your own cache use:**
  - `/usage` shows a `Prompt cache (main)` line (v2.1.251+). Example from the docs: "14 requests · 91% of input tokens from cache · 2 misses … · 1 expected rebuild (compaction or tool-result clearing) · warm (1h TTL…)".
  - From v2.1.260 it names a likely cause of misses.
  - It covers the main conversation only, not subagents.
  - Source: [Claude Code costs](https://code.claude.com/docs/en/costs)

### Inferences
- **Inferred (arithmetic from the price table) — write vs re-read on Sonnet 5.5.**
  - A token that enters context and is carried for N more requests costs, in units of base input: (1.25 + 0.05·N) with 5-minute TTL, or (2 + 0.05·N) with 1-hour TTL.
  - Re-reads cost more than the one-time write only after **25 requests (5m) or 40 requests (1h)**. On 0.1× models the crossover is 12.5 or 20.
  - On Sonnet 5.5, then, the *first write* of each new token (tool output, assistant text) is a much larger share of its lifetime cost than older 0.1×-based analyses imply.
  - Keeping a token out of context saves both its write and all its re-reads. `/clear` and compaction save only future re-reads.
- **Inferred (arithmetic) — example tool output.** A 10K-token tool output on Sonnet 5.5 (5m) costs $0.025 to write and $0.001 per later request to re-read: $0.045 if carried 20 requests, $0.125 if carried 100.
- **Inferred — Haiku 5.5 in real sessions.** Claude Code contexts commonly exceed 100K tokens (see Q3: decost median context is 60K in the first 20 calls and 152K in calls 21–100). A Haiku 5.5 main session would therefore often pay the >100K rates.
  - Repricing the ji_ai token mix (Q3) gives about **$72 per billion tokens on Haiku 5.5 above 100K**, vs about $192 on Sonnet 5.5 (5m).
  - That is roughly 2.7× cheaper, not the 20× the ≤100K list price suggests.
- **Inferred — default model check.** The reader says "mostly Sonnet" while the documented default is Opus 5.5 (2× Sonnet 5.5 on every line). Check `/model` and `/config`; the costs page lists "Opus left as the default model" as a usual cause of high spend.

### Gaps
- No published conversion of cache reads vs writes into subscription plan-limit units, so "usage" weighting on Pro/Max is opaque.
- ccusage's README does not say whether it prices 1-hour writes at 2× (Q3). On subscriptions, 1h-tier writes may be under-priced by tools that assume 1.25× (see the PrimeLine finding in Q3).
- Bedrock and Vertex prices, and their 1-hour TTL availability, were not checked.

---

## Q2. Anthropic's current Claude Code cost guidance

### Takeaway
- **Average cost:** Anthropic now states "around $13 per developer per active day and $150–250 per developer per month, with costs remaining below $30 per active day for 90% of users" across enterprise deployments. This supersedes the older "$6/day, below $12 for 90%" figure, changed around April 15–16, 2026.
- **Recommended levers:** clear between tasks, pick Sonnet over Opus, preprocess output with hooks, move instructions to skills, delegate verbose work to subagents, and tune effort.
- **New `/usage` attribution:** it shows which skills, subagents and MCP servers drive usage, with recommendations.

### Cited Findings
- **Current averages:** "Across enterprise deployments, the average cost is around $13 per developer per active day and $150-250 per developer per month, with costs remaining below $30 per active day for 90% of users." — [Claude Code costs](https://code.claude.com/docs/en/costs) (docs, fetched 2026-12-07)
- **Superseded figures:** the page earlier said "$6 per developer per day… below $12 for 90% of users". Coverage reports the change around April 15–16, 2026 ("Anthropic doubles its estimate…"). — [Yahoo Finance / Business Insider](https://finance.yahoo.com/sectors/technology/articles/anthropic-quietly-doubles-estimate-much-220101627.html); [Let's Data Science](https://letsdatascience.com/news/anthropic-doubles-claude-code-developer-cost-estimate-2f1d51b3). Both are search-result pointers only and were not fetched; outlets give inconsistent dates.
- **Rate-limit guidance (TPM and RPM per user, by team size):**

  | Team size | TPM per user | RPM per user |
  |---|---|---|
  | 1–5 | 200k–300k | 5–7 |
  | 5–20 | 100k–150k | 2.5–3.5 |
  | 20–50 | 50k–75k | 1.25–1.75 |
  | 50–100 | 25k–35k | 0.62–0.87 |
  | 100–500 | 15k–20k | 0.37–0.47 |
  | 500+ | 10k–15k | 0.25–0.35 |

  Source: [Claude Code costs](https://code.claude.com/docs/en/costs)
- **Background token usage:**
  - Session recap and idle compaction can use tokens while idle.
  - Prompt suggestions send a short request after each response that "is mostly cache reads plus a few output tokens".
  - "Why usage climbs in a long session" lists: long context, cache misses after breaks, scheduled tasks (each sends full context), background-command check-ins, cross-session messages, and goal check-ins (≤3 idle check-ins per goal since v2.1.246; `CLAUDE_CODE_GOAL_CHECKIN_MINUTES=0` turns them off).
  - It also lists subagents and workflows, agent teammates, and compaction: "`/compact` reads the conversation it summarizes… When you want a fresh start instead of continuity, `/clear` costs nothing."
  - Source: [Claude Code costs](https://code.claude.com/docs/en/costs)
- **Idle compaction:** runs on conversations whose context exceeds `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS` (default 200,000, minimum 100,000). It is on by default (v2.1.290+); turn it off with `idleCompaction: false`. — [Env vars](https://code.claude.com/docs/en/env-vars)
  - It can trigger when a long conversation sits idle on the 1-hour TTL. — [Claude Code prompt caching](https://code.claude.com/docs/en/prompt-caching)
- **Recommendations listed:**
  - `/clear` between tasks, using `/rename` and `/resume` to return later.
  - `/compact` with focus instructions, or a "Compact instructions" section in CLAUDE.md.
  - Sonnet for most coding, Opus reserved for hard reasoning, and `model: haiku` for simple subagents.
  - MCP tools are deferred by default. "Prefer CLI tools when available… `gh`, `aws`, `gcloud`… are still more context-efficient than MCP servers because they don't add any per-tool listing." Disable unused servers.
  - Code intelligence plugins: "A single 'go to definition' call replaces what might otherwise be a grep followed by reading multiple candidate files."
  - Preprocessing hooks: "Instead of Claude reading a 10,000-line log file to find errors, a hook can grep for `ERROR`… reducing context from tens of thousands of tokens to hundreds" (no measurement given).
  - Move CLAUDE.md content to skills and "Aim to keep CLAUDE.md under 200 lines".
  - Thinking: "Thinking tokens are billed as output tokens, and the default budget can be tens of thousands of tokens per request." Thinking can't be turned off on Opus 5.5, Sonnet 5.5, Haiku 5.5 or Fable, so use `/effort` there.
  - Delegate verbose operations to subagents.
  - Agent teams "use approximately 7x more tokens than standard sessions when teammates run in plan mode".
  - Write specific prompts, use plan mode, press Esc early, `/rewind`, and give verification targets.
  - Source: [Claude Code costs](https://code.claude.com/docs/en/costs)
- **`/usage` plan breakdown (Pro, Max, Ultra, Team, Enterprise):**
  - Attributes recent usage to skills, subagents, plugins and individual MCP servers.
  - Shows recommendation rows for behaviors behind ≥10% of usage. Example: "25%  Trim ~/code/api/CLAUDE.md · 49k tokens per request".
  - Pressing `f` applies recommendations it can act on (v2.1.305+).
  - Source: [Claude Code costs](https://code.claude.com/docs/en/costs)
- **Usual causes of high spend:** "Unexpectedly high spend on an API or cloud-provider plan usually traces back to long sessions that were never cleared or to Opus left as the default model." — [Claude Code costs](https://code.claude.com/docs/en/costs)
- **Coding vs chat seats:** "one debugging session can consume more than a day of chat." — [Claude Code costs](https://code.claude.com/docs/en/costs)
- **Contracted rates:** the `modelPricing` managed setting (v2.1.242+) makes `/usage`, the status line and OTel report at contracted rates. It doesn't change billing. — [Claude Code costs](https://code.claude.com/docs/en/costs)

### Inferences
- The reader's ~$120/month (mostly Sonnet) is below Anthropic's enterprise average of $150–250/month. Consistent with Sonnet use and with long sessions being the main lever (inferred).
- Anthropic's own guidance treats long un-cleared sessions as the top cost driver. That agrees with the public data in Q3, where cost concentrates in a few long sessions (inferred).

### Gaps
- Anthropic does not publish the token-type split (reads, writes, input, output) or model mix behind the $13/day figure.
- No measured effect sizes are given for any recommendation on the costs page.

---

## Q3. Public, data-backed analyses of real usage: split of tokens and dollars, and attribution to tool results

### Takeaway
- **Same shape across four single-user datasets (2026):**
  - Cache reads are about 97% of *tokens* but only about 42–60% of *dollars*.
  - Cache writes are about 25–42% of dollars, and more when billed at the 1-hour tier.
  - Output is about 11–15%. Uncached input is about 0%.
  - Cost concentrates in a few long sessions.
- **Attribution:** the only per-tool study found tool results ≈ 34% of all re-read tokens. Bash made up 67% of that, the Read tool 17.5% and MCP 5%. Startup context was ≈ 32%, and ≈ 33% was unattributed.

### Cited Findings
- **decost.ai, "Claude Code and Codex Token Usage, Measured" (Brad Smith, Sept 30, 2026).** [Source](https://decost.ai/guides/claude-code-codex-token-usage-measured)
  - **Dataset:** Claude Code, 65,009 calls across 373 sessions, Jul 3 – Oct 1, 2026. Mostly Fable 5 and Opus 5. Priced at API list rates as API-equivalent cost; total $15,656.63.
  - **Split:**

    | Category | Share |
    |---|---|
    | Cache reads | 97.5% of input-side tokens; 52.3% of dollars |
    | 1-hour cache writes | 72.1% of write tokens; 24.5% of dollars |
    | 5-minute cache writes | 5.6% of dollars |
    | Uncached input | 0.02% of input tokens; 2.5% of dollars, as extracted (looks internally inconsistent; verify) |
    | Output | 15.1% of dollars |

    Reads plus writes come to about 82% of cost.
  - **Context growth:** median context per call is 60,166 tokens (calls 1–20), 151,974 (21–100), 332,925 (101–300) and 441,048 (301+). Mean cache read is 222,036 tokens per call.
  - **Concentration:** the top 10% of sessions are 80.2% of cost. Median session cost: $4.08.
  - **Subagents:** 23.1% of cost.
  - **Counting pitfall:** summing every streamed JSONL line overstated tokens by 124.3%.
  - No attribution to tool types.
- **jidonglab, "Claude Code Token Usage: 97% of 44.6B Tokens Were Cache Re-Reads" (DEV, Nov 4; year not shown, inferred 2026 because Opus 5.5 / Sonnet 5.5 pricing is used).** [Source](https://dev.to/ji_ai/claude-code-token-usage-97-of-446b-tokens-were-cache-re-reads-18ji)
  - **Dataset:** 30 days, 192,178 requests, 889 main sessions, 5,696 subagents. The author is on a subscription; list prices are a "measuring stick". Total ≈ $15,290.
  - **Split:**

    | Bucket | Tokens | Share of tokens | List cost | Share of cost |
    |---|---|---|---|---|
    | Cache reads | 43.24B | 97.03% | $8,661 | 56.6% |
    | Cache writes | 1.20B | 2.70% | $4,846 | 31.7% |
    | Output | 122.3M | 0.27% | $1,781 | 11.6% |
    | Uncached input | 454K | <0.01% | ~$2 | <0.1% |

  - **Long contexts:** requests over 200K context were 41.7% of requests and 59.6% of cost.
  - **Attribution of re-reads ("tool rent"):** Bash 67.2% (9.98B tokens), Read 17.5% (2.60B), MCP 5.3% (0.78B), Write 2.2%.
    - Bash file-reading commands (cat, sed, head, tail…) ran 42,453 times vs 29,968 Read-tool calls.
    - Across all cache reads: startup context 32.2%, tool results 34.4%, unattributed 33.4%.
    - Method: context growth between requests, split by characters, capped at chars/2.5. The author calls it deliberately low.
  - **Subagents:** 58% of cost. Median subagent started with 68,815 tokens. Subagent startup context ≈ $2,874 (18.8% of the month).
  - **Idle expiry:** 649 cache rebuilds ≈ $740 (4.8%).
  - **Counting pitfall:** a naive sum was 2.09× the deduplicated total; deduplicate by `message.id`.
- **wartzar-bee, "Where your Claude Code bill actually goes — I measured 66 of my own sessions" (DEV, May 29; year not shown, edited Aug 19).** [Source](https://dev.to/wartzarbee/where-your-claude-code-bill-actually-goes-i-measured-66-of-my-own-sessions-471e)
  - **Dataset:** 66 sessions, $2,650.90, 4,339 turns.
  - **Pooled split:** cache reads 60%, writes 25%, output 15%, fresh input ~0%.
  - **Median session:** re-sent context is only ~24% of spend. Cache efficiency is ~83% median vs 98% pooled.
  - **Context peaks:** median session ~29 turns with peak context ~45K. Average peak 251,371; heaviest 999,541.
  - Models and write tier not stated.
- **PrimeLine (Robin), "Is Your Claude Code Cache Really 96% Efficient?" (Aug 30, 2026; updated Oct 2, 2026).** [Source](https://primeline.cc/blog/claude-md-cache-cost)
  - **Dataset:** 63,880 requests from 3,031 transcripts, Jul 30 – Aug 29, 2026. 70.5% Opus 5; Claude Code 2.1.251.
  - **Hit rate:** 96.59% aggregate, but 86.41% for the median session and 76.33% at p25.
  - **Writes:** in the median session, writes are 75.9% of cache-input cost vs 41.4% in aggregate.
  - **Tier:** every write was on the 1-hour tier. Assuming 1.25× (described as "the common assumption") understates the write share: 30.6% vs 41.3%. Subagents moved to the 5-minute tier on Sept 10, 2026.
  - **Subagent sidechains:** 92.65% hit rate; 61.3% of their input bill is writes.
- **Anthropic's illustrative `/usage` example:** "claude-sonnet-4-6: 1.2k input, 5.3k output, 940.0k cache read, 50.0k cache write ($0.55)". [Claude Code costs](https://code.claude.com/docs/en/costs)
  - The $0.55 matches 5-minute write pricing (inferred arithmetic).
  - Split: reads 51%, writes 34%, output 14%, input 0.7%.
- **Context-window doc example session (illustrative, not measured):**
  - Before you type: ~7.9K tokens (system prompt 4,200; auto memory 680; environment 280; MCP tool names 120; skill descriptions 450; user CLAUDE.md 320; project CLAUDE.md 1,800).
  - File reads: 1,100–2,400 tokens each. `npm test` output: 1,200. Claude's analysis: 800.
  - Totals: 22,225 tokens before `/compact` and 17,095 after. The subagent used 9,890 tokens in its own window.
  - Source: [Explore the context window](https://code.claude.com/docs/en/context-window)
- **ccusage:**
  - Tracks cache-creation and cache-read tokens separately.
  - Reports: daily, weekly, monthly and session reports, `blocks` (5-hour billing windows), and `--breakdown` per model.
  - Prices from LiteLLM data; `--offline` mode is available.
  - Its README does not say whether 5-minute and 1-hour writes are priced differently.
  - Source: [ccusage GitHub](https://github.com/ryoppippi/ccusage)
- **Pointer only, not verified:** an AWS Builder post reports one Bedrock day with reads 49% and writes 39% of spend (search snippet). [AWS Builder](https://builder.aws.com/content/39k3ceAZ19qBAx8kGqY7pUmwiwW/claude-code-on-bedrock-a-cost-optimization-guide)

### Inferences
- **Inferred (arithmetic) — repricing the jidonglab token mix** (97.03% reads, 2.70% writes, 0.27% output, ~0.01% input):

  | Price sheet | Cost per 1B tokens | Reads | Writes | Output |
  |---|---|---|---|---|
  | Sonnet 5.5, 5m writes | $191.7 | 50.6% | 35.2% | 14.1% |
  | Sonnet 5.5, 1h writes | $232.2 | 41.8% | 46.5% | 11.6% |
  | Sonnet 4.6, 5m (0.1× reads) | $433.1 | 67.2% | 23.4% | 9.4% |
  | Sonnet 4.6, 1h | $493.9 | 58.9% | 32.8% | 8.2% |

  Because of the 0.05× read price, **on Sonnet 5.5 cache writes (new tokens entering context, plus rebuilds after misses or compaction) are 35–47% of dollars**. Older 0.1×-based analyses put them at 23–33%.
- **Inferred — what $120/month buys.** At that mix, $120/month on Sonnet 5.5 is roughly 520–630M tokens per month, about 97% of them cache reads. These are ballpark figures; the reader's own mix may differ.
- **Inferred (rough bracket, stated assumptions) — share attributable to tool output.**
  - Assume the reader resembles the jidonglab attribution: tool results ≈ 34% of re-read tokens, and tool results ≈ 1/3 to 2/3 of newly written tokens.
  - Then tool output would drive about $35–50 of a $120 Sonnet 5.5 (5m) month: about $21 of re-reads plus $14–28 of writes.
  - Startup context would be another ~$20 of re-reads plus its re-writes after misses.
  - This is low-confidence; measure it with JSONL parsing.
- **Inferred — Bash is the main channel.**
  - In the only attribution study, Bash output, not the Read tool, dominates re-read tool tokens.
  - File reads done through `cat`/`sed`/`head` in Bash bypass a hook that only intercepts Read.
  - For the reader's workload, `gh run view --log`, `kubectl logs/describe`, `terraform plan` and `go test` output all arrive through Bash.
- **Inferred — use percentiles, not pooled averages.** Pooled hit rates (96–98%) hide medians of ~83–86%. For a ~$120/month user with shorter sessions, writes may be the larger share. Judge from per-session numbers.

### Gaps
- No Anthropic-published fleet-level split of reads, writes, input and output.
- All public datasets are single heavy users, mostly on Opus or Fable with subscriptions. None is a Sonnet-only API user at ~$120/month.
- Only one study attributes re-reads to tool types, and a third of its reads are unattributed.
- No study separates thinking tokens within output, or attributes *cache writes* (as opposed to reads) to tool results.
- decost's uncached-input dollar share looks inconsistent with its token share.

---

## Q4. Fixed per-turn overhead (system prompt, tool definitions, MCP, CLAUDE.md/memory, skills)

### Takeaway
- **What the docs say:** about 7.9K tokens load before the first prompt (system prompt about 4.2K).
- **What real logs show:** startup contexts are far larger. The median subagent started at 68.8K tokens, and median context in the first 20 calls was 60K. Startup context was about 32% of all re-read tokens in one study.
- **MCP:** deferral is now the default, so only tool names and server instructions load. That removed what used to be a 55K–134K-token overhead.
- **Skills and hooks:** skills cost about 100 tokens each until invoked. Hooks cost zero context unless they return output.

### Cited Findings
- **Illustrative pre-prompt load:** system prompt 4,200; auto memory 680; environment 280; MCP tool names 120; skill descriptions 450; `~/.claude/CLAUDE.md` 320; project CLAUDE.md 1,800. The docs say these are "illustrative and vary with your CLAUDE.md size, MCP servers, and file lengths… run `/context`" for real numbers. — [Explore the context window](https://code.claude.com/docs/en/context-window)
- **Context cost by feature:**

  | Feature | Context cost |
  |---|---|
  | CLAUDE.md | Every request |
  | Output style | Every request |
  | Skills | "Low (descriptions every request)" |
  | MCP servers | "Low until a tool is used" |
  | Code intelligence | "Low; reduces file reads elsewhere" |
  | Subagents | "Isolated from main session" |
  | Hooks | "Zero, unless hook returns additional context" |

  Source: [Extend Claude Code / features overview](https://code.claude.com/docs/en/features-overview)
- **CLAUDE.md:** "Keep CLAUDE.md under 200 lines", and move reference material to skills or path-scoped `.claude/rules/`. — [Features overview](https://code.claude.com/docs/en/features-overview); [Claude Code costs](https://code.claude.com/docs/en/costs)
- **Auto memory:** the first 200 lines or 25KB of MEMORY.md load at session start. — [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works)
- **Skills, progressive disclosure:**
  - Level 1 metadata: "~100 tokens per Skill", always loaded.
  - Level 2 SKILL.md body: "Under 5k tokens", loaded when triggered.
  - Level 3: "Scripts run through bash, and only their output enters context." "the script code itself never enters context."
  - Source: [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) (docs, fetched 2026-12-07)
  - Claude Code's skill-metadata budget "scales dynamically at 1% of the context window, with a fallback of 8,000 characters" (`SLASH_COMMAND_TOOL_CHAR_BUDGET`). — [Env vars](https://code.claude.com/docs/en/env-vars)
  - `disable-model-invocation: true` keeps a skill's description out of context. — [Features overview](https://code.claude.com/docs/en/features-overview)
  - After compaction, invoked skill bodies are "re-injected, capped at 5,000 tokens per skill and 25,000 tokens total". — [Explore the context window](https://code.claude.com/docs/en/context-window)
- **MCP tool search (default):**
  - "Only tool names and server instructions load at session start, so adding more MCP servers has minimal impact on your context window."
  - `ENABLE_TOOL_SEARCH`: unset or `true` defers tools; `auto` loads tools upfront while definitions total under 10% of the context window; `auto:N` sets a custom percentage; `false` loads everything upfront.
  - Supported on Opus 4 / Sonnet 4 / Haiku 4.5 and later.
  - Server instructions and upfront tool descriptions are cut at 4,096 characters; deferred tool descriptions at 16,384.
  - Source: [Claude Code MCP](https://code.claude.com/docs/en/mcp) (docs, fetched 2026-12-07)
- **Historical (Anthropic, Nov 24, 2025):**
  - Five MCP servers with 58 tools took about 55K tokens (GitHub ~26K, Slack ~21K, Jira ~17K). Anthropic observed 134K tokens internally before optimization.
  - Tool Search cut context from ~77K to ~8.7K (an "85% reduction"; the stated figures imply ~89%).
  - MCP eval accuracy rose 49% → 74% (Opus 4) and 79.5% → 88.1% (Opus 4.5).
  - Source: [Advanced tool use](https://www.anthropic.com/engineering/advanced-tool-use)
- **Cloudflare (Matt Carey, Feb 20, 2026; modified Jul 15, 2026):** their API as native MCP tools would take "1.17 million tokens" (the page metadata says "over 2 million"). Code Mode takes about 1,000 tokens with two tools, `search()` and `execute()`; claimed 99.9% reduction, measured with tiktoken. — [Cloudflare blog](https://blog.cloudflare.com/code-mode-mcp/)
- **Subagent startup context:**
  - Contents: own system prompt, delegation message, CLAUDE.md, git status snapshot, preloaded skills, sibling roster.
  - Built-in Explore and Plan skip CLAUDE.md and git status "to keep research fast and inexpensive."
  - A warning appears when custom subagent descriptions exceed 15,000 tokens.
  - Source: [Subagents](https://code.claude.com/docs/en/sub-agents)
- **Real-world startup size:**
  - jidonglab: startup context 32.2% of all cache reads; median subagent started with 68,815 tokens. — [jidonglab](https://dev.to/ji_ai/claude-code-token-usage-97-of-446b-tokens-were-cache-re-reads-18ji)
  - decost: median context 60,166 tokens over calls 1–20. — [decost.ai](https://decost.ai/guides/claude-code-codex-token-usage-measured)
  - PrimeLine: one author's always-loaded surface was 102,912 bytes over 1,432 lines across 18 files. — [PrimeLine](https://primeline.cc/blog/claude-md-cache-cost)
- **Very large fixed prefixes:** if "more than about 180K tokens of system prompt, tools, and instruction files" go with each request, the auto-compact window is raised for that conversation. — [Model config](https://code.claude.com/docs/en/model-config)
- **Hooks:** a hook's `additionalContext` and plain stdout are capped at 10,000 characters. Over the cap, output goes to a file with a 2,000-character preview. — [Hooks](https://code.claude.com/docs/en/hooks)
- **Third-party `/context` snapshots (low weight; version-dependent):**
  - A Jan 16, 2026 blog showed System tools 11.6k, Memory 743, MCP tools 82.0k (41%) and 45.0k reserved. The page returned 404 at fetch; numbers come from a search snippet, and the MCP figure likely predates default deferral. [Danny Willems blog](https://dannywillems.github.io/2026/01/16/claude-code-context-command.html)
  - Morphllm "typical" values: System tools ~17,600, autocompact buffer ~33,000. This is an SEO page and low weight. [Morphllm](https://morphllm.com/claude-code-context-window)

### Inferences
- **Inferred (arithmetic) — cost of a fixed prefix on Sonnet 5.5.**
  - A 30K-token cached startup prefix costs $0.003 per request in reads, about $3 per 1,000 requests.
  - It is re-written at 1.25× or 2× ($0.075 or $0.12) after every miss, compaction, or new subagent.
  - jidonglab's simulation: trimming 10K tokens of startup context would save 3.8% of the month.
- **Inferred — why per-session overhead adds up.** Subagents each write their own startup prefix and get a 5-minute TTL. Frequent subagent use multiplies fixed overhead; jidonglab measured subagent startup at 18.8% of monthly cost.
- **Inferred — CLAUDE.md trimming may be weak for cost.** PrimeLine cites a third-party benchmark (Johnathen Chilcher, secondhand): a 60–70% character cut gave only 5–13% token savings, and compressed instructions lowered quality. Trimming CLAUDE.md may be more about accuracy than cost unless it is very large.

### Gaps
- No official, current token count for Claude Code's own system prompt plus built-in tool definitions; the docs give only an illustrative 4,200. Run `/context` (or `/context all`) to measure.
- Unknown how much "system reminders" (file-change notices, attribution lines) add per turn.

---

## Q5. Techniques against re-reading cost (and cache behavior)

### Takeaway
- **What reduces re-reading:** `/clear` (free), compaction (now defaults to about 400K on 1M models), `/rewind` (cache-friendly), and subagents that isolate exploration.
- **What wastes it:** mid-session model switches, effort changes on most models, fast-mode toggles, MCP or plugin changes when tools load upfront, and idle gaps longer than the TTL.
- **Evidence quality:** no controlled before/after measurements of these techniques exist in Claude Code. Public data only shows context growing about 7× over long sessions and cost concentrating in long sessions.

### Cited Findings
- **`/clear`:** "costs nothing." Session totals reset on `/clear` (v2.1.211+). — [Claude Code costs](https://code.claude.com/docs/en/costs)
- **`/compact` mechanics:**
  - The summary request reuses the session's prefix. While the cache is warm, "A mid-session `/compact` then costs a fraction of what the context size suggests."
  - After a break longer than the TTL it "reprocesses that history as uncached input… This is why `/compact` costs the most when you resume an old session."
  - Compaction invalidates the conversation layer, and the project-context layer is rebuilt.
  - Tip: run `/compact` at natural breaks, or `/rewind` to abandon a path, because rewinding "truncates back to a prefix that is already cached."
  - Source: [Claude Code prompt caching](https://code.claude.com/docs/en/prompt-caching)
  - Design rationale: "cache-safe forking", where the compaction call shares the parent prefix. — [Claude blog, Apr 30, 2026](https://claude.com/blog/lessons-from-building-claude-code-prompt-caching-is-everything)
- **What survives compaction:**
  - Claude Code re-reads up to five recently modified files. Files over 5,000 tokens come back as path references only.
  - Path-scoped rules and nested CLAUDE.md reload on demand.
  - Source: [Explore the context window](https://code.claude.com/docs/en/context-window)
- **Auto-compact defaults (changed recently):**
  - Current native-1M models (Sonnet 5+, Opus 4.7+, Haiku 5.5, Fable) default to `auto` = 400K. Compaction runs at about 367K tokens.
  - The docs say: "Your later requests are smaller when compaction runs sooner, so long sessions use fewer tokens."
  - `/autocompact 1M` restores about 967K.
  - Before v2.1.334 the window was 1M, so older measurements (e.g., decost's 441K median context after 300 calls) reflect the old default (inferred).
  - Sonnet 4.6 and Opus 4.6 without `[1m]` compact at 200K.
  - Controls: `/autocompact`, `autoCompactWindow`, `--autocompact`, `CLAUDE_CODE_AUTO_COMPACT_WINDOW` (minimum 100K).
  - Source: [Model config](https://code.claude.com/docs/en/model-config)
- **Cache invalidators** (the next request misses part or all of the cache):
  - Switching models.
  - Changing effort, except Fable 5.1+, Opus 5.5, Sonnet 5.5 and Haiku 5.5 with an API key or subscription. On Bedrock, Vertex or gateways it invalidates even on those models.
  - Toggling fast mode.
  - Connecting or removing an MCP server, only when tools load upfront. With deferral, "Claude Code keeps the tool list from the conversation's first request."
  - Enabling or disabling a plugin that provides MCP servers.
  - Denying a whole tool, only when tool search is off.
  - Compaction.
  - Accumulating many images.
  - Upgrading Claude Code (the first conversation after an upgrade builds from the top).
  - `opusplan` makes every plan-mode toggle a model switch.
  - Source: [Claude Code prompt caching](https://code.claude.com/docs/en/prompt-caching)
- **Cache-safe actions:** editing repo files, editing CLAUDE.md mid-session (not reloaded until `/clear` or `/compact`), changing permission mode, changing output style, invoking skills and commands (injected as user messages), `/recap`, `/rewind`, and spawning a subagent. "Plan mode and skill loading… append their instructions as conversation messages, so the cached prefix stays intact." — [Claude Code prompt caching](https://code.claude.com/docs/en/prompt-caching)
- **Model switching for cheap questions:** "Prompt caches are unique to models." Switching to Haiku at 100K tokens into an Opus conversation for an easy question costs more, because Haiku's cache must be rebuilt. The recommended alternative is subagents with a hand-off message. — [Claude blog, Apr 30, 2026](https://claude.com/blog/lessons-from-building-claude-code-prompt-caching-is-everything)
- **Subagents:**
  - "verbose output stays in the subagent's context while only the relevant summary returns."
  - A subagent's first request doesn't read the parent's cache. It gets a 5-minute TTL even on subscriptions. Forks inherit the parent's cache.
  - Workflow fan-outs hold same-prefix agents up to 5 seconds so they can read the first agent's cache.
  - Sources: [Subagents](https://code.claude.com/docs/en/sub-agents); [Claude Code prompt caching](https://code.claude.com/docs/en/prompt-caching)
  - Measured share of cost: 23.1% (decost) and 58% (jidonglab). Subagents are not free. — [decost.ai](https://decost.ai/guides/claude-code-codex-token-usage-measured); [jidonglab](https://dev.to/ji_ai/claude-code-token-usage-97-of-446b-tokens-were-cache-re-reads-18ji)
- **Cheaper models for subagents:**
  - Precedence: per-invocation model, then the definition's `model` field, then `CLAUDE_CODE_SUBAGENT_MODEL`, then the parent's model.
  - `CLAUDE_CODE_SUBAGENT_MODEL=haiku` plus `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (v2.1.257+) forces every subagent onto one model. The variable alone "doesn't change the model Explore and Plan run on."
  - **Superseded:** the Apr 30, 2026 blog says "Claude Code's Explore agents use Haiku". The current docs say Explore runs on "the parent conversation's model" (Opus or Fable when the parent runs Fable). To make Explore cheap, define a user subagent named `Explore` with `model: haiku`.
  - Sources: [Subagents](https://code.claude.com/docs/en/sub-agents); [Claude blog](https://claude.com/blog/lessons-from-building-claude-code-prompt-caching-is-everything)
- **TTL choice:**
  - 5-minute writes are 1.25×; 1-hour writes are 2×.
  - Main conversation defaults to 1 hour on a subscription within plan usage, otherwise 5 minutes.
  - "The longer TTL helps when you leave a session idle and come back… It costs more on short bursts of work that never idle past five minutes."
  - Source: [Claude Code prompt caching](https://code.claude.com/docs/en/prompt-caching)
  - Measured: idle cache expiry caused 649 rebuilds, about $740 (4.8% of one month). — [jidonglab](https://dev.to/ji_ai/claude-code-token-usage-97-of-446b-tokens-were-cache-re-reads-18ji)
- **Measured context growth:** median context per call rose from 60K (calls 1–20) to 441K (calls 301+), 7.3×. — [decost.ai](https://decost.ai/guides/claude-code-codex-token-usage-measured)
  - Requests over 200K context were 41.7% of requests and 59.6% of cost. — [jidonglab](https://dev.to/ji_ai/claude-code-token-usage-97-of-446b-tokens-were-cache-re-reads-18ji)
- **Practitioner advice (no measured effects):**
  - PrimeLine: "use one model per session, decide the tool set up front, and prefer compaction to `/clear`", and bundle related subagent work. — [PrimeLine](https://primeline.cc/blog/claude-md-cache-cost)
  - wartzar-bee: `/compact` early and start fresh sessions when the task changes. — [wartzar-bee](https://dev.to/wartzarbee/where-your-claude-code-bill-actually-goes-i-measured-66-of-my-own-sessions-471e)
- **API-level analog (not Claude Code): context editing plus memory, Anthropic, Sept 29, 2025.**
  - Context editing alone: +29% on an internal agentic-search eval. With the memory tool: +39%.
  - "84% reduction in token consumption" in a 100-turn web search evaluation.
  - Model not named.
  - Source: [Claude blog: context management](https://claude.com/blog/context-management)

### Inferences
- **Inferred — re-read cost grows faster than session length.** Re-read cost is roughly the sum of context size over requests, so it grows about quadratically with session length. Capping context (the 400K auto default, `/clear`, focused `/compact`) cuts the tail where public data shows most of the cost sits.
- **Inferred — `/clear` vs compaction.** The docs' "/clear costs nothing" and PrimeLine's "prefer compaction to /clear" are not in conflict:
  - `/clear` discards history for free, but the next turn re-writes the project-context layer.
  - Compaction keeps continuity at the cost of one summary request, cheap when warm, plus a re-write of the shorter history.
  - Use `/clear` between unrelated tasks and `/compact` when continuity matters.
- **Inferred — avoid mid-session switches.** For an API-key user (5-minute TTL) who often steps away for 5–60 minutes, `promptCacheTtl: "1h"` avoids full-context re-writes. Avoid mid-session `/model` switches for "cheap" questions; route them to a Haiku subagent instead.
- **Inferred — effort on Sonnet 5.5.** Effort changes keep the cache on Sonnet 5.5 (API key or subscription), so lowering `/effort` for simple turns no longer costs a cache rebuild there. Output (including thinking) is only about 11–15% of dollars in public data, so effort mainly trims that slice (plus any reduction in tool calls; not measured here).

### Gaps
- No controlled Claude Code measurement of `/clear`, `/compact`, plan mode, Haiku subagents, or the 400K auto-compact default on total cost. Anthropic gives the direction ("long sessions use fewer tokens") but no number.
- Claude Code's own clearing of old tool results is confirmed only indirectly: `/usage` counts "expected rebuild (compaction or tool-result clearing)". Its trigger and thresholds are not documented in the pages fetched.
  - Third-party descriptions ("microcompact"; a time-based trigger such as 60 minutes) are secondhand and unverified: [ClaudeLog](https://www.claudelog.com/faqs/what-is-micro-compact), [finisky](https://finisky.github.io/en/claude-code-context-compaction).

---

## Q6. Techniques against tool-output cost

### Takeaway
- **Built-in mechanisms:** Claude Code already caps and persists large outputs. Bash keeps about 30K characters inline. Read returns at most 25K tokens per call. MCP output is capped at 25K tokens, and text over 50K characters goes to a file. Above those limits, Claude gets a file path plus a short preview.
- **Main lever:** what's left is shaping *medium* outputs before they enter context. Hooks can rewrite inputs (PreToolUse `updatedInput`) or replace outputs for built-in and MCP tools (PostToolUse `updatedToolOutput`).
- **Reported reductions:** code execution, programmatic tool calling, tool search, Code Mode and context editing report 37–99.9% token cuts in Anthropic and Cloudflare tests.
- **Third-party filters:** rtk claims 60–90% on dev commands, without independent verification. An LSP benchmark showed about 31–33% fewer tool-output tokens on a 149K-line TypeScript repo.

### Cited Findings
- **Bash output limits:**
  - Inline "up to roughly 30,000 characters by default". Past that, Claude gets "the path of a file saved to the session directory… plus a preview of up to 2,000 characters", and "Claude reads or searches the file when it needs the rest."
  - Failures get "roughly 10,000 characters" as a head-and-tail excerpt.
  - `BASH_MAX_OUTPUT_LENGTH` (default 30,000, max 150,000) sets the read-back window. It does not raise the inline ceiling.
  - `bashOutputMaxChars` (up to 128,000; v2.1.261+) sets both.
  - Source: [Tools reference](https://code.claude.com/docs/en/tools-reference) (docs, fetched 2026-12-07)
- **Read limits:**
  - "one call returns at most 25,000 tokens" (`CLAUDE_CODE_FILE_READ_MAX_OUTPUT_TOKENS`) and "refuses a whole file over 256 KB", so larger files are read in pages.
  - `allow_large: true` (v2.1.296+) can read a whole file, sized against the remaining context.
  - Glob results are capped at 100 files.
  - Source: [Tools reference](https://code.claude.com/docs/en/tools-reference)
- **MCP output limits:**
  - `MAX_MCP_OUTPUT_TOKENS` defaults to 25,000, with a warning above 10,000 tokens.
  - Text results over 50,000 characters are saved to a file and replaced with a file reference. Tools can raise this with `_meta["anthropic/maxResultSizeChars"]`, up to 500,000.
  - Error text over about 11,000 characters keeps the first and last 5,000.
  - Source: [Claude Code MCP](https://code.claude.com/docs/en/mcp)
- **PreToolUse `updatedInput`:** "Modifies the tool's input parameters before execution. Replaces the entire input object." — [Hooks](https://code.claude.com/docs/en/hooks)
  - Anthropic's docs example rewrites `npm test|pytest|go test` commands to append `2>&1 | tail -n 100`. It is verifiable via `claude --debug-file` ("modified tool input keys"). — [Claude Code costs](https://code.claude.com/docs/en/costs)
- **PostToolUse `updatedToolOutput`:**
  - "Replaces the tool's output with the provided value before it is sent to Claude. The value must match the tool's output shape." It works for built-in tools; `updatedMCPToolOutput` is MCP-only.
  - The example replaces a Bash result (`stdout`, `stderr`, `interrupted`, `isImage`).
  - Caveats: the tool has already run, and OTel spans capture the original output.
  - `decision: "block"` only adds a reason next to the output; Claude still sees the original.
  - Source: [Hooks](https://code.claude.com/docs/en/hooks)
- **Anthropic's preprocessing claim:** a hook that greps a 10,000-line log for `ERROR` reduces "context from tens of thousands of tokens to hundreds". Illustrative, not measured. — [Claude Code costs](https://code.claude.com/docs/en/costs)
- **Code execution with MCP (Anthropic, Nov 4, 2025):**
  - Token usage fell from "about 150,000 to 2,000 tokens", 98.7%.
  - In the example, a 2-hour transcript adds about 50,000 tokens by passing through context twice.
  - A 10,000-row spreadsheet is filtered in the sandbox, so the agent sees 5 rows.
  - Privacy-preserving tokenization of PII is described.
  - Caveat: it needs sandboxing, resource limits and monitoring.
  - Source: [Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp)
- **Programmatic Tool Calling (Anthropic, Nov 24, 2025):**
  - Average tokens fell from 43,588 to 27,297 (37%) on complex research tasks.
  - Internal knowledge retrieval rose from 25.6% to 28.5%; the GIA benchmark from 46.5% to 51.2%.
  - Example: about 200KB of raw expense data becomes about 1KB of results.
  - Less useful for single calls or small responses.
  - Source: [Advanced tool use](https://www.anthropic.com/engineering/advanced-tool-use)
- **Cloudflare Code Mode (Feb 20, 2026):** about 1,000 tokens for 2,500+ endpoints vs 1.17M; filtering happens in a Dynamic Worker sandbox before results return. — [Cloudflare blog](https://blog.cloudflare.com/code-mode-mcp/)
- **API context editing (`clear_tool_uses_20250919`):**
  - Defaults: trigger at 100,000 input tokens, keep the last 3 tool uses, and `clear_tool_inputs: false`.
  - `clear_at_least` "helps determine whether context clearing is worth breaking your prompt cache."
  - Clearing "invalidates cached prompt prefixes… You'll incur cache write costs each time content is cleared."
  - Source: [Context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing) (docs, fetched 2026-12-07)
  - Measured: 84% token reduction in a 100-turn web search eval (Sept 29, 2025). — [Claude blog: context management](https://claude.com/blog/context-management)
- **Skills with scripts:** "When Claude runs `validate_form.py`, the script's code never loads into the context window. Only its output… consumes tokens." — [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- **rtk ("Rust Token Killer"):**
  - The README claims "60-90%" reduction "on common dev commands" and "up to 90% less command output."
  - Demo: `rtk cargo test` 94.2%, `rtk ls` 82.3%. Measured as bytes/4; "a cut in command output is not a cut in total cost."
  - Filters cover go test, git, kubectl and docker (failures only; passing tests collapsed).
  - Integrates via `rtk init -g`, a hook that rewrites shell commands. Built-in Read, Grep and Glob "pass through untouched."
  - Telemetry is "off by default" and the README says it "collects no command content and no file contents."
  - License: Apache-2.0 CLI (the engine and proxy are BUSL-1.1). Watch for a name collision with another crate called rtk.
  - Source: [rtk-ai/rtk on GitHub](https://github.com/rtk-ai/rtk), fetched 2026-12-07; no release date visible. Third-party guide with similar claims (low weight): [DEV guide](https://dev.to/max_quimby/cut-claude-code-token-costs-60-90-with-rtk-hands-on-guide-42op)
- **LSP vs grep (CircleCI, Roger Winter, Jun 24, 2026):**
  - Setup: `vuejs/core` (~149K lines of TypeScript), Opus 4.8 and Sonnet 4.6, three find-all-references tasks.
  - Tool-output tokens: −31% (Opus 4.8) and −33% (Sonnet 4.6).
  - Cost: −3% (Opus) and −14% (Sonnet).
  - Time: +2% (Opus) and −34% (Sonnet).
  - Sonnet with grep missed references on 2 of 3 tasks; LSP "never missed."
  - Caveats: memory and cold-start costs; little difference on small projects. Single runs, no variance reported. Go uses `gopls`.
  - Source: [CircleCI blog](https://circleci.com/blog/claude-code-lsp/)
  - Vendor claims of 2–34× savings and a contrary report exist; both are low weight: [agent-lsp token-savings doc](https://raw.githubusercontent.com/blackwell-systems/agent-lsp/main/./docs/guide/token-savings.md); [Emergent](https://emergent.sh/news/why-claude-code-lsp-plugin-doesn-t-save).
- **Simulated caps on real logs (jidonglab):** capping tool results at 5K tokens would save $369 (2.4% of the month); at 2K tokens, $1,283 (8.4%). The author calls the 2K cap risky because it could cut needed data. — [jidonglab](https://dev.to/ji_ai/claude-code-token-usage-97-of-446b-tokens-were-cache-re-reads-18ji)

### Inferences
- **Inferred — where the remaining waste is.**
  - Outputs over the inline ceilings already go to disk with a 2,000-character preview. The remaining cost is *medium* outputs, up to about 30K characters (roughly 7.5K tokens at about 4 characters per token) per Bash call.
  - Each is written once at 1.25× or 2× and then re-read on every later request until `/clear` or compaction.
  - Also costly: large files read in 25K-token pages.
- **Inferred — reader's plugin coverage.**
  - The plugin intercepts Read. Public attribution data says Bash carries about 4× more re-read tool tokens than Read.
  - Two documented ways to cover Bash:
    - PreToolUse `updatedInput`: pipe `gh run view --log`, `kubectl logs`, `terraform plan`, `go test` through a local filter or Ollama summarizer.
    - PostToolUse `updatedToolOutput`: replace the Bash `stdout` with the local model's short cited answer, matching the Bash output shape.
  - Both run locally. PostToolUse sees the full output only on the machine, which is consistent with a data-stays-local policy.
  - Keep any hook-returned `additionalContext` under the 10,000-character cap.
- **Inferred (formula) — savings per intercepted output.**
  - Savings ≈ (T_full − T_answer) × base input × (write multiplier + 0.05 × N), where N is the number of later requests the output would have stayed in context.
  - Example: a 20K-token CI log replaced by a 500-token answer and carried 30 requests on Sonnet 5.5 (5m) saves about 19.5K × $2 × (1.25 + 1.5) / 1e6 ≈ $0.11 per event.
  - Real savings depend on how often this happens, and on whether summarization causes extra turns or re-fetches. The metric to watch is cost per completed task.
- **Inferred — relative value of the techniques for this workload.**
  - Highest value: CI logs (GitHub Actions), `kubectl` and `terraform plan` output, which are long and repetitive.
  - Go code navigation can use the official `gopls` code-intelligence plugin rather than grep plus reads.
  - Markdown docs and Slack-thread triage are mostly Read and MCP traffic. The MCP 25K-token cap and tool search already bound them, and CLI tools beat MCP per the docs.

### Gaps
- No independent measurement of rtk, and no Claude Code-specific measurement of PostToolUse summarization (local model or otherwise) on total cost or task success.
- No public data separating *cache-write* dollars by tool type.
- Unknown whether Claude Code's built-in tool-result clearing triggers in normal sessions, at what threshold, or how much it saves.
- The CircleCI LSP benchmark is TypeScript only, with single runs. No Go- or Terraform-specific measurements were found.
