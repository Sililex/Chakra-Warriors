extends RefCounted
## Suiton grup 11: Kirigakure (savas_sisi.gd), Mizu Bunshin (path_jutsu), Gōsuiwan. Görünen su Blender'dan
## (plan/blender/suiton/grup11.py; boya madde.py + shaders/suiton). Kare dizisi oynatıcısı katon_alev.gd.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


# ================================================================ Gōsuiwan
## Kanon (Suigetsu): bedendeki su kola pompalanır, kol kasları bir anda şişer (gerçek kemik büyümesi, overlay.bulk); şişen kolla tek
## yıkıcı yumruk. Sayaç yok: kol, yumruğu attıktan sonra suyu geri verip söner. Pompalanan su yoğurulan chakrayla artar (kol ve darbe büyür).
static func gosuiwan(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_gosuiwan_no_jutsu"
	var m = c.get("model")
	var ov = m.overlay if m and m.get("overlay") else null
	var yk := Combat.yogurma(c)
	var buy := 2.2 + 0.6 * yk
	var el: Vector3 = Jutsu._hand(c)
	var em := KA.kur(ID, "emme", 1.0)
	KA.koy(pj, em, el, pj.fwd(c, t))
	if ov:
		var tw = c.create_tween()
		tw.tween_method(func(x: float): if is_instance_valid(m): m.overlay.bulk["RightUpperArm"] = x, 1.0, buy, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_interval(1.6)
		tw.tween_method(func(x: float): if is_instance_valid(m): m.overlay.bulk["RightUpperArm"] = x, buy, 1.0, 0.5)
		tw.tween_callback(func(): if is_instance_valid(m): m.overlay.bulk.erase("RightUpperArm"))
	pj.busy(c, 0.55)
	pj.anim(c, "crouch", 2.0)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		pj.anim(c, "cross", 1.5)
		var d: Vector3 = pj.fwd(c, t)
		var p = c.global_position + Vector3.UP * 1.1 + d * 1.6
		KA.koy(pj, KA.kur(ID, "darbe", 0.8), p - d * 0.3, d)
		KA.kor_at(pj, ID, p, 16, 0.7, {"yon": d + Vector3.UP * 0.3, "ac": 45.0, "v0": 4.0, "v1": 9.0, "ya": 0.5, "boy": 0.3, "gy": -12.0})
		pj.hit(c, p, 1.8 + 0.3 * yk, pj.inf(c, ID, 1.8, {"knock": 18.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.1}))
		Sfx.play("punch", p, 0.7))


static func _kab(pj, id: String, ad := "kabarcik") -> Node3D:
	var h := Node3D.new()
	h.add_child(KA.kur(id, ad, 1.0))
	return h


# ================================================================ Obore Awa
## Kanon (Utakata): üflenen kabarcık hedefi sarar, içi suyla dolar, hedef boğulur. Sayaç yok: zar, yapan chakra verdikçe (sn'de 3)
## ve 25 m içinde kaldıkça durur; dıştan vurulunca (yapandan başkası) ya da yapanın chakrası bitince patlar, su yere boşalır.
static func obore_awa(pj, c: Node3D, t: Node3D) -> void:
	const ID := "obore_awa"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 20.0)
	if tt == null:
		return
	var from = pj._mouth_pos(c)
	var uc := _kab(pj, ID, "hava")
	pj.shot(c, from, pj.aim_at(c, tt, from), 18.0, uc, pj.inf(c, ID, 0.1, {"element": "suiton"}), tt, false, 1.4, func(_p, _h): pass)
	pj.after(0.3, func():
		if not pj.live(c) or not pj.live(tt):
			return
		var kok := Node3D.new()
		tt.add_child(kok)
		kok.position = Vector3.UP * 1.0
		ClanJutsu.fit_body(tt, kok)
		var zar := KA.kur(ID, "zar", 1.0, {"dogus": 0.3})
		kok.add_child(zar)
		var su := KA.kur(ID, "su", 1.0)
		kok.add_child(su)
		su.scale = Vector3(1, 0.05, 1)
		var hava := KA.kur(ID, "hava", 1.0)
		kok.add_child(hava)
		hava.position = Vector3(0, 0.55, 0.2)
		var dolu := {"v": 0.05, "hp": float(tt.get("hp"))}
		var bit := func():
			if is_instance_valid(kok):
				KA.koy(pj, KA.kur(ID, "patla"), kok.global_position, Vector3.FORWARD)
				SavasSuyu.bas(pj.gp(kok.global_position), 8.0)
				kok.queue_free()
		var tik := func(self_fn):
			if not is_instance_valid(kok):
				return
			if not pj.live(c) or not pj.live(tt) or c.global_position.distance_to(tt.global_position) > 25.0 or float(c.get("chakra")) < 1.0:
				bit.call()
				return
			if float(dolu.hp) - float(tt.get("hp")) > 5.0:   # dıştan gelen darbe zarı yırtar
				bit.call()
				return
			c.set("chakra", float(c.get("chakra")) - 1.5)
			dolu.v = minf(1.0, float(dolu.v) + 0.08)
			su.scale = Vector3(1, dolu.v, 1)
			su.position = Vector3(0, -0.6 * (1.0 - float(dolu.v)), 0)
			if tt.has_method("apply_status"):
				tt.apply_status("bind", 0.7)
			if float(dolu.v) > 0.5:   # su ağza ulaşınca boğar
				pj.hit(c, tt.global_position + Vector3.UP, tt.radius + 0.3, pj.inf(c, ID, 0.12 * float(dolu.v), {"knock": 0.0, "kind": "light", "element": "suiton"}))
			dolu.hp = float(tt.get("hp"))
			pj.after(0.5, func(): self_fn.call(self_fn))
		tik.call(tik))
	Sfx.play("water", c.global_position, 1.3)


