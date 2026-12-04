# 手机端专项防护 · Claude Shield v5.0 移动伴侣、防泄露规则与安卓/iOS 避坑

> **AI Agent 速读导引（SSOT · 手机端防泄露原理、移动套件、5 大漏点与实测验真）**
> - **唯一职责**：讲清手机端 DNS/IPv6/SIM 卡/锁屏掉线暴露根因、**Claude Shield v5.0 手机伴侣（Android APK / iOS 17 IPA）** 能力、5 客户端规则生成、安卓 Google Play 卡顿修复与双渠道验收。
> - **分工边界**：应用商店内购付款（Google Pay / 美区 App Store 礼品卡 / 72h 风控）见 [02-payment-google-pay.md](./02-payment-google-pay.md)。

---

## 一、手机比电脑更容易露馅的 5 个根因

1. **公网 IPv6 默认裸奔**：大陆 4G/5G 与家用光猫几乎 100% 强制下发中国公网 IPv6，未屏蔽时形成「IPv4 在美国、IPv6 在中国」双栈露馅。
2. **系统私人 DNS & 浏览器安全 DNS 绕过**：Android「私人 DNS」、iOS「iCloud 专用代理」与手机 Chrome/Edge「安全 DNS」会直接绕开代理发往国内或裸连上游。
3. **默认规则漏第三方遥测 & 本地解析 DNS**：缺少 `GEOSITE,geolocation-!cn` 前置、`Fake-IP` 与 `GEOIP,*,no-resolve`，会导致遥测域名走直连或先问运营商 DNS 造成 **EDNS/ECS 泄露**。
4. **iPhone 代理默认不常驻**：锁屏休眠、Wi-Fi ↔ 5G 切网或后台杀进程时，Shadowrocket（小火箭）静默断开 VPN，Claude App 后台刷新或解锁瞬间直接拿国内 IP 裸连。
5. **安卓 App 读取本地 `+86` SIM 卡**：安卓系统权限较宽松，Claude 安卓 App 启动后会读取本机 SIM 卡国家码（`+86`）；**绝不可插着国内卡裸开或用安卓模拟器**！

> **极简风控习惯**：若日常主力都在电脑写代码，手机端仅在**首次订阅 / 必要升级**时使用，日常尽量少在手机打开 Claude App，即可直接消除最大移动端暴露面；确需手机日常使用，务必确保**与电脑走同一枚固定海外出口 IP**并守齐下方全部防线。

---

## 二、首选移动防线：Claude Shield v5.0 手机伴侣（不抢 VPN 槽位）

手机系统只允许一个 VPN 在线，因此 **Claude Shield v5.0 手机端（Android 9+ 直装 `.apk` · iOS 17+ 未签名 `.ipa`）** 不抢占 VPN 槽位，与 Shadowrocket / FlClash / Surge / Loon / Sing-box 无缝共存：

