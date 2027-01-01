# Nadeshiko-Ryū Kōha Reppūken v2 (Fūton rehberi kart 033, palet H): kalçadan güç alan sert rüzgâr yumruğu (doğrusal itiş, sargı yok).
# serit: önkolun arkasından gelip boğumlarda birleşen iki basınç şeridi (köken -Y 0.6 m geride, uç = boğum, Y=0)
# on_yay: geniş basınç levhasının kalın ön yayı (yumruk yönüne dik, öne bombeli, yarıçap 1)
# halka0-1: arkada kesik ince halkalar (daha küçük, geride)
# Çıkış: godot/data/fx_nadeshiko_ryu_koha_reppuken.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f31_40_yardim import *

basla(33)

# ---------------------------------------------------------------- iki basınç şeridi: önkolun iki yanından boğuma
y = YapA()
for sx in (-1, 1):
    n = 14
    P = []
    for i in range(n):
        u = i / (n - 1)
        x = sx * 0.13 * (1 - u) ** 1.3
        z = 0.05 * math.sin(u * math.pi) * sx + 0.02
        P.append(Vector((x, -0.62 + 0.62 * u, z)))
    y.ekle(serit(P, lambda u: 0.035 * (1 - 0.6 * u) + 0.006, lambda u, i: Vector((0, 0, 1)) if sx > 0 else Vector((0, 0, -1)),
                 G=lambda u, v: u * v, A=lambda u: 0.5 + 0.5 * u, faz=0.3 + 0.4 * sx))
y.kur("serit")


# ---------------------------------------------------------------- basınç levhası halkaları (XZ düzlemi = yumruğa dik)
def halka(r, gen, bombe, geri, faz, gR=0.6):
    n = 40
    P = []
    for i in range(n + 1):
        u = i / n
        a = u * math.tau
        rr = r * (1.0 + 0.04 * math.sin(a * 3 + faz * 6))
        P.append(Vector((math.cos(a) * rr, -geri, math.sin(a) * rr * 0.82)))

    def yan(u, i):
        a = u * math.tau
        rad = Vector((math.cos(a), 0, math.sin(a) * 0.82)).normalized()
        return (rad + Vector((0, -bombe, 0))).normalized()   # dış kenar geriye kıvrılır: öne bombeli kase
    y = serit(P, lambda u: gen, yan, G=lambda u, v: gR * v, faz=faz, A=lambda u: 0.6 + 0.4 * abs(math.sin(u * 7)),
              kalin=0.35, nrm=lambda u, i: Vector((0, 1, 0)))
    for k in range(len(y.R)):
        a = y.UV[k][0] * math.tau
        y.R[k] = 0.12 + 0.2 * (0.5 + 0.5 * math.sin(a * 3 + faz))
    return y


halka(1.0, 0.16, 0.9, 0.0, 0.1, 0.9).kur("on_yay")
halka(0.78, 0.045, 0.5, 0.35, 0.5).kur("halka0")
halka(0.55, 0.035, 0.4, 0.65, 0.8).kur("halka1")

disa_aktar("nadeshiko_ryu_koha_reppuken")
if "--onizle" in sys.argv:
    onizle2("nadeshiko_ryu_koha_reppuken", "fH", yerlesim={"serit": (1.8, 0.4, 0.5), "on_yay": (0, 0, 1.2), "halka0": (0, 0, 1.2), "halka1": (0, 0, 1.2)}, acilar=[
        ("on", (0, 6, 1.2), (0, 0, 1.2), 3.6),
        ("yan", (6, 0, 1.2), (0, 0, 1.2), 3.6),
        ("capraz", (4, -4, 3.0), (0.6, 0, 1.0), 4.0)])
