# -*- coding: utf-8 -*-
"""
scanner.py —— Google_科研院_资格扫描 (v1.0.0)
说明：
  1. 主界面、菜单、扫描页均保持纯净技术工具展示，无外链字样。
  2. 内置 7 步《新手环境一键体检与自动修复向导》。
  3. 仅内置 20 个 Google 官方公开标准基础档位与单品收银台拉起，不含任何私密隐藏字典与多行合车引擎。
"""
from __future__ import annotations

import base64
import ctypes
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import one_common  # noqa: E402
ultra0 = one_common.ultra0

_UPDATE_CHANNEL_B64 = "aHR0cHM6Ly90Lm1lLytzc0dWWkdlR1RRUmlORFkx"
MUMU_DOWNLOAD_URL = "https://mumu.163.com/"
APP_TITLE = "Google_科研院_资格扫描 (v1.0.0)"
_FRIDA_NEEDS_REFRESH = False

# 仅包含 20 个 Google 官方公开标准基础 SKU（不含任何私密挖掘字典）
PUBLIC_BASELINE_SKUS = [
    "g1.30gb",
    "g1.100gb",
    "g1.200gb",
    "g1.2tb",
    "g1.5tb",
    "g1.10tb",
    "g1.100gb.annual",
    "g1.200gb.annual",
    "g1.2tb.annual",
    "g1.helium",
    "g1.ai.plus",
    "g1.2tb.ai",
    "g1.ai.pro",
    "g1.2tb.ai.subs_variant",
    "g1.ai.ultra",
    "g1.20tb.v2",
    "g1.30tb.v2",
    "g1.play.helium",
    "g1.play.ai.pro",
    "g1.play.ai.ultra",
]


def _get_update_url() -> str:
    try:
        return base64.b64decode(_UPDATE_CHANNEL_B64.encode("ascii")).decode("utf-8")
    except Exception:
        return ""


def set_console_title() -> None:
    if os.name == "nt":
        try:
            ctypes.windll.kernel32.SetConsoleTitleW(APP_TITLE)
        except Exception:
            pass


def show_about_and_updates() -> None:
    url = _get_update_url()
    print("\n" + "=" * 86)
    print("  ℹ️  【版本说明、常见问题与更新通道】")
    print("=" * 86)
    print("  • 当前版本：Google_科研院_资格扫描 (v1.0.0 开源版)")
    print("  • 内置范围：20 个 Google 官方公开基础档位探测 + 单品 Play 收银台预览 + 7 步环境体检")
    print("  • 完整版（v4.0）扩展特性说明：")
    print("      1. 扩展隐藏折扣与长周期试用探测词库（230+ 档位分级）")
    print("      2. 多项同单组合预览（如 1+3）、替换模式（ReplacementMode）分析与残值折算精算")
    print("      3. 模拟器多开净室与环境隔离管理")
    if url:
        print("-" * 86)
        print(f"  • 科研院课题组交流与完整版更新通道：{url}")
    print("=" * 86)
    cmd = input("  👉 输入 o 在浏览器打开更新通道 | 直接按回车返回主菜单: ").strip().lower()
    if cmd == "o" and url:
        try:
            webbrowser.open(url)
        except Exception:
            pass


def get_google_accounts() -> list[str]:
    try:
        out = ultra0.sh("shell", "dumpsys account", timeout=10)
        accs = []
        for line in out.splitlines():
            m = re.search(r"Account \{name=([^,]+), type=com\.google\}", line)
            if m and m.group(1) not in accs:
                accs.append(m.group(1))
        return accs
    except Exception:
        return []


def _detect_installed_emulators() -> list[str]:
    found = []
    try:
        if ultra0._discover_mumu_shell_dirs():
            found.append("MuMu 模拟器 12")
    except Exception:
        pass
    for drv in ("C", "D", "E", "F"):
        for label, rel in (
            ("雷电模拟器 9", r"LDPlayer\LDPlayer9\adb.exe"),
            ("雷电模拟器", r"leidian\LDPlayer9\adb.exe"),
            ("BlueStacks 蓝叠", r"Program Files\BlueStacks_nxt\HD-Adb.exe"),
        ):
            if Path(f"{drv}:\\{rel}").is_file() and label not in found:
                found.append(label)
    return found


