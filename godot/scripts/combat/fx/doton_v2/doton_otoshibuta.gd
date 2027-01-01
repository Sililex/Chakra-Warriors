extends RefCounted
## Doton: Otoshibuta v2 (Doton rehberi kart 060): tepeden kapanan geniş toprak kapak.
## Oynanış eskisiyle birebir (StrikeFX.doton_otoshibuta): meşguliyet 0.9, menzil 22 (hedef yoksa 9 m ileri); kapak 14 m yukarıdan 0.35 sn'de
## (hızlanarak) iner; inişte 4.6 m içindeki her düşmana 1.5 sn sersemletme + 1.8 hasar (knock 0, heavy), sarsıntı 1.0.
## Görsel: plan/blender/doton/v2/doton_otoshibuta.py -> data/fx_doton_otoshibuta.bin (palet S). Hedefin üstünde kalın dudaklı disk
## belirir, ekseni korunarak dik iner; zemindeki gölge halkası kapak alçaldıkça genişler ve koyulaşır; dudaktan kırıntılar dökülür.
## Çarpma: önce dudak çevresinden toz dışa fırlar, sonra merkez oturur (kısa basılma); çevrede gevşek toprak halkası kabarır.
## Kapak eğime oturur, 1.5 sn sonra toprağa gömülerek kaybolur; halka biraz daha kalıp kesik kenarla çözülür.

const ID := "doton_otoshibuta"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const TOZ := ["BA9268", "5E4636"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var gor := {}
	if not v.is_empty():
		gor = _kapak(pj, v, at)
	# oynanış zamanlayıcısı: eski kapak arası ile aynı (0.35 sn tween, sonra iniş)
	var zm := Node3D.new()
	O.sahne().add_child(zm)
	var tw := zm.create_tween()
	tw.tween_interval(0.35)
	var h := {"c": c}   # sonra çalışan lambda silinmiş düğümü doğrudan tutmaz
	tw.tween_callback(func():
		if not gor.is_empty():
			_carp(pj, v, at, gor)
		var c2 = h["c"]
		if not is_instance_valid(c2):
			return
		for e in pj.enemies_near(c2, at, 4.6):
			if pj.live(e):
				if e.has_method("apply_status"):
					e.apply_status("stun", 1.5)
				pj.hit(c2, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c2, ID, 1.8, {"knock": 0.0, "kind": "heavy", "element": "doton"}))
		pj.shake(1.0))
	tw.tween_callback(zm.queue_free)
	Sfx.play("whoosh", at + Vector3.UP * 8.0, 0.45, 0.7)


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


## Kapak düşüşü (0.35 sn, kare kare: eski ease-in quad ile aynı yol) + gölge halkası + dökülen kırıntılar
static func _kapak(pj, v: Dictionary, at: Vector3) -> Dictionary:
	var S := O.tas("S")
	var eg := _egim(at, 4.0).rotated(Vector3.UP, 0.0)
	var yaw := randf() * TAU
	var kb := eg * Basis(Vector3.UP, yaw)
	var kap := O.mi(v, "tas_kapak", S, {"titre": 0.0})
	O.sahne().add_child(kap)
	kap.global_basis = kb
	kap.global_position = at + Vector3.UP * 14.0
	var gl := O.mi(v, "tas_golge", S, {}, false)
	O.sahne().add_child(gl)
	gl.global_basis = kb
	gl.global_position = at + kb.y * 0.01
	var uz := O.kamera_uzak(at)
	var son := [0.0, 0.0]
	var hk := {"kap": kap}
	O.surec(gl, 0.35, func(x: float):
		var u := x / 0.35
		var h := 14.0 * (1.0 - u * u)      # eski: 14 m -> 0.6 m, TRANS_QUAD EASE_IN (görsel taban yere oturur)
		if not is_instance_valid(hk["kap"]):
			return
		var kp = hk["kap"]
		kp.global_position = at + Vector3.UP * (h + 0.0)
		kp.scale = Vector3.ONE * (0.7 + 0.3 * clampf(u / 0.25, 0.0, 1.0))   # hedefin üstünde dudaklı disk kurulur
		gl.scale = Vector3.ONE * (0.4 + 0.6 * u)
		# dökülen kırıntılar (her 0.07 sn iki)
		if uz < 40.0 and x - float(son[0]) >= 0.07:
			son[0] = x
			for q in 2:
				var a := randf() * TAU
				var p := O.mi(v, "tas_parca%d" % q, S)
				O.sahne().add_child(p)
				var p0: Vector3 = kp.global_position + kb * Vector3(cos(a) * randf_range(3.6, 4.8), -0.1, sin(a) * randf_range(3.6, 4.8))
				_dus(p, p0, Vector3.DOWN * (28.0 * u + 2.0) * 0.55, Vector3(randf_range(-8, 8), 0, randf_range(-8, 8)), at.y, 1.0))
	return {"kap": kap, "kb": kb}


