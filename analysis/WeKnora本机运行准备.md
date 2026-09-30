# WeKnora 本机运行准备

2026-09-29 最新状态：当前库48篇全部解析完成，48篇原文件下载与编辑主本／候选快照哈希一致；原42个ID保持，三篇历史版本仍在原MCP范围外。最新一批新增6篇，随后补回联系篇一处原处理选项，旧版移入既有历史库并原生导入新版；没有修改运行二进制或重启。当前PID68155，仅监听`127.0.0.1:18080`，健康与首页200。二进制SHA-256仍为`85a9dcdf83ba014a5370a07a2f161f80060478a4a92e99b0f0dd53fafa4d366e`，包含此前Lite移动进度兼容补丁；上游检出和原生检索算法未改。见[48篇原生验收](WeKnora合作与交付框架审校验收_20260929.md)、[此前故障恢复记录](WeKnora设计目标对齐与内容更新_20260929.md)及[补丁复建说明](../tools/weknora-lite-patches/README.md)。这不证明自动恢复、持续运行或持久任务恢复。

以下保留2026-09-22构建与首批验证记录；其中16篇、PID38349及无补丁二进制哈希均属于当时版本。2026-09-29较早的26篇与业务试验见[上轮验收](WeKnora增量与日常使用验收_20260929.md)。

2026-09-22。WeKnora 已启动、本地账号可登录、试验库及受限 MCP 已创建。BGE-M3 真实向量、16 篇正文索引、三种原生检索及六次 Codex 业务运行已完成验证；细节与限制见 [首轮实测](WeKnora原生检索首轮实测_20260922.md)。用户已明确授权本机方案，无需再次询问本地账号或 MCP 连接。

## 已完成

- 直接使用既有仓库 `WeKnora/`，源码固定为 `33c0333ec9474a6d090bab346e1d631a842bafaf`，未修改上游工作区。
- 在 `.runtime/` 内建立该提交的 `git archive` 构建副本，下载并校验官方 Go 1.26.0 arm64；没有全局安装或修改系统 PATH。
- 仓库原生 `make build-lite` 成功，前端与后端均完成。前端有依赖废弃、脚本许可及产物大小提示；后端有 go-m1cpu 的 C 编译警告，均未使构建失败。
- 初版 Go 自动记录了外层知识库仓库的 Git 身份，已用 `GOFLAGS=-buildvcs=false` 重建，保留上游脚本明确写入的 `0.8.0 / lite / 33c0333`。最终二进制的构建元数据已检查。
- 二进制：`.runtime/weknora-build/WeKnora-lite`。日志：`.runtime/build-lite.log`、`.runtime/build-lite-metadata-fix.log`。工具链和依赖缓存均在 `.runtime/`，该目录已加入根 `.gitignore`。

最终二进制 SHA-256：`e5f263be26940273ebe83f0c034c0bbfdf8aad950d695bd13d3f19de705e767f`。Go 版本元数据已核，不再带外层仓库的错误 `vcs.revision`。

## 已运行与已验证

