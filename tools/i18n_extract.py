"""Çeviri kataloğu: oyun betiklerindeki ekranda görünen Türkçe yazıları çıkarır, çevirisi olmayanları listeler.

Kullanım: py tools/i18n_extract.py [klasör/dosya ...]   (varsayılan: godot/scripts)
        py tools/i18n_extract.py --denetle   -> TESLİM KAPISI: yalnız Türkçe görünen eksikler, dosya:satır ile;
           eksik varsa 1 döner. (--adlar: ad tablosu diye geçilenleri de döker.) Çevrilmeyen romaji adlar ve oyuncuya görünmeyen iç yazılar tools/i18n_ic_yazilar.json'da GEREKÇESİYLE durur; toplu kabul yoktur:
        py tools/i18n_extract.py --ic "yazı" "gerekçe"   -> tek yazıyı gerekçesiyle ekler
Çıktı: _tmp/i18n_eksik.json  -> {"Türkçe yazı": ""}  (çevrilip godot/data/i18n/en.json'a eklenir)
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN = os.path.join(ROOT, "godot", "data", "i18n", "en.json")
STR = re.compile(r'"((?:[^"\\\n]|\\.)*)"')
TR = re.compile(r"[çğıöşüÇĞİÖŞÜ]")
# doğrudan çeviriye / düğmeye verilen yazı: önceki satırdan taşan çok satırlı metin tırnak eşleşmesini bozsa da yakalanır
DIREK = re.compile(r'(?:\bt\(|"(?:label|tip)": ?|Hud\.msg\(|Hud\.banner\()"((?:[^"\\\n]|\\.)*)"')
WORD = re.compile(r"[A-Za-zçğıöşüÇĞİÖŞÜ]{2,}")
CODE = re.compile(r"shader_type|[A-Za-z_]+\.[A-Za-z_]+\(|^[)\],]|\bif\b.*\belse\b")
SKIP = re.compile(r"^(res|user)://|^[a-z0-9_./:-]*$|^#|^[A-Z0-9_]+$|^%[^ ]*$")


def visible(s: str, line: str) -> bool:
    if SKIP.search(s) or not WORD.search(s) or CODE.search(s):
        return False
    if TR.search(s):
        return True
    # Türkçe karakteri olmayan yazılar: büyük harfle ya da boşluklu, kod çağrısının içinde değil
    if re.search(r'(get_node|has_method|call|emit|connect|Sfx\.|music\(|load\(|preload\(|\.get\(|has\(|meta|group|is_action)\s*\(?[^"]*"' + re.escape(s), line):
        return False
    return bool(re.match(r"^[A-ZÇĞİÖŞÜ]", s)) or " " in s


IC = os.path.join(ROOT, "tools", "i18n_ic_yazilar.json")
DBG = re.compile(r"\b(print|prints|printt|printerr|print_rich|push_warning|push_error|assert)\(")
TOK = re.compile(r"[A-Za-zçğıöşüÇĞİÖŞÜâîû]{3,}")


# ekrana yazmayan çağrılar: içindeki ad yazı sayılmaz
CODE_CALL = re.compile(r'\b(LazyFx\.g|get_environment|has_environment|is_class|get_node|get_node_or_null|boot_log|find_child|find_bone)\(\s*"[^"]*"|\.name = "[^"]*"')


UI = re.compile(r"(label|button|btn|chip|banner|dialog|msg|say|note|toast|float_text|popup_text|section|title|head|row|card|tab|carousel|swatches|_news|_end|headline|log_event|opt\w*)(\.call)?\(|\"(label|name|desc|title|t)\"|\.text\s*=|tooltip")
ROMA = re.compile(r"^(?:(?:ky|gy|shy?|chy?|ts|ny|hy|by|py|my|ry|kky?|ssh?|tts?|tch|ppy?|[kgsztdnhbpmyrwjf])?[aiueoāīūēō]|n(?![aiueoāīūēō])|m(?=[bp]))+$", re.I)


# renk kodu ("FFD884") ve gölgelendirici satırı: ekrana yazı olarak çıkmaz
CODE_STR = re.compile(r"^[0-9A-F]{6}(?:[0-9A-F]{2})?$|\b(?:uniform|varying|vec[234]|float|void|smoothstep)\b[^\n]*[;(=]|\b(?:ALBEDO|VERTEX|NORMAL|EMISSION|ALPHA)\b[^\n]*=")


def romaji_name(s: str, code: str) -> bool:
    """Ad tablosundaki Japonca ad (ekrana yazan satırda ya da BÜYÜK harfliyse sayılmaz: "YARA" da hece kuralına uyar)."""
    ws = re.findall(r"[^\W\d_]+", s)
    return bool(ws) and s != s.upper() and not UI.search(code) and all(ROMA.match(w) for w in ws)


def low(s: str) -> str:
    return s.replace("İ", "i").replace("I", "i").lower().replace("ı", "i")


def strip_comment(line: str) -> str:
    """Tırnak dışındaki # ve sonrası atılır (yorumdaki kullanıcı alıntıları yazı sayılmasın)."""
    q, i = False, 0
    while i < len(line):
        c = line[i]
        if q and c == "\\":
            i += 2
            continue
        if c == '"':
            q = not q
        elif c == "#" and not q:
            return line[:i]
        i += 1
    return line


