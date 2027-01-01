extends RefCounted
## Taijutsu grup 13. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_13.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre eski kayıttakiyle aynı (Clan3FXA.tsuchigumo_hassoku_ken, p_yanagi_no_mai, StrikeFX.konoha_tsumuji_senpu /
## geki_konoha_kongoriki_senpu, p_konoha_kaigansho); yalnız görünüş yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


## yol boyunca uzayan parça (Blender +Y 0..1 → a'dan b'ye)
static func _hat(pj: Node, id: String, ad: String, a: Vector3, b: Vector3) -> void:
	var L = a.distance_to(b)
	if L < 0.3:
		return
	var n = KA.kur(id, ad, 1.0, {"boy": Vector3(1, 1, L)})
	KatonLib.put(pj, n, a)
	var d = (b - a) / L
	n.look_at(b, UP if absf(d.y) < 0.98 else Vector3.RIGHT)


# ================================================================ Tsuchigumo-ryū: Hassoku Ken
static func tsuchigumo_hassoku_ken(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "tsuchigumo_hassoku_ken"
	var tt = pj.tg(c, t, 8.0)
	pj.busy(c, 1.3)
	if tt == null:   # hedef yok: sekiz vuruş boşa sayılır
		for k in 8:
			pj.after(0.05 + k * 0.12, func():
				if pj.live(c):
					pj.anim(c, ["jab", "cross"][k % 2], 3.2)
					pj.hit(c, c.global_position + UP + c.face_dir(), 1.1, pj.inf(c, ID, 0.2, {"knock": 1.0, "kind": "light"})))
		return
	var nk = pj._tg_nature(c)
	var cw = weakref(c)
	var tw = weakref(tt)
	pj._jump_at(c, tt, 0.0, 10.0 if tt.global_position.distance_to(c.global_position) > 2.2 else 1.0)
	for k in 8:
		var strike = func():
			var cc = cw.get_ref()
			var x = tw.get_ref()
			if cc == null or x == null or not pj.live(cc) or not pj.live(x):
				return
			var f: Vector3 = pj._face(cc, x)
			if cc is CharacterBody3D:
				cc.velocity = f * clampf((cc.global_position.distance_to(x.global_position) - 1.3) / 0.1, 0.0, 12.0)
			var last = k == 7
			if k % 4 < 2:
				pj.anim(cc, ["jab", "cross"][k % 2], 3.2)
			else:
				pj._kick_pose(cc, 0.1)
			Sfx.play("punch", x.global_position, 1.0 + k * 0.04)
			var hitp: Vector3 = x.global_position + UP * (1.0 if k % 4 < 2 else 0.6)
			_hat(pj, ID, "uzuv", cc.global_position + UP * 1.1, hitp)
			var dn = KA.koy(pj, KA.kur(ID, "darbe", 0.8 + k * 0.05), hitp, _duz(f))
			dn.rotate_object_local(Vector3(0, 0, 1), k * 0.9)
			if last:
				var g: Vector3 = pj.gp(x.global_position)
				KA.koy(pj, KA.kur(ID, "son", 1.0), g, _duz(f))
				KA.iz(pj, ID, g, Vector2(5.2, 5.2), 3.0, _duz(f), 0.0, "iz")
				# sekiz bacaklı siluet: kullanıcının arkasında bir an açılır
				KA.koy(pj, KA.kur(ID, "bacak", 1.0), cc.global_position + UP * 1.2, _duz(f))
				pj.shake(0.35)
			x.take_hit(pj.inf(cc, ID, (0.8 if last else 0.17) * nk, {"knock": 2.0 if last else 0.3, "launch": -6.0 if last else 0.0, "stun": 0.5 if last else 0.1, "kind": "heavy" if last else "light", "hitstop": 0.1 if last else 0.02, "pierce_guard": last}))
		pj.after(0.2 + k * 0.11, strike)


# ================================================================ Yanagi no Mai
static func _kemik(pj: PathJutsu, c: Node3D, bone: String, dir: Vector3, dur: float) -> void:
	var ba = pj.bone_attach(c, bone)
	if ba == null:
		return
	var n = KA.kur("yanagi_no_mai", "kemik", 1.0 / maxf(1.0, VFX.yog), {"omur": dur + 0.3, "sonme": 0.15})
	ba.add_child(n)
	n.basis = Basis.looking_at(dir, Vector3.FORWARD if absf(dir.y) > 0.9 else UP)   # Blender +Y (Godot -Z) kemiğin dışına
	n.scale = Vector3(1, 1, 0.05)
	var tw = n.create_tween()
	tw.tween_property(n, "scale", Vector3.ONE, 0.12)
	tw.tween_interval(dur)
	tw.tween_property(n, "scale", Vector3(1, 1, 0.05), 0.15)
	pj.free_after(dur + 0.35, ba)


static func yanagi_no_mai(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "yanagi_no_mai"
	pj.busy(c, 0.9)
	# referans (Yanagi karesi): avuçlardan, dirseklerden, omuzlardan ve dizlerden uzun kavisli kemik bıçaklar
	for b in [["LeftHand", Vector3(-0.3, 0.2, 1)], ["RightHand", Vector3(0.3, 0.2, 1)], ["LeftLowerArm", Vector3(-1, 0.2, -0.3)], ["RightLowerArm", Vector3(1, 0.2, -0.3)],
			["LeftUpperArm", Vector3(-0.7, 0.8, 0)], ["RightUpperArm", Vector3(0.7, 0.8, 0)], ["LeftLowerLeg", Vector3(0, 0.2, 1)], ["RightLowerLeg", Vector3(0, 0.2, 1)]]:
		_kemik(pj, c, b[0], b[1].normalized(), 1.1)
	for k in 3:
		pj.after(0.15 + k * 0.2, func():
			if not pj.live(c):
				return
			var at = c.global_position + UP * 1.0
			pj.anim(c, ["slash_a", "slash_b", "cross"][k], 2.0)
			var s = KA.koy(pj, KA.kur(ID, "savurus", 1.0), at, _duz(c.face_dir()).rotated(UP, k * 2.1))
			s.rotate_object_local(Vector3(0, 0, 1), (k - 1) * 0.35)
			var hs = pj.mhit(c, at, 2.2, pj.inf(c, ID, 0.5, {"knock": 5.0, "kind": "heavy", "bleed": 3.0}))
			if not hs.is_empty():
				KA.koy(pj, KA.kur(ID, "kiymik", 1.0), hs[0].global_position + UP, _duz(hs[0].global_position - c.global_position)))
	Sfx.play("whoosh", c.global_position, 1.3)


# ================================================================ Konoha Tsumuji Senpū
static func konoha_tsumuji_senpu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "konoha_tsumuji_senpu"
	var tt = pj.tg(c, t, 6.0)
	var d = pj._jump_at(c, tt, 4.0, 6.0 if tt else 2.0)
	pj.busy(c, 0.8)
	var g0 = pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "toz", 1.0), g0, _duz(d))
	for k in 4:
		pj.after(0.12 + k * 0.12, func():
			if not pj.live(c):
				return
			var at = c.global_position + UP * 1.0
			var yon = _duz(c.face_dir()).rotated(UP, k * 1.6)
			KA.koy(pj, KA.kur(ID, "tekme", 1.0), at, yon)
			if k == 0 or k == 2:
				KA.koy(pj, KA.kur(ID, "burgu", 1.0), at, yon)
			if k == 1:
				KA.koy(pj, KA.kur(ID, "yaprak", 1.0), at, yon)
			pj.hit(c, at, 1.9, pj.inf(c, ID, 0.35, {"knock": 4.0, "launch": 2.0, "kind": "heavy"})))
	Sfx.play("whoosh", c.global_position, 1.4)


