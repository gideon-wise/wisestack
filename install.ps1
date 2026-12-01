# WiseStack installer (Windows PowerShell). Run from the WiseStack folder: .\install.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (Get-Command uv -ErrorAction SilentlyContinue) {
  uv venv -q .venv
  uv pip install -q -p .venv -e .
} else {
  python -m venv .venv
  .\.venv\Scripts\pip install -q -e .
}
$py = ".\.venv\Scripts\python.exe"
& $py -m wise.cli doctor
Write-Host ""
Write-Host "Next: connect it to your AI app"
Write-Host "  Claude Code:     $py -m wise.cli setup claude-code"
Write-Host "  Claude Desktop:  $py -m wise.cli setup claude-desktop"
Write-Host "  Cursor:          $py -m wise.cli setup cursor"
