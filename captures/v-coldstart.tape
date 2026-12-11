Output out/v-coldstart.mp4
Set Width 1080
Set Height 1240
Set FontSize 19
Hide
Type "export PS1='$ ' && clear" Enter
Show
Sleep 600ms
Type "demo-server 8092 --coldstart 2>/dev/null & sleep 0.3; clear"
Sleep 300ms
Enter
Sleep 400ms
Type "whambam http://localhost:8092 -z 22s -c 20 --qps 300"
Sleep 300ms
Enter
Sleep 2500ms
Type "2"
Sleep 21s
Type "q"
Sleep 3s
Hide
Type "kill %1" Enter
