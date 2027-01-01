extends RefCounted
## Fūton rehberi kart 074 · Bijū Rasengan v2: Kurama modunda kara-ak chakra 8:2 oranında avuçta sıkıştırılır, hedefe elle bastırılır.
## Oynanış eskisiyle birebir (path_jutsu.p_biju_rasengan): menzil 14, meşguliyet 1.2, "cast" hareketi 0.9; küre sağ elde (yüz yönünde 0.55),
## 0.6 sn sonra hedefe atılma (_jump_at 0 / 14), 0.4 sn boyunca küre elde (0.6 önde) 1.6 m temas yoklaması (ilk temasta 0.2 hasar, knock 0);
## sonunda kürenin olduğu yerde (yoksa 1.5 m önde) 6 m'de 2.4 hasar (knock 22, launch 7, heavy, korumayı deler, hitstop 0.12), sarsıntı 1.0.
## Görsel: plan/blender/futon/v2/biju_rasengan.py → data/fx_biju_rasengan.bin. Dört koyu + bir beyaz akım avuçta dönerek birleşir (8'e 2);
## itiş ekseninde basık kara kütle, üstünde aralıklı iki ince beyaz lif, dış kanat yok. Temasta elin bastırdığı yüz çöker (kısa ezilme),
## ardından kalın, tepesi açık dalga dışa itilir; yerde rüzgâr izi ve yarık.

const ID := "biju_rasengan"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const KARA := ["E9EEF8", "9C95BC", "4A3F66", "2A2340", "171320", "0E0B14"]
const AK := ["7C7A90", "E8ECF5", "FFFFFF"]
const KR := 0.5   # görsel yarıçap (m)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.2)
	pj.anim(c, "cast", 0.9)
	var ball := _kure(v)
	O.sahne().add_child(ball)
	ball.global_position = pj.hand_pos(c, true) + c.face_dir() * 0.5
	ball.scale = Vector3.ONE * KR * 0.3
	# gecikmeli işlerde düğümler doğrudan yakalanmaz (silinmiş yakalama hatası): tutucu sözlük + is_instance_valid
	var h := {"c": c, "t": tt, "b": ball, "yas": 0.0}
	_toplan(v, h)
	pj.every(0.6, 1.0 / 30.0, func(_i, _k):
		var cc = h["c"]
		var b = h["b"]
		if is_instance_valid(cc) and pj.live(cc) and is_instance_valid(b):
			b.global_position = pj.hand_pos(cc, true) + cc.face_dir() * 0.55, Callable())
	Sfx.play("rasengan", c.global_position, 0.7)
	Sfx.play("rasengan", c.global_position, 0.45, 0.6)   # bastırılmış derin titreşim
	pj.after(0.6, func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			if is_instance_valid(h["b"]):
				(h["b"] as Node).queue_free()
			return
		var hedef = h["t"]
		if is_instance_valid(hedef) and pj.live(hedef):
			pj._jump_at(cc, hedef, 0.0, 14.0)
		var hits = []
		pj.every(0.4, 1.0 / 30.0, func(_i, _k):
			var c2 = h["c"]
			var b = h["b"]
			if not is_instance_valid(c2) or not pj.live(c2) or not is_instance_valid(b):
				return
			b.global_position = pj.hand_pos(c2, true) + c2.face_dir() * 0.6
			b.look_at(b.global_position + c2.face_dir(), Vector3.UP)
			if hits.is_empty():
				for x in pj.hit(c2, b.global_position, 1.6, pj.inf(c2, ID, 0.2, {"knock": 0.0, "kind": "light"}), hits):
					hits.append(x), func():
			var c2 = h["c"]
			var b = h["b"]
			var fd: Vector3 = c2.face_dir() if is_instance_valid(c2) else Vector3.FORWARD
			var p: Vector3 = b.global_position if is_instance_valid(b) else (c2.global_position + fd * 1.5 if is_instance_valid(c2) else Vector3.ZERO)
			if is_instance_valid(b):
				b.queue_free()
			if not is_instance_valid(c2):
				return
			_patla(v, p, fd)
			for x in pj.hit(c2, p, 6.0, pj.inf(c2, ID, 2.4, {"knock": 22.0, "launch": 7.0, "kind": "heavy", "pierce_guard": true, "hitstop": 0.12})):
				pass
			pj.shake(1.0)))


static func _kure(v: Dictionary) -> Node3D:
	var k := Node3D.new()
	var kr := O.mi(v, "kara", O.kutle(KARA, 1.0), {"akis": 2.2, "dalga": 0.03, "salinim": 0.0})
	kr.name = "kara"
	k.add_child(kr)
	var ak := O.mi(v, "ak", O.akim(AK), {"akis": 9.0, "bosluk": 0.3})
	ak.name = "ak"
	k.add_child(ak)
	return k


