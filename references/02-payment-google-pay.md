# Pillar 3 · 支付终极指南：Google Pay 与美区 App Store 双路线避坑

> **AI Agent 速读导引（SSOT · 支付选型、阶梯升级、苹果 72h 风控与退款通道）**
> - **唯一职责**：按「有无海外实体银行卡」给出最优应用商店内购闭环（美区/外区 Google Pay vs 美区 App Store 礼品卡）、免税州账单、防误点年付、阶梯升级节奏、苹果 72h 风控解除与双商店退款路径。
> - **分工边界**：手机防泄露配置见 [05-mobile-leak-defense.md](./05-mobile-leak-defense.md)；封号后「先停续费 → 先申诉 → 申诉无望再退款 → 净尘重开」完整 SOP 见 [06-maintenance-and-redlines.md](./06-maintenance-and-redlines.md)。

---

## 一、四大支付方案横向对比（核心变化：弃网页直刷，优选应用商店内购）

网页端 Stripe 直刷近年风控骤严（部分新加坡/虚拟卡段如 Starryblu、Roogoo U 卡已大面积失效，极易触发 KYC 且封号难退）。**国内最稳妥的订阅路径统一走手机应用商店内购**——苹果/谷歌收银台隔绝真实账单、显著降低 KYC 触发率，且误封后保留官方退款兜底：

| 方案 | 适用人群 | 推荐度 | 核心优势 | 必守红线与注意点 |
| :--- | :--- | :---: | :--- | :--- |
| **① Google Pay / Google Play + 海外实体银行卡** | **已有海外实体银行卡**（港卡 / OCBC / 合规 Wise 实体卡等） | ⭐⭐⭐⭐⭐ **有卡首选** | 绕开 Stripe 网页 BIN 严苛风控；支持多种合规海外实体卡；**Google Play 退款通道最顺畅** | **1 对 1 强绑定** + 安卓**必拔国内 `+86` SIM 卡**（禁模拟器）+ 避「下载归属」换号坑 |
| **② 美区 App Store + 正规美区礼品卡** | **没有海外银行卡**（手头有 iPhone / iPad，或二手 iPhone Xs） | ⭐⭐⭐⭐⭐ **无卡首选** | **无需海外卡**（支付宝 Pockyshop / SEAGM 直买）；**iOS 沙盒不暴露 `+86` SIM 卡**；首登一次后升级续费全在 App Store 内完成 | **1 对 1 强绑定**；高阶档位含苹果渠道税；新号首日严禁直充大额防触发 72h 风控 |
| **③ 网页端 Stripe 直刷海外本土卡** | 具备海外真实本土卡与一致账单/IP 的进阶用户 | ⭐⭐ 慎选 | 无应用商店渠道溢价（`$20 / $100 / $200`） | 发卡国/账单/IP 稍有偏差即拒付或弹 KYC；**连点 `Subscribe` 必进冷却甚至封号**；封号难退 |
| **④ 野鸡虚拟卡（VCC）/ 低价代充 / 闲鱼黑卡** | 任何人 | ❌ **严禁** | 无 | 高风险 BIN 批量拉黑；代充黑卡一旦 Chargeback **直接引发全链永封与 Apple ID 永久锁死** |

### 订阅档位价目与阶梯升级铁律

| 订阅档位 | 网页官网价 | App Store / Google Play 内购价 | 防风控节奏建议 |
| :--- | :---: | :---: | :--- |
| **Pro（基础会员）** | `$20 / 月` | **`$20 / 月`**（无差价） | **新号首日唯一推荐！** 务必选 Monthly 月付，**严防手滑点成年付 `$214.99`** |
| **Max（5x 额度）** | `$100 / 月` | `$125 / 月`（含渠道税） | Pro 正常使用满 24h（约 5 轮以上真实对话）、隔天再升级 |
| **Max 20x / Ultra** | `$200 / 月` | `$249.99 / 月` | 重度主力档位，同样从 Pro 用稳隔天再升 |

