# 验证检查清单

在生产环境部署前，按以下清单逐项验证系统功能。

---

## ✓ 前置检查

- [ ] **Python 版本** ≥ 3.8  
  ```bash
  python --version
  ```

- [ ] **config.toml 语法正确**  
  ```bash
  python -c "
  import tomllib  # 3.11+
  # 或 import tomli
  with open('config.toml', 'rb') as f:
    tomllib.load(f)
  print('✓ config.toml OK')
  "
  ```

- [ ] **所有 MD 文件存在**  
  ```bash
  ls -la learned_commands/{bash,pwsh,python,mcp,plan}.md
  ```

- [ ] **hooks.json 已修改**  
  检查 `<project>/.codex/hooks.json` 包含 4 个 capture_hook.py 条目：
  - SessionStart
  - PostToolUse  
  - UserPromptSubmit
  - Stop

---

## ✓ 功能验证 - Phase 1：实时捕获

**场景**：在 Codex 会话中执行命令，系统实时捕获

### 步骤 1.1：基础捕获（Bash 工具）

在 Codex 中执行：
```bash
rg "test" -t py --no-heading
```

**检查点**：
- [ ] `queue.json` 出现新条目：`bash::rg::-t,--no-heading`
- [ ] `dedup.db` 在 patterns 表中有该条记录
- [ ] 命令再次执行时，queue.json 不变，但 dedup.db 的 count 字段 +1

### 步骤 1.2：PowerShell 命令捕获

在 Codex 中执行：
```bash
Get-Content README.md -Raw
```

或通过 pwsh hook：
```bash
pwsh -Command "Get-Content README.md -Raw"
```

**检查点**：
- [ ] `queue.json` 出现 `pwsh::Get-Content::-Raw`
- [ ] `learned_commands/pwsh.md` 可准备为学习模板（此时不自动写）

### 步骤 1.3：Python 脚本捕获

在 Codex 中执行：
```bash
python -c "import json; print(json.dumps({}))"
```

**检查点**：
- [ ] `queue.json` 出现 `python::inline-c::-c`
- [ ] `queue.json` 出现 `python::script.py` (如果有脚本文件)

### 步骤 1.4：MCP 工具捕获

在 Codex 中执行任何 MCP 调用（如 Obsidian search）：
```bash
# 实际通过 MCP 工具调用，不是 bash 命令
$obsidian search "pattern"
```

**检查点**：
- [ ] `queue.json` 出现 `mcp::tool-name::param1,param2`
- [ ] 参数名正确排序

### 步骤 1.5：技能关键词捕获

在用户提问中包含 `$plan`：
```bash
I need to $plan the refactoring
```

**检查点**：
- [ ] `queue.json` 出现 `plan::$plan::`
- [ ] 其他关键词 `$wiki`、`$note` 等也正常捕获

---

## ✓ 功能验证 - Phase 2：阈值触发与自动生成

**场景**：队列达到阈值（默认 5），Codex 自动生成学习说明

### 步骤 2.1：积累命令到阈值

在同一会话中执行 5 条**不同的新命令**（见 Phase 1）。

例如：
```bash
find . -name "*.py"          # cmd 1
git log --oneline -n 5       # cmd 2
rg "pattern" -C 3            # cmd 3
pwsh -Command "Test-Path ."  # cmd 4
python -c "print(1)"         # cmd 5
```

**检查点**：
- [ ] `queue.json` 积累到 5 条
- [ ] 每条都有唯一的 dedup_key

### 步骤 2.2：用户提问触发自动处理

在队列有 5 条时，发起新的用户提问（任意内容）。

例如：
```
What does this code do?
```

**预期行为**：
- [ ] Codex 检测到 queue.json 有 ≥5 条
- [ ] Codex 注入 additionalContext，告知有 5 条新命令待处理
- [ ] Codex 自动为每条命令生成中文学习说明
- [ ] **生成的内容追加到 `learned_commands/*.md`** 中
- [ ] `queue.json` 被清空为 `[]`

**验证 MD 文件内容**：
检查 `learned_commands/bash.md` 是否出现新条目，格式如下：

```markdown
## find

| 字段 | 值 |
|---|---|
| **去重键** | `bash::find::-name` |
| **首次捕获** | 2026-04-28T10:30:00Z |
| **捕获次数** | 1 |

**语法**
```bash
find . -name "*.py"
```

**参数说明**

| 参数 | 类型 | 示例值 | 作用 |
|---|---|---|---|
| `-name` | pattern | `*.py` | 按文件名匹配 |

**实际捕获示例**
```bash
find . -name "*.py"
```

**学习说明**

find 命令用于在目录树中搜索文件...
（中文解释）
```

