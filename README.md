<p align="center">
  <img src="./assets/hero.jpg" width="100%" alt="claude-create — Claude 订阅工程师与全链路防封专家" />
</p>

<h1 align="center">claude-create</h1>

<p align="center">
  <strong>把任意 AI Agent 变成你的「Claude 订阅与防封工程师」</strong><br/>
  <sub>面向中国大陆用户的通用 Agent Skill + 零依赖 CLI + stdio MCP Server · 一键实测 IP/DNS/IPv6 · 自动引导自建双 ISP · SHA-256 校验代装 Claude Shield · 手机防泄露 · Google Pay 避坑 · 6 关一步步带你通关</sub>
</p>

<p align="center">
  <a href="./SKILL.md"><img src="https://img.shields.io/badge/Agent%20Skill-v1.1.0-D97757?style=for-the-badge" alt="Agent Skill v1.1.0" /></a>
  <a href="./mcp/server.py"><img src="https://img.shields.io/badge/MCP-Zero--Dep%20Python%203.8%2B-38bdf8?style=for-the-badge" alt="Zero-Dep MCP Server" /></a>
  <a href="https://github.com/luvio-arlan/native-isp-vps"><img src="https://img.shields.io/badge/VPS%20Skill-native--isp--vps-6366f1?style=for-the-badge" alt="native-isp-vps" /></a>
  <a href="https://github.com/luvio-arlan/claude-shield"><img src="https://img.shields.io/badge/Desktop%20Suite-Claude%20Shield-10b981?style=for-the-badge" alt="Claude Shield" /></a>
  <a href="https://github.com/luvio-arlan/claude-create/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/luvio-arlan/claude-create/ci.yml?style=for-the-badge&label=CI" alt="CI" /></a>
  <img src="https://img.shields.io/badge/License-MIT-zinc?style=for-the-badge" alt="MIT License" />
</p>

---

## 一句话讲清：它能帮你干什么？

在中国大陆想**安稳、长期、不折腾**地用好 **Claude（网页端 / Claude Desktop / Claude Code CLI / 手机端）**，光靠一个机场节点远远不够。绝大多数封号与扣费踩坑，都栽在 **5 根支柱里的某块短板**。

把 **`claude-create`** 装进你正在用的任意 AI Agent 后，它不会甩给你几千字枯燥文档让你自己猜，而是直接化身**一步一步带练的「Claude 订阅防封工程师」**：

```text
  [第 1 关] 实机先测 ──▶ 4 源 IP 纯净度 + EDNS/ECS DNS 泄露 + 原生 IPv6 + 本机旧号痕迹
        │
  [第 2 关] 出口过关 ──▶ S/A 级直接放行；B/C/F 或机房/香港小机 → 引流 native-isp-vps 自建美西双 ISP
        │
  [第 3 关] 装防封盾 ──▶ 三路线对比 → 首选一键 SHA-256 校验下载并安装 Claude Shield（零虚拟机损耗）
        │
  [第 4 关] 手机封堵 ──▶ 一键生成 5 大手机客户端防泄露规则 + 关私人 DNS/IPv6 + 扫码给手机体检
        │
  [第 5 关] 稳妥订阅 ──▶ 老号/海外身份核对 + 首选 Google Pay & 海外实体卡 + 免税州账单避坑
        │
  [第 6 关] 长稳养号 ──▶ 黄金 3–7 天冷启动 + 七大绝对红线（禁 OAuth 第三方代理/拼车/追踪邮件）
```

> [!IMPORTANT]
> **诚实边界**：本项目与内置诊断工具致力于从网络、运行环境、支付路径与使用习惯上最大化消除可控风险，**绝不伪造绿灯，也绝不承诺「100% 不封号」**。请始终遵守当地法律法规与 Anthropic 服务条款。

---

## 30 秒接入任意 AI Agent（Skill & MCP 双模式）

### 方式一：一键安装为通用 Agent Skill（自动识别 11 款主流 Agent）

```sh
curl -fsSL https://raw.githubusercontent.com/luvio-arlan/claude-create/main/install.sh | sh
```

支持 **Antigravity · Claude Code · Cursor · Codex · Gemini CLI · OpenCode · Windsurf · Cline · Roo · Kiro · `~/.agents`**。亦支持通用 Skills CLI 与 Claude Code 原生插件：

