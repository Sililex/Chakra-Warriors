extends RefCounted
## Uzaktaki kişinin çizim yükü (2026-12-23 ölçüm: Konoha'da çevredeki 115 kişinin saçı, yüzü, kıyafeti gölgenin dört katmanında ayrı ayrı
## çiziliyordu = 8,7 milyon üçgen, 1400 çizim). GOLGE_UZ'dan uzaktaki kişinin gölgesini kendi kemiklerine bağlı sade beden düşürür;
## YUZ_UZ'dan uzakta (kafa ~6 piksel) yüzün göz / kaş / kirpik katmanları çizilmez, yalnız ten kalır. Oyuncu ve dev biçimler hep tam.
const GOLGE_UZ := 17.0
const PAY := 2.5
const YUZ_UZ := 40.0
const KAPALI := 100000.0
const MeshArr := preload("res://scripts/core/mesh_arr.gd")
const Kademe := preload("res://scripts/actors/kisi_kademe.gd")
static var _beden := {}   # dinlenme ölçüsü -> [ağ, deri]
static var _ten := {}     # yüz ağı -> [yalnız ten yüzeyi, yüzey sırası]


## [kemik, bitiş kemiği ("" = uzunluk kadar yukarı), başlangıç yarıçapı, bitiş yarıçapı, uzunluk]
const PARCA := [["Hips", "UpperChest", 0.15, 0.17, 0.0], ["UpperChest", "Neck", 0.18, 0.07, 0.0], ["Neck", "Head", 0.06, 0.07, 0.0], ["Head", "", 0.11, 0.12, 0.22],
	["LeftUpperArm", "LeftLowerArm", 0.062, 0.052, 0.0], ["LeftLowerArm", "LeftHand", 0.054, 0.042, 0.0],
	["RightUpperArm", "RightLowerArm", 0.062, 0.052, 0.0], ["RightLowerArm", "RightHand", 0.054, 0.042, 0.0],
	["LeftUpperLeg", "LeftLowerLeg", 0.095, 0.072, 0.0], ["LeftLowerLeg", "LeftFoot", 0.072, 0.052, 0.0],
	["RightUpperLeg", "RightLowerLeg", 0.095, 0.072, 0.0], ["RightLowerLeg", "RightFoot", 0.072, 0.052, 0.0],
	["LeftFoot", "LeftToes", 0.05, 0.04, 0.0], ["RightFoot", "RightToes", 0.05, 0.04, 0.0]]


static func _beden_kur(sk: Skeleton3D) -> Array:
	var bas := sk.find_bone("Head")
	if bas < 0 or sk.find_bone("Hips") < 0:
		return []
	var boy := sk.get_bone_global_rest(bas).origin.y
	var key := ""
	for p in PARCA:
		var bi := sk.find_bone(p[0])
		key += str(sk.get_bone_global_rest(bi).origin.snapped(Vector3.ONE * 0.01)) if bi >= 0 else "-"
	if _beden.has(key):
		return _beden[key]
	var k := clampf(boy / 1.45, 0.4, 1.6)
	var vs := PackedVector3Array()
	var ns := PackedVector3Array()
	var bs := PackedInt32Array()
	var ws := PackedFloat32Array()
	var ix := PackedInt32Array()
	var skin := Skin.new()
	for p in PARCA:
		var bi := sk.find_bone(p[0])
		if bi < 0:
			continue
		var a := sk.get_bone_global_rest(bi).origin
		var b := a + Vector3.UP * float(p[4]) * k
		if p[1] != "":
			var be := sk.find_bone(p[1])
			if be < 0:
				continue
			b = sk.get_bone_global_rest(be).origin
		var y := b - a
		if y.length() < 0.005:
			continue
		var bag := skin.get_bind_count()
		skin.add_named_bind(p[0], sk.get_bone_global_rest(bi).affine_inverse())
		var ek := y.normalized()
		var yan := ek.cross(Vector3.FORWARD if absf(ek.z) < 0.8 else Vector3.UP).normalized()
		var on := yan.cross(ek).normalized()
		# iki uç kubbeli boru: uç noktası, halka, halka, uç noktası
		var r0: float = float(p[2]) * k
		var r1: float = float(p[3]) * k
		var o := vs.size()
		for h in [[a - ek * r0 * 0.7, 0.0], [a, r0], [b, r1], [b + ek * r1 * 0.7, 0.0]]:
			for q in 8:
				var yn := yan * cos(TAU * q / 8.0) + on * sin(TAU * q / 8.0)
				vs.append((h[0] as Vector3) + yn * float(h[1]))
				ns.append(yn)
				bs.append_array([bag, 0, 0, 0])
				ws.append_array([1.0, 0.0, 0.0, 0.0])
		for h in 3:
			for q in 8:
				var c0 := o + h * 8 + q
				var c1 := o + h * 8 + (q + 1) % 8
				ix.append_array([c0, c1, c0 + 8, c1, c1 + 8, c0 + 8])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vs
	arr[Mesh.ARRAY_NORMAL] = ns
	arr[Mesh.ARRAY_BONES] = bs
	arr[Mesh.ARRAY_WEIGHTS] = ws
	arr[Mesh.ARRAY_INDEX] = ix
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var m := StandardMaterial3D.new()
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	am.surface_set_material(0, m)
	_beden[key] = [am, skin]
	return _beden[key]


