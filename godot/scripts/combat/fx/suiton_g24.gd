extends RefCounted
## Suiton grup 24 — Suien S rütbe: Seisui Ryūjin no Taki. Görünen her şey Blender'dan (plan/blender/suiton/grup24.py; yeşim boya
## madde.py + shaders/suiton). Mekanik ve sayılar eski SuienFX ile aynı (kullanıcı 2026-12-22: "yalnız görüntü ve ses, ad ve mekanik aynı").

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _S():
	return LazyFx.g("SuienFX")


## Gökten hedefin üstüne kutsal su şelalesi iner, yerde havuz açılır (yavaşlatır, ıslatır); havuzdan iki dev su ejderi birbirine
## sarılarak göğe yükselir, tepede buluşur ve alanın ortasına çakılır. Bedel: canın %10'u (öldürmez). Kahraman Suyu ile daha geniş ve güçlü.
static func seisui_ryujin(pj, c: Node3D, t: Node3D) -> void:
	const ID := "seisui_ryujin_no_taki"
	var tt = pj.tg(c, t, 30.0)
	var at: Vector3 = _S()._spot(pj, c, tt, 14.0)
	pj.busy(c, 2.4)
	_S()._face(c, at)
	pj.anim(c, "seal", 2.2)
	var m: float = _S()._mult(c)
	var hero := m > 1.0
	var S := 1.3 if hero else 1.0
	if c.get("hp") != null and c.get("max_hp") != null:
		c.hp = maxf(1.0, c.hp - c.max_hp * 0.1)
	# 1) gökten inen şelale (0 - 0.6 sn açılır, çakılışa dek akar)
	var fall = KA.kur(ID, "selale", S, {"omur": 3.1, "sonme": 0.5})
	KA.koy(pj, fall, at + Vector3.UP * 45.0 * S, Vector3.FORWARD)
	fall.scale = Vector3(S, 0.01, S)
	fall.create_tween().tween_property(fall, "scale", Vector3.ONE * S, 0.6).set_ease(Tween.EASE_IN)
	Sfx.play("water", at, 0.5, 1.0)
	pj.shake(0.15)
	pj.after(0.55, func():   # yerde kutsal havuz
		var pool = KA.kur(ID, "havuz", S, {"omur": 3.0, "sonme": 0.5})
		KA.koy(pj, pool, at, Vector3.FORWARD)
		pool.scale = Vector3(0.1, 1.0, 0.1) * S
		pool.create_tween().tween_property(pool, "scale", Vector3.ONE * S, 0.4).set_ease(Tween.EASE_OUT)
		pj.shake(0.3)
		if not pj.live(c):
			return
		var hits: Array = pj.hit(c, at + Vector3.UP * 1.5, 11.0 * S, pj.inf(c, ID, 0.5 * m, {"knock": 0.0, "kind": "heavy", "element": "suiton"}))
		for e in hits:
			pj.st(e, "wet", 8.0)
			pj.st(e, "slow", 2.5))
	# 2) iki ejder sarmalla yükselir, 3) tepede buluşup ortaya çakılır (0.75 - 2.6 sn)
	pj.after(0.75, func():
		KA.koy(pj, KA.kur(ID, "ejderler", S), at, Vector3.FORWARD)
		Sfx.play("water", at, 0.6, 1.0))
	pj.after(2.1, func(): Sfx.play("charge", at, 0.6, 0.8))
	pj.after(2.55, func():
		if not pj.live(c):
			return
		var R := 14.0 * S
		var hits: Array = pj.hit(c, at + Vector3.UP * 2.0, R, pj.inf(c, ID, 2.3 * m, {"knock": 26.0, "launch": 14.0, "kind": "heavy", "element": "suiton", "hitstop": 0.16}))
		for e in hits:
			pj.st(e, "wet", 8.0)
			pj.st(e, "stun", 0.8 if _S()._big(e) else 1.6)
		pj.shake(0.7)
		KA.koy(pj, KA.kur(ID, "carp", S), at, Vector3.FORWARD)
		KA.iz(pj, ID, at, Vector2(R * 2.0, R * 2.0), 20.0)
		SavasSuyu.bas(at, 14.0)
		Sfx.play("boom", at, 0.6, 1.0)
		Sfx.play("water", at, 0.5, 1.0))
