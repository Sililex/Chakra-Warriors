extends Node
## YENİ DÜNYA adım 3: Konoha (plan/YENI_DUNYA/02_KONOHA.md) Blender modelleriyle, katlar yer şeklinden.
## Kuzey = -z. Hokage kayalığı z = -200 (60 m), önünde amfi gibi kavisli setler: kayalık merkezinden (0,-200) uzaklığa göre
## K3 yar sekisi 22 m (d < 75: Hokage binası + yönetim), K2 setleri 18 / 14 / 10 m (d < 100 / 125 / 150), K1 çarşı düzlüğü 6 m.
## Sur (0,-20) merkezli 230 m daire, kuzeyde kayalığa bağlanır. Naka nehri kayalık dibinden şelaleyle çıkar, setleri yararak
## doğudan güneye akar; doğusunda Uchiha semti. Görüntü _tmp/konoha_bl/*.png, satırlar "KB".
var main: Node
## KB_PART=koy: Ölüm Ormanı kurulmaz (bellek); KB_PART=orman: yalnız Ölüm Ormanı görüntüleri
var PART := OS.get_environment("KB_PART")
## gezme kipi (KB_WALK=1 ya da exe adında KONOHA): çekim yok, oyuncu yeni Konoha'da yürür; zemin ve yapılar katı
var WALK := OS.get_environment("KB_WALK") == "1" or OS.get_executable_path().get_file().to_upper().contains("KONOHA")
var _wenv = null
var _wload: CanvasLayer = null
var _hgrid := PackedFloat32Array()
var _sd_cache := {}


## ardışık karelerde değişen piksel oranı (oyuncu duruyor): titreşim ölçüsü
func _flick(tag: String) -> void:
	await _w(1.0)
	var prev: Image = null
	var tot := 0.0
	for k in 8:
		await get_tree().process_frame
		var im := get_viewport().get_texture().get_image()
		im.resize(320, 172)
		if prev:
			var n := 0
			for y in 172:
				for x in 320:
					var a := im.get_pixel(x, y)
					var b := prev.get_pixel(x, y)
					if absf(a.v - b.v) > 0.08:
						n += 1
			tot += n / (320.0 * 172.0)
		prev = im
	print("KB titreşim ", tag, " %", snappedf(tot / 7.0 * 100.0, 0.01))
	get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/w_fl_%s.png" % tag)


## arazi yüksekliği: arazi ızgarasından çift doğrusal (h() her çağrıda gürültü + yol hesabı yapıyordu; oyun sistemleri
## karede binlerce kez soruyor -> 150 ms kare)
func _hfast(x: float, z: float) -> float:
	var stp := SZ / float(_t_n)
	var fx := clampf((x + SZ * 0.5) / stp, 0.0, float(_t_n) - 0.001)
	var fz := clampf((z + SZ * 0.5) / stp, 0.0, float(_t_n) - 0.001)
	var i := int(fx)
	var j := int(fz)
	var tx := fx - i
	var tz := fz - j
	var w := _t_n + 1
	var a := _hgrid[j * w + i]
	var b := _hgrid[j * w + i + 1]
	var c := _hgrid[(j + 1) * w + i]
	var d := _hgrid[(j + 1) * w + i + 1]
	return lerpf(lerpf(a, b, tx), lerpf(c, d, tx), tz)
var _wtime := 0
const SZ := 2400.0
const STEP := 4.0
const CC := Vector2(0, -700)        # kayalık merkezi (setler bu noktaya göre kavisli)
const CLIFF_Z := -700.0
const WALL_C := Vector2(0, -60)
const WALL_R := 800.0
const K1 := 6.0
const K3 := 30.0
const K4 := 112.0
const ARCS := [520.0, 470.0, 420.0, 370.0, 320.0, 270.0]   # set duvarı yarıçapları (dıştan içe), her biri 4 m
const STAIR_A := [0.0, -0.62, 0.62, -1.15, 1.15]   # merdivenli yarıkların açıları (rad)
const HILL := Vector2(-470, -160)    # hastane tepesi
const G := "res://assets/world_bl/ground/"
var O: Vector3
var rng := RandomNumberGenerator.new()
var noise := FastNoiseLite.new()
var cache := {}
var placed: Array[Rect2] = []
var pgrid := {}   # 32 m hücre -> placed dizinleri (hızlı boş arsa denetimi)
var EW: Array[float] = []
var BR: Array = []   # köprüler [z, yaw]
var stats := {}
var houses: Array = []
var cam_leaves: GPUParticles3D
var _t_arr: Array = []
var _t_mesh: ArrayMesh
var _t_n := 0
var _landscape_skip := false
## yol planı yapılara uyar: simge / mekân yapıları arazi kurulmadan ÖNCE bir kez "plan" olarak yerleştirilir (taban izi ölçülür),
## sokak o izin içinden geçmez, her yapıya en yakın sokaktan patika bağlanır. Yapı eklenir / yeri değişirse yol kendiliğinden değişir.
var planning := false
var LINKS: Array = []   # [taban Rect2, patika başı, patika sonu, kaba sınır Rect2, patika var mı]
var _base_only := false

# taban izi: [x_min, x_max, derinlik] (ön yüz z = 0, arka z = -derinlik; ön +z'ye bakar)
var FP := {
	"konoha_home_a": [-1.7, 8.1, 8.1], "konoha_home_b": [-3.1, 5.7, 10.6], "konoha_home_c": [-6.1, 6.1, 9.9],
	"konoha_res_tower_a": [-4.4, 7.3, 8.0], "konoha_res_tower_b": [-4.8, 7.6, 8.8], "konoha_res_tower_c": [-5.2, 8.0, 9.6],
	"konoha_res_block_a": [-6.5, 3.7, 7.9], "konoha_res_block_b": [-7.0, 4.2, 8.5],
	"konoha_uchiha_house_a": [-5.4, 5.8, 9.1], "konoha_uchiha_house_b": [-5.9, 5.9, 10.0],
	"konoha_ramen": [-7.0, 6.6, 7.5], "konoha_bbq": [-10.1, 10.1, 14.4], "konoha_teahouse": [-8.1, 8.1, 8.9],
	"konoha_tailor": [-9.5, 8.1, 11.6], "konoha_weapon_shop": [-9.1, 9.1, 11.7], "konoha_pharmacy": [-9.7, 8.1, 9.6],
	"konoha_inn": [-12.1, 12.1, 17.7], "konoha_gamble": [-10.1, 10.1, 12.3], "konoha_florist": [-6.3, 6.3, 9.6],
	"konoha_bookshop": [-5.3, 5.3, 9.4], "konoha_hotel": [-8.9, 8.9, 12.9], "konoha_scrolls": [-8.1, 8.1, 11.5],
	"konoha_contract_hall": [-10.7, 10.7, 16.8], "konoha_library": [-9.9, 9.9, 15.9], "konoha_archive": [-7.0, 7.0, 10.8],
	"konoha_mission_office": [-7.9, 9.2, 12.3], "konoha_uchiha_police": [-8.3, 8.6, 15.2], "konoha_home_player": [-4.6, 8.6, 10.6], "konoha_dango_shop": [-4.8, 4.8, 7.2],
}
const HOMES := ["konoha_home_a", "konoha_home_b", "konoha_home_c", "konoha_res_tower_a", "konoha_res_tower_b", "konoha_res_tower_c", "konoha_res_block_a", "konoha_res_block_b"]
const SHOPS := ["konoha_dango_shop", "konoha_ramen", "konoha_bbq", "konoha_teahouse", "konoha_tailor", "konoha_weapon_shop", "konoha_pharmacy", "konoha_inn", "konoha_gamble", "konoha_florist", "konoha_bookshop", "konoha_hotel", "konoha_res_block_a", "konoha_res_block_b"]


# ---------------------------------------------------------------- gezme kipi
func _walk_start() -> void:
	main.creator_state = {"slot": 96, "name": "Gezgin", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.25)}
	main._start_new_game()
	await _w(6.0)
	while main.loading != null:
		await _w(0.5)
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if Interiors.inst.inside != "" and not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	main.player.set_physics_process(false)
	main.player.visible = false
	# eski dünya ve insanları sahneden çıkar (görünmez duvar / eski zemin kalmasın)
	for nm in ["world", "actors"]:
		var n = main.get(nm)
		if n is Node and (n as Node).is_inside_tree():
			(n as Node).get_parent().remove_child(n)
	# köy kurulumu birkaç dakika sürer: oyunun yükleme ekranı (yoksa ekranda yalnız gök kalıyordu)
	_wload = CanvasLayer.new()
	_wload.layer = 120
	add_child(_wload)
	var ls: Control = preload("res://scripts/ui/loading_screen.gd").new()
	_wload.add_child(ls)
	await get_tree().process_frame
	var lb := ls.find_child("L", true, false) as Label
	if lb:
		lb.text = LazyFx.g("Lang").t("Konoha kuruluyor") + "..."
	var pb := ls.find_child("B", true, false) as ProgressBar
	if pb:
		pb.value = 0.5
	for i in 3:
		await get_tree().process_frame


const _NOCOL := ["leaf", "grass", "tuft", "flower", "fl0", "foliage", "water", "cloth", "banner", "rope", "cable", "wire", "smoke", "steam", "curtain", "noren", "flag", "bush", "shrub", "plant", "ivy", "vine", "moss", "petal", "blossom", "bloom", "fern", "reed", "weed", "lantern_glow", "light_cone"]   # bitki / kumaş / ışık: içinden geçilir (parkta görünmez duvar olmasın)
var _wshapes := {}
var _wbodies := {}
var _wn := 0
var _wglb := 0
var _glbcol := {}


func _walk_faces(top: Node3D, mi: MeshInstance3D, out: PackedVector3Array) -> void:
	if mi.mesh == null or mi.has_meta("nocol"):
		return
	if mi.material_override is ShaderMaterial and (mi.material_override as ShaderMaterial).shader and "water" in (mi.material_override as ShaderMaterial).shader.resource_path:
		return
	var nm := (String(mi.name) + String(mi.mesh.resource_name)).to_lower()
	for w in _NOCOL:
		if w in nm:
			return
	var ab := mi.get_aabb()
	if maxf(ab.size.x, maxf(ab.size.y, ab.size.z)) < 0.5:
		return
	var xf: Transform3D = top.global_transform.affine_inverse() * mi.global_transform
	var f := mi.mesh.get_faces()
	for v in f:
		out.append(xf * v)


## glb'nin Blender'da çizilmiş çarpışması (merdiven rampası, -col / -colonly): görsel basamaklar yerine bu kullanılır
## (basamak yüzlerinden kurulan çarpışmada merdiven çıkılmıyordu). Concave olanlar tek şekilde birleşir.
## düğümün ata düğüme göre dönüşümü (sahneye eklenmeden önce de çalışır)
func _rel_xf(nd: Node3D, anc: Node) -> Transform3D:
	var t := Transform3D.IDENTITY
	var c: Node = nd
	while c != null and c != anc:
		if c is Node3D:
			t = (c as Node3D).transform * t
		c = c.get_parent()
	return t


func _harvest_col(n: Node3D, cos: Array) -> Array:
	var out: Array = []
	var cf := PackedVector3Array()
	var inv := Transform3D.IDENTITY   # n henüz sahnede değil (global_transform hata verip birim dönüyordu): yerel zincirle
	var have_ramp := false
	# rampaların yatay izleri: basamak yüzleri yalnız rampanın ÜSTÜNDE atlanır; sahanlık / ara düzlük (aynı malzeme) kalır
	# (bütün basamak malzemesi atlanınca zikzak merdivenin sol sahanlığı yok oluyor, oyuncu boşluğa düşüp takılıyordu)
	var ramp_rects: Array = []
	for co in cos:
		if "ramp" in (String((co as Node).name) + String((co as Node).get_parent().name)).to_lower():
			have_ramp = true
			for cs in (co as Node).find_children("*", "CollisionShape3D", true, false):
				var sh0: Shape3D = (cs as CollisionShape3D).shape
				var xf0: Transform3D = _rel_xf(cs as Node3D, n)
				var pts := PackedVector3Array()
				if sh0 is ConcavePolygonShape3D:
					pts = (sh0 as ConcavePolygonShape3D).get_faces()
				elif sh0 is ConvexPolygonShape3D:
					pts = (sh0 as ConvexPolygonShape3D).points
				if pts.is_empty():
					continue
				var rr := Rect2(Vector2((xf0 * pts[0]).x, (xf0 * pts[0]).z), Vector2.ZERO)
				for v in pts:
					var w := xf0 * v
					rr = rr.expand(Vector2(w.x, w.z))
				ramp_rects.append(rr.grow(0.1))
	for co in cos:
		var cnm := (String((co as Node).name) + "|" + String((co as Node).get_parent().name)).to_lower()
		# merdivenli yapıda basamak yüzlerinin çarpışması atlanır (rampa onların yerine): rampa basamak burunlarının ~0.2 m
		# altında kaldığı için ayak basamak kenarına takılıp merdiven hiç çıkılmıyordu (ölçüm: 18 m'de 7.6 m, y değişmedi)
		if OS.get_environment("KB_WALKTEST") != "" and String(n.get_meta("kb_nm", "")).contains("hill_stair"):
			print("KB hill col ", cnm, " ramp=", have_ramp)
		var tread := have_ramp and "stone_warm" in cnm and not "warm_b" in cnm
		var lift := Vector3.ZERO   # rampa kaldırılmaz: basamaklar atlandığı için gerek yok; kaldırınca rampa ağzında 0.3 m eşik oluşup tepe merdiveninde takılıyordu
		for cs in (co as Node).find_children("*", "CollisionShape3D", true, false):
			var sh: Shape3D = (cs as CollisionShape3D).shape
			if sh == null or (cs as CollisionShape3D).disabled:
				continue
			var xf: Transform3D = _rel_xf(cs as Node3D, n).translated(lift)
			if sh is ConcavePolygonShape3D:
				var fs := (sh as ConcavePolygonShape3D).get_faces()
				if tread:
					var k := 0
					while k + 2 < fs.size():
						var a := xf * fs[k]
						var b := xf * fs[k + 1]
						var c3 := xf * fs[k + 2]
						var ctr := (a + b + c3) / 3.0
						var on_ramp := false
						for rr in ramp_rects:
							if (rr as Rect2).has_point(Vector2(ctr.x, ctr.z)):
								on_ramp = true
								break
						if not on_ramp:
							cf.append(a)
							cf.append(b)
							cf.append(c3)
						k += 3
				else:
					for v in fs:
						cf.append(xf * v)
			elif tread:
				continue
			else:
				out.append([sh, xf])
	if cf.size() >= 3:
		var c := ConcavePolygonShape3D.new()
		c.set_faces(cf)
		out.append([c, Transform3D.IDENTITY])
	return out


func _walk_add(top: Node3D, key: String) -> void:
	var gk := String(top.get_meta("kb_nm", ""))
	if gk != "" and _glbcol.has(gk) and not (_glbcol[gk] as Array).is_empty():
		var p0 := top.global_position
		var ck0 := Vector2i(floori(p0.x / 96.0), floori(p0.z / 96.0))
		if not _wbodies.has(ck0):
			var b0 := StaticBody3D.new()
			get_tree().current_scene.add_child(b0)
			_wbodies[ck0] = b0
		for e in _glbcol[gk]:
			var c0 := CollisionShape3D.new()
			c0.shape = e[0]
			(_wbodies[ck0] as StaticBody3D).add_child(c0)
			c0.global_transform = top.global_transform * (e[1] as Transform3D)
		_wn += 1
		_wglb += 1
		return
	if not _wshapes.has(key):
		var f := PackedVector3Array()
		if top is MeshInstance3D:
			_walk_faces(top, top as MeshInstance3D, f)
		for mi in top.find_children("*", "MeshInstance3D", true, false):
			_walk_faces(top, mi as MeshInstance3D, f)
		var sh: ConcavePolygonShape3D = null
		if f.size() >= 3:
			sh = ConcavePolygonShape3D.new()
			sh.set_faces(f)
		_wshapes[key] = sh
	if _wshapes[key] == null:
		return
	var p := top.global_position
	var ck := Vector2i(floori(p.x / 96.0), floori(p.z / 96.0))
	if not _wbodies.has(ck):
		var b := StaticBody3D.new()
		get_tree().current_scene.add_child(b)
		_wbodies[ck] = b
	var c := CollisionShape3D.new()
	c.shape = _wshapes[key]
	(_wbodies[ck] as StaticBody3D).add_child(c)
	c.global_transform = top.global_transform
	_wn += 1


func _walk_scan(n: Node) -> void:
	for ch in n.get_children():
		if ch is CollisionObject3D or ch is MultiMeshInstance3D or ch is GPUParticles3D:
			continue
		if ch.has_meta("kb_nm"):
			_walk_add(ch as Node3D, String(ch.get_meta("kb_nm")))
		elif ch is MeshInstance3D:
			if (ch as MeshInstance3D).mesh != null and (ch as MeshInstance3D).mesh != _t_mesh:
				_walk_add(ch as Node3D, "m%d" % (ch as MeshInstance3D).mesh.get_rid().get_id())
		else:
			_walk_scan(ch)


func _walk_collide(root: Node3D) -> void:
	var t0 := Time.get_ticks_msec()
	var hm := HeightMapShape3D.new()
	hm.map_width = _t_n + 1
	hm.map_depth = _t_n + 1
	var vs: PackedVector3Array = _t_arr[Mesh.ARRAY_VERTEX]
	var d := PackedFloat32Array()
	d.resize(vs.size())
	for k in vs.size():
		d[k] = vs[k].y
	hm.map_data = d
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	cs.shape = hm
	cs.scale = Vector3(SZ / float(_t_n), 1.0, SZ / float(_t_n))
	sb.add_child(cs)
	root.add_child(sb)
	_walk_scan(root)
	print("KB yürüme çarpışma: ", _wn, " yapı (", _wglb, " glb çarpışmalı, ", _glbcol.size(), " tür), ", _wshapes.size(), " şekil, ", _wbodies.size(), " gövde, ", Time.get_ticks_msec() - t0, " ms")


## gezme kipi çizim toplama: aynı modelden tekrar eden küçük parçalar (ev çevresi eşyası, direk, bank, saksı, patika taşı...)
## 96 m'lik bölgede tek MultiMesh olur: binlerce ayrı çizim çağrısı yerine bölge başına bir tane. Sallanan (animasyonlu)
## eşyalar, ışık taşıyanlar ve büyük gövdeler dokunulmaz. Çarpışma bundan ÖNCE kurulur.
func _walk_batch(root: Node3D) -> void:
	var t0 := Time.get_ticks_msec()
	var groups := {}
	var anim_top := {}
	var n_in := 0
	for mi0 in root.find_children("*", "MeshInstance3D", true, false):
		var mi := mi0 as MeshInstance3D
		if mi.mesh == null or mi.mesh == _t_mesh or mi.skin != null or mi.skeleton != NodePath("") and mi.get_node_or_null(mi.skeleton) is Skeleton3D:
			continue
		if not mi.is_visible_in_tree() or mi.visibility_range_end > 0.0:
			continue
		var sko := false
		for si in mi.get_surface_override_material_count():
			if mi.get_surface_override_material(si) != null:
				sko = true
		if sko:
			continue
		var ab: AABB = mi.global_transform * mi.get_aabb()
		var d := maxf(ab.size.x, maxf(ab.size.y, ab.size.z))
		if d > 8.0:
			continue
		var top: Node = mi.get_parent()
		while top and top != root and not top.has_meta("kb_nm"):
			top = top.get_parent()
		if top == null or top == root:
			continue
		if not anim_top.has(top):
			anim_top[top] = not top.find_children("*", "AnimationPlayer", true, false).is_empty() or not top.find_children("*", "Light3D", true, false).is_empty()
		if anim_top[top]:
			continue
		var p := mi.global_position
		var ck := Vector2i(floori(p.x / 96.0), floori(p.z / 96.0))
		var key := [ck, mi.mesh.get_rid().get_id(), mi.material_override.get_rid().get_id() if mi.material_override else 0, int(mi.cast_shadow)]
		if not groups.has(key):
			groups[key] = []
		groups[key].append(mi)
	var n_mm := 0
	for key in groups:
		var arr: Array = groups[key]
		if arr.size() < 3:
			continue
		var m0 := arr[0] as MeshInstance3D
		var ck: Vector2i = key[0]
		var org := Vector3((ck.x + 0.5) * 96.0, 0.0, (ck.y + 0.5) * 96.0)
		org.y = h(org.x, org.z)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = m0.mesh
		mm.instance_count = arr.size()
		var dmax := 0.0
		for i in arr.size():
			var mi := arr[i] as MeshInstance3D
			var xf := mi.global_transform
			xf.origin -= org
			mm.set_instance_transform(i, xf)
			var ab: AABB = mi.global_transform * mi.get_aabb()
			dmax = maxf(dmax, maxf(ab.size.x, maxf(ab.size.y, ab.size.z)))
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.material_override = m0.material_override
		mmi.cast_shadow = m0.cast_shadow if dmax >= 6.0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mmi.position = org
		# bölgenin merkezinden ölçülür: bölge yarı köşegeni + parçanın kendi menzili
		mmi.visibility_range_end = 68.0 + clampf(dmax * 22.0, 35.0, 180.0)
		mmi.visibility_range_end_margin = 12.0
		root.add_child(mmi)
		for mi in arr:
			(mi as Node).get_parent().remove_child(mi)
			(mi as Node).free()
		n_in += arr.size()
		n_mm += 1
	print("KB toplama: ", n_in, " parça -> ", n_mm, " MultiMesh, ", Time.get_ticks_msec() - t0, " ms")


## uzak modeller (Blender lod_bake.py: kapalı kabuk, aynı siluet ~%95, 1500 üçgen, köşe rengiyle duvar / çatı renkleri):
## LOD_D'den yakında detaylı yapı, uzakta uzak model. Yüksekten şehir görünür kalır, üçgen 10 kat düşer.
const LOD_D := 95.0
var _lod_cache := {}
const _LOD_KEEP := ["leaf", "grass", "tuft", "flower", "foliage", "shrub", "tree_", "tree1", "tree2", "bush", "ivy", "vine", "moss",
	"petal", "fern", "reed", "weed", "lantern_glow", "light_cone", "smoke", "steam", "cloth", "banner", "noren", "flag", "rope",
	"cable", "wire", "gc_", "fld_", "_br0", "_br1", "_br2", "_br3", "_br4", "trunk"]
var _lod_mat: StandardMaterial3D = null


func _walk_lod_models(root: Node3D) -> void:
	var t0 := Time.get_ticks_msec()
	if _lod_mat == null:
		_lod_mat = StandardMaterial3D.new()
		_lod_mat.vertex_color_use_as_albedo = true
		_lod_mat.vertex_color_is_srgb = false
		_lod_mat.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		_lod_mat.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
		_lod_mat.roughness = 1.0
	var n := 0
	for top in root.find_children("*", "Node3D", true, false):
		if not top.has_meta("kb_nm"):
			continue
		var nm := String(top.get_meta("kb_nm"))
		if not _lod_cache.has(nm):
			var pth := "res://assets/world_bl/lod/" + nm + "_lod.glb"
			_lod_cache[nm] = load(pth) if ResourceLoader.exists(pth) else null
		if _lod_cache[nm] == null:
			continue
		var lod: Node3D = (_lod_cache[nm] as PackedScene).instantiate()
		lod.name = "LOD"
		(top as Node3D).add_child(lod)
		for mi in lod.find_children("*", "MeshInstance3D", true, false):
			var g := mi as MeshInstance3D
			g.material_override = _lod_mat
			g.visibility_range_begin = LOD_D
			g.visibility_range_begin_margin = 4.0
			g.visibility_range_end = 1600.0
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF   # 70 m gölge mesafesinin dışında zaten
		for g2 in (top as Node).find_children("*", "GeometryInstance3D", true, false):
			if g2.get_parent() == lod or (g2 as Node).is_ancestor_of(lod) or lod.is_ancestor_of(g2):
				continue
			var gi := g2 as GeometryInstance3D
			# uzak modelde olmayan parçalar (ağaç, yaprak, bitki, kumaş): kendi menzilleriyle kalır, yoksa uzakta kaybolurlardı
			var gnm := (String(gi.name) + "|" + String(gi.get_parent().name)).to_lower()
			var keep := false
			for w in _LOD_KEEP:
				if w in gnm:
					keep = true
					break
			if keep:
				continue
			if gi.visibility_range_end == 0.0 or gi.visibility_range_end > LOD_D:
				gi.visibility_range_end = LOD_D
				gi.visibility_range_end_margin = 4.0
		n += 1
	print("KB uzak model: ", n, " yapı, ", Time.get_ticks_msec() - t0, " ms")


