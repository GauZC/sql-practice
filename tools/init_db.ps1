# 初始化练习数据库：建库、建表、导入数据
# 用法：右键「使用 PowerShell 运行」，或在终端执行 .\tools\init_db.ps1

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$mysqlRoot = if ($env:MYSQL_HOME) { $env:MYSQL_HOME } else { Join-Path $env:USERPROFILE 'mysql' }
$mysql = Join-Path $mysqlRoot 'bin\mysql.exe'
$mysqld = Join-Path $mysqlRoot 'bin\mysqld.exe'
$port = if ($env:PRACTICE_PORT) { $env:PRACTICE_PORT } else { '3307' }

if (-not (Test-Path $mysql)) {
    Write-Host "找不到 mysql.exe：$mysql" -ForegroundColor Red
    Write-Host "请先安装 MySQL，或设置环境变量 MYSQL_HOME 指向 MySQL 根目录。" -ForegroundColor Yellow
    exit 1
}

# 没在跑就启动
$listening = Test-NetConnection -ComputerName 127.0.0.1 -Port $port -InformationLevel Quiet -WarningAction SilentlyContinue
if (-not $listening) {
    Write-Host "MySQL 未启动，正在启动（端口 $port）..." -ForegroundColor Yellow
    Start-Process -FilePath $mysqld -ArgumentList "--datadir=$mysqlRoot\data", "--basedir=$mysqlRoot", "--port=$port" -WindowStyle Hidden
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Milliseconds 800
        if (Test-NetConnection -ComputerName 127.0.0.1 -Port $port -InformationLevel Quiet -WarningAction SilentlyContinue) { break }
    }
}

$sqlDir = (Join-Path $repo 'sql') -replace '\\', '/'
Write-Host "导入 01_schema.sql ..." -ForegroundColor Cyan
& $mysql -h 127.0.0.1 -P $port -u root --default-character-set=utf8mb4 -e "source $sqlDir/01_schema.sql"
if ($LASTEXITCODE -ne 0) { Write-Host "建表失败" -ForegroundColor Red; exit 1 }

Write-Host "导入 02_seed.sql ..." -ForegroundColor Cyan
& $mysql -h 127.0.0.1 -P $port -u root --default-character-set=utf8mb4 -D practice -e "source $sqlDir/02_seed.sql"
if ($LASTEXITCODE -ne 0) { Write-Host "导入数据失败" -ForegroundColor Red; exit 1 }

Write-Host ""
Write-Host "校验行数（应为 users 60 / orders 210）：" -ForegroundColor Cyan
& $mysql -h 127.0.0.1 -P $port -u root --default-character-set=utf8mb4 --table -e "SELECT 'users' AS t, COUNT(*) AS n FROM practice.users UNION ALL SELECT 'orders', COUNT(*) FROM practice.orders;"
Write-Host ""
Write-Host "完成。接下来运行 .\tools\进入练习环境.ps1 开始做题。" -ForegroundColor Green
