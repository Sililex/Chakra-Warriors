# KURAL 2026-12-16 (CLAUDE.md 22-23): Blender'dan çıkan her model malzeme başına tek parça.
# merge_for_export(objs): sahnedeki durağan görsel parçaları tek nesnede birleştirir (çok malzemeli tek mesh = Godot'da tek düğüm).
# Ayrı kalanlar: çarpışma (-col / -colonly: adları oyunda rampa / basamak ayrımı için okunuyor), hareketli (animasyonlu nesne
# ve ataları), iskeletli, saydam malzemeli, adı bitki / kumaş / ışık / su sözcüğü taşıyan (oyun bunları adından tanıyor).
# Toplu kullanım (mevcut glb'ler):
#   blender -b --python merge_export.py -- <glb klasörü> [yedek klasörü] [ad süzgeci]
import bpy, os, sys, json, shutil

KEEP_WORDS = ["leaf", "grass", "tuft", "flower", "fl0", "foliage", "water", "cloth", "banner", "rope", "cable", "wire", "smoke",
              "steam", "curtain", "noren", "flag", "bush", "shrub", "plant", "ivy", "vine", "moss", "petal", "blossom", "bloom",
              "fern", "reed", "weed", "lantern_glow", "light_cone", "tree_", "tree1", "tree2", "gc_", "fld_", "_br0", "_br1",
              "_br2", "_br3", "_br4", "trunk", "canopy", "leaves", "glow", "lod"]


def _animated(o):
    ad = o.animation_data
    if ad and (ad.action or len(ad.nla_tracks)):
        return True
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data:
        return True
    return False


def _transparent(o):
    for ms in o.material_slots:
        m = ms.material
        if m is None:
            continue
        if m.use_nodes:   # glTF içe aktarıcı her malzemeye HASHED yazıyor: gerçek saydamlık = Alpha girişine doku bağlı / < 1
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    a = n.inputs.get("Alpha")
                    if a and (a.is_linked or a.default_value < 0.999):
                        return True
    return False


def split_col(objs):
    """'-col' (görünür + çarpışma) nesnesi: görünen kısmı birleşebilsin diye aynı adlı '-colonly' kopyası ayrılır."""
    out = []
    for o in list(objs):
        if o.type == 'MESH' and o.name.endswith("-col") and not _animated(o):
            base = o.name[:-4]
            c = o.copy()
            c.data = o.data.copy()
            for col in o.users_collection:
                col.objects.link(c)
            c.parent = o.parent
            c.matrix_world = o.matrix_world.copy()
            o.name = base
            c.name = base + "-colonly"
            out.append(c)
    return list(objs) + out


def merge_for_export(objs, log=None):
    objs = split_col(objs)
    pinned = set()   # birleşmeyecek düğümler (ve hareketli olanların ataları)
    for o in objs:
        if _animated(o):
            p = o
            while p:
                pinned.add(p)
                p = p.parent
            for c in o.children_recursive:
                pinned.add(c)
    cand = []
    for o in objs:
        if o.type != 'MESH' or o in pinned:
            continue
        nm = o.name.lower()
        if nm.endswith("-col") or nm.endswith("-colonly") or "-col" in nm:
            continue
        if any(w in nm for w in KEEP_WORDS) or any(w in (o.data.name or "").lower() for w in KEEP_WORDS):
            continue
        if any(m.type == 'ARMATURE' for m in o.modifiers) or o.find_armature():
            continue
        if _transparent(o):
            continue
        if len(o.data.polygons) == 0:
            continue
        cand.append(o)
    if len(cand) < 2:
        return 0
    cset = set(cand)
    # birleşen nesnenin birleşmeyen çocukları: dünya konumu korunarak birleşmeyen en yakın ataya
    for o in objs:
        if o in cset or o.parent is None or o.parent not in cset:
            continue
        mw = o.matrix_world.copy()
        p = o.parent
        while p is not None and p in cset:
            p = p.parent
        o.parent = p
        o.matrix_world = mw
    # birleşik nesne: en üstteki adayın atası altında (hepsi aynı ataya taşınır)
    top_parent = None
    for o in cand:
        p = o.parent
        while p is not None and p in cset:
            p = p.parent
        if top_parent is None:
            top_parent = p
        elif p != top_parent:
            top_parent = None
            break
    for o in cand:
        mw = o.matrix_world.copy()
        o.parent = top_parent
        o.matrix_world = mw
        if o.data.users > 1:
            o.data = o.data.copy()
    act = cand[0]
    with bpy.context.temp_override(active_object=act, object=act, selected_objects=cand, selected_editable_objects=cand):
        bpy.ops.object.join()
    act.name = "govde"
    act.data.name = "govde"
    _yuva_tekle(act)
    if log is not None:
        log.append(len(cand))
    return len(cand)


