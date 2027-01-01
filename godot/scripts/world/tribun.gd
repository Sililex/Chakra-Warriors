extends Node3D
## Tribün kalabalığı (kullanıcı 2026-12-24: "sınavlarda, turnuvalarda arenayı doldur, kimse yok garip görünüyor").
## Şehir kalabalığının köylü modelleri ve gölgelendiricisi (Kalabalik), kişi başına düğüm / iskelet / çarpışma yok: tip başına bir MultiMesh.
## Oturma yeri sabit ölçüden değil arenanın kendi basamaklarından: yukarıdan inen ışın düz bir basamağa değiyorsa oraya oturulur.
const KB := preload("res://scripts/world/kalabalik.gd")
const DOLU := 0.72          # bulunan yerlerin ne kadarı dolu
const EN_COK := 1400
const ARA := 0.95           # yan yana iki kişi arası (m)
const KARE_ISIN := 700      # kare başına ışın: arena kurulurken takılma olmasın

var merkez := Vector3.ZERO
var vid := ""
var saat := 0.0
var _mat: Array = []
var kisi := 0               # oturan sayısı (test)


## r0..r1: sahanın kenarından dış duvara. y: saha zemini
static func kur(ust: Node, c: Vector3, r0: float, r1: float, koy: String) -> Node3D:
	var t: Node3D = load("res://scripts/world/tribun.gd").new()
	t.top_level = true
	t.merkez = c
	t.vid = koy
	ust.add_child(t)
	t.global_position = c
	t._doldur(r0, r1)
	return t


## Ayakta seyirci (şenlik, müsabaka): yer = [[dünya noktası, bakış yönü], ...]; yakından bakıldığı için ayrıntılı model
static func ayakta(ust: Node, c: Vector3, koy: String, yerler: Array, hal: Array = ["", "", "konus"]) -> Node3D:
	var t: Node3D = load("res://scripts/world/tribun.gd").new()
	t.top_level = true
	t.merkez = c
	t.vid = koy
	ust.add_child(t)
	t.global_position = c
	t._ciz(yerler, "_a", hal)
	return t


func _doldur(r0: float, r1: float) -> void:
	await get_tree().physics_frame
	var uz := get_world_3d().direct_space_state
	var yer: Array = []
	var n := 0
	var r := r0
	while r < r1:
		var adet := int(TAU * r / ARA)
		var kay := randf() * TAU
		for i in adet:
			n += 1
			if n % KARE_ISIN == 0:
				await get_tree().physics_frame
				uz = get_world_3d().direct_space_state
			var a := kay + TAU * i / adet
			var yon := Vector3(sin(a), 0, cos(a))
			var p := merkez + yon * r
			# yukarıdan aşağı bütün katlar; en alttaki uygun kat alınır (çatının üstüne değil altındaki sıraya oturulur)
			var kat: Array = []
			var ust := 45.0
			for k in 5:
				var isin := PhysicsRayQueryParameters3D.create(p + Vector3.UP * ust, p + Vector3.UP * 2.5, 1)
				isin.hit_back_faces = false
				var o := uz.intersect_ray(isin)
				if o.is_empty():
					break
				kat.push_front(o)
				ust = float(o["position"].y) - merkez.y - 0.3
				if ust <= 2.6:
					break
			var q := Vector3.INF
			for o in kat:
				if float(o["position"].y) - float(kat[0]["position"].y) > 2.0:
					break   # altı boşluk: çatı
				if _uygun(uz, o, yon):
					q = o["position"]
					break
			if q == Vector3.INF:
				continue
			yer.append([q, -yon])
		r += 0.7
	yer.shuffle()
	yer.resize(mini(int(yer.size() * DOLU), EN_COK))
	# aynı basamakta iki halka üst üste düşmesin
	var dolu := {}
	var son: Array = []
	for y in yer:
		var h := Vector3i(((y[0] as Vector3) / 0.8).round())
		if not dolu.has(h):
			dolu[h] = true
			son.append(y)
	_ciz(son)


