' Starts the diary with no black window. Double-click this (or the desktop shortcut).
Set sh = CreateObject("WScript.Shell")
here = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
sh.CurrentDirectory = here
On Error Resume Next
sh.Run "pythonw """ & here & "\diary.py""", 0, False
If Err.Number <> 0 Then
  Err.Clear
  sh.Run "pyw """ & here & "\diary.py""", 0, False
  If Err.Number <> 0 Then MsgBox "Could not start. Install Python from python.org and tick ""Add Python to PATH"".", 48, "My Diary"
End If
