# Raiton: Raikō Sō v2 (Raiton rehberi kart 068, palet A): hat boyunca şimşek koşusu (anlık yer değiştirme).
# sert_hiz   : 1 m'lik hat (Y 0 -> 1, oyunda 16 m'ye ölçeklenir) boyunca baş / omuz / bel hizasında KESİK kısa hız çizgileri; A = Y (arka önce söner)
# sert_cikis : çıkış noktasında yere yatık, geriye savrulan kısa yaylar (arka ayağın ittiği yer)
# sert_varis : varışta baş ve omuzları saran kısa yaylar (kök kişinin ayağı, 0..1.9 m)
# sert_sok   : geçilen her hedefte yerel şok (küçük kırık yıldız)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r61_70_yardim import *

ID = "kaminarimon_raikou"
basla(68)

y = Y()
for h, x, n in [(1.65, 0.0, 9), (1.45, 0.22, 8), (1.45, -0.22, 8), (1.1, 0.12, 6), (0.95, -0.15, 5)]:
    u = random.uniform(0.0, 0.08)
    while u < 0.97:
        L = random.uniform(0.05, 0.11)
        u1 = min(1.0, u + L)
        pts = [Vector((x + random.uniform(-0.03, 0.03), u + (u1 - u) * j / 3, h + random.uniform(-0.04, 0.04))) for j in range(4)]
        main = h > 1.3 and abs(x) < 0.3
        serit(y, pts, 0.07 if main else 0.035, g=1.0 if main else 0.4, b=random.random(), a=lambda q, u=u, u1=u1: 0.15 + 0.85 * (u + (u1 - u) * q),
              r0=u, r1=u1, sivri=(0.3, 0.1), kat=2)
        u = u1 + random.uniform(0.03, 0.09)
y.kur("sert_hiz")

y = Y()
for i in range(7):
    a = math.radians(-60 + 20 * i) + math.pi
    d = Vector((math.sin(a) * 0.9, math.cos(a), random.uniform(0.1, 0.35))).normalized()
    serit(y, kirik((0, 0, 0.05), d * random.uniform(0.6, 1.1) + Vector((0, 0, 0.05)), 4, 0.08), 0.06 if i % 2 == 0 else 0.03,
          g=1.0 if i % 2 == 0 else 0.4, b=random.random(), a=0.7, sivri=(0.9, 0.05))
y.kur("sert_cikis")

y = Y()
for i in range(6):
    th0 = i / 6 * math.tau
    h0 = random.choice([1.35, 1.5, 1.7])
    pts = [Vector((math.cos(th0 + u * 1.6) * (0.28 + 0.05 * math.sin(u * 7)), math.sin(th0 + u * 1.6) * 0.24, h0 + 0.25 * u + random.uniform(-0.03, 0.03))) for u in [j / 5 for j in range(6)]]
    serit(y, pts, 0.04 if i % 2 == 0 else 0.02, g=1.0 if i % 2 == 0 else 0.35, b=random.random(), a=0.7, r0=h0 / 2.0, r1=(h0 + 0.25) / 2.0, sivri=(0.5, 0.1))
y.kur("sert_varis")

y = Y()
for i in range(7):
    d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
    serit(y, kirik((0, 0, 0), d * random.uniform(0.25, 0.45), 3, 0.06), 0.045 if i < 3 else 0.02, g=1.0 if i < 3 else 0.35, b=random.random(), a=0.7, sivri=(0.8, 0.05))
y.kur("sert_sok")

disa_aktar(ID)

if "--onizle" in sys.argv:
    pal = ["224CB8", "4FAFFF", "CBF9FF"]
    bpy.data.objects["sert_hiz"].scale = (1, 8, 1)
    bpy.data.objects["sert_cikis"].location = (0, -0.5, 0)
    bpy.data.objects["sert_varis"].location = (0, 8.5, 0)
    bpy.data.objects["sert_sok"].location = (0, 4, 1.4)
    onizle3(ID, pal, acilar=[("yan", (8, 4, 1.2), (0, 4, 1.0), 10.0), ("capraz", (-5, -3, 3), (0, 3, 1), 8.0)])
