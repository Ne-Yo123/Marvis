# Marvis Toolkit

面向 Marvis（Windows / macOS 桌面智能助手）的本地工具集。三条原则：

- 安全：默认只读或演练，改动必须显式加开关；不联网、不上传、不读凭据。
- 高效：单文件脚本，纯 Python 3.8+ 标准库，零第三方依赖，下载即用。
- 免费：MIT 许可，无密钥、无额度限制，CI 用 GitHub Actions 免费额度。

## 目录

- tools/ 七个命令行工具
- mcp/ GitHub MCP 服务配置模板
- .github/workflows/ci.yml 语法检查与冒烟测试
- LICENSE / SECURITY.md / .gitignore

## 工具清单

| 工具 | 用途 | 默认行为 |
|---|---|---|
| file_inventory.py | 导出目录文件清单 | 只读 |
| dedup_files.py | 按大小与 SHA256 查重 | 只报告 |
| batch_rename.py | 前后缀与正则批量改名 | 演练，加 --apply 执行 |
| text_stats.py | 行数字数词频统计 | 只读 |
| csv_json.py | CSV 与 JSON 互转 | 写输出文件 |
| md_toc.py | 生成 Markdown 目录 | 打印，加 --write 写回 |
| hash_verify.py | 生成与校验 SHA256 清单 | 写清单文件 |

## 快速开始

```bash
# 目录清单
python tools/file_inventory.py --root . --format csv --out inventory.csv

# 查重（只报告，不删除）
python tools/dedup_files.py --root D:/Downloads

# 改名演练，确认后加 --apply
python tools/batch_rename.py --root ./photos --prefix 2026_

# 文本统计
python tools/text_stats.py --file notes.md --top 20

# CSV 转 JSON
python tools/csv_json.py --input report.csv

# Markdown 目录
python tools/md_toc.py --file README.md --max-level 2

# 哈希清单
python tools/hash_verify.py --root ./data --write manifest.sha256
python tools/hash_verify.py --root ./data --check manifest.sha256
```

## 安全边界

1. 默认不破坏：除 --apply、--write、--move-to 外均为只读或预览。
2. 不删文件：查重工具只把副本移到指定目录，不执行删除。
3. 不碰系统目录：不要对 Windows、Program Files、ProgramData 执行写操作。
4. 不碰凭据：不读取 .ssh、.env、.aws、.kube 里的文件内容。
5. 无外发：全部脚本不发起网络请求。
6. 可核对：提供哈希清单生成与校验，改动前后可逐文件比对。

## 许可

MIT，详见 LICENSE。
