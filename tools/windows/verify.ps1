# Run with Windows PowerShell 5.1. Exercise the install method on temporary paths only.
$ErrorActionPreference = 'Stop'
$installer = Resolve-Path (Join-Path $PSScriptRoot '..\..\releases\MathMine-Setup.exe')
$fixture = Join-Path $env:TEMP ("MM Test " + [guid]::NewGuid().ToString('N').Substring(0,8))
$desktop = Join-Path $fixture 'Desktop'
$homeDir = Join-Path $fixture 'MathMine'
New-Item -ItemType Directory -Path $desktop | Out-Null
$assembly = [Reflection.Assembly]::LoadFrom($installer.Path)
$setup = $assembly.GetType('Setup')
$folder = $setup::Install($homeDir,$desktop)
$link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $desktop 'MathMine.lnk'))
if ($link.TargetPath -ne (Join-Path $folder 'pythonw.exe') -or $link.WorkingDirectory -ne $folder -or
    $link.Arguments -ne ('-B "' + (Join-Path $folder 'launcher.pyw') + '"')) { throw "Unexpected shortcut" }
if (Test-Path (Join-Path $homeDir 'saves')) { throw "Unexpected bundled saves" }
Write-Output "Verified shortcut and fresh install"
$env:PATH = "$env:SystemRoot\System32;$env:SystemRoot"
$env:SDL_VIDEODRIVER = 'dummy'
$env:SDL_AUDIODRIVER = 'dummy'
$check = Join-Path $PSScriptRoot 'smoke.py'
$log = Join-Path $fixture 'result.txt'
$proc = Start-Process -FilePath $link.TargetPath -ArgumentList ('-B "' + $check + '" "' + $log + '"') -WorkingDirectory $folder -WindowStyle Hidden -PassThru
if (!$proc.WaitForExit(30000)) {throw 'Smoke test timed out'}
Get-Content -LiteralPath $log
if ($proc.ExitCode -ne 0) { throw "Installed game checks failed" }
$save = Join-Path $homeDir 'saves\lantern.json'
$before = (Get-FileHash $save).Hash
$folder2 = $setup::Install($homeDir,$desktop)
if ($folder2 -ne $folder -or (Get-FileHash $save).Hash -ne $before) {throw 'Reinstall failed'}
Write-Output "Reinstallation preserved saved game"
