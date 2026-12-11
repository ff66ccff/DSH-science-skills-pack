# 变更记录

## 1.1.0 — 2026-12-11

按更新后的上游 science plugins 同步技能，并继续适配 DeepSeek Harness (DSH)。

### 新增技能（8 个）

| 技能 | 作用 | DSH 适配要点 |
|---|---|---|
| `citation-checker` | 核查参考文献真伪、核对被引论断是否有原文支撑 | 上游用 Antigravity Language Server 做 LLM 抽取/判定；DSH 改由当前模型完成，Crossref/OpenAlex 校验、PDF→Markdown、Schema 校验仍走脚本（`--no_overwrite --no_llm`） |
| `citation-check-viewer` | 引文核查结果查看器 | 侧边栏 MCP 换成静态 `audit.html`（`scripts/render_static_audit.py`） |
| `dataset-curator` | 从论文抽结构化数据集，带逐字段出处 | 查看器改静态页；并发抽取用 DSH 子代理 |
| `curated-dataset-viewer` | 数据集表格查看器 | 侧边栏 MCP 换成静态 `dataset_viewer.html`（`scripts/render_static_viewer.py`） |
| `paper-finder` | 批量下载论文全文/补充材料 | 确定性下载逻辑不变；出版商 LLM 兜底在 DSH 不可用 |
| `paper-processing` | PDF/补充材料拆解为文本、图、表、坐标 | `view_file` → `read`；坐标保留供静态查看器用 |
| `map-ncbi-taxonomy` | 物种名 → NCBI Taxonomy | 脚本不变；语义匹配由当前模型完成 |
| `map-uberon` | 解剖/细胞类型 → Uberon/CL | 同上 |

### 上游同步修正

- `literature-search-arxiv`：搜索改为返回 `{status, results_count, papers}`，改用 HTTPS，补网络/XML 错误处理。
- `openfda-database`：查询参数按 URL 规则正确编码（多词/引号查询可用）。
- 依赖 pin `polite-http>=0.1.4`（arxiv / biorxiv / europepmc / clinical-trials / openfda）。
- `literature-search-biorxiv`：描述补充“下载”用途。
- `science-overview`：highlights 增补 Scientific Literature（数据抽取/引文核查）与 Mass Spectrometry 条目；正文注明 MS 技能未随本包分发。
- `cheminformatics_core` / `cheminformatics_ml` / `cheminformatics_physics`：补 `scripts/__init__.py`。

### DSH 适配改动

- 工具名统一：`view_file` → `read`、`write_to_file` → `write`、`read_url_content` → `web_fetch`、`search_web` → `web_search`。
- 移除 `ArtifactMetadata` / `UserFacing` 等 Antigravity 专属参数与“侧边栏注册”表述。
- `<artifact_dir>` 语义映射为项目内目录（引文核查默认 `<项目>/artifacts/citation-check`）。
- 引文核查的 web 搜索兜底改写为 DSH 工具（`web_search`/`web_fetch`），PDF 下载改走 `paper-finder` 或 `Invoke-WebRequest`。
- 新增两个静态查看器脚本（纯标准库，`uv run` 可直接跑，无网络依赖）。
- `README`、`MANIFEST.json`、`docs/`、`scripts/install.ps1` 同步版本号与统计。

### 统计

| 项 | 1.0.0 | 1.1.0 |
|---|---|---|
| 技能 | 50 | 58 |
| 技能文件 | 373 | 414 |
| 内容大小 | 6,725,392 B | 7,269,360 B |
| 技能目录开销（约） | 16.7k 字符 / 4.2k tokens | 20.1k 字符 / 5.0k tokens |

### 验证

- 58 个 `SKILL.md` frontmatter 全部有效（name 唯一、kebab-case、description 非空）。
- 技能目录内旧工具名残留 0 处（`view_file`/`write_to_file`/`read_url_content`/`search_web`）。
- 全部 Python 脚本经 `compileall`（Python 3.12）通过语法检查。
- 两个静态查看器用样例 audit/dataset 数据实测：生成 HTML、数据内嵌正确、`uv run` 可执行；
  页面内嵌 JavaScript 通过语法检查。
- `citation-checker` 用真实 DOI 端到端实测（无 Language Server）：模型写 `extraction.json` →
  `check_existence.py --no_overwrite --no_llm` 完成 Crossref/OpenAlex 核验 → 模型复核 verdict →
  `verification.schema.json` 校验通过。
- 未在本机逐一联网复测全部数据库技能（arXiv/openFDA 等为上游代码更新，语法已校验）。

## 1.0.0 — 2026-11-25

- 首次发布：50 个技能 + Mol\* 三维结构查看器 MCP。
- 完成 Antigravity → DSH 的工具名与产物语义适配，MCP 去除会话强绑定。
