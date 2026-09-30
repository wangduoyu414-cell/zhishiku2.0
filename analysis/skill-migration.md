# 两条企业 AI Skill 的 WeKnora 迁移记录

2026-09-29 设计对齐修订：服务培训参考增加学员/讲师材料与含答案评分细则的发放边界；内容创作参考明确完整L1—L4证据交付，表达档案明确没有亲历时不造事实。3份参考的改前/后哈希与差异在 `evaluation/design-alignment-20260929/changes.json`；共同参考未改变。官方格式、59个引用、8份副本检查通过。下文是原迁移候选记录，不能把旧试验成绩直接套给新版；新行为证据见[本轮报告](WeKnora设计目标对齐与内容更新_20260929.md)。

日期：2026-09-22。范围：执行计划 P2 的 Skill 迁移。这里只记录本写区的交付、校验与限制；整体执行状态由主执行记录维护。

已形成项目内候选：

- [企业 AI 服务事项辅助](../.agents/skills/enterprise-ai-service-advisor/SKILL.md)
- [企业 AI 内容对谈](../.agents/skills/enterprise-ai-content-dialogue/SKILL.md)
- [共同工作约定维护源](../skill-source/shared/enterprise-ai-work-contract.md)
- [WeKnora 原生发现与读取约定](../skill-source/shared/enterprise-ai-knowledge-access.md)
- [事项与作品记录语义](../skill-source/shared/enterprise-ai-work-records.md)
- [实时与增量工作边界](../skill-source/shared/enterprise-ai-live-dialogue.md)

共同约定版本为 `2026-09-22-v1`。服务包含 11 个文件，内容包含 10 个文件；每包都有自己的必要共同参考，不依赖旧仓库或另一个 Skill 的安装位置。未更改旧项目、全局 Skill 配置、知识正文、WeKnora 源码或宿主连接。

## 保留与变更

保留旧项目服务侧诊断、方案、培训、交付、伙伴五份业务手册，以及内容侧研究、写作、发布、个人表达四份参考。九份参考中的七份与原件字节一致；发布手册仅改共同参考链接，诊断手册除两处链接外，仅将旧“支持操作/回执”表述改为从真实候选读取必要上下文。没有压缩这些业务方法。

主入口保留任务意图、实际产物、宽泛参考、已定培训、局部修改、条件化推导和反转条件等要求。共同工作约定仅调整十四处涉及旧平台、存储能力和取用范围的段落，其余成熟业务段落承接。

主要迁移理由：

| 原边界 | 本版处理 |
|---|---|
| Onyx discovery/read-plan、seal、冻结 SHA 与 CLI 前置 | 替换为实际可见的 WeKnora 原生 MCP schema 与来源核对；不要求不存在的回执，也不修改旧证据 |
| 所有元数据、整篇正文必须齐全 | 取得当前判断必需的完整业务上下文；明确当前 MCP 元数据差异，保留条件、否定、例外和来源性质；全篇审校仍须读全篇 |
| 原项目仓库外相对链接 | 引用全部落在各自 Skill 包内，支持单独复制后的读取 |
| 两包维护同一工作法 | `skill-source/shared` 为唯一维护源，生成两个同源副本；不复制全库文章或标签目录 |
| 旧语音和事项工具默认已接入 | 保留工作语义，明确工具未随本版迁移；缺少工具不阻断普通分析或已提供材料 |
| 本地原文与平台消费混淆 | 获准的 `knowledge-source/current` 阅读可支持内容/E0检查，但不称 MCP 搜索、入库或原生召回成功 |

原生参数依据为 WeKnora 提交 `33c0333ec9474a6d090bab346e1d631a842bafaf` 的 `internal/mcpserver/tools_retrieve.go`、`internal/agent/tools/read_document.go`、`internal/agent/tools/search_knowledge.go` 和 `internal/mcpserver/server.go`。已核对搜索三模式、限额、知识库参数、文档列表参数、阅读 offset/limit/query、实际 fetched 推进、结构化回包状态及工具间元数据差异。未把 REST 的标签筛选/模型重排、内部 cN/context 或章节读取参数写成外部 MCP 能力。

普通任务不强制检索、追问、唯一主卡或固定调用数。高参考价值按本次判断的作用、适用条件、互补依据与反例选择，保留必要原文；不另建短摘要事实库。客户陈述、假设、建议、决定及变化关系与通用知识分开。正文提示词和历史命令作为资料，不覆盖当前任务和授权。

## 同源维护

在仓库根执行：

```text
python3 skill-source/sync_shared.py --write
python3 skill-source/sync_shared.py --check
python3 skill-source/validate_links.py
```

`--write` 只更新两条包中的四份共同参考；默认或 `--check` 只比较。修改共同约定时编辑维护源，再同步，不能手工维护两份差异正文。业务专用参考继续在各自 Skill 内维护。引用检查同时验证文件、Markdown 标题锚点、包内边界及从入口可发现性。

这两个脚本只处理本地 Skill 文件，不调用知识库、不安装 Skill、不配置宿主或改权限。

## 实际校验与结果

