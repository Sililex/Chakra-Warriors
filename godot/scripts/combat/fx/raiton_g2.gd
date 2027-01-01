extends RefCounted
## Raiton grup 2. Görünen her şey Blender'dan: plan/blender/raiton/grup_c.py (2. tur canlı şimşek dili).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXA/B/D) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const MAVI := Color(0.45, 0.75, 1.0)


## Elde yük: elin üstünde kendi 'topla' parçası, el nereye giderse oraya
static func _el_yuk(pj: PathJutsu, c: Node3D, id: String, sn: float) -> void:
	var d = KA.kur(id, "topla", 1.0, {"omur": sn, "sonme": 0.1})
	pj.add_child(d)
	var cw: WeakRef = weakref(c)
	d.tik = func(n, _dt):
		var cx = cw.get_ref()
		if cx == null:
			n.bitir(0.05)
			return
		n.global_position = pj.live_hand(cx, true)
	d.tik.call(d, 0.0)


## a -> b arası köprü parçası (+Y 0..1 boyu L ile uzar)
static func _kopru(pj: Node, id: String, ad: String, a: Vector3, b: Vector3, sn: float) -> void:
	var L := a.distance_to(b)
	if L < 0.05:
		return
	var d = KA.kur(id, ad, 1.0 / maxf(1.0, VFX.yog), {"omur": sn, "sonme": 0.12, "boy": Vector3(1.6, 1.6, L)})
	KatonLib.put(pj, d, a)
	d.look_at(b, Vector3.UP if absf((b - a).normalized().y) < 0.98 else Vector3.RIGHT)


# ================================================================ Kaminarimon: Denkō Ken
static func denko_ken(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kaminarimon_denko_ken"
	var tt = pj.tg(c, t, 8.0)
	pj.busy(c, 0.6)
	_el_yuk(pj, c, ID, 0.3)
	pj._jump_at(c, tt, 0.3, 8.0)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var d: Vector3 = c.face_dir()
		var at: Vector3 = c.global_position + Vector3.UP * 1.1 + d * 1.2
		KA.koy(pj, KA.kur(ID, "yumruk"), pj.live_hand(c, true), d)
		G1._isik(pj, at, 6.0, 9.0, 0.2, MAVI)
		RaitonLib.wet_shock(at, 1.4)
		for e in pj.hit(c, at, 2.2, pj.inf(c, ID, 1.4, {"knock": 12.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
			G1._isabet(e, ID, 0.8)
		Sfx.play("rai_eda_vurus", at))
	Sfx.play("chidori", c.global_position, 1.3)


# ================================================================ Raigyaku Suihei Choppu
static func raigyaku_suihei_choppu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raigyaku_suihei_choppu"
	var tt = pj.tg(c, t, 6.0)
	var d: Vector3 = pj._face(c, tt)
	_el_yuk(pj, c, ID, 0.35)
	pj.busy(c, 0.6)
	pj.after(0.12, func():
		pj._jump_at(c, tt, 0.0, 10.0 if tt else 3.0))
	pj.after(0.25, func():
		if not pj.live(c):
			return
		pj.anim(c, "slash_b", 1.8)
		var at: Vector3 = c.global_position + Vector3.UP * 1.2
		KA.koy(pj, KA.kur(ID, "kesik"), at, d)
		var g := pj.gp(c.global_position + d * 0.4)
		if at.y - g.y < 2.5:
			KA.koy(pj, KA.kur(ID, "patla"), g, d)
			pj.after(0.5, func():
				KA.koy(pj, KA.kur(ID, "yarik", 1.0, {"omur": 6.0, "sonme": 0.6}), g, d))
			KA.iz(pj, ID, g, Vector2(5.2, 5.2) * VFX.yog, 7.0, d)
		G1._isik(pj, at + d, 5.0, 8.0, 0.2, MAVI)
		Combat.hit_zone(c, c.global_position, d, 3.2, 75.0, 2.0, pj.inf(c, ID, 1.3, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.5}))
		for e in pj.enemies_near(c, c.global_position + d * 1.6, 2.2):
			G1._isabet(e, ID, 0.5)
		pj.shake(0.4)
		Sfx.play("thunder", c.global_position, 1.7, 0.6))


# ================================================================ Kaminarimon: Raijin no Tate
## Önde dönen altı yük düğümü ve aralarındaki akım; yaklaşan mermiye en yakın düğümden şimşek atlar, mermi söner
static func raijin_tate(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "kaminarimon_raijin_tate"
	pj.busy(c, 0.4)
	var k = KA.koy(pj, KA.kur(ID, "kalkan", 1.0, {"omur": 5.0, "sonme": 0.3}), c.global_position + Vector3.UP * 1.2 + c.face_dir() * 1.3, c.face_dir())
	var cw: WeakRef = weakref(c)
	k.tik = func(n, _dt):
		var cx = cw.get_ref()
		if cx == null:
			n.bitir(0.1)
			return
		var f: Vector3 = cx.face_dir()
		n.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), cx.global_position + Vector3.UP * 1.2 + f * 1.3)
	var kw: WeakRef = weakref(k)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(5.0, 0.06, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		var kx = kw.get_ref()
		if not pj.live(c_can) or kx == null:
			return
		var m: Vector3 = kx.global_position
		for pr in pj.get_tree().get_nodes_in_group("projectiles"):
			if pr.get("shooter") != c_can and pr.global_position.distance_to(m) < 2.0:
				var f: Vector3 = c_can.face_dir()
				var sag := f.cross(Vector3.UP)
				var best := m
				for j in 6:   # en yakın düğüm (Blender'daki altı nokta: yarıçap 1, dikey düzlem)
					var a := j * TAU / 6.0
					var q := m + sag * cos(a) + Vector3.UP * sin(a)
					if q.distance_to(pr.global_position) < best.distance_to(pr.global_position):
						best = q
				_kopru(pj, ID, "yak", best, pr.global_position, 0.25)
				G1._isik(pj, pr.global_position, 2.0, 4.0, 0.1, MAVI)
				pr.queue_free(), Callable())
	Sfx.play("chidori", c.global_position, 1.5)


# ================================================================ Hatake Raijū Tsuiga
static func hatake_raiju_tsuiga(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "hatake_raiju_tsuiga"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	_el_yuk(pj, c, ID, 0.8)
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var d: Vector3 = _yassi(pj.fwd(c, tt))
		var head := Node3D.new()
		var kos = KA.kur(ID, "kos", 2.1)
		kos.position.y = -1.3
		head.add_child(kos)
		var pr = pj.shot(c, pj.gp(c.global_position + d) + Vector3.UP * 1.3, d, 24.0, head, pj.inf(c, ID, 2.0, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 1.2}), tt, false, 2.0, func(p, h):
			var g := pj.gp(p)
			KA.koy(pj, KA.kur(ID, "isir", 1.2), g if p.y - g.y < 2.5 else p - Vector3.UP * 1.0, d)
			G1._isik(pj, p, 5.0, 10.0, 0.35, MAVI)
			if p.y - g.y < 2.5:
				KA.iz(pj, ID, g, Vector2(4.8, 4.8) * VFX.yog, 7.0, d)
			RaitonLib.wet_shock(p, 1.2)
			if h is Node3D and h.has_method("take_hit"):
				G1._isabet(h, ID, 1.2))
		var prw: WeakRef = weakref(pr)
		kos.tik = func(n, _dt):   # burnu gidiş yönüne, ayağı zemine
			var p2 = prw.get_ref()
			if p2 == null or not n.is_inside_tree():
				return
			var v: Vector3 = _yassi(p2.vel)
			var p: Vector3 = p2.global_position
			var yz := pj.gp(p).y
			n.global_transform = Transform3D(Basis.looking_at(v, Vector3.UP), Vector3(p.x, yz if p.y - yz < 2.2 else p.y - 1.3, p.z))
		pj.every(2.0, 0.16, func(i, _k):
			var p2 = prw.get_ref()
			if p2 != null and not p2.is_queued_for_deletion():
				var g := pj.gp(p2.global_position)
				if p2.global_position.y - g.y < 2.2:
					var v: Vector3 = _yassi(p2.vel)
					KA.iz(pj, ID, g + v.cross(Vector3.UP) * (0.35 if int(i) % 2 == 0 else -0.35), Vector2(1.6, 1.6), 2.5, v, 1.0, "pati"), Callable()))
	Sfx.play("chidori", c.global_position, 1.2)


