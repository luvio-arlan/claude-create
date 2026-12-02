# Pillar 5 · 工作环境隔离、三大路线对比与桌面代理避坑大全

> **为什么有了干净 IP 还是会翻车？**
> 实战中大量「明明买了独享美西 IP 却突然被封/弹验证」的案例，根因全在**本机工作环境细节暴露**：
> 1. **休眠唤醒裸连**：Mac 合盖唤醒瞬间物理网卡先于 TUN 恢复，后台进程毫秒级用国内真实 IP 重连。
> 2. **时区与语言冲突**：出口在洛杉矶，进程时区却是 `Asia/Shanghai`、界面语言 `zh-CN`，且遥测持续上报。
> 3. **原版图标复活误触**：Claude Desktop 自动更新会在 `/Applications` 重新生成原版 `Claude.app`，手滑一点即绕过所有代理参数。
> 4. **旁路泄露**：Electron / Node / 浏览器经由原生 IPv6、QUIC（UDP/443）、WebRTC STUN 或明文 DNS 绕过代理直连。
> 5. **多账号串号与历史残留**：共享 Cookie / Desktop 数据目录 / `~/.claude.json` / macOS 钥匙串凭据。

---

## 一、三大工作环境隔离路线深度对比

解决 DNS 泄露、时区、语言与位置暴露问题，目前主流有 **3 条成熟路线**：

| 维度 | 路线 1 · 连接海外 VPS 回传使用（Remote SSH + tmux） | 路线 2 · 本地虚拟机（代表项目：`Claude Cage` / Lima VM） | 路线 3 · 本地原生零损耗套件（代表项目：**`Claude Shield`**） ⭐首选 |
| :--- | :--- | :--- | :--- |
| **核心原理** | 直接在海外 VPS 上安装 Claude Code，本地通过终端 / VS Code Remote-SSH + `tmux` 连接操控 | 在本机运行轻量 Linux 虚拟机或容器沙盒（如 `Lee-xeo/Claude-Cage`、`PACHAKUTlQ/ClaudeCage`），把代理、指纹与环境装进 VM | 单进程内嵌 **Rust 安全内核** + 系统原生界面（macOS SwiftUI / Windows Tauri v2），0ms 本地闸门 + 内核级 `pf` / `WFP` 防泄露 + **Aegis 专属浏览器** |
| **覆盖范围** | 仅限 CLI（远程终端），不支持本地网页与 Desktop | CLI + VM 内浏览器（本地 GUI 体验弱） | **网页端（Aegis）+ 桌面端（Claude Desktop）+ 终端（Claude Code CLI）+ 手机扫码体检** 全闭环 |
| **本机资源占用** | 本地近乎零开销（依赖远端服务器算力） | **较高**（常驻 VM 吃 2–4GB+ 内存、掉电快、目录挂载 IO 损耗） | **零虚拟机损耗**，100% 原生速度，窗口收起后台自动降频 |
| **IP 质量风险** | 多数云 VPS 为机房 IDC IP，需专门选双 ISP 且防邻段污染 | 取决于为其配置的代理节点质量，VM 内 TUN/防泄露配置门槛较高 | 自动绑定你的独享双 ISP 代理，内置 **4 源风控体检 + 同地区换节点（可选）** |
| **离线挂机与多端** | **极佳**（合盖/手机 Termius 照样跑 `tmux` 长任务） | 依赖本机开机在线 | 依赖本机开机在线 |
| **适合人群** | 习惯纯云端开发、需要长时间离线挂机跑重构的极客 | 极度追求内核级 VM 隔离、愿意承担内存与配置成本的进阶用户 | **95% 个人与专业开发者首选**：开箱 30 秒部署、零性能损耗、三端统一防护且可一键无损卸载 |

---

## 二、首选方案落地：Claude Shield（macOS · Windows 原生防封套件）

