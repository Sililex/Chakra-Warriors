"""Oyundaki prosedürel silah kurucularını (GDScript static func) Python'a çevirir; gdshim ile çalıştırılır.
Yalnız model kurma kodu içindir (MB çağrıları, matematik, döngüler). Bağımlılıklar (aynı dosyadaki _yardımcı, preload edilmiş başka
dosyanın işlevi, sabitler) özyinelemeli çevrilir."""
import os
import re

ROOT = r"D:\Naruto 3D Game\godot"
_files = {}


def res_path(res):
    return os.path.join(ROOT, res.replace("res://", "").replace("/", os.sep))


class GDFile:
    def __init__(self, path):
        self.path = path
        self.stem = re.sub(r"\W", "_", os.path.splitext(os.path.basename(path))[0])
        src = open(path, encoding="utf-8").read().replace("\r\n", "\n")
        self.lines = src.split("\n")
        self.funcs = {}       # ad -> (başlık satırı no, gövde satırları)
        self.consts = {}      # ad -> ifade metni
        self.alias = {}       # ad -> başka dosya yolu
        self.svars = {}       # static var ad -> ilk değer
        self.classes = set()
        self._parse(self.lines, "")

    def _parse(self, lines, prefix):
        i = 0; n = len(lines)
        self_lines = lines
        while i < n:
            ln = self_lines[i]
            mc = re.match(r"^class\s+(\w+)", ln)
            if mc:
                sub = []; j = i + 1
                while j < n and (self_lines[j].startswith("\t") or self_lines[j].strip() == ""):
                    sub.append(self_lines[j][1:] if self_lines[j].startswith("\t") else ""); j += 1
                self.classes.add(prefix + mc.group(1))
                self._parse(sub, prefix + mc.group(1) + ".")
                i = j; continue
            ms = re.match(r"^static\s+var\s+(\w+)\s*(:\s*[\w\[\]]+)?\s*(:?=\s*(.*))?$", ln)
            if ms:
                self.svars[prefix + ms.group(1)] = (ms.group(4) or "None").strip()
            m = re.match(r"^(static\s+)?func\s+(\w+)\s*\((.*)", ln)
            if m:
                name = prefix + m.group(2)
                head = ln
                while not re.search(r"\)\s*(->\s*[\w\[\]]+\s*)?:\s*(#.*)?$", head) and i + 1 < n:
                    i += 1; head += " " + self_lines[i].strip()
                body = []
                j = i + 1
                while j < n and (self_lines[j].startswith("\t") or self_lines[j].strip() == "" or self_lines[j].startswith("    ")):
                    body.append(self_lines[j]); j += 1
                self.funcs[name] = (head, body)
                i = j; continue
            m = re.match(r"^const\s+(\w+)\s*(:\s*[\w\[\]]+)?\s*:?=\s*(.*)$", ln)
            if m:
                name, expr = prefix + m.group(1), m.group(3)
                pm = re.match(r'(pre)?load\("([^"]+\.gd)"\)', expr.strip())
                if pm:
                    self.alias[name] = res_path(pm.group(2))
                elif '"""' in expr:
                    pass
                else:
                    # çok satırlı dizi / sözlük
                    while expr.count("[") > expr.count("]") or expr.count("(") > expr.count(")") or expr.count("{") > expr.count("}"):
                        i += 1; expr += " " + self_lines[i].strip()
                    self.consts[name] = expr
            if '"""' in ln and ln.count('"""') == 1:      # çok satırlı metin (gölgelendirici) atla
                i += 1
                while i < n and '"""' not in self_lines[i]:
                    i += 1
            i += 1


def gdfile(path):
    path = os.path.normpath(path)
    if path not in _files:
        _files[path] = GDFile(path)
    return _files[path]


CM = os.path.join(ROOT, "scripts", "actors", "character_model.gd")
KNOWN_ALIASES = {}
for _d, _ds, _fs in os.walk(os.path.join(ROOT, "scripts")):
    for _f in _fs:
        if _f.endswith(".gd"):
            _p = os.path.join(_d, _f)
            with open(_p, encoding="utf-8") as _h:
                for _ln in _h.read(3000).split("\n")[:15]:
                    _m = re.match(r"^class_name\s+(\w+)", _ln)
                    if _m:
                        KNOWN_ALIASES[_m.group(1)] = _p
