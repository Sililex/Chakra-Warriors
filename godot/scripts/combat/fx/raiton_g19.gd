extends RefCounted
## Raiton grup 19. Görünen her şey Blender'dan: plan/blender/raiton/grup_t.py (2. tur canlı şimşek dili).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXF / LightningFX) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const TURKUAZ := Color(0.6, 1.0, 0.92)
const MOR := Color(0.6, 0.35, 0.95)
const ALTIN := Color(1.0, 0.85, 0.4)


static func _bag(pj: PathJutsu, c: Node3D, id: String, ad: String, kemik: String, sn: float) -> Node3D:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return null
	var n = KA.kur(id, ad, 1.0 / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.1})
	ba.add_child(n)
	pj.free_after(sn + 0.1, ba)
	return n


# ================================================================ Bashōsen: Rai no Maki (elde Bashōsen şart)
static func bashosen_rai_no_maki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "bashosen_rai_no_maki"
	var d: Vector3 = pj.fwd(c, t)
	var side: Vector3 = d.cross(Vector3.UP).normalized()
	pj.anim(c, "slash_a", 1.2)
	pj.after(0.2, func():
		if pj.live(c):
			KA.koy(pj, KA.kur(ID, "savur"), pj.hand_pos(c, true), d))
	var center := pj.gp(c.global_position + d * 16.0)
	pj.after(0.35, func():
		KA.koy(pj, KA.kur(ID, "tarla", 1.0, {"omur": 4.0, "sonme": 0.3, "dogus": 0.2}), center, d)
		G1._isik(pj, center + Vector3.UP * 2.0, 4.0, 18.0, 4.0, TURKUAZ)
		Sfx.play("thunder", center, 0.7)
		pj.every(4.0, 0.35, func(i, _k):
			for k in 5:
				var p: Vector3 = center + d * randf_range(-11, 11) + side * randf_range(-11, 11)
				var g := pj.gp(p)
				var near = pj.enemies_near(c, center, 13.0)
				if k < 2 and not near.is_empty():
					g = pj.gp(near[(i + k) % near.size()].global_position)
				KA.koy(pj, KA.kur(ID, "dalga"), g, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
				if k == 0:
					KA.iz(pj, ID, g, Vector2(3.2, 3.2), 6.0)
				for e in pj.enemies_near(c, g, 2.4):
					if not pj.live(e):
						continue
					pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.5, pj.inf(c, ID, 0.35, {"element": "raiton", "knock": 2.0, "kind": "light", "hitstop": 0.04}))
					pj.st(e, "stun", 0.6)
					G1._isabet(e, ID, 0.3)
			if i % 2 == 0:
				pj.shake(0.25), Callable()))


# ================================================================ Senpō: Inton Raiha (Altı Yol sennin gücü)
static func senpo_inton_raiha(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "senpo_inton_raiha"
	pj.busy(c, 1.2)
	var d: Vector3 = pj.fwd(c, t)
	pj.anim(c, "cast", 1.4)
	_bag(pj, c, ID, "parmak", "RightHand", 0.9)
	var f = KA.kur(ID, "firtina", 1.0, {"omur": 0.8, "sonme": 0.12})
	KA.koy(pj, f, pj.hand_pos(c, true), d)
	G1._isik(pj, c.global_position + d * 6.0 + Vector3.UP, 6.0, 16.0, 0.8, MOR)
	pj.after(0.25, func():
		for e in Combat.hit_zone(c, c.global_position, d, 18.0, 35.0, 3.0, pj.inf(c, ID, 1.6, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 1.0})):
			if e is Node3D:
				G1._isabet(e, ID, 0.8)
		var g := pj.gp(c.global_position + d * 10.0)
		KA.koy(pj, KA.kur(ID, "yarik"), g, d)
		KA.koy(pj, KA.kur(ID, "kesek"), g, d)
		KA.iz(pj, ID, g, Vector2(6.0, 6.0) * VFX.yog, 10.0, d))
	Sfx.play("lightning", c.global_position, 0.8)


# ================================================================ Senpō: Bishunu (sennin modu)
static func vishnu_senpo_raiton(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "vishnu_senpo_raiton"
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 34.0)
	var at := pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var tp = KA.kur(ID, "topla", 1.0, {"omur": 0.65, "sonme": 0.1})
	c.add_child(tp)
	tp.position = Vector3.UP * 2.0
	G1._isik(pj, c.global_position + Vector3.UP * 2.0, 4.0, 8.0, 0.6, ALTIN)
	pj.after(0.6, func():
		KA.koy(pj, KA.kur(ID, "sutun"), at)
		KA.koy(pj, KA.kur(ID, "kesek"), at)
		KA.iz(pj, ID, at, Vector2(14.0, 14.0) * VFX.yog, 14.0)
		G1._isik(pj, at + Vector3.UP * 4.0, 16.0, 30.0, 0.5, ALTIN)
		for e in pj.hit(c, at + Vector3.UP, 12.0, pj.inf(c, ID, 3.0, {"knock": 16.0, "launch": 8.0, "kind": "heavy", "element": "raiton", "stun": 1.5})):
			if e is Node3D:
				G1._isabet(e, ID, 1.0)
		pj.shake(1.8))
	Sfx.play("thunder", at, 0.6)
