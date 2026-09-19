---
scene_status: candidate_batch_1
formal_scene_card: false
customer_fact: false
default_recall: false
source_material: knowledge/02_客户业务流程与场景/参考/cross-domain-pilot/service-poc-scope-testing-and-acceptance.md
candidate_scene_card: true
publish_status: blocked_pending_semantic_review
runtime_status: not_run
business_evidence: false
owner_assignment_status: template_unassigned
material_status: scene_card_candidate
fact_status: not_customer_fact
contract_commitment: false
---

# SC-B04：PoC 范围、测试与验收

用于把一次 PoC 或受控验证限定在可说明、可测试、可验收的范围内。本卡是通用候选卡，不代表客户已经批准项目、具备数据或完成验收。

## 1. 开始状态

客户提出“先试一下”“做个 Demo”“验证能不能用”或要求进入 PoC，但范围、数据、参与人、指标或验收方式尚未完全固定。

## 2. 必要输入

- 要验证的业务结果、用户、流程和明确的范围边界；
- 使用的数据、样本、版本、权限和提供人；
- 做什么、不做什么、入口、周期和客户配合事项；
- 测试集、指标、人工复核风险和验收人。

## 3. 关键分支

1. 范围、数据、用户、功能、指标、风险、周期和收尾条件能否写清？不能时先澄清或缩小切片。
2. 测试是否覆盖标准、高频、真实历史、边界、权限、过期、无答案和工具失败等适用反例？
3. 原功能缺陷或范围内小优化可记录后处理；新增数据、权限、人员，改变验证目标，或影响周期/成本时，进入变更评估或二期。
4. 没有代表性样本、验收人或人工回退条件时，只能输出验证设计或离线结果，不称为已验收。

## 4. 输出

- 固定的 PoC 范围、输入版本、排除项和客户配合清单；
- 与风险相称的测试集、指标、通过/失败/不确定记录；
- 失败样本、范围变更记录、未决责任；
- 验收报告草案、二期建议和停止/转人工条件。

输出必须明确标为“通过、失败或不确定”，并单列是否具备进入生产准入评估的证据包；没有证据包时不得把 PoC 结果写成生产准入结论。

## 5. 责任与接受

- 业务 Owner：确认目标、范围和完成标准；
- 数据/材料提供人：确认样本、版本和使用授权；
- 测试与判断人：检查结果、失败样本和风险；
- 验收人：确认本轮结果覆盖的范围；
- Agent：整理方案和证据，不代替批准、专业确认或客户验收。

## 6. 停止与更正

缺少范围、代表性样本、权限、验收人或回退方式时停止扩展。结果只能标为通过、失败或不确定；新证据只更正受影响的结论，并保留原输入、版本和确认历史。

## 7. 依赖知识

- `knowledge/03_企业AI服务与客户交付/方法/PoC范围、测试与验收.md`
- `knowledge/03_企业AI服务与客户交付/方法/交付验收、伙伴责任与交接资产.md`
- `knowledge/01_企业经营与价值判断/方法/K04_customer-clarification.md`
- `knowledge/01_企业经营与价值判断/方法/K05_minimum-sufficient-route.md`

