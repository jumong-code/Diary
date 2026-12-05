' Double-click once to put a "My Diary" shortcut with the notebook icon on your desktop.
Set sh = CreateObject("WScript.Shell")
here = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
Set link = sh.CreateShortcut(sh.SpecialFolders("Desktop") & "\My Diary.lnk")
link.TargetPath = here & "\My Diary.vbs"
link.WorkingDirectory = here
link.IconLocation = here & "\static\icon.ico"
link.Description = "My private diary"
link.Save
MsgBox "Done! Look for ""My Diary"" on your desktop.", 64, "My Diary"
