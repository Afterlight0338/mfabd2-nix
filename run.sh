#!/usr/bin/env bash
# One command: hidden labwc desktop -> BD2 inside it -> MFABD2 UI (controller "labwc").
cd "$(dirname "$0")" || exit 1
./setup.sh || exit 1
RUN=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}
if [ ! -S "$RUN/wayland-bd2" ]; then
  rm -f labwc/sockets; setsid ./nest.sh >"$RUN/bd2-nest.log" 2>&1 &
  for _ in $(seq 1 60); do [ -s labwc/sockets ] && [ -S "$RUN/wayland-bd2" ] && break; sleep 1; done
fi
if ! ps -eo comm | grep -q '^BrownDust II'; then
  . ./bd2.conf
  PLOG="$BD2_PREFIX/pfx/drive_c/users/steamuser/AppData/LocalLow/Gamfs/BrownDust II/Player.log"
  touch "$RUN/bd2-launch.stamp"; setsid ./game.sh >"$RUN/bd2-game.log" 2>&1 &
  # the game needs ~100 s to reach its title; a task started earlier clicks an empty desktop
  echo "waiting for BD2 to load..."
  for _ in $(seq 1 300); do [ "$PLOG" -nt "$RUN/bd2-launch.stamp" ] && grep -q 'IntroUI::OnEnable' "$PLOG" && break; sleep 1; done
fi
nix-shell -p python3 --run 'python3 -I config.py' 2>/dev/null
setsid ./park.sh & PARK=$!   # keeps the game's own cursor off the buttons the bot just pressed
./ui.sh
kill -- -"$PARK" 2>/dev/null
