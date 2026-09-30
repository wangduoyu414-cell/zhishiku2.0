# 本机 MCP 的独立复核与实际验收

2026-09-22。独立复核者 `content_candidate_review` 只读；Owner 负责修正和执行检查。本记录只覆盖本机试验库连接，不是发布门禁或全库验收。

## 独立发现及处理

1. 最初负例 `create_document` 不是原生工具名，只能证明未知工具拒绝；缺少范围外文档的实际读取负例。Owner 保留初始记录，并新增原生 `add_document` 与控制库中已存在草稿的 `read_document`，均返回明确范围／工具拒绝。复核者读取补充结果，确认补齐这两项缺口。
2. 新增 stdio 转发器最初使用标准库默认重定向处理，可能将 Authorization 发送至 Location 指定地址。Owner 禁用全部 HTTP 跳转；独立差异复核确认代码层面解决。Owner 实际启动两个短暂本机 HTTP 端点测试，源端返回 302、目标端收到零请求；使用的凭据为合成字符串，未使用真实秘密。没有证据显示修前曾发生重定向或凭据泄漏。

## 已核边界

- 固定上游 HEAD `33c0333ec9474a6d090bab346e1d631a842bafaf`；复核者检查的九个原生实现文件与隔离构建副本字节相同，相关检出未改。
- 四工具只读知识内容，不调用 ask、写知识或网页抓取。原生工具可见性过滤与调用 guard 双重生效；列表、搜索与读文档均受 tenant/KB 范围检查。空 KB allowlist 代表整个 workspace，当前配置保留显式试验库 ID。
- 原生端点有正常限流和最后使用时间更新，不是零持久化副作用。后续语义搜索会使用配置的 embedding 服务，必须另核其实际本机配置，不能仅由“只读”推断无外部流量。
- 项目配置只给四个精确工具 `approval_mode="approve"`，与用户已授权的本机试验库只读接入相符，没有放开整个 MCP 服务或其他工具。
- 转发器只固定到 loopback 与已校验 UUID 的原生端点，不做业务检索与内容挑选；JSON/SSE 转换保留原生 JSON 对象的所有字段，属于语义保真，不是字节不变。
- 凭据不在配置中，路径被 Git 忽略且未跟踪。复核者未读取秘密值；Owner 在内存内比较当前六个秘密与服务日志，全部未命中。未据此保证所有未来宿主日志行为。

## 最终候选及执行结果

- 转发器 SHA-256：`a0cee469d5e3a25ef3738ad31eeaf7304ad3ba38913423402e1785faaf33a67d`。
- 项目配置 SHA-256：`9f6701864a5479854e17dac069d09201071e52eb6a23cbbd00e5ab5675424d0c`。
- `evaluation/runtime/mcp-scope-checks.json`：无效 token、范围外列表／搜索通过；未知工具拒绝仅按实际范围解释。
- `evaluation/runtime/mcp-scope-checks-addendum.json`：真实写工具、已存在范围外文档拒绝通过。
- `evaluation/runtime/mcp-stdio-final-smoke.json`：最终候选实际原生初始化、通知、四工具目录与结构化结果通过。
- `evaluation/runtime/codex-mcp-final-evidence.json`：Codex CLI 0.155.1 新进程读取最终项目配置，实际调用一次 `list_knowledge_bases`，收到 `zhishiku-pilot-20260922` 与 `structured_content`。未设置额外 NO_PROXY，没有修改全局代理。

旧 HTTP 502、宿主审批拒绝、修前 stdio 与最终候选记录均单独保留；不能把失败写成一次成功。独立复核者的工作是代码及证据审阅；运行检查由 Owner 执行，二者不能合称两次独立运行。

未验收：当前桌面会话热加载、其他 Agent 宿主、真实模型与正文索引、长文分页与取消／长流压力、图示消费、中文召回质量、完整 Skill 工作流及业务任务效果。空库的 semantic capability 是配置声明，不能证明这些项目。
