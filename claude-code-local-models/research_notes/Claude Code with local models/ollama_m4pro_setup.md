# Running Ollama for coding assist on an Apple M4 Pro MacBook (48 GB), with all data on the machine (as of 2026-12-07)

Version baseline: the latest stable Ollama is **v0.40.21** (released 4 Dec 2026, marked "Latest"); **v0.40.22** is a pre-release dated 5 Dec ([GitHub releases](https://github.com/ollama/ollama/releases)). Claude Code facts come from code.claude.com, fetched 2026-12-07. Labels used below: "(search-summary)" means the fact came from a search-result summary and I did not open the page; "(low-weight)" marks SEO, listicle or repost material; "inferred" marks my own conclusions that have no source.

## 1. Which models and quantizations fit in 48 GB with a useful context (32k–128k), and how fast are they on M4 Pro? (MoE vs dense; MLX vs llama.cpp/Ollama)

### Takeaway
On a 48 GB M4 Pro the practical choice is a 4-bit MoE with about 3–4B active parameters: Qwen3.6-35B-A3B coding (24 GB in NVFP4), Gemma 4 26B-A4B (16–18 GB) or Qwen3-Coder-30B-A3B (about 17 GB). On a 48 GB M4 Pro such a model measured about 750 tok/s prefill and 61–73 tok/s decode. A dense 27B at 4-bit on the same chip measured about 112–126 tok/s prefill and 11–15 tok/s decode, so the MoE is about 6× faster at prefill and 4–5× faster at decode. Since March 2026 (v0.19 preview), Ollama runs MLX-format tags (`nvfp4`, `mxfp8`, `-mlx`) on Apple's MLX engine. Since v0.30.0 (May 2026), llama.cpp sits beside MLX and runs GGUF models. The newest model, Qwen4-35B-A3B (added 4 Dec 2026), is 36–37 GB and does not fit comfortably.

### Cited Findings
**Model sizes in the Ollama library (pages fetched 2026-12-07)**
- **qwen3.6** (256K context; text and image input). `qwen3.6:35b-a3b-coding-nvfp4` is **24GB (MLX)**. `qwen3.6:35b-a3b-coding` is 23–24GB, `qwen3.6:35b-a3b-coding-mtp-q4_K_M` is 23GB, `qwen3.6:35b-a3b-q4_K_M` is 24GB, `qwen3.6:35b-a3b-coding-mxfp8` is 38GB (MLX) and `qwen3.6:35b-a3b-q8_0` is 39GB. The dense 27B: `qwen3.6:27b-coding-nvfp4` is **19GB (MLX)**, `qwen3.6:27b-q4_K_M` is 17GB and `qwen3.6:27b-coding-mxfp8` is 30GB (MLX) — [ollama.com/library/qwen3.6/tags](https://ollama.com/library/qwen3.6/tags). The page labels MLX tags and leaves the others unlabeled; that the unlabeled tags are GGUF is inferred.
- **gemma4** (256K context for 12b/26b/31b). `gemma4:26b-nvfp4` is 16GB (MLX), `gemma4:26b-a4b-it-q4_K_M` 18GB, `gemma4:26b-a4b-it-qat` 16GB, `gemma4:26b-a4b-it-mtp-q4_K_M` 19GB and `gemma4:26b-a4b-it-q8_0` 28GB. The 31b: `gemma4:31b-nvfp4` 19GB (MLX), `gemma4:31b-it-qat` 19GB, `gemma4:31b-it-q4_K_M` 20GB and `gemma4:31b-it-q8_0` 34GB. Also `gemma4:12b-nvfp4` 7.7GB — [ollama.com/library/gemma4/tags](https://ollama.com/library/gemma4/tags). A separate source describes gemma4:26b as 25.2B total and 3.8B active parameters, about 17 GB — [Gigi Zone, 25 Apr 2026](https://the-gigi.github.io/gigi-zone/posts/2026/04/cc-deep-dive-16-the-local-showdown/).
- **qwen4** (the 4 Dec 2026 release). `qwen4:35b-a3b` / `latest` is **36–37GB**, `qwen4:35b-a3b-q4_K_M` 37GB, `qwen4:35b-a3b-nvfp4` (MLX) 36GB and bf16 114GB. Context is **1M**, labelled tools, thinking and vision — [ollama.com/library/qwen4/tags](https://ollama.com/library/qwen4/tags). The release note for v0.40.21 (4 Dec) reads "Adds Qwen4-35B-A3B" — [GitHub releases](https://github.com/ollama/ollama/releases). LM Studio's listing gives a 22GB minimum and describes a "20B n-gram embedding + 2B MTP" in addition to the 35B/3B-active LM (search-summary) — [LM Studio](https://lmstudio.ai/models/qwen/qwen4-35b-a3b).
- Other recent models in the release notes: v0.40.17 (10 Nov 2026) added "Inkling 2 Mini (26B, 5.4B active)", Apple silicon only. v0.40.16 (9 Nov) added "Ripple Preview (65B dense, agentic coding)" and noted that "Qwen3.8 Flash Next uses about 27 GiB less memory on Apple silicon". v0.40.15 (3 Nov) added YaRN long-context scaling for Qwen3 and Qwen3.5 — [GitHub releases](https://github.com/ollama/ollama/releases).
- **Older recommendations (likely superseded).** Jan 2026 posts recommended `gpt-oss:20b` and `qwen3-coder` ([Ollama blog, 16 Jan 2026](https://ollama.com/blog/claude)), and `glm-4.7-flash`, `qwen3-coder` and `gpt-oss:20b` locally, with glm-4.7-flash commented as "~23 GB VRAM required with 64000 tokens context length" ([Ollama blog `launch`, 23 Jan 2026](https://ollama.com/blog/launch)). The current Claude Code integration page uses `qwen3.5` in its examples and asks only for "a model with tool support" and a context of 64k or more — [docs.ollama.com/integrations/claude-code](https://docs.ollama.com/integrations/claude-code).
- Quality signal (vendor-reported): the Qwen 3.6 coding variant reports 73.4 on SWE-Bench Verified "in Qwen's own agent scaffold" — [Gigi Zone](https://the-gigi.github.io/gigi-zone/posts/2026/04/cc-deep-dive-16-the-local-showdown/).

**Measured speeds on M4 Pro (oMLX, a third-party MLX server, not Ollama)**
- **MoE: Qwen3-Coder-30B-A3B-Instruct, 4-bit.** M4 Pro with a 20-core GPU and **48 GB**, macOS 26.5, oMLX v0.4.1, dated 2026-06-05. At 1k context: prefill (PP) **750.1 tok/s**, generation (TG) **72.6 tok/s**, time to first token (TTFT) 1365 ms, peak memory 16.6 GB. At 4k: PP **768.4**, TG **61.1**, peak 17.1 GB. Batched TG: 2× gives 103.3 tok/s (1.42×), 4× gives 123.3 tok/s (1.70×) — [omlx.ai/benchmarks/z19zgz3h](https://omlx.ai/benchmarks/z19zgz3h).
- **Dense: Qwen3.5-27B, 4-bit.** M4 Pro with a 20-core GPU and 64 GB, macOS 26.2, oMLX v0.2.6, dated 2026-03-10:

  | Context | PP tok/s | TG tok/s | Peak memory |
  |---|---|---|---|
  | 1k | 126.5 | 15.5 | 16.6 GB |
  | 4k | 124.8 | 15.1 | 17.0 GB |
  | 8k | 123.9 | 14.7 | 17.4 GB |
  | 16k | 119.0 | 13.7 | 18.3 GB |
  | 32k | **111.9** | **11.4** | 20.1 GB |

  At 32k the time to first token was **292,862 ms (about 4.9 min)**. Batching 2× gave 26.9 tok/s (1.74×) — [omlx.ai/benchmarks/lp3cqpvi](https://omlx.ai/benchmarks/lp3cqpvi).
- **How speed falls with context: Qwen3.5-4B, 4-bit.** M4 Pro with a 20-core GPU and 24 GB, oMLX v0.2.7, dated 2026-03-11:

  | Context | PP tok/s | TG tok/s | Peak memory |
  |---|---|---|---|
  | 1k | 798.2 | 83.9 | 4.0 GB |
  | 8k | 780.2 | 72.9 | 4.6 GB |
  | 16k | 734.7 | 63.8 | 5.3 GB |
  | 32k | 651.6 | 37.9 | 6.9 GB |
  | 64k | 531.3 | 22.9 | 8.6 GB |

  At 32k the time to first token was 50,286 ms — [omlx.ai/benchmarks/in1awqru](https://omlx.ai/benchmarks/in1awqru). In both oMLX tables, TTFT equals the context length divided by the PP rate: 32768 / 111.9 ≈ 293 s and 32768 / 651.6 ≈ 50 s (inferred check).

**Ollama's MLX engine: timeline and official numbers**
- **30 Mar 2026, Ollama 0.19 (preview).** "Ollama on Apple silicon is now built on top of" MLX. Only Qwen3.5-35B-A3B was accelerated (`qwen3.5:35b-a3b-coding-nvfp4`), and the post asks for "a Mac with more than 32GB of unified memory." Benchmark run on 29 Mar 2026: 0.19 with NVFP4 reached **prefill 1810 / decode 112 tok/s**, against 0.18 with Q4_K_M at **1154 / 58**; 0.19 with int4 reached 1851 / 134. The post **does not name the chip** or the context. Cache changes: reuse across conversations, snapshots stored at "intelligent locations in the prompt", and eviction that keeps shared prefixes (it names Claude Code's shared system prompt as a beneficiary) — [Ollama blog `mlx`](https://ollama.com/blog/mlx).
- **13 May 2026, v0.30.0.** "Ollama 0.30 is now available, with improved compatibility and performance using llama.cpp". llama.cpp "augments the MLX engine on Apple Silicon", which adds GGUF models from Hugging Face and your own fine-tunes. Known issue: "`nomic-embed-text` now converts inputs to lowercase" — [v0.30.0 release](https://github.com/ollama/ollama/releases/tag/v0.30.0). The official note does not say "MLX is the default". A third-party repost (low-weight) says v0.30.0 made MLX "the default fast path on capable Macs", that it applies only at **32 GB+**, and that smaller Macs fall back silently to llama.cpp Metal. The same repost reports v0.30.8 (12 Jun) "improved prompt caching for KV-cache reuse" and that MLX leads llama.cpp by "roughly 10–25% on most models" — [dev.to, v0.30 article](https://dev.to/jovan_chan_9500711396d4e6/ollama-v030-on-apple-silicon-what-the-stable-mlx-release-actually-changed-from-the-preview-25h7).
  - **Conflict:** that article attributes the blog's 112 tok/s figure to an **M4 Max**, but the Ollama blog names no hardware. The same article lists M3 Ultra results: Gemma 4 27B Q4_K_M at about 30–42 tok/s decode and 700–900 tok/s prefill, and Qwen3.6 30B-A3B above 80 tok/s.
- **11 Jun 2026 blog.** The post claims "up to 20% faster" from kernel fusion. NVFP4 decodes about 20% faster than q4_K_M, averaged over 10 runs on an **8,300-token** prompt. For Gemma 4 12B, NVFP4 "roughly halves the quality loss" of 4-bit against BF16, measured by perplexity. A snapshot system saves model state at branch points, at intervals through long prompts and before each response, so prefix caches can be reused across turns, agents and retries. The only hardware named is an M5 Max video — [Ollama blog `mlx-performance`](https://ollama.com/blog/mlx-performance).
- **Current docs.** The FAQ says `OLLAMA_NUM_PARALLEL` "When unset or zero, **MLX on Metal** chooses a conservative default", which confirms MLX is a mainline engine on Mac — [docs.ollama.com/faq](https://docs.ollama.com/faq). Release notes from Oct–Dec 2026 have many MLX-only items, for example "MLX runner persists inactive conversation caches" (v0.40.22) and "Chats on Apple silicon keep restore points" (v0.40.20) — [GitHub releases](https://github.com/ollama/ollama/releases).
- **Speed comparison for Claude Code.** On an M4 Max with 36 GB (546 GB/s per the author), Claude Code took 2–3 s for a trivial prompt on Opus 4.7. Against local models it took **73 s** with `qwen3.6:35b-a3b-coding-nvfp4` and **112 s** with `gemma4:26b`. The Ollama version is not stated — [Gigi Zone, 25 Apr 2026](https://the-gigi.github.io/gigi-zone/posts/2026/04/cc-deep-dive-16-the-local-showdown/).
- **Unsloth on dense vs MoE.** Unsloth says Qwen3.5-27B is "~2x slower" than 35B-A3B, with no hardware given — [Unsloth docs](https://unsloth.ai/docs/basics/claude-code). The M4 Pro oMLX data above shows a much larger gap.

### Inferences
- **Dense vs MoE on M4 Pro.** Compare the two oMLX results above (inferred): the MoE prefills about 6× faster (≈750 vs ≈125 tok/s) and decodes about 4–5× faster (61–73 vs 11–15 tok/s). For agentic use, where every turn re-reads a long prompt, prefill speed matters most, so a dense 27–32B model is only practical for short single-shot calls such as the reader's plugin.
- **Cold first-turn TTFT under Claude Code (inferred).** Claude Code's first prompt is about 11k–25k tokens (Q3). Dividing by the measured PP rates gives about **15–40 s** for a 30–35B-A3B MoE and about **1.5–4 min** for a dense 27B on an M4 Pro. Later turns are fast only if the server reuses the prefix cache (see `CLAUDE_CODE_ATTRIBUTION_HEADER` in Q3).
- **GPU budget and fit (inferred).** The default Metal budget on a 48 GB Mac is about 36 GB (Q2). Weights of 16–24 GB leave roughly 10–18 GB for KV cache and the runtime, so 64k is comfortable and 128k is plausible for the MoE tags.
  - Tags of 36–39 GB (`qwen4:35b-a3b`, the qwen3.6 mxfp8 and q8_0 tags) exceed that default budget. They would need `iogpu.wired_limit_mb` raised and would leave macOS, the IDE and browsers very little memory. Treat Qwen4 as not a fit for this machine unless a smaller quant appears.
- **Use MLX tags (inferred).** On this Mac, prefer `-nvfp4` (MLX) tags. GGUF `q4_K_M` tags run through the llama.cpp engine, which Ollama's own numbers show slower on Apple silicon (58 vs 112 tok/s decode in its 0.18 vs 0.19 comparison).
- **Translating other benchmarks (inferred).** The M4 Pro's memory bandwidth is about 273 GB/s (Apple spec, not re-verified here), about half of the M4 Max's 546 GB/s. Decode speed is bandwidth-bound, so M4 Max decode figures roughly halve on an M4 Pro. That predicts about 55–65 tok/s for the 112 tok/s figure if it was measured on an M4 Max, which is consistent with oMLX's 61–73 tok/s.
- **GPU core count (inferred).** The M4 Pro MacBook ships with a 16-core or 20-core GPU. All the M4 Pro numbers above are from 20-core machines; a 16-core part should prefill roughly 20% slower.

### Gaps
- I found no benchmark of **Ollama** (rather than oMLX) on an M4 Pro, and none of Qwen3.6-35B-A3B, Gemma 4 or Qwen4 on an M4 Pro at 32k–128k context.
- I found no M4 Pro head-to-head of Ollama's MLX engine against its llama.cpp engine. The one measured llama.cpp-vs-MLX write-up on M4 Pro (a Medium post on Nemotron 3 Nano) returned HTTP 403.
- I found no quality comparison of these models on Go, Terraform, Kubernetes YAML or CI-log tasks.
- I could not confirm whether Qwen4's 20B n-gram embedding can be kept off-GPU in Ollama to shrink its footprint.
- The size of `qwen3.6:35b-a3b-coding-nvfp4` differs: "about 21 GB" in Apr 2026 (Gigi) versus 24GB on the library page in Dec 2026. The cause, whether GB vs GiB or a re-upload, is unknown.

## 2. macOS GPU memory limits, KV-cache memory at long context, and Ollama settings with their documented defaults

### Takeaway
By default macOS lets the GPU wire roughly 75% of unified memory, about 36 GB on a 48 GB Mac. This comes from community sources; Apple does not document it. `sudo sysctl iogpu.wired_limit_mb=<MB>` raises the limit until the next reboot. Ollama's default context depends on VRAM tier: under 24 GiB gives 4k, 24–48 GiB gives 32k, and 48 GiB or more gives 256k, so a 48 GB Mac with about 36 GB of GPU budget probably gets 32k (inferred). Ollama recommends at least 64000 tokens for coding tools. Other documented defaults: KV cache f16 (q8_0 halves it); flash attention automatic; keep-alive 5 min; parallel requests "conservative default" on MLX and 1 elsewhere; max loaded models 3; queue 512; bind address 127.0.0.1:11434.

### Cited Findings
**macOS GPU wired limit**
- All sources here are community material, not Apple documentation. `sysctl iogpu.wired_limit_mb` returning **0** means macOS applies its own default, described as about **75% of RAM** — [ivanopcode devnote](https://github.com/ivanopcode/devnote-override-macos-metal-vram-cap); [llmconfigurator](https://llmconfigurator.com/en/guides/troubleshooting/increase-metal-vram-limit-apple-silicon); [mlx-lm issue #883](https://github.com/ml-explore/mlx-lm/issues/883) (search-summary). One guide gives about 75% on Macs with more than 36 GB and 66% on 36 GB or less (search-summary, low-weight) — [localaimaster](https://localaimaster.com/blog/mac-memory-pressure-local-llm).
- The key is undocumented and has been renamed once: Ventura and earlier used `debug.iogpu.wired_limit` in bytes. A change takes effect immediately and reverts on reboot (search-summary) — [llmconfigurator](https://llmconfigurator.com/en/guides/troubleshooting/increase-metal-vram-limit-apple-silicon); [ithome](https://ithelp.ithome.com.tw/articles/10403674).
- llama.cpp reads the limit from `MTLDevice.recommendedMaxWorkingSetSize` and warns when an allocation exceeds it. Ollama's `server.log` holds the server logs (search-summary) — [localaimaster](https://localaimaster.com/blog/mac-memory-pressure-local-llm); [docs.ollama.com/macos](https://docs.ollama.com/macos).

**Ollama context length**
- [docs.ollama.com/context-length](https://docs.ollama.com/context-length):
  - The default depends on VRAM: "Under 24 GiB VRAM: 4k context; 24-48 GiB: 32k; 48 GiB or more: 256k". Cloud models default to their maximum context.
  - Change it with the slider in the app's settings, or `OLLAMA_CONTEXT_LENGTH=64000 ollama serve`.
  - Coding tools and agents should use "at least 64000 tokens".
  - `ollama ps` shows `PROCESSOR` (for example "100% GPU") and `CONTEXT`. Avoid CPU offload.
- **Conflict:** the FAQ still says "By default, Ollama uses a context window size of 4096 tokens". It lets you set `num_ctx` with `/set parameter num_ctx` in the CLI or in API `options` — [docs.ollama.com/faq](https://docs.ollama.com/faq). The VRAM-tier page is likely the current one, and the FAQ sentence looks stale (inferred).
- The OpenAI-compatible API cannot set context size. The workaround is a Modelfile with `PARAMETER num_ctx <n>` followed by `ollama create` — [docs.ollama.com/api/openai-compatibility](https://docs.ollama.com/api/openai-compatibility).
- Recommended minimums have risen over 2026:
  - At least **32K** in Jan 2026 for Claude Code ([blog/claude](https://ollama.com/blog/claude)).
  - At least **64000** from 23 Jan 2026 onward ([blog/launch](https://ollama.com/blog/launch)).
  - "64k or higher" on today's Claude Code page ([integration page](https://docs.ollama.com/integrations/claude-code)).
  - At least 64k for OpenCode (search-summary) ([docs.ollama.com/integrations/opencode](https://docs.ollama.com/integrations/opencode)).
  - About 32000 for search agents ([web-search docs](https://docs.ollama.com/capabilities/web-search)).

**KV cache, flash attention, residency and concurrency** (all from [docs.ollama.com/faq](https://docs.ollama.com/faq), fetched 2026-12-07)
- `OLLAMA_KV_CACHE_TYPE`: default `f16`. `q8_0` "uses approximately 1/2 the memory of f16 with a very small loss in precision". `q4_0` uses "approximately 1/4 … with a small-medium loss in precision". It applies globally to all models and is described as useful "when Flash Attention is enabled".
- `OLLAMA_FLASH_ATTENTION`: "Ollama uses Flash Attention automatically when the selected backend and devices support it". Set `=1` to force it on and `=0` to disable it.
- `OLLAMA_KEEP_ALIVE`: "By default models are kept in memory for 5 minutes". It accepts a duration, a number of seconds, a negative value (keep loaded) or 0 (unload at once). The API `keep_alive` parameter overrides it.
- `OLLAMA_NUM_PARALLEL`: "When unset or zero, MLX on Metal chooses a conservative default" based on memory and cache requirements; "other backends default to 1".
- `OLLAMA_MAX_LOADED_MODELS`: "3 * the number of GPUs or 3 for CPU inference".
- `OLLAMA_MAX_QUEUE`: 512; beyond that the server returns `503`.
- `OLLAMA_HOST`: "Ollama binds 127.0.0.1 port 11434 by default". `OLLAMA_ORIGINS` adds cross-origin origins; 127.0.0.1 and 0.0.0.0 are allowed by default.
- macOS app: set each variable with `launchctl setenv VAR value`, then restart the Ollama app.

**Memory growth with context (measured)**
- Peak memory for the dense Qwen3.5-27B 4-bit rose from 16.6 GB at 1k to 20.1 GB at 32k ([oMLX](https://omlx.ai/benchmarks/lp3cqpvi)). Qwen3.5-4B rose from 4.0 GB at 1k to 8.6 GB at 64k ([oMLX](https://omlx.ai/benchmarks/in1awqru)). Qwen3-Coder-30B-A3B 4-bit rose from 16.6 GB at 1k to 17.1 GB at 4k ([oMLX](https://omlx.ai/benchmarks/z19zgz3h)).
- glm-4.7-flash needs about 23 GB at a 64000-token context ([blog/launch](https://ollama.com/blog/launch)).

**Related engine notes**
- MLX snapshots are kept "selective and incremental" to leave more memory for the model. Sliding-window attention and recurrent layers make state hard to rewind — [blog/mlx-performance](https://ollama.com/blog/mlx-performance).
- From v0.40.17 (10 Nov 2026), changing the context-shift setting no longer reloads the model — [GitHub releases](https://github.com/ollama/ollama/releases).
- For llama.cpp directly, Unsloth suggests `--cache-type-k q8_0 --cache-type-v q8_0` to save VRAM — [Unsloth docs](https://unsloth.ai/docs/basics/claude-code).

### Inferences
- **KV-cache arithmetic (inferred).** Per-token cache is 2 × layers × KV heads × head dim × bytes per element. For a Qwen3-30B-A3B-style model (48 layers, 4 KV heads, head dim 128, from the published config; not fetched this session), f16 needs about 96 KiB per token. That gives about 3 GiB at 32k, 6 GiB at 64k, 12 GiB at 128k and 24 GiB at 256k; q8_0 halves each figure.
  - Hybrid-attention models (the Qwen3.5/3.6 linear-attention layers, Gemma 4's sliding window) need much less, which fits the small 1k→32k memory growth oMLX measured.
  - Verify any model with `ollama ps` before trusting it.
- **Suggested starting configuration for 48 GB (inferred).**
  - `OLLAMA_CONTEXT_LENGTH=65536`, or use the app slider.
  - `OLLAMA_KV_CACHE_TYPE=q8_0` for the llama.cpp/GGUF path.
  - `OLLAMA_KEEP_ALIVE=30m` (or -1 while actively coding), which avoids a 15–25 GB reload each time. The cost is memory unavailable to other apps.
  - `OLLAMA_MAX_LOADED_MODELS=2`: one coder plus one embedding model. Two 20 GB+ chat models cannot both fit in the about 36 GB GPU budget.
  - Leave `OLLAMA_NUM_PARALLEL` unset on MLX.
  - Confirm `ollama ps` shows "100% GPU" and the intended `CONTEXT`.
- **Raising the wired limit (inferred).** Raising `iogpu.wired_limit_mb` to about 40960 (40 GB) on a 48 GB Mac leaves about 8 GB for macOS and apps, which is risky with an IDE, browser and Slack open. It is only worth it to squeeze in a 36–38 GB model, and it resets at reboot.
- **launchctl persistence (inferred).** `launchctl setenv` values do not survive a reboot, so persist them with a LaunchAgent, or run `ollama serve` from a shell profile instead of the app.

### Gaps
- Apple publishes no figure for the default wired limit on a 48 GB machine; the 75% (about 36 GB) number comes from community sources. Check it on the machine with `sysctl iogpu.wired_limit_mb` and `recommendedMaxWorkingSetSize` in `server.log`.
- I could not confirm whether `OLLAMA_KV_CACHE_TYPE` and `OLLAMA_FLASH_ATTENTION` apply to the **MLX** engine or only to llama.cpp.
- I found no Ollama version for when flash attention became automatic or when the VRAM-tier context defaults arrived.
- I found no measured KV or peak memory at 64k or 128k for the recommended MoE tags on a 48 GB Mac.

## 3. Ollama's Anthropic Messages API and `ollama launch` for Claude Code, Codex and OpenCode; measured experience running Claude Code on a local model

### Takeaway
Ollama has served the Anthropic Messages API at `/v1/messages` since **v0.14.0** (16 Jan 2026). It supports streaming, tools, thinking and base64 images; it does not support `count_tokens`, `tool_choice`, `cache_control` prompt caching, batches or citations. **v0.15** (23 Jan 2026) added `ollama launch`, which wires up Claude Code, Codex, OpenCode and Droid, and later Kimi Code CLI and Pi. Through Nov 2026 the release notes keep fixing `ollama launch claude`, covering output limits, model routing, deferred MCP tools and context limits. Measured experience is poor:
- Claude Code sends about 11k–25k tokens of system prompt and tool definitions.
- A trivial prompt took 73–112 s on an M4 Max, against 2–3 s in the cloud.
- A changing attribution header can defeat local prefix caching; `CLAUDE_CODE_ATTRIBUTION_HEADER=0` removes it.
- Tool calling holds up on simple tasks but collapses on multi-file, multi-tool chains.

### Cited Findings
**API compatibility**
- "Ollama v0.14.0 and later are now compatible with the Anthropic Messages API" (16 Jan 2026). Setup is `ANTHROPIC_AUTH_TOKEN=ollama` and `ANTHROPIC_BASE_URL=http://localhost:11434`, then `claude --model gpt-oss:20b`. The post recommends at least 32K context. It lists messages, streaming, system prompts, tool calling, extended thinking and vision as supported. Cloud models "always run at their full context length" — [Ollama blog `claude`](https://ollama.com/blog/claude).
- Current compatibility doc ([docs.ollama.com/api/anthropic-compatibility](https://docs.ollama.com/api/anthropic-compatibility)):
  - The endpoint is `/v1/messages`, "a subset of the Anthropic Messages API".
  - **Supported:** streaming (including `ping` and `error` events), tools, `tool_use` blocks, thinking with `thinking.type` enabled or disabled, base64 images (URL images are not), `temperature`, `top_p`, `top_k`, `stop_sequences` and `output_config.effort`.
  - **Not supported:** `/v1/messages/count_tokens` (token counts are approximations), `tool_choice`, `metadata`, prompt caching via `cache_control`, the Batches API, citations, and PDF `document` blocks.
  - Errors during a stream come back as HTTP status codes, not events. `budget_tokens` is accepted but not enforced.
  - The doc says "Tool-choice controls, deferred tools, and hosted web search are not fully supported". It also lists `defer_loading` as a supported request field, so the page contradicts itself.
  - On a signed-in local server, cloud names such as `gemma4:cloud` work without a pull. `ollama cp` can alias a local model to an Anthropic model name.
- **`ollama launch`** ([blog/launch, 23 Jan 2026](https://ollama.com/blog/launch)):
  - Requires "Download Ollama v0.15+". It covers Claude Code, OpenCode, Codex and Droid, and "no environment variables or config files are needed".
  - Commands include `ollama launch claude`, `ollama launch opencode` and `ollama launch opencode --config`, which configures the tool without launching it.
  - The post advises a context length of at least 64000 tokens.
  - One source dates v0.15.0 to 2026-01-21 (search-summary).
- Codex has `ollama launch codex` and, separately, `ollama launch codex-app`. `--config` writes configuration without launching (search-summary) — [docs.ollama.com/integrations/codex](https://docs.ollama.com/integrations/codex); [docs.ollama.com/integrations/opencode](https://docs.ollama.com/integrations/opencode).
- `/v1/responses` was added in v0.13.3. It supports streaming, function tools and reasoning summaries, but is stateless: no `previous_response_id` and no `conversation` — [docs.ollama.com/api/openai-compatibility](https://docs.ollama.com/api/openai-compatibility).
- Current Claude Code integration page ([docs.ollama.com/integrations/claude-code](https://docs.ollama.com/integrations/claude-code)):
  - Interactive setup is `ollama launch claude`. Headless use is `ollama launch claude --model <m> --yes -- -p "…"`; `--yes` requires `--model`.
  - Manual setup is `ANTHROPIC_AUTH_TOKEN=ollama`, `ANTHROPIC_API_KEY=""` and `ANTHROPIC_BASE_URL=http://localhost:11434`.
  - Local models must support tools and need 64k context or more.
  - The page warns that "Claude settings can override shell variables", so run `/status` to confirm where Claude Code is pointing.
  - "Web search uses Ollama's web search API."
  - Its capability list (chat, tool calling, file edits, subagents, web search, web fetch, vision, thinking) does not say which features work with which model type.
- **`ollama launch claude` fixes in the release notes** ([GitHub releases](https://github.com/ollama/ollama/releases)):
  - v0.40.14 (3 Nov 2026) "applies the model's output token limit".
  - v0.40.16 (9 Nov) "always routes Claude Code to the selected model".
  - v0.40.17 (10 Nov) "supports Claude Code's deferred tool loading, so MCP tools load on demand". The same release says "Apple silicon serves multiple requests at once" and that tool definitions keep JSON-schema keywords Ollama doesn't model.
  - v0.40.20 (28 Nov) "fixes local model context limits".

**Measured experience**
- **Gigi Zone, 25 Apr 2026.** M4 Max with 36 GB; a single trivial prompt run once:
  - Claude Code with Opus 4.7, and Codex with gpt-5.5 high: 2–3 s.
  - Claude Code with `qwen3.6:35b-a3b-coding-nvfp4`: **1 min 13 s**.
  - Claude Code with `gemma4:26b`: **1 min 52 s**, and it broke a 100-word limit (199 words).
  - The author blames prefill cost, "no prompt caching in Ollama's Anthropic-compatible surface" (his April view) and MoE memory pressure. He found local models too slow for everyday agentic coding but viable for privacy-mandated work. He also used `claude --bare`, which turns off auto-memory, hooks, plugin sync and CLAUDE.md discovery — [Gigi Zone](https://the-gigi.github.io/gigi-zone/posts/2026/04/cc-deep-dive-16-the-local-showdown/).
- **mfolsom, 18 Feb (2026 inferred).** M3 Ultra with 512 GB, GLM-5 IQ2_XXS (225 GB) on llama-server:
  - Claude Code sends "~25K tokens of tool definitions" across 23 tools.
  - **First-turn prefill was 24,974 tokens in 336.6 s (350.3 s in total).** With the cache warm, later turns took 0.1–3.4 s to first token and 14–18 s in total.
  - Problems found: background requests to `claude-haiku-4-5-20251001` go to the local server; `count_tokens` preflight calls hit a server that lacks the endpoint; concurrent requests flood a single-slot server.
  - OpenCode sends about 10K tokens. The author recommends OpenCode for local models — [dev.to](https://dev.to/mfolsom/the-ghost-in-the-cli-why-claude-code-kills-local-inference-dfc).
- **Classmethod, Jan 2026, Ollama v0.15** (search-summary). The author judged the setup "not practical at this point". gemma3:4b has no native tool calling and errored. The tool definitions alone came to about 11,000 tokens, which models of 8B or less cannot process properly — [dev.classmethod.jp](https://dev.classmethod.jp/en/articles/claude-code-ollama-local/). **Conflict:** this 11K figure disagrees with mfolsom's 25K; the size depends on the Claude Code version and the MCP servers loaded.
- A GitHub issue reports that sending every MCP tool definition to a local model can stop it emitting tool calls at all (search-summary) — [anthropics/claude-code #25857](https://github.com/anthropics/claude-code/issues/25857).
- **Tool-calling stress test** (2 Jul, year inferred 2026). llama.cpp, `ornith-1.0-35b-Q8_0`, the author's own harness rather than Claude Code. Easy tasks passed **25/25**; hard multi-file, multi-tool tasks passed **0/54**, mostly failing on "LOOP CAP". Cold TTFT was 73,317 ms with 0/451 prefix tokens reused, and decode ran at 53.2 tok/s. The TTFT and the 451-token prompt are inconsistent; treat with care — [dev.to/quantamind](https://dev.to/quantamind/100-to-0-what-happened-when-i-stress-tested-a-local-35b-models-tool-calling-20a4).
- **Prefix-cache invalidation.**
  - Claude Code documents `CLAUDE_CODE_ATTRIBUTION_HEADER`: "Set to `0` to omit the attribution block, which carries the client version and a prompt fingerprint, from the start of the system prompt" — [code.claude.com/docs/en/env-vars](https://code.claude.com/docs/en/env-vars).
  - Unsloth says the header "invalidates the KV Cache, making inference 90% slower with local models". Its line `x-anthropic-billing-header: cc_version=...; cch=...;` changes on every request.
  - Unsloth's fix is `"CLAUDE_CODE_ATTRIBUTION_HEADER": "0"` in the `env` block of `~/.claude/settings.json`. It says recent builds honour `export` but older ones ignored it.
  - Unsloth also suggests `--bare --exclude-dynamic-system-prompt-sections` to shrink the prompt and improve KV reuse — [Unsloth docs](https://unsloth.ai/docs/basics/claude-code).
  - A community write-up ties the behaviour to Claude Code v2.1.36 and later (search-summary) — [agentpatterns.ai](https://agentpatterns.ai/context-engineering/kv-cache-invalidation-local-inference/).
- **Claude Code variables for non-Anthropic endpoints** ([code.claude.com/docs/en/env-vars](https://code.claude.com/docs/en/env-vars)):
  - `CLAUDE_CODE_MAX_CONTEXT_TOKENS` overrides the assumed window "when routing to a model through `ANTHROPIC_BASE_URL`".
  - `CLAUDE_CODE_MAX_OUTPUT_TOKENS` defaults to 32000 for unknown model IDs, with a cap of 128000.
  - `API_TIMEOUT_MS` is the time to receive response headers: default 600000 (10 min); `0` removes it on v2.1.305+.
  - `ANTHROPIC_DEFAULT_HAIKU_MODEL` is "also used for background functionality". `ANTHROPIC_SMALL_FAST_MODEL` is deprecated.
  - `CLAUDE_CODE_DISABLE_TERMINAL_TITLE=1` "skips the background small/fast-model request that generates a session title".
  - `CLAUDE_CODE_AUTO_COMPACT_WINDOW` must be at least 100000.
  - `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` strips `defer_loading` and other beta fields, which disables MCP tool search.
  - With `ANTHROPIC_BASE_URL` pointing at a host other than api.anthropic.com, Remote Control is disabled (v2.1.196+).

### Inferences
- **Expected latency on a 48 GB M4 Pro (inferred).** With a 35B-A3B MoE and caching working, expect about 15–40 s to first token on a cold first turn, then a few seconds plus generation time on later turns. That is usable for occasional private tasks and much slower than Sonnet for daily agentic work. A dense 27–32B would take minutes per cold turn.
- **Settings to keep turns fast (inferred).**
  - Set `CLAUDE_CODE_ATTRIBUTION_HEADER=0`.
  - Keep MCP servers and plugins to a minimum, since every tool definition adds prefill.
  - Set `ANTHROPIC_DEFAULT_HAIKU_MODEL`, plus the Sonnet and Opus model variables, to the local model, so background calls neither fail nor load a second model. Newer `ollama launch claude` releases may already do this (v0.40.16 "always routes … to the selected model").
  - Set `CLAUDE_CODE_MAX_CONTEXT_TOKENS` to the Ollama context, for example 65536, so compaction fires before Ollama truncates.
  - Raise `API_TIMEOUT_MS` for slow cold prefills.
- **Don't use `--bare` with the reader's plugin (inferred).** `--bare` turns off hooks, so the reader's large-file-read hook would silently not run.
- **Prefix caching despite no `cache_control` (inferred).** Claude Code's `cache_control` markers are ignored. Ollama's MLX engine does its own automatic prefix and snapshot reuse (Mar and Jun 2026 posts; v0.40.20–22 notes), so the April "no prompt caching" complaint is probably partly superseded on Apple silicon.
- **Best fit (inferred).** Local models are most reliable in narrow, single-tool or no-tool calls such as the reader's "file + one question" hook and boilerplate generation. They are least reliable for long multi-file agent loops. That matches the 25/25 vs 0/54 split above.

### Gaps
- I found no measured TTFT or tool-use success rate for Claude Code on an **M4 Pro** with any Ollama version, and no measurement after the Nov 2026 `ollama launch claude` fixes.
- I could not find exactly which environment variables `ollama launch claude` sets: whether it sets `CLAUDE_CODE_ATTRIBUTION_HEADER`, the haiku/sonnet model mapping, `CLAUDE_CODE_MAX_CONTEXT_TOKENS` or any nonessential-traffic flags. Inspect it locally.
- I found no Ollama version for each Anthropic-API sub-feature, such as when `defer_loading` or `output_config.effort` arrived.
- Codex and OpenCode docs were seen only as search summaries. I found no measured local-model experience for Codex.

## 4. Data locality: Ollama cloud models, web search, sign-in, cloud-disable setting, 127.0.0.1 binding, telemetry; Claude Code settings that stop nonessential traffic; tools that send data out

### Takeaway
Ollama runs locally and binds to 127.0.0.1 by default. Its cloud paths are `:cloud` / `-cloud` model names, which work on a signed-in server, and the hosted web search and fetch API, which needs an account. `OLLAMA_NO_CLOUD=1`, or `"disable_ollama_cloud": true` in `~/.ollama/server.json`, turns both off. The macOS app still downloads its own updates. Claude Code pointed at Ollama still has outbound paths:
- telemetry metrics, surveys, `/feedback`, auto-update and release notes;
- the official plugin-marketplace auto-install;
- WebFetch, whose domain safety check sends the hostname to api.anthropic.com even when `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` is set;
- WebSearch, which goes through Ollama's cloud web-search API;
- MCP servers, and shell network tools such as curl.

Closing all of them takes `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1`, `CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL=1`, deny rules for WebFetch and WebSearch, and sandbox network rules.

### Cited Findings
**Ollama**
- Privacy statement: "Ollama runs locally. We don't see your prompts or data when you run locally." For cloud models, prompts are processed to provide the service, and Ollama states it does "not store or log that content and never train on it" — [docs.ollama.com/faq](https://docs.ollama.com/faq).
- **Disabling cloud.** Set `"disable_ollama_cloud": true` in `~/.ollama/server.json` **or** `OLLAMA_NO_CLOUD=1`, then restart. The log shows `Ollama cloud disabled: true`. This "disables cloud models and web search" — [docs.ollama.com/faq](https://docs.ollama.com/faq). I found no release note giving the version that introduced it (search-summary) — [search of FAQ and mirrors](https://docs.ollama.com/faq).
- **Binding.** The default is 127.0.0.1:11434. Exposing it on the network requires `OLLAMA_HOST=0.0.0.0:11434`. CORS allows 127.0.0.1 and 0.0.0.0 origins by default, and `OLLAMA_ORIGINS` adds more — [docs.ollama.com/faq](https://docs.ollama.com/faq).
- **Updates.** On macOS, Ollama "will automatically download updates", applied with "Restart to update". `HTTPS_PROXY` routes outbound pulls through a proxy; the FAQ says to avoid `HTTP_PROXY` — [docs.ollama.com/faq](https://docs.ollama.com/faq).
- **Cloud models.** They run on Ollama's cloud: "Ollama processes cloud prompts and responses to answer your requests" and "We do not use them to train models". They need an Ollama account, and they "don't support structured outputs" — [docs.ollama.com/cloud](https://docs.ollama.com/cloud). A signed-in local server accepts cloud names such as `gemma4:cloud` without a pull — [anthropic-compatibility](https://docs.ollama.com/api/anthropic-compatibility).
- **Web search and fetch.** These are `POST https://ollama.com/api/web_search` and `/api/web_fetch`. "A free Ollama account is required", with an API key in `OLLAMA_API_KEY` — [docs.ollama.com/capabilities/web-search](https://docs.ollama.com/capabilities/web-search). The Claude Code integration says "Web search uses Ollama's web search API" — [integration page](https://docs.ollama.com/integrations/claude-code). v0.40.14 fixed "Cloud web search responses on `/api/chat`" — [GitHub releases](https://github.com/ollama/ollama/releases).
- `ollama launch` recommends `:cloud` models such as `glm-4.7:cloud`, `minimax-m2.1:cloud` and `qwen3-coder:480b-cloud` next to local ones — [blog/launch](https://ollama.com/blog/launch). Picking one by mistake sends prompts off the machine (inferred).
- **Telemetry.** I found no official statement. Third-party audits (low-weight, search-summary) report no analytics or crash reporting, with update checks as the main outbound call; one says the macOS tray app checks ollama.com hourly while the headless `ollama serve` is silent — [runaihome audit](https://runaihome.com/blog/local-ai-privacy-audit-data-stays-local-2026/); [d-central audit](https://d-central.tech/local-ai-telemetry-audit/). The FAQ "does not include a telemetry statement" — [docs.ollama.com/faq](https://docs.ollama.com/faq).

**Claude Code** (from [code.claude.com/docs/en/data-usage](https://code.claude.com/docs/en/data-usage), fetched 2026-12-07, unless noted)
- **Metrics** cover latency, reliability and usage and "never include your code, prompts, or file paths". They go to Anthropic and third-party logging. Opt out with `DISABLE_TELEMETRY=1`. The default is "on" in the Claude API column; the table has no column for a custom `ANTHROPIC_BASE_URL`.
- **Error reports** go to a third-party error tracker and are opted out with `DISABLE_ERROR_REPORTING=1`. They are on only if all of these hold: you sign in with Pro, Max or Ultra; you run v2.1.198+; you connect **directly to the Claude API**; and the org has no ZDR or HIPAA agreement.
- **`/feedback`** (also `/bug` and `/share`) sends conversation history including code; opt out with `DISABLE_FEEDBACK_COMMAND=1`. With a third-party provider, or with "no Anthropic credentials configured", it writes a local archive under `~/.claude/feedback-bundles/` instead of uploading.
- **Session quality surveys** are on for every provider. Disable them with `CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY=1`; they are also off when `DISABLE_TELEMETRY`, `DO_NOT_TRACK` or `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` is set. The transcript-share follow-up uploads only if the user answers "Yes".
- **WebFetch domain safety check:** "Before fetching a URL, the WebFetch tool sends the requested hostname to `api.anthropic.com`". It "runs regardless of which model provider you use and is not affected by `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`". It is turned off with `skipWebFetchPreflight: true`, which then fetches any URL without the blocklist, so pair it with WebFetch permission rules.
- **Official marketplace auto-install** is controlled separately by `CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL`.
- **Local transcripts** are stored in plaintext under `~/.claude/projects/` for 30 days (`cleanupPeriodDays`).
- **`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`** ([env-vars](https://code.claude.com/docs/en/env-vars)):
  - It "disable[s] nonessential network traffic: auto-updates, telemetry, error reporting, the `/feedback` command, Claude-drafted feedback, release notes, the PR and MR status badge checks, and availability checks such as the fast mode check".
  - "Setting it to `0` or `false` still disables this traffic"; unset it to re-enable.
  - It also stops feature-flag fetching, which makes Remote Control unavailable.
  - It does not cover marketplace auto-install, and it "Doesn't affect gateway model discovery".
  - `CLAUDE_CODE_DISABLE_FEATURE_FLAGS=1` (v2.1.319+) turns off feature-flag fetching alone. `DISABLE_GROWTHBOOK` is the older name.
- **Permissions** ([code.claude.com/docs/en/permissions](https://code.claude.com/docs/en/permissions)):
  - `"deny": ["WebFetch"]` makes "Claude Code remove the WebFetch tool".
  - `WebFetch(domain:*)` in `deny` "keeps the tool and refuses each fetch, and sandboxed commands can't reach any host".
  - `"deny": ["mcp__*"]` denies every MCP tool.
  - WebSearch requires approval by default.
  - Bash deny rules for `curl` and `wget` do not match the same program run by path or inside `sh -c`, so "pair it with the sandbox network allowlist when the restriction must hold".
  - Managed settings cannot be overridden.
- The Ollama Claude Code page warns that Claude settings files can override shell variables, so confirm the endpoint with `/status` — [integration page](https://docs.ollama.com/integrations/claude-code).

### Inferences
- **Minimum Ollama hardening (inferred).**
  - `launchctl setenv OLLAMA_NO_CLOUD 1` (or the `server.json` key), plus `OLLAMA_HOST=127.0.0.1:11434` set explicitly, then restart the app and confirm `Ollama cloud disabled: true` in `server.log`.
  - Never run `ollama signin`, and never use `:cloud` or `-cloud` tags.
  - Pull models on a trusted network. Pulls download from ollama.com and upload no user data.
  - For a strict "nothing outbound" policy, run headless `ollama serve` and update manually, or block ollama.com after models are pulled. The app's auto-updater calls ollama.com.
- **Claude Code `settings.json` for a local-only profile (inferred; assembled from the cited docs, not tested).**
  ```json
  {
    "env": {
      "ANTHROPIC_BASE_URL": "http://127.0.0.1:11434",
      "ANTHROPIC_AUTH_TOKEN": "ollama",
      "ANTHROPIC_API_KEY": "",
      "ANTHROPIC_MODEL": "qwen3.6:35b-a3b-coding-nvfp4",
      "ANTHROPIC_DEFAULT_HAIKU_MODEL": "qwen3.6:35b-a3b-coding-nvfp4",
      "ANTHROPIC_DEFAULT_SONNET_MODEL": "qwen3.6:35b-a3b-coding-nvfp4",
      "ANTHROPIC_DEFAULT_OPUS_MODEL": "qwen3.6:35b-a3b-coding-nvfp4",
      "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
      "DISABLE_TELEMETRY": "1",
      "DISABLE_ERROR_REPORTING": "1",
      "DISABLE_FEEDBACK_COMMAND": "1",
      "CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY": "1",
      "CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL": "1",
      "CLAUDE_CODE_ATTRIBUTION_HEADER": "0",
      "CLAUDE_CODE_MAX_CONTEXT_TOKENS": "65536",
      "API_TIMEOUT_MS": "1800000"
    },
    "permissions": { "deny": ["WebFetch", "WebSearch"] }
  }
  ```
  - Keep it in a separate profile, for example `claude --settings <file>`, so the normal Sonnet setup is untouched. Pass `--model` as well; the `ANTHROPIC_MODEL` line above serves the same purpose.
  - Add `"mcp__*"` to the deny list, or audit each MCP server, because MCP tools can reach the network.
  - Enable the sandbox network allowlist to stop curl, git push and similar commands from Bash.
  - Leave `skipWebFetchPreflight` unset. With WebFetch denied there is no fetch to preflight, and setting it to true weakens the blocklist if WebFetch is ever re-allowed.
- **Verify on the machine (inferred).** The settings above are a starting point; check them with `/status` and a network monitor such as Little Snitch or LuLu, or `nettop` / `lsof -i -P | grep -i claude`. The Claude Code docs do not list every remaining outbound call, such as possible account and profile calls while signed in, when `ANTHROPIC_BASE_URL` is local.
- **Local data at rest (inferred).** Prompts and code stay on disk in `~/.claude/projects/` transcripts and in Ollama's in-memory caches; v0.40.22 "MLX runner persists inactive conversation caches". If the employer's policy covers data at rest, consider disk encryption and a shorter `cleanupPeriodDays`.

### Gaps
- I found no official Ollama statement on telemetry or analytics, and no documented switch to stop the macOS app's update checks. The only sources are third-party audits.
- I found no Ollama version for when `OLLAMA_NO_CLOUD` / `disable_ollama_cloud` appeared, and no description of an in-app toggle for it.
- Claude Code's docs give no complete list of outbound endpoints when `ANTHROPIC_BASE_URL` is a localhost endpoint and the user is also signed in to a claude.ai subscription. Test empirically.
- What `ollama launch claude` does for WebSearch when cloud is disabled is undocumented; it presumably errors (inferred).

## 5. Ollama features for "free" bulk jobs and guardrails: structured outputs, tool calling, local embeddings, parallel requests and batching, OpenAI-compatible endpoints

### Takeaway
Ollama provides:
- JSON-schema-constrained output through `format` on the native API and `response_format` on the OpenAI API (local only; cloud models do not support it);
- tool calling on the native, OpenAI and Anthropic APIs, with `tool_choice` unsupported on the OpenAI and Anthropic APIs;
- local embeddings through `/api/embed`, with batch input and L2-normalised vectors, and through `/v1/embeddings`;
- concurrent requests, which have worked on Apple silicon since v0.40.17 (Nov 2026);
- a queue of 512 requests;
- OpenAI-compatible `/v1/chat/completions`, `/v1/completions`, `/v1/embeddings` and stateless `/v1/responses`.

oMLX measured batched decode on an M4 Pro scaling about 1.4–2.2× at 2–8 concurrent requests.

### Cited Findings
- **Structured outputs.**
  - Pass a JSON schema, or the string `"json"`, in the `format` field. The Python and JS libraries accept Pydantic or Zod-derived schemas (search-summary) — [docs.ollama.com/capabilities/structured-outputs](https://docs.ollama.com/capabilities/structured-outputs).
  - Self-hosted Ollama v0.5.0+ honours `response_format` with `json_schema` on the OpenAI endpoint (search-summary) — [Pydantic AI docs](https://pydantic.dev/docs/ai/api/models/ollama/).
  - The original announcement is the Dec 2024 blog post (search-summary) — [ollama.com/blog/structured-outputs](https://ollama.com/blog/structured-outputs).
  - Cloud models "don't support structured outputs" — [docs.ollama.com/cloud](https://docs.ollama.com/cloud).
  - The OpenAI-compatibility page lists `response_format` / JSON mode but does not mention `json_schema` explicitly — [openai-compatibility](https://docs.ollama.com/api/openai-compatibility).
- **OpenAI-compatible endpoints** ([docs.ollama.com/api/openai-compatibility](https://docs.ollama.com/api/openai-compatibility)):
  - Endpoints: `/v1/chat/completions`, `/v1/completions`, `/v1/models`, `/v1/embeddings`, `/v1/responses` (v0.13.3), `/v1/audio/speech` (v0.40.8), `/v1/audio/transcriptions` and `/v1/audio/translations` (v0.40.12).
  - Chat completions support streaming, JSON mode, reproducible outputs, vision (base64 only), tools, and reasoning control (`reasoning_effort` / `reasoning.effort`).
  - Unsupported: logprobs, `tool_choice`, `logit_bias`, `user` and `n`.
  - Responses are stateless.
  - The OpenAI API "does not have a way of setting the context size"; use a Modelfile with `num_ctx`.
  - Later fixes: v0.40.14 stopped OpenAI-compatible endpoints overriding a model's packaged sampler defaults, and v0.40.16 made `/v1/responses` respect `truncation` — [GitHub releases](https://github.com/ollama/ollama/releases).
- **Embeddings.**
  - `POST /api/embed` with `model` and `input`; an array `input` batches several texts in one call. It "returns L2-normalized (unit-length) vectors", typically 384–1024 dimensions.
  - The docs' example model is `embeddinggemma`. They advise cosine similarity, and "Use the same embedding model for both indexing and querying" — [docs.ollama.com/capabilities/embeddings](https://docs.ollama.com/capabilities/embeddings).
  - v0.30.0 known issue: `nomic-embed-text` now lowercases inputs — [v0.30.0](https://github.com/ollama/ollama/releases/tag/v0.30.0).
  - v0.40.22 (pre-release) gives EmbeddingGemma 2 a 280-token image budget — [GitHub releases](https://github.com/ollama/ollama/releases).
- **Tool calling.**
  - The Anthropic endpoint supports tools and `tool_use` but not `tool_choice` — [anthropic-compatibility](https://docs.ollama.com/api/anthropic-compatibility).
  - The OpenAI endpoint supports tools but not `tool_choice` — [openai-compatibility](https://docs.ollama.com/api/openai-compatibility).
  - v0.40.17 made "Tool definitions keep JSON schema keywords that Ollama doesn't model", and "Disabling thinking maps to the model's lowest reasoning level" — [GitHub releases](https://github.com/ollama/ollama/releases).
- **Parallel requests and queueing.**
  - `OLLAMA_NUM_PARALLEL` lets MLX choose a conservative default (1 on other backends). `OLLAMA_MAX_QUEUE` is 512, then 503 — [docs.ollama.com/faq](https://docs.ollama.com/faq).
  - v0.40.17 (10 Nov 2026): "Apple silicon serves multiple requests at once". v0.40.15: "Recurrent and vision GGUF models serve more than one request at a time" — [GitHub releases](https://github.com/ollama/ollama/releases).
  - Measured batching on M4 Pro (oMLX, not Ollama): Qwen3-Coder-30B-A3B 4-bit on 48 GB reached 72.6 → 103.3 (2×) → 123.3 tok/s (4×) aggregate ([z19zgz3h](https://omlx.ai/benchmarks/z19zgz3h)). Qwen3.5-4B reached 83.9 → 150.3 → 174.1 → 186.3 tok/s at 1/2/4/8× ([in1awqru](https://omlx.ai/benchmarks/in1awqru)).
- **Residency per request.** The API `keep_alive` parameter overrides `OLLAMA_KEEP_ALIVE`, and `num_ctx` can be set per request in `options` — [docs.ollama.com/faq](https://docs.ollama.com/faq).
- **Non-interactive agent runs.** `ollama launch claude --model <m> --yes -- -p "<prompt>"` is documented for scripts and CI — [integration page](https://docs.ollama.com/integrations/claude-code).

### Inferences
- **For the reader's hook plugin (inferred).**
  - Call `/api/chat` with `format` set to a schema such as `{answer: string, citations: [{path, line_start, line_end, quote}]}`, temperature 0, thinking off for speed, an explicit `num_ctx` sized to the file, and `keep_alive` of a few minutes.
  - Then check each citation by testing that `quote` actually appears at those lines. The schema constrains shape, not truth.
  - Structured outputs fail on cloud models, which is one more reason to stay local.
- **Bulk jobs (inferred).**
  - Use cases: support-ticket triage from Slack threads, CI-log summarising, Markdown doc linting.
  - Use the MoE model with small per-item contexts (4–8k) and 2–4 concurrent requests. On M4 Pro, oMLX saw diminishing returns past 4×.
  - Classify against an enum schema so the outputs drop straight into scripts.
  - Keep one embedding model loaded beside the chat model (`OLLAMA_MAX_LOADED_MODELS` ≥ 2) for semantic search over runbooks and docs.
- **Client choice (inferred).** The OpenAI-compatible endpoint lets existing Go or Python OpenAI clients work unchanged. Use the native `/api/*` endpoints when you need `num_ctx` per call, since the OpenAI API cannot set it.

### Gaps
- I did not fetch the structured-outputs page directly; its details come from search summaries, and I found no doc on whether `format` behaves the same on MLX-engine tags as on GGUF/llama.cpp tags.
- I found no Ollama docs listing the current recommended local embedding models with sizes and dimensions. Only `embeddinggemma` and `nomic-embed-text` appear in fetched material.
- I found no measured throughput for Ollama's own parallel serving on M4 Pro after v0.40.17; the batching numbers are from oMLX.
- I found no documentation of a structured-output equivalent (such as `output_format`) on Ollama's Anthropic `/v1/messages` endpoint.
