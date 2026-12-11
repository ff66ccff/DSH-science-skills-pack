# DSH Science Skills Pack — 技能安装与验证记录

- 来源：Google Antigravity 官方 science plugins，1.1.0 按更新后的 68 个 skill bundle 同步。
- 安装位置：`<PROJECT>\.dsh\skills\`（项目级根目录，rank 100，优先于用户级 `~/.dsh/skills`）
- 生效条件：DSH 以 `<PROJECT>` 为 cwd（无 `.git` 时 projectRoot 即 cwd）时自动发现
- 安装结果：68 个 bundle 去重后 **58 个 skills**（57 个科学技能 + `android-cli`），全部通过 frontmatter 校验

## 目录约定（DSH 的发现规则）

1. 只扫描 `<projectRoot>/.dsh/skills` 的**直接子项**：
   - 目录包：`<dir>/SKILL.md`（**不会递归**，所以 zip 里的 `chemistry/xxx/SKILL.md` 必须先拍平）
   - 扁平文件：`<name>.md`
2. skill 名取自 SKILL.md frontmatter 的 `name`，必须是 kebab-case（`^[a-z0-9]+(?:-[a-z0-9]+)*$`）；目录名不参与命名。
3. frontmatter 必须有 `name` 与 `description`；可选 `whenToUse`、`disable-model-invocation`、`user-invocable`、`metadata`。

因此安装时**保留原始目录名（snake_case）**，这样化学系列技能内部的相对引用
（如 `../rdkit_general/scripts/draw_molecules.py`）在拍平后仍然成立。

## 去重（内容逐字节相同，只保留一份）

| skill | 原始位置 |
|---|---|
| credentials | chemistry / genomics / scientific-literature / structural-biology |
| uv | 同上 4 个分类 |
| workflow-skill-creator | 同上 4 个分类 |
| literature-search-openalex | chemistry / scientific-literature |
| pubmed-database | chemistry / scientific-literature |

## 1.1.0 新增技能与 DSH 适配

| 技能 | 上游依赖 | DSH 处理 |
|---|---|---|
| `citation-checker` | Antigravity Language Server（LLM 抽取/论断判定）+ `citations_viewer_mcp` | 抽取与论断判定由当前模型完成；`check_existence.py` 传 `--no_overwrite --no_llm` 复用模型写好的 `extraction.json`，再做 Crossref/OpenAlex 校验；结果用静态 `audit.html` |
| `citation-check-viewer` | `citations_viewer_mcp` 侧边栏 | 改为 `scripts/render_static_audit.py` 生成静态 HTML |
| `dataset-curator` | `curated-dataset-viewer` 侧边栏 | 查看器改静态页；多篇论文用 DSH 子代理分批 |
| `curated-dataset-viewer` | `dataset_viewer` MCP 侧边栏 | 改为 `scripts/render_static_viewer.py` 生成静态 HTML |
| `paper-finder` | 可选：Antigravity Language Server（出版商兜底） | 确定性下载逻辑保留；LLM 兜底不可用 |
| `paper-processing` | 无 | `view_file` → `read`，坐标保留 |
| `map-ncbi-taxonomy` / `map-uberon` | 无（LLM 由 agent 承担） | 脚本不变，语义匹配由当前模型完成 |

## 工具名适配（Antigravity → DSH）

上游原文共 11 个文件、约 23 处旧工具名，全部替换；发布前复核残留为 0。

| 原工具名 | DSH 工具 | 上游处数 |
|---|---|---|
| `view_file` | `read` | 7 处 / 6 文件（cheminformatics_core、doc2mol、physics、citation_checker/web_search、dataset_curator、paper_processing） |
| `write_to_file` | `write` | 4 处 / 4 文件（cheminformatics_core、rdkit_general 及 2 个 references） |
| `read_url_content` | `web_fetch` | 8 处 / 3 文件（biomolecular_structure_viewer、citation_checker 及其 web_search.md） |
| `search_web` | `web_search` | 4 处 / 2 文件（citation_checker 及其 web_search.md） |

同时删除只对 Antigravity 有意义的调用参数（`ArtifactMetadata={...}`、`(UserFacing: True)`），
改为「用 `write` 创建占位文件 → 运行脚本填充 → 在报告中链到 `<artifact_dir>/`」的 DSH 可执行表述。
`<artifact_dir>` 在 DSH 中映射为项目内目录（引文核查默认 `<project>/artifacts/citation-check`）。

## 验证记录（1.1.0）

- `skill` 工具加载（1.0.0 已验证，skill 目录结构未变）：`uv` 返回正文，`resourceBase` = `<PROJECT>\.dsh\skills\uv`。
- 58 个 `SKILL.md`：name 唯一且 kebab-case、description 非空、目录名与引用保持一致。
- 全部 Python 脚本 `compileall`（Python 3.12.14）通过；PEP 723 依赖仍由 `uv run` 自动安装。
- `citation-checker` 端到端实测（无 Antigravity Language Server）：模型手写 `extraction.json` +
  `check_existence.py --no_overwrite --no_llm` → Crossref/OpenAlex 命中、`verification.json` 通过
  `verification.schema.json` 校验（14.1s；确定性比较会把「只列前两位作者」判成 authors 不匹配，
  按新加的「Review deterministic verdicts」步骤改成 `partial` 后状态为 `MINOR_INCONSISTENCY`，校验通过）。
- 两个静态查看器用样例数据实测（`uv run .../render_static_audit.py`、`render_static_viewer.py`）：
  生成 HTML、内嵌数据正确、CSV 导出与筛选列正常渲染。
- 真实脚本调用（1.0.0 已测，本版未改动相关代码）：
  - `uv run pubchem_api.py resolve --name aspirin` → CID 2244 / InChIKey BSYNRYMUTXBXSQ-UHFFFAOYSA-N
  - `uv run draw_molecules.py --smiles 'CC(=O)OC1=CC=CC=C1C(=O)O' --output ...` → 2D PNG
  - `pymol` 渲染 1CRN → PNG + `.pse`（见 1.0.0 验证记录）
- 本版未逐一联网复测全部数据库技能；arXiv/openFDA 等属于上游代码更新，已通过语法检查。

## API Key 现状

**无 key 也能正常跑**：`literature-search-openalex`（共享配额）、`pubmed-database`、`openfda-database`、
`pubchem-database`、`clinvar-database`、`paper-finder`（PMC/arXiv 渠道）、`map-*`。

**建议配置**：`OPENALEX_API_KEY`（citation-checker / paper-finder / openalex 检索提额，免费）。

**真正必须 key**：`alphagenome-*`（`ALPHAGENOME_API_KEY`）、`cheminformatics-cofolding` 的 Boltz 推理（`BOLTZ_API_KEY`）、
`cheminformatics-core` 的采购报价（`chemspace_api_key` / `molport_api_key` / `MCULE_API_KEY`）。
`NCBI_API_KEY`、`NCBI_EMAIL`、`USER_EMAIL`、`FDA_API_KEY`、`CROSSREF_API_KEY` 均为提额/礼貌用法，可选。

安全写法（输入不回显）：参照 README 五、API Key 一节。

> AlphaGenome 的 `pyproject.toml` 要求 `requires-python = ">=3.14"`，本机 3.12/3.13 可用
> `uv run --no-project --python 3.13 --with alphagenome --with absl-py --with python-dotenv --with tabulate --with anndata --with polars scripts/alphagenome_atlas_avi.py ...` 绕过项目 pin。

## 已知限制

- `citation-checker` 的 LLM 步骤由当前模型承担：长参考文献表更慢、更耗 token；脚本内的 `--parse_model`
  / `--compare_model` / `--claim_model` 在 DSH 下不生效。
- 引文/数据集查看器是静态 HTML：无实时 Pipeline、无 PDF 页码高亮、无 `sidecar://` 链接；重新渲染即更新。
- `paper-finder` 的出版商落地页 LLM 兜底不可用，少数只提供 HTML 落地页的 PDF 可能下载失败。
- `dataset-curator` 的大批量抽取依赖 DSH 子代理（Agent Teams / `subagent`）。
- `biomolecular-structure-viewer` 的 3D 面板仍是独立本地网页（见 VIEWER-FEASIBILITY.md），需要 Node 宿主常驻。
- `android-cli` 需要单独安装 `android` CLI。
- 技能正文中的 `.licenses/<skill>_LICENSE.txt` 首启提示、引用规范仍需按技能说明执行。

## 卸载 / 裁剪

删除 `<PROJECT>\.dsh\skills\<dir>` 即可；会话目录会在下一次 pre-step 自动刷新。
58 个技能约给每步增加 20.1k 字符（≈5.0k tokens）的目录开销，如只需部分能力，删掉无关目录即可。

## 备注

`.dsh/` 位于工作区内，若后续 `git init`，建议把 `.dsh/` 加入 `.gitignore`（脚本/二进制较多）。
