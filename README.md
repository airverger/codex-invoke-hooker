# Codex 命令学习捕获系统

> 通过 oh-my-codex hook 机制自动捕获 codex 调用工具的命令，去重后以 Markdown 格式记录，由 codex 自身自动生成学习说明。

## 系统设计

### 三层架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Codex 会话运行时                          │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────────┐       ┌──────────────┐                │
│  │  SessionStart   │       │  PostToolUse │  UserPromit     │
│  │  Hook 触发      │       │  Hook 捕获   │  Stop Hook      │
│  └────────┬────────┘       └──────┬───────┘                │
│           │                       │                          │
│           │     capture_hook.py   │                          │
│           │  ┌──────────────────┐ │                          │
│           └──┤检查队列大小      │ │                          │
│              │触发 additionalCtx│ │                          │
│              │或 systemMessage  │ │                          │
│              └──────────────────┘ │                          │
│                                   │                          │
│                    ┌──────────────┼────┐                    │
│                    │              │    │                    │
│                  新命令模式        │    │                    │
│                    ↓              │    │                    │
│            ┌─────────────────┐   │    │                    │
│            │  queue.json     │   │    │                    │
│            │  dedup.db       │   │    │                    │
│            └────────┬────────┘   │    │                    │
│                     │            │    │                    │
│      ┌──────────────┼────────────┴────┤                    │
│      │             阈值触发            │                    │
│      ↓             或 Stop 阻止        │                    │
│  additionalContext / systemMessage    │                    │
│      ↓                                 │                    │
│  Codex 自动处理：                      │                    │
│  1. 读 queue.json                     │                    │
│  2. 为每条命令生成学习说明            │                    │
│  3. 追加写入 learned_commands/*.md    │                    │
│  4. 清空 queue.json                   │                    │
│                                       │                    │
└───────────────────────────────────────┴────────────────────┘

历史会话（独立处理）
├─ JSONL 会话日志
└─ $replay-sessions skill
   ├─ replay_sessions.py 解析历史会话
   ├─ 提取所有 MCP/Bash/Python 调用
   ├─ 新模式写入 queue.json
   └─ codex 自动生成学习说明
```

## 工作流程

### 第1次会话：实时捕获
1. 用户运行 codex 会话
2. Hook 在 PostToolUse 时捕获命令
3. capture_hook.py 解析并去重
4. 新命令写入 `queue.json` + `dedup.db`
5. 达到阈值（默认 5 条）或 Stop 时，codex 自动生成学习说明

### 第2次会话：历史回溯
1. SessionStart 时，capture_hook 检查 queue.json 是否有待处理
2. 若有，提示用户"有 N 条新命令，可运行 $replay-sessions"
3. 用户触发 `$replay-sessions`（或者不触发，等待自动批处理）
4. 历史 JSONL 被解析，新模式进队列
5. 阈值触发时，codex 生成学习说明

## 目录结构

```
codex_invoke_hooker/
├── config.toml                      # 可配置参数
├── capture_hook.py                  # 主 hook 脚本（PostToolUse/UserPromptSubmit/Stop/SessionStart）
├── replay_sessions.py               # 历史会话解析脚本
├── dedup.db                         # SQLite 去重数据库（运行时生成）
├── queue.json                       # 待处理命令队列（运行时生成）
├── learned_commands/                # 学习文档目录
│   ├── pwsh.md                      # PowerShell 命令
│   ├── bash.md                      # Bash/Shell 命令
│   ├── python.md                    # Python 脚本调用
│   ├── mcp.md                       # MCP 工具调用
│   └── plan.md                      # Plan/Skill 关键词
└── README.md                        # 本文件

codex_invoke_hooker_test/
└── .codex/
    ├── hooks.json                   # Hook 挂载配置（已修改）
    ├── config.toml                  # 项目配置
    └── skills/
        └── replay-sessions/
            └── SKILL.md             # 历史解析 skill 定义
```

## 配置参数（config.toml）

```toml
[capture]
# C策略：阈值触发（UserPromptSubmit 时）
auto_explain_threshold = 5

# B策略：Stop 时是否阻止关闭，强制处理队列
block_on_stop = true

# 学习文档输出目录
output_dir = "D:\\code\\manager_angent\\codex_invoke_hooker\\learned_commands"

# 待处理队列文件
queue_file = "D:\\code\\manager_angent\\codex_invoke_hooker\\queue.json"

# 去重数据库
dedup_db = "D:\\code\\manager_angent\\codex_invoke_hooker\\dedup.db"

[capture.filters]
# 忽略这些 tool_name（不捕获）
ignore_tools = []

# 只捕获这些 tool_name（空列表表示全部）
only_tools = []
```

## 去重键格式

```
<tool_type>::<command_name>::<sorted_flag_set>
```

**示例：**
- `bash::rg::-l,-t` — Bash 工具 rg，参数 -l 和 -t
- `pwsh::Get-Content::-Path,-Raw` — PowerShell 命令，参数 -Path 和 -Raw
- `python::inline-c::-c` — Python 内联执行（-c 标志）
- `mcp::obsidian-mcp-search-contents::limit,query` — MCP 工具，参数 limit 和 query
- `plan::$plan` — $plan 技能关键词

## 使用方式

### 方式 A：自动（推荐）

无需用户操作。系统自动：
1. PostToolUse 时实时捕获
2. UserPromptSubmit 时检查阈值，达到后自动注入 additionalContext
3. codex 自动生成学习说明并写入 MD

### 方式 B：手动触发历史解析

在新会话中运行：
```
$replay-sessions
```

脚本将：
1. 扫描最近会话的 JSONL 文件
2. 提取所有工具调用命令
3. 去重后写入队列
4. codex 自动生成学习说明

### 方式 C：命令行直接解析

```bash
python "D:\code\manager_angent\codex_invoke_hooker\replay_sessions.py" <会话目录> [--dry-run]
```

**示例：**
```bash
# 解析并写入数据库
python replay_sessions.py "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.codex\sessions"

# 只打印，不修改数据库（测试）
python replay_sessions.py "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.codex\sessions" --dry-run
```

## MD 文件格式

学习文档按如下格式组织：

```markdown
# <工具类型> 命令学习

> 由 `codex_invoke_hooker` 自动捕获。去重键格式：`<tool_type>::<cmd>::<flags>`

---

## <命令名>

| 字段 | 值 |
|---|---|
| **去重键** | `<dedup_key>` |
| **首次捕获** | <ISO时间> |
| **捕获次数** | <数字> |

**语法**
```<语言>
<命令语法>
```

**参数说明**

| 参数 | 类型 | 示例值 | 作用 |
|---|---|---|---|
| ... | ... | ... | ... |

**实际捕获示例**
```<语言>
<实际命令>
```

**学习说明**

<中文解释：参数用途、使用场景、注意事项>
```

## 数据库结构

SQLite `dedup.db`：

```sql
CREATE TABLE patterns (
  dedup_key  TEXT PRIMARY KEY,
  tool_type  TEXT NOT NULL,         -- pwsh/bash/python/mcp/plan
  cmd_name   TEXT NOT NULL,         -- 命令名或工具 ID
  flags      TEXT,                  -- 参数名列表（排序后逗号拼接）
  first_seen TEXT NOT NULL,         -- ISO 时间戳
  count      INTEGER DEFAULT 1,     -- 捕获次数
  md_file    TEXT NOT NULL          -- learned_commands/<file>.md
);
```

## 关键概念

### Hook 事件

| 事件 | 触发时机 | 处理逻辑 |
|---|---|---|
| `SessionStart` | 会话启动 | 检查队列，若非空则提示用户 |
| `PostToolUse` | 工具执行后 | 捕获命令，写入队列和去重库 |
| `UserPromptSubmit` | 用户提问前 | 检查队列大小，达阈值时注入 additionalContext |
| `Stop` | 会话结束前 | 队列非空时 block，注入 systemMessage 强制处理 |

### 触发策略（B+C，C为主）

**C策略（阈值触发）**：队列达到 `auto_explain_threshold` 条时，在下一个 UserPromptSubmit 注入 additionalContext，codex 自动处理。

**B策略（Stop兜底）**：会话结束时如果队列非空，返回 `decision: block` + `systemMessage` 强制 codex 先处理再结束。

## 捕获规则

### 命令类型识别

**Bash 工具**：
- `rg`, `find`, `git` 等 → tool_type: `bash`
- `pwsh -Command "..."` → 识别为 PowerShell，tool_type: `pwsh`
- `python -c "..."` → tool_type: `python`，cmd_name: `inline-c`
- `python script.py` → tool_type: `python`，cmd_name: 脚本名

**MCP 工具**：
- tool_name: `mcp__<server>__<tool>` → mcp 工具
- 参数名作为 flags

**技能关键词**（从 UserPromptSubmit 提取）：
- `$plan`, `$wiki`, `$note`, `$team`, `$ralph` 等

### 参数提取

```
命令 "Get-Content -Path .\\README.md -Raw"
↓
flags = "-Path,-Raw"（排序后）
dedup_key = "pwsh::Get-Content::-Path,-Raw"
```

## 故障排查

### 队列文件为空但没有生成学习说明
- 检查 `dedup.db` 是否存在且数据正确
- 验证 codex 是否真的收到了 additionalContext（查看会话日志）
- 确保 `learned_commands/` 目录存在且有写权限

### 重复命令被重复记录
- 去重键计算可能有偏差
- 检查 `dedup.db` 中是否已有该键
- 手动清空数据库重新开始：`rm dedup.db queue.json`

### 某些命令没被捕获
- 检查 `config.toml` 的 `ignore_tools` 和 `only_tools` 过滤
- 验证命令格式是否符合预期（Bash tool 必须有 command 字段）
- 查看 capture_hook.py 日志输出

## 扩展建议

1. **集成到 wiki 系统**：用 `$wiki` 自动记录命令到项目知识库
2. **命令搜索**：在学习文档基础上建索引，快速查找已学过的命令
3. **命令推荐**：基于历史使用频率和相似性推荐相关命令
4. **批量生成说明**：用后台脚本给历史未记录的命令批量生成说明

## 文件清单

| 文件 | 说明 | 状态 |
|---|---|---|
| `config.toml` | 配置参数 | ✅ 完成 |
| `capture_hook.py` | 主 hook 脚本 | ✅ 完成 |
| `replay_sessions.py` | 历史解析脚本 | ✅ 完成 |
| `learned_commands/*.md` | 5 个学习文档 | ✅ 完成 |
| `.codex/hooks.json` | Hook 配置 | ✅ 已修改 |
| `.codex/skills/replay-sessions/SKILL.md` | Skill 定义 | ✅ 完成 |
| 本文档 | README | ✅ 完成 |

## 下一步

- [ ] 在实际 codex 环境中测试端到端流程
- [ ] 验证 SessionStart/PostToolUse/UserPromptSubmit/Stop 所有事件的触发
- [ ] 验证 additionalContext 和 systemMessage 的注入效果
- [ ] 测试 `$replay-sessions` skill 的工作流
- [ ] 验证学习说明的自动生成和 MD 写入
- [ ] 部署到 Delphi ProjectBrower 项目（或其他目标项目）

---

**系统架构设计完成日期**：2026-04-28
**上次更新**：2026-04-28