- **下载直链**：[Android APK](https://github.com/luvio-arlan/claude-shield/releases/latest/download/Claude-Shield-Android.apk) · [iOS 17 未签名 IPA](https://github.com/luvio-arlan/claude-shield/releases/latest/download/Claude-Shield-iOS-unsigned.ipa)（用 AltStore / SideStore / TrollStore 自签；**不想侧载可直接用电脑端「扫码给手机体检」**，零安装）。
- **核心能力**：
  1. **一键配置（保留原有节点）**：为 FlClash / Clash Meta / Stash 生成**完整托管配置**（把用户订阅作为 `proxy-providers`，彻底杜绝规则片段找不到策略组报错），Shadowrocket / Surge / Loon 装附加模块不改原有节点，且真实送达确认后才变绿。
  2. **伴侣雷达 & 三态 IPv6 探针**：共用桌面 `S–F` 诚实评级，并行 3 端点 4.5s 精准区分 IPv6「已暴露 / 不可达 / 无法判断」；Android 提供前台低功耗切网雷达；iOS 提供快捷指令 **「先检后开」** 门禁与桌面小组件。
  3. **移动端 Aegis 隔离浏览器**：iOS 17 `WKWebsiteDataStore(forIdentifier:)` / Android `ProfileStore` 独立物理容器 + 进程内 Rust 0ms 断流闸门（原生识别 Clash Fake-IP `198.18.0.0/15` + 网络切网防抖 + 零 JS 注入）。

---

## 三、原理速通：「全局模式」vs「远程 DNS / Fake-IP」

- **全局模式（Global）** 管「流量去哪」；**远程 DNS / Fake-IP** 管「域名在哪解析」。
- 规则模式下若未配 `Fake-IP` 或 `GEOIP,CN` 漏写 `,no-resolve`，客户端会先问本地运营商 DNS 查 IP 导致 DNS/ECS 泄露；切全局后主流客户端直接把域名交远端节点解析，顺手避开了本地 DNS。
- **最佳实践**：日常仍用**规则模式（配置）**，配齐 **`Fake-IP` + 远程加密 DoH + `GEOSITE,geolocation-!cn` 前置 + `GEOIP,CN,DIRECT,no-resolve` + `FINAL/MATCH` 指向无 `DIRECT` 的固定海外组**，兼顾零泄露与国内 App 秒开。

---

## 四、手机端 5 处必查隐蔽漏点（安卓 / iPhone 逐项清零）

### 漏点 1：关闭系统「私人 DNS / iCloud 专用代理」
- **Android 通用**：系统设置 → 搜索 **`私人 DNS`**（华为/荣耀搜 **`加密 DNS`**）→ **关闭**（小米：更多连接；OPPO/一加/vivo：连接与共享；三星：连接→更多连接设置；Pixel：网络和互联网）。
- **iPhone（iOS）**：设置 → 顶部 Apple ID → **iCloud** → **专用代理（Private Relay）** → **关闭**。

### 漏点 2：关闭手机浏览器自带「安全 DNS」
- **手机 Chrome / Edge**：设置 → **隐私和安全** → **使用安全 DNS** → **关闭**。

### 漏点 3：关闭代理客户端 IPv6 & 核对规则与分应用代理
- **两处关 IPv6**：FlClash / Clash Meta 需在 **「网络/VPN」** 与 **「DNS」** 两处均关 IPv6；Shadowrocket 在连通性设置关闭 IPv6。
- **「测漏竟显示中国 IP」4 步秒排（以 FlClash 为例）**：① 顶栏是否有 VPN/钥匙图标；② 切全局时确认 `GLOBAL` 组选海外独享节点而非 `DIRECT`；③ **直接关闭「访问控制（分应用代理）」**防白名单漏勾浏览器/Claude/Play；④ 检查是否漏出长串中国公网 IPv6。

### 漏点 4：iPhone（iOS）代理必开「始终开启 / 按需求连接」（防锁屏切网裸连）
- **Shadowrocket（小火箭）**：进入 **设置 → 按需求连接** → ① **打开「始终开启」**（默认关闭！）；② 核对按需求规则中 **蜂窝数据** 与 **Wi-Fi** 均为 **连接**；③ 确认 **「睡眠时断开」= 关闭**；④ 可开「显示断开信息」；⑤ 去 iPhone **设置 → 通用 → VPN 与设备管理 → VPN → Shadowrocket `(i)`** 二次确认系统级 **「按需连接」已开**。
- Surge / Loon / Stash 同理；另可在 iPhone **设置 → 通用 → 后台 App 刷新** 酌情关闭 Claude 降低切网瞬断风险。

### 漏点 5：安卓 `+86` SIM 卡与模拟器红线 + Google Play 下载卡 12% 修复
- **安卓订阅红线**：走 Google Play 订阅时务必**拔掉国内 `+86` SIM 卡**（纯 Wi-Fi + 代理），且**严禁使用任何安卓模拟器**（如 MuMu 模拟器等虚拟标识极易秒封）。
- **Google Play 卡「等待中…」或 5G 卡 12%（28 KB/s）根治三件套**：
  1. 规则强代完整 Google 下载 CDN：`gvt1.com`、`gvt2.com`、`gvt3.com`、`xn--ngstr-lra8j.com`、`dl.google.com`、`googleapis.com`、`googleapis.cn`、`play.google.com`、`ggpht.com`（若用 Clearpath 路线 B，前置机亦须死锁走干净美西落地防广播 IP 送中）；
  2. 分应用代理若开启，须同时勾选 `Google Play 商店`、`Google Play 服务`、`Google 服务框架` 与系统 `下载管理器`；
  3. 规则顶部加 **`AND,((NETWORK,UDP),(DST-PORT,443)),REJECT`** 禁代理内 QUIC，0ms 回落纯 TCP；生效后在系统应用管理对 Play 商店执行 **强制停止 + 清除缓存** 再重下。

---

## 五、一键生成 5 大手机客户端防泄露配置 & 双渠道验真

```bash
# 可选: flclash | shadowrocket | surge | loon | singbox | all
python3 scripts/claude_doctor.py mobile-config --client flclash
python3 scripts/claude_doctor.py mobile-config --client shadowrocket
```
生成配置自动包含：`ipv6: false`、`Fake-IP` + 海外 DoH、禁 `UDP/443` QUIC、Claude 全域名（含 `claudemcpclient.com`）、Google Play 完整 CDN（含 `xn--ngstr-lra8j.com`）、`GEOSITE,geolocation-!cn` 前置于国内白名单，以及带 `,no-resolve` 的国内直连规则。

### 实测验收（缺一不可）
1. **首选 · Claude Shield「扫码给手机体检」**：电脑端控制台生成一次性二维码（默认经 `https://check.claudeshield.cn` 零日志易失内存态中转，5 分钟销毁、支持 4G/5G 与隔离 Wi-Fi，自动回退局域网），**一次测齐 9 项**：手机出口 IP、Claude 合规地区、**与电脑是否同出口/同国**、4 源纯净度、WebRTC STUN、原生 IPv6、随机 32 位对冲 EDNS/ECS DNS 泄露、时区与语言，共用 `S–F` 等级。
2. **随时在线交叉验真**：在手机浏览器（关闭安全 DNS）于 **规则模式** 与 **全局模式** 各测一次 `browserleaks.com/dns`、`ipleak.net` 与 `ipinfo.io`；另测试停掉海外节点后 `claude.ai` 应直接打不开而非回落国内。
   - **全局不漏、规则漏** → 缺 `GEOSITE,geolocation-!cn` 前置、`GEOIP,no-resolve` 或未开 `Fake-IP`；
   - **全局也漏** → 系统私人 DNS / 浏览器安全 DNS / 代理 IPv6 / 访问控制未关干净。
