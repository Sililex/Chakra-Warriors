"""Kusa yemek yeri: servis tezgâhı + tabure, sürgülü kapı + noren, kırmızı fener, çatı levhası, ocak + baca, bank.
Mimari dil ve kaynaklar: _vbld.py başlığı (köyün onaylı kütüphane evleri + refs/villages_small/kusa). Üretici: _vprog.food."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vprog as G
G.make("kusa_food", "kusa", "food", form="c1", seed=2)
