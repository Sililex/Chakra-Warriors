extends RefCounted
## Katon: Hōsenka v2 (Katon rehberi kart 04, 2026-12-22): beş ayrı, yaprak uçlu alev; aralarında karanlık boşluk, içlerinde gizli şuriken.
## Oynanış eskisiyle birebir (katon_g3.housenka = Jutsu.j_katon_housenka): açılar −24/−12/0/12/24° (+ yukarı 0-0.15 rastgele), hız 22,
## yarıçap 0.6, ömür 2.2, hedef takibi (dönüş 2.5), hasar 8*m, itme 3, yanma 1.5; çarpınca patlama izi (0.45*epic). Meşguliyet yok (eskisi gibi).
## Görsel: plan/blender/katon/v2/katon_housenka.py → data/fx_katon_housenka.bin. Her iz kendi merminin son yönünü izler, yakınsarken incelir;
## her temas kendi küçük çiçeğini açar (birleşik patlama yok).

const ID := "katon_housenka"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const BOYA := {
	"govde": [Vector3(0.20, 0.010, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1.0, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(2.0, 4.0), "kontrast": 1.2, "yirt": 0.60, "kontur": 0.14}],
}
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan Gōkakyū hareketi yerine kendi 60 kare/sn klibi), 0.8 sn sonrası
const PANIM := {"base": "breath", "bl": "k_katon_housenka", "pre": 0.7, "post": 0.8, "kendi": true}
static var _firca := {}


## Bu tekniğin kendi boyası (kart paleti; şekiller kendi modelinden)
static func _boya(ad := "govde") -> ShaderMaterial:
	if _firca.has(ad):
		return _firca[ad]
	var b: Array = BOYA[ad]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/stil5/firca.gdshader")
	for i in 4:
		m.set_shader_parameter(["koyu", "orta", "acik", "uc_renk"][i], b[i])
	for k in b[4]:
		m.set_shader_parameter(k, b[4][k])
	_firca[ad] = m
	return m


