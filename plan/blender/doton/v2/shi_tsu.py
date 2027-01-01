# Shī Tsū (C2) v2 (Doton rehberi kart 077, palet K): uzun kuyruklu kil ejderi (kuş kanatlı, boynuzlu baş, düz sırt hattı) + ağzından
# tükürdüğü boğumlu kil füzeler. Bütün zincir parçaları dönme noktası ORİJİNDE (Blender +Y ileri, +Z yukarı):
# govde (göğüs önü orijinde, geriye -Y 2.0 m; sırtta düz oturma hattı), boyun (orijinden +Y 1.1 m), bas (boyun ucunda; ağız +Y 0.9),
# kanat_kok_r/s (omuz → dirsek, +X 1.5), kanat_dirsek_r/s (dirsek → bilek, +X 1.4), kanat_uc_r/s (bilek → uç, +X 1.7, geniş tüy yelpazesi),
# kuyruk0-3 (her boğum önü orijinde, -Y boyunca incelir), fuze (boğumlu küçük kil füze, ileri +Y), pat (füze patlaması), halka (yerde
# alçak halka), parca0-2 (ejder parçalanınca kopan kalın kil kabuk), duman.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kil_yardim import *

basla(77)
ID = "shi_tsu"
kr = kil_renk(alt_koyu=0.45, tohum=41.0, a_olcek=1.5)

mb("govde", [elips((0, -0.15, 0.0), 0.42, (1.0, 1.0, 0.85)), elips((0, -0.9, 0.0), 0.36, (0.95, 1.3, 0.8)),
             elips((0, -1.6, 0.0), 0.24, (0.9, 1.2, 0.8)), elips((0, -0.6, 0.27), 0.25, (0.8, 2.2, 0.25))],   # düz sırt (oturma hattı)
   res=0.06, colfn=kr, azalt_oran=0.07)
mb("boyun", [caps((0, 0, 0), (0, 0.55, 0.25), 0.2), caps((0, 0.55, 0.25), (0, 1.1, 0.35), 0.16)], res=0.05, colfn=kr, azalt_oran=0.07)
mb("bas", [elips((0, 0.3, 0.05), 0.22, (0.85, 1.4, 0.75)), elips((0, 0.72, -0.02), 0.12, (0.8, 1.4, 0.55)),       # kafa + burun
           caps((0.1, 0.25, 0.18), (0.22, -0.25, 0.42), 0.04), caps((-0.1, 0.25, 0.18), (-0.22, -0.25, 0.42), 0.04),   # boynuzlar
           elips((0.13, 0.42, 0.14), 0.05, (1.0, 1.4, 0.5)), elips((-0.13, 0.42, 0.14), 0.05, (1.0, 1.4, 0.5))],       # kaş çıkıntısı
   res=0.03, colfn=kr, azalt_oran=0.07)
# kanat zinciri (sağ), sonra ayna: kalınlığı köke doğru artan kil levha (anahat → üçgenleme → üst/alt yüz + kenar), dışa aktarımda yumuşar
from mathutils.geometry import tessellate_polygon


def levha(ad, cizgi, kal0, kal1, kemik=0.05):
    L = max(p[0] for p in cizgi)
    yog = []
    for i in range(len(cizgi)):                     # anahattı sıklaştır (yumuşak kenar, alt bölümsüz)
        a0, a1 = Vector(cizgi[i]), Vector(cizgi[(i + 1) % len(cizgi)])
        m = max(1, int((a1 - a0).length / 0.08))
        for k in range(m):
            q = a0.lerp(a1, k / m)
            yog.append((q.x, q.y))
    cizgi = yog
    y = Yap()
    n = len(cizgi)
    for yuz in (1, -1):
        for (x, yy) in cizgi:
            u = x / L
            t = kal0 + (kal1 - kal0) * u
            on = max(0.0, 1.0 - abs(yy - cizgi[0][1] * (1 - u)) / 0.25)        # ön kenarda kemik sırtı
            z = yuz * (t + kemik * on * (1.0 - 0.5 * u)) + 0.03 * math.sin(u * math.pi)
            co = Vector((x, yy, z))
            r, g, b, a = kr(co, Vector((0, 0, yuz)))
            y.nokta(co, r if yuz > 0 else r * 0.6, g, b, (u, yy))
    tri = tessellate_polygon([[Vector((x, yy, 0)) for (x, yy) in cizgi]])
    for (i, j, k) in tri:
        y.F.append((i, j, k))
        y.F.append((n + k, n + j, n + i))
    for i in range(n):
        j = (i + 1) % n
        y.F.append((i, n + i, n + j, j))
    ob = nesne(ad, y.V, y.F, y.R, y.G, y.B, y.UV, A=[0.35 + 0.65 * (1.0 - min(1.0, v.x / L)) for v in y.V])
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free()
    ob["sert"] = 1
    return ob


