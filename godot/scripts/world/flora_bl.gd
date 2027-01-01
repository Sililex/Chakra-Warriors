extends RefCounted
## Yeni dünya bitki örtüsü (2026-12-16): Vegetation'ın tür numaraları (ağaç, çam, çalı, kaya...) Blender modelleriyle eşlenir.
## glb tek ArrayMesh'e toplanır (malzeme başına yüzey, MultiMesh için). Orta mesafe kopyası: yaprak kartlarının üçte biri kalır,
## kalanlar 1,6 kat büyür (taç dolu görünür, üçgen ~1/3). NO_FLORA_BL=1: eski yordamsal bitkiler.

const DIRS := ["res://assets/world_bl/nature/", "res://assets/world_bl/flora/", "res://assets/world_bl/common/"]
const MAP := {
	0: ["flora_broadleaf_a", "flora_broadleaf_b", "flora_broadleaf_c"],
	1: ["pine_coast_wind_a", "pine_coast_wind_b", "flora_ladin_A", "flora_ladin_B"],
	2: ["dead_tree_ame_a", "dead_tree_ame_b", "dead_tree_ame_c"],
	3: ["gc_wind_succulent_a", "gc_wind_succulent_b"],
	4: ["flora_granit_A", "flora_granit_B", "flora_granit_C"],
	5: ["tree_deathforest_giant_a", "tree_deathforest_giant_b"],
	6: ["flora_bambu_A", "flora_bambu_B", "flora_bambu_C"],
	7: ["palm_oasis_a", "palm_oasis_b", "date_palm_a"],
	8: ["flora_shrub_a", "flora_shrub_b", "flora_shrub_c"],
	9: ["tree_konoha_young_a", "tree_konoha_young_b", "flora_mese_A", "flora_mese_B"],
	10: ["gc_fern_a", "gc_fern_b"],
	11: ["granite_mass_a", "granite_mass_b"],
	12: ["gc_clover_patch", "gc_flowers_wild_a", "gc_flowers_wild_b", "gc_flowers_wild_c"],
	14: ["gc_mushrooms_a"],
	15: ["gc_grass_tall_a", "gc_grass_tall_b"],
	16: ["gc_reeds_a", "gc_reeds_b"],
	17: ["gc_wind_shrub_a", "gc_wind_shrub_b"],
	18: ["flora_shrub_a", "flora_shrub_b"],
	19: ["gc_moss_mound_a", "gc_moss_mound_b"],
	20: ["flora_kar_yastigi_A", "flora_kar_yastigi_B"],
}

static var _cache := {}


static func enabled() -> bool:
	return OS.get_environment("NO_FLORA_BL") == ""


static func _path(nm: String) -> String:
	for d in DIRS:
		if ResourceLoader.exists(d + nm + ".glb"):
			return d + nm + ".glb"
	return ""


## [tam, orta] ArrayMesh; model yoksa []
static func meshes(nm: String) -> Array:
	if _cache.has(nm):
		return _cache[nm]
	var p := _path(nm)
	if p == "":
		_cache[nm] = []
		return []
	var out0 := merge_path(p)
	_cache[nm] = out0
	return out0


