# Pillar 5 · 工作环境隔离、Claude Shield v5.0 与桌面代理防漏大全

> **AI Agent 速读导引（SSOT · 隔离路线单选决策、Claude Shield v5.0 / Aegis 与备选路线）**
> - **唯一职责**：给出互斥隔离路线的清晰单选决策、**主推路线（Claude Shield v5.0 + 内置 Aegis，无需指纹浏览器）**、**备选路线（仅未装套件时的手工防漏 + 指纹浏览器纠偏参数 + 台北/新加坡时区）**，以及桌面代理防漏规则与企业网排坑。
> - **路线互斥铁律**：**装了 Claude Shield（内置 Aegis）就完全不需要指纹浏览器（AdsPower 等），也不要改宿主机系统时区**——两条路线二选一，严禁混搭叠加让用户白折腾！
> - **分工边界**：手机端防泄露见 [05-mobile-leak-defense.md](./05-mobile-leak-defense.md)；多号切换与封号净尘重开见 [06-maintenance-and-redlines.md](./06-maintenance-and-redlines.md)。

---

## 一、为什么有干净 IP 还是会翻车？（5 大本机暴露源）

1. **休眠唤醒 / 开机抢跑裸连**：合盖唤醒或电脑重启时物理网卡先于 TUN 恢复，原版 `Claude.app` 或 CLI 毫秒级用国内真实 IP 重连；代理崩溃/被退出时默认回落 `DIRECT`。
2. **第三方遥测漏出**：只给 `claude.ai` / `anthropic.com` 配代理，但客户端遥测与统计（`statsig.anthropic.com`、`claudemcpclient.com`、Datadog、`googletagmanager.com` 等）命中普通分流或混入国内白名单，直接走了国内直连。
3. **让正在登录的 Claude Code 自己改代理**：修改 Clash 配置重启闪断 1 秒，正在运行的 Claude Code 立刻用国内真实 IP 发包——**任何改网络/清环境的操作，必须交由未登录 Claude 的终端或其他本地 Agent 原子执行**！
4. **时区、语言与原版图标误触**：出口在美国、进程时区却是 `Asia/Shanghai` 与 `zh-CN`；Claude Desktop 自动更新在 `/Applications` 复活原版 `Claude.app`，手滑点开即绕过防护。
5. **底层旁路泄露**：原生公网 IPv6、QUIC（UDP/443）、WebRTC STUN、明文 DNS（53/853）或 **Tailscale MagicDNS（`100.100.100.100`）** 绕过代理直连。

---

## 二、工作环境隔离路线对比（四选一互斥，绝不混搭叠加）

> [!IMPORTANT]
> **给新手和 AI Agent 的选路铁律**：下面 4 条路线是**替代关系**，不是叠加关系！
> - **macOS / Windows 用户直接走路线 A（Claude Shield v5.0 + 内置 Aegis）就够了**——**完全不需要再装 AdsPower 等指纹浏览器，也不需要改电脑系统时区或手写防火墙脚本**！
> - **只有 Linux 用户、或明确不愿装 Claude Shield 的用户**，才从路线 B / C / D 中单选一条。

| 路线 | 代表方案 | 覆盖范围 | 核心优势 | 局限与定位 |
| :--- | :--- | :--- | :--- | :--- |
| **路线 A · 原生全栈套件（⭐ macOS / Windows 首选）** | **`Claude Shield v5.0`（内置 `Aegis` 浏览器）** | **网页（Aegis）+ Desktop + CLI + 手机伴侣/扫码体检** | **免费开源、零虚拟机损耗、直接替代指纹浏览器**；0ms 断线闸门 + 近实时出口告警 + `pf`/`WFP` 防泄露 + 引擎层无感锁时区/语言 + 空间净尘 | 暂不支持 Linux 桌面；**95% 个人与专业开发者一步到位首选** |
| **路线 B · 纯手工 DIY + 指纹浏览器（备选）** | **手动 Clash 防火墙 + `AdsPower` 等指纹浏览器 + 改台北/新加坡时区** | 网页端（指纹浏览器）+ 手工代理兜底 CLI | 适合 **Linux** 或坚持手工控制每一条规则/已有商业指纹浏览器工作流的用户 | 指纹浏览器**管不了 Desktop/CLI 也挡不住休眠裸连**；需自行维护防火墙、无假噪音参数与系统时区；**已选路线 A 时严禁叠加！** |
| **路线 C · 海外云端终端** | **海外 VPS + Remote SSH + `tmux`** | 仅限远端 CLI | 脱离本地网络、合盖/手机均可长跑 `tmux` | 多数云 VPS 为机房 IP，无本地 GUI/网页端防护 |
| **路线 D · 本地虚拟机** | **`Claude Cage` / Lima VM** | CLI + VM 内浏览器 | 内核级命名空间/VM 强隔离 | 常驻吃 2–4GB+ 内存与续航，VM 内 TUN 配置门槛高 |

