# [AI: Claude, ChatGPT] 시작 - 에디터 자동화 스크립트(배치·임포트·설정) 초안 생성 후 팀원이 수정·검증
param([string]$Out = "D:\BeatBreaker_AssetTest_2026-12-12.zip")
# Zip Asset_Test for the school PC: same layout as earlier zips (entries start with "Asset_Test/"),
# without Intermediate / DerivedDataCache / .vs and only the backup + screen folders of Saved.
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$root = "C:\UE\BeatBreaker_1210_test\Asset_Test"
$log = Join-Path $PSScriptRoot "make_zip.log"
# latest copy of the Claude conversation
$src = "C:\Users\user\.claude\projects\C--UE-BeatBreaker-Asset-Test"
Get-ChildItem $src -Filter *.jsonl | % { Copy-Item $_.FullName "$root\Tools\Reference\Claude_대화\$($_.Name)" -Force }

$files = New-Object System.Collections.Generic.List[System.IO.FileInfo]
foreach ($n in "Asset_Test.uproject", "Asset_Test.sln", ".vsconfig", "CLAUDE.md", "인수인계.md", "Apartment.png", "UpgradeLog.htm") {
    if (Test-Path "$root\$n") { $files.Add((Get-Item "$root\$n" -Force)) }
}
$dirs = @("Source", "Config", "Binaries", "Content", ".mcp", "Tools", "Backup")
$dirs += (Get-ChildItem "$root\Saved" -Directory | ? { $_.Name -like "Backup_*" -or $_.Name -in "Captures", "Screenshots", "Shots" } | % { "Saved\" + $_.Name })
foreach ($d in $dirs) { Get-ChildItem "$root\$d" -Recurse -File -Force | % { $files.Add($_) } }
$total = ($files | Measure-Object Length -Sum).Sum
"files $($files.Count) total $([math]::Round($total/1GB,2)) GB" | Out-File $log -Encoding utf8

$tmp = "$Out.partial"
if (Test-Path $tmp) { Remove-Item $tmp -Force }
$zip = [System.IO.Compression.ZipFile]::Open($tmp, [System.IO.Compression.ZipArchiveMode]::Create)
$done = 0; $i = 0; $sw = [Diagnostics.Stopwatch]::StartNew()
$store = ".uasset", ".umap", ".ubulk", ".uexp", ".png", ".jpg", ".wav", ".mp3", ".ogg", ".zip", ".glb", ".blend", ".mp4"
try {
    foreach ($f in $files) {
        $name = "Asset_Test/" + $f.FullName.Substring($root.Length + 1).Replace("\", "/")
        $lvl = if ($store -contains $f.Extension.ToLower()) { [System.IO.Compression.CompressionLevel]::NoCompression } else { [System.IO.Compression.CompressionLevel]::Optimal }
        # files the open editor keeps open (its log) are read in shared mode
        $fs = [System.IO.File]::Open($f.FullName, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite -bor [System.IO.FileShare]::Delete)
        try {
            $e = $zip.CreateEntry($name, $lvl)
            $e.LastWriteTime = $f.LastWriteTime
            $es = $e.Open(); try { $fs.CopyTo($es) } finally { $es.Dispose() }
        } finally { $fs.Dispose() }
        $done += $f.Length; $i++
        if ($i % 500 -eq 0) { "{0}/{1} files {2:N1}/{3:N1} GB {4:N0}s" -f $i, $files.Count, ($done/1GB), ($total/1GB), $sw.Elapsed.TotalSeconds | Out-File $log -Append -Encoding utf8 }
    }
} finally { $zip.Dispose() }
Move-Item $tmp $Out -Force
"DONE {0} files, zip {1:N2} GB, {2:N0}s" -f $files.Count, ((Get-Item $Out).Length/1GB), $sw.Elapsed.TotalSeconds | Out-File $log -Append -Encoding utf8
# [AI] 끝
