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
    # upstream marks fishing mobile-only; PC-scale templates/ROIs live in overrides/
    if t.get("entry") == "Fishing_Entry" and c and "labwc" not in c:
        c.append("labwc")
json.dump(d, open(os.path.join(app, "interface.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=4)
print("labwc controller added, PC resource first")

# Linux pipeline fixes (bundle loaded after base + pc)
dst = os.path.join(app, "resource", "linux")
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(os.path.join(here, "overrides"), dst)
print("overrides: resource/linux")

# fishing agent reads roi/target at the top of get_node_data, but MaaFramework v5 nests them
# under recognition.param / action.param, so it always fell back to the mobile bar ends
fa = os.path.join(app, "agent", "fishing_agent.py")
s = open(fa, encoding="utf-8").read()
old = "val = (data or {}).get(field)\n"
new = ("val = (data or {}).get(field) or ((data or {}).get(\"recognition\") or {}).get(\"param\", {}).get(field)"
       " or ((data or {}).get(\"action\") or {}).get(\"param\", {}).get(field)\n")
if old in s:
    open(fa, "w", encoding="utf-8").write(s.replace(old, new))
    print("fishing_agent: v5 node data fix")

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

# MaaFramework Linux unit: on reconnect (every task start) connect() makes a new WlrInput but
# reuses the old Wayland client, so wl_output.mode never reaches it: screen size stays 0x0,
# every motion_absolute(x, y, 0, 0) is ignored and clicks land wherever the cursor was.
# Fix: NOP the "client already exists" early return in create_wl_client (fresh client per connect).
lib = os.path.join(app, "runtimes", "linux-x64", "native", "libMaaLinuxControlUnit.so")
b = bytearray(open(lib, "rb").read())
sig = bytes.fromhex("b0014883bfb0000000000f85")  # mov al,1; cmp qword [rdi+0xb0],0; jne
i = b.find(sig)
if i >= 0 and b.find(sig, i + 1) < 0:
    b[i + 10:i + 16] = b"\x90" * 6
    open(lib + ".tmp", "wb").write(b)
    os.chmod(lib + ".tmp", os.stat(lib).st_mode)
    os.replace(lib + ".tmp", lib)  # new inode: a running UI keeps the old mapping
    print("MaaLinuxControlUnit: fresh Wayland client per connect")
elif b.find(bytes.fromhex("b0014883bfb000000000") + b"\x90" * 6) >= 0:
    print("MaaLinuxControlUnit: already patched")
else:
    print("WARNING: MaaLinuxControlUnit reconnect patch not applied (upstream changed), clicks may miss after a task start")

# English inventory report: every report file goes through _write(); translate the finished HTML there
utils = os.path.join(app, "agent", "utils")
shutil.copy(os.path.join(here, "tl", "report_en.py"), utils)
shutil.copy(os.path.join(here, "tl", "report.json"), os.path.join(utils, "report_en.json"))
if os.path.exists(os.path.join(here, "tl", "items.json")):
    shutil.copy(os.path.join(here, "tl", "items.json"), os.path.join(utils, "items_en.json"))
out = os.path.join(utils, "inventory_report_output.py")
s = open(out, encoding="utf-8").read()
hook = '        temporary.write_text(text, encoding="utf-8")'
if "report_en" not in s and hook in s:
    s = s.replace(hook, '        from .report_en import en\n        temporary.write_text(en(text), encoding="utf-8")')
    open(out, "w", encoding="utf-8").write(s)
    print("inventory report: English")
elif "report_en" in s:
    print("inventory report: already English")
else:
    print("WARNING: inventory report hook not found (upstream changed), report stays Chinese")