def _list_adb_online_devices(adb_bin: str) -> list[str]:
    for port in (16384, 16416, 16448, 7555, 5555):
        try:
            subprocess.run(
                [adb_bin, "connect", f"127.0.0.1:{port}"],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=2,
            )
        except Exception:
            pass
    try:
        r = subprocess.run([adb_bin, "devices"], stdin=subprocess.DEVNULL, capture_output=True, timeout=6)
        txt = r.stdout.decode("utf-8", errors="ignore")
        devs = []
        for ln in txt.splitlines()[1:]:
            parts = ln.strip().split()
            if len(parts) >= 2 and parts[1] == "device":
                devs.append(parts[0])
        return devs
    except Exception:
        return []


def run_newbie_env_wizard() -> None:
    """7 步新手环境一键体检与自动修复向导（界面纯净无外链，适合公开分发）。"""
    global _FRIDA_NEEDS_REFRESH
    print("\n" + "=" * 86)
    print("  🩺 【新手环境一键体检与自动修复向导】（共 7 项逐层排查）")
    print("=" * 86)

    issues: list[str] = []

    # Step 1: Python & Frida 16.x
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    print("\n  [1/7] 检测电脑 Python 与 Frida 引擎…")
    print(f"        ✅ Python 版本正常：{py_ver}")
    frida_ok = False
    try:
        import frida
        fver = str(getattr(frida, "__version__", ""))
        if fver.startswith("16."):
            print(f"        ✅ Frida 版本匹配：{fver}（Android 12 兼容版）")
            frida_ok = True
        else:
            print(f"        ⚠️ 当前 Frida 版本为 {fver}（17.x 在 Android 12 上会导致 Java 桥失效）")
    except Exception:
        print("        ❌ 当前尚未安装 Frida 模块")

    if not frida_ok:
        ans = input("        👉 是否立即自动安装兼容版 frida==16.7.19？[回车=立即自动安装 / n=跳过]: ").strip().lower()
        if ans != "n":
            print("        ⏳ 正在从清华镜像源自动安装 frida==16.7.19 …")
            rc = subprocess.call(
                [sys.executable, "-m", "pip", "install", "--upgrade", "frida==16.7.19", "-i", "https://pypi.tuna.tsinghua.edu.cn/simple"]
            )
            if rc != 0:
                rc = subprocess.call([sys.executable, "-m", "pip", "install", "--upgrade", "frida==16.7.19"])
            if rc == 0:
                print("        ✅ frida==16.7.19 安装完成！（如刚从 17.x 降级，建议稍后重开一次本脚本生效）")
                frida_ok = True
            else:
                issues.append("Frida 16.7.19 自动安装失败，请检查电脑网络后重开脚本。")
        else:
            issues.append("需安装 frida==16.7.19。")

    # Step 2: ADB & Emulator / Rooted Device Connection
    print("\n  [2/7] 检测安卓模拟器 / 已 Root 真机连接…")
    try:
        adb_bin = ultra0.find_adb()
        ultra0.ADB = adb_bin
        print("        ✅ ADB 通讯组件已就绪（内置免安装兜底）")
    except Exception as exc:
        print(f"        ❌ 未找到 ADB 组件：{exc}")
        return

    installed_emus = _detect_installed_emulators()
    online_devs = _list_adb_online_devices(adb_bin)

    if not online_devs:
        if installed_emus:
            print(f"        ⚠️ 检测到电脑已安装【{' / '.join(installed_emus)}】，但当前尚未启动模拟器窗口！")
            print("        📖 解决方法：")
            print("           1. 先打开模拟器并等待进入安卓桌面；")
            print("           2. 确认模拟器设置中已开启【Root 权限】并安装了【谷歌服务 / Play 商店】；")
            print("           3. 启动好后回到本窗口重新按 [3] 体检或按 [r] 重连即可。")
        else:
            print("        ❌ 当前未检测到任何运行中的模拟器或 USB 真机（电脑上也未发现常见模拟器）！")
            print("\n        ┌────────────────── 🍼 零基础 3 分钟配好环境指南 ──────────────────┐")
            print("        │ 方案 A（推荐 · 电脑安装 MuMu 模拟器 12）：                       │")
            print(f"        │   1. 下载安装 MuMu 12：{MUMU_DOWNLOAD_URL:42s}│")
            print("        │   2. 点模拟器右上角菜单 →【设备设置】→【其他】→ 开启【手机Root】│")
            print("        │   3. 打开模拟器桌面【系统应用 / 谷歌安装器】一键装好 Play 商店   │")
            print("        │   4. 开启网络代理（推荐 TUN 模式）并在 Play 商店登录 Google 账号 │")
            print("        │                                                                  │")
            print("        │ 方案 B（已有雷电模拟器 9 / 蓝叠 / 已 Root 安卓真机）：           │")
            print("        │   • 雷电 9：右上角设置 → 其他设置 → 开启 ROOT 权限 + 谷歌服务    │")
            print("        │   • 已 Root 真机（Magisk/KernelSU）：开启开发者 USB 调试插线即可 │")
            print("        │   • 注：未 Root 的普通安卓手机无法运行底层 Play 结算探测         │")
            print("        └──────────────────────────────────────────────────────────────────┘")
            sub_cmd = input("\n        👉 输入 m 打开 MuMu 12 官网下载 | 直接按回车返回主菜单: ").strip().lower()
            if sub_cmd == "m":
                webbrowser.open(MUMU_DOWNLOAD_URL)
        return

    chosen = ultra0.SERIAL if (ultra0.SERIAL in online_devs) else online_devs[0]
    ultra0.SERIAL = chosen
    print(f"        ✅ 已成功连接安卓设备：{chosen}（在线设备共 {len(online_devs)} 台）")

    # Step 3: Root permission
    print("\n  [3/7] 检测设备 Root 权限…")
    has_root = False
    try:
        subprocess.run([adb_bin, "-s", chosen, "root"], stdin=subprocess.DEVNULL, capture_output=True, timeout=6)
        time.sleep(1)
        subprocess.run([adb_bin, "connect", chosen], stdin=subprocess.DEVNULL, capture_output=True, timeout=5)
        uid_out = ultra0.sh("shell", "id", timeout=8)
        if "uid=0" in uid_out:
            has_root = True
        else:
            su_out = ultra0.sh("shell", "su -c id 2>/dev/null || true", timeout=8)
            if "uid=0" in su_out:
                has_root = True
    except Exception:
        has_root = False

    if not has_root:
        print("        ❌ 当前模拟器/设备【未开启 Root 权限】！")
        print("        📖 开启方法（开启后重启模拟器即可）：")
        print("           • MuMu 12：右上角三条杠菜单 →【设备设置】→【其他】→ 开启【手机Root权限】")
        print("           • 雷电 9 ：右上角齿轮设置 →【其他设置】→【ROOT权限】→ 选择开启")
        print("           • Root真机：留意手机屏幕弹出的 Magisk / KernelSU 授权框并点【允许】")
        return
    print("        ✅ Root 权限已就绪 (uid=0)")

    # Step 4: GMS / GSF framework
    print("\n  [4/7] 检测 Google 基础服务框架 (GMS / GSF)…")
    has_gsf = bool(ultra0.sh("shell", "pm path com.google.android.gsf", timeout=8).strip())
    has_gms = bool(ultra0.sh("shell", "pm path com.google.android.gms", timeout=8).strip())
    if not (has_gsf and has_gms):
        print("        ❌ 当前模拟器尚未安装 Google 服务框架（GMS/GSF）！")
        print("        📖 安装方法：在 MuMu 12 桌面打开【系统应用】→【谷歌安装器 / KK谷歌助手】一键安装并重启。")
        return
    print("        ✅ Google 服务框架 (GSF + GMS) 已安装")

    # Step 5: Auto-fix Play Store 54.4 golden & Google One offline
    print("\n  [5/7] 检测并自动修复 Google Play 商店兼容版 & Google One…")
    try:
        one_common.ensure_updated_apps()
        one_common.ensure_vending()
        print("        ✅ Play 商店兼容版 (54.4) 与 Google One 客户端均已就绪！")
    except Exception as exc:
        print(f"        ⚠️ 自动修复 Play/Google One 时遇到提示：{exc}")
        issues.append("请确认模拟器磁盘空间充足且 Google One 可手动打开。")

    # Step 6: Google Account & Network connectivity to Google
    print("\n  [6/7] 检测 Google 账号登录状态与外网连通性…")
    accs = get_google_accounts()
    if accs:
        print(f"        ✅ 已检测到登录账号：{', '.join(accs)}")
    else:
        print("        ⚠️ 当前模拟器【尚未登录 Google 账号】！（已尝试在模拟器内唤起 Play 商店）")
        ultra0.sh("shell", "monkey -p com.android.vending -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1 || true", timeout=6)
        issues.append("请先在模拟器 Play 商店登录 Google 账号。")

    net_probe = ultra0.sh(
        "shell",
        "(curl -I -s -m 6 -o /dev/null -w '%{http_code}' https://www.gstatic.com/generate_204 || "
        "toybox wget -q -T 6 --spider https://www.gstatic.com/generate_204 && echo 204) 2>/dev/null || true",
        timeout=10,
    ).strip()
    if any(code in net_probe for code in ("204", "200", "301", "302")):
        print("        ✅ 模拟器内 Google 网络连通正常！")
    else:
        print("        ⚠️ 模拟器内暂时无法连通 Google 网络！")
        print("        📖 请开启电脑端网络工具的【TUN / 虚拟网卡模式】，或在模拟器内配置网络代理后再扫描。")
        issues.append("模拟器未连通 Google 网络，请检查网络代理设置。")

    # Step 7: Frida Server & Module Probe
    print("\n  [7/7] 实测 Frida Server 注入与计费模块状态…")
    if frida_ok:
        try:
            ultra0.ensure_frida_server()
            ultra0.ensure_module_apk()
            _FRIDA_NEEDS_REFRESH = False
            print("        ✅ frida-server 与计费辅助模块已在模拟器就绪！")
        except SystemExit as exc:
            issues.append(f"frida-server 启动异常: {exc}")
        except Exception as exc:
            issues.append(f"frida-server 异常: {exc}")

    print("\n" + "=" * 86)
    if not issues:
        print("  🎉 体检全部绿灯通过！当前环境 100% 就绪，回主菜单按 [1] 即可立即扫描！")
    else:
        print("  📋 体检完成，按上面提示处理以下待办项后即可正常扫描：")
        for idx, it in enumerate(issues, 1):
            print(f"     {idx}. {it}")
    print("=" * 86)


