<p align="center">
  <img src="./assets/hero.jpg" width="100%" alt="claude-create — Claude 订阅工程师与全链路防封专家" />
</p>

<h1 align="center">claude-create</h1>

<p align="center">
  <strong>把任意 AI Agent 变成你的「Claude 订阅与全链路防封工程师」</strong><br/>
  <sub>通用 Agent Skill + 零依赖 Python CLI &amp; stdio MCP Server · 实测 4 源 IP/DNS/IPv6/Tailscale · 衔接澄径 Clearpath 路线 A/B · SHA-256 校验代装 Claude Shield v5.0 四端套件 · Google Pay &amp; 美区 App Store 双支付攻略 · 6 关一步步陪你通关</sub>
</p>

<p align="center">
  <a href="./SKILL.md"><img src="https://img.shields.io/badge/Agent%20Skill-v1.2.0-D97757?style=for-the-badge" alt="Agent Skill v1.2.0" /></a>
  <a href="./mcp/server.py"><img src="https://img.shields.io/badge/MCP-Zero--Dep%20Python%203.8%2B-38bdf8?style=for-the-badge" alt="Zero-Dep MCP Server" /></a>
  <a href="https://github.com/luvio-arlan/clearpath"><img src="https://img.shields.io/badge/VPS%20Skill-Clearpath%20v0.5%2B-6366f1?style=for-the-badge" alt="澄径 Clearpath" /></a>
  <a href="https://github.com/luvio-arlan/claude-shield"><img src="https://img.shields.io/badge/Security%20Suite-Claude%20Shield%20v5.0-10b981?style=for-the-badge" alt="Claude Shield v5.0" /></a>
  <a href="https://github.com/luvio-arlan/claude-create/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/luvio-arlan/claude-create/ci.yml?style=for-the-badge&label=CI" alt="CI" /></a>
  <img src="https://img.shields.io/badge/License-MIT-zinc?style=for-the-badge" alt="MIT License" />
</p>

---

## 一句话讲清：它解决什么？

想在中国大陆**安稳、长期、低心智负担**地用好 **Claude（网页端 / Desktop / Claude Code CLI / 手机端）**，光靠一个节点远远不够——绝大多数封号与扣费踩坑，都栽在 **5 根支柱里的短板**（脏 IP、第三方遥测/DNS/IPv6/Tailscale 漏网、休眠裸连、支付/SIM 卡风控、或触碰反代/反蒸馏/逆向红线）。

把 **`claude-create`** 装进你常用的任意 AI Agent 后，它不会甩给你几万字文档让你自己啃，而是直接化身**一步一步陪练的「Claude 订阅防封工程师」**：

```text
  [第 1 关] 实机先测 ──▶ 4 源 IP 纯净度 + EDNS/ECS DNS 泄露 + 原生 IPv6 + Tailscale DNS + 旧号痕迹
        │
  [第 2 关] 出口过关 ──▶ S/A 级放行；不达标 → 澄径 Clearpath 路线 A（单机双 ISP）/ 路线 B（CN2 GIA + 双 ISP 落地）
        │
  [第 3 关] 装防封盾 ──▶ 三路线对比 → 首选 SHA-256 校验一键代装 Claude Shield v5.0（0ms 闸门 + 近实时出口告警 + pf/WFP）
        │
  [第 4 关] 手机封堵 ──▶ 一键生成 5 客户端防漏规则 + 关私人 DNS/IPv6 + 小火箭常驻 + 移动伴侣 / 扫码体检
        │
  [第 5 关] 稳妥订阅 ──▶ 手填邮箱注册 + 有海外卡走 Google Pay / 无卡走美区 App Store 礼品卡 + 首日 $20 Pro 阶梯升
        │
  [第 6 关] 长稳养号 ──▶ 原生 setup-token 安全多号 + 八大红线 + 封号「停续费 → 去 AI 味申诉 → 退款 → 净尘重开」SOP
```

> [!IMPORTANT]
> **诚实边界**：本项目与内置诊断工具致力于从网络、运行环境、支付路径与使用习惯上最大化消除可控风险，**绝不伪造绿灯，也绝不承诺「100% 不封号」**。严禁让正在登录的 Claude Code 修改本机代理或清理自身。请始终遵守当地法律法规与 Anthropic 服务条款。

---

