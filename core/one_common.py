# -*- coding: utf-8 -*-
"""
one_common.py —— 公共环境准备（所有脚本 import 这个）

职责（按顺序）：
  1. 找 adb、选定目标设备（支持多实例：参数或环境变量 SERIAL 指定）
  2. 确保 root（重启模拟器后 adbd 会掉 root，这里自动重试 adb root + 重连）
  3. 确保 frida-server 在设备上运行（缺失自动按本机 frida 版本下载）
  4. 确保计费模块 module_521.apk 就位
  5. 确保 Play 商店进程在跑（★关键★：Play 商店不在场，BillingClient
     的 setup/queryProductDetails 永远不回调 —— 来自 11-18 版的教训）

刻意不做的事（VPN 友好）：
  —— 不调用 ultra0.ensure_network()：不清设备代理、不杀 Clash/VPN
  —— 不 force-stop Play 商店（结算服务由它提供，杀了就拉不起收银台）

依赖：
  —— ultra0_core.py（自包含核心，由 extract_core.py 从原 ultra0.py 抽取生成）
  —— 本机 pip 装 frida==16.x（17.x 在 MuMu Android12/x86_64 上 Java 桥坏）
"""
import os
import subprocess
import sys
import time

# 自包含核心（从原 ultra0.py 抽取，无外部依赖）——要更新抽取范围改 extract_core.py
import ultra0_core as ultra0  # noqa: E402

VENDING = "com.android.vending"                       # Play 商店
GOOGLE_ONE = "com.google.android.apps.subscriptions.red"


