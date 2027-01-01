# Raikiri v2 (Raiton rehberi kart 024, palet E): avuç kenarında sıkışmış ince, düz kesici; hücumda az sayıda uzun tel bileğe geri akar;
# temasta tek uzun kesik + arkada kısa şok çentiği. Chidori'den ince ve düz (dağınık avuç değil).
# Eksen: Blender +Y = hücum yönü (Godot -Z), +Z yukarı; kök (0,0,0) = avuç ortası.
# Çıkış: godot/data/fx_raikiri.bin   Önizleme: -- --onizle  (ön / yan / oyuncu omzu / üst; gündüz + gece; 60 kare/sn şerit normal ve %25 hız)
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r21_yardim import *

ID = "raikiri"
basla(24)
rng = random.Random(24)

# ---------------------------------------------------------------- 1) çekirdek: avucun dış kenarında düz, ince bıçak (3 paralel tel + kenar dişleri)
c = Y()
for k in range(3):
    ofs = Vector((0.018 * (k - 1), 0.0, 0.012 * ((k * 7) % 3 - 1)))
    pts = zikzak(Vector((0.0, -0.04, 0.0)) + ofs, Vector((0.0, 0.44 - 0.06 * abs(k - 1), 0.0)) + ofs, n=7, sap=0.035, rng=rng, keskin=0.8)
    c.ekle(kanal(pts, 0.07 if k == 1 else 0.045, g=1.0 if k == 1 else 0.7, faz=k * 0.33, uc=0.18, kok=0.9,
                 a_fn=lambda u: 0.9 - 0.4 * u))
for k in range(5):   # dış kenarda (+X) kısa, öne yatık dişler: bıçağın kesici yanı
    y0 = 0.04 + k * 0.075
    p0 = Vector((0.012, y0, 0.0))
    p1 = p0 + Vector((0.07 + 0.02 * rng.random(), 0.06, rng.uniform(-0.02, 0.02)))
    c.ekle(kanal(zikzak(p0, p1, n=3, sap=0.2, rng=rng), 0.02, g=0.45, faz=0.2 + k * 0.1, uc=0.2, r0=0.2, r1=0.6,
                 a_fn=lambda u: 0.45 - 0.2 * u))
# sıkışmış bıçak gövdesi: avuçtan uca yaprak biçimli dar ana kanal (beyaz çekirdek ortada)
bpts = zikzak(Vector((0.0, -0.06, 0.0)), Vector((0.0, 0.5, 0.0)), n=9, sap=0.02, rng=rng, keskin=0.9)
c.ekle(kanal(bpts, 0.15, g=1.0, faz=0.5, w_fn=lambda u: max(0.06, math.sin(math.pi * min(1.0, u * 1.15)) ** 0.6 * (1.0 - 0.55 * u)),
             a_fn=lambda u: 1.0 - 0.3 * u))
c.kur("sert_cekirdek", True)

# ---------------------------------------------------------------- 2) geri akan uzun teller (4 adet): bıçağın ucundan bileğe ve arkaya
t = Y()
for k in range(4):
    a = k / 4 * math.tau + 0.4
    p0 = Vector((math.cos(a) * 0.03, 0.30 - 0.05 * k, math.sin(a) * 0.03))
    p1 = Vector((math.cos(a) * 0.16, -0.55 - 0.18 * k, math.sin(a) * 0.12 - 0.04))
    pts = zikzak(p0, p1, n=9, sap=0.06, rng=rng, keskin=0.55)
    t.ekle(kanal(pts, 0.042, g=0.45, faz=k * 0.25, uc=0.12, kok=0.8, a_fn=lambda u: 0.55 - 0.35 * u))
    if k % 2 == 0:
        j = 4
        q0 = pts[j]
        t.ekle(kanal(zikzak(q0, q0 + Vector((math.cos(a) * 0.12, -0.18, math.sin(a) * 0.1)), n=3, sap=0.25, rng=rng),
                     0.02, g=0.18, faz=k * 0.25 + 0.1, uc=0.2, r0=0.4, r1=0.7, a_fn=lambda u: 0.2))
t.kur("sert_tel", True)

# ---------------------------------------------------------------- 3) hazırlık lifleri: avuç çevresinde kısa kılcallar (ilk %30)
f = Y()
for k in range(8):
    a = k / 8 * math.tau
    p0 = Vector((math.cos(a) * 0.05, rng.uniform(-0.02, 0.1), math.sin(a) * 0.05))
    p1 = p0 + Vector((math.cos(a) * 0.12, rng.uniform(-0.04, 0.1), math.sin(a) * 0.12))
    f.ekle(kanal(zikzak(p0, p1, n=3, sap=0.3, rng=rng), 0.011, g=0.18, faz=k / 8, uc=0.3, a_fn=lambda u: 0.3))