- WeKnora PID `38349`，`lsof` 确认仅监听 `127.0.0.1:18080`。`GET /health` 返回 200／ok；首页返回 200／HTML。地址：[本机 WeKnora](http://127.0.0.1:18080)。这是初次单实例启动，不是已验证的无停机升级。
- SQLite 首次迁移 0→27 完成。数据及上传存储在 `.runtime/weknora-data/`，没有 Redis、Neo4j、外部文档转换服务或后台系统注册。
- 本地账号注册 201、登录 200。签名／加密值、登录资料和 MCP token 只放 `.runtime/weknora-credentials.json`（0600）；`.runtime/` 和数据目录 0700，服务日志 0600。实际检查六个已知秘密值均未出现在当前服务日志中；这不是所有未来日志的绝对保证。凭据路径被 Git 忽略且未跟踪。
- 当前试验库 `zhishiku-native-pilot-v1`，ID `1fac771e-f5c9-4b2c-8c09-231808f7ae41`，通过原生创建 API 直接绑定实际 BGE-M3。原空库 `zhishiku-pilot-20260922` 保留作早期连接记录；普通更新接口不接受向量模型字段，初始化更新又要求聊天模型，因此采用原生新建路径。自动标签、问题生成、摘要、概要、Wiki 与图谱均明确关闭。
- MCP 端点显式仅允许该试验库，工具为 `list_knowledge_bases`、`search_knowledge`、`list_documents`、`read_document`。这里“只读”指知识内容；端点仍正常记录最后使用时间及限流状态。
- 原生负例：无效 token 返回 401；范围外库的列文档和搜索被拒；原生写工具 `add_document` 被拒；已存在的范围外草稿文档也不能被 `read_document` 读取。为验证创建的控制库只有一篇合成草稿，不是业务知识。
- 第一份记录误用 `create_document`，它只能证明未知工具被拒。独立复核指出后，增加上述真实写工具及范围外文档负例，分别保留在 `evaluation/runtime/mcp-scope-checks.json` 与 `mcp-scope-checks-addendum.json`。

## Codex 连接与实际限制

配置仅在本项目 `.codex/config.toml`，没有改用户全局配置。最初原生 HTTP 配置被本机代理干扰而出现 502；单次进程设置 loopback 的 NO_PROXY 后握手成功，但默认审批策略拒绝调用。按用户已有授权，仅对四个精确工具配置 `approval_mode="approve"`，不开放其他工具。

为让使用者不必修改全局代理，最终采用 `tools/weknora_mcp_stdio.py`：只把 stdio 消息转发给固定 loopback 地址的原生 MCP 端点，保留原生 JSON 对象中的正文、结构化返回和错误，不实现检索或 Agent 逻辑。官方支持项目级 MCP、stdio 及逐工具设置，见 [OpenAI MCP 文档](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)。

独立复核发现标准库默认重定向可能扩大凭据发送范围；现已禁用全部 HTTP 跳转。实际双本机端点检查返回 302，重定向目标收到零请求；最终脚本 SHA-256 `a0cee469d5e3a25ef3738ad31eeaf7304ad3ba38913423402e1785faaf33a67d`。最终原生协议测试通过，见 `evaluation/runtime/mcp-stdio-final-smoke.json`。

Codex CLI 0.155.1 的新进程已经实际调用试验库并看到 `structured_content`；旧 HTTP 502、审批拒绝、修前与最终转发测试分开保留于 `evaluation/runtime/`。2026-09-29当前桌面对话已实际调用范围查询、列文档、混合检索和结构化正文读取；这证明本轮工具可用，不追认先前会话热加载过程。首批已完成中文三模式检索及连续 45 块分页读取；图示读取与完整业务质量仍分别验证。

## 本机向量模型与实际入库

官方 Ollama v0.34.2 的独立 macOS 包已下载并校验。源码显示启动必在用户主目录的 `.ollama/` 下创建 `id_ed25519` 与 `id_ed25519.pub`；没有独立配置项，关闭云功能也不跳过它。其余模型、临时文件及日志可指定在项目内。本机没有现成容器运行时。

用户随后“可以继续推进”已授权前述两份身份文件的路径例外。服务 PID `47845`，运行在 `127.0.0.1:11434`，云功能关闭；只检查了身份文件存在及权限，没有读取或展示秘密。其余应用数据保持项目内。具体监听、启动脚本与停止方式见 [Ollama 验证记录](ollama-local-preparation.md)。

BGE-M3 模型层 1,157,671,200 bytes 已通过原生 blob 导入及模型安装；完整 manifest digest `7907646426070047a77226ac3e684fbbe8410524f7b4a74d02837e43f2146bab` 与锁定值相同。两条中文合成句实际生成各 1024 维、全部有限且非零的向量；模型元信息确认上下文 8192。WeKnora 模型 ID `70026fc1-e27e-4b9f-b2b7-f1e03fe22d81` 已 active，明确设置 `truncate_prompt_tokens=8192`，避免默认 511 影响材料表示；已核实际进程的 `OLLAMA_BASE_URL` 指向本机服务。

正文通过原生 Markdown 文件上传，使用 `simple` 解析；固定 heading 策略、子块 384、父块 4096、chunk_size 1024、overlap 120。已核实际后端为 System LOCAL。每篇上传显式关闭摘要、问题生成、图谱与多模态。源路径和 SHA-256 仅作追溯信息，不作为业务结论或筛选条件。

全部 16 篇下载回来的原文件 SHA-256 与当前正文相同，实际解析、2999 个正文子块及 MCP 检索通过。最终状态与保真证据保存在 `evaluation/runtime/native-pilot/`。原档、题目、评分及答案均未上传；图片链接不等于图片已被理解。

检索仍为腾讯原生：semantic 使用本机向量与 SQLite vec；keyword 使用 SQLite FTS5；hybrid 使用原生双路融合。没有自建检索器或伪造聊天模型，业务成果由主 Agent 生成。MCP 不传模型 reranker；中文关键词是相邻汉字二元组 OR 召回，模式分数不可直接比较，空结果也不能独自证明没有知识。

## 续接步骤

1. 以已通过的 16 篇本机路径为基础，按审校完成证据扩库，并保存每次源文件与平台 ID 的映射。
2. 严格标注对照另做正文相同的派生快照；本轮原生检索与六次业务运行不能代替标注增益或全库准确率。
3. 后续分别验证图片、新桌面任务的自动选择行为与WorkBuddy；服务恢复与重启已在2026-09-29完成本机有限范围检查，尚不涵盖自动恢复。未完成审校及历史缺件不能因导入成功而关闭。

初次本机 WeKnora 启动脚本为 `python3 .runtime/start_weknora.py`；已有监听时会拒绝重复启动。需要停止时先核 `.runtime/weknora-process.json` 中 PID 仍对应该项目二进制，再发送正常终止信号并保留数据库与凭据。2026-09-22尚未执行停止／重启演练，2026-09-29已按上述边界完成并保存实际检查。空间占用包含构建缓存、依赖、程序、模型运行副本、原下载及续传分片，不只约 1.2 GB 的模型层；以实际检查为准。

## 依据与未决

- 当前源码：`website-docs/01-getting-started/02-installation.md` 的 Lite 路径；`internal/handler/knowledgebase.go`、`internal/application/service/knowledgebase.go` 的建库；`internal/application/service/knowledge_process.go` 的解析。实际模型、首批正文和工具调用已验证，全量及完整业务效果仍待完成。
- [BGE-M3 官方模型页](https://ollama.com/library/bge-m3)：候选模型及下载体积。
- [Ollama 官方 FAQ](https://docs.ollama.com/faq)：本地监听及关闭云功能的环境变量。
- 本机为 arm64、16 GiB 内存；并行模型和大批索引负担尚未测量。没有购买或连接新付费服务。

本文件是运行方案与构建证据，整体执行状态仍以 `analysis/实施进度.md` 为唯一检查点。
