extends RefCounted
## Yeni dünya köyleri (2026-12-16): eski kurucu köyün OYUN VERİSİNİ (ev yerleri, kapılar / iç mekânlar, dükkânlar, NPC
## noktaları, su yüzeyleri) kurar; bu betik eski köyün GÖRÜNÜŞÜNÜ ve çarpışmasını siler, yerine Blender köy kitini koyar:
## - her eski ev kaydının yerine o köyün kit evi (çeşit konumdan tohumlu), ev kaydı yıkım sistemi için yeni gövdeye bağlanır
## - önemli kapıların (Kage, akademi, hastane, oyuncu evi) arkasına köyün kendi binası, kapı binanın önünde kalır
## - köyün çevresine o köye özgü kaya / kule / boru gibi dekor parçaları
## Su yüzeyleri ve ışık noktaları korunur. NO_VBL=1: eski köy görünüşü.

const DIR := "res://assets/world_bl/villages/"
const KIT := {
	"suna": {"house": ["suna_rock_house_facade", "suna_shop_adobe"],
		"kage": "suna_kazekage_tower", "academy": "suna_academy_suna", "hospital": "suna_hospital_suna", "home_player": "suna_player_home",
		"shop": ["suna_covered_bazaar", "suna_puppet_workshop", "suna_shop_adobe"], "decor": ["suna_cistern", "suna_wind_screen_cloth"], "ring": ["suna_crater_wall"]},
	"kiri": {"house": ["kiri_house_block_a", "kiri_house_block_b", "kiri_house_block_c"], "kage": "kiri_mizukage_tower", "academy": "kiri_academy_kiri",
		"hospital": "kiri_copper_tower", "home_player": "kiri_house_block_c", "shop": ["kiri_fish_market", "kiri_old_shrine"],
		"decor": ["kiri_net_rack", "kiri_copper_tower"], "ring": ["kiri_rock_needle_a", "kiri_rock_needle_b"]},
	"kumo": {"house": ["kumo_house_cyl_a", "kumo_house_cyl_b", "kumo_house_cyl_c", "kumo_house_cyl_d"], "kage": "kumo_raikage_tower", "academy": "kumo_academy",
		"hospital": "kumo_hospital", "home_player": "kumo_house_cyl_d", "shop": ["kumo_market_stall"], "decor": ["kumo_eagle_perch", "kumo_lightning_training_ground"],
		"ring": ["kumo_crag_needle_a", "kumo_crag_needle_b", "kumo_crag_needle_c"]},
	"iwa": {"house": ["iwa_carved_house_a", "iwa_carved_house_b", "iwa_carved_house_c"], "kage": "iwa_tsuchikage_tower", "academy": "iwa_academy_iwa",
		"hospital": "iwa_stonemason_workshop", "home_player": "iwa_carved_house_c", "shop": ["iwa_stonemason_workshop", "iwa_mine_entrance"], "decor": ["iwa_mine_lift"],
		"ring": ["iwa_rock_spire_a", "iwa_rock_spire_b", "iwa_rock_spire_c"]},
	"ame": {"house": ["ame_shanty_a", "ame_shanty_b", "ame_shanty_c", "ame_tower_a", "ame_tower_b", "ame_tower_c"], "kage": "ame_leader_tower", "academy": "ame_tower_c",
		"hospital": "ame_tower_b", "home_player": "ame_shanty_c", "shop": ["ame_shanty_b"], "decor": ["ame_giant_pipe_outlet", "ame_lift_cage"],
		"ring": ["ame_giant_pipe_straight", "ame_giant_pipe_elbow"]},
	"kusa": {"house": ["kusa_house_a", "kusa_house_b"], "kage": "kusa_leader_hall", "home_player": "kusa_player_home", "decor": ["kusa_herb_terrace", "kusa_shade_arbor"]},
	"taki": {"house": ["taki_root_house_a", "taki_root_house_b"], "kage": "taki_leader_house", "decor": ["taki_hero_water_pavilion", "taki_falls_flume"]},
	"oto": {"house": ["oto_house_b", "oto_mill_house"], "kage": "oto_council_hall", "decor": ["oto_shelter_entrance", "oto_vent"]},
	"yu": {"house": ["yu_inn_a", "yu_inn_b"], "kage": "yu_leader_hall", "decor": ["yu_bath_stair", "yu_red_bridge"]},
	"shimo": {"house": ["shimo_house_a", "shimo_barn_long"], "kage": "shimo_snow_hall", "decor": ["shimo_well", "shimo_treaty_stone"]},
	"tani": {"house": ["tani_house_a", "tani_house_b"], "kage": "tani_kagero_stone", "decor": ["tani_cliff_stair"]},
	"nami": {"house": ["nami_house_a", "nami_house_b"], "kage": "nami_auction_shed", "decor": ["nami_lighthouse", "nami_slipway"]},
	"uzushio": {"house": ["uzushio_house_ruin_a", "uzushio_house_ruin_b"], "kage": "uzushio_mask_shrine", "decor": ["uzushio_watch_tower", "uzushio_cistern", "uzushio_arch"]},
	"tetsu": {"house": ["tetsu_house_a", "tetsu_house_b"], "kage": "tetsu_summit_hall", "decor": ["tetsu_watch_tower", "tetsu_guest_pavilion"]},
}
const PLAYER_HOME_KIT := "_player_home"   # küçük köylerde ayrı model gelirse (<köy>_player_home) kullanılır