## glb -> [tam, orta] ArrayMesh (malzeme başına yüzey; çarpışma düğümleri hariç)
static func merge_path(p: String) -> Array:
	var root: Node3D = (load(p) as PackedScene).instantiate()
	var by_mat := {}
	var by_mat1 := {}   # modelin kendi hafif hâli (_lod1): tam modele EKLENMEZ, orta uzaklıkta onun yerine çizilir
	var mats := {}
	for mi0 in root.find_children("*", "MeshInstance3D", true, false):
		var mi := mi0 as MeshInstance3D
		var nml := String(mi.name).to_lower()
		if mi.mesh == null or nml.ends_with("only") or nml.ends_with("-col") or nml.contains("_col_") or nml.begins_with("col_"):
			continue
		var xf := _rel(mi, root)
		for si in mi.mesh.get_surface_count():
			var mat: Material = mi.get_surface_override_material(si)
			if mat == null:
				mat = mi.mesh.surface_get_material(si)
			# aynı malzeme farklı köşe biçimiyle gelebilir (renkli / renksiz, ikinci UV): biçim ayrı grup (karışınca çöküyordu)
			var fmt: int = mi.mesh.surface_get_format(si) & (Mesh.ARRAY_FORMAT_NORMAL | Mesh.ARRAY_FORMAT_TANGENT | Mesh.ARRAY_FORMAT_COLOR | Mesh.ARRAY_FORMAT_TEX_UV | Mesh.ARRAY_FORMAT_TEX_UV2 | Mesh.ARRAY_FORMAT_BONES | Mesh.ARRAY_FORMAT_WEIGHTS | Mesh.ARRAY_FORMAT_INDEX | Mesh.ARRAY_FORMAT_CUSTOM0 | Mesh.ARRAY_FORMAT_CUSTOM1)
			if mi.mesh.surface_get_primitive_type(si) != Mesh.PRIMITIVE_TRIANGLES:
				continue
			var kaynak: Mesh = mi.mesh
			var ks := si
			if fmt & Mesh.ARRAY_FORMAT_BONES or (mi.mesh is ArrayMesh and (mi.mesh as ArrayMesh).get_blend_shape_count() > 0):
				# kemikli bitki (palmiye, ot, kamış): duruş hâliyle birleşir; eskiden atlanıyordu, köy ve bölgelerde hiç görünmüyordu
				var ha := mi.mesh.surface_get_arrays(si).duplicate()
				ha[Mesh.ARRAY_BONES] = null
				ha[Mesh.ARRAY_WEIGHTS] = null
				kaynak = ArrayMesh.new()
				(kaynak as ArrayMesh).add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ha)
				ks = 0
				fmt &= ~(Mesh.ARRAY_FORMAT_BONES | Mesh.ARRAY_FORMAT_WEIGHTS)
			var key := "%d|%d" % [mat.get_rid().get_id() if mat else 0, fmt]
			var hedef: Dictionary = by_mat1 if nml.contains("_lod1") else by_mat
			if not hedef.has(key):
				hedef[key] = SurfaceTool.new()
				mats[key] = mat
			(hedef[key] as SurfaceTool).append_from(kaynak, ks, xf)
	var full := ArrayMesh.new()
	var mid := ArrayMesh.new()
	for key in by_mat:
		var st: SurfaceTool = by_mat[key]
		var mat: Material = mats[key]
		if mat is StandardMaterial3D:
			var sm := (mat as StandardMaterial3D)
			if sm.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or sm.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA:
				# 2026-12-21: iki yüzlü çizim (CULL_DISABLED) yaprak kümelerini kareden kareye yanıp söndürüyordu (ölçüm: tek yüz %0,6 / çift
				# yüz %4,5). Kart tek yüzlü çizilir, arka yüz aşağıda ters çevrilmiş ayrı üçgen olarak eklenir (_iki_yuz)
				sm.cull_mode = BaseMaterial3D.CULL_BACK
				sm.specular_mode = BaseMaterial3D.SPECULAR_DISABLED   # yaprak güneşe karşı bej / plastik parlıyordu
				sm.metallic_specular = 0.0
				# yaprak kartı kendi tacının gölgesini almaz: kartlar birbirine gölge düşürüp güneş döndükçe her karede yer değiştiriyordu
				# (yapraklarda gelip giden gölge); taç gölgesi yere düşmeye devam eder. Konoha'nın kendi ağaçlarıyla aynı ayar
				sm.disable_receive_shadows = true
				sm.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE_AND_TO_ONE
				sm.alpha_antialiasing_edge = 0.35
		var arr := st.commit_to_arrays()
		if arr[Mesh.ARRAY_COLOR] != null and mat is StandardMaterial3D:
			(mat as StandardMaterial3D).vertex_color_use_as_albedo = true
		# yaprak mı: malzeme yaprak kartı shaderına dönmeden ÖNCE bakılır (sonra ShaderMaterial olur, orta kopya seyreltilmiyordu)
		var leafy := mat is StandardMaterial3D and (mat as StandardMaterial3D).transparency != BaseMaterial3D.TRANSPARENCY_DISABLED
		mat = _yaprak_mat(mat, arr)
		mats[key] = mat
		full.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		full.surface_set_material(full.get_surface_count() - 1, mat)
		if not by_mat1.is_empty():
			continue
		var marr: Array = _thin(arr) if leafy else arr
		if marr.is_empty():
			continue
		mid.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, marr)
		mid.surface_set_material(mid.get_surface_count() - 1, mat)
	for key in by_mat1:
		var a1: Array = (by_mat1[key] as SurfaceTool).commit_to_arrays()
		if a1[Mesh.ARRAY_COLOR] != null and mats[key] is StandardMaterial3D:
			(mats[key] as StandardMaterial3D).vertex_color_use_as_albedo = true
		# modelin kendi hafif hâli (_lod1) de aynı yaprak kartı malzemesiyle çizilir: ham malzemede kalınca orta uzaklıkta
		# ağaç yaprakları yanıp sönmeye devam ediyordu (2026-12-21, "bazı ağaçlarda hâlâ var")
		mid.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a1)
		mid.surface_set_material(mid.get_surface_count() - 1, _yaprak_mat(mats[key], a1))
	root.free()
	return [full, mid if mid.get_surface_count() > 0 else full]


