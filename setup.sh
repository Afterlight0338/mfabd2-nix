#!/usr/bin/env bash
# Install or update MFABD2 from the official GitHub release, sync the agent venv, patch.
#   ./setup.sh           first install, else only repatch/resync if needed (run.sh calls this)
#   ./setup.sh --update  download the latest release over app/ (configs kept)
cd "$(dirname "$0")" || exit 1
[ -n "${IN_NIX_SHELL:-}" ] || exec nix-shell shell.nix --run "./setup.sh $*" 2> >(grep -v "evaluation warning" >&2)
set -euo pipefail
if [ ! -f app/interface.json ] || [ "${1:-}" = --update ]; then
  url=$(curl -fsSL https://api.github.com/repos/sunyink/MFABD2/releases/latest | grep -o 'https://[^"]*-linux-x86_64\.zip' | head -1)
  echo "downloading $url"
  tmp=$(mktemp -d)
  curl -fsSL -o "$tmp/m.zip" "$url"
  mkdir -p app && unzip -oq "$tmp/m.zip" -d app && rm -rf "${tmp:?}"
fi
# upstream file back (fresh install or in-app update) -> patch again
if ! grep -q '"name": "labwc"' app/interface.json; then
  cp app/interface.json app/interface.orig.json
  python3 -I patch.py
fi
# agent venv: maafw must match the client's MaaFramework core
core=$(grep -aoE 'v[0-9]+\.[0-9]+\.[0-9]+' app/runtimes/linux-x64/native/libMaaFramework.so | head -1)
have=$(venv/bin/python -c 'import importlib.metadata as m; print(m.version("maafw"))' 2>/dev/null || true)
if [ "${have#v}" != "${core#v}" ]; then
  echo "agent venv: maafw ${have:-none} -> ${core#v}"
  [ -x venv/bin/python ] || python3 -m venv venv
  venv/bin/pip install -q --disable-pip-version-check "maafw==${core#v}" numpy pillow strenum
fi
[ -f bd2.conf ] || { cp bd2.conf.example bd2.conf; echo "edit bd2.conf (BD2_PREFIX + game-args) before ./run.sh"; }
