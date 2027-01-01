"""Inuzuka ninken - kaynaktan, sıfırdan Blender modelleri + iskelet + aksiyonlar.

Kaynaklar (refs/kopekler, Narutopedia):
  Akamaru_p1 / Aka            : yavru-küçük ninken: iri yuvarlak kafa (gövde boyunun ~%45'i), kısa burun, uzun sarkık kulak,
                                kapalı gülen göz, tepe tutamı, kabarık göğüs, kısa tombul bacak, yukarı kıvrık kuyruk.
  Akamaru_part_II / Kiba_&_Akamaru_in_Shippuden / Kiba_and_Akamaru_transform :
                                büyük ninken: iri, ağır gövde, geniş göğüs yelesi, çene altı "W" dudak çizgisi, kapalı çizgi göz,
                                dikenli tepe tutamı, uzun sarkık kahve kulak, bacaklarda tüy saçağı, kıvrık gür kuyruk.
  Double_headed_wolf / Double-Headed_Wolf / Three-Headed_Wolf :
                                Garō: bembeyaz dev kurt, tek gövde iki kalın boyun + iki uzun burunlu kurt başı, sivri dik kulak,
                                küçük kırmızı göz + siyah çatık kaş, açık çene sivri dişler, omuz/boyun dikenli yele, uzun bacak,
                                iri pati + siyah pençe, öne eğik saldırı duruşu, yukarı kıvrık gür kuyruk.
Kanon karakter kopyası değil: ırk / oran / tarz kaynaktan; renk oyunda boyanır (doku beyaz tabanlı, kulak ayrı malzeme).

Çalıştır:  blender -b --python plan/blender/assets/inuzuka_dogs.py -- build small|big|garo
           blender -b --python plan/blender/assets/inuzuka_dogs.py -- render small|big|garo
           python plan/blender/assets/inuzuka_dogs.py            (kaynak | model sayfaları, PIL)
Eksenler: Blender Z yukarı, ön +Y -> glTF/Godot +Y yukarı, ön -Z. 1 birim = 1 m. Model önce omuz yüksekliği = 1 birimde kurulur, sonra h ile ölçeklenir.
"""
import math, os, sys, random, json

ROOT_DIR = r"D:\Naruto 3D Game"
TMP = os.path.join(ROOT_DIR, "_tmp", "dogs")
OUT_GLB = os.path.join(ROOT_DIR, "_tmp", "assets", "glb", "dogs")
SHOTS = os.path.join(ROOT_DIR, "Ekran görüntüleri", "2026-12-16", "kopekler")
REFS = os.path.join(ROOT_DIR, "refs", "kopekler")
REN = os.path.join(TMP, "render")
FPS = 30

try:
    import bpy, bmesh
    from mathutils import Vector, Matrix, Quaternion
    from mathutils.bvhtree import BVHTree
    HAVE_BPY = True
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
except ImportError:
    HAVE_BPY = False


def V(*a):
    return Vector(a)


# ====================================================================== türler (ölçüler omuz yüksekliği h = 1 biriminde)
# Kaynak ölçümü (Akamaru_part_II.png, önden, piksel): yüz genişliği 340, ağız (dudak ∩) genişliği 230 = 0.68 yüz, burun yastığı 70 = 0.2 yüz,
# alın-çene 390, kulak boyu 460 = 1.2 x baş yüksekliği, kulak eni ~80 (kulak ~0.17 baş eni), göz arası 150 = 0.44 yüz.
SPECS = {
    # küçük ninken: kucak boyu yavru (oyunda 0.45 m omuz): yuvarlak iri baş, kısa namlu, geniş sarkık kulak
    "small": dict(h=0.45, B=0.70, w=1.40, d=1.55, leg=1.55, head=0.90, snout=0.12, mz=1.05, neck=0.20, neck_ang=58, ear="flop",
                  ear_len=0.78, ear_w=1.25, tail="curl", eyes="smile", heads=1, paw=1.35, crest=0.55, fluff=0.8, shag=0.35,
                  teeth=0.8, claws=False, jowl=0.35, tris=9000, tex=1024, tufts=300, chest=1.0),
    # büyük ninken: binilebilir (oyunda 1.3 m omuz): iri yuvarlak gövde, kısa-orta kare namlu, sarkık dudak, uzun taupe kulak
    "big": dict(h=1.3, B=1.00, w=1.60, d=1.55, leg=1.80, mz=1.25, head=0.62, snout=0.26, neck=0.24, neck_ang=50, ear="flop",
                ear_len=1.30, ear_w=1.0, tail="curl", eyes="line", heads=1, paw=1.3, crest=1.0, fluff=1.0, shag=0.9, teeth=1.0,
                claws=True, jowl=1.0, tris=16000, tex=2048, tufts=760, chest=1.12),
    # Garō: iki başlı dev kurt (oyunda 4.4 m omuz)
    "garo": dict(h=4.4, B=1.18, w=1.30, d=1.25, leg=1.40, mz=1.15, head=0.42, snout=0.55, neck=0.40, neck_ang=34, ear="prick",
                 ear_len=1.0, ear_w=1.0, tail="plume", eyes="wolf", heads=2, paw=1.25, crest=0.6, fluff=1.0, shag=1.0, teeth=1.25,
                 claws=True, jowl=0.0, mane=True, tris=24000, tex=2048, tufts=1100, stance="attack", chest=1.0, runS=0.80, runFlex=26.0),
}
# Santōrō (Jinjū Kongō Henge, kaynak refs/kopekler/Three-Headed_Wolf.png): Garō gövdesi + üç baş; ortadaki baş yüksek ve dik,
# yandaki iki baş alçak ve iki yana açık (oyunda 5.0 m omuz)
SPECS["santoro"] = dict(SPECS["garo"], h=5.0, heads=3, tufts=1300, tris=28000)
# FIT-BEGIN  kaynak karelere siluet uydurmasıyla bulunan biçim değerleri (_tmp/dogs/scripts/opt.py)
FIT = {
    'small': {'B': 1.03, 'w': 1.52, 'd': 1.65, 'leg': 1.55, 'head': 0.75, 'snout': 0.159, 'mz': 1.099, 'neck': 0.15, 'neck_ang': 58.0, 'ear_len': 0.9, 'ear_w': 1.173, 'crest': 0.477, 'tuck': 0.3, 'hfoot': 0.05, 'rear': -0.075, 'ruff': 1.0},
    'big': {'B': 1.07, 'w': 0.95, 'd': 0.9, 'chest': 1.2, 'leg': 1.15, 'head': 0.41, 'snout': 0.44, 'mz': 1.35, 'neck': 0.18, 'neck_ang': 39.0, 'ear_len': 1.45, 'ear_w': 1.0, 'crest': 0.7, 'tuck': 0.1, 'hfoot': 0.18, 'rear': 0.03, 'ruff': 0.85, 'paw': 0.9},
    'garo': {'B': 1.18, 'w': 1.3, 'd': 1.25, 'leg': 1.145, 'head': 0.46, 'snout': 0.55, 'mz': 1.15, 'neck': 0.45, 'neck_ang': 34.0, 'ear_len': 1.15, 'ear_w': 1.0, 'crest': 0.6, 'tuck': 0.2, 'hfoot': 0.0, 'rear': 0.0, 'ruff': 1.0},
}
for _k, _o in FIT.items():
    SPECS[_k].update(_o)
SPECS["santoro"].update(FIT["garo"])
# FIT-END
# Oyundaki 10 tüy rengi (godot/scripts/actors/inuzuka_models.gd COATS: gövde, alt/karın, kulak) - yalnız okundu
COATS = [((0.96, 0.93, 0.87), (1.0, 0.98, 0.94), (0.45, 0.32, 0.27)),
         ((0.15, 0.14, 0.16), (0.92, 0.9, 0.88), (0.08, 0.07, 0.08)),
         ((0.56, 0.56, 0.6), (0.94, 0.93, 0.92), (0.36, 0.36, 0.4)),
         ((0.58, 0.4, 0.26), (0.9, 0.8, 0.64), (0.3, 0.2, 0.14)),
         ((0.86, 0.72, 0.5), (0.98, 0.93, 0.82), (0.2, 0.15, 0.12)),
         ((0.74, 0.4, 0.2), (0.97, 0.94, 0.9), (0.5, 0.24, 0.12)),
         ((0.3, 0.3, 0.34), (0.7, 0.68, 0.66), (0.14, 0.13, 0.15)),
         ((0.36, 0.24, 0.18), (0.82, 0.62, 0.42), (0.16, 0.1, 0.08)),
         ((0.9, 0.86, 0.8), (1.0, 0.98, 0.95), (0.14, 0.13, 0.14)),
         ((0.7, 0.72, 0.78), (0.97, 0.97, 0.98), (0.24, 0.26, 0.34))]
COAT_NAMES = ["0 beyaz", "1 siyah/beyaz karin", "2 gri", "3 kahve", "4 krem", "5 kizil", "6 koyu gri", "7 koyu kahve",
              "8 kirik beyaz", "9 mavi-gri"]
C_INK = (0.10, 0.08, 0.09)
C_NOSE = (0.12, 0.10, 0.11)
C_MOUTH = (0.62, 0.22, 0.27)
C_TONGUE = (0.88, 0.45, 0.50)
C_TEETH = (0.97, 0.95, 0.88)
C_RED = (0.80, 0.12, 0.13)
C_IRIS = (0.20, 0.13, 0.10)
C_CLAW = (0.12, 0.10, 0.12)


def heads_of(sp):
    return [""] if sp["heads"] == 1 else (["_a", "_b"] if sp["heads"] == 2 else ["_a", "_c", "_b"])   # 3: sol, orta, sağ


def shade_of(c):
    """Renge uygun gölge tonu (yalnız çarpma değil): açık/beyaz tüyde soğuk gri-mavi, renkli tüyde koyulaşıp doygunlaşan sıcak ton,
    koyu tüyde hafif mavimsi. Oyundaki gölge de bu formülle (aynısı Godot'ta yazılabilir)."""
    import colorsys
    h_, s_, v_ = colorsys.rgb_to_hsv(*c)
    if s_ < 0.16:   # beyaz / gri / siyah: soğuk
        if v_ > 0.7:
            return colorsys.hsv_to_rgb(0.64, 0.10 + s_ * 0.3, v_ * 0.80)
        return colorsys.hsv_to_rgb(0.66, min(1.0, s_ + 0.08), v_ * 0.68 + 0.02)
    return colorsys.hsv_to_rgb((h_ - 0.018) % 1.0, min(1.0, s_ * 1.12 + 0.05), v_ * 0.68)


# ====================================================================== iskelet (h = 1 biriminde)
def landmarks(sp):
    B, w, d, Hd, Sn = sp["B"], sp["w"], sp["d"], sp["head"], sp["snout"]
    yS, yH = B / 2, -B / 2 + sp.get("rear", 0.0)     # rear: arka yarı (kalça, arka bacak, kuyruk) ileri
    L = {"yS": yS, "yH": yH}
    bones = []
    bones.append(("root", V(0, 0, 0), V(0, 0.15, 0), None))
    bones.append(("hips", V(0, yH - 0.04, 0.84), V(0, yH + 0.28, 0.88), "root"))
    bones.append(("spine1", V(0, yH + 0.28, 0.88), V(0, yS - 0.18, 0.92), "hips"))
    bones.append(("chest", V(0, yS - 0.18, 0.92), V(0, yS + 0.04, 0.94), "spine1"))
    hl = heads_of(sp)
    L["heads"] = {}
    for k, sfx in enumerate(hl):
        nl = sp["neck"]
        a = math.radians(sp["neck_ang"])
        if len(hl) == 3:   # Santōrō: yan başlar dışa açık ve alçak, orta baş dik ve yüksek
            xo = (-0.15, 0.0, 0.15)[k] * w
            xh = (-0.46, 0.0, 0.46)[k] * w
            if k == 1:
                a = math.radians(sp["neck_ang"] + 22)
                nl = sp["neck"] * 1.2
            else:
                a = math.radians(sp["neck_ang"] - 6)
        else:
            xo = 0.0 if len(hl) == 1 else (-0.11 if k == 0 else 0.11) * w
            xh = 0.0 if len(hl) == 1 else (-0.33 if k == 0 else 0.33) * w
        nb = V(xo, yS + 0.04, 0.90)
        dn = V(0, math.cos(a), math.sin(a))
        mid = nb + dn * (nl * 0.5) + V((xh - xo) * 0.5, 0, 0)
        hb = nb + dn * nl + V(xh - xo, 0, 0)
        C = hb + V(0, 0.30 * Hd, 0.10 * Hd)
        M0 = C + V(0, 0.28 * Hd, -0.12 * Hd)
        NT = C + V(0, Hd * (0.42 + Sn), -0.15 * Hd)
        JH = C + V(0, 0.02 * Hd, -0.22 * Hd)
        JT = C + V(0, Hd * (0.34 + Sn * 0.92), -0.30 * Hd)
        H = dict(nb=nb, mid=mid, hb=hb, C=C, M0=M0, NT=NT, JH=JH, JT=JT, Hd=Hd)
        L["heads"][sfx] = H
        bones.append(("neck_1" + sfx, nb, mid, "chest"))
        bones.append(("neck_2" + sfx, mid, hb, "neck_1" + sfx))
        bones.append(("head" + sfx, hb, NT, "neck_2" + sfx))
        bones.append(("jaw" + sfx, JH, JT, "head" + sfx))
        for s, sx in (("R", 1), ("L", -1)):
            if sp["ear"] == "flop":     # başa yaslı sarkık kulak: kök kafatası yanı-üstü, uç çene altı
                er = C + V(sx * 0.42 * Hd, -0.05 * Hd, 0.20 * Hd)
                e1 = er + V(sx * 0.08 * Hd, 0.04 * Hd, -0.34 * Hd * sp["ear_len"])
                e2 = e1 + V(-sx * 0.01 * Hd, 0.03 * Hd, -0.40 * Hd * sp["ear_len"])
            else:
                er = C + V(sx * 0.22 * Hd, -0.06 * Hd, 0.30 * Hd)
                e1 = er + V(sx * 0.07 * Hd, -0.03 * Hd, 0.20 * Hd * sp["ear_len"])
                e2 = e1 + V(sx * 0.03 * Hd, -0.02 * Hd, 0.20 * Hd * sp["ear_len"])
            H["ear" + s] = (er, e1, e2)
            bones.append(("ear%s.%s_1" % (sfx, s), er, e1, "head" + sfx))
            bones.append(("ear%s.%s_2" % (sfx, s), e1, e2, "ear%s.%s_1" % (sfx, s)))
            ck = C + V(sx * 0.30 * Hd, 0.12 * Hd, -0.30 * Hd)
            H["cheek" + s] = ck
            bones.append(("cheek%s.%s" % (sfx, s), ck, ck + V(sx * 0.04 * Hd, -0.06 * Hd, -0.14 * Hd), "head" + sfx))
    tb = V(0, yH - 0.12, 0.86)
    if sp["tail"] == "curl":
        steps = [V(0, -0.07, 0.13), V(0, -0.01, 0.13), V(0, 0.07, 0.08), V(0, 0.09, -0.02)]
    else:
        steps = [V(0, -0.12, 0.08), V(0, -0.12, 0.10), V(0, -0.08, 0.13), V(0, -0.02, 0.14)]
    tp = [tb]
    for st in steps:
        tp.append(tp[-1] + st)
    L["tail"] = tp
    for i in range(4):
        bones.append(("tail_%d" % (i + 1), tp[i], tp[i + 1], "hips" if i == 0 else "tail_%d" % i))
    for s, sx in (("R", 1), ("L", -1)):
        cw = sx * w
        SC = V(0.10 * cw, yS - 0.10, 0.98)
        SJ = V(0.15 * cw, yS + 0.08, 0.66)
        EL = V(0.15 * cw, yS - 0.07, 0.42)
        CA = V(0.14 * cw, yS + 0.02, 0.13)
        FT = V(0.14 * cw, yS + 0.04, 0.035)
        FP = V(0.14 * cw, yS + 0.13 * sp["paw"] * 0.85, 0.02)
        fs_ = sx * sp.get("pose_f", 0.0)    # yalnız siluet uydurma: kaynak karedeki adım duruşu (dinlenme pozuna girmez)
        EL, CA, FT, FP = EL + V(0, fs_ * 0.5, 0), CA + V(0, fs_, 0), FT + V(0, fs_, 0), FP + V(0, fs_, 0)
        L["fl" + s] = (SC, SJ, EL, CA, FT, FP)
        bones += [("fl_scap." + s, SC, SJ, "chest"), ("fl_upper." + s, SJ, EL, "fl_scap." + s),
                  ("fl_fore." + s, EL, CA, "fl_upper." + s), ("fl_meta." + s, CA, FT, "fl_fore." + s),
                  ("fl_paw." + s, FT, FP, "fl_meta." + s)]
        HJ = V(0.13 * cw, yH + 0.00, 0.80)
        ST = V(0.15 * cw, yH + 0.16, 0.50)
        hf = sp.get("hfoot", 0.0)      # arka ayak ileri(+)/geri(-) duruşu
        ST = ST + V(0, hf * 0.5, 0)
        HK = V(0.14 * cw, yH - 0.10 + hf, 0.24)
        MT = V(0.14 * cw, yH - 0.06 + hf, 0.035)
        HP = V(0.14 * cw, yH + 0.04 * sp["paw"] + hf, 0.02)
        hs_ = sx * sp.get("pose_h", 0.0)
        ST, HK, MT, HP = ST + V(0, hs_ * 0.5, 0), HK + V(0, hs_, 0), MT + V(0, hs_, 0), HP + V(0, hs_, 0)
        L["hl" + s] = (HJ, ST, HK, MT, HP)
        bones += [("hl_thigh." + s, HJ, ST, "hips"), ("hl_shin." + s, ST, HK, "hl_thigh." + s),
                  ("hl_meta." + s, HK, MT, "hl_shin." + s), ("hl_paw." + s, MT, HP, "hl_meta." + s)]
    return L, bones


