extends Node
## DirectX 12'de her tampon en az 64 KB: küçük tamponları kimin ürettiğini sayar (sahne + betiklerin durağan önbellekleri)
var main
var seen := {}
var mms := {}
var st := {}   # kaynak -> [ağ, yüzey, tampon, gerçek KB, d3d KB]
func add(src: String, k: String, n: int, kb: float, d3: float) -> void:
	var key := src + " / " + k
	if not st.has(key): st[key] = [0, 0.0, 0.0]
	st[key][0] += n; st[key][1] += kb; st[key][2] += d3
func buf(src: String, k: String, bytes: int) -> void:
	if bytes > 0: add(src, k, 1, bytes / 1024.0, ceilf(bytes / 65536.0) * 64.0)
func res(o, src: String, depth := 0) -> void:
	if depth > 7: return
	if o is Dictionary:
		for v in o.values(): res(v, src, depth + 1)
		return
	if o is Array:
		for v in o: res(v, src, depth + 1)
		return
	if not (o is Resource) or seen.has(o.get_rid() if o is Mesh or o is Material or o is MultiMesh else o): return
	seen[o.get_rid() if o is Mesh or o is Material or o is MultiMesh else o] = true
	if o is Mesh:
		for i in RenderingServer.mesh_get_surface_count(o.get_rid()):
			var s: Dictionary = RenderingServer.mesh_get_surface(o.get_rid(), i)
			buf(src, "köşe", s.get("vertex_data", PackedByteArray()).size())
			buf(src, "uv/renk", s.get("attribute_data", PackedByteArray()).size())
			buf(src, "kemik", s.get("skin_data", PackedByteArray()).size())
			buf(src, "sıra", s.get("index_data", PackedByteArray()).size())
			buf(src, "ifade", s.get("blend_shape_data", PackedByteArray()).size())
			for l in s.get("lods", []): buf(src, "LOD sırası", l["index_data"].size())
			res(o.surface_get_material(i) if o.has_method("surface_get_material") else null, src, depth + 1)
	elif o is MultiMesh:
		buf(src, "çoğul ağ", o.instance_count * 48)
		res(o.mesh, src, depth + 1)
	elif o is Material:
		buf(src, "malzeme", 256)
		if o.next_pass: res(o.next_pass, src, depth + 1)
	elif o is PackedScene:
		var b = o.get_state()
		for ni in b.get_node_count():
			for pi in b.get_node_property_count(ni): res(b.get_node_property_value(ni, pi), src, depth + 1)
func node(n: Node) -> void:
	var src := "sahne"
	if n is GeometryInstance3D:
		res(n.material_override, src); res(n.material_overlay, src)
	if n is MeshInstance3D and n.mesh:
		res(n.mesh, src)
		for i in n.get_surface_override_material_count(): res(n.get_surface_override_material(i), src)
		if n.skin or (n.mesh is ArrayMesh and n.mesh.get_blend_shape_count() > 0):
			for i in n.mesh.get_surface_count(): add("sahne", "örnek başına kemikli köşe (en az)", 1, 0, 64)
	elif n is MultiMeshInstance3D and n.multimesh:
		var mm = n.multimesh
		var pth := []
		var q = n
		while q and q != main and q != get_tree().root:
			pth.push_front(RegEx.create_from_string('[@0-9]+').sub(String(q.name), '#', true) + ('<' + q.get_script().resource_path.get_file() + '>' if q.get_script() else ''))
			q = q.get_parent()
		var kk = '/'.join(pth.slice(0, 4)) + ' mesh=' + (mm.mesh.resource_name if mm.mesh else '-') + ' vis=' + str(n.visibility_range_end)
		if not mms.has(kk): mms[kk] = [0, 0, {}]
		if not mms[kk][2].has(mm):
			mms[kk][0] += 1; mms[kk][1] += mm.instance_count; mms[kk][2][mm] = 1
		res(mm, src)
	elif n is Skeleton3D: buf(src, "iskelet", n.get_bone_count() * 48)
	elif n is GPUParticles3D: add(src, "parçacık (en az 3)", 3, 0, 192)
	for c in n.get_children(): node(c)
func scripts(d: String, out: Array) -> void:
	for f in DirAccess.get_files_at(d):
		if f.ends_with(".gd"): out.append(d + "/" + f)
	for s in DirAccess.get_directories_at(d): scripts(d + "/" + s, out)
func mb(i) -> float: return RenderingServer.get_rendering_info(i) / 1048576.0
func _ready() -> void:
	await get_tree().create_timer(4.0).timeout
	print("VP surucu ", RenderingServer.get_current_rendering_driver_name(), " toplam %.0f doku %.0f tampon %.0f" % [mb(5), mb(3), mb(4)])
	var l := []
	scripts("res://scripts", l)
	for p in l:
		if not ResourceLoader.has_cached(p): continue
		var s = load(p)
		if not s is GDScript: continue
		for pr in s.get_property_list():
			if int(pr["usage"]) & PROPERTY_USAGE_SCRIPT_VARIABLE:
				res(s.get(pr["name"]), p.get_file() + ":" + pr["name"])
	node(get_tree().root)
	var ks := st.keys()
	ks.sort_custom(func(a, b): return st[a][2] - st[a][1] > st[b][2] - st[b][1])
	var t := [0, 0.0, 0.0]
	for k in ks:
		for i in 3: t[i] += st[k][i]
	print("VP TOPLAM tampon %d | gercek %.0f MB | d3d12 %.0f MB" % [t[0], t[1] / 1024, t[2] / 1024])
	for k in ks.slice(0, 45): print("VP %-75s %6d | %6.1f MB | d3d12 %6.1f MB" % [k, st[k][0], st[k][1] / 1024, st[k][2] / 1024])
	var mk := mms.keys()
	mk.sort_custom(func(a, b): return mms[a][0] > mms[b][0])
	for k in mk.slice(0, 50): print('MM %6d ag, %7d ornek  %s' % [mms[k][0], mms[k][1], k])
	get_tree().quit()
