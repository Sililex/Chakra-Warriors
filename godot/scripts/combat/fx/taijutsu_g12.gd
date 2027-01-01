extends RefCounted
## Taijutsu grup 12. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_12.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre eski kayıttakiyle aynı (p_hakke_sanjuni_sho / p_hakke_hyakunijuhachi_sho + ClanJutsu._hakke, ClanFX.hakke_hasangeki,
## FinalFX0.funato_iso_ryodan); yalnız görünüş yeni. Byakugan (göz) ve kıskaç (çağrılan model) karakterin kendi parçası, efekt değil.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _bag(pj: Node, c: Node3D, id: String, ad: String, kemik: String, sn: float) -> Node3D:
	var ba = pj.bone_attach(c, kemik)
	if ba == null:
		return null
	var n = KA.kur(id, ad, 1.0 / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.15})
	ba.add_child(n)
	pj.free_after(sn + 0.2, ba)
	return n


## Hakke diyagramı: yerde açılır, çeyrek tur döner, genişleyip kaybolur
static func _alan(pj: PathJutsu, id: String, center: Vector3, r: float, dur: float) -> void:
	var root = Node3D.new()
	pj.get_tree().current_scene.add_child(root)
	root.global_position = Vector3(center.x, maxf(pj.gp(center).y, center.y), center.z) + UP * 0.05
	root.add_child(KA.kur(id, "alan", r, {"omur": dur + 0.5, "sonme": 0.15}))
	root.scale = Vector3(0.05, 1, 0.05)
	var tw = root.create_tween()
	tw.tween_property(root, "scale", Vector3.ONE, 0.25).set_trans(Tween.TRANS_BACK)
	tw.parallel().tween_property(root, "rotation:y", PI * 0.25, dur)
	tw.tween_property(root, "scale", Vector3(1.2, 1, 1.2), 0.2)
	tw.tween_callback(root.queue_free)


## ClanJutsu._hakke'nin birebir kopyası (yalnız görünüş Blender parçası)
static func _hakke(pj: PathJutsu, c: Node3D, t: Node3D, id: String, strikes: int, r: float, seal_dur: float, all_in_circle: bool) -> void:
	var tt = pj.tg(c, t, 9.0)
	if tt == null:
		Hud.msg("Sekiz Trigram: hedef en fazla 9 metrede olmalı", Color(0.8, 0.9, 1))
		return
	var center = pj.gp((c.global_position + tt.global_position) * 0.5)
	pj._byakugan_on(c, 1.0 + strikes * 0.012)
	KA.koy(pj, KA.kur(id, "dalga", r * 1.5), center)
	if c is Player:
		VFX.cinematic(c, 1.5, 0.4)
	c.global_position = pj.gp(tt.global_position - (tt.global_position - c.global_position).normalized() * (tt.radius + 1.0))
	if c is Player:
		c.combat.face_to(tt)
		c.combat.invuln = 0.4 + strikes * 0.012
	pj.busy(c, 0.4 + strikes * 0.012)
	var victims = pj.enemies_near(c, center, r) if all_in_circle else [tt]
	if not tt in victims:
		victims.append(tt)
	for v in victims:
		pj.st(v, "stun", 0.4 + strikes * 0.012)
	var per = maxi(1, strikes / 16)
	pj.every(strikes / per * 0.03, 0.03, func(i, _k):
		var v = victims[i % victims.size()]
		if not pj.live(v):
			return
		pj.anim(c, ["jab", "cross"][i % 2], 3.2)
		var pt = v.global_position + UP * randf_range(0.7, v.height - 0.2) + Vector3(randf_range(-0.2, 0.2), 0, randf_range(-0.2, 0.2))
		KA.koy(pj, KA.kur(id, "avuc", 0.7 + float(strikes) / 160.0), pt, _duz(pt - c.global_position))
		var hp = Jutsu._hand(c) if i % 2 == 0 else c.global_position + UP * 1.2 + c.global_transform.basis.x * 0.25   # avuçtan tenketsuya ince chakra izi (ardıl görüntülerle)
		var dv = pt - hp
		if dv.length() > 0.2:
			KA.koy(pj, KA.kur(id, "serit", 1.0, {"boy": Vector3(1, 1, dv.length())}), hp, dv.normalized())
		pj.hit(c, pt, 0.9, pj.inf(c, id, 1.2 / (strikes / per), {"knock": 0.2, "kind": "light", "hitstop": 0.0}))
		if i % 4 == 0:
			Combat.popup_text(pt + UP * 0.6, "%d" % mini(strikes, (i + 1) * per * 2), Color(0.8, 0.9, 1))
			Sfx.play("punch", pt, 1.4), func():
		for v in victims:
			if pj.live(v):
				pj.hit(c, v.global_position + UP, 1.4, pj.inf(c, id, 0.8, {"knock": 16.0, "launch": 4.0, "kind": "heavy", "hitstop": 0.1}))
				pj.seal_points(v, seal_dur)
				pj.st(v, "slow", seal_dur * 0.5)   # kanon: tenketsu kapanınca hareket etmek de zorlaşır
				KA.koy(pj, KA.kur(id, "son", 1.0), v.global_position + UP * 1.1, _duz(v.global_position - c.global_position))
		KA.koy(pj, KA.kur(id, "dalga", r * 1.7), center)
		Combat.popup_text(center + UP * 3.2, "%d AVUÇ!" % strikes, Color(0.75, 0.9, 1.0))
		pj.shake(0.6))


