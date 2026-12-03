@echo off
cd /d "%~dp0"
echo UR 版已启动: http://127.0.0.1:8782/game.html
echo 关闭此窗口即停止服务器
start "" "http://127.0.0.1:8782/game.html"
python -m http.server 8782 --bind 127.0.0.1