kk = levha("kanat_kok_r", [(0, 0.14), (0.75, 0.12), (1.5, 0.06), (1.52, -0.5), (1.1, -0.72), (0.5, -0.82), (0, -0.62)], 0.08, 0.06)
kd = levha("kanat_dirsek_r", [(0, 0.06), (0.7, 0.03), (1.4, -0.04), (1.42, -0.48), (0.95, -0.68), (0.4, -0.7), (0, -0.5)], 0.06, 0.045)
ku = levha("kanat_uc_r", [(0, 0.0), (0.9, -0.04), (1.8, -0.32), (1.5, -0.42), (1.62, -0.56), (1.25, -0.6), (1.32, -0.77), (0.95, -0.74),
                          (0.95, -0.9), (0.6, -0.8), (0.5, -0.88), (0.2, -0.7), (0, -0.48)], 0.045, 0.02, kemik=0.03)
for o, ad in ((kk, "kanat_kok_s"), (kd, "kanat_dirsek_s"), (ku, "kanat_uc_s")):
    ayna_x_ob(o, ad)
for i in range(4):
    r0 = 0.22 - i * 0.045
    r1 = r0 - 0.045
    L = 0.95 - i * 0.08
    el = [caps((0, 0, 0), (0, -L, 0.0), (r0 + r1) * 0.5)]
    if i == 3:   # kuyruk ucu: yaprak biçimli yüzgeç
        el.append(elips((0, -L - 0.3, 0), 0.18, (1.6, 1.4, 0.2), k=4.0))
    mb("kuyruk%d" % i, el, res=0.035, colfn=kr, azalt_oran=0.07)
# boğumlu kil füze (0.9 m, ileri +Y): baş + üç boğum + yüzgeç
mb("fuze", [elips((0, 0.3, 0), 0.13, (0.9, 1.4, 0.85)), top((0, 0.05, 0), 0.11), top((0, -0.15, 0), 0.095), top((0, -0.33, 0), 0.075),
            elips((0.12, -0.42, 0), 0.05, (1.6, 0.8, 0.25)), elips((-0.12, -0.42, 0), 0.05, (1.6, 0.8, 0.25)), elips((0, 0.44, 0.06), 0.04, (0.6, 1.2, 0.6))],
   res=0.025, colfn=kil_renk(alt_koyu=0.4, tohum=44.0), azalt_oran=0.1)
patlama("pat", 1.0, loblar=12, tohum=46, yukari=0.5, azalt_oran=0.16)
random.seed(4)
el = []
for i in range(18):
    a = i / 18 * math.tau
    el.append(elips((math.cos(a), math.sin(a), 0), 0.13 + 0.03 * random.random(), (1.3, 1.3, 0.45), k=3.0))
mb("halka", el, res=0.06, colfn=lambda co, no: (max(0.0, min(1.0, abs(math.hypot(co.x, co.y) - 1.0) * 5.0)), 0.2, 0.5,
                                                 max(0.02, min(1.0, 0.5 + 0.5 * noise.noise(co * 3.0)))), azalt_oran=0.08)
for i in range(3):
    random.seed(140 + i)
    mb("parca%d" % i, [elips((0, 0, 0), 0.25 + 0.05 * i, (1.3, 1.0, 0.6)), elips((0.15, 0.1, 0.05), 0.15, (1.0, 1.0, 0.7))],
       res=0.05, colfn=kil_renk(alt_koyu=0.3, tohum=47.0 + i), azalt_oran=0.15)
mb("duman", [top((0, 0, 0), 0.55), top((0.42, 0.12, 0.2), 0.4), top((-0.4, -0.1, 0.22), 0.38), top((0.05, 0.2, 0.55), 0.36), top((0.1, -0.35, 0.32), 0.3)],
   res=0.09, colfn=lambda co, no: (0.8 + 0.2 * no.z, 0.2, 0.5, max(0.05, min(1.0, 0.4 + co.z * 0.6 + 0.3 * noise.noise(co * 3)))), azalt_oran=0.08)

disa_aktar(ID, {"kurum": kurum_dokusu(128, 41, koyu=0.05, ic=0.5, isin=8)})
if "--onizle" in sys.argv:
    yer = {"govde": (0, 0, 2), "boyun": (0, 0.1, 2.1), "bas": (0, 1.2, 2.45), "kanat_kok_r": (0.35, -0.2, 2.15), "kanat_dirsek_r": (1.85, -0.3, 2.2),
           "kanat_uc_r": (3.25, -0.45, 2.2), "kanat_kok_s": (-0.35, -0.2, 2.15), "kanat_dirsek_s": (-1.85, -0.3, 2.2), "kanat_uc_s": (-3.25, -0.45, 2.2),
           "kuyruk0": (0, -1.75, 2.0), "kuyruk1": (0, -2.7, 2.0), "kuyruk2": (0, -3.57, 2.0), "kuyruk3": (0, -4.36, 2.0),
           "fuze": (-5.5, 0, 0.5), "pat": (-6, -3, 1), "halka": (6, -3, 0), "parca0": (5, 1, 0.5), "parca1": (5.8, 1, 0.5), "parca2": (6.6, 1, 0.5), "duman": (6, 3, 1)}
    onizle_isik(ID, varsayilan="K", renkler={"pat": "PAT", "halka": "PAT", "duman": "DUMAN"}, yerlesim=yer,
                acilar=[("ust", (0, -0.3, 14), (0, -0.3, 2), 11.0), ("capraz", (-6, 7, 6), (0, -0.5, 2), 11.0), ("yan", (12, 0, 2.3), (0, -0.8, 2.2), 8.0)])
