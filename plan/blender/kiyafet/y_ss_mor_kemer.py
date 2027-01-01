"""ss_mor_kemer: Murasaki Obi (yalnız kadın) — 2026-12-28. Kaynak: oyundaki tanım ("dikey çizgili dik yakalı kolsuz lavanta üst, geniş koyu mor obi,
koyu mor kısa şort, şeffaf siyah çorap ve siyah uzun bot"); Hinata yüzü refs/anime/hinata.jpg. Bot oyunun diz çizmesi.
  - KOLSUZ LAVANTA ÜST: DİK YAKA, DİKEY ÇİZGİLİ, bedene oturur
  - GENİŞ KOYU MOR OBİ (iki kenarı koyu biyeli)
  - KOYU MOR KISA ŞORT, ŞEFFAF SİYAH ÇORAP (ten rengi altından vurur)
python y_ss_mor_kemer.py f  → _tmp/kiyafet_bl/ozgun/ss_mor_kemer_f.bin, sonra bitir.sh ss_mor_kemer f"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar
from y_ss_kimono_etek import corap

LAVANTA = R(.720, .660, .840); LAVK = R(.560, .490, .700); MOR = R(.300, .170, .380); MORK = R(.200, .100, .260); TAYT = R(.190, .145, .150)


def ss_mor_kemer(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ten_kol(.04, 1.99)
    hem = G.kalca - .080 * o; G.pantolon(MOR, hem, 0, False, False)
    corap(G, TAYT, G.ay - .005 * o, hem + .012 * o, pay=.0030)                                     # şeffaf siyah çorap
    G.ic(LAVANTA, yaka=.046, kol=0, alt=.010)                                                     # bedene oturan kolsuz üst, yüksek dik yaka (geniş kesim torba gibi duruyordu)
    G.cizgile(("ic",), LAVK, n=44, oran=.22)                                                       # dikey çizgiler
    G.halka("obi", G.belY - .006 * o, .086, .0070, MOR)
    for dy in (.038, -.050): G.halka("obik", G.belY + dy * o, .010, .0082, MORK)
    G.hedef.update({"ic": 4000})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_mor_kemer", g); ss_mor_kemer(G); G.yaz("ss_mor_kemer", "ozgun"); print("BITTI ss_mor_kemer", g)