f.kur("sert_lif", True)

# ---------------------------------------------------------------- 4) temas: tek uzun kesik (yatay, hücuma dik; X ekseni, 2.4 m) + arkada şok çentiği
k_ = Y()
ana = zikzak(Vector((-1.2, 0, 0.05)), Vector((1.2, 0, -0.05)), n=12, sap=0.012, rng=rng, keskin=0.9)
k_.ekle(kanal(ana, 0.09, g=1.0, uc=0.08, kok=0.08, r0=0.0, r1=1.0, a_fn=lambda u: 1.0 - abs(u - 0.5) * 1.2))
k_.kur("sert_kesik", True)
ce = Y()
pts = [Vector((0, 0.15, 0.0)), Vector((0.12, -0.12, 0.08)), Vector((-0.08, -0.32, -0.05)), Vector((0.1, -0.55, 0.04)), Vector((0.0, -0.75, 0.0))]
ce.ekle(kanal(pts, 0.07, g=0.9, uc=0.2, a_fn=lambda u: 0.8 - 0.5 * u))
for s in (-1, 1):
    q = [Vector((0, 0.1, 0)), Vector((0.25 * s, -0.05, 0.05)), Vector((0.42 * s, -0.22, 0.0))]
    ce.ekle(kanal(q, 0.035, g=0.45, uc=0.15, r0=0.1, r1=0.6, a_fn=lambda u: 0.4))
ce.kur("sert_centik", True)

# ---------------------------------------------------------------- 5) hazırlıkta yerde kısa kuru izler (elin altı, düz yayılır)
yr = Y()
for k in range(7):
    a = k / 7 * math.tau + rng.uniform(-0.2, 0.2)
    p0 = Vector((math.cos(a) * 0.15, math.sin(a) * 0.15, 0.02))
    p1 = Vector((math.cos(a) * rng.uniform(0.35, 0.55), math.sin(a) * rng.uniform(0.35, 0.55), 0.02))
    pp = zikzak(p0, p1, n=5, sap=0.15, rng=rng)
    for p in pp:
        p.z = 0.02
    yr.ekle(kanal(pp, 0.035, g=0.45, faz=k / 7, uc=0.15, capraz=False, yon_bir=Vector((0, 0, 1)), a_fn=lambda u: 0.5 - 0.3 * u))
yr.kur("sert_yer", True)

disa_aktar(ID, {"oluk": doku_yanik(128, 3, oluk=True, uzun=1.0), "yanik": doku_yanik(256, 5, cizgi=9)}, seviye=0)

