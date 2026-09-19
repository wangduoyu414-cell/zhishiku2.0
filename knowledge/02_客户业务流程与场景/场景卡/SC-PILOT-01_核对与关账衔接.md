---
scene_status: candidate_pilot
formal_scene_card: false
customer_fact: false
default_recall: false
source_material: knowledge/02_客户业务流程与场景/参考/cross-domain-pilot/reconciliation-period-entry.md
candidate_scene_card: true
publish_status: blocked_pending_semantic_review
runtime_status: not_run
business_evidence: false
owner_assignment_status: template_unassigned
material_status: scene_card_candidate
fact_status: not_customer_fact
contract_commitment: false
---

# SC-PILOT-01：核对与关账衔接

这是一张试制场景卡，用来验证场景卡的最小闭环。它是通用业务参考，不代表当前客户事实、当前系统状态或已完成交付。

## 1. 适用开始状态

客户说“两边对不上”“月底收不了尾”“差异一直挂着”或“账核完了但等确认”，需要先判断当前工作对象是记录核对、差异调查、结果接收，还是期间关账协调。

## 2. 必要输入

- 客户原话和本轮要解决的结果；
- 涉及的期间、记录范围、版本或截止口径；
- 已有差异清单、说明材料和提供方；
- 当前能确认的负责人、接收人和权限边界。

缺少这些信息时，先列出缺口，不把“月底忙”直接判断成某一类问题。

## 3. 关键判断与分支

1. 是缺记录、对应不上，还是双方对截止口径的理解不同？
2. 是普通匹配效率问题，还是例外项占主要时间？
3. 每项差异还缺什么事实，谁提供，谁判断解释是否足够？
4. 当前等待的是某笔差异说明，还是本期整体具备完成条件？
5. 已经被接受的是哪一部分、哪个版本、哪个期间？

根据回答选择一个主工作，必要时保留相邻工作作为后续衔接；不因为关键词相同就合并记录核对、应收跟进和期间协调。

## 4. 输出格式

输出一份简短判断包：

- 当前主工作及判断依据；
- 已确认事实、待确认事实、客户决定和建议动作；
- 本轮范围、期间、版本和不包含的范围；
- 所需材料、材料提供人、判断人和结果接受人；
- 下一步动作、完成条件和停止/升级条件；
- 仍不能判断的缺口。

判断包必须额外标出：主卡、主责任人和唯一结果记录。相邻工作只作为交接引用，不重复生成结论。

若只需一句话或局部改稿，直接返回局部结果，不强行展开完整流程。

## 5. 责任与接受

- 业务 Owner：确认本轮业务范围、期间和完成标准；
- 材料提供人：提供可定位的记录、差异说明或截止口径；
- 判断人：确认差异解释和结论是否足够；
- 接受人：确认本轮结果覆盖的范围和版本；
- Agent：帮助辨认、整理和追问，不代替业务确认、系统写入或生产授权。

## 6. 停止与更正

出现以下情况时停止扩写并返回缺口：范围或期间不明、记录版本冲突、材料权限不足、差异解释没有责任人、接受范围没有确认，或需要进入系统修改但尚未获得授权。

## 7. 依赖知识

- `knowledge/01_企业经营与价值判断/方法/K04_customer-clarification.md`
- `knowledge/01_企业经营与价值判断/方法/K05_minimum-sufficient-route.md`
- `knowledge/02_客户业务流程与场景/参考/cross-domain-pilot/reconciliation-period-entry.md`
- `knowledge/02_客户业务流程与场景/参考/financial-pilot/period-completion-coordination.md`

本卡只引用依赖知识，不复制其完整方法。正式发布前仍需做一次语义复核和一次实际业务题验证。
