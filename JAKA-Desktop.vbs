Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
baseDir = fso.GetParentFolderName(WScript.ScriptFullName)
pyExe = baseDir & "\.venv\Scripts\pythonw.exe"
If Not fso.FileExists(pyExe) Then
  pyExe = baseDir & "\.venv\Scripts\python.exe"
End If
shell.CurrentDirectory = baseDir
shell.Run Chr(34) & pyExe & Chr(34) & " -m jaka.desktop", 0, False
