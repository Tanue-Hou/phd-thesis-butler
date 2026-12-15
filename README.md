# PTB Knowledge · 俄语学术写作检索

**v5.5.0 · 本地运行 · Python 3.10+ · 无第三方依赖**

为智能体提供俄语论文句型、搭配、章节衔接和论证方法。可用于核对作者已有草稿。这个版本只提供本地 Skill，已经移除旧网站和 MCP 服务端代码。

## 两分钟试用

下载仓库，解压后在根目录运行

```sh
python -X utf8 scripts/search.py --kind phrase --query "с учетом"
python -X utf8 scripts/search.py --kind template --query "研究目的"
python -X utf8 scripts/search.py --summary
```

第一条返回 **с учётом различий между группами**，并说明属格和工具格的使用。输出为 JSON。每次默认返回三条，使用 `--offset` 翻页。

## 安装到智能体

把含有 `SKILL.md` 和 `scripts` 的整个目录命名为 `ptb-knowledge`，放到客户端的技能目录。Codex 可使用 `~/.codex/skills/ptb-knowledge/`。重新载入技能后试试下面的指令。

> 使用 $ptb-knowledge，找一个限定实验结果适用范围的俄语表达，并解释它的使用条件。

## 示例与本地库

公开包包含 19 个原创教学示例，覆盖九类查询。默认输出 `mode=demo`。示例没有真实论文出处，不能作为文献证据。公开包不含私有论文、原句库或访问凭证。

已有兼容的私有索引时，通过 `--db /path/to/ptb.sqlite` 或环境变量 `PTB_KNOWLEDGE_DB` 指定文件。脚本只读打开索引，输出 `mode=local`。检索本身不访问网络。模型客户端如何处理返回结果取决于其隐私设置。

详见 [技能指令](SKILL.md)。历史版本保留在 Git 提交记录中。