# ====================================================================== maske malzemeleri (pişirme kaynağı)
# Gövde dokusu renk-bağımsız maske: R = gölge payı (kıvrım + seyrek tüy çizgisi), G = alt/karın rengi payı, B = mürekkep çizgi.
def mat_mask(name, under=0.0, streak=0.55, ink=0.0, thr=0.80):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; Lk = nt.links
    b = N["Principled BSDF"]
    cc = N.new("ShaderNodeCombineColor")
    if streak > 0:
        tc = N.new("ShaderNodeTexCoord")
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0, 40.0, 1.0)
        Lk.new(tc.outputs["UV"], mp.inputs["Vector"])
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 1.0
        Lk.new(mp.outputs[0], nz.inputs["Vector"])
        r1 = N.new("ShaderNodeValToRGB"); r1.color_ramp.interpolation = 'CONSTANT'
        r1.color_ramp.elements[0].color = (0, 0, 0, 1)
        r1.color_ramp.elements[1].position = thr; r1.color_ramp.elements[1].color = (streak, streak, streak, 1)
        Lk.new(nz.outputs["Fac"], r1.inputs[0])
        Lk.new(r1.outputs[0], cc.inputs[0])
    else:
        cc.inputs[0].default_value = 0.0
    cc.inputs[1].default_value = under
    cc.inputs[2].default_value = ink
    Lk.new(cc.outputs[0], b.inputs["Base Color"])
    return m


def save_mask(name, arr):
    """Maske: değerler doğrudan (renk dönüşümü yok)."""
    import numpy as np
    h_, w_ = arr.shape[:2]
    img = bpy.data.images.new(name, w_, h_, alpha=False)
    img.colorspace_settings.name = 'Non-Color'
    a = np.ones((h_, w_, 4), np.float32); a[..., :3] = np.clip(arr, 0, 1)
    img.pixels = a.ravel()
    p = os.path.join(TMP, "tex", name + ".png")
    img.filepath_raw = p; img.file_format = 'PNG'; img.save()
    return p


def save_srgb(name, arr, folder=None):
    import numpy as np
    h_, w_ = arr.shape[:2]
    img = bpy.data.images.new(name, w_, h_, alpha=False)
    a = np.ones((h_, w_, 4), np.float32)
    a[..., :3] = np.clip(arr, 0, 1)      # bayt görüntü: değerler olduğu gibi (sRGB) yazılır
    img.pixels = a.ravel()
    p = os.path.join(folder or os.path.join(TMP, "tex"), name + ".png")
    img.filepath_raw = p; img.file_format = 'PNG'; img.save()
    return p


def compose_coat(mask, coat, dark=False):
    """maske -> renkli doku (sRGB). dark=True: gölge tarafı görüntüsü (toon karanlık yüz)."""
    import numpy as np
    body, under = np.array(coat[0]), np.array(coat[1])
    R, Gm, Bm = mask[..., 0:1], mask[..., 1:2], mask[..., 2:3]
    col = body * (1 - Gm) + under * Gm
    sb, su = np.array(shade_of(coat[0])), np.array(shade_of(coat[1]))
    sh = sb * (1 - Gm) + su * Gm
    if not dark:
        out = col * (1 - R) + sh * R
    else:
        ssb, ssu = np.array(shade_of(shade_of(coat[0]))), np.array(shade_of(shade_of(coat[1])))
        out = sh * (1 - R * 0.7) + (ssb * (1 - Gm) + ssu * Gm) * R * 0.7
    ink = np.array(C_INK)
    return out * (1 - Bm) + ink * Bm


def compose_ear(mask, coat, dark=False):
    import numpy as np
    body, ear = np.array(coat[0]), np.array(coat[2])
    R = mask[..., 0:1]
    col = body * (1 - R) + ear * R
    if dark:
        col = np.array(shade_of(coat[0])) * (1 - R) + np.array(shade_of(coat[2])) * R
    return col


def mat_img(name, path):
    return G.mat_tex(name, path)


# ====================================================================== yüksek parçalar (gövde birleşimi için)
def muzzle_rads(sp, Hd):
    mr = [(0.25 * Hd, 0.20 * Hd), (0.22 * Hd, 0.175 * Hd), (0.18 * Hd, 0.15 * Hd)]
    if sp["eyes"] == "wolf":
        mr = [(0.21 * Hd, 0.19 * Hd), (0.15 * Hd, 0.14 * Hd), (0.10 * Hd, 0.10 * Hd)]
    mz = sp.get("mz", 1.0)
    return [(a_ * mz, b_ * (1 + (mz - 1) * 0.5)) for a_, b_ in mr]


def muzzle_bottom(sp, H, t):
    """namlu alt yüzü z (t: M0 -> NT)"""
    Hd = H["Hd"]
    mr = muzzle_rads(sp, Hd)
    zc = H["M0"].z + (H["NT"].z - H["M0"].z) * t
    rz = mr[0][1] + (mr[2][1] - mr[0][1]) * t if t < 1 else mr[2][1]
    return zc - rz


def boxify(bm, A, Bp, rads, n=3.0):
    """namlu kesitini süper elipse çevir (kare kesimli namlu)"""
    ax = (Bp - A); Lm = ax.length; ax.normalize()
    side = V(1, 0, 0)
    up = ax.cross(side).normalized()
    if up.z < 0:
        up = -up
    for v in bm.verts:
        o = v.co - A
        t = max(0.0, min(1.0, o.dot(ax) / Lm))
        k_ = t * (len(rads) - 1)
        i0 = min(int(k_), len(rads) - 2); f = k_ - i0
        rx = rads[i0][0] * (1 - f) + rads[i0 + 1][0] * f
        rz = rads[i0][1] * (1 - f) + rads[i0 + 1][1] * f
        c = A + ax * o.dot(ax)
        pp = v.co - c
        u = pp.dot(side) / rx; w_ = pp.dot(up) / rz
        rho = math.hypot(u, w_)
        if rho < 1e-6:
            continue
        cu, sw = u / rho, w_ / rho
        k = (abs(cu) ** n + abs(sw) ** n) ** (-1.0 / n)
        v.co = c + side * (pp.dot(side) * k) + up * (pp.dot(up) * k) + ax * 0
    return bm


