# 科研手艺 · Research Craft Skills

[English](README.en.md) · [科研选题与查新](skills/research-discovery/SKILL.md) · [科研 PPT 与逐页讲稿](skills/research-ppt/SKILL.md) · [公开 PPT 示例](examples/README.md)

## 科研 PPT 与逐页讲稿

让汇报既能讲得清楚，也能看得明白。先理顺科研故事、技术机制和实验依据，再根据受众与素材选择版式，按最终画面写原生演讲者备注。

本 Skill 不绑定某个固定模板。可沿用实验室/学校/企业模板，定向修改原 PPT，也可从零设计完全不同的答辩、技术汇报、课程或论文精读样式。

| 模块 | 能做什么 |
| --- | --- |
| [逻辑与证据](skills/research-ppt/references/technical-brief.md) | 梳理主线，每页围绕一个判断，设计可比实验图与机制图、核对指标口径 |
| [视觉及模板适配](skills/research-ppt/references/visual-design.md) | 从模板准确继承字体/字号/主题/版式，也能自由设计，保持页面间构图变化 |
| [文字与讲稿](skills/research-ppt/references/writing-and-notes.md) | 提炼有信息量的标题、引领、结论，按实际图表写专业而自然的逐页备注 |
| [PPT Master 协作](skills/research-ppt/references/ppt-master-integration.md) | 正式联用上游 ppt-master 的原生编辑、生成、模板与图表验证工作流，不要求固定风格 |
| [最终文件检查](skills/research-ppt/SKILL.md#5-交付前逐页验证) | PPTX 模板清点、演讲者备注与结构检查、针对技术例会的重点栏检查 |

## 可编辑 vLLM 技术汇报示例（20 页）

这套示例展示技术例会的完整结构：目录、机制框图、配置、端到端及分阶段曲线、跨场景分析、后续工作。**它只是一个版式示例，而不是唯一推荐风格。** 所有图表数据均为合成，表中 `***` 和 `×××` 为占位符，不代表实际性能。

[![20 页可编辑 vLLM 技术汇报示例](examples/vllm-template/overview.jpg)](examples/vllm-template/README.md)

[下载可编辑 PPTX（含全部逐页备注）](examples/vllm-template/vllm-technical-brief.pptx) · [代表性页面预览](examples/vllm-template/README.md)

## 两个可以单独使用的 Agent Skills

| Skill | 适用场景 | 可以直接这样问 |
| --- | --- | --- |
| [research-discovery](skills/research-discovery/SKILL.md) | 选题、精读、科研查新和实验设计 | 「已有结果存在相反解释，帮我找到能区分它们的最小实验，并核查相关论文」 |
| [research-ppt](skills/research-ppt/SKILL.md) | 科研汇报、技术图表、任意模板、逐页讲稿 | 「根据我给的论文和模板制作答辩 PPT，先讲清问题、方法和实验，图表可编辑，逐页写备注」 |

## 安装与使用

1. 从 **Code → Download ZIP** 下载并解压。把 `skills/` 下想用的整个 Skill 文件夹复制到工具的技能目录（例如 `~/.agents/skills/`）。已有同名版本先备份，更新时用完整新文件夹替换旧版，避免残留陈旧参考。
2. 如果希望使用上游完整的原生绘图、编辑与模板工作流，另按 [PPT Master 官方说明](https://github.com/hugohe3/ppt-master) 安装 ppt-master。两者可并用；research-ppt 管理科研逻辑、文字、讲稿和成稿审核，ppt-master 提供实际生成与编辑能力。独立安装 research-ppt 也可以用当前环境的演示工具制作。
3. 开启新会话调用 `$research-ppt` 或 `$research-discovery`。提供材料、目标受众、希望保留的模板或新的风格要求；没给模板时自由设计。若希望先确认大纲或视觉方案，明确提出即可。

附带的 Python 3.9+ 只读工具无需第三方依赖：
`inspect_template.py` 清点 PPTX 的画布、母版、主题、布局和显式字体字号；
`check_pptx.py` 检查原生备注及文件结构；
`review_story.py` 检查技术例会引领句与结论栏。具体用法见 [research-ppt](skills/research-ppt/SKILL.md)。工具不能代替技术事实、真实字体渲染和最终人工核查。

## 开源许可与致谢

- **Skill、代码及文档：** [MIT](LICENSE)。允许使用、修改和再分发（含商业用途），保留相应版权及许可声明。
- **公开的脱敏 PPT、图表、讲稿与合成数据：** [CC BY 4.0](examples/LICENSE.md)。允许复制、改编与分享（含商业用途），注明来源、许可及修改情况。
- PPT Master 是 [Hugo He 的开源项目](https://github.com/hugohe3/ppt-master)（MIT）；本仓库参考其制作流程并提供协作规范，未重新打包其脚本、模板和素材。[上游许可](skills/research-ppt/licenses/ppt-master-MIT.txt)
- 第三方素材沿用原许可；本仓库开放内容不涉及未公开科研项目或真实实验数据。
