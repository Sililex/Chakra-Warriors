# KURAL 2026-12-16 (kullanıcı: "çimenlerde çiçeklerde ağaçlarda lamba gibi yanıp sönüyor"): yaprak / çimen kartlarının ışık
# yönü (köşe normali) kartın kendisinden değil BİTKİNİN KÜTLESİNDEN gelir:
#   taç (yüksek bitki): taç merkezinden dışa + biraz yukarı -> ağaç bir bulut gibi gölgelenir, dal sallanınca kart kart sönmez
#   yer bitkisi (çimen, çiçek, eğrelti; yaprak yüksekliği < 1.6 m): dünya yukarısı -> zeminle aynı ışık
# Yaprak = Alpha girişine doku bağlı malzeme. Gövde / kabuk normallerine dokunulmaz.
#   blender -b --python foliage_normals.py -- <glb klasörü> <yedek klasörü> [ad süzgeci]
import bpy, os, sys, json, shutil
from mathutils import Vector


def _is_leaf_mat(m):
    if m is None or not m.use_nodes:
        return False
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            a = n.inputs.get("Alpha")
            if a and a.is_linked:
                return True
    return False


def fix_objects(objs):
    meshes = [o for o in objs if o.type == 'MESH' and "-col" not in o.name.lower()]
    leaf = []
    for o in meshes:
        idx = {i for i, s in enumerate(o.material_slots) if _is_leaf_mat(s.material)}
        if idx:
            leaf.append((o, idx))
    if not leaf:
        return 0
    pts = []
    for o, idx in leaf:
        mw = o.matrix_world
        for p in o.data.polygons:
            if p.material_index in idx:
                pts.append(mw @ p.center)
    if not pts:
        return 0
    c = sum(pts, Vector()) / len(pts)
    zmin = min(p.z for p in pts)
    zmax = max(p.z for p in pts)
    ground = (zmax - zmin) < 1.6 and zmax < 2.5
    n = 0
    for o, idx in leaf:
        me = o.data
        mw = o.matrix_world
        m3t = mw.to_3x3().transposed()
        cur = [Vector(cn.vector) for cn in me.corner_normals]
        for p in me.polygons:
            if p.material_index not in idx:
                continue
            if ground:
                nw = Vector((0.0, 0.0, 1.0))
            else:
                d = (mw @ p.center) - c
                d.z *= 0.8
                nw = d.normalized() + Vector((0.0, 0.0, 0.35))
            nl = (m3t @ nw.normalized()).normalized()
            for li in p.loop_indices:
                cur[li] = nl
            n += 1
        me.normals_split_custom_set([tuple(v) for v in cur])
    return n


def batch(src_dir, bak_dir, filt=""):
    rep = []
    for f in sorted(f for f in os.listdir(src_dir) if f.endswith(".glb") and filt in f):
        p = os.path.join(src_dir, f)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=p)
        objs = list(bpy.context.scene.objects)
        n = fix_objects(objs)
        if n == 0:
            continue
        os.makedirs(bak_dir, exist_ok=True)
        b = os.path.join(bak_dir, f)
        if not os.path.exists(b):
            shutil.copy2(p, b)
        bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=False, export_apply=True, export_yup=True)
        rep.append([f, n])
        print("YAPRAK %s %d kart" % (f, n), flush=True)
    print("YAPRAK TOPLAM %d dosya" % len(rep), flush=True)
    with open(os.path.join(bak_dir, "_yaprak_rapor.json"), "w", encoding="utf-8") as fh:
        json.dump(rep, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    batch(a[0], a[1], a[2] if len(a) > 2 else "")