### 为什么有了 Aegis 就完全不需要指纹浏览器？（一图看懂区别）

| 维度 | **Aegis（Claude Shield 内置）** | 第三方指纹浏览器（AdsPower 等） |
| :--- | :--- | :--- |
| **多账号容器隔离** | 每个身份空间独立物理容器（WebKit / WebView2），Cookie / Storage / `cf_clearance` 零串号 | 独立环境窗口隔离网页 Cookie / Storage |
| **防检测原理** | **引擎层原生锁定出口时区与 `en-US` + 零 JS 注入魔改**（保留 100% 真实硬件渲染特征，开箱免调参） | 需手动关闭 Canvas/WebGL/Audio 假噪音才不被识破，配错反触发 Cloudflare 高级盾 |
| **断网/休眠保护** | **直挂 Rust 0ms 断线闸门 + 内核 `pf`/`WFP` 防泄露**，断网/漂移毫秒级 TCP RST 绝不裸连 | 仅依赖代理配置本身，无法守护宿主机休眠唤醒、Claude Desktop 与 Claude Code CLI |
| **成本与复杂度** | **免费开源、随 Claude Shield 一键同步安装、零维护** | 商业软件多号常需付费套餐，且与系统代理/终端割裂 |

---

## 三、首选方案：Claude Shield v5.0（macOS · Windows · 手机四端套件）

