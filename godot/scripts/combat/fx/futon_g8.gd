extends RefCounted
## Fūton grup 8 (oyunun tarzı, anime karesine bakılarak: refs/futon/<id>). Görünen her şey Blender'dan: plan/blender/futon/grup_h.py.
## Sarutobi Hien Asuma'nın chakra bıçaklarını, Shinkūken katanayı (oyundaki modeller) tutar. Mekanik eski kayıttakiyle aynı.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _yatay(d: Vector3) -> Vector3:
	var y := Vector3(d.x, 0.0, d.z)
	return y.normalized() if y.length() > 0.05 else Vector3.FORWARD


static func _tut(c: Node3D, id: String, sn: float, el := "Right") -> Node3D:
	var m = c.get("model")
	return m.hold_temp(id, sn, el) if m != null and m.has_method("hold_temp") else null


static func _namluya(n: Node3D, d: Node3D) -> void:   # silah namlusu +Z; Blender parçası +Y → döndürüp tak
	if n == null:
		d.queue_free()
		return
	d.rotation_degrees = Vector3(90, 0, 0)
	n.add_child(d)


# ================================================================ Fuhakujin — elde uzun rüzgâr kılıcı, geniş yatay kesik
static func futon_fuhakujin(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_fuhakujin"
	var tt = pj.tg(c, t, 9.0)
	var d = pj._face(c, tt)
	pj.busy(c, 0.6)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		var k = KA.kur(ID, "kilic", 1.0, {"omur": 0.6, "sonme": 0.1, "dogus": 0.08})
		k.rotation_degrees = Vector3(90, 0, 0)
		ba.add_child(k)
		pj.free_after(0.6, ba)
	pj.after(0.2, func():
		if not pj.live(c):
			return
		pj.anim(c, "slash_a", 1.6)
		KA.koy(pj, KA.kur(ID, "kesik"), c.global_position + Vector3.UP * 1.2, _yatay(d))
		Combat.hit_zone(c, c.global_position, d, 7.0, 25.0, 2.5, pj.inf(c, ID, 1.3, {"knock": 8.0, "kind": "heavy", "element": "fuuton", "bleed": 3.0}))
		Sfx.play("wind", c.global_position, 1.6, 0.6))


# ================================================================ Sarutobi Hien — Asuma: rüzgâr chakrası bıçak ağzına akar, bıçak uzar; hızlı kesikler
static func sarutobi_hien(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "sarutobi_hien"
	for el in [["chakra_bicak", "Right"], ["chakra_bicak_sol", "Left"]]:
		_namluya(_tut(c, el[0], 1.6, el[1]), KA.kur(ID, "agiz", 1.0, {"omur": 1.6, "sonme": 0.2, "dogus": 0.1}))
	if c is Player:
		Buffs.add("hien", 10.0, {"reach": 1.8, "melee": 1.15})
	elif c.has_method("add_buff"):
		c.add_buff("hien", 10.0, {"reach": 1.8, "melee": 1.15})
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 8.0)
	if tt:
		pj._jump_at(c, tt, 0.0, 8.0)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(0.8, 0.2, func(i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		var tt_can = VFX.canli(tt_kutu)
		if not pj.live(c_can):
			return
		pj.anim(c_can, ["slash_a", "slash_b"][i % 2], 2.0)
		var d = pj.fwd(c_can, tt_can)
		var iz = KA.koy(pj, KA.kur(ID, "iz"), c_can.global_position + Vector3.UP * 1.1 + d * 0.3, _yatay(d))
		if iz and i % 2 == 1:
			iz.scale.x = -iz.scale.x   # ters savuruş
		pj.mhit(c_can, c_can.global_position + Vector3.UP + d * 1.8, 2.1, pj.inf(c_can, ID, 0.4, {"knock": 4.0, "kind": "light", "bleed": 1.0}))
		Sfx.play("wind", c_can.global_position, 1.8, 0.5))


# ================================================================ Kazahana Sajin Senpū — ilerleyen kum-rüzgâr hortumu, yakaladığını havaya savurur
static func kazahana_sajin_senpu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kazahana_sajin_senpu"
	var d = _yatay(pj.fwd(c, t))
	var tor = KA.koy(pj, KA.kur(ID, "hortum", 1.0, {"omur": 3.0, "sonme": 0.4, "dogus": 0.3}), pj.gp(c.global_position + d * 3.0), d)
	var hit_t = {}
	var tor_kutu := [tor]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(3.0, 1.0 / 30.0, func(_i, _k):
		var tor_can = VFX.canli(tor_kutu)
		if not is_instance_valid(tor_can):
			return
		tor_can.global_position = pj.gp(tor_can.global_position + d * 0.32)
		for e in pj.enemies_near(c, tor_can.global_position, 4.2):
			var key = e.get_instance_id()
			if Time.get_ticks_msec() - int(hit_t.get(key, 0)) > 500:
				hit_t[key] = Time.get_ticks_msec()
				pj.hit(c, e.global_position + Vector3.UP, 1.0, pj.inf(c, ID, 0.35, {"knock": 3.0, "launch": 9.0, "kind": "heavy", "element": "fuuton"})), Callable())
	Sfx.play("wind", c.global_position, 0.6)


# ================================================================ Jūha Reppūshō — avuçtan art arda üç pençeli canavar dalgası
static func juha_reppusho(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "juha_reppusho"
	pj.busy(c, 0.8)
	var d = pj.fwd(c, t)
	for k in 3:
		pj.after(0.18 + k * 0.14, func():
			if not pj.live(c):
				return
			var o = c.global_position + Vector3.UP * 0.4 + d * 0.8
			Dangle.gust(o + d * 9.0, d * 28.0, 10.8, 0.7)
			var p = KA.koy(pj, KA.kur(ID, "pence", 1.0 - 0.1 * k), o, _yatay(d))
			if p and k % 2 == 1:
				p.scale.x = -p.scale.x
			Combat.hit_zone(c, c.global_position, d, 18.0, 25.0, 3.0, pj.inf(c, ID, 0.55, {"knock": 9.0, "launch": 3.0, "kind": "heavy", "element": "fuuton", "bleed": 2.0, "dir": d})))
	pj.shake(0.4)
	Sfx.play("wind", c.global_position, 1.3)


# ================================================================ Kakeami — hedefe atılan rüzgâr ağı: altındakini bağlar, sıkıştırır
static func futon_kakeami(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_kakeami"
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 22.0)
	var at = tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0
	var from = c.global_position + Vector3.UP * 1.2
	var dir = (at - c.global_position).normalized()
	var L = c.global_position.distance_to(at)
	Dangle.gust(from + dir * L * 0.5, dir * 28.0, maxf(L * 0.6, 4.0), 0.7)
	var ag = KA.koy(pj, KA.kur(ID, "at"), from, dir)
	if ag:
		var tw = ag.create_tween()
		tw.tween_property(ag, "global_position", at + Vector3.UP * 1.4, 0.25)
	const HOLD := 2.0
	pj.after(0.25, func():
		var g = pj.gp(at)
		KA.koy(pj, KA.kur(ID, "ortu", 1.0, {"omur": HOLD + 0.3, "sonme": 0.3, "dogus": 0.15}), g, _yatay(dir))
		pj.after(0.3, func():
			for e in pj.enemies_near(c, g, 4.0):
				if pj.live(e) and e.has_method("apply_status"):
					e.apply_status("bind", HOLD)
					pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c, ID, 0.6, {"knock": 0.0, "kind": "light", "element": "fuuton"}))
					e.add_child(KA.kur(ID, "sar", 1.0, {"omur": HOLD, "sonme": 0.2, "dogus": 0.1}))
			pj.every(HOLD, 0.4, func(_i, _k):
				for e in pj.enemies_near(c, g, 4.0):
					if pj.live(e):
						pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, ID, 0.15, {"knock": 0.0, "kind": "light", "element": "fuuton"})), Callable())))
	Sfx.play("wind", c.global_position, 1.1)


