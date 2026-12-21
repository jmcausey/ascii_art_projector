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

Hide
Type "bash scripts/project.sh && echo ART_RENDER_COMPLETE"
Enter
Show
Wait+Line@300s /ART_RENDER_COMPLETE/
Sleep 3s