## çok parçalı, hep birlikte görünen yapılar (kayalık modülü: 55 parça, cep parkı: 61 çit parçası): parçalar malzemeye göre
## tek örgüde birleşir (ölçüm: şehre bakışta 2.700 nesne bu üç türden). Ağaç / yaprak parçaları rüzgâr için ayrı kalır.
const _MERGE := ["konoha_pocket_park"]   # kayalık modüllerinin parçaları çam / çalı: yaprak gölgelendiricisi yerel yükseklik ve kart merkezi kullanır, birleşmez
var _merge_cache := {}


func _walk_merge(root: Node3D) -> void:
	var t0 := Time.get_ticks_msec()
	var n := 0
	var freed := 0
	for top in root.find_children("*", "Node3D", true, false):
		if not top.has_meta("kb_nm") or not (String(top.get_meta("kb_nm")) in _MERGE):
			continue
		var nm := String(top.get_meta("kb_nm"))
		var parts: Array = []
		for m in top.find_children("*", "MeshInstance3D", true, false):
			var mi := m as MeshInstance3D
			if mi.mesh == null or not mi.visible:
				continue
			var gnm := (String(mi.name) + "|" + String(mi.get_parent().name)).to_lower()
			var keep := false
			for w in _LOD_KEEP:
				if w in gnm:
					keep = true
					break
			if not keep:
				parts.append(mi)
		if parts.size() < 4:
			continue
		if not _merge_cache.has(nm):
			var inv := (top as Node3D).global_transform.affine_inverse()
			var by_mat := {}
			for mi in parts:
				for si in (mi as MeshInstance3D).mesh.get_surface_count():
					var mat: Material = (mi as MeshInstance3D).get_surface_override_material(si)
					if mat == null:
						mat = (mi as MeshInstance3D).mesh.surface_get_material(si)
					if not by_mat.has(mat):
						var st0 := SurfaceTool.new()
						by_mat[mat] = st0
					(by_mat[mat] as SurfaceTool).append_from((mi as MeshInstance3D).mesh, si, inv * (mi as MeshInstance3D).global_transform)
			var am := ArrayMesh.new()
			for mat in by_mat:
				var st := by_mat[mat] as SurfaceTool
				st.commit(am)
				am.surface_set_material(am.get_surface_count() - 1, mat)
			_merge_cache[nm] = am
		var cm := MeshInstance3D.new()
		cm.name = "birlesik"
		cm.mesh = _merge_cache[nm]
		(top as Node3D).add_child(cm)
		for mi in parts:
			(mi as Node).queue_free()
			freed += 1
		n += 1
	print("KB birleştirme: ", n, " yapı, ", freed, " parça silindi, ", Time.get_ticks_msec() - t0, " ms")


## gezme kipi çizim bütçesi: her parça boyuna göre uzakta çizilmez (şehre bakınca 2 FPS: binlerce yapının her parçası
## her karede çiziliyordu); küçük eşyanın gölgesi yok
## yaprak kartı titremesi: kamera dönünce kesik saydamlık (alpha scissor) kenarları piksel piksel açılıp kapanıyordu;
## MSAA örnekleriyle kenar yumuşatma (alpha to coverage) + dokunun uzak kademeleri
func _walk_leaf_aa(root: Node3D) -> void:
	var seen := {}
	var n := 0
	var meshes: Array = []
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		if (mi as MeshInstance3D).mesh:
			meshes.append((mi as MeshInstance3D).mesh)
	for mmi in root.find_children("*", "MultiMeshInstance3D", true, false):
		var mm := (mmi as MultiMeshInstance3D).multimesh
		if mm and mm.mesh:
			meshes.append(mm.mesh)
	for m in meshes:
		if seen.has(m):
			continue
		seen[m] = true
		for si in (m as Mesh).get_surface_count():
			var mt := (m as Mesh).surface_get_material(si)
			if mt is BaseMaterial3D and (mt as BaseMaterial3D).transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR and not seen.has(mt):
				seen[mt] = true
				var bm := mt as BaseMaterial3D
				bm.alpha_antialiasing_mode = BaseMaterial3D.ALPHA_ANTIALIASING_ALPHA_TO_COVERAGE_AND_TO_ONE
				bm.alpha_antialiasing_edge = 0.35
				bm.disable_receive_shadows = true
				# yaprak kartı kendi tacının gölgesini almaz: çift yüzlü kartlar birbirine ve kendine gölge düşürüp rüzgârla
				# her karede yer değiştiriyordu (gölge titremesi); taç gölgesi yere düşmeye devam eder
				bm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				n += 1
	if get_viewport().msaa_3d == Viewport.MSAA_DISABLED:
		get_viewport().msaa_3d = Viewport.MSAA_2X   # kenar yumuşatma MSAA örneği ister
	# kamera dönerken gölge kenarı ve yaprak kartı piksel piksel kayıyordu (her karede farklı örnek): zamansal kenar
	# yumuşatma (TAA) ardışık kareleri harmanlar, titreşimin ikisini birden söndürür
	get_viewport().use_taa = true
	print("KB yaprak kenar yumuşatma: ", n, " malzeme")


func _walk_lod(root: Node3D) -> void:
	var n := 0
	for mi in root.find_children("*", "GeometryInstance3D", true, false):
		var g3 := mi as GeometryInstance3D
		if g3 is GPUParticles3D:
			continue
		if g3 is MultiMeshInstance3D:
			if g3.visibility_range_end == 0.0:   # ağaç / koru kümeleri
				g3.visibility_range_end = 420.0
			var mmn := ""
			var mm3 := (g3 as MultiMeshInstance3D).multimesh
			if mm3 and mm3.mesh:
				mmn = String(mm3.mesh.resource_name).to_lower()
			if mmn.begins_with("gc_") or g3.visibility_range_fade_mode == GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF:
				# yer örtüsü (çimen tutamı, yonca, çiçek): karedeki üçgenlerin çoğu buydu (170 m'ye kadar, solarak = saydam geçiş);
				# uzakta zemin dokusu zaten çimen: yakında kalsın, solma kapalı
				g3.visibility_range_end = minf(g3.visibility_range_end, 70.0)
				g3.visibility_range_end_margin = 8.0
				g3.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
			elif "kerb" in mmn:
				g3.visibility_range_end = 140.0
				g3.visibility_range_end_margin = 15.0
			continue
		if g3 is MeshInstance3D and (g3 as MeshInstance3D).mesh == _t_mesh:
			continue
		var ab: AABB = g3.global_transform * g3.get_aabb()
		var d := maxf(ab.size.x, maxf(ab.size.y, ab.size.z))
		if d > 150.0:
			continue   # kayalık, sur, nehir: her zaman
		var rng := clampf(d * 16.0, 25.0, 520.0)   # küçük eşya (saksı, fener, tabure): 2 m'lik parça 32 m (önce 44)
		if d >= 3.0:
			# binanın gövde parçaları (duvar, çatı, kat) yapının bütün boyuyla: yüksekten bakınca uzak evler kayboluyordu;
			# yalnız küçük süs / eşya kısa menzilde kalır
			var top := g3.get_parent()
			while top and top != root and not top.has_meta("kb_nm"):
				top = top.get_parent()
			var sd := d
			if top and top != root and top.has_meta("kb_nm"):
				if not _sd_cache.has(top):
					var bb := AABB()
					var first := true
					for m2 in top.find_children("*", "MeshInstance3D", true, false):
						var b2: AABB = (m2 as MeshInstance3D).global_transform * (m2 as MeshInstance3D).get_aabb()
						bb = b2 if first else bb.merge(b2)
						first = false
					_sd_cache[top] = maxf(bb.size.x, maxf(bb.size.y, bb.size.z))
				sd = float(_sd_cache[top])
			rng = clampf(maxf(sd * 45.0, d * 60.0), 120.0, 1400.0)
			# ince uzun parça (kablo, direk, tırabzan, çıta): görünürlüğü kalınlığıyla; yapının boyuyla 1400 m'ye kadar
			# çiziliyordu (ölçüm: şehre bakışta 1223 kablo + 937 direk nesnesi, 12 bin yüzeyin 1/6'sı)
			var dims := [ab.size.x, ab.size.y, ab.size.z]
			dims.sort()
			var mid: float = dims[1]
			if mid < 1.0:
				rng = minf(rng, clampf(mid * 400.0, 60.0, 260.0))
			if "cable" in String(g3.name).to_lower() or (top and String(top.get_meta("kb_nm", "")).contains("cable")):
				rng = minf(rng, 70.0)
		g3.visibility_range_end = rng
		g3.visibility_range_end_margin = g3.visibility_range_end * 0.1
		g3.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED   # solma saydam geçişe girer: pahalı
		if d < 6.0:
			g3.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n += 1
	print("KB çizim sınırı: ", n, " parça")


func _walk_go(root: Node3D, env) -> void:
	_walk_collide(root)
	# _walk_batch(root)   # ölçüldü: 435 bin parça 93 bin küçük gruba bölündü, nesne sayısı 13 binden 36 bine çıktı (38 -> 14 FPS): kapalı
	_walk_merge(root)
	_walk_lod(root)
	_walk_lod_models(root)
	_walk_leaf_aa(root)
	# oyuncunun zemin / su sorguları eski dünyanın yükseklik haritasına bakıyordu: yeni köyün yerine bağla
	var vs: PackedVector3Array = _t_arr[Mesh.ARRAY_VERTEX]
	_hgrid.resize(vs.size())
	for k in vs.size():
		_hgrid[k] = vs[k].y
	Game.terrain_fn = _hfast
	Game._water_grid.clear()
	# eski köyün klan sakinleri (Uchiha semti) eski dünyaya göre doğup karakter modeli kuruyordu: saniyede bir 150 ms takılma
	var cw = get_node_or_null("/root/ClanWorld")
	if cw:
		for vid in cw._groups:
			for g in cw._groups[vid]:
				cw._free_group(g)
		cw._queue.clear()
		cw.set_process(false)
		cw.set_physics_process(false)
	_wenv = env
	env.time_of_day = 0.45
	env.set_process(true)
	await _w(1.5)
	_village_light(env)
	env.sun.directional_shadow_max_distance = 70.0   # 140 m'de gölge geçişi tüm şehri ikinci kez çiziyordu (38 -> 50 FPS)
	# 4 yerine 2 gölge bölmesi: her bölme gölge atan her şeyi yeniden çiziyordu; yakın gölge görüntüsü aynı
	# (ölçüm, şehre bakış: 31 -> 48 FPS; w_sh2 / w_sh4 karşılaştırması)
	env.sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	env.sun.directional_shadow_split_1 = 0.25
	# ağaç gölgesi titremesi: sert 1 piksel gölge kenarı yaprak kartlarında her karede kayıyordu -> yumuşak kenar + yüzey kayması
	env.sun_blur_base = 1.5
	env.sun.shadow_blur = 1.5   # gezide ortamın kare kare güncellemesi kapalı (_village_light): değer doğrudan da verilir
	env.sun.shadow_normal_bias = 2.5
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM)
	var pl = main.player
	pl.visible = true
	var sp := Vector3(-3.0, h(-3.0, 560.0) + 1.5, 560.0)
	pl.respawn(sp)
	pl.set_physics_process(true)
	pl.cam.make_current()
	Hud.visible = true
	if _wload:
		_wload.queue_free()
		_wload = null
	set_process(true)
	print("KB gezme hazır ", sp)
	if OS.get_environment("KB_WALKTEST") != "":   # otomatik deneme: dur, yürü (kuzeye), çekim, konum
		await _w(2.0)
		print("KB yürü0 ", pl.global_position, " zemin ", h(pl.global_position.x, pl.global_position.z), " on_floor ", pl.is_on_floor())
		get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/w_0.png")
		Input.action_press("forward")
		for k in 8:
			await _w(1.0)
			print("KB yürü", k + 1, " ", pl.global_position, " zemin ", h(pl.global_position.x, pl.global_position.z), " on_floor ", pl.is_on_floor())
		Input.action_release("forward")
		for k in 4:
			await _w(1.0)
			print("KB FPS ", Engine.get_frames_per_second(), " süreç ms ", snappedf(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, 0.1),
				" fizik ms ", snappedf(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, 0.1),
				" çizim nesne ", Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME), " çağrı ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
				" üçgen ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)))
		# ayrıştır: kategori kapat -> üçgen / FPS
		var mms: Array = root.find_children("*", "MultiMeshInstance3D", true, false)
		var groups := {}
		for m in mms:
			var mm := (m as MultiMeshInstance3D).multimesh
			if mm == null or mm.mesh == null:
				continue
			var tri := 0
			for si in mm.mesh.get_surface_count():
				var ia = mm.mesh.surface_get_arrays(si)[Mesh.ARRAY_INDEX]
				tri += (ia.size() / 3) if ia else 0
			var key := String(mm.mesh.resource_name) if mm.mesh.resource_name != "" else String(m.get_parent().name)
			key = key.substr(0, 24)
			groups[key] = int(groups.get(key, 0)) + tri * mm.visible_instance_count if mm.visible_instance_count >= 0 else int(groups.get(key, 0)) + tri * mm.instance_count
		var ks := groups.keys()
		ks.sort_custom(func(a, b): return groups[a] > groups[b])
		for k in ks.slice(0, 12):
			print("KB mm üçgen(toplam) ", k, " ", groups[k])
		for m in mms:
			(m as Node3D).visible = false
		await _w(2.0)
		print("KB FPS multimeshsiz ", Engine.get_frames_per_second(), " üçgen ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)))
		for m in mms:
			(m as Node3D).visible = true
		Hud.visible = false
		await _w(2.0)
		print("KB FPS hudsuz ", Engine.get_frames_per_second(), " süreç ms ", snappedf(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, 0.1))
		Hud.visible = true
		# GPU süresiyle (FPS gürültülü): arayüz açık / kapalı / parça parça, sırayla 3 tur
		var vrid := get_viewport().get_viewport_rid()
		RenderingServer.viewport_set_measure_render_time(vrid, true)
		var gpu_avg := func() -> float:
			var acc := 0.0
			for q in 60:
				await get_tree().process_frame
				acc += RenderingServer.viewport_get_measured_render_time_gpu(vrid)
			return acc / 60.0
		var hg: Array = [["arayüz", Hud], ["minimap", Hud.get("minimap")]]
		for c0 in (Hud.get("game_hud") as Node).get_children() if Hud.get("game_hud") else []:
			if c0 is CanvasItem and (c0 as CanvasItem).visible:
				hg.append([String(c0.name) + ":" + c0.get_class(), c0])
		for tur in 2:
			var base: float = await gpu_avg.call()
			print("KB GPU taban ", snappedf(base, 0.01), " ms")
			for t in hg.slice(0, 30):
				var ci = t[1]
				if ci == null or not is_instance_valid(ci):
					continue
				ci.visible = false
				await get_tree().process_frame
				var g: float = await gpu_avg.call()
				ci.visible = true
				if base - g > 0.4:
					print("KB GPU gizli ", t[0], " ", snappedf(g, 0.01), " ms (kazanç ", snappedf(base - g, 0.01), ")")
		Hud.visible = false
		Hud.visible = true
		Hud.visible = true
		await _w(8.0)
		for k in 5:
			await _w(1.0)
			print("KB FPS kararlı ", Engine.get_frames_per_second(), " GPU ms ", snappedf(RenderingServer.viewport_get_measured_render_time_gpu(vrid), 0.01),
				" CPU çizim ms ", snappedf(RenderingServer.viewport_get_measured_render_time_cpu(vrid), 0.01), " süreç ms ", snappedf(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, 0.1))
		# görünen çizim nesneleri: hangi yapı / parça türü kaç nesne + yüzey
		var cam3 := get_viewport().get_camera_3d()
		var cp3 := cam3.global_position
		var grp := {}
		var grs := {}
		for g in get_tree().current_scene.find_children("*", "GeometryInstance3D", true, false):
			var gi := g as GeometryInstance3D
			if not gi.is_visible_in_tree():
				continue
			var d := gi.global_position.distance_to(cp3)
			if gi.visibility_range_end > 0.0 and d > gi.visibility_range_end:
				continue
			if d < gi.visibility_range_begin:
				continue
			if not cam3.is_position_in_frustum(gi.global_position) and d > 30.0:
				continue
			var key := "?"
			var nn: Node = gi
			while nn != null and nn != get_tree().current_scene:
				if nn.has_meta("kb_nm"):
					key = String(nn.get_meta("kb_nm"))
					break
				nn = nn.get_parent()
			if key == "?":
				key = String(gi.name).left(14)
			var surf := 1
			if gi is MeshInstance3D and (gi as MeshInstance3D).mesh:
				surf = (gi as MeshInstance3D).mesh.get_surface_count()
			grp[key] = grp.get(key, 0) + 1
			grs[key] = grs.get(key, 0) + surf
		var gk := grs.keys()
		gk.sort_custom(func(a, b): return grs[a] > grs[b])
		var tot := 0
		for k in gk:
			tot += grs[k]
		print("KB görünen yüzey toplam ", tot)
		for k in gk.slice(0, 25):
			print("KB görünen ", k, " nesne ", grp[k], " yüzey ", grs[k])
		var sd0: float = _wenv.sun.directional_shadow_max_distance
		_wenv.sun.directional_shadow_max_distance = 60.0
		await _w(2.0)
		print("KB FPS gölge60 ", Engine.get_frames_per_second(), " üçgen ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)), " (önce ", sd0, ")")
		_wenv.sun.directional_shadow_max_distance = sd0
		var sm0 = _wenv.sun.directional_shadow_mode
		_wenv.sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
		_wenv.sun.directional_shadow_split_1 = 0.25
		await _w(2.0)
		print("KB FPS gölge 2 bölme ", Engine.get_frames_per_second(), " üçgen ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)))
		get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/w_sh2.png")
		_wenv.sun.directional_shadow_mode = sm0
		await _w(1.0)
		get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/w_sh4.png")
		# ağaç yaprakları gölge düşürmesin (gövde düşürür) ölçümü
		var leafsh: Array = []
		for g in get_tree().current_scene.find_children("*", "GeometryInstance3D", true, false):
			var gi := g as GeometryInstance3D
			if gi.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and ("leaf" in String(gi.name).to_lower() or "tree" in String(gi.name).to_lower() or gi is MultiMeshInstance3D):
				leafsh.append([gi, gi.cast_shadow])
				gi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		await _w(2.0)
		print("KB FPS ağaç/çoklu gölgesiz ", Engine.get_frames_per_second(), " (", leafsh.size(), " nesne)")
		for e in leafsh:
			(e[0] as GeometryInstance3D).cast_shadow = e[1]
		_wenv.sun.shadow_enabled = false
		await _w(2.0)
		print("KB FPS gölgesiz ", Engine.get_frames_per_second(), " üçgen ", int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)))
		_wenv.sun.shadow_enabled = true
		_wenv.sun.directional_shadow_max_distance = sd0
		Engine.set_meta("pf", {})
		var ps0 := Time.get_ticks_usec()
		for k in 60:
			await get_tree().process_frame
		print("KB 60 kare ms ", (Time.get_ticks_usec() - ps0) / 1000)
		if Engine.has_meta("pf"):
			var dd: Dictionary = Engine.get_meta("pf")
			var kk := dd.keys()
			kk.sort_custom(func(a, b): return dd[a] > dd[b])
			for k in kk.slice(0, 14):
				print("KB betik ", k, " ", snappedf(dd[k] / 1000.0, 0.1), " ms / 60 kare")
		for n in root.get_children():
			if n.has_meta("kb_nm") and String(n.get_meta("kb_nm")) == "konoha_pocket_park":
				var pp: Vector3 = (n as Node3D).global_position
				pl.respawn(pp + Vector3(0, 1.5, 16.0))
				await _w(3.0)
				get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/w_park.png")
				print("KB park ", pp, " oyuncu ", pl.global_position)
				await _flick("önce")
				_wenv.sun.shadow_blur = 1.5
				_wenv.sun.shadow_normal_bias = 2.5
				RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM)
				await _flick("yumuşak")
				var lf: Array = []
				for g in root.find_children("*", "GeometryInstance3D", true, false):
					var nm := String(g.name).to_lower()
					if (g as GeometryInstance3D).cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and ("leaf" in nm or "foliage" in nm or "canopy" in nm or "leaves" in nm):
						lf.append(g)
						(g as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				print("KB yaprak gölgesi kapatılan ", lf.size())
				await _flick("yapraksız")
				for g in lf:
					(g as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				break
		get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/w_1.png")
		# yüksekten şehir: uzak evler çiziliyor mu (Hokage kayalığının üstü, şehre dönük)
		pl.respawn(Vector3(0.0, h(0.0, CLIFF_Z - 40.0) + 2.0, CLIFF_Z - 40.0))
		await _w(3.0)
		pl.yaw = rad_to_deg(PI)
		await _w(1.0)
		print("KB yüksek FPS ", Engine.get_frames_per_second(), " oyuncu ", pl.global_position)
		get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/w_high.png")
		# set merdiveni yanı (kullanıcı görüntüsü: merdiven yanında boş duvar / devrik fenerler)
		for r in ARCS:
			var bt := _arc_pt(float(r) + 20.0, 0.62)
			if bt.y < CLIFF_Z + 2.0 or bt.distance_to(WALL_C) > WALL_R - 8.0:
				continue
			var tg := Vector2(cos(0.62), -sin(0.62))
			var stp := bt + tg * 7.0
			pl.respawn(Vector3(stp.x, level_at(stp.x, stp.y) + 1.5, stp.y))
			await _w(3.0)
			get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/w_stair.png")
			print("KB merdiven ", stp)
			# merdiveni yürüyerek çık / in: dış uçtan merkeze, iç uçtan dışa
			for leg in [[float(r) + 13.0, float(r) - 5.0], [float(r) - 5.0, float(r) + 13.0]]:
				var a0 := _arc_pt(leg[0], 0.62) + Vector2(cos(0.62), -sin(0.62)) * 2.0   # orta tırabzanın yanından
				var a1 := _arc_pt(leg[1], 0.62) + Vector2(cos(0.62), -sin(0.62)) * 2.0
				pl.respawn(Vector3(a0.x, level_at(a0.x, a0.y) + 1.2, a0.y))
				await _w(1.5)
				var dv := (a1 - a0).normalized()
				pl.yaw = rad_to_deg(atan2(-dv.x, -dv.y))
				var y0: float = pl.global_position.y
				Input.action_press("forward")
				for k in 6:
					await _w(1.0)
				Input.action_release("forward")
				var e2 := Vector2(pl.global_position.x, pl.global_position.z)
				print("KB merdiven yürü ", leg, " y ", snappedf(y0, 0.1), " -> ", snappedf(pl.global_position.y, 0.1), " kat edilen ", snappedf(e2.distance_to(a0), 0.1), " / ", snappedf(a1.distance_to(a0), 0.1))
			break
		# tepe merdiveni: yandan görüntü + yürüyerek çık
		var hb := Vector2(HILL.x - 3.25, HILL.y + 95.0 + 6.0)
		pl.respawn(Vector3(hb.x + 22.0, h(hb.x + 22.0, hb.y - 15.0) + 1.5, hb.y - 15.0))
		pl.yaw = rad_to_deg(PI * 0.5)
		await _w(3.0)
		get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/w_hill_side.png")
		# zikzak merdiven: 3 kol (sol, sağ, sol) + 2 sahanlık; ara noktalardan yürü
		var bz := HILL.y + 95.0
		var wp := [Vector2(-3.25, 1.5), Vector2(-3.25, -10.3), Vector2(3.25, -10.3), Vector2(3.25, -22.2), Vector2(-3.25, -22.2), Vector2(-3.25, -33.8)]
		pl.respawn(Vector3(HILL.x + wp[0].x, h(HILL.x + wp[0].x, bz + wp[0].y) + 1.2, bz + wp[0].y))
		await _w(1.5)
		var hy0: float = pl.global_position.y
		for wi in range(1, wp.size()):
			var tg2 := Vector2(HILL.x + wp[wi].x, bz + wp[wi].y)
			Input.action_press("forward")
			var tt := 0.0
			while tt < 9.0:
				var cur := Vector2(pl.global_position.x, pl.global_position.z)
				if cur.distance_to(tg2) < 0.7:
					break
				var dv2 := (tg2 - cur).normalized()
				pl.yaw = rad_to_deg(atan2(-dv2.x, -dv2.y))
				await get_tree().process_frame
				tt += get_process_delta_time()
			Input.action_release("forward")
			print("KB tepe merdiveni ", wi, " ", pl.global_position, " hedefe ", snappedf(Vector2(pl.global_position.x, pl.global_position.z).distance_to(tg2), 0.1))
		print("KB tepe merdiveni y ", snappedf(hy0, 0.1), " -> ", snappedf(pl.global_position.y, 0.1))
		get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/w_hill_top.png")
		var sp3 := get_viewport().get_camera_3d().get_world_3d().direct_space_state
		for hh in [0.05, 0.2, 0.4, 0.8, 1.2]:
			var o: Vector3 = pl.global_position + Vector3(0, hh - 0.9, 0)
			var q := PhysicsRayQueryParameters3D.create(o, o + Vector3(0, 0, -2.0))
			q.exclude = [pl.get_rid()]
			var r3 := sp3.intersect_ray(q)
			print("KB tepe ışın h", hh, " ", r3.get("position", "yok"), " n ", r3.get("normal", ""), " ", r3.get("collider"))
		# nehir kıyısı
		var rz := 300.0
		pl.respawn(Vector3(river_x(rz) + 26.0, h(river_x(rz) + 26.0, rz) + 1.5, rz))
		pl.yaw = rad_to_deg(PI * 0.5)
		await _w(3.0)
		get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/w_river.png")
		var rz2 := 900.0
		pl.respawn(Vector3(river_x(rz2) + 26.0, h(river_x(rz2) + 26.0, rz2) + 1.5, rz2))
		pl.yaw = rad_to_deg(PI * 0.5)
		await _w(3.0)
		get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/w_river_out.png")
		# bir binaya doğru yürü (çarpışma): en yakın eve
		var best = null
		for hh in houses:
			if best == null or Vector2(hh[0], hh[1]).distance_to(Vector2(pl.global_position.x, pl.global_position.z)) < Vector2(best[0], best[1]).distance_to(Vector2(pl.global_position.x, pl.global_position.z)):
				best = hh
		var ss: PhysicsDirectSpaceState3D = (pl as Node3D).get_world_3d().direct_space_state
		var hit_n := 0
		for hh in houses.slice(0, 40):
			var f: Array = FP.get(hh[3], [-5.0, 5.0, 8.0])
			var lc := Vector2((f[0] + f[1]) * 0.5, -f[2] * 0.5)
			var c2 := Vector2(hh[0], hh[1]) + Vector2(lc.x * cos(hh[2]) + lc.y * sin(hh[2]), -lc.x * sin(hh[2]) + lc.y * cos(hh[2]))
			var q := PhysicsRayQueryParameters3D.create(Vector3(c2.x, 200.0, c2.y), Vector3(c2.x, -50.0, c2.y))
			var r: Dictionary = ss.intersect_ray(q)
			if not r.is_empty() and float(r.position.y) > h(c2.x, c2.y) + 2.5:
				hit_n += 1
		print("KB ev çatısına ışın: 40 evden ", hit_n, " tanesi katı")
		for k in ["konoha_home_a", "konoha_res_tower_a", "konoha_ramen"]:
			var sh = _wshapes.get(k)
			print("KB şekil ", k, " ", (sh as ConcavePolygonShape3D).get_faces().size() if sh else -1)
		for hh in houses.slice(0, 3):
			var r2: Dictionary = ss.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(hh[0], 200.0, hh[1]), Vector3(hh[0], -50.0, hh[1])))
			print("KB ışın ", hh[3], " ", Vector2(hh[0], hh[1]), " -> ", r2.get("position"), " ", r2.get("collider"))
		var ck := 0
		for b in _wbodies.values():
			ck += (b as Node).get_child_count()
		print("KB gövde çocuk ", ck, " ilk ", (_wbodies.values()[0] as Node3D).get_child(0).global_position if _wbodies.size() > 0 else Vector3.ZERO)
		get_tree().quit()