def inspect_active_g1_subs_readonly() -> list[tuple[str, str]]:
    if not ultra0.SERIAL:
        return []
    try:
        with tempfile.TemporaryDirectory() as td:
            remote_tmp = "/data/local/tmp/_g1_lib_ro.db"
            local_db = Path(td) / "library.db"
            ultra0.sh(
                "shell",
                f"cp /data/data/com.android.vending/databases/library.db {remote_tmp} 2>/dev/null && chmod 644 {remote_tmp} || true",
                timeout=8,
            )
            subprocess.run(
                [ultra0.ADB, "-s", ultra0.SERIAL, "pull", remote_tmp, str(local_db)],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=10,
            )
            ultra0.sh("shell", f"rm -f {remote_tmp} 2>/dev/null || true", timeout=5)
            if not local_db.is_file() or local_db.stat().st_size < 1024:
                return []
            conn = sqlite3.connect(str(local_db))
            try:
                cur = conn.execute(
                    "SELECT account, doc_id FROM ownership WHERE library_id='u-wl' OR doc_id LIKE '%g1.%' LIMIT 30"
                )
                rows = []
                for acc, doc_id in cur.fetchall():
                    d = str(doc_id or "")
                    if "g1." in d:
                        sku = d.split(":")[-1] if ":" in d else d
                        if (str(acc), sku) not in rows:
                            rows.append((str(acc), sku))
                return rows
            finally:
                conn.close()
    except Exception:
        return []


