# 可选的本地研究台账

只想讨论时不用建库。需要跨会话接续且获得授权时，为每项独立研究指定一个不在代码仓库和同步盘里的私有目录，设置环境变量 `RESEARCH_DISCOVERY_HOME`。未指定目录时，`template` 和 `check` 仍可用，但不会读写数据库。脚本只用 Python 3.9+ 标准库，不联网，不加密，不自动清理历史。不要写入密钥、身份信息、原始样本或私密对话。

在技能目录中运行。下面用临时目录演示，真实接续时换成自己选定的固定目录。

```sh
export RESEARCH_DISCOVERY_HOME="$(mktemp -d)"
python3 scripts/ledger.py template lead
python3 scripts/ledger.py check - <<'JSON'
{"id":"bridge-01","rev":0,"area":"结构","question":"折边的优势是否随跨度变化","state":"线索","public":[],"local":"虚构示例，尚未实测"}
JSON
```

`check` 只校验输入。需要写入时，在私有目录准备 JSON 文件，再运行：

```sh
python3 scripts/ledger.py save "$RESEARCH_DISCOVERY_HOME/idea.json"
python3 scripts/ledger.py list 跨度
python3 scripts/ledger.py show bridge-01
python3 scripts/ledger.py history bridge-01
```

- `template lead` 生成最短线索；`template` 给完整字段。新记录 `rev` 为 0，更新前先 `show`，带着看到的版本号提交。每次 `save` 都在 `index.sqlite3` 中追加一个版本。若冲突，重读、合并，不能盲目重试。
- `线索` 只需问题和由来；`待证` 已有可检查的主张；`小试` 已核对原作、值得初试；`扩验` 有初步支持且能独立确认；`暂停` 说明重启条件；`淘汰` 只针对被否定的说法。无需依次经历这些状态。
- `mechanism` 写待核关系，`prediction` 写预期，`rival` 写竞争解释，`test` 写能分开两者的检查，`stop` 写否决条件，`next` 写下一步。`local` 标明个人推断、证据类型、分母与缺口。`扩验` 还需 `probe`、`ablation`、`confirm`，分别说明初步结果、关键区分检查与独立确认设计。
- `public` 是原作证据数组，每条包含 `url`、`where`、`covers`、`delta`，分别对应公开链接、版本与原文位置、已覆盖的主张和未解决的差异。尚无原文时用空数组；不能为了升到小试或扩验而凑链接。

脚本只检验格式、部分缺项、文本重复和版本冲突。它不会查证链接、判断语义等价或证明创新。不要因名字相似就合并两个问题，也不要把台账当成研究准入清单。
