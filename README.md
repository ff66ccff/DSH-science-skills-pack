# DSH Science Skills Pack v1.2.0

面向 **DeepSeek Harness (DSH)** 的科研技能包：

- **69 个技能**：化学信息学、基因组、文献检索与数据抽取、质谱、结构生物学（源：Google Antigravity science plugins）
- **1 个 Mol\* 三维结构查看器 MCP**：已去除 Antigravity 宿主依赖，可在 DSH 中直接使用
- **2 个静态查看器**：引文核查报告（`audit.html`）与数据集表格（`dataset_viewer.html`），无需 Antigravity 宿主

装完之后，模型可以查 PubChem/ChEMBL/PubMed/ClinVar/PDB/UniProt 等数据库、算 RDKit 描述符、跑 PyMOL 渲染、
做 MS2 谱图预处理、加合物质量换算、GNPS/MoNA 谱库检索、SIRIUS 分子式预测、MetFrag 候选排序与 MAGMa 碎片注释、
用 AlphaFold Kinome 查询激酶-底物预测；还可以把结构丢进交互式 3D 查看器，核查参考文献真伪、逐条核对论断是否有原文支撑，
并把论文里的表格抽成带出处的结构化数据集。

> 仓库：<https://github.com/ff66ccff/DSH-science-skills-pack>　·　许可证：[CC BY-NC 4.0](LICENSE)（署名 · 非商业）

---

## 一、前置条件

| 依赖 | 用途 | 检查 |
|---|---|---|
| DSH 桌面端 | 运行环境 | 能正常打开会话 |
| Node.js | MCP 服务器 + 查看器宿主 | `node --version` |
| uv | 大部分 Python 技能脚本用它自动装依赖 | `uv --version`（https://docs.astral.sh/uv/） |
| 网络 | 技能访问公开数据库；查看器从 jsdelivr 载入 Mol\* | 能打开网页即可 |

> 没有 uv 也能用，但需要自己 `pip install` 脚本里声明的依赖。

> **质谱与 AlphaFold Kinome 补充**：质谱技能的基础脚本通过 `uv` 运行；`sirius`、`metfrag`、`magma` 的固定版本外部工具可在首次使用时由脚本按需下载（`--auto_setup yes`），其中 MetFrag 还需要 Java 21+。SIRIUS 上游仅提供 Linux x64 构建（内置 JRE，解压依赖 `unzip`），原生 Windows 无法直接运行；本版只修复了其包装脚本的 Windows 导入阻断，SIRIUS 请在 Linux/WSL 环境使用。`alphafold-kinome` 通过 `uv` 安装 `polite-http`、`pyarrow`，默认查询 AlphaFold Database 公共 API，使用前须阅读并接受上游的 CC BY-NC 4.0 非商业研究条款。完整限制与许可说明以各技能正文为准。

---

## 二、一键安装（推荐）

**方式 A：git clone（便于更新）**

```powershell
git clone https://github.com/ff66ccff/DSH-science-skills-pack.git D:\tools\DSH-science-skills-pack
```

**方式 B：下载 zip**，解压到任意位置（下例为 `D:\tools\dsh-science-skills-pack`）。

然后：

1. 打开 PowerShell，**cd 到你要使用技能的项目目录**
2. 运行：

```powershell
powershell -ExecutionPolicy Bypass -File D:\tools\dsh-science-skills-pack\scripts\install.ps1
```

安装脚本会：

| 目标 | 内容 |
|---|---|
| `<项目>\.dsh\skills\` | 69 个技能（项目级，只对当前工作区生效） |
| `<项目>\.dsh\mcp\biomolecular_structure_viewer\` | 已打补丁的 MCP 服务器 |
| `<项目>\.dsh\biomolecular-viewer\` | 查看器状态目录（结构文件放这里） |
| `%USERPROFILE%\.dsh\cordis.patch.yml` | 追加 MCP 配置（自动备份原文件） |

常用参数：

```powershell
# 装到指定项目
... install.ps1 -Project D:\my-project

# 只装技能，不配置 MCP
... install.ps1 -SkipMcp

# 只配 MCP，不动技能
... install.ps1 -SkipSkills
```

4. **完全退出并重启 DSH**（配置在启动时加载）
5. 新会话里说一句「列出结构查看器有哪些工具」验证

---

## 三、手动安装

不想跑脚本时，三步等价操作：

```powershell
# 1) 技能：复制到项目级目录
New-Item -ItemType Directory -Force '<项目>\.dsh\skills'
Copy-Item .\skills\* '<项目>\.dsh\skills\' -Recurse -Force

# 2) MCP：复制服务器
Copy-Item .\mcp\biomolecular_structure_viewer '<项目>\.dsh\mcp\biomolecular_structure_viewer' -Recurse -Force