## dükkân / iç mekân kapıları -> köyün kendi binası (<köy>_<ad>, ilk bulunan)
const ROOM_KIT := {
	"teahouse": ["teahouse", "food", "eatery"], "bbq": ["eatery", "food"], "inn": ["inn", "hotel"],
	"pharmacy": ["pharmacy", "shop", "shop_adobe"], "weapon_shop": ["weapon_shop", "shop", "shop_adobe"], "tailor": ["tailor", "shop"],
	"gamble": ["gamble"], "scrolls": ["library", "scrolls"], "secret_hq": ["police", "anbu"], "contract_hall": ["library"],
}
## oyunda bozuk görünen eski kit parçaları (yan yatmış kubbe + ayrık kapı, 2026-12-16 görüntü)
const SKIP := ["suna_house_dome_a", "suna_house_dome_b", "suna_house_dome_c", "suna_house_dome_d", "suna_house_dome_e"]
const PROP_WORDS := ["lamp", "bench", "planter", "signpost", "water_tank", "stall", "net_rack", "well", "vent"]

static var _cache := {}
static var _listed := {}


## köy klasöründeki modeller (Blender kiti büyüdükçe listeye kendiliğinden girer; dışa aktarılmış oyunda .import adları)
static func _files(vid: String) -> Array:
	if _listed.has(vid):
		return _listed[vid]
	var out: Array = []
	var d := DIR + vid + "/"
	if DirAccess.dir_exists_absolute(d):
		for f in DirAccess.get_files_at(d):
			var g := f.trim_suffix(".import").trim_suffix(".remap")
			if g.ends_with(".glb") and not out.has(g.get_basename()):
				out.append(g.get_basename())
	_listed[vid] = out
	return out


## kit + klasör: ev çeşitleri ve sokak eşyaları kendiliğinden eklenir
static func _kit(vid: String) -> Dictionary:
	var kit: Dictionary = (KIT[vid] as Dictionary).duplicate(true)
	var hl: Array = kit.get("house", [])
	var props: Array = []
	for nm in _files(vid):
		var rest := String(nm).substr(vid.length() + 1)
		if (rest.begins_with("house") or rest.begins_with("shanty")) and not hl.has(nm) and not SKIP.has(nm):
			hl.append(nm)
		for w in PROP_WORDS:
			if rest.begins_with(w) or rest.contains("_" + w):
				props.append(nm)
				break
	kit["house"] = hl
	kit["props"] = props
	return kit
static var _col := {}         # model adı -> [[şekil, yerel dönüşüm], ...]
static var _aabb := {}        # model adı -> yerel AABB (görünür)


static func enabled(vid: String) -> bool:
	return OS.get_environment("NO_VBL") == "" and KIT.has(vid)


static func _scene(nm: String) -> PackedScene:
	if _cache.has(nm):
		return _cache[nm]
	var vid := nm.get_slice("_", 0)
	var p := DIR + vid + "/" + nm + ".glb"
	if nm.begins_with("common:"):   # köyler arası ortak parça (taş fener, bank, kuyu...): world_bl/common
		p = "res://assets/world_bl/common/" + nm.substr(7) + ".glb"
	elif nm.contains(":"):   # başka takımdan model: "konoha:konoha_teahouse", "villages/suna:suna_shop_adobe"
		p = "res://assets/world_bl/" + nm.get_slice(":", 0) + "/" + nm.get_slice(":", 1) + ".glb"
	var ps: PackedScene = load(p) if ResourceLoader.exists(p) else null
	_cache[nm] = ps
	if ps == null:
		print("VBL model yok ", nm)
	return ps


