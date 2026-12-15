#!/usr/bin/env python3
"""English patch for MFABD2. Three tables in tl/, all {"chinese": "english"}:

labels.json  interface.json display fields (label/description/pattern_msg/title)
focus.json   pipeline "focus" messages (the bot's log panel)
agent.json   string literals inside the Python agent's log calls (raw source text, placeholders kept)

Only display text is touched: ids, OCR targets (expected) and config keys stay Chinese.

usage: tl.py extract APPDIR   -> tl/todo.json (untranslated strings per table)
       tl.py apply APPDIR     -> translate APPDIR/interface.json, resource pipelines, agent/*.py
"""
import ast, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CJK = re.compile(r"[一-鿿]")
PLACEHOLDER = re.compile(r"\{[^{}]*\}|%[-+ #0-9.]*[sdrfixXeg]")
LITERAL = re.compile(r"""(?<![A-Za-z0-9_])([rRfFbBuU]{0,2})(["'])((?:\\.|(?!\2).)*?)\2""")
INNER = lambda iq: re.compile(r"(?<!get\()(?<!\[)" + iq + r"([^" + iq + r"]*[\u4e00-\u9fff][^" + iq + r"]*)" + iq)
LOG_ATTRS = {"info", "warning", "warn", "error", "debug", "critical", "exception"}
LOG_OWNERS = {"mfaalog", "logger", "utils.mfaalog"}
LOG_FUNCS = {"print", "log", "_log"}


def load(name):
    try:
        return json.load(open(os.path.join(HERE, "tl", name), encoding="utf-8"))
    except FileNotFoundError:
        return {}


# ---- interface.json labels ----
def label_slots(d):
    """Yield (obj, field, source_text) for every user-visible interface string."""
    if isinstance(d.get("title"), str):
        yield d, "title", d["title"]
    for c in d.get("controller", []) + d.get("resource", []):
        yield c, "label", c.get("label", c.get("name", ""))
        if "description" in c:
            yield c, "description", c["description"]
    for t in d.get("task", []):
        yield t, "label", t.get("label", t["name"])
        if "description" in t:
            yield t, "description", t["description"]
    presets = d.get("preset", [])
    for p in presets if isinstance(presets, list) else [presets]:
        yield p, "label", p.get("label", p.get("name", ""))
        if "description" in p:
            yield p, "description", p["description"]
    for key, o in d.get("option", {}).items():
        yield o, "label", o.get("label", key)
        if "description" in o:
            yield o, "description", o["description"]
        for c in o.get("cases", []):
            yield c, "label", c.get("label", c["name"])
            if "description" in c:
                yield c, "description", c["description"]
        for i in o.get("inputs", []):
            yield i, "label", i.get("label", i["name"])
            for f in ("description", "pattern_msg"):
                if f in i:
                    yield i, f, i[f]


