# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([Parameter(Mandatory=$true)][string]$PyFile)
$code = [IO.File]::ReadAllText($PyFile)
$req = @{ name = 'editor_run_python'; arguments = @{ code = $code } } | ConvertTo-Json -Compress -Depth 5
# Keep the JSON pure ASCII (Korean text -> \uXXXX) and read node's UTF-8 output correctly in Windows PowerShell 5.1.
$req = [regex]::Replace($req, '[^\x00-\x7F]', { param($m) '\u{0:x4}' -f [int][char]$m.Value })
$utf8 = New-Object Text.UTF8Encoding($false)
$OutputEncoding = $utf8
[Console]::OutputEncoding = $utf8
$tmp = [IO.Path]::GetTempFileName()
[IO.File]::WriteAllText($tmp, $req, (New-Object Text.UTF8Encoding($false)))
# Works on any PC: find node on PATH, find call-tool.cjs relative to this script.
$node = (Get-Command node -ErrorAction SilentlyContinue).Source
if (-not $node) { $node = @("D:\Work\Tools\node\node.exe", "C:\Program Files\nodejs\node.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1 }
if (-not $node -or -not (Test-Path $node)) { throw "Node.js not found. Install Node.js." }
$callTool = Join-Path $PSScriptRoot "..\..\.mcp\call-tool.cjs"
$out = Get-Content $tmp -Raw | & $node $callTool
Remove-Item $tmp
try { ($out | ConvertFrom-Json).content | ForEach-Object { $_.text } } catch { $out }
# [AI] 끝
