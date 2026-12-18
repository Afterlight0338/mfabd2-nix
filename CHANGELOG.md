# Changelog

## 2026-12-18

### Added
- **English inventory report.** The ledger's HTML reports (daily report, overview, `库存报表.html` entry
  page) are translated as they're written: `tl/report_en.py` hooks the report writer and applies
  `tl/report.json` (report wording, ~520 phrases) and `tl/items.json` (all 456 bag items, story/character
  cards). The report code keeps its Chinese keys, so nothing in the bookkeeping changes. `patch.py`
  reapplies it and warns if upstream changes the writer.

### Changed
- **Official English item names.** `tl/items.json` now uses the names from the game's own text tables
  (482 of 493 entries, e.g. 魔珍珠 = Margarite, not "Magic Pearl"). The 11 left are bag tab labels and
  event boxes the tables don't spell the same way; those keep the old wording.

### Fixed
- **Bot couldn't recognise a button it had just pressed.** BD2 draws its own cursor arrow at the
  pointer, and every click leaves the pointer on the button it pressed, so the next screenshot has the
  arrow over it (area map right arrow: template 0.64 with the cursor on it, 0.88 without, threshold 0.7;
  map gathering looped on "teleport circle not activated"). New `park.sh` (started by `run.sh`) moves
  the pointer to the bottom-right corner 0.12 s after every action, where the arrow is off-screen.
- **Bot clicks landing in the wrong place after a task start.** MaaFramework v5.14.3 (bundled with
  MFABD2) reconnects its Linux controller on every task start: it builds a new input unit but keeps the
  old Wayland connection, so the new unit never hears the output size. Every absolute pointer move then
  says the screen is 0x0, labwc ignores it, and the click lands wherever the cursor last was (works by
  luck, fails on everything else, e.g. the bag icon tapped 70 times). `patch.py` now NOPs the "client
  already exists" check in `libMaaLinuxControlUnit.so` so each connect opens a fresh client. Verified
  with `WAYLAND_DEBUG`: unpatched sends `motion_absolute(x, y, 0, 0)` from the second connect on,
  patched sends `1280, 720` every time. Pattern-matched, prints a warning if a future core changes it.
- **Game froze on the splash screen** right after FMOD init (main thread idle, before the title).
  `game.sh` now starts BD2 with Wine's audio drivers off; the hidden desktop needs no sound.
- **Tasks started before the game finished loading** (~100 s under Proton) clicked an empty desktop and
  gave up. `run.sh` now waits until the game reaches its title screen before opening the bot.
- `game-args.bak` is gitignored (it holds a login token).

### Notes
- Game updates need the Neowiz launcher, see README "What can't be done".
- In-game settings the bot expects (it checks and fixes these itself once clicks work): tap-ground
  movement, battlefield blur off, FHD, start on main screen, 60 FPS, skill cutscenes off, silhouette on,
  sound off, yellow dots off, new-outfit popup off.

## 2026-12-16
- Stand-in DBus AppMenu registrar while the UI runs (stops `ServiceUnknown` popups).

## 2026-12-15
- First release: MFABD2 on NixOS in a hidden labwc desktop, `labwc` controller, full English patch.