def tekil_malzeme(objs):
    """birebir aynı malzemenin kopyaları (M_wood, M_wood.001 ...) teke iner: yüzey = çizim çağrısı sayısı düşer"""
    def anahtar(m):
        if not m.use_nodes:
            return None
        k = [m.use_backface_culling, m.blend_method if hasattr(m, "blend_method") else ""]
        for n in sorted(m.node_tree.nodes, key=lambda n: (n.type, n.name)):
            k.append(n.type)
            if n.type == 'TEX_IMAGE':
                im = n.image
                k.append((im.name.split('.')[0], tuple(im.size), im.colorspace_settings.name) if im else None)
            for i in n.inputs:
                if not i.is_linked and hasattr(i, "default_value"):
                    v = i.default_value
                    try:
                        v = tuple(round(float(q), 3) for q in v)
                    except TypeError:
                        v = round(v, 3) if isinstance(v, float) else str(v)
                    k.append(v)
        return tuple(k)
    ilk, n = {}, 0
    for o in objs:
        for ms in getattr(o, "material_slots", []):
            m = ms.material
            if m is None:
                continue
            k = (m.name.split('.')[0], anahtar(m))
            if k[1] is None:
                continue
            if k in ilk and ilk[k] != m:
                ms.material = ilk[k]
                n += 1
            else:
                ilk[k] = m
    return n


def _yuva_tekle(o):   # birleşen ağda aynı malzemenin tekrar eden yuvaları tek yuvaya
    me = o.data
    yer, esle = {}, []
    for i, m in enumerate(me.materials):
        esle.append(yer.setdefault(m, len(yer)))
    if len(yer) == len(me.materials):
        return
    idx = [0] * len(me.polygons)
    me.polygons.foreach_get("material_index", idx)
    idx = [esle[min(i, len(esle) - 1)] for i in idx]
    mats = sorted(yer, key=lambda m: yer[m])
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", idx)
    me.update()


def _count(objs):
    return sum(1 for o in objs if o.type == 'MESH')


def _clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def batch(src_dir, bak_dir, filt=""):
    rep = []
    files = sorted(f for f in os.listdir(src_dir) if f.endswith(".glb") and filt in f)
    for f in files:
        p = os.path.join(src_dir, f)
        _clear()
        bpy.ops.import_scene.gltf(filepath=p)
        objs = list(bpy.context.scene.objects)
        n0 = _count(objs)
        acts0 = len(bpy.data.actions)
        log = []
        tekil_malzeme(objs)
        joined = merge_for_export(objs, log)
        objs2 = list(bpy.context.scene.objects)
        n1 = _count(objs2)
        if joined == 0:
            rep.append([f, n0, n1, 0, "aynı"])
            continue
        if bak_dir:
            os.makedirs(bak_dir, exist_ok=True)
            b = os.path.join(bak_dir, f)
            if not os.path.exists(b):
                shutil.copy2(p, b)
        for o in objs2:
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=False, export_apply=True, export_yup=True)
        rep.append([f, n0, n1, joined, "acts %d" % acts0])
        print("BIRLESTIR %s parça %d -> %d (birleşen %d)" % (f, n0, n1, joined), flush=True)
    return rep


if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    src = a[0]
    bak = a[1] if len(a) > 1 else ""
    filt = a[2] if len(a) > 2 else ""
    rep = batch(src, bak, filt)
    t0 = sum(r[1] for r in rep)
    t1 = sum(r[2] for r in rep)
    print("BIRLESTIR TOPLAM %d dosya, parça %d -> %d" % (len(rep), t0, t1), flush=True)
    with open(os.path.join(bak or src, "_birlestir_rapor.json"), "w", encoding="utf-8") as fh:
        json.dump(rep, fh, ensure_ascii=False, indent=1)
