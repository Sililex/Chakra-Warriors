extends RefCounted
## Suiton: Meikyō Shisui v2 (Suiton rehberi kart 010): yerden yükselen su perdesi yapanın önünde kıpırtısız AYNA olur; atılanı durdurur.
## Oynanış eskisiyle birebir (suiton_g16.meikyo_shisui): meşgul 0.5, yüz hedefe, mühür; ayna 4 sn (0.04 adım) yapanla döner
## (gövde + 1.05 yukarı + 0.15 önde, bakış yapanın yönü); 2.6 m içinde önden (yatay yön · ön > 0.2) gelen başkasının mermisi silinir;
## zırh 0.4 (oyuncuya güçlendirme, yapay zekâya add_buff) 4 sn. Ayna 0.25 sn sonra görünür.
## Görsel: plan/blender/suiton/v2/suiton_meikyo_shisui.py → data/fx_suiton_meikyo_shisui.bin. Dönen kalkan değil: yüz dümdüz durur,
## yalnız çerçevesi akar; durdurulan her atış aynada halka halka sert kırışık bırakır.

const ID := "suiton_meikyo_shisui"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var vb := O.yukle(ID)
	# --- oynanış (eski kayıttan birebir)
	pj.busy(c, 0.5)
	var d = pj._face(c, t)
	pj._yama_seal(c)
	var cw = weakref(c)
	var DUR = 4.0
	var yer := func(cc: Node3D, fd: Vector3) -> Vector3:
		return cc.global_position + Vector3.UP * 1.05 + fd * 0.15
	var ayna := _ayna(vb, yer.call(c, d), d)
	var tut := {"a": weakref(ayna)}
	_dikil(vb, Game.jutsu_floor_at(yer.call(c, d)), d)
	pj.after(0.25, func():
		var a: Node3D = (tut["a"] as WeakRef).get_ref()
		if a:
			a.visible = true)
	var g0: Vector3 = pj.gp(c.global_position + d * 1.2)
	O.YI.ekle(g0, 1.7, O.YI.SU, DUR, Vector3.ZERO, 0.6)
	Sfx.play("water", c.global_position, 1.5)
	var hold = func(_i, _k):
		var cc = cw.get_ref()
		var a: Node3D = (tut["a"] as WeakRef).get_ref()
		if cc == null or not pj.live(cc) or a == null:
			return
		var fd: Vector3 = cc.face_dir()
		a.global_position = yer.call(cc, fd)   # yapanla döner
		a.global_basis = Basis.looking_at(fd, Vector3.UP)
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != cc:
				var v: Vector3 = p.global_position - cc.global_position
				if v.length() < 2.6 and Vector3(v.x, 0, v.z).normalized().dot(fd) > 0.2:
					_dalga(vb, a, p.global_position)
					Sfx.play("water", p.global_position, 1.3)
					p.queue_free()
	pj.every(DUR, 0.04, hold, func():
		var a: Node3D = (tut["a"] as WeakRef).get_ref()
		if a:
			var q: Vector3 = a.global_position
			var b: Basis = a.global_basis
			a.queue_free()
			_cok(vb, q, -b.z)
			Sfx.play("water", q, 1.0))
	var mods = {"armor": 0.4, "_name": "Meikyō Shisui", "_desc": "su aynası önünde: atılanı durdurur, darbeleri keser"}
	if c is Player:
		Buffs.add(ID, DUR, mods)
	elif c.has_method("add_buff"):
		c.add_buff(ID, DUR, mods)


## Ayna: 0.25 sn'de alttan dolarak belirir; yüz kıpırdamaz (dalga 0), çerçeve akar
static func _ayna(v: Dictionary, p: Vector3, d: Vector3) -> Node3D:
	var k := Node3D.new()
	k.visible = false
	O.sahne().add_child(k)
	k.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), p)
	if v.is_empty():
		return k
	var mi := O.mi(v, "ayna", O.su("J"), {"dalga": 0.0, "akis": 2.5, "kopuk": 1.0, "sonum": 1.0})
	k.add_child(mi)
	var tw := mi.create_tween()   # (O.surec bitince düğümü siler; ayna süre boyunca kalmalı)
	tw.tween_interval(0.2)
	tw.tween_method(func(x: float): mi.set_instance_shader_parameter("sonum", x), 1.0, 0.0, 0.25)
	return k


## Hazırlık: yerden ayna yüksekliğine yükselen ince perde
static func _dikil(v: Dictionary, g: Vector3, d: Vector3) -> void:
	if v.is_empty():
		return
	var n := O.mi(v, "dikil", O.su("J"), {"dalga": 0.04, "akis": 5.0})
	O.sahne().add_child(n)
	var b := Basis.looking_at(d, Vector3.UP)
	O.surec(n, 0.5, func(x: float):
		var u := pow(clampf(x / 0.25, 0.0, 1.0), 0.6)
		n.global_transform = Transform3D(b.scaled(Vector3(1.0, maxf(0.05, u), 1.0)), g + d * 0.15)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.25, 0.0, 1.0)))


## Durdurulan atış: aynada çarpma noktasından halka halka sert kırışık
static func _dalga(v: Dictionary, ayna: Node3D, p: Vector3) -> void:
	if v.is_empty():
		return
	var n := O.mi(v, "dalga", O.su("J"), {"dalga": 0.0, "akis": 2.0})
	ayna.add_child(n)
	var lp := ayna.to_local(p)
	n.position = Vector3(clampf(lp.x, -0.5, 0.5), clampf(lp.y, -0.7, 0.7), 0.0)
	O.surec(n, 0.45, func(x: float):
		var s := 0.3 + 1.0 * pow(clampf(x / 0.4, 0.0, 1.0), 0.6)
		n.scale = Vector3(s, s, 1.0)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0)))


## Bitiş: ayna yere boşalır, önde kırılan dikey dilimler
static func _cok(v: Dictionary, q: Vector3, f: Vector3) -> void:
	var g := Game.jutsu_floor_at(q)
	O.YI.ekle(g + f * 0.6, 1.6, O.YI.SU, 5.0, f, 0.7)
	if v.is_empty():
		return
	var n := O.mi(v, "cok", O.su("J"), {"dalga": 0.03, "akis": 3.0})
	O.sahne().add_child(n)
	var fl := Vector3(f.x, 0, f.z)
	n.global_transform = Transform3D(Basis.looking_at(fl.normalized() if fl.length() > 0.1 else Vector3.FORWARD, Vector3.UP), g)
	O.surec(n, 0.55, func(x: float):
		var s := 0.3 + 0.7 * pow(clampf(x / 0.12, 0.0, 1.0), 0.5)
		n.scale = Vector3(s, s * (1.0 - 0.5 * clampf((x - 0.2) / 0.35, 0.0, 1.0)), s)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.35, 0.0, 1.0)))
