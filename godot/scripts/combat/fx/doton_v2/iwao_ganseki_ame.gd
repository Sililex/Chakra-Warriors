extends RefCounted
## Doton: Ganseki Ame v2 (Doton rehberi kart 043, palet T): yukarı fırlatılıp hedefe yağan kayalar.
## Oynanış eskisiyle birebir (path_jutsu.p_iwao_ganseki_ame): meşguliyet 1.0, hedef alan Jutsu._aim_ground(10, 22) zemini;
## 12 kaya: 0.4 + k * 0.08 sn'de alanın ±4 m içinde rastgele noktanın 16 m üstünde doğar, 0.4 sn'de (hızlanarak) 0.5 m'ye iner,
## inişte 2.2 m yarıçaplı isabet (hasar 0.6, geri itme 8, ağır, doton); kaya 1 sn kalır, 0.3 sn'de gider. Toprak sesi.
## Görsel (plan/blender/doton/v2/iwao_ganseki_ame.py → data/fx_iwao_ganseki_ame.bin): önce çağıranın önünde zemin yarılır, kabuk
## topaklar yerinden kopup göğe fırlar (yukarı çıkış); sonra her blok tepeden ağır, yavaş dönerek iner, gölgesi hedef alanda daralır;
## her inişte ayrı krater ağzı + yarık + kırıntı, toz her inişte az (kesişen bulutlar incelir). Kaya dipten çözülerek gider.

const ID := "iwao_ganseki_ame"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/doton_v2/yardim_d41.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var at: Vector3 = pj.gp(Jutsu._aim_ground(c, t, 10.0, 22.0))
	var v := O.yukle(ID)
	if not v.is_empty():
		_kopar(pj, v, c, c.global_position + c.face_dir() * 1.5)
	for k in 12:
		pj.after(0.4 + k * 0.08, func():
			var q = at + Vector3(randf_range(-4, 4), 0, randf_range(-4, 4))
			_yag(pj, v, c, q, randf_range(0.7, 1.4), k))
	Sfx.play("earth", at, 0.6)


## Yukarı çıkış: zemin yarılır, 6 kabuk topak yerinden kopup göğe fırlar (hızlanarak yükselir, tepede küçülerek kaybolur)
static func _kopar(pj, v: Dictionary, c: Node3D, p: Vector3) -> void:
	var g: Vector3 = pj.gp(p)
	var T := O.tas("T")
	var uzak := O.kamera_uzak(g)
	Y.iz(v, "catlak", g, Vector2(4.5, 4.5), randf() * TAU, 2.5, 0.8)
	O.YI.ekle(g, 1.8, O.YI.YARIK, 5.0)
	Y.toz(g + Vector3.UP * 0.1, 14, 1.0, Vector3.UP, 50.0, 2.0, 5.0, ["C9A57E", "7A5A45"], 0.8)
	Sfx.play("wind", g, 0.7, 0.5)
	for i in (6 if uzak < 40.0 else 3):
		var a := i * TAU / 6.0 + randf_range(-0.3, 0.3)
		var q := g + Vector3(cos(a), 0, sin(a)) * randf_range(0.3, 1.3)
		var m := O.mi(v, "tas_kopuk%d" % (i % 2), T)
		O.sahne().add_child(m)
		var s := randf_range(0.8, 1.2)
		m.scale = Vector3.ONE * s
		m.rotation.y = randf() * TAU
		var t0 := i * 0.03
		var yan := Vector3(cos(a), 0, sin(a)) * randf_range(0.5, 1.5)
		var eks := Vector3(randf_range(-1, 1), 0.3, randf_range(-1, 1)).normalized()
		var b0 := m.basis
		m.global_position = q - Vector3.UP * 0.6
		O.surec(m, 0.9, func(tm: float):
			var w := tm - t0
			if w < 0.0:
				return
			if w < 0.1:   # kabuk kalkar (kökü koparken titrer)
				m.global_position = q + Vector3.UP * (-0.6 + 0.75 * Y.geri(w / 0.1))
				m.set_instance_shader_parameter("titre", 0.02)
			else:
				var u := w - 0.1
				m.global_position = q + Vector3.UP * (0.15 + 6.0 * u + 30.0 * u * u) + yan * u
				m.basis = Basis(eks, u * 2.2) * b0
				m.set_instance_shader_parameter("titre", 0.0)
				m.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.3, 0.0, 1.0)))