static func has_model(nm: String) -> bool:
	return _scene(nm) != null


## modeli kur: glb içi çarpışma gövdeleri bir kez toplanır (şekil + yerel dönüşüm), görünür kopyada silinir
static func _inst(nm: String) -> Node3D:
	var ps := _scene(nm)
	if ps == null:
		return null
	var n: Node3D = ps.instantiate()
	var cos: Array = n.find_children("*", "CollisionObject3D", true, false)
	if not _col.has(nm):
		var out: Array = []
		for co in cos:
			for cs in (co as Node).find_children("*", "CollisionShape3D", true, false):
				if (cs as CollisionShape3D).shape != null:
					out.append([(cs as CollisionShape3D).shape, _rel(cs as Node3D, n)])
		if out.is_empty():
			# glb'de çarpışma yoksa görünür yüzlerden (bitki / kumaş / ip hariç)
			var f := PackedVector3Array()
			for mi in n.find_children("*", "MeshInstance3D", true, false):
				var nml := String(mi.name).to_lower()
				if nml.contains("leaf") or nml.contains("cloth") or nml.contains("rope") or nml.contains("plant") or nml.contains("grass") or nml.contains("flag"):
					continue
				var m: Mesh = (mi as MeshInstance3D).mesh
				if m == null:
					continue
				var xf := _rel(mi as Node3D, n)
				for fv in m.get_faces():
					f.append(xf * fv)
			if f.size() >= 3:
				var sh := ConcavePolygonShape3D.new()
				sh.set_faces(f)
				out.append([sh, Transform3D.IDENTITY])
		_col[nm] = out
	for co in cos:
		co.get_parent().remove_child(co)
		co.free()
	if not _aabb.has(nm):
		var bb := AABB()
		var first := true
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			if (mi as MeshInstance3D).mesh == null:
				continue
			var b: AABB = _rel(mi as Node3D, n) * (mi as MeshInstance3D).get_aabb()
			bb = b if first else bb.merge(b)
			first = false
		_aabb[nm] = bb
	vcol_fix(n)
	for ap in n.find_children("*", "AnimationPlayer", true, false):
		for an in ap.get_animation_list():
			if an.ends_with("_loop") or an.to_lower().contains("loop"):
				ap.get_animation(an).loop_mode = Animation.LOOP_LINEAR
				ap.play(an)
				break
	for mi in n.find_children("*", "GeometryInstance3D", true, false):
		(mi as GeometryInstance3D).visibility_range_end = 2000.0   # 2026-12-16 kullanıcı: binalar kayboluyor (900 idi)
	return n


## ölçü + çarpışma önbelleği (model bir kez açılır)
static func _prep(nm: String) -> void:
	if _aabb.has(nm):
		return
	var t := _inst(nm)
	if t != null:
		t.free()


static func _rel(n: Node3D, top: Node3D) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var c: Node = n
	while c != null and c != top:
		if c is Node3D:
			xf = (c as Node3D).transform * xf
		c = c.get_parent()
	return xf


## modeli yerleştir: (x, z) = binanın taban merkezi; yaw = ön yüzün (+z) dünya açısı. Çarpışma 64 m'lik parça gövdelerine
## (tek gövdede binlerce şekil Jolt'ta kurulamıyor: "Compound hierarchy is too deep"). batch: görüntü çoklu örneğe (MultiMesh,
## 128 m bölge başına model başına tek çizim) toplanır; sallanan parça animasyonu yalnız tek tek kurulan yapılarda.
static var _bodies := {}
static var _groups := {}
static var _merged := {}


static func _xf(nm: String, x: float, z: float, yaw: float, center: bool) -> Transform3D:
	var bb: AABB = _aabb.get(nm, AABB())
	var off := Vector3.ZERO
	if center:
		off = Vector3(bb.get_center().x, 0.0, bb.get_center().z)
	var b := Basis(Vector3.UP, yaw)
	var p := Vector3(x, 0.0, z) - b * off
	# zemine otur: taban köşelerinin en alçağı (yamaçta havada kalmasın; gömülen kısım temel gibi görünür)
	var lo := 1e9
	for q in [Vector3(bb.position.x, 0, bb.position.z), Vector3(bb.end.x, 0, bb.position.z), Vector3(bb.position.x, 0, bb.end.z), Vector3(bb.end.x, 0, bb.end.z), Vector3(bb.get_center().x, 0, bb.get_center().z)]:
		var w: Vector3 = p + b * q
		lo = minf(lo, Game.terrain_height(w.x, w.z))
	p.y = lo - 0.15
	return Transform3D(b, p)


