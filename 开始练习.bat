@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo  ============================================
echo    SQL 练习环境
echo  ============================================
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\进入练习环境.ps1"
if errorlevel 1 (
  echo.
  echo 启动失败，请检查上面的提示。
  pause
)