# 3) 配置：把 config\cordis.patch.snippet.yml 的内容追加到
#    %USERPROFILE%\.dsh\cordis.patch.yml，并把 <MCP_DIR>/<PROJECT> 换成真实路径
```

---

## 四、使用三维结构查看器

1. 启动宿主（**保持窗口开着**）：

```powershell
powershell -ExecutionPolicy Bypass -File D:\tools\dsh-science-skills-pack\scripts\start-viewer.ps1
```

2. 浏览器打开：<http://127.0.0.1:7793/?conversationId=dsh>

3. 把结构文件（`.pdb` / `.cif` / `.mmcif`）放到：
   `<项目>\.dsh\biomolecular-viewer\brain\dsh\`

4. 对模型说：

   > 把 1crn.pdb 加载到结构查看器，用 cartoon 显示，并把 His12 高亮成蓝色

   模型会调用 `mcp__structure_viewer__load_structure` / `highlight_region` 等工具，页面自动刷新。

可用工具（9 个）：`get_state`、`load_structure`、`highlight_region`、`annotate_region`、`remove_annotation`、`set_representation`、`set_overlays`、`clear_highlights`、`clear_annotations`。

> 端口被占用时用 `start-viewer.ps1 -Port 7794`，并用新端口打开页面。

---

## 五、API Key（可选）

绝大多数技能用公开 API，**无需 key**。以下功能需要凭证，写到 `%USERPROFILE%\.env`：

| 变量 | 影响的技能 |
|---|---|
| `ALPHAGENOME_API_KEY` | alphagenome 三个技能（需在 DeepMind 页面申请免费 key） |
| `BOLTZ_API_KEY` | cheminformatics-cofolding 的 Boltz 推理 |
| `MCULE_API_KEY` / `chemspace_api_key` / `molport_api_key` | 化合物采购报价 |
| `NCBI_API_KEY` / `NCBI_EMAIL` / `USER_EMAIL` | 提升 NCBI 限额、礼貌标识（可选） |
| `OPENALEX_API_KEY` / `FDA_API_KEY` | 提升配额（可选；citation-checker / paper-finder 用到 OpenAlex） |
| `CROSSREF_API_KEY` | citation-checker 的 Crossref 请求（可选，通常不需要） |

安全写法（输入不回显，也不会进对话）：

```powershell
$envFile = Join-Path $HOME ".env"
$sec = Read-Host -AsSecureString "Enter ALPHAGENOME_API_KEY (input hidden)"
$key = [System.Net.NetworkCredential]::new("", $sec).Password
$keep = if (Test-Path $envFile) { Get-Content $envFile | Where-Object { $_ -notmatch '^ALPHAGENOME_API_KEY=' } } else { @() }
($keep + "ALPHAGENOME_API_KEY=$key") | Set-Content -Path $envFile -Encoding ascii
Remove-Variable sec, key
```

---

## 六、验证清单

- [ ] 重启 DSH 后，模型工具列表里出现 `mcp__structure_viewer__get_state`
- [ ] `start-viewer.ps1` 启动后，浏览器能打开查看器页面
- [ ] 页面上传/加载 `1crn.pdb` 能看到 CRAMBIN 的 cartoon 结构
- [ ] 让模型跑一个数据库技能，例如「查 PubChem 里 aspirin 的 CID」
- [ ] 让模型跑一个本地计算技能，例如「用 RDKit 画 aspirin 的 2D 结构」
- [ ] 让模型跑一个质谱基础技能，例如「用 adduct-mass 把 [M-H]- 的 m/z 395.1387 换算成中性单同位素质量」
- [ ] 给模型一篇带参考文献的论文，说「核查这些引用是否真实」，得到 `audit.html` 与一份结论摘要
- [ ] 让模型用 `dataset-curator` 从一篇开放获取论文抽一张表，得到 `dataset_viewer.html` 与带 `provenance` 的 JSON

---

## 七、目录结构

```
dsh-science-skills-pack-1.2.0/
├── README.md                  # 本文件
├── MANIFEST.json              # 技能清单（名称/目录）
├── THIRD_PARTY_NOTICES.md     # 第三方内容、许可与工具/数据条款
├── licenses/                  # 上游 science skills 的 Apache-2.0 许可文本
├── skills/                    # 69 个技能，复制到 <项目>/.dsh/skills
├── mcp/
│   └── biomolecular_structure_viewer/   # 已打补丁的 MCP + Mol* UI
├── scripts/
│   ├── install.ps1            # 一键安装
│   ├── start-viewer.ps1       # 启动 3D 查看器宿主
│   └── uninstall.ps1          # 卸载（可保留技能）
├── config/
│   └── cordis.patch.snippet.yml   # 手动配置模板
└── docs/
    ├── SKILLS-INSTALL.md      # 技能包安装/验证细节、工具名映射
    ├── VIEWER-FEASIBILITY.md  # 查看器 MCP 与静态查看器的改造记录
    └── CHANGELOG.md           # 版本变更记录（1.0.0 → 1.2.0）
