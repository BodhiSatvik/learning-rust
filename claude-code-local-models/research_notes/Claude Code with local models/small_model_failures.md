# Small open-weight models (~20–35B) for agentic coding: where they fail, where they are good enough, and the guardrails that catch errors

Research date: 2026-12-07. Terms used below: "vendor-reported" means the model maker's own run. "Independent" means a third party ran it on a fixed harness. "Low-weight" marks SEO, listicle or aggregator sources. "(snippet)" means the figure came from a search-result excerpt, not from reading the full page.

## 1. Which ~20–35B open-weight models are strongest for coding and agentic use in late 2026, and how far behind current Claude are they?

### Takeaway
The strongest local-size models as of December 2026 are Alibaba's Qwen3.8-27B (dense, August 2026), Qwen3.6-27B (dense, April 2026) and Qwen3.6-35B-A3B (MoE, April 2026). Devstral Small 2 (24B, December 2025), gpt-oss-20b (August 2025) and Qwen3-Coder-30B-A3B (mid-2025) are a generation or more behind. On the same independent harness (vals.ai, Terminus 2), the best 27B model trails Claude Sonnet 5.5 by about 25 points on Terminal-Bench 2.1 (58.4% vs 83.2%). It scores about the same as Claude Sonnet 4.6 (57.3%). Qwen's own agentic scores ran about 14–15 points above independent runs. Claude's own scores were within 0–6 points of the independent runs.

### Cited Findings

