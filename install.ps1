# Cai bo skill design vao Claude Code (~/.claude/skills)
# Chay trong thu muc repo: powershell -ExecutionPolicy Bypass -File .\install.ps1
$src = Join-Path $PSScriptRoot "skills"
$dst = Join-Path $env:USERPROFILE ".claude\skills"
New-Item -ItemType Directory -Force $dst | Out-Null
Get-ChildItem $src -Directory | ForEach-Object {
    $target = Join-Path $dst $_.Name
    if (Test-Path $target) { Remove-Item -Recurse -Force $target }
    Copy-Item -Recurse $_.FullName $target
    Write-Host "Da cai: $($_.Name) -> $target"
}
Write-Host "Xong. Mo phien Claude Code moi de skill duoc nap."
