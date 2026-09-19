---
scene_status: candidate_batch_1
formal_scene_card: false
customer_fact: false
default_recall: false
source_material: knowledge/02_客户业务流程与场景/参考/cross-domain-pilot/receivables-follow-up.md
candidate_scene_card: true
publish_status: blocked_pending_semantic_review
runtime_status: not_run
business_evidence: false
owner_assignment_status: template_unassigned
material_status: scene_card_candidate
fact_status: not_customer_fact
contract_commitment: false
---

# SC-B03：应收跟进、争议与到账确认

## 1. 开始状态

存在一项有依据的合同/订单、付款节点、应收项目或收款记录，需要判断是待满足条件、材料缺失、履约/商务争议、声称已付待核，还是已到账待匹配。不能只依据“逾期”标签推进。

## 2. 必要输入

- 合同/订单、付款节点、批准变更和应收记录；
- 交付、验收、票据、送达、客户沟通和本方收款证据；
- 收款对象、金额、币种、日期、对应关系及当前负责人；
- 争议内容、已采取动作、授权范围和未决缺口。

## 3. 关键分支

1. 付款条件或到期依据不清：先核有效约定、变更和财务口径，不自动生成催收日期。
2. 交付、验收或材料缺失：转交付补证、整改或验收处理，不用催办替代解决。
3. 票据或送达问题：补齐并核验经办、接收方和专业要求。
4. 数量、质量、范围、价格或付款条件争议：整理双方观点和证据，交有权商务/专业人员决定。
5. 客户称已付款：仅记为待核；有本方到账证据但归属不明，转财务核对；部分、合并、差额、退回或错主体均保持未决。

## 4. 输出

- 可跟进收款事项：依据、状态、金额/日期口径、材料、责任人和下一动作；
- 联系或争议处理包：双方说法、证据位置、缺件、拟沟通内容和批准状态；
- 到账核对反馈：确认主体与时点、对应关系、部分/未明/差额/退回项及剩余事项；
- 需要回传交付、开票、销售或财务的更正和提醒。

## 5. 责任与接受

- 销售/客户负责人确认客户说法、联系渠道和外发内容；
- 交付负责人确认履约、验收和整改事实；
- 开票经办确认票据与送达；
- 有权商务/专业人员确认争议处置；
- 财务确认实际到账、对应关系和专业账务处理；
- Agent 可提取、对照和起草，不代替催收承诺、核销、减免、写账或信用决定。

## 6. 停止与更正

缺少有效约定、必要证据、责任人或授权时停止自动判断，转人工补证或专业处理。到账退回、匹配撤销、验收改变或合同更正时，恢复受影响未决项，通知相关责任人，保留原记录与更正依据，不用覆盖状态清零。

## 7. 依赖知识

- `knowledge/02_客户业务流程与场景/参考/cross-domain-pilot/receivables-follow-up.md`
- `knowledge/02_客户业务流程与场景/参考/cross-domain-pilot/opportunity-to-cash-entry.md`
- `knowledge/01_企业经营与价值判断/方法/K04_customer-clarification.md`
- `knowledge/06_技术与运行保障/方法/workflow-human-confirmation-and-state-study.md`