# ---- pipeline focus ----
def focus_slots(o):
    """Yield (container, key) for every Chinese string under any "focus" field."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "focus":
                yield from strings_in(o, k)
            else:
                yield from focus_slots(v)
    elif isinstance(o, list):
        for v in o:
            yield from focus_slots(v)


def strings_in(parent, key):
    v = parent[key]
    if isinstance(v, str):
        if CJK.search(v):
            yield parent, key
    elif isinstance(v, dict):
        for k in v:
            yield from strings_in(v, k)
    elif isinstance(v, list):
        for i in range(len(v)):
            yield from strings_in(v, i)


def pipeline_files(app):
    return sorted(glob.glob(os.path.join(app, "resource", "*", "pipeline", "**", "*.json"), recursive=True))


# ---- agent python ----
def owner(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        o = owner(node.value)
        return o and o + "." + node.attr
    return None


def agent_spans(src):
    """(start, end) char offsets of log calls and "focus": values in a Python source."""
    tree = ast.parse(src)
    starts = [0]
    for line in src.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))

    def off(lineno, col):  # col is a utf-8 byte offset
        line = src[starts[lineno - 1]:starts[lineno]]
        return starts[lineno - 1] + len(line.encode("utf-8")[:col].decode("utf-8", "ignore"))

    spans = []
    for n in ast.walk(tree):
        target = None
        if isinstance(n, ast.Call):
            f = n.func
            if (isinstance(f, ast.Name) and f.id in LOG_FUNCS) or \
               (isinstance(f, ast.Attribute) and f.attr in LOG_ATTRS and owner(f.value) in LOG_OWNERS):
                target = n
        elif isinstance(n, ast.Dict):
            for k, v in zip(n.keys, n.values):
                if isinstance(k, ast.Constant) and k.value == "focus":
                    spans.append((off(v.lineno, v.col_offset), off(v.end_lineno, v.end_col_offset)))
        if target is not None:
            spans.append((off(n.lineno, n.col_offset), off(n.end_lineno, n.end_col_offset)))
    # drop spans nested in another span
    spans.sort()
    out = []
    for s, e in spans:
        if out and s < out[-1][1]:
            continue
        out.append((s, e))
    return out


def agent_literals(text):
    for m in LITERAL.finditer(text):
        if CJK.search(m.group(3)):
            yield m


def agent_files(app):
    return sorted(glob.glob(os.path.join(app, "agent", "**", "*.py"), recursive=True))


def safe(zh, en, q):
    """English replacement keeps every placeholder and cannot break the literal."""
    if not en or "\n" in en or q in PLACEHOLDER.sub("", en).replace("\\" + q, ""):
        return False
    if (len(en) - len(en.rstrip("\\"))) % 2:
        return False
    if sorted(PLACEHOLDER.findall(zh)) != sorted(PLACEHOLDER.findall(en)):
        return False
    rest_zh, rest_en = PLACEHOLDER.sub("", zh), PLACEHOLDER.sub("", en)
    return all(rest_zh.count(b) == rest_en.count(b) for b in "{}")


def translate_agent(src, table, collect=None):
    out, last, done, left = [], 0, 0, 0
    for s, e in agent_spans(src):
        seg = src[s:e]

        def sub(m):
            nonlocal done, left
            pre, q, body = m.groups()
            if collect is not None:
                collect.add(body)
            en = table.get(body)
            if en and safe(body, en, q):
                done += 1
            else:
                en = body
                left += 1
            return pre + q + inner(en, q) + q

        def inner(text, q):
            # short Chinese literals nested in f-string placeholders (ternary results, "or" defaults),
            # never dict keys: x.get(键) / x[键]
            iq = "\x27" if q == '"' else '"'

            def one(m):
                lit = m.group(1)
                if collect is not None:
                    collect.add(lit)
                en = table.get(lit)
                return iq + en + iq if en and iq not in en and "{" not in en and "}" not in en else m.group(0)
            return PLACEHOLDER.sub(lambda p: INNER(iq).sub(one, p.group(0)), text)

        out.append(src[last:s])
        out.append(LITERAL.sub(lambda m: sub(m) if CJK.search(m.group(3)) else m.group(0), seg))
        last = e
    out.append(src[last:])
    return "".join(out), done, left


# ---- commands ----
def extract(app):
    labels, focus, agent = load("labels.json"), load("focus.json"), load("agent.json")
    d = json.load(open(os.path.join(app, "interface.orig.json" if os.path.exists(os.path.join(app, "interface.orig.json")) else "interface.json"), encoding="utf-8"))
    todo_l = {s for _, _, s in label_slots(d) if CJK.search(s) and not labels.get(s)}
    todo_f = set()
    for p in pipeline_files(app) + [os.path.join(app, "interface.json")]:
        try:
            j = json.load(open(p, encoding="utf-8"))
        except ValueError:
            continue
        todo_f |= {c[k] for c, k in focus_slots(j) if not focus.get(c[k])}
    seen = set()
    for p in agent_files(app):
        try:
            translate_agent(open(p, encoding="utf-8").read(), {}, seen)
        except SyntaxError:
            pass
    todo_a = {s for s in seen if not agent.get(s)}
    todo = {"labels": sorted(todo_l), "focus": sorted(todo_f), "agent": sorted(todo_a)}
    json.dump(todo, open(os.path.join(HERE, "tl", "todo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in todo.items()})


def apply(app):
    labels, focus, agent = load("labels.json"), load("focus.json"), load("agent.json")
    # interface.json: labels + focus inside pipeline_override
    p = os.path.join(app, "interface.json")
    d = json.load(open(p, encoding="utf-8"))
    miss = 0
    for obj, field, s in list(label_slots(d)):
        if CJK.search(s):
            if labels.get(s):
                obj[field] = labels[s]
            else:
                miss += 1
    for c, k in list(focus_slots(d)):
        c[k] = focus.get(c[k]) or c[k]
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=4)
    print(f"labels: {miss} left in Chinese")
    # pipelines
    done = left = 0
    for p in pipeline_files(app):
        try:
            j = json.load(open(p, encoding="utf-8"))
        except ValueError:
            print("skipped (not plain JSON):", p)
            continue
        changed = False
        for c, k in list(focus_slots(j)):
            if focus.get(c[k]):
                c[k], changed = focus[c[k]], True
                done += 1
            else:
                left += 1
        if changed:
            json.dump(j, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=4)
    print(f"focus: {done} translated, {left} left")
    # agent
    done = left = 0
    for p in agent_files(app):
        src = open(p, encoding="utf-8").read()
        try:
            new, n, m = translate_agent(src, agent)
            compile(new, p, "exec")
        except SyntaxError as e:
            print("skipped (would not compile):", p, e)
            continue
        if new != src:
            open(p, "w", encoding="utf-8").write(new)
            pyc = glob.glob(os.path.join(os.path.dirname(p), "__pycache__", os.path.basename(p)[:-3] + ".*.pyc"))
            for c in pyc:
                os.remove(c)
        done, left = done + n, left + m
    print(f"agent: {done} translated, {left} left")


if __name__ == "__main__":
    {"extract": extract, "apply": apply}[sys.argv[1]](sys.argv[2])
