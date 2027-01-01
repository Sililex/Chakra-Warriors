"""Konoha kayaliginin selalesi: water_fall_l'den; kaya Hokage Kayasi'nin toprak tonunda, yanlari kayaliga gomulecek kadar dar, dibi koyun nehrine iner (kendi havuzu / zemini yok).
blender -b --python plan/blender/konoha_selale.py -- cikti.glb [onizleme.png]"""
import bpy, bmesh, sys, mathutils, mathutils.noise
a = sys.argv[sys.argv.index('--') + 1:]; A = 'godot/assets/world_bl/'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A + 'nature/water_fall_l.glb')
for o in list(bpy.data.objects):
    if o.name.startswith('pool_'): bpy.data.objects.remove(o, do_unlink=True)
K = {o.name for o in bpy.data.objects}; bpy.ops.import_scene.gltf(filepath=A + 'konoha/konoha_cliff_module_a.glb'); YENI = [o for o in bpy.data.objects if o.name not in K]; MD = {}
from collections import Counter
import math
for o in YENI:   # kayalik parcasinin kendi malzemesi + doku sikligi (metre basina uv)
    if o.type != 'MESH' or not o.data.uv_layers: continue
    uv = o.data.uv_layers[0].data
    for p in o.data.polygons:
        n = o.data.materials[p.material_index]; l = list(p.loop_indices); va, vb = (o.data.vertices[o.data.loops[i].vertex_index].co for i in l[:2]); d = (va - vb).length
        if d > .3: MD.setdefault(n, []).append((uv[l[0]].uv - uv[l[1]].uv).length / d)
