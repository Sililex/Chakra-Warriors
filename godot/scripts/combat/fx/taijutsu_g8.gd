extends RefCounted
## Taijutsu grup 8. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_8.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre eski kayıttakiyle aynı (TaijutsuFXA.konoha_goriki_senpu / konoha_senpu, TaijutsuFXB.chodan_koro / shishi_rendan /
## sennen_goroshi); yalnız görünüş yeni. Sennen Goroshi'nin parmak duruşu (_sg_anim) poz, efekt değil: eski yerinden çağrılır.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


# ================================================================ Konoha Gōriki Senpū
static func konoha_goriki_senpu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "konoha_goriki_senpu"
	var tt = pj.tg(c, t, 6.0)
	var d = pj._face(c, tt)
	pj.busy(c, 1.0)
	for k in 4:
		pj.after(k * 0.2, func():
			if not pj.live(c):
				return
			pj._kick_pose(c, 0.16)
			if c is CharacterBody3D:
				c.velocity = d * 6.0 + UP * (2.0 + k)
			var ctr = c.global_position + UP * 1.0
			var ks = KA.koy(pj, KA.kur(ID, "kasirga", 1.0 + 0.22 * k), ctr, _duz(d).rotated(UP, randf() * TAU))
			ks.rotate_object_local(Vector3.RIGHT, deg_to_rad(-12.0 + k * 8.0))
			var y = KA.koy(pj, KA.kur(ID, "yay", 1.0), ctr, _duz(d))
			y.rotate_object_local(Vector3(0, 0, 1), deg_to_rad(-15.0 + k * 10.0))
			KA.koy(pj, KA.kur(ID, "yaprak", 1.0), c.global_position + UP * 0.6, _duz(d))
			var hs = pj.hit(c, c.global_position + UP * 1.1 + d * 0.9, 2.4, pj.inf(c, ID, 0.55, {"knock": 5.0 + k * 5.0, "launch": 2.0 + k * 1.5, "kind": "heavy"}))
			if not hs.is_empty():
				KA.koy(pj, KA.kur(ID, "vurus", 1.0 + k * 0.2), hs[0].global_position + UP, -_duz(d))
				pj.shake(0.15 + 0.1 * k)
			Sfx.play("whoosh", c.global_position, 1.1 + k * 0.05))


# ================================================================ Konoha Senpū
static func konoha_senpu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "konoha_senpu"
	pj.busy(c, 0.55)
	var tt = pj.tg(c, t, 6.0)
	var d = pj._face(c, tt)
	pj._kick_pose(c, 0.45)
	if c is CharacterBody3D:
		c.velocity = d * (8.0 if tt else 3.0) + UP * 4.0
	var ctr = c.global_position + UP * 1.1
	var gv = KA.kur(ID, "girdap", 1.0)   # bedeni saran yaprak girdabı (bedenle gider)
	c.add_child(gv)
	KA.koy(pj, KA.kur(ID, "supur", 1.0), pj.gp(c.global_position), _duz(d))
	pj.after(0.04, func():
		if pj.live(c):
			KA.koy(pj, KA.kur(ID, "yay", 1.0), c.global_position + UP * 1.0, _duz(d)))
	Sfx.play("whoosh", ctr, 1.2, 0.6)
	pj.after(0.15, func():
		if pj.live(c):
			var hs = pj.hit(c, c.global_position + UP * 1.1, 2.4, pj.inf(c, ID, 1.1, {"knock": 12.0, "launch": 3.0, "kind": "heavy"}))
			if not hs.is_empty():
				KA.koy(pj, KA.kur(ID, "vurus", 1.0), hs[0].global_position + UP, -_duz(d))
				pj.shake(0.2))


# ================================================================ Chōdan Kōro
static func chodan_koro(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "chodan_koro"
	var tt = pj.tg(c, t, 18.0)
	var d = pj._jump_at(c, tt, 14.0, 8.0 if tt else 2.0)
	pj.busy(c, 1.4)
	var shell = KA.kur(ID, "kabuk", 1.0, {"omur": 99.0, "dogus": 0.16})
	c.add_child(shell)
	shell.position = UP * 1.0
	shell.look_at(shell.global_position + _duz(d), UP)
	var g0 = pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "kalkis", 1.0), g0, _duz(d))
	pj.after(0.7, func():
		if not pj.live(c):
			return
		if c is CharacterBody3D:
			c.velocity = d * 4.0 + Vector3.DOWN * 30.0
		KA.koy(pj, KA.kur(ID, "dusus", 1.0), c.global_position + UP * 1.2, _duz(d))
		pj.after(0.15, func():
			if is_instance_valid(shell):
				shell.queue_free()
			if not is_instance_valid(c):
				return
			var at = pj.gp(c.global_position)
			KA.koy(pj, KA.kur(ID, "carpma", 1.0), at, _duz(d))
			KA.iz(pj, ID, at, Vector2(16.0, 16.0), 3.5, Vector3.ZERO, 0.0, "iz")
			pj.hit(c, at + UP, 6.0, pj.inf(c, ID, 2.2, {"knock": 16.0, "launch": 7.0, "kind": "heavy", "hitstop": 0.1}))
			pj.shake(1.2)))
	Sfx.play("whoosh", c.global_position, 0.6)


