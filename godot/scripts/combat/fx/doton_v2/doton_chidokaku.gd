extends RefCounted
## Doton: Chidōkaku v2 (Doton rehberi kart 068): ayağın altındaki YEREL zemin pistonu.
## Oynanış eskisiyle birebir (doton_fx_c.chidokaku): meşguliyet 0.9; çatlak zemin (GroundFX "cracked", boy 6 × destan, 5 sn);
## atan 18 m/sn yukarı fırlar; 0.2 sn'de 6 m içinde, merkezden 1.6 m'den uzaktaki düşmanlara hasar 1.0 (savurma 9, kaldırma 4, ağır);
## sarsıntı 0.8. Piston çarpışmasız (eskisi gibi): tepesi atanın sıçrama yayını ayak altında izler (18t - 18t², tepe ~4.5 m, 0.5 sn).
## Görsel: plan/blender/doton/v2/doton_chidokaku.py → data/fx_doton_chidokaku.bin (palet T). Önce taban çevresi derin kırıkla ayrılır;
## düz üst yüzlü piston dört kat halinde yükselir (alt katlar gecikip kayar, araları açılmaz); tepe noktasında kenar taşları dökülür,
## çevrede zemin plakaları dışa devrilir; inişte piston kişiyle birlikte toprağa çekilir.

