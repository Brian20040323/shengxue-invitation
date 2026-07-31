# 构建前端 + 同域服务 + Cloudflare 公网隧道
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$Frontend = Join-Path $Root "frontend"
$Backend = Join-Path $Root "backend"
$Port = if ($env:INVITE_PORT) { [int]$env:INVITE_PORT } else { 8787 }
$Cloudflared = "C:\Program Files (x86)\cloudflared\cloudflared.exe"
if (-not (Test-Path $Cloudflared)) {
  $Cloudflared = "cloudflared"
}

Write-Host "==> build frontend" -ForegroundColor Cyan
Push-Location $Frontend
npm run build
Pop-Location

Write-Host "==> start API+static on 0.0.0.0:$Port" -ForegroundColor Cyan
$uv = Start-Process -PassThru -WindowStyle Minimized -FilePath "python" -ArgumentList @(
  "-m", "uvicorn", "main:app",
  "--host", "0.0.0.0",
  "--port", "$Port"
) -WorkingDirectory $Backend

Start-Sleep -Seconds 2
$lan = (Get-NetIPAddress -AddressFamily IPv4 |
  Where-Object { $_.IPAddress -like '10.*' -or $_.IPAddress -like '192.168.*' -or $_.IPAddress -like '172.*' } |
  Select-Object -First 1).IPAddress

Write-Host "本机:     http://127.0.0.1:$Port"
if ($lan) { Write-Host "局域网:   http://${lan}:$Port" }
Write-Host "管理后台: .../admin.html?token=peng2026"
Write-Host "==> Cloudflare 隧道（公网 HTTPS 链接见下方）" -ForegroundColor Cyan
Write-Host "按 Ctrl+C 结束隧道；另关 uvicorn PID $($uv.Id)" -ForegroundColor Yellow

& $Cloudflared tunnel --url "http://127.0.0.1:$Port"
