# 进入 SQL 练习环境
# 用法：在仓库根目录执行 .\tools\进入练习环境.ps1
#      或直接双击本文件（资源管理器里右键「使用 PowerShell 运行」）

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo

try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch {}

$python = 'python'
if (-not (Get-Command $python -ErrorAction SilentlyContinue)) {
    Write-Host "找不到 python，请先安装 Python 3 并加入 PATH。" -ForegroundColor Red
    exit 1
}

& $python -B -X utf8 (Join-Path $repo 'tools\sqlrepl.py') --ask-password @args
exit $LASTEXITCODE
