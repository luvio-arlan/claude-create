<h1 align="center">claude-create</h1>

<p align="center">
  <strong>中国大陆 Claude 订阅工程师与全链路防封专家 · 通用 Agent Skill + 零依赖 MCP Server</strong><br/>
  <sub>接入任意 AI Agent，秒变 Claude 订阅与网络防封专家：五维就绪体检 · 4 源 IP/DNS/IPv6 实测 · 自建双 ISP VPS 引流 · Google Pay 支付避坑 · Claude Shield 原生防泄露 · 手机零泄露 · 养号与红线闭环</sub>
</p>

<p align="center">
  <a href="./SKILL.md"><img src="https://img.shields.io/badge/Skill-SKILL.md-10b981?style=for-the-badge" alt="Agent Skill" /></a>
  <a href="./mcp/server.py"><img src="https://img.shields.io/badge/MCP-Zero--Dep%20Python%203.8%2B-38bdf8?style=for-the-badge" alt="Zero-Dep MCP Server" /></a>
  <a href="https://github.com/luvio-arlan/native-isp-vps"><img src="https://img.shields.io/badge/VPS%20Skill-native--isp--vps-6366f1?style=for-the-badge" alt="native-isp-vps" /></a>
  <a href="https://github.com/luvio-arlan/claude-shield"><img src="https://img.shields.io/badge/Desktop%20Suite-Claude%20Shield-D97655?style=for-the-badge" alt="Claude Shield" /></a>
  <img src="https://img.shields.io/badge/License-MIT-zinc?style=for-the-badge" alt="MIT License" />
</p>

---

## 为什么做 `claude-create`？

在中国大陆想安稳、长期、低心智负担地用好 **Claude（网页端 / Claude Desktop / Claude Code CLI / 手机端）**，从来不是买一个机场节点就能解决的。90% 的封号与翻车，往往死在**五个环节里的某一块短板**：

```text
  [1] 干净稳定的老号    ──▶ 1 年以上、规则 ID、有真实历史消费记录权重最高
          │
  [2] 合规海外身份      ──▶ 支持地区真实实体 SIM / 合规 eSIM（禁 +86 / GV / 接码号）
          │
  [3] 海外实体银行支付  ──▶ 首选 Google Pay（Google Play 内购）+ 海外实体卡 + 免税州账单
          │
  [4] 干净独享的网络    ──▶ 4 源实测达标 → 直进环境加固；不合格 → 引流自建美西双 ISP VPS
          │
  [5] 防泄露工作环境    ──▶ 解决休眠裸连 / DNS / IPv6 / WebRTC / 时区语言（首选 Claude Shield）
          │
  [6] 手机端 + 后期养护 ──▶ 手机私有 DNS / IPv6 封堵 + 扫码体检 + 黄金养号 + 七大绝对红线
```

