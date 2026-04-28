# 部署指南 - Codex 命令学习捕获系统

## 快速开始

### 方式 A：在 codex_invoke_hooker_test 项目中测试（推荐）

该项目已预装 oh-my-codex 并配置了 hook。可在此直接进行功能验证。

```bash
# 1. 启动 Codex 会话
codex

# 2. 执行一些命令（如下）
rg "pattern" -t py
Get-Content README.md -Raw
python -c "import json; print(json.dumps({}))"

# 3. 达到阈值（默认 5 条新命令）时，codex 会自动在回复后写入学习说明
# 查看结果：
cat learned_commands/bash.md
cat learned_commands/python.md
cat learned_commands/pwsh.md
```

**预期结果：**
- `queue.json` 存储待处理命令（达到阈值后清空）
- `dedup.db` 记录所有捕获过的命令模式
- `learned_commands/*.md` 自动追加新的学习条目

---

### 方式 B：部署到目标项目（ProjectBrower）

#### 前置条件
1. 目标项目已配置 Codex：`.codex/hooks.json` 存在
2. Python 3.8+ 可用
3. 有读权限访问历史会话文件（`.codex/sessions/`）

#### 部署步骤

**Step 1：复制系统文件**

将 `codex_invoke_hooker/` 目录复制到目标项目外的某个位置（建议：`C:\tools\codex_invoke_hooker\`）：

```bash
cp -r "D:\code\manager_angent\codex_invoke_hooker" "C:\tools\codex_invoke_hooker"
```

**Step 2：修改目标项目的 hooks.json**

编辑 `<ProjectBrower>\.codex\hooks.json`，在以下四个事件中追加 hook：

```json
{
  "hooks": {
    "SessionStart": [
      { /* 现有 oh-my-codex hook... */ },
      {
        "type": "command",
        "command": "python \"C:\\tools\\codex_invoke_hooker\\capture_hook.py\""
      }
    ],
    "PostToolUse": [
      { /* 现有 hook... */ },
      {
        "type": "command",
        "command": "python \"C:\\tools\\codex_invoke_hooker\\capture_hook.py\""
      }
    ],
    "UserPromptSubmit": [
      { /* 现有 hook... */ },
      {
        "type": "command",
        "command": "python \"C:\\tools\\codex_invoke_hooker\\capture_hook.py\""
      }
    ],
    "Stop": [
      {
        "hooks": [
          { /* 现有 hook... */ },
          {
            "type": "command",
            "command": "python \"C:\\tools\\codex_invoke_hooker\\capture_hook.py\"",
            "timeout": 30
          }
        ]
      }
    ]
  }
}
```

**Step 3：配置目标路径**

编辑 `C:\tools\codex_invoke_hooker\config.toml`，更新输出和队列文件路径：

```toml
[capture]
auto_explain_threshold = 5
block_on_stop = true

# 学习文档输出到目标项目（或任意位置）
output_dir = "C:\\tools\\codex_invoke_hooker\\learned_commands"

# 队列和数据库文件（建议使用共享位置）
queue_file = "C:\\tools\\codex_invoke_hooker\\queue.json"
dedup_db = "C:\\tools\\codex_invoke_hooker\\dedup.db"

[capture.filters]
ignore_tools = []
only_tools = []
```

**Step 4：添加 replay-sessions Skill**

如果目标项目中没有 `$replay-sessions` skill，复制：

```bash
cp "D:\code\manager_angent\codex_invoke_hooker_test\.codex\skills\replay-sessions\SKILL.md" \
   "<ProjectBrower>\.codex\skills\replay-sessions\SKILL.md"