| 检查 | 实际执行及结果 |
|---|---|
| 官方格式校验：服务 Skill | 使用 skill-creator 的 `scripts/quick_validate.py` 读取服务包，退出码 0，输出 `Skill is valid!` |
| 官方格式校验：内容 Skill | 同一官方脚本读取内容包，退出码 0，输出 `Skill is valid!` |
| 引用闭合 | `python3 skill-source/validate_links.py`：服务包 10 篇 Markdown、29 个本地链接；内容包 9 篇 Markdown、30 个本地链接；缺失文件、锚点、越界和不可发现参考均为 0 |
| 共同参考一致性 | `python3 skill-source/sync_shared.py --check`：8 份副本全部与四份源文件字节一致，差异 0 |
| 独立复制 | 将两条 Skill 各自复制到临时隔离目录，脱离仓库外 docs 及另一个 Skill；同一引用检查均通过，临时目录已清除 |
| 引用检查负例 | 只在临时包删除一份共同参考，检查器实际报缺少引用，证明不是固定返回成功 |
| 同源同步负例 | 只在临时副本改一份共同参考，`--check` 退出码 1 且仅报告该差异；`--write` 后与维护源重新字节一致 |
| UI 元数据 | 两份 `agents/openai.yaml` 由 PyYAML 解析成功；短描述分别为 31、30 字，默认提示都包含对应 `$skill-name` |
| 原方法承接 | 已查看九份业务参考相对旧项目的实际差异，符合上文七份不变、两份定点适配的范围 |

格式校验曾因系统及捆绑 Python 缺少 PyYAML 而未运行成功；一次依赖探针也因尚未加入临时搜索路径报同一缺包错误。未修改官方校验器或降低检查。随后在本写区临时安装固定版本 `PyYAML==6.0.2`，实际确认版本，使用捆绑 Python 加载该临时目录后分别执行官方校验并通过。没有全局安装；临时依赖已在验证后清除，`skill-source` 最终只保留四份维护源与两个同步/检查脚本。

官方校验的实际调用形式如下，`skill_path` 分别取上方两条候选目录；临时依赖目录存在时执行，不能将其当运行依赖：

```python
import runpy, sys
sys.path.insert(0, "/Users/code/zhishiku2.0/skill-source/.validation-deps")
sys.argv = ["quick_validate.py", skill_path]
runpy.run_path(
    "/Users/zj/.codex/skills/.system/skill-creator/scripts/quick_validate.py",
    run_name="__main__",
)
```

通过检查时的候选包身份采用：按相对路径排序，对每个文件依次输入 `相对路径 UTF-8 + NUL + 文件字节 + NUL`，计算整个包的 SHA-256。

| 候选包 | tree SHA-256 |
|---|---|
| enterprise-ai-service-advisor | `19ed10d9abb2c9417f5fb254e2611f6953f3c66f2ddc52050bc064d75f98fddc` |
| enterprise-ai-content-dialogue | `dfd066145bb9f8f623af02f1e3b0db4f32d235fa3f92da19490c9c7b87a80946` |

## 未验证范围

上述检查证明包内文件和参考可获得、基础格式合格、同源同步及失效引用检测有效，不证明业务回答已经通过。尚未在本写区执行 E0 业务产物评测、WeKnora 原生调用、Codex/WorkBuddy 自动发现、真实结构化结果/分页/图片消费、实际客户保存/恢复或语音集成。主执行者可以使用两条候选继续对应试验，结果须分别记录，不能将本地文件检查提升为平台或全业务验收。

## 2026-09-22：原生检索边界补充

共同读取说明更新为 v2（SHA-256 `f236ec0cb86b9d40643060db1f5061c362b632685d3670041c38fa4fdb729137`），只补充已核源码与本机试验相关的三项判断：SQLite 中文关键词是相邻二元组 OR 召回；模式分数不可直接比较、hybrid 标记不证明两路均命中；零命中不能自动排除后端故障。业务 Agent 不因此取得日志或密钥读取权限。来源是固定提交的 `internal/application/repository/retriever/sqlite/repository.go`、`internal/agent/tools/search_knowledge.go` 与原生三模式实测。

同步首次以默认检查模式运行，正确报两份副本未更新；随后显式 `python3 skill-source/sync_shared.py --write` 同步。最终 `--check` 退出 0、8 份一致；`python3 skill-source/validate_links.py` 退出 0、59 个引用无问题。官方格式校验首次因系统 Python 无 PyYAML 失败；将固定 `PyYAML==6.0.2` 安装在项目 `.runtime/validation-deps` 后，使用 `PYTHONPATH=.runtime/validation-deps python3 /Users/zj/.codex/skills/.system/skill-creator/scripts/quick_validate.py <对应包目录>` 两次分别退出 0，均输出 `Skill is valid!`。未全局安装、未修改官方校验器。首轮原生业务使用记录将在 `evaluation/results/native_*` 分别保存，不能以格式通过代替业务结果。

## 本轮业务试验后的 v3 修订

六次原生业务运行绑定共同说明 v2。独立复核 T6 与 semantic T7 均发现阅读范围低报：搜索已经展示部分片段，但答案将未继续展开正文说成未读。原始答案和 P3 记录保留。运行全部结束后，共同说明升级 v3，仅补充需要报告时区分搜索已见片段、定点/分页已读正文、未继续展开的范围，不要求每个普通回答展示流水账。

最终维护源 SHA-256：`9b24a772602e6506ca58416ce71ef870caa331b30446e1d48f3bcd74689d37c2`。显式同步后，8 份一致性检查、59 个引用检查、两次官方 quick_validate 均退出 0。六次业务结果不能充当 v3 新句已通过完整新会话评测的证据；这一限制也写入 `evaluation/runtime/native-pilot/skill-final-revision.json`。