def build_high(sp, L, col, mats):
    m_coat, m_under = mats["coat"], mats["under"]
    w, d = sp["w"], sp["d"]
    yS, yH = L["yS"], L["yH"]
    parts = []

    def add(o, bones):
        parts.append((o, bones))
        return o
    LS = 0.05
    LG = sp.get("leg", 1.0)
    ch = sp.get("chest", 1.0)
    # gövde: yuvarlak, dolgun; göğüs derin (dirsek göğüs altında kalır)
    tp = [V(0, yH - 0.17, 0.80), V(0, yH + 0.02, 0.81), V(0, yH + 0.34, 0.80), V(0, yS - 0.14, 0.76 - 0.03 * (ch - 1)),
          V(0, yS + 0.06, 0.73 - 0.04 * (ch - 1)), V(0, yS + 0.18, 0.70)]
    tr = [(0.14 * w, 0.13 * d), (0.18 * w, 0.18 * d), (0.17 * w, 0.17 * d), (0.20 * w, 0.25 * d * ch), (0.19 * w, 0.25 * d * ch),
          (0.12 * w, 0.16 * d)]
    tk = sp.get("tuck", 0.0)            # bel çekikliği (karın arkaya doğru yükselir)
    tp[1] = tp[1] + V(0, 0, 0.05 * tk); tp[2] = tp[2] + V(0, 0, 0.035 * tk)
    tr[1] = (tr[1][0], tr[1][1] * (1 - 0.35 * tk)); tr[2] = (tr[2][0], tr[2][1] * (1 - 0.28 * tk))
    add(G.tube("hp_torso", tp, tr, ref=V(1, 0, 0), ring=28, sub=4, col=col, mat=m_coat, line_space=LS, cap0=0.9, cap1=0.7),
        ["hips", "spine1", "chest"])
    add(G.ellipsoid("hp_belly", V(0, -0.02 + 0.10 * tk, 0.83 - 0.17 * d * ch + 0.02 * tk), (0.12 * w, 0.30 * (1 - 0.3 * tk), 0.06 * d), mat=m_under, col=col),
        ["spine1", "chest"])
    for s, sx in (("R", 1), ("L", -1)):
        SC, SJ, EL, CA, FT, FP = L["fl" + s]
        HJ, ST, HK, MT, HP = L["hl" + s]
        # omuz kası (yuvarlak, düz levha değil)
        add(G.ellipsoid("hp_shoulder." + s, SJ + V(-sx * 0.01, -0.02, 0.05), (0.10 * w, 0.13, 0.15 * d), mat=m_coat, col=col),
            ["fl_scap." + s, "fl_upper." + s])
        add(G.tube("hp_fleg." + s, [SJ + V(0, 0.01, 0.07), SJ, (SJ + EL) / 2 + V(0, 0.02, 0), EL + V(0, 0.03, 0.02), (EL + CA) / 2, CA, FT],
                   [(0.075 * w * LG, 0.09 * LG), (0.07 * w * LG, 0.085 * LG), (0.06 * w * LG, 0.07 * LG), (0.05 * w * LG, 0.052 * LG),
                    (0.045 * w * LG, 0.045 * LG), (0.04 * w * LG, 0.042 * LG), (0.04 * w * LG, 0.038 * LG)],
                   ref=V(1, 0, 0), ring=16, sub=3, col=col, mat=m_coat, line_space=LS),
            ["fl_upper." + s, "fl_fore." + s, "fl_meta." + s])
        add(G.ellipsoid("hp_haunch." + s, V(sx * 0.13 * w, yH + 0.05, 0.66), (0.10 * w, 0.18, 0.20 * d), mat=m_coat, col=col),
            ["hl_thigh." + s, "hips"])
        add(G.tube("hp_hleg." + s, [HJ + V(0, -0.02, 0.06), HJ, ST, (ST + HK) / 2, HK, MT],
                   [(0.10 * w * LG, 0.13 * LG), (0.10 * w * LG, 0.12 * LG), (0.06 * w * LG, 0.075 * LG), (0.05 * w * LG, 0.05 * LG),
                    (0.04 * w * LG, 0.048 * LG), (0.038 * w * LG, 0.038 * LG)], ref=V(1, 0, 0), ring=16, sub=3, col=col, mat=m_coat,
                   line_space=LS),
            ["hl_thigh." + s, "hl_shin." + s, "hl_meta." + s])
        for leg, tip, base_, bn in (("f", FP, FT, "fl_paw." + s), ("h", HP, MT, "hl_paw." + s)):
            pw = sp["paw"]
            c = base_ + (tip - base_) * 0.45 + V(0, 0, 0.012)
            add(G.ellipsoid("hp_paw%s.%s" % (leg, s), c, (0.05 * w * pw * 0.9, 0.065 * pw, 0.03 * pw), mat=m_coat, col=col),
                [bn, bn.replace("paw", "meta")])
            for t_ in range(4):
                ox = (-0.75 + 0.5 * t_) * 0.034 * pw * w
                oy = (0.05 - 0.012 * abs(t_ - 1.5)) * pw
                add(G.ellipsoid("hp_toe%s%d.%s" % (leg, t_, s), c + V(ox, oy, -0.006), (0.016 * pw, 0.02 * pw, 0.018 * pw),
                                mat=m_coat, col=col, seg=12), [bn])
    add(G.ellipsoid("hp_ruff", V(0, yS + 0.13 * sp.get("ruff", 1.0), 0.64 + 0.06 * (1 - sp.get("ruff", 1.0))), (0.16 * w, 0.11 * sp.get("ruff", 1.0), 0.19 * d * (0.8 + 0.3 * sp["fluff"]) * sp.get("ruff", 1.0)), mat=m_under, col=col),
        ["chest"])
    tl = L["tail"]
    tr_ = 0.05 if sp["tail"] == "curl" else 0.065
    add(G.tube("hp_tail", [tl[0] + V(0, 0.04, -0.01)] + tl[1:], [(tr_ * 0.9, tr_ * 0.9), (tr_, tr_), (tr_ * 1.05, tr_ * 1.05),
                                                                 (tr_ * 0.9, tr_ * 0.9), (tr_ * 0.6, tr_ * 0.6)],
               ref=V(1, 0, 0), ring=14, sub=3, col=col, mat=m_coat, line_space=LS, cap1=0.9),
        ["tail_1", "tail_2", "tail_3", "tail_4"])
    for sfx, H in L["heads"].items():
        Hd = H["Hd"]
        nw = 1.0 if sp["heads"] == 1 else 0.85
        # kalın boyun: başa genişleyerek bağlanır
        add(G.tube("hp_neck" + sfx, [H["nb"] + V(0, -0.08, -0.05), H["nb"], H["mid"], H["hb"] + V(0, 0.08 * Hd, 0)],
                   [(0.16 * w * nw, 0.18 * nw), (0.155 * w * nw, 0.17 * nw), (0.14 * nw * w, 0.14 * nw), (0.36 * Hd, 0.32 * Hd)],
                   ref=V(1, 0, 0), ring=20, sub=3, col=col, mat=m_coat, line_space=LS),
            ["neck_1" + sfx, "neck_2" + sfx])
        C = H["C"]
        wide = 1.06 if sp["eyes"] != "wolf" else 1.0
        add(G.ellipsoid("hp_skull" + sfx, C, (0.42 * Hd * wide, 0.42 * Hd, 0.38 * Hd), mat=m_coat, col=col, seg=28), ["head" + sfx])
        # geniş yüksek alın (stop): namlu üstünden belirgin basamak
        add(G.ellipsoid("hp_brow" + sfx, C + V(0, 0.16 * Hd, 0.13 * Hd), (0.34 * Hd * wide, 0.26 * Hd, 0.27 * Hd), mat=m_coat, col=col),
            ["head" + sfx])
        for s, sx in (("R", 1), ("L", -1)):
            add(G.ellipsoid("hp_cheek%s.%s" % (sfx, s), C + V(sx * 0.23 * Hd, 0.14 * Hd, -0.13 * Hd), (0.18 * Hd, 0.21 * Hd, 0.18 * Hd),
                            mat=m_coat, col=col), ["head" + sfx])
        M0, NT = H["M0"], H["NT"]
        mr = muzzle_rads(sp, Hd)
        mm = (M0 + NT) * 0.5
        bm = G.tube("hp_muzzle" + sfx, [M0, mm, NT - V(0, 0.03 * Hd, 0)], mr, ref=V(1, 0, 0), ring=24, sub=3, line_space=LS,
                    cap0=0.6, cap1=0.22 if sp["eyes"] != "wolf" else 0.5, ret_bm=True)
        if sp["eyes"] != "wolf":
            boxify(bm, M0, NT - V(0, 0.03 * Hd, 0), mr, n=3.0)
        add(G.obj_from_bm("hp_muzzle" + sfx, bm, [m_under], col), ["head" + sfx])
        # sarkık dudak (jowl): namlu yanlarından aşağı, kaynaktaki ∩ ağız
        if sp.get("jowl", 0) > 0:
            j = sp["jowl"]
            for s, sx in (("R", 1), ("L", -1)):
                jc = M0 + (NT - M0) * 0.42 + V(sx * mr[1][0] * 0.78, 0, -mr[1][1] * (0.78 + 0.25 * j))
                add(G.ellipsoid("hp_jowl%s.%s" % (sfx, s), jc, (0.10 * Hd * sp["mz"], 0.21 * Hd, 0.07 * Hd + 0.06 * Hd * j), mat=m_under,
                                col=col), ["head" + sfx])
        if sp["eyes"] == "wolf":
            for s, sx in (("R", 1), ("L", -1)):
                add(G.ellipsoid("hp_browr%s.%s" % (sfx, s), C + V(sx * 0.17 * Hd, 0.30 * Hd, 0.17 * Hd), (0.11 * Hd, 0.08 * Hd, 0.06 * Hd),
                                mat=m_coat, col=col), ["head" + sfx])
    return parts


def proj(bvh, p, out_dir, lift):
    o = p + out_dir.normalized() * 0.5
    hit = bvh.ray_cast(o, -out_dir.normalized(), 1.0)
    if hit[0] is None:
        return p, out_dir.normalized()
    return hit[0] + hit[1] * lift, hit[1]


def decals(sp, L, bvh, col, mats):
    """Mürekkep çizgileri (maskede B): ∩ dudak + burun altı çizgisi, çatık kaş. Gözler ayrı nesne (kapalı/açık şekil anahtarı)."""
    out = []
    ink = mats["ink"]

    def line(name, pts_, r, od, lift):
        P = [proj(bvh, p, od, lift)[0] for p in pts_]
        out.append(G.tube(name, P, [(r, r)] * len(P), ref=V(0, 0, 1), ring=8, sub=3, col=col, mat=ink, cap0=0.5, cap1=0.5))
    for sfx, H in L["heads"].items():
        Hd, C, NT, M0 = H["Hd"], H["C"], H["NT"], H["M0"]
        mr = muzzle_rads(sp, Hd)
        if sp["eyes"] != "wolf":
            nb_ = NT + V(0, 0, -0.10 * Hd)
            zl = muzzle_bottom(sp, H, 0.85) - 0.02 * Hd
            line("dc_philtrum" + sfx, [nb_, V(NT.x, NT.y, zl + 0.01 * Hd)], 0.012 * Hd, V(0, 1, 0), 0.004 * Hd)
            for s, sx in (("R", 1), ("L", -1)):
                j = sp.get("jowl", 0)
                xw = mr[2][0]
                pts_ = [V(NT.x, NT.y, zl + 0.01 * Hd), V(NT.x + sx * xw * 0.45, NT.y, zl + 0.012 * Hd),
                        V(NT.x + sx * xw * 0.85, NT.y - 0.05 * Hd, zl - 0.02 * Hd * (1 + j)),
                        M0 + (NT - M0) * 0.55 + V(sx * mr[1][0] * 1.0, 0, -mr[1][1] * (1.0 + 0.45 * j)),
                        M0 + (NT - M0) * 0.25 + V(sx * mr[0][0] * 0.95, 0, -mr[0][1] * (1.0 + 0.3 * j))]
                line("dc_lip%s.%s" % (sfx, s), pts_, 0.013 * Hd, V(sx * 0.6, 1, -0.3), 0.004 * Hd)
                if sp["eyes"] == "line":   # çatık V kaş: iç uç aşağıda
                    ec = C + V(sx * 0.20 * Hd, 0.33 * Hd, 0.10 * Hd)
                    line("dc_brow%s.%s" % (sfx, s), [ec + V(sx * 0.01 * Hd, 0, 0.07 * Hd), ec + V(-sx * 0.07 * Hd, 0, 0.04 * Hd)],
                         0.016 * Hd, V(sx * 0.4, 1, 0.3), 0.004 * Hd)
        else:
            for s, sx in (("R", 1), ("L", -1)):
                ec = C + V(sx * 0.20 * Hd, 0.33 * Hd, 0.10 * Hd)
                side = V(1, -sx * 0.45, 0).normalized() * sx
                line("dc_brow%s.%s" % (sfx, s), [ec + side * (t * 0.12 * Hd) + V(0, 0, (0.10 + 0.04 * t) * Hd) for t in (-1, 0, 1)],
                     0.02 * Hd, V(sx * 0.55, 1.0, 0.25), 0.004 * Hd)
                mb = M0 + (NT - M0) * 0.15
                lip = [NT + V(sx * 0.02 * Hd, -0.03 * Hd, -0.10 * Hd), NT + V(sx * 0.07 * Hd, -0.12 * Hd, -0.15 * Hd),
                       (NT + mb) * 0.5 + V(sx * 0.14 * Hd, 0, -0.17 * Hd), mb + V(sx * 0.2 * Hd, 0, -0.16 * Hd)]
                line("dc_lip%s.%s" % (sfx, s), lip, 0.011 * Hd, V(sx * 1.0, 0.15, -0.2), 0.004 * Hd)
    return out


# ====================================================================== gövde: birleşim -> voksel -> sadeleştir -> UV -> maske pişir
def bake_mask(body, sources, sp, name):
    import numpy as np
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.light_settings.distance = 0.035
    T = sp["tex"]
    img = bpy.data.images.new(name + "_m", T, T, alpha=False, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    ao = bpy.data.images.new(name + "_ao", T, T, alpha=False, float_buffer=True)
    ao.colorspace_settings.name = 'Non-Color'
    m = bpy.data.materials.new("M_bake"); m.use_nodes = True
    n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = img; m.node_tree.nodes.active = n
    body.data.materials.clear(); body.data.materials.append(m)
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in sources:
        o.select_set(True)
    body.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_selected_to_active=True, cage_extrusion=0.012,
                        max_ray_distance=0.04, margin=8)
    n.image = ao
    for o in sources:
        o.select_set(False)
        o.hide_render = True
    sc.cycles.samples = 48
    bpy.ops.object.bake(type='AO', use_selected_to_active=False, margin=8)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(T, T, 4)[..., :3].copy()
    o_ = np.array(ao.pixels[:], dtype=np.float32).reshape(T, T, 4)[..., 0]
    crease = 1.0 - np.clip((o_ - 0.30) / 0.08, 0, 1)
    a[..., 0] = np.maximum(a[..., 0], crease * 0.75)
    return a, save_mask(name + "_mask", a)


def make_body(sp, parts, hcol, gcol, name):
    bm = bmesh.new()
    for o, _ in parts:
        bm.from_mesh(o.data)
    uni = G.obj_from_bm("dog_union", bm, (), hcol)
    mr = uni.modifiers.new("rm", 'REMESH'); mr.mode = 'VOXEL'; mr.voxel_size = 0.0085; mr.adaptivity = 0.0
    ms = uni.modifiers.new("sm", 'SMOOTH'); ms.factor = 0.5; ms.iterations = 3
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(uni.evaluated_get(dg))
    nt = sum(len(p.vertices) - 2 for p in me.polygons)
    body = bpy.data.objects.new(name + "_body", me); gcol.objects.link(body)
    md = body.modifiers.new("dec", 'DECIMATE'); md.ratio = min(1.0, sp["tris"] / nt); md.use_symmetry = True
    md.symmetry_axis = 'X'
    body.modifiers.new("tri", 'TRIANGULATE')
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
    body.modifiers.clear(); body.data = me2; bpy.data.meshes.remove(me)
    for p in body.data.polygons:
        p.use_smooth = True
    bpy.data.objects.remove(uni)
    bpy.context.view_layer.objects.active = body
    for o in bpy.context.view_layer.objects:
        o.select_set(o == body)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004)
    bpy.ops.object.mode_set(mode='OBJECT')
    return body


# ====================================================================== ayrı parçalar
class Multi:
    """Tek nesnede çok parça; her parçanın köşe aralığı bir kemiğe ya da ağırlık tarifine bağlanır."""
    def __init__(self):
        self.bm = bmesh.new()
        self.uvl = self.bm.loops.layers.uv.new("UVMap")
        self.ranges = []
        self.extra = []

    def add_bm(self, b2, bone, extra=None):
        n0 = len(self.bm.verts)
        me = bpy.data.meshes.new("t"); b2.to_mesh(me); b2.free()
        self.bm.from_mesh(me); bpy.data.meshes.remove(me)
        self.ranges.append((n0, len(self.bm.verts), bone))
        self.extra.append(extra)

    def obj(self, name, mats, col):
        o = G.obj_from_bm(name, self.bm, mats, col)
        for p in o.data.polygons:
            p.use_smooth = True
        return o


class BodyUV:
    """gövde köşesi -> UV; tutam / çene gövde dokusunu (aynı maske, aynı renk) paylaşır"""
    def __init__(self, body):
        from mathutils.kdtree import KDTree
        me = body.data
        uvl = me.uv_layers.active.data
        self.uv = {}
        for p in me.polygons:
            for li in p.loop_indices:
                self.uv.setdefault(me.loops[li].vertex_index, tuple(uvl[li].uv))
        self.kd = KDTree(len(me.vertices))
        for v in me.vertices:
            self.kd.insert(v.co, v.index)
        self.kd.balance()

    def at(self, p):
        co, i, dd = self.kd.find(p)
        return self.uv.get(i, (0.5, 0.5))


def set_uv_by(o, fn_vertex):
    me = o.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uvl = me.uv_layers.active.data
    for p in me.polygons:
        for li in p.loop_indices:
            uvl[li].uv = fn_vertex(me.loops[li].vertex_index)


def tube_bm(pts, rads, ref, ring=12, sub=3, cap0=0.6, cap1=0.6):
    circ = sum(math.pi * (r[0] + r[1]) for r in rads) / len(rads)
    return G.tube("x", pts, rads, ref=ref, ring=ring, sub=sub, cap0=cap0, cap1=cap1, line_space=circ * 10, ret_bm=True)


