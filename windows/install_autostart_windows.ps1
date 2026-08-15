$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectDir = Split-Path -Parent $ScriptDir
$Startup = [Environment]::GetFolderPath("Startup")
$ShortcutPath = Join-Path $Startup "Text Expander Local.lnk"
$Target = Join-Path $ProjectDir "windows\start_hidden_windows.vbs"

$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = "wscript.exe"
$Shortcut.Arguments = "`"$Target`""
$Shortcut.WorkingDirectory = $ProjectDir
$Shortcut.Save()

Write-Host "Inicialização automática criada:"
Write-Host $ShortcutPath