**检查点**：
- [ ] 新增的条目数 = 清空前 queue.json 的条目数
- [ ] 每个条目都有完整的格式（表格、语法、参数、实例、说明）
- [ ] 说明内容是中文且有实际意义
- [ ] `queue.json` 被清空

---

## ✓ 功能验证 - Phase 3：去重

**场景**：重复执行同一命令，系统正确去重

### 步骤 3.1：单条去重验证

清空 `queue.json` 和 `dedup.db`：
```bash
rm queue.json dedup.db
```

执行同一命令两次：
```bash
rg "test" -t py
rg "test" -t py
```

**检查点**：
- [ ] 第一次执行后：queue.json 有 1 条，dedup.db 有 1 条记录（count=1）
- [ ] 第二次执行后：queue.json 仍 1 条，dedup.db 同一记录（count=2）
- [ ] 不会重复添加到 queue.json

### 步骤 3.2：批量去重验证

执行 3 条新命令，然后重复各执行一次：

```bash
# 新命令
find . -name "*.txt"
git status
python script.py

# 重复
find . -name "*.txt"
git status  
python script.py
```

**检查点**：
- [ ] queue.json 只有 3 条新命令
- [ ] 不会因重复执行而翻倍增长
- [ ] dedup.db 对应记录的 count 都是 2

---

## ✓ 功能验证 - Phase 4：Stop 阻止（B 策略）

**场景**：会话结束时，如果队列非空且 `block_on_stop=true`，Codex 应强制处理

### 步骤 4.1：配置检查

```bash
grep "block_on_stop" config.toml
# 应输出：block_on_stop = true
```

### 步骤 4.2：Stop 事件触发

1. 清空 queue.json
2. 执行 2-3 条新命令（不足以触发 C 策略，< threshold）
3. 尝试结束会话（Ctrl+C 或 /stop）

**预期行为**：
- [ ] Codex 不立即退出
- [ ] 返回 decision: block 和 systemMessage
- [ ] 要求处理队列中的命令
- [ ] 用户完成处理后，会话才能正常退出

---

## ✓ 功能验证 - Phase 5：历史会话回溯

**场景**：通过 $replay-sessions 技能解析历史会话

### 步骤 5.1：skill 可用性检查

启动新会话，尝试触发：
```bash
$replay-sessions
```

**检查点**：
- [ ] Skill 被识别（不显示 "unknown skill" 错误)
- [ ] Skill 正常执行（如有 JSONL 文件，会开始扫描）

### 步骤 5.2：JSONL 解析验证

验证脚本能正确识别会话文件：

```bash
python replay_sessions.py "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.codex\sessions" --dry-run
```

**预期输出**：
```
发现 N 个会话文件，开始解析...
  [session_xxx.jsonl] M 个事件
    [新] bash::git::-oneline
    [新] mcp::search-contents::limit,query
    ...
解析完成：
  总事件数：M
  新命令模式：K
```

**检查点**：
- [ ] 成功扫描 JSONL 文件
- [ ] 识别 tool_call 和 mcp_tool_call_end 事件
- [ ] 计算出合理数量的新模式

### 步骤 5.3：队列写入验证

不使用 `--dry-run` 运行脚本：
```bash
python replay_sessions.py "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.codex\sessions"
```

**检查点**：
- [ ] queue.json 被填充新的历史命令
- [ ] dedup.db 中新增对应记录
- [ ] 重复运行脚本，相同的历史命令不会重复入队

---

## ✓ 功能验证 - Phase 6：配置灵活性

**场景**：验证 config.toml 参数正确生效

### 步骤 6.1：修改阈值

编辑 config.toml：
```toml
auto_explain_threshold = 2
```

重启会话，执行 2 条新命令，下次提问时自动处理应在 2 条时触发。

**检查点**：
- [ ] 阈值改为 2 后，执行 2 条新命令即可触发
- [ ] 改为 10 后，需要 10 条才触发

### 步骤 6.2：禁用 Stop 阻止

编辑 config.toml：
```toml
block_on_stop = false
```

执行几条新命令后尝试结束会话。

**检查点**：
- [ ] 即使队列非空，会话也能正常结束（不被 block）
- [ ] queue.json 保留待处理命令（供下次处理）

### 步骤 6.3：工具过滤

