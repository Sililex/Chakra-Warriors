extends RefCounted
## Fūton grup 6 (oyunun tarzı, anime karesine bakılarak: refs/futon/<id>). Görünen her şey Blender'dan: plan/blender/futon/grup_f.py.
## Shinkūjin oyundaki kunai modelini tutar. Hasar, savurma, kalkan eski kayıttaki (FutonFXD) değerlerle; yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func _hit_shake(pj: PathJutsu, c: Node3D, pos: Vector3, r: float, info: Dictionary) -> Array:
	var hs = pj.hit(c, pos, r, info)
	if not hs.is_empty():
		pj.shake(0.2 + 0.3 * clampf(0.8 + float(info.get("knock", 4.0)) * 0.04, 0.8, 1.8))
	return hs


static func _mermi(id: String, ad: String, dir: Vector3, olcek := 1.0, roll := 0.0) -> Node3D:
	var n := Node3D.new()
	var d = KA.kur(id, ad, olcek)
	n.add_child(d)
	d.basis = Basis.looking_at(dir, Vector3.UP if absf(dir.normalized().y) < 0.98 else Vector3.RIGHT) * Basis(Vector3.BACK, roll)
	return n


# ================================================================ Shinkū Taigyoku — derin nefes, ağızdan dev vakum küresi
static func futon_shinku_taigyoku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_shinku_taigyoku"
	pj.busy(c, 1.0)
	KA.koy(pj, KA.kur(ID, "cek"), pj._mouth_pos(c), c.face_dir())
	var tt2 = pj.tg(c, t, 28.0)
	pj.after(0.4, func():
		if not pj.live(c):
			return
		var from = pj._mouth_pos(c) + c.face_dir() * 1.2
		var ad: Vector3 = pj.aim_at(c, tt2, from)
		var pr = pj.shot(c, from, ad, 24.0, _mermi(ID, "kure", ad), pj.inf(c, ID, 1.8, {"knock": 24.0, "launch": 6.0, "kind": "heavy", "element": "fuuton", "hitstop": 0.05}), null, false, 1.6, func(p, _h):
			KA.koy(pj, KA.kur(ID, "patla"), p, ad)
			pj.shake(0.75))
		pr.radius = 1.4)
	Sfx.play("wind", c.global_position, 0.5)


# ================================================================ Shinkū Renpa — baş savruluşuyla beş ince vakum dalgası, her biri ayrı açıyla
static func futon_shinku_renpa(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_shinku_renpa"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 26.0)
	for k in 5:
		pj.after(k * 0.12, func():
			if not pj.live(c):
				return
			var from = pj._mouth_pos(c)
			var dk: Vector3 = pj.aim_at(c, tt, from).rotated(Vector3.UP, [0.0, -0.22, 0.22, -0.11, 0.11][k])
			var roll: float = [0.25, -0.9, 0.95, -0.5, 0.55][k]
			pj.shot(c, from, dk, 40.0, _mermi(ID, "dalga", dk, 1.0, roll), pj.inf(c, ID, 0.6, {"knock": 6.0, "kind": "heavy", "element": "fuuton", "bleed": 1.0}), null, false, 1.0, func(pp, _h):
				KA.koy(pj, KA.kur(ID, "kesik"), pp, dk)
				pj.shake(0.4)))
	Sfx.play("wind", c.global_position, 1.2)


# ================================================================ Shinkūjin — oyundaki kunaiye üflenen yeşil vakum, uzayan kesik
static func futon_shinkujin(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_shinkujin"
	var tt = pj.tg(c, t, 6.0)
	var d = pj._jump_at(c, tt, 0.0, 12.0 if tt else 3.0)
	pj.busy(c, 0.6)
	var m = c.get("model")
	var k = m.hold_temp("kunai", 0.75, "Right") if m != null and m.has_method("hold_temp") else null
	if k:   # kunai namlusu +Z; Blender parçası +Y → döndür
		var s = KA.kur(ID, "sar", 1.0, {"omur": 0.75, "sonme": 0.1, "dogus": 0.1})
		s.rotation_degrees = Vector3(90, 0, 0)
		k.add_child(s)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		pj.anim(c, "slash_a", 1.8)
		KA.koy(pj, KA.kur(ID, "kesik"), c.global_position + Vector3.UP * 1.2 + d * 0.3, _yatay(d))
		_hit_shake(pj, c, c.global_position + Vector3.UP + d * 1.4, 1.8, pj.inf(c, ID, 1.2, {"knock": 6.0, "kind": "heavy", "element": "fuuton", "bleed": 4.0}))
		Sfx.play("wind", c.global_position, 1.8, 0.5))


# ================================================================ Rasen Shōheki — avuçtaki top dağılıp sarmal bariyer olur: mermiyi parçalar, yaklaşanı iter
static func futon_rasen_shoheki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_rasen_shoheki"
	pj.busy(c, 0.9)
	var d = pj.fwd(c, t)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(KA.kur(ID, "top", 1.0, {"omur": 0.3, "sonme": 0.05}))
		pj.free_after(0.3, ba)
	pj.anim(c, "push", 1.6)
	Sfx.play("rasengan", c.global_position, 1.2)
	var cw = weakref(c)
	pj.after(0.25, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var o = cc.global_position + Vector3.UP * 1.1 + d * 0.9
		KA.koy(pj, KA.kur(ID, "acil"), o, d)
		cc.add_child(KA.kur(ID, "perde", 1.0, {"omur": 1.3, "sonme": 0.25, "dogus": 0.15}))
		Sfx.play("wind", o, 0.8)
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
					KA.koy(pj, KA.kur(ID, "parca"), p.global_position, Vector3.FORWARD)
					p.queue_free()
			for e in pj.enemies_near(c2, g, 3.0):
				if e in pushed:
					continue
				pushed.append(e)
				var v: Vector3 = e.global_position - g
				v.y = 0.0
				e.take_hit(pj.inf(c2, ID, 0.9, {"knock": 18.0, "launch": 3.0, "kind": "heavy", "element": "fuuton", "hitstop": 0.06, "stun": 0.6, "dir": v.normalized()})), Callable()))
