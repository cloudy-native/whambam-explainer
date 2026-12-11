Output out/c4-ci.mp4
Set Width 1600
Set Height 900
Set FontSize 19
Hide
Type "export PS1='$ '; cd $(mktemp -d); demo-server 8085 2>/dev/null & sleep 1; clear" Enter
Sleep 1500ms
Type "clear" Enter
Show
Sleep 600ms
Type "# before the change: save a baseline"
Enter
Type "whambam http://127.0.0.1:8085/ -z 5s -c 20 --qps 300 --no-ui -o json --output baseline.json"
Sleep 600ms
Enter
Sleep 7s
Hide
Type "kill %1; sleep 0.5; demo-server 8085 --stall 2>/dev/null & sleep 1" Enter
Sleep 2s
Type "clear" Enter
Show
Sleep 400ms
Type "# after the change: compare and check"
Enter
Type "whambam http://127.0.0.1:8085/ -z 6s -c 20 --qps 300 --no-ui --baseline baseline.json --assert 'p99<+10%,errors<1%'"
Sleep 700ms
Enter
Sleep 9s
Type "echo exit=$?"
Enter
Sleep 4s
Hide
Type "kill %1" Enter
