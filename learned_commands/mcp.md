# MCP 工具调用学习

> 由 `codex_invoke_hooker` 自动捕获。每条目代表一个唯一工具+参数模式。
> 去重键格式：`mcp::<工具ID>::<排序后参数键集>`
> 学习说明由 codex 自动生成。

---

<!-- 以下为示例条目，实际内容由 codex 自动追加 -->

## obsidian-mcp-search-contents

| 字段 | 值 |
|---|---|
| **去重键** | `mcp::obsidian-mcp-search-contents::query` |
| **首次捕获** | 示例 |
| **捕获次数** | 1 |

**MCP 工具 ID**：`mcp__delphi-ast__obsidian-mcp-search-contents`

**参数说明**

| 参数 | 类型 | 必需 | 示例值 | 作用 |
|---|---|---|---|---|
| `query` | string | 是 | `"Get-Content"` | 模糊全文搜索关键词 |
| `limit` | int | 否 | `5` | 限制返回结果数量 |

**实际捕获示例**
```jsonc
{ "query": "PowerShell Get-Content" }
{ "query": "agent command patterns", "limit": 5 }
```

**学习说明**

该工具对 Obsidian vault 做模糊全文搜索，返回内容匹配的文件列表。
codex 在新建笔记前先调用它检查是否已有相关条目，避免重复记录。
只需确认某内容是否存在时用 `limit: 1`；需要候选列表时用 `limit: 5~10`。