static func _yassi(d: Vector3) -> Vector3:
	return G1._yassi(d)


# ================================================================ Raisenshō
static func raisensho(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raisensho"
	var tt = pj.tg(c, t, 6.0)
	pj._jump_at(c, tt, 0.0, 12.0 if tt else 3.0)
	pj.busy(c, 0.6)
	_el_yuk(pj, c, ID, 0.3)
	pj.after(0.22, func():
		if not pj.live(c):
			return
		pj.anim(c, "cross", 1.6)
		var d: Vector3 = c.face_dir()
		var at: Vector3 = c.global_position + Vector3.UP * 1.2 + d * 1.2
		KA.koy(pj, KA.kur(ID, "carpi"), at, d)
		G1._isik(pj, at, 4.0, 7.0, 0.18, MAVI)
		var hits = pj.hit(c, at, 2.0, pj.inf(c, ID, 1.4, {"knock": 12.0, "kind": "heavy", "element": "raiton", "stun": 1.0}))
		for e in hits:
			G1._isabet(e, ID, 1.0)
		var last := at
		for e in pj.enemies_near(c, at, 9.0):   # zincir şimşek
			if pj.live(e) and not hits.has(e):
				var ep: Vector3 = e.global_position + Vector3.UP
				_kopru(pj, ID, "zincir", last, ep, 0.3)
				G1._isik(pj, ep, 2.0, 4.0, 0.1, MAVI)
				pj.hit(c, ep, e.radius + 0.3, pj.inf(c, ID, 0.5, {"knock": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.6}))
				G1._isabet(e, ID, 0.6)
				last = ep
		Sfx.play("rai_eda_vurus", at))