for _k in ("MB", "LazyFx"):
    KNOWN_ALIASES.pop(_k, None)
LAZY = dict(re.findall(r'"(\w+)":\s*"(res://[^"]+\.gd)"', open(os.path.join(ROOT, "scripts", "core", "lazy_fx.gd"), encoding="utf-8").read()))


def strip_comment(ln):
    out = []; q = None; i = 0
    while i < len(ln):
        c = ln[i]
        if q:
            out.append(c)
            if c == "\\" and i + 1 < len(ln):
                out.append(ln[i + 1]); i += 2; continue
            if c == q:
                q = None
        else:
            if c in "\"'":
                q = c
            elif c == "#":
                break
            out.append(c)
        i += 1
    return "".join(out).rstrip()


def _types_out(params):
    # "b: MB, id := \"x\", r: float = 1.0" -> "b, id=\"x\", r=1.0"
    parts = []; depth = 0; cur = ""
    for c in params:
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if c == "," and depth == 0:
            parts.append(cur); cur = ""
        else:
            cur += c
    if cur.strip():
        parts.append(cur)
    out = []
    for p in parts:
        p = p.strip()
        m = re.match(r"(\w+)\s*(:\s*[\w\[\]]*)?\s*(:?=\s*(.*))?$", p)
        if not m:
            out.append(p); continue
        nm = m.group(1); dv = m.group(4)
        out.append(nm + ("=" + dv if dv is not None else ""))
    return ", ".join(out)


def _arm_split(s):
    depth = 0; q = None
    for i, c in enumerate(s):
        if q:
            if c == q:
                q = None
            continue
        if c in "\"'":
            q = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == ":" and depth == 0:
            return s[:i].strip(), s[i + 1:].strip()
    return None


def _split_semi(s):
    out = []; cur = ""; depth = 0; q = None
    for c in s:
        if q:
            cur += c
            if c == q:
                q = None
            continue
        if c in "\"'":
            q = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if c == ";" and depth == 0:
            if cur.strip():
                out.append(cur.strip())
            cur = ""; continue
        cur += c
    if cur.strip():
        out.append(cur.strip())
    return out