## 30 秒接入任意 AI Agent（Skill & MCP 双模式）

### 方式一：一键安装通用 Agent Skill（自动识别 11 款主流 Agent）

```sh
curl -fsSL https://raw.githubusercontent.com/luvio-arlan/claude-create/main/install.sh | sh
```

覆盖 **Antigravity · Claude Code · Cursor · Codex · Gemini CLI · OpenCode · Windsurf · Cline · Roo · Kiro · `~/.agents`**，亦支持 Universal Skills CLI 与 Claude Code Marketplace：

```sh
npx skills add luvio-arlan/claude-create -g
```

```text
/plugin marketplace add luvio-arlan/claude-create
/plugin install claude-create@claude-create
```

装好后直接对 AI 说一句，它会**先跑实测，再一关一关带你搞定**：

> 「用 `claude-create` 当我的 Claude 订阅防封工程师：先测一下我现在的网络和本机环境，然后一步一步带我配置好。」

### 方式二：接入零依赖 stdio MCP Server（Python 3.8+，零 `pip install`）

```json
{
  "mcpServers": {
    "claude-create": {
      "command": "python3",
      "args": ["/path/to/claude-create/mcp/server.py"]
    }
  }
}
```

接入后 Agent 立即拥有 **6 个零外部依赖实操工具**（与 CLI `scripts/claude_doctor.py` 100% 同源）：

| MCP 工具 / CLI 子命令 | 唯一核心能力 |
| :--- | :--- |
| **`claude_ip_audit`** / `ip-audit` | 4 源对称 Huber IRLS 纯净度融合（Scamalytics / ProxyCheck / IPQuery / IPPure）+ 双通道 EDNS/ECS DNS 泄露 + 原生 IPv6 + `claude.ai/cdn-cgi/trace` + **S–F 诚实评级**；支持 `--ip <IP>` 买前验货 |
| **`claude_env_audit`** / `env-audit` | 跨平台只读扫描代理端口、TUN、公网 IPv6、**Tailscale MagicDNS（`100.100.100.100`）接管**、时区/语言、Claude Shield / Aegis / Clearpath / CLI 状态与旧号残留（**绝不读取任何密钥值**） |
| **`claude_install_shield`** / `install-shield` | 解析 `luvio-arlan/claude-shield` 最新正式版与官方 `SHA256SUMS`；默认预览，加 `--apply`（`apply: true`）后自动下载、**强校验 SHA-256** 并安装启动 |
| **`claude_mobile_config`** / `mobile-config` | 一键生成 **FlClash / Shadowrocket / Surge / Loon / Sing-box** 5 大手机客户端防漏规则（含 `claudemcpclient.com`、`xn--ngstr-lra8j.com` 与 `GEOSITE,geolocation-!cn` 前置）+ 全平台检查清单 |
| **`claude_readiness_audit`** / `readiness` | 对 5 大支柱（支持 Gmail/Proton、Google Pay/美区 App Store、双 ISP/路线 B）与后期红线确定性打分，定位限制性短板 |
| **`claude_install_blueprint`** / `install-guide` | 按 macOS / Windows / Linux 返回精准安装蓝图（含 Claude Shield v5.0 四端资产直链与三路线对比） |

---

## 生态三剑客：从纯净出口到四端本地防线全闭环

