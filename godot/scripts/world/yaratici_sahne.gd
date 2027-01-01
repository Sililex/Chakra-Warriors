extends Node3D
## Karakter yaratma ekranının arka planı: seçilen köyün kendi evleri, tezgâhları, fenerleri, bayrakları ve yürüyen insanlarıyla kısa bir sokak.
## Interiors._creator_room kurar (gökteki oda yerine). Modeller arka planda yüklenir, kare kare yerleşir: ekran donmaz.
## Karakter bu düğümün sıfırında durur, kamera +z'den bakar; sokak panelin sağında kalan boşluğa doğru uzanır.
const EV := "res://assets/world_bl/%s2/%s.glb"
const SK := "res://assets/world_bl/sokak/%s/sk_%s_%s.glb"
const DOKU := "res://assets/world_bl/_doku/o_ground_%s.png"
const EGIM := 0.19          # sokağın sağa dönüklüğü (rad): kaçış noktası ekranın sağ üçte birine düşer
const YARI := 5.2           # sokağın yarı eni (m)
## evler (sırayla iki yana), sokağın sonundaki yapı, zemin dokusu + rengi, tezgâhlar, yol üstü süs, öbür eşyalar
const KOY := {
	"konoha": {"ev": ["k2_blok_a", "k2_blok_c", "k2_dar_ev", "k2_blok_b", "k2_blok_d"], "son": "k2_blok_e", "zemin": "dirt", "renk": Color(1.02, 1.05, 1.1), "tz": ["tz_ramen", "tz_dango", "tz_cicek"], "yol": "yol_bayrak", "es": ["bank", "cicekler", "fici_sandik"]},
	"suna": {"ev": ["s2_basamakli", "s2_borulu", "s2_dar_ev"], "son": "s2_duz_kule", "zemin": "sand", "renk": Color(1.0, 0.92, 0.78), "tz": ["tz_meyve", "tz_ocak", "tz_sandik"], "yol": "yol_bez", "es": ["kupler", "sandiklar", "tandir"]},
	"kiri": {"ev": ["ki_alcak_a", "ki_alcak_b", "ki_kucuk"], "son": "ki_kule_a", "zemin": "cobble", "renk": Color(0.80, 0.86, 0.90), "tz": ["tz_balik", "tz_corba", "tz_sebze"], "yol": "yol_afis", "es": ["bank", "fici", "balik_kurut"]},
	"kumo": {"ev": ["ku_kase_b", "ku_etekli", "ku_kase_a"], "son": "ku_kuleli", "zemin": "paving", "renk": Color(0.98, 0.95, 0.88), "tz": ["tz_bakir", "tz_pilav", "tz_uzgul"], "yol": "yol_gul", "es": ["bank", "saksilik", "ucurtma_yap"]},
	"iwa": {"ev": ["iw_yassi", "iw_ev", "iw_kucuk"], "son": "iw_kule_a", "zemin": "rock", "renk": Color(1.0, 0.84, 0.70), "tz": ["tz_comlek", "tz_manti", "tz_maden"], "yol": "yol_afis", "es": ["bank", "kupler", "odun"]},
	"ame": {"ev": ["am_ev_a", "am_ev_b", "am_kucuk", "am_ev_c"], "son": "am_kule_b", "zemin": "paving", "renk": Color(0.66, 0.70, 0.78), "tz": ["am_corba", "am_hurda"], "yol": "am_yol_lamba", "es": ["am_semsiye", "am_varil", "am_pano"]},
	"kusa": {"ev": ["ks_ev_a", "ks_ev_d", "ks_ev_b", "ks_kucuk"], "son": "ks_kule_ev", "zemin": "grass", "renk": Color(1, 1, 1), "tz": ["tz_cay", "tz_mantar", "tz_sifali"], "yol": "yol_cicek", "es": ["bank", "saksilar", "sepetler"]},
	"taki": {"ev": ["tk_ev_a", "tk_ev_b", "tk_kucuk", "tk_ev_c"], "son": "tk_kule", "zemin": "dirt", "renk": Color(0.92, 0.92, 0.80), "tz": ["tz_meyve", "tz_golbalik", "tz_can"], "yol": "yol_can", "es": ["bank", "tuzaklar", "kano"]},
	"nami": {"ev": ["nm_ev_a", "nm_ev_b", "nm_kucuk"], "son": "nm_kule", "zemin": "sand", "renk": Color(0.95, 0.93, 0.86), "tz": ["tz_istiridye", "tz_ahtapot", "tz_ganimet"], "yol": "yol_flama", "es": ["bank", "sepetler", "ag_sehpa"]},
	"oto": {"ev": ["ot_ev_a", "ot_ev_c", "ot_ev_b", "ot_kucuk"], "son": "ot_kule", "zemin": "dirt", "renk": Color(0.82, 0.78, 0.72), "tz": ["tz_calgi", "tz_ilac", "tz_sis"], "yol": "yol_can", "es": ["bank", "davulcu", "kavanoz"]},
	"yu": {"ev": ["yu_ev_a", "yu_ev_c", "yu_ev_b", "yu_kucuk"], "son": "yu_kule", "zemin": "paving", "renk": Color(1.0, 0.94, 0.86), "tz": ["tz_cay", "tz_yumurta", "tz_yukata"], "yol": "yol_fener", "es": ["kovalar", "ayak_banyosu", "havlu"]},
	"shimo": {"ev": ["sm_ev_a", "sm_ev_b", "sm_kucuk", "sm_ev_c"], "son": "sm_kule", "zemin": "D_ground_snow", "renk": Color(1, 1, 1), "tz": ["tz_kazan", "tz_fume", "tz_kurk"], "yol": "yol_fener", "es": ["bank", "odun", "kar_yigin"]},
	"tani": {"ev": ["tn_ev_a", "tn_ev_c", "tn_ev_b", "tn_kucuk"], "son": "tn_kule", "zemin": "dirt", "renk": Color(0.94, 1.0, 1.06), "tz": ["tz_kilim", "tz_gozleme", "tz_tahil"], "yol": "yol_ucurtma", "es": ["bank", "kupler", "misir"]},
	"tetsu": {"ev": ["tt_ev_a", "tt_ev_b", "tt_kucuk"], "son": "tt_kule", "zemin": "D_ground_snow", "renk": Color(1, 1, 1), "tz": ["tz_kilic", "tz_eriste", "tz_zirh"], "yol": "yol_flama", "es": ["bank", "mangal", "kilic_raf"]},
	"uzushio": {"ev": ["uz_ev_a", "uz_ev_b", "uz_kucuk", "uz_ev_c"], "son": "uz_kule", "zemin": "sand", "renk": Color(0.96, 0.92, 0.84), "tz": ["tz_ocak", "tz_hurda"], "yol": "yol_dilek", "es": ["bank", "kuyu", "maskeler"]},
}
var vid := "konoha"
var saat := 0.0
var _kisi := []             # [mm, sıra, yer (sokak boyu), yan, yön, hız, t0, kod, evre, boy]
var _mat := []
var _paket := {}
var bitti := false         # bütün parçalar yerleşti


