extends RefCounted
## Doton: Dochūbaku v2 (Doton rehberi kart 058): yerin altından kırılan dik patlama.
## Oynanış eskisiyle birebir (DotonFXC.dochubaku): meşguliyet 0.7, menzil 22 (hedef yoksa 9 m ileri), 0.5 sn (0.08 aralıklı) gümbürtü,
## sonra patlama: çatlak zemin (5 * destan >= 1.5 ise yarıçap *0.6, 5 sn), at + 1 m'de 3.5 m küre 1.5 hasar (knock 4, launch 12, heavy),
## sarsıntı 0.8; toprak sesi 0.8.
## Görsel: plan/blender/doton/v2/doton_dochubaku.py -> data/fx_doton_dochubaku.bin (palet T). Hazırlık: yüzeyde küçük taşlar oynar,
## merkez kısa süre kabarır (titrer). Patlama: kubbe kalın dilimlere yarılır, dilimler içten kalkarak döner (koyu alt yüzleri görünür),
## dışa yayılıp 2.5-3.5 m'ye iner; alttan ince bir toz sütunu yükselir ve dipten çözülür; kabarık kenarlı çukur zemin eğimine oturur,
## çatlak zemin süresince kalır. Gökten mermi yok: her parça yerden çıkar.

const ID := "doton_dochubaku"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["D0A274", "6E4E3C"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var kabar: Node3D = null
	if not v.is_empty():
		kabar = _kabar(v, at)
	var kw = weakref(kabar) if kabar else null
	var hop = func(_i, _k):
		_cakil(at)
	var h := {"c": c}   # sonra çalışan lambda silinmiş düğümü doğrudan tutmaz
	var erupt = func():
		if kw:
			var x = kw.get_ref()
			if x != null and is_instance_valid(x):
				x.queue_free()
		if not v.is_empty():
			_patla(pj, v, at)
		var s = 5.0 * VFX.epic   # eski _zone(at, 5.0): çatlak zemin
		if s >= 1.5:
			GroundFX.add(at, "cracked", s * 0.6, clampf(6.0, 3.0, 5.0))
		var cc = h["c"]
		if is_instance_valid(cc):
			pj.hit(cc, at + Vector3.UP, 3.5, pj.inf(cc, ID, 1.5, {"knock": 4.0, "launch": 12.0, "kind": "heavy", "element": "doton"}))
		pj.shake(0.8)
	pj.every(0.5, 0.08, hop, erupt)
	Sfx.play("earth", at, 0.8)


## Zemin eğimi: dört noktadan yüzey normali (eğimde parça havada kalmaz / gömülmez)
static func _egim(at: Vector3, r: float) -> Basis:
	var px := Game.jutsu_floor_at(at + Vector3(r, 0.3, 0))
	var nx := Game.jutsu_floor_at(at + Vector3(-r, 0.3, 0))
	var pz := Game.jutsu_floor_at(at + Vector3(0, 0.3, r))
	var nz := Game.jutsu_floor_at(at + Vector3(0, 0.3, -r))
	var n := (pz - nz).cross(px - nx).normalized()
	if n.y < 0.0:
		n = -n
	if n.y < 0.55 or not n.is_finite():
		n = Vector3.UP
	var x := (Vector3.RIGHT - n * n.x).normalized()
	return Basis(x, n, x.cross(n))


## Hazırlık: merkez kabarır, titrer (0.5 sn)
static func _kabar(v: Dictionary, at: Vector3) -> Node3D:
	var k := O.mi(v, "kabar", O.tas("T"), {"titre": 0.0})
	O.sahne().add_child(k)
	k.global_position = at
	k.global_basis = _egim(at, 1.5)
	var tw := k.create_tween()
	tw.tween_method(func(x: float):
		var u := x / 0.5
		k.global_position = at + k.global_basis.y * (-0.55 * (1.0 - u * u))
		k.scale = Vector3(0.75 + 0.25 * u, 0.35 + 0.75 * u * u, 0.75 + 0.25 * u)
		k.set_instance_shader_parameter("titre", 0.012 + 0.03 * u), 0.0, 0.5, 0.5)
	tw.tween_interval(0.3)   # patlama gecikirse (meşguliyet) yine de silinir
	tw.tween_callback(k.queue_free)
	return k


## Yüzeyde oynayan küçük taşlar (hazırlık); uzakta yok
static func _cakil(at: Vector3) -> void:
	if O.kamera_uzak(at) > 30.0:
		return
	var tz := O.toz(3, 1.2, Vector3.UP, 30.0, 1.2, 2.6, TOZ, true, 0.4)
	(tz.process_material as ParticleProcessMaterial).gravity = Vector3(0, -12.0, 0)
	O.sahne().add_child(tz)
	tz.global_position = at + Vector3.UP * 0.25
	tz.get_tree().create_timer(0.6).timeout.connect(tz.queue_free)


static func _patla(pj, v: Dictionary, at: Vector3) -> void:
	var uz := O.kamera_uzak(at)
	var T := O.tas("T")
	var eg := _egim(at, 2.0)
	# --- çukur + kenar kırıkları: çatlak zemin süresince (5 sn) kalır, sonra iner
	var ck := Node3D.new()
	O.sahne().add_child(ck)
	ck.global_position = at + eg.y * 0.02
	ck.global_basis = eg
	var cukur := O.mi(v, "cukur", T, {}, false)
	ck.add_child(cukur)
	var kenar := O.mi(v, "tas_kenar", T)
	ck.add_child(kenar)
	ck.rotate_object_local(Vector3.UP, randf() * TAU)
	O.surec(ck, 5.6, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		ck.scale = Vector3.ONE * (0.55 + 0.45 * (1.0 - pow(1.0 - u, 3.0)))
		kenar.position.y = -0.45 * (1.0 - u) - 0.6 * clampf((x - 5.0) / 0.6, 0.0, 1.0)
		cukur.set_instance_shader_parameter("sonum", clampf((x - 5.0) / 0.6, 0.0, 1.0)))
	# --- kalın dilimler: içten kalkıp dönerek dışa yayılır, iner, sonra toprağa çekilir
	var n := 6
	for i in n:
		var a := TAU * (i + randf_range(-0.2, 0.2)) / n
		var dis := Vector3(cos(a), 0, -sin(a))
		var pl := O.mi(v, "tas_plaka%d" % (i % 4), T, {"titre": 0.0})
		O.sahne().add_child(pl)
		var p0: Vector3 = at + dis * 0.9 + Vector3.UP * 0.2
		pl.global_position = p0
		pl.global_basis = Basis(Vector3.UP, a)
		var hv := dis * randf_range(2.6, 3.8)
		var vy := randf_range(7.0, 9.5)
		var ucus := 2.0 * vy / 22.0
		var yer: float = pj.gp(p0 + hv * ucus + Vector3.UP * 2.0).y
		var eks := dis.cross(Vector3.UP).normalized()   # teğet: iç kenar kalkar, koyu alt yüz görünür
		var don := -randf_range(4.0, 7.0)
		var dur := [p0, vy, false, 0.0, pl.global_basis]
		O.surec(pl, 2.4, func(x: float):
			var dt := clampf(x - float(dur[3]), 0.0, 0.1)
			dur[3] = x
			if not dur[2]:
				dur[1] = float(dur[1]) - 22.0 * dt
				dur[0] = (dur[0] as Vector3) + hv * dt + Vector3.UP * float(dur[1]) * dt
				var q: Vector3 = dur[0]
				if q.y <= yer + 0.18 and float(dur[1]) < 0.0:
					q.y = yer + 0.18
					dur[0] = q
					dur[2] = true
					dur[4] = Basis(Vector3.UP, a + randf_range(-0.4, 0.4)).rotated(eks, PI * randf_range(0.85, 1.0))   # ters oturur: koyu kök üstte
				pl.global_position = q
				pl.global_basis = Basis(Vector3.UP, a).rotated(eks, don * x)
			else:
				pl.global_basis = dur[4]
				pl.global_position = (dur[0] as Vector3) - Vector3.UP * 0.7 * clampf((x - 1.7) / 0.7, 0.0, 1.0)
			pl.set_instance_shader_parameter("titre", 0.02 * (1.0 - clampf(x / 0.15, 0.0, 1.0))))
	# --- alttan ince toz sütunu: hızla yükselir, dipten çözülür
	if uz < 70.0:
		var s := O.mi(v, "sutun", O.camur("T", 0.0), {"akis": 3.0, "dalga": 0.09}, false)
		O.sahne().add_child(s)
		s.global_position = at
		s.rotation.y = randf() * TAU
		O.surec(s, 1.2, func(x: float):
			var u := clampf(x / 0.22, 0.0, 1.0)
			var ue := 1.0 - pow(1.0 - u, 3.0)
			s.scale = Vector3(0.55 + 0.25 * ue, 0.05 + 0.95 * ue, 0.55 + 0.25 * ue)
			s.global_position = at + Vector3.UP * (1.2 * clampf((x - 0.3) / 0.9, 0.0, 1.0))
			s.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.85, 0.0, 1.0)))
	# --- küçük parçalar + iki ton kırıntı (uzakta önce kırıntı, sonra parçalar azalır)
	var np := 8 if uz < 25.0 else (4 if uz < 50.0 else 0)
	for i in np:
		var pc := O.mi(v, "tas_parca%d" % (i % 2), T)
		O.sahne().add_child(pc)
		var a := randf() * TAU
		var hv := Vector3(cos(a), 0, sin(a)) * randf_range(2.0, 5.0)
		var vel := [hv + Vector3.UP * randf_range(8.0, 13.0), at + Vector3.UP * 0.4, 0.0]
		var yer: float = at.y
		var dn := Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9))
		pc.scale = Vector3.ONE * randf_range(0.8, 1.6)
		O.surec(pc, 1.6, func(x: float):
			var dt := clampf(x - float(vel[2]), 0.0, 0.1)
			vel[2] = x
			var p: Vector3 = vel[1]
			if p.y > yer + 0.1:
				vel[0] = (vel[0] as Vector3) + Vector3.DOWN * 22.0 * dt
				p += (vel[0] as Vector3) * dt
				pc.rotation += dn * dt
			else:
				p.y = yer + 0.1 - 0.4 * clampf((x - 1.2) / 0.4, 0.0, 1.0)
			vel[1] = p
			pc.global_position = p)
	if uz < 45.0:
		var tz := O.toz(24 if uz < 20.0 else 12, 0.7, Vector3.UP, 22.0, 8.0, 15.0, TOZ, true, 1.1)
		(tz.process_material as ParticleProcessMaterial).gravity = Vector3(0, -14.0, 0)
		O.sahne().add_child(tz)
		tz.global_position = at + Vector3.UP * 0.3
		tz.get_tree().create_timer(1.4).timeout.connect(tz.queue_free)
		var hl := O.toz(12, 2.0, Vector3.UP, 75.0, 2.0, 4.0, TOZ, true, 0.6)
		O.sahne().add_child(hl)
		hl.global_position = at + Vector3.UP * 0.15
		hl.get_tree().create_timer(0.9).timeout.connect(hl.queue_free)
	Sfx.play("hit_heavy", at, 0.6, 0.8)
	Sfx.play("earth", at, 1.25, 0.7)
