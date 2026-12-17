"""English report: translate the finished HTML (mfabd2-nix). The report code keeps its Chinese keys."""
import json
import re
from pathlib import Path

_table = None


def en(text: str) -> str:
    global _table
    if _table is None:
        _table = []
        for name in ("report_en.json", "items_en.json"):
            path = Path(__file__).with_name(name)
            if path.exists():
                _table += json.loads(path.read_text(encoding="utf-8")).items()
        _table.sort(key=lambda kv: -len(kv[0]))  # longest first, so phrases win over their parts
    text = re.sub(r"(\d+(?:\.\d+)?)万", lambda m: f"{float(m.group(1)) * 10:g}k", text)  # 12.3万 = 123k
    for zh, english in _table:
        text = text.replace(zh, english)
    return text.replace('lang="zh-CN"', 'lang="en"').replace('lang="zh"', 'lang="en"')
