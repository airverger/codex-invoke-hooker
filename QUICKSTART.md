# 快速开始指南

> 30 秒了解系统 | 5 分钟完成部署 | 10 分钟验证功能

---

## 30 秒了解

这是一个自动化的 Codex **命令学习系统**：

1. **捕获**：Codex 执行命令时，系统自动记录
2. **去重**：同一命令模式不重复记录
3. **生成**：达到数量阈值时，Codex 自动生成中文学习说明
4. **保存**：学习说明自动写入 Markdown 文档

**示例**：
```
执行命令: rg "pattern" -t py
↓
系统捕获: bash::rg::-t
↓
积累到 5 条后用户提问
↓
Codex 自动生成学习说明并写入 bash.md
```

---

## 快速部署（方式 A - 测试）

在现有的测试项目 `codex_invoke_hooker_test` 中验证：

```bash
# 1. 启动会话
cd D:\code\manager_angent\codex_invoke_hooker_test
codex

# 2. 执行几条命令
rg "test" -t py
Get-Content README.md
python -c "print(1)"

# 3. 检查（在代码编辑器中）
cat D:\code\manager_angent\codex_invoke_hooker\queue.json

# 4. 继续执行到达 5 条，下次提问时自动生成
cat D:\code\manager_angent\codex_invoke_hooker\learned_commands\bash.md
```

---

## 快速部署（方式 B - 生产）

如果要部署到实际项目（如 ProjectBrower）：

### Step 1：复制系统文件（1 分钟）

```bash
cp -r "D:\code\manager_angent\codex_invoke_hooker" "C:\tools\"
```

### Step 2：修改项目配置（2 分钟）

编辑 `<你的项目>\.codex\hooks.json`，在以下 4 个地方追加：

```json
{
  "type": "command",
  "command": "python \"C:\\tools\\codex_invoke_hooker\\capture_hook.py\""
}
```

追加位置：
- `hooks.SessionStart[].hooks[]` 中追加
- `hooks.PostToolUse[].hooks[]` 中追加  
- `hooks.UserPromptSubmit[].hooks[]` 中追加
- `hooks.Stop[].hooks[]` 中追加

### Step 3：重启会话（1 分钟）

关闭并重新启动 Codex 会话。

### Step 4：验证（1 分钟）

执行命令，检查是否有 `queue.json` 生成：

```bash
ls "C:\tools\codex_invoke_hooker\queue.json"
cat "C:\tools\codex_invoke_hooker\queue.json"
```

完成！

---

## 常见操作

### 查看已捕获的命令

```bash
cat D:\code\manager_angent\codex_invoke_hooker\queue.json
```

输出例子：
```json
[
  {"dedup_key": "bash::rg::-t", "cmd_name": "rg", ...},
  {"dedup_key": "pwsh::Get-Content::-Raw", "cmd_name": "Get-Content", ...}
]
```

### 查看数据库记录

```bash
sqlite3 D:\code\manager_angent\codex_invoke_hooker\dedup.db \
  "SELECT dedup_key, count FROM patterns LIMIT 10"
```

### 查看生成的学习说明

```bash
cat D:\code\manager_angent\codex_invoke_hooker\learned_commands\bash.md
```

### 清空队列（完成处理后）

```bash
echo "[]" > D:\code\manager_angent\codex_invoke_hooker\queue.json
```

### 调整阈值（更敏感）

编辑 `config.toml`：
```toml
auto_explain_threshold = 2  # 改为 2 条即触发
```

---

## 预期行为

### 第一次执行命令后
- ✓ `queue.json` 出现新条目
- ✓ `dedup.db` 增加新记录

### 第二次执行相同命令
- ✓ `queue.json` 不变（去重）
- ✓ `dedup.db` 的 `count` 字段 +1

### 队列达到阈值（默认 5）后
- ✓ 下次用户提问时，Codex 自动处理
- ✓ `learned_commands/*.md` 追加新条目
- ✓ `queue.json` 被清空

### 会话结束前（如果队列非空）
- ✓ Codex 要求先处理队列
- ✓ 处理完后才能退出

---

## 故障排查 - 3 步解决

### 问题：Hook 没有被触发（queue.json 始终为空）

```bash
# Step 1：检查 Python
python --version  # 应该 ≥ 3.8

# Step 2：检查 hooks.json 是否真的修改了
grep "capture_hook.py" <project>\.codex\hooks.json

# Step 3：重启 Codex
# (关闭 Codex，重新打开)
```

### 问题：命令被重复记录（同一条出现多次）

```bash
# 清空旧数据
rm D:\code\manager_angent\codex_invoke_hooker\queue.json
rm D:\code\manager_angent\codex_invoke_hooker\dedup.db

# 重新开始
```

### 问题：Codex 没有自动生成说明

```bash
# 确保 learned_commands 目录存在
ls D:\code\manager_angent\codex_invoke_hooker\learned_commands

# 查看 Codex 是否真的收到了指令
# (检查 Codex 的会话日志)
```

更多故障排查：参考 [DEPLOYMENT.md](DEPLOYMENT.md)

---

## 关键概念快速参考

| 术语 | 说明 | 例子 |
|---|---|---|
| **dedup_key** | 去重键，唯一标识一个命令模式 | `bash::rg::-t` |
| **queue.json** | 待处理的新命令队列 | `[{...}, {...}]` |
| **dedup.db** | SQLite 数据库，存储所有见过的命令 | patterns 表 |
| **阈值** | 触发自动生成的命令数 | 默认 5 条 |
| **C 策略** | 用户提问时检查，触发生成 | 主要机制 |
| **B 策略** | 会话结束时检查，强制处理 | 备份机制 |

---

## 配置文件快速参考

### 路径

```toml
output_dir = "D:\\code\\manager_angent\\codex_invoke_hooker\\learned_commands"
queue_file = "D:\\code\\manager_angent\\codex_invoke_hooker\\queue.json"
dedup_db = "D:\\code\\manager_angent\\codex_invoke_hooker\\dedup.db"
```

### 参数

```toml
auto_explain_threshold = 5      # 阈值（越小越敏感）
block_on_stop = true            # 会话结束时是否强制处理
```

### 过滤

```toml
[capture.filters]
only_tools = []                 # 空表示捕获所有工具
ignore_tools = []               # 忽略的工具列表
```

---

## 重要文件位置

| 路径 | 用途 |
|---|---|
| `D:\code\manager_angent\codex_invoke_hooker\` | 主系统目录 |
| `D:\code\manager_angent\codex_invoke_hooker\config.toml` | 配置文件 |
| `D:\code\manager_angent\codex_invoke_hooker\queue.json` | 待处理队列 |
| `D:\code\manager_angent\codex_invoke_hooker\dedup.db` | 数据库 |
| `D:\code\manager_angent\codex_invoke_hooker\learned_commands\` | MD 文档 |

---

## 下一步阅读

需要更详细的信息？

| 需求 | 文档 |
|---|---|
| 系统如何工作 | [README.md](README.md) |
| 如何部署 | [DEPLOYMENT.md](DEPLOYMENT.md) |
| 如何验证 | [VERIFICATION.md](VERIFICATION.md) |
| 完整总结 | [SUMMARY.md](SUMMARY.md) |

---

## 一句话总结

**系统自动捕获 Codex 命令，去重后自动生成中文学习说明，零操作、零成本。**

**开始体验**：在 `codex_invoke_hooker_test` 中启动 Codex，执行几条命令，等待自动生成！