for k, v in MD.items(): print('MAL', k.name, len(v), 'uv/m', sorted(v)[len(v) // 2])
KAYA = max((m for m in MD if 'rock' in m.name.lower() or 'cliff' in m.name.lower()), key=lambda m: len(MD[m])); UVM = sorted(MD[KAYA])[len(MD[KAYA]) // 2] / 1.4; print('MAL secilen', KAYA.name, UVM)
RENK = {}
for o in YENI:
    if o.type == 'MESH' and KAYA.name in [m.name for m in o.data.materials]:
        L = [i for p in o.data.polygons if o.data.materials[p.material_index] == KAYA for i in p.loop_indices]
        for c in o.data.color_attributes: V = [tuple(c.data[i].color) for i in L]; RENK[c.name] = (c.data_type, c.domain, [sum(v[i] for v in V) / len(V) for i in range(4)])
print('MAL renk', RENK)
for o in YENI: bpy.data.objects.remove(o, do_unlink=True)
SX, SY, SZ = .86, .6, 133. / 89.1
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    me = o.data; me.transform(o.matrix_world); o.parent = None; o.matrix_world = mathutils.Matrix(); me.transform(mathutils.Matrix.Diagonal((SX, SY, SZ, 1)))
    ad = [m.name.split('.')[0] if m else '' for m in me.materials]
    if not any(n in ('M_cliff_rock', 'M_cliff_rock_wet', 'M_rock_wet', 'M_moss') for n in ad): continue
    if KAYA.name not in [m.name for m in me.materials]: me.materials.append(KAYA)
    ki = [m.name for m in me.materials].index(KAYA.name); uv = me.uv_layers[0].data if me.uv_layers else me.uv_layers.new().data
    for p in me.polygons:
        if ad[p.material_index] == 'M_moss' and p.normal.z > .7: continue
        if ad[p.material_index] == 'M_stream_bed': continue
        p.material_index = ki; n = p.normal
        for i in p.loop_indices:
            c = me.vertices[me.loops[i].vertex_index].co; uv[i].uv = ((c.x, c.z) if abs(n.y) >= max(abs(n.x), abs(n.z)) else (c.y, c.z) if abs(n.x) >= abs(n.z) else (c.x, c.y)); uv[i].uv *= UVM
    for cn, (dt, dm, ort) in RENK.items():
        c = me.color_attributes.get(cn) or me.color_attributes.new(cn, dt, dm)
        for d in c.data: d.color = ort
        me.color_attributes.render_color_index = 0; me.color_attributes.active_color_index = 0
    if 'cliff' in o.name:   # yanlar (2026-12-23 kullanici: "sagdan soldan bakinca ici bos"): kesmek yirtik birakiyordu. Yuzey kesilmez; 36 m'den disi arkaya kivrilip kayaliga girer, dip ve arka kapali
        for v in me.vertices:
            x, y, z = v.co; e = abs(x) - 36.
            if e > 0: v.co.x = math.copysign(36. + 13. * (1 - math.exp(-e / 13.)), x); v.co.y = y + e * 1.15 + 4. * (1 - math.exp(-e / 6.))
            v.co.y = min(v.co.y, 46.)
            if e > 0:   # yan yuz duz levha olmasin: dikey yarik + yatay sert tabaka
                k = min(1., e / 9.); nn = mathutils.noise.noise; r = abs(nn(mathutils.Vector((v.co.y * .085, z * .012, 3. if x > 0 else 9.)))) * 9. - 2.2 + 1.7 * nn(mathutils.Vector((v.co.y * .3, z * .06, 5.))) + .9 * math.copysign(1, math.sin(z * .33 + 2 * nn(mathutils.Vector((v.co.y * .05, 0, 1.)))))
                v.co.x -= math.copysign(r * k, x)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_degenerate(bm, dist=.02, edges=bm.edges); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); uv2 = bm.loops.layers.uv[0]; bm.normal_update()
        for f in bm.faces:   # kivrilan yuzde doku cekmesin: uv yuzeyin yeni yonunden
            n = f.normal
            if me.materials[f.material_index].name.startswith('M_moss') and n.z < .7: f.material_index = ki
            if me.materials[f.material_index].name != KAYA.name: continue
            for l in f.loops: c = l.vert.co; l[uv2].uv = mathutils.Vector((c.x, c.z) if abs(n.y) >= max(abs(n.x), abs(n.z)) else (c.y, c.z) if abs(n.x) >= abs(n.z) else (c.x, c.y)) * UVM
        bm.to_mesh(me); bm.free()
# akış: kaynak glb'nin doku kayması (KHR_animation_pointer) Blender içe aktarımında kayboluyordu -> şelale oyunda donuk duruyordu
# (2026-12-21 kullanıcı: "şelale hareket etmiyor"). Kaynak su setinin hızlarıyla (_water_kit Mats) yeniden anahtarlanır, tek "_loop" animasyonu.
AKIS = {'M_water_fall': 4, 'M_water_fall_streak': 6, 'M_water_foam_ring': 1, 'M_water_mist': 1, 'M_water_stream': 2}
LOOP = 240
for m in bpy.data.materials:
    dv = AKIS.get(m.name.split('.')[0])
    if dv is None or not m.use_nodes: continue
    nt = m.node_tree
    for ti in [x for x in nt.nodes if x.type == 'TEX_IMAGE']:
        mp = ti.inputs[0].links[0].from_node if ti.inputs[0].is_linked and ti.inputs[0].links[0].from_node.type == 'MAPPING' else None
        if mp is None:
            tc = nt.nodes.new('ShaderNodeUVMap'); mp = nt.nodes.new('ShaderNodeMapping')
            nt.links.new(tc.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], ti.inputs[0])
        for f in (0, LOOP):
            mp.inputs['Location'].default_value[1] = -dv * f / LOOP
            mp.inputs['Location'].keyframe_insert('default_value', index=1, frame=f)
    for fc in nt.animation_data.action.fcurves if nt.animation_data and nt.animation_data.action else []:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    print('AKIS', m.name, dv)
sc = bpy.context.scene; sc.frame_start = 0; sc.frame_end = LOOP; sc.render.fps = 60; sc.frame_set(0); sc.name = 'konoha_selale_loop'
bpy.ops.export_scene.gltf(filepath=a[0], export_format='GLB', export_animation_mode='SCENE', export_pointer_animation=True)
import json, struct
d = open(a[0], 'rb').read(); ln = struct.unpack('<I', d[12:16])[0]; js = json.loads(d[20:20 + ln]); an = js.get('animations', [])
if len(an) > 1:
    mg = {'name': 'konoha_selale_loop', 'channels': [], 'samplers': []}
    for x in an:
        off = len(mg['samplers']); mg['samplers'] += x['samplers']
        for ch in x['channels']: ch = dict(ch); ch['sampler'] += off; mg['channels'].append(ch)
    js['animations'] = [mg]
elif an: an[0]['name'] = 'konoha_selale_loop'
jb = json.dumps(js, separators=(',', ':')).encode(); jb += b' ' * ((4 - len(jb) % 4) % 4)
o2 = d[:12] + struct.pack('<I', len(jb)) + b'JSON' + jb + d[20 + ln:]; o2 = o2[:8] + struct.pack('<I', len(o2)) + o2[12:]
open(a[0], 'wb').write(o2); print('ANIM', [(x['name'], len(x['channels'])) for x in js.get('animations', [])])
if len(a) > 1:
    s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE_NEXT'; s.render.resolution_x = 1100; s.render.resolution_y = 800; s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .7, 1, 1)
    l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 3; l.rotation_euler = (.8, .2, .5); s.collection.objects.link(l)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); c.data.lens = 26; c.location = (70, -190, 70); c.rotation_euler = (mathutils.Vector((0, 0, 40)) - c.location).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(c); s.camera = c; s.render.filepath = a[1]; bpy.ops.render.render(write_still=True)
