extends RefCounted
## Taijutsu grup 15. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_15.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre eski kayıttakiyle aynı (StrikeFX.konoha_ryujin / takigakure_no_senpu, BakutonFXB.bakuton_bogyo,
## p_biju_hachimaki, TaijutsuFXB.uzumaki_nisen_rendan); yalnız görünüş yeni. Gölge klonlar gerçek beden kopyası (decoy).

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


## yol boyunca uzayan parça (Blender +Y 0..1 → a'dan b'ye)
static func _hat(pj: Node, id: String, ad: String, a: Vector3, b: Vector3, roll := 0.0) -> Node3D:
	var L = a.distance_to(b)
	if L < 0.3:
		return null
	var n = KA.kur(id, ad, 1.0, {"boy": Vector3(1, 1, L)})
	KatonLib.put(pj, n, a)
	var d = (b - a) / L
	n.look_at(b, UP if absf(d.y) < 0.98 else Vector3.RIGHT)
	if roll != 0.0:
		n.rotate_object_local(Vector3(0, 0, 1), roll)
	return n


# ================================================================ Konoha Ryūjin
static func konoha_ryujin(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "konoha_ryujin"
	pj.busy(c, 1.0)
	var f = _duz(c.face_dir())
	var at = pj.gp(c.global_position + c.face_dir() * 1.5)
	c.velocity = UP * 14.0
	for p in ["ejder", "goz", "yorunge", "toz"]:
		KA.koy(pj, KA.kur(ID, p, 1.0), at, f)
	KA.iz(pj, ID, at, Vector2(4.8, 4.8), 3.0, f, 0.0, "iz")
	pj.after(0.15, func():
		pj.shake(0.3)
		for e in pj.enemies_near(c, at, 3.0):
			if pj.live(e):
				pj.hit(c, e.global_position + UP, e.radius + 0.4, pj.inf(c, ID, 1.8, {"knock": 2.0, "launch": 16.0, "kind": "heavy"})))
	Sfx.play("whoosh", at, 0.7)


# ================================================================ Bakuton: Bōgyojutsu
static func bakuton_bogyo(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "bakuton_bogyo"
	pj.busy(c, 0.4)
	var k = KA.kur(ID, "kalkan", 1.0, {"omur": 5.0, "sonme": 0.3})
	c.add_child(k)
	k.position = UP * 0.9
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(5.0, 0.15, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		for e in pj.enemies_near(c_can, c_can.global_position, 1.8):
			if pj.live(e):
				var v = e.global_position - c_can.global_position
				v.y = 0
				KA.koy(pj, KA.kur(ID, "patlama", 0.8), e.global_position + UP, _duz(v))
				pj.hit(c_can, e.global_position + UP, e.radius + 0.4, pj.inf(c_can, ID, 0.6, {"knock": 14.0, "launch": 3.0, "kind": "heavy", "element": "bakuton", "dir": v.normalized()})), Callable())
	Sfx.play("boom", c.global_position, 1.4)


# ================================================================ Bijū Hachimaki
static func biju_hachimaki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "biju_hachimaki"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 14.0)
	if not tt:
		return
	for k in 4:
		var a = TAU * k / 4.0
		var from = c.global_position + Vector3(cos(a), 1.0, sin(a)) * 0.8
		_hat(pj, ID, "uzan", from, tt.global_position + UP * (0.6 + k * 0.3), a)
	pj.after(0.35, func():
		if pj.live(tt):
			var s = KA.kur(ID, "sar", 1.0)
			tt.add_child(s)
			s.position = Vector3.ZERO)
	pj.after(0.6, func():
		if pj.live(tt):
			if tt.has_method("apply_status"):
				tt.apply_status("bind", 1.0)
			KA.koy(pj, KA.kur(ID, "sik", 1.0), tt.global_position + UP, _duz(tt.global_position - c.global_position))
			pj.shake(0.3)
			pj.hit(c, tt.global_position + UP, tt.radius + 0.4, pj.inf(c, ID, 2.2, {"knock": 20.0, "launch": 8.0, "kind": "heavy"})))
	Sfx.play("roar", c.global_position, 1.0)


# ================================================================ Takigakure no Senpū
static func takigakure_no_senpu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "takigakure_no_senpu"
	var tt = pj.tg(c, t, 6.0)
	pj._jump_at(c, tt, 5.0, 6.0 if tt else 2.0)
	pj.busy(c, 0.9)
	for k in 5:
		pj.after(0.15 + k * 0.1, func():
			if not pj.live(c):
				return
			var at = c.global_position + UP * 0.6
			var dn = KA.koy(pj, KA.kur(ID, "donus", 1.0), at, _duz(c.face_dir()))
			dn.rotate_object_local(Vector3(0, 1, 0), k * 1.3)
			pj.hit(c, at, 2.0, pj.inf(c, ID, 0.35, {"knock": 4.0, "kind": "heavy"})))
	pj.after(0.7, func():
		if pj.live(c):
			var g = pj.gp(c.global_position)
			var f = _duz(c.face_dir())
			KA.koy(pj, KA.kur(ID, "inis", 1.0), g, f)
			KA.koy(pj, KA.kur(ID, "plaka", 1.0), g, f)
			KA.iz(pj, ID, g, Vector2(4.4, 4.4), 3.0, f, 0.0, "iz")
			pj.shake(0.3))
	Sfx.play("whoosh", c.global_position, 1.3)


# ================================================================ Uzumaki Nisen Rendan
static func uzumaki_nisen_rendan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "uzumaki_nisen_rendan"
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 18.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + c.face_dir() * 8.0)
	for k in 16:
		pj.after(k * 0.06, func():
			var a = randf() * TAU
			var p = pj.gp(at + Vector3(cos(a), 0, sin(a)) * randf_range(4.0, 8.0))
			var hedef = at + Vector3(randf_range(-0.6, 0.6), 0.3 + randf() * 0.8, randf_range(-0.6, 0.6))
			if k % 2 == 0:
				KA.koy(pj, KA.kur(ID, "pof", 0.8), p + UP, _duz(at - p))
			if is_instance_valid(c):
				var cl = pj.decoy(c, p, 0.5)
				if cl:
					var tw = cl.create_tween()
					tw.tween_property(cl, "global_position", hedef, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
					tw.tween_callback(func():
						KA.koy(pj, KA.kur(ID, "vurus", 0.8), hedef + UP * 0.6, _duz(hedef - p)))
					tw.tween_interval(0.15)
					tw.tween_callback(func():
						if is_instance_valid(cl):
							KA.koy(pj, KA.kur(ID, "pof", 0.7), cl.global_position + UP, _duz(hedef - p))
							cl.queue_free())
			_hat(pj, ID, "hiz", p, hedef)
			if is_instance_valid(c):
				pj.hit(c, at + UP, 1.8, pj.inf(c, ID, 0.2, {"knock": 1.5, "kind": "light"})))
	pj.after(1.0, func():
		KA.koy(pj, KA.kur(ID, "yigin", 1.0), at, Vector3.FORWARD)
		KA.koy(pj, KA.kur(ID, "toz", 1.0), at, Vector3.FORWARD)
		KA.iz(pj, ID, at, Vector2(6.8, 6.8), 3.0, Vector3.ZERO, 0.0, "iz")
		pj.shake(0.4))
	Sfx.play("whoosh", c.global_position, 1.2)
