"""Yu ev gövdesi — iki katlı + üst kat balkonu.
Mimari dil ve kaynaklar: _vbld.py başlığı (köyün onaylı kütüphane evleri + refs/villages_small/yu). Üretici: _vprog.house."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vprog as G
G.make("yu_house_d", "yu", "house", form="tall", seed=7)
