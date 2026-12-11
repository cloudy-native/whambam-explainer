Output out/v-regression.mp4
Set Width 1080
Set Height 1240
Set FontSize 18
Hide
Type "export PS1='$ '; cd $(mktemp -d); demo-server 8094 --steady 2>/dev/null & sleep 1; clear" Enter
Sleep 1500ms
Type "clear" Enter
Show
Sleep 500ms
Type "# current code: save a baseline"
Enter
Type "whambam http://localhost:8094 -z 6s --qps 300 --no-ui -o json --output base.json"
Sleep 500ms
Enter
Sleep 7500ms
Hide
Type "kill %1; sleep 0.5; demo-server 8094 --slower 2>/dev/null & sleep 1" Enter
Sleep 2s
Type "clear" Enter
Show
Sleep 400ms
Type "# new code: same test, with a check"
Enter
Type "whambam http://localhost:8094 -z 6s --qps 300 --no-ui --baseline base.json --assert 'p99<+10%'"
Sleep 500ms
Enter
Sleep 8s
Type "echo exit=$?"
Enter
Sleep 4s
Hide
Type "kill %1" Enter