def leaf_ear(path, n_out, W, th, kind, cup, NS=9, NT_=16):
    """Yaprak biçimli ince kulak: path (kök->uç) boyunca, en (W), kalınlık lens (th), alt uç yuvarlak (flop) ya da sivri (prick).
    UV: dış yüz u 0..0.5, iç yüz 0.5..1; v = boy. Dönüş: bm, maske fonksiyonu için (s, t, yüz) bilgisi uv'de."""
    P = G.catmull([p.copy() for p in path], 6)
    arcs = [0.0]
    for i in range(1, len(P)):
        arcs.append(arcs[-1] + (P[i] - P[i - 1]).length)
    Ltot = arcs[-1]

    def at(t):
        x = t * Ltot
        for i in range(1, len(P)):
            if arcs[i] >= x:
                f = (x - arcs[i - 1]) / max(1e-9, arcs[i] - arcs[i - 1])
                return P[i - 1].lerp(P[i], f), (P[i] - P[i - 1]).normalized()
        return P[-1], (P[-1] - P[-2]).normalized()

    def hw(t):
        if kind == "flop":
            if t < 0.74:
                return W * (0.55 + 0.45 * min(1.0, t / 0.35))
            return W * math.sqrt(max(0.0, 1 - ((t - 0.74) / 0.26) ** 2))
        return W * max(0.0, (1 - t)) ** 0.85 * (1.0 if t > 0.05 else 0.9)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grid = {}
    for side in (0, 1):
        for j in range(NT_ + 1):
            t = j / NT_
            c, tg = at(t)
            nrm = (n_out - tg * n_out.dot(tg)).normalized()
            acr = tg.cross(nrm).normalized()
            for i in range(NS + 1):
                s = -1 + 2 * i / NS
                wv = hw(t)
                thick = th * (1 - 0.75 * s * s) * (1 - 0.5 * t)
                off = nrm * (thick * (0.5 if side == 0 else -0.5) - cup * W * s * s)
                grid[(side, j, i)] = bm.verts.new(c + acr * (s * wv) + off)
    faces = []
    for side in (0, 1):
        for j in range(NT_):
            for i in range(NS):
                q = [grid[(side, j, i)], grid[(side, j, i + 1)], grid[(side, j + 1, i + 1)], grid[(side, j + 1, i)]]
                if side == 1:
                    q = q[::-1]
                f = bm.faces.new(q)
                for lp, (jj, ii) in zip(f.loops, [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)] if side == 0 else
                                        [(j + 1, i), (j + 1, i + 1), (j, i + 1), (j, i)]):
                    lp[uvl].uv = ((ii / NS) * 0.5 + 0.5 * side, jj / NT_)
    # kenar (rim) dikişi: iki yüz arası
    for j in range(NT_):
        for i in (0, NS):
            q = [grid[(0, j, i)], grid[(0, j + 1, i)], grid[(1, j + 1, i)], grid[(1, j, i)]]
            if i == NS:
                q = q[::-1]
            f = bm.faces.new(q)
            for lp in f.loops:
                lp[uvl].uv = (0.0 if i == 0 else 0.499, 0.5)
    for i in range(NS):
        q = [grid[(0, 0, i)], grid[(1, 0, i)], grid[(1, 0, i + 1)], grid[(0, 0, i + 1)]]
        f = bm.faces.new(q)
        for lp in f.loops:
            lp[uvl].uv = (0.0, 0.0)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=W * 0.004)
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def ear_mask(T=256, kind="flop"):
    """kulak maskesi R: 1 = kulak rengi, 0 = tüy rengi çerçeve. Flop: dış yüzde çerçeveli taupe/kahve, iç yüz kulak rengi.
    Prick: ön (iç) yüz kulak rengi + tüy çerçeve, arka yüz tüy rengi."""
    import numpy as np
    a = np.zeros((T, T, 3), np.float32)
    u = (np.arange(T) + 0.5) / T
    U, Vv = np.meshgrid(u, u)
    s = np.where(U < 0.5, U / 0.5, (U - 0.5) / 0.5) * 2 - 1
    t = Vv
    if kind == "flop":
        lim = np.where(t < 0.74, 0.70, 0.70 * np.sqrt(np.clip(1 - ((t - 0.74) / 0.24) ** 2, 0, 1)))
        inside = (np.abs(s) < lim) & (t > 0.10) & (t < 0.96)
        outer = U < 0.5
        a[..., 0] = np.where(outer, inside.astype(np.float32), 0.9)
    else:
        inside = (np.abs(s) < 0.62 * (1 - t) ** 0.85) & (t < 0.85)
        front = U < 0.5
        a[..., 0] = np.where(front, inside.astype(np.float32), 0.0)
    return a


def build_parts(sp, L, col, body, mats, key):
    """kulak, göz, burun, alt çene + dil + ağız içi, diş, pençe, tüy tutamları"""
    out = []
    buv = BodyUV(body)
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    # ---- kulaklar
    ear = Multi()
    for sfx, H in L["heads"].items():
        Hd = H["Hd"]
        for s, sx in (("R", 1), ("L", -1)):
            er, e1, e2 = H["ear" + s]
            if sp["ear"] == "flop":
                path = [er + V(0, 0, 0.05 * Hd), er, e1, (e1 + e2) / 2, e2]
                b2 = leaf_ear(path, V(sx, 0, 0), 0.17 * Hd * sp["ear_w"], 0.05 * Hd, "flop", 0.10)
            else:
                path = [er - (e1 - er).normalized() * 0.05 * Hd, er, e1, e2]
                b2 = leaf_ear(path, V(sx * 0.45, 1, 0).normalized(), 0.15 * Hd * sp["ear_w"], 0.05 * Hd, "prick", -0.18)
            ear.add_bm(b2, ("SEG", ["head" + sfx, "ear%s.%s_1" % (sfx, s), "ear%s.%s_2" % (sfx, s)]))
    em = ear_mask(256, sp["ear"])
    p_em = save_mask("%s_ear_mask" % key, em)
    o = ear.obj("Dog_ears", [mats["ear"]], col)
    out.append((o, ear.ranges))
    # ---- gözler (şekil anahtarı: temel = kapalı çizgi, "eyes_open" = açık göz; Garō temel açık)
    eye = Multi()
    eyeinfo = []
    for sfx, H in L["heads"].items():
        Hd, C = H["Hd"], H["C"]
        for s, sx in (("R", 1), ("L", -1)):
            ec0 = C + V(sx * 0.21 * Hd, 0.32 * Hd, 0.09 * Hd)
            pc, n = proj(bvh, ec0, V(sx * 0.55, 1.0, 0.15), 0.0)
            tg = V(sx, -0.35 * sx * sx, 0); tg = (tg - n * tg.dot(n)).normalized()
            up = n.cross(tg).normalized()
            if up.z < 0:
                up = -up
            ru = (0.062 if sp["eyes"] != "wolf" else 0.09) * Hd
            rv = (0.040 if sp["eyes"] != "wolf" else 0.048) * Hd
            NE = 20
            b2 = bmesh.new()
            recs = []

            def vtx(x, y, lift, kind_, extra=0.0):
                v = b2.verts.new(pc + tg * x + up * y + n * lift)
                recs.append((x, y, lift, kind_, extra))
                return v

            def almond(a):
                y = math.sin(a) * rv * (1.0 if math.sin(a) > 0 else 0.8)
                return math.cos(a) * ru, y
            # göz akı
            cen = vtx(0, 0, 0.004 * Hd, "w")
            ring = [vtx(*almond(2 * math.pi * i / NE), 0.004 * Hd, "w") for i in range(NE)]
            fw = [b2.faces.new((ring[i], ring[(i + 1) % NE], cen)) for i in range(NE)]
            # iris
            ir = rv * 0.78
            ic = vtx(-0.12 * ru, -0.05 * rv, 0.007 * Hd, "i")
            iring = [vtx(-0.12 * ru + math.cos(2 * math.pi * i / NE) * ir * 0.8, -0.05 * rv + math.sin(2 * math.pi * i / NE) * ir,
                         0.007 * Hd, "i") for i in range(NE)]
            fi = [b2.faces.new((iring[i], iring[(i + 1) % NE], ic)) for i in range(NE)]
            # mürekkep çerçeve (üst kapak kalın)
            inner, outer_ = [], []
            for i in range(NE):
                a = 2 * math.pi * i / NE
                x, y = almond(a)
                rad = V(math.cos(a), math.sin(a), 0)
                wdt = (0.030 if math.sin(a) > 0.2 else 0.013) * Hd
                inner.append(vtx(x, y, 0.009 * Hd, "k", 0.0))
                outer_.append(vtx(x + rad.x * wdt, y + rad.y * wdt, 0.009 * Hd, "k", wdt if math.sin(a) > 0 else -wdt))
            fk = [b2.faces.new((inner[i], outer_[i], outer_[(i + 1) % NE], inner[(i + 1) % NE])) for i in range(NE)]
            for f in fw:
                f.material_index = 0
            for f in fi:
                f.material_index = 1
            for f in fk:
                f.material_index = 2
            eye.add_bm(b2, "head" + sfx, extra=dict(pc=pc, tg=tg, up=up, n=n, ru=ru, recs=recs))
    o_eye = eye.obj("Dog_eyes", [mats["eyewhite"], mats["iris"], mats["inkf"]], col)
    if sp["eyes"] != "wolf":
        # temel = kapalı
        def arc(x, ru):
            t = x / ru
            if sp["eyes"] == "smile":
                return 0.045 * sp["head"] * (1 - t * t) - 0.01 * sp["head"]
            return -0.022 * sp["head"] * max(0.0, t) ** 2
        o_eye.shape_key_add(name="Basis")
        sk = o_eye.shape_key_add(name="eyes_open")
        for (a0, b0, _), ex in zip(eye.ranges, eye.extra):
            pc, tg, up, n, ru = ex["pc"], ex["tg"], ex["up"], ex["n"], ex["ru"]
            for k, (x, y, lift, kind_, extra) in enumerate(ex["recs"]):
                vi = a0 + k
                if kind_ == "k":
                    yc = arc(x * 0.95, ru) + (extra * 0.9 if extra > 0 else extra * 0.3)
                    p_ = pc + tg * (x * 0.95) + up * yc + n * lift
                else:
                    p_ = pc + tg * (x * 0.9) + up * arc(x * 0.9, ru) + n * (-0.004 * sp["head"])
                o_eye.data.shape_keys.key_blocks["Basis"].data[vi].co = p_
                o_eye.data.vertices[vi].co = p_
        o_eye.data.update()
    out.append((o_eye, eye.ranges))
    # ---- burun (ayrı malzeme)
    nose = Multi()
    for sfx, H in L["heads"].items():
        Hd, NT = H["Hd"], H["NT"]
        sc_ = 1.0 if sp["eyes"] != "wolf" else 0.8
        b2 = bmesh.new()
        bmesh.ops.create_uvsphere(b2, u_segments=20, v_segments=12, radius=1.0)
        bmesh.ops.transform(b2, matrix=Matrix.Translation(NT + V(0, -0.005 * Hd, 0.035 * Hd)) @
                            Matrix.Diagonal((0.115 * Hd * sc_, 0.075 * Hd * sc_, 0.08 * Hd * sc_, 1)), verts=b2.verts)
        for v in b2.verts:   # burun deliği tarafı hafif yassı
            if v.co.y > NT.y + 0.04 * Hd:
                v.co.y = NT.y + 0.04 * Hd + (v.co.y - NT.y - 0.04 * Hd) * 0.4
        nose.add_bm(b2, "head" + sfx)
    out.append((nose.obj("Dog_nose", [mats["nose"]], col), nose.ranges))
    # ---- alt çene (gövde dokusu), dil, ağız içi
    jaw = Multi(); mouth = Multi(); teeth = Multi()
    for sfx, H in L["heads"].items():
        Hd, JH, JT, M0, NT, C_ = H["Hd"], H["JH"], H["JT"], H["M0"], H["NT"], H["C"]
        mz = sp.get("mz", 1.0)
        wj = (0.85 if sp["eyes"] == "wolf" else 1.0) * mz
        mid = (JH + JT) / 2 + V(0, 0, -0.02 * Hd)
        b2 = tube_bm([JH - V(0, 0.04 * Hd, 0), JH, mid, JT], [(0.19 * Hd * wj, 0.09 * Hd), (0.19 * Hd * wj, 0.09 * Hd),
                                                              (0.16 * Hd * wj, 0.075 * Hd), (0.10 * Hd * wj, 0.05 * Hd)],
                     V(1, 0, 0), ring=18, cap1=0.6 if sp["eyes"] != "wolf" else 0.7)
        jaw.add_bm(b2, "jaw" + sfx)
        # dil
        b2 = bmesh.new()
        bmesh.ops.create_uvsphere(b2, u_segments=16, v_segments=8, radius=1.0)
        tcn = (JH + JT) / 2 + V(0, 0.02 * Hd, 0.065 * Hd)
        bmesh.ops.transform(b2, matrix=Matrix.Translation(tcn) @ Matrix.Diagonal((0.12 * Hd * wj, (JT - JH).length * 0.48, 0.025 * Hd, 1)),
                            verts=b2.verts)
        mouth.add_bm(b2, "jaw" + sfx)
        # ağız içi kese: üst yarı başa, alt yarı çeneye bağlı -> açılınca yanları kapatır
        a_ = JH + V(0, -0.02 * Hd, 0.10 * Hd)
        b_ = M0 + (NT - M0) * 0.85
        zb = muzzle_bottom(sp, H, 0.85)
        b_ = V(b_.x, b_.y, (zb + JT.z) * 0.5 + 0.03 * Hd)
        b2 = tube_bm([a_, (a_ + b_) / 2, b_], [(0.17 * Hd * wj, 0.10 * Hd), (0.15 * Hd * wj, 0.085 * Hd), (0.09 * Hd * wj, 0.05 * Hd)],
                     V(1, 0, 0), ring=16, cap0=0.7, cap1=0.6)
        mouth.add_bm(b2, ("MOUTH", sfx, (a_ + b_) / 2))
        # dişler
        tsc = sp["teeth"] * Hd
        for row in ("up", "lo"):
            for s, sx in (("R", 1), ("L", -1)):
                for i in range(6):
                    t = i / 5
                    fang = (i == 5) if row == "up" else (i == 4)
                    ln = (0.10 if fang else 0.05) * tsc
                    wd = (0.026 if fang else 0.018) * tsc
                    if row == "up":
                        tt = 0.25 + 0.68 * t
                        cl = M0 + (NT - M0) * tt
                        rx = (0.16 - 0.08 * t) * Hd * (0.85 if sp["eyes"] == "wolf" else 1) * mz
                        zb_ = muzzle_bottom(sp, H, tt)
                        base = V(cl.x + sx * rx, cl.y, zb_ + ln * (0.75 if sp["eyes"] != "wolf" else 0.3))
                        tipd = V(0, 0, -1)
                        bone = "head" + sfx
                    else:
                        cl = JH + (JT - JH) * (0.35 + 0.6 * t)
                        rx = (0.14 - 0.07 * t) * Hd * (0.85 if sp["eyes"] == "wolf" else 1) * mz
                        jr = 0.09 - 0.04 * (0.35 + 0.6 * t)
                        base = V(cl.x + sx * rx, cl.y, cl.z + jr * Hd * 0.8)
                        tipd = V(0, 0, 1)
                        bone = "jaw" + sfx
                    tb = bmesh.new()
                    bmesh.ops.create_cone(tb, cap_ends=True, segments=6, radius1=wd, radius2=0.0, depth=ln)
                    q = V(0, 0, 1).rotation_difference(tipd)
                    bmesh.ops.transform(tb, matrix=Matrix.Translation(base + tipd * (ln * 0.3)) @ q.to_matrix().to_4x4(), verts=tb.verts)
                    teeth.add_bm(tb, bone)
    o_jaw = jaw.obj("Dog_jaw", [mats["coat"]], col)
    set_uv_by(o_jaw, lambda vi: buv.at(o_jaw.data.vertices[vi].co))
    out.append((o_jaw, jaw.ranges))
    o_m = mouth.obj("Dog_mouth", [mats["mouth"]], col)
    out.append((o_m, mouth.ranges))
    out.append((teeth.obj("Dog_teeth", [mats["teeth"]], col), teeth.ranges))
    if sp["claws"]:
        cl = Multi()
        for s, sx in (("R", 1), ("L", -1)):
            for leg in ("fl", "hl"):
                pts = L[leg + s]
                FT, FP = (pts[4], pts[5]) if leg == "fl" else (pts[3], pts[4])
                pw = sp["paw"]
                c = FT + (FP - FT) * 0.45 + V(0, 0, 0.012)
                for t_ in range(4):
                    ox = (-0.75 + 0.5 * t_) * 0.034 * pw * sp["w"]
                    oy = (0.05 - 0.012 * abs(t_ - 1.5)) * pw
                    base = c + V(ox, oy + 0.016 * pw, -0.004)
                    tb = bmesh.new()
                    bmesh.ops.create_cone(tb, cap_ends=True, segments=6, radius1=0.007 * pw, radius2=0.0, depth=0.03 * pw)
                    tipd = V(0, 0.8, -0.6).normalized()
                    q = V(0, 0, 1).rotation_difference(tipd)
                    bmesh.ops.transform(tb, matrix=Matrix.Translation(base + tipd * 0.012 * pw) @ q.to_matrix().to_4x4(), verts=tb.verts)
                    cl.add_bm(tb, leg + "_paw." + s)
        out.append((cl.obj("Dog_claws", [mats["claw"]], col), cl.ranges))
    out.append(build_tufts(sp, L, col, body, buv, mats))
    return out, p_em


