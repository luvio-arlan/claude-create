# 后期养号、原生多号切换、八大红线与封号申诉退款净尘 SOP

> **AI Agent 速读导引（SSOT · 长期养号、多号安全切换、违规红线与封号全流程止损）**
> - **唯一职责**：黄金冷启动养号、官方原生 `claude setup-token` 多号安全切换（区分反代陷阱）、八大绝对红线、封号后精确顺序（**停续费 → 去 AI 味申诉 → 拒后退款 → 空间净尘与换新重开**）。
> - **分工边界**：Google Play / Apple App Store 具体退款路径与人工复议话术详见 [02-payment-google-pay.md](./02-payment-google-pay.md)（零重复引用）。

---

## 一、后期黄金养号习惯（让账号越用越稳）

1. **新号 / 新订阅「黄金 3–7 天」阶梯冷启动**：
   - 首日先开 `$20` 月付 Pro，像真实开发者一样每天 5–15 轮自然问答/写码，满 24h 后再按需升 Max / Ultra；切忌落地 5 分钟秒充顶配并开多窗口脚本狂刷。
2. **保护主力号的长保活信任态**：
   - 主力号最稳的状态是 **固定独享出口 + 长期在线会话 + 稳定 `cf_clearance`**；不要动不动清 Cookie 退出重登。
3. **多设备共用唯一前提**：
   - MacBook / Mac mini / 手机同时登录同一账号完全可行，前提是**所有设备 100% 锁定同一固定海外出口 IP 与同一套防漏逻辑**；一台走美国、一台走新加坡或裸连会直接触发风控。
4. **本地资产留底**：
   - 重要代码、提示词、`CLAUDE.md`、`skills/` 始终维护在本地 Git 仓库，不把核心成果仅存于网页聊天记录。

---

## 二、单机多号安全切换（区分已装 Claude Shield vs 备选路线）

> **选法不混搭**：
> - **已装 Claude Shield v5.0**：长期双号最稳方案是直接创建 **多个独立身份空间**（每个空间物理隔离独立 Aegis 容器 + 独立 Desktop 目录 + 独立 `CLAUDE_CONFIG_DIR` + 独立出口 IP，一键原子切换）。
> - **终端 CLI 轻量轮换（2–3 个正经订阅号）**：无论是 Claude Shield 还是未装套件的备选路线，若只需在终端快速轮换跑 Claude Code，官方原生最安全方案是 **`claude setup-token` 长效 Token 直连切换**（绝非本地反代）：

### 1. `claude setup-token` 签发与配置步骤
1. **在各号独立容器内授权**：终端执行 `claude setup-token` → 把授权链接粘入对应账号的 **Aegis（Claude Shield 对应空间；未装套件的备选路线用独立指纹浏览器窗口）** 点 `Authorize` → 授权码粘回终端获得 1 年期长效 Token（前缀 `sk-ant-oat01-`）。
2. **写入 `~/.claude/settings.json`（修 1M 长上下文报错）**：
   - `setup-token` 仅具备纯推理权限、不含读取账号资料（`user:profile`）权限，若只填 Token，切换 1M 长上下文模型时本地会因读不到订阅档位报 `not available`。
   - **正确写法**：备用 Token 放在 JSON **最外层**（严禁放进 `env` 暴露给子进程），`env` 内同步补齐 `CLAUDE_CODE_SUBSCRIPTION_TYPE`（`pro` 或 `max`）与 `CLAUDE_CODE_RATE_LIMIT_TIER`（Max 20x/Ultra 填 `default_claude_max_20x`）：
   ```json
   {
     "_ACCOUNT_1": "sk-ant-oat01-<TOKEN_1>",
     "_ACCOUNT_2": "sk-ant-oat01-<TOKEN_2>",
     "env": {
       "CLAUDE_CODE_OAUTH_TOKEN": "sk-ant-oat01-<ACTIVE_TOKEN>",
       "CLAUDE_CODE_SUBSCRIPTION_TYPE": "max",
       "CLAUDE_CODE_RATE_LIMIT_TIER": "default_claude_max_20x"
     }
   }
   ```