# ================================================================ Shinkūken — katanaya vakum: uzun, ince beyaz hilal ileri uçar
static func shinkuken(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "shinkuken"
	pj.busy(c, 0.6)
	var _tt = pj.tg(c, t, 12.0)
	var d = pj.fwd(c, t)
	_namluya(_tut(c, "katana", 0.8), KA.kur(ID, "agiz", 1.0, {"omur": 0.8, "sonme": 0.1, "dogus": 0.08}))
	pj.anim(c, "slash_a", 1.6)
	pj.after(0.18, func():
		if not pj.live(c):
			return
		var o = c.global_position + Vector3.UP * 1.2 + d * 0.6
		KA.koy(pj, KA.kur(ID, "yay"), o, _yatay(d))
		Combat.hit_zone(c, c.global_position, d, 11.0, 14.0, 2.0, pj.inf(c, ID, 1.4, {"knock": 6.0, "kind": "heavy", "element": "fuuton", "bleed": 5.0, "dir": d}))
		Sfx.play("wind", o, 2.0, 0.5))


# ================================================================ Rasen Kyūdan — avuçta toplanan bantlı küre fırlar, giderek büyür
static func futon_rasen_kyudan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "futon_rasen_kyudan"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(KA.kur(ID, "olus", 1.0, {"omur": 0.45, "sonme": 0.05, "dogus": 0.2}))
		pj.free_after(0.45, ba)
	pj.after(0.45, func():
		if not pj.live(c):
			return
		var ball = Node3D.new()
		ball.add_child(KA.kur(ID, "top", 1.0, {"omur": 1.5, "sonme": 0.05}))
		var from = pj.hand_pos(c, true)
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 34.0, ball, pj.inf(c, ID, 1.0, {"knock": 10.0, "kind": "heavy", "element": "fuuton", "bleed": 2.0}), null, true, 1.4, func(p, _h):
			KA.koy(pj, KA.kur(ID, "patla"), p, Vector3.FORWARD))
		pr.radius = 0.9
		var ball_kutu := [ball]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(1.4, 0.1, func(_i, k):
			var ball_can = VFX.canli(ball_kutu)
			if is_instance_valid(ball_can):
				ball_can.scale = Vector3.ONE * (1.0 + k * 1.2), Callable()))
	Sfx.play("rasengan", c.global_position, 1.5)