static func _body_at(root: Node3D, p: Vector3) -> StaticBody3D:
	var k := Vector3i(floori(p.x / 64.0), 0, floori(p.z / 64.0))
	var key := "%d|%s" % [root.get_instance_id(), k]
	var b = _bodies.get(key)
	if b == null or not is_instance_valid(b):
		b = StaticBody3D.new()
		b.name = "KoyBL_carpisma"
		root.add_child(b)
		_bodies[key] = b
	return b


static func _collide(root: Node3D, nm: String, xf: Transform3D) -> void:
	var body := _body_at(root, xf.origin)
	for e in _col.get(nm, []):
		var cs := CollisionShape3D.new()
		cs.shape = e[0]
		body.add_child(cs)
		cs.global_transform = xf * (e[1] as Transform3D)


static func _place(root: Node3D, _body: StaticBody3D, nm: String, x: float, z: float, yaw: float, center := true, batch := false) -> Node3D:
	_prep(nm)
	if not has_model(nm):
		return null
	var xf := _xf(nm, x, z, yaw, center)
	_collide(root, nm, xf)
	if batch:
		var ck := Vector2i(floori(xf.origin.x / 128.0), floori(xf.origin.z / 128.0))
		var gk := "%s|%s" % [nm, ck]
		if not _groups.has(gk):
			_groups[gk] = [nm, []]
		(_groups[gk][1] as Array).append(xf)
		return root
	var n := _inst(nm)
	root.add_child(n)
	n.global_transform = xf
	return n


## toplanan çoklu örnekler sahneye: modelin her görünür parçası (MeshInstance) kendi çoklu örneği (köşe verisi okunmaz:
## bazı modellerin tamponu ekran kartından geri okunamıyor, birleştirme çöküyordu)
static func _parts(nm: String) -> Array:
	if _merged.has(nm):
		return _merged[nm]
	var out: Array = []
	var ps := _scene(nm)
	if ps != null:
		var n: Node3D = ps.instantiate()
		vcol_fix(n)
		for mi0 in n.find_children("*", "MeshInstance3D", true, false):
			var mi := mi0 as MeshInstance3D
			var nml := String(mi.name).to_lower()
			if mi.mesh == null or mi.skin != null or nml.ends_with("only") or nml.ends_with("-col") or nml.begins_with("col_") or nml.contains("_col_"):
				continue
			var ov: Array = []
			for si in mi.get_surface_override_material_count():
				ov.append(mi.get_surface_override_material(si))
			var mesh: Mesh = mi.mesh
			if ov.any(func(m): return m != null) and mesh is ArrayMesh:
				mesh = mesh.duplicate()
				for si in ov.size():
					if ov[si] != null:
						(mesh as ArrayMesh).surface_set_material(si, ov[si])
			out.append([mesh, _rel(mi, n), ov, mi.material_override])
		n.free()
	_merged[nm] = out
	return out


static func _flush(root: Node3D) -> int:
	var cnt := 0
	for gk in _groups:
		var nm: String = _groups[gk][0]
		var xfs: Array = _groups[gk][1]
		for part in _parts(nm):
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = part[0]
			mm.instance_count = xfs.size()
			for i in xfs.size():
				mm.set_instance_transform(i, (xfs[i] as Transform3D) * (part[1] as Transform3D))
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.visibility_range_end = 2000.0   # 700 idi: evler kayboluyordu
			if part[3] != null:
				mi.material_override = part[3]
			root.add_child(mi)
		cnt += xfs.size()
	_groups.clear()
	return cnt


static func _foot_r(nm: String) -> float:
	var bb: AABB = _aabb.get(nm, AABB(Vector3(-4, 0, -4), Vector3(8, 6, 8)))
	return Vector2(bb.size.x, bb.size.z).length() * 0.5


