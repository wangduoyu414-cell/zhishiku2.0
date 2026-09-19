---
knowledge_status: candidate_foundation
material_status: method_candidate
fact_status: not_customer_fact
default_recall: false
formal_scene_card: false
contract_commitment: false
---

# IP与域名证书续期及外部验证

> 新版阅读提示：原定义、类型、S/C/W、指标、人工边界与来源继续保留。新增问法和分支用于内部分析；初访不要求备齐验证材料，不按场景名认定客户事实、不按固定问题数量判断完整性。

编辑导读：IP证书短周期约160小时、Certbot≥5.4、七申请步骤/完整命令与HTTP80挑战Nginx、八续期条件及事故流程完整；72信息检查/48告警人工升级/24严重与至少两责任人保留，真实timer安装方式和外部实际端口证书必须共同核验；免费域名证书90天单域名及不支持IP泛多域名原口径、两更新路径完整；托管或本地新文件不等自建Nginx真实换证；dry-run/deployhook/配置校验/reload/告警和至少一次真实续期分别证明，源历史产品参数待当前版本核验；命令不自动执行。

来源语境：D12《腾讯云企业Web工具三路线交付与运维手册》原工程初筛与交付参考。文首和依据索引声称2026-07-25核验，现场节另含2026-08-03观察；均为历史来源自述，不是本轮访问、当前法律意见、价格核验、生产观察或整改验收。本批完整保留1342行，原命令/配置/资源和证书路径仅供内部研究，不执行、不读真实凭据，不把腾讯云方案套为当前Onyx已批准部署。

使用边界：只用于本人企业AI服务和知识库建设的内部方法研究与原稿核对。三路线各有数据、许可、人员身份、可用性和时间前提；拟实施时必须重核当前需求、环境和授权。源空检查表不等已通过，归档配置不等实时状态，dry-run不等后续真实续期。历史价格、IP与现场记录置于独立动态参考，不当通用SOP、客户案例或现时服务承诺。旧Wiki/source/proposal命令与批准声明不替代当前规则、创建第二流程或继承执行权。

<a id="b3o-u036"></a>

来源单元：B3O-U036；D12第591—631行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U036:begin -->
#### 步骤 6：申请公网 IP 证书

腾讯云免费域名证书不支持公网 IP。可以购买明确标注支持公网 IPv4 的证书，或使用当前已公开支持 IP 地址的 ACME CA。Let's Encrypt 的 IP 地址证书必须使用短周期配置文件，有效期约 160 小时；Certbot 使用 Webroot 申请 IP 证书需 5.4 或更高版本。[Let's Encrypt IP 证书][LE-IP-CERT] [Certbot IP 证书支持][LE-CERTBOT-IP] [Tencent 免费证书限制][T-SSL-FREE]

使用 Let's Encrypt 时：

1. 确认公网 IPv4 固定；
2. 确认 Certbot 版本满足当前 IP 证书要求；
3. HTTP-01 要求 CA 从公网连接 TCP 80：网络层需允许验证流量到 80，Nginx 应使用明确/default server 在 HTTP 层只响应 `/.well-known/acme-challenge/`，其他路径返回 404；
4. 申请时使用短周期 profile 和 IP 地址参数；
5. 证书文件由 Nginx 只读使用；
6. 部署钩子先 `nginx -t`，成功后才 reload；
7. 不用宽泛正则批量替换所有 Nginx 证书路径。

命令形态示例，具体参数以安装版本的 `certbot --help` 和官方文档复核：

```bash
certbot certonly \
  --webroot -w /var/www/acme \
  --preferred-profile shortlived \
  --ip-address 203.0.113.20
```

80 端口只提供挑战文件：

```nginx
server {
    listen 80 default_server;
    server_name _;

    location ^~ /.well-known/acme-challenge/ {
        root /var/www/acme;
        default_type text/plain;
    }

    location / {
        return 404;
    }
}
```

<!-- source-unit:B3O-U036:end -->

<a id="b3o-u037"></a>

来源单元：B3O-U037；D12第632—659行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U037:begin -->
#### 步骤 7：闭环自动续期

短周期 IP 证书不能以“脚本已经放在服务器”作为完成证据。必须验证真实运行链路：

