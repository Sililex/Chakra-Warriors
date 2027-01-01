"""set_funato: Funato Shōzoku — animeden (2026-12-28). Kaynak: Shizuku (refs/kiyafet/funato/Shizuku.png, Shizuku_Partial_Transformation.png) — denizci Funato klanı.
  - BEYAZ CÜBBE: çapraz kapanır (önde çapraz kat), dizin biraz altına iner, yanlar yırtmaçlı (sallanır); kısa geniş kabarık kol (dirseğin üstü)
  - bütün kenarlarda MAVİ BİYE (yaka, çapraz kat, etek, kol ağzı)
  - belde ince beyaz bağ, önde düğüm + iki sarkan uç
  - koyu gri yüksek yakalı içlik; dirsekten bileğe koyu gri uzun kolluk; dirsek üstü çıplak
  - koyu gri pantolon bedene oturur (dar.py), bilekte açık sargı
python y_funato.py <m|f>  → _tmp/kiyafet_bl/ozgun/set_funato_<g>.bin, sonra bitir.sh set_funato mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

BEYAZ_ = R(.905, .915, .935); MAVI = R(.200, .400, .700); KOYU = R(.250, .265, .300); SARGI_ = R(.870, .875, .880)


def set_funato(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.alt(KOYU, KOYU * .95, kol=0, sargi=SARGI_, pa=.26, bol=0, yaka=.062)
    G.ten_kol(.50, 1.12); G.kolluk(KOYU, 1.02, 1.95, (), pay=.0062)
    et = G.diz - .050 * o; n0 = len(T.parca)
    G.ust("palto", BEYAZ_, MAVI, (G.kalca - et) / o, "capraz", kol=.64, kol_gen=.042, gen=.032, eri=MAVI, eri_en=.0120, biye_en=.0085, vy=1.170, yirt=.24, bel=True, ucgen=7600)
    for p in T.parca[n0:]:
        if p["ad"] == "palto_on": p["ad"] = "serit"
    G.kusak(BEYAZ_ * .97, aci=38, kat=1, uc=True)
    G.hedef.update({"serit": 1400})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("set_funato", g); set_funato(G); G.yaz("set_funato", "ozgun"); print("BITTI set_funato", g)
