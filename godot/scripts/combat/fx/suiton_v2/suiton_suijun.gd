extends RefCounted
## Suiton: Suijun v2 (Suiton rehberi kart 009): avuçtan itilen su topu önde açılıp DÖNEN dikey girdap kalkanı olur.
## Oynanış eskisiyle birebir (suiton_g15.suijun): meşgul 0.6, hedef 18 m, yüz hedefe, push 1.6; top elden 0.15 sn'de önde 2.2 m'ye;
## 0.15 sn'de kalkan açılır: 2.2 m öndeki noktanın 3.4 m içindekilere vuruş (0.8, itme 18, kaldırma 2, ağır, yön yapandan dışa) + ıslak 6 sn;
## 3.5 sn boyunca (0.05 adım) kalkan yapanın 2 m önünde 1.1 m yukarıda, 3 m içinde önden (yatay yön · ön > 0.3) gelen başkasının mermisini yutar;
## sonda kalkan yere boşalır, kalıcı savaş suyu 2 m; zırh 0.55 (oyuncuya güçlendirme, yapay zekâya add_buff) 3.5 sn.
## Görsel: plan/blender/suiton/v2/suiton_suijun.py → data/fx_suiton_suijun.bin.

const ID := "suiton_suijun"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const OLCEK := 0.75


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var vb := O.yukle(ID)
	# --- oynanış (eski kayıttan birebir)
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 18.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "push", 1.6)
	var cw = weakref(c)
	var from: Vector3 = pj.hand_pos(c)
	var at: Vector3 = c.global_position + d * 2.2
	var ball := _top(vb, from, d)
	var bt = ball.create_tween()
	bt.tween_property(ball, "global_position", at + Vector3.UP * 1.1, 0.15).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	bt.tween_callback(ball.queue_free)
	Sfx.play("water", from, 1.2)
	var DUR = 3.5
	var disc := _kalkan(vb, c.global_position + d * 2.0 + Vector3.UP * 1.1, d)
	var tut := {"d": weakref(disc)}
	pj.after(0.15, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var dn: Node3D = (tut["d"] as WeakRef).get_ref()
		if dn:
			dn.visible = true
			dn.set_meta("t0", Time.get_ticks_msec())
		for e in pj.enemies_near(cc, at, 3.4):
			var v: Vector3 = e.global_position - cc.global_position
			v.y = 0
			e.take_hit(pj.inf(cc, ID, 0.8, {"knock": 18.0, "launch": 2.0, "kind": "heavy", "element": "suiton", "dir": v.normalized() if v.length() > 0.1 else d}))
			pj.st(e, "wet", 6.0))
	var wall = func(_i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var dn: Node3D = (tut["d"] as WeakRef).get_ref()
		if dn:
			dn.global_position = cc.global_position + d * 2.0 + Vector3.UP * 1.1
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != cc:
				var v: Vector3 = p.global_position - cc.global_position
				if v.length() < 3.0 and Vector3(v.x, 0, v.z).normalized().dot(d) > 0.3:
					if dn:
						_yut(vb, dn, p.global_position, d)
					p.queue_free()
	pj.every(DUR, 0.05, wall, func():
		var dn: Node3D = (tut["d"] as WeakRef).get_ref()
		if dn:
			var q: Vector3 = dn.global_position
			dn.queue_free()
			var g: Vector3 = pj.gp(q)
			_cokus(vb, g, d)
			SavasSuyu.bas(g, 2.0)
			Sfx.play("water", g, 0.8))
	var mods = {"armor": 0.55, "_name": "Suijun", "_desc": "su kalkanı önünde: gelen darbeler kesilir"}
	if c is Player:
		Buffs.add(ID, DUR, mods)
	elif c.has_method("add_buff"):
		c.add_buff(ID, DUR, mods)


static func _top(v: Dictionary, from: Vector3, d: Vector3) -> Node3D:
	var k := Node3D.new()
	O.sahne().add_child(k)
	k.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), from)
	if not v.is_empty():
		var mi := O.mi(v, "top", O.su("W"), {"dalga": 0.08, "akis": 4.0})
		k.add_child(mi)
		O.surec(mi, 0.2, func(x: float):
			mi.rotation.z = x * 20.0
			mi.scale = Vector3.ONE * (0.6 + 2.0 * x))
	return k


## Kalkan: 0.2 sn'de merkezden açılır, sürekli döner (kollar dışa akar), dudak titrer
static func _kalkan(v: Dictionary, p: Vector3, d: Vector3) -> Node3D:
	var k := Node3D.new()
	k.visible = false
	O.sahne().add_child(k)
	k.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), p)
	if v.is_empty():
		return k
	var mi := O.mi(v, "kalkan", O.su("W"), {"dalga": 0.05, "akis": 3.0, "kopuk": 1.0})
	mi.name = "k"
	k.add_child(mi)
	if O.kamera_uzak(p) < 35.0:   # kenardan teğet savrulan damlalar
		var dm := O.damla(24, 1.2 * OLCEK, Vector3.UP, 80.0, 1.5, 3.5, ["C3F4FA", "289BBF"], false)
		k.add_child(dm)
	O.surec(k, 4.5, func(x: float):
		var t := 0.0
		if k.has_meta("t0"):
			t = (Time.get_ticks_msec() - int(k.get_meta("t0"))) / 1000.0
		var u := pow(clampf(t / 0.2, 0.0, 1.0), 0.5)
		mi.scale = Vector3.ONE * OLCEK * (u * (1.0 + 0.03 * sin(x * 17.0)))
		mi.rotation.z = -x * 7.0)
	return k


## Yutma: mermi diske gömüldüğü yerde içe çöken huni; kalkan bir an sarsılır
static func _yut(v: Dictionary, disc: Node3D, p: Vector3, d: Vector3) -> void:
	Sfx.play("water", p, 1.4, 0.7)
	if v.is_empty():
		return
	var n := O.mi(v, "yut", O.su("W"), {"dalga": 0.02, "akis": 3.0})
	disc.add_child(n)
	var lp := disc.to_local(p)
	n.position = Vector3(clampf(lp.x, -1.0, 1.0), clampf(lp.y, -1.0, 1.0), -0.1)
	O.surec(n, 0.35, func(x: float):
		var s := 0.4 + 0.8 * pow(clampf(x / 0.08, 0.0, 1.0), 0.6)
		n.scale = Vector3(s, s, s * (1.0 - 0.6 * clampf((x - 0.1) / 0.25, 0.0, 1.0)))
		n.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.23, 0.0, 1.0)))


## Çöküş: kalkan yere boşalır, öne yelpaze
static func _cokus(v: Dictionary, g: Vector3, d: Vector3) -> void:
	O.YI.ekle(g, 2.2, O.YI.SU, 8.0, d, 0.8)
	var wl := WaterWaves.surface_at(g, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(g.x, wl, g.z), 2.5, "water")
	if v.is_empty():
		return
	var n := O.mi(v, "cokus", O.su("W"), {"dalga": 0.04, "akis": 3.0})
	O.sahne().add_child(n)
	n.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), g)
	O.surec(n, 0.6, func(x: float):
		var s := 0.3 + 0.7 * pow(clampf(x / 0.15, 0.0, 1.0), 0.5)
		n.scale = Vector3(s, 1.0 - 0.5 * clampf((x - 0.2) / 0.4, 0.0, 1.0), s)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.4, 0.0, 1.0)))