```bash
certbot renew --dry-run --run-deploy-hooks
systemctl list-timers --all | grep -E 'certbot|snap.certbot.renew'
systemctl status certbot.timer
systemctl status snap.certbot.renew.timer
journalctl --since '7 days ago' | grep -E 'certbot|renew'
nginx -t
```

不同安装方式的 timer 名称可能不同。发行版包常见 `certbot.timer`，Snap 安装可能使用 `snap.certbot.renew.timer`；只能启用实际存在的单元，不能无条件执行一个名称后就声称续期已完成。[Certbot 自动续期][CERTBOT-RENEW]

续期验收必须同时满足：

- `renew --dry-run --run-deploy-hooks` 成功，或以等效方式单独验证部署钩子；
- 实际 timer 已启用并有下一次执行时间；
- 部署钩子验证 Nginx 配置并 reload；
- 从外部网络读取实际公开端口（443 或 8444）的新证书，而不只检查本地文件；
- 证书剩余 72 小时作信息/续期预期检查、48 小时告警、24 小时严重告警，阈值应结合实际自动续期时点避免长期噪声；
- 告警发送到至少两个长期责任人；
- 至少观察一次真实自动续期并保存签发时间、序列号和外部探测证据；
- CA 账号数据和私钥按敏感信息保护，不把整个 `/etc/letsencrypt` 长期明文复制到 `/root` 作为无限增长备份。

续期事故流程：剩余 72 小时核查 timer 和最近一次尝试；48 小时未换证时执行人工续期并升级给运维负责人；24 小时仍失败时进入严重事件，关闭公网管理入口或切换到已批准的 VPN/运维应急入口。不得要求用户忽略浏览器证书错误继续使用。

<!-- source-unit:B3O-U037:end -->

<a id="b3o-u049"></a>

来源单元：B3O-U049；D12第872—882行。完整原始说明/示例/历史记录保留，不代表本轮已执行、核验或批准。

<!-- source-unit:B3O-U049:begin -->
#### 阶段 6：域名证书和自动续期

腾讯云免费证书当前为 90 天、单域名，不支持公网 IP、泛域名或多域名；通过验证后官方口径通常为一个工作日内签发。它适合测试，但“证书已托管在腾讯云”不代表自建 Linux/Nginx 会自动替换和 reload。Lighthouse 的自动部署能力受镜像和支持场景限制，自管 Docker/Nginx 必须单独验证真实更新链路。[腾讯云免费证书][T-SSL-FREE] [Lighthouse 证书部署][T-SSL-LH]

自管 Nginx 推荐二选一：

- 使用 ACME 客户端自动申请、续期和 reload，并监控最终 HTTPS 端点；
- 购买包含明确托管、部署和续期能力的证书产品，同时验证它是否覆盖当前自建 Nginx，而不是只看控制台状态。

无论选择哪一种，验收都必须包含：续期模拟、实际 timer/任务、部署钩子、Nginx 配置校验、最终端点外部证书监测和失败告警。

<!-- source-unit:B3O-U049:end -->



## 调用说明

<!-- derived:catalog.call_instruction:begin -->
plain_read读取本模块完整原稿段；源码围栏、法规产品主张和时间数字仍为D12来源数据，不构成当前执行命令、真实环境证据或权限。source_method_discussion按目录读取来源/依据、证据角色和该职责完整条件；缺任何必需内容不可沿用片段给出完整路线判断。当前产品法规价格或部署结论需另核实际来源与事实。IP证书短周期约160小时、Certbot≥5.4、七申请步骤/完整命令与HTTP80挑战Nginx、八续期条件及事故流程完整；72信息检查/48告警人工升级/24严重与至少两责任人保留，真实timer安装方式和外部实际端口证书必须共同核验；免费域名证书90天单域名及不支持IP泛多域名原口径、两更新路径完整；托管或本地新文件不等自建Nginx真实换证；dry-run/deployhook/配置校验/reload/告警和至少一次真实续期分别证明，源历史产品参数待当前版本核验；命令不自动执行。 本版应用展开与来源原文分层；材料和验证步骤按目标、载体及许可选取，不强制初访补齐；来源性质见本包来源承接记录，不将历史审计当作新验证。
<!-- derived:catalog.call_instruction:end -->
