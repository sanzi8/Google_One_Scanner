@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul
title Google_科研院_资格扫描 (v1.0.0)

set "SUITE_ROOT=%~dp0"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"

rem ---- 1. Locate Python 3.9+ portably ----
set "PYEXE="
for /d %%D in ("%LOCALAPPDATA%\Python\pythoncore-*") do if not defined PYEXE if exist "%%D\python.exe" set "PYEXE=%%D\python.exe"
if not defined PYEXE for /f "delims=" %%I in ('where python.exe 2^>nul') do if not defined PYEXE (
  "%%I" -c "import sys; raise SystemExit(0 if sys.version_info>=(3,9) else 1)" >nul 2>&1 && set "PYEXE=%%I"
)
if not defined PYEXE if exist "%LOCALAPPDATA%\Programs\Python\Python314\python.exe" set "PYEXE=%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
if not defined PYEXE if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" set "PYEXE=%LOCALAPPDATA%\Programs\Python\Python313\python.exe"
if not defined PYEXE if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PYEXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PYEXE if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set "PYEXE=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
if not defined PYEXE if exist "C:\Python314\python.exe" set "PYEXE=C:\Python314\python.exe"
if not defined PYEXE if exist "C:\Python313\python.exe" set "PYEXE=C:\Python313\python.exe"
if not defined PYEXE if exist "C:\Python312\python.exe" set "PYEXE=C:\Python312\python.exe"
if not defined PYEXE if exist "C:\Python311\python.exe" set "PYEXE=C:\Python311\python.exe"

if not defined PYEXE (
  echo ================================================================================
  echo   🎓 Google_科研院_资格扫描 ^(v1.0.0^) —— 首次运行环境引导
  echo ================================================================================
  echo.
  echo   ⚠️ 检测到当前电脑尚未安装 Python 3.9+ 运行环境！
  echo.
  echo   请选择快捷处理方式：
  echo     [1] 一键自动安装 Python 3.12（调用 Windows 官方 winget，装完重开本脚本即可）
  echo     [2] 打开 Python 官网手动下载安装包（安装时请勾选 Add Python to PATH）
  echo     [0] 退出
  echo.
  set /p "CH=请输入编号 [1 / 2 / 0]: "
  if "!CH!"=="1" (
    echo.
    echo ⏳ 正在调用 Windows winget 自动安装 Python 3.12，请稍候（若弹出权限确认请点是）...
    winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
    echo.
    echo ✅ 执行完毕！请关闭此窗口后重新双击【一键启动_资格扫描.bat】。
    pause
    exit /b 0
  )
  if "!CH!"=="2" (
    start "" "https://www.python.org/downloads/"
    pause
    exit /b 0
  )
  exit /b 1
)

rem ---- 2. Auto-check & auto-fix Frida 16.7.19 (skip during --selftest) ----
if not "%~1"=="--selftest" (
  "%PYEXE%" -c "import frida,sys; raise SystemExit(0 if frida.__version__.startswith('16.') else 2)" >nul 2>&1
  set "FRC=!ERRORLEVEL!"
  if not "!FRC!"=="0" (
    echo ================================================================================
    echo   🩺 检测到本机缺少 Frida 16.x（或版本不匹配 Android 12）
    echo   ⏳ 正在自动从清华镜像源配置兼容版 frida==16.7.19 ...
    echo ================================================================================
    "%PYEXE%" -m pip install --upgrade "frida==16.7.19" -i https://pypi.tuna.tsinghua.edu.cn/simple
    if errorlevel 1 (
      "%PYEXE%" -m pip install --upgrade "frida==16.7.19"
    )
    echo.
  )
)

rem ---- 3. Locate ADB portably ----
set "ADB="
if defined ADB_PATH if exist "%ADB_PATH%" set "ADB=%ADB_PATH%"
if not defined ADB (
  for /f "usebackq delims=" %%A in (`"%PYEXE%" -c "import json,os,pathlib; a=os.environ.get('APPDATA',''); p=[pathlib.Path(a)/'Netease'/s/'install_config.json' for s in ('MuMuPlayer-12.0','MuMuPlayer')]; d=[json.loads(x.read_text('utf-8','ignore')).get('player',{}).get('install_dir','') for x in p if x.is_file()]; e=[str(pathlib.Path(x)/'adb.exe') for x in d if x and (pathlib.Path(x)/'adb.exe').is_file()]; print(e[0] if e else '')" 2^>nul`) do if not defined ADB set "ADB=%%A"
)
if not defined ADB for /f "delims=" %%I in ('where adb.exe 2^>nul') do if not defined ADB set "ADB=%%I"
if not defined ADB if exist "%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe" set "ADB=%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"
if not defined ADB if exist "C:\Program Files\Netease\MuMuPlayer-12.0\shell\adb.exe" set "ADB=C:\Program Files\Netease\MuMuPlayer-12.0\shell\adb.exe"
if not defined ADB if exist "D:\Program Files\Netease\MuMuPlayer-12.0\shell\adb.exe" set "ADB=D:\Program Files\Netease\MuMuPlayer-12.0\shell\adb.exe"
if not defined ADB if exist "%SUITE_ROOT%core\platform-tools\adb.exe" set "ADB=%SUITE_ROOT%core\platform-tools\adb.exe"

if defined ADB (
  set "ADB_PATH=%ADB%"
  for %%D in ("%ADB%") do set "PATH=%%~dpD;%PATH%"
  pushd "%SystemRoot%" && "%ADB%" start-server >nul 2>&1 && popd
)

cd /d "%SUITE_ROOT%core"
"%PYEXE%" -X utf8 scanner.py %*
set "RC=%ERRORLEVEL%"
if "%~1"=="" pause
exit /b %RC%
