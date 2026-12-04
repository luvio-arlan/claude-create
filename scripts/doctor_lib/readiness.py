"""5-Pillar + Maintenance Red-Line Readiness Evaluator for safe Claude onboarding."""

from __future__ import annotations

from typing import Any, Dict, List

from .purity import risk_level_for

PILLAR_LABELS = {
    "account": "1. 干净稳定的账号",
    "identity": "2. 海外身份与手机号",
    "payment": "3. 应用商店内购与合规支付（Google Pay / 美区 App Store）",
    "network": "4. 干净独享网络（原生双 ISP / 家宽）",
    "environment": "5. 工作环境隔离（防泄露 / 时区 / 语言）",
    "habits": "6. 后期养护与违规禁区",
}


def evaluate_readiness(profile: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministic 5-pillar + maintenance risk evaluator.

    Every deduction is explainable and maps directly to a concrete reference playbook.
    Never promises zero ban risk.
    """
    score = 100
    cap = 100
    findings: List[Dict[str, Any]] = []
    actions: List[str] = []

    def add(
        pillar: str,
        severity: str,
        title: str,
        detail: str,
        penalty: int,
        cap_to: int = 100,
        ref: str = "",
        action: str = "",
    ) -> None:
        nonlocal score, cap
        score -= penalty
        cap = min(cap, cap_to)
        findings.append(
            {
                "pillar": pillar,
                "pillar_label": PILLAR_LABELS[pillar],
                "severity": severity,
                "title": title,
                "detail": detail,
                "penalty": -penalty,
                "reference": ref,
            }
        )
        if action and action not in actions:
            actions.append(action)

    # --- Pillar 1: Account ---
    email_type = str(profile.get("email_type") or "gmail").lower()
    age_months = int(profile.get("account_age_months") or 0)
    has_spend = bool(profile.get("has_purchase_history", False))
    regular_id = bool(profile.get("regular_username", True))

    if email_type in ("temp", "disposable", "10min"):
        add(
            "account",
            "critical",
            "使用一次性/临时邮箱",
            "临时邮箱几乎必触发秒封或 Persona KYC，必须更换为长期主流邮箱（Gmail / Outlook）。",
            30,
            cap_to=35,
            ref="references/01-account-and-identity.md",
            action="更换为 1 年以上有真实使用与消费记录的 Gmail / Outlook 老号（ID 规则自然，避免乱码串）",
        )
    elif email_type in ("proton", "protonmail", "tuta"):
        add(
            "account",
            "good",
            f"合规海外加密邮箱（{email_type}）",
            "无干净 Gmail/Outlook 老号时优选 Proton / Tuta：自带拦截邮件追踪像素（Sendgrid / mail.anthropic.com），注册时须在 Aegis（或备选独立指纹窗口）手填邮箱并右键复制恢复验证链。",
            0,
            ref="references/01-account-and-identity.md",
        )
    elif email_type in ("qq", "163", "126", "sina", "cn_mail"):
        add(
            "account",
            "warn",
            "使用国内主流邮箱注册",
            "国内邮箱本身不一定秒封，但权重偏低且易在客户端打开追踪邮件时暴露国内环境；首选 Gmail / Outlook。",
            10,
            ref="references/01-account-and-identity.md",
            action="优先选用合规海外 Gmail / Outlook 主流邮箱，且切勿在国内直连邮箱客户端打开 Anthropic 邮件",
        )

    if age_months < 12:
        pen = 12 if age_months < 3 else 6
        add(
            "account",
            "warn",
            f"账号龄偏短（{age_months} 个月）",
            "1 年以上、规则自然 ID 且有正常消费记录的老号信任权重最高；新号注册/订阅后前 3–7 天必须缓慢冷启动养号。",
            pen,
            ref="references/01-account-and-identity.md",
            action="若为新号，订阅前后 3–7 天保持真人自然低频对话节奏，切忌 5 分钟内落地秒充顶配并满载刷脚本",
        )
    if not regular_id:
        add(
            "account",
            "warn",
            "邮箱/账号 ID 呈随机乱码特征",
            "类似 batch83921xkj 的随机串易被反欺诈模型归类为批量机刷号，建议选用自然规则 ID。",
            6,
            ref="references/01-account-and-identity.md",
        )
    if not has_spend:
        add(
            "account",
            "warn",
            "Google / Apple 生态缺少历史正常消费记录",
            "长期有真实正常消费记录的 Google / Apple 账号在绑卡与内购续费时风控宽容度明显更高。",
            5,
            ref="references/01-account-and-identity.md",
        )

    # --- Pillar 2: Overseas Identity & Phone ---
    phone_type = str(profile.get("phone_type") or "overseas_real").lower()
    if phone_type in ("voip", "google_voice", "gv", "sms_pool", "temp_sms"):
        add(
            "identity",
            "critical",
            "使用 VoIP / Google Voice / 公共接码号",
            "Anthropic 官方明确拒收 VoIP 与 Google Voice，公共接码段被大量滥用极易触发关联封号或 KYC。",
            25,
            cap_to=45,
            ref="references/01-account-and-identity.md",
            action="准备支持地区的真实实体 SIM / 合规海外 eSIM 手机号，避开 Google Voice 与公共接码平台",
        )
    elif phone_type in ("cn", "hk", "mo", "unsupported"):
        add(
            "identity",
            "critical",
            "手机号归属不支持地区",
            "中国大陆（+86）/ 港澳（+852/+853）等不在 Anthropic 支持地区名单内，无法通过正常地区校验。",
            25,
            cap_to=40,
            ref="references/01-account-and-identity.md",
            action="使用 Anthropic 支持国家/地区的正规海外实体卡或合规漫游 eSIM 号码",
        )

    # --- Pillar 3: Payment (Google Pay + Overseas Physical Bank Card Recommended) ---
    payment = str(profile.get("payment_method") or "google_pay_physical").lower()
    if payment in ("reseller", "black_card", "shared_card", "unknown_vcc"):
        add(
            "payment",
            "critical",
            "高危支付渠道（代充 / 黑卡 / 滥用虚拟卡）",
            "代充黑卡一旦触发拒付（Chargeback）或高风险 BIN 码被 Stripe 拉黑，将引发链式永久封号。",
            35,
            cap_to=30,
            ref="references/02-payment-google-pay.md",
            action="立即放弃代充与野鸡虚拟卡；有海外实体卡首选 Google Pay（Google Play 内购，安卓必拔 +86 SIM），无海外卡首选美区 App Store + 正规礼品卡",
        )
    elif payment in ("cn_card", "unionpay"):
        add(
            "payment",
            "critical",
            "大陆发卡行双币卡/银联卡直付",
            "Stripe 网页端对大陆 BIN 拒付率极高，且连续点击 Subscribe 会触发冷却风控甚至封号。",
            28,
            cap_to=40,
            ref="references/02-payment-google-pay.md",
            action="切勿在网页端连点直刷大陆卡；有海外实体卡走 Google Pay，无海外卡直接走美区 App Store + 支付宝 Pockyshop/SEAGM 正规礼品卡",
        )
    elif payment in ("vcc", "virtual_card"):
        add(
            "payment",
            "warn",
            "普通虚拟卡支付风险偏高",
            "多数虚拟卡段已被 Stripe 重点风控；若暂无实体卡，尽量经 Google Pay / Apple IAP 中转并保持账单州一致。",
            15,
            ref="references/02-payment-google-pay.md",
            action="优先升级为应用商店内购：有海外实体卡走 Google Pay，无海外卡走美区 App Store + 正规礼品卡（均填美国免税州 OR/DE 账单）",
        )
    elif payment in ("apple_iap", "apple_iap_giftcard"):
        add(
            "payment",
            "good",
            "合规美区 App Store 内购（无海外银行卡首选）",
            "iOS 沙盒不暴露国内 +86 SIM 卡，支付宝 Pockyshop / SEAGM 正规礼品卡即可完成；牢记免税州账单、1 对 1 绑定、首日先开 $20 月付 Pro 防苹果 72h 风控。",
            0,
            ref="references/02-payment-google-pay.md",
        )
    elif payment == "stripe_physical":
        add(
            "payment",
            "warn",
            "网页端 Stripe 直刷海外实体卡（风控较严）",
            "近期网页端直刷更容易触发 KYC 且封号难退款，发卡国/账单/IP 须严丝合缝且切忌连点 Subscribe；如条件允许优先走 Google Play 或美区 App Store 内购。",
            6,
            ref="references/02-payment-google-pay.md",
        )

    # --- Pillar 4: Network ---
    ip_type = str(profile.get("ip_type") or "dual_isp").lower()
    if ip_type in ("airport", "shared_vpn", "free_vpn", "tor"):
        add(
            "network",
            "critical",
            "使用万人共享机场 / 公共 VPN / Tor",
            "共享池 IP 欺诈分极高且邻居行为不可控，属于 Claude 封号头号根因（占比最高）。",
            35,
            cap_to=30,
            ref="references/03-network-and-vps.md",
            action="立刻停用共享机场登录 Claude，按 澄径 Clearpath（https://github.com/luvio-arlan/clearpath）部署美西双 ISP（路线 A 单机或路线 B 解耦分流）",
        )
    elif ip_type in ("cheap_hk", "hk_apac_small"):
        add(
            "network",
            "critical",
            "使用香港/封禁区或 384–512MB 廉价亚太小机",
            "香港 IP 被 Anthropic 地理封锁，且廉价小机晚高峰抖动丢包严重、强做港美双机分流极易跨区跳 IP 触发风控。",
            35,
            cap_to=25,
            ref="references/03-network-and-vps.md",
            action="弃用廉价香港/亚太小机，按 澄径 Clearpath（https://github.com/luvio-arlan/clearpath）部署美西双 ISP（路线 A 单机或路线 B CN2 GIA 前置 + 双 ISP 落地）",
        )
    elif ip_type in ("broadcast_ip_direct", "broadcast"):
        add(
            "network",
            "critical",
            "广播 IP 裸连高风控 AI 与 Google Play",
            "高速 CN2 GIA 线路机常见广播 IP，极易触发 Google Play 送中卡等待或 AI 风控；应按 Clearpath 路线 B 后端接干净美西双 ISP 纯落地。",
            28,
            cap_to=45,
            ref="references/03-network-and-vps.md",
            action="按 澄径 Clearpath（https://github.com/luvio-arlan/clearpath）路线 B 配置服务端解耦分流：大流量直出前置机，仅 Google/AI/1.1.1.1 死锁走干净双 ISP 落地",
        )
    elif ip_type in ("idc", "datacenter", "cloud_vps"):
        add(
            "network",
            "warn",
            "普通云机房 IDC IP",
            "云机房 ASN 易弹 Cloudflare Turnstile 验证或被风控加权，长期主力建议升级原生双 ISP / 静态住宅 IP。",
            18,
            ref="references/03-network-and-vps.md",
            action="运行 `claude_doctor.py ip-audit` 实测 4 源纯净度；若低于 A 级，按 澄径 Clearpath（https://github.com/luvio-arlan/clearpath）升级美西原生双 ISP",
        )

    if profile.get("dns_leak"):
        add(
            "network",
            "critical",
            "存在 DNS / ECS 泄露",
            "流量走海外但域名由国内运营商解析，会直接暴露中国大陆归属地。",
            30,
            cap_to=35,
            ref="references/05-mobile-leak-defense.md",
            action="在代理客户端开启 Fake-IP + 远程加密 DoH + GEOIP,no-resolve；手机端关闭系统「私人 DNS」与浏览器「安全 DNS」",
        )
    if profile.get("ipv6_leak"):
        add(
            "network",
            "critical",
            "存在原生 IPv6 绕过泄露",
            "国内宽带与 5G 蜂窝默认下发中国公网 IPv6，未屏蔽会导致 IPv4 在美国、IPv6 在中国的双栈露馅。",
            25,
            cap_to=35,
            ref="references/05-mobile-leak-defense.md",
            action="在桌面/手机代理软件与系统网卡关闭 IPv6，并在电脑端启用 Claude Shield 内核级 pf/WFP 阻断公网 IPv6",
        )

    # --- Pillar 5: Work Environment ---
    work_env = str(profile.get("work_env") or "claude_shield").lower()
    if work_env in ("bare", "host_browser", "none"):
        add(
            "environment",
            "warn",
            "宿主机直接裸跑（无防泄露工作环境隔离）",
            "休眠唤醒裸连、Asia/Shanghai 时区、中文语言、原版图标误触、WebRTC/QUIC 旁路都会悄无声息暴露真实环境。",
            22,
            ref="references/04-work-environment.md",
            action="从四条互斥隔离路线中单选一条（macOS/Windows 首选路线 A：Claude Shield v5.0 内置 Aegis，直接替代指纹浏览器 https://github.com/luvio-arlan/claude-shield ；Linux 或不装套件可选路线 B/C/D，切忌混搭叠加）",
        )
    elif work_env in ("fingerprint_browser", "adspower"):
        add(
            "environment",
            "warn",
            "仅覆盖网页端指纹浏览器（未保护桌面端与 CLI）",
            "指纹浏览器（如 AdsPower）只隔离网页端，无法守护 Claude Desktop 与 Claude Code CLI，也无法防休眠唤醒裸连；若在 macOS/Windows 上改用 Claude Shield v5.0，其内置 Aegis 已直接替代指纹浏览器且三端闭环，无需叠加安装。",
            8,
            ref="references/04-work-environment.md",
            action="macOS/Windows 建议直接切换为 Claude Shield v5.0（内置 Aegis，无需再叠指纹浏览器）；Linux 走备选路线时须关闭 Canvas/WebGL/Audio 假噪音",
        )

    # --- Pillar 6: Habits & Absolute Red Lines ---
    if profile.get("oauth_third_party_proxy"):
        add(
            "habits",
            "critical",
            "触碰 2026 头号封号红线：将 Pro/Max OAuth 接入第三方代理/壳子",
            "Anthropic 官方明确禁止将消费者订阅 OAuth Token 导流至第三方 Agent 壳子或本地 API 中转，属于秒封重灾区。",
            45,
            cap_to=20,
            ref="references/06-maintenance-and-redlines.md",
            action="立即停止所有 Pro/Max OAuth 第三方代理转发；仅在官方 claude.ai / Desktop / Claude Code CLI 用订阅，第三方工具请走正规付费 API Key",
        )
    if profile.get("account_sharing"):
        add(
            "habits",
            "critical",
            "多人拼车 / 合租同一 Claude 账号",
            "多 IP 多指纹并发登录同一账号属于消费者条款绝对禁区，发现即全连锅端。",
            40,
            cap_to=25,
            ref="references/06-maintenance-and-redlines.md",
            action="严格坚持「一人一号一独享固定出口」（亲友可共用同一干净双 ISP VPS，但必须各自使用独立 Claude 账号）",
        )
    if profile.get("previous_ban_uncleaned"):
        add(
            "habits",
            "critical",
            "旧号被封后未做本机空间净尘与外部 4 项换新",
            "残留 Cookie / ~/.claude.json / macOS Keychain 凭据，或复用旧 IP/支付卡/手机号，极易引发新号 Ban Evasion 连环秒封。",
            35,
            cap_to=30,
            ref="references/06-maintenance-and-redlines.md",
            action="先用非登录终端或 Claude Shield「空间净尘」（二次确认，无损保鲜 CLAUDE.md/skills，清钥匙串）并同步更换全新商店账号/邮箱/干净出口，新号严禁 claude --resume",
        )
    if profile.get("frequent_country_hopping"):
        add(
            "habits",
            "warn",
            "高频跨国切换代理节点",
            "上午美国、下午日本、晚上新加坡的瞬移登录会直接触发异常接管/风控复核。",
            18,
            ref="references/06-maintenance-and-redlines.md",
            action="为 Claude 固定单一国家/单台独享节点（推荐美西），若故障切换仅限同国内部更换",
        )

    final_score = max(0, min(cap, score))
    level = risk_level_for(final_score)
    criticals = [f for f in findings if f["severity"] == "critical"]
    warns = [f for f in findings if f["severity"] == "warn"]
    bottleneck = (
        criticals[0]
        if criticals
        else (warns[0] if warns else {"pillar": "none", "title": "五维条件整体均衡"})
    )

    if not actions:
        actions.append("当前五维配置与养护习惯已达高标准，保持固定出口与长保活登录态，定期用 Claude Shield 巡检电脑与手机端即可。")

    return {
        "ok": True,
        "readiness_score": final_score,
        "level": level,
        "limiting_bottleneck": bottleneck,
        "critical_count": len(criticals),
        "warning_count": len(warns),
        "findings": findings,
        "ordered_action_plan": actions,
        "honesty_boundary": (
            "本评估基于 2025–2026 社区实测与 Anthropic 公开合规条款，用于最大化降低可控风险，"
            "不能替代官方政策审核，绝不承诺 100% 不封号。"
        ),
    }


def build_install_blueprint(target_os: str = "macos") -> Dict[str, Any]:
    """Returns exact installation blueprints for Claude Shield, Clearpath & isolation routes."""
    os_key = target_os.strip().lower()
    if os_key in ("mac", "darwin", "macos"):
        shield_steps = [
            "前往 https://github.com/luvio-arlan/claude-shield/releases/latest 或 https://claudeshield.cn/ 下载最新 macOS Apple Silicon `.dmg`（v5.0+，如 `Claude-Shield-v5.0.7-macOS-arm64.dmg`），或直接运行 `claude_doctor.py install-shield --apply` 自动 SHA-256 校验安装",
            "拖入 `/Applications`（内嵌 Aegis 原生 WebKit 浏览器会自动同步）",
            "开源本地签名首次打开放行一次：`xattr -cr \"/Applications/Claude Shield.app\"`",
            "按 5 步引导向导完成：可选空间净尘（带二次确认，仅限旧号被封换新）→ 自动识别代理端口（7897 / 7890 / 6152）与出口时区 → 开启 0ms 闸门 + 近实时出口告警 + 内核级 `pf` 防泄露 + 原版图标隐藏 + Aegis 登录接管",
            "手机端可选安装 Claude Shield v5.0 移动伴侣（Android `.apk` / iOS 17 未签名 `.ipa`），或直接在控制台点击「扫码给手机体检」一次性验证 9 项指标",
        ]
    elif os_key in ("win", "windows", "win64"):
        shield_steps = [
            "前往 https://github.com/luvio-arlan/claude-shield/releases/latest 下载最新 Windows x64 `Setup.exe`（v5.0+，自动安装应用、Win32/WebView2 Aegis 与 `ClaudeShieldFirewall` 原生 WFP 服务，另有便携 `.zip`）",
            "首次运行如遇 Windows SmartScreen 提示，点「更多信息 → 仍要运行」",
            "跟随 5 步引导向导完成代理端口探测、空间净尘（按需）、近实时出口告警与 WFP 内核防泄露部署",
        ]
    else:
        shield_steps = [
            "Linux 桌面暂未提供 Claude Shield 原生安装包，可单选备选路线：① 路线 B：代理客户端配「纯国内白名单直连 + GEOSITE,geolocation-!cn 前置 + 无 DIRECT 回落 + Fake-IP + 禁 IPv6」+ 指纹浏览器（关闭 Canvas/WebGL/Audio 假噪音）+ 系统改 Asia/Taipei 时区；② 路线 C：海外干净双 ISP VPS + Remote SSH + tmux；③ 路线 D：本地轻量沙盒/虚拟机（Claude Cage / Bubblewrap）。",
        ]

    return {
        "ok": True,
        "os": os_key,
        "ecosystem": {
            "claude_create": {
                "repo": "https://github.com/luvio-arlan/claude-create",
                "role": "总控订阅与防封专家 Skill + MCP（五维评估、4 源 IP/DNS/IPv6 体检、Google Pay & 美区 App Store 双支付攻略、手机防泄露、多号原生切换与封号申诉退款 SOP）",
            },
            "clearpath": {
                "repo": "https://github.com/luvio-arlan/clearpath",
                "role": "澄径 Clearpath v0.5+：路线 A 单机双 ISP / 路线 B 服务端解耦分流（CN2 GIA 前置 + 双 ISP 落地 + 机房间高丢包自动 Hysteria 2 Brutal）· 跨平台原生桌面领航看板（Zero VPS Agent）· Wi-Fi 零风控医生 · 独享 IP 科学养护雷达（零刷量反噬）",
                "install_skill": "git clone https://github.com/luvio-arlan/clearpath.git",
            },
            "claude_shield": {
                "repo": "https://github.com/luvio-arlan/claude-shield",
                "website": "https://claudeshield.cn/",
                "role": "Claude Shield v5.0（macOS · Windows · Android · iOS 四端）：Rust 0ms 断线闸门 + 近实时出口告警与先冻后验 + 内核 pf/WFP 防泄露 + Aegis 专属浏览器（零 JS 注入）+ 空间净尘（二次确认）+ 多身份空间 + 手机伴侣一键配置与扫码体检",
                "mobile_assets": {
                    "android_apk": "https://github.com/luvio-arlan/claude-shield/releases/latest/download/Claude-Shield-Android.apk",
                    "ios_unsigned_ipa": "https://github.com/luvio-arlan/claude-shield/releases/latest/download/Claude-Shield-iOS-unsigned.ipa",
                },
                "steps": shield_steps,
            },
            "alternatives": {
                "claude_shield": "路线 A（macOS / Windows 首选）：Claude Shield v5.0（内置 Aegis 专属浏览器，直接替代指纹浏览器，零虚拟机损耗同时守护网页 + Desktop + CLI，无需改宿主机系统时区）。",
                "manual_fingerprint_browser": "路线 B（备选 · 仅 Linux 或不装 Claude Shield 时）：手工 Clash 国内白名单 + 断网防火墙 + 指纹浏览器（关闭 Canvas/WebGL/Audio 假噪音）+ 系统时区改 Asia/Taipei；已装 Claude Shield 时严禁叠加！",
                "remote_vps_ssh": "路线 C（海外 VPS + Remote SSH + tmux）：适合纯云端 CLI 离线挂机，注意避开脏机房 IP。",
                "claude_cage": "路线 D（本地虚拟机，代表项目 Claude Cage）：适合强 VM 隔离偏好者，需承担较高内存/续航开销。",
            },
        },
    }
