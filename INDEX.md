# 文档索引与导航

**Codex 命令学习捕获系统** - 完整文档地图

---

## 文档导航

### 快速开始（★ 新用户必读）

| 文档 | 时间 | 内容 |
|---|---|---|
| [QUICKSTART.md](QUICKSTART.md) | 5 分钟 | 30 秒了解、5 分钟部署、常见操作 |
| [SUMMARY.md](SUMMARY.md) | 10 分钟 | 项目完成总结、架构概览、数据流 |

### 部署与验证

| 文档 | 场景 | 内容 |
|---|---|---|
| [DEPLOYMENT.md](DEPLOYMENT.md) | 部署新项目 | 详细部署步骤 A/B、故障排查、配置调优 |
| [VERIFICATION.md](VERIFICATION.md) | 验收测试 | 6 个 phase 的完整检查清单 |

### 参考文档

| 文档 | 内容 |
|---|---|
| [README.md](README.md) | 系统设计、工作流程、架构图、配置参考 |
| [INDEX.md](INDEX.md) | 本文档 |

---

## 代码文件说明

### 核心实现

```
codex_invoke_hooker/
├── capture_hook.py             # 主 hook 脚本（448 行）
│   ├── load_config()           # 读取配置
│   ├── init_db()               # 初始化数据库
│   ├── check_and_record()      # 去重检查
│   ├── parse_post_tool_use()   # 解析工具调用
│   ├── parse_user_prompt_submit() # 解析用户输入
│   ├── handle_*()              # 4 个事件处理器
│   └── main()                  # 入口
│
├── replay_sessions.py          # 历史会话解析（180 行）
│   ├── iter_jsonl()            # JSONL 解析
│   ├── extract_events()        # 事件提取
│   └── replay()                # 主流程
│
├── config.toml                 # 配置文件
│   ├── [capture]               # 参数section
│   │   ├── auto_explain_threshold
│   │   ├── block_on_stop
│   │   └── 路径配置
│   └── [capture.filters]       # 过滤配置
│
└── learned_commands/           # 学习文档
    ├── pwsh.md                 # PowerShell 学习文档
    ├── bash.md                 # Bash 学习文档
    ├── python.md               # Python 学习文档
    ├── mcp.md                  # MCP 学习文档
    └── plan.md                 # 技能关键词文档
```

### 集成配置

```
codex_invoke_hooker_test/
└── .codex/
    ├── hooks.json              # Hook 挂载配置
    │   ├── SessionStart        # 检查队列
    │   ├── PostToolUse         # 捕获命令
    │   ├── UserPromptSubmit    # 检查阈值
    │   └── Stop                # 强制处理
    │
    └── skills/
        └── replay-sessions/
            └── SKILL.md        # 历史解析 skill
```

### 运行时生成

```
codex_invoke_hooker/
├── queue.json                  # 待处理队列（用户无需手动创建）
└── dedup.db                    # SQLite 去重数据库（自动创建）
```

---

## 快速查找

### 我想...

**了解系统**
→ [QUICKSTART.md](QUICKSTART.md)（30 秒）→ [SUMMARY.md](SUMMARY.md)（10 分钟）→ [README.md](README.md)（详细）

**部署系统**
→ [QUICKSTART.md](QUICKSTART.md)（快速版）→ [DEPLOYMENT.md](DEPLOYMENT.md)（详细版）

**验收系统**
→ [VERIFICATION.md](VERIFICATION.md)（6 个 phase 检查清单）

