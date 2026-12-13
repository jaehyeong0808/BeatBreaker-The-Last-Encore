param([string]$Cmd = "stat", [string]$Label = "Fight_Kane")
# Runs _qer_bot.py with CMD/LABEL filled in.
$src = Join-Path $PSScriptRoot "_qer_bot.py"
$tmp = Join-Path $env:TEMP "_qer_bot_run.py"
$code = [IO.File]::ReadAllText($src).Replace("__CMD__", $Cmd).Replace("__LABEL__", $Label)
[IO.File]::WriteAllText($tmp, $code, (New-Object Text.UTF8Encoding($false)))
& (Join-Path $PSScriptRoot "ue.ps1") $tmp
