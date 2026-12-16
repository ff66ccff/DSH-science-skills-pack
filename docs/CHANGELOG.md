# 变更记录

## 1.2.0 — 2026-12-16

按工作区提供的六个上游插件目录（chemistry、genomics、mass-spectrometry、science-overview、scientific-literature、structural-biology）同步，继续适配 DeepSeek Harness (DSH)。本版接入完整的质谱技能集，并新增 AlphaFold Kinome；保留已有静态查看器与 DSH 兼容的 Mol\* 查看器 MCP。

### 新增技能（11 个）

#### 质谱（mass-spectrometry，10 个）

| 技能 | 作用 |
|---|---|
| `adduct-mass` | 49 种 ESI 加合物的前体 m/z 与中性单同位素质量换算、加合物查询 |
| `spectrum-preprocessing` | 用 matchms 做 MS2 峰表校验、m/z 过滤、噪声阈值、峰数上限与重复峰合并 |
| `gnps-spectral-search` | 通过 GNPS2 fastMASST 检索实验谱库及质量位移类似物命中 |
| `mona-spectral-search` | 从 MoNA 获取候选参考谱并用局部二分 cosine 匹配排序 |
| `sirius` | 基于 SIRIUS 6.2.2 的候选分子式排序与碎片树/碎片分子式注释 |
| `neutral-loss-lookup` | 将前体到碎片及碎片间 m/z 差匹配到文献中性丢失表 |
| `metfrag` | 从 PubChem 或自定义 SMILES 取候选，用 MetFrag 2.6.11 的 FragmenterScore 排序 |
| `magma` | 用 MAGMa 1.3 键断裂与氢重排预测注释候选结构的 MS2 碎片峰 |
| `spectral-coverage` | 按峰数与强度总和计算候选解释谱峰的覆盖率 |
| `rdkit-smiles-validation` | 用 RDKit 校验 SMILES 并报告规范化 SMILES、分子式、单同位素质量、环/双键数与 RDBE |

#### 结构生物学（structural-biology，1 个）

| 技能 | 作用 |
|---|---|
| `alphafold-kinome` | 用 AlphaFold Kinome 预测查询 pSer/pThr 位点的上游 Ser/Thr 激酶、蛋白磷酸化谱及下游底物（人及五种模式生物/自定义预计算导出） |

### DSH 适配与跨平台修复

- 10 个质谱技能的正文均为宿主无关的 CLI 工作流，接入时保留上游说明；上游 `credentials` / `uv` / `workflow-skill-creator` 不再重复收录。
- 修复三个质谱脚本在 Windows 上的顶层 `fcntl` 导入阻断：`magma`、`metfrag`、`sirius_setup` 改为 POSIX 用 `fcntl.flock`、Windows 用 `msvcrt.locking` 的独占文件锁。
- `metfrag` 下载 JAR 后用 `os.replace` 覆盖旧目标，避免 Windows 上 `os.rename` 失败。
- `magma` 在无 `SIGALRM` 的平台改用 `threading.Timer` + `_thread.interrupt_main()` 进入既有超时失败分支，并始终清理定时器；化学逻辑未改。
- `alphafold-kinome` 原样同步；其 CLI 为宿主无关的 `uv run` 脚本，默认查询 AlphaFold Database API。上游要求使用前通知并接受 CC BY-NC 4.0 非商业研究条款，查询前仍需按技能说明用 `uniprot-database` 解析标识符。
- `credentials`：同步上游更新——先检查环境变量再查 `~/.env`，并新增 Windows PowerShell 隐藏输入/安全写入指引（不作为独立副本重复收录）。
- `paper-finder`：非交互分支不再指向 Antigravity Accounts tab，改为使用 DSH 的 `OPENALEX_API_KEY` 设置说明。
- `science-overview`：保留 DSH 工具名说明，更新 port note——Mass Spectrometry 技能已随包分发。
- 保留 1.1.0 的 DSH 定制：Antigravity 工具名映射、移除 `ArtifactMetadata` / `UserFacing`、`citation-checker` / `dataset-curator` 由当前模型承担 LLM 步骤、`paper-finder` 出版商 LLM 兜底标注不可用、两个静态 HTML 查看器脚本，以及 `biomolecular_structure_viewer` 的 DSH 使用说明。

### 上游同步修正

