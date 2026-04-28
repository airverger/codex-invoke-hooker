# ProjectBrower 安装指南

## 方案 B：在 omx 会话中不重启的情况下安装

### 方法 1：使用 Python 脚本（推荐）

在您的 ProjectBrower omx 会话中执行以下命令：

```bash
python D:\code\manager_angent\codex_invoke_hooker\install.py "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower"
```

这个脚本会自动：
1. ✓ 复制系统文件到 `ProjectBrower/.config/codex_invoke_hooker/`
2. ✓ 修改 `.codex/hooks.json` 添加 capture_hook.py
3. ✓ 验证安装成功

### 方法 2：手动安装（如果脚本有问题）

#### Step 1：复制系统文件

在您的 shell 中执行：

```bash
# 创建目标目录
mkdir -p "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.config\codex_invoke_hooker"

# 复制所有文件（除了安装脚本）
cp -r "D:\code\manager_angent\codex_invoke_hooker\capture_hook.py" \
      "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.config\codex_invoke_hooker\"

cp -r "D:\code\manager_angent\codex_invoke_hooker\replay_sessions.py" \
      "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.config\codex_invoke_hooker\"

cp -r "D:\code\manager_angent\codex_invoke_hooker\config.toml" \
      "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.config\codex_invoke_hooker\"

cp -r "D:\code\manager_angent\codex_invoke_hooker\learned_commands" \
      "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.config\codex_invoke_hooker\"
```

#### Step 2：修改 hooks.json

编辑 `D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.codex\hooks.json`

在以下 4 个事件中追加 hook：

**SessionStart 中：**
```json
"SessionStart": [
  {
    "matcher": "startup|resume",
    "hooks": [
      {
        "type": "command",
        "command": "node \"...\""
      },
      {
        "type": "command",
        "command": "python \"D:\\Users\\buend\\Documents\\Embarcadero\\Studio\\Projects\\delphi\\ProjectBrower\\.config\\codex_invoke_hooker\\capture_hook.py\""
      }
    ]
  }
]
```

**PostToolUse 中：**
```json
"PostToolUse": [
  {
    "hooks": [
      {
        "type": "command",
        "command": "node \"...\""
      },
      {
        "type": "command",
        "command": "python \"D:\\Users\\buend\\Documents\\Embarcadero\\Studio\\Projects\\delphi\\ProjectBrower\\.config\\codex_invoke_hooker\\capture_hook.py\""
      }
    ]
  }
]
```

**UserPromptSubmit 中：**
```json
"UserPromptSubmit": [
  {
    "hooks": [
      {
        "type": "command",
        "command": "node \"...\""
      },
      {
        "type": "command",
        "command": "python \"D:\\Users\\buend\\Documents\\Embarcadero\\Studio\\Projects\\delphi\\ProjectBrower\\.config\\codex_invoke_hooker\\capture_hook.py\""
      }
    ]
  }
]
```

**Stop 中：**
```json
"Stop": [
  {
    "hooks": [
      {
        "type": "command",
        "command": "node \"...\""
      },
      {
        "type": "command",
        "command": "python \"D:\\Users\\buend\\Documents\\Embarcadero\\Studio\\Projects\\delphi\\ProjectBrower\\.config\\codex_invoke_hooker\\capture_hook.py\"",
        "timeout": 30
      }
    ]
  }
]
```

---

## 完成后验证

### 不退出会话的验证

即使不重启，您也可以验证文件是否正确复制：

```bash
# 检查系统文件是否存在
ls "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.config\codex_invoke_hooker"

# 应该看到：
# - capture_hook.py
# - config.toml
# - learned_commands/
# - replay_sessions.py
```

### 重启会话后验证

执行任何命令，检查是否捕获：

```bash
# 执行测试命令
rg "test" -t py

# 检查队列
cat "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.config\codex_invoke_hooker\queue.json"

# 应该看到类似：
# [
#   {
#     "dedup_key": "bash::rg::-t",
#     ...
#   }
# ]
```

---

## ⚠ 重要：重启要求

### 什么时候需要重启？

- ✓ **需要**：修改 hooks.json 后必须重启会话，新 hook 才生效
- ✗ **不需要**：复制系统文件不需要重启

### 如何安全地重启？

1. 在当前会话中执行上述安装命令
2. 验证文件已复制
3. 退出会话（`/stop` 或 Ctrl+C）
4. 重新启动 Codex 会话
5. 执行命令，检查 `queue.json` 是否有新条目

---

## 卸载

如需卸载（保留学习文档）：

```bash
python "D:\code\manager_angent\codex_invoke_hooker\uninstall.py" \
  "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower"
```

这将：
- ✓ 删除 `ProjectBrower/.config/codex_invoke_hooker/`
- ✓ 备份学习文档到 `ProjectBrower/.config/learned_commands_backup/`
- ✓ 从 hooks.json 移除 capture_hook.py
- ⚠ 需要重启会话才生效

---

## 常见问题

**Q：能在同一会话中既安装又看到效果吗？**

A：不能。hooks.json 修改后需要重启会话才能生效。但您可以在同一会话中：
   1. 执行安装脚本
   2. 验证文件是否正确复制
   3. 重启会话
   4. 执行命令后才能看到捕获效果

**Q：如果我现在就想看到效果呢？**

A：您有两个选择：
   1. 使用 `/stop` 结束当前会话，立即重新启动
   2. 等待自然结束，下次启动时 hooks 已生效

**Q：会不会影响当前会话的使用？**

A：不会。安装过程不会干扰当前会话的运行。只是修改了配置文件，需要重启后才生效。

---

## 总结

| 步骤 | 操作 | 会话中 | 需要重启 |
|---|---|---|---|
| 1 | 运行 install.py | ✓ 可以 | ✗ 不需要 |
| 2 | 验证文件复制 | ✓ 可以 | ✗ 不需要 |
| 3 | 重启 Codex | ✗ 无法 | ✓ 必须 |
| 4 | 执行命令看效果 | ✓ 可以 | ✓ 已重启 |

