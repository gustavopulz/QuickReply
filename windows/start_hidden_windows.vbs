Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
scriptFolder = fso.GetParentFolderName(WScript.ScriptFullName)
folder = fso.GetParentFolderName(scriptFolder)

pythonw = folder & "\.venv\Scripts\pythonw.exe"
app = folder & "\app.py"

If fso.FileExists(pythonw) Then
    shell.Run """" & pythonw & """ """ & app & """", 0, False
Else
    shell.Run "pythonw """ & app & """", 0, False
End If
