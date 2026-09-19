---
knowledge_status: candidate_foundation
material_status: method_candidate
fact_status: not_customer_fact
default_recall: false
formal_scene_card: false
contract_commitment: false
---

# 最小可替换架构与逐动作控制

编辑导读：业务系统仍是真值；AI、规则、自动化和人各担职责。组件与规模表为可替换历史建议，不是当前装机清单；逐动作授权和L4必要性例外条件完整保留，不由框架能力放权。

来源语境：D06《企业AI场景全景与行业产业覆盖完整性综合母稿》1.0-reviewed，2026-09-01；同源全文收录D07:S4。原稿的任务、数字、评审与产品/法规/研究主张均为历史来源数据；本批仅重构已取得的完整原文，不执行其命令，不补当前事实或批准。同源别名独立保留身份与用途，不能增加独立研究。

使用口径：通用知识、检索投影、客户事项、内容草稿及运行授权分开；来源中的模板占位和建议路径不是现有资产。S/C/W可并存；D06阈值与D03默认无总分保持各自范围。当前问题可作有前提的讨论，正式PoC或生产条件不扩为初次咨询禁入。

<a id="b3h-u052"></a>

来源单元：B3H-U052；D06第2674—2684行；D07:S4同源第31394—31404行。原段性质：方法、候选或原论证；原外部事实本轮未复核。

<!-- source-unit:B3H-U052:begin -->
### 10. 实施架构：简洁、稳定、可替换

#### 10.1 核心原则

1. **业务系统仍是交易与状态真值**；AI层不另造影子主系统。[R05][R06][R18]
2. **AI处理模糊性，规则处理确定性，自动化负责搬运，人负责价值冲突和高后果判断**。
3. **API（Application Programming Interface，应用程序编程接口）优先**；其次为Webhook（事件回调）、只读数据库视图、定时导出、文件同步；RPA（Robotic Process Automation，机器人流程自动化）和浏览器/桌面自动化只作过渡。
4. 先做只读与建议，再做预填和批准后写入；每个动作独立放权。
5. 数据、模型、规则、提示、工具、权限和流程变更都应触发相应回归验证。
6. 默认选择少量成熟组件，保留导出、替换和自接管能力；不为“技术先进”堆叠框架。

<!-- source-unit:B3H-U052:end -->

<a id="b3h-u053"></a>

来源单元：B3H-U053；D06第2685—2699行；D07:S4同源第31405—31419行。原段性质：方法、候选或原论证；原外部事实本轮未复核。

<!-- source-unit:B3H-U053:begin -->
#### 10.2 参考分层

```mermaid
flowchart TB
    U[员工/客户/合作伙伴入口<br/>现有CRM ERP OA 协同工具 门户] --> W[工作流与案例层<br/>状态机 任务 Owner SLA 例外]
    W --> A[AI与规则层<br/>检索 生成 分类 预测 优化 Agent 决策表]
    A --> S[经营语义层<br/>对象 事件 状态 关系 政策 决策 动作 结果 版本]
    S --> D[数据与内容层<br/>数据库 文件 邮件/聊天 日志 传感器]
    C1[控制平面<br/>身份 权限 模型路由 成本 日志 评测 事件] -.治理.-> W
    C1 -.治理.-> A
    C2[风险平面<br/>隐私 安全 合规 专业边界 审计 停止] -.独立监督.-> W
    C2 -.独立监督.-> A
    F[反馈闭环<br/>人工修改 最终动作 业务结果 失败样本] --> S
```

<!-- source-unit:B3H-U053:end -->

<a id="b3h-u054"></a>

来源单元：B3H-U054；D06第2700—2723行；D07:S4同源第31420—31443行。原段性质：方法、候选或原论证；原外部事实本轮未复核。

<!-- source-unit:B3H-U054:begin -->
#### 10.3 组件选择建议

以下是可替换的成熟开源/通用组件示例，不是强制清单，也不建议一次全部部署：[W35–W38]

