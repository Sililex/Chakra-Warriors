"""Yu oyuncu evi (dış): 2 katlı ana gövde + mutfak kanadı, iki kanatlı kapı, sundurma + fener, aile levhası, çit, çamaşır ipi.
Mimari dil ve kaynaklar: _vbld.py başlığı (köyün onaylı kütüphane evleri + refs/villages_small/yu). Üretici: _vprog.player_home."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _vprog as G
G.make("yu_player_home", "yu", "player_home", form="c1", seed=1)
