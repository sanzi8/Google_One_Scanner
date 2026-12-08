<div align="center">

# 🎓 Google_科研院_资格扫描

**Google One / Google AI Pro (2TB·5TB) / Google AI Ultra (20TB·30TB) 优惠与免费试用资格一键扫描 & 原生 Play 收银台直拉工具**

[![下载免配置完整包](https://img.shields.io/badge/📦_一键下载免配置完整包-Google__科研院__资格扫描_(v1.0.0)-16a34a?style=for-the-badge&logo=github)](https://github.com/sanzi8/Google_One_Scanner/releases/latest/download/Google_One_Scanner_v1.0.0.zip)
[![Telegram 科研交流群](https://img.shields.io/badge/✈️_Telegram_官方交流群-Google_科研院（研究生）-26A5E4?style=for-the-badge&logo=telegram)](https://t.me/+ssGVZGeGTQRiNDY1)

![Windows 10/11](https://img.shields.io/badge/Windows-10_%2F_11-2563eb?style=flat-square&logo=windows)
![Android Emulator / Root](https://img.shields.io/badge/Device-MuMu_12_%2F_LDPlayer_9_%2F_Root_Android-059669?style=flat-square&logo=android)
![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python)
![License MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=flat-square)

</div>

---

## 🖼️ 实机运行与原生 Google Play 收银台拉起实测

![Google_科研院_资格扫描 实测效果](./assets/preview.jpg)

> **实测说明**：通过底层 Google Play `BillingClient` 原生接口并发探测当前登录 Google 账号可享的官方免费试用与首期折扣（如上图 **`Google AI Pro (5 TB) · 免费试用 12 个月 ($0)`**），输入列表编号即可直接在模拟器中弹出 **Google Play 官方原生收银台**，价格与续订条款 100% 由用户在官方弹窗内亲自核对确认。

---

## ✨ 核心特性

- 🔍 **一键并发扫描 20 个官方标准档位**：自动探测当前账号在 **Google AI Ultra (20TB / 30TB)**、**Google AI Pro (2TB / 5TB · 12个月/6个月 $0 免费试用 & 首期特惠)**、**Google AI Plus** 及基础扩容档位上的全部可用资格，并按五梯队清晰分级。
- 🛒 **单号直拉原生 Play 收银台**：扫描完成后输入对应编号（如 `1`），自动在模拟器内唤起对应 `SKU + offerId` 的官方 Google Play 订阅弹窗。
- 📡 **只读识别已购订阅 (`library.db`)**：自动识别干净号与存量订阅状态，并明确标注 **实付档** 与 **`$0` 免费试用档** 权益差异。
- 🩺 **内置 7 步《新手环境一键体检与自动修复向导》**：
  - 电脑未装 Python？启动脚本支持调用 Windows 官方 `winget` 一键自动安装 Python 3.12；
  - 缺少 Frida 或误装 17.x？自动切换国内清华镜像源安装 Android 12 兼容版 `frida==16.7.19`；
  - Play 商店被静默升级导致拉不起收银台？Release 完整包内置 **Play 商店 `54.4` 黄金兼容版 & Google One 离线包**，体检向导一键离线自动降级修复！
- 🧹 **一键双端无痕清理**：查完或订阅完成后按 `[2]` 即可一键清理模拟器 `/data/local/tmp` 中的 Frida 临时进程与缓存，**100% 保留 Google 账号与网络代理设置**。
- 🔓 **完全免验证 · 纯净开源可审计**：无需卡密、无后台常驻，所有 Python 与 Frida JS 逻辑全部开源透明，绝不触碰账号密码与支付凭证。

---

## 🚀 快速上手使用方法（零基础 3 分钟跑通）

### 方式一：下载开箱即用完整包（🔥 强烈推荐新手）

1. **下载解压**
   前往 [**Releases 页面**](https://github.com/sanzi8/Google_One_Scanner/releases/latest)（或直接点击 👉 [**下载免配置完整包 `Google_科研院_资格扫描 (v1.0.0)`**](https://github.com/sanzi8/Google_One_Scanner/releases/latest/download/Google_One_Scanner_v1.0.0.zip)），解压到电脑任意文件夹（解压后目录即为 `Google_科研院_资格扫描`）。
   > 💡 完整包已内置 `ADB`、`frida-server (16.7.19 x86_64)`、`Play 商店 54.4 黄金兼容版 APK` 与 `Google One 离线 APK`，无需自己到处找环境包。

2. **准备安卓模拟器（推荐 MuMu 模拟器 12）**
   - 下载安装 [MuMu 模拟器 12](https://mumu.163.com/)（同样兼容已开 Root 的 **雷电模拟器 9 / 蓝叠**，或 **Magisk / KernelSU 已 Root 安卓真机**）；
   - 打开模拟器右上角菜单 → **【设备设置】→【其他】→ 开启【手机 Root 权限】**；
   - 打开模拟器桌面 **【系统应用】→【谷歌安装器】** 一键安装 Google 服务框架与 Play 商店并重启模拟器；
   - 开启电脑网络工具（推荐开启 **TUN / 虚拟网卡模式**），打开模拟器内的 Google Play 商店并登录你的 Google 账号。

3. **双击启动 & 环境体检**
   - 双击运行解压目录中的 **`一键启动_资格扫描.bat`**；
   - 首次使用建议先输入 **`3`** 运行 **《🩺 新手环境一键体检与自动修复向导》** —— 7 项检测全部绿灯（自动帮你把 Play 商店锁回 54.4 兼容版并配好 Google One）即可开始扫描！

4. **一键扫描资格 & 拉起收银台**
   - 回到主菜单输入 **`1`** 开始并发扫描；
   - 在扫描出的优惠/免费试用列表中，直接输入对应 **单号（如 `1`）** 按回车，即可在模拟器屏幕弹出 Google Play 官方收银台；
   - 操作完毕后，回到主菜单输入 **`2`** 一键清理双端 Frida 临时残留。

---

### 方式二：开发者从源码运行（`git clone`）

如果你本机已安装 Python 3.9+、模拟器已装好 Google One 与兼容版 Play 商店：

```bash
git clone https://github.com/sanzi8/Google_One_Scanner.git
cd Google_One_Scanner
pip install frida==16.7.19
一键启动_资格扫描.bat
```
*(注：源码运行若模拟器内缺少 `frida-server`，脚本会按本机 Frida 版本自动从 Frida 官方 GitHub 下载并推送。如需离线 Play 54.4 回退包，请直接下载上方 Releases 完整包。)*

---

## 💬 官方科研交流群 & 完整版工具箱获取

本仓库开源的是 **`Google_科研院_资格扫描 (v1.0.0 开源基础版)`**。如需交流最新地区/节点风控经验，或免费获取群内 **`Google 科研院 工具箱 (v4.0 完整版)`**，欢迎加入官方 Telegram 科研交流群：

👉 **Telegram 官方交流群（Google 科研院 · 研究生）**：[**https://t.me/+ssGVZGeGTQRiNDY1**](https://t.me/+ssGVZGeGTQRiNDY1)

| 功能模块 | `Google_科研院_资格扫描` (本仓库开源版) | `Google 科研院 工具箱 v4.0` (群内完整版) |
| :--- | :---: | :---: |
| 免验证一键启动 + 7 步新手环境体检修复 | ✅ | ✅ |
| 20 个 Google 官方公开标准 SKU 并发探测 | ✅ | ✅ |
| 单品直拉原生 Google Play 收银台 | ✅ | ✅ |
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
│   └── preview.jpg               # 实机扫描与收银台拉起演示图
└── core/
    ├── scanner.py                # 交互主菜单、五梯队优惠分级展示与 7 步新手环境体检向导
    ├── scan_offers.js            # BillingClient 多商品并发资格与定价阶段探测脚本
    ├── launch_checkout.py        # 指定 SKU + offerId 单品收银台拉起驱动
    ├── launch_checkout.js        # 主线程 launchBillingFlow 原生收银台唤起脚本
    ├── one_common.py             # 公共环境准备、Play 商店守护与离线兼容修复
    └── ultra0_core.py            # ADB 设备发现、Root 保活与 Frida Server 自动化底座
```

---

## ❓ 常见问题（FAQ）

1. **为什么扫描显示 `0` 个结果或一直卡在连接？**
   - 请按主菜单 **`[3]`** 跑一遍环境体检：重点确认 ① 模拟器内已开启 **Root 权限**；② 模拟器内能正常访问 Google（推荐电脑代理开启 **TUN 模式**）；③ Play 商店未被自动升级到不兼容的新版（完整包按 `[3]` 会自动离线回退到 `54.4` 黄金版）。
2. **没有安装 MuMu 模拟器可以用吗？**
   - 可以！只要是开启了 Root 权限并装有 Google Play 服务框架的 **雷电模拟器 9**、**BlueStacks 蓝叠**，或者刷了 **Magisk / KernelSU 并开启 USB 调试的安卓真机** 均可连接扫描。
3. **脚本会读取我的密码或自动扣款吗？**
   - **绝对不会**。源码 100% 公开在 `core/` 目录中，脚本仅调用 Google Play 本地客户端的 `queryProductDetailsAsync` 查询商品优惠列表，以及调用 `launchBillingFlow` 弹出系统官方收银台，是否点击“订阅”完全由你本人在模拟器屏幕上决定。

---

## ⚠️ 免责声明

本项目仅供 Google Play BillingClient 客户端通信机制学习、移动安全研究与个人账号官方优惠资格自查使用。所有订阅展示与结算均由 Google 官方服务下发并在官方收银台完成，请严格遵守所在地法律法规及平台服务条款，切勿用于任何商业倒卖或违规用途。
