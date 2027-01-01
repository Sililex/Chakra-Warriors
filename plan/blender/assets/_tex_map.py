"""Bina setlerine doku giydirme: M_* düz renk malzemesi -> gri ayrıntı dokusu x mevcut renk (ton korunur).

Kullanım: asset_kit.finish (ve _int_kit.finish_interior) aktarımdan ÖNCE apply_tex_map(root, name) çağırır.
Yalnız INCLUDE önekli assetlere uygulanır (bina setleri); bitki/ağaç, atmosfer, NPC eşyası, mobilya, proplar hariç.
Kapatmak için ortam değişkeni TEXMAP=0.

Ton koruma: ayrıntı dokuları (_tex_detail.py) gri ve doğrusal ortalaması 0,80. Malzemenin taban rengi çarpanı
= eski doğrusal renk / 0,80 (glTF baseColorFactor, en çok 1). Ortalama görünen renk = eski renk; yalnız ayrıntı eklenir.
Malzeme zaten doku kullanıyorsa, ışık saçıyorsa (emission) ya da EXCLUDE'a uyuyorsa dokunulmaz.

UV: mesh'te UV yoksa dünya ölçeğinde "eğime hizalı kutu" izdüşümü: her yüzde u = yatay teğet (Z x normal), v = eğim
yukarı (normal x u); düz yüzlerde u = X, v = Y. Böylece kiremit sıraları / tahta damarları hep yatay, ölçek metre cinsinden
(TEX[...]["m"] metre = 1 tekrar). Paylaşılan mesh'lerde (bağlı kopya) yerel koordinat. Mevcut UV'si olan mesh'e dokunulmaz.
Üçgen sayısı değişmez (yalnız UV katmanı + malzeme düğümü eklenir).
"""
import os, re, math, json
import bpy
from mathutils import Vector

ROOT = r"D:\Naruto 3D Game"
DETAIL = os.path.join(ROOT, "_tmp", "assets", "tex", "detail")
# BLDWX=1: v2 boyalı dokular (_tex_detail2.py) + nesne başına kir (_bld_weather.py); örnek onayı bekliyor (2026-12-15)
BLDWX = os.environ.get("BLDWX", "0") == "1"
if BLDWX:
    DETAIL = os.path.join(ROOT, "_tmp", "assets", "tex", "detail2")
MEAN_LIN = 0.80
MEAN_HI = 0.93     # doğrusal rengi 0,80'i aşan (kar, beyaz sıva, kâğıt) malzemelerde D_<doku>_hi.png

INCLUDE = ("konoha_", "suna_", "kiri_", "kumo_", "iwa_", "ame_", "kusa_", "taki_", "oto_", "yu_", "shimo_", "tani_",
           "nami_", "uzushio_", "tetsu_", "rural_", "sig_", "int_", "akatsuki_")
EXCLUDE_ASSET = ("tree_", "flora_", "atm_", "npc_", "f_", "nature_", "prop_")

# kaynak doku -> (m/tekrar)
TEX = {
    "M_wood": 2.0, "M_plaster": 4.0, "M_roof_tile": 2.0, "M_stone": 2.4, "flora_rock": 4.0, "M_concrete": 3.0,
    "M_metal_dark": 2.0, "M_cloth_noren": 1.5, "M_paper": 1.5, "M_tatami": 1.8, "flora_bark_smooth": 2.0,
    "bark_broadleaf": 2.0, "ground_dirt": 3.0, "ground_cobble": 2.5, "ground_paving": 3.0, "ground_rock": 3.0,
    "ground_sand": 3.0, "ground_snow": 3.0, "ground_grass": 3.0,
}

