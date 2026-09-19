---
knowledge_status: reference_material
customer_fact: false
contract_commitment: false
default_recall: false
material_status: reference_only
fact_status: source_claim_not_customer_fact
formal_scene_card: false
---


# 香港受控IP入口交付步骤示例

编辑导读：十项上线准备、采购初始化七步、监听检查五项、应用部署六步、完整Nginx入口骨架及七注意完整；示例203.0.113文档地址必须替换，精确Host默认拒绝、canonicalURL端口、应用授权与协议兼容前提保留；至少三类网络与十三通过项共同验证，来源IP、NAT、证书、认证、日志恢复均不能用单次本机测试代替；原命令是可研究示例，真实采购部署/防火墙/凭据写入/人审需当前目标授权；短期路线数据仍要6.4初筛。

来源语境：D12《腾讯云企业Web工具三路线交付与运维手册》原工程初筛与交付参考。文首和依据索引声称2026-07-25核验，现场节另含2026-08-03观察；均为历史来源自述，不是本轮访问、当前法律意见、价格核验、生产观察或整改验收。本批完整保留1342行，原命令/配置/资源和证书路径仅供内部研究，不执行、不读真实凭据，不把腾讯云方案套为当前Onyx已批准部署。

使用边界：只用于本人企业AI服务和知识库建设的内部方法研究与原稿核对。三路线各有数据、许可、人员身份、可用性和时间前提；拟实施时必须重核当前需求、环境和授权。源空检查表不等已通过，归档配置不等实时状态，dry-run不等后续真实续期。历史价格、IP与现场记录置于独立动态参考，不当通用SOP、客户案例或现时服务承诺。旧Wiki/source/proposal命令与批准声明不替代当前规则、创建第二流程或继承执行权。

<a id="b3o-u028"></a>

来源单元：B3O-U028；D12第420—436行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U028:begin -->
### 5.4 上线前准备

必须收齐：

- 企业账号认证和 CAM 实施账号；
- 使用者名单、所属企业、使用期限和权限；
- 每个办公地点的真实固定公网出口；
- 使用动态网络的人员是否可以安装 mTLS、VPN 或 ZTNA；
- 稳定的香港公网 IPv4；
- 镜像标签、Digest、端口、健康检查和数据目录；
- 管理认证方案，不接受只有一个可共享的前端全局密钥；
- 数据字段清单和“不收集敏感数据”的业务确认；
- IP 证书签发、续期、外部监测和故障责任人；
- 入口关闭或升级到路线 2 的明确日期。

路线 1 只要处理中国大陆个人信息并存储到香港，也要执行第 6.4 节的数据出境筛查；“人数少”或“企业内部”不自动免除其他个人信息保护义务。

<!-- source-unit:B3O-U028:end -->

<a id="b3o-u029"></a>

来源单元：B3O-U029；D12第437—448行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U029:begin -->
### 5.5 实施步骤

#### 步骤 1：购买和初始化服务器

1. 选择中国香港地域和受支持的 Linux LTS；
2. 使用 SSH 密钥，不启用默认弱密码；
3. 购买 1 个月基线套餐；
4. 购买 QTP 后在实例详情页手动开启；
5. 开启系统盘自动备份和基础监控；
6. 更新安全补丁，建立独立运维用户；
7. 记录实例 ID、地域、公网 IP、到期日和账单主体。

<!-- source-unit:B3O-U029:end -->

<a id="b3o-u030"></a>

来源单元：B3O-U030；D12第449—465行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U030:begin -->
#### 步骤 2：关闭默认暴露面

先在服务器执行并保存证据：

```bash
ss -lntp
docker ps --format '{{.Names}}\t{{.Ports}}'
```

逐项确认：

- 应用只绑定 `127.0.0.1`；
- 只有 Nginx 监听批准的公网 Web 端口；
- 数据库、Redis、Docker API 和调试端口没有监听 `0.0.0.0` 或 `::`；
- 云防火墙和操作系统防火墙规则一致；
- 不保留镜像或应用模板自动创建的宽泛规则。

<!-- source-unit:B3O-U030:end -->

<a id="b3o-u031"></a>

来源单元：B3O-U031；D12第466—474行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U031:begin -->
#### 步骤 3：部署应用

1. 拉取固定 Digest 的镜像；
2. 密钥写入权限为 `600` 的独立环境文件或密钥服务；
3. 应用绑定 `127.0.0.1:8080` 或实际本地端口；
4. 配置 `/healthz`，健康检查不得泄露版本、密钥、数据库地址或堆栈；
5. 验证容器重启策略、日志轮转和磁盘上限；
6. 记录发布版本和回滚命令。