3. **切换与查额度 4 个细节**：
   - **改完配置必须重开终端**（已有会话只在启动时读一次配置）；切完敲 `/status` 显示旧缓存邮箱属正常，实际请求已走新 Token。
   - **原生可视化切换**：可使用开源 `CC Switch` 建官方直连档切换（本质只改写本地 `settings.json`，不拦截请求）；**务必区分**——严禁启用其第三方反代网关模式或 `Claude-3p` 混用！
   - **查实时额度**：因 `setup-token` 无 `user:profile` 权限，终端 `/usage` 与第三方查额度插件会报 `403`；直接切到对应账号的 **Aegis**（或备选路线对应的指纹窗口）看 `https://claude.ai/settings/usage` 最准且零多余探测。
   - **严禁使用 CLIProxyAPI（CPA）/ EasyCLIProxyAPI / sub2api**：此类工具在本地起反代服务伪造请求头与模拟 TLS 握手，不仅官方明令禁止，客户端一升级特征失配即封。

---

## 三、八大绝对违规禁区（2025–2026 高压红线）

1. **❌ Pro / Max 消费者 OAuth 接入第三方反代池 / 壳子（头号雷区）**：官方条款明确消费者 OAuth 仅限官方 `claude.ai`、Desktop 与未修改的官方 `Claude Code CLI`。即便把请求头伪装得一模一样，**后台行为分类器**也能一眼识破多项目并发上下文直接永封甚至连坐支付 Apple ID。第三方框架/自动化请老实走官方按量 **API Key**。
2. **❌ 触发「反蒸馏行为分类器」极端突刺**：禁止在额度快重置前写自动脚本卡点猛刷，禁止一口气灌入上百本书连续数小时洗数据；单号用量到 **~95%** 即可优雅收手或切号。
3. **❌ 主力号跑逆向工程 / 脱壳破解 / 安全渗透测试**：哪怕分析自家公司固件找 Bug，在 Anthropic 安全模型中也属高危红线，近期大量老号因此直接永封且申诉无望。
4. **❌ 多人拼车 / 合租 / 接入公司群机器人**：消费者条款严限单人独享，多 IP 多设备并发即一锅端。（注：可控亲友各自独立账号共用干净双 ISP VPS ≠ 共用账号。）
5. **❌ 让正在登录的 Claude Code 自己改代理配置或清理自己**：重启代理闪断 1 秒即用国内真实 IP 发包；让它清理自己时退出写回内存旧状态（等于白清），还会发出新旧混杂身份信号。
6. **❌ 在国内裸连邮箱直接点开 Anthropic 追踪邮件**：验证/账单邮件含 `Sendgrid` / `mail.anthropic.com` 追踪像素，点开瞬间回传真实国内 IP；一律在 **Aegis**（或备选路线独立指纹浏览器，搭配 Proton 屏蔽追踪器）中打开。
7. **❌ 同 IP 原地反复「清 Cookie 轮登多号」与跨国跳 IP**：同一 IP + 指纹反复归零 Cookie 轮登高度吻合批量养号/封号逃逸；长期多号须走 **Claude Shield 独立身份空间 + 独立出口**（极偶尔临时登正经号仅用 Aegis 无痕窗口 `⇧⌘N` 绝不清空主力容器）。
8. **❌ 旧号被封后不清本机残留 / 不换绑定商店号就原地重注，或新号执行 `claude --resume`**：必触 Ban Evasion 连环秒封。

---

## 四、旧号被封后的 4 步精准止损与换号 SOP

> [!IMPORTANT]
> **顺序铁律：第 1 分钟停续费 → 先去 AI 味申诉 → 申诉被拒再退款 → 净尘换新重开！**
> 关闭自动续费不影响申诉；但**一旦先发起退款，哪怕原本能解封也会被彻底锁死**，且苹果大额退款可能顺带封禁该美区 Apple ID。

### Step 1 · 第 1 分钟先关应用商店自动续费（防下月扣冤枉钱）
Claude 封号**不会**帮你关闭 Google Play / Apple App Store 的自动续费！立刻进入商店订阅管理取消 Claude 自动续费。

