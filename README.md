# Marvis Toolkit

面向 Marvis（Windows / macOS 桌面智能助手）的本地工具集。设计三原则：

- **安全**：全部工具默认只读或 dry-run（演练），只有显式传入执行开关（`--apply` / `--write` / `--move-to`）才会改动磁盘；不联网、不上传数据、不读写凭据。
- **高效**：单文件脚本，纯 Python 3.8+ 标准库，零第三方依赖，无需 pip install，下载即用。
- **免费**：MIT 许可，无商业授权、无 API Key、无额度限制；CI 使用 GitHub Actions 公共仓库免费额度。

## 目录结构

```
Marvis/
├── README.md
├── LICENSE
├── SECURITY.md
├── .gitignore
├── tools/
│   ├── file_inventory.py   目录文件清单导出（只读）
│   ├── dedup_files.py      重复文件检测（默认仅报告）
│   ├── batch_rename.py     批量重命名（默认 dry-run）
│   ├── text_stats.py       文本统计与词频（只读）
│   ├── csv_json.py         CSV / JSON 互转
│   ├── md_toc.py           Markdown 自动生成目录
│   └── hash_verify.py      SHA256 清单生成与校验
├── mcp/
│   └── github-server.json  GitHub MCP 服务配置模板
└── .github/workflows/ci.yml  语法检查与冒烟测试
```

## 工具速查

| 工具 | 用途 | 是否改动磁盘 |
|---|---|---|
| `file_inventory.py` | 扫描目录，导出文件名/大小/修改时间/扩展名 | 否（`--out` 除外） |
| `dedup_files.py` | 按大小 + SHA256 找出完全重复的文件 | 否（仅 `--move-to` 时移动） |
| `batch_rename.py` | 前缀/后缀/正则批量改名 | 默认否，`--apply` 才执行 |
| `text_stats.py` | 行数、非空行、字符数、词元数、高频词 | 否 |
| `csv_json.py` | CSV ↔ JSON 转换 | 仅写输出文件 |
| `md_toc.py` | 根据标题层级生成 Markdown 目录 | 默认否，`--write` 才写回 |
| `hash_verify.py` | 生成或校验文件 SHA256 清单 | 仅写清单文件 |

## 使用示例

```bash
# 导出当前目录文件清单
python tools/file_inventory.py --root . --format csv --out inventory.csv
python tools/file_inventory.py --root . --format json

# 查看重复文件（只报告，不删除、不移动）
python tools/dedup_files.py --root D:/Downloads
# 确认后把重复副本移到隔离目录（不直接删除）
python tools/dedup_files.py --root D:/Downloads --move-to D:/dup_backup

# 批量重命名：默认就是演练，不动文件
python tools/batch_rename.py --root ./photos --prefix 2026_
# 确认无误后加 --apply 真正执行
python tools/batch_rename.py --root ./photos --prefix 2026_ --apply
# 正则替换（演练）
python tools/batch_rename.py --root ./logs --pattern "^DSC_" --replace IMG_

# 文本统计
python tools/text_stats.py --file notes.md --top 20

# CSV / JSON 互转
python tools/csv_json.py --input report.csv
python tools/csv_json.py --input report.json --output report.csv

# Markdown 目录
python tools/md_toc.py --file README.md --max-level 2
python tools/md_toc.py --file README.md --write

# SHA256 清单生成与校验
python tools/hash_verify.py --root ./data --write manifest.sha256
python tools/hash_verify.py --root ./data --check manifest.sha256
```

## 安全边界

1. **默认不破坏**：除 `--apply` / `--write` / `--move-to` 等显式开关外，所有工具均为只读或仅打印预览。
2. **不删文件**：`dedup_files.py` 只做“移动到指定目录”，不执行删除；是否清理由用户自己决定。
3. **不触系统目录**：建议不要对 `C:\Windows`、`C:\Program Files`、`C:\ProgramData` 等系统路径执行写操作。
4. **不处理凭据**：工具不读取 `.ssh`、`.env`、`.aws`、`.kube` 等敏感目录内容，也不解析其文件内容。
5. **无外发**：全部脚本不发起任何网络请求。
6. **可回退**：清单、清单校验与 dry-run 机制保证每一步改动都能提前预览、事后核对。

## 质量保障

`.github/workflows/ci.yml` 在每次 push 时自动执行：

- `python -m compileall tools`：全部脚本语法编译；
- 冒烟测试：用临时目录生成测试数据，逐个工具跑一遍并校验输出。

## GitHub MCP 配置

`mcp/github-server.json` 为 GitHub 官方远程 MCP 服务的接入模板，将占位符替换为个人访问令牌即可使用。**令牌请通过环境变量注入，不要写进仓库。**

## 许可

[MIT](LICENSE) © 2026 Ne-Yo123