def ensure_adfree_host_and_guest():
    """自动清除 MuMu 开机自启与后台常驻推送服务、锁定统计/口令/开屏海报配置，并在保留原生桌面的前提下永久屏蔽内置推广与遥测。"""
    import json
    import shutil
    import stat
    import winreg
    from pathlib import Path

    # 0. 宿主机注册表与常驻进程：移除 MuMuPlayerService 开机自启，结束并禁用 6 个非核心推送/遥测/更新组件
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_SET_VALUE,
        ) as rk:
            winreg.DeleteValue(rk, "MuMuPlayerService")
    except Exception:
        pass

    discovered_shells = ultra0._discover_mumu_shell_dirs()
    mumu_base = discovered_shells[0].parent if discovered_shells else (Path(__file__).resolve().parents[1] / "MuMu Player 12")
    shell_dir = discovered_shells[0] if discovered_shells else (mumu_base / "shell")
    host_telemetry_exes = (
        "MuMuPlayerService.exe",
        "MuMuPlayerUpdater.exe",
        "MuMuStatisticsReporter.exe",
        "MuMuPlayerCrashReporter.exe",
        "MuMuPlayerRemote.exe",
        "crashpad_handler.exe",
    )
    for exe_name in host_telemetry_exes:
        exe = shell_dir / exe_name
        if exe.exists():
            subprocess.run(
                ["taskkill", "/F", "/IM", exe_name],
                stdin=subprocess.DEVNULL,
                capture_output=True,
            )
            try:
                dst = exe.with_name(exe_name + ".disabled")
                if dst.exists():
                    dst.unlink()
                exe.rename(dst)
            except Exception:
                pass

    # 1. 宿主机配置：只读锁死开屏海报目录、App 列表上报冷却时间(2099年)与剪贴板渠道口令 + 关闭标题栏 UU 远程按钮
    appdata = os.environ.get("APPDATA", "")
    if appdata:
        for sub in ("MuMuPlayer-12.0", "MuMuPlayer"):
            sp = Path(appdata) / "Netease" / sub / "data" / "startupImage"
            try:
                if sp.parent.exists():
                    if sp.is_dir():
                        shutil.rmtree(sp, ignore_errors=True)
                    if not sp.exists():
                        sp.write_bytes(b"")
                        os.chmod(sp, stat.S_IREAD)
            except Exception:
                pass

        cfg_dir = Path(appdata) / "Netease" / "MuMuPlayer-12.0" / "configs"
        if cfg_dir.exists():
            rep_cfg = cfg_dir / "report_app_data_config.json"
            locked_rep = json.dumps(
                {
                    "report_app": {
                        "data": {"last_timestamp": "4102444800000"},
                        "check_running_app": {
                            "last_timestamp": "4102444800000",
                            "duration": "999999999",
                        },
                    }
                },
                indent=2,
            )
            try:
                if rep_cfg.exists():
                    os.chmod(rep_cfg, stat.S_IWRITE | stat.S_IREAD)
                rep_cfg.write_text(locked_rep, encoding="utf-8")
                os.chmod(rep_cfg, stat.S_IREAD)
            except Exception:
                pass

            clip_cfg = cfg_dir / "clipboard_text_config.json"
            locked_clip = json.dumps({"clipboard_text": {"key": ""}}, indent=2)
            try:
                if clip_cfg.exists():
                    os.chmod(clip_cfg, stat.S_IWRITE | stat.S_IREAD)
                clip_cfg.write_text(locked_clip, encoding="utf-8")
                os.chmod(clip_cfg, stat.S_IREAD)
            except Exception:
                pass

    vms_root = mumu_base / "vms"
    if vms_root.exists():
        for sc in vms_root.glob("MuMuPlayer-12.0-*/configs/shell_config.json"):
            try:
                cfg = json.loads(sc.read_text(encoding="utf-8"))
                if cfg.get("player", {}).get("uu_remote", {}).get("should_show") != "false":
                    cfg.setdefault("player", {}).setdefault("uu_remote", {})["should_show"] = "false"
                    sc.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
            except Exception:
                pass

    # 2. 安卓系统侧：保留原生横屏桌面 com.mumu.launcher 不动，将全部 21 个内置营销与神策/指纹/遥测域名永久固化进 /system/etc/hosts
    cur_hosts = ultra0.sh("shell", "cat /system/etc/hosts")
    if "api.mumuglobal.com" not in cur_hosts or "shence-api.mumu.163.com" not in cur_hosts or "store-api.mumu.163.com" not in cur_hosts:
        hosts_block = (
            "127.0.0.1       localhost\\n"
            "::1             ip6-localhost\\n"
            "127.0.0.1       store-api.mumu.163.com\\n"
            "127.0.0.1       theme-api.mumu.163.com\\n"
            "127.0.0.1       mumu.163.com\\n"
            "127.0.0.1       mumu.nie.netease.com\\n"
            "127.0.0.1       ci.mumu.nie.netease.com\\n"
            "127.0.0.1       mumu-dl.fp.ps.netease.com\\n"
            "127.0.0.1       mumu-apk.fp.ps.netease.com\\n"
            "127.0.0.1       nemu.fp.ps.netease.com\\n"
            "127.0.0.1       fp.ps.netease.com\\n"
            "127.0.0.1       g.fp.ps.netease.com\\n"
            "127.0.0.1       adl.netease.com\\n"
            "127.0.0.1       app-store-api.game163.dev.webapp.163.com\\n"
            "127.0.0.1       nemu-api.game163.dev.webapp.163.com\\n"
            "127.0.0.1       mumu-theme.dev.webcgi.163.com\\n"
            "127.0.0.1       fp.dev.webapp.163.com\\n"
            "127.0.0.1       shence-api.mumu.163.com\\n"
            "127.0.0.1       report.mumu.nie.netease.com\\n"
            "127.0.0.1       api.mumuglobal.com\\n"
            "127.0.0.1       sentry.guinfra.com\\n"
            "127.0.0.1       feedback-system.webapp.163.com\\n"
            "127.0.0.1       feedback-system-dev.webapp.163.com\\n"
        )
        ultra0.sh("shell", (
            f"printf '{hosts_block}' > /data/system/hosts_noad && chmod 644 /data/system/hosts_noad && "
            "(mount -o rw,remount /system && cp /data/system/hosts_noad /system/etc/hosts && chmod 644 /system/etc/hosts && mount -o ro,remount /system || "
            "mount -o bind /data/system/hosts_noad /system/etc/hosts) 2>/dev/null || true; "
            "rm -rf /data/data/com.mumu.launcher/cache/* /data/data/com.mumu.launcher/files/* 2>/dev/null || true; "
            "am force-stop com.mumu.launcher >/dev/null 2>&1 || true; input keyevent 3 >/dev/null 2>&1 || true"
        ))

    ultra0.sh("shell", (
        "pm enable com.mumu.launcher >/dev/null 2>&1 || true; "
        "pm disable-user --user 0 com.mumu.store >/dev/null 2>&1 || true; "
        "pm disable-user --user 0 com.mumu.acc >/dev/null 2>&1 || true; "
        "pm disable-user --user 0 com.mumu.minigame >/dev/null 2>&1 || true; "
        "pm disable-user --user 0 com.mumu.decorate >/dev/null 2>&1 || true; "
        "pm disable-user --user 0 com.nemu.oaidmanager >/dev/null 2>&1 || true"
    ))


