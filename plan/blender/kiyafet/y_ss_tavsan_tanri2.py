"""ss_tavsan_tanri2: Megami Koromo — 2026-12-28. Kaynak: Kaguya (refs/anime/kaguya.jpg) sade cübbe hali + oyundaki tanım ("yere inen önü açık bembeyaz
cübbe, önde ince siyah çizgiler, geniş kollar").
  - YERE İNEN ÖNÜ AÇIK BEMBEYAZ CÜBBE, GENİŞ KOLLAR; açıklık kenarında İNCE SİYAH ÇİZGİ
  - altında beyaz dar üst + beyaz pantolon, boyunda yüksek beyaz yaka
python y_ss_tavsan_tanri2.py <m|f>  → _tmp/kiyafet_bl/ozgun/ss_tavsan_tanri2_<g>.bin, sonra bitir.sh ss_tavsan_tanri2 mf"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kanon_k import *
import dar

BEYAZ_ = R(.940, .940, .950); BEYAZK = R(.750, .750, .780); SIYAH = R(.070, .065, .075)


def ss_tavsan_tanri2(G):
    o, T, j = G.o, G.T, G.j
    dar.tak(G); G.ic(BEYAZ_ * .97, yaka=.050, kol=1.86)
    G.pantolon(BEYAZ_ * .95, G.ay + .020 * o, 0, False, False)
    et = G.ay - .030 * o
    G.ust("cubbe", BEYAZ_, BEYAZK, (G.kalca - et) / o, "acik", kol=1.92, kol_gen=.060, gen=.050, kat=.010, ac=(.060, .110), eri=SIYAH, eri_en=.0055, biye_en=.0035, yirt=0.0, bel=False, ucgen=9000)
    G.hedef.update({"cubbe": 8800})


if __name__ == "__main__":
    g = sys.argv[1]; os.makedirs(os.path.join(K.TMP, "ozgun"), exist_ok=True); G = Kn("ss_tavsan_tanri2", g); ss_tavsan_tanri2(G); G.yaz("ss_tavsan_tanri2", "ozgun"); print("BITTI ss_tavsan_tanri2", g)