# Malzeme adı (M_ sonrası, küçük harf) üzerinde sırayla denenen kurallar. İlk eşleşen kazanır; "" = doku yok.
RULES = [
    # --- dokunulmaz: ışık, cam, su, buz, mürekkep, cila, sır, bitki, ip / kablo, yazı / tabela, mobilya varyantı, yemek
    (r"glow|emis|emit|flame|ember|(^|_)coal|fire|lamp|lantern|chochin|andon|bulb|candle|_lens", ""),
    (r"glass|window|water|foam|drop|ripple|wet_band|(^|_)ice($|_)|icicle|glacier|(^|_)buz|hotwater|steam", ""),
    (r"(^|_)ink|lacquer|enamel|ceramic|porcelain|glaze|insulator|gold|gilt|chrome|mirror", ""),
    (r"leaf|foliage|fleaf|flower|fruit|vine|ivy|herb|cattail|twig|egrelti|tuz_otu|grass_blade", ""),
    (r"rope|string|cable|wire|cord|net($|_)|chain|shide", ""),
    (r"sign|text|portrait|placeholder|mask|chalk|blackboard|dice|seal|blood|scorch|soot|(^|_)ash$|medal|target|bamboo", ""),
    (r"_v[0-9]$|^screen|^door_|^bed_|^cab_|^futon|^x_", ""),
    (r"food|meat|fish|dango|noodle|broth|spice|tea$|egg|veg|sake|cup|jar|pot$|bottle|gourd|scroll_rod|bell|furin", ""),
    (r"outside|interior_dark|ceiling_panel|hall_glow|^paint|_paint|trim|stripe|kaze_|raikage_yellow|disc", ""),
    # --- taş döşeme / tuğla (çatıdaki "_tile"dan önce)
    (r"cobble|pave|paving|path_stone|floor_stone|floor_tile|brick|block|course|podium|slab", "M_stone"),
    # --- çatı
    (r"roof.*(metal|copper|tin)|copper_oxide", "M_metal_dark"),
    (r"roof_paper", "M_paper"),
    (r"thatch|straw(?!_mat)|reed|hay", "flora_bark_smooth"),
    (r"roof|kawara|shingle|(^|_)ridge|roof_tile|_tile(_|$)|^tile", "M_roof_tile"),
    (r"dome", "M_plaster"),
    # --- metal (kil boru / demir ağacı önce)
    (r"clay_pipe", "M_plaster"),
    (r"iron_wood", "M_wood"),
    (r"metal|steel|iron|tin($|_)|(^|_)rust|pipe|copper|bronze|brass|tank|grate|trafo|hood|gas_|plate$|bracket", "M_metal_dark"),
    # --- kumaş / kâğıt / hasır
    (r"cloth|noren|curtain|tarp|awning|canvas|sack|kilim|rug|banner|flag|felt|linen|quilt|cushion|wrap|kamis", "M_cloth_noren"),
    (r"paper|shoji|umbrella|wagasa|ofuda|partition", "M_paper"),
    (r"tatami|goza|straw_mat|mat$|wicker", "M_tatami"),
    # --- zemin
    (r"snow|kar($|_)", "ground_snow"),
    (r"sand($|_)|kum($|_)|sand_floor", "ground_sand"),
    (r"gravel|cakil|moraine|moren|rubble", "ground_rock"),
    (r"grass|moss|yosun|turf|turba|(^|_)ot($|_)", "ground_grass"),
    (r"soil|dirt|earth|toprak|mud|paddy|ground|road|rut$|path|clay_floor|islak", "ground_dirt"),
    # --- kabuk / kök
    (r"bark|kutuk|root|log$", "bark_broadleaf"),
    # --- ahşap
    (r"wood|plank|board|beam|post|pile|log|cedar|deck|hull|timber|lattice|soffit|frame|wood_joint|floor|counter|crate|pole", "M_wood"),
    # --- duvar / sıva
    (r"plaster|adobe|stucco|mortar|wall|lime|kirec|clay|terracotta|raikage_shell|ceiling|tan_|chalkwall", "M_plaster"),
    (r"concrete", "M_concrete"),
    # --- taş / kaya
    (r"rock|carved|cliff|crag|granit|basalt|bazalt|tuff|tuf($|_)|sandstone|stone|tas($|_)|kaya|monolith|travert|marble|slate|sist|tabakali|limescale|salt", "flora_rock"),
]
_RULES = [(re.compile(p), t) for p, t in RULES]


def classify(mat_name):
    n = mat_name
    if n.startswith("M_"):
        n = n[2:]
    n = n.lower().rstrip("_")
    n = re.sub(r"\.\d+$", "", n)
    for rx, t in _RULES:
        if rx.search(n):
            return t
    return ""


def asset_enabled(name):
    if os.environ.get("TEXMAP", "1") == "0":
        return False
    return name.startswith(INCLUDE) and not name.startswith(EXCLUDE_ASSET)


def _lin_color(m):
    if not m.use_nodes:
        return None
    b = m.node_tree.nodes.get("Principled BSDF")
    if b is None:
        return None
    if b.inputs["Base Color"].is_linked:
        return None
    return tuple(b.inputs["Base Color"].default_value)


def _is_textured(m):
    return m.use_nodes and any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes)


def _emits(m):
    b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
    if b is None:
        return False
    s = b.inputs["Emission Strength"].default_value
    c = b.inputs["Emission Color"].default_value
    return s > 0 and max(c[0], c[1], c[2]) > 0.001


