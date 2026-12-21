"""Minimal S-expression reader/writer for KiCad files (no external deps)."""
import re
_tok = re.compile(r'\s*(?:(\()|(\))|("(?:[^"\\]|\\.)*")|([^\s()"]+))')

class Sym(str):
    """Unquoted atom."""

def parse(text):
    stack, cur = [], []
    pos = 0
    n = len(text)
    while pos < n:
        m = _tok.match(text, pos)
        if not m:
            if text[pos:].strip() == "":
                break
            raise ValueError("parse error at %d" % pos)
        pos = m.end()
        o, c, s, a = m.groups()
        if o:
            stack.append(cur); cur = []
        elif c:
            done = cur; cur = stack.pop(); cur.append(done)
        elif s is not None:
            cur.append(s[1:-1].replace('\\"', '"').replace('\\\\', '\\'))
        elif a is not None:
            cur.append(Sym(a))
    return cur[0] if len(cur) == 1 else cur

def dump(e, ind=0):
    if isinstance(e, list):
        if not e:
            return "()"
        simple = all(not isinstance(x, list) for x in e)
        if simple or len(e) <= 3 and all(not isinstance(x, list) or len(x) < 4 for x in e) and len(str(e)) < 80:
            return "(" + " ".join(dump(x) for x in e) + ")"
        head = []
        rest = []
        for i, x in enumerate(e):
            if isinstance(x, list):
                rest = e[i:]; break
            head.append(x)
        s = "(" + " ".join(dump(x) for x in head)
        for x in rest:
            s += "\n" + "  " * (ind + 1) + dump(x, ind + 1)
        return s + ")"
    if isinstance(e, Sym):
        return str(e)
    if isinstance(e, bool):
        return "yes" if e else "no"
    if isinstance(e, (int, float)):
        v = round(float(e), 4)
        return str(int(v)) if v == int(v) else repr(v)
    return '"' + str(e).replace('\\', '\\\\').replace('"', '\\"') + '"'

def find(e, key):
    return [x for x in e if isinstance(x, list) and x and x[0] == key]

def find1(e, key):
    r = find(e, key)
    return r[0] if r else None
