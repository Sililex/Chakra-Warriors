extends RefCounted
## Doton: Gōremu Ken v2 (Doton rehberi kart 042, palet A kol / T zemin): tek kolu kaplayan dev golem yumruğu.
## Oynanış eskisiyle birebir (doton_fx_c.iwao_golem_ken): meşguliyet 0.9, hedef menzili 8, hedefe sıçrama (yukarı 0.6, ileri 8),
## 0.35 sn sonra gövdenin 1.4 m önünde (göğüs boyu 0.8) 3 m yarıçaplı isabet: hasar 2.4, geri itme 20, kaldırma 6, ağır, hitstop 0.12;
## sarsıntı 0.9; toprak sesi. (Eski yerde kalan "çatlak bölge" sistemi oyunda kapalı: yazmaz.)
## Görsel (plan/blender/doton/v2/iwao_golem_ken.py → data/fx_iwao_golem_ken.bin): gerçek kemiklere takılı üç parça — üst koldan
## kilitlenen omuz plakaları (0-0.1 sn), ön kol halkaları (0.05-0.17), dev yumruk (0.1-0.25); yerden çakıllar ele akar. Darbede
## yumruktan kalın levhalar sıyrılır, zemin merkezden çöker (koyu çukur + ışınsal yarık), çevrede dışa yatık levhalar kalkar.

const ID := "iwao_golem_ken"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/doton_v2/yardim_d41.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 8.0)
	var v := O.yukle(ID)
	if not v.is_empty():
		_kol(pj, v, c)
	var d = pj._jump_at(c, tt, 0.6, 8.0)
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var at = c.global_position + Vector3.UP * 0.8 + d * 1.4
		if not v.is_empty():
			_darbe(pj, v, c, at, d)
		pj.hit(c, at, 3.0, pj.inf(c, ID, 2.4, {"knock": 20.0, "launch": 6.0, "kind": "heavy", "element": "doton", "hitstop": 0.12}))
		pj.shake(0.9))
	Sfx.play("earth", c.global_position, 0.6)


## Kolu saran golem parçaları: kemik boyu gerçek iskeletten ölçülür (çocuk / yetişkin / dev aynı oturur)
static func _kol(pj, v: Dictionary, c: Node3D) -> void:
	var el = pj.bone_attach(c, "RightHand")
	if el == null:
		return
	var omuz = pj.bone_attach(c, "RightUpperArm")
	var onkol = pj.bone_attach(c, "RightLowerArm")
	var p_omuz := Y.kemik_yer(c, "RightUpperArm", c.global_position)
	var p_dirsek := Y.kemik_yer(c, "RightLowerArm", c.global_position)
	var p_el := Y.kemik_yer(c, "RightHand", c.global_position)
	var s_ust := clampf(p_omuz.distance_to(p_dirsek) / 0.28, 0.45, 3.0)
	var s_on := clampf(p_dirsek.distance_to(p_el) / 0.27, 0.45, 3.0)
	var A := O.tas("A")
	var parca: Array = []   # [mesh, başlangıç, süre, son ölçek, çözülme başı]
	if omuz:
		var m := O.mi(v, "tas_omuz", A)
		Y.kemik_kok(omuz).add_child(m)
		parca.append([m, 0.0, 0.1, Vector3(1.15, 1.0, 1.15) * s_ust, 0.42, omuz])
	if onkol:
		var m := O.mi(v, "tas_onkol", A)
		Y.kemik_kok(onkol).add_child(m)
		parca.append([m, 0.05, 0.12, Vector3(1.1, 1.0, 1.1) * s_on, 0.38, onkol])
	var yu := O.mi(v, "tas_yumruk", A)
	Y.kemik_kok(el).add_child(yu)
	yu.position = Vector3(0, -0.02, 0) * s_on
	parca.append([yu, 0.1, 0.15, Vector3.ONE * 1.3 * s_on, 0.36, el])
	for e in parca:
		(e[0] as MeshInstance3D).scale = Vector3.ONE * 0.05
		var m: MeshInstance3D = e[0]
		O.surec(e[5], 0.82, func(tm: float):
			var u := (tm - float(e[1])) / float(e[2])
			m.scale = (e[3] as Vector3) * maxf(0.05, Y.geri(u)) if u > 0.0 else Vector3.ONE * 0.01
			m.set_instance_shader_parameter("titre", 0.012 if u > 0.6 and u < 1.6 else 0.0)
			m.set_instance_shader_parameter("sonum", clampf((tm - float(e[4])) / 0.4, 0.0, 1.0)))
	Sfx.play("swing_heavy", c.global_position, 0.55, 0.5)
	# yerden kopan çakıllar ele akar (yürüyen elin gerçek yerine)
	var T := O.tas("T")
	var g: Vector3 = pj.gp(c.global_position)
	var ch := Y.tut(c)   # atan silinebilir: kutudan alınır
	for i in 5:
		var a := randf() * TAU
		var p0 := g + Vector3(cos(a), 0.05, sin(a)) * randf_range(0.8, 1.5)
		var ck := O.mi(v, "tas_parca%d" % (i % 2), T, {}, false)
		O.sahne().add_child(ck)
		ck.global_position = p0
		ck.scale = Vector3.ONE * randf_range(0.35, 0.55)
		var sure := 0.2 + i * 0.02
		var eks := Vector3(randf_range(-1, 1), 1, randf_range(-1, 1)).normalized()
		O.surec(ck, sure, func(tm: float):
			var u := tm / sure
			u = u * u
			var cc = Y.al(ch)
			var hp: Vector3 = Y.kemik_yer(cc, "RightHand", p0) if cc != null else p0
			ck.global_position = p0.lerp(hp, u) + Vector3.UP * sin(u * PI) * 0.4
			ck.rotation = eks * tm * 9.0)