# ======================================================================== ÖNİZLEME
if "--onizle" in sys.argv:
    import bpy
    K = klasor()
    parca = {n: bpy.data.objects[n] for n in ("sert_cekirdek", "sert_tel", "sert_lif", "sert_kesik", "sert_centik", "sert_yer")}
    for n, o in parca.items():
        boya(o, mat_simsek("m_" + n, "E"))
    zemin()
    hazir = [("C_Spine", (0, 0.45, 0.89)), ("R_UpperArm", (0.25, 0.55, -0.8)), ("R_LowerArm", (0.05, 0.95, -0.3)), ("R_Hand", (0.0, 1.0, -0.1)),
             ("L_UpperArm", (-0.15, 0.55, -0.82)), ("L_LowerArm", (0.75, 0.6, -0.25))]
    kos = [("C_Spine", (0, 0.55, 0.83)), ("R_UpperArm", (0.3, -0.5, -0.81)), ("R_LowerArm", (0.15, -0.8, -0.58)), ("R_Hand", (0.1, -0.9, -0.4)),
           ("L_UpperArm", (-0.35, 0.45, -0.82)), ("L_LowerArm", (-0.2, 0.9, 0.3)), ("R_UpperLeg", (0.05, 0.55, -0.83)), ("R_LowerLeg", (0.0, -0.2, -0.98)),
           ("L_UpperLeg", (-0.05, -0.35, -0.94)), ("L_LowerLeg", (0.0, -0.75, -0.66))]
    ar = karakter(hazir)
    el = kemik_dunya(ar, "R_Middle1")
    hedef = karakter(None, yer=(0, 9.5, 0), don=180)
    for n in ("sert_cekirdek", "sert_tel", "sert_lif"):
        parca[n].location = el
    parca["sert_yer"].location = (el.x, el.y, 0)
    parca["sert_kesik"].location = (0, 9.2, 1.15)
    parca["sert_centik"].location = (0, 10.2, 1.15)
    for n in ("sert_kesik", "sert_centik"):
        parca[n].hide_render = True
    ayar(1280, 720)
    for gece in (False, True):
        sahne_isik(gece)
        mi_ = mavi_isik(el + Vector((0, 0.2, 0.1)), 60 if gece else 25)
        etk = "gece" if gece else "gunduz"
        for ad, loc, hd in (("on", (0.6, 3.2, 1.1), (0.2, 0.3, 0.9)), ("yan", (3.4, 0.4, 1.0), (0.2, 0.4, 0.85)),
                            ("omuz", (0.55, -1.6, 1.75), (0.2, 3.0, 0.8)), ("ust", (0.2, 0.5, 5.0), (0.2, 0.55, 0.0))):
            kamera(loc, hd, lens=32 if ad != "ust" else 28)
            cek(os.path.join(K, "BLENDER_raikiri_%s_%s.png" % (ad, etk)))
        bpy.data.objects.remove(mi_)
    # ---------------- hareket şeridi (60 kare/sn): hazırlık 0-0.5, hücum 0.5-0.75 (36 m/sn), temas 0.75, çözülme -1.1
    ar2 = karakter(kos)
    ar2.location = (0, 0, -100)
    tmpk = tmp("raikiri")
    def durum(t):
        hucum = t >= 0.5
        d = min(max(t - 0.5, 0.0), 0.25) * 36.0 * (8.2 / 9.0)
        ar.location = (0, 0, -100 if hucum else 0)
        ar2.location = (0, d, 0 if hucum else -100)
        bpy.context.view_layer.update()
        e = kemik_dunya(ar2, "R_Middle1") if hucum else el
        if hucum:
            e = Vector((e.x, e.y + 0.55, 1.0))   # hücumda kesici öne doğru tutulur (oyun her karede hücum yönüne çevirir)
        g = min(t / 0.5, 1.0)
        parca["sert_lif"]["sonum"] = 0.0 if g < 0.3 else min(1.0, (g - 0.3) / 0.5)
        parca["sert_cekirdek"].scale = Vector((1, 1, 1)) * (0.35 + 0.65 * min(1.0, max(0.0, (g - 0.3) / 0.5))) * (1.0 if t < 0.75 else max(0.02, 1 - (t - 0.75) / 0.2))
        parca["sert_tel"]["yuru"] = 0.0 if t < 0.4 else min(2.0, (t - 0.4) / 0.25)
        parca["sert_tel"].hide_render = t > 0.95
        parca["sert_yer"].hide_render = t > 0.6
        parca["sert_yer"]["sonum"] = min(1.0, max(0.0, (t - 0.4) / 0.2))
        for n in ("sert_cekirdek", "sert_tel", "sert_lif"):
            parca[n].location = e
        if "ONI_el" in bpy.data.objects:
            bpy.data.objects["ONI_el"].location = e + Vector((0, 0.3, 0.2))
        parca["sert_kesik"].hide_render = t < 0.75 or t > 1.0
        parca["sert_kesik"]["yuru"] = min(2.0, (t - 0.75) / 0.05)
        parca["sert_kesik"]["sonum"] = max(0.0, (t - 0.8) / 0.2)
        parca["sert_centik"].hide_render = t < 0.75 or t > 1.15
        parca["sert_centik"]["sonum"] = max(0.0, (t - 0.85) / 0.3)
    ayar(480, 270)
    kamera((7.5, 0.0, 2.6), (0, 5.0, 0.8), lens=22)
    for gece in (False, True):
        sahne_isik(gece)
        etk = "gece" if gece else "gunduz"
        mavi_isik((0, 0, 1), 60 if gece else 20, "ONI_el")
        kamera((7.5, 0.0, 2.6), (0, 5.0, 0.8), lens=22)
        for i in range(16):        # normal hız: 60 kare/sn saatinde her 5. kare (0.083 sn)
            durum(i * 5 / 60.0)
            cek(os.path.join(tmpk, "n_%s_%02d.png" % (etk, i)))
        kamera((3.6, 6.4, 1.7), (0, 8.9, 1.0), lens=30)
        for i in range(16):        # %25 hız: oyun zamanında 1/240 sn adım (60 kare/sn oynatımın ardışık kareleri), temas çevresi
            durum(0.72 + i / 240.0)
            cek(os.path.join(tmpk, "y_%s_%02d.png" % (etk, i)))
    print("SERIT_HAZIR", tmpk)
