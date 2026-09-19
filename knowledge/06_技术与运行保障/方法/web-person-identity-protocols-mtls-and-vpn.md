---
knowledge_status: candidate_foundation
material_status: method_candidate
fact_status: not_customer_fact
default_recall: false
formal_scene_card: false
contract_commitment: false
---

# Web人员身份、认证协议与受控接入

> 新版阅读提示：原定义、类型、S/C/W、指标、人工边界与来源继续保留。新增问法和分支用于内部分析；初访不要求备齐验证材料，不按场景名认定客户事实、不按固定问题数量判断完整性。

编辑导读：用户/管理面完整拓扑与七要求，Basic/Bearer四兼容选择与人员日志要求完整，两个curl不替代真实浏览器整链验收；同一Authorization协议冲突不靠叠加认证解决，mTLS/Cookie身份代理/BFF/明确改X-Management-Key的条件分别保留；mTLS七生命周期要求和六正反验收类型，VPN六拓扑要求含限时应急回退完整；设备准入不替代应用授权；五项身份优先序原文保留，共享全局key只能短期第二秘密不能人员身份，不写URL源码日志或默认长期localStorage。

来源语境：D12《腾讯云企业Web工具三路线交付与运维手册》原工程初筛与交付参考。文首和依据索引声称2026-07-25核验，现场节另含2026-08-03观察；均为历史来源自述，不是本轮访问、当前法律意见、价格核验、生产观察或整改验收。本批完整保留1342行，原命令/配置/资源和证书路径仅供内部研究，不执行、不读真实凭据，不把腾讯云方案套为当前Onyx已批准部署。

使用边界：只用于本人企业AI服务和知识库建设的内部方法研究与原稿核对。三路线各有数据、许可、人员身份、可用性和时间前提；拟实施时必须重核当前需求、环境和授权。源空检查表不等已通过，归档配置不等实时状态，dry-run不等后续真实续期。历史价格、IP与现场记录置于独立动态参考，不当通用SOP、客户案例或现时服务承诺。旧Wiki/source/proposal命令与批准声明不替代当前规则、创建第二流程或继承执行权。

<a id="b3o-u020"></a>

来源单元：B3O-U020；D12第272—301行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U020:begin -->
### 4.6 用户面与管理面分离

最小结构应是：

```text
批准的用户来源
    │
    ▼
云防火墙 / VPN / ZTNA / mTLS
    │
    ▼
Nginx TLS 入口（唯一公网 Web 进程）
    │
    ├── 普通用户认证：OIDC / SSO / 应用账号
    └── 管理认证：更严格的人员身份、MFA 或客户端证书
            │
            ▼
      127.0.0.1:应用端口
```

管理端必须满足：

- 不把“知道 URL”当权限；
- 不把一个共享全局管理密钥当作人员身份；
- 浏览器不长期保存高权限全局密钥；
- 管理员使用独立账号，能够停用、审计和追责；
- 支持应用内 MFA、OIDC/SSO，或在反向代理层接入身份代理；
- 短期使用 Basic Auth 时，每人独立账号，TLS 必须启用，并保留应用自己的授权检查；
- 普通用户认证和管理权限分开，不能只依靠前端隐藏按钮。

<!-- source-unit:B3O-U020:end -->

<a id="b3o-u033"></a>

来源单元：B3O-U033；D12第537—549行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U033:begin -->
#### Basic Auth 与应用 Bearer 的兼容边界

Basic Auth 和 Bearer 都使用 HTTP `Authorization` 头。若现有管理 UI 发送 `Authorization: Bearer <management-key>`，直接在同一入口增加 Nginx Basic Auth 会发生协议冲突：浏览器无法同时在一个请求里发送两种 `Authorization` 方案，上游还可能收到 Basic 凭据而不是应用 Bearer。

可执行的选择只有：

1. 外层使用 mTLS，保留应用 Bearer；
2. 外层使用基于 Cookie 的 OIDC/SSO 身份代理，保留应用 Bearer；
3. 建立 BFF/身份网关，由服务端保存并注入管理 key，浏览器不再接触全局密钥；
4. 只有在前端明确改为使用 `X-Management-Key` 时，才可让 Basic Auth 独占 `Authorization`，并在代理到应用前清除 Basic `Authorization`。这种方式仍是短期过渡。

采用 Basic 时，账号必须按人创建，不共享；htpasswd 文件位于 Web 根之外，使用 bcrypt 等适当哈希，权限仅授予 root 和 Nginx 运行组，日志格式包含 `$remote_user`。验收必须使用真实浏览器完成管理 UI 的完整操作，不能只用两个独立 curl 分别证明 Basic 和 Bearer 可用。