func _process(_dt: float) -> void:
	if WALK and cam_leaves and main.player:
		if cam_leaves.local_coords:
			# gezide yapraklar oyuncuyla birlikte taşınıyordu (takip ediyor): savrulan yaprak dünyada kalır, yalnız yeni
			# yapraklar oyuncunun çevresinde doğar; sayı da azaltıldı
			cam_leaves.local_coords = false
			cam_leaves.amount = 70
			cam_leaves.visibility_aabb = AABB(Vector3(-400, -100, -400), Vector3(800, 200, 800))
		var c: Camera3D = main.player.cam
		cam_leaves.global_position = c.global_position - c.global_basis.z * 12.0 + Vector3(0, 1, 0)


func _unhandled_input(e: InputEvent) -> void:
	# gezme kipi: T = gündüz / akşam / gece
	if WALK and _wenv and e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_T:
		_wtime = (_wtime + 1) % 3
		_wenv.time_of_day = [0.45, 0.73, 0.9][_wtime]
		_wenv.set_process(true)
		await _w(1.5)
		_village_light(_wenv)
		_wenv.sun.directional_shadow_max_distance = 70.0


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func river_x(z: float) -> float:
	return 380.0 + 40.0 * sin(z / 150.0) + smoothstep(-200.0, 700.0, z) * 30.0


func river_bed(z: float) -> float:
	return lerpf(K3 - 3.0, 2.5, smoothstep(CLIFF_Z + 8.0, CLIFF_Z + 560.0, z)) - smoothstep(CLIFF_Z + 560.0, 800.0, z) * 1.0


## kıvrımlı sokaklar: doğu-batı sokağı zs'nin x'teki z'si, kuzey-güney sokağı xs'nin z'deki x'i
func ew_z(zs: float, x: float) -> float:
	return zs + 9.0 * sin(x / 110.0 + zs * 0.05) + 4.0 * sin(x / 41.0 + zs)


func ns_x(xs: float, z: float) -> float:
	return xs + 8.0 * sin(z / 97.0 + xs) + 3.0 * sin(z / 37.0)


func dcc(x: float, z: float) -> float:
	return Vector2(x, z).distance_to(CC)


func level_at(x: float, z: float) -> float:
	if z < CLIFF_Z:
		return K4
	var d := dcc(x, z)
	var y := K1
	# merdiven yarığında üst kat merdivenin bittiği yerden (yarıçap r + 0.29) başlar: eskiden dolgu r - 0.5'te başladığı için
	# merdivenin tepesiyle set arasında 4 m derin bir çukur kalıyordu, çıkan oyuncu oraya düşüp takılıyordu
	var ang := atan2(x - CC.x, z - CC.y)
	var in_st := false
	for sa in STAIR_A:
		if absf(ang - float(sa)) * d < 5.2:
			in_st = true
	for r in ARCS:
		var st := smoothstep(float(r) - 0.5, float(r) - 2.0, d)   # basamak set dolgusunun içinde
		if in_st:
			st = maxf(st, smoothstep(float(r) + 0.7, float(r) + 0.2, d))
		y += 4.0 * st
	return y


func h(x: float, z: float) -> float:
	# kayalık yüzü CLIFF_Z düz çizgisinde değil: kaya parçalarının dalgasında ve onların içinde (cz)
	var cz := CLIFF_Z + _cliff_off(x) - 22.0
	var y := level_at(x, maxf(z, CLIFF_Z + 0.5))
	var dw := Vector2(x, z).distance_to(WALL_C)
	var nat := K1 + noise.get_noise_2d(x, z) * 6.0 + smoothstep(-60.0, -680.0, z) * 20.0
	if z < cz:
		nat = K4 + noise.get_noise_2d(x, z) * 5.0
	y = lerpf(y, nat, smoothstep(WALL_R + 6.0, WALL_R + 50.0, dw))
	y = lerpf(y, K4, smoothstep(cz + 2.0, cz - 1.0, z))
	var hd := Vector2(x, z).distance_to(HILL)
	var hill := 13.0 * (1.0 - smoothstep(60.0, 95.0, hd))
	# tepe merdiveni (HILL.y + 95'ten kuzeye 34.7 m, 13 m çıkış) düz eğimli; tepenin S biçimli yamacı ortada merdivenin
	# 3-4 m altında kalıyor, merdiven yanından dev bir beton kama gibi görünüyordu: merdiven şeridinde yamaç merdivenin
	# eğimine oturur, yanlara doğru tepenin kendi biçimine karışır
	var sz0 := HILL.y + 95.0
	if z < sz0 + 6.0 and z > sz0 - 44.0:
		var sy := 13.0 * clampf((sz0 - z) / 34.68, 0.0, 1.0) - 0.35
		var wx := 1.0 - smoothstep(7.5, 18.0, absf(x - HILL.x))
		var wz := smoothstep(sz0 + 6.0, sz0 + 1.0, z) * (1.0 - smoothstep(sz0 - 37.0, sz0 - 44.0, z))
		hill = lerpf(hill, maxf(sy, 0.0), wx * wz)
	y += hill
	if z > cz - 2.0:
		var dr := absf(x - river_x(z))
		# kıyı en az su yüzeyinin (yatak + 1.3) üstünde: sur dışında arazi gürültüyle suyun altına iniyordu, su toprağın
		# üstünde havada düz bir levha gibi uzanıyordu; alçak yerde kıyı set gibi yükselir, şev suyun içine iner
		var rb := river_bed(z)
		y = lerpf(y, maxf(y, rb + 2.4), 1.0 - smoothstep(24.0, 40.0, dr))
		y = lerpf(y, minf(y, rb), 1.0 - smoothstep(13.0, 20.0, dr))
	return y


func _ready() -> void:
	await get_tree().process_frame
	set_process(false)
	if WALK:
		PART = "koy"
		await _walk_start()
	# eski oyun dünyası YÜKLENMEZ (yeni dünya boş sahnede kurulur): yalnız gök / güneş / hava sistemi
	for c in get_tree().current_scene.get_children():
		if c == self or (WALK and c == main.player):
			continue
		if c is CanvasItem or c is Node3D:
			c.visible = false
		elif c is CanvasLayer:
			(c as CanvasLayer).visible = false
	Hud.visible = false
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../_tmp/konoha_bl"))
	Game.settings["dark_night"] = false
	Game.settings["atmosphere_quality"] = 2   # hacimsel sis açık: nehir pusu, huzme
	Cheats.weather = "açık"
	var env = preload("res://scripts/world/environment.gd").new()
	add_child(env)
	await get_tree().process_frame
	env.use_bl_sky()
	O = Vector3.ZERO
	noise.seed = 21
	noise.frequency = 0.005
	noise.fractal_octaves = 3
	rng.seed = 5
	var root := Node3D.new()
	root.position = O
	get_tree().current_scene.add_child(root)
	var zz := -100.0
	while zz < 730.0:
		EW.append(zz)
		zz += 34.0
	var t0 := Time.get_ticks_msec()
	_bridge_pts()
	_plan_links(root)
	_terrain(root)
	_river(root)
	_cliff(root)
	_terraces(root)
	_wall(root)
	_landmarks(root)
	if PART == "orman":
		_landscape_skip = true
	if not _landscape_skip:
		_market(root)
	if not _landscape_skip:
		_plan_parks(root)
		_k1_blocks(root)
		_ns_blocks(root)
		_k2_rings(root)
		_uchiha(root)
		_poles(root)
		_landscape(root)
		_house_life(root)
	stats["koru / çiçeklik"] = _meadow(root)
	var nt := _trees(root)
	if PART != "orman":
		_critters(root)
	var ng := _cover(root)
	stats["bordür taşı"] = _kerbs(root)
	print("KB bellek MB ", int(OS.get_static_memory_usage() / 1048576))
	print("KB kuruldu ", Time.get_ticks_msec() - t0, " ms  yapılar ", stats, "  ağaç ", nt, "  örtü ", ng)
	if WALK:
		await _walk_go(root, env)
		return
	var cam := Camera3D.new()
	cam.far = 4000.0
	cam.fov = 60.0
	get_tree().current_scene.add_child(cam)
	cam.make_current()
	Hud.visible = false
	var ta := -0.35
	var tp := CC + Vector2(sin(ta), cos(ta)) * 414.0
	var tq := CC + Vector2(sin(0.05), cos(0.05)) * 414.0
	var views := [
		[Vector3(0, K1 + 8, 800), Vector3(0, 45, -500)],                  # 0 ana kapıdan Hokage binasına
		[Vector3(640, 260, 620), Vector3(0, 10, -250)],                     # 1 güneydoğudan genel
		[Vector3(-300, K4 + 50, -730), Vector3(0, 0, 300)],                  # 2 Hokage kayalığından köye
		[Vector3(-3, K1 + 2.0, 560), Vector3(-2, 8, 380)],                  # 3 çarşı caddesi
		[Vector3(tp.x, level_at(tp.x, tp.y) + 2.0, tp.y), Vector3(tq.x, level_at(tq.x, tq.y) + 4.0, tq.y)],   # 4 set sokağı
		[Vector3(river_x(320.0), K1 + 7, 320), Vector3(river_x(150.0), 10, 150)],   # 5 nehir + köprü (nehrin üstünden)
		[Vector3(river_x(UZ1) + 60, K1 + 22, UZ1 + 70), Vector3(river_x(100.0) + 120, 4, 120)],                  # 6 Uchiha semti
		[Vector3(-300, 140, 760), Vector3(0, 12, 50)],
		[Vector3(260, 70, 320), Vector3(-60, 30, -450)],
		[Vector3(-40, K3 + 25, CLIFF_Z + 300), Vector3(0, K3 + 40, CLIFF_Z)],
		[Vector3(34, K1 + 30, -232), Vector3(0, K1 + 8, -285)],
		[Vector3(-60, K1 + 30, -250), Vector3(-110, K1 + 10, -300)],
		[Vector3(HILL.x + 60, K1 + 34, HILL.y + 170), Vector3(HILL.x, K1 + 8, HILL.y + 80)],
		[Vector3(DF.x + 120, 40, DF.y + 60), Vector3(DF.x, 45, DF.y)],
		[Vector3(DF.x + 230, 30, DF.y + 40), Vector3(DF.x + 150, 10, DF.y)],
		[Vector3(-560, 45, 215), Vector3(-600, 2, 130)],
		[Vector3(330, 70, 640), Vector3(290, 5, 520)],                        # 7 güneybatıdan alçak kuş bakışı
		[Vector3(DF.x + 70, h(DF.x + 70, DF.y + 110) + 1.8, DF.y + 110), Vector3(DF.x + 35, h(DF.x + 35, DF.y + 60) + 4.0, DF.y + 60)],   # 17 orman içi göz hizası
		[Vector3(DF.x - 60, h(DF.x - 60, DF.y - 90) + 1.6, DF.y - 90), Vector3(DF.x - 50, h(DF.x - 50, DF.y - 70) + 22.0, DF.y - 70)],   # 18 yukarı: taç ve huzme
		[Vector3(DF.x + 20, h(DF.x + 20, DF.y + 95) + 2.0, DF.y + 95), Vector3(DF.x, 30.0, DF.y)],   # 19 sisin içinden kule
		[Vector3(-300, K3 + 25, CLIFF_Z + 130), Vector3(-300, K3 + 45, CLIFF_Z)],   # 20 kayalık yakın (yüzlerin yanı)
		[Vector3(-220, K3 + 60, CLIFF_Z + 60), Vector3(-160, K3 + 50, CLIFF_Z)],   # 21 kayalık yan açı, yüz kenarı
		[Vector3(river_x(205.0) - 23.0, K1 + 3.5, 205.0), Vector3(river_x(140.0), K1 - 3.0, 140.0)],
		[Vector3(290.0, K1 + 2.2, 548.0), Vector3(290.0, K1 + 13.0, 455.0)],   # 23 arena sahasından Kage locasına
		[Vector3(395.0, K1 + 55.0, 600.0), Vector3(290.0, K1, 508.0)],   # 24 arena kuş bakışı
		[Vector3(30.0, K3 + 12.0, CLIFF_Z + 210.0), Vector3(0.0, K3 + 30.0, CLIFF_Z)],   # 25 Hokage yüzleri ve altı, köyden
		[Vector3(ns_x(180.0, 392.0) + 1.0, h(ns_x(180.0, 392.0), 392.0) + 2.2, 392.0), Vector3(ns_x(180.0, 386.0) + 3.2, h(ns_x(180.0, 386.0) + 3.2, 386.0), 386.0)],   # 27 bordür yakın (yukarıdan)
		[Vector3(ns_x(180.0, 430.0), K1 + 1.7, 430.0), Vector3(ns_x(180.0, 340.0), K1 + 1.5, 340.0)],   # 26 kuzey-güney sokağı göz hizası   # 22 nehir kıyısı göz hizası (pus, yaprak)
	]
	var times := {"a_gunduz": 0.45, "b_aksam": 0.73, "c_gece": 0.9}
	for nm in times:
		env.time_of_day = times[nm]
		env.set_process(true)   # önceki zamanın ışığı dondurulmuştu: yeni saatin gök / güneş / pusu kurulsun
		await _w(1.5)
		if PART == "orman":
			_forest_light(env)
		else:
			_village_light(env)
		for i in views.size():
			if nm != "a_gunduz" and not (i in [0, 1, 2, 7, 8]) and OS.get_environment("KB_ALLT") == "":
				continue
			if OS.get_environment("KB_V") != "" and not (str(i) in OS.get_environment("KB_V").split(",")):
				continue
			if (PART == "koy" and i in [13, 14, 17, 18, 19]) or (PART == "orman" and not (i in [13, 14, 17, 18, 19])):
				continue
			cam.global_position = O + views[i][0]
			cam.look_at(O + views[i][1])
			if cam_leaves:
				cam_leaves.global_position = cam.global_position - cam.global_basis.z * 12.0 + Vector3(0, 1, 0)

			await _w(0.8)
			get_viewport().get_texture().get_image().save_png("res://../_tmp/konoha_bl/%s_%d.png" % [nm, i])
			if OS.get_environment("KB_PICK") != "":   # ekrandaki noktada ne var (gözden kaçan nesne avı)
				var uv := OS.get_environment("KB_PICK").split_floats(",")
				var px := Vector2(uv[0], uv[1]) * get_viewport().get_visible_rect().size
				for gi in root.find_children("*", "GeometryInstance3D", true, false):
					var g3 := gi as GeometryInstance3D
					if not g3.is_visible_in_tree():
						continue
					var ab: AABB = g3.global_transform * g3.get_aabb()
					if ab.size.length() > 60.0 or cam.is_position_behind(ab.get_center()):
						continue
					var r := Rect2(cam.unproject_position(ab.position), Vector2.ZERO)
					for k in 8:
						r = r.expand(cam.unproject_position(ab.get_endpoint(k)))
					if r.has_point(px) and cam.global_position.distance_to(ab.get_center()) < 90.0:
						var res := ""
						if g3 is MeshInstance3D and (g3 as MeshInstance3D).mesh:
							res = (g3 as MeshInstance3D).mesh.resource_name
						print("KB_PICK ", g3.get_path(), " ", g3.get_class(), " ", res, " d=", snappedf(cam.global_position.distance_to(ab.get_center()), 0.1), " ab=", ab.size)
	Cheats.weather = ""
	print("KB bitti")
	get_tree().quit()


# ---------------------------------------------------------------- sokaklar / arazi
const NS := [-62.0, 62.0, -180.0, 180.0, -300.0, 300.0, -420.0, -540.0, 540.0, -660.0, 660.0]                       # K1 kuzey-güney ara sokakları


func _street(x: float, z: float) -> float:
	var d := dcc(x, z)
	var s := 0.0
	if z > CC.y + 270.0:
		s = 1.0 - smoothstep(6.5, 8.0, absf(x))   # ana cadde
	for r in ARCS:   # set sokakları: duvarın üst kenarından 3-9 m içeride
		s = maxf(s, (1.0 - smoothstep(2.5, 3.5, absf(d - (float(r) - 6.0)))) * 0.9)
		if r > 280.0:
			s = maxf(s, (1.0 - smoothstep(2.0, 3.0, absf(d - (float(r) - 26.0)))) * 0.8)
	s = maxf(s, 1.0 - smoothstep(2.5, 3.5, absf(d - 526.0)))   # K1 halka sokağı (en alt setin önü)
	var dxu := x - river_x(z)
	var in_u := z > UZ0 - 2.0 and z < UZ1 + 2.0 and dxu > UW - 2.0 and dxu < UE + 2.0
	if in_u:
		for e in [80.5, 116.5, 152.5]:   # semt içi kuzey-güney sokakları
			s = maxf(s, 1.0 - smoothstep(3.5, 4.5, absf(dxu - e)))
		for c in BR:   # köprü başı kapılarından semte giren doğu-batı sokağı (kapıdan ilk ara sokağa)
			if float(c[0]) > UZ0 + 10.0 and float(c[0]) < UZ1 - 10.0 and dxu < 156.0:
				s = maxf(s, 1.0 - smoothstep(3.0, 4.0, absf(z - float(c[0]))))
	if z > UZ1 - 4.0 and z < UZ1 + 18.0:   # güney kapısından dışarı, ilk doğu-batı sokağına
		s = maxf(s, 1.0 - smoothstep(3.5, 4.5, absf(dxu - 116.5)))
	var hd := Vector2(x, z).distance_to(HILL)
	if d > 530.0 and not in_u and hd > 104.0:
		for zs in EW:
			s = maxf(s, 1.0 - smoothstep(3.0, 4.2, absf(z - ew_z(float(zs), x))))
		for xs in NS:
			s = maxf(s, 1.0 - smoothstep(2.5, 3.5, absf(x - ns_x(float(xs), z))))
	# nehir: köprü olmayan yerde sokak suya girmez, kıyı gezinti yoluna bağlanır
	if z > CLIFF_Z + 10.0 and Vector2(x, z).distance_to(WALL_C) < WALL_R - 4.0:
		var dr := absf(x - river_x(z))
		var at_br := false
		for c in BR:
			if absf(z - float(c[0])) < 4.5:
				at_br = true
		if dr < 19.5 and (not at_br or dr < 15.0):
			s = 0.0   # köprü hizasında bile nehir yatağı (su altı) yol değildir; yolu köprü taşır
		s = maxf(s, 1.0 - smoothstep(1.6, 2.4, absf(dr - 21.5)))
	s = maxf(s, 1.0 - smoothstep(2.6, 3.6, absf(hd - 101.0)))   # tepe eteği çevre yolu
	if absf(x - HILL.x) < 4.0 and z > HILL.y + 95.0 and z < HILL.y + 140.0:   # merdivene çıkan yol
		s = maxf(s, 1.0)
	var pz := Vector2(x / 1.6, z - (CC.y + 250.0)).length()   # Hokage avlusu (taş döşeli meydan)
	s = maxf(s, (1.0 - smoothstep(58.0, 62.0, pz)) * 0.85)
	for a in STAIR_A:   # merdiven yarıkları boyunca radyal geçit
		var t := Vector2(cos(a), -sin(a))
		var p := Vector2(x, z) - CC
		if p.dot(Vector2(sin(a), cos(a))) > 265.0 and absf(p.dot(t)) < 4.6:
			s = maxf(s, 0.9)
	# arena (yuvarlak): içinden sokak geçmez; çevresinde halka yol, gelen sokaklar halkaya bağlanır, hepsi kapı önü meydanında birleşir
	var da := Vector2(x, z).distance_to(ARENA_C)
	if da < 64.0:
		s = 0.0
	elif da < 76.0:
		s = maxf(s, 1.0 - smoothstep(2.8, 3.6, absf(da - 68.0)))
	s = maxf(s, 1.0 - smoothstep(13.0, 15.0, Vector2(x, z).distance_to(ARENA_GATE)))
	if not _base_only and not LINKS.is_empty():
		var p2 := Vector2(x, z)
		for L in LINKS:
			if not (L[3] as Rect2).has_point(p2):
				continue
			if (L[0] as Rect2).grow(-1.0).has_point(p2):
				s = 0.0   # yapının altından / içinden sokak geçmez
			elif L[4]:
				var a: Vector2 = L[1]
				var b: Vector2 = L[2]
				var ab := b - a
				var tt := clampf((p2 - a).dot(ab) / maxf(ab.length_squared(), 0.01), 0.0, 1.0)
				s = maxf(s, (1.0 - smoothstep(1.2, 1.9, p2.distance_to(a + ab * tt))) * 0.75)   # patika
	return s