## Hazırlık: çene hedefte; salınımdan önceki son 0.3 sn dudak hizasında üç kısa dil titrer, tek nefes sesi
static func form(pj, c: Node3D, rt: float) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.after(maxf(0.0, rt - 0.3), func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0):
			return
		Sfx.play("wind", c_l0.global_position, 0.8, 0.4)
		var kok := Node3D.new()
		O.sahne().add_child(kok)
		var diller := []
		for i in 3:
			var d := O.mi(v, "dudak", _boya(), {"dalga": 0.0, "salinim": 0.02, "akis": 6.0})
			kok.add_child(d)
			d.position = Vector3((i - 1) * 0.035, randf_range(-0.01, 0.01), 0)
			d.rotation.y = (i - 1) * 0.35
			diller.append(d)
		O.surec(kok, 0.32, func(x: float):
			var c_l1: Node3D = __cw.get_ref()
			if not pj.live(c_l1):
				kok.visible = false
				return
			var ag: Vector3 = KA.agiz(pj, c_l1)
			kok.global_position = ag
			kok.look_at(ag + c_l1.face_dir(), Vector3.UP)
			for i in diller.size():
				var d: MeshInstance3D = diller[i]
				d.scale = Vector3.ONE * (0.6 + 0.5 * absf(sin(x * 40.0 + i * 2.1))) * clampf(x / 0.08, 0.1, 1.0)
				d.set_instance_shader_parameter("sonum", clampf((x - 0.26) / 0.06, 0.0, 1.0))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __tw = O.zb(t)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	_agiz_kivilcim(pj, c)
	# --- oynanış (Jutsu.j_katon_housenka'dan birebir)
	var m = Jutsu._mult(c) * Jutsu._elem_bonus(c, "katon")
	var dir = Jutsu._aim(c, t)
	Sfx.play("fire", c.global_position, 1.3)
	var uzak := O.kamera_uzak(c.global_position)
	for i in 5:
		var d = dir.rotated(Vector3.UP, deg_to_rad(-24 + i * 12)) + Vector3.UP * randf_range(0.0, 0.15)
		var pr = Projectile.new()
		pr.shooter = c
		pr.vel = d.normalized() * 22.0
		pr.radius = 0.6
		pr.life = 2.2
		pr.homing = t
		pr.homing_turn = 2.5
		pr.info = {"dmg": 8.0 * m, "element": "katon", "knock": 3.0, "kind": "light", "hitstop": 0.02, "burn": 1.5, "kendi_iz": true}
		var govde := _govde(v, i, uzak)
		pr.add_child(govde)
		var star: Node3D = govde.get_node_or_null("yildiz")
		var st := {"yas": 0.0, "iz": 0.0}
		var star_kutu := [star]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pr.on_tick = func(p: Projectile, dt: float) -> void:
			var star_can = VFX.canli(star_kutu)
			var t_l0: Node3D = __tw.get_ref()
			if is_instance_valid(star_can):
				star_can.rotate_object_local(Vector3.UP, dt * 28.0)
			_ucus(v, p, govde, t_l0, st, dt, uzak)
		pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
			var e = minf(pr.epic, 1.6)
			_cicek(v, pos, pr.vel, e)
			LazyFx.g("KatonFXA")._blast_marks(pos, 0.45 * pr.epic)
		pj.get_tree().current_scene.add_child(pr)
		pr.global_position = Jutsu._mouth(c) + d * 0.6
		pj.after(0.02 + i * 0.035, func():   # tek üfleme üzerinde beş ince çıtırtı
			var c_l2: Node3D = __cw.get_ref()
			Sfx.play("fire", c_l2.global_position if is_instance_valid(c_l2) else Vector3.ZERO, 1.9 + 0.08 * i, 0.22))


static func _agiz_kivilcim(pj, c: Node3D) -> void:
	var k := O.kor(10, 0.06, c.face_dir() + Vector3.UP * 0.1, 30.0, 3.0, 8.0, true, true)
	(k.process_material as ParticleProcessMaterial).gravity = Vector3.ZERO
	O.sahne().add_child(k)
	k.global_position = KA.agiz(pj, c) + c.face_dir() * 0.3
	k.get_tree().create_timer(0.8).timeout.connect(k.queue_free)


## Mermi gövdesi (-Z ileri): yaprak uçlu alev + sarı çekirdek + gizli şuriken; ilk ikisinde ışık. Uzakta yalnız alev ve çekirdek
static func _govde(v: Dictionary, i: int, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	var F := _boya()
	g.add_child(O.mi(v, "tohum", F, {"dalga": 0.025, "salinim": 0.05, "akis": 4.0}))
	g.add_child(O.mi(v, "ic", F, {"dalga": 0.01, "salinim": 0.0, "akis": 5.0, "ton_kay": 0.15}))
	if uzak < 30.0:
		var y := O.mi(v, "tas_yildiz", O.duz_mat(Color(0.12, 0.11, 0.12)))
		y.name = "yildiz"
		y.position = Vector3(0, 0, 0.05)
		kok.add_child(y)
	if i % 2 == 0 and uzak < 40.0:
		var l := O.isik(kok, 1.5, 6.0)
		if l:
			l.position = Vector3(0, 0.1, 0.2)
	g.scale = Vector3(0.4, 0.4, 1.6) * 1.9   # ağızda dar çıkar, 0.12 sn'de yaprak biçimine açılır
	return kok


## Her kare: gövde açılır ve titrer; kısa aralıkla son yön boyunca iz dili bırakır (yakınsarken incelir)
static func _ucus(v: Dictionary, p: Projectile, govde: Node3D, t, st: Dictionary, dt: float, uzak: float) -> void:
	st["yas"] += dt
	var yas: float = st["yas"]
	var g: Node3D = govde.get_node_or_null("g")
	if g:
		var u := clampf(yas / 0.12, 0.0, 1.0)
		var s := Vector3(0.4, 0.4, 1.6).lerp(Vector3(1.0, 1.0, 1.0), u * u * (3.0 - 2.0 * u))
		g.scale = s * Vector3(1.9, 2.3, 1.7) * (1.0 + 0.05 * sin(yas * 31.0))
	if uzak > 45.0:
		return
	st["iz"] += dt
	if st["iz"] < 0.035:
		return
	st["iz"] = 0.0
	var ince := 1.0
	if t != null and is_instance_valid(t):
		ince = clampf(p.global_position.distance_to(t.global_position) / 12.0, 0.35, 1.0)
	else:
		ince = clampf(1.0 - yas * 0.5, 0.4, 1.0)
	var iz := O.mi(v, "iz", _boya(), {"dalga": 0.0, "salinim": 0.03, "akis": 4.0, "isi": 0.85})
	O.sahne().add_child(iz)
	var yon: Vector3 = (p.vel as Vector3).normalized()
	iz.global_position = p.global_position - yon * 0.45
	iz.look_at(iz.global_position + yon, Vector3.UP if absf(yon.y) < 0.95 else Vector3.RIGHT)
	var b := Vector3(ince, ince, 0.9 + 0.3 * ince)
	b *= Vector3(1.7, 1.7, 1.3)
	iz.scale = b
	O.surec(iz, 0.22, func(x: float):
		var k := x / 0.22
		iz.scale = b * Vector3(1.0 - 0.5 * k, 1.0 - 0.5 * k, 1.0)
		iz.set_instance_shader_parameter("isi", 0.85 - 0.6 * k)
		iz.set_instance_shader_parameter("sonum", k))


## Temas: kendi küçük çiçeği (yüzey normaline göre açılan 6 yaprak + orta tepecik) → kıvrılıp söner; yakın yerde çiçek izi
static func _cicek(v: Dictionary, pos: Vector3, vel, e: float) -> void:
	var yer := Game.terrain_height(pos.x, pos.z)
	var yerde := pos.y - yer < 1.6
	var ileri: Vector3 = (vel as Vector3).normalized() if (vel as Vector3).length() > 0.1 else Vector3.FORWARD
	var n := Vector3.UP if yerde else -ileri
	var uzak := O.kamera_uzak(pos)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = Vector3(pos.x, yer + 0.05, pos.z) if yerde else pos
	if not yerde:
		var yan := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
		kok.global_basis = Basis(yan, n, yan.cross(n))
	kok.rotate_object_local(Vector3.UP, randf() * TAU)
	var c := O.mi(v, "cicek", _boya(), {"dalga": 0.03, "salinim": 0.05, "akis": 3.0, "ton_kay": 0.3})
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	kok.add_child(c)
	var R := 1.35 * e
	var l := O.isik(kok, 3.5, 8.0)
	if l:
		l.position = Vector3(0, 0.4, 0)
	O.surec(kok, 0.65, func(x: float):
		var c_l0 = __cw.get_ref()
		var ac := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.22) / 0.43, 0.0, 1.0)
		c_l0.scale = Vector3(R * (0.25 + 0.85 * ac), R * (0.4 + 0.6 * ac) * (1.0 - 0.3 * son), R * (0.25 + 0.85 * ac))
		c_l0.set_instance_shader_parameter("ton_kay", 0.3 * (1.0 - clampf(x / 0.1, 0.0, 1.0)))
		c_l0.set_instance_shader_parameter("kivir", 0.12 * son)
		c_l0.set_instance_shader_parameter("isi", 1.0 - 0.6 * son)
		c_l0.set_instance_shader_parameter("sonum", son * son)
		if l:
			l.light_energy = 3.5 * (1.0 - clampf(x / 0.45, 0.0, 1.0)))
	var kk := O.kor(12 if uzak < 20.0 else 4, 0.12, n, 70.0, 2.5, 7.0, true, true)
	(kk.process_material as ParticleProcessMaterial).gravity = Vector3(0, -8.0, 0)
	O.sahne().add_child(kk)
	kk.global_position = pos + n * 0.1
	kk.get_tree().create_timer(0.9).timeout.connect(kk.queue_free)
	Sfx.play("fire", pos, 1.6, 0.45)
	if yerde:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
		dc.size = Vector3(2.4 * e, 2.0, 2.4 * e)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = Vector3(pos.x, yer + 0.4, pos.z)
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(3.0)
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
		O.YI.ekle(Vector3(pos.x, yer, pos.z), 1.4 * e, O.YI.RUZGAR, 0.5, Vector3.ZERO, 0.8)
