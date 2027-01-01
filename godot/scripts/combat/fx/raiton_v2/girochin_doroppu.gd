extends RefCounted
## Raiton kart 018 · Girochin Doroppu v2 (palet A): şimşekle hızlanıp hedefin üstüne yüksek sıçrayış; elektrik baldırların arkasından taşar,
## topuk tepe noktasını geçince uzun bir yayla aşağı iner (iniş kökü topukta); topuk altında yatay basınç diski, kısa toz, kırıntı ve yarık.
## Oynanış eskisiyle birebir (raiton_g13.girochin_doroppu): menzil 14, hedef yoksa yere nişan (6-14), meşguliyet 1.3; 0.5 sn yay çizen
## yükseliş (tepe = hedef + 7 m, takla), 0.14 sn iniş; inişte hedef + 1 m'de 3.4 m küre: 2.0 hasar (knock 12, launch 6, hitstop 0.12)
## + 1.2 sn sersem, sarsıntı 1.0. Eski tam beden zırh görseli yerine kendi baldır yayları.
## Görsel: plan/blender/raiton/v2/girochin_doroppu.py → data/fx_girochin_doroppu.bin.

const ID := "girochin_doroppu"
const RO := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const RY := preload("res://scripts/combat/fx/raiton_v2/r1120_yardim.gd")
const DO := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const YARIK := ["4A4550", "2A2730", "141218"]
const TOZ := ["C9AE8A", "9C8466", "5E4E3E"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := RO.yukle(ID)
	var tt = pj.tg(c, t, 14.0)
	var at := pj.gp(tt.global_position if tt else Jutsu._aim_ground(c, t, 6.0, 14.0)) as Vector3
	pj.busy(c, 1.3)
	# hedefin üstüne yay çizerek yüksek sıçrar, havada dizleri toplayıp takla atar, şimşekli topuğu giyotin gibi tepesine indirir
	var start: Vector3 = c.global_position
	var apex: Vector3 = at + Vector3.UP * 7.0 - (at - start).normalized() * 0.5
	var cw: WeakRef = weakref(c)
	var mdw: WeakRef = weakref(c.get("model")) if c.get("model") else weakref(null)
	pj.anim(c, "jump", 1.6)
	if not v.is_empty():
		for b in [["RightLowerLeg", "RightFoot"], ["LeftLowerLeg", "LeftFoot"]]:
			var mi := RO.mi(v, "baldir", RO.simsek("A", 1.8))
			RY.kemik_arasi(pj, c, mi, b[0], b[1], 0.45, 0.8, 0.12)
			if is_instance_valid(mi):
				RY.oynat(mi, 0.06, 0.55, 0.19, 0.025, 24.0)
	var rise = func(_i, k):
		var x = cw.get_ref()
		if x == null or not is_instance_valid(x):
			return
		x.velocity = Vector3.ZERO
		var u := clampf(k, 0.0, 1.0)
		var flat: Vector3 = start.lerp(apex, u)
		flat.y = lerpf(start.y, apex.y, sin(u * PI * 0.5))
		x.global_position = flat
		var md = mdw.get_ref()
		if md and is_instance_valid(md) and md.get("overlay"):
			md.overlay.tuck = sin(u * PI)   # havada takla: dizler göğse
		if x is Player:
			var dd: Vector3 = at - x.global_position
			dd.y = 0
			if dd.length() > 0.1:
				x.facing = atan2(-dd.x, -dd.z)
	var drop = func():
		var x = cw.get_ref()
		if x == null or not is_instance_valid(x):
			return
		var md = mdw.get_ref()
		if md and is_instance_valid(md) and md.get("overlay"):
			md.overlay.tuck = 0.0
		pj.anim(x, "slash_c", 2.2)
		var hd: Vector3 = at - x.global_position
		hd.y = 0.0
		hd = hd.normalized() if hd.length() > 0.05 else x.face_dir()
		if not v.is_empty():
			_yay(v, at, hd)
		var tw = x.create_tween()
		tw.tween_property(x, "global_position", at + Vector3.UP * 0.05, 0.14).set_ease(Tween.EASE_IN)
		tw.tween_callback(func():
			if not v.is_empty():
				_inis(v, at, hd)
			var y = cw.get_ref()
			if y != null and is_instance_valid(y):
				for h in pj.hit(y, at + Vector3.UP, 3.4, pj.inf(y, ID, 2.0, {"knock": 12.0, "launch": 6.0, "kind": "heavy", "element": "raiton", "hitstop": 0.12})):
					pj.st(h, "stun", 1.2)
			pj.shake(1.0)
			Sfx.play("thunder", at, 1.0))
	pj.every(0.5, 1.0 / 60.0, rise, drop)


## Balta yayı: tepeden (arkadan) öne kavisle yere; topuğun 0.14 sn'lik inişiyle aynı anda kökten uca açılır
static func _yay(v: Dictionary, at: Vector3, hd: Vector3) -> void:
	var y := RO.mi(v, "yay", RO.simsek("A", 1.8))
	RO.sahne().add_child(y)
	y.global_transform = Transform3D(Basis.looking_at(hd, Vector3.UP), at)
	RY.oynat(y, 0.14, 0.05, 0.2, 0.04, 22.0)


## İniş: yatay basınç diski açılır, kısa toz kabarıkları, kırıntılar, kalıcı yarık (8 sn sonra söner), temas ışığı
static func _inis(v: Dictionary, at: Vector3, hd: Vector3) -> void:
	var d := RO.mi(v, "disk", RO.simsek("A", 1.9))
	RO.sahne().add_child(d)
	d.global_position = at + Vector3.UP * 0.05
	d.rotation.y = randf() * TAU
	d.set_instance_shader_parameter("titre", 0.04)
	RO.surec(d, 0.4, func(x: float):
		var u := clampf(x / 0.18, 0.0, 1.0)
		d.scale = Vector3.ONE * (0.4 + 2.6 * (1.0 - pow(1.0 - u, 3.0)))
		d.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.25, 0.0, 1.0)))
	RY.flas(at + Vector3.UP, 7.0, 12.0, 0.25)
	RY.kivil(at + Vector3.UP * 0.1, 14, Vector3.UP, 70.0, Vector2(3.0, 8.0), ["CBF9FF", "4FAFFF"])
	var yr := RO.mi(v, "sert_yarik", RO.govde(YARIK))
	RO.sahne().add_child(yr)
	yr.global_transform = Transform3D(Basis.looking_at(hd, Vector3.UP), at + Vector3.UP * 0.02)
	RO.surec(yr, 10.0, func(x: float):
		yr.set_instance_shader_parameter("sonum", clampf((x - 8.0) / 2.0, 0.0, 1.0)))
	if RO.kamera_uzak(at) > 45.0:
		return
	for k in 5:
		var tz := RO.mi(v, "toz%d" % (k % 2), RO.govde(TOZ))
		RO.sahne().add_child(tz)
		var a := k * TAU / 5.0 + randf_range(-0.3, 0.3)
		var yon := Vector3(cos(a), 0.0, sin(a))
		var p0 := Game.jutsu_floor_at(at + yon * 0.8)
		tz.global_position = p0
		tz.rotation.y = randf() * TAU
		var s0 := randf_range(0.8, 1.2)
		RO.surec(tz, 0.7, func(x: float):
			var u := clampf(x / 0.7, 0.0, 1.0)
			tz.global_position = p0 + yon * 1.6 * sqrt(u)
			tz.scale = Vector3(s0 * (0.5 + 0.8 * u), s0 * (0.4 + 0.8 * sqrt(u)) * (1.0 - 0.4 * u), s0 * (0.5 + 0.8 * u))
			tz.set_instance_shader_parameter("sonum", clampf((u - 0.3) / 0.7, 0.0, 1.0)))
	var m := RO.govde(DO.AILE["T"])
	for k in 6:
		var pc := RO.mi(v, "tas%d" % (k % 3), m)
		RO.sahne().add_child(pc)
		var p0 := at + Vector3(randf_range(-0.5, 0.5), 0.1, randf_range(-0.5, 0.5))
		var hz := Vector3(randf_range(-3.0, 3.0), randf_range(4.0, 7.0), randf_range(-3.0, 3.0))
		var dn := Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9))
		pc.global_position = p0
		RO.surec(pc, 0.85, func(x: float):
			var q := p0 + hz * x + Vector3.DOWN * 9.0 * x * x
			q.y = maxf(q.y, at.y + 0.08)
			pc.global_position = q
			pc.rotation = dn * x
			pc.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.3, 0.0, 1.0)))