## plan geçişi: yapı izleri ölçülür, her yapıya en yakın sokaktan patika
func _plan_links(root: Node3D) -> void:
	planning = true
	_landmarks(root)
	planning = false
	_base_only = true
	for L in LINKS:
		var r: Rect2 = L[0]
		var c := r.get_center()
		var best := 1e9
		var ba := Vector2.ZERO
		var bb := Vector2.ZERO
		for k in 32:
			var d := Vector2.from_angle(TAU * k / 32.0)
			# izin kenarındaki çıkış noktası
			var e := c
			while r.has_point(e):
				e += d * 1.0
			var q := e
			var dist := 0.0
			while dist < 90.0:
				if _street(q.x, q.y) > 0.5 and absf(q.x - river_x(q.y)) > 20.0:
					break
				q += d * 2.0
				dist += 2.0
			if dist < 90.0 and dist < best:
				best = dist
				ba = e
				bb = q
		var has := best < 1e8 and best > 1.0
		var bound := r.grow(2.5)
		if has:
			bound = bound.expand(bb).expand(ba).grow(2.5)
		L.append(ba)
		L.append(bb)
		L.append(bound.abs())
		L.append(has)   # [iz, patika başı, patika sonu, sınır, patika var]
	_base_only = false
	stats["yol bağı (yapı)"] = LINKS.size()


func _terrain(root: Node3D) -> void:
	# 2 m ızgara (set basamağının eğimi sokağa taşmasın); diziler doğrudan kurulur (SurfaceTool bu boyda yavaş)
	var stp := 2.0
	var n := int(SZ / stp)
	var hs := PackedFloat32Array()
	hs.resize((n + 1) * (n + 1))
	var vs := PackedVector3Array()
	vs.resize((n + 1) * (n + 1))
	var cs := PackedColorArray()
	cs.resize((n + 1) * (n + 1))
	for j in n + 1:
		for i in n + 1:
			var x := -SZ * 0.5 + i * stp
			var z := -SZ * 0.5 + j * stp
			var k := j * (n + 1) + i
			var y := h(x, z)
			hs[k] = y
			vs[k] = Vector3(x, y, z)
			var dw := Vector2(x, z).distance_to(WALL_C)
			var fo := smoothstep(WALL_R + 10.0, WALL_R + 60.0, dw) * clampf(0.6 + noise.get_noise_2d(x * 2.0 + 300, z * 2.0), 0, 1)
			if absf(x - DF.x) < DF_H and absf(z - DF.y) < DF_H:
				fo = 1.0
			var dr := absf(x - river_x(z))
			cs[k] = Color(fo, 0.0, (1.0 - smoothstep(13.0, 16.0, dr)) * 0.9, (1.0 - smoothstep(14.0, 22.0, dr)) * 0.6)
	var ns := PackedVector3Array()
	ns.resize(vs.size())
	for j in n + 1:
		for i in n + 1:
			var k := j * (n + 1) + i
			var hl := hs[k - 1] if i > 0 else hs[k]
			var hr := hs[k + 1] if i < n else hs[k]
			var hd := hs[k - n - 1] if j > 0 else hs[k]
			var hu := hs[k + n + 1] if j < n else hs[k]
			ns[k] = Vector3(hl - hr, 2.0 * stp, hd - hu).normalized()
	var ix := PackedInt32Array()
	ix.resize(n * n * 6)
	var q := 0
	for j in n:
		for i in n:
			var a := j * (n + 1) + i
			ix[q] = a
			ix[q + 1] = a + 1
			ix[q + 2] = a + n + 1
			ix[q + 3] = a + 1
			ix[q + 4] = a + n + 2
			ix[q + 5] = a + n + 1
			q += 6
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vs
	arr[Mesh.ARRAY_NORMAL] = ns
	arr[Mesh.ARRAY_COLOR] = cs
	arr[Mesh.ARRAY_INDEX] = ix
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	_t_arr = arr
	_t_mesh = am
	_t_n = n
	var mi := MeshInstance3D.new()
	mi.mesh = am
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/terrain_konoha.gdshader")
	m.set_shader_parameter("streets_on", true)
	m.set_shader_parameter("arcs", PackedFloat32Array(ARCS))
	m.set_shader_parameter("ew", PackedFloat32Array(EW))
	m.set_shader_parameter("ew_n", EW.size())
	m.set_shader_parameter("ns", PackedFloat32Array(NS))
	m.set_shader_parameter("ns_n", NS.size())
	var brz := PackedFloat32Array()
	for c in BR:
		brz.append(float(c[0]))
	m.set_shader_parameter("br", brz)
	m.set_shader_parameter("br_n", brz.size())
	m.set_shader_parameter("stair_a", PackedFloat32Array(STAIR_A))
	m.set_shader_parameter("arena_c", ARENA_C)
	m.set_shader_parameter("arena_gate", ARENA_GATE)
	var lr: Array[Vector4] = []
	var ls: Array[Vector4] = []
	for L in LINKS:
		if lr.size() >= 64:
			break
		var r: Rect2 = L[0]
		lr.append(Vector4(r.position.x, r.position.y, r.end.x, r.end.y))
		var a2: Vector2 = L[1]
		var b2: Vector2 = L[2]
		ls.append(Vector4(a2.x, a2.y, b2.x, b2.y) if L[4] else Vector4.ZERO)
	m.set_shader_parameter("lk_rect", lr)
	m.set_shader_parameter("lk_seg", ls)
	m.set_shader_parameter("lk_n", lr.size())
	m.set_shader_parameter("t_grass", load(G + "fire_grass.png"))
	m.set_shader_parameter("k_on", true)
	m.set_shader_parameter("k_grass", load(G + "konoha_grass.png"))
	m.set_shader_parameter("k_grass_h", load(G + "konoha_grass_h.png"))
	m.set_shader_parameter("k_dirt", load(G + "konoha_dirt.png"))
	m.set_shader_parameter("k_dirt_h", load(G + "konoha_dirt_h.png"))
	m.set_shader_parameter("k_grime", load(G + "konoha_grime.png"))
	m.set_shader_parameter("k_road", load(G + "konoha_road_p.png"))
	m.set_shader_parameter("k_lawn", load(G + "konoha_lawn_p.png"))
	m.set_shader_parameter("t_forest", load(G + "fire_forest_floor.png"))
	m.set_shader_parameter("t_path", load(G + "fire_path.png"))
	m.set_shader_parameter("t_gravel", load(G + "fire_path.png"))
	m.set_shader_parameter("t_moss", load(G + "fire_moss.png"))
	m.set_shader_parameter("t_rock", load(G + "earth_granite.png"))
	m.set_shader_parameter("h_grass", load(G + "fire_grass_h.png"))
	m.set_shader_parameter("h_path", load(G + "fire_cobble_h.png"))
	m.set_shader_parameter("h_gravel", load(G + "fire_path_h.png"))
	m.set_shader_parameter("n_path", load(G + "fire_cobble_n.png"))
	mi.material_override = m
	root.add_child(mi)


func _water_mat(flow: Vector2) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/water_bl.gdshader")
	var W := "res://assets/world_bl/water/"
	m.set_shader_parameter("wave_n", load(W + "water_wave_n.png"))
	m.set_shader_parameter("glint_tex", load(W + "water_glint.png"))
	m.set_shader_parameter("foam_tex", load(W + "water_foam.png"))
	m.set_shader_parameter("flow_tex", load(W + "water_flow.png"))
	m.set_shader_parameter("flow", flow)
	m.set_shader_parameter("surface_displacement", 0.1)
	return m


func _river(root: Node3D) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var z0 := CLIFF_Z + 6.0
	while z0 < SZ * 0.5:
		var z1 := z0 + 2.0
		var ya := river_bed(z0) + 1.3
		var yb := river_bed(z1) + 1.3
		# su yüzeyi yatak şevinin İÇİNDE biter (±19.5): ±14'te bitince alçak kıyıda yüzey toprağın 1 m üstünde havada
		# bir levha gibi duruyordu; artık kıyı çizgisi suyun şevle kesiştiği yerde kendiliğinden oluşur
		var q := [Vector3(river_x(z0) - 19.5, ya, z0), Vector3(river_x(z0) + 19.5, ya, z0), Vector3(river_x(z1) + 19.5, yb, z1), Vector3(river_x(z1) - 19.5, yb, z1)]
		var da := Vector2(river_x(z0 + 1.0) - river_x(z0 - 1.0), 2.0).normalized()
		var db := Vector2(river_x(z1 + 1.0) - river_x(z1 - 1.0), 2.0).normalized()
		for idx in [0, 1, 2, 0, 2, 3]:
			var d: Vector2 = da if idx == 0 or idx == 1 else db
			st.set_color(Color(d.x * 0.5 + 0.5, d.y * 0.5 + 0.5, 1.0))
			st.set_normal(Vector3.UP)
			st.add_vertex(q[idx])
		z0 = z1
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = _water_mat(Vector2(0, 1.6))
	(mi.material_override as ShaderMaterial).set_shader_parameter("flow_from_color", true)
	root.add_child(mi)
	var f := _load("water_fall_s")
	if f:
		f.position = Vector3(river_x(CLIFF_Z), river_bed(CLIFF_Z + 6.0) - 0.5, CLIFF_Z + 1.4 + _cliff_off(river_x(CLIFF_Z)) + 11.0)
		root.add_child(f)
	# köprüler: model x boyunca uzanır = nehri doğu-batı aşar
	var nb := 0
	for c in BR:
		var zb: float = c[0]
		var xb := river_x(zb)
		var n := _load("konoha_bridge_stone_arch")   # ahşap köprü 17 m: 39 m'lik nehri aşamıyordu
		if n:
			var lv := level_at(xb, zb)
			n.position = Vector3(xb, lv - 2.9, zb)
			n.rotation.y = float(c[1])
			n.scale = Vector3.ONE * 1.3
			root.add_child(n)
			nb += 1
	stats["köprü"] = nb
	for zq in [100.0, 300.0, 540.0]:
		var q2 := _load("konoha_river_quay")
		if q2:
			q2.position = Vector3(river_x(zq) - 17.0, river_bed(zq) + 1.3, zq)
			q2.rotation.y = PI * 0.5
			root.add_child(q2)
	# nehir kıyısı (K0): çamaşırhane, balıkçı, iskele, yıkanma basamakları (batı kıyısı, suya bakar)
	var bank := [["konoha_laundry_house", 255.0], ["konoha_fish_stall", 318.0], ["konoha_boat_jetty", 372.0], ["konoha_wash_steps", 140.0],
			["konoha_wash_steps", 470.0], ["konoha_laundry_house", 560.0], ["konoha_fish_stall", 600.0], ["konoha_wash_steps", -80.0]]
	for b in bank:
		var zb: float = b[1]
		var near := false
		for c in BR:
			if absf(zb - float(c[0])) < 18.0:
				near = true
		if near:
			continue
		var n := _load(String(b[0]))
		if n:
			n.position = Vector3(river_x(zb) - 14.5, river_bed(zb) + 2.3, zb)
			n.rotation.y = PI * 0.5
			root.add_child(n)
			_mark(Rect2(river_x(zb) - 24.0, zb - 7.0, 10.0, 14.0))
	var ww := _load("water_wheel")
	if ww:
		ww.position = Vector3(river_x(-150.0) - 13.0, river_bed(-150.0) + 1.3, -150.0)
		ww.rotation.y = PI * 0.5
		root.add_child(ww)


func _bridge_pts() -> void:
	# yalnız birkaç ana geçit (plan: 4 köprü + set yolu): her 4. doğu-batı sokağı + orta set kuşağının sokağı
	var cross: Array = BR
	for ei in EW.size():
		if ei % 4 != 1:
			continue
		var zs: float = EW[ei]
		var zc: float = float(zs)
		for it in 6:
			zc = ew_z(float(zs), river_x(zc))
		var xc := river_x(zc)
		if Vector2(xc, zc).distance_to(WALL_C) < WALL_R - 5.0 and dcc(xc, zc) > 530.0:
			cross.append([zc, -atan((ew_z(float(zs), xc + 1.0) - ew_z(float(zs), xc - 1.0)) * 0.5)])
	for r in [420.0]:
		for rs in [float(r) - 6.0]:
			var zp := CLIFF_Z + 10.0
			while zp < 0.0:
				if (dcc(river_x(zp), zp) - rs) * (dcc(river_x(zp + 1.0), zp + 1.0) - rs) <= 0.0:
					var pp := Vector2(river_x(zp), zp) - CC
					cross.append([zp, atan2(pp.x, pp.y)])
					break
				zp += 1.0


func _cliff(root: Node3D) -> void:
	var mods := ["konoha_cliff_module_a", "konoha_cliff_module_b", "konoha_cliff_module_c"]
	var x := -720.0
	var i := 0
	# kayalık hattı cetvel değil: yumuşak burun / koy dalgası (öne çıkan kaya burunları, geri çekilen koylar),
	# parça başına yön ve yükseklik farkı, arkada ikinci sıra (tepe çizgisi kırık), uçlarda köy dışına doğru alçalır
	var rng := RandomNumberGenerator.new()
	rng.seed = 4242
	while x <= 720.0:
		if absf(x) > 140.0:   # ortada Hokage yüzleri; nehir ağzında da kaya var (şelale önünden akar)
			var off := _cliff_off(x)
			var sl := (_cliff_off(x + 2.0) - _cliff_off(x - 2.0)) / 4.0
			var hs := 1.4 * (1.0 - smoothstep(560.0, 720.0, absf(x)) * 0.35) * rng.randf_range(0.88, 1.18)
			var n := _load(mods[rng.randi() % 3])
			if n:
				n.position = Vector3(x, K3 - 8.4 - (1.4 - hs) * 20.0, CLIFF_Z + 1.4 + off)
				n.rotation.y = -atan(sl) + rng.randf_range(-0.12, 0.12)
				n.scale = Vector3(1.4 * rng.randf_range(0.95, 1.12), hs, 1.4 * rng.randf_range(0.9, 1.25))
				root.add_child(n)
			if rng.randf() < 0.45:   # arka sıra: geride, biraz yüksek — tepe çizgisi kırık
				var b := _load(mods[rng.randi() % 3])
				if b:
					var hb := hs * rng.randf_range(1.0, 1.15)
					b.position = Vector3(x + rng.randf_range(-12.0, 12.0), K3 - 8.4 + rng.randf_range(4.0, 12.0), CLIFF_Z + off - rng.randf_range(14.0, 24.0))
					b.rotation.y = -atan(sl) + rng.randf_range(-0.3, 0.3)
					b.scale = Vector3(1.4, hb, 1.4)
					root.add_child(b)
		x += rng.randf_range(30.0, 40.0)
		i += 1
	var fc := _load("konoha_hokage_faces")
	if fc:
		fc.position = Vector3(0, K3 - 50.4, CLIFF_Z + 11.0)
		fc.scale = Vector3.ONE * 2.0
		root.add_child(fc)
	for sx in [-148.0, 148.0]:
		var m := _load(mods[0])
		if m:
			m.position = Vector3(sx, K3 - 8.4, CLIFF_Z + 1.4)
			m.scale = Vector3.ONE * 1.4
			root.add_child(m)
	var sh := _load("konoha_shelter_entrance")
	if sh:
		sh.position = Vector3(150, K4, CLIFF_Z - 45.0)
		root.add_child(sh)
	for p in [["konoha_cliff_top", Vector3(-160, K4, CLIFF_Z - 6.0), 0.0], ["konoha_lookout_terrace", Vector3(90, K4, CLIFF_Z - 6.0), 0.0],
			["konoha_water_reservoir", Vector3(-330, K4, CLIFF_Z - 40.0), 0.0], ["konoha_cliff_stair", Vector3(-240, K3, CLIFF_Z + 14.0), 0.0]]:
		var n := _load(p[0])
		if n:
			n.position = p[1]
			n.rotation.y = p[2]
			root.add_child(n)


## kayalık yüzünün öne / geri kayması (m): iki dalga + Hokage yüzleri çevresinde düz (yüzler kendi yerinde)
func _cliff_off(x: float) -> float:
	var o := sin(x * 0.011 + 0.7) * 9.0 + sin(x * 0.027 + 2.1) * 5.0 + sin(x * 0.063) * 2.0
	o = o if o > 0.0 else o * 0.3   # geri çekilen koy sığ: arkadaki yamaç öne çıkmasın
	return o * smoothstep(140.0, 200.0, absf(x))


func _arc_pt(r: float, a: float) -> Vector2:
	return CC + Vector2(sin(a), cos(a)) * r


func _terraces(root: Node3D) -> void:
	for r in ARCS:
		var lo: float = level_at(_arc_pt(r + 1.0, 0.0).x, _arc_pt(r + 1.0, 0.0).y)
		var da: float = 8.0 / r
		var a := -PI * 0.5
		var k := 0
		while a < PI * 0.5:
			var p := _arc_pt(r, a)
			var pe := _arc_pt(r, a + da)
			var near_stair := false
			for sa in STAIR_A:
				if absf((a + da * 0.5) - sa) * r < 8.5:
					near_stair = true
			var dw := p.distance_to(WALL_C)
			if p.y > CLIFF_Z + 2.0 and dw < WALL_R - 3.0 and pe.distance_to(WALL_C) < WALL_R - 3.0 and absf(p.x - river_x(p.y)) > 20.0 and not near_stair:
				var n := _load("terrace_stone_masonry_straight_4")
				if n:
					n.position = Vector3(p.x, lo, p.y)
					n.rotation.y = a
					root.add_child(n)
					k += 1
					if k % 3 == 1:   # set kenarına saksılık: üstte çalı, duvar yüzüne sarkan sarmaşık
						var pl := _load("konoha_terrace_planter")
						if pl:
							var tg := Vector2(cos(a), -sin(a))
							pl.position = Vector3(p.x + tg.x * 4.0, lo + 4.0, p.y + tg.y * 4.0)
							pl.rotation.y = a
							root.add_child(pl)
			a += da
		for sa in STAIR_A:
			var p := _arc_pt(r + 8.5, sa)
			if p.y < CLIFF_Z + 2.0 or p.distance_to(WALL_C) > WALL_R - 5.0:
				continue
			var s := _load("konoha_street_stair_8w")
			if s:
				s.position = Vector3(p.x, lo, p.y)
				s.rotation.y = sa
				root.add_child(s)
		stats["set_" + str(int(r))] = k


func _wall(root: Node3D) -> void:
	var nseg := int(TAU * WALL_R / 20.2)
	var k := 0
	for i in nseg:
		var a := TAU * (i + 0.5) / nseg
		var p := WALL_C + Vector2(sin(a), cos(a)) * WALL_R
		if p.y < CLIFF_Z + 3.0:
			continue
		if absf(p.x) < 22.0 and p.y > 0.0:
			continue
		if absf(p.x - river_x(p.y)) < 17.0:
			continue
		var n := _load("konoha_wall_tower" if i % 12 == 0 else "konoha_wall_straight")
		if n:
			n.position = Vector3(p.x, h(p.x, p.y) - 1.2, p.y)
			n.rotation.y = a
			root.add_child(n)
			k += 1
	stats["sur"] = k
	var g := _load("konoha_gate")
	if g:
		g.position = Vector3(0, K1 - 0.2, WALL_C.y + WALL_R)
		g.scale = Vector3(20.4 / 18.6, 1.0, 1.0)   # kapı iki yanındaki sur parçasına (x = ±20.3) değsin
		root.add_child(g)
	for side in [-1.0, 1.0]:
		var j := _load("konoha_wall_cliff_join")
		if j:
			var x: float = side * sqrt(WALL_R * WALL_R - pow(CLIFF_Z + 8.0 - WALL_C.y, 2.0))
			j.position = Vector3(x, h(x, CLIFF_Z + 10.0), CLIFF_Z + 10.0)
			j.rotation.y = 0.0 if side > 0 else PI
			root.add_child(j)


