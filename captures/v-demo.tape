Output out/v-demo.mp4
Set Width 1080
Set Height 1240
Set FontSize 18
Hide
Type "export PS1='$ '; cd ~/source/whambam.dev; clear" Enter
Sleep 800ms
Show
Sleep 500ms
Type "cargo run -q --release -p test-utils --bin demo-server -- --help"
Sleep 500ms
Enter
Sleep 5s
Type "cargo run -q --release -p test-utils --bin demo-server -- 8095 --stall &"
Sleep 400ms
Enter
Sleep 2500ms
Type "whambam http://localhost:8095 -z 14s --qps 500"
Sleep 400ms
Enter
Sleep 2500ms
Type "2"
Sleep 12s
Type "q"
Sleep 3s
Hide
Type "kill %1" Enter
