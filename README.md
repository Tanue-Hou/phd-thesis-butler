# PTB Knowledge · 俄语学术写作知识库

**v5.5.1 · 完整索引随包提供 · Windows / macOS / Linux · Python 3.10+**

下载 [完整 Skill 压缩包](https://github.com/Tanue-Hou/phd-thesis-butler/archive/refs/heads/main.zip)，解压并将目录改名为 `ptb-knowledge`。把整个目录放入智能体的技能目录。Codex 使用 `~/.codex/skills/ptb-knowledge/`。在新会话中加载技能，旧版用户请同时更新脚本与数据库。

> 使用 $ptb-knowledge，帮我找三个俄语论文中限定实验结论适用范围的表达，说明它们的语法要求和证据边界。

## 本机试用

进入解压目录后运行（macOS 可用 `python3`，Windows 可用 `py -3`）。

```sh
python -X utf8 scripts/search.py --summary
python -X utf8 scripts/search.py --kind phrase --query "с учетом"
python -X utf8 scripts/search.py --kind template --query "研究目的"
python -X utf8 scripts/search.py --kind frame --query "方法选择" --limit 3
```

返回 JSON，默认 `mode=bundled`。脚本校验随包索引后只读检索。无需 API、第三方 Python 包、服务器或原电脑。没有内存反序列化支持时会使用临时目录。可以用 `--db` 或 `PTB_KNOWLEDGE_DB` 指向自己的兼容索引。客户端模型本身是否联网取决于客户端设置。

## 数据口径

本版共 63,653 条来源记录。记录可能来自多处，默认查询会合并相同表达并过滤超出普通写作范围的内容。

| 内容 | 记录数 |
|---|---:|
| 句式模板（13,247 种不同文本） | 37,386 |
| 精读原句（6,966 种不同文本） | 6,988 |
| 历史语料摘录 | 17,011 |
| 短搭配 | 1,055 |
| 句间展开 | 875 |
| 跨章承接 | 86 |
| 篇章结构 | 26 |
| 方法与变体 | 70 |
| 场景检索词 | 49 |
| 待审候选，仅限单独审计 | 107 |

用 `--id` 和 `--detail` 查看命中记录的出处和使用条件。来源编号、页码、原段锚及审核标识供回查。包中没有论文 PDF、个人目录、服务器代码或完整审稿档案。场景词不能充当专业词典，逐句审核也不能替代整篇验收。引用时请核对原始文献。详见 [技能指令](SKILL.md)。