- **开源仓库**：[`luvio-arlan/claude-shield`](https://github.com/luvio-arlan/claude-shield) · **官方网站**：[`claudeshield.cn`](https://claudeshield.cn/)
- **能力边界**：只把「网络与运行环境」做到极致（出口纯净稳定、断网/漂移 0ms 不裸连、内核防旁路、时区语言一致、多账号隔离）；付款卡、手机号、使用行为与合规政策需用户自行把关，绝不承诺零封号。

### 核心 7 道硬核防线（退出状态栏界面不撤除底层防护）

1. **0ms 断线保护 + 近实时出口告警（v5.0.7 核心升级）**：
   - 本地 Rust 闸门经 `gate.sock` / Windows Named Pipe 毫秒级实时推送状态（25ms 合并，替代旧 3–15s 轮询），0ms fail-closed `TCP RST` 断流不变；
   - **先冻后验（Trip first, verify after）**：一旦检测到绑定节点/模式/TUN 变动，立即先将闸门冻结为 `exit_verifying`，待三点出口（代理 / 系统全局 / `claude.ai`）实测通过再放行或升级熔断；
   - **真实 Claude 流量即健康探针**：仅统计发往 Claude 域名的隧道，代理早期返回 `200` 但节点无首包/静默断开时立即告警，非 Claude 域名被拦截绝不误报；确认异常可同步关闭全部 Claude 桌面版与 CLI 进程。
2. **内核级 `pf`（macOS） / `WFP`（Windows）防泄露**：root 独立 helper / LocalSystem 服务（`ClaudeShieldFirewall`）在 TUN 放行前拦截公网 IPv6、QUIC、WebRTC 与直连 DNS，支持一键完整还原。
3. **Aegis 原生专属浏览器（WebKit / WebView2）**：每身份独立物理容器；**引擎层原生锁定时区与 `en-US`、禁用非代理 WebRTC、绝不回落直连、零 JS 注入魔改**（不触碰 Cloudflare 反篡改告警）；支持 `⇧⌘N` 无痕窗口。
4. **无感三端时区与语言对齐**：仅为 Aegis / Claude Desktop / CLI 注入目标出口时区与 `en-US`，**完全不改动电脑系统北京时间**，不影响微信、日历与日常办公。
5. **原版隐藏与 OAuth 登录接管**：将 `/Applications/Claude.app` 归档至 `~/.local/apps/` 防更新复活误触；系统级 URL 路由仅将 Claude 登录导向 Aegis，其他日常网页继续走你的默认浏览器。
6. **空间净尘（带二次确认）+ 多账号身份空间**：v5.0.6 起执行「空间净尘」前强制弹出二次确认对话框（默认主动作「保留账号」，防止误清健康主力号），仅用于旧号被封换新；清理 4 大残留面同时无损保鲜 `CLAUDE.md`/`skills/`/`commands/`/`agents/`；空间间硬性禁止共用出口。
7. **手机端原生伴侣（v5.0+ Android APK / iOS 17 IPA）+ 电脑扫码体检**：详见 [05-mobile-leak-defense.md](./05-mobile-leak-defense.md)。

### 一键校验安装与卸载
```bash
# 预览最新正式版与官方 SHA-256（拒绝未签名/非官方源）
python3 scripts/claude_doctor.py install-shield
# 确认后自动下载、强校验 SHA-256 并安装启动（macOS 拷贝到 /Applications + xattr -cr；Windows 拉起 Setup.exe）
python3 scripts/claude_doctor.py install-shield --apply
# 随时一键无损卸载还原
claude-shield uninstall --remove-app
```
> **桌面端防抢跑提醒**：若未通过 Claude Shield 隐藏原版 `Claude.app`，务必在系统设置中**关闭 Claude 桌面版「开机自启动」**并取消 macOS 重启时「重新打开窗口」勾选，防止重启瞬间 TUN 尚未就绪导致桌面端抢跑裸连。

---

## 四、备选路线 B（仅未装 Claude Shield 时阅读）：手工防漏 + 指纹浏览器纠偏

> [!NOTE]
> **如果你已经安装了上面的 Claude Shield v5.0（内置 Aegis），请直接跳过整个第四节！**
> 你的网页注册、收信、查额度与申诉全部在 **Aegis** 中完成即可，无需指纹浏览器，也无需改动电脑系统时区。本节仅供 **Linux 用户** 或 **明确选择路线 B 手工组合** 的用户参考。

若走路线 B 使用 **AdsPower** 等指纹浏览器隔离网页端，**务必避开「全开假噪音」的反效果坑**！

> [!WARNING]
> **实战纠偏（切勿照抄旧教程全开 Canvas/WebGL/Audio 噪音！）**：
> 打开 `Canvas`、`WebGL 图像`、`AudioContext`、`ClientRects`、`SpeechVoices` 假噪音后，浏览器每次渲染会注入随机噪点，在 **Cloudflare 高级盾** 与 **BrowserScan** 中一眼暴露为「伪造指纹浏览器」，反而疯狂弹验证！这与 **Claude Shield Aegis「零 JS 注入」** 原理完全一致。

| 配置项 | 实测最稳推荐值 | 原理 |
| :--- | :--- | :--- |
| **新建方式 / 随机指纹** | 点「新建环境」（**严禁复制被封旧环境**）；底部 **随机指纹 = 关闭** | 锁死固定设备特征，避免每次打开像换新电脑 |
| **浏览器 / 系统** | `SunBrowser`（Chrome 内核）；**匹配本机真实系统**（Mac 选 macOS，Win 选 Windows） | 严禁跨系统伪装，防底层字体与渲染穿帮 |
| **代理 & WebRTC** | 绑定独享干净 Socks5（或 `noproxy` 走本机防漏出口）；走 `noproxy` 时 **WebRTC 必选「禁用」** | 阻断 STUN 泄露本机真实 IP |
| **时区 / 地理 / 语言** | 全部开启 **基于 IP**（界面语言「基于语言」） | 自动对齐出口城市时区与 `en-US` |
| **硬件噪音（关键！）** | **仅开「媒体设备：噪音 Auto」**；`Canvas` / `WebGL 图像` / `AudioContext` / `ClientRects` / `SpeechVoices` **全部关闭（选真实）**；WebGL 元数据 / CPU / RAM / MAC 全选「真实」 | 消除伪造噪点，经 `browserscan.net` 实测可达 100% 指纹真实度（个别机型 WebGL 轻微扣分无碍） |
| **端口扫描保护 / TLS** | 端口扫描保护 **启用**；禁用 TLS 特性 **关闭** | 阻断网页探测本机代理/开发端口，保留原生 TLS 特征 |

- **裸跑无 Claude Shield 时的本机时区折中法**：若未装 Claude Shield 直接在终端跑 CLI，可将系统时区改为 **`Asia/Taipei`** 或 **`Asia/Singapore`**（同为 `UTC+8`、显示时间一分不变，但程序读不到中国大陆时区；Windows 务必同时关掉系统「自动设置时区」防自动跳回）。*已装 Claude Shield 时无需改系统时区。*

---

## 五、桌面代理防漏铁律（Clash Verge Rev / Mihomo）与企业网排坑

### 1. 最稳分流拓扑：「仅纯国内白名单直连 + 其余全部锁死海外 + 零 DIRECT 回落」
- **核心原理**：国内合规要求境内服务商数据存境内，Anthropic 不可能使用境内数据商收集遥测。因此绝不能仅给 `claude.ai` 写几条代理规则，而应反向配置：
  1. **规则顶层优先级**：① 禁代理内 QUIC（`UDP/443 REJECT`）；② **Claude 全域名（`claude.ai`、`claude.com`、`anthropic.com`、`claudeusercontent.com`、`claudemcpclient.com`）与 `GEOSITE,geolocation-!cn` 必须排在国内白名单之前**——国内名单（如 `Loyalsoldier/clash-rules`）混有数百条海外统计域名（`googletagmanager.com`、`doubleclick.net` 等），不先拦走就会漏国内 IP！
  2. **仅纯国内白名单直连**：局域网/保留段（含 `100.64.0.0/10`）、`GEOSITE,CN,DIRECT`、`GEOIP,CN,DIRECT,no-resolve`（务必带 `,no-resolve`）；
  3. **焊死兜底无回落**：最后 `MATCH` 指向手动选择的固定「海外出口」组，且**该策略组内严禁出现 `DIRECT`**（节点挂了宁可断网，绝不静默回落国内直连）。
- **Clash Verge Rev 最优开关**：TUN ✅开（`strict-route: true`，协议栈 **`Mixed`**，`dns-hijack: [any:53, tcp://any:53]`）、开机自启 ✅开、系统代理 ❌关、DNS 覆写 ✅开（`enhanced-mode: fake-ip` + `respect-rules: true` + `ipv6: false`）、模式 **规则（Rule）**。
- **改配置防断网护栏**：先备份配置目录并写好离线 `restore.sh`；将「退出客户端 → 替换配置 → 重启 → 校验出口 → 失败自动回滚」放进单条原子脚本由非 Claude 终端执行（**切忌让正在运行的 Claude Code 自己改 Clash 配置**）。

### 2. 七大高频实操踩坑与秒解

| 现象 / 疑问 | 真相与标准解法 |
| :--- | :--- |
| **Q1：本机装了 Tailscale，为什么依然漏 DNS？** | Tailscale 开启 MagicDNS 会将首选系统 DNS 接管为 **`100.100.100.100`**，导致查询绕过 Clash TUN！请关闭 Tailscale 全局 `Override local DNS` 并重跑 `claude_doctor.py env-audit` 与 `ip-audit` 验真。 |
| **Q2：Fake-IP（`198.18.0.x`）每次重启都会变，会封号吗？** | **完全不会！** `198.18.0.x` 只在本地网卡与代理核心间流转，永不上公网；Anthropic 看到的永远是你固定的海外出口 IP。 |
| **Q3：开「系统代理」比开「TUN」更省 VPS 流量吗？** | **不会！** 省流量取决于国内直连规则；不开 TUN 只会让终端 CLI / AI 工具偷偷走国内 IP 直连，极其危险。 |
| **Q4：切到「全局模式（Global）」后突然断流 / Claude Shield 熔断？** | Clash 切全局后统一走 `GLOBAL` 组，而该组默认常停在 `DIRECT`！改选你的海外独享节点，或切回规则模式即可。 |
| **Q5：开 TUN 后连不上公司内网 / 内部网关怎么办？** | 勿关梯子！两步共存：① 全局扩展加 `prepend-rules: [DOMAIN-SUFFIX,corp.example.net,DIRECT]`；② 去「DNS 覆写 → Fake-IP 过滤」追加 `'+.corp.example.net'`。**红线**：严禁把公司 API 网关与官方 Claude 订阅混在同一套配置目录！ |
| **Q6：公司本机 VPN 与 Clash TUN 冲突怎么办？** | 仅连公司企业专线 Wi-Fi 通常不冲突（Clash 加密包套娃出美西）；若必须同时开本机公司 VPN，临时关 Clash TUN 改开系统代理，并为 CLI 显式 `export https_proxy=http://127.0.0.1:7897`。 |
| **Q7：Claude Desktop 突然记录空白并报 `Gateway returned an error (502)`？** | 误切进了第三方中转模式（目录变 `Claude-3p`，指向 `127.0.0.1:15721`）。点击页面 **「Open Setup」** 并关闭中转接管切回官方模式，原 `Claude/` 目录会话立即无损恢复。 |