const ID := "doton_chidokaku"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const VX = preload("res://scripts/combat/vfx.gd")   # yalnız destan ölçeği sayısı (epic) okunur
const TOZ := ["D0A274", "90664B"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var at: Vector3 = pj.gp(c.global_position)
	var s: float = 6.0 * VX.epic   # eski _zone(at, 6.0, 5.0)
	if s >= 1.5:
		GroundFX.add(at, "cracked", s * 0.6, clampf(5.0, 3.0, 5.0))
	if not v.is_empty():
		_piston(pj, v, at)
	c.set("velocity", Vector3.UP * 18.0)
	var tut := {"c": c}   # gecikmeli lambda düğüm yakalamaz
	pj.after(0.2, func():
		var ca = tut["c"]
		if not is_instance_valid(ca):
			return
		for e in pj.enemies_near(ca, at, 6.0):
			if pj.live(e) and e.global_position.distance_to(at) > 1.6:
				pj.hit(ca, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(ca, "doton_chidokaku", 1.0, {"knock": 9.0, "launch": 4.0, "kind": "heavy", "element": "doton"})))
	pj.shake(0.8)
	Sfx.play("earth", at, 0.6)
	Sfx.play("hit_heavy", at, 0.5, 0.8)


## Eski pistonun yüksekliği (zaman → m): 0-0.5 sıçrama yayı, 0.12 sn tepe, 0.55 sn iniş, 0.3 sn'de -0.6'ya gömülür
static func _yuk(x: float) -> float:
	if x < 0.5:
		return maxf(18.0 * x - 18.0 * x * x, 0.0) - 0.15
	if x < 0.62:
		return 4.5 - 0.15
	if x < 1.17:
		var tm := 0.5 + (x - 0.62)
		return maxf(18.0 * tm - 18.0 * tm * tm, 0.0) - 0.15 - (tm - 0.5) * 1.2
	var u := clampf((x - 1.17) / 0.3, 0.0, 1.0)
	var y0 := maxf(18.0 * 1.05 - 18.0 * 1.05 * 1.05, 0.0) - 0.15 - 0.55 * 1.2
	return lerpf(y0, -0.6, u * u)


static func _piston(pj, v: Dictionary, at: Vector3) -> void:
	var T := O.tas("T")
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = randf() * TAU
	var katlar: Array = []
	for k in 4:
		var m := O.mi(v, "tas_kat%d" % k, T, {})
		kok.add_child(m)
		katlar.append(m)
	# derin kırık halka: hemen açılır, uzun kalır
	var kr := O.mi(v, "kirik", T, {}, false)
	O.sahne().add_child(kr)
	kr.global_position = at + Vector3.UP * 0.02
	kr.rotation.y = kok.rotation.y
	O.surec(kr, 3.6, func(x: float):
		var u := clampf(x / 0.06, 0.0, 1.0)
		kr.scale = Vector3(0.85 + 0.15 * u, u, 0.85 + 0.15 * u)
		kr.set_instance_shader_parameter("sonum", clampf((x - 2.7) / 0.9, 0.0, 1.0)))
	# çevre levhaları dışa devrilir (eskisi gibi 10 parça, r 1.9-2.4)
	var nl := 10 if uzak < 40.0 else 5
	for i in nl:
		var a := TAU * (i + randf_range(-0.25, 0.25)) / nl
		var d := Vector3(cos(a), 0, sin(a))
		var p: Vector3 = Game.jutsu_floor_at(at + d * randf_range(1.9, 2.4))
		var lv := O.mi(v, "tas_levha%d" % (i % 2), T, {}, uzak < 25.0)
		O.sahne().add_child(lv)
		var tilt := deg_to_rad(randf_range(20.0, 45.0))
		var b0 := Basis(Vector3.UP, -a).scaled(Vector3.ONE * randf_range(0.8, 1.15))
		var t0 := 0.03 * i
		O.surec(lv, 2.9, func(x: float):
			var u := clampf((x - t0) / 0.12, 0.0, 1.0)
			u = 1.0 - pow(1.0 - u, 3.0)
			var cok := clampf((x - 2.2) / 0.6, 0.0, 1.0)
			lv.global_basis = b0.rotated(d.cross(Vector3.UP).normalized(), -tilt * u)
			lv.global_position = p + Vector3.UP * (-0.55 + 0.6 * u - 0.6 * cok) + d * 0.2 * u
			lv.set_instance_shader_parameter("sonum", cok))
	# yükseliş: üst kat yayı izler, alt katlar 0.008 sn arayla gecikip kayar (bindirme 0.4 m: ara açılmaz); başta titreşim
	var dokuldu := [false]
	O.surec(kok, 1.5, func(x: float):
		var y := _yuk(x)
		for k in 4:
			var yk := _yuk(maxf(0.0, x - 0.008 * k)) if x < 0.62 else y
			(katlar[k] as Node3D).position = Vector3(0, minf(yk, y) - 0.04 * k * clampf(x / 0.3, 0.0, 1.0) * (1.0 - clampf((x - 0.4) / 0.2, 0.0, 1.0)), 0)
			(katlar[k] as MeshInstance3D).set_instance_shader_parameter("titre", 0.025 * (1.0 - clampf(x / 0.25, 0.0, 1.0)))
		if not dokuldu[0] and x >= 0.5:
			dokuldu[0] = true
			if uzak < 45.0:
				for i in 6:
					var a := randf() * TAU
					var dv := Vector3(cos(a), 0, sin(a))
					_kenar(v, T, at + dv * 1.45 + Vector3.UP * (y - 0.15), dv * randf_range(1.0, 2.5) + Vector3.UP * randf_range(0.5, 2.0), at.y, i))
	if uzak < 50.0:
		var tz := O.toz(24 if uzak < 25.0 else 10, 1.6, Vector3.UP, 70.0, 3.0, 8.0, TOZ)
		O.sahne().add_child(tz)
		tz.global_position = at + Vector3.UP * 0.15
		tz.emitting = true
		tz.get_tree().create_timer(1.2).timeout.connect(tz.queue_free)
	O.YI.ekle(at, 3.4, O.YI.YARIK, 5.0)
	O.YI.ekle(at, 5.0, O.YI.RUZGAR, 0.7, Vector3.ZERO, 0.9)


## Kenar taşı: üst kenardan kopar, döner, zemine oturur, çözülür
static func _kenar(v: Dictionary, mat: Material, p: Vector3, hiz: Vector3, yer: float, i: int) -> void:
	var m := O.mi(v, "tas_kenar%d" % (i % 3), mat, {}, false)
	O.sahne().add_child(m)
	m.global_position = p
	m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	m.scale = Vector3.ONE * randf_range(0.7, 1.1)
	var don := Vector3(randf_range(-6, 6), randf_range(-3, 3), randf_range(-6, 6))
	var st := [p, hiz, false, 0.0]
	O.surec(m, 2.2, func(x: float):
		var dt: float = x - st[3]
		st[3] = x
		if not st[2]:
			st[1] += Vector3(0, -20.0, 0) * dt
			var q: Vector3 = st[0] + st[1] * dt
			m.rotation += don * dt
			var g: float = Game.terrain_height(q.x, q.z) if q.y < yer + 2.0 else yer
			if q.y < maxf(g, yer - 1.0) + 0.15:
				q.y = maxf(g, yer - 1.0) + 0.15
				st[2] = true
			st[0] = q
			m.global_position = q
		m.set_instance_shader_parameter("sonum", clampf((x - 1.5) / 0.7, 0.0, 1.0)))
