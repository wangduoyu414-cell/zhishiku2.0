# 企业 AI 业务知识库

本项目保存 **256 篇完整业务正文**：两包原始材料重建的246篇，加上4篇经营判断补充、1篇发展选择主文及5篇 AI 经营改造与服务商交付研究补充；同时维护企业 AI 服务、内容创作两条 Skill、校验工具和实施证据。WeKnora 提供原生知识检索，Skill 提供工作方法，Agent 结合当前客户材料完成分析、方案、培训或内容。

## 从这里开始

- [企业经营知识底座·阶段1成果](knowledge-source/research/企业经营知识底座/00_总览与下一步.md)：1,218项术语归属、106项指标、40种方法与后续正文计划；研究材料尚未计入正式正文或同步WeKnora。

- [项目工作约定](AGENTS.md)：稳定的用户要求、业务范围与完成标准；当前状态另看执行进度。
- [日常使用说明](analysis/WeKnora日常使用说明.md)：怎样把当前工作交给 Agent，怎样查阅和使用知识。
- [现场速查](knowledge-source/guides/现场速查.md)：财务、行政及其他常见工作的35个本地入口；每行写成果、先谈条件、问法与正文，不计入256篇正文。
- [全库目录](knowledge-source/guides/全库目录.md)：256篇正文的自动导航视图，链接回维护源；用`python3 tools/build_knowledge_catalog.py --write`生成、`--check`检查当前性。目录摘录不代替正文，未作为业务文章同步入库。
- [当前正文](knowledge-source/current)：186 篇场景、54 篇框架、16 卷培训与专业详解。
- [原始材料](knowledge-source/original)：287个必需资料文件及原图，含经营判断手册、逐篇审计报告与经营研究增补包的9个原始文件；输入清单另记录1个仅留本机的 macOS `.DS_Store`，共288项。重建不覆盖资料原件。
- [服务 Skill](.agents/skills/enterprise-ai-service-advisor/SKILL.md)与[内容 Skill](.agents/skills/enterprise-ai-content-dialogue/SKILL.md)：两条业务工作入口。
- [执行进度](analysis/实施进度.md)、[全量验收](analysis/知识库全量重建与入库验收_20260929.md)与[最近续查](analysis/日常使用续查_20260929.json)：当前版本、完成范围及验证限制。

原迁移验收范围是两包材料的246篇。2026-10-05另补4篇并定点修订12篇，原迁移身份与历史验收保持，见[经营判断补强审校](analysis/经营判断补强审校_20261005.json)及[本批验收与使用成果](evaluation/business-judgment-20261005/验收与使用说明.md)。不把旧项目其他历史资料一并宣称为完成等效迁移。旧 `knowledge/`、`editorial/`、部分旧文档及来源子模块已从当前工作树移除，旧内容保留在 [268605f 版本](https://github.com/wangduoyu414-cell/zhishiku2.0/tree/268605f2f564168961a107b7573174534fa82d56)及更早历史中。

其后按单篇试用范围新增[发展选择、业务迁移与能力形成](knowledge-source/current/框架正文/发展选择、业务迁移与能力形成.md)，承接机会生成、迁移障碍、学习与合作、成本容量现金以及有限验证。原250篇与两条Skill保持，来源及首稿问题修订见[主文审校](analysis/发展选择主文审校_20261005.json)。使用现有Skill及原生知识生成的[企业经营研究参考](evaluation/development-choice-20261005/企业经营研究参考.md)及[验收说明](evaluation/development-choice-20261005/验收说明.md)已完成。增补包完整归档不代表包内所有方向都已实施。

本批新增五篇 AI 经营改造与服务商交付框架，分别补足现场诊断协议、跨行业组织重构、开源优先架构、服务方交付系统和受控智能体试点；新增内容仍需结合客户真实证据、授权和专业审核使用。

## 目录与维护

| 目录 | 用途 |
|---|---|
| `knowledge-source/original` | 不覆盖的原始输入 |
| `knowledge-source/input-manifest.json` | 原件身份、旧正文映射及新正文的明确派生路径 |
| `knowledge-source/current` | 当前完整正文，内容修订入口 |
| `knowledge-source/guides` | 从当前正文整理的本地速查导读，指回完整依据；与原生入库正文分别计数 |
| `knowledge-source/review-register.json` | 逐篇状态、内容哈希和审校依据 |
| `.agents/skills`、`skill-source/shared` | Skill 与共享方法维护源 |
| `analysis`、`evaluation` | 计划、核对、版本与测试证据；旧结果只证明各自候选 |
| `tools` | 文件校验、原生 MCP 转发、本机备份与已记录的 Lite 补丁 |
| `.runtime/business-cases/index.json` | 本机私有事项入口，关联事项记录和当前成果；不随Git分发 |

修改正文后先完成审校并更新登记，再重新生成全库目录；目录取自正文，不手动另写一套条目。随后检查本地来源和目录一致性：

```sh
python3 tools/build_knowledge_catalog.py --write
python3 tools/check_knowledge_migration.py
```

只检查现状时，直接运行第二条命令，不必重新生成。它验证287个必需原始资料文件、256篇正文/登记和图片引用，并检查目录是否缺失或过期；任一项失败均以非零状态退出，`maintenance_check`才是本次总结果。检查只读，不自动修改正文、登记或目录。还须按维护范围同步受影响的WeKnora文档并核对下载内容；本地检查通过不等于完成入库。

新资料一篇拆成多篇时，在该原件条目的`derived_current_paths`中明确列出全部预期路径，并在各篇登记`source_references`中的原件哈希、行范围、真实章节标题和用途；不能只减小登记总数掩盖漏篇。旧`source_pack`及`original_sha256`保持。清单中明确标记的1个Finder系统元数据不要求随Git分发；真正的正文或图片不得使用该例外。检查不代替语义审校、原生入库或真实使用评价。来源与目录的隔离边界测试运行：`python3 -m unittest discover -s tools -p 'test_*knowledge*.py' -v`。

## 本机运行边界

腾讯 WeKnora 原检出独立保存在本机 `WeKnora/`，上游为 [Tencent/WeKnora](https://github.com/Tencent/WeKnora)，当前核验基线为 `33c0333ec9474a6d090bab346e1d631a842bafaf`。原检出未改；运行副本使用已保存的 [Lite 移动进度兼容补丁](tools/weknora-lite-patches/README.md)。当前没有在本仓库中重复提交腾讯源码。

`.runtime/` 内含数据库、上传文件、凭据、模型、备份与客户私有工作稿；`.codex/` 为本机连接配置。二者以及系统缓存不上传远端。Git 克隆可取得知识正文、Skill 和公共工具，但不会自动恢复本机登录、运行服务或私有客户事项。恢复方法及已完成的隔离演练见[本机备份与恢复说明](analysis/本机备份与恢复说明.md)。

当前256篇正文中，原有251篇与本机原生库一一对应并已解析启用；本批新增5篇研究补充已纳入 Git 维护清单，但尚未自动同步到 WeKnora。单篇补充下载与主本逐字节一致，55个原生切块覆盖原有资料，原250篇ID及内容保持；原有251篇元数据与存储文件哈希对账通过。历史库仍148份。原生库对账、独立内容审阅、业务产物测试是不同证据，完成状态见执行进度；不能推成全库准确率或客户效果。
