# Tạo lại junction để Claude Code (.claude) và Antigravity (.agents) cùng đọc .Agent/.
# Chạy một lần sau khi clone:  powershell -ExecutionPolicy Bypass -File .Agent\setup-links.ps1
$root = Split-Path -Parent $PSScriptRoot
$target = Join-Path $root '.Agent'
foreach ($name in '.claude', '.agents') {
    $link = Join-Path $root $name
    if (Test-Path -LiteralPath $link) {
        $item = Get-Item -LiteralPath $link -Force
        if ($item.LinkType -eq 'Junction') { Write-Output "$name: đã có junction"; continue }
        Write-Error "$name đã tồn tại và không phải junction; hãy chuyển nội dung vào .Agent rồi xóa nó."; continue
    }
    New-Item -ItemType Junction -Path $link -Target $target | Out-Null
    Write-Output "$name -> .Agent"
}
New-Item -ItemType Directory -Force (Join-Path $root '.worktrees') | Out-Null
# Hook commit-msg (trailer Job:/Agent: trên nhánh ide/*): .Agent/rules/jobs.md
git -C $root config core.hooksPath .Agent/hooks
Write-Output 'core.hooksPath -> .Agent/hooks'
