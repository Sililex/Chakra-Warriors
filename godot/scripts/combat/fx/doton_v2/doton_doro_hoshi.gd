extends RefCounted
## Doton: Doro Hōshi v2 (Doton rehberi kart 063): vurulduğunda saldırgana sıçrayan çamur kopyası.
## Oynanış eskisiyle birebir (DotonFXA.doro_hoshi + _clones): meşguliyet 0.6; kullanıcının yanında (bakışın 1.2 rad sağı, 2 m) çamur
## zemini (2.0 m, 5 sn, sahibi kullanıcı); kopya sayısı 1 + kademe/2 (1-4), kullanıcı çevresinde 2.6 m halkada, aynı takım ve görünüş
## (kopya sistemi aynı: süresiz, chakra yer, vurulunca dağılır); "poof" sesi kullanıcıda, toprak sesi 1.1.
## Görsel: plan/blender/doton/v2/doton_doro_hoshi.py -> data/fx_doton_doro_hoshi.bin (palet M, ıslak). Her kopyanın ayağında birikinti
## açılır, dizler ve gövde kalın bir akışla yükselip kopyayı sarar, ağır damlalar kol uçlarından sarkar, sonra çamur aşağı akıp
## (baştan başlayarak) kopyayı açığa çıkarır. Kopya dağılınca duman yerine çamura çöker: gövde yığılır, ağır damlalar en yakın
## düşmana (saldırgan) doğru saçılır, değdiği yerde yassı leke kalır. Yan taraftaki çamur zemini alan süresince görünür kalır.
## Not: eski oynanışta vurana yavaşlatma yok; görsel yalnız saldırgana çamur saçar (oynanış değişmedi).

const ID := "doton_doro_hoshi"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	var p = pj.gp(c.global_position + c.face_dir().rotated(Vector3.UP, 1.2) * 2.0)
	if not v.is_empty():
		_gol(v, p, 2.1, 5.0)
		_sicra(v, p + Vector3.UP * 0.3, 6, {"h": null})
	GroundFX.add(p, "mud", 2.0, 5.0, c)
	# eski _clones birebir
	var d: Dictionary = Data.jutsu.get(ID, {})
	if not d.is_empty():
		var tier = int(d.get("tier", 2))
		var n = clampi(1 + tier / 2, 1, 4)
		for i in n:
			var ang = TAU * i / n
			var off = Vector3(cos(ang), 0, sin(ang)) * 2.6
			var cl = ShadowClone.new()
			cl.team = c.team
			cl.look = c.model.look.duplicate() if c.get("model") else {}
			pj.get_tree().current_scene.add_child(cl)
			cl.global_position = c.global_position + off
			if not v.is_empty():
				_yuksel(pj, v, cl)
		Sfx.play("poof", c.global_position)
	Sfx.play("earth", c.global_position, 1.1)
	Sfx.play("water", c.global_position, 0.6, 0.5)


## Birikinti: kenarı kalın dudakla açılır, ömrü dolunca kenardan içe çözülür
static func _gol(v: Dictionary, p: Vector3, r: float, omur: float) -> void:
	var g := O.mi(v, "gol", O.camur("M", 1.0), {"akis": 0.7, "dalga": 0.02}, false)
	O.sahne().add_child(g)
	g.global_position = p + Vector3.UP * 0.02
	g.rotation.y = randf() * TAU
	var s := r / 2.1
	O.surec(g, omur + 0.8, func(x: float):
		var u := clampf(x / 0.3, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 3.0)
		g.scale = Vector3(s * (0.2 + 0.8 * e), 1.0, s * (0.2 + 0.8 * e))
		g.set_instance_shader_parameter("sonum", clampf((x - omur) / 0.8, 0.0, 1.0)))


## Kopyanın doğuşu: birikintiden çamur gövdesi yükselir, kopyayı sarar, baştan başlayarak aşağı akar
static func _yuksel(pj, v: Dictionary, cl: Node3D) -> void:
	cl.set_meta("no_smoke", true)   # dağılınca duman yerine çamur (yalnız görünüş)
	var p: Vector3 = pj.gp(cl.global_position)
	_gol(v, p, 0.9, 1.4)
	var su := O.mi(v, "sutun", O.camur("M", 1.0), {"akis": 1.6, "dalga": 0.035, "sark": 0.0})
	O.sahne().add_child(su)
	su.global_position = p
	su.rotation.y = cl.rotation.y + randf_range(-0.3, 0.3)
	O.surec(su, 1.15, func(x: float):
		var u := clampf(x / 0.22, 0.0, 1.0)
		var e := 1.0 + 2.70158 * pow(u - 1.0, 3.0) + 1.70158 * pow(u - 1.0, 2.0)   # kalın akışla, hafif aşarak
		var er := clampf((x - 0.34) / 0.75, 0.0, 1.0)
		su.scale = Vector3(1.0 + 0.25 * er, maxf(0.05, e) * (1.0 - 0.75 * er * er), 1.0 + 0.25 * er)
		su.set_instance_shader_parameter("sark", 0.25 * er)
		su.set_instance_shader_parameter("sonum", er * 0.95))
	Sfx.play("water", p, 0.75, 0.45)
	var cw = weakref(cl)
	cl.tree_exiting.connect(func():
		var x = cw.get_ref()
		if x == null or not (x.has_method("is_dead") and x.is_dead()) or not x.is_inside_tree():
			return
		var pos: Vector3 = x.global_position
		var hh := {"h": _en_yakin(x, pos)}   # sonra çalışan lambda silinmiş düğümü doğrudan tutmaz
		pj.after(0.01, func(): _cok(pj, v, pos, hh)))