# ================================================================ Geki Konoha Kongōriki Senpū
static func geki_konoha_kongoriki_senpu(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "geki_konoha_kongoriki_senpu"
	pj.busy(c, 1.0)
	var at = pj.gp(c.global_position)
	var f0 = _duz(c.face_dir())
	KA.koy(pj, KA.kur(ID, "emme", 1.0), at, f0)
	KA.koy(pj, KA.kur(ID, "hortum", 1.0), at, f0)
	KA.iz(pj, ID, at, Vector2(8.4, 8.4), 3.5, f0, 0.0, "iz")
	for k in 6:
		pj.after(k * 0.12, func():
			if not pj.live(c):
				return
			var dir = c.face_dir().rotated(UP, k * 1.05)
			KA.koy(pj, KA.kur(ID, "tekme", 1.0), c.global_position + UP * (0.6 + k * 0.15), _duz(dir))
			pj.shake(0.2)
			for e in pj.enemies_near(c, c.global_position, 4.5):
				if pj.live(e):
					pj.hit(c, e.global_position + UP, e.radius + 0.3, pj.inf(c, ID, 0.35, {"knock": 12.0, "launch": 6.0, "kind": "heavy"})))
	Sfx.play("whoosh", at, 0.9)


# ================================================================ Konoha Kaiganshō
static func konoha_kaigansho(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "konoha_kaigansho"
	var tt = pj.tg(c, t, 8.0)
	pj.busy(c, 1.2)
	if not tt:
		return
	for k in 4:
		pj.after(0.1 + k * 0.18, func():
			if not pj.live(c) or not pj.live(tt):
				return
			var a = k * PI * 0.5
			var eski = c.global_position
			c.global_position = pj.gp(tt.global_position + Vector3(cos(a), 0, sin(a)) * 1.4)
			_hat(pj, ID, "hat", eski, c.global_position)
			var v = tt.global_position - c.global_position
			c.facing = atan2(-v.x, -v.z)
			pj.anim(c, "cross" if k % 2 == 0 else "slash_a", 1.8)
			var hp = tt.global_position + UP
			if k < 3:
				KA.koy(pj, KA.kur(ID, "darbe", 0.9 + k * 0.15), hp, _duz(v))
			else:
				var g = pj.gp(tt.global_position)
				KA.koy(pj, KA.kur(ID, "darbe", 1.4), hp, _duz(v))
				KA.koy(pj, KA.kur(ID, "yukselis", 1.0), g, _duz(v))
				KA.koy(pj, KA.kur(ID, "toz", 1.0), g, _duz(v))
				KA.iz(pj, ID, g, Vector2(4.8, 4.8), 3.0, _duz(v), 0.0, "iz")
				pj.shake(0.45)
			pj.hit(c, hp, tt.radius + 0.4, pj.inf(c, ID, 0.4 + k * 0.15, {"knock": 2.0 if k < 3 else 14.0, "kind": "heavy", "stun": 0.4})))
	Sfx.play("punch", c.global_position, 0.9)