def parse_iso_period(p: str) -> tuple[float, str]:
    raw = str(p or "").strip()
    m = re.fullmatch(r"P(?:(\d+)Y)?(?:(\d+)M)?(?:(\d+)W)?(?:(\d+)D)?", raw)
    if not m:
        return (0.0, raw or "?")
    y, mo, w, d = (int(x) if x else 0 for x in m.groups())
    if (y or mo) and w == 0 and d == 0:
        total_m = y * 12 + mo
        return (float(total_m), f"{total_m} 个月")
    days = y * 365 + mo * 30 + w * 7 + d
    month_buckets = [
        (1, 27, 32), (2, 58, 63), (3, 88, 95), (4, 118, 125),
        (6, 178, 186), (9, 268, 278), (12, 360, 370), (24, 720, 736),
    ]
    for m_cnt, lo, hi in month_buckets:
        if lo <= days <= hi:
            return (float(m_cnt), f"{m_cnt} 个月")
    if days >= 7 and days % 7 == 0:
        return (round(days / 30.0, 2), f"{days // 7} 周（{days} 天）")
    return (round(days / 30.0, 2), f"{days} 天")


def unit_cn(p: str) -> str:
    raw = str(p or "").strip()
    mapping = {"P1M": "月", "P1Y": "年", "P3M": "季", "P6M": "半年", "P1W": "周"}
    if raw in mapping:
        return mapping[raw]
    _, label = parse_iso_period(raw)
    return label