func _ready() -> void:
	if not KOY.has(vid):
		vid = "konoha"
	var k: Dictionary = KOY[vid]
	_zemin_kur(k)
	var yollar := PackedStringArray()
	for e in k["ev"]:
		yollar.append(EV % [vid, e])
	yollar.append(EV % [vid, k["son"]])
	for e in (k["tz"] as Array) + (k["es"] as Array) + [k["yol"], "am_direk" if vid == "ame" else "fener_direk", "" if vid in ["ame", "suna", "uzushio", "kusa"] else "kaldirim"]:
		if e != "":
			yollar.append(SK % [vid, vid, e])
	var mevcut := {}
	for y in yollar:
		if ResourceLoader.exists(y):
			mevcut[y] = true
		else:
			push_warning("yaratma sahnesi: model yok " + y)
	_kalabalik_kur()
	_kur(k, mevcut)


## sokak ekseni: s ileri, l sağa (m)
func _yer(s: float, l: float) -> Vector3:
	return Vector3(sin(EGIM), 0, -cos(EGIM)) * s + Vector3(cos(EGIM), 0, sin(EGIM)) * l


func _zemin_kur(k: Dictionary) -> void:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/sahne_zemin.gdshader")
	var z: String = k["zemin"]
	m.set_shader_parameter("doku", load("res://assets/world_bl/_doku/o_%s.png" % z if z.begins_with("D_") else DOKU % z))
	var r: Color = (k["renk"] as Color).srgb_to_linear()
	m.set_shader_parameter("renk", Vector3(r.r, r.g, r.b))
	var p := PlaneMesh.new()
	p.size = Vector2(900, 900)
	p.material = m
	var mi := MeshInstance3D.new()
	mi.mesh = p
	mi.rotation.y = -EGIM
	add_child(mi)


