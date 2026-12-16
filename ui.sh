#!/usr/bin/env bash
# MFABD2 UI (MFAAvalonia on .NET 10). The agent's python3 comes from ./venv.
cd "$(dirname "$0")" || exit 1
busctl --user status com.canonical.AppMenu.Registrar >/dev/null 2>&1 ||
  setsid nix-shell -p 'python3.withPackages(p: [p.dbus-next])' --run 'python3 -I appmenu-stub.py' >/dev/null 2>&1 &
exec nix-shell shell.nix --run 'export PATH="$PWD/venv/bin:$PATH"; cd app && LD_LIBRARY_PATH="$PWD/runtimes/linux-x64/native:$PWD/libs:$LD_LIBRARY_PATH" exec dotnet MFAAvalonia.dll' 2> >(grep -v "evaluation warning" >&2)
