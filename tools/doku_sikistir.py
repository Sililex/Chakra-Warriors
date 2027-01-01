"""Sıkıştırılmadan (compress/mode=0) içe alınan 3B model dokularını ekran kartı biçimine çevirir (BC7, yüksek kalite).
Kullanım: python tools/doku_sikistir.py [--yaz]   sonra başsız içe alma. 2026-12-25: Intel'li bilgisayarlarda bellek dolup oyun
kapanıyordu; silahlar 1,1 GB, çağrı hayvanları 0,7 GB açık duruyordu."""
import glob, re, sys, os
KOK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "godot")
KLASOR = ["assets/weapons_bl", "assets/weapons", "assets/chars/kuchiyose", "assets/chars/ninken", "assets/chars/hayvan",
          "assets/fx/kuchiyose", "assets/world_bl/_doku", "assets/vrm"]
yaz = "--yaz" in sys.argv
n = 0
for k in KLASOR:
    for f in glob.glob(os.path.join(KOK, k, "**", "*.import"), recursive=True):
        raw = open(f, "rb").read()
        if b'importer="texture"' not in raw or b"compress/mode=0" not in raw:
            continue
        kaynak = f[:-7]
        if not os.path.exists(kaynak) or os.path.getsize(kaynak) < 2000:
            continue   # 8x8 gibi küçük maskeler: kazanç yok
        ad = os.path.basename(kaynak).lower()
        t = raw.replace(b"compress/mode=0", b"compress/mode=2").replace(b"compress/high_quality=false", b"compress/high_quality=true")
        if re.search(r"(_n|_nml|_norm|_normal)\.(png|jpg|webp)$", ad):
            t = re.sub(rb"compress/normal_map=\d", b"compress/normal_map=1", t)
        t = re.sub(rb"mipmaps/generate=false", b"mipmaps/generate=true", t)
        n += 1
        if yaz:
            open(f, "wb").write(t)
print("çevrilecek" if not yaz else "çevrildi", n)