def tuft_regions(sp, L):
    """(merkez, yarıçap, sayı, boy, en, akış yönü, kemik|None, dışa itme)  - akış: baştan kuyruğa, yukarıdan aşağı"""
    yS, yH, w, d = L["yS"], L["yH"], sp["w"], sp["d"]
    R = []
    sh, fl = sp["shag"], sp["fluff"]
    N_ = sp["tufts"]
    for sfx, H in L["heads"].items():
        Hd, C = H["Hd"], H["C"]
        # yanak / çene altı saçağı (aşağı sarkar, yanak kemiğiyle sallanır)
        for s, sx in (("R", 1), ("L", -1)):
            R.append((H["cheek" + s], 0.16 * Hd, int(12 * fl) + 2, 0.20 * Hd * (0.6 + 0.6 * fl), 0.07 * Hd, V(sx * 0.25, -0.3, -1),
                      "cheek%s.%s" % (sfx, s), 0.25))
        R.append((C + V(0, 0.02 * Hd, -0.36 * Hd), 0.15 * Hd, int(8 * fl), 0.16 * Hd * fl, 0.06 * Hd, V(0, -0.2, -1), "jaw" + sfx, 0.2))
        # boyun altı ve yanları: aşağı-geri sarkan uzun tüy
        R.append((H["mid"] + V(0, 0.02, -0.08), 0.17, int(N_ * (0.06 + 0.06 * sh) / sp["heads"]), 0.08 + 0.08 * sh, 0.035,
                  V(0, -0.35, -1), None, 0.25))
        R.append((H["mid"] + V(0, -0.04, 0.06), 0.16, int(N_ * (0.04 + 0.05 * sh) / sp["heads"]), 0.06 + 0.06 * sh, 0.035,
                  V(0, -1, -0.45), None, 0.2 + 0.2 * sh))
        # ense / yele
        R.append((H["nb"] + V(0, -0.05, 0.08), 0.2, int(N_ * (0.10 if sp.get("mane") else 0.04)), 0.12 if sp.get("mane") else 0.07,
                  0.045, V(0, -1, 0.15 if sp.get("mane") else -0.3), None, 0.35 if sp.get("mane") else 0.2))
    R.append((V(0, yS + 0.16, 0.58), 0.2, int(N_ * 0.12), 0.09 + 0.05 * fl, 0.04, V(0, 0.12, -1), None, 0.3))       # göğüs saçağı
    for y in (yS - 0.05, 0.0, yH + 0.15):
        R.append((V(0, y, 0.98), 0.14, int(N_ * 0.035 * (0.5 + sh)), 0.05 + 0.04 * sh, 0.035, V(0, -1, -0.25), None, 0.15 + 0.15 * sh))
    for s, sx in (("R", 1), ("L", -1)):
        R.append((V(sx * 0.19 * w, 0.0, 0.78), 0.20, int(N_ * 0.04 * (0.4 + sh)), 0.05 + 0.04 * sh, 0.035, V(0, -0.6, -1), None, 0.12))
        R.append((V(sx * 0.10 * w, 0.0, 0.62), 0.20, int(N_ * 0.05 * sh), 0.07 + 0.05 * sh, 0.035, V(sx * 0.2, -0.2, -1), None, 0.2))
        R.append((V(sx * 0.15 * w, yS - 0.12, 0.33), 0.12, int(N_ * 0.04 * (0.3 + sh)), 0.06 + 0.04 * sh, 0.03, V(0, -0.5, -1), None, 0.25))
        R.append((V(sx * 0.17 * w, yH - 0.08, 0.58), 0.15, int(N_ * 0.05 * (0.3 + sh)), 0.07 + 0.05 * sh, 0.035, V(0, -0.8, -1), None, 0.25))
    tl = L["tail"]
    for i in range(1, 5):
        c = tl[i]
        dirt = (tl[i] - tl[i - 1]).normalized()
        R.append((c, 0.10, int(N_ * (0.04 if sp["tail"] == "curl" else 0.055)), 0.08 if sp["tail"] == "curl" else 0.12, 0.045,
                  (dirt + V(0, 0, -0.6)).normalized(), None, 0.35))
    return R


def tuft_bm(p, n, flow, L_, W_, push, rnd, seg=4):
    """yaprak/alev biçimli tüy tutamı: kalın kök, ince uç, gövdeye yatık, akış yönünde kıvrılır; kesit mercek."""
    W_ = W_ * 1.5                  # geniş yaprak tutam (ince diken değil)
    fdir = (flow - n * flow.dot(n) * 0.85).normalized()
    d0 = (fdir * (1 - push) + n * push + V(rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), rnd.uniform(-.12, .12))).normalized()
    side = d0.cross(n)
    if side.length < 1e-3:
        side = d0.cross(V(0, 0, 1))
    side.normalize()
    b2 = bmesh.new()
    rings = []
    pos = p - n * 0.25 * W_
    dcur = d0
    curl = rnd.uniform(0.15, 0.35)
    for k in range(seg + 1):
        t = k / seg
        nrm = side.cross(dcur).normalized()
        wk = W_ * (1 - t) ** 0.75 * (0.85 + 0.6 * t * (1 - t))
        if k < seg:
            rings.append([b2.verts.new(pos + side * wk), b2.verts.new(pos + nrm * (wk * 0.32)),
                          b2.verts.new(pos - side * wk), b2.verts.new(pos - nrm * (wk * 0.32))])
        else:
            tip = b2.verts.new(pos)
        pos = pos + dcur * (L_ / seg)
        dcur = (dcur + fdir * curl - n * 0.10).normalized()      # akışa ve yüzeye doğru kıvrılır
    for k in range(seg - 1):
        for j in range(4):
            b2.faces.new((rings[k][j], rings[k][(j + 1) % 4], rings[k + 1][(j + 1) % 4], rings[k + 1][j]))
    for j in range(4):
        b2.faces.new((rings[-1][j], rings[-1][(j + 1) % 4], tip))
    b2.faces.new(list(reversed(rings[0])))
    b2.normal_update()
    bmesh.ops.recalc_face_normals(b2, faces=b2.faces)
    return b2


def build_tufts(sp, L, col, body, buv, mats):
    rnd = random.Random(11)
    vs = [(v.co.copy(), v.normal.copy()) for v in body.data.vertices]
    mt = Multi()
    roots = []
    for (c, rad, cnt, ln, wd, flow, bone, push) in tuft_regions(sp, L):
        cand = [(p, n) for p, n in vs if (p - c).length < rad]
        if not cand or cnt <= 0:
            continue
        for _ in range(cnt):
            p, n = cand[rnd.randrange(len(cand))]
            b2 = tuft_bm(p, n, flow.normalized(), ln * rnd.uniform(0.75, 1.25), wd * rnd.uniform(0.85, 1.2), push, rnd)
            mt.add_bm(b2, bone if bone else ("NEAR", tuple(p)))
            roots.append(p.copy())
    # tepe tutamı: 3-5 kalın, yumuşak sivri, dik-geri
    for sfx, H in L["heads"].items():
        Hd, C = H["Hd"], H["C"]
        nspk = 5 if sp["crest"] >= 0.9 else 4
        for i in range(nspk):
            f = (i - (nspk - 1) / 2) / max(1, (nspk - 1) / 2)
            p0 = C + V(f * 0.15 * Hd, 0.08 * Hd - abs(f) * 0.05 * Hd, 0.30 * Hd)
            hit = body.closest_point_on_mesh(p0)
            p, n = hit[1], hit[2]
            ln = (0.34 - 0.10 * abs(f)) * Hd * sp["crest"] * rnd.uniform(0.9, 1.1)
            flow = V(f * 0.55, -0.55, 0.75).normalized()
            b2 = tuft_bm(p, n, flow, ln, 0.085 * Hd * (1.0 - 0.2 * abs(f)), 0.75, rnd, seg=5)
            mt.add_bm(b2, "head" + sfx)
            roots.append(p.copy())
    o = mt.obj("Dog_fur", [mats["coat"]], col)
    vr = []
    for (a, b, _), r in zip(mt.ranges, roots):
        uv = buv.at(r)
        vr.append((a, b, uv))
    import bisect
    starts = [a for a, _, _ in vr]

    def uv_of(vi):
        k = bisect.bisect_right(starts, vi) - 1
        return vr[k][2]
    set_uv_by(o, uv_of)
    return (o, mt.ranges)


# ====================================================================== deri (ağırlık)
def seg_skin_weights(p, bl, fall):
    ds = [(G.seg_dist(p, a, b), n) for n, a, b in bl]
    dm = min(x for x, _ in ds)
    ws = {n: math.exp(-(x - dm) / fall) for x, n in ds}
    s_ = sum(ws.values())
    return {n: w / s_ for n, w in ws.items() if w / s_ > 0.02}


def skin_body(body, parts, bones_u):
    bone = {b[0]: b for b in bones_u}
    bvhs = [(BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]), bl) for o, bl in parts]
    vg = {n: body.vertex_groups.new(name=n) for n, *_ in bones_u}
    W = {}
    for v in body.data.vertices:
        p = v.co
        ds = []
        for bv, bl in bvhs:
            r = bv.find_nearest(p, 0.4)
            if r[0] is not None:
                ds.append((r[3], bl))
        if not ds:
            continue
        dmin = min(x for x, _ in ds)
        acc = {}
        for dd, bl in ds:
            if dd - dmin > 0.06:
                continue
            wp = math.exp(-(dd - dmin) / 0.012)
            sub = seg_skin_weights(p, [(b, bone[b][1], bone[b][2]) for b in bl], 0.035) if len(bl) > 1 else {bl[0]: 1.0}
            for b, wgt in sub.items():
                acc[b] = acc.get(b, 0.0) + wp * wgt
        top = sorted(acc.items(), key=lambda x: -x[1])[:4]
        s_ = sum(wgt for _, wgt in top)
        W[v.index] = {}
        for b, wgt in top:
            if wgt / s_ > 0.01:
                vg[b].add([v.index], wgt / s_, 'REPLACE')
                W[v.index][b] = wgt / s_
    return W


def skin_multi(o, ranges, bones_u, body, body_w):
    bone = {b[0]: b for b in bones_u}
    kd = None
    groups = {}

    def g(n):
        if n not in groups:
            groups[n] = o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
        return groups[n]
    from mathutils.kdtree import KDTree
    for a, b, bn in ranges:
        if isinstance(bn, str):
            g(bn).add(list(range(a, b)), 1.0, 'REPLACE')
        elif bn[0] == "SEG":
            bl = [(n, bone[n][1], bone[n][2]) for n in bn[1]]
            for i in range(a, b):
                for n, wgt in seg_skin_weights(o.data.vertices[i].co, bl, 0.02).items():
                    g(n).add([i], wgt, 'REPLACE')
        elif bn[0] == "MOUTH":
            sfx, c = bn[1], V(*bn[2])
            for i in range(a, b):
                z = o.data.vertices[i].co.z - c.z
                wj = min(1.0, max(0.0, 0.5 - z / (0.02 * 2)))
                if wj > 0.001:
                    g("jaw" + sfx).add([i], wj, 'REPLACE')
                if wj < 0.999:
                    g("head" + sfx).add([i], 1 - wj, 'REPLACE')
        elif bn[0] == "NEAR":
            if kd is None:
                kd = KDTree(len(body.data.vertices))
                for v in body.data.vertices:
                    kd.insert(v.co, v.index)
                kd.balance()
            co, idx, dist = kd.find(V(*bn[1]))
            for n, wgt in body_w.get(idx, {"root": 1.0}).items():
                g(n).add(list(range(a, b)), wgt, 'REPLACE')



# ====================================================================== animasyon
class Rig(G.Rig if HAVE_BPY else object):
    def acc(self, M, b):
        if b is None:
            return Quaternion()
        return (M[b] @ self.rest[b].inverted()).to_quaternion()

    def ik2(self, R, Tr, b1, b2, target, pole):
        M = self.fk(R, Tr)
        d = (target - M[b1].translation).length
        over = d / ((self.len[b1] + self.len[b2]) * 0.999)
        if over > 1.0:
            k = (getattr(self, "cur_act", "?"), b1)
            self.cl.setdefault(k, [0, 0.0])
            self.cl[k][0] += 1; self.cl[k][1] = max(self.cl[k][1], round(over, 3))
        G.Rig.ik2(self, R, Tr, b1, b2, target, pole)

    def tail_of(self, M, b):
        return M[b] @ V(0, self.len[b], 0)