def clean_title(title: str, prod: str) -> str:
    t = re.sub(r"\s*\(Google One\)\s*$", "", str(title or "").strip())
    return t or prod


def enrich_offer(o: dict) -> dict:
    phases = o.get("phases") or []
    prod = str(o.get("product") or "")
    raw_oid = str(o.get("id") or "")
    oid = "" if raw_oid in ("None", "null") else raw_oid
    tags = str(o.get("tags") or "")
    title = clean_title(o.get("title") or "", prod)
    t_low = title.lower()

    is_ultra = ("ultra" in t_low) or any(k in prod for k in ("20tb", "30tb", "ultra"))
    is_pro = (not is_ultra) and (("ai pro" in t_low) or any(k in prod for k in ("2tb.ai", "ai.pro", "5tb", "10tb")))
    is_plus = (not is_ultra and not is_pro) and (
        ("ai plus" in t_low) or ("helium" in prod) or (prod.startswith("g1.2tb") and ".ai" not in prod)
    )

    is_free_phase = bool(phases and phases[0].get("free"))
    is_pro_4c_locked = is_pro and is_free_phase

    if is_ultra:
        group = "ULTRA"
    elif is_pro and not is_pro_4c_locked:
        group = "PRO_MAIN"
    elif is_pro and is_pro_4c_locked:
        group = "PRO_CARRIER"
    elif is_plus:
        group = "PLUS_OTHER"
    else:
        group = "STORAGE_LOW"

    carbon_note = ""
    if is_pro_4c_locked:
        carbon_note = "  [⚠️$0免费试用: 网页/网盘可用 · Antigravity大概率锁4c]"
    elif is_ultra or is_pro:
        carbon_note = "  [✅实付Paid Pro/Ultra: 稳解锁 4c Carbon / Argon / Neon]"

    kind = "PAID"
    months = 0.0
    disc_ratio = 10.0
    desc = "未知价格"

    if phases:
        first = phases[0]
        if first.get("free"):
            kind = "FREE"
            disc_ratio = 0.0
            months, dur_cn = parse_iso_period(first.get("period", ""))
            nxt = phases[1] if len(phases) > 1 else {}
            desc = f"🎁 免费试用【{dur_cn}】($0) → 到期后 {nxt.get('fmt') or ''}/{unit_cn(nxt.get('period', 'P1M'))}{carbon_note}"
        elif oid and len(phases) > 1:
            kind = "INTRO"
            nxt = phases[1]
            cycles_raw = first.get("cycles") or 1
            cycles = int(cycles_raw) if str(cycles_raw).isdigit() else 1
            p_months, _ = parse_iso_period(first.get("period", "P1M"))
            months = round(cycles * (p_months or 1.0), 1)
            disc_str = ""
            try:
                m1 = int(first.get("micros", 0))
                m2 = int(nxt.get("micros", 0))
                if m1 > 0 and m2 > m1:
                    disc_ratio = round((m1 / m2) * 10, 1)
                    disc_str = f"（约 {disc_ratio:g} 折）"
            except Exception:
                pass
            dur_total_cn = f"{int(months)} 个月" if months == int(months) and months > 0 else f"{cycles} 期"
            desc = (
                f"🔥 首期特价{disc_str}: 前【{dur_total_cn}】{first.get('fmt')}/{unit_cn(first.get('period', 'P1M'))} "
                f"→ 第 {cycles + 1} 期起 {nxt.get('fmt')}/{unit_cn(nxt.get('period', 'P1M'))}{carbon_note}"
            )
        else:
            desc = f"常规正价: {first.get('fmt')}/{unit_cn(first.get('period', 'P1M'))}"

    return {
        "product": prod,
        "oid": oid,
        "title": title,
        "tags": tags,
        "kind": kind,
        "group": group,
        "months": months,
        "disc_ratio": disc_ratio,
        "desc": desc,
    }


def offer_sort_key(item: dict) -> tuple:
    group_order = {"ULTRA": 0, "PRO_MAIN": 1, "PRO_CARRIER": 2, "PLUS_OTHER": 3, "STORAGE_LOW": 4}
    kind_order = 0 if item["kind"] == "FREE" else (1 if item["kind"] == "INTRO" else 2)
    return (
        group_order.get(item["group"], 9),
        kind_order,
        item["disc_ratio"],
        -item["months"],
        item["product"],
        item["oid"],
    )


