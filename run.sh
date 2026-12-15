#!/usr/bin/env bash
# One command: hidden labwc desktop -> BD2 inside it -> MFABD2 UI (controller "labwc").
cd "$(dirname "$0")" || exit 1
./setup.sh || exit 1
RUN=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}
if [ ! -S "$RUN/wayland-bd2" ]; then
  rm -f labwc/sockets; setsid ./nest.sh >"$RUN/bd2-nest.log" 2>&1 &
  for _ in $(seq 1 60); do [ -s labwc/sockets ] && [ -S "$RUN/wayland-bd2" ] && break; sleep 1; done
fi
ps -eo comm | grep -q '^BrownDust II' || { setsid ./game.sh >"$RUN/bd2-game.log" 2>&1 & }
nix-shell -p python3 --run 'python3 -I config.py' 2>/dev/null
exec ./ui.sh
