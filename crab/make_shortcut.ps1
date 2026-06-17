$shell = New-Object -ComObject WScript.Shell
$lnk = $shell.CreateShortcut("$env:USERPROFILE\Desktop\Clawd 桌面宠物.lnk")
$lnk.TargetPath = "E:\pet\pet\crab\start.vbs"
$lnk.WorkingDirectory = "E:\pet\pet\crab"
$lnk.IconLocation = "shell32.dll,13"
$lnk.WindowStyle = 7
$lnk.Save()
Write-Output "Shortcut created on Desktop"
