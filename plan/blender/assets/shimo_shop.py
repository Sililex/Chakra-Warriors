"""Shimo dükkân: açık ön cephe + kalkık kepenk, basamaklı teşhir rafı + mallar, sergi tezgâhı, gölgelik, asılı tabela; üstte ev.
Mimari dil ve kaynaklar: _vbld.py başlığı (köyün onaylı kütüphane evleri + refs/villages_small/shimo). Üretici: _vprog.shop."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vprog as G
G.make("shimo_shop", "shimo", "shop", form="c1", seed=3)
