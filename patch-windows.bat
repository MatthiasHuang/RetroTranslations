@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
py -3 -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>&1
if not errorlevel 1 goto use_py
for %%I in (python.exe) do set "exe=%%~$PATH:I"
if not defined exe goto missing
if /i "%exe%"=="%LocalAppData%\Microsoft\WindowsApps\python.exe" goto missing
"%exe%" -c "import sys; sys.exit(sys.version_info < (3, 8))" >nul 2>&1
if errorlevel 1 goto missing
"%exe%" -X utf8 -B "%~dp0tools\patch.py" %*
goto done
:use_py
py -3 -X utf8 -B "%~dp0tools\patch.py" %*
goto done
:missing
echo 請從 https://www.python.org/downloads/windows/ 安裝 Python 3.8 以上版本，再重新開啟本檔。
pause
exit /b 1
:done
set "status=%errorlevel%"
pause
exit /b %status%
