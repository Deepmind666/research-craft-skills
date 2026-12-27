# Research Craft Skills · 科研手艺

[中文](README.md) · [Slide gallery and Chinese speaker notes](examples/README.md)

**The bridge that carried the most weight gained less from folded edges.**

![A comparison of two spans and two edge treatments. All values are fictional.](examples/slide-02.png)

At a 20 cm span, the flat bridge held 60 g and the folded one held 100 g. That is a 40 g difference. At 15 cm, the folded bridge set the record at 110 g. But the flat bridge already held 90 g, leaving a gap of just 20 g.

This fictional example connects two independent, Chinese-first agent skills. Each works on its own.

- [research-discovery](skills/research-discovery/SKILL.md) explores research ideas, reconstructs arguments from primary sources, checks novelty, and looks for observations that distinguish competing explanations. Try: *I can test only one more bridge. Which comparison would teach me the most, and what would remain unknown?*
- [research-ppt](skills/research-ppt/SKILL.md) preserves an approved deck design, checks what the evidence supports, and writes speaker notes against the actual slide order. Try: *Keep every slide intact. Rewrite only the notes. Show me why the largest value and the largest gain occur in different rows.*

## Installation

Download and extract the repository ZIP. Copy either complete folder under `skills/` into the skills directory supported by your agent, for example `~/.agents/skills/`. Back up an existing installation before replacing it. Reload skills, start a new session and invoke `$research-discovery` or `$research-ppt`. Without a skill loader, use the Markdown guides directly.

The optional Python 3.9+ scripts use only the standard library. The PPTX checker reads the file locally and flags likely review points, not factual errors. The optional SQLite ledger requires a separate private directory via `RESEARCH_DISCOVERY_HOME` and writes only on `save`. Neither script makes network requests. Actual slide editing and online literature searches require compatible tools in your environment.