## Darbe: zemin merkezden çöker, levhalar dışa yatarak kalkar, yumruktan kalın levhalar sıyrılır
static func _darbe(pj, v: Dictionary, c: Node3D, at: Vector3, d: Vector3) -> void:
	var g: Vector3 = pj.gp(at)
	var uzak := O.kamera_uzak(g)
	var A := O.tas("A")
	var T := O.tas("T")
	var el := Y.kemik_yer(c, "RightHand", at)
	if uzak < 40.0:
		for i in 3:
			var yon: Vector3 = d * randf_range(2.0, 4.0) + d.cross(Vector3.UP) * randf_range(-3.0, 3.0) + Vector3.UP * randf_range(3.0, 5.5)
			Y.savur(v, "tas_levha%d" % i, A, el + Vector3(randf_range(-0.2, 0.2), randf_range(-0.1, 0.2), randf_range(-0.2, 0.2)), yon, randf_range(0.9, 1.2), 1.0, g.y)
	Sfx.play("boom", g, 0.45, 0.7)
	Sfx.play("hit_heavy", g, 0.6, 0.6)
	var wl := WaterWaves.surface_at(g, 1.5)
	if not is_nan(wl):
		WaterWaves.react(Vector3(g.x, wl, g.z), 3.0, "quiet")   # suda yalnız sınırda halka
		return
	O.YI.ekle(g, 2.6, O.YI.YARIK, 6.0)
	Y.iz(v, "cukur", g, Vector2(4.4, 4.4), randf() * TAU, 4.5, 1.0)
	Y.iz(v, "catlak", g, Vector2(9.0, 9.0), randf() * TAU, 4.5, 1.0)
	var kr := O.mi(v, "tas_krater", T)
	O.sahne().add_child(kr)
	var ty := Y.taban(g, 2.0)
	kr.rotation.y = randf() * TAU
	kr.global_position = Vector3(g.x, ty - 0.7, g.z)
	O.surec(kr, 3.3, func(tm: float):
		var u := tm / 0.12
		var son := clampf((tm - 2.5) / 0.7, 0.0, 1.0)
		kr.global_position.y = ty - 0.7 * (1.0 - Y.geri(u)) - 0.5 * son * son
		kr.set_instance_shader_parameter("titre", 0.03 if tm < 0.16 else 0.0)
		kr.set_instance_shader_parameter("sonum", son))
	if uzak < 35.0:
		for i in 8:
			var a := randf() * TAU
			var yon := Vector3(cos(a), 0, sin(a)) * randf_range(2.5, 5.0) + Vector3.UP * randf_range(4.0, 7.0)
			Y.savur(v, "tas_parca%d" % (i % 2), T, g + Vector3(cos(a) * 0.6, 0.3, sin(a) * 0.6), yon, randf_range(0.7, 1.4), 1.1, g.y)
	Y.toz(g + Vector3.UP * 0.15, 24, 1.6, Vector3.UP, 80.0, 2.0, 5.0, ["C9A57E", "7A5A45"], 0.9)
