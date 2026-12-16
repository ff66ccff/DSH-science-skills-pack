# DSH Science Skills Pack — 技能安装与验证记录

- 来源：Google Antigravity 官方 science plugins。1.2.0 按更新后的六个目录同步：chemistry、genomics、mass-spectrometry、science-overview、scientific-literature、structural-biology。
- 安装位置：`<PROJECT>\.dsh\skills\`（项目级根目录，rank 100，优先于用户级 `~/.dsh/skills`）
- 生效条件：DSH 以 `<PROJECT>` 为 cwd（无 `.git` 时 projectRoot 即 cwd）时自动发现
- 安装结果：六个来源共 82 个 bundle，去重后 **68 个**，加保留的 `android-cli`，本版共 **69 个技能**，全部通过 frontmatter 校验。

## 目录约定（DSH 的发现规则）

1. 只扫描 `<projectRoot>/.dsh/skills` 的**直接子项**：
   - 目录包：`<dir>/SKILL.md`（**不会递归**，所以 zip 里的 `chemistry/xxx/SKILL.md` 必须先拍平）
   - 扁平文件：`<name>.md`
2. skill 名取自 SKILL.md frontmatter 的 `name`，必须是 kebab-case（`^[a-z0-9]+(?:-[a-z0-9]+)*$`）；目录名不参与命名。
3. frontmatter 必须有 `name` 与 `description`；可选 `whenToUse`、`disable-model-invocation`、`user-invocable`、`metadata`。

因此安装时**保留原始目录名（snake_case）**，这样系列技能内部的相对引用
（如 `../rdkit_general/scripts/draw_molecules.py`、`../uniprot_database/SKILL.md`）在拍平后仍然成立。

## 去重（内容一致或同一上游技能，只保留一份）

| skill | 原始位置 | 处理 |
|---|---|---|
| `credentials` | chemistry / genomics / mass-spectrometry / scientific-literature / structural-biology | 保留一份，1.2.0 同步新版（环境变量优先 + Windows PowerShell 指引） |
| `uv` | 同上 5 个分类 | 保留一份 |
| `workflow-skill-creator` | 同上 5 个分类 | 保留一份 |
| `literature-search-openalex` | chemistry / scientific-literature | 保留一份，采用 scientific-literature 的 `polite-http>=0.1.4` 新版脚本 |
| `pubmed-database` | chemistry / scientific-literature | 保留一份，1.2.0 切换到 scientific-literature v1.1.0 新布局（2 篇新参考替代旧 8 篇） |

`android-cli` 来自 1.0.0，不在本轮的六个来源目录中，原样保留。

## 1.2.0 新增技能与适配

### 质谱（10 个，来自 mass-spectrometry）

| 技能 | 上游依赖/处理 |
|---|---|
| `adduct-mass` | `uv`；前体 m/z 与中性单同位素质量换算、ESI 加合物查询 |
| `spectrum-preprocessing` | `uv`（matchms）；MS2 峰表清洗与校验 |
| `gnps-spectral-search` | `uv`；GNPS2 fastMASST 在线检索；完整峰表会发往 UCSD 服务 |
| `mona-spectral-search` | `uv`；MoNA 在线取谱 + 本地 cosine 排序；预测谱不作为实验确证 |
| `sirius` | 固定 SIRIUS 6.2.2 + `ExtractTrees.jar`；上游自动安装仅 Linux x64，依赖 `unzip`，内置 JRE |
| `neutral-loss-lookup` | `uv`；纯本地匹配内置文献丢失表 |
| `metfrag` | 固定 MetFrag 2.6.11 JAR；需 Java 21+；`database-search` 查询 PubChem/Entrez |
| `magma` | MAGMa 1.3 上游源码/依赖；脚本已在 Windows 解除导入阻断并补计时器，但真实安装未联网验收 |
| `spectral-coverage` | `uv`；纯本地按峰数和强度计算覆盖率 |
| `rdkit-smiles-validation` | `uv`（RDKit）；纯本地校验并报告 SMILES 描述符 |

适配要点：10 个 `SKILL.md` 正文均为上游原样（已是宿主无关的 `uv run` CLI 指令）；仅 `magma`、`metfrag`、`sirius_setup.py` 三个脚本为解除 Windows 顶层 `fcntl` 阻断改为 `fcntl`/`msvcrt` 双实现（另 MetFrag 用 `os.replace`，MAGMa 用定时器回退），化学逻辑不改。

### 结构生物学（1 个，来自 structural-biology）

| 技能 | DSH 处理 |
|---|---|
| `alphafold-kinome` | SKILL.md 与 `scripts/af_kinome_cli.py` 上游原样；`uv` 依赖 `polite-http>=0.1.4`、`pyarrow`；宿主无关。默认访问 AFDB API，需遵守 CC BY-NC 4.0 非商业研究条款及 UniProt/EPSD 条款；首次使用按正文通知/记录许可文件。 |

## 1.1.0 引入的 DSH 适配（1.2.0 继续保留）

| 技能 | 上游依赖 | DSH 处理 |
|---|---|---|
| `citation-checker` | Antigravity Language Server（LLM 抽取/论断判定）+ `citations_viewer_mcp` | 抽取与论断判定由当前模型完成；`check_existence.py` 传 `--no_overwrite --no_llm` 复用模型写好的 `extraction.json`，再做 Crossref/OpenAlex 校验；结果用静态 `audit.html` |
| `citation-check-viewer` | `citations_viewer_mcp` 侧边栏 | 改为 `scripts/render_static_audit.py` 生成静态 HTML |
| `dataset-curator` | `curated-dataset-viewer` 侧边栏 | 查看器改静态页；多篇论文用 DSH 子代理分批 |
| `curated-dataset-viewer` | `dataset_viewer` MCP 侧边栏 | 改为 `scripts/render_static_viewer.py` 生成静态 HTML |
| `paper-finder` | 可选：Antigravity Language Server（出版商兜底） | 确定性下载逻辑保留；LLM 兜底不可用；1.2.0 修复非交互分支的 OpenAlex key 指引 |
| `paper-processing` | 无 | `view_file` → `read`，坐标保留 |
| `map-ncbi-taxonomy` / `map-uberon` | 无（LLM 由 agent 承担） | 脚本不变，语义匹配由当前模型完成 |

## 工具名适配（Antigravity → DSH）

上游原文中的旧工具名替换：

| 原工具名 | DSH 工具 | 主要涉及 |
|---|---|---|
| `view_file` | `read` | `cheminformatics_core`、`cheminformatics_doc2mol`、`cheminformatics_physics`、`rdkit_general`、`citation_checker`、`dataset_curator`、`paper_processing` 等 |
| `write_to_file` | `write` | `cheminformatics_core`、`rdkit_general` 及 references |
| `read_url_content` | `web_fetch` | `biomolecular_structure_viewer`、`citation_checker` 及 `web_search.md` |
| `search_web` | `web_search` | `citation_checker` 及 `web_search.md` |

同时删除只对 Antigravity 有意义的 `ArtifactMetadata` / `UserFacing`、`RequestFeedback` 调用参数，
改为「用 `write` 创建占位文件 → 运行脚本填充 → 在报告中链到 `<artifact_dir>/`」的 DSH 可执行表述。
`<artifact_dir>` 映射为项目内目录（引文核查默认 `<project>/artifacts/citation-check`）。

## 质谱与 AlphaFold Kinome 使用注意

- **先确认输入元数据**：质谱技能不能猜 MS level、前体 m/z、加合物与极性；缺失时应询问用户。谱库搜索、分子式、中性丢失与结构打分各有适用范围。
- **数据外发**：`gnps-spectral-search` 会把完整 MS2 峰表上传至 GNPS2；`mona-spectral-search` 向 MoNA API 发送峰表和前体窗口；`metfrag database-search` 向 PubChem/Entrez 发送质量/分子式等参数；`alphafold-kinome` 默认访问 AFDB API。其余本地脚本的网络访问仅用于首次解析 Python 依赖或按 `--auto_setup yes` 下载外部工具。
- **外部工具**：`metfrag` 需 Java 21+ 与固定版本 JAR；`sirius` 的自动安装只提供 Linux x64 包且版本已过上游支持期，原生 Windows 不能直接运行（请在 Linux/WSL 使用或自备受支持环境）；`magma` 的自动下载依赖 `curl`/其上游依赖，本次未联网实测。
- **许可与引用**：报告结果时按各技能要求声明工具版本、引用文献和数据条款；MoNA 预测谱（`in_silico`）只能作为预测匹配；GNPS/MoNA 记录的逐条许可可能含非商业等条件。

## 验证记录（1.2.0，2026-12-16）

- 69 个 `SKILL.md`：PyYAML/frontmatter 校验通过，name 唯一、kebab-case、description 非空；`MANIFEST.json` 与实际目录、文件数（432）和归一化字节数（7,855,160）一致。
- 194 个技能内 Python 文件通过 AST 语法解析（Python 3.13）；9 个 JSON 可解析；3 个 PowerShell 脚本无解析错误；`mcp/` 下 3 个 JavaScript 文件通过 `node --check`。
- 旧宿主工具名 `view_file` / `write_to_file` / `read_url_content` / `search_web` 在技能目录残留 0 处；未留下 `__pycache__`/`.pyc`/临时输出。
- 新质谱脚本离线验证：`adduct_mass.py`（`neutral-mass`、`list`）、`lookup_losses.py`、`compute_spectral_coverage.py` 用临时输出运行成功；`gnps_spectral_search`、`sirius_setup`、`sirius_fragmentation` 等 `--help` 通过；本机缺 RDKit 2026.9.1 / matchms 0.33.1 离线缓存，相关脚本及 MAGMa/MetFrag 的 `--help` 用桩模块或仅 AST/元数据校验。
- Windows 兼容：三个脚本的独占文件锁用子进程持锁 1.5s，父进程等待约 1.51s 后获取，释放后可立即重取；MAGMa 纯 Python CPU 循环在 `--timeout_s 1` 下约 1.02s 触发超时并写 `tool_failure` manifest。
- 结构生物学：12 个技能、18 个 Python 文件 AST 通过；16 个变更/新增脚本 `uv run --offline --python 3.13 ... --help` 通过；InterPro URL 编码、Reactome 布尔/引用回填/空 404、UniProt 输出路径/惰性写/分页合并等纯函数 mock 通过；`alphafold-kinome` 用合成 CSV 夹具离线测试 site/sites/protein/kinase 与错误路径通过。
- 科学文献：两个静态查看器用样例数据 `uv run --offline` 生成 HTML，内嵌数据往返、转义与内嵌 JS 语法检查通过；`pubmed_api._post` 离线桩确认 api_key 仅在 URL query，HTTP 错误 endpoint 去掉 query；受影响相对链接可解析。
- Mol\* MCP（保留版）：在隔离 cwd 与临时数据目录，stdio `initialize` → serverInfo `science-sidecar-mcp 1.0.0`；`tools/list` 9 个工具；无 `conversationId` 的 `get_state`、`load_structure`、`highlight_region` 成功，`server.cjs` 的 `/api/state?conversationId=dsh` 同步读到变更。未修改 MCP 文件。
- **未做的联网/环境验证**：没有运行 `uv` 联网安装、下载 SIRIUS/MetFrag/MAGMa、真实 Java/Python 化学计算、GNPS/MoNA/PubChem/NCBI 等在线 API 回归或浏览器端 Mol\* 端到端渲染；这些由目标环境验收。

## API Key 现状

**无 key 也能正常跑**：`literature-search-openalex`（共享配额）、`pubmed-database`、`openfda-database`、`pubchem-database`、`clinvar-database`、`paper-finder`（PMC/arXiv 渠道）、`map-*`、全部新增质谱技能与 `alphafold-kinome`（公开接口，受使用条款/速率限制）。

**建议配置**：`OPENALEX_API_KEY`（citation-checker / paper-finder / openalex 检索提额，免费）。

**真正必须 key**：`alphagenome-*`（`ALPHAGENOME_API_KEY`）、`cheminformatics-cofolding` 的 Boltz 推理（`BOLTZ_API_KEY`）、`cheminformatics-core` 的采购报价（`chemspace_api_key` / `molport_api_key` / `MCULE_API_KEY`）。
`NCBI_API_KEY`、`NCBI_EMAIL`、`USER_EMAIL`、`FDA_API_KEY`、`CROSSREF_API_KEY` 均为提额/礼貌用法，可选。

安全写法（输入不回显）：参照 README 五、API Key 一节；`skills/credentials/SKILL.md` 的 1.2.0 新版同时提供 Bash 与 Windows PowerShell 指引。

> AlphaGenome 的 `pyproject.toml` 要求 `requires-python = ">=3.14"`，本机 3.12/3.13 可用
> `uv run --no-project --python 3.13 --with alphagenome --with absl-py --with python-dotenv --with tabulate --with anndata --with polars scripts/alphagenome_atlas_avi.py ...` 绕过项目 pin。

## 已知限制

- `citation-checker` 的 LLM 步骤由当前模型承担：长参考文献表更慢、更耗 token；脚本内 `--parse_model` / `--compare_model` / `--claim_model` 在 DSH 下不生效。
- 引文/数据集查看器是静态 HTML：无实时 Pipeline、无 PDF 页码高亮、无 `sidecar://` 链接；重新渲染即更新。
- `paper-finder` 的出版商落地页 LLM 兜底不可用，少数只提供 HTML 落地页的 PDF 可能下载失败。
- `dataset-curator` 的大批量抽取依赖 DSH 子代理（Agent Teams / `subagent`）。
- `biomolecular-structure-viewer` 的三维面板仍是独立本地网页（见 VIEWER-FEASIBILITY.md），需要 Node 宿主常驻。上游 1.2.0 的新版 MCP 依赖 Antigravity relay，本包暂沿用兼容旧版。
- `uniprot-database` 的新版上游 SKILL 仍引用 `references/sparql_examples.md`；仓库保留该参考文件以满足文档链接。
- `sirius` 的自动安装/运行仅支持 Linux x64（依赖 `unzip`）；`android-cli` 需要单独安装 `android` CLI；`alphafold-kinome` 仅支持 Ser/Thr 磷酸化位点，不支持 Tyr 或 de novo 序列，并受预测数据非商业条款约束。
- 技能正文中的 `.licenses/<skill>_LICENSE.txt` 首启提示、引用规范仍需按技能说明执行。

## 卸载 / 裁剪

删除 `<PROJECT>\.dsh\skills\<dir>` 即可；会话目录会在下一次 pre-step 自动刷新。69 个技能会增加每步的技能目录开销，如只需部分能力，删掉无关目录即可。

## 备注

`.dsh/` 位于工作区内，若后续 `git init`，建议把 `.dsh/` 加入 `.gitignore`（脚本/二进制较多）。