- **开源仓库**：[`luvio-arlan/claude-shield`](https://github.com/luvio-arlan/claude-shield)
- **官方网站**：[`claudeshield.cn`](https://claudeshield.cn/)

### 核心 6 道硬核防线（退出状态栏 UI 不撤除底层防护）

1. **0ms 断线保护闸门（Fail-Closed）**：无锁 CAS 本地 Rust 闸门；断网/休眠唤醒/节点漂移瞬间发 TCP `RST` 切断连接，并确认异常时立即关闭全部 Claude 桌面版与 CLI 进程，杜绝毫秒级裸连。
2. **内核级 `pf`（macOS） / `WFP`（Windows）防泄露**：root 独立 helper / LocalSystem 服务在 TUN 放行前阻断公网全局 IPv6、QUIC、WebRTC STUN/TURN 与明文 DNS（53/853），重启后自动保持。
3. **Aegis 原生专属浏览器（WebKit / WebView2）**：每身份独立物理数据容器；**引擎层原生锁定出口时区与 `en-US` 语言、禁用非代理 WebRTC、绝不回落直连、零 JS 注入魔改**（不触发 Cloudflare Turnstile 篡改告警）；支持 **`⇧⌘N` 无痕窗口**（隔离本地存储且继承全套防泄露护盾）。
4. **无感三端时区与语言对齐**：自动为 Aegis、Claude Desktop、Claude Code CLI 注入目标出口时区（如 `America/Los_Angeles`）与 `en-US`；**完全不改动电脑右上角的北京时间**，不影响微信、日历与日常办公。
5. **原版隐藏与 OAuth 登录接管**：将 `/Applications/Claude.app` 归档至 `~/.local/apps/` 防误触，系统级 URL 路由自动把 Claude / Anthropic 登录授权导向 Aegis，其他日常网页继续走你的 Chrome / Safari。
6. **空间净尘 + 多账号身份空间 + 扫码给手机体检**：一键无损清旧号痕迹（保鲜 `CLAUDE.md`/`skills/`/`commands/`/`agents/`）、多账号物理隔离（硬性禁止两空间共用同一出口 IP）、一键扫码验手机 DNS/IPv6/WebRTC/出口一致性。

### 30 秒安装避坑提示
- **macOS**：下载最新 `Claude-Shield-v*-macOS-arm64.dmg` 拖入 `/Applications`；开源本地签名首次打开若提示无法验证，终端执行一次 `xattr -cr "/Applications/Claude Shield.app"` 即可。
- **Windows x64**：下载 `Claude-Shield-v*-Windows-x64-Setup.exe` 安装（自动装 Aegis 与 `ClaudeShieldFirewall` WFP 服务）；遇 SmartScreen 点「更多信息 → 仍要运行」。
- **首次登录接管确认**：先装 Claude Shield 再装 Claude Desktop 时，务必在控制台「Aegis 浏览器」页点击「一键授权」开启系统 URL 路由接管，防止点击「Continue with Google」时桌面端拉起宿主机默认 Chrome 导致指纹/Cookie 外溢。
- **无需时随时可逆**：App 内「系统设置 → 卸载并还原」或终端运行 `claude-shield uninstall --remove-app`，100% 完整还原系统改动。

---

## 三、补充方案：AdsPower 指纹浏览器正确配置（仅网页端备选）

如果因特殊场景（例如 Linux 或临时只需网页端）使用 **AdsPower** 指纹浏览器，请照抄这套实战验证参数：

| 配置项 | 推荐值 | 避坑原因 |
| :--- | :--- | :--- |
| **新建方式** | 必须点「新建浏览器」，**严禁「复制」旧环境** | 旧环境（尤其是触发过 KYC/封号的）留存了关联指纹与缓存；删除旧环境后连回收站与本地 cache 目录一并清掉 |
| **操作系统** | Mac 选 **macOS**，Win 选 **Windows** | 切勿跨系统伪装，字体列表与渲染引擎极易露馅 |
| **代理设置** | 自定义 `Socks5` → 指向本机代理（如 `127.0.0.1:7897`）或直填独享双 ISP | 点「检查代理」确认出口 IP 与目标城市一致 |
| **WebRTC** | **替换** | 对齐代理 IP，不选「真实」（会泄本地 IP） |
| **时区 / 语言** | 开启 **基于 IP 生成**（对齐 `en-US`） | 防止与出口 IP 跨区冲突 |
| **地理位置** | **询问** + 基于 IP 生成 | 禁止网站静默读真实定位 |
| **Canvas / WebGL 图像 / AudioContext** | 全部改为 **噪音（Noise）** | 选「真实」会直接透传宿主机真实硬件指纹并与旧浏览器撞指纹 |

---

## 四、桌面代理（Clash Verge Rev / Mihomo）与企业网高频避坑大全

### 1. Clash Verge Rev 日常最优开关清单
- **虚拟网卡模式（TUN）**：✅ **开**（`strict-route: true`，协议栈锁定 **`Mixed`**，切勿选 `Mips`，`dns-hijack` 含 `any:53` 与 `tcp://any:53`）
- **系统代理（System Proxy）**：❌ **关**（开了 TUN 无需再开系统代理）
- **DNS 覆写**：✅ **开**（`enhanced-mode: fake-ip` + `respect-rules: true` + 国内阿里/腾讯 DoH + 海外 Cloudflare/Google DoH）
- **IPv6**：❌ **关**（`ipv6: false`，彻底封堵国内宽带公网 IPv6 绕过代理导致 `t.co` 白屏或暴露中国 IPv6）
- **统一延迟**：✅ **开** | **代理模式**：**规则（Rule）**

### 2. 六大真实高频疑问与秒解

| 高频疑问 / 踩坑现象 | 真相与标准解法 |
| :--- | :--- |
| **Q1：Fake-IP（`198.18.0.x`）每次重启都会变，Claude 会封号吗？** | **完全不会！** `198.18.0.x` 只在你电脑本地网卡与 Clash 之间打转，根本不会发到外网；Claude 服务端看到的永远是你海外 VPS 的固定公网 IP。 |
| **Q2：开「系统代理」比开「TUN」更省 VPS 流量吗？** | **不会，耗流量几乎一模一样！** 省不省流量取决于分流规则（国内直连 `GEOSITE,CN,DIRECT` / `GEOIP,CN,DIRECT,no-resolve`），不开 TUN 只会让终端 CLI / AI 工具偷偷走国内 IP 直连，反而高危！ |
| **Q3：把 Clash 切到「全局模式（Global）」后为什么断流 / Claude Shield 暂停了？** | Clash 切全局后统一走 **`GLOBAL` 代理组**，而该组默认常停留在 **`DIRECT`（直连）**！把 `GLOBAL` 下选中你的海外独享节点，或切回「规则模式」即可秒恢复。 |
| **Q4：开了 TUN + 美国 VPS 后，连不上公司内网 / 公司内部模型网关怎么办？** | 不要关梯子！两步无感共存：① 在 Clash Verge「全局扩展覆写配置」加 `prepend-rules: [DOMAIN-SUFFIX,corp-gateway.example.net,DIRECT]`；② 去「**Clash 设置 → DNS 覆写 ⚙️ → Fake-IP 过滤**」追加 `'+.corp-gateway.example.net'`（注意不要把 `dns:` 写在 Merge 里，会被应用 DNS 设置丢弃！），重启 TUN 即通。**红线**：严禁把公司 API 网关与官方 Claude 订阅混在同一套 Claude CLI / Desktop 配置目录中！ |
| **Q5：公司 VPN 客户端与 Clash TUN 打架断网怎么办？** | 两者都在抢系统虚拟网卡路由表与 DNS。① 若只是连公司 Wi-Fi（路由器层企业跨境专线），**不冲突**，Clash 加密包会借道公司专线再送到你的美国 VPS（套娃中转且出口仍是美国）；② 若出差必须同时开本机公司 VPN，临时**关闭 Clash TUN，仅开系统代理**（浏览器和桌面版仍走美国，但终端 CLI 需手动 `export https_proxy=http://127.0.0.1:7897` 防漏连）。 |
| **Q6：Claude Desktop 突然聊天记录空白并报 `Gateway returned an error (502)`？** | 大概率误开了 CC-Switch 等本地中转工具，把桌面版切进了第三方网关模式（目录变 `Claude-3p`，请求 `127.0.0.1:15721`）。点击页面 **「Open Setup」**（并关掉中转接管）切回官方账号模式，原 `Claude/` 目录里的会话即无损恢复。 |