func _al(y: String) -> Node3D:      # sırayla: köy değişince yarım kalan en çok bir yükleme olur
	if not _paket.has(y):
		ResourceLoader.load_threaded_request(y)
		while ResourceLoader.load_threaded_get_status(y) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			await get_tree().process_frame
			if not is_inside_tree():
				return null
		_paket[y] = ResourceLoader.load_threaded_get(y)
	if not (_paket[y] is PackedScene):
		return null
	var n: Node3D = (_paket[y] as PackedScene).instantiate()
	for c in n.find_children("*", "", true, false):
		var ad := String(c.name)
		if c is CollisionObject3D or ad.contains("_lod1") or ad.contains("_col_") or ad.ends_with("only"):
			c.queue_free()
		elif c is AnimationPlayer:
			for an in (c as AnimationPlayer).get_animation_list():
				if String(an).ends_with("_loop"):
					(c as AnimationPlayer).get_animation(an).loop_mode = Animation.LOOP_LINEAR
					(c as AnimationPlayer).play(an)
					break
	return n


static func _kutu(n: Node3D) -> AABB:
	var o := AABB()
	var ilk := true
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		if mi.is_queued_for_deletion() or mi.get_parent().is_queued_for_deletion():
			continue
		var xf := Transform3D()
		var q: Node = mi
		while q != n and q is Node3D:
			xf = (q as Node3D).transform * xf
			q = q.get_parent()
		var b: AABB = xf * (mi as MeshInstance3D).get_aabb()
		o = b if ilk else o.merge(b)
		ilk = false
	return o


## modeli sokağa koy: s boyunca, yan = -1 sol / +1 sağ (yüzü sokağa döner), ic = cephenin sokak ortasına uzaklığı. Kapladığı boyu döndürür.
func _diz(n: Node3D, b: AABB, s: float, yan: float, ic: float) -> void:
	var bak := -_yer(0, yan)
	n.rotation.y = atan2(bak.x, bak.z)
	n.position = _yer(s, yan * (ic + b.end.z)) - n.basis * Vector3(b.get_center().x, 0, 0)
	add_child(n)


func _kur(k: Dictionary, v: Dictionary) -> void:
	var ucu := {-1.0: 7.0, 1.0: 5.0}
	var i := 0
	while i < 14:      # evler: hangi yan gerideyse oraya
		var y: String = EV % [vid, k["ev"][i % (k["ev"] as Array).size()]]
		i += 1
		if not v.has(y):
			continue
		var n: Node3D = await _al(y)
		if n == null or not is_inside_tree():
			if n:
				n.free()
			return
		var b := _kutu(n)
		var yan: float = -1.0 if ucu[-1.0] <= ucu[1.0] else 1.0
		if ucu[yan] > 72.0:
			n.free()
			break
		_diz(n, b, ucu[yan] + b.size.x * 0.5, yan, YARI + 1.5)
		ucu[yan] += b.size.x + 1.2 + float((i * 7) % 5) * 0.5
		await get_tree().process_frame
		if not is_inside_tree():
			return
	var ys: String = EV % [vid, k["son"]]
	if v.has(ys):
		var n: Node3D = await _al(ys)
		if n == null or not is_inside_tree():
			return
		var b := _kutu(n)
		n.rotation.y = -EGIM
		n.position = _yer(86.0 + b.size.z * 0.5, 0.0)
		add_child(n)
	# tezgâhlar + eşyalar + direkler + yol üstü süs
	var L := []
	for j in (k["tz"] as Array).size():
		L.append([k["tz"][j], 9.0 + j * 9.5, 1.0 if j % 2 == 0 else -1.0, YARI - 2.6])
		L.append([k["tz"][j], 40.0 + j * 9.0, -1.0 if j % 2 == 0 else 1.0, YARI - 2.6])
	for j in (k["es"] as Array).size():
		L.append([k["es"][j], 13.5 + j * 8.0, -1.0 if j % 2 == 0 else 1.0, YARI - 0.9])
	for j in 5:
		L.append(["am_direk" if vid == "ame" else "fener_direk", 6.0 + j * 13.0, 1.0 if j % 2 == 0 else -1.0, YARI - 0.4])
	for q in L:
		var y: String = SK % [vid, vid, q[0]]
		if not v.has(y):
			continue
		var n: Node3D = await _al(y)
		if n == null or not is_inside_tree():
			return
		_diz(n, _kutu(n), q[1], q[2], q[3])
	var ka: String = SK % [vid, vid, "kaldirim"]
	if v.has(ka):
		for yan in [-1.0, 1.0]:
			var s := 0.0
			while s < 74.0:
				var n: Node3D = await _al(ka)
				if n == null or not is_inside_tree():
					return
				var b := _kutu(n)
				if b.size.x < 0.5:
					n.free()
					break
				_diz(n, b, s + b.size.x * 0.5, yan, YARI)
				s += b.size.x
	var yo: String = SK % [vid, vid, k["yol"]]
	if v.has(yo):
		for j in 4:
			var n: Node3D = await _al(yo)
			if n == null or not is_inside_tree():
				return
			var b := _kutu(n)
			n.scale = Vector3.ONE * clampf((YARI + 1.5) * 2.0 / maxf(b.size.x, 1.0), 0.6, 1.8)
			n.rotation.y = -EGIM
			n.position = _yer(12.0 + j * 15.0, 0.0) + Vector3.UP * (6.2 - maxf(b.end.y, 0.0) * n.scale.y if b.position.y < -0.2 else maxf(0.0, 6.2 - b.end.y * n.scale.y))
			add_child(n)
	bitti = true


