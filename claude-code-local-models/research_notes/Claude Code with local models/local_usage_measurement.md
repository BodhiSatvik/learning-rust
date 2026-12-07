# Measured Claude Code token and cost split on one Mac (local transcripts, last 60 days)

Scope and caveats for the report writer:
- This is **one real-world sample**: personal-project Claude Code sessions on an Apple M1 Pro Mac. It is not the reader's work bill. The model mix is mostly Claude Opus 5.5; the reader mostly uses Sonnet.
- All dollar figures are **API list-price equivalents**, computed from token counts. They are not what this account actually paid; it may be on a subscription.
- Labels:
  - "Measured locally": aggregates from `~/.claude/projects/**/*.jsonl`, produced by `tools/claude_cost_split.py` (in this workspace) or by one-off scratch analyses that used the same parser on 2026-12-07.
  - "Inferred": a conclusion without a direct source, with the method stated.
- The data was still growing while I measured, because sessions were writing, so the deep-dive figures differ from the recorded script run by less than 0.5%.

## Q1. Token sums by component and model, de-duplicated, including subagents (and how the files store them)

### Takeaway
Over 2026-10-10 to 2026-12-07 (43 active days), this Mac made 26,095 unique API calls. Re-reading cached context makes up 95.6% of all tokens. New context written to cache is 3.7%, and output only 0.65%.

Summing transcript lines naively over-counts tokens about 3x. This is because every content block of a streamed reply is its own line repeating the same `usage`, and because resumed sessions copy history into new files. De-duplicating on `message.id` + `requestId`, keeping the most complete usage, is required.

