$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut("C:\Users\User\Desktop\Voice Type.lnk")
$Shortcut.TargetPath = "pythonw.exe"
$Shortcut.Arguments = '"C:\Users\User\voice-type\main.py"'
$Shortcut.WorkingDirectory = "C:\Users\User\voice-type"
$Shortcut.Description = "Voice Type - voice to text"
$Shortcut.WindowStyle = 7
$Shortcut.Save()
Write-Host "Shortcut created!"