def leg_bones(kind, s):
    if kind == "fl":
        return ("fl_upper." + s, "fl_fore." + s, "fl_meta." + s, "fl_paw." + s)
    return ("hl_thigh." + s, "hl_shin." + s, "hl_meta." + s, "hl_paw." + s)


LEGS = [("fl", "R"), ("fl", "L"), ("hl", "R"), ("hl", "L")]


def set_leg(rig, R, Tr, kind, s, foot, q_meta, q_paw):
    b1, b2, b3, b4 = leg_bones(kind, s)
    mv = rig.head[b4] - rig.head[b3]
    J = foot - q_meta @ mv
    if kind == "fl":   # kürek kemiği salınımı: gerçek köpekte adımın bir kısmını kürek taşır
        dy = foot.y - rig.head[b4].y
        dz = foot.z - rig.head[b4].z
        R["fl_scap." + s] = qx(math.degrees(0.3 * dy / rig.len["fl_scap." + s]))
        Tr.pop("fl_scap." + s, None)
    rig.ik2(R, Tr, b1, b2, J, V(0, -1, 0.15) if kind == "fl" else V(0, 1, 0.15))
    rig.orient(R, Tr, b3, q_meta)
    rig.orient(R, Tr, b4, q_paw)


def rest_foot(rig, kind, s):
    return rig.head[leg_bones(kind, s)[3]].copy()


def sim_chains(rig, frames, chains, loop, h, stiff=0.22, damp=0.82, grav=0.0):
    """İkincil hareket: kulak / kuyruk / yanak tüyü kemikleri yaylı verlet (ana kemiğe gecikmeli, sönümlü uyar)."""
    passes = 3 if loop else 1
    state = {}
    SUB = 2
    gv = V(0, 0, -grav * h)
    for ps in range(passes):
        for f, (R, Tr) in enumerate(frames):
            M = rig.fk(R, Tr)
            for ci, (ch, st_mul, g_mul) in enumerate(chains):
                des = [M[ch[0]].translation.copy()] + [rig.tail_of(M, b) for b in ch]
                if ci not in state:
                    state[ci] = [[q.copy() for q in des], [q.copy() for q in des]]
                pts, prv = state[ci]
                a_old = pts[0].copy()
                for sb in range(SUB):
                    pts[0] = a_old.lerp(des[0], (sb + 1) / SUB)
                    for i in range(1, len(pts)):
                        vel = (pts[i] - prv[i]) * damp
                        prv[i] = pts[i].copy()
                        pts[i] = pts[i] + vel + (des[i] - pts[i]) * stiff * st_mul + gv * g_mul / (FPS * SUB) ** 2 * 60
                        Lb = rig.len[ch[i - 1]]
                        dv = pts[i] - pts[i - 1]
                        if dv.length > 1e-7:
                            pts[i] = pts[i - 1] + dv.normalized() * Lb
                prv[0] = pts[0].copy()
            if ps == passes - 1:
                for ci, (ch, _, _) in enumerate(chains):
                    pts = state[ci][0]
                    for i, b in enumerate(ch):
                        rig.aim(R, Tr, b, pts[i + 1] - pts[i])
                rig.key(R, Tr, f)


def chains_of(sp):
    ch = []
    for sfx in heads_of(sp):
        for s in ("R", "L"):
            flop = sp["ear"] == "flop"
            ch.append((["ear%s.%s_1" % (sfx, s), "ear%s.%s_2" % (sfx, s)], 1.3 if flop else 1.6, 0.35 if flop else 0.2))
            ch.append((["cheek%s.%s" % (sfx, s)], 0.9, 0.3))
    ch.append((["tail_1", "tail_2", "tail_3", "tail_4"], 0.9, 0.15))
    return ch


CUR = {}


def new_action(arm, name, n):
    if "rig" in CUR:
        CUR["rig"].cur_act = name
    return G.new_action(arm, name, n)


def finish(arm, act):
    G.finish_action(arm, act)


def heads_pose(sp, R, pitch_n=0.0, pitch_h=0.0, yaw=0.0, jaw=0.0, k_var=0.0, t=0.0, ears_back=0.0, yaw_split=0.0):
    hl = heads_of(sp)
    for k, sfx in enumerate(hl):
        var = 0 if len(hl) == 1 else (1 if k == 0 else (-1 if k == len(hl) - 1 else 0))
        ph = t * 2 * math.pi + k * 1.7
        R["neck_1" + sfx] = qx(pitch_n * 0.5 + k_var * 4 * math.sin(ph)) @ qz(yaw * 0.5 + var * yaw_split)
        R["neck_2" + sfx] = qx(pitch_n * 0.5) @ qz(yaw * 0.3)
        R["head" + sfx] = qx(pitch_h + k_var * 3 * math.sin(ph + 1)) @ qz(yaw * 0.2 + var * yaw_split * 0.5)
        R["jaw" + sfx] = qx(-(jaw + k_var * 5 * max(0.0, math.sin(ph * 2))))
        for s, sx in (("R", 1), ("L", -1)):
            R["ear%s.%s_1" % (sfx, s)] = qx(-ears_back)


def qx(dg):
    return G.qx(dg)


def qy(dg):
    return G.qy(dg)


def qz(dg):
    return G.qz(dg)


def make_actions(arm, bones, sp):
    rig = Rig(arm, bones)
    rig.cl = {}
    CUR["rig"] = rig
    h = sp["h"]
    chains = chains_of(sp)
    attack = sp.get("stance") == "attack"
    rep = {}
    feet0 = {(k, s): rest_foot(rig, k, s) for k, s in LEGS}
    base_tail = qx(-30) if sp["tail"] == "plume" and not attack else Quaternion()

    def body(R, Tr, dz=0.0, dy=0.0, pitch=0.0, roll=0.0, yaw=0.0, flex=0.0, breathe=0.0):
        st = -7.0 if attack else 0.0
        R["hips"] = qx(pitch + st * 0.4) @ qy(roll) @ qz(yaw)
        R["spine1"] = qx(flex * 0.5 + st * 0.4 + breathe)
        R["chest"] = qx(flex * 0.5 + st * 0.5 - breathe) @ qy(-roll * 0.6) @ qz(-yaw * 0.6)
        Tr["hips"] = V(0, dy, dz - (0.06 * h if attack else 0.0))
        for s, sx in (("R", 1), ("L", -1)):
            R["cheek" + s] = Quaternion()

    def legs_planted(R, Tr, feet=None, q=None):
        for k, s in LEGS:
            f = (feet or {}).get((k, s), feet0[(k, s)])
            qm, qp = (q or {}).get((k, s), (Quaternion(), Quaternion()))
            set_leg(rig, R, Tr, k, s, f, qm, qp)

    def tail_pose(R, wag=0.0, lift=0.0):
        R["tail_1"] = base_tail @ qx(lift) @ qz(wag)
        R["tail_2"] = qz(wag * 0.6)
        R["tail_3"] = qz(wag * 0.4)

    # ---------------- idle (3 sn döngü: nefes, kafa bakınma, kuyruk sallama, kulak seğirmesi)
    n = 90
    act = new_action(arm, "idle", n)
    frames = []
    for f in range(n):
        t = f / n
        R, Tr = {}, {}
        body(R, Tr, dz=-0.006 * h * math.sin(2 * math.pi * t * 2), breathe=1.2 * math.sin(2 * math.pi * t * 2))
        heads_pose(sp, R, pitch_n=(-12 if attack else 0) + 2 * math.sin(2 * math.pi * t), pitch_h=(-6 if attack else 0),
                   yaw=10 * math.sin(2 * math.pi * t), jaw=(14 if attack else 0), k_var=(1.0 if attack else 0.0), t=t)
        tail_pose(R, wag=(18 if not attack else 6) * math.sin(2 * math.pi * t * (3 if not attack else 1)))
        if 0.42 < t < 0.5:   # kulak seğirmesi
            for sfx in heads_of(sp):
                R["ear%s.R_1" % sfx] = qy(-12 * math.sin((t - 0.42) / 0.08 * math.pi))
        legs_planted(R, Tr)
        frames.append((R, Tr))
    sim_chains(rig, frames, chains, True, h)
    finish(arm, act)

    # ---------------- yürüme / dörtnala (yerinde; basan pati gövdeye göre tam hızla geriye kayar = yerde sabit)
    def gait(name, Fr, S_fac, duty, phases, lift_fac, flex_amp, bob_amp, pitch_amp, head_amp, ears_back, extra_pitch=0.0):
        leg_len = 0.85 * h
        v0 = math.sqrt(Fr * 9.8 * leg_len)
        S = S_fac * h
        Tm = S / (duty * v0)
        n = max(8, int(round(Tm * FPS)))
        v = S / (duty * n / FPS)
        act = new_action(arm, name, n)
        frames = []
        targets = []
        for f in range(n):
            t = f / n
            R, Tr = {}, {}
            body(R, Tr, dz=-0.04 * h + bob_amp * h * math.sin(2 * math.pi * (2 * t if name == "walk" else t) + (0 if name == "walk" else 1.2)),
                 pitch=pitch_amp * math.sin(2 * math.pi * t + 0.4) + extra_pitch,
                 flex=flex_amp * math.sin(2 * math.pi * t - 0.6), roll=(2.0 if name == "walk" else 1.0) * math.sin(2 * math.pi * t))
            heads_pose(sp, R, pitch_n=(-10 if name == "run" else -4) + head_amp * math.sin(2 * math.pi * (2 * t if name == "walk" else t)),
                       pitch_h=(4 if name == "run" else 0), jaw=(10 if name == "run" else 0) + (6 if attack else 0), t=t,
                       ears_back=ears_back)
            tail_pose(R, wag=(10 if name == "walk" else 3) * math.sin(2 * math.pi * t), lift=(-25 if name == "run" else 0))
            tg = {}
            qd = {}
            for k, s in LEGS:
                ph = (t + phases[(k, s)]) % 1.0
                f0 = feet0[(k, s)] + (V(0, -0.12 * S, 0) if k == "fl" else V(0, 0, 0))
                if ph < duty:
                    u = ph / duty
                    tgt = V(f0.x, f0.y + S * (0.5 - u), f0.z)
                    fx = 0.0
                else:
                    u = (ph - duty) / (1 - duty)
                    tgt = V(f0.x, f0.y + S * (-0.5 + G.ss(u)), f0.z + lift_fac * h * math.sin(math.pi * u))
                    fx = math.sin(math.pi * min(1.0, u * 1.15))
                tg[(k, s)] = tgt
                if k == "fl":
                    qd[(k, s)] = (qx(-75 * fx), qx(-95 * fx))
                else:
                    qd[(k, s)] = (qx(-40 * fx), qx(-55 * fx))
            legs_planted(R, Tr, tg, qd)
            frames.append((R, Tr))
            targets.append(tg)
        sim_chains(rig, frames, chains, True, h)
        finish(arm, act)
        # pati kayması ölçümü: duruş evresinde FK pati noktası - hedef
        err = 0.0
        for f, (R, Tr) in enumerate(frames):
            M = rig.fk(R, Tr)
            for k, s in LEGS:
                ph = (f / n + phases[(k, s)]) % 1.0
                if ph < duty:
                    b3 = leg_bones(k, s)[2]
                    e_ = (rig.tail_of(M, b3) - targets[f][(k, s)]).length
                    if e_ > 0.002 * h:
                        print("SLIP", name, f, k, s, round(ph, 3), round(e_, 4), tuple(round(x, 3) for x in (rig.tail_of(M, b3) - targets[f][(k, s)])))
                    err = max(err, e_)
        rep[name] = {"frames": n, "speed_mps": round(v, 3), "stance_foot_err_m": round(err, 4)}

    gait("walk", 0.25, 0.42, 0.62, {("hl", "L"): 0.0, ("fl", "L"): 0.25, ("hl", "R"): 0.5, ("fl", "R"): 0.75},
         0.07, 3.0, 0.012, 1.5, 3.0, 0.0)
    gait("run", 2.5, sp.get("runS", 0.58), 0.32, {("hl", "L"): 0.0, ("hl", "R"): 0.10, ("fl", "R"): 0.45, ("fl", "L"): 0.55},
         0.16, sp.get("runFlex", 14.0), 0.05, 5.0, 6.0, 25.0)

    # ---------------- zıplama (yerinde dikey; oyun ileri hızı verir)
    n = 42
    act = new_action(arm, "jump", n)
    frames = []
    for f in range(n):
        R, Tr = {}, {}
        crouch = G.ss(f / 10) * (1 - G.ss((f - 10) / 4))
        air = 0.0
        if 13 <= f <= 30:
            u = (f - 13) / 17
            air = math.sin(math.pi * u)
        land = G.ss((f - 30) / 3) * (1 - G.ss((f - 33) / 9)) if f >= 30 else 0.0
        dz = -0.14 * h * crouch + 0.55 * h * air - 0.10 * h * land
        pitch = -8 * crouch + (6 * math.cos(math.pi * ((f - 13) / 17)) if 13 <= f <= 30 else 0) - 4 * land
        body(R, Tr, dz=dz, pitch=pitch, flex=-6 * crouch + 8 * air)
        heads_pose(sp, R, pitch_n=-6 * crouch + 6 * air, pitch_h=4 * air, ears_back=20 * air, t=f / n)
        tail_pose(R, lift=-30 * air)
        tg, qd = {}, {}
        for k, s in LEGS:
            f0 = feet0[(k, s)]
            off_t = 11 if k == "fl" else 13          # ön patiler önce kalkar
            on_t = 30 if k == "fl" else 32           # ön patiler önce iner
            if f <= off_t or f >= on_t:
                tg[(k, s)] = f0.copy(); qd[(k, s)] = (Quaternion(), Quaternion())
            else:
                u = (f - off_t) / (on_t - off_t)
                bl = G.ss(min(1.0, u * 4)) * G.ss(min(1.0, (1 - u) * 4))
                hp = V(0, 0, dz)
                reach = V(0, 0.16 * h, 0.12 * h) if k == "fl" else V(0, -0.18 * h, 0.14 * h)
                tg[(k, s)] = f0.lerp(f0 + hp + reach, bl)
                fx = bl * (0.6 if k == "fl" else 0.3)
                qd[(k, s)] = (qx(-70 * fx), qx(-80 * fx))
        legs_planted(R, Tr, tg, qd)
        frames.append((R, Tr))
    sim_chains(rig, frames, chains, False, h)
    finish(arm, act)

    # ---------------- ısırma / saldırı (gerilip atılır, çene açık, kapanır, sarsar)
    n = 34
    act = new_action(arm, "bite", n)
    frames = []
    for f in range(n):
        R, Tr = {}, {}
        wind = G.ss(f / 8) * (1 - G.ss((f - 8) / 4))
        lunge = G.ss((f - 8) / 5) * (1 - G.ss((f - 22) / 12))
        jaw_o = G.ss((f - 6) / 6) * (1 - G.ss((f - 13) / 3))
        shake = math.sin((f - 16) / 8 * 2 * math.pi) * (1 if 16 <= f <= 24 else 0)
        body(R, Tr, dy=-0.06 * h * wind + 0.13 * h * lunge, dz=-0.04 * h * wind - 0.03 * h * lunge, pitch=4 * wind - 8 * lunge,
             flex=-4 * wind)
        heads_pose(sp, R, pitch_n=10 * wind - 10 * lunge, pitch_h=8 * wind + 16 * lunge, yaw=14 * shake, jaw=40 * jaw_o + (8 if attack else 0),
                   ears_back=25 * lunge, t=f / n, yaw_split=6 * lunge)
        tail_pose(R, lift=15 * wind - 10 * lunge, wag=6 * shake)
        legs_planted(R, Tr)
        frames.append((R, Tr))
    sim_chains(rig, frames, chains, False, h)
    finish(arm, act)

    # ---------------- uluma (baş yukarı, çene açık, titrek)
    n = 78
    act = new_action(arm, "howl", n)
    frames = []
    for f in range(n):
        R, Tr = {}, {}
        k_ = G.ss(f / 14) * (1 - G.ss((f - 60) / 16))
        vib = math.sin(f * 1.9) * (1 if 20 < f < 60 else 0)
        body(R, Tr, dz=-0.05 * h * k_, pitch=-2 * k_, flex=0)
        heads_pose(sp, R, pitch_n=48 * k_ + (8 if attack else 0) * k_, pitch_h=22 * k_, jaw=22 * k_ + 2 * vib * k_,
                   ears_back=30 * k_, t=f / n, yaw_split=10 * k_)
        tail_pose(R, lift=-20 * k_, wag=2 * vib)
        legs_planted(R, Tr)
        frames.append((R, Tr))
    sim_chains(rig, frames, chains, False, h)
    finish(arm, act)
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = V(0, 0, 0)
    rep["ik_clamps"] = rig.clamps
    rep["clamp_detail"] = {"%s/%s" % k: v for k, v in rig.cl.items()}
    return rep


