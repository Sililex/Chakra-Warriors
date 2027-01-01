"""Oto han: 2 katlı uzun gövde, iki kanatlı / sürgülü giriş + noren, üst kat balkon + futonlar, dikey 宿 levhası, fenerler.
Mimari dil ve kaynaklar: _vbld.py başlığı (köyün onaylı kütüphane evleri + refs/villages_small/oto). Üretici: _vprog.inn."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vprog as G
G.make("oto_inn", "oto", "inn", form="c1", seed=4)