## eski görünüşü sil (su yüzeyleri, ışıklar, sesler, betikli düğümler kalır), yerine kit
static func reskin(node: Node3D, v: Dictionary) -> void:
	var vid := String(v["id"])
	if not enabled(vid) or not is_instance_valid(node):
		return
	var t0 := Time.get_ticks_msec()
	var kit: Dictionary = _kit(vid)
	var c := Vector2(float(v["x"]), -float(v["y"]))   # Godot xz
	var r := float(v.get("r", 250.0))
	# 1) eski ev kayıtları (yıkım ızgarası): yer + yön
	var homes: Array = []
	var WD = node.get_node_or_null("/root/WorldDamage")
	if WD != null:
		WD._drain()
		for k in WD.hgrid.keys():
			var keep: Array = []
			for rec in WD.hgrid[k]:
				var shp: Array = rec.get("shapes", [])
				var mine := false
				for sh in shp:
					if is_instance_valid(sh) and node.is_ancestor_of(sh):
						mine = true
						break
				if mine:
					homes.append(rec)
				else:
					keep.append(rec)
			WD.hgrid[k] = keep
	# 2) önemli kapılar
	var doors: Array = []
	for it in Interact.items:
		if String(it.get("kind", "")) != "enter":
			continue
		var p: Vector3 = it["pos"]
		if Vector2(p.x, p.z).distance_to(c) > r * 1.6 + 80.0:
			continue
		doors.append(it)
	# 3) eski görünüş + çarpışma silinir (su, ışık, ses, parçacık, betikli düğüm kalır): köy düğümü + köyün hikâye yapıları
	# (akademi / hastane / ANBU / antrenman / kule / stadyum yerleşkeleri, BuildVillageStory: köy düğümünün dışında)
	var removed := 0
	var olds: Array = node.find_children("*", "", true, false)
	var sites_root: Node = node.get_parent().get_parent() if node.get_parent() != null else null
	var dbg: Array = []
	if sites_root != null:
		for top in sites_root.get_children():
			var tn := String(top.name)
			if tn.begins_with("Story_%s_" % vid) or tn == "Bounty_" + vid:
				olds.append_array(top.find_children("*", "", true, false))
				dbg.append(tn)
			elif top is Node3D and top != node.get_parent() and Vector2((top as Node3D).global_position.x, (top as Node3D).global_position.z).distance_to(c) < r * 1.3:
				dbg.append("?" + tn)
	print("VBL %s eski yapı kökleri: %s" % [vid, dbg])
	for n in olds:
		if not is_instance_valid(n):
			continue
		var kill := false
		if n is MeshInstance3D or n is MultiMeshInstance3D or n is CSGShape3D:
			kill = not _is_water(n)
		elif n is CollisionObject3D and not (n is Area3D):
			kill = true
		if kill:
			n.get_parent().remove_child(n)
			n.queue_free()
			removed += 1
	# yeni Sunagakure (suna_bl.gd, plan/blender/suna2)
	if vid == "suna":
		var SB = load("res://scripts/world/suna_bl.gd")
		if SB.var_mi():
			await load("res://scripts/world/suna_yerlesim.gd").new().build(node, v, doors)   # kareler boyunca: oyun donmaz
			print("VBL suna: eski %d düğüm silindi, yeni Suna %d ms" % [removed, Time.get_ticks_msec() - t0])
			return
	# planlı yeni köyler (koy_plan_bl.gd): Kirigakure...
	var KP = load("res://scripts/world/koy_plan_bl.gd")
	if KP.var_mi_koy(vid):
		await KP.new().kur(vid).build(node, v, doors)
		print("VBL %s: eski %d düğüm silindi, planlı köy %d ms" % [vid, removed, Time.get_ticks_msec() - t0])
		return
	# yeni Kumo: plan + Blender kaya iğneleri (kumo_bl.gd); genel kit kaplaması yerine
	if vid == "kumo" and Game.kumo_bl != null:
		await Game.kumo_bl.build(node)
		print("VBL kumo: eski %d düğüm silindi, yeni Kumo %d ms" % [removed, Time.get_ticks_msec() - t0])
		return
	# 4) kit
	var root := Node3D.new()
	root.name = "KoyBL"
	node.add_child(root)
	var body: StaticBody3D = null   # çarpışma parça gövdelerinde (_body_at)
	var taken: Array = []   # [xz, yarıçap]
	var big := 0
	for it in doors:
		var room := String(it.get("room", ""))
		var nm := ""
		if room in ["kage", "hokage"] or room.ends_with("kage") or room == "leader":
			nm = String(kit.get("kage", ""))
		elif room == "academy":
			nm = String(kit.get("academy", ""))
		elif room == "hospital":
			nm = String(kit.get("hospital", ""))
		elif room == "home_player":
			nm = vid + PLAYER_HOME_KIT if has_model(vid + PLAYER_HOME_KIT) else String(kit.get("home_player", ""))
		elif ROOM_KIT.has(room):
			for cand in ROOM_KIT[room]:
				if has_model(vid + "_" + cand):
					nm = vid + "_" + cand
					break
		if nm == "" or not has_model(nm):
			# köyün o işe ait modeli yok: eski bina silindiği için kapı boşta kalmasın -> köyün kendi dükkân / han / yemekçi / evi
			nm = ""
			for cand in ["shop", "food", "eatery", "inn", "shop_adobe"]:
				if has_model(vid + "_" + cand):
					nm = vid + "_" + cand
					break
			if nm == "":
				for hn in kit.get("house", []):
					if has_model(String(hn)):
						nm = String(hn)
						break
			if nm == "":
				continue
		var p: Vector3 = it["pos"]
		var out := Vector2(p.x, p.z) - c
		if it.has("out") and it["out"] is Vector3:
			out = Vector2((it["out"] as Vector3).x - p.x, (it["out"] as Vector3).z - p.z)
		if out.length() < 0.1:
			out = Vector2(0, 1)
		out = out.normalized()
		var yaw := atan2(out.x, out.y)   # modelin +z'si kapı yönüne
		_prep(nm)   # AABB / çarpışma önbelleği
		var bb: AABB = _aabb[nm]
		# kapı binanın önünde: modelin ön yüzü (bb.end.z) kapıdan 1.5 m geride
		var b := Basis(Vector3.UP, yaw)
		var front := bb.end.z + 1.5
		var q := Vector3(p.x, 0, p.z) - b * Vector3(bb.get_center().x, 0, front)
		_place(root, body, nm, q.x, q.z, yaw, false)
		var cc: Vector3 = q + b * Vector3(bb.get_center().x, 0, bb.get_center().z)
		taken.append([Vector2(cc.x, cc.z), _foot_r(nm) + 2.0])
		big += 1
	# evler + sokaklar + sokak eşyası + çevre: gerçek köy planıyla (village_plan.gd); eski ev kayıtları yalnız silinmek için okunur
	var nh := 0
	var nd := 0
	if OS.get_environment("NEW_VPLAN") != "":   # 2026-12-16 kullanıcı: ızgara plan beğenilmedi ("eskisi bile daha iyiydi") -> kapalı
		var plan = load("res://scripts/world/village_plan.gd").new()
		var ps: Dictionary = plan.run(load("res://scripts/world/villages_bl.gd"), root, vid, c, r, kit, taken)
		nh = int(ps.get("ev", 0))
		for k in ps:
			if k != "ev":
				nd += int(ps[k])
		print("VBL %s plan: r %.0f, %d kapı, %d sokak, %s" % [vid, r, plan.gates.size(), plan.streets.size(), ps])
	else:
		var res := _old_layout(root, vid, c, r, kit, homes, taken)
		nh = res[0]
		nd = res[1]
	var nmm := _flush(root)
	print("VBL %s çoklu örnek: %d" % [vid, nmm])
	print("VBL %s: eski %d düğüm silindi, %d önemli yapı, %d ev (%d kayıt), %d dekor, %d ms" % [vid, removed, big, nh, homes.size(), nd, Time.get_ticks_msec() - t0])


