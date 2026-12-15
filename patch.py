#!/usr/bin/env python3
"""Patch a fresh upstream MFABD2 Linux build in app/:
labwc (WlRoots) controller, Linux pipeline fixes, English patch, English help pages.
Reads app/interface.orig.json (the untouched upstream file), writes app/interface.json."""
import glob, json, os, shutil, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
app = os.path.join(here, "app")
src = os.path.join(app, "interface.orig.json")
d = json.load(open(src, encoding="utf-8"))

# labwc controller, first in the list so new instances pick it
ctl = {"name": "labwc", "label": "Linux (hidden labwc desktop)", "type": "WlRoots",
       "display_short_side": 720, "wlroots": {"use_win32_vk_code": True},
       "description": "BD2 runs via Proton inside a headless labwc compositor (mfabd2-nix)"}
d["controller"] = [ctl] + [c for c in d["controller"] if c["name"] != "labwc"]
pc = next(r for r in d["resource"] if r["name"] == "PC")
pc["controller"] = ["labwc"] + [c for c in pc["controller"] if c != "labwc"]
if "./resource/linux" not in pc["path"]:
    pc["path"].append("./resource/linux")
d["resource"] = [pc] + [r for r in d["resource"] if r is not pc]
for t in d["task"]:
    c = t.get("controller")
    if c and "PC客户端" in c and "labwc" not in c:
        c.append("labwc")
json.dump(d, open(os.path.join(app, "interface.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=4)
print("labwc controller added, PC resource first")

# Linux pipeline fixes (bundle loaded after base + pc)
dst = os.path.join(app, "resource", "linux")
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(os.path.join(here, "overrides"), dst)
print("overrides: resource/linux")

# English patch
subprocess.run([sys.executable, "-I", os.path.join(here, "tl.py"), "apply", app], check=True)

# English announcement/help pages (Chinese originals kept in app/Announcement.zh)
ann = os.path.join(app, "resource", "Announcement")
keep = os.path.join(app, "Announcement.zh")
os.makedirs(keep, exist_ok=True)
for f in glob.glob(os.path.join(ann, "*.md")):
    if os.path.basename(f).isascii():  # ours from an earlier patch
        os.remove(f)
    else:
        shutil.move(f, os.path.join(keep, os.path.basename(f)))
for f in glob.glob(os.path.join(here, "announcement-en", "*.md")):
    shutil.copy(f, ann)
print("announcements: English")
