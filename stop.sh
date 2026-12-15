#!/usr/bin/env bash
# Stop the hidden desktop (and BD2 inside it).
cd "$(dirname "$0")" || exit 1
RUN=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}
pkill -f "labwc -C $PWD/labwc" && echo "stopped"
rm -f "$RUN/wayland-bd2" labwc/sockets