def ensure_updated_apps():
    """自动为新建的纯出厂分身离线秒装官方 GMS 三件套 (/data/gms11)、新版 Play 商店 (v54.3) 与 Google One（0 网络下载）。"""
    import re
    here = os.path.dirname(os.path.abspath(__file__))

    # 0. 若是全新 create 的空白盘（尚未安装 /data/gms11 特权谷歌框架），自动从本地 googleapks_12.0.zip 离线部署并重启生效
    gms_zip = os.path.join(here, "googleapks_12.0.zip")
    has_gsf = ultra0.sh("shell", "pm path com.google.android.gsf")
    if not has_gsf and os.path.isfile(gms_zip):
        ultra0.note("检测到全新出厂空白盘缺少底层 Google 服务框架 (GSF/GMS)，正在从本地离线包秒装 /data/gms11…")
        ultra0.sh("shell", "pm uninstall com.android.vending >/dev/null 2>&1 || true")
        _adb("push", gms_zip, "/data/local/tmp/googleapks_12.0.zip", timeout=120)
        ultra0.sh("shell", (
            "rm -rf /data/gms11 /data/local/tmp/gms_extract && "
            "mkdir -p /data/gms11 /data/local/tmp/gms_extract && "
            "unzip -q -o /data/local/tmp/googleapks_12.0.zip -d /data/local/tmp/gms_extract && "
            "if [ -d /data/local/tmp/gms_extract/googleapks_11.2 ]; then cp -rf /data/local/tmp/gms_extract/googleapks_11.2/* /data/gms11/; "
            "else cp -rf /data/local/tmp/gms_extract/* /data/gms11/; fi && "
            "rm -rf /data/local/tmp/googleapks_12.0.zip /data/local/tmp/gms_extract && "
            "chmod 755 /data/gms11 && chmod 755 /data/gms11/* /data/gms11/etc/* 2>/dev/null || true && "
            "chmod 644 /data/gms11/*/*.apk /data/gms11/etc/*/*.xml 2>/dev/null || true && "
            "touch /data/.gms_download_finish && chmod 666 /data/.gms_download_finish && chown system:system /data/.gms_download_finish && "
            "touch /data/.gms_permission_upgrade_needed && chmod 0666 /data/.gms_permission_upgrade_needed && sync"
        ), timeout=120)
        ultra0.note("正在自动重启模拟器以挂载特权 Google 服务框架（约 20 秒）…")
        _adb("reboot", timeout=15)
        time.sleep(12)
        for _ in range(35):
            time.sleep(2)
            _reconnect()
            r = _adb("shell", "getprop sys.boot_completed", timeout=6)
            if r.stdout.decode(errors="ignore").strip() == "1":
                break
        time.sleep(5)
        ensure_root_retry()
        ultra0.ok("底层 Google 服务框架 (GSF + GMS) 离线挂载完成！")

    ensure_adfree_host_and_guest()
    vending_dir = os.path.join(here, "vending_apks")
    if os.path.isdir(vending_dir):
        apks = sorted(
            os.path.join(vending_dir, f) for f in os.listdir(vending_dir) if f.endswith(".apk")
        )
        if apks:
            ver_dump = ultra0.sh("shell", f"dumpsys package {VENDING} | grep -E 'versionCode|versionName'") or ""
            codes = [int(x) for x in re.findall(r"versionCode=(\d+)", ver_dump)]
            names = [x.strip() for x in re.findall(r"versionName=([^\r\n]+)", ver_dump)]
            top_code = codes[0] if codes else 0
            top_name = names[0] if names else ""
            if top_code > 85459999:
                ultra0.note(f"检测到 Play 商店已被静默升至新版 ({top_name}, code={top_code})，正在自动回退至离线黄金版 54.4.11-31…")
                _adb("uninstall", VENDING, timeout=35)
                _adb("install-multiple", "-r", "-d", *apks, timeout=90)
                ultra0.ok("Play 商店已自动回退至离线黄金版 (v54.4.11-31)！")
            elif top_code < 84000000:
                ultra0.note(f"检测到分身自带旧版 Play 商店 ({top_name or top_code})，正在从本地缓存秒装黄金版 54.4.11-31…")
                _adb("install-multiple", "-r", "-d", *apks, timeout=90)
                ultra0.ok("Play 商店黄金版 (v54.4.11-31) 离线安装完成！")
    g1_dir = os.path.join(here, "google_one_apks")
    if os.path.isdir(g1_dir):
        has_g1 = ultra0.sh("shell", f"pm path {GOOGLE_ONE}")
        if not has_g1:
            apks = [os.path.join(g1_dir, f) for f in os.listdir(g1_dir) if f.endswith(".apk")]
            if apks:
                ultra0.note("检测到分身未安装 Google One，正在从本地缓存秒装 Google One…")
                _adb("install-multiple", "-r", *apks, timeout=60)
                ultra0.ok("Google One 离线安装完成！")