def ensure_device_ready(need_frida: bool = True, force_reconnect: bool = False) -> bool:
    global _FRIDA_NEEDS_REFRESH
    try:
        if force_reconnect or not ultra0.SERIAL:
            one_common.setup(serial=None if force_reconnect else ultra0.SERIAL)
            _FRIDA_NEEDS_REFRESH = False
            return True
        if need_frida and _FRIDA_NEEDS_REFRESH:
            ultra0.ensure_frida_server()
            ultra0.ensure_module_apk()
            _FRIDA_NEEDS_REFRESH = False
        return True
    except SystemExit as exc:
        if str(exc):
            print(f"   {exc}")
        print("   💡 首次配置或未连接模拟器？请回主菜单按 [3] 运行《新手环境一键体检与自动修复向导》！")
        return False
    except Exception as exc:
        print(f"   ⚠️ 设备准备提示：{exc}（可按 [3] 运行新手环境一键体检向导排查）")
        return False


def query_offers_detail(skus: list[str]) -> list[dict]:
    if not ensure_device_ready(need_frida=True):
        return []
    if not one_common.ensure_vending():
        one_common.reboot_and_recover()

    pid = ultra0.launch_app()
    if not pid:
        print("   ❌ Google One 未能启动，请在模拟器中手动点开一次 Google One（或按 [3] 跑环境体检）。", flush=True)
        return []

    import frida
    dev = frida.get_device(ultra0.SERIAL, timeout=10)
    sess = dev.attach(pid)
    template = (HERE / "scan_offers.js").read_text(encoding="utf-8")
    js = template.replace("var PRODUCTS = [];", "var PRODUCTS = " + json.dumps(skus) + ";", 1)

    all_offers = []
    promo_hits = [0]
    last_act = [time.monotonic()]
    done = threading.Event()
    t0 = time.monotonic()

    def on_msg(m, _d):
        last_act[0] = time.monotonic()
        p = m.get("payload") or {}
        ev = p.get("ev")
        if ev == "offer":
            all_offers.append(p)
            oid = str(p.get("id") or "")
            phases = p.get("phases") or []
            if (phases and phases[0].get("free")) or (oid not in ("", "None", "null") and len(phases) > 1):
                promo_hits[0] += 1
        elif ev == "progress":
            d = int(p.get("done") or 0)
            tot = max(1, int(p.get("total") or len(skus)))
            pct = d * 100.0 / tot
            filled = int(pct // 5)
            bar = "█" * filled + "░" * (20 - filled)
            elapsed = time.monotonic() - t0
            sys.stdout.write(
                f"\r   ⏳ 正在并发探测基础档位: [{bar}] {d}/{tot} ({pct:5.1f}%) | 发现优惠/试用: {promo_hits[0]} 个 | {elapsed:4.1f}s"
            )
            sys.stdout.flush()
        elif ev in ("done", "query_err"):
            done.set()

    sc = sess.create_script(js)
    sc.on("message", on_msg)
    sc.load()
    while not done.wait(timeout=1.0):
        if time.monotonic() - last_act[0] > 20.0:
            break
    sys.stdout.write("\n")
    sys.stdout.flush()
    time.sleep(0.1)
    for fn in (sc.unload, sess.detach):
        try:
            fn()
        except Exception:
            pass
    return all_offers


def do_launch_single_checkout(sku: str, offer_id: str | None = None) -> None:
    if not ensure_device_ready(need_frida=True):
        return
    cmd = [sys.executable, str(HERE / "launch_checkout.py"), "--sku", sku]
    if offer_id and offer_id not in ("null", "None", ""):
        cmd += ["--offer", offer_id]
    if ultra0.SERIAL:
        cmd.append(ultra0.SERIAL)
    print(f"\n▶ 正在拉起单品收银台: {sku} ({offer_id or '默认'})", flush=True)
    subprocess.run(cmd)
    print("\n💡 提示：在模拟器核对/订阅完成后，建议回主菜单按 [2] 一键清理 Frida 临时残留。", flush=True)


def run_trace_cleanup() -> None:
    global _FRIDA_NEEDS_REFRESH
    if not ultra0.SERIAL:
        print("   ℹ️ 当前未连接模拟器，无需清理。")
        return
    print("\n🧹 正在清理模拟器 /data/local/tmp 中的 Frida 临时进程与缓存（100% 保留账号与网络设置）…")
    ultra0.sh(
        "shell",
        "killall -9 frida-server 2>/dev/null || true; "
        "rm -rf /data/local/tmp/frida* /data/local/tmp/re.frida* /data/local/tmp/module_521.apk /data/local/tmp/_g1_lib_ro.db 2>/dev/null || true",
        timeout=15,
    )
    _FRIDA_NEEDS_REFRESH = True
    print("   ✅ 双端 Frida 临时痕迹已清理完毕！")


def print_grouped_offers(items: list[dict], title_label: str) -> dict[int, dict]:
    sections = [
        ("ULTRA",       "👑 【第一梯队】Google AI Ultra (20TB / 30TB 顶配专区 · 满血解锁 4c)"),
        ("PRO_MAIN",    "💎 【第二梯队】Google AI Pro 实付档（✅ 真扣款实付，稳解锁 4c Carbon / Argon / Neon）"),
        ("PRO_CARRIER", "🎁 【第三梯队】Google AI Pro $0 免费试用（⚠️ 网页 Gemini 与网盘可用，Antigravity 锁 4c）"),
        ("PLUS_OTHER",  "✨ 【第四梯队】Google AI Plus (2TB / 200GB)"),
        ("STORAGE_LOW", "📦 【第五梯队】基础云盘扩容（30GB / 100GB / 200GB）"),
    ]
    print("\n" + "=" * 86)
    print(f"📋 {title_label}（共 {len(items)} 项）")
    print("=" * 86)
    idx_map: dict[int, dict] = {}
    curr = 1
    for grp_key, header in sections:
        grp_items = [x for x in items if x["group"] == grp_key]
        if not grp_items:
            continue
        print(f"  {header}")
        for it in grp_items:
            idx_map[curr] = it
            print(f"    [{curr:2d}] {it['title']}  —  {it['desc']}")
            print(f"         SKU: {it['product']:26s} | offerId: {it['oid'] or '默认'}")
            curr += 1
        print("-" * 86)
    return idx_map


def action_public_scan() -> None:
    print(f"\n🔍 正在扫描当前账号的 Google 官方公开基础档位（共 {len(PUBLIC_BASELINE_SKUS)} 个标准 SKU）…", flush=True)
    offers = query_offers_detail(PUBLIC_BASELINE_SKUS)
    if not offers:
        print("   ⚠️ 未获取到任何档位！若是首次使用或环境未就绪，请在主菜单按 [3] 运行《新手环境一键体检向导》。", flush=True)
        return

    active_subs = inspect_active_g1_subs_readonly()
    print("\n" + "=" * 86)
    if active_subs:
        sub_str = " | ".join(f"{acc} -> {sku}" for acc, sku in active_subs[:5])
        print(f"📡 当前 Play library.db 已购 Google One 订阅：{sub_str}")
    else:
        print("📡 当前 Play library.db 已购 Google One 订阅：（暂未检测到活跃 Google One 订阅，干净号状态）")
    print("=" * 86)

    promos = []
    paid_only = []
    all_enriched = []
    seen = set()
    for o in offers:
        key = (str(o.get("product") or ""), str(o.get("id") or ""))
        if key in seen:
            continue
        seen.add(key)
        info = enrich_offer(o)
        all_enriched.append(info)
        if info["kind"] in ("FREE", "INTRO"):
            promos.append(info)
        else:
            paid_only.append(info)

    promos.sort(key=offer_sort_key)
    paid_only.sort(key=offer_sort_key)
    all_enriched.sort(key=offer_sort_key)

    showing_promos = bool(promos)
    current_view = promos if showing_promos else paid_only
    view_label = "当前账号可用免费试用 / 官方优惠档位" if showing_promos else "当前账号常规正价档位（公开池未命中免费试用）"

    while True:
        idx_map = print_grouped_offers(current_view, view_label)
        print("  ℹ️  说明：当前开源版探测 20 个官方公开基础档位；课题组完整版扩展词库与组合功能说明可在主菜单按 [4] 查看。")
        max_n = len(idx_map)
        toggle_tip = f"p 查看正价档({len(paid_only)})" if showing_promos else f"f 切回优惠档({len(promos)})"
        raw_in = input(
            f"\n👉 输入单号 [1-{max_n}] 拉起收银台 | {toggle_tip} | /关键词搜索 | i 版本说明 | 回车返回: "
        ).strip()
        if not raw_in:
            return
        low = raw_in.lower()
        if low == "i":
            show_about_and_updates()
            continue
        if low == "p" and paid_only:
            current_view = paid_only
            showing_promos = False
            view_label = "当前账号常规正价档位"
            continue
        if low == "f" and promos:
            current_view = promos
            showing_promos = True
            view_label = "当前账号可用免费试用 / 官方优惠档位"
            continue
        if raw_in.startswith("/"):
            kw = raw_in[1:].strip().lower()
            if kw:
                matched = [
                    x for x in all_enriched
                    if kw in x["product"].lower() or kw in x["oid"].lower()
                    or kw in x["title"].lower() or kw in x["desc"].lower()
                ]
                if matched:
                    current_view = matched
                    view_label = f"搜索『{kw}』匹配结果"
                else:
                    print(f"   ⚠️ 基础档位中未找到『{kw}』（扩展档位说明可回主菜单按 [4] 查看）。")
            continue
        if raw_in.isdigit() and int(raw_in) in idx_map:
            sel = idx_map[int(raw_in)]
            do_launch_single_checkout(sel["product"], sel["oid"])
            return
        multi_parts = [p.strip() for p in re.split(r"[\s,+;|]+", raw_in) if p.strip()]
        if len(multi_parts) >= 2 and all(p.isdigit() for p in multi_parts):
            print("\n  ℹ️ 【多项同单组合预览（如 1+3）】为 v4.0 完整版特性，可在下方或主菜单 [4] 查看更新说明：")
            show_about_and_updates()
            continue
        print("   ⚠️ 输入无效，请输入列表中的单个编号、`p`、`i`、`/关键词` 或按回车返回。")


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    set_console_title()
    if "--selftest" in sys.argv:
        assert _get_update_url().startswith("https://")
        print(f"[OK] {APP_TITLE} selftest passed | baseline_skus={len(PUBLIC_BASELINE_SKUS)} | stealth_about=ready")
        return 0

    print("=" * 86)
    print(f"                      🎓 {APP_TITLE}")
    print("=" * 86)

    try:
        one_common.setup()
    except SystemExit as exc:
        if str(exc):
            print(f"  ℹ️ {exc}")
        print("  👉 检测到模拟器未连接或环境未就绪：直接按 [3] 即可进入《新手环境一键体检与自动修复向导》！")
    except Exception as exc:
        print(f"  ⚠️ 初始设备连接提示：{exc}（按 [3] 可一键运行新手环境体检与修复向导）")

    while True:
        set_console_title()
        if ultra0.SERIAL:
            accs = get_google_accounts()
            acc_str = ", ".join(accs) if accs else "（未检测到 Google 账号，请先在模拟器登录 Play 商店）"
            dev_str = ultra0.SERIAL
        else:
            dev_str = "（未连接 · 按 3 运行新手体检向导，或启动模拟器后按 r 重连）"
            acc_str = "—"

        print("\n" + "-" * 86)
        print(f"🎓 {APP_TITLE}")
        print(f"📱 模拟器/设备: {dev_str}  |  👤 账号: {acc_str}")
        print("-" * 86)
        print("   [1] 🔍 一键扫描当前账号 Google One / AI Pro / Ultra 资格（基础档 + 单品收银台预览）")
        print("   [2] 🧹 一键清理双端 Frida 临时残留（保留 Google 账号与网络设置）")
        print("   [3] 🩺 新手环境一键体检与自动修复向导（模拟器连接 / Root / Play 兼容版修复）")
        print("   [4] ℹ️  版本说明、常见问题与更新获取")
        print("   [r] 🔄 重新检测 / 切换设备              [0] 退出")
        print("-" * 86)

        try:
            choice = input("请选择操作编号 [1 / 2 / 3 / 4 / r / 0]: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n👋 已退出。")
            return 0

        if choice in ("0", "q", "exit"):
            print("👋 已退出。")
            return 0
        if choice == "r":
            ensure_device_ready(need_frida=False, force_reconnect=True)
        elif choice == "1":
            action_public_scan()
        elif choice == "2":
            run_trace_cleanup()
        elif choice == "3":
            run_newbie_env_wizard()
        elif choice in ("4", "i", "about"):
            show_about_and_updates()
        else:
            print("   ⚠️ 请输入 1、2、3、4、r 或 0。")


if __name__ == "__main__":
    raise SystemExit(main())
