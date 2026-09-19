---
scene_status: candidate_batch_1
formal_scene_card: false
customer_fact: false
default_recall: false
source_material: knowledge/02_客户业务流程与场景/参考/cross-domain-pilot/administrative-case-handoff.md
candidate_scene_card: true
publish_status: blocked_pending_semantic_review
runtime_status: not_run
business_evidence: false
owner_assignment_status: template_unassigned
material_status: scene_card_candidate
fact_status: not_customer_fact
contract_commitment: false
---

# SC-B06：行政事项受理、协作与结果交接

用于把一项可识别的行政事项送到正确责任人，并确认结果能被使用或明确交接。本卡不授予审批、采购、付款、用印、专业定案或资源抢占权限。

## 1. 开始状态

员工、部门或内部服务对象提出一个行政请求，来源可以是表单、邮件、群聊或口头转述；当前需要判断是查询、写稿、协调办理还是转交专业事项。

## 2. 必要输入

- 请求对象、用途、期望结果、时间和申请人/接收人；
- 必要材料、已有决定、版本、权限和缺口；
- 承办人、协作部门、资源责任人、审批/专业责任人；
- 结果接收条件、限制和后续联系责任。

## 3. 关键分支

1. 纯查询或纯写稿已满足目标时直接给有据答案或待复核稿，不额外开启办理链。
2. 需要资源或多部门协作时拆清：谁提供事实、谁审材料、谁确认资源、谁批准例外、谁向申请人反馈。
3. 缺材料、版本冲突、资源冲突、退回、拒绝、撤回、取消、改派或等待补件时，保留明确去向，不记成“已办成”。
4. 涉及财务、人事、法务、采购、设备安全或资产处置时，只带上下文转交专业责任人，不代替其结论。
5. 结果实际提供后，分别确认承办完成、专业符合和接收方可使用；接收异议返回原责任环节。

## 4. 输出

- 可办理的事项记录：目标、必要输入、出处、时间、未知和责任人；
- 可行动的协作记录：分项结果、等待输入、接收反馈和升级去向；
- 可供使用的结果包：实际结果、有效材料/版本、限制、未完项和接收人；
- 未完成或例外交接：原因、已做尝试、待决问题、下一责任人和已有批准/限制。

## 5. 责任与接受

- 申请人：确认用途、需求和必要材料；
- 行政承办/协调人：识别入口、组织协作和跟踪交接；
- 材料/资源提供人：提供事实、版本和可用状态；
- 审批或专业责任人：作出其权限内决定；
- 业务接收方：确认结果能否使用；
- Agent：整理、追问和形成草稿，不代替审批、采购、专业判断或承诺。

## 6. 停止与更正

目标、责任、材料版本、权限或接收条件不清时停止扩写并列出缺口。更正须保留原始来源和变更关系，更新受影响的安排、草稿和交接说明，并停止过期提醒；不能静默覆盖正式决定。

## 7. 依赖知识

- `knowledge/02_客户业务流程与场景/参考/cross-domain-pilot/administrative-case-handoff.md`
- `knowledge/03_企业AI服务与客户交付/方法/交付验收、伙伴责任与交接资产.md`
- `knowledge/03_企业AI服务与客户交付/方法/交付入口、协同与旧系统接入.md`
- `knowledge/01_企业经营与价值判断/方法/K04_customer-clarification.md`
- `knowledge/01_企业经营与价值判断/方法/K05_minimum-sufficient-route.md`

