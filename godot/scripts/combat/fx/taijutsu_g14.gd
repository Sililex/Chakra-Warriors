extends RefCounted
## Taijutsu grup 14. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_14.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre eski kayıttakiyle aynı (p_koyubi_kogeki, p_atama_hatto, StrikeFX.kakuran_taijutsu / konoha_daisenko,
## TaijutsuFXB.daburu_dainamikku_entori); yalnız görünüş yeni. Gölge klon gerçek beden kopyası (decoy).

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


## yol boyunca uzayan parça (Blender +Y 0..1 → a'dan b'ye)
static func _hat(pj: Node, id: String, ad: String, a: Vector3, b: Vector3) -> Node3D:
	var L = a.distance_to(b)
	if L < 0.3:
		return null
	var n = KA.kur(id, ad, 1.0, {"boy": Vector3(1, 1, L)})
	KatonLib.put(pj, n, a)
	var d = (b - a) / L
	n.look_at(b, UP if absf(d.y) < 0.98 else Vector3.RIGHT)
	return n


## bedene bağlı parça (yüzü yon'e bakar, beden ölünce / süre dolunca söner)
static func _uzerinde(c: Node3D, id: String, ad: String, sn: float, yuk: float, yon: Vector3) -> Node3D:
	var n = KA.kur(id, ad, 1.0, {"omur": sn, "sonme": 0.12})
	n.top_level = false
	c.add_child(n)
	n.position = UP * yuk
	n.look_at(c.global_position + UP * yuk + _duz(yon), UP)
	return n


# ================================================================ Koyubi Kōgeki
static func koyubi_kogeki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "koyubi_kogeki"
	var tt = pj.tg(c, t, 6.0)
	pj._jump_at(c, tt, 0.0, 10.0 if tt else 2.0)
	pj.busy(c, 0.6)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		pj.anim(c, "cross", 1.8)
		var f = _duz(c.face_dir())
		var at = c.global_position + UP * 1.2 + f * 1.1
		KA.koy(pj, KA.kur(ID, "durtu", 1.0), at, f)
		var g = pj.gp(c.global_position)
		KA.koy(pj, KA.kur(ID, "levha", 1.0), g, f)
		KA.iz(pj, ID, g, Vector2(5.2, 5.2), 3.0, f, 0.0, "iz")
		pj.shake(0.4)
		for e in pj.mhit(c, at, 1.8, pj.inf(c, ID, 2.0, {"knock": 28.0, "launch": 5.0, "kind": "heavy", "stun": 0.8})):
			if pj.live(e):
				_uzerinde(e, ID, "kuyruk", 0.8, 1.0, f)   # ref: uçan hedefi saran yeşil parıltı
		Sfx.play("boom", at, 1.0))


# ================================================================ Atama Hattō
static func atama_hatto(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "atama_hatto"
	var tt = pj.tg(c, t, 7.0)
	pj._jump_at(c, tt, 1.0, 12.0 if tt else 3.0)
	pj.busy(c, 0.6)
	var ba = pj.bone_attach(c, "Head")
	if ba:
		var o = KA.kur(ID, "ortu", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.55, "sonme": 0.12})
		ba.add_child(o)
		pj.free_after(0.7, ba)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var at = c.global_position + UP * 1.6 + c.face_dir() * 0.9
		KA.koy(pj, KA.kur(ID, "carpma", 1.0), at, _duz(c.face_dir()))
		pj.shake(0.3)
		pj.mhit(c, at, 1.6, pj.inf(c, ID, 1.4, {"knock": 14.0, "kind": "heavy", "stun": 1.2}))
		Sfx.play("punch", at, 0.7))


