# ProjectBrower Codex 初始化 & 安装指南

## ⚠️ 当前状态

**问题**：ProjectBrower 项目没有 `.codex` 目录，还不是 Codex 项目

**解决方案**：分两步完成

---

## Step 1：初始化 ProjectBrower 为 Codex 项目

### 方法 A：在项目目录中初始化（推荐）

```bash
# 进入 ProjectBrower 目录
cd "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower"

# 初始化 Codex 项目（创建 .codex 目录）
codex init
```

这会创建 `.codex` 目录及必要的配置文件。

### 方法 B：手动创建初始结构

如果 `codex init` 不可用，手动创建：

```bash
# 创建 .codex 目录结构
mkdir -p "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.codex\skills"
mkdir -p "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.codex\agents"
```

然后创建 `hooks.json`：

```json
{
  "hooks": {
    "SessionStart": [],
    "PostToolUse": [],
    "UserPromptSubmit": [],
    "Stop": []
  }
}
```

保存为：`D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower\.codex\hooks.json`

---

## Step 2：安装命令学习系统

完成 Step 1 后，执行安装脚本：

```bash
python "D:\code\manager_angent\codex_invoke_hooker\install.py" "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower"
```

脚本会自动：
1. ✓ 复制系统文件到 `ProjectBrower/.config/codex_invoke_hooker/`
2. ✓ 修改 `hooks.json` 添加 capture_hook.py
3. ✓ 验证安装

---

## 完整的一键安装流程

```bash
# 1. 初始化项目
cd "D:\Users\buend\Documents\Embarcadero\Studio\Projects\delphi\ProjectBrower"
codex init

# 2. 安装系统
python "D:\code\manager_angent\codex_invoke_hooker\install.py" "%CD%"

# 3. 重启 Codex
# (关闭并重新启动 Codex)

# 4. 验证安装
ls .config/codex_invoke_hooker/
```

---

## 预期结果

安装完成后，您应该看到：

```
ProjectBrower/
├── .codex/
│   ├── hooks.json       ← 已修改
│   ├── config.toml
│   ├── skills/
│   └── agents/
│
└── .config/
    └── codex_invoke_hooker/
        ├── capture_hook.py
        ├── config.toml
        ├── replay_sessions.py
        └── learned_commands/
            ├── bash.md
            ├── pwsh.md
            ├── python.md
            ├── mcp.md
            └── plan.md
```

---

## 完整后验证

重启 Codex 后，执行测试命令：

```bash
rg "test" -t py
```

检查是否捕获：

```bash
cat .config/codex_invoke_hooker/queue.json
```

应该看到：
```json
[
  {
    "dedup_key": "bash::rg::-t",
    "tool_type": "bash",
    ...
  }
]
```

---

## 常见问题

**Q：`codex init` 不存在怎么办？**

A：使用方法 B 手动创建 `.codex` 目录和 `hooks.json`

**Q：可以在已有 .codex 的项目上覆盖吗？**

A：可以，但 `codex init` 之前，最好备份现有配置

**Q：如果 hooks.json 已存在怎么办？**

A：install.py 会自动追加 hook，不会覆盖现有内容

---

## 下一步

1. 执行 `codex init` 初始化 ProjectBrower
2. 执行 `install.py` 安装系统
3. 重启 Codex
4. 开始使用！

