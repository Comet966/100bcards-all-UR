#!/bin/bash
cd "$(dirname "$0")" || exit 1
PORT=8782
command -v python3 >/dev/null || { echo "需要先安装 python3"; exit 1; }
python3 -m http.server "$PORT" --bind 127.0.0.1 &
SRV=$!
trap 'kill $SRV 2>/dev/null' EXIT INT TERM
sleep 1
echo "UR 版已启动： http://127.0.0.1:$PORT/game.html   （Ctrl+C 停止）"
( xdg-open "http://127.0.0.1:$PORT/game.html" >/dev/null 2>&1 || true )
wait $SRV