```

然后在 SKILL.md 中修改路径为目标位置。

---

## 功能验证

### 验证 1：实时命令捕获

1. 启动 Codex 会话
2. 执行命令：
   ```bash
   rg "import" -t py     # 新命令 1
   Get-Content . -Raw    # 新命令 2（PowerShell）
   python -c "print(1)"  # 新命令 3
   ```
3. 检查 `queue.json` 是否有 3 条新记录
4. 检查 `dedup.db` 是否有对应的 patterns 表项

**预期结果：**
```json
[
  {
    "tool_type": "bash",
    "cmd_name": "rg",
    "dedup_key": "bash::rg::-t",
    "first_seen": "2026-04-28T...",
    "md_file": "bash.md"
  },
  // ... 更多条目
]
```

### 验证 2：阈值触发与自动生成

1. 连续执行 5+ 条**新的**不同命令
2. 每执行一条，检查 `queue.json` 大小
3. 当达到 5 条时，下次用户提问时，Codex 应**自动**：
   - 生成学习说明
   - 写入 `learned_commands/*.md`
   - 清空 `queue.json`

**预期流程：**
```
执行命令 1-4 → queue.json 有 4 条
执行命令 5   → queue.json 有 5 条
用户提问     → codex 检测阈值，注入 additionalContext
codex 自动处理 → 写入 MD，清空队列
```

### 验证 3：去重

1. 执行命令：`rg "pattern" -t py`
2. 再次执行同一命令
3. 检查 `queue.json`：该命令应只出现 1 次
4. 检查 `dedup.db`：该去重键的 count 应为 2

**预期结果：**
- 第一次：写入 queue.json，count=1
- 第二次：跳过 queue.json，count=2

### 验证 4：Stop 阻止（B 策略）

1. `config.toml` 中确保 `block_on_stop = true`
2. 启动会话，执行 2-3 条新命令（不足以触发 C 策略）
3. 尝试结束会话（Ctrl+C 或正常退出）

**预期结果：**
- 会话不立即结束
- Codex 返回 systemMessage，要求处理 queue.json
- 处理完后会话才能结束

### 验证 5：历史会话回溯

**前置条件：** `queue.json` 中有待处理的命令

```bash
# 方式 1：手动触发 skill
$replay-sessions

# 方式 2：CommandLine 直接解析
python "C:\tools\codex_invoke_hooker\replay_sessions.py" \
  "C:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.codex\sessions"
```

**预期结果：**
- 扫描最近的 JSONL 会话文件
- 提取所有工具调用
- 去重后追加到 queue.json
- 达到阈值时自动生成学习说明

---

## 故障排查

### 问题 1：Hook 没有被触发

**症状：**
- 执行命令但 queue.json 一直为空

**排查步骤：**
1. 检查 hooks.json 语法：`json -l <.codex/hooks.json>`
2. 验证 Python 路径正确：`which python` 或 `python --version`
3. 检查 capture_hook.py 是否有语法错误：`python -m py_compile capture_hook.py`

**解决方案：**
- 确保命令完整性和路径正确
- 重启 Codex 会话使新 hooks.json 生效

### 问题 2：命令被重复记录

**症状：**
- 相同命令出现多次在 queue.json

**原因：**
- 去重键计算逻辑偏差（参数顺序/格式不一致）

**解决方案：**
```bash
# 清除旧的去重数据
rm dedup.db queue.json
# 重新开始捕获
```

### 问题 3：Codex 没有自动写入 MD

**症状：**
- queue.json 有待处理命令，但 MD 文件没有更新

**排查步骤：**
1. 确认 `auto_explain_threshold` 正确：`grep threshold config.toml`
2. 检查 `learned_commands/` 目录是否存在且可写
3. 验证 Codex 是否收到 additionalContext（查看会话日志）

**解决方案：**
- 确保 learned_commands/*.md 文件存在（见下）
- 手动清空队列后重新积累命令
- 增加日志输出辅助调试

### 问题 4：Python 模块导入错误

**症状：**
- `ModuleNotFoundError: No module named 'tomllib'` 或 `tomli`

**解决方案：**
```bash
# Python 3.11+：自带 tomllib（无需安装）
# Python 3.10 及以下：安装 tomli
pip install tomli
```

---

## 手动初始化

如果自动初始化失败，可手动创建初始文件：

**1. 创建 MD 模板文件**

```bash
mkdir -p learned_commands

# 创建空模板
cat > learned_commands/bash.md << 'EOF'
# Bash 命令学习

> 由 `codex_invoke_hooker` 自动捕获。去重键格式：`bash::<cmd>::<flags>`

---
EOF

cat > learned_commands/pwsh.md << 'EOF'
# PowerShell 命令学习

> 由 `codex_invoke_hooker` 自动捕获。去重键格式：`pwsh::<cmd>::<flags>`

---
EOF

cat > learned_commands/python.md << 'EOF'
# Python 脚本学习

> 由 `codex_invoke_hooker` 自动捕获。去重键格式：`python::<script>::<flags>`

---
EOF

cat > learned_commands/mcp.md << 'EOF'
# MCP 工具调用学习

> 由 `codex_invoke_hooker` 自动捕获。去重键格式：`mcp::<tool>::<params>`

---
EOF

cat > learned_commands/plan.md << 'EOF'
# 技能关键词学习

> 由 `codex_invoke_hooker` 自动捕获。去重键格式：`plan::<keyword>`

---
EOF
```

**2. 创建空队列文件**

```bash
echo "[]" > queue.json
```

**3. 数据库自动初始化**

首次 hook 执行时，dedup.db 会自动创建。

---

## 配置调优

### 调整阈值

```toml
# 更敏感（更快触发）
auto_explain_threshold = 2

# 更保守（积累更多后才处理）
auto_explain_threshold = 10
```

### 过滤工具

```toml
[capture.filters]
# 只捕获 Bash 和 MCP 工具
only_tools = ["Bash", "mcp__"]

# 忽略某些工具
ignore_tools = [""]
```

---

## 性能考量

- **queue.json 大小：** 每条命令 ~200-500 字节
- **dedup.db 大小：** 每条记录 ~100-200 字节，SQLite 自动索引
- **Hook 执行时间：** <100ms（不阻塞 Codex）

**优化建议：**
- 定期清理 queue.json（完成处理后）
- 每月备份 dedup.db（防止数据丢失）
- 使用 `ignore_tools` 过滤不需要的工具

---

## 下一步

部署完成后，建议：

1. **集成到团队工作流**：在项目 README 中说明如何查看学习文档
2. **定期更新**：定期运行 `$replay-sessions` 补全历史会话的学习记录
3. **生成索引**：基于 learned_commands/*.md 构建搜索索引，快速查找命令
4. **反馈循环**：根据 Codex 生成的说明质量调整 config.toml 参数

---

**最后更新：** 2026-04-28  
**系统版本：** 1.0