# ------------------------------------------------------------------ insanlar: sokak kalabalığının hafif modelleri
func _kalabalik_kur() -> void:
	var K = load("res://scripts/world/kalabalik.gd")
	var sh: Shader = load("res://shaders/kalabalik.gdshader")
	var ek: Dictionary = K.eklemler(vid)
	var renk := func(l: Array) -> PackedColorArray:
		var o := PackedColorArray()
		for h in l:
			o.append(Color(h))
		return o
	var t := 0
	for ad in K.TIPLER:
		var sahne: Node = (load(K.dosya(vid, ad)) as PackedScene).instantiate()
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("yuz", load(K.YOL + "yuz.png"))
		var e := PackedVector3Array()
		for q in ["kalca", "boyun", "omuz_l", "dirsek_l", "omuz_r", "dirsek_r", "bacak_l", "diz_l", "bacak_r", "diz_r"]:
			e.append(Vector3(ek[ad][q][0], ek[ad][q][1], ek[ad][q][2]))
		m.set_shader_parameter("eklem", e)
		m.set_shader_parameter("adim", 0.95 if ad in ["cocuk", "yasli"] else 1.35)
		m.set_shader_parameter("uzak", 150.0)
		for r in K.renkleri(vid):
			m.set_shader_parameter(r[0], renk.call(r[1]))
		_mat.append(m)
		var mes: Mesh = null
		for n in sahne.find_children("*_a", "MeshInstance3D", true, false):
			mes = n.mesh
		sahne.free()
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = mes
		mm.instance_count = 4
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = m
		mi.custom_aabb = AABB(Vector3(-160, -5, -160), Vector3(320, 20, 320))
		add_child(mi)
		for j in 4:      # yürüyenler: karakterin önünden değil, sokağın içinden geçer
			var kis := [mm, j, 10.0 + fposmod(t * 17.3 + j * 15.7, 62.0), randf_range(-2.0, 2.0), 1.0 if (t + j) % 2 == 0 else -1.0, randf_range(0.85, 1.25), 0.0, K.YURUR + K.KOD * ((t * 13 + j * 29) % 50), randf(), randf_range(0.95, 1.05)]
			_kisi.append(kis)
			_yaz(kis)
		t += 1


func _yaz(q: Array) -> void:
	var y := _yer(q[4], 0.0)
	var b := Basis(Vector3(y.z, 0, -y.x), Vector3.UP, y) * Basis.from_scale(Vector3.ONE * float(q[9]))
	q[6] = saat
	(q[0] as MultiMesh).set_instance_transform(q[1], Transform3D(b, _yer(q[2], q[3])))
	(q[0] as MultiMesh).set_instance_custom_data(q[1], Color(float(q[7]), fposmod(saat, 16.0), float(q[5]) / float(q[9]), q[8]))


func _process(dt: float) -> void:
	saat += dt
	for m in _mat:
		(m as ShaderMaterial).set_shader_parameter("saat", fposmod(saat, 1024.0))
	for q in _kisi:
		var g: float = saat - float(q[6])
		var s: float = float(q[2]) + float(q[4]) * float(q[5]) * g
		if g > 11.0 or s < 8.0 or s > 78.0:
			q[8] = fposmod(float(q[8]) + g * float(q[5]) / 1.35, 1.0)
			q[2] = clampf(s, 8.0, 78.0)
			if s <= 8.0 or s >= 78.0:
				q[4] = -float(q[4])
			_yaz(q)
