"""Çeviri denetimi: tests/lang_audit.gd'nin döktüğü ekran yazılarından Türkçe kalanları ayıklar.
Kullanım: py tools/i18n_audit.py _tmp/i18n/audit_*.jsonl
Türkçe sayılır: Türkçe harf içeren ya da yalnız Türkçe kaynakta geçen (hiçbir çeviride geçmeyen) bir sözcük içeren yazı."""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
en = json.load(open(os.path.join(ROOT, 'godot', 'data', 'i18n', 'en.json'), encoding='utf-8'))
tok = re.compile(r"[A-Za-zçğıöşüÇĞİÖŞÜâîûōūĀŌŪ']{2,}")
en_words = set()
for v in en.values():
    en_words.update(w.lower() for w in tok.findall(v))
tr_words = {}
for k in en:
    for w in tok.findall(k):
        lw = w.lower()
        if lw not in en_words:
            tr_words[lw] = tr_words.get(lw, 0) + 1
tr_chars = re.compile('[çğıöşüÇĞİÖŞÜ]')
# Türkçe olmadığı oyun verisinden bilinen adlar; yalnız ad düşülür, cümlenin gerisi yine denetlenir.
#  - kişi adları: clan_world.gd ad listeleri (tam sözcük, büyük harfle)
#  - teknik adları: jutsu.json'da olup çeviri tablosunda karşılığı olmayan (yani romaji) adlar
#  - yazının TAMAMI bu ise: tuş adı, Yılan el mührü (Mi), romaji menü bölümü, dil seçicide dilin kendi adı
src = open(os.path.join(ROOT, 'godot', 'scripts', 'core', 'clan_world.gd'), encoding='utf-8').read()
people = set()
for blk in re.findall(r'^const GIVEN_[MF]\b[^\n=]*=\s*\[(.*?)\]', src, re.S | re.M):
    people.update(re.findall(r'"([A-Z][a-zōūā]+)"', blk))
jutsu = json.load(open(os.path.join(ROOT, 'godot', 'data', 'jutsu.json'), encoding='utf-8'))
jutsu = jutsu.values() if isinstance(jutsu, dict) else jutsu
tech = sorted({j['name'] for j in jutsu if isinstance(j, dict) and j.get('name') and j['name'] not in en}, key=len, reverse=True)
WHOLE = {'Alt', 'Mi', 'Hiden', 'Türkçe'}
bad = {}
total = 0
files = []
for a in sys.argv[1:]:
    files += glob.glob(a)
for f in files:
    for line in open(f, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        try:
            kind, text = json.loads(line)
        except Exception:
            continue
        total += 1
        text = re.sub(r'\[/?[a-z_]+(=[^\]]*)?\]', '', text)
        if text.strip() in WHOLE:
            continue
        rest = text
        for n in tech:
            if n in rest:
                rest = rest.replace(n, ' ')
        hits = [w for w in tok.findall(rest) if w.lower() in tr_words and w not in people]
        if tr_chars.search(rest) or hits:
            bad.setdefault(text, set()).add(os.path.basename(f))
print('toplam yazı %d, Türkçe kalan %d' % (total, len(bad)))
for t in sorted(bad):
    print('  [%s] %s' % (','.join(sorted(x.replace('audit_', '').replace('.jsonl', '') for x in bad[t])), t.replace('\n', ' ⏎ ')[:300]))