def scan() -> dict:
    have = json.load(open(EN, encoding="utf-8"))
    known = {k.strip() for k in have} | set(json.load(open(IC, encoding="utf-8")))
    en_w = {w.lower() for v in have.values() for w in TOK.findall(v)}
    tr_w = {w.lower() for k in have for w in TOK.findall(k)} - en_w
    known_low = {low(k) for k in known}   # oyun BÜYÜK / küçük harf farkını kendisi eşler
    out = {}
    for d, _, fs in os.walk(os.path.join(ROOT, "godot", "scripts")):
        for f in sorted(fs):
            if not f.endswith(".gd") or f == "lang.gd":   # eşleştiricinin kendi düzenli ifadeleri
                continue
            for n, line in enumerate(open(os.path.join(d, f), encoding="utf-8"), 1):
                code = strip_comment(line)
                if DBG.search(code) or code.lstrip().startswith("//"):
                    continue
                for m in STR.finditer(CODE_CALL.sub('', code)):
                    s = m.group(1).replace("\\n", "\n").replace("\\t", "\t").replace('\\"', '"').replace("\\'", "'").strip()
                    if not s or s in known or low(s) in known_low or CODE_STR.search(s):
                        continue
                    if romaji_name(s, code) and not re.search(r"[çğışöüİĞŞÇÖÜ]", s):
                        if "--adlar" in sys.argv:
                            print("  ad  %s:%d  %s" % (f, n, s))
                        continue
                    # Türkçe harfsiz yazı ("TAMAMLANANLAR"): İngilizcede geçmeyen sözcük taşıyorsa
                    if (s[0].isupper() or " " in s) and not re.search(r"[/_{}]|::|^[A-Z][a-z]+([A-Z][a-z]*)+$", s) \
                            and any(w.lower() not in en_w for w in TOK.findall(s)):
                        out.setdefault(s, "%s:%d" % (f, n))
                        continue
                    if SKIP.search(s) or not WORD.search(s):
                        continue
                    if re.search(r"[çğışİĞŞ]", s) or any(w.lower() in tr_w for w in TOK.findall(s)) and (" " in s or s[0].isupper()):
                        out.setdefault(s, "%s:%d" % (f, n))
    return out


def check() -> int:
    out = scan()
    for s, w in out.items():
        print("  %s  %r" % (w, s[:200]))
    print("çeviri denetimi: " + ("TEMİZ" if not out else "%d çevrilmemiş yazı" % len(out)))
    return 1 if out else 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if "--denetle" in sys.argv:
        sys.exit(check())
    if "--ic" in sys.argv:
        i = sys.argv.index("--ic")
        if len(sys.argv) != i + 3 or len(sys.argv[i + 2].strip()) < 5:
            sys.exit('kullanım: --ic "yazı" "gerekçe"')
        ic = json.load(open(IC, encoding="utf-8"))
        ic[sys.argv[i + 1]] = sys.argv[i + 2]
        with open(IC, "w", encoding="utf-8") as fo:
            fo.write("{\n" + ",\n".join(json.dumps(k, ensure_ascii=False) + ": " + json.dumps(ic[k], ensure_ascii=False) for k in sorted(ic)) + "\n}\n")
        return
    targets = sys.argv[1:] or [os.path.join(ROOT, "godot", "scripts")]
    have = json.load(open(EN, encoding="utf-8")) if os.path.exists(EN) else {}
    found = {}
    for t in targets:
        files = [t] if t.endswith(".gd") else [os.path.join(d, f) for d, _, fs in os.walk(t) for f in fs if f.endswith(".gd")]
        for f in files:
            for line in open(f, encoding="utf-8"):
                code = line.split("##")[0]
                if code.lstrip().startswith("#"):
                    continue
                for m in [*STR.finditer(code), *DIREK.finditer(code)]:
                    s = m.group(1).encode().decode("unicode_escape").encode("latin-1").decode("utf-8") if "\\" in m.group(1) else m.group(1)
                    if visible(s, code) and s not in have:
                        found[s] = ""
    os.makedirs(os.path.join(ROOT, "_tmp"), exist_ok=True)
    out = os.path.join(ROOT, "_tmp", "i18n_eksik.json")
    json.dump(found, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    # parçalar (çeviri için): _tmp/i18n_kod_NN.json
    for f in os.listdir(os.path.join(ROOT, "_tmp")):
        if f.startswith("i18n_kod_"):
            os.remove(os.path.join(ROOT, "_tmp", f))
    items = list(found.items())
    for i in range(0, len(items), 150):
        json.dump(dict(items[i:i + 150]), open(os.path.join(ROOT, "_tmp", "i18n_kod_%02d.json" % (i // 150)), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(found)} çevrilmemiş yazı -> {out}  (katalogda {len(have)})")


if __name__ == "__main__":
    main()
