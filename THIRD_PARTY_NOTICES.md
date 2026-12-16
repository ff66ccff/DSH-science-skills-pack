# 第三方内容与许可说明

本仓库包含来自 Google Antigravity 官方 science plugins 的技能内容，以及 ff66ccff 为 DeepSeek Harness (DSH) 编写的打包、适配和文档。

## Google science skills

- **来源**：Google Antigravity science plugins（chemistry、genomics、mass-spectrometry、science-overview、scientific-literature、structural-biology），以及 1.0.0 收录的 android-cli。
- **版权**：Copyright 2026 Google LLC。
- **上游许可**：上游各插件根目录随附 Apache License 2.0；本仓库在 [`licenses/google-science-skills-Apache-2.0.txt`](licenses/google-science-skills-Apache-2.0.txt) 保留其副本。
- **上游补充说明**：`mass-spectrometry` 上游 README 同时说明其软件采用 Apache 2.0、其他材料采用 CC BY 4.0；访问的第三方工具与数据库有各自许可。各技能的 `SKILL.md` 及上游 README 中的引用与条款仍应遵守。
- **本仓库的修改**：把各插件 `skills/` 目录拍平到同一 `skills/` 目录，去重，并做 DSH 工具名、静态查看器、模型步骤与本地运行说明适配。修改摘要见 [docs/CHANGELOG.md](docs/CHANGELOG.md)。

## 第三方工具、服务与数据

- 技能脚本使用或查询的 RDKit、PyMOL、Mol*、AlphaFold/AlphaGenome、GNPS/GNPS2、MoNA、SIRIUS、MetFrag、MAGMa、PubChem、UniProt、PDB 等工具、服务与数据库，遵循各自许可、引用规范、数据条款和速率限制。
- 质谱技能中，GNPS、MoNA 的检索记录可能带有逐条许可证（如署名、相同方式共享或非商业条款）；SIRIUS、MetFrag、MAGMa 为独立的上游软件，按需下载前请阅读对应技能列出的许可与风险说明。
- 本说明不改变任何第三方权利；本仓库 [LICENSE](LICENSE) 适用于本项目原创部分，不能替代上述第三方许可。