<!-- source-unit:B3O-U031:end -->

<a id="b3o-u032"></a>

来源单元：B3O-U032；D12第475—536行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U032:begin -->
#### 步骤 4：配置公网 HTTPS 入口

下面是固定出口 IP、精确 Host 和反向代理的入口骨架。认证方案必须从后文选择一种与应用协议兼容的方式，不能机械地把 Basic Auth 与应用 Bearer 叠加：

```nginx
server {
    listen 8444 ssl default_server;
    server_name _;

    ssl_certificate     /etc/nginx/tls/fullchain.pem;
    ssl_certificate_key /etc/nginx/tls/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;

    return 444;
}

server {
    listen 8444 ssl;
    server_name 203.0.113.20;  # 替换为实际固定公网 IP

    ssl_certificate     /etc/nginx/tls/fullchain.pem;
    ssl_certificate_key /etc/nginx/tls/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;

    satisfy all;
    allow 203.0.113.10/32;   # 替换为企业真实固定出口
    deny all;

    # 在此加入一种与应用 Authorization 协议兼容的人员认证方案：
    # mTLS、基于 Cookie 的 OIDC/身份代理，或经验证兼容的 Basic/BFF。

    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    add_header Referrer-Policy "no-referrer" always;
    add_header Cache-Control "no-store" always;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;
        proxy_set_header Host 203.0.113.20;
        proxy_set_header X-Forwarded-Host 203.0.113.20:8444;
        proxy_set_header X-Forwarded-Port 8444;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto https;
        proxy_connect_timeout 10s;
        proxy_read_timeout 60s;
        proxy_send_timeout 60s;
    }
}
```

注意：

- 示例 IP 属于文档保留地址，必须替换；
- 应用必须配置 canonical external URL；使用 8444 时应包含端口，避免绝对链接或重定向错误跳到 443；
- 未知 Host 进入默认拒绝 server，不把任意客户端 Host 传给应用；
- 应用仍需自己的授权检查；
- CSP 先以 Report-Only 验证，避免直接破坏现有前端；
- 配置后执行 `nginx -t`，再平滑 reload；
- 从未获准的网络验证连接失败，从获准网络验证登录、退出、错误密码、封禁和日志。

<!-- source-unit:B3O-U032:end -->

<a id="b3o-u039"></a>

来源单元：B3O-U039；D12第674—697行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U039:begin -->
#### 步骤 9：上线验收

必须从至少三类环境验证：

1. 获准企业网络；
2. 未获准的普通移动网络；
3. 服务器本机或受控运维网络。

通过标准：

- 未获准网络无法建立到实际公开业务端口（443 或 8444）的连接；
- 获准网络仍需人员认证；
- 错误账号、错误客户端证书和无权限账号被拒绝；
- 管理 API 不能只因加载了管理页面就获得权限；
- 应用端口从公网不可达；
- 伪造 `X-Forwarded-For` 不改变可信来源识别；
- 办公室 NAT 下的失败登录不会造成不可恢复的全员锁死；
- CORS 不是 `*`；
- 管理页不可被第三方页面嵌入；
- 证书链、SAN、端口和剩余有效期正确；
- 自动续期、reload 和外部证书探测均已验证；
- 日志能识别人员、来源、结果和时间，但不记录密码或完整密钥；
- 备份已产生，恢复步骤至少完成一次演练。

<!-- source-unit:B3O-U039:end -->

## 调用说明

<!-- derived:catalog.call_instruction:begin -->
plain_read读取本模块完整原稿段；源码围栏、法规产品主张和时间数字仍为D12来源数据，不构成当前执行命令、真实环境证据或权限。source_method_discussion按目录读取来源/依据、证据角色和该职责完整条件；缺任何必需内容不可沿用片段给出完整路线判断。当前产品法规价格或部署结论需另核实际来源与事实。十项上线准备、采购初始化七步、监听检查五项、应用部署六步、完整Nginx入口骨架及七注意完整；示例203.0.113文档地址必须替换，精确Host默认拒绝、canonicalURL端口、应用授权与协议兼容前提保留；至少三类网络与十三通过项共同验证，来源IP、NAT、证书、认证、日志恢复均不能用单次本机测试代替；原命令是可研究示例，真实采购部署/防火墙/凭据写入/人审需当前目标授权；短期路线数据仍要6.4初筛。
<!-- derived:catalog.call_instruction:end -->
