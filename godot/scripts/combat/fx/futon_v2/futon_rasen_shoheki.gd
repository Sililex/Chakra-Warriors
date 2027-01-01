extends RefCounted
## Fūton: Rasen Shōheki v2 (Fūton rehberi kart 012, palet V): avuçtaki sarmaldan açılan kısa rüzgâr bariyeri (Sarutobi).
## Oynanış eskisiyle birebir (futon_g6.futon_rasen_shoheki): meşguliyet 0.9, sağ elde top 0.3 sn, "push" hareketi; 0.25 sn'de
## zırh tutkusu (1.4 sn, %20; oyuncuda "Rasen Shōheki" adıyla), 1.3 sn boyunca her 0.05 sn: göğüs çevresinde 3.3 m içindeki yabancı
## mermiler dağılır, 3 m içindeki düşman bir kez itilir (hasar 0.9, savurma 18, kaldırma 3, ağır, hitstop 0.06, sersemletme 0.6).
## Görsel: plan/blender/futon/v2/futon_rasen_shoheki.py → data/fx_futon_rasen_shoheki.bin. Avuçtaki sarmal küçülürken gövde çevresinde
## alt ve üst sargılar 3 m'ye hızla açılır (ortada görüş boşluğu; dış taşıyıcı ve iç akım farklı hızda döner); top ile çeper aynı anda
## görünmez (çift katman yok). Dağılan merminin yönünde dışa kıvrım, itilen düşmana kısa itiş çizgileri.

const ID := "futon_rasen_shoheki"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f11_20_yer.gd")
const R := 3.0


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var d = pj.fwd(c, t)
	var ba = pj.bone_attach(c, "RightHand")
	var h := {}
	if ba:
		h["top"] = _top(v, ba)
		pj.free_after(0.3, ba)
	pj.anim(c, "push", 1.6)
	Sfx.play("rasengan", c.global_position, 1.2)
	var cw = weakref(c)
	pj.after(0.25, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var o = cc.global_position + Vector3.UP * 1.1 + d * 0.9
		_ac(v, cc, Y.al(h, "top"))
		Sfx.play("wind", o, 0.8)
		Sfx.play("whoosh", o, 0.7, 0.8)   # dönüşten geniş hava patına
		if cc is Player:
			Buffs.add("rasen_shoheki", 1.4, {"armor": 0.2, "_name": "Rasen Shōheki", "_desc": "rüzgâr bariyeri: gelen darbeler kesilir"})
		elif cc.has_method("add_buff"):
			cc.add_buff("rasen_shoheki", 1.4, {"armor": 0.2})
		var pushed = []
		pj.every(1.3, 0.05, func(_i, _k):
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2):
				return
			var g = c2.global_position
			for p in pj.get_tree().get_nodes_in_group("projectiles"):
				if is_instance_valid(p) and p.get("shooter") != c2 and p.global_position.distance_to(g + Vector3.UP) < 3.3:
					_kivrim(v, p.global_position, p.global_position - (g + Vector3.UP))
					p.queue_free()
			for e in pj.enemies_near(c2, g, 3.0):
				if e in pushed:
					continue
				pushed.append(e)
				var vv: Vector3 = e.global_position - g
				vv.y = 0.0
				_itis(v, g + Vector3.UP * 1.1, vv)
				e.take_hit(pj.inf(c2, ID, 0.9, {"knock": 18.0, "launch": 3.0, "kind": "heavy", "element": "fuuton", "hitstop": 0.06, "stun": 0.6, "dir": vv.normalized()})), Callable()))


## Avuçtaki sarmal (kemiğe bağlı): 0.15 sn'de toplanır, döner
static func _top(v: Dictionary, ba: Node3D) -> MeshInstance3D:
	if v.is_empty():
		return null
	var m := O.mi(v, "top", O.akim("V"), {"yuru": 0.0, "akis": 9.0, "bosluk": 0.2})
	ba.add_child(m)
	m.position = Vector3(0, 0.06, 0)
	O.surec(m, 0.3, func(x: float):
		m.set_instance_shader_parameter("yuru", minf(2.0, x / 0.15 * 2.0))
		m.rotation.y = x * 14.0
		m.scale = Vector3.ONE * (0.5 + 0.5 * minf(1.0, x / 0.12)))
	return m


## Bariyer: top söner (0.05 sn) ve aynı anda gövde çevresinde sargılar 0.3 → 3 m açılır; 1.3 sn döner, son 0.25 sn'de dağılır
static func _ac(v: Dictionary, cc: Node3D, top) -> void:
	if top:
		top.visible = false   # çift katman yok: lifler çepere geçti
	Y.tepki(cc.global_position + Vector3.UP * 0.2, Vector3.ZERO, R * 1.1, 0.6, 1.0)
	if v.is_empty():
		return
	var kok := Node3D.new()
	cc.add_child(kok)
	var dis := O.mi(v, "dis", O.akim("V"), {"yuru": 0.0, "akis": 5.0, "bosluk": 0.2, "salinim": 0.04})
	var ic := O.mi(v, "ic", O.akim("V"), {"yuru": 0.0, "akis": 11.0, "bosluk": 0.45})
	kok.add_child(dis)
	kok.add_child(ic)
	O.surec(kok, 1.35, func(x: float):
		var u := clampf(x / 0.14, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 3.0)
		var r := 0.15 + (R - 0.15) * e
		dis.scale = Vector3(r, 1.0, r)
		ic.scale = Vector3(r, 1.0, r)
		dis.rotation.y = x * 2.4           # dış taşıyıcı yavaş
		ic.rotation.y = -x * 5.5           # iç akım hızlı, ters yön
		dis.set_instance_shader_parameter("yuru", minf(2.0, u * 2.5))
		ic.set_instance_shader_parameter("yuru", minf(2.0, u * 2.0))
		var son := clampf((x - 1.1) / 0.25, 0.0, 1.0)
		dis.set_instance_shader_parameter("sonum", son)
		ic.set_instance_shader_parameter("sonum", minf(1.0, son * 1.4)))


## Engellenen yönde dışa kıvrım (0.3 sn)
static func _kivrim(v: Dictionary, p: Vector3, dis: Vector3) -> void:
	Sfx.play("guard", p, 1.4, 0.5)
	if v.is_empty():
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = p
	Y.yonle(n, dis)
	var m := O.mi(v, "kivrim", O.akim("V"), {"yuru": 0.0, "akis": 7.0, "bosluk": 0.1})
	n.add_child(m)
	O.surec(n, 0.3, func(x: float):
		var u := x / 0.3
		m.set_instance_shader_parameter("yuru", minf(2.0, u * 6.0))
		m.scale = Vector3.ONE * (0.8 + 0.7 * u)
		m.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0)))


## Yakın temasta kısa itiş: göğüs hizasından düşmana doğru çizgiler (0.25 sn)
static func _itis(v: Dictionary, p: Vector3, yon: Vector3) -> void:
	if v.is_empty() or yon.length() < 0.05:
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = p + yon.normalized() * 1.2
	Y.yonle(n, yon)
	var m := O.mi(v, "itis", O.akim("V"), {"yuru": 0.0, "akis": 14.0, "bosluk": 0.3})
	n.add_child(m)
	O.surec(n, 0.25, func(x: float):
		var u := x / 0.25
		m.set_instance_shader_parameter("yuru", minf(2.0, u * 5.0))
		m.position = Vector3(0, 0, -0.8 * u)
		m.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0)))
