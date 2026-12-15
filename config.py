#!/usr/bin/env python3
"""Point every MFABD2 instance at the labwc controller + PC resource, English UI."""
import json, glob, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sock = os.path.join(os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"), "wayland-bd2")
for p in glob.glob("app/config/instances/*.json"):
    d = json.load(open(p, encoding="utf-8"))
    d.update({"CurrentControllerName": "labwc", "Resource": "PC", "WlRootsSocketPath": sock})
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=4)
p = "app/config/config.json"; d = json.load(open(p, encoding="utf-8")); d["CurrentLanguage"] = "en-US"
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("instances:", len(glob.glob("app/config/instances/*.json")))