```sh
# Universal Agent Skills CLI
npx skills add luvio-arlan/claude-create -g
```

```text
# Claude Code Marketplace
/plugin marketplace add luvio-arlan/claude-create
/plugin install claude-create@claude-create
```

装好后，直接发给你的 AI 这一句，它就会**先跑体检，再一关一关带你搞定**：

> 「用 `claude-create` 当我的 Claude 订阅防封工程师：先测一下我现在的网络和本机环境，然后一步一步带我配置好。」

---

### 方式二：接入零依赖 stdio MCP Server（Python 3.8+，无需 `pip install`）

将以下配置加入任意支持 MCP 的客户端（Antigravity / Claude Desktop / Claude Code / Cursor / Windsurf / Cline / OpenCode）：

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

接入后 Agent 立即拥有 **6 个零外部依赖的实操工具**（与 CLI `scripts/claude_doctor.py` 100% 同源）：

| MCP 工具 / CLI 子命令 | 干什么用 |
| :--- | :--- |
| **`claude_ip_audit`** / `ip-audit` | 4 源对称 Huber IRLS 纯净度融合（Scamalytics 34% / ProxyCheck 30% / IPQuery 21% / IPPure 15%）+ 双通道 EDNS/ECS DNS 泄露 + IPv6 泄露 + `claude.ai/cdn-cgi/trace` + **S–F 诚实评级**；支持 `--ip <IP>` 买 VPS 前提前验段 |
| **`claude_env_audit`** / `env-audit` | 跨平台只读扫描代理端口、TUN 网卡、公网 IPv6、系统时区/语言、Claude Shield/Aegis/CLI 状态与旧号残留（含 `~/.claude.json`、`Claude-3p`、macOS 钥匙串元数据与 Shell 变量名，**绝不读取任何密钥值**） |
| **`claude_install_shield`** / `install-shield` | 自动查询 `luvio-arlan/claude-shield` 最新正式版与官方 `SHA256SUMS`；默认预览，加 `--apply`（`apply: true`）后自动下载、**强校验 SHA-256** 并自动安装/启动（macOS 拷贝到 `/Applications` + `xattr -cr` 放行，Windows 拉起 `Setup.exe`） |
| **`claude_mobile_config`** / `mobile-config` | 一键生成 **FlClash / Shadowrocket / Surge / Loon / Sing-box** 5 大手机客户端防 IPv6/DNS 泄露与 Google Play CDN 放行规则 + 全品牌手机私人 DNS 关闭清单 |
| **`claude_readiness_audit`** / `readiness` | 对 5 大支柱与后期红线确定性打分，精准定位**限制性瓶颈**并给出优先行动清单 |
| **`claude_install_blueprint`** / `install-guide` | 按 macOS / Windows / Linux 返回精准安装步骤与三大工作环境隔离对比 |

---

## 生态三剑客：从海外出口到本地三端全闭环

