#!/usr/bin/env bash
# WSL2 の中で、サンドボックスの実測に要る道具がそろっているかを見るだけ（2026-09-22）
. /etc/os-release
echo "OS=$VERSION_ID"
for c in claude node npm python3 pip3 bwrap socat; do
  if command -v "$c" >/dev/null 2>&1; then echo "$c=あり $(command -v $c)"; else echo "$c=なし"; fi
done
claude --version 2>/dev/null || echo "claude の版: 取れず"
node --version 2>/dev/null
ls ~/.claude 2>/dev/null | head -5