```

---

## 八、卸载

```powershell
# 移除 MCP 配置条目（会先备份 cordis.patch.yml）
... uninstall.ps1

# 同时删除项目里的技能与 MCP 目录
... uninstall.ps1 -RemoveFiles
```

技能是纯文件，也可以直接删 `<项目>\.dsh\skills` 下对应目录。

---

## 九、已知限制 / FAQ

**Q: 重启后看不到 MCP 工具？**
检查 `%USERPROFILE%\.dsh\cordis.patch.yml` 是否有 `mcp-structure-viewer` 条目、
`node` 是否在 PATH、以及 DSH 日志里有没有 `dsh-mcp-client` 的报错。

**Q: Alphagenome 技能报 `requires-python >=3.14`？**
这两个技能的 `pyproject.toml` 要求 3.14，而 `uv` 需要从 GitHub 下载解释器。本机是 3.12/3.13 时用：

```powershell
uv run --no-project --python 3.13 --with alphagenome --with absl-py --with python-dotenv --with tabulate --with anndata --with polars scripts\alphagenome_atlas_avi.py --help
```

**Q: 查看器页面白屏？**
Mol\* 从 jsdelivr CDN 加载，需要外网；离线环境无法使用（可改用 PyMOL 技能出 PNG）。

**Q: 查看器不是 DSH 侧边栏？**
是的，它是独立的本地网页。要做成原生面板需要写 DSH 客户端插件（见 docs/VIEWER-FEASIBILITY.md）。

**Q: 多个会话同时用查看器？**
`conversationId` 固定为 `dsh`，所有会话共享同一份视图状态。

**Q: `citation-checker` 会不会把内容发给外部模型？**
不会。上游版本通过 Antigravity Language Server 调模型；DSH 没有该服务，所以参考文献/论断抽取与
「论断是否有原文支撑」的判定由当前 DSH 模型完成，Crossref/OpenAlex 查询、PDF 转文本、JSON Schema
校验仍由脚本完成。脚本里的 `--parse_model` / `--claim_model` 等参数在 DSH 下不生效。

**Q: 引文查看器 / 数据集查看器在哪？**
这两个上游技能依赖 Antigravity 侧边栏，本包改成静态 HTML：引文技能产出 `<artifact_dir>/audit.html`，
数据集技能产出 `dataset_viewer.html`（支持搜索、排序、CSV 导出、出处引用展开）。没有实时 Pipeline、
没有 PDF 页码高亮跳转、没有 `sidecar://` 链接。

**Q: `dataset-curator` 处理很多篇论文时怎么办？**
用 DSH 的子代理（Agent Teams / `subagent`）分批：每批 2–5 篇、并发 5–15 个，每个子代理只写自己的
`curation_outputs/<paper_id>.json`，最后由主代理合并。详见该技能第 3 节。

**Q: `paper-finder` 有些出版商 PDF 下不下来？**
上游对出版商落地页有一层 LLM 兜底（同样依赖 Antigravity Language Server）。DSH 下这层不可用，
其余渠道（OpenAlex、PMC、arXiv、Unpaywall）正常；拿不到时按技能说明换标识符重试即可。

---

## 十、来源与改动

