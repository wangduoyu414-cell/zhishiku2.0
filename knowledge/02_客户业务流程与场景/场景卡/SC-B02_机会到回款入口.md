---
scene_status: candidate_batch_1
formal_scene_card: false
customer_fact: false
default_recall: false
source_material: knowledge/02_客户业务流程与场景/参考/cross-domain-pilot/opportunity-to-cash-entry.md
candidate_scene_card: true
publish_status: blocked_pending_semantic_review
runtime_status: not_run
business_evidence: false
owner_assignment_status: template_unassigned
material_status: scene_card_candidate
fact_status: not_customer_fact
contract_commitment: false
---

# SC-B02：机会到回款入口

## 1. 开始状态

已有一个销售、交付、开票或收款环节卡点，需要判断应从商机澄清、交付验收、开票材料还是应收跟进进入。商机状态、上线状态或开票状态不自动代表合同、验收或到账事实。

## 2. 必要输入

- 客户/项目、合同或订单及已批准变更的可定位标识；
- 当前问题、相关付款节点和已有承诺/交付/验收/票据记录；
- 材料状态、负责人、接收人和权限边界；
- 已知缺件、冲突和需要向上下游传递的更正。

## 3. 关键分支

1. 需求、报价和承诺依据不清：进入客户澄清与方案准备。
2. 履约、验收或遗留问题不清：进入交付、变更、验收与交接。
3. 付款节点、开票材料或送达状态不清：进入开票准备与材料交接。
4. 已有收款事项但原因、争议或到账状态不清：进入应收跟进、争议与到账确认。
5. 复杂核对、期间工作或专业调整超出入口范围：转对应专业工作，不建立统一的总状态。

## 4. 输出

- 当前入口及判断依据；
- 与客户、合同/订单、项目、付款节点关联的已确认信息；
- 交给下一环节的材料、缺件、责任人、接受人和下一动作；
- 不包含的专业判断、未决争议和需回传上游的更正项。

本卡只产出入口判断和交接包，不产生催收、核销、到账或争议结论；初始需求尚未形成明确项目或约定时，转回客户澄清卡。

## 5. 责任与接受

- 销售/客户负责人确认需求、承诺和沟通事实；
- 交付负责人确认履约、验收、遗留问题和接收责任；
- 开票经办确认票据及送达事实；
- 财务确认应收、到账和归属；
- Agent 只做入口辨认、材料整理和交接提示，不代替任何专业决定或系统写入。

## 6. 停止与更正

关联标识、有效约定、范围、责任或权限无法确认时停止扩展，列出缺口并转责任环节。任一上游承诺、验收、票据或到账证据更正时，保留旧依据及更正关系，只更新受影响的下游材料和待办。

## 7. 依赖知识

- `knowledge/01_企业经营与价值判断/方法/K04_customer-clarification.md`
- `knowledge/01_企业经营与价值判断/方法/K05_minimum-sufficient-route.md`
- `knowledge/03_企业AI服务与客户交付/方法/交付验收、伙伴责任与交接资产.md`
- `knowledge/02_客户业务流程与场景/参考/cross-domain-pilot/opportunity-to-cash-entry.md`
- `knowledge/02_客户业务流程与场景/参考/cross-domain-pilot/receivables-follow-up.md`

