#!/usr/bin/env bash
# Start a hidden (headless) labwc desktop for BD2. Prints its WAYLAND_DISPLAY and DISPLAY.
cd "$(dirname "$0")" || exit 1
RUN=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}
[ -S "$RUN/wayland-bd2" ] && { echo "already running"; exit 0; }
exec nix-shell -p labwc wlr-randr xwayland --run '
  export WLR_BACKENDS=headless WLR_LIBINPUT_NO_DEVICES=1 WLR_RENDERER=gles2
  unset WAYLAND_DISPLAY DISPLAY
  labwc -C '"$PWD"'/labwc -s "sh -c \"sleep 1; wlr-randr --output HEADLESS-1 --custom-mode 1280x720; ln -sf \$XDG_RUNTIME_DIR/\$WAYLAND_DISPLAY \$XDG_RUNTIME_DIR/wayland-bd2; echo \$WAYLAND_DISPLAY \$DISPLAY > '"$PWD"'/labwc/sockets\""' 2> >(grep -v "evaluation warning" >&2)