## Oturulacak basamak mı: düz, önü alçak, arkası yüksek, üstünde baş payı var, sahayı görüyor
func _uygun(uz: PhysicsDirectSpaceState3D, o: Dictionary, yon: Vector3) -> bool:
	if (o["normal"] as Vector3).y < 0.96 or not (o["collider"] is StaticBody3D):
		return false
	var q: Vector3 = o["position"]
	var on := uz.intersect_ray(PhysicsRayQueryParameters3D.create(q - yon * 1.6 + Vector3.UP * 0.6, q - yon * 1.6 - Vector3.UP * 2.6, 1))
	if on.is_empty() or float(on["position"].y) > q.y - 0.25 or float(on["position"].y) < q.y - 1.9:   # daha derini duvar tepesi
		return false
	if uz.intersect_ray(PhysicsRayQueryParameters3D.create(q + yon * 1.6 + Vector3.UP * 2.2, q + yon * 1.6 - Vector3.UP * 0.3, 1)).is_empty():
		return false
	if not uz.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 0.1, q + Vector3.UP * 1.7, 1)).is_empty():
		return false
	return uz.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 1.3, merkez + Vector3.UP * 1.5, 1)).is_empty()


func _process(dt: float) -> void:
	saat = fmod(saat + dt, 3600.0)
	for m in _mat:
		m.set_shader_parameter("saat", saat)


func _ciz(yer: Array, model := "_b", hal: Array = ["otur"]) -> void:
	var sh: Shader = load("res://shaders/kalabalik.gdshader")
	var dok: Texture2D = load(KB.YOL + "yuz.png")
	var ek: Dictionary = KB.eklemler(vid)
	var pay: Array = []
	for ad in KB.TIPLER:
		pay.append([])
	var top := 0
	for v in KB.TIPLER.values():
		top += int(v)
	for y in yer:
		var z := randi() % top
		var t := 0
		for v in KB.TIPLER.values():
			z -= int(v)
			if z < 0:
				break
			t += 1
		pay[t].append(y)
	var t2 := 0
	for ad in KB.TIPLER:
		var L: Array = pay[t2]
		t2 += 1
		if L.is_empty():
			continue
		var sahne: Node = (load(KB.dosya(vid, ad)) as PackedScene).instantiate()
		var mes: Mesh = null
		for n in sahne.find_children("*", "MeshInstance3D", true, false):
			if String(n.name).ends_with(model):
				mes = n.mesh
		sahne.free()
		var m := ShaderMaterial.new()
		m.shader = sh
		_mat.append(m)
		m.set_shader_parameter("yuz", dok)
		var e := PackedVector3Array()
		for k in ["kalca", "boyun", "omuz_l", "dirsek_l", "omuz_r", "dirsek_r", "bacak_l", "diz_l", "bacak_r", "diz_r"]:
			var q: Array = ek[ad][k]
			e.append(Vector3(q[0], q[1], q[2]))
		m.set_shader_parameter("eklem", e)
		m.set_shader_parameter("adim", 1.0)
		m.set_shader_parameter("uzak", 260.0)
		for r in KB.renkleri(vid):
			var o := PackedColorArray()
			for h in r[1]:
				o.append(Color(h))
			m.set_shader_parameter(r[0], o)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = mes
		mm.instance_count = L.size()
		for i in L.size():
			var y: Vector3 = L[i][1]
			var b := Basis(Vector3(y.z, 0, -y.x), Vector3.UP, y) * Basis.from_scale(Vector3.ONE * randf_range(0.95, 1.05))
			mm.set_instance_transform(i, Transform3D(b, (L[i][0] as Vector3) - merkez))
			mm.set_instance_custom_data(i, Color(float({"otur": KB.IS_HAR["otur"], "sat": KB.IS_HAR["sat"], "konus": KB.KONUSUR}.get(hal.pick_random(), KB.DURUR) + KB.KOD * (randi() % 50)), randf() * 16.0, 0.0, randf()))
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		kisi += L.size()
	print("TRIBUN ", vid, " oturan ", kisi)
