"""set_yamanaka: Yamanaka Shōzoku — animeden (2026-12-28). Kaynak: Yamanaka Inoichi (refs/kiyafet/yamanaka/Inoichi's_Full_Appearance.png, Ino-Shika-Cho_(Previous).png,
Inoichi_Yamanaka.png). Klan reisi kıyafeti:
  - koyu lacivert uzun kollu içlik; ön kolda gri kolluk + iki kayış
  - yeşil dik yakalı kapitone yelek (önde fermuar çizgisi, göğüste iki kapaklı cep)
  - üstte KOLSUZ KIZIL UZUN ÜST: önü açık, dizin biraz üstüne iner, ensede dik yaka
  - koyu lacivert pantolon bedene oturur (dar.py); sağ uylukta beyaz sargı; bilekte beyaz sargı
python y_yamanaka.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_yamanaka_<g>.bin, sonra bitir.sh set_yamanaka mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar, yaka_k

LAC = R(.140, .150, .205); YESIL = R(.360, .420, .300); YESILK = R(.240, .285, .195); KIZIL = R(.470, .115, .145); KIZILK = R(.300, .065, .085)
KOLLUK = R(.560, .570, .610); SARGI_ = R(.900, .895, .880)


def set_yamanaka(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(LAC, LAC * .95, kol=1.88, sargi=SARGI_, pa=.26, bol=0, yaka=.040)
    G.uyluk_bant("Right", (.30, .42, .54), .028, SARGI_)
    G.kolluk(KOLLUK, 1.22, 1.92, (.30, .78), pay=.0070)
    ety = G.belY - .055 * o
    G.ust("yelek", YESIL, YESILK, (G.kalca - ety) / o, "dik", kol=0, gen=.006, dik=.052, bel=False, ucgen=5200)
    G.kapitone("yelek", ety, G.boyun - .10 * o)
    yy = np.linspace(ety + .01 * o, G.boyun + .03 * o, 40); G.cizgi(np.zeros(40), yy, YESILK * .8, .006, .0024, "cizgi")
    for sx in (-1, 1): G.cep(sx * 32, G.boyun - .200 * o, .062 * o, .080 * o, YESIL * .96, kapak=True)
    et = G.diz + .070 * o
    G.ust("palto", KIZIL, KIZILK, (G.kalca - et) / o, "acik", kol=0, gen=.034, ac=(.120, .092), eri=KIZIL * .86, eri_en=.0120, biye_en=.0070, bel=False, ucgen=7000)
    yaka_k.yaka(G, KIZIL, KIZILK, "yuksek", h=.082, pay=.018, flare=.028, gap0=.34, gap1=.60)   # Inoichi: kırmızı cübbede dik yaka
    G.hedef.update({"cizgi": 500, "cep": 600})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_yamanaka", g); set_yamanaka(G); G.yaz("set_yamanaka", "ozgun"); print("BITTI set_yamanaka", g)
