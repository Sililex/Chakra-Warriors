extends RefCounted
## Doton: Doro Hane v2 (Doton rehberi kart 069): topuktan iten çamur sıçrayışı.
## Oynanış eskisiyle birebir (doton_fx_a.doro_hane): meşguliyet 0.3; ayak altına çamur zemini (GroundFX "mud", 1.8 m, 3.5 sn, atan);
## hız = bakış * 8 + yukarı 16. Çarpışma gövdesi yok.
## Görsel: plan/blender/doton/v2/doton_doro_hane.py → data/fx_doton_doro_hane.bin (palet M, ağır ıslak çamur). Mühür sonunda dizler
## yük alırken topuk altına çamur yastığı sıkışır (form); bırakışta merkez aşağı bastırılır, kalın çamur dilleri iki yana ve geriye
## savrulur, sarkıp kopar; ağır damlalar yere düşüp leke olarak kalır. Ayağa bağlı hiçbir şey yok (uçuşta jet yok).

const ID := "doton_doro_hane"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")


## Mühürden sonra (salınımdan önceki son 0.25 sn): topuk altında çamur yastığı sıkışır
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tut := {"c": c}   # gecikmeli lambda düğüm yakalamaz
	pj.after(maxf(0.0, rt - 0.25), func():
		var ca = tut["c"]
		if not is_instance_valid(ca):
			return
		if not pj.live(ca):
			return
		var p: Vector3 = pj.gp(ca.global_position)
		var tb := O.mi(v, "taban", O.camur("M", 1.0), {"dalga": 0.03, "akis": 2.5}, false)
		O.sahne().add_child(tb)
		tb.global_position = p + Vector3.UP * 0.01
		tb.rotation.y = randf() * TAU
		tb.scale = Vector3(0.3, 0.2, 0.3)
		ca.set_meta("doro_hane_taban", tb)
		Sfx.play("step_water", p, 0.7, 0.7)
		var bas := [0.0]
		O.surec(tb, 3.6, func(x: float):
			if tb.has_meta("birak"):
				return
			var u := clampf(x / 0.25, 0.0, 1.0)
			tb.scale = Vector3(0.3 + 0.55 * u, 0.2 + 0.5 * u, 0.3 + 0.55 * u)
			if x > 0.6:   # atış kesildi: yastık yayılıp kurur
				tb.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.5, 0.0, 1.0))))


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.3)
	var at: Vector3 = pj.gp(c.global_position)
	if not v.is_empty():
		_patla(pj, c, v, at)
	GroundFX.add(at, "mud", 1.8, 3.5, c)
	c.velocity = c.face_dir() * 8.0 + Vector3.UP * 16.0
	Sfx.play("earth", at, 1.3)
	Sfx.play("water", at, 0.8, 0.8)   # ıslak fırlatma