<!-- source-unit:B3O-U033:end -->

<a id="b3o-u034"></a>

来源单元：B3O-U034；D12第550—573行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U034:begin -->
#### 步骤 5：可选 mTLS

终端受控但没有固定出口时，可增加：

```nginx
ssl_client_certificate /etc/nginx/mtls/client-ca.pem;
ssl_verify_client on;
ssl_verify_depth 2;
# 若采用 CRL 吊销方案：
ssl_crl /etc/nginx/mtls/client-ca.crl;
```

mTLS 不是只生成一张客户端证书。交付前必须存在：

- 每人或每设备独立证书；
- 私钥保护和不可导出策略；
- 入职、换机、丢失、离职的签发和吊销流程；
- CRL、短期客户端证书或其他可执行的失效机制；
- 证书主题到人员/设备的日志映射；
- 客户端证书通过后仍执行应用层授权；
- CA 私钥离线或由受控证书系统保存。

验收同时覆盖：无客户端证书、错误签发者、过期证书、已吊销证书、换机后旧证书和正常新证书。若不使用 CRL，应明确采用受支持的客户端 OCSP 或足够短周期的客户端证书，并证明失效机制真实生效。

<!-- source-unit:B3O-U034:end -->

<a id="b3o-u035"></a>

来源单元：B3O-U035；D12第574—590行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U035:begin -->
#### 步骤 5B：VPN/ZTNA 可执行拓扑

当人员分散且固定白名单不可维护时，入口应改为：

```text
受管终端 → 企业 VPN/ZTNA 认证入口 → VPC/覆盖网地址 → Nginx 私网 443 → 127.0.0.1 应用
```

实施要求：

- 公网 443/8444 对业务关闭；只暴露经过批准的 VPN 服务端口，或由 ZTNA Connector 主动向平台建立出站连接；
- Nginx 绑定私网/VPC/覆盖网地址，只允许 VPN 分配网段；
- 明确自建 WireGuard/OpenVPN 还是企业 ZTNA 产品、终止位置、路由和 DNS；
- 每人独立 VPN/SSO 身份，离职或设备丢失可立即撤销；
- 验证公网无法直达，只有通过 VPN/ZTNA 路由才能访问；
- 预先定义故障回退：限时固定 IP 白名单或运维隧道，设置自动关闭时间并保留审计。

<!-- source-unit:B3O-U035:end -->

<a id="b3o-u038"></a>

来源单元：B3O-U038；D12第660—673行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U038:begin -->
#### 步骤 8：认证和会话

优先级：

```text
企业 OIDC/SSO + MFA
    > 身份代理 + MFA
    > mTLS + 应用个人账号
    > 固定 IP + 每人 Basic Auth + 应用个人账号
    > 共享全局密钥
```

共享全局密钥只能作为短期过渡的第二道秘密，不能承担人员身份。不得把它写入 URL、前端源码或日志；不要提供“记住全局管理密钥并长期保存在 localStorage”的默认体验。OWASP 明确提示，localStorage 可被同源脚本读取，不应存储会话标识或高价值认证秘密。[OWASP HTML5 安全][OWASP-LOCALSTORAGE]

<!-- source-unit:B3O-U038:end -->



## 调用说明

<!-- derived:catalog.call_instruction:begin -->
plain_read读取本模块完整原稿段；源码围栏、法规产品主张和时间数字仍为D12来源数据，不构成当前执行命令、真实环境证据或权限。source_method_discussion按目录读取来源/依据、证据角色和该职责完整条件；缺任何必需内容不可沿用片段给出完整路线判断。当前产品法规价格或部署结论需另核实际来源与事实。用户/管理面完整拓扑与七要求，Basic/Bearer四兼容选择与人员日志要求完整，两个curl不替代真实浏览器整链验收；同一Authorization协议冲突不靠叠加认证解决，mTLS/Cookie身份代理/BFF/明确改X-Management-Key的条件分别保留；mTLS七生命周期要求和六正反验收类型，VPN六拓扑要求含限时应急回退完整；设备准入不替代应用授权；五项身份优先序原文保留，共享全局key只能短期第二秘密不能人员身份，不写URL源码日志或默认长期localStorage。 本版应用展开与来源原文分层；材料和验证步骤按目标、载体及许可选取，不强制初访补齐；来源性质见本包来源承接记录，不将历史审计当作新验证。
<!-- derived:catalog.call_instruction:end -->