> [!IMPORTANT]
> **全端通用 4 条付费铁律**：
> 1. **首日只开 `$20` 月付 Pro**：新号当天直接充百刀上顶配，极易同时触发苹果/谷歌与 Anthropic 双重风控。
> 2. **续费提前 5–10 天备足余额**：让商店在后台静默自动续费，切忌扣款失败断订后重新发起订阅（极易触发二次风控）。
> 3. **商店地区与代理出口规则（区分苹果 vs 谷歌）**：**美区 App Store** 仅作收银台，不向 Anthropic 传账单国家，因此你的代理出口在美/新/日/韩均可用美区 App Store 付款；而 **Google Play** 对支付资料国家更敏感，绑卡与首付时建议手机代理出口与 Google Payments 国家一致（如同为美区，防止触发 `OR_BIBT_03` 支付资料锁死）。无论哪条路线，**付款瞬间手机代理必须稳定在线且与电脑同一固定出口**。
> 4. **隐私打码**：求助排查报错时，务必对完整卡号、有效期、CVV 与个人真实账单打码。

---

## 二、路线 A（有海外实体卡首选）：Google Pay + 海外实体银行卡

### 1. 推荐实体卡与安卓防封 4 条红线
- **合规海外实体卡**：本人名下香港实体卡（HSBC One / 中银香港 / ZA Bank 等）、新加坡华侨银行（OCBC）、合规欧美/新港发行的 Wise 实体卡或美区本土卡（支持国际扣款与 3DS）。
- **安卓端致命红线（极其关键！）**：安卓权限比 iOS 宽松，Claude 安卓 App 启动后会直接读取手机内 SIM 卡国家码（`+86`）。使用安卓走 Google Play 订阅必须严格遵守：
  1. **拔掉国内 `+86` SIM 卡**（纯 Wi-Fi + 按 [05-mobile-leak-defense.md](./05-mobile-leak-defense.md) 验真零泄露的固定代理）；
  2. **严禁使用安卓模拟器**（如 MuMu 模拟器等，虚拟设备标识比 `+86` SIM 卡更明显，必封）；
  3. 确认 Google Play 商店账号无反复跨区黑历史，且**仅用来完成订阅与续费，日常开发优先在电脑端使用**；
  4. 卡片余额预留 **`$21–$22`** 以上（防 `$1` 预授权验证余额不足）。

### 2. 美区免税州账单地址规范拆行填法
在纯净美区代理下核对 `pay.google.com` 国家为 **United States**，账单填美国 5 大免税州之一（**Oregon `OR` / Delaware `DE` / Alaska `AK` / New Hampshire `NH` / Montana `MT`**），结账页核对 `Tax = $0.00`（若发卡行强校验 AVS 邮编，则优先填发卡行登记的真实账单地址）。**切忌把整段地址粘进 `Address line 1`**：

| 表单字段 | 正确填写格式（以俄勒冈州免税住宅格式为例） | 常见错误 |
| :--- | :--- | :--- |
| **Full name** | 卡片持卡人拼音姓名（与银行卡一致） | 填网名或乱写假名 |
| **Address line 1** | 仅填普通街道门牌号（如 `1234 NW Glisan St`） | 把人名、城市、邮编全粘进第一行或用烂大街转运仓 |
| **Address line 2** | 留空或仅填公寓号 | 乱填备注 |
| **City / State / ZIP** | `Portland` / `Oregon (OR)` / `97209`（严格匹配） | 选加州 CA / 纽约 NY 被多收 8%–10% 州税 |

