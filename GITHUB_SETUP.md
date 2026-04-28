# GitHub 上传指南

## 前置条件

1. **GitHub 账号** - 已登录
2. **GitHub CLI (gh)** - [安装](https://cli.github.com/)
3. **git** - [安装](https://git-scm.com/)

## 验证安装

```bash
git --version
gh --version
```

## 方法 A：自动上传（推荐）

```bash
cd "D:\code\manager_angent\codex_invoke_hooker"
python push_to_github.py
```

脚本会自动：
1. ✓ 创建 GitHub 仓库 `codex-invoke-hooker`
2. ✓ 配置 origin remote
3. ✓ 推送代码

## 方法 B：手动上传

### Step 1：创建仓库

```bash
cd "D:\code\manager_angent\codex_invoke_hooker"
gh repo create codex-invoke-hooker --public --source=. --remote=origin --push
```

或在 GitHub 网页：
1. 访问 https://github.com/new
2. 创建仓库名 `codex-invoke-hooker`
3. 选择 Public
4. 点击 Create

### Step 2：配置 origin（如果通过网页创建）

```bash
git remote add origin https://github.com/YOUR_USERNAME/codex-invoke-hooker.git
git branch -M main
git push -u origin main
```

## 验证上传

查看仓库：
```bash
https://github.com/YOUR_USERNAME/codex-invoke-hooker
```

## 项目内容

已清理并打包的文件：

```
codex-invoke-hooker/
├── capture_hook.py              # 主 hook 脚本
├── replay_sessions.py           # 历史会话解析
├── config.toml                  # 配置文件
├── learned_commands/            # 学习文档模板
│   ├── bash.md
│   ├── pwsh.md
│   ├── python.md
│   ├── mcp.md
│   └── plan.md
├── uninstall.py                 # 卸载脚本
├── install.py                   # 安装脚本
├── README.md                    # 系统设计文档
├── DEPLOYMENT.md                # 部署指南
├── VERIFICATION.md              # 验证清单
├── QUICKSTART.md                # 快速开始
├── SUMMARY.md                   # 项目总结
├── INDEX.md                     # 文档导航
├── push_to_github.py            # 推送脚本
└── .gitignore                   # Git 忽略规则
```

## 已清理内容

✗ 删除：
- `test_*.py` - 测试脚本
- `*_install.py` - 临时安装脚本
- `install_log.txt` - 日志文件
- `.claude/` - IDE 配置
- 其他临时文件

## .gitignore 包含

- Python: `*.pyc`, `__pycache__/`, `dist/`, `build/`
- 运行时: `queue.json`, `dedup.db`, `*.db`
- 敏感信息: `.env`, `*.key`, `credentials.json`
- IDE: `.claude/`, `.vscode/`, `.idea/`

## 下一步

上传完成后：

1. **共享仓库** - 发送链接给团队
2. **添加说明** - GitHub 上编辑 README 添加项目描述
3. **管理问题** - 在 Issues 中跟踪需求和 bug
4. **设置 Releases** - 标记版本

## 更新代码

之后有更新时：

```bash
cd "D:\code\manager_angent\codex_invoke_hooker"
git add -A
git commit -m "描述您的更改"
git push
```

---

**完成！您的项目现已在 GitHub 上线。** 🚀