## Hazırlık + tutuş: avuçta dört koyu, bir beyaz akım dönerek birleşir; küre büyür ve döner (her kare, 1.0 sn)
static func _toplan(v: Dictionary, h: Dictionary) -> void:
	var b = h["b"]
	var akis := Node3D.new()
	b.add_child(akis)
	var ak := O.mi(v, "akis_kara", O.kutle(KARA, 1.0), {"akis": 3.0, "dalga": 0.0})
	var aa := O.mi(v, "akis_ak", O.akim(AK), {"akis": 8.0, "bosluk": 0.2, "yuru": 0.0})
	akis.add_child(ak)
	akis.add_child(aa)
	akis.rotation.x = PI * 0.5   # akımlar itiş eksenine dik düzlemde
	O.surec(akis, 1.0, func(x: float):
		var bb = h["b"]
		if not is_instance_valid(bb):
			return
		var k := clampf(x / 0.6, 0.0, 1.0)
		bb.scale = Vector3.ONE * KR * lerpf(0.3, 1.0, 1.0 - pow(1.0 - k, 2.0))
		akis.scale = Vector3.ONE * lerpf(2.6, 1.2, k)
		akis.rotation.y = -7.0 * x
		ak.set_instance_shader_parameter("sonum", clampf((k - 0.55) / 0.45, 0.0, 1.0) + (1.0 - clampf(x / 0.15, 0.0, 1.0)) * 0.6)
		aa.set_instance_shader_parameter("yuru", clampf(x / 0.35, 0.0, 1.0) * 1.1)
		aa.set_instance_shader_parameter("sonum", clampf((k - 0.6) / 0.4, 0.0, 1.0))
		var kr: Node3D = bb.get_node_or_null("kara")
		if kr:
			kr.rotation.y = -9.0 * x
			kr.scale = Vector3.ONE * (1.0 + 0.04 * sin(x * 37.0))
		var ka: Node3D = bb.get_node_or_null("ak")
		if ka:
			ka.rotation.y = 5.0 * x)
	# 1.0 sn sonra küre hâlâ eldeyse dönüş sürer (kendi kökünde)
	var tw = b.create_tween()
	tw.tween_interval(1.0)
	tw.tween_method(func(x: float):
		var bb = h["b"]
		if not is_instance_valid(bb):
			return
		var kr: Node3D = bb.get_node_or_null("kara")
		if kr:
			kr.rotation.y = -9.0 * x
		var ka: Node3D = bb.get_node_or_null("ak")
		if ka:
			ka.rotation.y = 5.0 * x, 1.0, 3.0, 2.0)


## Temas: elin bastırdığı yüz çöker (0.08 sn), sonra kalın dalga dışa itilir; yerde iz
static func _patla(v: Dictionary, p: Vector3, fd: Vector3) -> void:
	var g: Vector3 = FutonLib.floor_at(p)
	var yerde := p.y - g.y < 2.5
	var uzak := O.kamera_uzak(p)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	kok.look_at(p + fd, Vector3.UP if absf(fd.y) < 0.95 else Vector3.RIGHT)
	var ez := O.mi(v, "kara", O.kutle(KARA, 1.1), {"akis": 4.0, "dalga": 0.05})
	kok.add_child(ez)
	var dalga := Node3D.new()
	O.sahne().add_child(dalga)
	dalga.global_position = Vector3(p.x, g.y + 0.15, p.z) if yerde else p
	if not yerde:
		dalga.look_at(p + fd, Vector3.UP if absf(fd.y) < 0.95 else Vector3.RIGHT)
		dalga.rotate_object_local(Vector3.RIGHT, PI * 0.5)
	var d1 := O.mi(v, "dalga", O.kutle(KARA, 1.15), {"akis": 3.0, "dalga": 0.06, "salinim": 0.03})
	dalga.add_child(d1)
	var d2: MeshInstance3D = null
	if uzak < 60.0:
		d2 = O.mi(v, "dalga", O.kutle(KARA, 1.15), {"akis": 3.0, "dalga": 0.05})
		dalga.add_child(d2)
	O.surec(kok, 0.2, func(x: float):
		var u := clampf(x / 0.08, 0.0, 1.0)
		ez.scale = Vector3(1.0 + 0.5 * u, 1.0 + 0.5 * u, 1.0 - 0.6 * u) * KR * (1.0 - clampf((x - 0.08) / 0.12, 0.0, 1.0) * 0.9)
		ez.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.1, 0.0, 1.0)))
	O.surec(dalga, 1.0, func(x: float):
		var a := 1.0 - pow(1.0 - clampf((x - 0.06) / 0.45, 0.0, 1.0), 2.5)
		var son := clampf((x - 0.45) / 0.55, 0.0, 1.0)
		d1.scale = Vector3(1.0, 1.0 + 0.8 * (1.0 - a), 1.0) * lerpf(0.4, 6.0, a)
		d1.rotation.y = 1.5 * x
		d1.set_instance_shader_parameter("sonum", son)
		d1.visible = x > 0.06
		if d2:
			var a2 := 1.0 - pow(1.0 - clampf((x - 0.18) / 0.5, 0.0, 1.0), 2.5)
			d2.scale = Vector3(0.8, 0.7, 0.8) * lerpf(0.3, 4.2, a2)
			d2.rotation.y = -2.0 * x
			d2.visible = x > 0.18
			d2.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.5, 0.0, 1.0)))
	if yerde:
		O.YI.ekle(g, 7.0, O.YI.RUZGAR, 2.0, Vector3.ZERO, 1.5)
		O.YI.ekle(g, 3.0, O.YI.YARIK, 10.0)
		if uzak < 50.0:
			var gc: Color = FutonLib.ground_col(g)
			var toz := O.zerre(22 if uzak < 25.0 else 10, 2.0, Vector3.UP, 65.0, 4.0, 10.0, [gc, gc.darkened(0.35)])
			O.sahne().add_child(toz)
			toz.global_position = g + Vector3.UP * 0.3
			toz.get_tree().create_timer(1.6).timeout.connect(toz.queue_free)
	Sfx.play("boom", p, 0.55, 0.9)
	Sfx.play("rasengan", p, 0.5, 0.8)
