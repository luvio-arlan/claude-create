# Pillar 4 · 干净独享网络、Clearpath 路线 A/B 与 IP 科学养护

> **AI Agent 速读导引（SSOT · 出口验真、自建 VPS 架构选型与 IP 养护）**
> - **唯一职责**：4 源 IP 纯净度判读、澄径 Clearpath **路线 A（单机双 ISP）vs 路线 B（CN2 GIA 前置 + 双 ISP 落地 + 机房间 Hysteria 2 Brutal）** 架构选型、买机防坑与独享 IP 科学养护。
> - **分工边界**：Clearpath 完整服务器自动化命令、12 大服务端血泪坑与 Xray/sing-box 脱敏配置模板以 [`luvio-arlan/clearpath`](https://github.com/luvio-arlan/clearpath) 为唯一权威标准；本机代理规则与防泄露见 [04-work-environment.md](./04-work-environment.md)。

---

## 一、先测再买：4 源鲁棒融合验真（拒绝单站绿标误导）

约 60% 以上的封号源于**万人共享机场 / 被滥用低价池 / 跨国跳 IP / DNS 与 IPv6 旁路泄露**。无论是测当前节点，还是买 VPS / 静态 ISP 前验货测试 IP，一律先跑零依赖 4 源融合体检：

```bash
python3 scripts/claude_doctor.py ip-audit
# 买前提前验段/候选 IP：
python3 scripts/claude_doctor.py ip-audit --ip <CANDIDATE_IP>
```

### 4 源判读与自动决策分流（与 Claude Shield 同源）
- **4 源对称 Huber IRLS 加权融合**：`Scamalytics (34%)` + `ProxyCheck (30%)` + `IPQuery (21%)` + `IPPure (15%)`，自动抑制单源误报毛刺与陈旧零分；命中外部黑名单或权威源 `>= 75` 时强制触发高危下限。
- **必看 `ASN` 与 `Company/Org`**：
  - **顶级形态（S 级 90–100）**：`ASN` 与 `Company/Org` 均为基础运营商/双 ISP，`hosting: false`、`proxy: false`、融合分 `<= 15`、无 DNS/IPv6 泄露。
  - **伪装陷阱**：标榜“美西双 ISP”或“零欺诈评分高级版”的二手静态代理，实测常露出转租云商/RIPE 广播段或邻段污染严重（欺诈分 50+、延迟 400ms+）——务必先**月付 1 颗实测，不达标在 24h / 500MB 红线内原路退款止损**。
- **决策分流**：
  - **`S / A` 级（`>= 78` 且非机房/VPN/受限区、无红线泄露）** → 出口达标，直接进入 [04-work-environment.md](./04-work-environment.md) 部署 **Claude Shield v5.0**。
  - **`B / C / F` 级或命中共享池 / 机房 / 广播 IP / 封禁区（CN/HK/MO 等）** → 接入 **澄径 Clearpath** 自建独享出口。

---

## 二、无缝自建独享出口：澄径 Clearpath 两大黄金架构

姐妹开源项目 **澄径 Clearpath（[`luvio-arlan/clearpath`](https://github.com/luvio-arlan/clearpath)）** 已将选型、内核调优、3x-ui/sing-box 自动化部署、万能防泄露订阅、**Zero-Agent 原生桌面领航看板（macOS & Windows）**、零风控 Wi-Fi 医生与独享 IP 科学养护雷达焊成完整闭环。

### 路线 A vs 路线 B（先定架构再花钱）

| 路线 | 架构组成 | 特点与适用场景 | 协议分工（极易混淆！） |
| :--- | :--- | :--- | :--- |
| **路线 A · 单机省心流**（新手默认） | 1 台美西原生双 ISP VPS（`9929 / CMIN2 / CN2 GIA`） | 零分流心智负担、出口永久固定；适合大多数个人开发者与**已有干净双 ISP 且够用**的用户 | 全程纯 TCP **`VLESS + Reality + Vision (443/tcp)`** |
| **路线 B · 线路与身份解耦流**（速度 + 性价比天花板） | **高速 CN2 GIA 前置机**（3x-ui + Xray 26.x，1Gbps 大口子）＋ **美西双 ISP 纯落地机**（`sing-box 1.14+`，如年付特价 4837 双 ISP） | **全端订阅零改动**；仅 **Google（含 Play 6 域名防送中）+ 海外高风控 AI + `1.1.1.1/32` 探针**死锁走干净落地，其余大流量直出前置机；落地脏了 5 秒热切换 | **① 客户端 ↔ 前置机（国内跨海）**：必须纯 TCP `VLESS + Reality + Vision`（防国内 UDP QoS 断流）；<br>**② 前置机 ↔ 落地机（美西机房间内联）**：先双向 `mtr` 实测，`<20ms` 且 `<5%` 丢包用 **SS2022**；若绕路或任一方向丢包 `>=5%`，升级原生 **Hysteria 2 + `force-brutal`**（`pinnedPeerCertSha256` 证书指纹钉扎 + Xray `finalmask.quicParams`，禁 TCP Mux） |

> [!IMPORTANT]
> **精准纠偏 Hysteria 2 边界**：
> - **国内 ↔ 入口（客户端直连）**：严禁用 Hysteria 2——白天/晚高峰国内运营商（尤以移动 5G 为甚）对 UDP 针对性 QoS 极易随机断流，必须统一纯 TCP `VLESS + Reality + Vision (443/tcp)` + 禁代理内 QUIC `UDP/443`。
> - **海外机房间内联（仅路线 B 高丢包链路）**：海外骨干无国内 UDP QoS，实测 20% 丢包链路启用原生 `Hysteria 2 + force-brutal` 可将 `claude.ai` `>500ms` 卡顿从 `6/15` 降至 `0/15`、吞吐从 `2.3 Mbps` 提至 `60.4 Mbps`。

---

## 三、选机、线路与服务端 8 大实战避坑

1. **三大运营商回程铁律**：
   - **中国电信**：认准 **`CN2 GIA（AS4809）`**（电信跨网走联通 `9929` 晚高峰常突发 10%–20% 丢包）；
   - **中国联通**：`AS9929` 或 `CN2 GIA` 均稳，次选 `4837`；
   - **中国移动**：认准 **`CMIN2（AS58807）`** 或 `CN2 GIA`，性价比最高。
   - **搬瓦工避坑**：避开 `USCA_2`（普通直连）与 `USCA_3`（CN2 GT 晚高峰炸裂），认准 `DC6 / DC9 / DC1 / DC99`。
2. **明确广播 IP 边界**：高速 CN2 GIA 线路机常见广播 IP，**极适合做前置与日常大流量出口，但严禁裸连 Claude / OpenAI / Google Play**（极易触发 Google Play 永远「等待中…」送中黑洞或 AI 风控）；走路线 B 将 6 条 Google 域名（`geosite:google`、`googleapis.cn`、`xn--ngstr-lra8j.com`、`gvt1.com`、`gvt2.com`、`ggpht.com`）+ AI 域名 + `1.1.1.1/32` 死锁至干净双 ISP 落地即可根治。
3. **弃坑 384–512MB 廉价香港/亚太小机 & 拒交高价真家宽“焦虑税”**：
   - 廉价港/亚小机母鸡严重超售且香港 IP 被 Anthropic 地理封锁，强做港美分流极易跨国跳 IP 触发风控；
   - 高价静态住宅 VDS（如 ¥899+/年仅退站内余额）相对干净美西双 ISP 对 AI 防风控增益接近零（Linux TCP 指纹与跨洋 RTT 特征仍在），无需盲目交焦虑税；
   - 硬件底线：独立公网 IPv4 · `Debian 12` / `Ubuntu 24.04 (x86_64)` · `>= 1GB` 内存 · 10GB+ SSD。
4. **防商家高序号 `/etc/sysctl.d/999-sysctl.conf` 覆盖 `tcp_fastopen`**：写入 `99-vps-tuning.conf` 后须 `sysctl` 实测复核 `tcp_fastopen=0`、`tcp_ecn=0` 与 `fq + bbr`，避免商家镜像预置 `999-sysctl.conf` 覆盖引发跨海 SYN 黑洞（偶发 1–3s 卡顿）。
5. **VPS `/etc/resolv.conf` 坏上游与 `rotate` 坑**：部分机房屏蔽个别公共 DNS；Xray REALITY 每条新连接都会解析伪装目标，若掺入坏上游并开 `rotate`，1/3 握手会随机白等 2 秒。须先 `dig` 逐个实测、仅留可达上游且**禁用 `rotate`**。
6. **路线 B 必防 WebRTC STUN 与 Claude Shield 双通道冲突**：
   - 前置机 `routing.rules` 永远保留 `api` 在索引 `0`，索引 `1` 加 `udp 3478,19302 -> block` 堵 WebRTC 泄露（**严禁全量 UDP 走落地**）；
   - 收紧落地机 UFW 防火墙前，务必核对前置机 **`1.1.1.1/32` 与 `claude.ai` 走同一活跃落地出站**，否则会触发 Claude Shield「系统全局通道暂未连通」告警。
7. **已有养熟双 ISP 绝不为省小钱乱换机**：长期稳定在线的独享纯净 IP 信用度会持续累积，勿因每月几十元差价盲目开新 IP 盲盒；三端（电脑 / 手机 / 浏览器）必须锁定**同一国家、同一枚固定出口**，严禁上午美国下午日本跨国瞬移。
8. **节点共享边界（UUID 不影响风控，邻居行为才决定生死）**：
   - Claude 看不到 VLESS UUID，只看到公网 IP；自己备 2–3 个号（隔天错峰注册）或与**完全可控的伴侣**（各自独立账号 + 统一防泄露规则）共用同一纯净 IP 风险可控；
   - **严禁为了省钱跟管不住行为的陌生人/网友拼 IP**——对方只要有一次忘开代理、接反代池或跑爬虫，整枚 IP 信誉连坐崩盘。

---

## 四、独享 IP 科学养护与防“送中”铁律（零刷量反噬）

> **核心心法**：独享双 ISP IP 的纯净度靠**零噪音、零污染、零泄露**守出来，绝非靠脚本“刷”出来！

1. **严禁后台定时 `curl` / Python 刷流量“养 IP”**：裸 OpenSSL JA3 指纹高频撞 Google / WAF 会直接推高欺诈分并反噬 Claude 账号。
2. **源头防污染 5 条红线**：
   - 关闭手机 Google 位置记录（Timeline）与非必要后台定位，防止国内 GPS/Wi-Fi BSSID 经代理上报导致 Google “送中”；
   - 全程纯 TCP Reality Vision + 禁 IPv6 + 禁代理内 QUIC + Fake-IP；
   - 保持 Xray 路由阻断 BT/P2P（`protocol: ["bittorrent"] -> blocked`）；
   - 封堵出站 TCP 25 端口（防垃圾邮件牵连拉黑）；
   - 不跑端口扫描、批量爬虫或高并发压测。
3. **每日低噪观测与官方合规纠偏**：使用 **Clearpath「IP 养护雷达」**（Zero VPS Agent，集成 `ipquery.io` + 三源 Geo + **5 大活跃 DoH DNSBL**：Barracuda / SpamCop / UCEPROTECT L1 / DroneBL / Blocklist.de + Google 防送中三核 + `api.anthropic.com` / `cdn-cgi/trace` 零误报风控盾）。一旦意外“送中”，先堵漏止血，再通过 Google 官方纠偏入口 [`support.google.com/websearch/workflow/9308722`](https://support.google.com/websearch/workflow/9308722) 提交等待刷新。