# ================================================================ Hakke Sanjūni Shō
static func hakke_sanjuni_sho(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "hakke_sanjuni_sho"
	var tt = pj.tg(c, t, 9.0)
	if tt:
		_alan(pj, ID, (c.global_position + tt.global_position) * 0.5, 4.5, 1.2)
		for side in ["RightHand", "LeftHand"]:
			_bag(pj, c, ID, "el", side, 1.1)
	_hakke(pj, c, t, ID, 32, 3.5, 5.0, false)


# ================================================================ Hakke Hyakunijūhachi Shō
static func hakke_hyakunijuhachi_sho(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "hakke_hyakunijuhachi_sho"
	var tt = pj.tg(c, t, 9.0)
	if tt:
		var center = (c.global_position + tt.global_position) * 0.5
		_alan(pj, ID, center, 8.0, 2.6)
		for side in ["RightHand", "LeftHand"]:
			_bag(pj, c, ID, "el", side, 2.4)
		for k in 16:
			pj.after(0.2 + k * 0.12, func():
				if pj.live(tt):
					var a = randf() * TAU
					var q = tt.global_position + Vector3(cos(a) * 1.6, randf_range(0.4, 2.2), sin(a) * 1.6)
					KA.koy(pj, KA.kur(ID, "aslan", 1.4), q, _duz(tt.global_position + UP - q)))
	_hakke(pj, c, t, ID, 128, 7.0, 10.0, true)


# ================================================================ Hakke Hasangeki
static func hakke_hasangeki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "hakke_hasangeki"
	for side in ["RightHand", "LeftHand"]:
		_bag(pj, c, ID, "el", side, 0.8)
	var tt = pj.tg(c, t, 6.0)
	if tt and is_instance_valid(tt):
		c.global_position = pj.gp(tt.global_position - (tt.global_position - c.global_position).normalized() * (tt.radius + 0.9))
		if c is Player:
			c.combat.face_to(tt)
	var d = pj.fwd(c, tt if tt else t)
	d.y = 0.0
	d = d.normalized()
	pj.busy(c, 0.75)
	pj._byakugan_on(c, 1.2)
	pj.anim(c, "crouch", 2.0)   # geri çekiliş: ağırlık arka ayağa
	KA.koy(pj, KA.kur(ID, "topla", 1.0), Jutsu._hand(c), d)
	pj.after(0.28, func():
		if not pj.live(c):
			return
		pj.anim(c, "cross", 1.6)
		var p0 = c.global_position + UP * 1.1 + d * 0.9
		var li = OmniLight3D.new()
		li.light_color = Color(0.78, 0.9, 1.0)
		li.light_energy = 8.0
		li.omni_range = 14.0
		KatonLib.put(pj, li, p0 + d * 2.0)
		li.create_tween().tween_property(li, "light_energy", 0.0, 0.4)
		pj.free_after(0.45, li)
		for layer in 2:   # avuç biçimli dev chakra eli: ileri fırlar, büyür, dağılır
			var palm = KA.kur(ID, "dev", 1.0, {"omur": 0.55, "sonme": 0.2})
			KatonLib.put(pj, palm, p0)
			palm.look_at(p0 + d, UP)
			palm.scale = Vector3.ONE * (0.55 if layer == 0 else 0.4)
			var ptw = palm.create_tween()
			ptw.tween_interval(0.0 if layer == 0 else 0.06)
			ptw.tween_property(palm, "global_position", p0 + d * (8.5 - layer * 2.0), 0.34).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
			ptw.parallel().tween_property(palm, "scale", Vector3.ONE * (2.4 - layer * 0.5), 0.3).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
		KA.koy(pj, KA.kur(ID, "basinc", 1.0), p0, d)
		var g0 = pj.gp(c.global_position + d * 7.5)
		KA.iz(pj, ID, g0, Vector2(4.0, 14.0), 5.0, d, 0.0, "oluk")
		KA.koy(pj, KA.kur(ID, "moloz", 1.0), pj.gp(c.global_position), d)
		var hits = []   # yakın darbe: dayanılan hedef + önündeki dar koridor
		for k in 5:
			for h in pj.hit(c, p0 + d * (0.6 + k * 1.6), 1.2 + k * 0.15, pj.inf(c, ID, 1.7, {"knock": 34.0, "launch": 5.0, "kind": "heavy", "dir": d, "hitstop": 0.1, "pierce_guard": true}), hits):
				hits.append(h)
		for h in hits:
			if is_instance_valid(h):
				KA.koy(pj, KA.kur(ID, "parilti", 1.0), h.global_position + UP * 1.1, -d)
		Sfx.play("wind", p0, 0.6)
		Sfx.play("punch", p0, 0.7)
		pj.shake(0.7))


# ================================================================ Funato: Isō Ryōdan
static func funato_iso_ryodan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "funato_iso_ryodan"
	var st = pj._crab_of(c)
	if st.is_empty():
		if c is Player:
			Hud.msg("Önce Kuchiyose: Shiomaneki ile kıskacı çağır.", Color(1, 0.75, 0.45))
		return
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 0.7)
	var d = pj.fwd(c, t)
	var start = c.global_position
	var end = pj.gp((tt.global_position - d * 1.2) if tt else start + d * 7.0)
	pj._crab_snap(st, 48.0, 0.18, 0.08)
	pj.anim(c, "cross", 1.4)
	var L = maxf(1.5, start.distance_to(end))
	KA.koy(pj, KA.kur(ID, "hiz", 1.0, {"boy": Vector3(1, 1, L)}), start, _duz(d))
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.2, 1.0 / 60.0, func(_i, k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if pj.live(c_can):
			c_can.global_position = pj.gp(start.lerp(end, k)), func():
		var c_can: Node3D = VFX.canli(c_kutu)
		var tt_can = VFX.canli(tt_kutu)
		if not pj.live(c_can):
			return
		var at = (tt_can.global_position + UP * tt_can.height * 0.85) if tt_can and pj.live(tt_can) else end + UP * 1.5
		KA.koy(pj, KA.kur(ID, "makas", ClanJutsu.body_scale(tt_can) if tt_can and pj.live(tt_can) else 1.0), at, _duz(d))
		pj.hit(c_can, at, 1.6, pj.inf(c_can, ID, 2.4, {"knock": 8.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.12}))
		Sfx.play("clink", at, 0.7))