## yaprak kartı seyreltme: üçgenler ikişer (dörtgen kart) gruplanır; her 3 karttan 1'i kalır, kart merkezine göre 1,6 kat
## yaprak kartının arka yüzü: aynı köşeler ters sırada, normal ters (tek yüzlü malzemeyle iki yandan görünür, yanıp sönmez)
## yaprak kartı malzemesi: taç yönlü ışık (yaprak_kart.gdshader); aynı kaynak malzeme + taç yüksekliği tek malzeme
static var _ym := {}
static func _yaprak_mat(mat: Material, arr: Array) -> Material:
	if not (mat is StandardMaterial3D) or (mat as StandardMaterial3D).transparency == BaseMaterial3D.TRANSPARENCY_DISABLED:
		return mat
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var lo := INF
	var hi := -INF
	for v in vs:
		lo = minf(lo, v.y)
		hi = maxf(hi, v.y)
	var ty := snappedf(lo + (hi - lo) * 0.45, 0.5)
	var k := "%d|%.1f" % [mat.get_instance_id(), ty]
	if _ym.has(k):
		return _ym[k]
	var sm := mat as StandardMaterial3D
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/yaprak_kart.gdshader")
	m.set_shader_parameter("tex", sm.albedo_texture)
	m.set_shader_parameter("tac_y", ty)
	m.set_shader_parameter("esik", sm.alpha_scissor_threshold)
	m.resource_name = sm.resource_name
	_ym[k] = m
	return m


## Ham yüklenen sahne (köy kurucularında doğrudan instantiate edilen çit / çalı sırası): yaprak kartı yüzeyleri aynı yaprak
## malzemesine geçer. Yalnız adı yaprak olan malzemeler (perde, bayrak gibi delikli kumaşlar dokunulmaz).
const YAPRAK_AD := ["leaf", "foliage", "needle", "hedge", "azalea", "ivy", "shrub", "bush"]
static func yaprak_sahne(n: Node) -> void:
	for mi0 in n.find_children("*", "MeshInstance3D", true, false):
		var mi := mi0 as MeshInstance3D
		if mi.mesh == null:
			continue
		var ab := mi.mesh.get_aabb()
		for si in mi.mesh.get_surface_count():
			var mat: Material = mi.get_surface_override_material(si)
			if mat == null:
				mat = mi.mesh.surface_get_material(si)
			if not (mat is StandardMaterial3D) or (mat as StandardMaterial3D).transparency == BaseMaterial3D.TRANSPARENCY_DISABLED:
				continue
			var ad := mat.resource_name.to_lower()
			var ok := false
			for w in YAPRAK_AD:
				if ad.contains(w):
					ok = true
					break
			if not ok:
				continue
			var ty := snappedf(ab.position.y + ab.size.y * 0.45, 0.25)
			var c := ab.get_center()
			var hn := mi.mesh.resource_name.contains("tacn")   # tek parça model: taç yönü köşe normalinde
			var k := "%d|s|%.2f|%.2f|%.2f" % [mat.get_instance_id(), ty, c.x, c.z] if not hn else "%d|n" % mat.get_instance_id()
			if not _ym.has(k):
				var m := ShaderMaterial.new()
				m.shader = load("res://shaders/yaprak_kart.gdshader")
				m.set_shader_parameter("tex", (mat as StandardMaterial3D).albedo_texture)
				m.set_shader_parameter("tac_y", ty)
				m.set_shader_parameter("tac_xz", Vector2(c.x, c.z))
				m.set_shader_parameter("hazir_n", hn)
				m.set_shader_parameter("esik", (mat as StandardMaterial3D).alpha_scissor_threshold)
				m.resource_name = mat.resource_name
				_ym[k] = m
			# örneğe değil örgünün kendisine: köy birleştirmesi örnek üzerinde malzemesi değişmiş parçayı atlıyor (birleşmez, FPS düşer)
			if mi.get_surface_override_material(si) != null:
				mi.set_surface_override_material(si, _ym[k])
			else:
				mi.mesh.surface_set_material(si, _ym[k])


