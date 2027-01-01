"""ss_kok_reisi: Ne no Osa (yalnız erkek) — 2026-12-28. Kaynak: Danzō (refs/anime/full/danzo) + oyundaki tanım
("beyaz kimono üst (soluk mor kuşak), siyah uzun hakama, belin önüne sarılı bej örtü, baştan sona sargılı sağ kol ve altın halka, siyah terlik").
  - BEYAZ KİMONO ÜST, sağ kol kimonodan çıkarılmış (dövüşteki gibi)
  - SAĞ KOL omuzdan bileğe SARGILI, üst kolda üç ALTIN HALKA
  - bileğe inen SİYAH UZUN HAKAMA (önü çapraz kapanır, yanları yırtmaçlı), altında dar siyah pantolon
  - SOLUK MOR KUŞAK (önde düğüm, sarkan uçlar), belin önüne sarılıp sarkan BEJ ÖRTÜ
python y_ss_kok_reisi.py m  → _tmp/kiyafet_bl/ozgun/ss_kok_reisi_m.bin, sonra bitir.sh ss_kok_reisi m"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_shugonin import parca_kes
from y_kumo_kunoichi import kat_kes
from y_kumo_kenshi import sarili_bez

BEYAZ_ = R(.880, .890, .920); BEYAZK = R(.640, .660, .720); SIYAH = R(.140, .140, .150); SIYAHK = R(.080, .080, .090); MOR = R(.560, .480, .620)
BEJ = R(.760, .700, .580); SARGI_ = R(.900, .890, .860); ALTIN = R(.850, .660, .200)


def ss_kok_reisi(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.pantolon(SIYAH * 1.1, G.ay + .020 * o, 0, False, False)
    G.ten_kol(.0, 1.99); G.ten_gogus(G.belY + .040 * o); G.kol_sargi(SARGI_, t0=.02, t1=1.97, tur=16, yanlar=("Right",))                 # baştan sona sargılı sağ kol
    Yi = K.Yuzey(T.v + nrm(T.n) * .0040 * o, T.f); e = G.kv, G.kW; G.kv, G.kW = T.v, T.W
    a_, b_ = j["RightUpperArm"], j["RightLowerArm"]
    for t in (.30, .44, .58): G.giy("halka", *Y.halka(G.T, Yi, a_ + (b_ - a_) * t, nrm((b_ - a_)[None])[0], .024 * o, .0060, yuk=.0020, na=60, egim=(0, 0), ic=.003)[:2], ALTIN)
    G.kv, G.kW = e
    n0 = len(T.parca); et_k = G.kalca - .110 * o
    G.ust("kimono", BEYAZ_, BEYAZK, (G.kalca - et_k) / o, "capraz", kol=1.90, kol_gen=.030, gen=.022, kat=.010, vy=G.boyun - .200 * o, eri=BEYAZ_ * .94, eri_en=.012, bel=True, ucgen=6400)
    omuz = -j["RightUpperArm"][0] + .012 * o
    parca_kes(T, n0, lambda v: np.where(G.kolda(v, "Right") & (-v[:, 0] > omuz), -1.0, 1.0))           # sağ kol kimonodan çıkmış
    et = G.ay + .200 * (G.diz - G.ay)
    kat_kes(G, lambda v: (G.belY + .010 * o) - v[:, 1], "hakama", SIYAH, SIYAHK, (G.kalca - et) / o, "capraz", kol=0, gen=.026, kat=.012, vy=G.belY + .020 * o, eri=SIYAH * 1.2, eri_en=.010, yirt=.50, bel=True, ucgen=7600)
    W_h = [q for q in T.parca if q["ad"] == "hakama"][-1]; G.yuzey(W_h["v"], W_h["f"], W_h["W"])
    G.kusak(MOR, aci=-22, kat=3, uc=True)
    G.dis(G.kalca - .30 * o, True); G.yz()
    sarili_bez(G, "ortu", np.radians(-74), np.radians(74), G.belY + .026 * o, G.belY - .120 * o, .014, BEJ, kat=.0050, dal=.0060, n=(40, 14), etek=.016, faz=np.radians(30), capraz=4.0)
    G.hedef.update({"kimono": 6000, "hakama": 7000, "ortu": 2000, "halka": 400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_kok_reisi", g); ss_kok_reisi(G); G.yaz("ss_kok_reisi", "ozgun"); print("BITTI ss_kok_reisi", g)