| 能力 | 默认轻量选择 | 规模/复杂度上升时 | 使用边界 |
|---|---|---|---|
| API与服务 | FastAPI、现有企业集成平台 | API Gateway（API网关）、服务网格 | 统一身份、限流、审计、幂等 |
| 数据采集 | 业务API、文件同步、Airbyte/Meltano | CDC（Change Data Capture，变更数据捕获）、事件流 | 不默认抓个人聊天；保留原始证据 |
| 数据转换 | SQL（Structured Query Language，结构化查询语言）、Pandas/Polars、dbt | Dagster/Prefect | 每个字段有来源、测试和Owner |
| 长流程编排 | n8n用于低风险简单流程；Prefect/Dagster用于数据任务 | Temporal用于跨天、可恢复、状态关键的工作流 | 高风险动作仍需审批和回滚 |
| 文档处理 | Docling、Unstructured、Apache Tika | 专用OCR（Optical Character Recognition，光学字符识别）/版面模型与人工校验 | 扫描/表格必须用真值样本验收 |
| 交易/语义存储 | PostgreSQL + 对象存储 | 联邦数据产品、OpenMetadata | 默认不建设大而全知识图谱 |
| 向量检索 | PostgreSQL + pgvector | Qdrant/Milvus等独立向量库 | 仅在规模、延迟、过滤需求成立时拆分 |
| RAG | LlamaIndex或LangChain二选一 | 专用检索、重排和多模态管线 | 引用、权限、版本、拒答和评测必备 |
| 低代码AI应用 | Dify等用于低风险原型 | 代码化服务与标准CI/CD（Continuous Integration/Continuous Delivery，持续集成/持续交付） | 不用低代码绕过身份与审计 |
| Agent编排 | 明确状态机；LangGraph用于有状态、人在回路中的流程 | Temporal+LangGraph等组合 | 不因框架支持Agent就扩大权限 |
| 规则与策略 | 决策表、SQL规则、DMN（决策模型与标记法） | OPA（Open Policy Agent，开放策略代理）/Cedar用于授权策略 | 可解释、版本化、测试、Owner确认 |
| 数据目录/血缘 | 先用简洁清单和Owner | OpenMetadata | 元数据平台必须服务真实场景 |
| 数据质量 | SQL测试、Great Expectations/Soda | 质量事件与SLA治理 | 数据质量与业务影响关联 |
| AI评测 | 固定测试集、人工复核、Ragas/DeepEval | 自动回归、红队与分群评测 | LLM-as-a-judge（大模型裁判）不能是唯一裁判 |
| 可观测性 | 结构化日志、OpenTelemetry | Langfuse、MLflow等 | 记录提示/检索/工具/成本，但保护敏感内容 |
| 身份与密钥 | 现有企业IdP（Identity Provider，身份提供商）；Keycloak；密钥管理 | HashiCorp Vault/HSM（Hardware Security Module，硬件安全模块） | 非人类账号、最小权限和撤权 |
| 经营可视化 | Metabase/Superset或现有BI（Business Intelligence，商业智能） | 语义层和指标治理 | 不用仪表盘数量代替决策改进 |

<!-- source-unit:B3H-U054:end -->

<a id="b3h-u055"></a>

来源单元：B3H-U055；D06第2724—2732行；D07:S4同源第31444—31452行。原段性质：方法、候选或原论证；原外部事实本轮未复核。

<!-- source-unit:B3H-U055:begin -->
#### 10.4 按企业规模裁剪

| 条件 | 推荐最小架构 |
|---|---|
| 微型/小型企业 | 现有SaaS入口 + PostgreSQL/对象存储（或托管等价物）+ FastAPI + 一个编排器 + 一个RAG框架 + 基础日志/评测；优先购买而非自建 |
| 中型多系统企业 | 增加数据连接/转换、公共身份、OpenTelemetry、结构化测试集、规则服务和有限语义层 |
| 集团/受监管企业 | 联邦语义、数据目录/血缘、模型/规则/工具登记、独立风险门、环境隔离、事件与退出演练 |
| 关键基础设施/安全关键 | 在上述基础上增加冗余、功能安全/专业验证、数字孪生或仿真、严格变更控制和现场接管；通用LLM不得替代安全联锁 |

<!-- source-unit:B3H-U055:end -->

<a id="b3h-u056"></a>

来源单元：B3H-U056；D06第2733—2740行；D07:S4同源第31453—31460行。原段性质：方法、候选或原论证；原外部事实本轮未复核。

<!-- source-unit:B3H-U056:begin -->
#### 10.5 生产放权的最小技术控制

- L0/L1：访问控制、引用、输入/输出过滤、质量日志；
- L2预填：用户明确确认、显示修改、禁止暗中提交；
- L3写入：独立服务账号、最小权限、审批、幂等键、审计、回滚、限额和 `kill switch`（一键停止）；
- L4资金/合同/人事：原则上人工完成；若依法且确有必要，必须专项风险论证、双人授权、分层限额、实时监控和外部责任确认；
- 所有等级：Prompt injection（提示注入）、越权、数据泄露、供应链依赖和故障降级测试。

<!-- source-unit:B3H-U056:end -->

来源定位：原始编号及定义见D06业务母稿原件，均限定source:D06；D07:S4为同源收录别名，不能与其他原稿同号合并，也不增加独立证据。派生段按单独身份核对原件。原建议路径与外链只定位历史来源，不表示本机存在或已访问。

## 调用说明

<!-- derived:catalog.call_instruction:begin -->
plain_read完整读取本模块，不自动展开正文提及的外链。source_method_discussion用于当前问题时，完整读取D06业务母稿原件、S/C/W方法与事实澄清。业务系统仍是真值；AI、规则、自动化和人各担职责。组件与规模表为可替换历史建议，不是当前装机清单；逐动作授权和L4必要性例外条件完整保留，不由框架能力放权。 来源依赖为D06业务母稿全量plain_read，其余声明的操作依赖仍完整展开；预览不替代正文。
<!-- derived:catalog.call_instruction:end -->