编辑 config.toml：
```toml
[capture.filters]
only_tools = ["Bash", "mcp__"]
```

重启会话，执行各类命令。

**检查点**：
- [ ] 只 Bash 和 MCP 工具的命令被捕获
- [ ] 其他类型（如直接 Python 脚本）被忽略

---

## ✓ 数据完整性检查

### SQLite 数据库

```bash
# 检查表结构
sqlite3 dedup.db ".schema patterns"

# 应输出：
# CREATE TABLE IF NOT EXISTS patterns (
#   dedup_key  TEXT PRIMARY KEY,
#   tool_type  TEXT NOT NULL,
#   cmd_name   TEXT NOT NULL,
#   flags      TEXT,
#   first_seen TEXT NOT NULL,
#   count      INTEGER DEFAULT 1,
#   md_file    TEXT NOT NULL
# );
```

**验证**：
- [ ] 所有字段存在
- [ ] dedup_key 为 PRIMARY KEY
- [ ] first_seen 为 ISO 格式时间戳
- [ ] count 能正确累加

### queue.json 格式

```bash
cat queue.json
```

应输出类似：
```json
[
  {
    "tool_type": "bash",
    "cmd_name": "rg",
    "flags": "-t",
    "dedup_key": "bash::rg::-t",
    "first_seen": "2026-04-28T10:30:00Z",
    "md_file": "bash.md",
    "raw_tool_name": "Bash",
    "raw_input": {"command": "rg ..."}
  }
]
```

**检查点**：
- [ ] 所有必需字段存在
- [ ] dedup_key 格式正确：`<type>::<cmd>::<flags>`
- [ ] first_seen 是有效的 ISO 时间戳
- [ ] raw_input 保留原始命令用于生成说明

### Markdown 文件

```bash
head -20 learned_commands/bash.md
```

应包含：
- [ ] 文件头：`# Bash 命令学习`
- [ ] 说明行：去重键格式说明
- [ ] 至少一个二级标题 `## <command>`
- [ ] 完整的表格、语法块、参数表、实例

---

## ✓ 边界情况测试

### 情况 1：特殊字符在命令中

```bash
rg 'pattern"with"quotes' -t py
```

**检查点**：
- [ ] 命令被正确解析（不因引号而中断）
- [ ] 去重键计算正确

### 情况 2：很长的参数列表

```bash
find . -name "*.py" -type f -not -path "*/\.*" -printf "%p\n"
```

**检查点**：
- [ ] 所有参数都被提取和排序
- [ ] dedup_key 长度合理（不超过 SQLite TEXT 限制）

### 情况 3：多行 PowerShell 命令

```bash
pwsh -Command "
  Get-ChildItem -Path . -Filter *.py |
  Select-Object -Property Name, Length
"
```

**检查点**：
- [ ] 命令被识别为 PowerShell
- [ ] 去重键只基于真正的命令部分，不包括引号或换行

---

## ✓ 性能和可靠性

### 响应时间

- [ ] hook 执行时间 < 100ms（不感知延迟）
- [ ] 100+ 条队列时仍能快速响应

### 数据持久性

- [ ] 清空会话后，queue.json 和 dedup.db 保留
- [ ] 可在下次会话中继续处理

### 并发安全性

- [ ] 同时执行多条命令时，queue.json 和 dedup.db 无损坏
- [ ] SQLite 的 ACID 特性保证数据一致性

---

## ✓ 最终检查清单

部署前确保所有项目都打勾：

- [ ] Phase 1：所有命令类型（Bash/PowerShell/Python/MCP/技能关键词）都能正常捕获
- [ ] Phase 2：达到阈值后 Codex 自动生成并写入学习说明
- [ ] Phase 3：去重系统正确运作，不产生重复记录
- [ ] Phase 4：Stop 事件能正确阻止退出并强制处理队列
- [ ] Phase 5：历史会话解析能正确提取命令
- [ ] Phase 6：config.toml 参数生效
- [ ] 所有 MD 文件格式正确
- [ ] 数据库和队列文件完整
- [ ] 边界情况处理正确
- [ ] 性能和可靠性满足要求

---

## 问题报告

如果验证中发现问题，请记录：

**问题描述**：  
**复现步骤**：  
**预期行为**：  
**实际行为**：  
**环境信息**：
- Python 版本：
- Codex 版本：
- 操作系统：

---

**验证完成日期**：  
**验证人**：  
**验证结果**：✓ 通过 / ✗ 失败 (原因：)