# ================================================================ Kibaku Awa
## Beş chakralı kabarcık süzülür (hedefi izler); değince göz alan beyaz patlama, yerde kararmış iz.
static func kibaku_awa(pj, c: Node3D, t: Node3D) -> void:
	const ID := "kibaku_awa"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 22.0)
	for k in 5:
		pj.after(0.2 + k * 0.1, func():
			if not pj.live(c):
				return
			var from = pj._mouth_pos(c)
			var pr = pj.shot(c, from, pj.aim_at(c, tt, from).rotated(Vector3.UP, randf_range(-0.25, 0.25)), 12.0, _kab(pj, ID), pj.inf(c, ID, 0.5, {"knock": 8.0, "kind": "heavy", "element": "suiton"}), tt, false, 2.6, func(p, _h):
				KA.koy(pj, KA.kur(ID, "patla", 0.8), p, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
				KA.isik(pj, p, 6.0, 9.0, 0.35)
				KA.iz(pj, ID, p, Vector2(3.5, 3.5), 8.0)
				pj.hit(c, p, 2.6, pj.inf(c, ID, 0.4, {"knock": 8.0, "launch": 3.0, "kind": "heavy", "element": "suiton"}))
				Sfx.play("explosion", p, 1.2))
			pr.homing_turn = 1.5)
	Sfx.play("water", c.global_position, 1.4)


# ================================================================ Mekura Awa
## Altı küçük parlak kabarcık hedefin yüzüne süzülür, gözünün önünde ışık yıldızı olarak patlar: hedef yapanı kaybeder.
static func mekura_awa(pj, c: Node3D, t: Node3D) -> void:
	const ID := "mekura_awa"
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 20.0)
	pj.after(0.2, func():
		if not pj.live(c) or not tt:
			return
		for k in 6:
			var b := _kab(pj, ID)
			pj.scene_add(b, pj.hand_pos(c, true))
			var tw = b.create_tween()
			tw.tween_property(b, "global_position", tt.global_position + Vector3.UP * 1.6 + Vector3(randf_range(-0.4, 0.4), randf_range(-0.3, 0.3), randf_range(-0.4, 0.4)), 0.4 + k * 0.05)
			tw.tween_callback(func():
				var cam: Camera3D = pj.get_viewport().get_camera_3d()
				var yn: Vector3 = (cam.global_position - b.global_position) if cam else Vector3.FORWARD
				KA.koy(pj, KA.kur(ID, "parla", 0.6), b.global_position, yn)
				b.queue_free())
		pj.after(0.55, func():
			if pj.live(tt) and tt.has_method("lose_target"):
				tt.lose_target(4.0)))
	Sfx.play("water", c.global_position, 1.7)