def setup(serial: str | None = None):
    """一键环境准备。serial 例：'127.0.0.1:16384'；None=自动选第一台。"""
    ultra0.ADB = ultra0.find_adb()
    if serial is None:
        serial = os.environ.get("SERIAL") or os.environ.get("ANDROID_SERIAL")
    if serial:
        ultra0.SERIAL = serial
        _reconnect()
    else:
        ultra0.pick_device()
    print(f"TARGET_DEVICE = {ultra0.SERIAL}", flush=True)

    ensure_root_retry()
    ensure_updated_apps()
    ensure_vending()
    ultra0.ensure_frida_server()
    ultra0.ensure_module_apk()
    return ultra0.SERIAL


def _adb(*args, timeout=15):
    """裸 adb 调用（不走 ultra0.sh，用于 root/断线等特殊场景）。"""
    cmd = [ultra0.ADB, "-s", ultra0.SERIAL] + list(args)
    return subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout)


def _reconnect():
    """adb root / 重启后 adbd 会掉线，重连一下。"""
    try:
        _adb("connect", ultra0.SERIAL, timeout=8)
    except Exception:
        pass


def ensure_root_retry():
    """确保设备 root。

    ultra0.ensure_root() 在『模拟器刚重启』后常失败：adb root 让 adbd 重启、
    连接瞬断，紧接着的校验命令超时。这里加重试 + 重连。
    """
    for attempt in range(3):
        try:
            uid = ultra0.sh("shell", "id", timeout=10)
            if "uid=0" in uid:
                ultra0.ok(f"root 已就绪（第 {attempt + 1} 次尝试）")
                return
        except Exception:
            pass
        # 尝试 adb root（adbd 重启会瞬断，稍等再重连）
        try:
            _adb("root", timeout=20)
        except Exception:
            pass
        time.sleep(3)
        _reconnect()
        time.sleep(2)
    # 最后走 ultra0 的完整逻辑（含 su 兜底和报错退出）
    ultra0.ensure_root()


def ensure_vending():
    """Play 商店保活（★收银台能否拉起的决定性条件★）。

    BillingClient 的结算服务寄宿在 Play 商店进程里；它不在场时
    onBillingSetupFinished 永远不回调，脚本就会卡在
    『未收到 launched 事件』。 —— 逻辑照抄 11-18 版 ensure_vending()
    """
    if ultra0.sh("shell", f"pidof {VENDING}"):
        ultra0.ok("Play 商店进程在跑")
        return True
    ultra0.warn("Play 商店没在跑，先暂停 frida-server 释放 Zygote 再拉起 Play 商店…")
    had_frida = "frida-server" in ultra0.sh("shell", "ps -A | grep frida-server || true")
    if had_frida:
        ultra0.sh("shell", "killall -9 frida-server 2>/dev/null || true")
        time.sleep(1)
    try:
        ultra0.sh("shell", f"am force-stop {VENDING}")
        ultra0.sh("shell", f"monkey -p {VENDING} -c android.intent.category.LAUNCHER 1", timeout=30)
    except Exception as e:
        ultra0.warn(f"monkey 拉起失败：{e}")
    for _ in range(20):
        time.sleep(1)
        if ultra0.sh("shell", f"pidof {VENDING}"):
            ultra0.ok("Play 商店已拉起")
            time.sleep(3)  # 给结算服务绑定时间
            if had_frida:
                ultra0.ensure_frida_server()
            return True
    if had_frida:
        ultra0.ensure_frida_server()
    ultra0.warn("Play 商店没起来 —— 若反复出现『failed to attach / start timeout』，"
                "说明 Play 商店假死，重启模拟器即可恢复：adb -s <serial> reboot")
    return False


def reboot_and_recover():
    """Play 商店假死时的自动恢复：重启设备 → 等 boot → 拉起 Play 商店。

    假死特征（logcat）：
      Process com.android.vending failed to attach
      Killing ... start timeout
    """
    ultra0.warn("重启模拟器恢复 Play 商店…")
    try:
        _adb("reboot", timeout=20)
    except Exception:
        pass
    # 等设备回来
    for _ in range(60):
        time.sleep(5)
        try:
            r = _adb("shell", "getprop sys.boot_completed", timeout=8)
            if r.stdout.decode(errors="ignore").strip() == "1":
                break
        except Exception:
            continue
    time.sleep(20)          # 等系统服务起来
    _reconnect()
    ensure_root_retry()
    time.sleep(5)
    ok_vending = ensure_vending()
    ultra0.ensure_frida_server()
    ultra0.ensure_module_apk()
    return ok_vending
