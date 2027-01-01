"""Shimo oyuncu evi (dış): 2 katlı ana gövde + mutfak kanadı, iki kanatlı kapı, sundurma + fener, aile levhası, çit, çamaşır ipi.
Mimari dil ve kaynaklar: _vbld.py başlığı (köyün onaylı kütüphane evleri + refs/villages_small/shimo). Üretici: _vprog.player_home."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vprog as G
G.make("shimo_player_home", "shimo", "player_home", form="c1", seed=1)
