# PowerShell 命令学习

> 由 `codex_invoke_hooker` 自动捕获。每条目代表一个唯一命令+参数模式。
> 去重键格式：`pwsh::<命令名>::<排序后参数集>`
> 学习说明由 codex 自动生成。

---

<!-- 以下为示例条目，实际内容由 codex 自动追加 -->

## Get-Content

| 字段 | 值 |
|---|---|
| **去重键** | `pwsh::Get-Content::-Path,-Raw` |
| **首次捕获** | 示例 |
| **捕获次数** | 1 |

**语法**
```powershell
Get-Content -Path <string> [-Encoding <string>] [-Raw] [-TotalCount <int>]
```

**参数说明**

| 参数 | 类型 | 示例值 | 作用 |
|---|---|---|---|
| `-Path` | string | `".\README.md"` | 目标文件路径（必需） |
| `-Raw` | switch | _(存在即生效)_ | 整个文件作为单字符串返回，而非行数组 |
| `-Encoding` | string | `"UTF8"` | 指定文件编码 |
| `-TotalCount` | int | `50` | 只读前 N 行（别名 `-Head`） |

**实际捕获示例**
```powershell
Get-Content -Path ".\config.json" -Raw
```

**学习说明**

`Get-Content` 读取文件内容。不带 `-Raw` 时返回字符串数组（每行一个元素），适合逐行处理；
加 `-Raw` 将整个文件合并为单个字符串，适合传给 `ConvertFrom-Json` 或正则匹配。
`-TotalCount` 用于预览大文件时避免全量加载，性能更好。
