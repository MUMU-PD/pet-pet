Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "E:\pet\pet\crab"
WshShell.Run "python main.py", 0, False
Set WshShell = Nothing
