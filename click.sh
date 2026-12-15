#!/usr/bin/env bash
# click.sh X Y : click at absolute X,Y (1280x720) inside the hidden labwc desktop
cd "$(dirname "$0")" || exit 1; read -r WL XD < labwc/sockets
WAYLAND_DISPLAY=$WL nix-shell -p wlrctl --run "wlrctl pointer move -4000 -4000; wlrctl pointer move $1 $2; sleep 0.2; wlrctl pointer click left" 2> >(grep -v "evaluation warning" >&2)