# ================================================================ Sumi Awa Bakuhatsu
## Dört mürekkep kabarcığı; patlayınca dikenli siyah mürekkep, çevredekiler görüşünü kaybeder, yerde siyah leke kalır.
static func sumi_awa_bakuhatsu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "sumi_awa_bakuhatsu"
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 20.0)
	for k in 4:
		pj.after(0.2 + k * 0.08, func():
			if not pj.live(c):
				return
			var from = pj._mouth_pos(c)
			pj.shot(c, from, pj.aim_at(c, tt, from).rotated(Vector3.UP, (k - 1.5) * 0.12), 16.0, _kab(pj, ID), pj.inf(c, ID, 0.25, {"knock": 2.0, "kind": "light", "element": "suiton"}), tt, false, 1.8, func(p, _h):
				KA.koy(pj, KA.kur(ID, "patla", 0.9), p, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
				KA.iz(pj, ID, p, Vector2(3.0, 3.0), 40.0)
				for e in pj.enemies_near(c, p, 3.0):
					if e.has_method("lose_target"):
						e.lose_target(3.0)))
	Sfx.play("water", c.global_position, 1.5)


# ================================================================ Sekken Awa
## Kaygan sabun köpüğü hedefin altına yayılır. Sayaç yok: köpük birkaç saniyede söner (kullanıcı 2026-12-22: yerde kalıcı birikinti yok); üstündekiler yavaşlar, ara ara kayar.
static func sekken_awa(pj, c: Node3D, t: Node3D) -> void:
	const ID := "sekken_awa"
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 20.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	var yon: Vector3 = pj.fwd(c, t)
	KA.koy(pj, KA.kur(ID, "yayil"), at, yon)
	var R := 4.5 * VFX.yog
	pj.after(0.9, func():
		var kp := KA.kur(ID, "kopuk", 1.0, {"omur": 8.0, "sonme": 2.0})
		KA.koy(pj, kp, at, yon)
		pj.every(8.0, 0.3, func(i, _k):
			for e in pj.enemies_near(c, at, R):
				if pj.live(e) and e.has_method("apply_status") and absf(e.global_position.y - at.y) < 1.0:
					e.apply_status("slow", 0.6)
					if i % 5 == 0:
						e.global_position += Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)), Callable()))
	Sfx.play("water", at, 1.6)


# ================================================================ Bubble Clone
## Kabarcıklar birleşip kopyayı oluşturur; kopya süresiz (sahibinin chakrasını yer), dokunulunca patlar ve çevresini sersemletir.
static func bubble_clone(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "bubble_clone_technique"
	pj.busy(c, 0.5)
	var at = pj.gp(c.global_position + c.face_dir().cross(Vector3.UP) * 2.5)
	KA.koy(pj, KA.kur(ID, "olus"), at, c.face_dir())
	pj.after(0.6, func():
		if not pj.live(c):
			return
		var d = pj.decoy(c, at, 15.0, func(pos):
			KA.koy(pj, KA.kur(ID, "patla"), pj.gp(pos), Vector3.FORWARD)
			for e in pj.hit(c, pos + Vector3.UP, 3.5, pj.inf(c, ID, 0.5, {"knock": 6.0, "kind": "heavy", "element": "suiton"})):
				pj.st(e, "stun", 1.5)
			Sfx.play("water", pos, 1.3))
		if d:
			d.set("timed", false)
			d.set_meta("no_smoke", true))