static func _en_yakin(cl: Node3D, pos: Vector3) -> Node3D:
	var best: Node3D = null
	var bd := 8.0
	for f in cl.get_tree().get_nodes_in_group("fighters"):
		if f == cl or not is_instance_valid(f) or f.get("team") == cl.get("team") or (f.has_method("is_dead") and f.is_dead()):
			continue
		var dd: float = f.global_position.distance_to(pos)
		if dd < bd:
			bd = dd
			best = f
	return best


## Dağılma: gövde yığılır (aynı modelden, ikinci karakter yok), ağır damlalar saldırgana saçılır, birikinti kalır
static func _cok(pj, v: Dictionary, pos: Vector3, hh: Dictionary) -> void:
	var g: Vector3 = pj.gp(pos)
	Sfx.play("water", g, 0.55, 0.8)
	Sfx.play("hit_heavy", g, 0.6, 0.4)
	_gol(v, g, 1.1, 2.5)
	var su := O.mi(v, "sutun", O.camur("M", 1.0), {"akis": 2.0, "dalga": 0.05, "sark": 0.1})
	O.sahne().add_child(su)
	su.global_position = g
	O.surec(su, 0.45, func(x: float):
		var u := x / 0.45
		su.scale = Vector3(1.0 + 0.5 * u, maxf(0.05, 1.0 - u * u), 1.0 + 0.5 * u)
		su.set_instance_shader_parameter("sark", 0.1 + 0.3 * u)
		su.set_instance_shader_parameter("sonum", clampf((u - 0.5) * 2.0, 0.0, 1.0)))
	_sicra(v, g + Vector3.UP * 1.0, 7, hh)


## Ağır damlalar: hedef varsa ona doğru (balçık saçar), yoksa çevreye; değdiği yerde yassı leke
static func _sicra(v: Dictionary, p: Vector3, adet: int, hh: Dictionary) -> void:
	var hedef: Node3D = hh["h"] if is_instance_valid(hh["h"]) else null
	var uz := O.kamera_uzak(p)
	if uz > 45.0:
		return
	var M := O.camur("M", 1.0)
	for i in (adet if uz < 20.0 else maxi(1, adet >> 1)):
		var dm := O.mi(v, "damla" if i % 2 == 0 else "topak", M, {"akis": 2.5, "dalga": 0.02}, false)
		O.sahne().add_child(dm)
		var vel: Vector3
		if hedef and is_instance_valid(hedef):
			var hp := hedef.global_position + Vector3.UP * randf_range(0.5, 1.4) - p
			var tt := clampf(hp.length() / 9.0, 0.25, 0.8)
			vel = hp / tt + Vector3.UP * 0.5 * 20.0 * tt + Vector3(randf_range(-0.8, 0.8), 0, randf_range(-0.8, 0.8))
		else:
			var a := TAU * i / adet + randf_range(-0.3, 0.3)
			vel = Vector3(cos(a), randf_range(1.0, 1.6), sin(a)).normalized() * randf_range(3.5, 5.5)
		var st := [p, vel, 0.0, false]
		var yer: float = Game.jutsu_floor_at(p).y
		dm.global_position = p
		dm.scale = Vector3.ONE * randf_range(0.6, 1.0)
		O.surec(dm, 1.4, func(x: float):
			var dt := clampf(x - float(st[2]), 0.0, 0.1)
			st[2] = x
			if st[3]:
				dm.scale = dm.scale.lerp(Vector3(1.6, 0.25, 1.6) * 0.8, 0.3)
				dm.set_instance_shader_parameter("sonum", clampf((x - 0.9) / 0.5, 0.0, 1.0))
				return
			st[1] = (st[1] as Vector3) + Vector3.DOWN * 20.0 * dt
			var q: Vector3 = (st[0] as Vector3) + (st[1] as Vector3) * dt
			st[0] = q
			dm.global_position = q
			var vv: Vector3 = st[1]
			if vv.length() > 0.5:   # damla hız yönünde uzar (boyun arkada)
				dm.global_basis = Basis.looking_at(vv.normalized(), Vector3.UP if absf(vv.normalized().y) < 0.98 else Vector3.RIGHT) * Basis(Vector3.RIGHT, PI * 0.5)
				dm.scale = Vector3(0.8, 1.2, 0.8)
			var carpti := false
			var hd: Node3D = hh["h"] if is_instance_valid(hh["h"]) else null
			if hd and q.distance_to(hd.global_position + Vector3.UP * 1.0) < 0.7:
				carpti = true
				var yb := O.mi(v, "yama", M, {"akis": 1.0, "dalga": 0.01}, false)
				hd.add_child(yb)
				yb.global_position = q
				yb.look_at(q + (q - hd.global_position - Vector3.UP).normalized(), Vector3.UP)
				yb.rotate_object_local(Vector3.RIGHT, -PI * 0.5)
				yb.scale = Vector3.ONE * 0.45
				O.surec(yb, 1.8, func(y: float):
					yb.set_instance_shader_parameter("sonum", clampf((y - 1.2) / 0.6, 0.0, 1.0)))
				dm.visible = false
			elif q.y <= yer + 0.05:
				carpti = true
				dm.global_position = Vector3(q.x, yer + 0.03, q.z)
				dm.global_basis = Basis.IDENTITY
			if carpti:
				st[3] = true)
