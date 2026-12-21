Output screencast/ascii-art-projector.mp4

Set Shell bash
Set FontSize 18
Set Width 1200
Set Height 700
Set Padding 24
Set Framerate 30
Set Theme "Dracula"

Hide
Type "clear"
Enter
Sleep 500ms
Show

Type "printf '$ cat RANDOM | pv -qL 30 | lolcat\\n\\n'"
Enter
Sleep 500ms
Type "bash scripts/project.sh"
Enter
Sleep 4s