static func _iki_yuz(arr: Array) -> Array:
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var n0 := vs.size()
	var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
	if idx.is_empty():
		idx.resize(n0)
		for i in n0:
			idx[i] = i
	var out := arr.duplicate()
	# taç normali: her kart kendi düz normaliyle değil, tacın ortasından dışa bakan normalle ışık alır (yaprak kartı tekniği).
	# Kartların düz normali güneş azıcık dönünce kümeyi aydınlık / karanlık arasında atlatıyordu (ölçüm: güneş kapalı %1,5, açık %4,9)
	var bb := AABB(vs[0], Vector3.ZERO)
	for i in n0:
		bb = bb.expand(vs[i])
	var mrk := bb.get_center() - Vector3(0, bb.size.y * 0.15, 0)
	var on := PackedVector3Array()
	on.resize(n0)
	for i in n0:
		var d := vs[i] - mrk
		on[i] = (d / Vector3(maxf(bb.size.x, 0.1), maxf(bb.size.y, 0.1), maxf(bb.size.z, 0.1))).normalized()
	for k in Mesh.ARRAY_MAX:
		if k == Mesh.ARRAY_INDEX or arr[k] == null:
			continue
		var v = arr[k].duplicate()
		if k == Mesh.ARRAY_NORMAL:
			v = on.duplicate()
			v.append_array(on)   # arka yüz de dışa bakar: iki yandan aynı ışık
		elif k == Mesh.ARRAY_TANGENT:
			var tt: PackedFloat32Array = arr[k]
			for i in tt.size():
				v.append(-tt[i] if i % 4 < 3 else tt[i])
		else:
			v.append_array(arr[k])
		out[k] = v
	var ni := idx.duplicate()
	for t in idx.size() / 3:
		ni.append(idx[t * 3] + n0)
		ni.append(idx[t * 3 + 2] + n0)
		ni.append(idx[t * 3 + 1] + n0)
	out[Mesh.ARRAY_INDEX] = ni
	return out


static func _thin(arr: Array) -> Array:
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
	if idx.is_empty():
		idx.resize(vs.size())
		for i in vs.size():
			idx[i] = i
	var out_idx := PackedInt32Array()
	var nv := vs.duplicate()
	var moved := {}
	var tris := idx.size() / 3
	var q := 0
	while q * 2 < tris:
		var a := q * 6
		var b := mini(a + 6, idx.size())
		if q % 4 == 0:
			var c := Vector3.ZERO
			var cnt := 0
			for k in range(a, b):
				c += vs[idx[k]]
				cnt += 1
			c /= maxf(cnt, 1)
			for k in range(a, b):
				var vi := idx[k]
				if not moved.has(vi):
					nv[vi] = c + (vs[vi] - c) * 1.8
					moved[vi] = true
				out_idx.append(vi)
		q += 1
	if out_idx.size() < 3:
		return []
	var r := arr.duplicate()
	r[Mesh.ARRAY_VERTEX] = nv
	r[Mesh.ARRAY_INDEX] = out_idx
	return r


## basılabilir dallar: modelin kendi dal çarpışmalarından (b0_1 … b0_5) kapsül [başı, sonu, yarıçap]
static var _dal := {}
static func dallar(nm: String) -> Array:
	if _dal.has(nm):
		return _dal[nm]
	_dal[nm] = []
	var p := "res://assets/world_bl/nature/%s.glb" % nm
	if not nm.begins_with("tree_konoha_giant") or not ResourceLoader.exists(p):
		return _dal[nm]
	var root: Node3D = (load(p) as PackedScene).instantiate()
	var g := {}
	for cs: CollisionShape3D in root.find_children("*", "CollisionShape3D", true, false):
		var ad := String(cs.get_parent().name)
		var i := ad.rfind("_b")
		if i < 0 or cs.shape == null or not ad.substr(i + 2, 1).is_valid_int():
			continue
		var k := ad.substr(i + 2, 1)
		var ab := AABB()
		var ilk := true
		for v: Vector3 in (cs.shape.points if cs.shape is ConvexPolygonShape3D else cs.shape.get_faces() if cs.shape is ConcavePolygonShape3D else PackedVector3Array()):
			var w := _rel(cs, root) * v
			ab = AABB(w, Vector3.ZERO) if ilk else ab.expand(w)
			ilk = false
		if not g.has(k):
			g[k] = []
		g[k].append([ab.get_center(), ab.size.y * 0.5])
	root.free()
	for k in g:
		var l: Array = g[k]
		if l.size() < 2:
			continue
		l.sort_custom(func(a, b): return Vector2(a[0].x, a[0].z).length() < Vector2(b[0].x, b[0].z).length())
		var a: Vector3 = l[0][0]
		var b: Vector3 = l[-1][0]
		_dal[nm].append([a - (b - a) * 0.25, b + (b - a) * 0.15, clampf(float(l[-1][1]), 0.25, 0.6)])
	return _dal[nm]


static func _rel(n: Node3D, top: Node3D) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var c: Node = n
	while c != null and c != top:
		if c is Node3D:
			xf = (c as Node3D).transform * xf
		c = c.get_parent()
	return xf
