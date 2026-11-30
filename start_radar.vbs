Set fso = CreateObject("Scripting.FileSystemObject")
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = scriptDir

pythonwPath = "C:\Users\Dean\AppData\Local\Programs\Python\Python312\pythonw.exe"
If Not fso.FileExists(pythonwPath) Then
    pythonwPath = "pythonw.exe"
End If

WshShell.Run """" & pythonwPath & """ """ & scriptDir & "\main.py""", 0, False
Set WshShell = Nothing
Set fso = Nothing