### 3. Google Play 1 对 1 强绑定与「下载归属」换号坑
- **现象**：帮伴侣/第二人订阅时一直提示 `Already have a subscription`（即便已切 Play 商店头像或退出原 Claude 号）。
- **根因**：① 1 个 Google 账号同一时间只能持有 **1 份生效中的 Claude 订阅**（取消续费但周期未到期仍算生效中）；② 安卓内购死锁 **「当初下载该 App 的 Google 账号」**。
- **正确解法**：首选在对方独立设备用其未订过 Claude 的 Google 账号下载订阅；若必须在同台无卡安卓机操作，务必 **① 彻底卸载现有 Claude App → ② 在浏览器 `play.google.com` 登录新 Google 账号推送安装到该机 → ③ 付款弹窗核对显示的 Google 邮箱确为新号后再扣款**。

---

## 三、路线 B（无海外银行卡首选）：美区 App Store + 正规礼品卡

> **没有苹果设备怎么办？** 如主力用安卓且无海外卡、又不想折腾拔卡与风控，可按需在二手平台备一台低价 **iPhone Xs** 作专用订阅机（Claude iOS 最低要求 **iOS 18**，iPhone Xs 是可升 iOS 18 最便宜的机型）。

### 1. 准备免税州美区 Apple ID 与防连坐铁律
- **选不出付款方式「无（None）」**：先在 **Aegis**（或备选隔离浏览器）访问 `https://account.apple.com` 注册美区 Apple ID，再在手机 App Store 下载任意免费应用触发补全账单即可选 `None`。
- **免税州地址**：账单填俄勒冈（`OR`，区号 `503`/`971`）等免税州，避免 `$20` Pro 被额外扣州税导致 `$20` 礼品卡余额不足。
- **防锁机安全红线**：若购买现成美区 Apple ID，未把绑定手机、密码、密保 100% 改成自己可控资料前，**只登 App Store，严禁登录系统设置里的 iCloud**！
- **1 对 1 强绑定红线**：**1 个美区 Apple ID 严格绑定 1 个 Claude 账号**。旧 Claude 号被封或弹 KYC 弃号后，**必须换全新美区 Apple ID**（同一台 iPhone 硬件本身通常不被标记）。

### 2. 正规渠道购美区礼品卡（严禁闲鱼/淘宝黑卡）
1. **支付宝 Pockyshop（首选）**：支付宝左上角切城市至 **「旧金山」** → 「超值抢购 → 大牌礼卡」→ 拉到底点 **Pockyshop** → 选美国区 `App Store & iTunes USA` 或 `Apple Gift Card US`。
2. **SEAGM 平台（缺货备选）**：`https://www.seagm.com` 选美国区 Apple / iTunes 礼品卡（切勿买错土耳其等其他区），支持支付宝付款。
3. `$20` 面额售罄时，直接买 `$10 × 2` 或 `$15 + $5` 凑够即可。

### 3. 升级扣全款机制与卡单修复
- **升级备足全额**：苹果从 Pro 升 Max（`$125`）或 Ultra（`$249.99`）时**先全额扣新档位，再按比例退回 Pro 未用天数至余额**（并非只扣差价），因此余额必须提前备足全款。
- **扣款成功却仍显示 Pro（卡单）**：保持小火箭稳定连接同一出口 → 卸载重装 Claude App（确认 App Store 登录付款美区 ID）→ 点 **「恢复购买（Restore Purchases）」**；仍未到账则去 `reportaproblem.apple.com` 选「内购未到账」退款并核查该 Apple ID 是否绑过旧号。

### 4. 破解苹果「无法完成购买（Unable to Purchase）」72 小时风控
> **第一铁律：弹窗后绝对不要一遍遍狂点购买！越点锁得越死。**

