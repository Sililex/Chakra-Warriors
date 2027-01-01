"""Oto ev gövdesi — iki katlı, alnı öne bakan beşik çatı + kapı saçağı.
Mimari dil ve kaynaklar: _vbld.py başlığı (köyün onaylı kütüphane evleri + refs/villages_small/oto). Üretici: _vprog.house."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vprog as G
G.make("oto_house_d", "oto", "house", form="c2", seed=7)
