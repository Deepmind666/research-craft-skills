# Research Craft Skills · 科研手艺

[中文](README.md) · [All 24 slides and Chinese speaker notes](examples/README.md) · [Full-resolution contact sheet](examples/overview.png)

## Editable vLLM example

[Eight slides and Chinese speaker notes](examples/vllm-prefix-cache/README.md) · [Downloadable PowerPoint](examples/vllm-prefix-cache/vllm-prefix-cache.pptx) · [Reproduce the figures](examples/vllm-prefix-cache/example.py)

A worked example of prefix reuse in document Q&A. It compares prompt order, complete cache blocks, follow-up turns, time to first token and end-to-end latency. The token sequences are synthetic and the timings are illustrative calculations. No benchmark results are claimed.

## Evidence selection in RAG

**Retrieving five more passages found evidence for 140 more questions. Why did 30 fewer answers pass?**

A worked example in retrieval-augmented generation (RAG). To pass, an answer must be correct and cite the right passage. The manual, questions and counts are fictional, not a model benchmark.

[![All 24 slides from the RAG case study, in presentation order](examples/overview.png)](examples/overview.png)

On [slide 21](examples/README.md#p21), two settings pass 615 and 614 questions. Only one question apart? Pair the answers: 23 regress and 22 improve. The net difference is one, but 45 decisions changed. The speaker notes guide the audience from the totals to those two cells.

- [research-discovery](skills/research-discovery/SKILL.md) helps explore ideas, read papers and assess novelty. Try: *An older manual changes the answer. How could I separate the effect of conflicting evidence from the effect of more text?*
- [research-ppt](skills/research-ppt/SKILL.md) preserves the approved slide layouts and writes notes against the actual figures. Try: *Keep the deck intact. Rewrite only the speaker notes. Help the audience see why we need to review 45 questions.*

[Recompute the example](examples/recount.py) with `python3 examples/recount.py`. The script constructs paired outcomes and checks the arithmetic; it does not run a model.

## Installation

Download and extract the repository ZIP. Copy either complete folder under `skills/` into the skills directory supported by your agent, for example `~/.agents/skills/`. Back up an existing installation before replacing it. Reload skills, start a new session and invoke `$research-discovery` or `$research-ppt`. Without a skill loader, use the Markdown guides directly.

The optional Python 3.9+ scripts use only the standard library. The PPTX checker reads the file locally and flags likely review points, not factual errors. The optional SQLite ledger requires a separate private directory via `RESEARCH_DISCOVERY_HOME` and writes only on `save`. Neither script makes network requests. Actual slide editing and online literature searches require compatible tools in your environment.

## License

- **Skills, code, and their documentation:** [MIT](LICENSE). Use, modify, and redistribute, including commercially, while retaining the copyright and license notices.
- **Sanitized presentations, figures, speaker notes, and synthetic data:** [CC BY 4.0](examples/LICENSE.md). Copy, adapt, and share, including commercially, with attribution, a license link, and an indication of changes.
- Third-party materials retain their own terms. These licenses only cover original material in this public repository that the licensor has rights to license, not unpublished research or private experiment data.
