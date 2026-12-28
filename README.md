# 科研手艺 · Research Craft Skills

[English](README.en.md) · [科研选题与查新](skills/research-discovery/SKILL.md) · [科研 PPT 与讲稿](skills/research-ppt/SKILL.md) · [24 页大图与逐页讲稿](examples/README.md)

## vLLM 前缀缓存的可编辑示例

同一份手册放在问题之前和之后，第二问需要计算的 Token 数为什么会不同？这套 8 页示例从输入顺序讲到完整缓存块，再比较多轮追问、TTFT 和 E2E。输入为独立构造的 Token 序列，时间为示例推算。

[![第 3 页，两种输入顺序下的 KV 复用](examples/vllm-prefix-cache/slide-03.png)](examples/vllm-prefix-cache/README.md)

[可编辑 PPTX](examples/vllm-prefix-cache/vllm-prefix-cache.pptx) · [逐页大图及讲稿](examples/vllm-prefix-cache/README.md) · [公式、复算和实测方法](examples/vllm-prefix-cache/README.md#method)

## RAG 问答中的证据选择

**给模型多看五段手册，检索多命中 140 题，为什么合格回答反倒少了 30 份？**

一套 RAG 文档问答汇报，从一条引错版本的录像说明，讲到 1,000 道题的逐题对照。手册、问题和数字均为构造示例，不是模型实测。

[![RAG 文档问答中的证据选择：24 页全稿缩略图，从左到右、从上到下按放映顺序排列](examples/overview.png)](examples/overview.png)

[放大整套缩略图](examples/overview.png) · [看第 5 页的版本冲突](examples/README.md#p05) · [看第 15 页的分组曲线](examples/README.md#p15) · [看第 21 页的逐题对照](examples/README.md#p21)

## 一张表怎么讲

[![第 21 页：总数差一，逐题比较却有 45 题的判定发生变化](examples/slide-21.png)](examples/slide-21.png)

> 四段是六百一十五道，五段是六百一十四道。很容易以为，只要找到少掉的那一道题就行了。可看下面这张表，第一行红色的二十三道题，加了第五段以后从合格变成不合格。下一行又有二十二道题变好了。两边一抵，总数只差一道，真正换了判定的却有四十五道。

上表能看出相差一道，下面两格红字才能解释为什么要复查四十五道。讲稿跟着视线走，先让听众看总数，再揭开被抵消的变化。[看改写前后](skills/research-ppt/references/meeting-style.md)

## 两个可以单独使用的 Agent Skills

| 技能 | 适合什么时候用 | 可以直接这样问 |
| --- | --- | --- |
| [research-discovery · 科研选题、精读与查新](skills/research-discovery/SKILL.md) | 有个现象说不通，或想核对前人解决到了哪一步 | `$research-discovery 加入旧版手册后，模型改口了。怎么区分版本冲突和输入变长？` |
| [research-ppt · 科研汇报与逐页讲稿](skills/research-ppt/SKILL.md) | 续做一份汇报，或现有讲稿和图表对不上 | `$research-ppt 沿用原稿的进度框、双栏对照和结论栏。讲清总数只差一题，为什么要查四十五题。` |

## 试一遍

1. 从 **Code → Download ZIP** 下载并解压。把 `skills/` 下想用的整个技能文件夹复制到工具的技能目录。使用 `~/.agents/skills/` 的环境中，最终路径应类似 `~/.agents/skills/research-ppt/SKILL.md`。已有同名版本时，先备份并比较差异。
2. 重新加载技能或开启新会话，输入上面的提示。要改自己的演示文稿，请同时提供选定的原稿和允许使用的材料。没有技能加载器，也可以直接阅读两份 `SKILL.md` 和示例。
3. 两套技能的脚本可选，只依赖 Python 3.9+ 标准库。一个[检查 PPTX](skills/research-ppt/scripts/check_pptx.py)，一个[保存研究线索](skills/research-discovery/references/ledger.md)。前者只读，后者须指定私有目录并执行 `save` 才写入。生成 PPTX 或在线核对文献需要使用环境另有相应工具。

## 从例子回到自己的研究

- [把两种解释分开](skills/research-discovery/references/probe.md)：不再多跑一档段落数，改做等长替换，看看哪一种解释先站不住脚。
- [判断论文能支持什么](skills/research-discovery/references/reading.md)：比较研究对象、成立条件和已有证据，保留原文位置与未核部分。
- [复算示例里的数字](examples/recount.py)：运行 `python3 examples/recount.py`，核对六档合格数、逐题变化和持平条件。脚本只做计数，不调用模型。

## 开源许可

- **Skill、代码及其文档：** [MIT](LICENSE)。允许自由使用、修改和再分发（含商业用途），保留版权与许可声明即可。
- **脱敏 PPT、图表、讲稿与合成数据：** [CC BY 4.0](examples/LICENSE.md)。允许复制、改编与分享（含商业用途），注明来源、许可及修改情况。
- 第三方素材沿用其原有许可；授权仅限本公开仓库有权授权的原创内容，不涉及未公开科研项目或真实实验数据。
