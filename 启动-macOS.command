#!/bin/bash
# 双击运行：在本机起一个静态服务器并打开 UR 版游戏
cd "$(dirname "$0")" || exit 1
PORT=8782
if lsof -i :$PORT >/dev/null 2>&1; then
  echo "端口 $PORT 已被占用，改用 $PORT+1（注意：换端口等于换存档）"
  PORT=$((PORT+1))
fi
python3 -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT INT TERM
sleep 1
echo "UR 版已启动： http://127.0.0.1:$PORT/game.html"
echo "关闭此窗口或按 Ctrl+C 即停止。"
open "http://127.0.0.1:$PORT/game.html"
wait $SRV
