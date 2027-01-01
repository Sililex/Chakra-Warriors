"""set_nekomata: Nekomata Shōzoku (yalnız kadın) — animeden (2026-12-28). Kaynak: Yugito (refs/kiyafet/yugito/Yugito_Full.png, Yugito.png).
  - ZEYTİN kısa kollu yüksek yakalı üst; önde KOYU LİLA panel, göğsünde açık bulut kıvrımları
  - belde KIRMIZI BEL BAĞI, solda düğüm
  - ZEYTİN pantolon baldırın ortasında biter (hafif pay), sol uylukta açık gri BULUT DESENLİ şerit
  - ön kollarda beyaz SARGI; incikte beyaz sargı
python y_nekomata.py f  → _tmp/kiyafet_bl/ozgun/set_nekomata_f.bin, sonra bitir.sh set_nekomata f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import kat_kes

ZEY = R(.310, .350, .240); ZEYK = R(.200, .230, .150); LILA = R(.520, .450, .600); LILAK = R(.340, .290, .400); BULUT = R(.780, .800, .780); KIRMIZI = R(.560, .160, .220)
BEYAZ_ = R(.880, .880, .870); MAVI = R(.300, .520, .820)


def set_nekomata(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(ZEY, ZEY * .96, kol=.46, sargi=BEYAZ_, pa=.42, bol=.006, yaka=.062)
    G.ten_kol(.42, 1.18); G.kol_sargi(BEYAZ_, t0=1.14, t1=1.94, tur=8)
    # --- pantolonun sol uyluğunda bulut desenli şerit
    W_p = [q for q in T.parca if q["ad"] == "pant"][-1]; G.yuzey(W_p["v"], W_p["f"], W_p["W"]); G.yz()
    y0, y1 = G.diz - .040 * o, G.kalca - .030 * o; yy = np.linspace(y0, y1, 40); [G.cizgi(np.full(40, c_), yy, BULUT, .0150, .0024, "desen") for c_ in np.arange(76, 109, 4.0)]
    for k, yc in enumerate(np.linspace(y0 + .030 * o, y1 - .030 * o, 5)):                       # kıvrımlar
        t = np.linspace(.15 * np.pi, .85 * np.pi, 14); G.cizgi(92 + 15.0 * np.cos(t), yc + .026 * o * np.sin(t), BULUT * .70, .0030, .0032, "desen")
    # --- önde lila panel: omuz boyunduruğunun altından bele, yanda dikiş
    nz = j["Neck"][2]; ya = G.boyun - .070 * o
    def panel(v): return np.minimum(v[:, 2] - (nz - .010 * o), ya - v[:, 1])
    pv, pf = kat_kes(G, panel, "yelek", LILA, LILAK, (G.kalca - (G.belY - .040 * o)) / o, "dik", kol=0, gen=.008, dik=-.040, bel=False, ucgen=4400)
    W_y = [q for q in T.parca if q["ad"] == "yelek"][-1]; G.yuzey(W_y["v"], W_y["f"], W_y["W"]); G.yz()
    for c, yc, r in ((-14, ya - .030 * o, 8.0), (-6, ya - .034 * o, 7.0), (-20, ya - .048 * o, 6.0), (2, ya - .050 * o, 6.0)):   # göğüste bulut kıvrımları
        t = np.linspace(.08 * np.pi, .92 * np.pi, 16); G.cizgi(c + r * np.cos(t), yc + r * .0026 * o * np.sin(t), BULUT, .0045, .0024, "desen")
    G.kusak(KIRMIZI, aci=-40, kat=2, uc=False)
    G.hedef.update({"desen": 2600, "yelek": 4000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_nekomata", g); set_nekomata(G); G.yaz("set_nekomata", "ozgun"); print("BITTI set_nekomata", g)