class Translator:
    def __init__(self):
        self.done = {}       # (path, name) -> python ad
        self.code = []
        self.const_done = set()
        self.sv_done = set()
        self.used_sv = set()

    def pyname(self, f, name):
        return "F_%s__%s" % (f.stem, name.replace(".", "_"))

    def cname(self, f, name):
        return "C_%s__%s" % (f.stem, name.replace(".", "_"))

    def sname(self, f, name):
        key = (f.path, name)
        nm = "S_%s__%s" % (f.stem, name.replace(".", "_"))
        if key not in self.sv_done:
            self.sv_done.add(key)
            self.code.insert(0, "%s = %s" % (nm, self.expr(f, f.svars[name], set())))
        self.used_sv.add(nm)
        return nm

    def need_const(self, f, name):
        key = (f.path, name)
        if key in self.const_done:
            return self.cname(f, name)
        self.const_done.add(key)
        expr = self.expr(f, f.consts[name], set())
        self.code.append("%s = %s" % (self.cname(f, name), expr))
        return self.cname(f, name)

    def need_func(self, f, name):
        key = (f.path, name)
        if key in self.done:
            return self.done[key]
        py = self.pyname(f, name)
        self.done[key] = py
        head, body = f.funcs[name]
        prev_cls = getattr(self, "cur_cls", "")
        self.cur_cls = name.rsplit(".", 1)[0] + "." if "." in name else ""
        m = re.match(r"^(static\s+)?func\s+\w+\s*\((.*)\)\s*(->\s*[\w\[\]]+\s*)?:", head)
        params = _types_out(m.group(2))
        params = re.sub(r"\bCallable\(\)", "None", params)
        params = re.sub(r"\btrue\b", "True", re.sub(r"\bfalse\b", "False", re.sub(r"\bnull\b", "None", params)))
        params = re.sub(r"=\s*(Vector3|Vector2|Basis|Transform3D|Color)\.(\w+)", r"=\1.\2", params)
        locs = set(re.findall(r"(\w+)\s*(?::|=|,|$)", params))
        out = ["def %s(%s):" % (py, params)]
        saved = self.used_sv; self.used_sv = set()
        blk = self.block(f, body, locs)
        if self.used_sv:
            out.append("    global " + ", ".join(sorted(self.used_sv)))
        self.used_sv = saved | self.used_sv
        out += blk
        if len(out) == 1:
            out.append("    pass")
        self.code.append("\n".join(out))
        self.cur_cls = prev_cls
        return py

    def block(self, f, body, locs):
        res = []
        lines = []
        for ln in body:
            s = strip_comment(ln)
            if not s.strip():
                continue
            ind = len(s) - len(s.lstrip("\t"))
            if ind == 0:
                sp = len(s) - len(s.lstrip(" "))
                ind = sp // 4
            for part in _split_semi(s.strip()):
                lines.append([ind, part])
        # satır birleştirme: açık parantez
        merged = []
        for ind, s in lines:
            if merged and (merged[-1][1].count("(") > merged[-1][1].count(")") or merged[-1][1].count("[") > merged[-1][1].count("]")
                           or merged[-1][1].count("{") > merged[-1][1].count("}") or merged[-1][1].endswith("\\")):
                merged[-1][1] = merged[-1][1].rstrip("\\") + " " + s
            else:
                merged.append([ind, s])
        match_stack = []    # (girinti, değişken, ilk_kol)
        k = 0
        mid = 0
        while k < len(merged):
            ind, s = merged[k]
            while match_stack and ind <= match_stack[-1][0]:
                match_stack.pop()
            inline = None
            if match_stack and ind == match_stack[-1][0] + 1 and not s.endswith(":"):
                cut = _arm_split(s)
                if cut:
                    s, inline = cut[0] + ":", cut[1]
            if match_stack and ind == match_stack[-1][0] + 1 and s.endswith(":"):
                mv = match_stack[-1][1]
                pat = s[:-1].strip()
                kw = "if" if match_stack[-1][2] else "elif"
                match_stack[-1][2] = False
                mi = match_stack[-1][0] - sum(1 for _ in match_stack[:-1])
                if pat == "_":
                    res.append("    " * max(1, mi) + "else:")
                else:
                    res.append("    " * max(1, mi) + "%s %s in (%s,):" % (kw, mv, self.expr(f, pat, locs)))
                if inline is not None:
                    res.append("    " * (max(1, mi) + 1) + self.stmt(f, inline, locs))
                k += 1; continue
            m = re.match(r"^match\s+(.*):$", s)
            if m:
                mid += 1
                mv = "_m%d" % mid
                res.append("    " * max(1, ind - len(match_stack)) + "%s = %s" % (mv, self.expr(f, m.group(1), locs)))
                match_stack.append([ind, mv, True])
                k += 1; continue
            dind = max(1, ind - len(match_stack))   # match kolları bir girinti yer
            lm = re.match(r"^(.*)\bfunc\s*\(([^)]*)\)\s*(->\s*\w+\s*)?:$", s)
            if lm:      # çok satırlı lambda: gövdeyi iç işlev yap
                j = k + 1
                sub = []
                while j < len(merged) and merged[j][0] > ind:
                    sub.append(merged[j]); j += 1
                self.lam = getattr(self, "lam", 0) + 1
                ln_ = "_lam%d" % self.lam
                args = _types_out(lm.group(2))
                inner_locs = set(locs) | set(re.findall(r"(\w+)\s*(?::|=|,|$)", args))
                res.append("    " * dind + "def %s(%s):" % (ln_, args))
                body_txt = ["\t" * (si - ind + dind + 1) + ss for si, ss in sub]
                res += self.block(f, body_txt, inner_locs) if sub else ["    " * (dind + 1) + "pass"]
                res.append("    " * dind + self.stmt(f, lm.group(1) + ln_, locs))
                k = j; continue
            res.append("    " * dind + self.stmt(f, s, locs))
            k += 1
        # match kollarının gövdesi: Python'da kol "if" satırıyla aynı girintide, gövde +1 -> GDScript ile aynı yapı
        return res

    def stmt(self, f, s, locs):
        m = re.match(r"^var\s+(\w+)\s*(:\s*[\w\[\]]+)?\s*(:?=\s*(.*))?$", s)
        if m:
            locs.add(m.group(1))
            return "%s = %s" % (m.group(1), self.expr(f, m.group(4), locs) if m.group(4) is not None else "None")
        m = re.match(r"^const\s+(\w+)\s*(:\s*[\w\[\]]+)?\s*:?=\s*(.*)$", s)
        if m:
            locs.add(m.group(1))
            return "%s = %s" % (m.group(1), self.expr(f, m.group(3), locs))
        m = re.match(r"^for\s+(\w+)(\s*:\s*\w+)?\s+in\s+(.*):$", s)
        if m:
            locs.add(m.group(1))
            return "for %s in G_it(%s):" % (m.group(1), self.expr(f, m.group(3), locs))
        m = re.match(r"^(if|elif|while)\s+(.*):$", s)
        if m:
            return "%s %s:" % (m.group(1), self.expr(f, m.group(2), locs))
        if s == "else:":
            return s
        if s in ("pass", "return", "continue", "break"):
            return s
        m = re.match(r"^return\s+(.*)$", s)
        if m:
            return "return " + self.expr(f, m.group(1), locs)
        # tek satırlık if: "if x: y"
        m = re.match(r"^(if|elif)\s+(.*?):\s+(\S.*)$", s)
        if m and not s.endswith(":"):
            return "%s %s: %s" % (m.group(1), self.expr(f, m.group(2), locs), self.stmt(f, m.group(3), locs))
        m = re.match(r"^(\w+(?:\[[^\]]+\])?(?:\.\w+)*)\s*([+\-*/]?=)\s*(.*)$", s)
        if m and not s.startswith("return"):
            lhs = self.expr(f, m.group(1), locs)
            return "%s %s %s" % (lhs, m.group(2), self.expr(f, m.group(3), locs))
        return self.expr(f, s, locs)

    def expr(self, f, e, locs):
        if e is None:
            return "None"
        e = e.strip()
        # satır içi lambda
        e = re.sub(r"\bfunc\s*\(([^)]*)\)\s*(->\s*\w+\s*)?:\s*return\s+", lambda m: "lambda %s: " % _types_out(m.group(1)), e)
        e = re.sub(r"\s+as\s+[A-Z]\w*(\[\w+\])?", "", e)
        e = re.sub(r"\btrue\b", "True", e); e = re.sub(r"\bfalse\b", "False", e); e = re.sub(r"\bnull\b", "None", e)
        e = e.replace("&&", " and ").replace("||", " or ")
        e = re.sub(r"!(?!=)", " not ", e)
        e = re.sub(r"\bPacked\w+Array\(", "GArr(", e)
        e = re.sub(r"\bArray\(", "GArr(", e)
        e = re.sub(r"\.append_array\(", ".extend(", e)
        e = re.sub(r"\bCallable\(\)", "None", e)
        e = re.sub(r"\.call\(", "(", e)
        e = re.sub(r"\bis\s+(Array|Packed\w+Array)\b", "is_a list", e)
        e = re.sub(r"\bis\s+(Vector2|Vector3|Color|Basis|Transform3D|Dictionary)\b", r"is_a \1", e)
        e = re.sub(r"\bis\s+(float|int)\b", "is_a (float, int)", e)
        e = re.sub(r"\bis\s+String\b", "is_a str", e)
        e = re.sub(r"(\w+(?:\[[^\]]*\])?)\s+is_a\s+(\([^)]*\)|\w+)", r"isinstance(\1, \2)", e)
        e = re.sub(r"\b(id|wid|kind|name)\.length\(\)", r"len(\1)", e)
        e = re.sub(r"\b(id|wid|kind|name)\.substr\(([^,()]+)\)", r"\1[\2:]", e)
        e = re.sub(r"\b(id|wid|kind|name)\.substr\(([^,()]+),\s*([^()]+)\)", r"\1[\2:(\2)+(\3)]", e)
        e = e.replace(".begins_with(", ".startswith(").replace(".ends_with(", ".endswith(")
        e = re.sub(r"\.is_valid\(\)", " is not None", e)
        e = re.sub(r"\bis_instance_valid\(", "bool(", e)
        # liste sabitleri -> GArr
        e = self._wrap_lists(e)
        # başka dosya / takma ad çağrıları: Alias.func( , load("...gd").func(
        def rep_load(m):
            g = gdfile(res_path(m.group(1)))
            return self.need_func(g, m.group(2)) + "("
        e = re.sub(r'(?:pre)?load\("([^"]+\.gd)"\)\.(\w+)\(', rep_load, e)

        def rep_lazy(m):
            nm, fn = m.group(1), m.group(2)
            if nm in ("Props",) or nm not in LAZY:
                return m.group(0)
            return self.need_func(gdfile(res_path(LAZY[nm])), fn) + "("
        e = re.sub(r'LazyFx\.g\("(\w+)"\)\.(\w+)\(', rep_lazy, e)

        def rep_alias(m):
            al, fn = m.group(1), m.group(2)
            if al in f.classes:
                if (al + "." + fn) in f.funcs:
                    return self.need_func(f, al + "." + fn) + ("(" if m.group(3) else "")
                if (al + "." + fn) in f.consts:
                    return self.need_const(f, al + "." + fn)
                return m.group(0)
            path = f.alias.get(al) or KNOWN_ALIASES.get(al)
            if path is None:
                return m.group(0)
            g = gdfile(path)
            if fn in g.funcs:
                return self.need_func(g, fn) + ("(" if m.group(3) else "")
            if fn in g.consts:
                return self.need_const(g, fn)
            return m.group(0)
        e = re.sub(r"\b([A-Z]\w*)\.(\w+)(\()?", rep_alias, e)

        # aynı dosyadaki işlev ve sabitler
        def rep_name(m):
            pre = m.s[max(0, m.start() - 1):m.start()]
            nm = m.group(1)
            if pre == "." or nm in locs:
                return m.group(0)
            if nm in f.funcs and m.group(2):
                return self.need_func(f, nm) + "("
            if nm in f.consts and not m.group(2):
                return self.need_const(f, nm)
            if nm in f.svars and not m.group(2):
                return self.sname(f, nm)
            cls = getattr(self, "cur_cls", "")
            if cls and (cls + nm) in f.funcs and m.group(2):
                return self.need_func(f, cls + nm) + "("
            if cls and (cls + nm) in f.consts and not m.group(2):
                return self.need_const(f, cls + nm)
            return m.group(0)
        e = self._sub_outside_strings(r"\b([A-Za-z_]\w*)\b(\()?", rep_name, e)
        return e

    @staticmethod
    def _sub_outside_strings(pat, fn, e):
        parts = re.split(r'("(?:[^"\\]|\\.)*")', e)
        for i in range(0, len(parts), 2):
            sub = parts[i]
            parts[i] = re.sub(pat, lambda m: fn(_M(m, sub)), sub)
        return "".join(parts)

    @staticmethod
    def _wrap_lists(e):
        out = []; i = 0
        stack = []
        while i < len(e):
            c = e[i]
            if c == '"':
                j = i + 1
                while j < len(e) and e[j] != '"':
                    j += 2 if e[j] == "\\" else 1
                out.append(e[i:j + 1]); i = j + 1; continue
            if c == "{":
                stack.append("{")
                out.append("GDict({")
                i += 1; continue
            if c == "}":
                if stack and stack[-1] == "{":
                    stack.pop()
                out.append("})")
                i += 1; continue
            if c == "[":
                prev = "".join(out).rstrip()
                is_index = prev and (prev[-1].isalnum() or prev[-1] in ")]_")
                stack.append(is_index)
                out.append("[" if is_index else "GArr([")
            elif c == "]":
                is_index = stack.pop() if stack and stack[-1] != "{" else True
                out.append("]" if is_index else "])")
            else:
                out.append(c)
            i += 1
        return "".join(out)


class _M:
    """re.Match sarmalayıcı: rep_name içinde önceki karaktere bakabilmek için alt metni taşır."""
    def __init__(self, m, s):
        self.m = m; self.s = s
    def group(self, i): return self.m.group(i)
    def start(self): return self.m.start()


def translate(entries):
    """entries: [(dosya yolu, işlev adı)] -> (python kodu, [python adları])"""
    T = Translator()
    names = []
    for path, fn in entries:
        names.append(T.need_func(gdfile(path), fn))
    return "from gdshim import *\n\n" + "\n\n\n".join(T.code) + "\n", names