## Çarpma: dudak çevresinden toz, merkez oturur, gevşek toprak halkası; 1.5 sn sonra kapak gömülür
static func _carp(pj, v: Dictionary, at: Vector3, gor: Dictionary) -> void:
	if not is_instance_valid(gor["kap"]):
		return
	var kap = gor["kap"]
	var kb: Basis = gor["kb"]
	Sfx.play("boom", at, 0.55, 0.9)
	Sfx.play("earth", at, 0.7, 0.8)
	var uz := O.kamera_uzak(at)
	# önce çevre çizgisinden toz (dudak halkası boyunca dışa)
	if uz < 60.0:
		var tz := O.toz(30 if uz < 25.0 else 14, 0.1, Vector3.UP, 20.0, 0.5, 1.5, TOZ, true, 0.75)
		var pm := tz.process_material as ParticleProcessMaterial
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		pm.emission_ring_axis = Vector3.UP
		pm.emission_ring_radius = 4.9
		pm.emission_ring_inner_radius = 4.6
		pm.emission_ring_height = 0.1
		pm.radial_velocity_min = 6.0
		pm.radial_velocity_max = 10.0
		pm.gravity = Vector3(0, -7.0, 0)
		O.sahne().add_child(tz)
		tz.global_basis = kb
		tz.global_position = at + kb.y * 0.3
		tz.get_tree().create_timer(1.1).timeout.connect(tz.queue_free)
	# gevşek toprak halkası kabarır
	var hl := O.mi(v, "halka", O.tas("S"), {}, false)
	O.sahne().add_child(hl)
	hl.global_basis = kb
	O.surec(hl, 3.6, func(x: float):
		var u := clampf(x / 0.18, 0.0, 1.0)
		hl.global_position = at + kb.y * (-0.45 * (1.0 - u * (2.0 - u)))
		hl.set_instance_shader_parameter("sonum", clampf((x - 2.8) / 0.8, 0.0, 1.0)))
	# sonra merkez oturur: kısa basılma + titreşim, 1.5 sn sonra toprağa gömülür
	O.surec(kap, 2.5, func(x: float):
		var ez := clampf(1.0 - absf(x - 0.08) / 0.08, 0.0, 1.0)
		kap.scale = Vector3(1.0 + 0.03 * ez, 1.0 - 0.18 * ez, 1.0 + 0.03 * ez)
		var gom := clampf((x - 1.5) / 0.9, 0.0, 1.0)
		kap.global_position = at - kb.y * (0.12 * clampf(x / 0.16, 0.0, 1.0) + 1.5 * gom * gom)
		kap.set_instance_shader_parameter("titre", 0.04 * clampf(1.0 - x / 0.22, 0.0, 1.0)))
	# yanlara savrulan birkaç parça
	for i in (8 if uz < 25.0 else (3 if uz < 50.0 else 0)):
		var a := randf() * TAU
		var dv := Vector3(cos(a), 0, sin(a))
		var p := O.mi(v, "tas_parca%d" % (i % 2), O.tas("S"))
		O.sahne().add_child(p)
		_dus(p, at + dv * 5.0 + Vector3.UP * 0.3, dv * randf_range(3.0, 6.0) + Vector3.UP * randf_range(2.0, 4.0), Vector3(randf_range(-9, 9), randf_range(-9, 9), 0), at.y, 1.6)


## Basit düşüş (her kare): yere değince durur, sonunda toprağa çekilir
static func _dus(p: Node3D, p0: Vector3, v0: Vector3, dn: Vector3, yer: float, sure: float) -> void:
	var st := [p0, v0, 0.0]
	p.global_position = p0
	O.surec(p, sure, func(x: float):
		var dt := clampf(x - float(st[2]), 0.0, 0.1)
		st[2] = x
		var q: Vector3 = st[0]
		if q.y > yer + 0.05:
			st[1] = (st[1] as Vector3) + Vector3.DOWN * 22.0 * dt
			q += (st[1] as Vector3) * dt
			p.rotation += dn * dt
		else:
			q.y = yer + 0.05 - 0.25 * clampf((x - sure + 0.3) / 0.3, 0.0, 1.0)
		st[0] = q
		p.global_position = q)
