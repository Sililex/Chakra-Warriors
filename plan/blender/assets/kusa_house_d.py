"""Kusa ev gövdesi — iki katlı + üst kat balkonu.
Mimari dil ve kaynaklar: _vbld.py başlığı (köyün onaylı kütüphane evleri + refs/villages_small/kusa). Üretici: _vprog.house."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vprog as G
G.make("kusa_house_d", "kusa", "house", form="tall", seed=6)