## Bir blok: tepeden yavaş dönerek iner (gölgesi daralır), inişte isabet + krater ağzı
static func _yag(pj, v: Dictionary, c: Node3D, q: Vector3, s: float, k: int) -> void:
	var tepe := q + Vector3.UP * 16.0
	var yer := q + Vector3.UP * 0.5
	var bitti := {"vur": false}
	var kk := Node3D.new()
	O.sahne().add_child(kk)
	kk.global_position = tepe
	var m: MeshInstance3D = null
	var gl: Decal = null
	if not v.is_empty():
		m = O.mi(v, "tas_kaya%d" % (k % 3), O.tas("T"))
		kk.add_child(m)
		m.scale = Vector3.ONE * s
		m.rotation = Vector3(randf() * TAU, randf() * TAU, randf() * TAU)
		gl = Y.iz(v, "golge", q, Vector2(3.0, 3.0), randf() * TAU, 0.45, 0.05, 0.0)
	var eks := Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)).normalized()
	var b0 := m.basis if m else Basis()
	var ch := Y.tut(c)   # atan ve gölge izi lambdadan önce silinebilir: kutudan alınır
	var gh := Y.tut(gl)
	Sfx.play("whoosh", q + Vector3.UP * 6.0, 0.55 + randf() * 0.1, 0.35)
	O.surec(kk, 1.75, func(tm: float):
		var u := clampf(tm / 0.4, 0.0, 1.0)
		kk.global_position = tepe.lerp(yer, u * u)   # eski: TRANS_QUAD EASE_IN
		if m:
			m.basis = Basis(eks, tm * 1.3) * b0   # yavaş dönüş
		var gd = Y.al(gh)
		if gd != null and tm < 0.4:
			var gs := lerpf(3.0, 1.15 * s, u)
			gd.size = Vector3(gs, 1.3, gs)
			gd.modulate.a = 0.25 + 0.7 * u
		if not bitti["vur"] and tm >= 0.4:
			bitti["vur"] = true
			_carp(pj, v, q, s, k)
			var cc = Y.al(ch)
			if cc != null:
				pj.hit(cc, q + Vector3.UP, 2.2, pj.inf(cc, ID, 0.6, {"knock": 8.0, "kind": "heavy", "element": "doton"}))
		if m and tm > 1.4:   # 1 sn kaldıktan sonra dipten çözülerek gider
			var son := clampf((tm - 1.4) / 0.3, 0.0, 1.0)
			m.set_instance_shader_parameter("sonum", son)
			kk.global_position = yer - Vector3.UP * 0.25 * son)


static func _carp(pj, v: Dictionary, q: Vector3, s: float, k: int) -> void:
	if v.is_empty():
		return
	var g: Vector3 = pj.gp(q)
	var uzak := O.kamera_uzak(g)
	Sfx.play("land", g, 0.5 + 0.06 * (k % 4), 0.45)
	if k % 3 == 0:
		Sfx.play("earth", g, 0.9 + randf() * 0.2, 0.35)
	var wl := WaterWaves.surface_at(g, 1.5)
	if not is_nan(wl):
		WaterWaves.react(Vector3(g.x, wl, g.z), 1.6 * s, "quiet")
		return
	O.YI.ekle(g, 1.3 * s, O.YI.YARIK, 5.0)
	Y.iz(v, "catlak", g, Vector2(3.2, 3.2) * s, randf() * TAU, 2.0, 0.6)
	var T := O.tas("T")
	var ke := O.mi(v, "tas_kenar", T)
	O.sahne().add_child(ke)
	var ty := Y.taban(g, 1.0 * s)
	ke.rotation.y = randf() * TAU
	ke.scale = Vector3.ONE * s
	O.surec(ke, 1.5, func(tm: float):
		var u := tm / 0.09
		ke.global_position = Vector3(g.x, ty - 0.35 * s * (1.0 - Y.geri(u)), g.z)
		ke.set_instance_shader_parameter("sonum", clampf((tm - 1.0) / 0.5, 0.0, 1.0)))
	if uzak < 30.0:
		for i in 3:
			var a := randf() * TAU
			Y.savur(v, "tas_parca%d" % (i % 2), T, g + Vector3(cos(a) * 0.5, 0.3, sin(a) * 0.5),
				Vector3(cos(a), 0, sin(a)) * randf_range(2.0, 4.0) + Vector3.UP * randf_range(3.0, 5.0), randf_range(0.8, 1.2) * s, 0.9, g.y)
	Y.toz(g + Vector3.UP * 0.1, 10, 0.8 * s, Vector3.UP, 75.0, 1.5, 4.0, ["C9A57E", "7A5A45"], 0.75)
