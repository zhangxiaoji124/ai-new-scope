# 生成单文件 exe（需 Node + Python 3.12 + 已安装依赖）
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Write-Host ">>> 构建前端..." -ForegroundColor Cyan
Set-Location "$root\frontend"
if (-not (Test-Path "node_modules")) { npm ci }
npm run build

Set-Location $root
if (-not (Test-Path "$root\frontend\dist\index.html")) {
    Write-Host "前端 dist 缺失" -ForegroundColor Red
    exit 1
}

$py = "$root\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Write-Host "未找到 .venv，请先：py -3.12 -m venv .venv && .\.venv\Scripts\pip install -r requirements-build.txt" -ForegroundColor Yellow
    exit 1
}

Write-Host ">>> PyInstaller 打包..." -ForegroundColor Cyan
& $py -m pip install -r "$root\requirements-build.txt" -q
& $py -m PyInstaller "$root\build_exe.spec" --noconfirm

Write-Host ">>> 完成：$root\dist\AI-News-Hub.exe" -ForegroundColor Green
