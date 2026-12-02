# 手机端专项防护 · IPv6 / DNS / WebRTC 泄露检测与彻底封堵

> **为什么手机比电脑更容易悄悄露馅？**
> 1. 中国大陆 4G/5G 蜂窝网络与家用光猫几乎 100% 强制下发**中国公网 IPv6**，而许多手机代理默认未屏蔽 IPv6。
> 2. 手机系统自带「私人 DNS / 加密 DNS」和手机 Chrome/Edge 自带「安全 DNS」，会直接绕过代理发往国内或裸连上游。
> 3. 规则分流模式下若缺少 `Fake-IP` / `GEOIP,no-resolve`，手机会先用本地运营商 DNS 解析出 IP 再决定分流，导致 **DNS / ECS 泄露**。

---

## 一、底层原理：为什么「开全局」通常就不漏 DNS 了？和「远程 DNS」是什么关系？

这是很多用户实测时的困惑，一句话分清两者分工：

- **全局模式（Global）** 管的是 **「流量去哪儿」**：所有连接直接交给海外节点，不再做国内/国外分流判断。
- **远程 DNS / Fake-IP** 管的是 **「域名在哪儿解析」**：不在手机本地查运营商/国内 DNS，而是由海外节点（或代理隧道内的海外加密 DoH）解析。

### 为什么一开全局，测漏网站往往就不显示中国 DNS 了？
1. 在**规则分流模式（Rule）**下，当代理软件遇到未命中域名规则的网站或 `GEOIP,CN` 规则时，为了判断目标 IP 是国内还是海外，会先在手机本地用国内 DNS（114 / `223.5.5.5` / 运营商 DNS）把 IP 查出来——**这一步就已经把你的真实国内 DNS 或国内 ECS 子网暴露给测漏服务器了**。
2. 切到**全局模式**后，FlClash / Shadowrocket / Surge / Loon / Stash 不需要先查 IP 分流，会直接把域名原样发给远端节点，由**远端节点替你解析**——相当于顺手完成了远程 DNS。

### 但为什么仍必须配置好「Fake-IP / 远程 DNS」，不能只靠开全局？
1. 少数客户端（如部分 Android `v2rayNG` 或旧版 Clash `redir-host`）即便开了全局，仍可能先在本地查国内 DNS 再把 IP 丢进全局代理，照样漏 DNS/ECS。
2. 日常手机开全局会让微信、淘宝、高德等国内 App 绕去美国变慢且狂耗 VPS 流量；配好 **`Fake-IP` + 远程加密 DoH + `GEOIP,CN,DIRECT,no-resolve`** 后，**规则模式也能实现零 DNS 泄露 + 国内直连秒开**！

---

## 二、手机端 3 处最隐蔽漏点（安卓 / iPhone 逐一关闭）

### 漏点 1：关闭手机系统「私人 DNS / 加密 DNS」（安卓头号漏点）
- **通用路径**：手机 **设置** → 顶部搜索 **`私人 DNS`**（华为/荣耀搜 **`加密 DNS`**）→ 选择 **关闭**
  - **小米 / 澎湃 OS**：设置 → 更多连接 → 私人 DNS → **关闭**
  - **OPPO / 一加 / vivo**：设置 → 连接与共享（或其他网络与连接）→ 私人 DNS → **关闭**
  - **三星**：设置 → 连接 → 更多连接设置 → 私人 DNS → **关闭**
  - **原生 Android / Pixel**：设置 → 网络和互联网 → 私人 DNS → **关闭**
- **iPhone（iOS）**：进入 **设置 → 顶部 Apple ID → iCloud → 专用代理（Private Relay）** → 确认 **关闭**。

### 漏点 2：关闭手机浏览器自带「安全 DNS」
- **手机 Chrome**：右上角 `⋮` → **设置** → **隐私和安全** → **使用安全 DNS** → **关闭**
- **手机 Edge**：右下角 `≡` → **设置** → **隐私和安全** → **使用安全 DNS** → **关闭**

### 漏点 3：关闭代理客户端 IPv6 + 核对分应用代理与节点
1. **关闭 IPv6（两处都要看）**：
   - 在 FlClash / Clash Meta 中：**「网络 / VPN 设置」** 关 IPv6 + **「DNS 设置」** 关 IPv6；
   - 在 iOS Shadowrocket（小火箭）中：设置 → 连通性/代理设置 → **关闭 IPv6**；
   - 若关闭后某些 Android 机在 Wi-Fi 下仍冒出 IPv6，检查路由器后台 LAN 侧 DHCPv6 开关（或确保代理 VPN 已启用严格路由拦截 AAAA）。
2. **排查「Your IP Address 竟直接显示中国」的 4 步秒排（以 FlClash 为例）**：
   - ① 看手机顶部状态栏是否有 **「VPN / 钥匙」** 图标（没图标说明 VPN 没起或被后台杀掉）；
   - ② 切全局测试时，去「代理（Proxies）」点进 **`GLOBAL`**，确认选的是**海外独享节点**而不是 **`DIRECT`**；
   - ③ **核查「访问控制（Access Control / 分应用代理）」**：如果误开了白名单模式且漏勾了浏览器、Claude、Google Play，这些 App 会全部裸连国内！建议**直接关闭访问控制**（代理全部应用）；
   - ④ 看显示的是不是一长串字母数字（中国公网 IPv6 直连漏出）——按上一步两处关 IPv6 并断开重连代理。