# ---------------------------------------------------------------- yerleştirme
func _rect_of(n: Node3D) -> Rect2:
	var ab := AABB()
	var first := true
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var b := (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()
		if first:
			ab = b
			first = false
		else:
			ab = ab.merge(b)
	return Rect2(ab.position.x - O.x, ab.position.z - O.z, ab.size.x, ab.size.z)


## taban izinin dünya dikdörtgeni (yaw yalnız 0 / ±90 / 180 için kesin; diğerlerinde çevreleyen kutu)
func _fp_rect(nm: String, x: float, z: float, yaw: float) -> Rect2:
	var f: Array = FP.get(nm, [-6.0, 6.0, 10.0])
	var pts := [Vector2(f[0], 0.0), Vector2(f[1], 0.0), Vector2(f[0], -f[2]), Vector2(f[1], -f[2])]
	var r := Rect2(Vector2(x, z), Vector2.ZERO)
	for q in pts:
		var w := Vector2(q.x * cos(yaw) + q.y * sin(yaw), -q.x * sin(yaw) + q.y * cos(yaw))
		r = r.expand(Vector2(x, z) + w)
	return r


func _free(r: Rect2) -> bool:
	for cx in range(int(floor(r.position.x / 32.0)), int(floor(r.end.x / 32.0)) + 1):
		for cz in range(int(floor(r.position.y / 32.0)), int(floor(r.end.y / 32.0)) + 1):
			for k in pgrid.get(Vector2i(cx, cz), []):
				if placed[k].intersects(r):
					return false
	return true


func _mark(r: Rect2) -> void:
	placed.append(r)
	var k := placed.size() - 1
	for cx in range(int(floor(r.position.x / 32.0)), int(floor(r.end.x / 32.0)) + 1):
		for cz in range(int(floor(r.position.y / 32.0)), int(floor(r.end.y / 32.0)) + 1):
			var key := Vector2i(cx, cz)
			if not pgrid.has(key):
				pgrid[key] = []
			pgrid[key].append(k)


func _put(root: Node3D, nm: String, x: float, z: float, yaw: float, y: float, tag: String) -> Node3D:
	var n := _load(nm)
	if n == null:
		return null
	n.position = Vector3(x, y, z)
	n.rotation.y = yaw
	root.add_child(n)
	if planning:
		var pr := _rect_of(n)
		n.free()
		if tag in ["simge", "mekân", "tarla"] and pr.size.x * pr.size.y > 12.0 and nm != "konoha_exam_arena":
			LINKS.append([pr])
		return null
	_mark(_rect_of(n).grow(0.8))
	stats[tag] = stats.get(tag, 0) + 1
	if tag in ["K1 ev", "K2 ev", "uchiha"]:
		houses.append([x, z, yaw, nm, y])
	return n


## arsaya bina: taban izi boşsa, sokakta değilse, nehirde değilse, surun içindeyse ve zemin düzse koy
func _try(root: Node3D, nm: String, x: float, z: float, yaw: float, y: float, tag: String) -> bool:
	var r := _fp_rect(nm, x, z, yaw)
	if not _free(r.grow(0.6)):
		return false
	# gerçek taban köşeleri (döndürülmüş), çevreleyen kutunun köşeleri değil: eğik evlerde kutu köşesi alt sete taşar
	var f: Array = FP.get(nm, [-6.0, 6.0, 10.0])
	var cs: Array[Vector2] = []
	for q in [Vector2(f[0], 0.0), Vector2(f[1], 0.0), Vector2(f[0], -f[2]), Vector2(f[1], -f[2]), Vector2((f[0] + f[1]) * 0.5, -f[2] * 0.5)]:
		cs.append(Vector2(x, z) + Vector2(q.x * cos(yaw) + q.y * sin(yaw), -q.x * sin(yaw) + q.y * cos(yaw)))
	for c in cs:
		if c.distance_to(WALL_C) > WALL_R - 8.0 or absf(c.x - river_x(c.y)) < 24.5 or _street(c.x, c.y) > 0.5:
			return false
		if absf(h(c.x, c.y) - y) > 0.8:
			return false
	return _put(root, nm, x, z, yaw, y, tag) != null


func _landmarks(root: Node3D) -> void:
	var L := [
		["konoha_hokage_tower", 0.0, CC.y + 232.0, 0.0, K3],
		["konoha_mission_office", -62.0, CC.y + 222.0, 0.35, K3],
		["konoha_archive", 98.0, CC.y + 215.0, -0.4, K3],
		["konoha_admin_tower", 52.0, CC.y + 230.0, 0.0, K3],
		["konoha_anbu_hq", 110.0, CC.y + 170.0, -0.3, K3],
		["konoha_library", -110.0, CC.y + 175.0, 0.3, K3],
		["konoha_mission_board", -20.0, CC.y + 250.0, 0.0, K3],
		["konoha_hospital", HILL.x, HILL.y + 30.0, 0.3, K1 + 13.0],
		["konoha_hyuga_compound", -430.0, 270.0, 0.0, K1],
		["konoha_academy", -240.0, 630.0, 0.0, K1],
		["konoha_contract_hall", 34.0, 60.0, 0.0, K1],
		["konoha_scrolls", -30.0, 60.0, 0.0, K1],
		["konoha_bounty_board", -12.0, 700.0, PI * 0.5, K1],
	]
	for e in L:
		_put(root, String(e[0]), float(e[1]), float(e[2]), float(e[3]), float(e[4]), "simge")
	_put(root, "konoha_training_ground", 560.0, 790.0, PI, h(560.0, 790.0), "simge")
	_put(root, "konoha_memorial_stone", 530.0, 745.0, 0.4, h(530.0, 745.0), "simge")
	_put(root, "konoha_hill_stair_long", HILL.x, HILL.y + 95.0, 0.0, K1, "simge")
	# zikzak rampa (konoha_hill_ramp) kaldırıldı (2026-12-16 kullanıcı: "ters / saçma"): 4 kollu, giriş ve çıkış aynı yüzde;
	# çıkışı tepeye değil yola bakıyordu, 13 m yüksekte boşluğa açılıyordu. Tepeye çıkış güneydeki uzun merdivenden
	_put(root, "konoha_academy_swing_tree", -190.0, 646.0, 0.4, K1, "simge")
	_put(root, "konoha_kunai_targets", 600.0, 770.0, 0.3, h(600.0, 770.0), "simge")
	_put(root, "konoha_kunai_targets", 585.0, 812.0, -0.5, h(585.0, 812.0), "simge")
	_places(root)
	if PART != "koy" and not planning:
		_death_forest(root)
	_put(root, "konoha_training_stumps", 552.0, 755.0, 0.0, h(552.0, 755.0), "simge")


const DF := Vector2(-1000, 300)   # Ölüm Ormanı merkezi (Merkez Kule), 380 m kare, sur dışında batıda
const DF_H := 190.0


func _death_forest(root: Node3D) -> void:
	var gates := {"0_9": 3, "2_18": 12, "1_9": 25, "1_27": 33, "3_18": 44}   # kenar_sıra -> kapı numarası
	var nseg := int(DF_H * 2.0 / 10.4)
	for side in 4:
		for k in nseg:
			var t := -DF_H + 10.4 * (k + 0.5)
			var q: Vector2
			var yaw := 0.0
			match side:
				0: q = DF + Vector2(t, -DF_H)
				1: q = DF + Vector2(t, DF_H)
				2:
					q = DF + Vector2(-DF_H, t)
					yaw = PI * 0.5
				_:
					q = DF + Vector2(DF_H, t)
					yaw = PI * 0.5
			var key := "%d_%d" % [side, k]
			var nm: String = "konoha_df_gate_numbered_%d" % int(gates[key]) if gates.has(key) else "konoha_death_forest_fence"
			var n := _load(nm)
			if n:
				n.position = Vector3(q.x, h(q.x, q.y) - 0.1, q.y)
				n.rotation.y = yaw
				root.add_child(n)
	_put(root, "konoha_exam_tower", DF.x, DF.y, PI * 0.5, h(DF.x, DF.y), "simge")
	_forest_atmo(root)
	var giants := ["flora_giant_forest_a", "flora_giant_forest_b", "flora_giant_forest_c"]
	var ng := 0
	for t in 600:
		var x := DF.x + rng.randf_range(-DF_H + 12.0, DF_H - 12.0)
		var z := DF.y + rng.randf_range(-DF_H + 12.0, DF_H - 12.0)
		var r := Rect2(x - 9, z - 9, 18, 18)
		if not _free(r.grow(1.0)):
			continue
		var n := _load(giants.pick_random())
		if n:
			n.position = Vector3(x, h(x, z) - 0.5, z)
			n.rotation.y = rng.randf() * TAU
			n.scale = Vector3.ONE * rng.randf_range(0.8, 1.05)
			root.add_child(n)
			_mark(r)
			ng += 1
	stats["dev ağaç"] = ng
	for t in 260:   # orman zemini: eğrelti, devrik kütük, dev mantar, kök kemeri
		var x := DF.x + rng.randf_range(-DF_H + 5.0, DF_H - 5.0)
		var z := DF.y + rng.randf_range(-DF_H + 5.0, DF_H - 5.0)
		if not _free(Rect2(x - 2, z - 2, 4, 4)):
			continue
		var n := _load("flora_forest_floor_set")
		if n == null:
			continue
		# set tek dosyada parça parça: birini seç, gerisini at (parça kökleri <ad>_o)
		var kids: Array = []
		var holder: Node = n
		while holder.get_child_count() == 1 and holder.get_child(0) is Node3D and not (holder.get_child(0) is MeshInstance3D):
			holder = holder.get_child(0)
		for c in holder.get_children():
			if c is Node3D and not (c is AnimationPlayer):
				kids.append(c)
		if kids.size() > 1:
			var keep: Node3D = kids.pick_random()
			var kn := String(keep.name)
			if kn.contains("root_arch") or (kn.contains("mushroom") and rng.randf() > 0.12):
				n.free()
				continue
			for c in kids:
				if c != keep:
					c.free()
			if keep.get_parent() != n:
				keep.get_parent().remove_child(keep)
				for c in n.get_children():
					if not (c is AnimationPlayer):
						c.free()
				n.add_child(keep)
			keep.position = Vector3.ZERO
		n.position = Vector3(x, h(x, z) - 0.1, z)
		n.rotation.y = rng.randf() * TAU
		root.add_child(n)


## Ölüm Ormanı atmosferi (anime: loş, yeşile çalan, tekinsiz): yerde kalın sis hacmi, havada spor zerreleri, düşen yapraklar
func _forest_atmo(root: Node3D) -> void:
	var fv := FogVolume.new()
	fv.size = Vector3(DF_H * 2.0, 34.0, DF_H * 2.0)
	fv.shape = RenderingServer.FOG_VOLUME_SHAPE_BOX
	var fm := FogMaterial.new()
	fm.density = 0.09
	fm.albedo = Color(0.50, 0.58, 0.46)
	fm.height_falloff = 0.09
	fm.edge_fade = 0.15
	fv.material = fm
	fv.position = Vector3(DF.x, h(DF.x, DF.y) + 12.0, DF.y)
	root.add_child(fv)
	# spor / toz zerreleri: taç altında yavaş süzülen soluk sarı-yeşil noktalar
	var sp := GPUParticles3D.new()
	sp.amount = 4000
	sp.lifetime = 14.0
	sp.preprocess = 14.0
	sp.visibility_aabb = AABB(Vector3(-DF_H, -5, -DF_H), Vector3(DF_H * 2.0, 40, DF_H * 2.0))
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(DF_H, 12.0, DF_H)
	pm.gravity = Vector3(0, -0.02, 0)
	pm.initial_velocity_min = 0.05
	pm.initial_velocity_max = 0.25
	pm.spread = 180.0
	pm.turbulence_enabled = true
	pm.turbulence_noise_strength = 0.4
	pm.turbulence_noise_scale = 6.0
	pm.scale_min = 0.6
	pm.scale_max = 1.4
	sp.process_material = pm
	var q := QuadMesh.new()
	q.size = Vector2(0.05, 0.05)
	var qm := StandardMaterial3D.new()
	qm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	qm.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	qm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	qm.albedo_color = Color(0.85, 0.9, 0.6, 0.55)
	q.material = qm
	sp.draw_pass_1 = q
	sp.position = Vector3(DF.x, h(DF.x, DF.y) + 13.0, DF.y)
	root.add_child(sp)
	# düşen yapraklar: dev ağacın kendi yaprak dokusu, dönerek süzülür
	var lt: Texture2D = null
	var g := _load("flora_giant_forest_a")
	if g:
		for mi in g.find_children("*", "MeshInstance3D", true, false):
			var m3 := mi as MeshInstance3D
			for si in m3.mesh.get_surface_count():
				var mt := m3.mesh.surface_get_material(si)
				if mt is StandardMaterial3D and (mt as StandardMaterial3D).transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
					lt = (mt as StandardMaterial3D).albedo_texture
		g.free()
	var lf := GPUParticles3D.new()
	lf.amount = 900
	lf.lifetime = 16.0
	lf.preprocess = 16.0
	lf.visibility_aabb = AABB(Vector3(-DF_H, -45, -DF_H), Vector3(DF_H * 2.0, 60, DF_H * 2.0))
	var lm := ParticleProcessMaterial.new()
	lm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	lm.emission_box_extents = Vector3(DF_H, 2.0, DF_H)
	lm.gravity = Vector3(0, -0.5, 0)
	lm.angular_velocity_min = -90.0
	lm.angular_velocity_max = 90.0
	lm.turbulence_enabled = true
	lm.turbulence_noise_strength = 1.2
	lm.damping_min = 0.4
	lm.damping_max = 0.8
	lf.process_material = lm
	var lq := QuadMesh.new()
	lq.size = Vector2(0.35, 0.35)
	var lqm := StandardMaterial3D.new()
	lqm.albedo_texture = lt
	lqm.albedo_color = Color(0.75, 0.7, 0.45)
	lqm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	lqm.cull_mode = BaseMaterial3D.CULL_DISABLED
	lqm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	lqm.uv1_scale = Vector3(1, 1, 1)
	lq.material = lqm
	lf.draw_pass_1 = lq
	lf.position = Vector3(DF.x, h(DF.x, DF.y) + 38.0, DF.y)
	root.add_child(lf)


## köy: hava sistemi dondurulur, hacimsel sis hafif açık (nehir pusu hacimleri görünsün, güneş huzmesi)
func _village_light(e) -> void:
	e.set_process(false)
	var en: Environment = e.env
	en.volumetric_fog_enabled = true
	en.volumetric_fog_density = 0.0015
	en.volumetric_fog_albedo = Color(1.0, 0.97, 0.92)
	en.volumetric_fog_anisotropy = 0.7
	en.volumetric_fog_length = 200.0
	e.sun.light_volumetric_fog_energy = 1.5
	# oyundaki Konoha bölge atmosferi (environment VILLAGE_ATMO["konoha"]) tam ağırlıkla: hava sistemi burada durdurulduğu için elle
	var A: Dictionary = e.VILLAGE_ATMO["konoha"]
	en.adjustment_saturation = float(A["sat"])
	en.ambient_light_color = en.ambient_light_color.lerp(A["amb"], 0.65)
	en.fog_light_color = en.fog_light_color.lerp(A["fog"], 0.7)
	en.fog_density += float(A["fog_add"])
	e.sun.light_color = e.sun.light_color * (A["sun"] as Color)


## orman içi ışık: hava sistemi dondurulur, sonra loş yeşil ortam + taç aralığından hacimsel huzme
func _forest_light(e) -> void:
	e.set_process(false)
	var en: Environment = e.env
	en.volumetric_fog_enabled = true
	en.volumetric_fog_density = 0.014
	en.volumetric_fog_albedo = Color(0.62, 0.7, 0.58)
	en.volumetric_fog_anisotropy = 0.75
	en.volumetric_fog_length = 140.0
	en.ambient_light_energy = 0.12
	en.ambient_light_color = Color(0.35, 0.45, 0.32)
	en.adjustment_enabled = true
	en.adjustment_saturation = 0.72
	en.adjustment_contrast = 1.12
	en.adjustment_brightness = 0.9
	e.sun.light_volumetric_fog_energy = 2.5
	e.sun.shadow_enabled = true
	e.sun.directional_shadow_max_distance = 220.0


## oyun mekaniği yerleri (Interact türleri): mezarlık, Chūnin finali stadyumu, yatırım arsaları, dōjō, demirci,
## balık pazarı, taş ocağı, yetim barınağı, kervan durağı, kapı nöbetçisi, köy dışı tarlalar
func _places(root: Node3D) -> void:
	_put(root, "konoha_graveyard", -600.0, 150.0, 0.0, K1, "mekân")
	_put(root, "konoha_exam_arena", 290.0, 565.0, 0.0, K1, "mekân")
	for q in [Vector2(-330, 430), Vector2(210, 660), Vector2(-520, 540)]:
		_put(root, "konoha_invest_plot", q.x, q.y, 0.0, K1, "mekân")
	_put(root, "konoha_dojo", -150.0, 520.0, 0.0, K1, "mekân")
	_put(root, "konoha_forge", 140.0, 470.0, 0.0, K1, "mekân")
	_put(root, "konoha_fish_market", river_x(470.0) - 30.0, 470.0, PI * 0.5, K1, "mekân")
	_put(root, "konoha_orphan_shelter", -660.0, 300.0, 0.6, K1, "mekân")
	_put(root, "konoha_gate_guard_booth", 13.0, 726.0, 0.0, K1, "mekân")
	_put(root, "konoha_caravan_stop", 48.0, 805.0, 0.0, h(48.0, 805.0), "mekân")
	_put(root, "konoha_quarry_yard", -700.0, -560.0, 0.6, h(-700.0, -560.0), "mekân")
	# köy dışı çiftlikler: güneybatıda pirinç tarlaları + çiftlik evleri
	for i in 4:
		for j in 3:
			var x := -560.0 + i * 32.0
			var z := 870.0 + j * 22.0
			_put(root, "konoha_paddy_plot", x, z, 0.0, h(x, z), "tarla")
	_put(root, "konoha_farmhouse", -600.0, 860.0, 0.0, h(-600.0, 860.0), "tarla")
	_put(root, "konoha_farmhouse", -400.0, 900.0, -0.5, h(-400.0, 900.0), "tarla")


## Canlılık: kelebek (çiçek / çimen üstünde), yusufçuk (nehir boyu), kuş sürüsü (gökte daire). Kanat çırpma kendi gölgelendiricisinde.
const WING_SHADER := """shader_type spatial;
render_mode cull_disabled, diffuse_toon;
uniform float flap_speed = 22.0;
uniform float flap_amp = 1.0;
uniform int kind = 0;   // 0 kelebek, 1 yusufçuk, 2 kuş
varying float side;
void vertex() {
	side = sign(VERTEX.x);
	float ph = TIME * flap_speed + INSTANCE_CUSTOM.x * 40.0 + float(INSTANCE_ID) * 1.7;
	float a = sin(ph) * flap_amp;
	float r = abs(VERTEX.x);
	VERTEX.y += r * sin(a);
	VERTEX.x = side * r * cos(a);
}
void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float m;
	vec3 c = COLOR.rgb;
	if (kind == 0) {
		// kelebek kanadı: üst büyük, alt küçük lob; koyu kenar + iki benek
		vec2 u = vec2(abs(q.x), q.y);
		float up = length((u - vec2(0.45, 0.25)) * vec2(1.0, 1.25));
		float lo = length((u - vec2(0.35, -0.38)) * vec2(1.3, 1.2));
		float d = min(up - 0.5, lo - 0.33);
		m = step(d, 0.0);
		c = mix(c, vec3(0.08, 0.06, 0.05), smoothstep(-0.1, -0.02, d));
		c = mix(c, vec3(0.95), step(length(u - vec2(0.6, 0.35)), 0.08));
	} else if (kind == 1) {
		float d = abs(q.y) - 0.12 * (1.0 - abs(q.x) * 0.6);
		m = step(d, 0.0) * step(0.1, abs(q.x));
		c = mix(vec3(0.75, 0.85, 0.9), c, step(abs(q.x), 0.18));
	} else {
		float d = abs(q.y + abs(q.x) * 0.35) - 0.2 * (1.0 - abs(q.x));
		m = step(d, 0.0);
	}
	if (m < 0.5) discard;
	ALBEDO = c;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""


func _wing_mesh(w: float, l: float, body: float) -> ArrayMesh:
	# iki kanat (x eksenine göre +/-), ortada ince gövde; UV kanat şekli için
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pts := [Vector3(-w, 0, -l), Vector3(w, 0, -l), Vector3(w, 0, l), Vector3(-w, 0, l)]
	var uvs := [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]
	for idx in [0, 1, 2, 0, 2, 3]:
		st.set_uv(uvs[idx])
		st.set_normal(Vector3.UP)
		st.add_vertex(pts[idx])
	return st.commit()


func _critter_sys(root: Node3D, kind: int, at: Vector3, ext: Vector3, amount: int, size: Vector2, speed: float, cols: Array) -> void:
	var gp := GPUParticles3D.new()
	gp.amount = amount
	gp.lifetime = 20.0
	gp.preprocess = 20.0
	gp.visibility_aabb = AABB(-ext - Vector3(10, 10, 10), (ext + Vector3(10, 10, 10)) * 2.0)
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = ext
	pm.gravity = Vector3.ZERO
	pm.initial_velocity_min = speed * 0.5
	pm.initial_velocity_max = speed
	pm.spread = 180.0
	pm.flatness = 0.85
	pm.turbulence_enabled = true
	pm.turbulence_noise_strength = 2.5 if kind == 0 else 1.2
	pm.turbulence_noise_scale = 3.0
	pm.particle_flag_align_y = false
	pm.particle_flag_rotate_y = true
	pm.angle_min = -180.0
	pm.angle_max = 180.0
	var gr := Gradient.new()
	gr.offsets = PackedFloat32Array([0.0, 1.0])
	gr.colors = PackedColorArray([cols[0], cols[1]])
	var gt := GradientTexture1D.new()
	gt.gradient = gr
	pm.color_initial_ramp = gt
	gp.process_material = pm
	var m := _wing_mesh(size.x, size.y, 0.02)
	var sm := ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = WING_SHADER
	sm.shader = sh
	sm.set_shader_parameter("kind", kind)
	sm.set_shader_parameter("flap_speed", [18.0, 45.0, 7.0][kind])
	sm.set_shader_parameter("flap_amp", [1.1, 0.35, 0.8][kind])
	m.surface_set_material(0, sm)
	gp.draw_pass_1 = m
	gp.position = at
	root.add_child(gp)


func _critters(root: Node3D) -> void:
	var n := 0
	# kelebekler: köy içi 120 m'lik hücrelerde, yerden 0.5-3 m
	var x := -WALL_R
	while x < WALL_R:
		var z := CLIFF_Z + 60.0
		while z < WALL_C.y + WALL_R:
			if Vector2(x, z).distance_to(WALL_C) < WALL_R - 40.0 and absf(x - river_x(z)) > 30.0:
				var y := level_at(x, z) + 1.8
				var pal: Array = [[Color(1.0, 0.85, 0.2), Color(1.0, 0.55, 0.1)], [Color(1.0, 1.0, 0.95), Color(0.85, 0.9, 1.0)], [Color(0.45, 0.6, 1.0), Color(0.6, 0.4, 0.9)]].pick_random()
				_critter_sys(root, 0, Vector3(x, y, z), Vector3(55, 1.2, 55), 18, Vector2(0.09, 0.07), 0.6, pal)
				n += 1
			z += 120.0
		x += 120.0
	# Hokage kayalığı dibi + arena çevresi: çiçek öbeklerinin üstünde daha çok kelebek, alçakta arı
	var spots: Array[Vector2] = []
	for i in 9:
		spots.append(Vector2(-360.0 + i * 90.0, CLIFF_Z + 80.0))
	for i in 6:
		spots.append(ARENA_C + Vector2.from_angle(TAU * i / 6.0) * 82.0)
	for sp in spots:
		var yy := level_at(sp.x, sp.y)
		var pal2: Array = [[Color(1.0, 0.85, 0.2), Color(1.0, 0.55, 0.1)], [Color(1.0, 1.0, 0.95), Color(0.85, 0.9, 1.0)], [Color(0.45, 0.6, 1.0), Color(0.6, 0.4, 0.9)], [Color(0.95, 0.4, 0.55), Color(1.0, 0.75, 0.8)]].pick_random()
		_critter_sys(root, 0, Vector3(sp.x, yy + 1.5, sp.y), Vector3(30, 1.0, 30), 26, Vector2(0.09, 0.07), 0.6, pal2)
		_critter_sys(root, 1, Vector3(sp.x, yy + 0.7, sp.y), Vector3(25, 0.4, 25), 20, Vector2(0.035, 0.03), 1.4, [Color(0.95, 0.75, 0.1), Color(0.2, 0.15, 0.05)])
		n += 2
	# yusufçuklar: nehir boyunca
	var zq := CLIFF_Z + 30.0
	while zq < WALL_C.y + WALL_R + 300.0:
		_critter_sys(root, 1, Vector3(river_x(zq), river_bed(zq) + 2.5, zq), Vector3(12, 1.0, 35), 14, Vector2(0.11, 0.035), 2.5, [Color(0.1, 0.5, 0.6), Color(0.3, 0.6, 0.2)])
		zq += 70.0
		n += 1
	# kuş sürüleri: gökte
	for i in 5:
		var c := Vector3(rng.randf_range(-600, 600), rng.randf_range(70, 130), rng.randf_range(-500, 600))
		_critter_sys(root, 2, c, Vector3(25, 6, 25), 22, Vector2(0.45, 0.18), 6.0, [Color(0.12, 0.12, 0.14), Color(0.25, 0.22, 0.2)])
		n += 1
	stats["canlı sistemi"] = n
	_konoha_atmo(root)


## Konoha atmosferi (anime: sıcak, aydınlık, huzurlu; rüzgârda dönen yeşil yapraklar köyün imzası):
## - rüzgârla süzülen yaprak (sokak ağaçlarının kendi yaprak dokusu), - nehirde alçak sabah pusu, - sokak üstünde hafif sıcak pus
var _leaf_img: ImageTexture = null


func _leaf_tex() -> ImageTexture:
	if _leaf_img == null:
		var im := Image.create(32, 48, false, Image.FORMAT_RGBA8)
		for py in 48:
			var qy := float(py) / 47.0 * 2.0 - 1.0
			var w := (1.0 - qy * qy) * 0.55
			for px in 32:
				var qx := float(px) / 31.0 * 2.0 - 1.0
				if absf(qx) <= w:
					var v := 0.78 if absf(qx) < 0.07 else 1.0 - absf(qx) * 0.25
					im.set_pixel(px, py, Color(v, v, v, 1.0))
		_leaf_img = ImageTexture.create_from_image(im)
	return _leaf_img


func _konoha_atmo(root: Node3D) -> void:
	var lt: Texture2D = null
	var g := _load("flora_broadleaf_a")
	if g:
		for mi in g.find_children("*", "MeshInstance3D", true, false):
			var m3 := mi as MeshInstance3D
			for si in m3.mesh.get_surface_count():
				var mt := m3.mesh.surface_get_material(si)
				if mt is StandardMaterial3D and (mt as StandardMaterial3D).transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
					lt = (mt as StandardMaterial3D).albedo_texture
		g.free()
	var x := -WALL_R
	while x < WALL_R:
		var z := CLIFF_Z + 60.0
		while z < WALL_C.y + WALL_R:
			if false:
				var lf := GPUParticles3D.new()
				lf.amount = 140
				lf.lifetime = 14.0
				lf.preprocess = 14.0
				lf.visibility_aabb = AABB(Vector3(-110, -20, -110), Vector3(220, 50, 220))
				var lm := ParticleProcessMaterial.new()
				lm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
				lm.emission_box_extents = Vector3(80, 4, 80)
				lm.direction = Vector3(1, 0.1, 0.35)
				lm.spread = 25.0
				lm.initial_velocity_min = 1.5
				lm.initial_velocity_max = 3.5
				lm.gravity = Vector3(0, -0.35, 0)
				lm.angular_velocity_min = -160.0
				lm.angular_velocity_max = 160.0
				lm.turbulence_enabled = true
				lm.turbulence_noise_strength = 1.6
				lm.turbulence_noise_scale = 4.0
				lf.process_material = lm
				var q := QuadMesh.new()
				q.size = Vector2(0.22, 0.32)
				var qm := StandardMaterial3D.new()
				qm.albedo_texture = _leaf_tex()   # tek yaprak (ağaç atlası parçası 3-4 sarı oval leke gibi havada duruyordu)
				qm.albedo_color = [Color(0.36, 0.58, 0.18), Color(0.26, 0.46, 0.14), Color(0.5, 0.62, 0.2)].pick_random()
				qm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				qm.cull_mode = BaseMaterial3D.CULL_DISABLED
				qm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
				q.material = qm
				lf.draw_pass_1 = q
				lf.position = Vector3(x, level_at(x, z) + 7.0, z)
				root.add_child(lf)
			z += 160.0
		x += 160.0
	var cl := GPUParticles3D.new()
	cl.amount = 260
	cl.lifetime = 12.0
	cl.preprocess = 12.0
	cl.local_coords = true   # yayıcı oyuncuyla taşınır; yapraklar hep çevresinde
	cl.visibility_aabb = AABB(Vector3(-60, -20, -60), Vector3(120, 40, 120))
	var cm := ParticleProcessMaterial.new()
	cm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	cm.emission_box_extents = Vector3(22, 5, 22)
	cm.direction = Vector3(1, 0.15, 0.35)
	cm.spread = 30.0
	cm.initial_velocity_min = 1.5
	cm.initial_velocity_max = 3.5
	cm.gravity = Vector3(0, -0.3, 0)
	cm.angular_velocity_min = -160.0
	cm.angular_velocity_max = 160.0
	cm.particle_flag_rotate_y = true
	cm.angle_min = -180.0
	cm.angle_max = 180.0
	cm.turbulence_enabled = true
	cm.turbulence_noise_strength = 1.6
	cm.turbulence_noise_scale = 4.0
	cl.process_material = cm
	var cq := QuadMesh.new()
	cq.size = Vector2(0.3, 0.42)
	# tek yaprak: sivri uçlu yaprak biçimi + orta damar, kendi dokusu (kodla çizilir); ton yaprak başına renk rampasından
	var im := Image.create(32, 48, false, Image.FORMAT_RGBA8)
	for py in 48:
		var qy := float(py) / 47.0 * 2.0 - 1.0
		var w := (1.0 - qy * qy) * 0.55
		for px in 32:
			var qx := float(px) / 31.0 * 2.0 - 1.0
			if absf(qx) <= w:
				var v := 0.78 if absf(qx) < 0.07 else 1.0 - absf(qx) * 0.25
				im.set_pixel(px, py, Color(v, v, v, 1.0))
	var cqm := StandardMaterial3D.new()
	cqm.albedo_texture = ImageTexture.create_from_image(im)
	cqm.vertex_color_use_as_albedo = true
	cqm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	cqm.cull_mode = BaseMaterial3D.CULL_DISABLED
	cqm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	var gr := Gradient.new()
	gr.offsets = PackedFloat32Array([0.0, 0.85, 1.0])
	gr.colors = PackedColorArray([Color(0.3, 0.52, 0.16), Color(0.17, 0.34, 0.11), Color(0.72, 0.6, 0.2)])
	var gt := GradientTexture1D.new()
	gt.gradient = gr
	cm.color_initial_ramp = gt
	cq.material = cqm
	cl.draw_pass_1 = cq
	root.add_child(cl)
	cam_leaves = cl
	# nehir pusu KALDIRILDI (2026-12-16 kullanıcı): su üstündeki sis kutuları uzaktan köprü ve evlerin önünde bulanık
	# kahverengi bir leke gibi görünüyordu
	var zq := CLIFF_Z + 20.0
	while false and zq < WALL_C.y + WALL_R + 200.0:
		var fv := FogVolume.new()
		fv.size = Vector3(40, 5, 82)
		var fm := FogMaterial.new()
		fm.density = 0.12
		fm.albedo = Color(0.92, 0.95, 1.0)
		fm.height_falloff = 0.5
		fm.edge_fade = 0.6
		fv.material = fm
		fv.position = Vector3(river_x(zq), river_bed(zq) + 2.0, zq)
		root.add_child(fv)
		zq += 80.0


## Ev çevresi: kapıdan sokağa insanların çimeni çiğneyerek açtığı patika (zemin köşe rengi G) + duvar diplerine eşya / saksı / taş
func _house_life(root: Node3D) -> void:
	var stp := 2.0
	var wear := {}
	var props := ["konoha_life_pots_a", "konoha_life_pots_b", "konoha_life_pots_c", "konoha_life_rain_barrel", "konoha_life_gas_bottles",
		"konoha_life_crates_sacks", "konoha_life_firewood", "konoha_life_bicycle", "konoha_life_trash_bins", "konoha_life_broom_bucket",
		"konoha_life_potted_bamboo", "konoha_life_veg_box", "konoha_life_hose_reel", "konoha_life_drying_rack", "konoha_life_laundry_pole",
		"konoha_life_umbrella_stand", "konoha_life_bonsai_shelf", "planter_bonsai", "flowers", "rock_set", "bamboo_cluster"]
	var np := 0
	for hh in houses:
		var x: float = hh[0]
		var z: float = hh[1]
		var yaw: float = hh[2]
		var f: Array = FP.get(String(hh[3]), [-6.0, 6.0, 10.0])
		var fw := Vector2(sin(yaw), cos(yaw))
		var rt := Vector2(cos(yaw), -sin(yaw))
		# patika: kapıdan önce düz, sonra hafif kıvrılarak en yakın sokağa
		var p := Vector2(x, z) + fw * 0.6
		var wob := rng.randf_range(-0.25, 0.25)
		for t in 40:
			var k := Vector2i(roundi((p.x + SZ * 0.5) / stp), roundi((p.y + SZ * 0.5) / stp))
			for dx in [-1, 0, 1]:
				for dz in [-1, 0, 1]:
					var kk := k + Vector2i(dx, dz)
					var w := 1.0 if (dx == 0 and dz == 0) else 0.45
					wear[kk] = maxf(float(wear.get(kk, 0.0)), w)
			if _street(p.x, p.y) > 0.6:
				break
			p += (fw + rt * wob * float(t) * 0.05).normalized() * 0.6
		# duvar diplerine 2-4 eşya: yanlar ve arka köşeler
		var spots := [Vector2(float(f[0]) - 1.1, -float(f[2]) * 0.3), Vector2(float(f[1]) + 1.1, -float(f[2]) * 0.6), Vector2(float(f[0]) + 1.0, -float(f[2]) - 1.2), Vector2(float(f[1]) - 1.0, -float(f[2]) - 1.2), Vector2(float(f[1]) * 0.6, 1.6)]
		var cnt := rng.randi_range(2, 4)
		spots.shuffle()
		for q in spots.slice(0, cnt):
			var qq: Vector2 = q
			var w2 := Vector2(x, z) + Vector2(qq.x * cos(yaw) + qq.y * sin(yaw), -qq.x * sin(yaw) + qq.y * cos(yaw))
			if _street(w2.x, w2.y) > 0.3 or absf(h(w2.x, w2.y) - float(hh[4])) > 0.6:
				continue
			var n := _load(props.pick_random())
			if n:
				n.position = Vector3(w2.x, h(w2.x, w2.y), w2.y)
				n.rotation.y = yaw + rng.randf_range(-0.4, 0.4)
				root.add_child(n)
				np += 1
		# duvara asılı: ön cephede kapı yanında posta kutusu + fener + kapı önünde geta; yan duvarlarda sayaç / klima / askılı saksı
		# (eşyanın arka yüzü duvar düzlemi, yerel +Z dışarı bakar)
		var wl := [[0.9 + rng.randf_range(0.0, 0.6), 0.05, 0.0, "konoha_life_mailbox", 0.55], [-1.2 - rng.randf_range(0.0, 0.4), 0.05, 0.0, "konoha_life_wall_lantern", 0.6],
			[0.0, 0.9, 0.0, "konoha_life_geta_shoes", 0.35],
			[float(f[1]), -float(f[2]) * rng.randf_range(0.25, 0.7), PI * 0.5, "konoha_life_meter_box", 0.5],
			[float(f[0]), -float(f[2]) * rng.randf_range(0.25, 0.7), -PI * 0.5, "konoha_life_ac_unit", 0.45],
			[float(f[1]), -float(f[2]) * rng.randf_range(0.3, 0.8), PI * 0.5, "konoha_life_hanging_plants", 0.25],
			[float(f[0]), -float(f[2]) * rng.randf_range(0.3, 0.8), -PI * 0.5, "konoha_life_furin", 0.2]]
		for e in wl:
			if rng.randf() > float(e[4]):
				continue
			var lq := Vector2(float(e[0]), float(e[1]))
			var w3 := Vector2(x, z) + Vector2(lq.x * cos(yaw) + lq.y * sin(yaw), -lq.x * sin(yaw) + lq.y * cos(yaw))
			var n2 := _load(String(e[3]))
			if n2:
				n2.position = Vector3(w3.x, float(hh[4]), w3.y)
				n2.rotation.y = yaw + float(e[2])
				root.add_child(n2)
				np += 1
	stats["ev çevresi eşya"] = np
	_street_life(root)
	# zemine işle: G kanalı = çiğnenmiş patika
	var cs: PackedColorArray = _t_arr[Mesh.ARRAY_COLOR]
	for kk in wear:
		var k2: Vector2i = kk
		if k2.x < 0 or k2.y < 0 or k2.x > _t_n or k2.y > _t_n:
			continue
		var i := k2.y * (_t_n + 1) + k2.x
		var c := cs[i]
		c.g = maxf(c.g, float(wear[kk]) * rng.randf_range(0.75, 1.0))
		cs[i] = c
	_t_arr[Mesh.ARRAY_COLOR] = cs
	var mat := _t_mesh.surface_get_material(0)
	_t_mesh.clear_surfaces()
	_t_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, _t_arr)
	if mat:
		_t_mesh.surface_set_material(0, mat)
	stats["patika hücre"] = wear.size()


## Sokak yaşamı: kavşak ortasında menhol, köşelerde tabela / ilan panosu / yangın kovası / otomat / bisiklet parkı,
## toprak yollarda su birikintisi, sokak kenarında ızgara
func _street_life(root: Node3D) -> void:
	var k := 0
	for ei in EW.size():
		for ni in NS.size():
			var x := ns_x(float(NS[ni]), ew_z(EW[ei], float(NS[ni])))
			var z := ew_z(EW[ei], x)
			if Vector2(x, z).distance_to(WALL_C) > WALL_R - 20.0 or z < CLIFF_Z + 40.0 or absf(x - river_x(z)) < 30.0:
				continue
			var y := h(x, z)
			if rng.randf() < 0.45:
				_put(root, "konoha_life_manhole", x + rng.randf_range(-1.0, 1.0), z + rng.randf_range(-1.0, 1.0), rng.randf() * TAU, y + 0.01, "sokak")
				k += 1
			for c in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
				var cv: Vector2 = c
				var r := rng.randf()
				var nm := ""
				if r < 0.12:
					nm = "konoha_life_signpost"
				elif r < 0.2:
					nm = "konoha_life_notice_board"
				elif r < 0.28:
					nm = "konoha_life_fire_buckets"
				elif r < 0.36:
					nm = "konoha_life_vending_machine"
				elif r < 0.42:
					nm = "konoha_life_bike_rack"
				elif r < 0.5:
					nm = "konoha_life_stone_lantern"
				if nm == "":
					continue
				var px := x + cv.x * 5.2
				var pz := z + cv.y * 5.0
				if _street(px, pz) > 0.3 or not _free(Rect2(px - 0.8, pz - 0.8, 1.6, 1.6)):
					continue
				_put(root, nm, px, pz, atan2(-cv.x, -cv.y), h(px, pz), "sokak")
				k += 1
	# birikinti + ızgara: rastgele sokak noktaları (toprak yolda birikinti, kenarda ızgara)
	var t := 0
	while t < 2500:
		t += 1
		var px := rng.randf_range(-WALL_R, WALL_R)
		var pz := rng.randf_range(CLIFF_Z + 40.0, WALL_C.y + WALL_R)
		if Vector2(px, pz).distance_to(WALL_C) > WALL_R - 20.0:
			continue
		var st := _street(px, pz)
		if st > 0.9 and rng.randf() < 0.25:
			_put(root, "konoha_life_puddle", px, pz, rng.randf() * TAU, h(px, pz) + 0.015, "sokak")
			k += 1
		elif st > 0.35 and st < 0.6 and rng.randf() < 0.1:
			_put(root, "konoha_life_drain_grate", px, pz, rng.randf() * TAU, h(px, pz) + 0.01, "sokak")
			k += 1
	stats["sokak eşya"] = k


## Planlı peyzaj (evlerden ÖNCE yer ayrılır):
## - mahalle meydanı: her üçüncü sokak kavşağının kuzeydoğu köşesinde cep parkı (ağaç, bank, köşk içinde)
## - set merdivenleri: altta iki yanda çiçeklik + bank, üstte yol tapınakçığı
## - nehir gezinti yolu: 45 m'de bir bank + çiçeklik, köprü başlarında köşk
func _plan_parks(root: Node3D) -> void:
	FP["konoha_pocket_park"] = [-10.4, 10.4, 20.4]
	var np := 0
	for ei in EW.size():
		for ni in NS.size():
			if (ei + ni) % 3 != 0:
				continue
			var xs := float(NS[ni])
			var x := xs
			var z := ew_z(EW[ei], x)
			x = ns_x(xs, z)
			z = ew_z(EW[ei], x)
			var dxu := x - river_x(z)
			if dcc(x, z) < 560.0 or Vector2(x, z).distance_to(WALL_C) > WALL_R - 40.0 or absf(dxu) < 50.0:
				continue
			if z > UZ0 - 10.0 and z < UZ1 + 10.0 and dxu > UW - 10.0 and dxu < UE + 10.0:
				continue
			if Vector2(x, z).distance_to(HILL) < 130.0:
				continue
			var px := x + 4.0 + 10.6
			var pz := z + 4.6 + 20.6
			if _free(Rect2(px - 10.6, pz - 20.6, 21.2, 21.0)):
				_put(root, "konoha_pocket_park", px, pz, 0.0, level_at(px, pz) + 0.07, "meydan parkı")   # parkın toprak tabanı arazinin üstüne: aynı yükseklikte titreşiyordu
				np += 1
	# set merdivenleri
	for r in ARCS:
		for sa in STAIR_A:
			var bot := _arc_pt(r + 11.0, sa)
			if bot.y < CLIFF_Z + 2.0 or bot.distance_to(WALL_C) > WALL_R - 8.0:
				continue
			var tg := Vector2(cos(sa), -sin(sa))
			var lo := level_at(bot.x, bot.y)
			for sd in [-1.0, 1.0]:
				var fb: Vector2 = bot + tg * 7.5 * sd
				_put(root, "konoha_flower_bed", fb.x, fb.y, sa, lo, "merdiven çiçeklik")
				var bn: Vector2 = bot + tg * 7.0 * sd + Vector2(sin(sa), cos(sa)) * 3.5
				_put(root, "bench_red", bn.x, bn.y, sa + PI, lo, "bank")
			var top := _arc_pt(float(r) - 3.5, sa) + tg * 7.0
			_put(root, "konoha_small_shrine", top.x, top.y, sa, level_at(top.x, top.y), "yol tapınakçığı")
	# nehir gezinti yolu
	var zq := CLIFF_Z + 40.0
	while zq < WALL_C.y + WALL_R - 30.0:
		var near_br := false
		for c in BR:
			if absf(zq - float(c[0])) < 14.0:
				near_br = true
		if not near_br:
			for sd in [-1.0, 1.0]:
				var bx: float = river_x(zq) + sd * 24.6
				_put(root, "bench_red", bx, zq, PI * 0.5 * sd, h(bx, zq), "bank")
				_put(root, "konoha_flower_bed", bx + sd * 0.8, zq + 6.0, PI * 0.5 * sd, h(bx + sd * 0.8, zq + 6.0), "gezinti çiçeklik")
		zq += 45.0
	for c in BR:
		var zb: float = float(c[0]) + 16.0
		var bx2: float = river_x(zb) - 27.0
		_put(root, "konoha_park_pavilion", bx2, zb, 0.0, level_at(bx2, zb), "köşk")
	stats["meydan parkı"] = np


## peyzaj: boş kalan K1 / K2 arsalarına cep parkı, köşk, çiçeklik, yol tapınakçığı; sokak kenarına çit / bahçe duvarı
func _landscape(root: Node3D) -> void:
	var fp := {"konoha_pocket_park": [-10.4, 10.4, 20.4], "konoha_park_pavilion": [-3.0, 3.2, 6.0], "konoha_flower_bed": [-2.1, 3.4, 3.1], "konoha_small_shrine": [-1.3, 1.4, 3.5]}
	for k in fp:
		FP[k] = fp[k]
	var want := {}
	for nm in want:
		var got := 0
		var tries := 0
		while got < int(want[nm]) and tries < int(want[nm]) * 40:
			tries += 1
			var x := rng.randf_range(-WALL_R, WALL_R)
			var z := rng.randf_range(CLIFF_Z + 20.0, WALL_C.y + WALL_R)
			var y := level_at(x, z)
			if _try(root, nm, x, z, [0.0, PI * 0.5, PI, -PI * 0.5].pick_random(), y, "peyzaj"):
				got += 1
	# sokak kenarı: evlerin önüne çit / bahçe duvarı / bambu çit sıraları (doğu-batı sokaklarının iki yakası)
	var edge := ["konoha_hedge_row", "konoha_garden_wall", "konoha_bamboo_fence"]
	var ne := 0
	for zs in EW:
		for row in [-1.0, 1.0]:
			var x := -WALL_R
			while x < WALL_R:
				if rng.randf() < 0.22:
					var nm: String = edge.pick_random()
					var run := rng.randi_range(2, 4)
					for q in run:
						var xx: float = x + q * 6.6
						var zz: float = ew_z(zs, xx) + float(row) * 4.1
						if Vector2(xx, zz).distance_to(WALL_C) > WALL_R - 10.0 or absf(xx - river_x(zz)) < 25.0 or dcc(xx, zz) < 530.0:
							continue
						if not _free(Rect2(xx - 3.3, zz - 0.8, 6.6, 1.6)):
							continue
						var on_road := false   # çit / duvar hiçbir sokağın (ana cadde, kavşak, ara sokak) üstüne binmez
						for sx in [-3.6, -1.8, 0.0, 1.8, 3.6]:
							for sz in [-0.9, 0.0, 0.9]:
								if _street(xx + sx, zz + sz) > 0.05:
									on_road = true
						if on_road:
							continue
						var n := _load(nm)
						if n:
							n.position = Vector3(xx, K1, zz)
							n.rotation.y = (0.0 if row > 0 else PI) - atan((ew_z(zs, xx + 1.0) - ew_z(zs, xx - 1.0)) * 0.5)
							root.add_child(n)
							ne += 1
					x += run * 6.6 + 10.0
				else:
					x += 14.0
	stats["sokak çiti"] = ne


func _market(root: Node3D) -> void:
	# ana cadde: iki yakada sokağa bakan dükkânlar (doğu yakası batıya, batı yakası doğuya bakar), ortada tezgâh sırası
	var si := 0
	for side in [-1.0, 1.0]:
		var z := 735.0
		while z > CC.y + 278.0:
			var nm: String = SHOPS[si % SHOPS.size()]
			si += 1
			var f: Array = FP[nm]
			var w: float = f[1] - f[0]
			var yaw: float = -PI * 0.5 if side > 0 else PI * 0.5
			# ön yüz caddeye (x = ±8.5); dönünce binanın yerel x'i z boyunca uzanır
			var cz: float = z - w * 0.5
			var ox: float = (f[0] + f[1]) * 0.5
			var oz: float = cz - ox if side > 0 else cz + ox
			if _try(root, nm, side * 8.5, oz, yaw, K1, "çarşı"):
				z -= w + 1.5
			else:
				z -= 4.0
	for i in 40:
		var z := 300.0 + i * 6.0
		var side := -1.0 if i % 2 == 0 else 1.0
		_put(root, ["konoha_market_stall_a", "konoha_market_stall_b", "konoha_market_stall_c"][i % 3], side * 4.6, z, -side * PI * 0.5, K1, "tezgâh")


func _pick_home(x: float) -> String:
	if absf(x) < 150.0 and rng.randf() < 0.45:
		return ["konoha_res_block_a", "konoha_res_block_b", "konoha_bookshop", "konoha_florist", "konoha_teahouse"][rng.randi() % 5]
	var u := rng.randf()
	if u < 0.5:
		return ["konoha_home_a", "konoha_home_b", "konoha_home_c"][rng.randi() % 3]
	if u < 0.75:
		return ["konoha_res_block_a", "konoha_res_block_b"][rng.randi() % 2]
	return ["konoha_res_tower_a", "konoha_res_tower_b", "konoha_res_tower_c"][rng.randi() % 3]


func _k1_blocks(root: Node3D) -> void:
	# her doğu-batı sokağının iki yanı: kuzey sırası güneye, güney sırası kuzeye bakar
	for zs in EW:
		for row in [-1.0, 1.0]:
			var x := -WALL_R
			while x < WALL_R:
				var nm := _pick_home(x)
				var f: Array = FP[nm]
				var w: float = f[1] - f[0]
				if rng.randf() < 0.07:   # bahçe / ağaçlık boşluk
					x += rng.randf_range(8.0, 16.0)
					continue
				var xm: float = x + w * 0.5
				var sl: float = (ew_z(zs, xm + 1.0) - ew_z(zs, xm - 1.0)) * 0.5
				var yaw: float = (0.0 if row < 0 else PI) - atan(sl)
				var fz: float = ew_z(zs, xm) + row * 4.6 - sl * (xm - x)   # ön yüz kıvrımlı sokaktan 4.6 m
				var ox: float = x - f[0] if row < 0 else x + f[1]
				if x > river_x(fz) + 24.0 and fz > UZ0 - 14.0 and fz < UZ1 + 16.0 and x < river_x(fz) + UE + 14.0:   # Uchiha semti ayrı kuruluyor
					x += 6.0
					continue
				if _try(root, nm, ox, fz, yaw, K1, "K1 ev"):
					x += w + rng.randf_range(1.2, 3.0)
				else:
					x += 3.0


## kuzey-güney sokaklarının iki yanı: sokağa bakan ev sırası (doğu-batı sıralarından boş kalan parseller dolar)
func _ns_blocks(root: Node3D) -> void:
	var n0: int = int(stats.get("K1 ev", 0))
	for xs in NS:
		for side in [-1.0, 1.0]:   # -1: batı yanı (doğuya bakar), +1: doğu yanı (batıya bakar)
			var z := CLIFF_Z + 40.0
			while z < WALL_C.y + WALL_R:
				var nm := _pick_home(float(xs))
				var f: Array = FP[nm]
				var w: float = f[1] - f[0]
				var zm: float = z + w * 0.5
				var sx: float = ns_x(float(xs), zm)
				var sl: float = (ns_x(float(xs), zm + 1.0) - ns_x(float(xs), zm - 1.0)) * 0.5
				if dcc(sx, zm) < 532.0 or Vector2(sx, zm).distance_to(HILL) < 110.0:
					z += 6.0
					continue
				var yaw: float = -PI * 0.5 * side + atan(sl) * side
				var ox: float = sx + side * 4.6
				var oz: float = z - float(f[0]) if side > 0 else z + float(f[1])
				var dxu := ox - river_x(oz)
				if oz > UZ0 - 14.0 and oz < UZ1 + 16.0 and dxu > UW - 14.0 and dxu < UE + 14.0:
					z += 6.0
					continue
				if _try(root, nm, ox, oz, yaw, K1, "K1 ev"):
					z += w + rng.randf_range(1.2, 3.0)
				else:
					z += 3.0
	stats["K1 ev (kuzey-güney sokağı)"] = int(stats.get("K1 ev", 0)) - n0


func _k2_rings(root: Node3D) -> void:
	# her set kuşağında: dış set duvarının arkasındaki sokağın arkasında dışa (güneye) bakan evler
	for k2 in ARCS.size() * 2:
		var k := k2 / 2
		var r: float = ARCS[k]
		var rf: float = r - 10.0 - 20.0 * (k2 % 2)   # evlerin ön yüzü (her kuşakta iki sıra)
		var lv := level_at(_arc_pt(r - 4.0, 0.0).x, _arc_pt(r - 4.0, 0.0).y)
		var a := -PI * 0.5
		while a < PI * 0.5:
			var nm: String = HOMES[rng.randi() % HOMES.size()]
			var f: Array = FP[nm]
			var w: float = f[1] - f[0]
			var p := _arc_pt(rf, a)
			var t := Vector2(cos(a), -sin(a))
			var o: Vector2 = p - t * ((float(f[0]) + float(f[1])) * 0.5)
			var ok := true
			for sa in STAIR_A:
				if absf(a - sa) * rf < w * 0.5 + 4.0:
					ok = false
			if ok and p.y > CLIFF_Z + 4.0 and _try(root, nm, o.x, o.y, a, lv, "K2 ev"):
				a += (w + rng.randf_range(1.5, 3.0)) / rf
			else:
				a += 3.0 / rf


const UZ0 := -310.0   # Uchiha semti: nehrin doğusu, kendi armalı duvarıyla çevrili (anime: köyün kenarında kapalı semt)
const UZ1 := 330.0
const UW := 32.0      # batı duvarı nehirden uzaklık
const UE := 205.0     # doğu duvarı nehirden uzaklık


func _uchiha(root: Node3D) -> void:
	_put(root, "konoha_naka_shrine", river_x(150.0) + 150.0, 150.0, -PI * 0.5, K1, "uchiha")
	_put(root, "konoha_uchiha_police", river_x(-60.0) + 50.0, -60.0, -PI * 0.5, K1, "uchiha")
	# semt içi: kuzey-güney ara sokaklarına bakan evler (iki sıra sırt sırta + sokak), arada avlular
	var z := UZ0 + 14.0
	while z < UZ1 - 12.0:
		# sırt sırta çiftler: batıya bakan (ön yüz xo, arka +x) + doğuya bakan (ön yüz xo, arka -x); çiftler arası sokak
		for e in [[52.0, -1], [73.0, 1], [88.0, -1], [109.0, 1], [124.0, -1], [145.0, 1], [160.0, -1], [181.0, 1]]:
			var xc: float = river_x(z) + float(e[0])
			var nm := "konoha_uchiha_house_a" if rng.randf() < 0.55 else "konoha_uchiha_house_b"
			if rng.randf() < 0.1:
				continue
			var yaw: float = PI * 0.5 if int(e[1]) > 0 else -PI * 0.5
			_try(root, nm, xc, z, yaw, K1, "uchiha")
		z += 14.0
	# armalı semt duvarı: 8 m parçalar, arma dışa bakar; kapılar köprü başlarında ve güneyde
	var gates: Array[float] = []
	for c in BR:
		if float(c[0]) > UZ0 + 10.0 and float(c[0]) < UZ1 - 10.0:
			gates.append(float(c[0]))
	var k := 0
	# batı (nehir yanı) ve doğu duvarı: kapılar arasında eşit parçalar
	for side in [-1.0, 1.0]:
		var off: float = UW if side < 0 else UE
		var cuts: Array[float] = [UZ0]
		if side < 0:
			for g in gates:
				cuts.append(g - 4.0)
				cuts.append(g + 4.0)
		cuts.append(UZ1)
		for ci in range(0, cuts.size(), 2):
			k += _wall_run(root, cuts[ci], cuts[ci + 1], off, side)
		if side < 0:
			for g in gates:
				_wall_piece(root, "konoha_uchiha_wall_gate", river_x(g) + off, g, -PI * 0.5 + atan((river_x(g + 1.0) - river_x(g - 1.0)) * 0.5), 1.0)
				k += 1
	# kuzey ve güney duvarı; güney kapısı semtin orta ara sokağının (116.5) tam ekseninde
	for side in [-1.0, 1.0]:
		var zz: float = UZ0 if side < 0 else UZ1
		var x0: float = river_x(zz) + UW
		var x1: float = river_x(zz) + UE
		var gx: float = river_x(zz) + 116.5
		var runs: Array = [[x0, x1]] if side < 0 else [[x0, gx - 4.0], [gx + 4.0, x1]]
		for rr in runs:
			var a: float = rr[0]
			var b: float = rr[1]
			var nseg := maxi(1, ceili((b - a) / 8.0))
			var ln := (b - a) / nseg
			for si in nseg:
				_wall_piece(root, "konoha_uchiha_wall_straight", a + ln * (si + 0.5), zz, PI if side < 0 else 0.0, ln / 8.0)
				k += 1
		if side > 0:
			_wall_piece(root, "konoha_uchiha_wall_gate", gx, zz, 0.0, 1.0)
			k += 1
	stats["uchiha duvar"] = k


func _wall_piece(root: Node3D, nm: String, x: float, z: float, yaw: float, sx: float) -> void:
	var n := _load(nm)
	if n:
		n.position = Vector3(x, K1 - 0.3, z)
		n.rotation.y = yaw
		n.scale = Vector3(sx, 1.0, 1.0)
		root.add_child(n)


## bir doğu / batı duvar koşusu: [za, zb] arası eşit parçalar (nehir kıvrımını izler)
func _wall_run(root: Node3D, za: float, zb: float, off: float, side: float) -> int:
	var nseg := maxi(1, ceili((zb - za) / 8.0))
	var ln := (zb - za) / nseg
	for si in nseg:
		var zz := za + ln * (si + 0.5)
		var sl: float = (river_x(zz + 1.0) - river_x(zz - 1.0)) * 0.5
		_wall_piece(root, "konoha_uchiha_wall_straight", river_x(zz) + off, zz, (-PI * 0.5 if side < 0 else PI * 0.5) + atan(sl), ln / 8.0 * sqrt(1.0 + sl * sl))
	return nseg


func _poles(root: Node3D) -> void:
	# elektrik direkleri (şehir planına bağlı örüntü, 2026-12-15): her sokakta aynı yanda, bordürün dışındaki çimen şeridinde,
	# yol boyunca ~22 m arayla; kablo bir direkten sonrakine sokağın kıvrımını izler, lamba kolu yola bakar.
	# Kavşak / patika / yapı önüne düşen direk 2-6 m kaydırılır, olmazsa konmaz ve zincir orada biter (havada kablo yok).
	# Doğu-batı sokakları: güney yanı; kuzey-güney sokakları: doğu yanı. Yalnız alt K1 düzlüğü (eski kural).
	var k := 0
	var lines: Array = []
	for zs in EW:
		lines.append(["ew", float(zs)])
	for xs in NS:
		lines.append(["ns", float(xs)])
	for ln in lines:
		var pts: Array[Vector2] = []   # yol ortası, 1 m adım
		var t := -WALL_R
		while t < WALL_R:
			pts.append(Vector2(t, ew_z(ln[1], t)) if ln[0] == "ew" else Vector2(ns_x(ln[1], t), t))
			t += 1.0
		var poles: Array = []   # [konum, yol yönü, yola dönük normal]
		var acc := 22.0
		for i in range(1, pts.size() - 1):
			acc += pts[i].distance_to(pts[i - 1])
			if acc < 22.0:
				continue
			var c: Vector2 = pts[i]
			if _street(c.x, c.y) < 0.9 or dcc(c.x, c.y) <= 530.0:
				if not poles.is_empty() and poles[-1] != null:
					poles.append(null)   # sokak yok: zincir biter
				continue
			var dir: Vector2 = (pts[i + 1] - pts[i - 1]).normalized()
			var side := Vector2(-dir.y, dir.x)   # ew: +z (güney), ns: -x... aşağıda düzeltilir
			if ln[0] == "ew" and side.y < 0.0:
				side = -side
			if ln[0] == "ns" and side.x < 0.0:
				side = -side
			var found := false
			for sh in [0.0, 2.5, -2.5, 5.0, -5.0]:
				var q: Vector2 = c + dir * sh + side * 4.9
				if q.distance_to(WALL_C) > WALL_R - 10.0 or absf(q.x - river_x(q.y)) < 22.0:
					continue
				if _street(q.x, q.y) > 0.25 or not _free(Rect2(q - Vector2(0.7, 0.7), Vector2(1.4, 1.4))):
					continue
				poles.append([q, dir, -side])
				found = true
				break
			if found:
				acc = 0.0
			elif not poles.is_empty() and poles[-1] != null:
				poles.append(null)
		var prev = null
		for pe in poles:
			if pe == null:
				prev = null
				continue
			var q: Vector2 = pe[0]
			var zt: Vector2 = pe[2]
			var y := h(q.x, q.y)
			var Z := Vector3(zt.x, 0.0, zt.y)   # lamba kolu (yerel +Z) yola
			var X := Vector3.UP.cross(Z)          # hat yönü (yerel +X)
			var pole := _load("konoha_utility_pole")
			if pole == null:
				return
			pole.transform = Transform3D(Basis(X, Vector3.UP, Z), Vector3(q.x, y, q.y))
			root.add_child(pole)
			k += 1
			if prev != null and (prev[0] as Vector3).distance_to(Vector3(q.x, y, q.y)) < 32.0:
				# kablo: yerel +X'i öbür direğe bakan direkten çıkar
				var a: Vector3 = prev[0]
				var b := Vector3(q.x, y, q.y)
				var za: Vector3 = prev[1]
				if (b - a).dot(za.cross(Vector3.UP) * -1.0) < 0.0:
					pass
				var xa: Vector3 = Vector3.UP.cross(za)
				var s0 := a
				var s1 := b
				var zz := za
				if (s1 - s0).dot(xa) < 0.0:
					s0 = b
					s1 = a
					zz = Z
				var span := _load("konoha_power_cable_span")
				if span:
					var dx := s1 - s0
					var XX := dx / 20.0
					var ZZ := (zz - zz.project(dx.normalized())).normalized()
					var YY := ZZ.cross(dx.normalized())
					span.transform = Transform3D(Basis(XX, YY, ZZ), s0)
					root.add_child(span)
			prev = [Vector3(q.x, y, q.y), Z]
	stats["direk"] = k


const ARENA_C := Vector2(290.0, 512.0)   # arena sahası ortası (kapı 565'te, saha -Z yönünde)
const ARENA_GATE := Vector2(290.0, 579.0)   # kapı önü meydanı


## Boş yeşil alanlara canlılık: karışık koru (sakura, akçaağaç, çam, kestane, meşe, geniş yapraklı) + dibinde çalı;
## Hokage kayalığı dibi ve arena çevresi ağırlıklı. Hepsi Blender bitkisi; yer _free / sokak / nehir denetimiyle.
func _meadow(root: Node3D) -> int:
	var trees := ["flora_sakura_a", "flora_sakura_b", "flora_maple_a", "flora_maple_b", "flora_pine_jp_a", "flora_pine_jp_b",
		"flora_kestane_A", "flora_kestane_B", "flora_kestane_C", "flora_mese_A", "flora_mese_B", "flora_broadleaf_b", "flora_broadleaf_c"]
	var shrubs := ["flora_shrub_a", "flora_shrub_b", "flora_shrub_c"]
	var cnt := 0
	for t in 9000:
		var x: float
		var z: float
		var zone := rng.randf()
		if zone < 0.3:      # Hokage kayalığı dibi şeridi
			x = rng.randf_range(-420.0, 420.0)
			z = CLIFF_Z + rng.randf_range(26.0, 150.0)
		elif zone < 0.5:    # arena çevresi halkası
			var a := rng.randf() * TAU
			var rr := rng.randf_range(64.0, 105.0)
			x = ARENA_C.x + cos(a) * rr
			z = ARENA_C.y + sin(a) * rr
		else:               # köyün geri kalanı
			x = rng.randf_range(-WALL_R, WALL_R)
			z = rng.randf_range(CLIFF_Z + 20.0, WALL_C.y + WALL_R)
		if Vector2(x, z).distance_to(WALL_C) > WALL_R - 12.0 or absf(x - river_x(z)) < 22.0:
			continue
		var clump := noise.get_noise_2d(x * 1.6 + 911.0, z * 1.6 - 77.0)
		if clump < (-0.15 if zone < 0.5 else 0.12):
			continue
		var r := Rect2(x - 3.5, z - 3.5, 7, 7)
		var bad := false
		for q in [Vector2(0, 0), Vector2(3, 3), Vector2(-3, 3), Vector2(3, -3), Vector2(-3, -3)]:
			if _street(x + q.x, z + q.y) > 0.05:
				bad = true
		if bad or not _free(r):
			continue
		var n := _load(trees.pick_random())
		if n == null:
			continue
		n.position = Vector3(x, h(x, z) - 0.25, z)
		n.rotation.y = rng.randf() * TAU
		n.scale = Vector3.ONE * rng.randf_range(0.8, 1.15)
		root.add_child(n)
		_mark(r)
		cnt += 1
		for k in rng.randi_range(1, 3):   # dibinde çalı
			var a2 := rng.randf() * TAU
			var sx := x + cos(a2) * rng.randf_range(3.8, 6.0)
			var sz := z + sin(a2) * rng.randf_range(3.8, 6.0)
			var r2 := Rect2(sx - 1.2, sz - 1.2, 2.4, 2.4)
			if _street(sx, sz) > 0.05 or not _free(r2):
				continue
			var b := _load(shrubs.pick_random())
			if b:
				b.position = Vector3(sx, h(sx, sz) - 0.1, sz)
				b.rotation.y = rng.randf() * TAU
				b.scale = Vector3.ONE * rng.randf_range(0.7, 1.2)
				root.add_child(b)
				_mark(r2)
				cnt += 1
	return cnt


func _trees(root: Node3D) -> int:
	var big := ["flora_broadleaf_a", "flora_broadleaf_b", "flora_broadleaf_c"]
	var mid := ["flora_maple_a", "flora_maple_b", "flora_sakura_a", "flora_sakura_b", "flora_pine_jp_a", "flora_pine_jp_b", "flora_broadleaf_b"]
	var cnt := 0
	for t in (1500 if PART != "orman" else 400):   # sur dışı orman halkası
		var a := rng.randf() * TAU
		var rr := rng.randf_range(WALL_R + 16.0, SZ * 0.62)
		var x: float = WALL_C.x + sin(a) * rr
		var z: float = WALL_C.y + cos(a) * rr
		if absf(x) > SZ * 0.49 or absf(z) > SZ * 0.49 or (absf(x) < 14.0 and z > 740.0) or absf(x - river_x(z)) < 20.0 or (absf(x - DF.x) < DF_H + 6.0 and absf(z - DF.y) < DF_H + 6.0):
			continue
		if not _free(Rect2(x - 3, z - 3, 6, 6)):
			continue
		if rng.randf() > 0.6 + noise.get_noise_2d(x * 2.0 + 300, z * 2.0):
			continue
		var n := _load((big if rng.randf() < 0.3 else mid).pick_random())
		if n:
			n.position = Vector3(x, h(x, z) - 0.3, z)
			n.rotation.y = rng.randf() * TAU
			n.scale = Vector3.ONE * rng.randf_range(0.85, 1.2)
			root.add_child(n)
			cnt += 1
	for t in 900:   # köy içi: boş arsalara mahalle ağacı / geniş yapraklı ağaç
		var x := rng.randf_range(-WALL_R, WALL_R)
		var z := rng.randf_range(CLIFF_Z + 8.0, WALL_C.y + WALL_R)
		if Vector2(x, z).distance_to(WALL_C) > WALL_R - 10.0 or _street(x, z) > 0.1 or absf(x - river_x(z)) < 18.0:
			continue
		var r := Rect2(x - 4.5, z - 4.5, 9, 9)
		if not _free(r):
			continue
		var nm: String = ["flora_shrub_a", "flora_shrub_b", "flora_shrub_c"].pick_random() if rng.randf() < 0.35 else (big if rng.randf() < 0.3 else mid).pick_random()
		var n := _load(nm)
		if n:
			n.position = Vector3(x, h(x, z) - 0.2, z)
			n.rotation.y = rng.randf() * TAU
			root.add_child(n)
			_mark(r)
			cnt += 1
	for t in 500:   # K4 kayalık tepesi ormanı
		var x := rng.randf_range(-SZ * 0.48, SZ * 0.48)
		var z := rng.randf_range(-SZ * 0.48, CLIFF_Z - 14.0)
		if not _free(Rect2(x - 3, z - 3, 6, 6)):
			continue
		var n := _load(mid.pick_random())
		if n:
			n.position = Vector3(x, h(x, z) - 0.3, z)
			n.rotation.y = rng.randf() * TAU
			root.add_child(n)
			cnt += 1
	return cnt


## Zemin örtüsü: 40 m hücreler, her hücre kendi MultiMesh'i (yakında çizilir, 160 m'de söner).
## Köy içi yoğun: kısa ot tutamı her yerde, sokak / duvar kenarında yabani ot + çiçek, avlularda yonca.
func _cover(root: Node3D) -> int:
	var kinds := {"gc_grass_short_a": 0.3, "gc_grass_short_b": 0.22, "gc_clover_patch": 0.03, "gc_flowers_wild_a": 0.06, "gc_flowers_wild_b": 0.05, "gc_flowers_wild_c": 0.05, "gc_grass_tall_a": 0.012, "gc_fern_a": 0.02, "gc_reeds_a": 0.0}
	var meshes := {}
	for k in kinds:
		var n := _load(k)
		if n == null:
			continue
		var ms := n.find_children("*", "MeshInstance3D", true, false)
		if not ms.is_empty():
			meshes[k] = (ms[0] as MeshInstance3D).mesh
		n.free()
	var gm := ShaderMaterial.new()
	gm.shader = load("res://shaders/gc_wind.gdshader")
	gm.set_shader_parameter("sway", 0.1)
	var rm := ShaderMaterial.new()
	rm.shader = gm.shader
	rm.set_shader_parameter("sway", 0.25)
	var total := 0
	var C := 40.0
	var cx := -960.0
	while cx < 960.0:
		var cz := -960.0
		while cz < 960.0:
			var ctr := Vector2(cx + C * 0.5, cz + C * 0.5)
			var din := ctr.distance_to(WALL_C)
			if cz + C < CLIFF_Z - 40.0 or (absf(ctr.x - DF.x) < DF_H and absf(ctr.y - DF.y) < DF_H):
				cz += C
				continue
			for k in meshes:
				var dens: float = kinds[k]
				if k == "gc_fern_a":
					dens = 0.02 if din > WALL_R + 8.0 else 0.0
				elif din > WALL_R + 60.0:
					dens *= 0.35   # sur dışı: orman zemini ağırlıklı
				var want := int(C * C * dens)
				if k == "gc_reeds_a":
					want = 0
					if absf(ctr.x - river_x(ctr.y)) < 40.0 and ctr.y > CLIFF_Z:
						want = 160
				if want <= 0:
					continue
				var xs: Array[Transform3D] = []
				for t in want * 2:
					if xs.size() >= want:
						break
					var x := cx + rng.randf() * C
					var z := cz + rng.randf() * C
					var dr := absf(x - river_x(z))
					if k == "gc_reeds_a":
						if dr < 13.0 or dr > 19.0:
							continue
					elif dr < 18.0 or _street(x, z) > 0.15 or not _free(Rect2(x - 0.3, z - 0.3, 0.6, 0.6)):
						continue
					if String(k).begins_with("gc_flowers") and noise.get_noise_2d(x * 3.0 + float(String(k).length()) * 97.0, z * 3.0) < 0.18:
						continue   # çiçekler öbek öbek (tarla gibi tek düze serpilmez)
					var sc := rng.randf_range(0.7, 1.35)
					var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * sc)
					xs.append(Transform3D(b, Vector3(x, h(x, z) - 0.05, z)))
				if xs.is_empty():
					continue
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.mesh = meshes[k]
				mm.instance_count = xs.size()
				for ii in xs.size():
					mm.set_instance_transform(ii, xs[ii])
				var mmi := MultiMeshInstance3D.new()
				mmi.multimesh = mm
				mmi.material_override = rm if k == "gc_reeds_a" else gm
				mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				mmi.visibility_range_end = 170.0
				mmi.visibility_range_end_margin = 30.0
				mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
				root.add_child(mmi)
				total += xs.size()
			cz += C
		cx += C
	return total


## Yol bordürü (Blender konoha_kerb_stones, örnek sokak onaylı 2026-12-15): sokak sınırı (_street = 0,5 eş çizgisi)
## ızgarada bulunur, çizgi boyunca izlenir; düzensiz boylu taşlar arka arkaya, arada boşluk, %5 eksik taş; dibinde ot.
## Patikalarda (yol gücü < 0,78) bordür yok. Yapı / sokak yeri değişince kendiliğinden yeniden çıkar (aynı _street).
func _kerb_grad(p: Vector2) -> Vector2:
	var e := 0.25
	return Vector2(_street(p.x + e, p.y) - _street(p.x - e, p.y), _street(p.x, p.y + e) - _street(p.x, p.y - e)) / (2.0 * e)


func _kerb_proj(p: Vector2) -> Array:
	var q := p
	for it in 4:
		var g := _kerb_grad(q)
		var l2 := g.length_squared()
		if l2 < 0.04:
			return []
		var sv := _street(q.x, q.y)
		q += g * (0.5 - sv) / l2
		if absf(sv - 0.5) < 0.02:
			break
	var gn := _kerb_grad(q)
	if gn.length_squared() < 0.04 or q.distance_to(p) > 3.0:
		return []
	return [q, gn.normalized()]


func _kerbs(root: Node3D) -> int:
	var scn := _load("konoha_kerb_stones")
	if scn == null:
		return 0
	var meshes: Array[Mesh] = []
	for mi in scn.find_children("kerb_*", "MeshInstance3D", true, false):
		meshes.append((mi as MeshInstance3D).mesh)
	scn.free()
	if meshes.is_empty():
		return 0
	var tuft_k := ["gc_grass_short_a", "gc_grass_short_b", "gc_grass_short_c", "gc_grass_tall_a"]
	var tmesh := {}
	for k in tuft_k:
		var n := _load(k)
		if n != null:
			var ms := n.find_children("*", "MeshInstance3D", true, false)
			if not ms.is_empty():
				tmesh[k] = (ms[0] as MeshInstance3D).mesh
			n.free()
	var CH := 64.0
	var buckets := {}   # Vector3i(chunk x, chunk z, tür) -> Array[Transform3D]; tür < 0 = ot
	var STEP := 3.0
	var x0 := WALL_C.x - WALL_R
	var z0 := maxf(WALL_C.y - WALL_R, CLIFF_Z + 4.0)
	var nx := int(2.0 * WALL_R / STEP) + 1
	var nz := int((WALL_C.y + WALL_R - z0) / STEP) + 1
	var sv := PackedFloat32Array()
	sv.resize(nx * nz)
	for j in nz:
		for i in nx:
			var x := x0 + i * STEP
			var z := z0 + j * STEP
			sv[j * nx + i] = _street(x, z) if Vector2(x, z).distance_to(WALL_C) < WALL_R - 6.0 else 0.0
	var chain := 0
	var n_st := 0
	for j in nz - 1:
		for i in nx - 1:
			var a := sv[j * nx + i]
			var b := sv[j * nx + i + 1]
			var c := sv[(j + 1) * nx + i]
			var d := sv[(j + 1) * nx + i + 1]
			if minf(minf(a, b), minf(c, d)) > 0.5 or maxf(maxf(a, b), maxf(c, d)) < 0.5:
				continue
			# tohum: hücre kenarında 0,5 geçişinin doğrusal kestirimi (hücre ortası düzlükte kalabilir, eğim yok)
			var cs := [[Vector2(0, 0), a], [Vector2(1, 0), b], [Vector2(1, 1), d], [Vector2(0, 1), c]]
			var seed := Vector2(x0 + (i + 0.5) * STEP, z0 + (j + 0.5) * STEP)
			var ns := 0
			var acc := Vector2.ZERO
			for e in 4:
				var ea: Array = cs[e]
				var eb: Array = cs[(e + 1) % 4]
				var va: float = ea[1]
				var vb: float = eb[1]
				if (va - 0.5) * (vb - 0.5) < 0.0:
					var f := (0.5 - va) / (vb - va)
					acc += (ea[0] as Vector2).lerp(eb[0], f)
					ns += 1
			if ns > 0:
				seed = Vector2(x0, z0) + (Vector2(i, j) + acc / float(ns)) * STEP
			var pr := _kerb_proj(seed)
			if pr.is_empty():
				continue
			# hücre başına: eş çizgi hücrede yaklaşık düz; çizginin hücre içindeki parçası taşlarla doldurulur (komşu hücreler
			# kendi parçasını doldurur, zincir kopması / çift taş olmaz)
			var p0: Vector2 = pr[0]
			var n0: Vector2 = pr[1]
			var t0 := Vector2(n0.y, -n0.x)
			var bx0 := x0 + i * STEP
			var bz0 := z0 + j * STEP
			var tmin := -1e9
			var tmax := 1e9
			for ax in 2:
				var pc0: float = p0.x if ax == 0 else p0.y
				var dc: float = t0.x if ax == 0 else t0.y
				var lo: float = bx0 if ax == 0 else bz0
				if absf(dc) < 1e-4:
					if pc0 < lo or pc0 > lo + STEP:
						tmin = 1.0
						tmax = 0.0
					continue
				var ta := (lo - pc0) / dc
				var tb := (lo + STEP - pc0) / dc
				tmin = maxf(tmin, minf(ta, tb))
				tmax = minf(tmax, maxf(ta, tb))
			if tmax - tmin < 0.2:
				continue
			chain += 1
			# taş merkezi hücrede olan taş bu hücrenin (komşu hücre sınırında boşluk kalmaz)
			var L := rng.randf_range(0.42, 0.78)
			var tc := tmin + rng.randf_range(0.05, 0.35)
			while tc <= tmax:
				var Lc := L
				L = rng.randf_range(0.42, 0.78)
				var tcur := tc
				tc += Lc * 0.5 + rng.randf_range(0.02, 0.07) + L * 0.5
				var pc := _kerb_proj(p0 + t0 * tcur)
				if pc.is_empty():
					continue
				var ctr: Vector2 = pc[0]
				var nn: Vector2 = pc[1]
				var tan := Vector2(nn.y, -nn.x)
				if ctr.distance_to(WALL_C) > WALL_R - 6.0 or absf(ctr.x - river_x(ctr.y)) < 13.0:
					continue
				if _street(ctr.x + nn.x * 1.3, ctr.y + nn.y * 1.3) < 0.78:
					# patika: bordür yok; ama ana yola bağlandığı ağızda köşeyi dönüp ~3 m içeri devam eder (kesik kalmaz)
					var near := false
					for k in 12:
						var dv := Vector2.from_angle(TAU * k / 12.0)
						for rr in [2.0, 3.2]:
							if _street(ctr.x + dv.x * rr, ctr.y + dv.y * rr) >= 0.95:
								near = true
					if not near:
						continue
				var pos := ctr - nn * 0.08
				var key := Vector2i(floori(pos.x / CH), floori(pos.y / CH))
				if rng.randf() > 0.05:
					var t3 := Vector3(tan.x, 0.0, tan.y)
					var bs := Basis(t3, Vector3.UP, t3.cross(Vector3.UP)).rotated(Vector3.UP, rng.randf_range(-0.05, 0.05))
					bs = bs.scaled_local(Vector3(Lc / 0.62, rng.randf_range(0.85, 1.15), rng.randf_range(0.9, 1.1)))
					var bk := Vector3i(key.x, key.y, rng.randi() % meshes.size())
					if not buckets.has(bk):
						buckets[bk] = []
					buckets[bk].append(Transform3D(bs, Vector3(pos.x, h(pos.x, pos.y) - 0.02, pos.y)))
					n_st += 1
				if not tmesh.is_empty() and rng.randf() < 0.6:
					var tp: Vector2 = ctr - nn * rng.randf_range(0.25, 0.65) + tan * rng.randf_range(-0.3, 0.3)
					var tk := 3 if rng.randf() < 0.12 else rng.randi() % 3
					if tmesh.has(tuft_k[tk]):
						var bk2 := Vector3i(key.x, key.y, -1 - tk)
						if not buckets.has(bk2):
							buckets[bk2] = []
						var sc := rng.randf_range(0.8, 1.3)
						buckets[bk2].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * sc), Vector3(tp.x, h(tp.x, tp.y) - 0.04, tp.y)))
	var gm := ShaderMaterial.new()
	gm.shader = load("res://shaders/gc_wind.gdshader")
	gm.set_shader_parameter("sway", 0.1)
	for bk in buckets:
		var xs: Array = buckets[bk]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		var is_tuft: bool = bk.z < 0
		mm.mesh = tmesh[tuft_k[-1 - bk.z]] if is_tuft else meshes[bk.z]
		mm.instance_count = xs.size()
		for ii in xs.size():
			mm.set_instance_transform(ii, xs[ii])
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		if is_tuft:
			mmi.material_override = gm
			mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mmi.visibility_range_end = 150.0 if is_tuft else 190.0
		mmi.visibility_range_end_margin = 20.0
		mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		root.add_child(mmi)
	print("KB bordür zincir ", chain, " taş ", n_st)
	for zz in [340.0, 380.0, 420.0]:
		var xc := ns_x(180.0, zz)
		var row := []
		for dx in [-4.0, -3.0, -2.0, 0.0, 2.0, 3.0, 4.0]:
			row.append(snappedf(_street(xc + dx, zz), 0.01))
		var nst := 0
		for bk in buckets:
			if bk.z >= 0:
				for t in buckets[bk]:
					if absf(t.origin.z - zz) < 20.0 and absf(t.origin.x - xc) < 6.0:
						nst += 1
		print("KDBG z=", zz, " x=", xc, " s=", row, " proj=", _kerb_proj(Vector2(xc + 3.2, zz)), " stones=", nst)
	return n_st


func _load(nm: String) -> Node3D:
	for d in ["res://assets/world_bl/konoha/", "res://assets/world_bl/nature/", "res://assets/world_bl/common/", "res://assets/world_bl/common2/", "res://assets/world_bl/landmarks/"]:
		if ResourceLoader.exists(d + nm + ".glb"):
			if not cache.has(nm):
				cache[nm] = load(d + nm + ".glb")
			var n = (cache[nm] as PackedScene).instantiate()
			n.set_meta("kb_nm", nm)
			# glb içindeki çarpışma gövdeleri (yapı başına çok sayıda): fizik sınırını dolduruyordu; gezme kipinde
			# yapı başına tek birleşik şekil kurulur (_walk_collide), çekimde çarpışma gerekmez
			var cos: Array = n.find_children("*", "CollisionObject3D", true, false)
			if WALK and not _glbcol.has(nm):
				_glbcol[nm] = _harvest_col(n, cos)
			for co in cos:
				co.get_parent().remove_child(co)
				co.free()
			_vcol_fix(n)
			if nm.begins_with("konoha_") and OS.get_environment("KB_CLEAN") == "":
				_weather(n)
			for ap in n.find_children("*", "AnimationPlayer", true, false):
				for an in ap.get_animation_list():
					if an.ends_with("_loop"):
						ap.get_animation(an).loop_mode = Animation.LOOP_LINEAR
						ap.play(an)
						break
			return n
	if not cache.has("_miss_" + nm):
		cache["_miss_" + nm] = true
		print("KB model yok ", nm)
	return null


## Yıpranma: bina malzemesi kendi kodundan çevrilip sonuna eklenir (hazır doku yok): duvar dibinde toprak / sıçrama kiri,
## saçak altından aşağı yağmur izi, sıvada geniş ton lekeleri, binaya özgü hafif renk sapması, çatıda kir + yosun.
const WEATHER_CODE_OLD := """
	{
		vec3 w_p = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		vec3 w_n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
		vec3 w_o = NODE_POSITION_WORLD;
		float w_h = w_p.y - w_o.y;
		float w_id = fract(sin(dot(floor(w_o.xz * 0.37), vec2(12.9898, 78.233))) * 43758.5453);
		vec2 w_q = w_p.xz + w_p.y * 0.0;
		float w_u = abs(w_n.x) > abs(w_n.z) ? w_p.z : w_p.x;
		float w_low = fract(sin(dot(floor(vec2(w_u * 0.9, 0.0)), vec2(41.3, 17.1))) * 9187.31);
		float w_n1 = fract(sin(dot(floor(w_p.xz * 0.25 + w_p.y * 0.25), vec2(7.13, 3.71))) * 1931.7);
		// yumuşak değer gürültüsü
		vec2 w_g = vec2(w_u * 0.35, w_p.y * 0.35);
		vec2 w_i = floor(w_g); vec2 w_f = fract(w_g); w_f = w_f * w_f * (3.0 - 2.0 * w_f);
		float w_a = fract(sin(dot(w_i, vec2(127.1, 311.7))) * 43758.5);
		float w_b = fract(sin(dot(w_i + vec2(1, 0), vec2(127.1, 311.7))) * 43758.5);
		float w_c = fract(sin(dot(w_i + vec2(0, 1), vec2(127.1, 311.7))) * 43758.5);
		float w_d = fract(sin(dot(w_i + vec2(1, 1), vec2(127.1, 311.7))) * 43758.5);
		float w_vn = mix(mix(w_a, w_b, w_f.x), mix(w_c, w_d, w_f.x), w_f.y);
		vec3 w_col = ALBEDO;
		// binaya özgü ton (aynı modelin kopyaları birbirinin aynısı durmasın)
		w_col *= mix(vec3(0.93, 0.92, 0.9), vec3(1.03, 1.01, 0.97), w_id);
		if (abs(w_n.y) < 0.6) {
			// sıva pürüzü + geniş leke (iki ölçek)
			vec2 w_g2 = vec2(w_u * 2.2, w_p.y * 2.2);
			vec2 w_i2 = floor(w_g2); vec2 w_f2 = fract(w_g2); w_f2 = w_f2 * w_f2 * (3.0 - 2.0 * w_f2);
			float w_vn2 = mix(mix(fract(sin(dot(w_i2, vec2(127.1, 311.7))) * 43758.5), fract(sin(dot(w_i2 + vec2(1, 0), vec2(127.1, 311.7))) * 43758.5), w_f2.x),
				mix(fract(sin(dot(w_i2 + vec2(0, 1), vec2(127.1, 311.7))) * 43758.5), fract(sin(dot(w_i2 + vec2(1, 1), vec2(127.1, 311.7))) * 43758.5), w_f2.x), w_f2.y);
			w_col *= mix(0.8, 1.04, w_vn) * mix(0.9, 1.03, w_vn2);
			w_col = mix(w_col, w_col * vec3(0.86, 0.8, 0.7), smoothstep(0.65, 0.9, w_vn) * 0.6);
			// dipte toprak sıçraması (düzensiz üst kenar)
			float w_base = 1.0 - smoothstep(0.35, 1.5 + w_vn2 * 0.9, w_h);
			w_col = mix(w_col, w_col * vec3(0.55, 0.47, 0.38), w_base * 0.85);
			// yağmur izi: dikey ince şeritler, yukarıdan aşağı söner
			// yağmur izi: yumuşak dikey akıntılar (yatayda ince gürültü, dikeyde uzun), kat hizasından aşağı söner
			float w_x = w_u * 1.7 + w_id * 31.0;
			float w_xi = floor(w_x); float w_xf = fract(w_x); w_xf = w_xf * w_xf * (3.0 - 2.0 * w_xf);
			float w_col1 = mix(fract(sin(w_xi * 91.7) * 4371.3), fract(sin((w_xi + 1.0) * 91.7) * 4371.3), w_xf);
			float w_x2 = w_u * 5.3 + w_id * 7.0;
			float w_x2i = floor(w_x2); float w_x2f = fract(w_x2); w_x2f = w_x2f * w_x2f * (3.0 - 2.0 * w_x2f);
			float w_col2 = mix(fract(sin(w_x2i * 37.3) * 2711.9), fract(sin((w_x2i + 1.0) * 37.3) * 2711.9), w_x2f);
			float w_y0 = 2.7 + floor(w_h / 2.9) * 2.9;
			float w_fade = clamp(1.0 - (w_y0 - w_h) / (0.8 + w_col1 * 2.4), 0.0, 1.0);
			float w_str = smoothstep(0.55, 0.85, w_col1 * 0.6 + w_col2 * 0.4) * w_fade;
			w_col *= 1.0 - w_str * 0.28;
		} else if (w_n.y > 0.6) {
			// çatı / düz yüzey: kir + yosun lekesi
			vec2 w_r = w_p.xz * 0.45;
			vec2 w_ri = floor(w_r); vec2 w_rf = fract(w_r); w_rf = w_rf * w_rf * (3.0 - 2.0 * w_rf);
			float w_r1 = mix(mix(fract(sin(dot(w_ri, vec2(127.1, 311.7))) * 43758.5), fract(sin(dot(w_ri + vec2(1, 0), vec2(127.1, 311.7))) * 43758.5), w_rf.x),
				mix(fract(sin(dot(w_ri + vec2(0, 1), vec2(127.1, 311.7))) * 43758.5), fract(sin(dot(w_ri + vec2(1, 1), vec2(127.1, 311.7))) * 43758.5), w_rf.x), w_rf.y);
			w_col *= mix(0.72, 1.03, w_r1);
			w_col = mix(w_col, w_col * vec3(0.7, 0.85, 0.5), smoothstep(0.6, 0.85, w_r1) * 0.6);
		}
		ALBEDO = w_col;
	}
"""
## anime ama dolgun (2026-12-15 "ortasını bulmak"): kir / akıntı / pürüz yumuşak boyalı geçiş, foto gürültü yok
const WEATHER_CODE := """
	{
		vec3 w_p = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		vec3 w_n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
		vec3 w_o = NODE_POSITION_WORLD;
		float w_h = w_p.y - w_o.y;
		float w_id = fract(sin(dot(floor(w_o.xz * 0.37), vec2(12.9898, 78.233))) * 43758.5453);
		vec2 w_q = w_p.xz + w_p.y * 0.0;
		float w_u = abs(w_n.x) > abs(w_n.z) ? w_p.z : w_p.x;
		float w_low = fract(sin(dot(floor(vec2(w_u * 0.9, 0.0)), vec2(41.3, 17.1))) * 9187.31);
		float w_n1 = fract(sin(dot(floor(w_p.xz * 0.25 + w_p.y * 0.25), vec2(7.13, 3.71))) * 1931.7);
		// yumuşak değer gürültüsü
		vec2 w_g = vec2(w_u * 0.35, w_p.y * 0.35);
		vec2 w_i = floor(w_g); vec2 w_f = fract(w_g); w_f = w_f * w_f * (3.0 - 2.0 * w_f);
		float w_a = fract(sin(dot(w_i, vec2(127.1, 311.7))) * 43758.5);
		float w_b = fract(sin(dot(w_i + vec2(1, 0), vec2(127.1, 311.7))) * 43758.5);
		float w_c = fract(sin(dot(w_i + vec2(0, 1), vec2(127.1, 311.7))) * 43758.5);
		float w_d = fract(sin(dot(w_i + vec2(1, 1), vec2(127.1, 311.7))) * 43758.5);
		float w_vn = mix(mix(w_a, w_b, w_f.x), mix(w_c, w_d, w_f.x), w_f.y);
		vec3 w_col = ALBEDO;
		// binaya özgü ton (aynı modelin kopyaları birbirinin aynısı durmasın)
		w_col *= mix(vec3(0.93, 0.92, 0.9), vec3(1.03, 1.01, 0.97), w_id);
		if (abs(w_n.y) < 0.6) {
			// sıva pürüzü + geniş leke (iki ölçek)
			vec2 w_g2 = vec2(w_u * 2.2, w_p.y * 2.2);
			vec2 w_i2 = floor(w_g2); vec2 w_f2 = fract(w_g2); w_f2 = w_f2 * w_f2 * (3.0 - 2.0 * w_f2);
			float w_vn2 = mix(mix(fract(sin(dot(w_i2, vec2(127.1, 311.7))) * 43758.5), fract(sin(dot(w_i2 + vec2(1, 0), vec2(127.1, 311.7))) * 43758.5), w_f2.x),
				mix(fract(sin(dot(w_i2 + vec2(0, 1), vec2(127.1, 311.7))) * 43758.5), fract(sin(dot(w_i2 + vec2(1, 1), vec2(127.1, 311.7))) * 43758.5), w_f2.x), w_f2.y);
			w_col *= mix(0.9, 1.03, w_vn) * mix(0.97, 1.01, w_vn2);
			w_col = mix(w_col, w_col * vec3(0.86, 0.8, 0.7), smoothstep(0.65, 0.9, w_vn) * 0.35);
			// dipte toprak sıçraması (düzensiz üst kenar)
			float w_base = 1.0 - smoothstep(0.35, 1.5 + w_vn2 * 0.9, w_h);
			w_col = mix(w_col, w_col * vec3(0.74, 0.66, 0.56), w_base * 0.55);
			w_col *= mix(0.92, 1.02, clamp(w_h / 7.0, 0.0, 1.0));   // anime arka planı: aşağıdan yukarı yumuşak ton geçişi
			// yağmur izi: dikey ince şeritler, yukarıdan aşağı söner
			// yağmur izi: yumuşak dikey akıntılar (yatayda ince gürültü, dikeyde uzun), kat hizasından aşağı söner
			float w_x = w_u * 1.7 + w_id * 31.0;
			float w_xi = floor(w_x); float w_xf = fract(w_x); w_xf = w_xf * w_xf * (3.0 - 2.0 * w_xf);
			float w_col1 = mix(fract(sin(w_xi * 91.7) * 4371.3), fract(sin((w_xi + 1.0) * 91.7) * 4371.3), w_xf);
			float w_x2 = w_u * 5.3 + w_id * 7.0;
			float w_x2i = floor(w_x2); float w_x2f = fract(w_x2); w_x2f = w_x2f * w_x2f * (3.0 - 2.0 * w_x2f);
			float w_col2 = mix(fract(sin(w_x2i * 37.3) * 2711.9), fract(sin((w_x2i + 1.0) * 37.3) * 2711.9), w_x2f);
			float w_y0 = 2.7 + floor(w_h / 2.9) * 2.9;
			float w_fade = clamp(1.0 - (w_y0 - w_h) / (0.8 + w_col1 * 2.4), 0.0, 1.0);
			float w_str = smoothstep(0.55, 0.85, w_col1 * 0.6 + w_col2 * 0.4) * w_fade;
			w_col *= 1.0 - w_str * 0.1;
		} else if (w_n.y > 0.6) {
			// çatı / düz yüzey: kir + yosun lekesi
			vec2 w_r = w_p.xz * 0.45;
			vec2 w_ri = floor(w_r); vec2 w_rf = fract(w_r); w_rf = w_rf * w_rf * (3.0 - 2.0 * w_rf);
			float w_r1 = mix(mix(fract(sin(dot(w_ri, vec2(127.1, 311.7))) * 43758.5), fract(sin(dot(w_ri + vec2(1, 0), vec2(127.1, 311.7))) * 43758.5), w_rf.x),
				mix(fract(sin(dot(w_ri + vec2(0, 1), vec2(127.1, 311.7))) * 43758.5), fract(sin(dot(w_ri + vec2(1, 1), vec2(127.1, 311.7))) * 43758.5), w_rf.x), w_rf.y);
			w_col *= mix(0.86, 1.02, w_r1);
			w_col = mix(w_col, w_col * vec3(0.7, 0.85, 0.5), smoothstep(0.6, 0.85, w_r1) * 0.35);
		}
		ALBEDO = w_col;
	}
"""
var _wcache := {}


func _weather(n: Node) -> void:
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m3 := mi as MeshInstance3D
		if m3.mesh == null or _wcache.has(m3.mesh.get_rid()):
			continue
		_wcache[m3.mesh.get_rid()] = true
		for si in m3.mesh.get_surface_count():
			var mat := m3.mesh.surface_get_material(si)
			if not (mat is StandardMaterial3D):
				continue
			var sm := mat as StandardMaterial3D
			if sm.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED or sm.emission_enabled:
				continue
			if not _wcache.has(sm.get_rid()):
				_wcache[sm.get_rid()] = _weather_mat(sm)
				stats["yıpranma malzeme"] = int(stats.get("yıpranma malzeme", 0)) + 1
			if _wcache[sm.get_rid()] != null:
				m3.mesh.surface_set_material(si, _wcache[sm.get_rid()])


func _weather_mat(sm: StandardMaterial3D) -> Material:
	# StandardMaterial3D'nin işini gören kendi gölgelendiricimiz (renk, doku, köşe rengi, pürüz, normal) + yıpranma katmanı
	var key := "cull%d" % sm.cull_mode
	if not _wcache.has(key):
		var cm: String = ["cull_back", "cull_front", "cull_disabled"][clampi(sm.cull_mode, 0, 2)]
		var sh := Shader.new()
		sh.code = """shader_type spatial;
render_mode %s;
uniform vec4 albedo : source_color = vec4(1.0);
uniform sampler2D texture_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool has_tex = false;
uniform bool is_detail = false;
uniform bool use_vc = false;
uniform float roughness = 1.0;
uniform sampler2D texture_normal : hint_normal, filter_linear_mipmap, repeat_enable;
uniform bool has_normal = false;
uniform float normal_scale = 1.0;
uniform vec3 uv1_scale = vec3(1.0);
uniform vec3 uv1_offset = vec3(0.0);
void vertex() { UV = UV * uv1_scale.xy + uv1_offset.xy; }
void fragment() {
	vec4 c = albedo;
	if (has_tex) c *= is_detail ? mix(texture(texture_albedo, UV, 1.3), vec4(0.8), 0.22) : texture(texture_albedo, UV);   // ayrıntı dokusu: ince çatlak / benek yumuşar, büyük boyalı leke kalır
	if (use_vc) c.rgb *= COLOR.rgb;
	ALBEDO = c.rgb;
	ROUGHNESS = roughness;
	if (has_normal) { NORMAL_MAP = texture(texture_normal, UV).rgb; NORMAL_MAP_DEPTH = normal_scale; }
%s
}
""" % [cm, WEATHER_CODE_OLD if OS.get_environment("KB_WX") == "old" else WEATHER_CODE]
		_wcache[key] = sh
	var out := ShaderMaterial.new()
	out.shader = _wcache[key]
	out.set_shader_parameter("albedo", sm.albedo_color)
	if sm.albedo_texture:
		out.set_shader_parameter("texture_albedo", sm.albedo_texture)
		out.set_shader_parameter("has_tex", true)
		out.set_shader_parameter("is_detail", OS.get_environment("KB_WX") != "old" and "_D_" in sm.albedo_texture.resource_path)
	out.set_shader_parameter("use_vc", sm.vertex_color_use_as_albedo)
	out.set_shader_parameter("roughness", sm.roughness)
	if sm.normal_enabled and sm.normal_texture:
		out.set_shader_parameter("texture_normal", sm.normal_texture)
		out.set_shader_parameter("has_normal", true)
		out.set_shader_parameter("normal_scale", sm.normal_scale)
	out.set_shader_parameter("uv1_scale", sm.uv1_scale)
	out.set_shader_parameter("uv1_offset", sm.uv1_offset)
	return out


func _vcol_fix(n: Node) -> void:
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		var m3 := mi as MeshInstance3D
		if m3.mesh == null:
			continue
		for si in m3.mesh.get_surface_count():
			var mat := m3.mesh.surface_get_material(si)
			if mat is StandardMaterial3D and (m3.mesh.surface_get_format(si) & Mesh.ARRAY_FORMAT_COLOR):
				(mat as StandardMaterial3D).vertex_color_use_as_albedo = true
			# yaprak / çiçek kartları çift yüzlü (glb tek yüzlü geliyor: arkadan bakınca yaprak kayboluyordu)
			if mat is StandardMaterial3D and (mat as StandardMaterial3D).transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
				(mat as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED
