# 在项目根目录 ai-news-hub/ 下一键构建并启动（需已安装 Docker Desktop 并已启动引擎）
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "未检测到 docker 命令。请先安装 Docker Desktop 并启动：" -ForegroundColor Yellow
    Write-Host "  https://www.docker.com/products/docker-desktop/" -ForegroundColor Cyan
    Write-Host "安装后重启电脑，打开 Docker Desktop，待鲸鱼图标就绪再运行本脚本。" -ForegroundColor Yellow
    exit 1
}

docker compose version | Out-Null
docker compose up --build