### Cited Findings
**File format (docs):**
- Claude Code stores each conversation in `~/.claude/projects/<project>/<session>.jsonl`. This holds messages, tool calls, tool results, and the system prompt, tool definitions and parameters of the requests it sent. Subagent transcripts sit in `projects/<project>/<session>/subagents/` "in the same format as the session transcript". Large tool outputs spill to `<session>/tool-results/`. — [Claude Code docs: .claude directory](https://code.claude.com/docs/en/claude-directory)
- Retention:
  - Transcripts are deleted after `cleanupPeriodDays`, default 30 days. Subagent transcripts are "removed with the parent session transcript when it ages out".
  - Transcripts of sessions started or last continued in Claude Desktop or Cowork are kept "at any age", unless `desktopSessionCleanupPeriodDays` is set.
  - Transcripts are plaintext.
  - Source: [Claude Code docs: .claude directory](https://code.claude.com/docs/en/claude-directory)
- Each subagent runs in its own context window. Its transcript is stored separately from the main conversation, and auto-compaction applies to subagents based on their own context window. — [Claude Code docs: subagents](https://code.claude.com/docs/en/sub-agents)

**Usage fields (docs):**
- `cache_creation_input_tokens` equals the sum of the `cache_creation` object (`ephemeral_5m_input_tokens` + `ephemeral_1h_input_tokens`).
- Total input = `cache_read_input_tokens + cache_creation_input_tokens + input_tokens`.
- `input_tokens` covers only the tokens after the last cache breakpoint.
- Source: [Prompt caching docs](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)

**De-duplication practice in ccusage:**
- ccusage de-duplicates on `message.id` + `requestId`.
- Issue #888 reported that "first seen wins" under-counted output tokens, because Claude Code logs an intermediate usage snapshot first and the final `output_tokens` later. The reporter's example: 130,785 output tokens first-seen versus 648,562 latest on one day.
- The maintainer closed the issue on 2026-05-17, saying the loader now keeps the more complete usage entry.
- Source: [ccusage issue #888](https://github.com/ryoppippi/ccusage/issues/888)

**How this Mac's files are laid out (measured locally):**
- 1,081 transcript files (1.6 GB):
  - 203 main session files at `<project>/<session>.jsonl`;
  - 878 subagent files at `<project>/<session>/subagents/<agent>.jsonl`.
- Subagent records carry `isSidechain: true` and the parent session's `sessionId`.
- Every assistant line holds exactly one content block. A reply with N blocks (thinking, text, tool_use) is written as N lines that share `message.id` and `requestId` and repeat the `usage` object.
- 74,469 assistant lines collapse to 26,095 unique API calls. A `requestId` never differed within one `message.id`; 49 lines had no `requestId`.
- In 68 of about 21,500 multi-line replies, an earlier line held a partial `output_tokens` value (for example 40, then 131). So per field I keep the maximum.
- Keeping the first-seen line instead would have under-counted output by only 0.2% on this data (37,991,510 vs 38,077,615 tokens).
- A naive sum over all lines would count 3.05x the tokens (cache reads 17.1B naive vs 5.64B de-duplicated).
- 4,003 message ids appear in more than one file, because resumed or forked sessions copy history into new files:
  - 2,533 across main files;
  - 1,469 across subagent files;
  - 1 mixed.
  So de-duplication must be global, across files, not per file.
- The `usage` object also records:
  - `speed`: always "standard", so no fast-mode pricing applies;
  - `inference_geo`: always "global", so there is no 1.1x US surcharge;
  - `service_tier`;
  - `output_tokens_details.thinking_tokens`;
  - `server_tool_use`;
  - `iterations`: all of type "message".
- 193 `<synthetic>` assistant lines, which are local error placeholders with zero usage, are excluded.
- The transcripts also log request shapes (`api-request` and `api-request-shape` records holding the system prompt and tool list). Across 431 distinct shapes, the system prompt has a median of 31.8K characters (about 8K tokens by chars/4), and tool definitions a median of 119K characters (about 30K tokens), with a median of 51 tools.
- The request parameter `context_management` is `clear_thinking_20251015` with `keep: "all"` on all 25,496 logged requests.

**Token totals, 60-day window (measured locally; recorded script run):**

| model | calls | uncached input | cache write 5m | cache write 1h | cache read | output |
|---|---|---|---|---|---|---|
| claude-opus-5-5 | 25,148 | 52,240 | 108,892,843 | 96,084,205 | 5,459,377,360 | 36,520,708 |
| claude-fable-5-1 | 394 | 10,690 | 1,269,046 | 5,084,028 | 124,301,504 | 1,107,667 |
| claude-sonnet-5-5 | 455 | 912 | 6,004,011 | 0 | 62,917,337 | 583,400 |
| claude-fable-5-2 | 41 | 86 | 577,788 | 266,375 | 7,339,229 | 202,593 |
| claude-haiku-5-5 | 57 | 118 | 688,491 | 0 | 1,152,434 | 80,081 |

**Splits by thread (measured locally):**
- Token shares overall: cache read 95.6%, cache writes 3.7%, output 0.65%, uncached input about 0.001% (64K tokens).
- Each token written to cache is read back about 25.8x on average (35.3x on the main thread, 17.7x in subagents). This is the ratio of read tokens to write-plus-uncached tokens.
- Cache TTL by thread:
  - Main thread: all writes are 1-hour TTL (101.4M tokens; 0 at 5 minutes).
  - Subagents: all writes are 5-minute TTL (117.1M tokens; 0 at 1 hour).
  - One inspected request record shows `ttl: "1h"` breakpoints on the system prompt (one with `scope: "global"`) and on a message block.
- Output tokens: main thread 16.0M, subagents 22.4M.

#### Reusable script and recorded output
- Location: `tools/claude_cost_split.py` in this research workspace. It uses only the Python 3 standard library, makes no network calls, reads local files, and prints aggregates only (no message text, file paths or project names; MCP tools pooled into one row).
- Flags:
  - `--root` (default `~/.claude/projects`);
  - `--days` (default 30, filtered on message timestamps);
  - `--selftest` (an inline sample covering a streamed reply with a partial-usage line, a resumed-session copy, a subagent file, an out-of-window call, Haiku 5.5's over-100K tier, an unpriced model, and a logged request shape).
- `--selftest` printed `selftest ok`. The 60-day run took 9.7 s on this M1 Pro for 1.6 GB.
- Prices are hard-coded from the official pricing page, checked 2026-12-07. Matching is by model-id fragment, so dated and Bedrock/Vertex-style ids also match. Unknown models are reported as tokens only.
- To run on the work Mac:
  - `python3 claude_cost_split.py --selftest`
  - `python3 claude_cost_split.py --days 30`
  - Add `--root <dir>` for any other `.claude/projects` folder.
  - Because it is stdlib-only and offline, it fits an "all data stays on the machine" policy (inferred from the code: it only reads files and prints).
- Recorded output of `python3 claude_cost_split.py --days 60` (2026-12-07):

```text
Claude Code cost split: last 60 days (since 2026-10-08), API list prices, 203 main + 878 subagent transcripts
74,469 assistant lines -> 26,095 unique API calls (de-duplicated by message.id + requestId)

model                  calls  uncached in     write 5m     write 1h     cache read      output        USD
claude-opus-5-5       25,148       52,240  108,892,843   96,084,205  5,459,377,360  36,520,708   3,135.64
claude-fable-5-1         394       10,690    1,269,046    5,084,028    124,301,504   1,107,667     204.11
claude-sonnet-5-5        455          912    6,004,011            0     62,917,337     583,400      27.14
claude-fable-5-2          41           86      577,788      266,375      7,339,229     202,593      19.61
claude-haiku-5-5          57          118      688,491            0      1,152,434      80,081       0.14

USD share                           USD   share
re-read context (cache read)   1,130.72   33.4%
new context: uncached input        0.32    0.0%
new context: cache write 5m      581.20   17.2%
new context: cache write 1h      874.62   25.8%
output (incl. thinking)          799.78   23.6%
  of which thinking              404.79   12.0%
total                          3,386.63   main thread 58%, subagents 42%

Context content, each item counted once (est. tokens = chars/4; thinking = API count)
  tool results           36,438,564   42.1%
  thinking               19,474,698   22.5%
  injected context       18,481,380   21.4%
  tool_use inputs        10,670,508   12.3%
  user text                 770,462    0.9%
  assistant text            691,151    0.8%

Tool results: 37,041, chars p50 987 p90 10,902 p99 42,043 max 141,189
  tool                   results   est tokens  share p50 chars     p90       max
  Bash                    19,497   15,911,853  43.7%     1,058  10,313    29,996
  Read                     3,371   14,132,180  38.8%     9,688  42,579   141,189
  MCP (all servers)        3,568    2,001,728   5.5%       188   6,935    59,644
  WebFetch                 3,311    1,991,774   5.5%     1,239   3,703    47,389
  WebSearch                2,084    1,913,366   5.3%     3,663   4,752     9,242
  Agent                      841      204,491   0.6%     1,071   1,136     2,466
  AskUserQuestion            128       85,688   0.2%     2,019   5,871     8,318
  Write                    1,273       72,824   0.2%       235     266     1,026
  Edit                     1,566       70,876   0.2%       175     252       464
  SearchPlugins                1       10,136   0.0%    40,542  40,542    40,542
  Grep                        74        9,886   0.0%       169   1,120     3,518
  Artifact                     4        8,645   0.0%     2,026  29,087    29,087

Inferred: each call's cache read is split by its context mix; new context by what was added since the last call
  system prompt + tool definitions read from request logs for 85% of calls; chars/4 estimate / actual context tokens: median 0.65
  context part                         re-read USD  share new-ctx USD  share
  tool results                              358.54  31.7%      538.13  37.0%
  tool_use inputs                           118.11  10.4%      192.26  13.2%
  assistant text                              7.82   0.7%       13.53   0.9%
  thinking                                  158.44  14.0%      238.14  16.4%
  user text                                   9.72   0.9%       13.30   0.9%
  injected context                          225.03  19.9%      272.61  18.7%
  system prompt + tool defs                 253.05  22.4%      188.18  12.9%

Sessions: 176 with calls; API calls per session (incl. subagents) median 55 p90 343; user messages per session median 2 p90 13
Peak main-thread context per session (tokens): median 199,336 p90 705,372 max 965,178; compactions 9 in 8 sessions
```

### Inferences
- (Inferred) Any tool that sums transcript lines without global de-duplication will overstate usage about 3x on data like this. Keeping first-seen versus most-complete matters little here (0.2%), but ccusage's issue shows it can matter a lot on other days or versions. Keeping the maximum per field is the safe choice.
- (Inferred) The script takes the system prompt and tool-definition size from `api-request-shape` records, which exist in this Claude Code version. If the reader's version lacks them, the script falls back to reporting a single "system prompt, tool definitions and estimate gap" remainder row.

### Gaps
- Transcript totals are lower than Claude Code's own accounting. Summing the last `cost-state` record of each of 200 sessions gives $4,629.99, against $3,369 derived from transcripts at the same moment.
  - Per session the two agree closely: median ratio 1.03, p10 1.00, across 139 sessions with more than $1 of transcript cost. So the parser and prices match Claude Code's own maths.
  - The excess ($1,312) sits in a tail: 10 sessions hold 68% of it.
  - By model (cost-state vs transcripts):
    - Opus 5.5: $4,312 vs $3,119;
    - Haiku 5.5: $37.80 vs $0.14 (7.6M vs 80K output tokens);
    - Fable 5.2: $34.45 vs $19.61.
  - Likely causes (inferred, not verified):
    - forked sessions inheriting a parent's cost-state, so summing double-counts;
    - side calls that never appear as transcript assistant messages, such as WebFetch's page processing with a small model, the search calls behind WebSearch (transcript usage shows 0 `web_search_requests` although the WebSearch tool returned 2,084 results), and compaction summaries.
  - So transcript-based totals may understate the real bill by up to about 27% on this sample.
- Claude Desktop agent-mode sessions on this Mac keep their own `.claude/projects` trees under `~/Library/Application Support/Claude/local-agent-mode-sessions/` (636 transcript files). All are older than 60 days, so the window is unaffected. They are outside the requested root and were not analysed.

## Q2. Dollar share of each component, priced per model at official rates

### Takeaway
At list prices the 60-day total is $3,386.63:
- re-reading cached context: 33.4%;
- new context (cache writes plus uncached input): 43.0% (5m writes 17.2%, 1h writes 25.8%, uncached 0.01%);
- output: 23.6%, of which thinking is 12.0% of the total.

Re-reading is 95.6% of tokens but only a third of dollars. On the 0.05x-read models (Opus 5.5 and Sonnet 5.5), cache reads are cheap, while every new token is written once at 1.25x or 2x. On 0.1x-read models (Sonnet 4.6, Sonnet 5), the same token mix would make re-reading about half the bill.

### Cited Findings
**Official prices (USD per million tokens: base input / 5m cache write / 1h cache write / cache hit / output):**
- Claude Opus 5.5: $4 / $5 / $8 / $0.20 / $20.
- Claude Sonnet 5.5: $2 / $2.50 / $4 / $0.10 / $10.
- Claude Sonnet 5: $2 / $2.50 / $4 / $0.20 / $10.
- Claude Sonnet 4.6: $3 / $3.75 / $6 / $0.30 / $15.
- Claude Haiku 5.5: $0.10 / $0.125 / $0.20 / $0.01 / $0.50 for prompts up to 100,000 tokens; $0.50 / $0.625 / $1 / $0.05 / $2.50 above that.
- Claude Haiku 4.5: $1 / $1.25 / $2 / $0.10 / $5.
- Claude Fable 5.1: $10 / $12.50 / $20 / $0.25 / $50.
- Claude Fable 5.2: $8 / $10 / $16 / $0.20 / $40.
- Source: [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)

**Multipliers and modifiers:**
- 5-minute cache writes cost 1.25x base input and 1-hour writes 2x.
- Cache reads cost 0.1x on most models, but 0.05x on Claude Opus 5.5 and Claude Sonnet 5.5, and 0.025x on Fable/Mythos 5.1 and 5.2.
- Source: [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing); [Prompt caching docs](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- Haiku 5.5's prompt-length tier counts all input tokens, including cache reads and writes, and each request is priced on its own. — [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- Fast mode costs $8/$40 for Opus 5.5 (2x), and `inference_geo: "us"` applies a 1.1x multiplier. Neither occurred in this data. — [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- Claude 4.7 and later models use a newer tokenizer that produces about 30% more tokens for the same text than Sonnet 4.6 and earlier. — [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- Cache lifetime: the default is 5 minutes. A cache hit refreshes the entry at no extra cost, and lifetime is measured from the start of the request. — [Prompt caching docs](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- Switching model mid-session re-reads the whole conversation uncached, because each model has its own prompt cache. — [Claude Code settings docs](https://code.claude.com/docs/en/settings)

**Dollar totals by model (measured locally):**
- Opus 5.5: $3,135.64. Fable 5.1: $204.11. Sonnet 5.5: $27.14. Fable 5.2: $19.61. Haiku 5.5: $0.14.
- Every model in the data had an official price, so nothing was left unpriced.

**Component shares by model (measured locally):**

| model | cache read | 5m write | 1h write | output |
|---|---|---|---|---|
| Opus 5.5 | 34.8% | 17.3% | 24.5% | 23.3% |
| Fable 5.1 | 15.2% | 7.8% | 49.8% | 27.1% |
| Sonnet 5.5 | 23.2% | 55.3% | 0% | 21.5% |
| Fable 5.2 | 7.5% | 29.5% | 21.7% | 41.3% |

**By thread (measured locally):**
- Main thread: $1,950 (58%). Cache read 37.0%, 1h writes 44.8%, output 18.2%.
- Subagents: $1,432 (42%). Cache read 28.5%, 5m writes 40.5%, output 31.0%.

**Where the cache-write dollars go (measured locally):**
- 4.1% of calls (1,064) read less from cache than they wrote, so they (re)wrote most of their context. These calls account for $758, or 52% of all cache-write dollars. 538 of them read nothing from cache at all.
- The other 25,005 incremental calls account for $696.

**Typical call sizes (measured locally):**
- Context: median 163K tokens (main 293K, subagents 124K).
- Cache read: median 157K tokens.
- 5m write: median 774 tokens.
- Output: median 466 tokens, mean 1,473.

### Inferences
- (Inferred: the same measured token mix re-priced with each model family's ratios.)

  | price ratios | re-read | new context | output |
  |---|---|---|---|
  | 0.05x reads (Opus 5.5 and Sonnet 5.5; identical 1 : 1.25 : 2 : 0.05 : 5 ratios) | 34.3% | 42.4% | 23.3% |
  | 0.1x reads (Sonnet 5, Sonnet 4.6, Haiku 4.5) | 51.1% | 31.6% | 17.4% |
  | 0.025x reads (Fable 5.1 and 5.2) | 20.7% | 51.2% | 28.1% |

  Which Sonnet the reader uses therefore changes the answer to "how much is re-reading": about a third on Sonnet 5.5, about half on Sonnet 4.6 or 5.
- (Inferred) Pricing the same tokens entirely as Sonnet 5.5 gives $1,647, as Sonnet 5 $2,212, and as Sonnet 4.6 $3,319. The Sonnet 4.6 figure is overstated, because its older tokenizer yields about 30% fewer tokens for the same text.
- (Inferred) Half of the cache-write cost comes from full rewrites. These are new sessions and subagents writing their opening context, resumptions after the 5-minute (subagent) or 1-hour (main thread) cache expires, compaction, and model switches. Idle gaps and subagent fan-out are therefore cost drivers separate from context size.
- (Inferred) This Mac's usage is about $1,750 per month at list prices (about $3,387 over 58 days), roughly 15x the reader's stated $120 per month. Use the shares, not the absolute numbers.

### Gaps
- Web search fees ($10 per 1,000 searches) could not be measured from transcripts: transcript usage shows 0 server-side searches. Small-model side calls are also missing; see the Q1 gaps.
- Subscription plans, Bedrock/Vertex pricing and negotiated discounts are not modelled.

## Q3. How much of the transcript content is tool results, which tools produce it, and how large results are

### Takeaway
Counting each item once, tool results are the largest part of the conversation content:
- 42.1% by chars/4;
- about 46% after correcting chars/4 against the API's exact token counts (inferred).

Next come injected context (CLAUDE.md, reminders, skill and tool listings, hook output), thinking, and the model's own tool_use inputs. Typed user text and visible assistant text are each under 1%. Bash and Read produce 82% of all tool-result volume. Results are small at the median (about 1K characters) but heavy-tailed: p99 42K and max 141K characters.

### Cited Findings
**Content volume (measured locally; each record counted once by uuid; est. tokens = chars/4; thinking = the API's `thinking_tokens`):**

| category | est. tokens | share |
|---|---|---|
| tool results | 36.4M | 42.1% |
| thinking | 19.5M | 22.5% |
| injected context | 18.5M | 21.4% |
| tool_use inputs | 10.7M | 12.3% |
| user text | 0.77M | 0.9% |
| assistant text | 0.69M | 0.8% |

**Tool results by tool (measured locally; 37,041 results):**
- Overall size: p50 987 characters (about 250 tokens), p90 10,902 (about 2.7K), p99 42,043 (about 10.5K), max 141,189 (about 35K).

| tool | share of result volume | results | p50 chars | p90 chars | max chars |
|---|---|---|---|---|---|
| Bash | 43.7% | 19,497 | 1,058 | 10,313 | 29,996 |
| Read | 38.8% | 3,371 | 9,688 | 42,579 | 141,189 |
| MCP tools, all servers pooled | 5.5% | 3,568 | 188 | 6,935 | — |
| WebFetch | 5.5% | 3,311 | 1,239 | 3,703 | — |
| WebSearch | 5.3% | 2,084 | 3,663 | 4,752 | — |
| Agent (subagent reports returned to the main thread) | 0.6% | 841 | 1,071 | — | — |
| Write | 0.2% | — | — | — | — |
| Edit | 0.2% | — | — | — | — |
| Grep | 0.03% | 74 | — | — | — |

Glob was not among the top 12 tools.

**Content not counted in chars/4 (measured locally; counted before de-duplicating copied files, so these are upper bounds):**
- Up to 591 images and 55 PDF/document blocks inside tool results, and up to 41 user images.
- Up to 558 tool results that are `tool_reference` blocks from tool search, which the API expands into tool schemas.

**Injected context (measured locally):**
- Attachments are rendered into the context as system or user blocks.
- By rendered size, the largest types are skill listings, deferred-tool listings, MCP server instructions, CLAUDE.md-style instructions, queued commands, agent listings and hook output. This ranking is from undeduplicated totals.

**Accuracy of chars/4 (measured locally):**
- For the 85% of calls with a logged request shape, I compared (chars/4 of all context items, plus the system prompt and tools) with the API's exact context size (input + cache write + cache read).
- The estimate is low by a fairly steady factor: median ratio 0.65. Main thread 0.66 (p10 to p90: 0.62 to 0.70); subagents 0.63 (0.49 to 0.69).
- This content therefore runs about 2.6 characters per token, not 4. The direction matches the pricing page's note that Claude 4.7+ models use a tokenizer producing about 30% more tokens. — [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)

### Inferences
- (Inferred) Correcting the char-based categories by 1/0.65, while leaving thinking at its exact count, gives approximately:

  | category | share |
  |---|---|
  | tool results | 45.7% |
  | injected context | 23.2% |
  | thinking | 15.9% |
  | tool_use inputs | 13.4% |
  | user text | 1.0% |
  | assistant text | 0.9% |

- (Inferred) Bash output tops out at 29,996 characters, which looks like a truncation cap of about 30K characters. Read is the main source of very large single results (p90 about 43K characters, about 10K tokens). These two are where pre-filtering or summarising tool output would have most to work on.

### Gaps
- Images and PDFs are not sized: they are billed as image input, not by character count.
- The chars/4 correction assumes the same characters-per-token ratio for every category. Code and JSON likely tokenize differently from prose; I did not measure per category.

## Q4. Inferred: how much of the cache-read (and new-context) cost is tool output carried in context

### Takeaway
(Inferred) Tool results account for about 31.7% of cache-read dollars ($359 of $1,131) and about 37.0% of new-context dollars ($538 of $1,456). That is about $897, or 26.5%, of the whole $3,387. Bash accounts for 18.3% of cache-read dollars and Read for 10.0%. Tool output weighs more inside subagents (37.8% of their cache-read dollars) than on the main thread (28.3%).

### Cited Findings
**Method (everything here is inferred; the inputs are measured locally):**
- I rebuilt each API call's exact context path by following `parentUuid` links from the call's first line back to the conversation root. Compaction starts a new root, and abandoned branches are excluded.
- I summed the content on that path by category: chars/4, plus the exact `thinking_tokens` of earlier replies.
- I added the system prompt plus tool definitions from the call's logged request shape, using the median for the 15% of calls without one.
- Exact thinking tokens are kept as they are. The char-based categories and the system prompt plus tools are scaled together so the total equals the API's exact context size for that call.
- Each call's cache-read dollars are split in those proportions.
- Cache-write and uncached dollars are split by what was added since the previous call in the same file. When a call reads less than it writes (a cache miss), the full context mix is used instead.
- Why thinking is counted as part of the context:
  - Measured locally: every logged request sets `clear_thinking_20251015` with `keep: "all"`.
  - Measured locally: for 628 consecutive call pairs with little other new content, context growth shows a median of 97% (IQR 0.92 to 1.00) of the previous reply's thinking tokens being re-sent.

**Re-read dollars by context part (inferred):**

| context part | share of cache-read dollars |
|---|---|
| tool results | 31.7% |
| system prompt + tool definitions | 22.4% |
| injected context | 19.9% |
| thinking | 14.0% |
| tool_use inputs | 10.4% |
| user text | 0.9% |
| assistant text | 0.7% |

**New-context dollars by context part (inferred):**

| context part | share of new-context dollars |
|---|---|
| tool results | 37.0% |
| injected context | 18.7% |
| thinking | 16.4% |
| tool_use inputs | 13.2% |
| system prompt + tool definitions | 12.9% |
| user text | 0.9% |
| assistant text | 0.9% |

**Re-read dollars by tool (inferred):**
- Bash $207 (18.3% of all cache-read dollars), Read $113 (10.0%), MCP $12 (1.1%), WebSearch $11 (0.9%), WebFetch $10 (0.9%), Agent $2 (0.1%).
- Main thread: Bash $131, Read $58. Subagents: Bash $76, Read $55, WebSearch $10, WebFetch $9.

**Whole bill by origin (inferred; re-read + new-context + output, sums to $3,386.63):**

| origin | dollars | share |
|---|---|---|
| tool results carried and written | $896.67 | 26.5% |
| thinking (generated, then re-sent and re-read) | $801.37 | 23.7% |
| injected context | $497.64 | 14.7% |
| system prompt + tool definitions | $441.23 | 13.0% |
| visible output generation (text + tool calls) | $394.99 | 11.7% |
| tool_use inputs carried in context | $310.37 | 9.2% |
| user text | $23.02 | 0.7% |
| assistant text carried | $21.35 | 0.6% |

### Inferences
- (Inferred) On this sample, the largest pool a local model could plausibly shrink is tool output, about 26.5% of list-price spend. Examples are condensing Bash and Read results, or doing read-heavy exploration in a local subagent.
- Even a perfect condenser cannot remove all of that 26.5%: some output must still reach the model.
- Thinking (about 24%) and Claude Code's fixed overhead (system prompt, tool definitions and injected context, about 28% together) are comparable pools that a local model would not touch.
- (Inferred) Subagents carry 42% of spend, and their re-read cost is more tool-heavy (37.8%). Delegated exploration is therefore where tool output costs most per dollar.

### Gaps
- The attribution assumes characters-per-token is uniform across categories, and uses the previous-call delta as the content of incremental cache writes. Both are approximations.
- Images and `tool_reference` expansions are absorbed into the scaling rather than measured.
- Per-tool attribution of new-context dollars was not computed.

## Q5. Session shape: sessions, turns, peak context and compaction

### Takeaway
Sessions are few-prompt but long-running. The median session has 2 user messages, but 31 main-thread API calls (55 including subagents). Contexts get very large: half of sessions peak above 200K tokens and the p90 reaches 705K. Auto-compaction fired 9 times in 8 sessions, always at 212K to 968K tokens.

### Cited Findings
**Coverage and session counts (measured locally):**
- Data covers 2026-10-10 to 2026-12-07, with 43 active days. Nothing older exists, so "last 60 days" equals all retained data.
- `cleanupPeriodDays` is not set in user settings, so the documented 30-day default applies. Yet 58 days are present. Desktop-started sessions are documented as kept at any age. — [Claude Code docs: .claude directory](https://code.claude.com/docs/en/claude-directory)
- 176 sessions had API calls in the window (173 with main-thread calls), across 203 main and 878 subagent files.

**Calls and user messages per session (measured locally):**
- Main-thread API calls per session: median 31, p90 195, max 360.
- Including subagents: median 55, p90 343.
- User messages per session (non-tool-result, non-meta): median 2, p90 13, mean 4.7.

**Subagents (measured locally):**
- 104 of 173 sessions used at least one subagent.
- Subagents per such session: median 4, p90 20, max 56.
- 835 subagent transcripts had calls. API calls per subagent: median 11, p90 35.

**Peak context per session, exact tokens per call (measured locally):**
- Main thread: median 199K, p90 705K, max 965K.
- 50% of sessions peaked above 200K and 27% above 500K.
- Subagents: median 124K, p90 256K, max 716K.

**Compaction (measured locally):**
- 9 compaction boundaries in 8 sessions, all with `trigger: auto`.
- Pre-compaction sizes: 212,557; 324,740; 354,611; 397,578; 397,835; 456,086; 706,322; 967,773; 968,670 tokens (median 397,835).
- The largest went from 967,773 to 37,009 tokens.

**Compaction behaviour (docs):**
- Auto-compaction applies to subagents based on their own context window. — [Claude Code docs: subagents](https://code.claude.com/docs/en/sub-agents)

### Inferences
- (Inferred) With 1M-token context models, sessions here rarely compact and instead carry very large contexts. The median main-thread call re-reads about 293K tokens. That is why re-reading dominates tokens even though each read costs only 0.05x on Opus 5.5.
- (Inferred) A work setup on Sonnet with a smaller default auto-compact window would show lower peaks and more compactions. Measure it on the work Mac with `--days 30`, since CLI-only transcripts are deleted after 30 days by default.

### Gaps
- "Turns" are counted as non-tool-result user messages. Interruptions and local-command echoes may inflate this slightly.
- Sessions resumed into new files are counted under the session id on their records, not merged into one logical session.
- I did not separate interactive sessions from automated or scheduled runs, and doing so might change the medians.