---

## 三、安卓 5G 下 Google Play 下载卡在 12%（28 KB/s）彻底修法

如果你在安卓手机上通过 Google Play 下载/更新 Claude App 卡死在 12%、网速只有几十 KB/s，100% 是以下 3 个原因叠加：
1. **分流规则漏掉了 Google 下载 CDN 域名**：逛商店走 `play.google.com`，但下 APK 走 `gvt1.com` / `gvt2.com` / `gvt3.com` / `dl.google.com` / `googleapis.com`，必须在规则中强制走代理。
2. **分应用代理漏勾了系统底层下载组件**：若开启分应用代理，除 `Google Play 商店` 外必须同时勾选 **`Google Play 服务`**、**`Google 服务框架`** 与系统应用里的 **`下载管理程序 / 下载管理器`**。
3. **5G 运营商对 QUIC（UDP/443）限速**：在规则顶部加入 **`AND,((NETWORK,UDP),(DST-PORT,443)),REJECT`**，让 Google Play 0ms 回落到纯 TCP Reality，速度立刻拉满！

---

## 四、一键生成 5 大手机代理客户端防泄露配置

直接运行本仓库命令（或由 AI 调用 MCP 工具 `claude_mobile_config`）获取可直接粘贴的防泄露配置片段：

```bash
# 可选: flclash | shadowrocket | surge | loon | singbox | all
python3 scripts/claude_doctor.py mobile-config --client flclash
python3 scripts/claude_doctor.py mobile-config --client shadowrocket
```

生成内容自动包含：`ipv6: false`、`Fake-IP` + 海外 DoH、屏蔽 `UDP/443` QUIC、Claude 全域名强走代理、Google Play 下载 CDN 放行，以及带 `,no-resolve` 的国内直连规则。

---

## 五、手机设备伪装与双渠道实测验收

### 1. 手机系统设置建议（登录 Claude App 前核对）
- **首选语言**：将 **English (US)** 设为首选语言（或仅对 Claude 专用机/备用机设为英文）。
- **时区**：关闭「自动设置时区」，手动设为出口 IP 所在城市（如 `America/Los_Angeles`）。
- **出口一致**：手机代理使用与电脑**同一个独享出口 IP（至少同一国家）**，切忌电脑在美国、手机挂新加坡或日本同时登同一账号。

### 2. 双渠道实测验收零泄露（必做！）

#### 方式 A（最推荐 · 全维度一码测齐）：Claude Shield「扫码给手机体检」
在电脑端打开 **Claude Shield** 控制台 → 点击 **「扫码给手机体检」** → 用手机扫码打开一次性检测页：
- **零门槛穿透**：默认经 `https://check.claudeshield.cn` 云端易失中转（100% 内存不落盘、零日志、128 位 CSPRNG 令牌、5 分钟自动销毁、单次提交即清空），**公司 Wi-Fi AP 隔离与 4G/5G 蜂窝网络均可直接扫码**；不可达时自动回退局域网直连。
- **一次测齐 9 项核心指标**（与电脑端共用 **S / A / B / C / F** 风险等级与透明扣分）：
  1. 手机出口 IP
  2. Claude 合规地区判定（CN/HK/MO 等红线直封顶 ≤ 20）
  3. **与 Mac / Windows 电脑是否同出口 / 同国家**（跨国直接红线 ≤ 35）
  4. **4 源 IP 纯净度融合分**
  5. **WebRTC STUN 泄露**
  6. **原生 IPv6 出口检测**
  7. **真实 EDNS / ECS DNS 泄露检测**（随机 32 位 `edns.ip-api.com` 对冲探针，命中国内解析器或国内 ECS 子网直接红线 ≤ 35；超时保持未知绝不伪绿）
  8. 手机时区与出口对齐校验
  9. 手机首选系统语言

#### 方式 B（随时在线交叉验真）
在手机浏览器（关闭安全 DNS 后）打开以下站点，**分别在「规则模式」与「全局模式」各测一次**：
- [`browserleaks.com/dns`](https://browserleaks.com/dns) — 核对 `Your IP Address` 为海外独享 IP，下方 `DNS Leak Test` 全部为海外 DNS（无 China Telecom/Unicom/Mobile/AliDNS/Tencent/114）
- [`ipleak.net`](https://ipleak.net) — 同时核验 IPv4、IPv6（应为不可用/无国内地址）、WebRTC、DNS
- **交叉诊断法则**：
  - **全局不漏、规则漏** → 分流规则缺 `GEOIP,no-resolve` 或未开 `Fake-IP` / `respect-rules`；
  - **全局也漏** → 系统私人 DNS / 浏览器安全 DNS / 代理 IPv6 / 访问控制白名单未关干净。