**解决问题**
→ [DEPLOYMENT.md#故障排查](DEPLOYMENT.md)（常见问题）→ [VERIFICATION.md#边界情况](VERIFICATION.md)（边界测试）

**修改配置**
→ [config.toml](config.toml) 文件 → [QUICKSTART.md#关键概念](QUICKSTART.md) 参数说明 → [DEPLOYMENT.md#配置调优](DEPLOYMENT.md)

**查看数据**
→ 查看 queue.json（待处理）→ sqlite3 dedup.db（历史数据）→ learned_commands/*.md（生成说明）

**理解架构**
→ [README.md#系统设计](README.md)（架构图）→ [SUMMARY.md#架构设计](SUMMARY.md)（数据流）

---

## 使用建议

### 第一次使用（15 分钟）

1. 阅读 [QUICKSTART.md](QUICKSTART.md)（5 分钟）
2. 在 codex_invoke_hooker_test 中快速验证（5 分钟）
3. 检查 queue.json 和 learned_commands（5 分钟）

### 部署到实际项目（20 分钟）

1. 快速阅读 [DEPLOYMENT.md](DEPLOYMENT.md) 的 "方式 B"（5 分钟）
2. 复制系统文件和修改配置（10 分钟）
3. 重启 Codex 并执行几条命令验证（5 分钟）

### 完整验收（2-3 小时）

1. 按 [VERIFICATION.md](VERIFICATION.md) 的 6 个 phase 逐项测试
2. 记录每个阶段的检查结果
3. 解决任何问题后确认所有项通过

---

## 关键概念速查

### 术语
- **dedup_key**：去重键，格式 `<type>::<cmd>::<flags>`
- **queue.json**：待处理命令队列，达到阈值后清空
- **dedup.db**：SQLite 数据库，记录所有见过的命令及捕获次数
- **阈值**：触发自动生成的命令条数（默认 5）
- **C 策略**：用户提问时检查阈值，主要触发机制
- **B 策略**：会话结束时检查，备用强制处理机制

### 文件路径
```
系统目录：       D:\code\manager_angent\codex_invoke_hooker\
测试项目：       D:\code\manager_angent\codex_invoke_hooker_test\
配置文件：       D:\code\manager_angent\codex_invoke_hooker\config.toml
待处理队列：     D:\code\manager_angent\codex_invoke_hooker\queue.json
数据库：         D:\code\manager_angent\codex_invoke_hooker\dedup.db
学习文档：       D:\code\manager_angent\codex_invoke_hooker\learned_commands\*.md
```

---

## 前置要求检查

部署前确认：

- [ ] Python ≥ 3.8
  ```bash
  python --version
  ```

- [ ] tomllib（Python 3.11+）或 tomli（需要手动安装 3.10 及以下）
  ```bash
  pip install tomli  # 只在 Python 3.10 及以下需要
  ```

- [ ] 目标项目已有 Codex 配置
  ```bash
  ls <project>\.codex\hooks.json
  ```

- [ ] 有目录写权限
  ```bash
  mkdir -p D:\code\manager_angent\codex_invoke_hooker\learned_commands
  ```

---

## 常见 URL 速查

| 位置 | 说明 |
|---|---|
| `/codex_invoke_hooker/` | 系统主目录 |
| `/codex_invoke_hooker_test/` | 测试项目 |
| `.codex/hooks.json` | Hook 配置（需修改） |
| `.codex/skills/replay-sessions/SKILL.md` | Skill 定义 |

---

## 常见命令速查

```bash
# 查看待处理队列
cat D:\code\manager_angent\codex_invoke_hooker\queue.json

# 查看数据库
sqlite3 D:\code\manager_angent\codex_invoke_hooker\dedup.db \
  "SELECT * FROM patterns LIMIT 5"

# 查看生成的说明
cat D:\code\manager_angent\codex_invoke_hooker\learned_commands\bash.md

# 清空队列
echo "[]" > D:\code\manager_angent\codex_invoke_hooker\queue.json

# 测试历史解析
python D:\code\manager_angent\codex_invoke_hooker\replay_sessions.py \
  "<sessions_dir>" --dry-run
```

---

## 获取帮助

| 问题类型 | 查看文档 |
|---|---|
| 系统不工作 | [DEPLOYMENT.md#故障排查](DEPLOYMENT.md) |
| Hook 没有触发 | [DEPLOYMENT.md#问题 1](DEPLOYMENT.md) |
| 命令重复了 | [DEPLOYMENT.md#问题 2](DEPLOYMENT.md) |
| MD 没有生成 | [DEPLOYMENT.md#问题 3](DEPLOYMENT.md) |
| 想要优化性能 | [DEPLOYMENT.md#性能考量](DEPLOYMENT.md) |
| 需要完整测试 | [VERIFICATION.md](VERIFICATION.md) |

---

## 更新日志

| 日期 | 内容 |
|---|---|
| 2026-04-28 | ✓ 系统完成：全部代码、配置、文档 |

---

## 项目状态

**当前版本**：1.0  
**状态**：✓ 完成，可生产部署  
**最后更新**：2026-04-28

---

**这是文档索引。选择上面的链接开始！**

**推荐路径**：
1. 新用户 → [QUICKSTART.md](QUICKSTART.md)
2. 部署 → [DEPLOYMENT.md](DEPLOYMENT.md)  
3. 验证 → [VERIFICATION.md](VERIFICATION.md)
4. 参考 → [README.md](README.md)

