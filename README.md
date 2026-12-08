<div align="center">

# 🎓 Google_科研院_资格扫描

**Google 其实对不同账号下发了大量隐藏优惠（免费试用 12 个月 / 首期折扣等），只是平时页面藏着不展示。**  
**本脚本可直接扫描当前账号所有隐藏可用资格，并强行拉起 Google Play 官方原生收银台查看！**

[![下载免配置完整包](https://img.shields.io/badge/📦_一键下载免配置完整包-Google__科研院__资格扫描_(v1.0.0)-16a34a?style=for-the-badge&logo=github)](https://github.com/sanzi8/Google_One_Scanner/releases/latest/download/Google_One_Scanner_v1.0.0.zip)
[![Telegram 科研交流群](https://img.shields.io/badge/✈️_Telegram_官方交流群-Google_科研院（研究生）-26A5E4?style=for-the-badge&logo=telegram)](https://t.me/+ssGVZGeGTQRiNDY1)

![Windows 10/11](https://img.shields.io/badge/Windows-10_%2F_11-2563eb?style=flat-square&logo=windows)
![Android Emulator / Root](https://img.shields.io/badge/Device-MuMu_12_%2F_LDPlayer_9_%2F_Root_Android-059669?style=flat-square&logo=android)
![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python)
![License MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=flat-square)

</div>

---

## 💡 为什么需要这个工具？

很多人以为自己点开 Google One / Gemini 页面只看到 `$19.99/月` 原价，就说明账号“没有优惠”——**其实并不是！**

- **服务端早已分配，只是前端藏着不给看**：Google 针对不同账号（不同注册时长、地区、历史订阅状态等）在后台下发了大量**隐藏 SKU 与专属 Offer**（例如 **Google AI Pro 5TB 免费试用 12 个月 / 6 个月**、**首期特价折扣**、**Google AI Ultra 20TB / 30TB 优惠档** 等），但 Google One App 和网页端默认只展示极少数常规原价入口。
- **脚本帮你强行拉起来看**：本工具直接调用 Google Play 客户端底层的 `BillingClient` 原生接口，向 Google 服务器逐一查询当前账号**真正拥有资格却未在界面展示的优惠档位**，并允许你输入对应编号**直接强行拉起 Google Play 官方收银台**核对实际价格与试用时长（全程官方原生弹窗，不改价、不破解，所见即 Google 官方实际给你的资格）。

---

## 🖼️ 实机扫描 & 强行拉起隐藏优惠收银台效果

![Google_科研院_资格扫描 实测效果](./assets/preview.jpg)

> **上图实测**：平时在 Google One 页面完全看不到的 **`Google AI Pro (5 TB) · 免费试用 12 个月 ($0)`**，通过脚本扫出 `g1.2tb.ai.subs_variant` 下的隐藏 `offerId` 后，直接强行拉起 **Google Play 官方原生收银台** 清晰可见！是否点击订阅完全由你本人在官方收银台核对后决定。

---

## ✨ 核心功能

- 🔍 **挖掘账号隐藏资格（并发探测 20 个官方标准档位）**：自动查出当前账号在 **Google AI Ultra (20TB / 30TB)**、**Google AI Pro (2TB / 5TB · 12个月/6个月 $0 免费试用 & 首期特惠)**、**Google AI Plus** 等全部可用但前端不展示的优惠档，并按五梯队清晰排序。
- 🛒 **单号强行拉起原生 Play 收银台**：扫出隐藏优惠后，输入列表编号（如 `1`）即可直接在模拟器内弹出对应 `SKU + offerId` 的 Google Play 官方订阅弹窗，直观查看自己账号到底能享受到什么价格和时长。
- 📡 **只读识别当前活跃订阅 (`library.db`)**：自动区分干净号与已有订阅号，并标注 **实付特惠档** 与 **`$0` 免费试用档** 差异。
- 🩺 **内置 7 步《新手环境一键体检与自动修复向导》**：
  - 电脑没装 Python？启动脚本支持调用 Windows 官方 `winget` 一键自动安装 Python 3.12；
  - 缺少 Frida 或误装 17.x？自动切换国内清华镜像源安装 Android 12 兼容版 `frida==16.7.19`；
  - Play 商店自动升级导致收银台拉不起来？Release 完整包已内置 **Play 商店 `54.4` 黄金兼容版 & Google One 离线包**，按 `[3]` 一键离线自动修复！
- 🧹 **一键双端无痕清理**：查完或操作完成后按 `[2]` 即可清除模拟器 `/data/local/tmp` 中的 Frida 临时残留，**100% 保留 Google 账号与网络代理设置**。
- 🔓 **完全免验证 · 纯净开源可审计**：无需卡密、无后台常驻，所有核心 Python 与 Frida JS 脚本全部公开透明，绝不读取账号密码与支付信息。

---

## 🚀 保姆级使用教程（3 分钟查清你的账号藏了哪些优惠）

### 方式一：下载开箱即用完整包（🔥 强烈推荐新手）

1. **下载解压**
   前往 [**Releases 页面**](https://github.com/sanzi8/Google_One_Scanner/releases/latest)（或直接点击 👉 [**下载免配置完整包 `Google_科研院_资格扫描 (v1.0.0)`**](https://github.com/sanzi8/Google_One_Scanner/releases/latest/download/Google_One_Scanner_v1.0.0.zip)），解压到电脑任意文件夹（解压后目录即为 `Google_科研院_资格扫描`）。
   > 💡 完整包已打包好 `ADB`、`frida-server (16.7.19 x86_64)`、`Play 商店 54.4 黄金兼容版 APK` 与 `Google One 离线 APK`，无需手动东拼西凑。

2. **准备安卓模拟器（推荐 MuMu 模拟器 12）**
   - 下载安装 [MuMu 模拟器 12](https://mumu.163.com/)（同样兼容已开 Root 的 **雷电模拟器 9 / 蓝叠**，或 **Magisk / KernelSU 已 Root 安卓真机**）；
   - 打开模拟器右上角菜单 → **【设备设置】→【其他】→ 开启【手机 Root 权限】**；
   - 打开模拟器桌面 **【系统应用】→【谷歌安装器】** 一键安装 Google 服务框架与 Play 商店并重启模拟器；
   - 开启电脑网络代理（推荐开启 **TUN / 虚拟网卡模式**），在模拟器 Google Play 商店里登录你要检测的 Google 账号。

3. **双击启动 & 环境体检**
   - 双击运行解压目录中的 **`一键启动_资格扫描.bat`**；
   - 首次使用先输入 **`3`** 运行 **《🩺 新手环境一键体检与自动修复向导》** —— 7 项全部绿灯（自动将 Play 商店回退到 54.4 兼容版并就绪 Google One）后即可开扫！

4. **一键扫出隐藏优惠 & 强行拉起收银台查看**
   - 回到主菜单输入 **`1`** 开始扫描；
   - 在扫出的免费试用 / 首期折扣列表中，直接输入对应 **单号（如 `1`）** 回车，即可在模拟器里强行弹起该隐藏档位的 Google Play 官方收银台查看详情；
   - 查看或订阅完毕后，回主菜单输入 **`2`** 一键清理双端 Frida 临时残留。

---

### 方式二：开发者从源码运行（`git clone`）

如果你本机已有 Python 3.9+ 且模拟器已装好 Google One 与兼容版 Play 商店：

```bash
git clone https://github.com/sanzi8/Google_One_Scanner.git
cd Google_One_Scanner
pip install frida==16.7.19
一键启动_资格扫描.bat
```
*(注：源码运行若模拟器缺少 `frida-server`，脚本会按本机版本自动从 Frida 官方 GitHub 下载并推送。如需离线 Play 54.4 降级包，请直接下载上方 Releases 完整包。)*

---

## 💬 官方科研交流群 & 完整版隐藏词库获取

Google 隐藏的远不止公开的 20 个基础档位——不同地区与渠道还存在 **230+ 个更隐蔽的长周期试用与特惠折扣 SKU**。如需交流实测经验，或免费获取群内 **`Google 科研院 工具箱 (v4.0 完整版)`**，欢迎加入官方 Telegram 科研交流群：

👉 **Telegram 官方交流群（Google 科研院 · 研究生）**：[**https://t.me/+ssGVZGeGTQRiNDY1**](https://t.me/+ssGVZGeGTQRiNDY1)

| 功能对比 | `Google_科研院_资格扫描` (本仓库开源版) | `Google 科研院 工具箱 v4.0` (群内完整版) |
| :--- | :---: | :---: |
| 免验证一键启动 + 7 步新手环境体检修复 | ✅ | ✅ |
| 20 个 Google 官方公开基础 SKU 隐藏优惠探测 | ✅ | ✅ |
| 单品强行拉起原生 Google Play 收银台查看 | ✅ | ✅ |
| 双端 Frida 临时痕迹无损清理 | ✅ | ✅ |
| **230+ 深度挖掘隐藏神价 & 15/18个月长周期词库** | — | ✅ 群内免费获取 |
| **`1+3` 多选同单组合收银台（多行合车直拉）** | — | ✅ 群内免费获取 |
| **`ReplacementMode` 替换模式分析 & 残值折算升 Ultra 精算** | — | ✅ 群内免费获取 |
| **一键全自动连叠向导 + MuMu 纯净指纹分身净室管理** | — | ✅ 群内免费获取 |

---

## 📂 仓库目录结构

```text
Google_One_Scanner/
├── 一键启动_资格扫描.bat          # Windows 一键便携启动器（自动寻路 Python/ADB + 自动装 Frida 16.7.19）
├── 使用说明.md                    # 本地离线快速使用手册
├── assets/
│   └── preview.jpg               # 实机扫出隐藏优惠并强行拉起收银台演示图
└── core/
    ├── scanner.py                # 交互主菜单、五梯队优惠分级展示与 7 步新手环境体检向导
    ├── scan_offers.js            # BillingClient 多商品并发隐藏优惠探测脚本
    ├── launch_checkout.py        # 指定 SKU + offerId 单品收银台强拉驱动
    ├── launch_checkout.js        # 主线程 launchBillingFlow 原生收银台唤起脚本
    ├── one_common.py             # 公共环境准备、Play 商店守护与离线兼容修复
    └── ultra0_core.py            # ADB 设备发现、Root 保活与 Frida Server 自动化底座
```

---

## ❓ 常见问题（FAQ）

1. **扫出来的隐藏优惠是真的吗？会不会扣错钱？**
   - 100% 是 **Google Play 服务器针对你当前账号真实下发的官方优惠**。本脚本只是把前端藏起来的 `SKU + offerId` 强行拉起到 Google Play 官方收银台给你看，所有价格、试用期和到期续费条款都白纸黑字显示在 Google Play 官方弹窗里，你不点“订阅”绝不会产生任何扣费。
2. **为什么同一个工具，不同 Google 账号扫出来的优惠不一样？**
   - 这正是 Google 的账号级精准分发策略（与账号地区、注册时间、设备环境及历史订阅记录有关），老号、新号、不同区账号藏着的隐藏优惠各不相同，用脚本一扫便知。
3. **为什么扫描显示 `0` 个结果或一直卡在连接？**
   - 请按主菜单 **`[3]`** 跑一遍环境体检：重点确认 ① 模拟器内已开启 **Root 权限**；② 模拟器内能正常连通 Google（推荐电脑代理开启 **TUN 模式**）；③ Play 商店未被自动升级到不兼容的新版（完整包按 `[3]` 会自动离线回退到 `54.4` 黄金版）。
4. **没有安装 MuMu 模拟器可以用吗？**
   - 可以！已开启 Root 权限并装有 Google Play 框架的 **雷电模拟器 9**、**BlueStacks 蓝叠**，或刷了 **Magisk / KernelSU 并开启 USB 调试的安卓真机** 均可连接使用。

---

## ⚠️ 免责声明

本项目仅供 Google Play BillingClient 客户端接口学习与个人账号官方隐藏优惠资格自查使用。所有优惠与收银台展示均由 Google 官方服务下发并由用户本人确认，请严格遵守所在地法律法规及平台服务条款，切勿用于商业倒卖或违规用途。
