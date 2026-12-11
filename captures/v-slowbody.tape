Output out/v-slowbody.mp4
Set Width 1080
Set Height 1240
Set FontSize 19
Hide
Type "export PS1='$ ' && clear" Enter
Show
Sleep 600ms
Type "curl -so /dev/null -w 'first byte %{time_starttransfer}s, total %{time_total}s' http://localhost:8093; echo"
Sleep 500ms
Enter
Sleep 2s
Type "whambam http://localhost:8093 -z 12s -c 20"
Sleep 500ms
Enter
Sleep 13s
Sleep 4s
