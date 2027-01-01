"""Nami ev gövdesi — L planlı: ana gövde + arka kanat.
Mimari dil ve kaynaklar: _vbld.py başlığı (köyün onaylı kütüphane evleri + refs/villages_small/nami). Üretici: _vprog.house."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vprog as G
G.make("nami_house_d", "nami", "house", form="L", seed=6)