## önceki yerleşim (evler eski ev kayıtlarında, dekor / sokak eşyası yol çevresinde) — kullanıcı yeni ızgara planı yerine bunu tercih etti
static func _old_layout(root: Node3D, vid: String, c: Vector2, r: float, kit: Dictionary, homes: Array, taken: Array) -> Array:
	var body: StaticBody3D = null
	var hl: Array = kit.get("house", [])
	var nh := 0
	for rec in homes:
		var p2: Vector3 = rec["pos"]
		var hv := absi(hash(Vector2i(roundi(p2.x), roundi(p2.z))))
		var nm2: String = hl[hv % hl.size()]
		if not has_model(nm2):
			continue
		_prep(nm2)
		var fr := _foot_r(nm2)
		var bad := false
		for t in taken:
			if Vector2(p2.x, p2.z).distance_to(t[0]) < fr + float(t[1]):
				bad = true
				break
		if bad:
			continue
		var bas: Basis = rec["basis"]
		var fz: Vector3 = bas.orthonormalized() * Vector3(0, 0, -1)
		var yaw2 := atan2(fz.x, fz.z)
		var hn := _place(root, body, nm2, p2.x, p2.z, yaw2, true, true)
		if hn == null:
			continue
		taken.append([Vector2(p2.x, p2.z), fr * 0.8])
		nh += 1
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(vid + "_vbl")
	var ring: Array = kit.get("ring", [])
	var nd := 0
	if not ring.is_empty():
		var cnt := int(clampf(r / 22.0, 8.0, 40.0))
		for i in cnt:
			var a := TAU * (i + rng.randf_range(-0.3, 0.3)) / cnt
			var d := r * rng.randf_range(0.95, 1.12)
			var pr := c + Vector2(sin(a), cos(a)) * d
			if _near_road(pr, 14.0):
				continue
			if _place(root, body, ring[i % ring.size()], pr.x, pr.y, a + PI, true, true) != null:
				nd += 1
	var dec: Array = kit.get("decor", []) + kit.get("shop", [])
	if not dec.is_empty():
		var tries := 0
		var want := int(clampf(r / 40.0, 4.0, 14.0))
		var got := 0
		while got < want and tries < want * 12:
			tries += 1
			var a2 := rng.randf() * TAU
			var pr2 := c + Vector2(sin(a2), cos(a2)) * r * sqrt(rng.randf_range(0.04, 0.7))
			var nm3: String = dec[rng.randi() % dec.size()]
			if not has_model(nm3):
				continue
			_prep(nm3)
			var fr3 := _foot_r(nm3)
			var bad3 := _near_road(pr2, fr3 + 3.0)
			for t in taken:
				if pr2.distance_to(t[0]) < fr3 + float(t[1]):
					bad3 = true
					break
			if bad3:
				continue
			if _place(root, body, nm3, pr2.x, pr2.y, rng.randf() * TAU, true) != null:
				taken.append([pr2, fr3])
				got += 1
				nd += 1
	var props: Array = kit.get("props", [])
	if not props.is_empty():
		var want2 := int(clampf(r / 6.0, 20.0, 120.0))
		var got2 := 0
		var tries2 := 0
		while got2 < want2 and tries2 < want2 * 10:
			tries2 += 1
			var a3 := rng.randf() * TAU
			var pr3 := c + Vector2(sin(a3), cos(a3)) * r * sqrt(rng.randf_range(0.02, 0.85))
			var rd := Game.road_dist(pr3.x, pr3.y)
			if rd < 3.0 or rd > 7.0:
				continue
			var nm4: String = props[rng.randi() % props.size()]
			if not has_model(nm4):
				continue
			_prep(nm4)
			var fr4 := _foot_r(nm4)
			var bad4 := false
			for t in taken:
				if pr3.distance_to(t[0]) < fr4 + float(t[1]):
					bad4 = true
					break
			if bad4:
				continue
			if _place(root, body, nm4, pr3.x, pr3.y, rng.randf() * TAU, true, true) != null:
				taken.append([pr3, fr4])
				got2 += 1
				nd += 1
	return [nh, nd]