### Step 2 · 若属误封（非反代/逆向铁证），在原固定环境提交 1 次去 AI 味申诉
- **必须遵守 3 点**：① 在**原注册使用的 Aegis 空间（或备选路线原指纹窗口）+ 原固定海外出口 IP** 打开申诉表单（`claude.ai/restricted` 或邮件 Appeal 链，严禁国内裸连）；② 问题分类选 **`Other`**；③ **去除刻板 AI 公文味**，简明诚恳提交 **1 次** 后静等 24–48h（收到 `Your account has been reinstated` 即解封）。
- **可复用英文申诉模板（按实微调，勿生硬照搬）**：
```text
Hi Anthropic Support Team,

My Claude account (<your-email>) was suddenly disabled while I was working on my regular coding and writing tasks.

I am a paying <Pro / Max> subscriber via <Apple App Store / Google Play> and moved my daily development workflow to Claude and Claude Code. This account is used strictly by myself for legitimate software development. I have never shared my account, never used third-party reverse proxies or API pooling, and never engaged in scraping, distillation, or any Terms of Service violations.

Getting locked out right after paying is really frustrating. Could a human reviewer please review my account logs and consider reinstating my account? Thank you for your time.
```

### Step 3 · 确认申诉被拒 / 无望后，按商店路径追回当月费用
直接按 [02-payment-google-pay.md](./02-payment-google-pay.md) 第四节执行 **Google Play 退款** 或 **Apple `reportaproblem.apple.com` 自助 + `getsupport.apple.com` Live Chat 人工复议**。

### Step 4 · 重开新号：本机「空间净尘」+ 外部身份换新

> **Claude Code 设备 ID 真相**：它**不读取**主板序列号或网卡 MAC 地址；所谓设备标识是首次启动时本地配置生成的随机字符串 + 本地目录会话 + 系统钥匙串凭据（`账号 ID + 设备 ID + Session ID` 三元组联合分析）。

#### A. 本机 4 大残留面彻底净化（严禁用登录中的 Claude Code 清自己！）
首选 **Claude Shield 内置「空间净尘（Space Purify）」**（v5.0.6+ 执行前弹出二次确认防误触，6 工序崩溃安全事务 + 二次复检，**自动无损保鲜 `CLAUDE.md`、`skills/`、`commands/`、`agents/`**）；清理前后可用 `python3 scripts/claude_doctor.py env-audit` 只读验真：
1. **浏览器层**：彻底销毁旧容器 Cookie / `localStorage` / `cf_clearance`（**路线 A 的 Aegis 会自动轮换全新 UUID 容器并静默销毁旧数据**；仅路线 B 使用指纹浏览器时需删除旧窗口重建）。
2. **Claude Desktop 层**：清理 `~/Library/Application Support/Claude/`（Windows `%APPDATA%\Claude`）与缓存/偏好。
3. **Claude Code CLI 层**：清除 `~/.claude.json` 内 `userID`、`oauthAccount`、`cachedStatsigGates`、`firstStartTime` 等身份锚点，**保鲜 `CLAUDE.md`/`skills/`/`commands/`/`agents/`**；核查 `~/.zshrc` 等 Shell 配置中旧 `ANTHROPIC_API_KEY` / `CLAUDE_CODE_OAUTH_TOKEN`。
4. **系统钥匙串层（最易遗漏！）**：macOS 钥匙串 **`Claude Code-credentials`** 与 **`Claude Safe Storage`** 必须一并清理（只删 `~/.claude` 不清钥匙串会直接把旧 OAuth 读回串号！）。
5. **新号首登禁令**：换新号后**绝不要执行 `claude --resume`** 恢复旧号会话，直接开启全新会话！

#### B. 外部 4 项换新对照表

| 外部维度 | 决策标准 |
| :--- | :--- |
| **注册邮箱 & 浏览器容器** | **必须全新**：换从未关联过被封号的干净老邮箱或新注册 Proton/Tuta + 全新容器（Aegis 新空间或备选路线新建指纹窗口）。 |
| **支付商店账号（Apple ID / Google 账号）** | **必须全新**：旧号绑定过的美区 Apple ID / Google 账号已被 1 对 1 关联标记，复用必连坐（同一台 iPhone 设备本身通常不标记）。 |
| **验证手机号（如触发）** | **必须全新**：合规支持地区的实体 SIM / eSIM，绝不复用旧号或接码段。 |
| **出口 IP** | **先用 `claude_doctor.py ip-audit` 实测并复盘封号根因**：若因脏 IP/同 IP 多次封号/注册即弹 KYC，**必须换全新干净双 ISP IP**；若明确因操作失误（如忘开代理/反代）且原独享双 ISP 实测仍为 S/A 级、新号点注册链接未弹手机/KYC，可按风险承受度谨慎评估，**稳妥起见仍以全新干净出口为上策**。 |