**Vendor-reported scores for local-size models (check the harness before comparing)**
- **Qwen3.8-27B.** Dense vision-language model, Apache 2.0, 262K native context. The HF collection was updated Aug 13, 2026, and a secondary write-up gives Aug 14, 2026 as the release date.
  - Scores: Terminal-Bench 2.1 (Terminus) 73.0, SWE-bench Pro 61.7, QwenSWEBench 79.0, LiveCodeBench v6 90.3. **No SWE-bench Verified score is reported.**
  - Harness: SWE-bench Pro was run "with the Claude Code harness" at temp 1.0, top_p 0.95 and 256K context. QwenSWEBench was avg@3 with an 8-hour timeout.
  - Same table, TB2.1 / SWE-bench Pro: Qwen3.6-27B 63.4 / 53.5; Muse Glimmer-30B 51.7 / 51.2; "Opus 4.6 Max" 78.2 / 53.4. The Opus numbers are Anthropic's own reported figures, not Qwen runs.
  - Sources: [Qwen3.8-27B model card](https://huggingface.co/Qwen/Qwen3.8-27B); [NYU Shanghai RITS write-up (secondary)](https://rits.shanghai.nyu.edu/ai/qwen3-8-27b-one-gpu/)
- **Qwen3.6-27B.** Dense, released Apr 22, 2026, Apache 2.0, 262,144-token native context. An FP8 checkpoint ships alongside the BF16 weights.
  - Scores: SWE-bench Verified 77.2, SWE-bench Pro 53.5, Terminal-Bench 2.0 59.3.
  - Sources: [Azure AI Foundry catalog](https://ai.azure.com/catalog/models/qwen--qwen3.6-27b); [NYU Shanghai RITS write-up (secondary)](https://rits.shanghai.nyu.edu/ai/qwen3-6-27b-a-dense-27b-model-that-beats-a-397b-moe-on-coding) (snippet)
- **Qwen3.6-35B-A3B.** MoE with 35B total and 3B active parameters (256 experts, 8 routed plus 1 shared), 262K native context. The model card gives April 2026. Simon Willison's hands-on post is dated Apr 16, 2026; a secondary write-up says Apr 2, which conflicts.
  - Scores: SWE-bench Verified 73.4, SWE-bench Multilingual 67.2, SWE-bench Pro 49.5, Terminal-Bench 2.0 51.5, TAU3-Bench 67.2, MCPMark 37.0, MCP-Atlas 62.8, LiveCodeBench v6 80.4.
  - Same table, SWE-bench Verified / TB2.0: Qwen3.5-27B 75.0 / 41.6; Qwen3.5-35B-A3B 70.0 / 40.5; Gemma4-31B 52.0 / 42.9; Gemma4-26B-A4B 17.4 / 34.2. Qwen ran the Gemma numbers on its own harness.
  - Harness footnotes:
    - SWE-bench: "internal agent scaffold (bash + file-edit tools)", temp 1.0, top_p 0.95, 200K context.
    - TB2.0: Harbor/Terminus-2, 3-hour timeout, 32 CPU / 48 GB RAM, temp 1.0, top_p 0.95, top_k 20, max_tokens 80K, 256K context, average of 5 runs.
    - TAU3-Bench: gpt-5.2 at low effort plays the simulated user, plus BM25 retrieval.
  - Quantization is not stated. BF16 is implied, and one eval references an FP8 checkpoint on vLLM.
  - Source: [Qwen3.6-35B-A3B model card](https://huggingface.co/Qwen/Qwen3.6-35B-A3B)
- **Devstral Small 2.** 24B dense, Apache 2.0, 256K context, released Dec 9, 2025.
  - SWE-bench Verified 68.0%. The larger Devstral 2 (123B) scores 72.2%.
  - The page names no harness for the SWE-bench numbers and gives no Terminal-Bench score.
  - In human evaluations run through Cline, Claude Sonnet 4.5 was "significantly preferred" over Devstral 2. No figures are given.
  - Recommended temperature: 0.2.
  - Source: [Mistral, Devstral 2 announcement](https://mistral.ai/news/devstral-2-vibe-cli/)
- **gpt-oss-20b** (August 2025 model card, high reasoning effort).
  - Scores: SWE-bench Verified 60.7, Aider Polyglot 34.2, Tau-Bench Retail 54.8. gpt-oss-120b scores 62.4, 44.4 and 67.8 on the same three.
  - Low and medium reasoning effort score lower on every benchmark.
  - NVIDIA's NIM page lists Retail 54.4 and Airline 38.0.
  - Sources: [gpt-oss model card](https://arxiv.org/abs/2508.10925); [NVIDIA NIM page](https://docs.api.nvidia.com/nim/reference/openai-gpt-oss-20b)
- **Qwen3-Coder-30B-A3B-Instruct.** 30.5B total, 3.3B active, mid-2025.
  - Nebius cites it at 50.3% Pass@1 on SWE-bench Verified. This is secondhand and the harness is unclear; Nebius's own trajectories used OpenHands v0.54.0.
  - **SUPERSEDED** by Qwen3.6 and Qwen3.8.
  - Sources: [Nebius blog](https://nebius.com/blog/posts/openhands-trajectories-with-qwen3-coder-480b); [model card](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct)
- **Community claim (unverified).** A Hugging Face discussion on Qwen3.6-27B-FP8 reports a mini-swe-agent baseline of 67.8% on SWE-bench Verified, against the vendor's 77.2. The same post claims 90.0% with a closed-source custom harness. — [HF discussion #33](https://huggingface.co/Qwen/Qwen3.6-27B/discussions/33) (snippet)

**Independent same-harness results (vals.ai, Terminus 2 harness, pass@1, all pytests must pass, run on Daytona)**
- **Terminal-Bench 2.0** (page updated Jun 4, 2026; archived as saturated). — [vals.ai TB2.0](https://www.vals.ai/benchmarks/terminal-bench-2)
  - Open models: Qwen 3.6 27B 44.94% (33m28s per task, 374.84k tokens per task); Gemma 4 31B IT 39.33%; GPT OSS 120B 19.10%.
  - Claude: Sonnet 4.6 59.55% (10m16s per task); Opus 4.7 68.54%; Opus 4.8 70.04%; Haiku 4.5 (Thinking) 38.20%.
  - Top overall: GPT 5.5 at 73.20%.
  - No Devstral or Nemotron entries.
- **Terminal-Bench 2.1** (updated Oct 1, 2026; archived, "superseded by Terminal-Bench 4.0"). — [vals.ai TB2.1](https://www.vals.ai/benchmarks/terminal-bench-2-1)
  - Qwen 3.8 27B: 58.43%.
  - Claude: Opus 5.5 87.64% (#1); Sonnet 5.5 83.15%; Sonnet 5 74.53%; Opus 4.8 71.91% on Terminus 2 and 69.66% on the Claude Code harness; Sonnet 4.6 57.30%; Haiku 4.5 (Thinking) 43.82%.
  - Other cheap or small open entries: GLM 5.3 Flash 62.92% (parameter count not stated), Poolside Laguna XS.2 25.84%, Nemotron 3.5 Lightning 10.86%.
  - No Gemma, gpt-oss, Devstral, Qwen3.6-27B or Qwen3.6-35B-A3B entries.
  - vals.ai runs 2.0 and 2.1 as separate benchmarks, so do not compare scores across versions. A search summary said 2.1 revises 28 of the 89 TB2.0 tasks; I did not verify this on a primary page.

**Vendor vs independent discrepancy (same benchmark version)**
- Qwen3.6-27B on TB2.0: vendor 59.3 vs vals.ai 44.94 (−14.4).
- Qwen3.8-27B on TB2.1: vendor 73.0 vs vals.ai 58.43 (−14.6).
- Claude Sonnet 4.6 on TB2.0: vendor 59.1% (max effort, no thinking) vs vals.ai 59.55%.
- Claude Sonnet 5 on TB2.1: vendor 80.4 vs vals.ai 74.53 (−5.9).
- Sources: [Sonnet 4.6 system card, Feb 17, 2026](https://www-cdn.anthropic.com/bbd8ef16d70b7a1665f14f306ee88b53f686aa75/Claude%20Sonnet%204.6%20System%20Card.pdf) (snippet); [Sonnet 5 system card](https://www-cdn.anthropic.com/d9bb04416ffe1352af84721476c1fa9994c07fde/Claude%20Sonnet%205%20System%20Card.pdf) (snippet); vals.ai pages above.

**Current Claude models**
- **Claude Sonnet 4.6** (Feb 17, 2026): SWE-bench Verified 79.6% averaged over 10 trials (80.2% with a prompt modification); Terminal-Bench 2.0 59.1%. **SUPERSEDED.** — [system card](https://www-cdn.anthropic.com/bbd8ef16d70b7a1665f14f306ee88b53f686aa75/Claude%20Sonnet%204.6%20System%20Card.pdf) (snippet)
- **Claude Sonnet 5** (release date not confirmed): SWE-bench Verified 85.2% averaged over 5 trials; Terminal-Bench 2.1 80.4%. — [system card](https://www-cdn.anthropic.com/d9bb04416ffe1352af84721476c1fa9994c07fde/Claude%20Sonnet%205%20System%20Card.pdf) (snippet)
- **Claude Opus 5.5** (Sep 22, 2026) and **Claude Sonnet 5.5** (Sep 28, 2026).
  - Sonnet 5.5's announcement reports Terminal-Bench 4.0 at 70.6%, against Opus 5.5's 66.4% at Xhigh effort.
  - The page reports no SWE-bench Verified score.
  - Pricing per million tokens: Sonnet 5.5 $2 input / $10 output; Opus 5.5 $4 / $20.
  - Medium effort is the default in Claude Code.
  - Sources: [Claude Sonnet 5.5 announcement](https://www.anthropic.com/claude-sonnet-5-5); [Claude Opus 5.5 announcement](https://www.anthropic.com/claude-opus-5-5)

**Aider polyglot (stale; last updated Nov 20, 2025)** — [Aider leaderboards](https://aider.chat/docs/leaderboards/)
- Missing models: Qwen3-Coder-30B-A3B, gpt-oss-20b, Devstral, Gemma 4 and Qwen3.5/3.6.
- Open-weight entries (score, then share of well-formed edits): Qwen3 32B 40.0% (83.6%, via OpenRouter); gpt-oss-120b (high) 41.8% (79.1%); QwQ-32B 20.9% (67.6%); Qwen2.5-Coder-32B 16.4% in whole-file format and 8.0% in diff format (71.6%); gemma-3-27b-it 4.9%.
- Claude entries: Opus 4 with 32k thinking 72.0% (97.3%); Sonnet 4 without thinking 56.4% (98.2%).
- Top entry: gpt-5 (high) at 88.0%.
- The page says nothing about quantization.

**Tool-calling benchmarks**
- BFCL is at V4, last updated 2026-04-12. I could not extract scores because the table is rendered by JavaScript; the data lives at github.com/HuanzhiMao/BFCL-Result. — [BFCL leaderboard](https://gorilla.cs.berkeley.edu/leaderboard.html)
- Tau-family scores available: gpt-oss-20b Tau-Bench Retail 54.8 at high effort. In Qwen's runs on TAU3-Bench: Qwen3.6-35B-A3B 67.2, Qwen3.5-27B 68.4, Gemma4-31B 67.5. — sources above

**Hands-on reports from known engineers**
- **Simon Willison, Apr 22, 2026, Qwen3.6-27B.** The Unsloth Q4_K_M GGUF is 16.8 GB, served with llama-server. It read prompts at about 54 tok/s and generated at about 25.6 tok/s; the extract does not name the hardware. He called it "an outstanding result for a 16.8GB local model". — [post](https://simonwillison.net/2026/Apr/22/qwen36-27b/)
- **Georgi Gerganov (llama.cpp), quoted Jun 16, 2026.** He calls Qwen3.6-27B "a very capable local model for coding tasks". He uses it daily on an M2 Ultra or an RTX 5090, with a stripped-down pi agent (`pi -nc --offline`) and a short system prompt. — [Simon Willison post](https://simonwillison.net/2026/Jun/16/georgi-gerganov/)
- **Simon Willison, Aug 16, 2026.** Post title: "Qwen 3.8 27B is excellent, but it defaults to wildly overthinking things". I read only the title and intro. — [post](https://simonwillison.net/2026/Aug/16/qwen-38-27b/)
- **Gemma 4** (Apr 2, 2026): sizes 2B, 4B, 26B-A4B and 31B. In LM Studio the 26B-A4B GGUF is 17.99 GB and the 31B is 19.89 GB. — [Simon Willison](https://simonwillison.net/2026/Apr/2/gemma-4/)
- **Low-weight listicles from Oct–Nov 2026 disagree.** Some still name Qwen3-Coder-30B-A3B (about 19 GB at Q4_K_M) as the pick for 24–32 GB machines; others name Qwen3.8-27B or "Qwen 3.6 27B". One attributes Muse Glimmer-30B to Meta. — [Morph, Nov 11, 2026 (low-weight)](https://www.morphllm.com/best-ollama-models); [Kilo (low-weight)](https://blog.kilo.ai/p/the-best-local-coding-models-for); [Hashnode, Oct 28, 2026 (low-weight)](https://hashnode.com/blog/best-local-llm-for-coding)

### Inferences
- On a like-for-like harness, the best 27B model in December 2026 (Qwen3.8-27B, 58.4% on TB2.1) is at about Claude Sonnet 4.6's level (57.3% on TB2.1). That is roughly 6 months behind Anthropic's Sonnet line, about 25 points behind Sonnet 5.5, and about 29 points behind Opus 5.5. (inferred)
- When comparing Qwen's agentic numbers with Claude's, subtract about 15 points. Qwen's SWE-bench Verified figures come from an internal scaffold, and the one community mini-swe-agent run came in about 9 points lower (67.8 vs 77.2). (inferred)
- Vendor tables that show local models matching older Opus models are misleading. For example, the Qwen3.8 card puts it at 61.7 vs "Opus 4.6 Max" at 53.4 on SWE-bench Pro, but that compares Qwen's own Claude Code-harness runs with Anthropic-reported numbers. On independent TB2.1, Opus 4.8 is 13.5 points ahead of Qwen3.8-27B. (inferred)
- The 17.4 SWE-bench Verified score that Qwen's table gives Gemma4-26B-A4B probably reflects harness or tool-format incompatibility, not raw capability; the same model scores 34.2 on TB2.0 in that table. (inferred)
- Fit on a 48 GB M4 Pro: the 27B dense models at Q4_K_M (about 17 GB) and 35B-A3B at Q4 (about 20 GB) should fit with 32–64K of context. The MoE should generate several times faster because only about 3B parameters are active per token. As a rough ceiling, the M4 Pro's ~273 GB/s memory bandwidth limits a 17 GB dense model to about 16 tok/s. (inferred; not measured here)
- SWE-bench Verified is fading as a headline number. Sonnet 5.5's page and Qwen3.8's card omit it, and vals.ai archived TB2.0 and TB2.1. Expect comparisons on SWE-bench Pro and Terminal-Bench 4.x. (inferred)

### Gaps
- BFCL V4 scores were not retrievable.
- No independent SWE-bench Verified or Pro runs (for example swebench.com bash-only) were retrieved for any 2026 local-size model.
- No independent Terminal-Bench numbers were found for Qwen3.6-35B-A3B, Devstral Small 2 or gpt-oss-20b.
- No benchmark used quantized (Q4) weights on Apple Silicon. All vendor numbers are BF16 or FP8 on servers.
- No newer gpt-oss or Devstral Small release turned up in searches; one may exist.
- Sonnet 5's release date was not confirmed, and no SWE-bench Verified score was found for Sonnet 5.5 or Opus 5.5.
- GLM 5.3 Flash's parameter count was not verified. If it is in the ~30B class (GLM-4.7-Flash was reportedly 30B-A3B, unverified here), its 62.92% would be the best independent small-model score on TB2.1.
- Muse Glimmer-30B's maker was confirmed only by a low-weight source.

## 2. Reported failure modes in agent loops

### Takeaway
Many reported failures come from the serving stack, not the weights: silent context truncation, mismatched chat templates or tool-call parsers, sampling penalties the runtime ignores, and aggressive quantization. Each can make a capable model drop instructions, print tool calls as plain text, loop, or claim success it never achieved. Beyond configuration, small models produce well-formed edits less often (about 68–84% vs 97–99% for Claude on Aider). They hallucinate packages about 4x more often in a 2024 study, and they lose accuracy on multi-file tasks and as input grows. Frontier agents also declare "done" once their own tests pass.

### Cited Findings

**Silent context truncation**
- **Aider, Nov 21, 2024.** Ollama's then-default 2k context "silently truncates the request by discarding the 'oldest' messages" with no error raised.
  - Qwen2.5-Coder-32B fp16 on Ollama scored 51.9% (46.2% correct edit format) with 2k context vs 71.4% (90.2%) with enough context, which Aider calls GPT-3.5 Turbo level.
  - Since v0.65.0, Aider sets num_ctx to 8k for Ollama.
  - Source: [Aider: "Details matter with open source models"](https://aider.chat/2024/11/21/quantization.html)
- **Ollama docs (undated, read Dec 2026).** Default context depends on VRAM: under 24 GiB gets 4k, 24–48 GiB gets 32k, and 48 GiB or more gets 256k.
  - "agents, and coding tools should be set to at least 64000 tokens."
  - Set it with the app slider or `OLLAMA_CONTEXT_LENGTH=64000 ollama serve`, and check the CONTEXT column of `ollama ps`.
  - The page does not say what happens when a prompt overflows.
  - Source: [Ollama context-length docs](https://docs.ollama.com/context-length)
- **Low-weight 2026 posts.** They say overflow still produces only a server-log warning ("truncating input prompt") that the client never sees, and that the OpenAI-compatible `/v1` endpoint may ignore a per-request `num_ctx`, so the server-wide variable is the safe setting. One says Claude Code on Ollama "forgets" tools and CLAUDE.md because of truncation. The issue numbers they cite (#11409, #13938) were not verified. — [baeseokjae (low-weight)](https://baeseokjae.github.io/posts/ollama-silent-context-truncation-2026/); [aident.ai (low-weight)](https://aident.ai/blog/fix-claude-code-ollama-context-truncation); [runaihome (low-weight)](https://runaihome.com/blog/ollama-truncating-input-prompt-num-ctx-fix-2026/)

**Chat-template and tool-call parser mismatches (malformed, missing or fake tool calls)**
- **Ollama issue #14493.** Opened Feb 27, 2026 on qwen3.5:27b-q4_K_M with Ollama v0.17.1 and later; reports continued through August and September 2026.
  - The registry maps Qwen3.5 to a Hermes-style JSON tool-call renderer and parser, although "Qwen 3.5 was not trained on this format"; it was trained on Qwen3-Coder XML.
  - The renderer never emits `</think>` after turns that contain thinking plus tool calls.
  - A final assistant tool-call message is treated as a prefill, which "breaks the entire tool call round-trip loop".
  - User symptoms: tool calls printed as literal `<tool_call>` text inside thinking; the agent stopping after tool calls; endless loops.
  - Controlled test on qwen3.5:35b-mlx: the stock renderer "announced actions without calling tools, fabricated a weather forecast, and sometimes claimed success with no call". Switching to the qwen3-coder renderer and parser raised the call rate from 2/5 to 4/5 and stopped the fabricated success claims.
  - The maintainer disputes "completely non-functional" and points to PRs #14537 and #14603; users say the problem persists.
  - Source: [ollama/ollama#14493](https://github.com/ollama/ollama/issues/14493)
- **Same issue, sampling penalties.** Ollama's Go runner, which Qwen3.5 is forced onto, has "zero implementation of penalty sampling". `repeat_penalty`, `presence_penalty` and `frequency_penalty` are accepted and then ignored without warning. — [ollama/ollama#14493](https://github.com/ollama/ollama/issues/14493)
- **llama.cpp.** Issue #15012: Qwen3-Coder uses a custom XML tool-call format that breaks in systems expecting JSON. Issue #19382: Qwen3-Coder-Next produced invalid JSON tool calls, while the reporter says Qwen3-Coder-30B-A3B-Instruct and gpt-oss-120b work. — [llama.cpp#15012](https://github.com/ggml-org/llama.cpp/issues/15012); [llama.cpp#19382](https://github.com/ggml-org/llama.cpp/issues/19382) (snippets)
- **gpt-oss Harmony format.** mlx-lm did not stop at the `<|call|>` token, so the model kept generating past its tool call. LM Studio's parser failed on Harmony tokens. Harmony-formatted text leaked into LangChain agent responses with gpt-oss-120b. — [mlx-lm#613](https://github.com/ml-explore/mlx-lm/issues/613); [lmstudio-js#493](https://github.com/lmstudio-ai/lmstudio-js/issues/493); [LangChain forum](https://forum.langchain.com/t/harmony-response-format-sometimes-outputted-when-using-gpt-oss-120b-as-an-agent/2554) (snippets)
- **Qwen3.6 serving flags.** The model card requires `--tool-call-parser qwen3_coder` and `--reasoning-parser qwen3` on vLLM and SGLang. — [Qwen3.6-35B-A3B card](https://huggingface.co/Qwen/Qwen3.6-35B-A3B)
- **Georgi Gerganov, Mar 30, 2026:** "the main issues that people currently unknowingly face with local models mostly revolve around the harness." — [Simon Willison quoting Gerganov](https://simonwillison.net/2026/Mar/30/georgi-gerganov/)
- **Edit-format compliance, Aider polyglot (through Nov 2025).** Share of well-formed edits: Qwen3 32B 83.6%, gpt-oss-120b 79.1%, QwQ-32B 67.6%, Qwen2.5-Coder-32B in diff format 71.6%. Claude Sonnet 4 and Opus 4 range from 97.3% to 98.7%. — [Aider leaderboards](https://aider.chat/docs/leaderboards/)

**Quantization sensitivity**
- **Aider, Nov 2024, Qwen2.5-Coder-32B.** Ollama fp16 scored 71.4%, q4_K_M 66.9% and q2_K 61.7%. mlx-community 4-bit and 8-bit both scored 72.2%, equal to the BF16 hosts. Hosted providers alone ranged from 67.7% to 72.2%. Aider: "stronger quantizations do have a real impact". — [Aider](https://aider.chat/2024/11/21/quantization.html)
- **Simon Willison, Mar 18, 2026**, running Qwen3.5-397B-A17B on a 48 GB M3 Max: "the 2-bit version broke tool calling while 4-bit handles that well". — [post](https://simonwillison.net/2026/Mar/18/llm-in-a-flash/)
- **Simon Willison, Apr 2, 2026.** At launch, the Gemma 4 31B GGUF in LM Studio "was broken and spat out" a repeating `---\n` for every prompt. — [post](https://simonwillison.net/2026/Apr/2/gemma-4/)

**Repetition loops and overthinking**
- **Qwen3.6 and Qwen3.8 model cards.** presence_penalty between 0 and 2 reduces "endless repetitions"; higher values may cause language mixing and slightly lower performance.
  - Qwen3.6 recommends presence_penalty 1.5 for general thinking mode and instruct mode, and 0.0 for precise-coding thinking mode.
  - Qwen3.6 also says to keep at least 128K of context to preserve thinking.
  - Sources: [Qwen3.6-35B-A3B](https://huggingface.co/Qwen/Qwen3.6-35B-A3B); [Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B)
- **Ollama ignores the penalty for Qwen3.5.** Ollama issue #14493 (above) shows this repetition guard is silently skipped on the Go runner.
- **Chroma, July 2025.** In the repeated-words task, Qwen3-8B produced random output from around 5,000 words. Models often repeated the common word until they hit the output limit. — [Chroma context rot](https://www.trychroma.com/research/context-rot)
- **Qwen3.8-27B "defaults to wildly overthinking"** (Simon Willison, Aug 16, 2026; title only). — [post](https://simonwillison.net/2026/Aug/16/qwen-38-27b/)
- **Slow runs.** On vals.ai TB2.0, Qwen 3.6 27B averaged 33m28s per task against 10m16s for Claude Sonnet 4.6. Both ran on hosted APIs. — [vals.ai TB2.0](https://www.vals.ai/benchmarks/terminal-bench-2)

**Claiming success without real verification**
- **BOBA (arXiv, Nov 1, 2026).** 10 coding agents on 280 chains of 20 requests drawn from 140 open-source projects. The abstract does not name the models.
  - Single-request completion averages 95%, but chained completion averages 51%.
  - Agents "declare requests done once their own tests pass, even when those tests miss a mistake". Later requests built on that broken code fail about twice as often.
  - When asked whether an implementation is correct, agents are right 53% of the time.
  - Source: [BOBA, arXiv 2611.02207](https://arxiv.org/abs/2611.02207)
- **Fabricated success claims with no tool call.** Seen with Qwen3.5 35B on Ollama's wrong renderer; see #14493 above.
- **Other 2026 studies (snippets only).** When agents can see the tests, they often satisfy them with a throwaway demo instead of building the requested library. In a study of 33,596 agent-authored PRs, test files often run code without asserting anything. — [arXiv 2606.28430](https://arxiv.org/abs/2606.28430); [arXiv 2606.18168](https://arxiv.org/abs/2606.18168)

**Weak multi-file edits**
- **SWE-bench Pro (Scale AI, September 2025).** Only multi-file tasks; reference patches average 107.4 lines across 4.1 files. Scale reports "performance significantly degrades as solutions require more lines to be added and files to be edited". At launch, agents scored at most 23.3% on the public set. — [SWE-bench Pro paper](https://arxiv.org/abs/2509.16941); [Scale blog](https://scale.com/blog/swe-bench-pro) (snippets)
- **Qwen's own numbers drop on Pro.** Qwen3.6-35B-A3B falls from 73.4 on SWE-bench Verified to 49.5 on Pro, and Qwen3.6-27B from 77.2 to 53.5. — model cards above

**Hallucinated packages and APIs**
- **Spracklen et al.** (USENIX Security 2025; arXiv v1 Jun 12, 2024, v3 Mar 2, 2025). 16 code LLMs, 576,000 code samples in two languages.
  - Hallucinated-package rate averaged at least 5.2% for commercial models vs 21.7% for open-source models.
  - 205,474 unique hallucinated package names.
  - The models tested are the 2023–24 generation, so the rates are likely **superseded**.
  - Source: [arXiv 2406.10279](https://arxiv.org/abs/2406.10279)

**Reliability drops as input grows**
- **Chroma "Context Rot"** (Jul 14, 2025; 18 models including Qwen3-8B, Qwen3-32B, Qwen3-235B-A22B, Claude Opus 4 and Sonnet 4). — [Chroma](https://www.trychroma.com/research/context-rot)
  - Performance falls as input grows, even on simple tasks, and "even a single distractor reduces performance".
  - Coherent haystacks hurt more than shuffled ones.
  - On LongMemEval, every model scored much higher with the focused input (about 300 tokens) than with the full input (about 113k tokens).
  - Under distractors, GPT models gave confident wrong answers, while Claude models tended to abstain.
- **NoLiMa** (ICML 2025; v1 Feb 7, 2025). Of 13 models claiming 128K+ context, 11 fall below 50% of their short-context baseline at 32K. GPT-4o drops from 99.3% to 69.7%. The cause is the lack of literal word overlap between question and answer. — [arXiv 2502.05167](https://arxiv.org/abs/2502.05167)
- **RULER** (April 2024). Of models claiming at least 32K context, only half keep satisfactory performance at 32K. This comes from the abstract, which I did not re-read in this session. — [arXiv 2404.06654](https://arxiv.org/abs/2404.06654)

### Inferences
- For an Ollama setup, most avoidable failures are configuration: an unset context length, a wrong renderer or parser for the model family, or penalties the runner ignores. Each looks like "the model is dumb". On a 48 GB Mac, Ollama probably sees only the memory macOS lets the GPU use (below 48 GB), so it likely falls into the 32k-default tier. Setting `OLLAMA_CONTEXT_LENGTH` explicitly and checking `ollama ps` removes the guesswork. (inferred)
- Any agent loop driven by a local model needs external checks (tests, linters, validators). The model's own "done" is unreliable even for frontier agents, which judged correctness right only 53% of the time in BOBA. (inferred)
- Use Q4_K_M or better (or MLX 4-bit/8-bit). Avoid 2–3-bit quants for anything that calls tools. (inferred from Aider and Simon Willison)
- Package hallucination maps onto Go module imports, Terraform provider and module sources, and GitHub Actions `uses:` references. Check every new reference against its registry. (inferred)

### Gaps
- No quantitative study isolates "ignores long system prompts" in 20–35B models. The evidence is indirect: truncation drops the oldest content first, and context rot sets in as input grows.
- No 2026 measurement of package hallucination rates for Qwen3.6/3.8 or gpt-oss.
- No per-model rate of "claims success without running tests" for local models.
- Whether current Ollama still truncates silently is documented only in low-weight posts.

## 3. Failure modes when answering one question over a large file (the reader's plugin case), and how practitioners detect them

### Takeaway
Documented failure modes:
- Missed facts, because the file overflowed the context and was silently cut.
- Missed facts, because the question and the answer use different words.
- Wrong answers pulled toward look-alike passages.
- Position effects (lost in the middle).
- Answers drawn from the model's prior knowledge instead of the file.
- Unreliable citations. Line numbers are a known weak spot.

The detection method with the best evidence is quote grounding: the model returns verbatim passages, and code checks them.

### Cited Findings
- **Lost in the Middle** (Liu et al., TACL 2024). Accuracy is highest when the relevant information sits at the start or end of the context and "significantly degrades" in the middle, even for long-context models. This comes from the abstract, which I did not re-read in this session. — [arXiv 2307.03172](https://arxiv.org/abs/2307.03172)
- **Chroma (July 2025).** In its needle tests, position showed "no notable effect", but in the repeated-words task accuracy was highest when the unique word came near the beginning. Distractors (similar but wrong passages) appeared most often in hallucinated answers. Qwen3-8B declined to answer 4.21% of the time. This partly contradicts lost-in-the-middle. — [Chroma](https://www.trychroma.com/research/context-rot)
- **NoLiMa (2025).** When the question shares few words with the passage that answers it, 11 of 13 long-context models fall below half their short-context score at 32K. — [arXiv 2502.05167](https://arxiv.org/abs/2502.05167)
- **LongCite / LongBench-Cite** (September 2024; ACL Findings 2025). Long-context QA with citations shows "considerable room for improvement". Asking for citations in the prompt "generally results in responses with lower correctness compared to vanilla long-context QA". The authors' fine-tuned 8B and 9B LongCite models beat GPT-4o on citation F1 by 6.4% and 3.6%. — [arXiv 2409.02897](https://arxiv.org/abs/2409.02897) (snippets)
- **L-CiteEval** (October 2024). Open-source long-context models "substantially trail" closed models on citation quality, while answer quality differs only slightly. They "are prone to responding based on their inherent knowledge rather than the given context". — [arXiv 2410.02115](https://arxiv.org/abs/2410.02115) (snippets)
- **Aider, Dec 21, 2023.** GPT is "terrible at working with source code line numbers" and "can't reliably give us line numbers". Aider's edit formats avoid line numbers for this reason. — [Aider unified diffs post](https://aider.chat/2023/12/21/unified-diffs.html)
- **Silent truncation.** Overflow cuts content without any error the client can see; Ollama's docs say nothing about overflow. — [Aider](https://aider.chat/2024/11/21/quantization.html); [Ollama docs](https://docs.ollama.com/context-length)
- **Anthropic Citations.** The claude.com page is dated Jun 23, 2025.
  - Documents are split into sentences, and answers cite exact passages.
  - Built-in citations "outperform most custom implementations, increasing recall accuracy by up to 15%".
  - Customer Endex "reduced source hallucinations and formatting issues from 10% to 0%" and "saw a 20% increase in references per response".
  - Source: [Citations API](https://claude.com/blog/introducing-citations-api)
- **Anthropic prompting guidance** (current docs, for inputs over 20k tokens). Put long documents above the query: "Queries at the end can improve response quality by up to 30 percent in tests". And "Ground responses in quotes: … ask Claude to quote relevant parts of the documents first before carrying out its task". — [Claude prompting best practices, "Long context prompting"](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- **Vectara (single-document summarization, sources up to about 24K words).** Factual-consistency rates for small open models fall in the same range as Claude's (see Q4). — [Vectara leaderboard](https://github.com/vectara/hallucination-leaderboard)

### Inferences
- For the plugin: have the local model return verbatim quotes, not line numbers. The hook computes line numbers by exact (or whitespace-normalized) string match, and rejects or retries any answer whose quotes do not match. This turns a fabricated citation into a detectable error. (inferred from Aider's line-number finding and the Citations / quote-grounding guidance)
- Treat "not found in this file" as low-confidence. On grounded tasks, misses (from truncation or NoLiMa-style wording gaps) are likelier than fabrications. Before accepting that something is absent, grep for key identifiers or escalate so Claude reads the relevant range. (inferred)
- Catch truncation before it happens:
  - Estimate the token count and chunk or refuse files above about 70% of the configured context.
  - After each call, compare the prompt token count Ollama reports with the expected count. (The Ollama API field was not verified in this session.)

  (inferred)
- Put the file first and the question last, and consider repeating the question after the file. This follows Anthropic's guidance; it is untested on Qwen. (inferred)
- Look-alike sections are Chroma's distractor case: many similar Kubernetes manifests, repeated CI log blocks, near-identical Terraform modules. Require each quote to include the distinguishing identifier, such as the resource, job or module name. (inferred)

### Gaps
- No study measures fabricated line numbers or quote-match rates for 2026 local models.
- The sources do not say which part of a single oversized message Ollama drops.
- No position-bias measurements exist for Qwen3.6 or Qwen3.8 specifically.

## 4. Tasks where ~20–30B models are reported reliable

### Takeaway
The strongest evidence is for faithful summarization of a single given document. On Vectara's November 2026 leaderboard, several 26–32B open models hallucinate no more often than Claude: about 5–10% for the open models vs about 10–12% for Claude, though Claude Haiku 4.5 sits at 9.8%. Structured extraction and fixed-label classification are reported reliable mainly when the small model is fine-tuned or its output is schema-constrained. Read-only code navigation with tools has anecdotal but positive reports. This round found no measured evidence for commit messages, autocomplete, or boilerplate from a template.

### Cited Findings
- **Vectara Hallucination Leaderboard** (updated Nov 30, 2026). — [Vectara](https://github.com/vectara/hallucination-leaderboard)
  - Method: HHEM-2.3 scores summaries of 7,700+ private articles of about 50–24K words; each model must use only the passage; temperature 0.
  - Hallucination rates, open models: Mistral Small 2501 5.1%; Gemma-4-26B-A4B 5.2%; Qwen3-32B 5.9%; Gemma-3-27B 7.4%; Gemma-4-31B 7.4%; GLM-5.3-Flash 8.5%; GLM-4.7-Flash 9.3%; Mistral Small 2603 9.5%; Nemotron-3-Nano-30B-A3B 9.6%; Qwen3.6-27B 9.9%; Qwen3.5-35B-A3B 10.5%; Qwen3.5-27B 12.1%; gpt-oss-120b 14.2%.
  - Answer rates (share of documents actually summarized): GLM-4.7-Flash 91.6%; Mistral Small 2603 85.8%.
  - Hallucination rates, Claude: Haiku 4.5 9.8%; Opus 5.5 9.9%; Sonnet 4.6 10.6%; Opus 4.6 12.2%.
- **Structured extraction.**
  - GenSIE 2026 (IberLEF): Qwen3-4B and Gemma4:e4b "match or surpass" GPT-4o-mini on zero-shot structured extraction. — [GenSIE 2026 paper](https://ceur-ws.org/Vol-4273/GenSIE2026_paper4.pdf) (snippet)
  - Red Hat / Atos (Oct 27, 2026): fine-tuned Phi-4 Mini and Qwen 2.5 7B reached 99% JSON validity, against 96% for GPT-4.1. — [Red Hat Developer](https://developers.redhat.com/articles/2026/10/27/smaller-model-sharper-insights-how-atos-approached-structured-outputs) (snippet)
- **Classification with a fixed label set.** Fine-tuned "small" LLMs "(Still) Significantly Outperform" zero-shot generative models (GPT-3.5/4, Claude Opus) across four text-classification case studies (June 2024). — [arXiv 2406.08660](https://arxiv.org/abs/2406.08660) (snippet)
- **Schema-constrained output on simple schemas.** llama.cpp grammar enforcement achieved 0.97 compliance on simple function-call schemas (GlaiveAI). See Q5. — [JSONSchemaBench](https://arxiv.org/abs/2501.10868)
- **Read-only code navigation with tools (anecdotal).**
  - Aug 10, 2026: Muse Glimmer 30B (LM Studio, 18.16 GB) answered "how does auth work?" on a Datasette checkout after a long run of tool calls. — [Muse Glimmer post](https://simonwillison.net/2026/Aug/10/introducing-muse-glimmer/)
  - Jun 29, 2026: Ornith-1.0 35B at Q4_K_M (about 20 GB) in the Pi harness "seems to be able to run the agent harness over many tool calls in a proficient way" and handled two code-navigation tasks "with ease". — [Ornith post](https://simonwillison.net/2026/Jun/29/ornith/)
- **Daily coding use.** Georgi Gerganov uses Qwen3.6-27B for coding tasks every day (June 2026). — [Simon Willison](https://simonwillison.net/2026/Jun/16/georgi-gerganov/)
- **Small scope helps every model.**
  - BOBA: single requests complete 95% of the time vs 51% for 20-request chains (models not named). — [BOBA](https://arxiv.org/abs/2611.02207)
  - Chroma: focused prompts of about 300 tokens beat the full ~113k-token prompt for every model. — [Chroma](https://www.trychroma.com/research/context-rot)

### Inferences
- **Good fits for the reader's work:**
  - Summarizing one Slack thread or CI log into a fixed template.
  - Triage labels from a closed set, returned as schema-constrained JSON.
  - Pulling fields such as the failing step, error line or resource name out of GitHub Actions logs.
  - Answering one question about one file, with quote verification.
  - Generating a new Go, Terraform, Kubernetes or Actions file from a reference file, as long as a validator gates the output.

  (inferred)
- **Poor fits:**
  - Multi-file refactors.
  - Debugging across services.
  - Long autonomous agent sessions.
  - Anything that cannot be checked mechanically.

  The evidence: Qwen's own scores drop about 24 points from SWE-bench Verified to Pro, and agent reliability halves across request chains in BOBA. (inferred)
- **Customer-facing Markdown docs:** small models are probably fine at faithful rewriting or summarizing of a given source, given the Vectara parity. Judging accuracy, tone and completeness should stay with Claude or a human. (inferred)

### Gaps
- No measured evidence was gathered on commit-message generation, autocomplete (fill-in-the-middle), or boilerplate from a template.
- No benchmark directly tests zero-shot fixed-label classification by 20–35B models.
- No study was found on triaging support tickets from Slack threads.
- Vectara's HHEM measures faithfulness, not completeness. A summary that omits key facts can still score well.

## 5. Guardrails and the evidence for their effect

### Takeaway
Guardrails with numbers behind them:
- Deterministic gates (compile, lint, test) add about 3–7 points on SWE-bench-style tasks.
- A trained verifier picking among several attempts adds about 6 points (60.6% → 66.4%).
- One external "that's wrong" signal plus one repair round lifts chained completion from 51% to 59%.
- Schema-constrained decoding raises valid-output rates and slightly improves accuracy (up to about 4 points), but complex schemas are only partly enforced.
- Routing or cascades cut frontier-model spend by 35–98% at 95–100% of frontier quality, measured on general benchmarks.
- Exact-passage citations cut source hallucinations; one customer reported 10% → 0%.

None of these was measured on the reader's exact stack.

### Cited Findings
- **Structured outputs / grammar-constrained decoding: JSONSchemaBench** (Jan–Feb 2025; 10K real-world schemas; coverage measured with Llama-3.2-1B). — [JSONSchemaBench](https://arxiv.org/abs/2501.10868); [full text](https://arxiv.org/html/2501.10868)
  - llama.cpp compliance by schema set: GlaiveAI 0.97, GitHub Easy 0.88, Kubernetes 0.78, GitHub Medium 0.74, GitHub Hard 0.63, JsonSchemaStore 0.69.
  - "LM-only exhibits the lowest compliance rate." Guidance had the fewest failures; XGrammar had the most under-constrained ones.
  - Downstream accuracy with Llama-3.1-8B on GSM8K: 80.1% unconstrained, 82.4% with llama.cpp, 83.8% with Guidance. "Constrained decoding consistently improves the performance of downstream tasks up to 4%".
- **Contrary evidence: "Let Me Speak Freely?"** (August 2024). Reports that reasoning declines under format restrictions, and that stricter constraints degrade it more. This comes from the abstract, which I did not re-read in this session. — [arXiv 2408.02442](https://arxiv.org/abs/2408.02442)
- **Lint, compile and test gates.**
  - SWE-agent (NeurIPS 2024): the edit command lints every edit and reverts any that introduce syntax errors. The full agent-computer interface resolved 10.7 points more SWE-bench Lite instances than a shell-only baseline; the linter's own share was not retrieved. — [SWE-agent](https://arxiv.org/abs/2405.15793) (snippet)
  - EviACT (2026; 300 SWE-bench Lite instances, average of 3 runs): a compile gate adds 7.2 points, a test-driven gate 6.8 points, and retrieval 2.0 points over the variant with no guardrails. — [EviACT](https://arxiv.org/abs/2605.27238) (snippet)
- **Harness-level retry.** Terminus 2 retries invalid or missing JSON responses with a warning. — [vals.ai](https://www.vals.ai/benchmarks/terminal-bench-2)
- **Verifier or critic plus multiple attempts.**
  - OpenHands (April 2025) trained a 32B critic by fine-tuning Qwen2.5-Coder-32B. Picking the best of 5 rollouts raised SWE-bench Verified from 60.6% to 66.4%. — [OpenHands blog, 2025](https://openhands.dev/blog/sota-on-swe-bench-verified-with-inference-time-scaling-and-critic-model)
  - A 2026 4B critic reached Best@8 of 73.8% vs 57.9% for random selection, on the subset of tasks with mixed outcomes. — [OpenHands blog, March 2026](https://openhands.dev/blog/20260305-learning-to-verify-ai-generated-code)
  - A critic-rubrics paper reports gains of up to 15.9 points. — [arXiv 2603.03800](https://arxiv.org/abs/2603.03800) (snippet)
- **External verification signal.** In BOBA, one external "that's wrong" plus one repair round raised chain completion from 51% to 59%, and a repaired mistake stopped hurting later requests. Agents' own correctness judgments were right 53% of the time. — [BOBA](https://arxiv.org/abs/2611.02207)
- **Escalation and routing.**
  - FrugalGPT (2023): a cascade matched GPT-4 at up to 98% lower cost, or beat it by 4% accuracy at the same cost. — [arXiv 2305.05176](https://arxiv.org/abs/2305.05176)
  - RouteLLM (2024): cost fell more than 85% on MT Bench, 45% on MMLU and 35% on GSM8K while keeping 95% of GPT-4's performance. — [RouteLLM project page](https://sky.cs.berkeley.edu/project/routellm/); [arXiv 2406.18665](https://arxiv.org/abs/2406.18665)
  - A 2026 paper argues that the savings depend on how accurately the quality check spots good cheap answers. — [arXiv 2611.15911](https://arxiv.org/abs/2611.15911) (snippet)
- **Planner/editor split (Aider architect mode).** — [Aider leaderboards](https://aider.chat/docs/leaderboards/)
  - Small models: QwQ-32B planning with Qwen2.5-Coder-32B editing scored 26.2% with 100% well-formed edits. QwQ-32B alone scored 20.9% (67.6% well-formed), and Qwen2.5-Coder-32B alone 16.4% in whole-file format.
  - With a frontier editor: DeepSeek R1 planning with Claude 3.5 Sonnet editing scored 64.0%, vs 51.6% for Claude 3.5 Sonnet alone.
- **Edit format.** Switching to unified diffs cut "lazy" placeholder comments from 12 to 4 of 89 tasks and raised GPT-4 Turbo from 20% to 61% (December 2023). — [Aider](https://aider.chat/2023/12/21/unified-diffs.html)
- **Exact-passage citations.** Anthropic Citations: up to 15% higher recall. Endex: source hallucinations and formatting issues fell from 10% to 0%, with 20% more references per response. — [Citations](https://claude.com/blog/introducing-citations-api)
- **Quote-first, query-last prompting.** Up to 30% better in Claude's internal tests. — [Claude docs](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- **Self-consistency (majority vote over sampled reasoning paths, 2022).** +17.9% on GSM8K, +11.0% SVAMP, +12.2% AQuA, +6.4% StrategyQA and +3.9% ARC-challenge. This comes from the abstract, which I did not re-read in this session. — [arXiv 2203.11171](https://arxiv.org/abs/2203.11171)
- **Small task scope.**
  - BOBA: single requests 95% vs 20-request chains 51%.
  - Chroma: focused inputs beat full ones for every model.
  - Qwen3.6 models score about 24 points lower on multi-file SWE-bench Pro than on SWE-bench Verified.
  - Sources above.
- **Correct template and parser.** In Ollama #14493's controlled test, the tool-call rate rose from 2/5 to 4/5 and the fabricated success claims stopped. The sample is n=5, so treat it as anecdotal. — [ollama#14493](https://github.com/ollama/ollama/issues/14493)
- **Quantization choice.**
  - Aider, Qwen2.5-Coder-32B: q4_K_M scored 4.5 points below fp16, and q2_K 9.7 points below.
  - Simon Willison: 2-bit broke tool calling on Qwen3.5-397B, while 4-bit worked.
  - Sources: [Aider](https://aider.chat/2024/11/21/quantization.html); [Simon Willison](https://simonwillison.net/2026/Mar/18/llm-in-a-flash/)

### Inferences
- Suggested order for the reader's plugin, weighing evidence against effort (inferred):
  1. Get the context length and chat template right.
  2. Use schema-constrained output on every local call (Ollama `format` with a JSON schema).
  3. Verify verbatim quotes by string match.
  4. Run deterministic validators on generated files:
     - gofmt, go vet and go build or go test for Go;
     - terraform fmt -check and terraform validate for Terraform;
     - kubeconform for Kubernetes manifests;
     - actionlint for GitHub Actions workflows.
  5. Allow one retry with the validator error fed back.
  6. Escalate to Claude, attaching the failed attempt.
- go vet, terraform validate, kubeconform and actionlint are the same kind of gate as SWE-agent's lint-and-revert and EviACT's compile gate. No study measures them specifically. (inferred)
- Grammar engines enforce complex schemas only partly (llama.cpp scored 0.78 compliance on Kubernetes schemas). Run a validator after generation rather than trusting the grammar alone. (inferred)
- On a single M4 Pro, voting or best-of-n multiplies local compute and latency. Save it for short classification and extraction calls rather than long agent runs. (inferred)
- Keep the local model on read-only, single-file or template-bound tasks, and send anything multi-file or open-ended to Claude. This fits every scope result above, but no study tests this exact routing policy. (inferred)

### Gaps
- No measured effect was found for go vet, terraform validate, kubeconform or actionlint gates on LLM-generated config.
- No measured results were found for escalating coding tasks from a local model to a frontier model; FrugalGPT and RouteLLM tested general QA and chat.
- No one has measured quote-match verification with small local models; the Endex and Anthropic Citations numbers are for Claude.
- Self-consistency gains were measured on 2022 models doing math, not on 2026 local coding models.