## yüz ağının en büyük yüzeyi = ten
static func _ten_kur(yuz: MeshInstance3D) -> Array:
	var ag := yuz.mesh as ArrayMesh
	if ag == null or ag.get_surface_count() < 2:
		return []
	var id := ag.get_instance_id()
	if _ten.has(id) and is_instance_valid(_ten[id][2].get_ref()):
		return _ten[id]
	var en := 0
	var sira := 0
	for si in ag.get_surface_count():
		var u := maxi(ag.surface_get_array_index_len(si), ag.surface_get_array_len(si))
		if u > en:
			en = u
			sira = si
	var a: Array = (MeshArr.get_arrays(ag, sira) as Array).duplicate()
	if a.is_empty() or a[Mesh.ARRAY_VERTEX] == null:
		return []
	var f: int = ag.surface_get_format(sira)
	var bayrak := 0
	for c in 4:
		if f & (Mesh.ARRAY_FORMAT_CUSTOM0 << c):
			var kay: int = Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT + c * Mesh.ARRAY_FORMAT_CUSTOM_BITS
			bayrak |= ((f >> kay) & Mesh.ARRAY_FORMAT_CUSTOM_MASK) << kay
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, bayrak)
	if am.get_surface_count() == 0:
		return []
	MeshArr.ilistir(am, 0, a, true)
	_ten[id] = [am, sira, weakref(ag)]
	return _ten[id]


## model kurulunca / üstü değişince ana iş parçacığında: vekil gölge bedeni + uzak yüz
static func kur(cm) -> void:
	var sk: Skeleton3D = cm.skel
	if sk == null or OS.get_environment("UZAK_KISI") == "0":
		return
	var d: Dictionary = cm._uk
	if not is_instance_valid(d.get("vekil")):
		var b := _beden_kur(sk)
		if b.is_empty():
			return
		var g := MeshInstance3D.new()
		g.name = "GolgeBeden"
		g.mesh = b[0]
		g.skin = b[1]
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		g.visibility_range_begin = KAPALI   # görünürlük anahtarı: model iş parçacığında işlerken "visible" yazılamıyor
		sk.add_child(g)
		g.skeleton = NodePath("..")
		d["vekil"] = g
	if not is_instance_valid(d.get("gor")):   # ekranda mı (kameranın arkası ve bina arkası = değil): character_model._process sorar
		var vn := VisibleOnScreenNotifier3D.new()
		vn.name = "EkrandaMi"
		vn.aabb = AABB(Vector3(-1.1, -0.4, -1.1), Vector3(2.2, 3.0, 2.2))
		cm.add_child(vn)
		d["gor"] = vn
	var y: MeshInstance3D = cm.face_mi
	if y != null and is_instance_valid(y) and y.is_inside_tree() and d.get("yuz_ag") != y.mesh:
		if is_instance_valid(d.get("yuz")):
			d["yuz"].queue_free()
		d["yuz"] = null
		d["yuz_ag"] = y.mesh
		var t := _ten_kur(y)
		if not t.is_empty():
			var u := MeshInstance3D.new()
			u.name = "UzakYuz"
			u.mesh = t[0]
			u.transform = y.transform
			u.visibility_range_begin = YUZ_UZ
			u.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			y.get_parent().add_child(u)
			y.visibility_range_end = YUZ_UZ
			d["yuz"] = u
			d["ten"] = t[1]
	d["uzak"] = false
	d["kapali"] = []
	for n in cm.find_children("*", "MeshInstance3D", true, false):
		# yüz ve başa yakın katmanlı ağlar hariç: ten sadeleşince göz / kaş / kirpik katmanlarının önüne geçiyor (gözsüz yüz)
		if (n as MeshInstance3D).mesh != null and n != cm.face_mi and String(n.name) != "VFace":
			Kademe.iste((n as MeshInstance3D).mesh, Kademe.SAC if String(n.name) in ["VHair", "HairDangle"] else Kademe.KATMAN)


static func gorunmuyor(cm) -> bool:
	var g = cm._uk.get("gor")
	return g != null and is_instance_valid(g) and g.is_inside_tree() and not g.is_on_screen()


static func _adim_ana(id: int, uz2: float) -> void:
	var cm = instance_from_id(id)
	if is_instance_valid(cm):
		adim(cm, uz2)


## kameraya uzaklık değiştikçe (8 karede bir, modelin kendi işleminden)
static func adim(cm, uz2: float) -> void:
	var d: Dictionary = cm._uk
	if d.is_empty() or not is_instance_valid(d["vekil"]):
		return
	var uzak: bool = d["uzak"]
	var s := GOLGE_UZ + (-PAY if uzak else PAY)
	if (uz2 > s * s) == uzak:
		return
	if OS.get_thread_caller_id() != OS.get_main_thread_id():   # model yan çekirdekte: alt parçaları gezmek (yüz denetçisi ana çekirdekte) ana sıranın işi
		Game.call_deferred_thread_group("run_main", _adim_ana.bind(cm.get_instance_id(), uz2))
		return
	d["uzak"] = not uzak
	if not uzak:
		var l: Array = []
		for n in cm.find_children("*", "MeshInstance3D", true, false):
			var mi := n as MeshInstance3D
			if mi.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON and (mi.skin != null or String(mi.name) in ["VFace", "VHair", "HairDangle", "Cloth", "Body"]):
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				l.append(mi)
		d["kapali"] = l
		var u = d.get("yuz")
		if is_instance_valid(u) and is_instance_valid(cm.face_mi):   # kişinin o anki ten rengi / boyası
			u.material_override = cm.face_mi.get_active_material(int(d["ten"]))
			u.visibility_range_begin = YUZ_UZ if cm.face_mi.visible else KAPALI
	else:
		for mi in d["kapali"]:
			if is_instance_valid(mi):
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		d["kapali"] = []
	d["vekil"].visibility_range_begin = KAPALI if uzak else 0.0
