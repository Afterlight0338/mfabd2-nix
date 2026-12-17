# mfabd2-nix

Run [MFABD2](https://github.com/sunyink/MFABD2) (the Brown Dust 2 dailies bot) natively on Linux/NixOS,
with the game hidden in its own headless desktop and the whole bot in English.

Unofficial. Not affiliated with or endorsed by the MFABD2 maintainers, Neowiz or Steam.
This repo ships only scripts, patches and translations. The bot itself is downloaded from the
official MFABD2 GitHub release, and the in-app updater keeps using the official channels (GitHub / MirrorChyan).

## What is different from upstream

| | upstream MFABD2 Linux build | mfabd2-nix |
|---|---|---|
| Where the game runs | your real desktop, bot takes the mouse | headless labwc desktop, your screen and mouse stay free |
| Controller | none that reaches a Proton game | `labwc` (WlRoots), added to the PC resource and every PC task |
| Starting it | set up Proton, game, bot, controller yourself | `./run.sh` does desktop + game + bot |
| Language | Chinese UI, Chinese log | English labels, help pages, log panel, agent messages and inventory reports |
| Pipeline | as released | Linux fixes bundle (`overrides/`): Enhance no longer clicks a greyed button forever, equipped gear in the selection turns auto-dismantle off instead of stalling |
| Input | MaaFramework v5.14.3 Linux unit: after the first task start every click goes to the old cursor position | patched by `patch.py` so each reconnect knows the screen size again (see CHANGELOG) |
| Updates | in-app | in-app as usual, `run.sh` re-applies everything when it sees fresh upstream files |

The game itself must stay in **Simplified Chinese**: the bot finds buttons by reading the game's text.

## Needs

- Nix (NixOS or nix on any distro). Everything else comes from `shell.nix` / `nix-shell -p`.
- Brown Dust 2 installed through Steam as a non-Steam shortcut with Proton (11.0 tested).

## Setup

```sh
git clone https://github.com/Afterlight0338/mfabd2-nix && cd mfabd2-nix
./setup.sh                # downloads the official Linux build into app/, makes venv/, patches
$EDITOR bd2.conf          # your BD2 Proton prefix (compatdata/<id>) and Proton path
```

Login args: start BD2 once from Steam, then save what the launcher passed to the game:

```sh
tr '\0' '\n' < /proc/$(pgrep -f 'BrownDust II.exe' | head -1)/cmdline | tail -n +2 | tr -d '\n' > game-args
```

`game-args` holds a login token, it is gitignored. Close the Steam session before using `run.sh`
(two Proton sessions on one prefix break each other).

## Use

```sh
./run.sh     # hidden desktop -> BD2 inside it -> bot UI
./stop.sh    # stop the hidden desktop (and BD2 inside it)
./shot.sh out.png [scale]   # screenshot the hidden desktop
./click.sh X Y              # click inside it (1280x720)
```

## Updating

Use the bot's own updater. Next `./run.sh` notices the fresh upstream `interface.json`, patches again and
syncs the agent's `maafw` to the new MaaFramework core. `./setup.sh --update` re-downloads the latest release.

## English patch

`tl.py` + three tables in `tl/` (`{"chinese": "english"}`):

- `labels.json`: task/option labels and descriptions
- `focus.json`: pipeline `focus` messages (log panel)
- `agent.json`: string literals in the Python agent's log calls (placeholders kept, files must still compile)

Only display text changes. Task ids, saved config keys and OCR targets stay Chinese.
After an upstream update, `nix-shell -p python3 --run 'python3 tl.py extract app'` writes the new
untranslated strings to `tl/todo.json`.

## What can't be done

- **English game client.** The bot reads the game with OCR (971 steps, 987 unique Chinese targets) and
  screenshot templates (~945 crops, many with Chinese text). Supporting an English client means recapturing
  every screen from the English game, recropping templates, fixing text areas sized for Chinese and
  re-testing every task, then redoing new targets after each upstream update. Out of scope here; the game
  stays in Simplified Chinese.
- **100% English bot output.** Task ids, saved config keys and OCR targets must stay Chinese, and a few
  Python strings outside log calls (return values, variables built before logging) are not translated.
- **Steam and the hidden desktop at the same time.** Two Proton sessions on one prefix break each other
  (the second wineserver kills the first one's sync files). Close the Steam-launched game before `run.sh`.
- **Game updates from here.** `game.sh` starts the game exe directly and skips Neowiz's launcher, so a new
  client version stops at an update popup. Start BD2 once from the Steam shortcut, let the launcher patch it
  (its window can stay white for a while), then refresh `game-args` from that launch.
- **Expired login.** `game-args` carries the launcher's login token. When it expires the game shows the
  login screen; grab fresh args from a Steam launch (see Setup).
- **Non-Nix distros out of the box.** The scripts call `nix-shell`. Other distros work if you install the
  same packages (labwc, wlr-randr, xwayland, umu-launcher, wlrctl, grim, .NET 10 runtime, python3) and
  drop the `nix-shell` wrappers.
- **Watching the game live.** The hidden desktop has no window; use `./shot.sh` for a screenshot.

## License

Scripts: MIT (`LICENSE`). Translations and the English help pages are derived from MFABD2
(MIT / Apache-2.0, see `NOTICE`).