| 项目 | 仓库 / 官网 | 负责层级 | 一句话亮点 |
| :--- | :--- | :--- | :--- |
| **`claude-create`**（本仓库） | [`luvio-arlan/claude-create`](https://github.com/luvio-arlan/claude-create) | **总控大脑（Skill + MCP + CLI）** | 6 关一步步引导 · 4 源 IP/DNS/IPv6 体检 · 一键校验装套件 · Google Pay 与手机防泄露全攻略 |
| **`native-isp-vps`** | [`luvio-arlan/native-isp-vps`](https://github.com/luvio-arlan/native-isp-vps) | **纯净出口层（VPS + Wi-Fi）** | 美西原生双 ISP 全自动部署（纯 TCP VLESS+Reality+Vision + BBR/FQ）· 万能防泄露订阅 · 本地 Cockpit 看板 · Wi-Fi 零风控调优 |
| **`claude-shield`** | [`luvio-arlan/claude-shield`](https://github.com/luvio-arlan/claude-shield) · [`claudeshield.cn`](https://claudeshield.cn/) | **本地防护层（macOS · Windows）** | Rust 0ms 断线闸门 · 内核级 `pf`/`WFP` 防泄露 · Aegis 专属浏览器 · 空间净尘 · 多账号身份空间 · 扫码给手机体检 |

---

## 命令行直跑速查（零依赖）

```bash
# 1. 实测当前出口 4 源纯净度 + EDNS DNS 泄露 + IPv6 泄露
python3 scripts/claude_doctor.py ip-audit

# 2. 买 VPS 前提前验真候选测试 IP
python3 scripts/claude_doctor.py ip-audit --ip 203.0.113.10

# 3. 只读体检本机代理、TUN、IPv6、Claude Shield 与旧号痕迹
python3 scripts/claude_doctor.py env-audit

# 4. 一键预览 / 校验安装最新版 Claude Shield 防封套件
python3 scripts/claude_doctor.py install-shield
python3 scripts/claude_doctor.py install-shield --apply

# 5. 生成手机端防泄露配置（flclash / shadowrocket / surge / loon / singbox / all）
python3 scripts/claude_doctor.py mobile-config --client flclash

# 6. 五维订阅与防封就绪度评估
python3 scripts/claude_doctor.py readiness \
  --email-type gmail --account-age-months 24 \
  --phone-type overseas_real --payment-method google_pay_physical \
  --ip-type dual_isp --work-env claude_shield
```

---

## 工作环境三大隔离路线对比

| 路线 | 代表方案 | 核心优势 | 局限与适用场景 |
| :--- | :--- | :--- | :--- |
| **路线 1** | **海外 VPS + Remote SSH + `tmux`** | 彻底脱离本地网络，合盖/手机均可长跑任务 | 多数 VPS 为机房 IP，代码需 Git 同步，无本地 GUI/网页端防护 |
| **路线 2** | **本地虚拟机（代表：Claude Cage）** | 轻量 Linux VM / 命名空间内核隔离 | 吃 2–4GB+ 内存与续航，VM 内 TUN/防泄露配置门槛偏高 |
| **路线 3（首选）** | **本地原生套件（代表：Claude Shield）** | **零虚拟机损耗、Rust 0ms 断线闸门、内核 `pf`/`WFP` 防泄露、Aegis 浏览器、空间净尘、手机扫码体检** | 覆盖 macOS / Windows 网页 + 桌面 + CLI 三端闭环，30 秒部署且支持一键无损卸载 |

---

## 六大深度避坑手册（按需阅读）

| 手册 | 覆盖的核心实战避坑 |
| :--- | :--- |
| [01-account-and-identity.md](./references/01-account-and-identity.md) | 1 年+ 老号 / 规则 ID / 真实消费记录权重、Google 老号跨区隐坑、禁用 `+86`/GV/接码号与 Persona KYC 真相 |
| [02-payment-google-pay.md](./references/02-payment-google-pay.md) | **首选 Google Pay + 海外实体银行卡**（港卡/OCBC/Wise 实体卡）、美国免税州账单拆行填法、**Google Play 1 对 1 强绑定与「下载归属」换号坑**、Stripe 连点冷却坑与被封 1 分钟停续费退款 SOP |
| [03-network-and-vps.md](./references/03-network-and-vps.md) | 4 源 IP 解读、自建美西原生双 ISP 选型、**弃坑廉价香港/亚太小机与 Hysteria2**、三网回程避坑、`/etc/resolv.conf` 坏上游与亲友共享 UUID 风控边界 |
| [04-work-environment.md](./references/04-work-environment.md) | 三大隔离路线对比、Claude Shield 安装、AdsPower 参数、Clash 最优开关、Fake-IP 原理、切全局 `GLOBAL=DIRECT` 断流、公司内网网关/VPN 冲突与 CC-Switch 502 恢复 |
| [05-mobile-leak-defense.md](./references/05-mobile-leak-defense.md) | 讲透「开全局 vs 远程 DNS / Fake-IP」、安卓全品牌私人 DNS / 浏览器安全 DNS / iOS iCloud 专用代理 3 处关闭路径、FlClash 显示中国 4 步秒排、Google Play 5G 卡 12% 修复与扫码体检 |
| [06-maintenance-and-redlines.md](./references/06-maintenance-and-redlines.md) | 黄金 3–7 天养号、**七大绝对红线**（2026 头号红线禁 Pro/Max OAuth 接入第三方代理/壳子、禁拼车、禁国内直开官方邮件、禁原地清空 Cookie 同 IP 轮登多号等）与旧号空间净尘换号 SOP |

---

## 本地质量验证

```bash
bash scripts/verify.sh
```

## License

MIT
