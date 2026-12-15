# 仅初始化新练习库，不会重建已存在的表。请先启动本机 MySQL。
param([string]$User = 'root', [int]$Port = 3306)
$ErrorActionPreference = 'Stop'
if ($env:PRACTICE_USER) { $User = $env:PRACTICE_USER }
if ($env:PRACTICE_PORT) { $Port = [int]$env:PRACTICE_PORT }
$mysql = $env:MYSQL_BIN
if (!$mysql -and $env:MYSQL_HOME) { $mysql = Join-Path $env:MYSQL_HOME 'bin\mysql.exe' }
if (!$mysql -and (Test-Path "$env:USERPROFILE\mysql\bin\mysql.exe")) { $mysql = "$env:USERPROFILE\mysql\bin\mysql.exe" }
if (!$mysql) { $mysql = (Get-Command mysql.exe -ErrorAction SilentlyContinue).Source }
if (!$mysql -or !(Test-Path -LiteralPath $mysql)) {
    Write-Host '找不到 MySQL 客户端。离线练习请双击开始练习.bat。原生模式请配置 MYSQL_HOME 或 MYSQL_BIN。'
    exit 1
}
$dir = Join-Path (Split-Path -Parent $PSScriptRoot) 'sql'
Push-Location -LiteralPath $dir
try {
    Write-Host "将在本机 $Port 端口创建新库 mysql_study_lab。若已有同名库，程序会停止。"
    $common = @('-h','127.0.0.1','-P',"$Port",'-u',$User,'-p','--default-character-set=utf8mb4')
    # 在同一批 SQL 中执行。标准批处理遇错中止，不使用 --force 或无条件删除。
    $OutputEncoding = [Text.UTF8Encoding]::new($false)
    $sql = (Get-Content -LiteralPath '01_schema.sql','02_seed.sql','04_lab.sql' -Raw -Encoding UTF8) -join [Environment]::NewLine
    $sql += [Environment]::NewLine + 'SELECT (SELECT COUNT(*) FROM users) AS users_count,(SELECT COUNT(*) FROM orders) AS orders_count;'
    $sql | & $mysql @common
    if ($LASTEXITCODE -ne 0) { throw '初始化未完成。若库已存在，请先检查库中的表，不要覆盖原数据。' }
    Write-Host '应显示 60 名用户、210 笔订单。打开原生练习控制台可继续学习。'
} finally { Pop-Location }
