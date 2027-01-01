# Katon: Gōenka v2 (Katon rehberi kart 38, palet F): geniş aralıklarla ilerleyen ağır ateş toplarından bir salvo.
# Her top: eşit ağırlıkta yuvarlak alın (küçülen seri DEĞİL), üstünde geriye yatan tek taraflı taç (oyunda her topta farklı açıya döner),
# kısa kalın kuyruk. Çarpma: geniş basık kubbe + alçak etek dilleri; tek katman is bulutu; geniş yuvarlak yanık izi.
# Sekiz top 6.000 üçgeni paylaşır (top ~600-800; kuyruk yalnız çift sıradaki toplarda). Çıkış: godot/data/fx_katon_goenka.bin
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_kit import *

basla(38)

# ---------------------------------------------------------------- 1) alın: yuvarlak, dolgun ön yüz (önü basık değil, top gibi tok)
kutle("alin", 0.62, -0.45, 0.56, 1.0, loblar=3, kivrim=4, lob_guc=0.08, kiv_guc=0.03, gurultu=0.04, basik=0.32, evre=0.2, m=10, n=7).kur("alin")

# ---------------------------------------------------------------- 2) gövde: alının çevresini saran ağır kabuk, arkada loblara ayrılır
kutle("govde", 0.7, -0.95, 0.74, 0.66, loblar=5, kivrim=6, lob_guc=0.22, kiv_guc=0.06, gurultu=0.08, basik=0.38, evre=0.55, m=12, n=8).kur("govde")

# ---------------------------------------------------------------- 3) taç: üst-arka kenardan çıkıp geriye yatan, TEK tarafa ağır dil demeti
t = Yap()
for k in range(5):
    a = math.radians(40 + k * 25 + random.uniform(-6, 6))      # üst yay (40°..140°): taç tek yanda, top dönünce açı değişir
    y0 = random.uniform(-0.05, 0.2)
    p0 = Vector((math.cos(a) * 0.62, y0, math.sin(a) * 0.6))
    yon = Vector((math.cos(a) * 0.45, -0.35, math.sin(a) * 0.8)).normalized()
    boy = [0.9, 1.35, 1.7, 1.25, 0.8][k] * random.uniform(0.9, 1.1)
    yol = egri(p0, yon, boy, 3.2, n=7, dalga=0.35, evre=random.random())
    kal = [0.2, 0.26, 0.3, 0.25, 0.18][k]
    t.ekle(tup(yol, lambda u, kal=kal: (kal * (1 - u) ** 0.85 + 0.008, kal * (1 - u) ** 0.85 + 0.008), m=5, bas=0.45, ton=0.5, dondur=0.6))
t.kur("tac")

# ---------------------------------------------------------------- 4) kuyruk: kısa, kalın, üç ağır lob (topun arkasında, yere doğru sarkmaz)
ky = Yap()
for k in range(3):
    a = k / 3 * math.tau + 0.4
    pts = []
    for i in range(7):
        u = i / 6
        pts.append(Vector((math.cos(a) * (0.32 + 0.1 * u) + 0.12 * math.sin(u * 5 + k) * u, -0.8 - 1.25 * u, math.sin(a) * (0.3 + 0.08 * u))))
    ky.ekle(tup(pts, lambda u: (0.36 * (1 - u) ** 1.0 + 0.01, 0.36 * (1 - u) ** 1.0 + 0.01), m=5, bas=0.55, ton=0.32, dondur=1.5))
ky.kur("kuyruk")

# ---------------------------------------------------------------- 5) çarpma kubbesi: geniş, basık, yükselen (yarıçap ~1.6, boy ~1.2); +Z yukarı
d = kutle("kubbe", 0.2, -1.25, 1.55, 0.78, loblar=7, kivrim=9, lob_guc=0.2, kiv_guc=0.07, gurultu=0.12, basik=0.5, evre=0.8, m=22, n=12)
ob = d.kur("kubbe")
ob.rotation_euler = (math.radians(-90), 0, 0)    # kütlenin basık önü (+Y) yere bakar: geniş taban, loblu daralan tepe
ob.scale = (1.0, 0.8, 1.0)

# ---------------------------------------------------------------- 6) etek: tabanda dışa yatan kalın kısa diller (yarıçap 1 halkası, uçları hafif kalkar)
e = Yap()
N = 9
for k in range(N):
    a = k / N * math.tau + random.uniform(-0.15, 0.15)
    p0 = Vector((math.cos(a) * 0.55, math.sin(a) * 0.55, 0.05))
    pts = []
    boy = random.uniform(0.7, 1.05)
    for i in range(7):
        u = i / 6
        pts.append(p0 + Vector((math.cos(a), math.sin(a), 0)) * boy * u + Vector((0, 0, 0.35 * u ** 1.8)))
    e.ekle(tup(pts, lambda u: (0.3 * (1 - u) ** 0.8 + 0.01, 0.3 * (1 - u) ** 0.8 + 0.01), m=6, bas=0.4, ton=0.5))
e.kur("etek")

# ---------------------------------------------------------------- 7) is bulutu (tek katman, kesik kenarlı, basık)
ob = kutle("is", 0.5, -0.5, 0.9, 0.5, loblar=6, kivrim=5, lob_guc=0.3, kiv_guc=0.12, gurultu=0.14, basik=0.8, evre=0.4, m=18, n=10).kur("is")
ob.rotation_euler = (math.radians(90), 0, 0)
ob.scale = (1.0, 1.0, 0.6)

# ---------------------------------------------------------------- yanık izi: geniş yuvarlak, ortası koyu, dış halkası kahve, kenarı kesik
S = 256
px = [0.0] * (S * S * 4)
for yy_ in range(S):
    for xx in range(S):
        x = xx / S * 2 - 1; z = yy_ / S * 2 - 1
        r = math.hypot(x, z)
        a = math.atan2(z, x)
        sinir = 0.8 + 0.08 * noise.noise(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, 0.8))) + 0.04 * math.sin(a * 9)
        i = (yy_ * S + xx) * 4
        if r < sinir:
            k = r / sinir
            ton = 0.05 if k < 0.45 else (0.11 if k < 0.8 else 0.2)
            px[i:i + 4] = [ton * 1.3, ton * 0.85, ton * 0.55, 0.92 if k < 0.8 else 0.72]
bpy.context.view_layer.update()
disa_aktar("katon_goenka", {"yanik": (S, px)})
if "--onizle" in sys.argv:
    from grup_onizle import grup_onizle
    grup_onizle("katon_goenka", "F", {"top": ["alin", "govde", "tac", "kuyruk"], "carpma": ["kubbe", "etek"], "is": ["is"]},
                renkler={"is": "K"}, olcek={"top": 4.5, "carpma": 5.0, "is": 3.0}, yuk={"carpma": 0.6})
