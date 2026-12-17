#!/usr/bin/env bash
# Run BD2 (Proton, same prefix as the Steam shortcut) inside the hidden labwc desktop.
# Never run while a Steam-launched BD2 session is up (a 2nd wineserver breaks the prefix).
cd "$(dirname "$0")" || exit 1
. ./bd2.conf
pgrep -f "$(basename "$PROTON")/files/.*/wineserver" >/dev/null && { echo "a BD2 Proton session is already running"; exit 1; }
[ -f labwc/sockets ] || { echo "start ./nest.sh first"; exit 1; }
[ -f "$BD2_ARGS_FILE" ] || { echo "missing $BD2_ARGS_FILE, see bd2.conf"; exit 1; }
read -r WL XD < labwc/sockets
ARGS=$(tr -d '\0' < "$BD2_ARGS_FILE")
export WAYLAND_DISPLAY=$WL DISPLAY=$XD GAMEID=umu-0 WINEPREFIX="$BD2_PREFIX/pfx" STEAM_COMPAT_DATA_PATH="$BD2_PREFIX" \
       PROTONPATH="$PROTON" PROTON_ENABLE_WAYLAND=0 \
       WINEDLLOVERRIDES="winepulse.drv=d;winealsa.drv=d"  # no sound: hidden desktop, and BD2 froze after FMOD init with audio on
exec nix-shell -p umu-launcher --run "umu-run '$BD2_EXE' '$ARGS'" 2> >(grep -v "evaluation warning" >&2)