- `literature-search-openalex`：采用 scientific-literature 版并补 `polite-http>=0.1.4` 依赖 pin（chemistry 副本仍是旧版）。
- `pubmed-database`：切换到 scientific-literature v1.1.0 的新布局——新版 SKILL（含安全配置 `NCBI_API_KEY` / `USER_EMAIL` 的 DSH 指引）；`pubmed_api.py` 的 `api_key` 改放 URL query 而非 POST body，错误返回不再泄露带 key 的 URL，并 pin `polite-http>=0.1.4`；参考文档由旧 chemistry 布局的 8 篇改为上游新版的 `search-and-citations.md`、`linking-and-schemas.md` 两篇。
- 结构生物学的纯上游更新：多份脚本补 `polite-http>=0.1.4`；`interpro_client.py` 对非字符串查询值做 `str()` 转换，InterPro 示例命令与响应样例、NCBI `patent-search` 代码块、PDB `--count-only` 文档修复；`pdb_database/scripts/search_pdb.py` 处理 Search API 204/空响应并改 UTF-8 输出；`reactome_analysis.py` 增加严格布尔解析、整数 dbId 引用回填与 0 命中 404 空结果；`string_cli.py` 的 `partners` 支持 `--required_score` / `--network_type` 并补文档；`uniprot_tools.py` 全子命令支持 `-o/--output`、UTF-8 惰性写出、分页 JSON 合并，更新新版 UniProt 指南/字段参考。
- `uniprot_database/references/sparql_examples.md`：新版上游 SKILL 仍链接该文件但上游包未附带；仓库保留既有参考文件以避免悬空链接。

### Mol\* 查看器 MCP 状态

- 上游 `structural-biology/sidecars/biomolecular_structure_viewer` 已改为新的 relay 架构：`mcp_entry.cjs` / `server.cjs` 依赖 `PLUGIN_DATA` 与 Antigravity 注入的 `_meta["antigravity.google/conversation_id"]`，在 DSH 当前配置下调用工具或 `/api/state` 会失败。
- 因此本版**不替换** `mcp/biomolecular_structure_viewer/`，继续使用已验证兼容 DSH 的补丁版（取消会话强绑定、支持 `BIOMOLECULAR_VIEWER_DATA_DIR`、离线状态文件 + 本地 HTTP/SSE 宿主）。上游新前端/新 CSS 不混搭进旧后端。

### 统计

| 项 | 1.1.0 | 1.2.0 |
|---|---|---|
| 技能 | 58 | 69 |
| 技能文件 | 414 | 432 |
| 技能内容大小（LF 归一化） | 7,269,360 B | 7,855,160 B |

来源目录共 82 个 skill bundle；`credentials` / `uv` / `workflow-skill-creator` 各在 5 个插件中重复，`literature-search-openalex` / `pubmed-database` 各在 2 个插件中重复，去重后 68 个，加保留的 `android-cli` 为 69 个。

### 验证

- 69 个 `SKILL.md` frontmatter 全部有效（name 唯一、kebab-case、description 非空）；`MANIFEST.json` 的目录/name/valid、文件数和字节数与磁盘一致。
- 全部 194 个技能 Python 文件通过 AST 语法解析（Python 3.13）；9 个 JSON 文件可解析；3 个 PowerShell 脚本无解析错误；保留的 MCP JavaScript 通过 `node --check`。
- 技能目录中旧 Antigravity 工具名（`view_file` / `write_to_file` / `read_url_content` / `search_web`）残留 0 处；无 `__pycache__` / `.pyc` 入库。
- 离线冒烟：`adduct_mass.py neutral-mass/list`、`lookup_losses.py`、`compute_spectral_coverage.py` 用临时输出运行通过；`gnps_spectral_search`、`sirius_setup` 等 `--help` 通过（缺离线缓存的 RDKit/matchms 脚本以 AST/桩模块验证，未联网下载）。
- 跨平台修复：三个质谱脚本的 Windows 文件锁用子进程持锁实测互斥；MAGMa Windows 计时器在纯 Python CPU 循环上约 1s 中断并输出 `tool_failure` manifest；MetFrag 包装器用桩依赖验证 `--help`。
- 结构生物学：12 个技能 frontmatter 有效，18 个 Python 文件 AST 通过；16 个变更/新增脚本离线 `--help` 通过；InterPro 参数编码、Reactome 引用回填/空结果、UniProt 输出与分页合并等纯逻辑用 mock 断言通过；`alphafold-kinome` 用合成 CSV 夹具离线覆盖 site/sites/protein/kinase 查询及错误路径。
- 科学文献：两个静态查看器用样例数据离线生成 HTML，内嵌 JSON 正确解析、内嵌 JS 通过 `node --check`；`pubmed_api._post` 用离线桩确认 api_key 仅出现在 URL query、错误 endpoint 已去除 query；所有受影响相对链接可解析。
- MCP（保留版）：隔离 cwd/状态目录下 stdio `initialize`、`tools/list`（9 个工具）、无 `conversationId` 的 `get_state`、`load_structure`、`highlight_region` 及离线 server `/api/state` 同步均通过。
- 未在本轮对真实外部服务做全量联网回归：SIRIUS/MetFrag/MAGMa 的真实二进制下载与执行、GNPS/MoNA/PubChem/UniProt 等远端行为、付费/受限 API 与浏览器端 Mol\* 渲染留给目标环境验收。SIRIUS 上游 `--auto_setup` 仅提供 Linux x64 包且依赖 `unzip`，原生 Windows 自动安装/运行不受支持（本次仅解除导入阻断）。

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
