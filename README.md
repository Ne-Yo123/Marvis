# Marvis Toolkit

面向 Marvis（Windows / macOS 桌面智能助手）的本地工具集。设计三原则：

- **安全**：全部工具默认只读或 dry-run（演练），只有显式传入执行开关才会改动磁盘；不做联网、不上传数据、不读写凭据。
- **高效**：单文件脚本，纯 Python 3.8+ 标准库，零第三方依赖，无需 pip install，下载即用。
- **免费**：无商业授权、无 API Key、无额度限制；CI 使用 GitHub Actions 公共仓库免费额度。

## 目录结构

```
marvis/
├── README.md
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
| `file_inventory.py` | 扫描目录，导出文件名/大小/修改时间/扩展名 | 否 |
| `dedup_files.py` | 按大小 + SHA256 找出完全重复的文件 | 否（可选择性移动到隔离目录） |
| `batch_rename.py` | 前缀/后缀/正则批量改名 | 默认否，`--apply` 才执行 |
| `text_stats.py` | 行数、字数、字符数、高频词 | 否 |
| `csv_json.py` | CSV ↔ JSON 转换 | 仅写输出文件 |
| `md_toc.py` | 根据标题层级生成 Markdown 目录 | 否 |
| `hash_verify.py` | 生成或校验文件 SHA256 清单 | 仅写清单文件 |

## 使用示例

```bash
# 导出当前目录文件清单为 CSV
python tools/file_inventory.py --root . --format csv --out inventory.csv

# 查看重复文件（只报告，不删除）
python tools/dedup_files.py --root D:/Downloads

# 批量重命名演练，确认无误后加 --apply
python tools/batch_rename.py --root ./photos --prefix 2026_ --dry-run
python tools/batch_rename.py --root ./photos --prefix 2026_ --apply

# 文本统计
python tools/text_stats.py --file notes.md --top 20

# 生成 SHA256 清单并校验
python tools/hash_verify.py --root ./data --write manifest.sha256
python tools/hash_verify.py --root ./data --check manifest.sha256
```

## 安全边界

1. **默认不破坏**：除 `--apply` / `--write` 等显式开关外，所有工具均为只读或仅打印预览。
2. **不触系统目录**：建议对 `C:\\Windows`、`C:\\Program Files`、`C:\\ProgramData` 等系统路径不执行写操作；`dedup_files.py` 的隔离移动需显式指定目标目录。
3. **不处理凭据**：工具不读取 `.ssh`、`.env`、`.aws`、`.kube` 等敏感目录内容，仅统计文件元信息。
4. **无外发**：全部脚本不发起网络请求。

## GitHub MCP 配置

`mcp/github-server.json` 为 GitHub 官方远程 MCP 服务的接入模板，把占位符替换为个人访问令牌即可使用。令牌请通过环境变量注入，不要写进仓库。

## 许可

仅供个人使用，按需修改。
