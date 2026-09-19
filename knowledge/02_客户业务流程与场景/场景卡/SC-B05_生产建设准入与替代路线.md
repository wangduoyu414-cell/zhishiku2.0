---
scene_status: candidate_batch_1
formal_scene_card: false
customer_fact: false
default_recall: false
source_material: knowledge/02_客户业务流程与场景/参考/cross-domain-pilot/production-entry.md
candidate_scene_card: true
publish_status: blocked_pending_semantic_review
runtime_status: not_run
business_evidence: false
owner_assignment_status: template_unassigned
material_status: scene_card_candidate
fact_status: not_customer_fact
contract_commitment: false
---

# SC-B05：生产建设准入与安全替代路线

用于判断当前材料是否支持进入生产建设，并在条件不足时给出更小、更安全的替代路线。本卡不授予上线、写入、签署或专业批准权限。

## 1. 开始状态

客户提出“直接上线”“接入系统”“自动处理”或要求把试验能力放进真实流程，需要判断是否具备生产准入条件。没有 PoC 证据包时，只能做准入补证和替代路线判断，不得视作 PoC 已通过。

## 2. 必要输入

- 端到端流程负责人和真实使用者；
- 可重复取得的当前基线、代表性真实样本和验收方式；
- 数据来源、授权、用途、权限和保存边界；
- 高风险输出的人工确认、回滚/降级、日志和接管安排；
- 正式入口或受支持接口、失败恢复方式和退出/导出条件。

## 3. 关键分支

1. 七项准入条件逐项标记为已确认、未通过或未知：负责人、基线、数据授权、人工控制、业务系统状态、真实样本、恢复与可退出性。
2. 任一否决条件未通过，转流程治理、数据治理、小范围离线验证或人工确认路线，不直接进入生产建设。
3. 依赖个人凭证、页面坐标或非正式接口的方案，只能作为短期实验候选；不得写成长期生产承诺。
4. 条件齐全也只形成“可进入正式评估/审批”的建议，仍需当前授权、验收和专业确认。

## 4. 输出

- 七项准入检查表及每项证据、缺口、责任人和补证动作；
- 生产候选、离线验证、流程/数据治理或暂缓的路由建议；
- 人工确认、回滚、日志、接管和退出要求；
- 明确未获得的上线、写入、签署和发布权限。

## 5. 责任与接受

- 业务 Owner：确认流程目标、基线和业务责任；
- 数据/安全责任人：确认来源、授权、用途和风险控制；
- 技术责任人：确认接口、状态、日志、恢复和退出；
- 验收/审批人：决定是否进入正式建设或继续验证；
- Agent：整理证据和替代路线，不自行判定准入或执行生产动作。

## 6. 停止与更正

关键条件未知、证据冲突、没有人工接管或失败后无法恢复时停止生产建议。材料补齐后只更新对应门项；不得把局部通过扩展成整体准入，也不得把建议写成已上线。

## 7. 依赖知识

- `knowledge/03_企业AI服务与客户交付/方法/生产建设准入与安全替代路线.md`
- `knowledge/03_企业AI服务与客户交付/方法/交付验收、伙伴责任与交接资产.md`
- `knowledge/03_企业AI服务与客户交付/方法/交付入口、协同与旧系统接入.md`
- `knowledge/01_企业经营与价值判断/方法/K04_customer-clarification.md`

