"""set_nanao: Nanao Shōzoku (yalnız kadın) — animeden (2026-12-28). Kaynak: Fū (refs/kiyafet/fu/Fu_OL.png, Fu.png, Shibuki_Protecting_Fū.png).
  - KISA BEYAZ KOLSUZ ÜST, yüksek yaka, göğüs altında biter; altında dar FİLE bant, karın açık
  - göğüste ÇAPRAZ KIRMIZI BANT (omuzlardan, sırtta da çapraz); sırtta uzun dar kırmızı bez
  - BEYAZ MİNİ ETEK, sol önde yırtmaç; altında koyu file şort
  - pazudan bileğe BEYAZ KOL ÖRTÜSÜ, sol pazuda koyu bant; bilekte kısa beyaz tozluk, bacaklar açık
python y_nanao.py f  → _tmp/kiyafet_bl/ozgun/set_nanao_f.bin, sonra bitir.sh set_nanao f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_kumo_kunoichi import konc
from y_kumo_kenshi import sarili_bez
from y_shugonin import parca_kes

BEYAZ_ = R(.900, .905, .915); BEYAZK = R(.700, .710, .730); KIZIL = R(.800, .200, .160); FILE = R(.160, .160, .170); SIYAH = R(.140, .140, .150)


def set_nanao(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); pa_s = G.kalca - .100 * o; G.pantolon(FILE, pa_s, 0, False, False)
    konc(G, BEYAZ_, G.ay - .005 * o, G.ay + .085 * o, centik=.0)
    et = G.belY + .060 * o; ek = G.kalca + .030 * o                                           # üst ucu / etek başı
    G.ten_bacak(G.ay + .080 * o, pa_s + .010 * o); G.ten_bacak(ek - .010 * o, et + .010 * o)     # açık bacak + karın
    Yz = K.Yuzey(T.v + nrm(T.n) * .0016 * o, T.f); h0, h1 = j["Hips"], j["Neck"]; u = lambda y: (y - h0[1]) / (h1[1] - h0[1])
    e = G.kv, G.kW; G.kv, G.kW = T.v, T.W; G._ag(h0, h1, u(et - .050 * o), u(et + .006 * o), Yz, FILE, 26, .16, .0013); G.kv, G.kW = e   # file bant
    G.ten_kol(.06, .50); G.kolluk(BEYAZ_, .48, 1.95, (), pay=.0080)
    a_, b_ = j["LeftUpperArm"], j["LeftLowerArm"]; e = G.kv, G.kW; G.kv, G.kW = T.v, T.W        # sol pazuda koyu bant (açık deri üstünde)
    G.giy("bant", *Y.halka(G.T, T.Y, a_ + (b_ - a_) * .36, nrm((b_ - a_)[None])[0], .030 * o, .0034, yuk=.0012, na=60, egim=(0, 0), ic=.003)[:2], SIYAH); G.kv, G.kW = e
    n0 = len(T.parca); G.ic(BEYAZ_ * .94, kol=0, yaka=.020); parca_kes(T, n0, lambda v: v[:, 1] - (et - .014 * o))   # kırpık üstün altında bedene oturan iç kat (kol oyuğu boş görünmesin)
    G.evi = -.006; G.koltuk = .088
    G.ust("ust", BEYAZ_, BEYAZ_ * .88, (G.kalca - et) / o, "dik", kol=0, gen=.005, dik=.020, bel=False, ucgen=5200)
    W_u = [q for q in T.parca if q["ad"] == "ust"][-1]; G.yuzey(W_u["v"], W_u["f"], W_u["W"]); G.yz()
    y0, y1 = et + .010 * o, G.boyun - .004 * o; yy = np.linspace(y0, y1, 30)                 # çapraz kırmızı bant: önde ve arkada X
    for c in (0, 180):
        for s_ in (1, -1): G.cizgi(c + s_ * np.linspace(-40, 44, 30), yy, KIZIL, .0200, .0036, "serit")
    G.sirt_pelerin(KIZIL, G.diz + .060 * o, aci=.18, kenar=KIZIL * .80, bant=.0, dal=.004, yirtik=0, ac=.0)
    G.dis(G.kalca - .20 * o, True); G.yz()
    hv, hf = sarili_bez(G, "palto", np.radians(-20), np.radians(320), ek, pa_s - .055 * o, .026, BEYAZ_, kat=.0, dal=.0050, n=(56, 18), etek=.018, faz=np.radians(180))
    G.v, G.f = hv, hf; G.sirt_pant_sil(pa_s - .055 * o, ust=ek - .010 * o)                   # eteğin örttüğü şort silinsin (delmesin)
    G.hedef.update({"serit": 1200, "palto": 2400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_nanao", g); set_nanao(G); G.yaz("set_nanao", "ozgun"); print("BITTI set_nanao", g)
