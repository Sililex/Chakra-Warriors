extends RefCounted
## Doton: Ganteppō no Jutsu v2 (Doton rehberi kart 062): ağızdan kısa aralıklarla altı taş.
## Oynanış eskisiyle birebir (DotonFXA.ganteppo): meşguliyet 0.8, menzil 26; 0.20 / 0.28 / 0.36 / 0.44 / 0.52 / 0.60 sn'de ağızdan
## (1.55 m yukarı, 0.4 m ileri) birer mermi: nişan +-0.06 rad sapma, hız 38, 0.35 hasar (knock 4, heavy), hedef takibi (dönüş 2.0),
## ömür 1.2, dönme (8, 12, 0); toprak sesi 1.3.
## Görsel: plan/blender/doton/v2/doton_ganteppo.py -> data/fx_doton_ganteppo.bin (palet T). Hazırlıkta ağız önünde küçük toprak
## çekirdeği toplanır, her atışta kısa nabız + ayrı küçük kırpıntı; her taşın kendi kısa izi (yönü gerçek hızdan), aralarında açık
## boşluk; temas az kıymıkla keskin biter (tek kalın toz bulutu yok).

const ID := "doton_ganteppo"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["B08A66", "4A3A31"]


static func _mouth(c: Node3D) -> Vector3:
	return c.global_position + Vector3.UP * 1.55 + c.face_dir() * 0.4


## Hazırlık: salınımdan 0.18 sn önce ağız önünde çekirdek toplanır; son atışa dek ağızda durur, her atışta nabız atar
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var cw = weakref(c)   # sonra çalışan lambda silinmiş düğümü doğrudan tutmaz
	pj.after(maxf(0.0, rt - 0.18), func():
		var c0 = cw.get_ref()
		if c0 == null or not pj.live(c0) or O.kamera_uzak(c0.global_position) > 45.0:
			return
		var ck := O.mi(v, "cekirdek", O.camur("T", 0.0), {"akis": 2.5, "dalga": 0.012}, false)
		O.sahne().add_child(ck)
		ck.global_position = _mouth(c0)
		O.surec(ck, 0.18 + 0.85, func(x: float):
			var cc = cw.get_ref()
			if cc == null or not is_instance_valid(cc):
				ck.visible = false
				return
			ck.global_position = _mouth(cc) + cc.face_dir() * 0.12
			var top := clampf(x / 0.18, 0.0, 1.0)
			var nab := 0.0
			var tt := x - 0.18 - 0.2   # atışlar 0.2 + k * 0.08
			if tt > -0.04 and tt < 0.44:
				nab = 0.35 * clampf(1.0 - absf(fposmod(tt + 0.04, 0.08) - 0.02) / 0.03, 0.0, 1.0)
			var son := clampf((x - 0.18 - 0.62) / 0.2, 0.0, 1.0)
			ck.scale = Vector3.ONE * (0.3 + 0.7 * top) * (1.0 - nab) * (1.0 - son)))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var h := {"c": c, "tt": pj.tg(c, t, 26.0)}   # sonra çalışan lambda silinmiş düğümü (kullanan / hedef) doğrudan tutmaz
	for k in 6:
		pj.after(0.2 + k * 0.08, func():
			var cc = h["c"]
			if not is_instance_valid(cc) or not pj.live(cc):
				return
			var tt = h["tt"] if is_instance_valid(h["tt"]) else null
			var from = _mouth(cc)
			var b := Node3D.new()
			var iz: MeshInstance3D = null
			if not v.is_empty():
				b.add_child(O.mi(v, "tas_mermi", O.tas("T")))
				if O.kamera_uzak(from) < 50.0:
					iz = O.mi(v, "iz", O.camur("T", 0.0), {"akis": 4.0, "dalga": 0.01}, false)
					b.add_child(iz)
			var aim = pj.aim_at(cc, tt, from).rotated(Vector3.UP, randf_range(-0.06, 0.06))
			var pr = pj.shot(cc, from, aim, 38.0, b, pj.inf(cc, ID, 0.35, {"knock": 4.0, "kind": "heavy", "element": "doton"}), tt, false, 1.2, func(p, _h):
				if not v.is_empty():
					_temas(v, p))
			pr.spin = Vector3(8, 12, 0)
			pr.homing_turn = 2.0
			if iz:
				var yas := [0.0]
				iz.scale = Vector3(1, 1, 0.05)
				var hz := {"iz": iz}
				pr.on_tick = func(p2, dt: float) -> void:
					yas[0] += dt
					var iz2 = hz["iz"]
					if is_instance_valid(iz2) and p2.vel.length() > 0.5:
						var iz3: MeshInstance3D = iz2
						var vd: Vector3 = p2.vel.normalized()
						iz3.global_basis = Basis.looking_at(vd, Vector3.UP if absf(vd.y) < 0.98 else Vector3.RIGHT)
						iz3.scale = Vector3(1, 1, clampf(yas[0] / 0.08, 0.05, 1.0))
						iz3.global_position = p2.global_position
			if not v.is_empty():
				_cikis(from, aim))
	Sfx.play("earth", c.global_position, 1.3)


## Her atışta ağızdan ayrı, küçük kırpıntı + kısa tık
static func _cikis(from: Vector3, aim: Vector3) -> void:
	Sfx.play("clink", from, randf_range(0.55, 0.7), 0.35)
	if O.kamera_uzak(from) > 30.0:
		return
	var tz := O.toz(5, 0.05, aim, 16.0, 5.0, 9.0, TOZ, true, 0.3)
	(tz.process_material as ParticleProcessMaterial).scale_max = 0.7
	O.sahne().add_child(tz)
	tz.global_position = from + aim * 0.25
	tz.get_tree().create_timer(0.5).timeout.connect(tz.queue_free)


## Temas: az kıymıkla keskin biter
static func _temas(v: Dictionary, p: Vector3) -> void:
	Sfx.play("hit_heavy", p, 1.35, 0.45)
	var uz := O.kamera_uzak(p)
	if uz > 40.0:
		return
	var T := O.tas("T")
	var yer: float = Game.jutsu_floor_at(p + Vector3.UP * 0.3).y
	for i in (3 if uz < 20.0 else 1):
		var k := O.mi(v, "tas_kiymik%d" % (i % 2), T)
		O.sahne().add_child(k)
		var st := [p, Vector3(randf_range(-1, 1), randf_range(0.6, 1.4), randf_range(-1, 1)).normalized() * randf_range(3.0, 5.0), 0.0]
		var dn := Vector3(randf_range(-14, 14), randf_range(-14, 14), randf_range(-14, 14))
		k.global_position = p
		O.surec(k, 0.8, func(x: float):
			var dt := clampf(x - float(st[2]), 0.0, 0.1)
			st[2] = x
			var q: Vector3 = st[0]
			if q.y > yer + 0.02:
				st[1] = (st[1] as Vector3) + Vector3.DOWN * 20.0 * dt
				q += (st[1] as Vector3) * dt
				k.rotation += dn * dt
			st[0] = q
			k.global_position = q
			k.scale = Vector3.ONE * (1.0 - clampf((x - 0.55) / 0.25, 0.0, 1.0)))
	var tz := O.toz(8, 0.08, Vector3.UP, 160.0, 2.0, 4.5, TOZ, true, 0.4)
	O.sahne().add_child(tz)
	tz.global_position = p
	tz.get_tree().create_timer(0.6).timeout.connect(tz.queue_free)
