# Python 脚本调用学习

> 由 `codex_invoke_hooker` 自动捕获。每条目代表一个唯一调用模式。
> 去重键格式：`python::<脚本名或inline-c>::<排序后参数集>`
> 学习说明由 codex 自动生成。

---

<!-- 以下为示例条目，实际内容由 codex 自动追加 -->

## python -c（内联执行）

| 字段 | 值 |
|---|---|
| **去重键** | `python::inline-c::-c` |
| **首次捕获** | 示例 |
| **捕获次数** | 1 |

**语法**
```bash
python -c "<表达式>"
```

**参数说明**

| 参数 | 类型 | 示例值 | 作用 |
|---|---|---|---|
| `-c` | string | `"import json; ..."` | 直接执行一段 Python 代码，无需写文件 |

**实际捕获示例**
```bash
python -c "import json,sys; d=json.load(open('package.json')); print(d['version'])"
```

**学习说明**

`python -c` 适合一次性的小任务，不需要创建脚本文件。常见用途：
从 JSON 文件提取单个字段、探测 Python 环境版本、快速格式化输出。
代码中使用分号 `;` 分隔多条语句。避免在 `-c` 中写复杂逻辑，超过 3 行建议改用脚本文件。
