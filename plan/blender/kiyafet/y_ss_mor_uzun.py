"""ss_mor_uzun: Murasaki Nagasukāto (yalnız kadın) — 2026-12-28. Kaynak: yetişkin Ino (refs/anime/ino.jpg yüz) + oyundaki tanım
("yarık yakalı kolsuz mor kısa üst, baldıra inen kruvaze mor sargı etek, siyah sandalet").
  - KOLSUZ MOR KISA ÜST: dik yaka, önde boğazdan inen YARIK; karın açık
  - baldıra inen KRUVAZE MOR SARGI ETEK (önde üst üste biner, bindirme kenarından bacak görünür), koyu bel bandı
python y_ss_mor_uzun.py f  → _tmp/kiyafet_bl/ozgun/ss_mor_uzun_f.bin, sonra bitir.sh ss_mor_uzun f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
import types
from y_shugonin import parca_kes
from y_kumo_kenshi import sarili_bez
from y_ss_mor_etek import ten_bel

MOR = R(.500, .290, .620); MORK = R(.330, .170, .430)


def ss_mor_uzun(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(.04, 1.99); ten_bel(G, G.kalca - .080 * o, G.belY + .120 * o); G.ten_bacak(G.ay + .010 * o, G.kalca - .070 * o)
    G.ten_gogus(G.boyun - .080 * o)                                                                 # yarıktan görünen ten
    n0 = len(T.parca); G.ic(MOR, yaka=.040, kol=0, alt=.010)
    nz = j["Neck"][2]; yb = G.belY + .085 * o
    parca_kes(types.SimpleNamespace(parca=T.parca[n0:]), 0, lambda v: np.minimum(v[:, 1] - yb, np.where((v[:, 2] > nz) & (v[:, 1] > G.boyun - .075 * o), np.abs(v[:, 0]) - (.006 + .10 * np.clip(v[:, 1] - (G.boyun - .075 * o), 0, 1)) * o, 1.0)))   # kısa üst + önde yarık
    G.pantolon(MOR * .70, G.kalca - .080 * o, 0, False, False)
    G.dis(G.kalca - .25 * o, True); G._dn = None; G.yz()
    eh = G.ay + .45 * (G.diz - G.ay)
    sarili_bez(G, "etek", np.radians(-215), np.radians(215), G.belY - .025 * o, eh, .016, MOR, kat=.0050, dal=.0080, etek=.020, faz=np.radians(60), capraz=8.0)   # kruvaze
    W_e = [q for q in T.parca if q["ad"] == "etek"][-1]; ad0 = {id(q): q["ad"] for q in T.parca}
    for q in T.parca:                                                                              # eteğin her yönden örttüğü bacak derisi / şort silinir (içinden taşıyordu)
        if q["ad"] == "ten" and q["v"][:, 1].max() < G.kalca: q["ad"] = "pant"
    G.v, G.f = W_e["v"], W_e["f"]; G.sirt_pant_sil(eh + .030 * o, ust=G.kalca - .040 * o)
    for q in T.parca:
        if id(q) in ad0: q["ad"] = ad0[id(q)]
    G.halka("bel", G.belY - .025 * o, .026, .0060, MORK)
    G.hedef.update({"etek": 5000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_mor_uzun", g); ss_mor_uzun(G); G.yaz("ss_mor_uzun", "ozgun"); print("BITTI ss_mor_uzun", g)
