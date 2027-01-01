"""Goruntuyu kullanicinin ekraninda ac: python tools/goster.py <dosya...> (varsayilan resim goruntuleyici)."""
import os, sys
for p in sys.argv[1:]:
    p = os.path.abspath(p)
    if os.path.splitext(p)[1].lower() in (".png", ".jpg", ".jpeg", ".mp4") and os.path.isfile(p):
        os.startfile(p); print("acildi", p)
    else:
        print("yok / resim degil", p)