# ====================================================================== yapım
def build(key):
    import numpy as np
    sp = dict(SPECS[key]); sp["key"] = key
    h = sp["h"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.fps = FPS
    for d_ in (TMP, OUT_GLB, REN, os.path.join(TMP, "tex")):
        os.makedirs(d_, exist_ok=True)
    hcol = bpy.data.collections.new("dog_high"); sc.collection.children.link(hcol)
    gcol = bpy.data.collections.new("dog_" + key); sc.collection.children.link(gcol)
    L, bones_u = landmarks(sp)
    src = {"coat": mat_mask("S_coat", 0.0), "under": mat_mask("S_under", 1.0), "ink": mat_mask("S_ink", 0.0, 0.0, 1.0)}
    parts = build_high(sp, L, hcol, src)
    bm = bmesh.new()
    for o, _ in parts:
        bm.from_mesh(o.data)
    uni = G.obj_from_bm("dc_union", bm, (), hcol)
    bvh_hi = BVHTree.FromObject(uni, bpy.context.evaluated_depsgraph_get())
    dcs = decals(sp, L, bvh_hi, hcol, src)
    bpy.data.objects.remove(uni)
    body = make_body(sp, parts, hcol, gcol, key)
    mask, p_mask = bake_mask(body, [o for o, _ in parts] + dcs, sp, key)
    lit = compose_coat(mask, COATS[0])
    p_lit = save_srgb("%s_coat0" % key, lit)
    mats = {"coat": mat_img("M_dog_coat", p_lit), "ear": None,
            "eyewhite": G.mat_flat("M_dog_eyewhite", (0.98, 0.97, 0.95)),
            "iris": G.mat_flat("M_dog_iris", C_RED if sp["eyes"] == "wolf" else C_IRIS),
            "inkf": G.mat_flat("M_dog_eyeline", C_INK), "nose": G.mat_flat("M_dog_nose", C_NOSE),
            "mouth": G.mat_flat("M_dog_mouth", C_MOUTH), "teeth": G.mat_flat("M_dog_teeth", C_TEETH),
            "claw": G.mat_flat("M_dog_claw", C_CLAW)}
    em0 = ear_mask(256, sp["ear"])
    mats["ear"] = mat_img("M_dog_ear", save_srgb("%s_ear0" % key, compose_ear(em0, COATS[0])))
    body.data.materials.clear(); body.data.materials.append(mats["coat"])
    extra, p_em = build_parts(sp, L, gcol, body, mats, key)
    # dil: ağız içinden ayrı renk
    mo = bpy.data.objects["Dog_mouth"]
    mo.data.materials.append(G.mat_flat("M_dog_tongue", C_TONGUE))
    body_w = skin_body(body, parts, bones_u)
    for o, rng in extra:
        skin_multi(o, rng, bones_u, body, body_w)
    # dil yüzleri (ilk küre aralığı her başta): malzeme 1
    rngs = [r for o_, r in extra if o_ == mo][0]
    for a, b, bn in rngs:
        if isinstance(bn, str):
            for p in mo.data.polygons:
                if a <= p.vertices[0] < b:
                    p.material_index = 1
    for o in list(hcol.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(hcol)
    S = Matrix.Scale(h, 4)
    for o in gcol.objects:
        if o.type == 'MESH':
            o.data.transform(S)
            if o.data.shape_keys:
                for kb in o.data.shape_keys.key_blocks:
                    for dv in kb.data:
                        dv.co = S @ dv.co
    bones = [(n_, a * h, b * h, p) for n_, a, b, p in bones_u]
    arm = G.build_armature(bones, gcol)
    arm.name = arm.data.name = key + "_rig"
    for o in gcol.objects:
        if o.type == 'MESH':
            md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm
            o.parent = arm
    rep = make_actions(arm, bones, sp)
    glb = os.path.join(OUT_GLB, "ninken_%s.glb" % key)
    lc = bpy.context.view_layer.layer_collection.children[gcol.name]
    bpy.context.view_layer.active_layer_collection = lc
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_active_collection=True, export_apply=False, export_yup=True,
                              export_animations=True, export_skins=True, export_morph=True, export_def_bones=False,
                              export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_step=1)
    # renk-bağımsız maskeler oyunda boyamak için glb yanına
    import shutil
    shutil.copy(p_mask, os.path.join(OUT_GLB, "ninken_%s_mask.png" % key))
    shutil.copy(p_em, os.path.join(OUT_GLB, "ninken_%s_ear_mask.png" % key))
    np.save(os.path.join(TMP, "%s_mask.npy" % key), mask)
    np.save(os.path.join(TMP, "%s_earmask.npy" % key), em0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_GLB, "ninken_%s.blend" % key))
    tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in gcol.objects if o.type == 'MESH'}
    rep["tris"] = tris; rep["tris_total"] = sum(tris.values()); rep["h"] = h
    rep["bones"] = len(bones)
    with open(os.path.join(TMP, "report_%s.json" % key), "w") as fh:
        json.dump(rep, fh, indent=1)
    print("DOG_OK", key, glb, json.dumps(rep))


# ====================================================================== görüntü
def toon_coat(h, key):
    """toon: aydınlık yüz = renkli doku, karanlık yüz = aynı rengin gölge tonu dokusu (yalnız çarpma değil). Kontür ters kabuk."""
    G.toonify()
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        md = o.modifiers.get("ol")
        if md:
            md.thickness = (0.006 if o.name.endswith("_body") else 0.0025) * h
            if o.name in ("Dog_eyes", "Dog_mouth", "Dog_fur"):    # tüy tutamı kendi kontürünü çizmez (kırık cam görünüşü); dış çizgi gövdeden
                o.modifiers.remove(md)
    imgs = {}
    for mname in ("M_dog_coat", "M_dog_ear"):
        m = bpy.data.materials[mname]
        nt = m.node_tree; N = nt.nodes; Lk = nt.links
        for n in list(N):
            if n.type != 'OUTPUT_MATERIAL':
                N.remove(n)
        out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
        il = N.new("ShaderNodeTexImage"); idk = N.new("ShaderNodeTexImage")
        dif = N.new("ShaderNodeBsdfDiffuse")
        s2r = N.new("ShaderNodeShaderToRGB"); Lk.new(dif.outputs[0], s2r.inputs[0])
        bw = N.new("ShaderNodeRGBToBW"); Lk.new(s2r.outputs[0], bw.inputs[0])
        st = N.new("ShaderNodeMath"); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.18
        Lk.new(bw.outputs[0], st.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        Lk.new(st.outputs[0], mx.inputs[0]); Lk.new(idk.outputs[0], mx.inputs[6]); Lk.new(il.outputs[0], mx.inputs[7])
        em = N.new("ShaderNodeEmission"); Lk.new(mx.outputs[2], em.inputs[0])
        Lk.new(em.outputs[0], out.inputs[0])
        imgs[mname] = (il, idk)
    return imgs


def set_coat(imgs, key, i):
    import numpy as np
    mask = np.load(os.path.join(TMP, "%s_mask.npy" % key))
    em = np.load(os.path.join(TMP, "%s_earmask.npy" % key))
    c = COATS[i]
    pl = save_srgb("%s_c%d_lit" % (key, i), compose_coat(mask, c))
    pd = save_srgb("%s_c%d_dark" % (key, i), compose_coat(mask, c, dark=True))
    el = save_srgb("%s_e%d_lit" % (key, i), compose_ear(em, c))
    ed = save_srgb("%s_e%d_dark" % (key, i), compose_ear(em, c, dark=True))
    for (mname, a, b) in (("M_dog_coat", pl, pd), ("M_dog_ear", el, ed)):
        il, idk = imgs[mname]
        il.image = bpy.data.images.load(a, check_existing=False)
        idk.image = bpy.data.images.load(b, check_existing=False)


def head_cam(arm, sp, h, front=1.0):
    bpy.context.view_layer.update()
    pb = arm.pose.bones["head" + heads_of(sp)[0]]
    hp = arm.matrix_world @ pb.head
    tp = arm.matrix_world @ pb.tail
    fwd = (tp - hp); Lh = fwd.length; fwd.normalize()
    side = V(1, 0, 0)
    if sp["heads"] == 2:
        side = V(-1, 0, 0)
    mid = hp + fwd * (0.55 * Lh)
    cam = mid + fwd * (2.4 * Lh * front) + side * (1.5 * Lh) + V(0, 0, 0.35 * Lh)
    cam.z = max(cam.z, mid.z + 0.1 * Lh, 0.3 * h)
    return cam, mid


def render(key, coats_only=False):
    sp = SPECS[key]; h = sp["h"]
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT_GLB, "ninken_%s.blend" % key))
    os.makedirs(REN, exist_ok=True)
    arm = bpy.data.objects[key + "_rig"]
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    imgs = toon_coat(h, key)
    sc, co = G.render_setup()
    gm = bpy.data.objects["_ground"]
    gm.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.38, 0.22, 1)
    for o in bpy.data.objects:
        if o.name == "_sun":
            o.data.energy = 3.5
    P = lambda n: os.path.join(REN, "%s_%s.png" % (key, n))
    Dd = 3.3 * h * (1.25 if key in ("garo", "santoro") else 1.0)
    tgt = V(0, 0.05 * h, 0.62 * h)
    # renk sayfası: 10 renk aynı açıdan
    G.set_action(arm, "idle", 0)
    sc.render.resolution_x, sc.render.resolution_y = 800, 450
    for i in range(len(COATS)):
        set_coat(imgs, key, i)
        G.shoot(sc, co, P("coat%d" % i), tuple(tgt + V(Dd * 0.72, Dd * 0.72, 0.3 * h)), tuple(tgt), 40)
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    set_coat(imgs, key, 0)
    if coats_only:
        return
    G.shoot(sc, co, P("side"), tuple(tgt + V(Dd, 0, 0.15 * h)), tuple(tgt), 40)
    G.shoot(sc, co, P("front"), tuple(tgt + V(0, Dd, 0.2 * h)), tuple(tgt), 40)
    G.shoot(sc, co, P("34"), tuple(tgt + V(Dd * 0.72, Dd * 0.72, 0.3 * h)), tuple(tgt), 40)
    for i in range(8):
        a = math.radians(45 * i)
        G.shoot(sc, co, P("a%d" % i), tuple(tgt + V(math.sin(a) * Dd, math.cos(a) * Dd, 0.35 * h)), tuple(tgt), 40)
    nrun = int(bpy.data.actions["run"].frame_range[1]) + 1
    for i in range(6):
        G.set_action(arm, "run", int(round(i * (nrun - 1) / 6)))
        G.shoot(sc, co, P("run%d" % i), tuple(tgt + V(Dd, 0, 0.1 * h)), tuple(tgt), 40)
    nwalk = int(bpy.data.actions["walk"].frame_range[1]) + 1
    for i in range(4):
        G.set_action(arm, "walk", int(i * (nwalk - 1) / 4))
        G.shoot(sc, co, P("walk%d" % i), tuple(tgt + V(Dd, 0, 0.1 * h)), tuple(tgt), 40)
    for nm, f in (("idle", 30), ("jump", 22), ("bite", 12), ("howl", 36)):
        G.set_action(arm, nm, f)
        G.shoot(sc, co, P("act_" + nm), tuple(tgt + V(Dd * 0.8, Dd * 0.6, 0.3 * h + (0.3 * h if nm == "jump" else 0))),
                tuple(tgt + V(0, 0, 0.4 * h if nm == "jump" else 0)), 40)
    G.set_action(arm, "idle", 0)
    cam, mid = head_cam(arm, sp, h)
    G.shoot(sc, co, P("headclose"), tuple(cam), tuple(mid), 45)
    cam, mid = head_cam(arm, sp, h, front=1.0)
    G.shoot(sc, co, P("headfront"), tuple(mid + (cam - mid).length * V(0.12, 1, 0.12).normalized()), tuple(mid), 45)
    # açık göz (şekil anahtarı) yakın
    eo = bpy.data.objects["Dog_eyes"]
    if eo.data.shape_keys:
        eo.data.shape_keys.key_blocks["eyes_open"].value = 1.0
        G.shoot(sc, co, P("eyesopen"), tuple(cam), tuple(mid), 45)
        eo.data.shape_keys.key_blocks["eyes_open"].value = 0.0
    G.set_action(arm, "bite", 12)
    if eo.data.shape_keys:
        eo.data.shape_keys.key_blocks["eyes_open"].value = 1.0
    cam, mid = head_cam(arm, sp, h, front=1.1)
    cam = V(cam.x, cam.y, mid.z + 0.02 * h)    # ağız hizasında önden: içi, dişler, dil görünsün
    G.shoot(sc, co, P("biteclose"), tuple(cam), tuple(mid), 45)
    print("DOG_RENDER_OK", key)


