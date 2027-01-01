"""Tani ev gövdesi — tek katlı kompakt + odunluk + çamaşır.
Mimari dil ve kaynaklar: _vbld.py başlığı (köyün onaylı kütüphane evleri + refs/villages_small/tani). Üretici: _vprog.house."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vprog as G
G.make("tani_house_c", "tani", "house", form="c1", seed=5)