- **方案 A（仅限 100% 自己一手可控的美区号）**：风控弹窗点击「继续」实际提交审核的是**系统设置里的 iCloud 账号**而非 App Store 账号。仅在确认账号 100% 安全可控时，临时把系统 iCloud 切为该美区号 → 重新点购买 → 「继续 → 开始」提交简短英文说明（个人自用账号无共享欺诈，请人工解除自动拦截）。
- **方案 B（通用最稳 · 网页人工客服，切勿点手机弹窗「继续」）**：
  1. 在 **Aegis**（或备选隔离浏览器）打开 `https://getsupport.apple.com` → **App Store** → 左上角 **Subscriptions & Purchases** → **Unable to purchase** → 左下角 **Get more help** → **Live Chat**；
  2. 另开标签页登录 `https://account.apple.com`，滑到底部生成 **`Support PIN`**；
  3. 接通人工客服后分两步沟通：
     - **破冰说明**：`Hi! I topped up my Apple Gift Card balance to subscribe to the Claude app on my iPhone, but it keeps showing "Unable to Purchase". This is my personal Apple ID for daily work. Could you please help lift this purchase restriction? My Support PIN is: [<PIN>]`
     - **确认答复（客服让等 72h 后追问一句）**：`Thank you! Just to confirm: after waiting 72 hours without clicking purchase in between, will I be able to complete this subscription normally?`
  4. **严格静等 72 小时期间一下不点**；若到点仍拦，切勿连点，再找客服复议一次（极端情况要求语音时，可打苹果中文客服礼貌请求转接有权限处理美区账单的普通话专员）。

---

## 四、网页直刷避坑与双商店退款通道速查

### 1. 网页 Stripe 冷却坑与混切渠道禁区
- **Stripe 连点冷却**：出现 `Your card was declined for making repeated attempts too frequently` 时**立刻停手**，查发卡行明细并改走应用商店内购；硬点极易连带封号。
- **禁止跨渠道混切**：从网页切应用商店（或反向）前，务必先在原渠道取消自动续费，**等当前周期完全过期回到 Free 状态后**再在新渠道发起订阅。

### 2. 封号后停续费与双商店退款路径（⚠️ 务必先申诉再退款！）

> [!WARNING]
> **顺序切勿搞反**：① 第 1 分钟先在应用商店**取消自动续费**（账号被封不会自动停扣费！且关续费不影响申诉）；② 先按 [06-maintenance-and-redlines.md](./06-maintenance-and-redlines.md) 向 Anthropic 申诉；③ **确认申诉被拒无望后**，再执行以下退款（一旦先退款，Claude 号会彻底锁死，且苹果大额退款可能顺带封禁该美区 Apple ID）：

- **Google Play 退款（成功率最高）**：
  - 扣款 **48 小时内**：Play 商店 → 付款和订阅 → 预算和历史记录 → 该笔订单点 **申请退款（Request a refund）**；
  - 超过 **48 小时**：保留封号截图，在 Google Play 帮助中心以「服务已被提供商停用、无法继续使用」提交人工退款。
- **Apple App Store 退款（两阶段）**：
  1. **阶段 1 · 网页自助**（全新美区号首次通过率高）：在 **Aegis**（或备选隔离浏览器）打开 `https://reportaproblem.apple.com` 登录付款美区 Apple ID → `I'd like to...` 选 **Request a refund** → `Tell us more...` 选 **App didn't work as expected**（或 **I didn't mean to buy this**）→ 勾选当月 Claude 订单提交，等 24–48h 退回礼品卡余额。
  2. **阶段 2 · 机器拒退后找人工复议**：若显示 `Not eligible for a refund`，进 `https://getsupport.apple.com` → **App Store → Subscriptions & Purchases → Request a refund → Get more help → Live Chat**，附 `Support PIN` 发送：
     ```text
     Hi Apple Support, I subscribed to the Claude app ($<20 / 125 / 249.99>) via App Store, but right after payment the provider locked my account via an automated flag and I cannot use the service at all. My automated request on reportaproblem.apple.com was auto-declined. Could you please help escalate this for a manual refund back to my Apple Account balance? My Support PIN is: [<PIN>]. Thank you!
     ```
  3. 退回余额不可提现；若该美区 Apple ID 未被封，余额仍可用于 App Store 其他合法订阅（但**切勿再用来订新 Claude 账号**）。
- **网页端 Stripe**：通过 `claude.ai/restricted` 或邮件 `support@anthropic.com`（附收据号、扣款日、卡号后四位）申请按未用周期退款。
