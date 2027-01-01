"""Taki ev gövdesi — uzun tek katlı + ön sundurma (engawa).
Mimari dil ve kaynaklar: _vbld.py başlığı (köyün onaylı kütüphane evleri + refs/villages_small/taki). Üretici: _vprog.house."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vprog as G
G.make("taki_house_d", "taki", "house", form="long", seed=6)