# ====================================================================== sayfalar (PIL)
def compose():
    from PIL import Image, ImageDraw
    os.makedirs(SHOTS, exist_ok=True)

    def fit(p, w, h):
        bg = Image.new("RGB", (w, h), (30, 30, 30))
        if not os.path.exists(p):
            return bg
        im = Image.open(p).convert("RGB"); im.thumbnail((w, h))
        bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
        return bg

    def save(sh, name):
        out = os.path.join(SHOTS, name + ".png")
        try:
            sh.save(out)
        except OSError:
            sh.save(os.path.join(SHOTS, name + "_yeni.png"))

    def sheet(name, pairs, w=960, h=540):
        sh = Image.new("RGB", (w * 2, (h + 26) * len(pairs)), (16, 16, 16)); d = ImageDraw.Draw(sh)
        for i, (a, b, la, lb) in enumerate(pairs):
            y = i * (h + 26)
            d.text((6, y + 6), "KAYNAK: " + la, fill=(255, 255, 255)); d.text((w + 6, y + 6), "MODEL: " + lb, fill=(255, 255, 255))
            sh.paste(fit(a, w, h), (0, y + 26)); sh.paste(fit(b, w, h), (w, y + 26))
        save(sh, name)

    def grid(name, files, cols=4, w=640, h=360, title=None):
        rows = (len(files) + cols - 1) // cols
        top = 40 if title else 0
        sh = Image.new("RGB", (w * cols, (h + 22) * rows + top), (16, 16, 16)); d = ImageDraw.Draw(sh)
        if title:
            d.text((8, 8), title, fill=(255, 255, 255))
        for i, (p, lab) in enumerate(files):
            x = (i % cols) * w; y = top + (i // cols) * (h + 22)
            d.text((x + 4, y + 4), lab, fill=(255, 255, 255)); sh.paste(fit(p, w, h), (x, y + 22))
        save(sh, name)
    R = lambda k, n: os.path.join(REN, "%s_%s.png" % (k, n))
    F = lambda n: os.path.join(REFS, n)
    src = {"small": [("Aka.png", "yan (Aka)"), ("Akamaru_p1.png", "3/4 (Akamaru_p1)"), ("Akamaru_p1.png", "on (Akamaru_p1)"),
                     ("Akamaru_p1.png", "bas (Akamaru_p1)"), ("Aka.png", "acik agiz / disler (Aka)")],
           "big": [("Akamaru_(epilogue).png", "yan (Akamaru epilogue)"), ("Kiba_&_Akamaru_in_Shippuden.png", "3/4 (Kiba & Akamaru)"),
                   ("Akamaru_part_II.png", "on (Akamaru_part_II)"), ("Akamaru_part_II.png", "bas (Akamaru_part_II)"),
                   ("Kiba_and_Akamaru_transform.png", "acik agiz (transform)")],
           "garo": [("Three-Headed_Wolf.png", "yan (Three-Headed_Wolf govde)"), ("Double_headed_wolf.png", "3/4 (Double_headed_wolf)"),
                    ("Double-Headed_Wolf.png", "on (Double-Headed_Wolf)"), ("Double_headed_wolf.png", "bas (Double_headed_wolf)"),
                    ("Double-Headed_Wolf.png", "acik agiz (Double-Headed_Wolf)")]}
    names = {"small": "kucuk ninken", "big": "buyuk ninken", "garo": "Garo iki basli kurt"}
    for k in ("small", "big", "garo"):
        rp = os.path.join(TMP, "report_%s.json" % k)
        if not os.path.exists(rp):
            continue
        rep = json.load(open(rp))
        s = src[k]
        sheet("%s_karsilastirma" % k, [(F(s[0][0]), R(k, "side"), s[0][1], "yan"), (F(s[1][0]), R(k, "34"), s[1][1], "3/4"),
                                       (F(s[2][0]), R(k, "front"), s[2][1], "on"),
                                       (F(s[3][0]), R(k, "headclose"), s[3][1], "bas yakin (kapali goz)"),
                                       (F(s[3][0]), R(k, "headfront"), s[3][1], "bas onden"),
                                       (F(s[3][0]), R(k, "eyesopen"), s[3][1], "uyanik goz (sekil anahtari)"),
                                       (F(s[4][0]), R(k, "biteclose"), s[4][1], "isirma, agiz acik, 3/4 on")])
        tris = ", ".join("%s %d" % (n.replace(k + "_", ""), v) for n, v in rep["tris"].items())
        grid("%s_8aci" % k, [(R(k, "a%d" % i), "%d derece" % (45 * i)) for i in range(8)],
             title="%s  omuz %.2f m  ucgen toplam %d  (%s)" % (names[k], rep["h"], rep["tris_total"], tris))
        grid("%s_kosu" % k, [(R(k, "run%d" % i), "dortnala kare %d" % i) for i in range(6)] +
             [(R(k, "walk%d" % i), "yurume kare %d" % i) for i in range(4)], cols=4,
             title="%s  yurume %.2f m/sn (pati kaymasi %.3f m)  dortnala %.2f m/sn (pati kaymasi %.3f m)" % (
                 names[k], rep["walk"]["speed_mps"], rep["walk"]["stance_foot_err_m"], rep["run"]["speed_mps"], rep["run"]["stance_foot_err_m"]))
        grid("%s_aksiyonlar" % k, [(R(k, "act_" + a), a) for a in ("idle", "jump", "bite", "howl")], cols=4, title=names[k])
        grid("%s_renkler" % k, [(R(k, "coat%d" % i), COAT_NAMES[i]) for i in range(len(COATS))], cols=5, w=560, h=315,
             title="%s  oyundaki 10 tuy rengi (govde / alt-karin / kulak; golge tonu renge gore)" % names[k])
    print("SHEETS_OK")


# ====================================================================== siluet uydurma için hızlı biçim çıktısı (doku / tüy / iskelet yok)
def silo(key, ovr_path=None, out=None):
    import numpy as np
    if ovr_path and os.path.exists(ovr_path):
        ov = json.load(open(ovr_path))
        if isinstance(ov, list):
            for i, o_ in enumerate(ov):
                silo_one(key, o_, os.path.join(TMP, "fit", "batch_%s_%d.npz" % (os.environ.get("SILO_TAG", key), i)))
            print("SILO_BATCH_OK", len(ov))
            return
        return silo_one(key, ov, out)
    return silo_one(key, {}, out)


def silo_one(key, ovr, out):
    import numpy as np
    sp = dict(SPECS[key]); sp["key"] = key
    sp.update(ovr)
    h = sp["h"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    col = bpy.data.collections.new("silo"); sc.collection.children.link(col)
    L, bones_u = landmarks(sp)
    src = {"coat": mat_mask("S_coat", 0.0), "under": mat_mask("S_under", 1.0), "ink": mat_mask("S_ink", 0.0, 0.0, 1.0)}
    parts = build_high(sp, L, col, src)
    V_, T_, HW, HID = [], [], [], []
    hl = list(L["heads"].keys())

    def push(o, hid, wfun):
        me = o.data
        me.calc_loop_triangles()
        base = len(V_)
        for v in me.vertices:
            V_.append(tuple(v.co)); HW.append(wfun(v.co)); HID.append(hid)
        for t in me.loop_triangles:
            T_.append((base + t.vertices[0], base + t.vertices[1], base + t.vertices[2]))
    for o, bl in parts:
        if "tail_1" in bl:     # kuyruk hareketli; siluet uydurmasına girmez
            continue
        hid, wf = -1, (lambda c: 0.0)
        for k, sfx in enumerate(hl):
            H = L["heads"][sfx]
            if ("head" + sfx) in bl:
                hid, wf = k, (lambda c: 1.0)
            elif ("neck_1" + sfx) in bl:
                nb, hb = H["nb"], H["hb"]
                ax = hb - nb
                hid, wf = k, (lambda c, nb=nb, ax=ax: max(0.0, min(1.0, (c - nb).dot(ax) / ax.length_squared)))
        if not sfx_ok(bl, hl) and hid == -1:
            pass
        push(o, hid, wf)
    for k, sfx in enumerate(hl):
        H = L["heads"][sfx]; Hd = H["Hd"]
        for s_, sx in (("R", 1), ("L", -1)):
            er, e1, e2 = H["ear" + s_]
            if sp["ear"] == "flop":
                b2 = leaf_ear([er + V(0, 0, 0.05 * Hd), er, e1, (e1 + e2) / 2, e2], V(sx, 0, 0), 0.17 * Hd * sp["ear_w"], 0.05 * Hd, "flop", 0.10)
            else:
                b2 = leaf_ear([er - (e1 - er).normalized() * 0.05 * Hd, er, e1, e2], V(sx * 0.45, 1, 0).normalized(),
                              0.15 * Hd * sp["ear_w"], 0.05 * Hd, "prick", -0.18)
            push(G.obj_from_bm("silo_ear", b2, (), col), k, lambda c: 1.0)
        JH, JT = H["JH"], H["JT"]
        wj = (0.85 if sp["eyes"] == "wolf" else 1.0) * sp.get("mz", 1.0)
        b2 = tube_bm([JH - V(0, 0.04 * Hd, 0), JH, (JH + JT) / 2 + V(0, 0, -0.02 * Hd), JT],
                     [(0.19 * Hd * wj, 0.09 * Hd), (0.19 * Hd * wj, 0.09 * Hd), (0.16 * Hd * wj, 0.075 * Hd), (0.10 * Hd * wj, 0.05 * Hd)],
                     V(1, 0, 0), ring=18)
        push(G.obj_from_bm("silo_jaw", b2, (), col), k, lambda c: 1.0)
        # tepe tutamı (siluette büyük yer tutar)
        rnd = random.Random(7)
        C = H["C"]
        nspk = 5 if sp["crest"] >= 0.9 else 4
        for i in range(nspk):
            f = (i - (nspk - 1) / 2) / max(1, (nspk - 1) / 2)
            p0 = C + V(f * 0.15 * Hd, 0.08 * Hd - abs(f) * 0.05 * Hd, 0.30 * Hd)
            n0 = (p0 - C).normalized()
            ln = (0.34 - 0.10 * abs(f)) * Hd * sp["crest"]
            b2 = tuft_bm(p0, n0, V(f * 0.55, -0.55, 0.75).normalized(), ln, 0.085 * Hd * (1.0 - 0.2 * abs(f)), 0.75, rnd, seg=5)
            push(G.obj_from_bm("silo_crest", b2, (), col), k, lambda c: 1.0)
    # tüy saçakları (oyundaki modelde de var; kaynağın dış çizgisinin bir kısmı bunlardan) - kuyruk tüyleri hariç
    vs = []
    for o, bl in parts:
        if "tail_1" in bl:
            continue
        o.data.calc_normals_split() if hasattr(o.data, "calc_normals_split") else None
        vs += [(v.co.copy(), v.normal.copy()) for v in o.data.vertices]
    tailp = L["tail"][1:]
    rnd_f = random.Random(11)
    for (c, rad, cnt, ln, wd, flow, bone, push_) in tuft_regions(sp, L):
        if any((c - tp_).length < 1e-6 for tp_ in tailp) or cnt <= 0:
            continue
        cand = [(p_, n_) for p_, n_ in vs if (p_ - c).length < rad]
        if not cand:
            continue
        for _ in range(cnt):
            p_, n_ = cand[rnd_f.randrange(len(cand))]
            hid, wv = -1, 0.0
            for k, sfx in enumerate(hl):
                H = L["heads"][sfx]
                if (bone and sfx in bone and ("cheek" in bone or "jaw" in bone)) or (p_ - H["C"]).length < 0.75 * H["Hd"]:
                    hid, wv = k, 1.0
                    break
                ax = H["hb"] - H["nb"]
                t_ = (p_ - H["nb"]).dot(ax) / ax.length_squared
                if 0.0 <= t_ <= 1.0 and (p_ - (H["nb"] + ax * t_)).length < 0.3:
                    hid, wv = k, t_
                    break
            b2 = tuft_bm(p_, n_, flow.normalized(), ln * rnd_f.uniform(0.75, 1.25), wd * rnd_f.uniform(0.85, 1.2), push_, rnd_f)
            push(G.obj_from_bm("silo_fur", b2, (), col), hid, (lambda c_, wv=wv: wv))
    # yalnız siluet uydurma pozu: çömelme (bacaklar kısalır, gövde iner) + ön bacak yana açılma
    pc, ps = sp.get("pose_c", 0.0), sp.get("pose_s", 0.0)
    piv_dz = 0.0
    if pc or ps:
        zb = 0.55
        for i, (x, y, z) in enumerate(V_):
            if z < zb:
                x2 = x + (math.copysign(ps * (zb - z) / zb, x) if y > 0 else 0.0)
                V_[i] = (x2, y, z * (1 - pc))
            else:
                V_[i] = (x, y, z - pc * zb)
        piv_dz = -pc * zb
    piv = [tuple((L["heads"][sfx]["nb"] + V(0, 0, piv_dz)) * h) for sfx in hl]
    np.savez(out or os.path.join(TMP, "fit", "%s_model.npz" % key), V=np.array(V_, np.float32) * h, T=np.array(T_, np.int32),
             HW=np.array(HW, np.float32), HID=np.array(HID, np.int32), piv=np.array(piv, np.float32), h=h)
    print("SILO_OK", key, len(V_), len(T_))


def sfx_ok(bl, hl):
    return True


if __name__ == "__main__":
    if not HAVE_BPY:
        compose()
    else:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["build", "small"]
        if argv[0] == "build":
            build(argv[1])
        elif argv[0] == "render":
            render(argv[1])
        elif argv[0] == "silo":
            silo(argv[1], argv[2] if len(argv) > 2 else None, argv[3] if len(argv) > 3 else None)
        elif argv[0] == "coats":
            render(argv[1], coats_only=True)
