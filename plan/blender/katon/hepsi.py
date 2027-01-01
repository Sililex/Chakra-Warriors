"""Ayırt edilebilirlik denetimi: her jutsunun bir karesi yan yana. python hepsi.py cikti.png [ref] [id...]
ref: her karenin soluna referansı koyar ve adı yazar (1. denetim: referansa uygunluk); yoksa YAZISIZ (2. denetim: birbirinden ayrılıyor mu)"""
import sys, os, json, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import onizle as O
from PIL import Image, ImageDraw, ImageFont
AN = {'katon_endan': 2, 'gamayu_endan': 3, 'katon_goka_mekkyaku': 3, 'katon_goka_messhitsu': 2, 'katon_enryuheki': 3, 'katon_kaenbu': 3, 'katon_bakufu_ranbu': 4, 'katon_hobaku_en': 2, 'katon_enben': 1, 'katon_enshin_bakuha': 3,
      'katon_suyaki': 1, 'katon_hiuchi_yagura': 2, 'sarutobi_haisekisho': 3, 'katon_haijingakure_no_jutsu': 1, 'katon_tenro': 1, 'katon_goka_tenro': 2, 'katon_onidoro': 1, 'katon_karura': 1, 'katon_hikakure': 2, 'katon_goka_senpu': 1, 'katon_kaen_senpu': 1, 'katon_beni_jigumo': 1, 'katon_kibaku_enjin': 4, 'katon_enshodan': 1, 'katon_enarare': 3, 'katon_housenka': 1}
ar = sys.argv[2:]; ref = 'ref' in ar; ist = [a for a in ar if a != 'ref']; C = O.Cizer(); V = json.load(open(O.K + '/godot/data/katon_alev.json', encoding='utf8')); g = []
for m in range(1, 11):
    try: mod = importlib.import_module('sahne%d' % m)
    except ImportError: continue
    for k, f in vars(mod).items():
        if not k.startswith('s_') or (ist and k[2:] not in ist) or f.__module__ != mod.__name__: continue
        d = f(); a = d['anlar'][AN.get(k[2:], 2)]; t, km = a if isinstance(a, tuple) else (a, None); r = None
        if d.get('kaynak'): r = Image.open(os.path.join(O.K, d['kaynak'])).convert('RGB')
        g.append((d['ad'], C.kare(k[2:], V[k[2:]], d['sahne'], t, km, d.get('hedef')), r))
w, h = (400, 225); hu = w * (2 if ref else 1); st = 2 if ref and len(g) < 5 else (3 if ref else 6); P = Image.new('RGB', (hu * st, h * ((len(g) + st - 1) // st)), (20, 18, 17)); d = ImageDraw.Draw(P); F = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 17)
for i, (ad, b, r) in enumerate(g):
    x, y = i % st * hu, i // st * h
    if ref:
        if r: r.thumbnail((w, h)); P.paste(r, (x + (w - r.width) // 2, y + (h - r.height) // 2))
        d.text((x + 5, y + 3), ad.replace('Katon: ', ''), font=F, fill=(120, 255, 120), stroke_width=2, stroke_fill=(0, 0, 0)); x += w
    P.paste(b.resize((w, h), Image.LANCZOS), (x, y))
if not ref:                                                                                                      # yalnız üstte tek satır etiket; karelerde yazı yok
    Q = Image.new('RGB', (P.width, P.height + 44), (20, 18, 17)); Q.paste(P, (0, 44)); ImageDraw.Draw(Q).text((10, 8), 'KATON  %d teknik  -  BLENDER, oyunda denenmedi (onaylı Gōkakyū sayfada yok)' % len(g), font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 22), fill=(255, 170, 60)); P = Q
P.save(sys.argv[1]); print(len(g))
