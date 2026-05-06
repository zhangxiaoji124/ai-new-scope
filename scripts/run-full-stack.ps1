# 不使用 Docker：本地启动后端 + 前端开发服务器（Python 3.12 + Node）
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function Find-Python312 {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3.12 -c "import sys; print(sys.executable)" 2>$null
        return $LASTEXITCODE -eq 0
    }
    return $false
}

if (-not (Test-Path "$root\.venv\Scripts\python.exe")) {
    if (-not (Find-Python312)) {
        Write-Host "未找到 Python 3.12。请安装 3.12 或使用 py 启动器：`py -3.12 -m venv .venv`" -ForegroundColor Red
        exit 1
    }
    Write-Host "创建虚拟环境 .venv (Python 3.12)..." -ForegroundColor Cyan
    & py -3.12 -m venv "$root\.venv"
}

$py = "$root\.venv\Scripts\python.exe"
& $py -m pip install -r "$root\backend\requirements.txt" -q

Write-Host "在新窗口启动后端 http://127.0.0.1:8000 ..." -ForegroundColor Green
$backendCmd = @"
Set-Location `"$root`"
& `"$py`" -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
"@
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd

Start-Sleep -Seconds 2

Set-Location "$root\frontend"
if (-not (Test-Path "node_modules")) {
    Write-Host "首次运行：npm install ..." -ForegroundColor Cyan
    npm install
}

Write-Host "启动前端 http://127.0.0.1:5173 （关闭此窗口即停止前端；后端窗口请单独关闭）" -ForegroundColor Green
npm run dev