过去我在搭建 **[`native-isp-vps`](https://github.com/luvio-arlan/native-isp-vps)**（自建美西原生双 ISP VPS 技能与领航看板）与开发 **[`claude-shield`](https://github.com/luvio-arlan/claude-shield)**（macOS / Windows 原生零损耗防封安全套件）的过程中，把从买机、回程线路、Google Pay 帮人订阅锁号、Stripe 冷却风控、FlClash 手机漏中国 DNS、公司内网网关冲突到旧号净尘的几十个真实血坑全部踩了一遍。

**`claude-create`** 把全部实战经验与 **2025–2026 X / 开源社区最新风控实证** 浓缩成一套 **「Skill + 零依赖 CLI + stdio MCP Server」** 的究极工程底座——任何支持 Skill 或 MCP 的 AI Agent 接入后，不仅**懂全部避坑知识**，还能**直接动手替用户实测 IP / DNS / IPv6、扫描本机环境与旧号痕迹、生成 5 大手机客户端防泄露规则并精准引流落地**。

> [!IMPORTANT]
> **诚实边界**：本项目与内置工具致力于从网络、运行环境、支付路径与使用习惯上最大化消除可控风控因子，**绝不伪造绿灯，也绝不承诺「100% 不封号」**。请始终遵守当地法律法规与 Anthropic 服务条款。

---

## 三大生态项目协同全景

| 项目 | 仓库 / 官网 | 负责层级 | 核心能力 |
| :--- | :--- | :--- | :--- |
| **`claude-create`**（本仓库） | [`luvio-arlan/claude-create`](https://github.com/luvio-arlan/claude-create) | **总控大脑（Skill + MCP + CLI）** | 五维就绪体检 · 4 源 IP/DNS/IPv6 实测 · Google Pay 订阅避坑 · 手机防泄露规则生成 · 养号习惯与七大红线 |
| **`native-isp-vps`** | [`luvio-arlan/native-isp-vps`](https://github.com/luvio-arlan/native-isp-vps) | **网络出口层（VPS + Wi-Fi）** | 美西原生双 ISP 全自动部署（纯 TCP VLESS+Reality+Vision + BBR/FQ）· 防泄露万能订阅 · Cockpit 领航看板 · 零风控 Wi-Fi 调优 |
| **`claude-shield`** | [`luvio-arlan/claude-shield`](https://github.com/luvio-arlan/claude-shield) · [`claudeshield.cn`](https://claudeshield.cn/) | **本地运行环境层（macOS · Windows）** | Rust 0ms 断线闸门 · 内核级 `pf`/`WFP` 防泄露 · Aegis 专属浏览器 · 空间净尘 · 多账号身份空间 · 扫码给手机体检 |

---

## 30 秒接入任意 Agent（Skill & MCP 双模式）

### 方式一：一键安装为通用 Agent Skill（自动识别 11 款主流 Agent）

```sh
# 零依赖 POSIX 一键安装（支持 Antigravity / Claude Code / Cursor / Codex / Gemini CLI / OpenCode / Windsurf / Cline / Roo / Kiro / ~/.agents）
curl -fsSL https://raw.githubusercontent.com/luvio-arlan/claude-create/main/install.sh | sh
```

或使用通用 Skills CLI / Claude Code 原生插件：

```sh
# Universal Agent Skills CLI
npx skills add luvio-arlan/claude-create -g
```

```text
# Claude Code Marketplace
/plugin marketplace add luvio-arlan/claude-create
/plugin install claude-create@claude-create
```

安装完成后，在任意 Agent 对话框里直接说：

> 「用 `claude-create` 帮我做一次完整的 Claude 环境与 IP 体检，告诉我缺哪一步、能不能安全订阅。」

---

### 方式二：接入零依赖 stdio MCP Server（无需 `pip install`，Python 3.8+ 开箱即用）

克隆本仓库（或指向 `install.sh` 安装目录），将以下配置加入任意支持 MCP 的客户端（Antigravity / Claude Desktop / Claude Code / Cursor / Windsurf / Cline / OpenCode）：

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

接入后 Agent 立即获得 **5 个零外部依赖的确定性工具**（与命令行 `claude_doctor.py` 100% 同源）：

| MCP 工具 / CLI 子命令 | 核心能力 |
| :--- | :--- |
| **`claude_ip_audit`** / `ip-audit` | 4 源对称 Huber IRLS 纯净度融合（Scamalytics 34% / ProxyCheck 30% / IPQuery 21% / IPPure 15%）+ 双通道 EDNS/ECS DNS 泄露 + 原生 IPv6 泄露 + `claude.ai/cdn-cgi/trace` + 时区对齐 + **S–F 诚实评级**；不合格自动推荐自建美西双 ISP VPS（支持 `--ip <IP>` 买前验段） |
| **`claude_env_audit`** / `env-audit` | 跨平台只读扫描本地代理端口、TUN 网卡、公网 IPv6、系统时区/语言、Claude Shield/Aegis/CLI 安装状态及旧号残留（含 `~/.claude.json`、`Claude-3p`、macOS 钥匙串元数据与 Shell 变量名，**绝不读取任何密钥值**） |
| **`claude_mobile_config`** / `mobile-config` | 一键生成 **FlClash / Shadowrocket / Surge / Loon / Sing-box** 5 大手机客户端防 IPv6/DNS 泄露与 Google Play CDN 放行规则 + 全品牌手机私人 DNS 关闭清单 |
| **`claude_readiness_audit`** / `readiness` | 对 5 大支柱 + 后期红线进行确定性打分，精准揪出**限制性瓶颈**并输出按优先级排序的行动清单 |
| **`claude_install_blueprint`** / `install-guide` | 按 macOS / Windows / Linux 返回精准安装步骤、Claude Shield 与 `native-isp-vps` 联动蓝图及三大工作环境对比 |

---

## 命令行快速体验（零依赖）

```bash
# 1. 实测当前出口 4 源纯净度 + EDNS DNS 泄露 + IPv6 泄露
python3 scripts/claude_doctor.py ip-audit

# 2. 买 VPS 前，提前体检候选测试 IP
python3 scripts/claude_doctor.py ip-audit --ip 203.0.113.10

# 3. 只读体检本机代理、TUN、公网 IPv6、Claude Shield 与旧号残留
python3 scripts/claude_doctor.py env-audit

# 4. 生成手机端防泄露配置（flclash / shadowrocket / surge / loon / singbox / all）
python3 scripts/claude_doctor.py mobile-config --client flclash

# 5. 五维订阅与防封就绪度评估
python3 scripts/claude_doctor.py readiness \
  --email-type gmail --account-age-months 24 \
  --phone-type overseas_real --payment-method google_pay_physical \
  --ip-type dual_isp --work-env claude_shield
```

---

## 工作环境三大隔离路线速览

解决 DNS 泄露、时区、语言与位置暴露问题，详见 [references/04-work-environment.md](./references/04-work-environment.md)：

| 路线 | 代表方案 | 核心亮点 | 局限与适用场景 |
| :--- | :--- | :--- | :--- |
| **路线 1** | **海外 VPS + Remote SSH + `tmux`** | 彻底脱离本地网络，合盖/手机均可远程长跑任务 | 多数 VPS 为机房 IP，代码需 Git 同步，无本地 GUI/网页端保护 |
| **路线 2** | **本地虚拟机（代表：Claude Cage）** | 轻量 Linux VM / 命名空间强隔离 | 吃 2–4GB+ 内存与续航，VM 内 TUN/防泄露配置门槛较高 |
| **路线 3（首选）** | **本地原生套件（代表：Claude Shield）** | **零虚拟机损耗、Rust 0ms 断线保护、内核 `pf`/`WFP` 防泄露、Aegis 浏览器、空间净尘、手机扫码体检** | 覆盖 macOS / Windows 三端全闭环，30 秒部署且支持一键无损卸载 |

---

## 仓库结构与六大深度避坑手册

```text
claude-create/
├── SKILL.md                                  # 通用 Agent Skill 主路由与 6 阶段专家工作流
├── README.md                                 # 项目总览、生态地图与 30 秒 Skill/MCP 接入指南
├── AGENTS.md                                 # 仓库架构不变量与唯一质量门禁
├── install.sh                                # 11 款主流 Agent 一键跨平台安装器
├── distribution/hosts.json                   # 多宿主分发清单
├── .claude-plugin/ & .codex-plugin/          # Claude Code & Codex 原生插件清单
├── mcp/server.py                             # 零依赖 stdio JSON-RPC 2.0 MCP Server
├── scripts/
│   ├── claude_doctor.py                      # 零依赖统一 CLI 入口
│   ├── doctor_lib/                           # 核心诊断深模块（纯净度、本机审计、手机规则、五维评估）
│   ├── check_guards.py                       # L2 静态守卫（零隐私泄露、诚实契约、版本一致、行数上限）
│   └── verify.sh                             # 唯一阻塞质量门禁（单测 + MCP 协议冒烟 + 静态守卫）
├── references/
│   ├── 01-account-and-identity.md            # Pillar 1 & 2：老号权重、规则 ID、手机号红线与 Persona KYC 真相
│   ├── 02-payment-google-pay.md              # Pillar 3：首选 Google Pay + 海外实体卡、免税州账单、1对1锁坑与退款 SOP
│   ├── 03-network-and-vps.md                 # Pillar 4：4 源 IP 解读、自建双 ISP VPS 选型、弃坑廉价香港小机与 Hysteria2
│   ├── 04-work-environment.md                # Pillar 5：三大隔离路线对比、Claude Shield 安装、AdsPower 与 Clash/企业网避坑
│   ├── 05-mobile-leak-defense.md             # 手机专项：全局 vs 远程 DNS 原理、3 处隐蔽漏点、5 客户端规则与扫码体检
│   └── 06-maintenance-and-redlines.md        # 后期养号黄金节奏、七大绝对红线（禁 OAuth 中转/拼车/邮件追踪）与净尘换号
└── tests/                                    # T0/T1/T2 确定性单元测试与 MCP 协议回归测试
```

---

## 本地质量验证

```bash
bash scripts/verify.sh
```

## License

MIT
