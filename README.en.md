# Research Craft Skills · 科研手艺

[中文](README.md) · [Research discovery](skills/research-discovery/SKILL.md) · [Research presentations](skills/research-ppt/SKILL.md) · [Editable example](examples/README.md)

## Research presentations, any template, and speaker notes

Organize research evidence and argument before slide production. Adapt faithfully to an approved native template or design a different visual system from scratch. The workflow supports technical reviews, academic defenses, courses, paper reading and research reports without prescribing a fixed palette or page count.

| Module | Purpose |
| --- | --- |
| [Technical evidence](skills/research-ppt/references/technical-brief.md) | Narrative, mechanisms, comparable charts and defensible technical findings |
| [Visual and template design](skills/research-ppt/references/visual-design.md) | Native template preservation or free design, type hierarchy and page-specific compositions |
| [Writing and speaker notes](skills/research-ppt/references/writing-and-notes.md) | Clear claims, meaningful conclusions and page-aligned professional scripts |
| [PPT Master integration](skills/research-ppt/references/ppt-master-integration.md) | Dispatch to the installed upstream native-edit, generation, design-template and verification workflows |
| [Final QA](skills/research-ppt/SKILL.md#5-交付前逐页验证) | Read-only PPTX inventory and audit tools; render and inspect final slides |

## Editable vLLM technical briefing

[Download the 20-slide PowerPoint with Chinese speaker notes](examples/vllm-template/vllm-technical-brief.pptx) · [Slide previews](examples/vllm-template/README.md)

[![20-slide vLLM technical briefing](examples/vllm-template/overview.jpg)](examples/vllm-template/README.md)

One example of a technical-review visual system, not a required style: agenda, mechanisms, configuration, endpoint and stage charts, cross-scenario analysis and future work. Plotted data are independently synthesized and table values are placeholders, not real benchmarks.

## Two independently usable skills

- [research-discovery](skills/research-discovery/SKILL.md): explore ideas, read papers, assess novelty and design discriminating experiments.
- [research-ppt](skills/research-ppt/SKILL.md): build, edit or review professional presentations, adapt to different templates, align technical diagrams and charts with the story, and write native slide-specific notes.

## Installation

Download and extract the repository ZIP. Copy the complete selected skill folder under `skills/` into your agent's skills directory, for example `~/.agents/skills/`. Back up an existing installation and replace the whole old folder to avoid obsolete references.

For the full upstream visual-generation and native PPTX editing workflows, independently install [PPT Master](https://github.com/hugohe3/ppt-master) using its official instructions. It is optional: research-ppt can also use other available presentation tools. Invoke both when appropriate; research-ppt owns evidence, writing and final quality, and PPT Master owns its generation/editing route.

Start a new session and invoke `$research-ppt` or `$research-discovery`. Example: *Build a paper-defense deck using my uploaded template, or create a new visual style if no template is provided. Make charts editable and write speaker notes aligned to the final slides.*

The included Python 3.9+ utilities inspect explicit styles, slide structure, notes and review heuristics; they do not replace factual verification or actual slide rendering.

## License and credit

- **Skills, code and documentation:** [MIT](LICENSE).
- **Sanitized presentations, figures, notes and synthetic data:** [CC BY 4.0](examples/LICENSE.md). Attribution and indication of changes are required.
- [PPT Master](https://github.com/hugohe3/ppt-master), by Hugo He, MIT licensed. The integration guide adapts its workflow and calls an intact installation when available; it does not redistribute the upstream toolchain or template library. [Upstream license](skills/research-ppt/licenses/ppt-master-MIT.txt).
- Third-party material retains its original license. No unpublished research or real private experiment data is included.
