#!/usr/bin/env bash
# BD2 draws its own cursor arrow where the pointer is, and every bot click leaves the pointer on the
# button it just pressed. The next screenshot then has the arrow over that button and re-checks of it
# fail (e.g. the area map's right arrow: 0.64 with the cursor on it, 0.88 without). After each action
# in the MaaFramework log, park the pointer in the bottom-right corner, where the arrow is off-screen.
cd "$(dirname "$0")" || exit 1
read -r WL _ < labwc/sockets
W=$(nix-shell -p wlrctl --run 'command -v wlrctl' 2>/dev/null)
tail -n0 -F app/debug/maafw.log 2>/dev/null | grep --line-buffered -F 'run_action' |
  # wait a few frames first: Unity resolves a click where the pointer is on its next update
  while read -r _; do sleep 0.12; WAYLAND_DISPLAY=$WL "$W" pointer move 4000 4000; done
