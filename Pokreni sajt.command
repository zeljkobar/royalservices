#!/bin/zsh
cd "$(dirname "$0")" || exit 1
if curl -fsS --max-time 2 http://127.0.0.1:8088/ | grep -q 'assets/horizontal-colour.svg'; then
  open 'http://127.0.0.1:8088/'
else
  (sleep 1; open 'http://127.0.0.1:8088/') &
  exec python3 preview.py
fi