static func _patla(pj, c: Node3D, v: Dictionary, at: Vector3) -> void:
	var cm := O.camur("M", 1.0)
	var uzak := O.kamera_uzak(at)
	var fw: Vector3 = c.face_dir()
	fw.y = 0.0
	fw = fw.normalized() if fw.length() > 0.1 else Vector3.FORWARD
	# yastık: önceki (form) varsa onu al; merkez aşağı bastırılır, dudak kalkar, sonra çamur gölü olarak kalır ve kurur
	var tb: MeshInstance3D = null
	if c.has_meta("doro_hane_taban"):
		var o = c.get_meta("doro_hane_taban")
		c.remove_meta("doro_hane_taban")
		if o != null and is_instance_valid(o):
			o.queue_free()
	tb = O.mi(v, "taban", cm, {"dalga": 0.04, "akis": 2.0}, false)
	O.sahne().add_child(tb)
	tb.global_position = at + Vector3.UP * 0.01
	tb.rotation.y = randf() * TAU
	O.surec(tb, 3.8, func(x: float):
		var u := clampf(x / 0.1, 0.0, 1.0)
		var dud := sin(u * PI) * 0.9
		tb.scale = Vector3(0.85 + 0.5 * u, 0.7 + dud, 0.85 + 0.5 * u)
		tb.set_instance_shader_parameter("dalga", 0.04 * (1.0 - clampf((x - 0.6) / 1.0, 0.0, 1.0)))
		tb.set_instance_shader_parameter("sonum", clampf((x - 2.8) / 1.0, 0.0, 1.0)))
	# kalın diller: iki yana ve geriye (bakışın tersine)
	var yonler := [fw.cross(Vector3.UP), -fw.cross(Vector3.UP), -fw]
	for i in yonler.size():
		var d: Vector3 = (yonler[i] as Vector3).normalized().rotated(Vector3.UP, randf_range(-0.25, 0.25))
		var k := O.mi(v, "kanat", cm, {"dalga": 0.035, "akis": 3.0, "sark": 0.0}, uzak < 25.0)
		O.sahne().add_child(k)
		k.global_position = at + Vector3.UP * 0.02
		# model +X'e uzanır → d yönüne çevir
		k.global_basis = Basis(Vector3.UP, atan2(-d.z, d.x))
		var s := randf_range(0.85, 1.1) * (1.15 if i == 2 else 1.0)
		O.surec(k, 0.8, func(x: float):
			var u := clampf(x / 0.11, 0.0, 1.0)
			u = 1.0 - pow(1.0 - u, 3.0)
			k.scale = Vector3(s * (0.2 + 0.8 * u), s * (0.3 + 0.7 * u), s * (0.5 + 0.5 * u))
			k.set_instance_shader_parameter("sark", 0.9 * clampf((x - 0.12) / 0.45, 0.0, 1.0))
			k.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.45, 0.0, 1.0)))
	# ağır damlalar: iki yana ve geriye; zemine değince yassı leke (yalnız temas edilen yüzey)
	var nd := 8 if uzak < 30.0 else 3
	for i in nd:
		var d: Vector3 = (yonler[i % 3] as Vector3).normalized().rotated(Vector3.UP, randf_range(-0.6, 0.6))
		_damla(v, cm, at + Vector3.UP * 0.3 + d * 0.4, d * randf_range(3.0, 6.0) + Vector3.UP * randf_range(3.5, 6.5), at.y, i)
	O.YI.ekle(at, 1.6, O.YI.SU, 3.5)


static func _damla(v: Dictionary, cm: Material, p: Vector3, hiz: Vector3, yer: float, i: int) -> void:
	var b := O.mi(v, "damla%d" % (i % 2), cm, {"dalga": 0.01, "akis": 3.0}, false)
	O.sahne().add_child(b)
	b.global_position = p
	var s := randf_range(0.8, 1.25)
	var st := [p, hiz, false, 0.0]
	O.surec(b, 1.5, func(x: float):
		var dt: float = x - st[3]
		st[3] = x
		if st[2]:
			return
		st[1] += Vector3(0, -20.0, 0) * dt
		var q: Vector3 = st[0] + st[1] * dt
		st[0] = q
		var vv: Vector3 = st[1]
		b.global_position = q
		if vv.length() > 0.5:
			b.global_basis = Basis(Quaternion(Vector3.UP, -vv.normalized())).scaled(Vector3(s, s * 1.25, s))   # kuyruk hız yönünün tersinde
		var g: float = Game.terrain_height(q.x, q.z) if absf(q.y - yer) < 3.0 else yer
		if vv.y < 0.0 and q.y <= maxf(g, yer - 1.5) + 0.02:
			st[2] = true
			b.visible = false
			_leke(v, cm, Vector3(q.x, maxf(g, yer - 1.5) + 0.01, q.z), s))


static func _leke(v: Dictionary, cm: Material, p: Vector3, s: float) -> void:
	var l := O.mi(v, "leke", cm, {"dalga": 0.0}, false)
	O.sahne().add_child(l)
	l.global_position = p
	l.rotation.y = randf() * TAU
	O.surec(l, 3.4, func(x: float):
		var u := clampf(x / 0.07, 0.0, 1.0)
		l.scale = Vector3(s * (0.5 + 0.9 * u), s * (1.5 - 0.6 * u), s * (0.5 + 0.9 * u))
		l.set_instance_shader_parameter("sonum", clampf((x - 2.4) / 1.0, 0.0, 1.0)))
