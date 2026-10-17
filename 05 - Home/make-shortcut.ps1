<#
    Puts "Emerson Workbench" on the Desktop AND in the Start Menu, both
    pointing at Workbench.cmd with the drawn icon.

        powershell -ExecutionPolicy Bypass -File "05 - Home\make-shortcut.ps1"

    A .lnk is not checked in: it stores ABSOLUTE paths, so a committed
    one would be correct on exactly one machine and silently wrong
    everywhere else. The script is the artifact; run it once per machine.

    Resolves the Desktop through GetFolderPath rather than assuming
    ~\Desktop, because OneDrive redirects it and the assumption would
    put the shortcut somewhere nobody looks.

    THE TASKBAR PIN IS MANUAL, and not for want of trying. Windows removed
    the "Pin to taskbar" shell verb in 10/1809 and it is gone on 11 too --
    checked on 22631, which offers no such verb. Nothing can pin for you.
    The Start Menu copy exists to reduce that to one gesture: press Start,
    type "Emerson", right-click the result, Pin to taskbar.

    WindowStyle 7 (minimised) so the console Workbench.cmd runs in never
    flashes up. It exits immediately -- all it does is hand the page to
    the shell -- but at Normal it blinks a window on every launch.
#>
$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$cmd  = Join-Path $root 'Workbench.cmd'
$icon = Join-Path $PSScriptRoot 'workbench.ico'

foreach ($p in @($cmd, $icon)) {
  if (-not (Test-Path $p)) { throw "Missing: $p" }
}

$links = @(
  (Join-Path ([Environment]::GetFolderPath('Desktop')) 'Emerson Workbench.lnk'),
  (Join-Path ([Environment]::GetFolderPath('StartMenu')) 'Programs\Emerson Workbench.lnk')
)

$shell = New-Object -ComObject WScript.Shell
foreach ($link in $links) {
  $dir = Split-Path $link
  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }

  $sc = $shell.CreateShortcut($link)
  $sc.TargetPath       = $cmd
  $sc.WorkingDirectory = $root
  $sc.IconLocation     = "$icon,0"
  $sc.Description      = 'Open Emerson Workbench'
  $sc.WindowStyle      = 7
  $sc.Save()

  Write-Output "  wrote  $link"
}

Write-Output "  opens  $cmd"
Write-Output ""
Write-Output "  To put it on the taskbar: press Start, type 'Emerson Workbench',"
Write-Output "  right-click the result, Pin to taskbar. Windows allows no other way."
