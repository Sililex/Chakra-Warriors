extends RefCounted
## Taijutsu grup 19. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_19.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre, şart eski kayıttakiyle aynı (FinalFX3.formation_ino_shika_cho, AkijugoFXA.nikudan_yoyo,
## p_shinken_shirahadori + Combat.shirahadori_catch, TenroClanFX.kusakage_happasho); yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


## a'dan b'ye uzanan parça; döndürülen düğüm her kare _ger ile yeniden gerilebilir
static func _ger(n: Node3D, a: Vector3, b: Vector3) -> void:
	if not is_instance_valid(n):
		return
	var L = maxf(0.05, a.distance_to(b))
	n.global_position = a
	n.mi.scale = Vector3(1, 1, L)
	var d = (b - a) / L
	n.look_at(b, UP if absf(d.y) < 0.98 else Vector3.RIGHT)


static func _hat(pj: Node, id: String, ad: String, a: Vector3, b: Vector3, o := {}) -> Node3D:
	var n = KA.kur(id, ad, 1.0, o)
	KatonLib.put(pj, n, a)
	_ger(n, a, b)
	return n


# ================================================================ Fōmēshon Ino–Shika–Chō
static func formation_ino_shika_cho(pj, c: Node3D, t: Node3D) -> void:
	const ID := "formation_ino_shika_cho"
	var clan = String(Game.profile.get("clan", "")) if c is Player else String(c.get("arch").get("clan", "")) if c.get("arch") is Dictionary else ""
	if not clan in ["yamanaka", "nara", "akimichi"]:
		if c is Player:
			Hud.msg("Ino–Shika–Chō düzeni yalnız Yamanaka, Nara ya da Akimichi klanından biri yapabilir.", Color(1.0, 0.7, 0.4))
		return
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 1.6)
	if tt == null:
		return
	var at = tt.global_position
	var d = pj.fwd(c, tt)
	var sd = d.cross(UP).normalized()
	for sx in [-1.0, 1.0]:
		var q = pj.gp(c.global_position + sd * sx * 2.0)
		KA.koy(pj, KA.kur(ID, "gelis", 1.0), q, _duz(d))
		pj.decoy(c, q, 1.8)
	# gölge bağı: kullanıcının ayağından hedefin gölgesine yerde kara şerit + hedefin çevresinde halka
	var g0 = pj.gp(c.global_position) + UP * 0.02
	_hat(pj, ID, "golge", g0, pj.gp(at) + UP * 0.02, {"omur": 1.5, "sonme": 0.2})
	var bg = KA.kur(ID, "bag", 1.0, {"omur": 1.5, "sonme": 0.2})
	KatonLib.put(pj, bg, pj.gp(at) + UP * 0.02)
	pj.st(tt, "bind", 1.5)
	Combat.popup_text(at + UP * 2.4, "Kagemane!", Color(0.6, 0.6, 0.7))
	pj.after(0.45, func():
		if pj.live(tt):
			pj.st(tt, "stun", 1.0)
			_hat(pj, ID, "zihin", c.global_position + UP * 1.6, tt.global_position + UP * 1.6)
			Combat.popup_text(tt.global_position + UP * 2.6, "Shinranshin!", Color(1.0, 0.85, 0.4)))
	pj.after(0.95, func():
		if not pj.live(tt) or not pj.live(c):
			return
		var fm = Node3D.new()
		fm.add_child(KA.kur(ID, "yumruk", 1.0, {"omur": 0.6, "sonme": 0.1}))
		fm.add_child(KA.kur(ID, "sargi", 1.0, {"omur": 0.6, "sonme": 0.1}))
		pj.get_tree().current_scene.add_child(fm)
		fm.global_position = tt.global_position + UP * 7.0
		fm.rotation.y = atan2(-d.x, -d.z)
		var tw = fm.create_tween()
		tw.tween_property(fm, "global_position", tt.global_position + UP * 1.0, 0.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_callback(func():
			if pj.live(tt):
				tt.take_hit(pj.inf(c, ID, 2.2, {"knock": 8.0, "launch": -6.0, "kind": "heavy", "pierce_guard": true, "hitstop": 0.12}))
			KA.koy(pj, KA.kur(ID, "carpma", 1.0), pj.gp(at), _duz(d))
			KA.iz(pj, ID, pj.gp(at), Vector2(7.6, 7.6), 4.0, _duz(d), 0.0, "iz")
			pj.shake(0.8))
		tw.tween_interval(0.3)
		tw.tween_callback(fm.queue_free))


# ================================================================ Nikudan Yōyō
static func nikudan_yoyo(pj, c: Node3D, t: Node3D) -> void:
	const ID := "nikudan_yoyo"
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 2.0)
	if tt == null:
		return
	var ball = KA.kur(ID, "top", 1.0, {"omur": 2.2})
	pj.get_tree().current_scene.add_child(ball)
	var home = c.global_position + UP * 2.0
	ball.global_position = home
	if c.get("model"):
		c.model.visible = false
	var ip = _hat(pj, ID, "ip", home, home + UP * 0.1, {"omur": 2.2})
	var ball_kutu := [ball]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(2.0, 1.0 / 60.0, func(_i, _k):
		var ball_can = VFX.canli(ball_kutu)
		if is_instance_valid(ball_can):
			_ger(ip, home, ball_can.global_position), Callable())
	Sfx.play("th_growth", c.global_position, 0.9)
	var tw = ball.create_tween()
	for k in 3:
		var tgt_p = func(): return (tt.global_position + UP * 1.6) if pj.live(tt) else home
		var ball_kutu2 := [ball]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		tw.tween_method(func(u: float):
			var ball_can = VFX.canli(ball_kutu2)
			if is_instance_valid(ball_can):
				ball_can.global_position = home.lerp(tgt_p.call(), u)
				ball_can.look_at(ball_can.global_position + _duz(tgt_p.call() - home), UP), 0.0, 1.0, 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_callback(func():
			if pj.live(tt):
				tt.take_hit(pj.inf(c, ID, 0.8, {"knock": 9.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.06}))
				KA.koy(pj, KA.kur(ID, "carpma", 1.0), pj.gp(tt.global_position), _duz(tt.global_position - home))
				Sfx.play("hit_heavy", tt.global_position, 0.8))
		var ball_kutu3 := [ball]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		tw.tween_method(func(u: float):
			var ball_can = VFX.canli(ball_kutu3)
			if is_instance_valid(ball_can):
				ball_can.global_position = tgt_p.call().lerp(home, u)
				ball_can.look_at(ball_can.global_position + _duz(home - tgt_p.call()), UP), 0.0, 1.0, 0.3).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_callback(func():
		if is_instance_valid(ball):
			ball.queue_free()
		if is_instance_valid(ip):
			ip.queue_free()
		if pj.live(c) and c.get("model"):
			c.model.visible = true
		KA.koy(pj, KA.kur(ID, "donus", 1.0), pj.gp(home), Vector3.FORWARD))


# ================================================================ Shinken Shirahadori (yakalama anı Combat.shirahadori_catch'ten çağrılır)
static func shirahadori_yakala(target: Node3D) -> void:
	var pj = LazyFx.g("PathJutsu").get_pinst()
	if pj == null or not is_instance_valid(target):
		return
	var yon := Vector3.FORWARD
	if target.has_method("face_dir"):
		yon = _duz(target.face_dir())
	KA.koy(pj, KA.kur("shinken_shirahadori", "yakala", 1.0), target.global_position + UP * 1.3 + yon * 0.35, yon)


# ================================================================ Kusakage-ryū Happa Shō
static func kusakage_happasho(pj, c: Node3D, t: Node3D) -> void:
	const ID := "kusakage_happasho"
	var tt = pj.tg(c, t, 10.0)
	if tt == null or not pj.live(tt):
		if c is Player:
			Hud.msg(LazyFx.g("Lang").t("Happa Shō: vuracak kimse yok (yakın menzil)."), Color(1.0, 0.8, 0.5))
		return
	pj.busy(c, 1.4)
	var m: float = Jutsu._mult(c)
	var others: Array = []
	for e in pj.enemies_near(c, c.global_position, 7.0):
		if e != tt and others.size() < 3:
			others.append(e)
	var seq: Array = others + [tt, tt, tt]
	var moves := ["jab", "kick", "cross", "hook", "kick", "cross"]
	for k in seq.size():
		var e: Node3D = seq[k]
		var last: bool = k == seq.size() - 1
		pj.after(0.05 + k * 0.17, func():
			if not pj.live(c) or not pj.live(e):
				return
			var to: Vector3 = e.global_position - c.global_position
			to.y = 0.0
			var side: Vector3 = to.normalized().cross(UP) * (0.7 if k % 2 == 0 else -0.7)
			var stop: Vector3 = e.global_position - to.normalized() * 1.05 + side
			var from := c.global_position
			var tw := c.create_tween()
			tw.tween_property(c, "global_position", Vector3(stop.x, c.global_position.y, stop.z), 0.07)
			_hat(pj, ID, "adim", from, Vector3(stop.x, from.y, stop.z))
			if c.has_method("face_to"):
				c.face_to(e.global_position)
			pj.anim(c, "push" if last else moves[k % moves.size()], 3.0 if not last else 2.0)
			var fw: Vector3 = to.normalized() if to.length() > 0.01 else Vector3.FORWARD
			var at: Vector3 = e.global_position + UP * (1.3 if not moves[k % moves.size()] == "kick" or last else 0.8)
			if last:
				var neck: Vector3 = e.global_position + UP * 1.45
				KA.koy(pj, KA.kur(ID, "nokta", 1.0), neck - fw * 0.3, fw)
				pj.hit(c, neck, 1.2, pj.inf(c, ID, 0.6 * m, {"knock": 14.0, "launch": 3.5, "kind": "heavy", "hitstop": 0.1, "melee": true, "dir": fw}))
				var big: bool = float(e.get("size") if e.get("size") != null else 1.0) >= 2.0
				if pj.live(e):
					pj.st(e, "stun", 1.2 if big else 2.6)
					Combat.popup_text(e.global_position + UP * 2.4, LazyFx.g("Lang").t("Baskı noktası!"), Color(0.8, 0.9, 1.0))
				Sfx.play("hit_heavy", neck, 1.0, 0.8)
				pj.shake(0.25)
			else:
				KA.koy(pj, KA.kur(ID, "darbe", 1.0), at - fw * 0.3, fw)
				pj.hit(c, at, 1.2, pj.inf(c, ID, 0.18 * m, {"knock": 9.0, "launch": 2.0, "kind": "heavy", "hitstop": 0.03, "melee": true, "dir": fw}))
				Sfx.play("punch", at, randf_range(1.0, 1.3), 0.6))