# ================================================================ Shishi Rendan
static func shishi_rendan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "shishi_rendan"
	var tt = pj.tg(c, t, 5.0)
	pj.busy(c, 1.6)
	pj._face(c, tt)
	pj._kick_pose(c, 0.25)
	if tt == null:   # hedef yok: tekme, sıçrayış, havada yumruk serisi, topuk inişi (boşa)
		pj.after(0.25, func():
			if not pj.live(c):
				return
			pj._jump_at(c, null, 11.0, 3.0)
			for k in 3:
				pj.after(0.08 + k * 0.14, func():
					if pj.live(c):
						pj.anim(c, ["jab", "cross", "hook"][k], 2.6))
			pj.after(0.55, func():
				if pj.live(c):
					pj._kick_pose(c, 0.3)
					if c is CharacterBody3D:
						c.velocity.y = -16.0
					pj.hit(c, c.global_position + c.face_dir(), 1.5, pj.inf(c, ID, 0.9, {"knock": 6.0, "kind": "heavy"}))))
		return
	tt.take_hit(pj.inf(c, ID, 0.4, {"knock": 0.0, "launch": 14.0, "kind": "heavy"}))
	var p0 = tt.global_position
	KA.koy(pj, KA.kur(ID, "yukari", 1.0), p0, _duz(c.face_dir()))
	pj.after(0.3, func():
		if not pj.live(c) or not pj.live(tt):
			return
		var from = c.global_position
		c.global_position = tt.global_position - c.face_dir() * 0.8 - UP * 0.4
		# Kage Buyō: yaprağın gölgesi gibi peşinden çıkar — aradaki yolda koyu gölge şeritleri
		var yol: Vector3 = c.global_position - from
		if yol.length() > 0.3:
			var g = KA.kur(ID, "golge", 1.0, {"boy": Vector3(1, 1, yol.length())})
			KatonLib.put(pj, g, from)
			g.look_at(from + yol, UP if absf(yol.normalized().y) < 0.98 else Vector3.RIGHT)
		for k in 3:
			pj.after(k * 0.12, func():
				if pj.live(tt):
					pj._kick_pose(c, 0.1)
					tt.take_hit(pj.inf(c, ID, 0.35, {"knock": 0.0, "launch": 2.0, "kind": "light"}))
					if is_instance_valid(c):
						KA.koy(pj, KA.kur(ID, "tekme", 0.8), tt.global_position + UP * (0.8 + k * 0.2), -_duz(c.face_dir())))
		pj.after(0.45, func():
			if pj.live(tt):
				pj.anim(c, "hook", 1.4)
				tt.take_hit(pj.inf(c, ID, 1.4, {"knock": 4.0, "launch": -22.0, "kind": "heavy"}))
				Combat.popup_text(tt.global_position + UP * 2.0, "Shishi Rendan!", Color(1, 0.6, 0.3))
				KA.koy(pj, KA.kur(ID, "asagi", 1.0), tt.global_position + UP * 1.0, _duz(c.face_dir()))
				pj.after(0.3, func():
					if pj.live(tt):
						var gq: Vector3 = pj.gp(tt.global_position)
						KA.koy(pj, KA.kur(ID, "yer", 1.0), gq)
						KA.iz(pj, ID, gq, Vector2(4.8, 4.8), 3.0, Vector3.ZERO, 0.0, "iz")
						pj.shake(0.6)
						Sfx.play("hit_heavy", tt.global_position, 0.8))))


# ================================================================ Sennen Goroshi
static func sennen_goroshi(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "sennen_goroshi"
	var tt = pj.tg(c, t, 10.0)
	if tt == null:
		if c is Player:
			Hud.msg("Arkasına geçecek hedef yok", Color(1, 0.7, 0.5))
		return
	pj.busy(c, 1.05)
	KA.koy(pj, KA.kur(ID, "pof", 1.0), c.global_position + UP)
	var away = (tt.global_position - c.global_position)
	away.y = 0
	c.global_position = pj.gp(tt.global_position + away.normalized() * 0.8)   # uzanan parmaklar hedefe değsin
	if c is Player:
		c.combat.face_to(tt)
	pj.anim(c, "idle", 1.0)
	LazyFx.g("TaijutsuFXB")._sg_anim(c, 0.45)   # kenetli parmak duruşu (poz)
	Combat.popup_text(c.global_position + UP * 2.2, "Bin Yıllık Ölüm!!", Color(1, 0.6, 0.7))
	KA.koy(pj, KA.kur(ID, "pof", 0.75), c.global_position + UP * 0.9)
	KA.koy(pj, KA.kur(ID, "cizgi", 1.0), c.global_position + UP * 0.85 + c.face_dir() * 0.45)
	pj.after(0.5, func():
		if not pj.live(tt) or not pj.live(c):
			return
		tt.take_hit(pj.inf(c, ID, 0.8, {"knock": 2.0, "launch": 14.0, "kind": "heavy"}))
		pj.st(tt, "stun", 1.5)
		var pp = tt.global_position + UP * 0.9
		KA.koy(pj, KA.kur(ID, "yildiz", 1.0), pp, -_duz(c.face_dir()))
		var rk = KA.kur(ID, "roket", 1.0, {"omur": 0.45, "sonme": 0.1})   # roket gibi fırlar: altında yeşil hız çizgileri
		tt.add_child(rk)
		rk.position = UP * 0.3
		Sfx.play("punch", tt.global_position, 1.4))