static func _is_water(n: Node) -> bool:
	var nm := String(n.name).to_lower()
	if nm.contains("water") or nm.contains("su_") or nm.contains("lake") or nm.contains("sea"):
		return true
	if n is GeometryInstance3D:
		var m: Material = (n as GeometryInstance3D).material_override
		if m == null and n is MeshInstance3D and (n as MeshInstance3D).mesh != null and (n as MeshInstance3D).mesh.get_surface_count() > 0:
			m = (n as MeshInstance3D).mesh.surface_get_material(0)
		if m is ShaderMaterial and (m as ShaderMaterial).shader != null and (m as ShaderMaterial).shader.resource_path.to_lower().contains("water"):
			return true
	return false


static func _near_road(p: Vector2, d: float) -> bool:
	return Game.road_dist(p.x, p.y) < d


## uzak siluet: köy akışla kurulmadan önce (uzaktan) görünen Kage binası + çevre parçaları; köy kurulunca (yakında) gizli
static func far(parent: Node3D, v: Dictionary) -> void:
	var vid := String(v["id"])
	if vid == "kumo" and Game.kumo_bl != null:
		_far_kumo(parent)
		return
	if vid == "suna" and load("res://scripts/world/suna_bl.gd").var_mi():
		load("res://scripts/world/suna_bl.gd").uzak(parent, v)
		return
	if load("res://scripts/world/koy_plan_bl.gd").var_mi_koy(vid):
		load("res://scripts/world/koy_plan_bl.gd").uzak_koy(parent, v)
		return
	var kit: Dictionary = KIT[vid]
	var c := Vector2(float(v["x"]), -float(v["y"]))
	var r := float(v.get("r", 250.0))
	var root := Node3D.new()
	root.name = "SiluetBL_" + vid
	parent.add_child(root)
	var near := 1960.0   # köy parçaları 2000 m'de söner (_inst): siluet ondan önce açılır
	var parts: Array = []
	if has_model(String(kit.get("kage", ""))):
		parts.append([String(kit["kage"]), c, 0.0])
	var ring: Array = kit.get("ring", [])
	if not ring.is_empty():
		for i in 10:
			var a := TAU * i / 10.0
			parts.append([ring[i % ring.size()], c + Vector2(sin(a), cos(a)) * r, a + PI])
	var hl: Array = kit.get("house", [])
	for i in 8:
		var a2 := TAU * (i + 0.5) / 8.0
		parts.append([hl[i % hl.size()], c + Vector2(sin(a2), cos(a2)) * r * 0.5, a2])
	for e in parts:
		var n := _inst(e[0])
		if n == null:
			continue
		var bb: AABB = _aabb.get(e[0], AABB())
		root.add_child(n)
		var b := Basis(Vector3.UP, e[2])
		var p: Vector2 = e[1]
		var y := Game.terrain_height(p.x, p.y) - 0.3
		n.global_transform = Transform3D(b, Vector3(p.x, y, p.y) - b * Vector3(bb.get_center().x, 0, bb.get_center().z))
		for gi in n.find_children("*", "GeometryInstance3D", true, false):
			(gi as GeometryInstance3D).visibility_range_begin = near
			(gi as GeometryInstance3D).visibility_range_end = 11000.0   # pus burada %1 geçirir; 20-30 km öteden görünmeden çiziliyordu
			(gi as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## yeni Kumo uzaktan: kaya iğneleri ve kayalar (köy akışla kurulunca, 4.4 km içinde söner; çarpışma yok)
static func _far_kumo(parent: Node3D) -> void:
	var root := Node3D.new()
	root.name = "SiluetBL_kumo"
	parent.add_child(root)
	for part in ["core", "homes", "rocks"]:
		var p := "res://assets/world_bl/villages/kumo/kumo_town_%s.glb" % part
		if not ResourceLoader.exists(p):
			continue
		var n: Node3D = (load(p) as PackedScene).instantiate()
		for co in n.find_children("*", "CollisionObject3D", true, false):
			co.get_parent().remove_child(co)
			co.free()
		root.add_child(n)
		n.global_position = Game.kumo_bl.O
		vcol_fix(n)
		for gi in n.find_children("*", "GeometryInstance3D", true, false):
			(gi as GeometryInstance3D).visibility_range_begin = 4400.0
			(gi as GeometryInstance3D).visibility_range_end = 11000.0   # pus burada %1 geçirir; 20-30 km öteden görünmeden çiziliyordu
			(gi as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


## glTF köşe rengi + çift yüzlü kart düzeltmesi (iç mekân / Akatsuki modelleri de kullanır). Paylaşılan malzeme değiştirilmez:
## köşe rengi olan yüzeye kopya malzeme (yüzey üstü) — renksiz örgüde açılan köşe rengi çizim hattını bozuyordu
static var _vc_mats := {}


static func vcol_fix(n: Node) -> void:
	for mi0 in n.find_children("*", "MeshInstance3D", true, false):
		var m3 := mi0 as MeshInstance3D
		if m3.mesh == null:
			continue
		for si in m3.mesh.get_surface_count():
			var mat := m3.get_surface_override_material(si)
			if mat == null:
				mat = m3.mesh.surface_get_material(si)
			if not mat is StandardMaterial3D:
				continue
			var sm := mat as StandardMaterial3D
			var col: bool = (m3.mesh.surface_get_format(si) & Mesh.ARRAY_FORMAT_COLOR) != 0
			var scis: bool = sm.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR and sm.cull_mode != BaseMaterial3D.CULL_DISABLED
			if (not col or sm.vertex_color_use_as_albedo) and not scis:
				continue
			var k := "%d|%s" % [sm.get_instance_id(), col]
			if not _vc_mats.has(k):
				var d := sm.duplicate() as StandardMaterial3D
				if col:
					d.vertex_color_use_as_albedo = true
				if scis:
					d.cull_mode = BaseMaterial3D.CULL_DISABLED
				_vc_mats[k] = d
			m3.set_surface_override_material(si, _vc_mats[k])