| 项目 | 仓库 / 官网 | 负责层级 | 最新核心能力 |
| :--- | :--- | :--- | :--- |
| **`claude-create`**（本仓库） | [`luvio-arlan/claude-create`](https://github.com/luvio-arlan/claude-create) | **总控大脑（Skill + MCP + CLI）** | 6 关陪练向导 · 4 源 IP/DNS/IPv6/Tailscale 实测 · 一键校验装套件 · 双路线支付与封号申诉退款 SOP |
| **澄径 `clearpath`** | [`luvio-arlan/clearpath`](https://github.com/luvio-arlan/clearpath) | **纯净出口层（VPS + Wi-Fi + IP 养护）** | **路线 A** 单机双 ISP / **路线 B** 服务端解耦分流（CN2 GIA 前置 + 双 ISP 落地 + 机房间高丢包原生 **Hysteria 2 Brutal**）· Zero-Agent 原生桌面看板（macOS & Windows）· Wi-Fi 零风控医生 · **独享 IP 科学养护雷达**（`ipquery.io` + 5 大活跃 DoH DNSBL + 防送中零刷量） |
| **`claude-shield`** | [`luvio-arlan/claude-shield`](https://github.com/luvio-arlan/claude-shield) · [`claudeshield.cn`](https://claudeshield.cn/) | **四端本地防线（macOS · Windows · Android · iOS）** | **v5.0**：Rust 0ms 断线闸门 + **近实时出口告警与先冻后验** · 内核 `pf`/`WFP` 防泄露 · **Aegis 零 JS 注入专属浏览器** · 空间净尘（二次确认）· 多账号身份空间 · **手机端伴侣（不抢 VPN、一键完整托管配置、三态 IPv6 探针、移动 Aegis）** &amp; 电脑扫码体检 |

---

## 命令行直跑速查（零依赖）

```bash
python3 scripts/claude_doctor.py ip-audit                          # 实测当前出口 4 源纯净度 + DNS/IPv6 泄露
python3 scripts/claude_doctor.py ip-audit --ip 203.0.113.10        # 买 VPS / 静态 ISP 前提前验货
python3 scripts/claude_doctor.py env-audit                         # 只读体检代理、TUN、IPv6、Tailscale、套件与旧号残留
python3 scripts/claude_doctor.py install-shield                    # 预览最新版 Claude Shield 与 SHA-256（加 --apply 自动安装）
python3 scripts/claude_doctor.py mobile-config --client flclash    # 生成手机防泄露配置（flclash/shadowrocket/surge/loon/singbox/all）
python3 scripts/claude_doctor.py readiness --email-type gmail --account-age-months 24 \
  --phone-type overseas_real --payment-method google_pay_physical --ip-type dual_isp --work-env claude_shield
```

---

## AI 友好文档导航（Single Source of Truth）

全仓文档严格按**单一职责（零重复、零漂移）**拆分，人类速查与 AI Agent 按需加载均可一键直达：

| 文档路径 | 唯一职责（SSOT） | 适用场景 |
| :--- | :--- | :--- |
| [SKILL.md](./SKILL.md) | AI Agent 主控执行协议（快速意图路由表 + 6 关陪练流水线 + 安全铁律） | AI Agent 自动带练 |
| [references/01-account-and-identity.md](./references/01-account-and-identity.md) | 底层防封第一性原理、老号 vs Proton/Tuta 邮箱梯队、手填邮箱注册与 Persona KYC 分流 | 新号注册 / 弹 KYC |
| [references/02-payment-google-pay.md](./references/02-payment-google-pay.md) | **双支付优选**（有卡 Google Pay + 安卓拔 SIM 红线 vs 无卡美区 App Store 礼品卡）、首日 `$20` Pro 阶梯升、苹果 72h 风控破解与双商店退款话术 | 订阅付款 / 退款 |
| [references/03-network-and-vps.md](./references/03-network-and-vps.md) | 4 源 IP 验真、澄径 Clearpath **路线 A / 路线 B**（含 Hysteria 2 Brutal 精准边界）、三网回程与广播 IP 防坑、独享 IP 科学养护 | 选机自建 / IP 养护 |
| [references/04-work-environment.md](./references/04-work-environment.md) | 三路线隔离对比、**Claude Shield v5.0** 核心防线、AdsPower 无假噪音纠偏参数、桌面「国内白名单以外全走海外」规则、Tailscale 与公司网排坑 | 本地防漏 / 企业网 |
| [references/05-mobile-leak-defense.md](./references/05-mobile-leak-defense.md) | **Claude Shield v5.0 手机伴侣**（Android/iOS）、全局 vs 远程 DNS 原理、5 大隐蔽漏点（含小火箭常驻与安卓 SIM/Play 修复）与扫码验收 | 手机防泄露 / 体检 |
| [references/06-maintenance-and-redlines.md](./references/06-maintenance-and-redlines.md) | 黄金养号、原生 **`claude setup-token` 多号安全切换**、八大绝对红线（含反蒸馏与逆向）及封号「停续费 → 申诉 → 退款 → 净尘禁 `--resume`」SOP | 长期稳用 / 封号止损 |
| [AGENTS.md](./AGENTS.md) | 代码库架构地图、不可违背静态不变量与单一阻塞门禁 | 仓库开发 / 贡献 |

---

## 本地质量门禁

```bash
bash scripts/verify.sh
```

## License

MIT
