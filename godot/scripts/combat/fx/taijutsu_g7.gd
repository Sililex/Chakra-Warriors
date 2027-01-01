extends RefCounted
## Taijutsu grup 7. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_7.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre eski kayıttakiyle aynı (TaijutsuFXA.iaigiri / iaido, p_konoha_reppu / daisenpu / shofu); yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP
const LEAF := Color(0.55, 0.85, 0.35)


## silahlı teknik: oyunda o silahın modeli var, onu ele verir (oyuncu kendi silahını tutuyorsa o kalır)
static func _silah(c: Node3D, id: String, sn: float, side := "Right") -> void:
	if c is Player and not Gear.held_ids(Game.profile).is_empty():
		return
	if c.get("model"):
		c.model.hold_temp(id, sn, side)


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _bag(pj: Node, c: Node3D, id: String, ad: String, kemik: String, sn: float) -> Node3D:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return null
	var n = KA.kur(id, ad, 1.0 / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.1})
	ba.add_child(n)
	pj.free_after(sn + 0.15, ba)
	return n


# ================================================================ Iaigiri
static func iaigiri(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "iaigiri"
	var tt = pj.tg(c, t, 10.0)
	var d = pj._face(c, tt)
	pj.busy(c, 0.7)
	_silah(c, "katana", 0.6)
	pj.after(0.12, func():
		if pj.live(c):
			KA.koy(pj, KA.kur(ID, "parilti", 1.0), c.global_position + UP * 1.0 + d.cross(UP).normalized() * 0.25 + d * 0.2, _duz(d)))
	pj.after(0.3, func():
		if not pj.live(c):
			return
		pj.anim(c, "slash_a", 2.2)
		var at = c.global_position + UP * 1.2
		KA.koy(pj, KA.kur(ID, "yay", 1.0), at, _duz(d))
		KA.koy(pj, KA.kur(ID, "toz", 1.0), pj.gp(c.global_position), _duz(d))
		Combat.hit_zone(c, c.global_position, d, 8.0, 60.0, 2.5, pj.inf(c, ID, 2.0, {"knock": 10.0, "kind": "heavy", "bleed": 5.0, "hitstop": 0.12}))
		pj.shake(0.3)
		Sfx.play("clink", at, 0.7))


# ================================================================ Iaidō
static func iaido(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "iaido"
	var tt = pj.tg(c, t, 9.0)
	pj.busy(c, 0.6)
	var d = pj._face(c, tt)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var start = c.global_position
		if c is CharacterBody3D:
			c.global_position = pj.gp(start + d * minf(6.0, start.distance_to(tt.global_position) + 1.2 if tt else 4.0))
		var endp = c.global_position
		var a = start + UP * 1.1
		var b = endp + UP * 1.1
		var ln = a.distance_to(b) + 0.1
		var dirv = (b - a).normalized() if ln > 0.2 else d
		var n = KA.kur(ID, "cizgi", 1.0, {"boy": Vector3(1, 1, ln)})
		KatonLib.put(pj, n, a)
		n.look_at(a + dirv, UP if absf(dirv.y) < 0.98 else Vector3.RIGHT)
		KA.koy(pj, KA.kur(ID, "toz", 1.0, {"boy": Vector3(1, 1, maxf(0.5, start.distance_to(endp)))}), pj.gp(start), _duz(dirv))
		Combat.hit_zone(c, start, d, start.distance_to(c.global_position) + 1.0, 12.0, 2.5, pj.inf(c, ID, 1.8, {"knock": 6.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.12}))
		pj.after(0.25, func():
			KA.koy(pj, KA.kur(ID, "kesik", 1.0), (start + endp) * 0.5 + UP * 1.1, _duz(d))
			pj.shake(0.25)
			Sfx.play("clink", c.global_position, 0.7))
		Sfx.play("whoosh", start, 1.8, 0.6))


# ================================================================ Konoha Reppū
static func konoha_reppu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "konoha_reppu"
	pj.busy(c, 0.6)
	var d = pj._face(c, pj.tg(c, t, 7.0))
	pj.anim(c, "slide", 1.6)
	if c is CharacterBody3D:
		c.velocity = d * 12.0
	KA.koy(pj, KA.kur(ID, "yaprak", 1.0), pj.gp(c.global_position), _duz(d))
	pj.after(0.2, func():
		if not pj.live(c):
			return
		KA.koy(pj, KA.kur(ID, "supur", 1.0), pj.gp(c.global_position), _duz(d))
		for e in pj.mhit(c, c.global_position + d * 1.0 + UP * 0.3, 1.6, pj.inf(c, ID, 0.9, {"knock": 3.0, "kind": "heavy"})):
			pj.st(e, "stun", 1.2)
			Combat.popup_text(e.global_position + UP * 2.0, "Ayağı alındı!", LEAF))
	Sfx.play("whoosh", c.global_position, 1.0, 0.5)


# ================================================================ Konoha Daisenpū
static func konoha_daisenpu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "konoha_daisenpu"
	var tt = pj.tg(c, t, 6.0)
	var d = pj._face(c, tt)
	pj.busy(c, 1.0)
	for k in 3:
		pj.after(k * 0.28, func():
			if not pj.live(c):
				return
			pj._kick_pose(c, 0.22)
			if c is CharacterBody3D:
				c.velocity = d * 5.0 + UP * (3.0 + k * 1.5)
			KA.koy(pj, KA.kur(ID, "tekme", 1.0), c.global_position + UP * k * 0.3, _duz(d))
			if k == 0:
				KA.koy(pj, KA.kur(ID, "hortum", 1.0), pj.gp(c.global_position), _duz(d))
			pj.mhit(c, c.global_position + UP * (1.0 + k * 0.3) + d * 0.8, 2.2, pj.inf(c, ID, 0.6, {"knock": 4.0 + k * 6.0, "launch": 2.0 + k * 2.0, "kind": "heavy"}))
			Sfx.play("punch", c.global_position, 1.2 - k * 0.1))


# ================================================================ Konoha Shōfū
static func konoha_shofu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "konoha_shofu"
	var tt = pj.tg(c, t, 4.0)
	pj._jump_at(c, tt, 0.0, 6.0 if tt else 0.0)
	pj.busy(c, 0.5)
	pj.anim(c, "crouch", 2.0)
	pj.after(0.18, func():
		if not pj.live(c):
			return
		pj._kick_pose(c, 0.3)
		KA.koy(pj, KA.kur(ID, "tekme", 1.0), c.global_position, _duz(c.face_dir()))
		KA.koy(pj, KA.kur(ID, "yaprak", 1.0), pj.gp(c.global_position + c.face_dir() * 0.8), _duz(c.face_dir()))
		pj.mhit(c, c.global_position + c.face_dir() * 0.8 + UP * 0.8, 1.6, pj.inf(c, ID, 1.0, {"knock": 1.0, "launch": 16.0, "kind": "heavy"}))
		Sfx.play("punch", c.global_position, 1.1))
