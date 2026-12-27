# 科研手艺 · Research Craft Skills

[English](README.en.md) · [三页 PPT 与逐页讲稿](examples/README.md) · [选题推演](skills/research-discovery/references/probe.md)

**承重最高的纸桥，恰好是折边帮忙较少的那一座。**

![纸桥同跨度对照表：跨度 20 厘米时折边多承 40 克，跨度 15 厘米时只多承 20 克。数据虚构。](examples/slide-02.png)

> 先看第一行。支点隔着 20 厘米，平纸托住了 60 克，折边的托住了 100 克，多了 40 克。再往下看，110 克是整张表里最高的，可同一行的平纸已经能托住 90 克了。这一比，折边只多出了 20 克。

这段话是对着上面的表讲的。只报最高值，会错过第二个发现；一格一格念，又会把听众讲丢。两套技能各管其中一件事：**怎么找到值得追的问题，怎么让别人也看出来。** 纸桥和数据均为虚构示例。

## 两个可以单独使用的 Agent Skills

| 技能 | 适合什么时候用 | 可以直接这样问 |
| --- | --- | --- |
| [research-discovery · 选题、精读与查新](skills/research-discovery/SKILL.md) | 有个现象说不通，或想知道前人究竟解决到了哪一步 | `$research-discovery 只知道两座桥相差 50 克，折法和跨度都变了。如果只能再测一座，选哪座，为什么？` |
| [research-ppt · 科研汇报与逐页讲稿](skills/research-ppt/SKILL.md) | 有数据要做汇报，或现有讲稿和图表对不上 | `$research-ppt 保留封面和所有页面，只改备注。照着放映顺序，带听众看出哪一组最容易被误读。` |

## 试一遍

1. 从 **Code → Download ZIP** 下载并解压。把 `skills/` 下想用的整个技能文件夹复制到工具的技能目录。使用 `~/.agents/skills/` 的环境中，最终路径应类似 `~/.agents/skills/research-ppt/SKILL.md`。已有同名版本时，先备份并比较差异。
2. 重新加载技能或开启新会话，输入上面的提示。要改自己的演示文稿，请同时提供选定的原稿和允许使用的材料。没有技能加载器，也可以直接阅读两份 `SKILL.md` 和示例。
3. 两个脚本可选，只依赖 Python 3.9+ 标准库。一个[检查 PPTX](skills/research-ppt/scripts/check_pptx.py)，一个[保存研究线索](skills/research-discovery/references/ledger.md)。前者只读，后者须指定私有目录并执行 `save` 才写入。生成 PPTX 或在线核对文献需要使用环境另有相应工具。

## 这套写法做了哪些取舍

- **选题时先保留分歧。** 两个解释都能说通现有数据，就先问它们会在哪一次观察上给出不同答案。只想发散时，不急着淘汰暂时做不了的想法。
- **查新时对照原文。** 一篇论文用了同一种方法，不代表它回答了同一个问题。对齐前提、结论和适用条件，保留原文位置和没查到的部分。[阅读方法](skills/research-discovery/references/reading.md)
- **汇报时让听众少做一步心算。** 两列相减的结果可以直接放进表。讲稿要多做一步解释：为什么最高值和最大增量落在不同的行。[改写前后对照](skills/research-ppt/references/meeting-style.md)
- **验稿时遮住下一页。** 只看当前画面，讲稿里哪句话没了依据，就把它移到证据出现的地方。删字之前，先删掉换张图也能用的句子。