def _img(tex, hi=False):
    nm = "D_" + tex + ("_hi" if hi else "")
    im = bpy.data.images.get(nm + ".png")
    if im is None:
        fp = os.path.join(DETAIL, nm + ".png")
        if not os.path.exists(fp):          # v2'de olmayan (kaya / zemin) dokular eski klasörden
            fp = os.path.join(ROOT, "_tmp", "assets", "tex", "detail", nm + ".png")
        im = bpy.data.images.load(fp, check_existing=True)
    return im


def texture_material(m, tex):
    """Malzemeyi yerinde değiştir: UV -> gri doku -> Çarp(renk/0,80) -> Taban rengi. glTF: doku + baseColorFactor."""
    lin = _lin_color(m)
    if lin is None:
        return None
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    hi = max(lin[:3]) > MEAN_LIN
    mt = MEAN_HI if hi else MEAN_LIN
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = _img(tex, hi); ti.interpolation = 'Linear'
    ti.location = (b.location.x - 600, b.location.y)
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.location = (b.location.x - 300, b.location.y)
    mx.inputs[0].default_value = 1.0
    fac = tuple(min(1.0, c / mt) for c in lin[:3])
    mx.inputs[7].default_value = (*fac, 1.0)
    nt.links.new(ti.outputs["Color"], mx.inputs[6])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    clip = [round(c / mt, 3) for c in lin[:3] if c / mt > 1.0]
    m["texmap"] = tex
    return fac, clip


def _box_uv(o, scales):
    """UV katmanı yoksa yeni kur. Varsa (dokulu parçalarla birleşmiş mesh) yalnız YENİ dokulanan malzemeli yüzlerin
    UV'si yazılır; önceden dokulu yüzlerin UV'si olduğu gibi kalır."""
    me = o.data
    local = me.users > 1
    mw = o.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    if me.uv_layers:
        uvl = next((l for l in me.uv_layers if l.active_render), me.uv_layers[0])
        only = True
    else:
        uvl = me.uv_layers.new(name="UVMap")
        only = False
    Z = Vector((0, 0, 1))
    vs = me.vertices
    for p in me.polygons:
        if only and p.material_index not in scales:
            continue
        s = scales.get(p.material_index, 2.0)
        n = (p.normal if local else (nmat @ p.normal)).normalized()
        if abs(n.z) > 0.97:
            u = Vector((1, 0, 0)); v = Vector((0, 1 if n.z > 0 else -1, 0))
        else:
            u = Z.cross(n).normalized()
            v = n.cross(u).normalized()
        for li in p.loop_indices:
            co = vs[me.loops[li].vertex_index].co
            w = co if local else (mw @ co)
            uvl.data[li].uv = (w.dot(u) / s, w.dot(v) / s)
    return True


def apply_tex_map(root_obj, name, log=True):
    if not asset_enabled(name):
        return None
    done = {}
    skipped = {}
    for o in root_obj.children_recursive:
        if o.type != 'MESH' or o.name.endswith("-colonly"):
            continue
        for sl in o.material_slots:
            m = sl.material
            if m is None or m.name in done or m.name in skipped:
                continue
            if not m.name.startswith("M_"):
                skipped[m.name] = "ad"; continue
            if m.get("texmap"):
                done[m.name] = m["texmap"]; continue
            if _is_textured(m):
                skipped[m.name] = "dokulu"; continue
            if _emits(m):
                skipped[m.name] = "isik"; continue
            tex = classify(m.name)
            if not tex:
                skipped[m.name] = "kural"; continue
            r = texture_material(m, tex)
            if r is None:
                skipped[m.name] = "dugum"; continue
            done[m.name] = tex
    if BLDWX and done:
        import _bld_weather
        _bld_weather.apply(root_obj, name)
    nuv = 0
    for o in root_obj.children_recursive:
        if o.type != 'MESH' or o.name.endswith("-colonly"):
            continue
        scales = {}
        for i, sl in enumerate(o.material_slots):
            m = sl.material
            if m is not None and m.get("texmap"):
                scales[i] = TEX.get(m["texmap"], 2.0)
        if scales and _box_uv(o, scales):
            nuv += 1
    if log:
        print("TEXMAP", name, "mats=%d" % len(done), "uv_meshes=%d" % nuv, json.dumps(done, ensure_ascii=False))
        print("TEXMAP_SKIP", name, json.dumps(skipped, ensure_ascii=False))
    return done