# ================================================================ Kakuran Taijutsu
static func kakuran_taijutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kakuran_taijutsu"
	var tt = pj.tg(c, t, 8.0)
	pj.busy(c, 0.9)
	if not tt:
		return
	for k in 3:
		pj.after(0.1 + k * 0.18, func():
			if not pj.live(c) or not pj.live(tt):
				return
			var a = randf() * TAU
			var from = c.global_position
			c.global_position = pj.gp(tt.global_position + Vector3(cos(a), 0, sin(a)) * 1.6)
			_hat(pj, ID, "hat", from, c.global_position)
			KA.koy(pj, KA.kur(ID, "toz", 1.0), pj.gp(from), _duz(c.global_position - from))
			var v = tt.global_position - c.global_position
			c.facing = atan2(-v.x, -v.z)
			KA.koy(pj, KA.kur(ID, "darbe", 1.0), tt.global_position + UP, _duz(v))
			pj.hit(c, tt.global_position + UP, tt.radius + 0.4, pj.inf(c, ID, 0.45, {"knock": 3.0, "kind": "heavy"})))
	Sfx.play("whoosh", c.global_position, 1.5)


# ================================================================ Daburu Dainamikku Entorī
static func daburu_dainamikku_entori(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "daburu_dainamikku_entori"
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 0.8)
	pj._jump_at(c, tt, 2.0, 16.0 if tt else 4.0)
	var f = c.face_dir()
	var side = f.cross(UP)
	# gölge klon: gerçek beden kopyası yanında belirir ve birlikte uçar
	var clone = pj.decoy(c, pj.gp(c.global_position + side * 1.5), 0.62)
	_uzerinde(c, ID, "hiz", 0.35, 1.0, f)
	if clone:
		_uzerinde(clone, ID, "hiz", 0.35, 1.0, f)
		var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
		var clone_kutu := [clone]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		clone.create_tween().tween_method(func(k: float) -> void:
			var clone_can = VFX.canli(clone_kutu)
			var c_g: Node3D = VFX.canli(c_k)
			if is_instance_valid(c_g) and is_instance_valid(clone_can):
				clone_can.global_position = c_g.global_position + side * lerpf(1.5, 1.0, k), 0.0, 1.0, 0.3)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var fd = c.face_dir()
		var at = c.global_position + UP + fd * 1.0
		KA.koy(pj, KA.kur(ID, "tekme", 1.0), at, _duz(fd))   # Blender +X tarafı (ikinci tekme) klonun yanına düşer
		var g = pj.gp(at)
		if at.y - g.y < 2.5:
			KA.iz(pj, ID, g, Vector2(3.4, 3.4), 2.5, _duz(fd), 0.0, "iz")
			KA.koy(pj, KA.kur(ID, "toz", 1.0), g, _duz(fd))
		pj.shake(0.375)
		pj.shake(0.25)
		pj.hit(c, at, 2.2, pj.inf(c, ID, 1.6, {"knock": 20.0, "launch": 3.0, "kind": "heavy"}))
		Sfx.play("punch", at, 0.8)
		pj.after(0.25, func():
			if is_instance_valid(clone):
				clone.queue_free()))


# ================================================================ Konoha Daisenkō
static func konoha_daisenko(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "konoha_daisenko"
	pj.busy(c, 0.6)
	var d = pj.fwd(c, t)
	var a = c.global_position
	var b = pj.gp(a + d * 14.0)
	_hat(pj, ID, "cakim", a, b)
	var tz = _hat(pj, ID, "toz", pj.gp(a), b)
	if tz:
		tz.look_at(b, UP)
	var mid = pj.gp(a.lerp(b, 0.5))
	KA.iz(pj, ID, mid, Vector2(2.4, 14.0), 3.0, _duz(d), 0.0, "iz")
	c.global_position = b
	pj.after(0.1, func():
		for e in pj.enemies_near(c, a.lerp(b, 0.5), 8.0):
			if pj.live(e):
				KA.koy(pj, KA.kur(ID, "x_kesik", 1.0), e.global_position + UP, _duz(d))
				pj.hit(c, e.global_position + UP, e.radius + 0.4, pj.inf(c, ID, 1.6, {"knock": 10.0, "kind": "heavy", "stun": 0.6})))
	Sfx.play("whoosh", b, 0.8)