- 技能来源：Google Antigravity 官方 science plugins —— chemistry / genomics / mass-spectrometry / science-overview / scientific-literature / structural-biology，以及 1.0.0 已收录的 android-cli。1.2.0 按这六个更新后的目录同步。
- 1.2.0 新增 11 个技能：质谱 `adduct-mass`、`spectrum-preprocessing`、`gnps-spectral-search`、`mona-spectral-search`、`sirius`、`neutral-loss-lookup`、`metfrag`、`magma`、`spectral-coverage`、`rdkit-smiles-validation`，以及结构生物学 `alphafold-kinome`。
- 去重口径：六个来源共 82 个 bundle；`credentials` / `uv` / `workflow-skill-creator` 各在 5 个插件中重复，`literature-search-openalex` / `pubmed-database` 各在 2 个插件中重复，去重后 68 个，加保留的 `android-cli` 共 69 个。
- 1.2.0 上游同步：OpenAlex 依赖 pin；PubMed 切换到 scientific-literature v1.1.0 的新布局（api_key 改放 URL query、两篇新参考文档）；paper-finder 的非交互说明改用 `OPENALEX_API_KEY`；credentials 新增环境变量优先检查与 Windows PowerShell 安全输入；结构生物学的 InterPro、PDB、Reactome、STRING、UniProt 脚本/文档更新及多处 `polite-http>=0.1.4` pin。逐项见 [docs/CHANGELOG.md](docs/CHANGELOG.md)。
- 质谱的 DSH/Windows 适配：`magma`、`metfrag`、`sirius_setup` 的 `fcntl` 独占锁改为 POSIX/Windows 双实现；MetFrag 用 `os.replace` 落盘；MAGMa 在 Windows 用定时器触发现有超时失败路径。SIRIUS 的外部程序自动安装仍只支持 Linux x64；`alphafold-kinome` 与全部质谱 SKILL 正文保持上游内容。
- 既有的 DSH 定制继续保留：
  - Antigravity 工具名 → DSH 工具名：`view_file` → `read`、`write_to_file` → `write`、`read_url_content` → `web_fetch`、`search_web` → `web_search`；移除 `ArtifactMetadata` / `UserFacing` 等宿主专属参数。
  - citation-checker 的抽取 / 论断判定由当前 DSH 模型完成（脚本保留 Crossref/OpenAlex 校验、PDF→Markdown、Schema 校验）；paper-finder 的出版商 LLM 兜底标注为不可用。
  - citation-check-viewer / curated-dataset-viewer 使用本包自带的静态 HTML 渲染脚本（`audit.html` / `dataset_viewer.html`）；`<artifact_dir>` 映射为项目内目录（引文核查默认 `<项目>/artifacts/citation-check`）。
  - `biomolecular-structure-viewer` 保留 DSH 本地网页使用章节。
- Mol\* 查看器 MCP：上游新版 `structural-biology/sidecars/biomolecular_structure_viewer` 改为依赖 `PLUGIN_DATA` 和 Antigravity `_meta` 会话 ID 的 HTTP relay，在 DSH 现有配置下无法调用工具或读取状态。因此本版保留既有 DSH 补丁版（`conversationScoped: false`、`BIOMOLECULAR_VIEWER_DATA_DIR`、本地离线状态 + HTTP/SSE），没有用上游新版覆盖或混搭前端。
- 历史版本：1.0.0 首次发布 50 个技能 + MCP；1.1.0 新增 8 个文献/数据抽取技能并引入两个静态查看器。详见 [docs/CHANGELOG.md](docs/CHANGELOG.md)。

---

## 十一、许可证

本仓库原创的打包结构、安装脚本、文档与 DSH 原创适配以
**[Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](LICENSE)** 发布，
Copyright (c) 2026 ff66ccff。第三方上游内容的原有许可与权利不受本仓库 LICENSE 影响，详见下文与 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

你可以自由地共享和改编，但必须：

- **署名**：注明来源与本仓库链接，并说明是否做了修改；
- **非商业**：不得将本作品用于商业目的。

完整法律条款见 [LICENSE](LICENSE)。

### 第三方内容与署名

- `skills/` 中的技能内容源自 Google Antigravity 官方 science plugins（chemistry、genomics、mass-spectrometry、
  science-overview、scientific-literature、structural-biology）及 android-cli，版权归 Google 所有。
  上游各插件以 Apache License 2.0 发布，许可副本见 [licenses/google-science-skills-Apache-2.0.txt](licenses/google-science-skills-Apache-2.0.txt)。
  本仓库做了拍平、去重、工具名适配（`view_file` → `read`、`write_to_file` → `write`、`read_url_content` → `web_fetch`、
  `search_web` → `web_search`）、DSH 使用说明、Windows 兼容修复与文档补充，修改摘要见变更记录。
- 上游 `mass-spectrometry` README 另说明：其软件采用 Apache 2.0、其他材料采用 CC BY 4.0；第三方工具、服务与谱库记录仍遵循各自条款（例如 MoNA/GNPS 记录可能有逐条许可）。完整说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
- `citation_check_viewer/scripts/render_static_audit.py` 与
  `curated_dataset_viewer/scripts/render_static_viewer.py` 是本仓库为 DSH 编写的静态查看器，
  用于替代 Antigravity 侧边栏，随本仓库以 CC BY-NC 4.0 发布；技能正文仍来自上游。
- `mcp/biomolecular_structure_viewer/` 同样来自该插件体系（作者 Google，Apache License 2.0）。本仓库做了脱离
  Antigravity 宿主的最小改动：关闭会话强绑定（`conversationScoped: false`）、数据目录支持
  `BIOMOLECULAR_VIEWER_DATA_DIR` 与项目内默认路径。
- 运行时依赖（Mol\* / PDBe Mol\*、PyMOL、RDKit、uv、matchms、SIRIUS、MetFrag、MAGMa、pyarrow 等）遵循各自许可证；`alphafold-kinome` 预测数据还受 AlphaFold Database / UniProt / EPSD 的非商业研究条款约束。

商业使用请联系上游权利人获取授权。
