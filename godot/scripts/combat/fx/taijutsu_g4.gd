extends RefCounted
## Taijutsu grup 4. Görünen her şey Blender'dan: plan/blender/taijutsu/grup_4.py (kendi boyası shaders/taijutsu).
## Hasar, menzil, süre, adımlar eski kayıttakiyle aynı (Clan5FXA.raiko, ClanFX.chokokyaku, FinalFX1.ryubikyaku / jikoku, p_tenkoku);
## yalnız görünüş yeni. Kubikiribōchō izleri eski yolun birebir aynısı Blender'da (yapanın yerinde, yüzüne dönük konur).

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const UP := Vector3.UP


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _isik(pj: Node, p: Vector3, guc: float, menzil: float, sn: float, renk: Color) -> void:
	KA.isik(pj, p, guc, menzil, sn).light_color = renk


## Kubikiribōchō izi: yapanın ayağında, yüzü yönünde (Blender'da eski yolun aynısı)
static func _kubi(pj: Node, c: Node3D, id: String, ad: String) -> void:
	KA.koy(pj, KA.kur(id, ad, 1.0), c.global_position, _duz(c.face_dir()))


# ================================================================ Raikō
## Hiraishin parıltısıyla yer değiştirme (eski _flash_hop mekaniği aynen; görünüş bu tekniğin)
static func _cakim(pj: Node, who: Node3D, p: Vector3, tgt: Node3D, ground := true) -> void:
	const ID := "raiko"
	var a: Vector3 = who.global_position
	var to = p
	if ground:
		to.y = Game.ayak_yeri(to)
	who.global_position = to
	if who is CharacterBody3D:
		who.velocity = Vector3.ZERO
	if tgt and is_instance_valid(tgt) and "facing" in who:
		var d = tgt.global_position - to
		d.y = 0
		if d.length() > 0.01:
			who.facing = atan2(-d.x, -d.z)
			if who.get("model"):
				who.model.rotation.y = who.facing
	Sfx.play("whoosh", to, 1.6, 0.5)
	var yol: Vector3 = to - a
	if yol.length() > 0.3:
		var n = KA.kur(ID, "cakim", 1.0, {"boy": Vector3(1, 1, yol.length())})
		KatonLib.put(pj, n, a)
		n.look_at(a + yol, UP if absf(yol.normalized().y) < 0.98 else Vector3.RIGHT)
	if ground:
		KA.koy(pj, KA.kur(ID, "muhur", 1.0), Vector3(to.x, Game.jutsu_floor_at(to).y + 0.05, to.z))
	_isik(pj, to + UP, 2.2, 5.0, 0.2, Color(1.0, 0.85, 0.3))


static func raiko(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiko"
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 1.7)
	if tt and tt.global_position.distance_to(c.global_position) > 2.2:   # uzaktaysa sarı parıltıyla yanına
		_cakim(pj, c, tt.global_position - pj._face(c, tt) * 1.2, tt)
	pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var steps = [["slash_a", 0.1, 0.32, 0], ["slash_b", 0.28, 0.32, 0], ["kick", 0.5, 0.4, 1], ["kick", 0.7, 0.4, 1], ["knee", 0.98, 0.7, 2], ["heel", 1.3, 1.2, 3]]
	for k in steps.size():
		pj.after(float(steps[k][1]), func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			var f: Vector3 = pj._face(cc, x) if x != null and pj.live(x) else cc.face_dir()
			if x != null and pj.live(x) and cc is CharacterBody3D and int(steps[k][3]) < 2:
				cc.velocity = f * clampf((cc.global_position.distance_to(x.global_position) - 1.2) / 0.12, 0.0, 14.0)
			var kind = int(steps[k][3])
			var cp: Vector3 = cc.global_position
			if kind == 0:
				pj.anim(cc, String(steps[k][0]), 2.6)
				var y = KA.koy(pj, KA.kur(ID, "kesik", 1.0), cp + UP * 1.15, _duz(f))
				y.rotate_object_local(Vector3(0, 0, 1), 0.5 if k == 0 else PI - 0.5)
				Sfx.play("slash", cc.global_position, 1.2 + k * 0.05)
			elif kind == 1:   # dönen tekme
				pj._kick_pose(cc, 0.2)
				if cc.get("model"):
					var mt = cc.model.create_tween()
					mt.tween_property(cc.model, "rotation:y", TAU, 0.18).from(0.0)
					mt.tween_callback(func(): cc.model.rotation.y = 0.0)
				KA.koy(pj, KA.kur(ID, "tekme", 1.0), cp + UP * (0.7 if k == 2 else 1.1), _duz(f))
				Sfx.play("punch", cc.global_position, 1.1)
			elif kind == 2:   # diz çeneye: sıçrar
				if cc is CharacterBody3D:
					cc.velocity = UP * 8.0 + f * 2.0
				pj.anim(cc, "hook", 2.0)
				KA.koy(pj, KA.kur(ID, "diz", 1.0), cp, _duz(f))
				Sfx.play("punch", cc.global_position, 0.9)
			else:   # dönen topuk tekmesi: yukarıdan aşağı
				if x != null and pj.live(x):
					_cakim(pj, cc, x.global_position + UP * 2.0 - f * 0.8, x, false)
				pj._kick_pose(cc, 0.3)
				var gx: Vector3 = pj.gp(x.global_position if x != null and pj.live(x) else cc.global_position)
				KA.koy(pj, KA.kur(ID, "topuk", 1.0), gx + UP * 1.6, _duz(f))
				KA.iz(pj, ID, gx, Vector2(3.2, 3.2), 2.5, Vector3.ZERO, 0.0, "iz")
				pj.shake(0.6)
				Sfx.play("punch", cc.global_position, 0.7)
			var p = cc.global_position + UP * (1.6 if kind >= 2 else 1.1) + f * 1.2
			var info = pj.inf(cc, ID, float(steps[k][2]), {"knock": 2.0, "kind": "light" if kind < 2 else "heavy", "hitstop": 0.04 if kind < 2 else 0.08, "bleed": 2.0 if kind == 0 else 0.0})
			if kind == 2:
				info["launch"] = 8.0
			if kind == 3:
				info["launch"] = -14.0
				info["stun"] = 0.8
			var hs = pj.hit(cc, p, 2.2 if kind < 3 else 2.8, info)
			if not hs.is_empty():
				KA.koy(pj, KA.kur(ID, "kivilcim", 0.7 if kind < 2 else 1.1), hs[0].global_position + UP * 1.0, -_duz(f)))


# ================================================================ Chōkōkyaku
static func chokokyaku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "chokokyaku"
	var tt = pj.tg(c, t, 12.0)
	pj.busy(c, 0.95)
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	if tt:
		var from0 = c.global_position
		c.global_position = pj.gp(tt.global_position - d * 1.0)
		var L: float = from0.distance_to(c.global_position)
		if L > 0.3:
			KA.koy(pj, KA.kur(ID, "atilis", 1.0, {"boy": Vector3(1, 1, L)}), pj.gp(from0), _duz(c.global_position - from0))
	pj._kick_pose(c, 0.2)
	pj.after(0.08, func():   # dize alçak tekme
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var p = cc.global_position + UP * 0.5 + cc.face_dir() * 1.0
		Sfx.play("punch", p, 1.2)
		var hs = pj.hit(cc, p, 1.6, pj.inf(cc, ID, 0.6, {"knock": 0.0, "kind": "light", "hitstop": 0.05, "slow": 2.0}))
		KA.koy(pj, KA.kur(ID, "parilti", 1.6 if hs.size() > 0 else 0.9), p, -_duz(cc.face_dir())))
	pj.after(0.3, func():   # kayarak arkasına
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or not pj.live(cc):
			return
		var a: Vector3 = cc.global_position
		var b: Vector3 = pj.gp((x.global_position if x != null and pj.live(x) else a + d * 2.0) + d * 1.0)
		pj.anim(cc, "crouch", 2.0)
		var mt = cc.create_tween()
		mt.tween_property(cc, "global_position", b, 0.14)
		var L: float = maxf(0.5, a.distance_to(b))
		KA.iz(pj, ID, a.lerp(b, 0.5), Vector2(1.2, L + 0.6), 3.0, _duz(b - a), 0.0, "iz")   # iki ayağın sürtünme izi
		KA.koy(pj, KA.kur(ID, "toz", 1.0, {"boy": Vector3(1, 1, L)}), pj.gp(a), _duz(b - a))
		Sfx.play("step_sand", a, 1.0))
	pj.after(0.5, func():   # aynı dize: havaya uçurur
		var cc = cw.get_ref()
		var x = tw.get_ref() if tw else null
		if cc == null or not pj.live(cc):
			return
		if x != null and pj.live(x):
			pj._face(cc, x)
		pj._kick_pose(cc, 0.3)
		var p = cc.global_position + UP * 0.6 + cc.face_dir() * 1.0
		KA.koy(pj, KA.kur(ID, "sutun", 1.0), p, _duz(cc.face_dir()))   # yukarı fışkıran altın tekme sütunu
		KA.koy(pj, KA.kur(ID, "halka", 1.0), pj.gp(p) + UP * 0.06, _duz(cc.face_dir()))
		_isik(pj, p + UP, 6.0, 9.0, 0.3, Color(1.0, 0.8, 0.4))
		pj.shake(0.5)
		Sfx.play("punch", p, 0.8)
		var hs = pj.hit(cc, p, 1.9, pj.inf(cc, ID, 1.4, {"knock": 2.0, "launch": 13.0, "kind": "heavy", "hitstop": 0.1}))
		if hs.size() > 0:
			KA.koy(pj, KA.kur(ID, "parilti", 2.4), hs[0].global_position + UP * 0.7, -_duz(cc.face_dir())))


# ================================================================ Ryūbikyaku
static func ryubikyaku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "ryubikyaku"
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 1.35)
	pj._jump_at(c, tt, 0.0, 10.0 if tt and tt.global_position.distance_to(c.global_position) > 2.6 else 1.5)
	var cw = weakref(c)
	var h = pj._kubi_step(c, 1, 1.25)
	pj.after(h, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		_kubi(pj, cc, ID, "kesik")
		Sfx.play("swing_heavy", cc.global_position, 0.9)
		Combat.hit_zone(cc, pj.gp(cc.global_position), cc.face_dir(), 3.3, 75.0, 2.4, pj.inf(cc, ID, 1.9, {"knock": 2.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.09})))
	pj.after(h + 0.3, func():   # gövde dönerek tekme
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if cc.get("model"):
			var mt = cc.model.create_tween()
			mt.tween_property(cc.model, "rotation:y", TAU, 0.22).from(0.0)
			mt.tween_callback(func(): cc.model.rotation.y = 0.0)
		pj._kick_pose(cc, 0.3)
		KA.koy(pj, KA.kur(ID, "toz", 1.0), pj.gp(cc.global_position)))
	pj.after(h + 0.46, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var f: Vector3 = cc.face_dir()
		var p = cc.global_position + UP * 1.1 + f * 1.3
		pj.shake(0.5)
		Sfx.play("punch", p, 0.7)
		var hs = pj.hit(cc, p, 2.2, pj.inf(cc, ID, 1.5, {"knock": 22.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.1, "dir": f}))
		KA.koy(pj, KA.kur(ID, "patla", 1.0 if not hs.is_empty() else 0.65), p, _duz(f)))


# ================================================================ Tenkoku
static func tenkoku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "tenkoku"
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 2.2)
	pj._jump_at(c, tt, 0.0, 10.0 if tt and tt.global_position.distance_to(c.global_position) > 2.2 else 1.5)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj._kick_pose(c, 0.25)
	pj.after(0.16, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var f: Vector3 = cc.face_dir()
		Sfx.play("punch", cc.global_position, 1.0)
		var p: Vector3 = cc.global_position + UP * 1.0 + f * 1.2
		if not pj.mhit(cc, p, 2.0, pj.inf(cc, ID, 0.45, {"knock": 1.0, "kind": "light", "hitstop": 0.04, "stun": 0.5})).is_empty():
			KA.koy(pj, KA.kur(ID, "tap", 1.0), p, _duz(f)))
	var seq = [[0, 0.3], [3, 0.92], [2, 1.55]]
	for k in 3:
		pj.after(float(seq[k][1]), func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			if x != null and pj.live(x):
				pj._face(cc, x)
				if cc is CharacterBody3D:
					cc.velocity = cc.face_dir() * clampf((cc.global_position.distance_to(x.global_position) - 1.8) / 0.2, 0.0, 12.0)
			var hh = pj._kubi_step(cc, int(seq[k][0]), 1.35)
			var last = k == 2
			pj.after(hh, func():
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				_kubi(pj, c2, ID, "kesik%d" % (k + 1))
				Sfx.play("swing_heavy", c2.global_position, 0.9 + k * 0.08)
				var info = pj.inf(c2, ID, 1.9 if last else 0.6, {"knock": 2.0 if last else 1.5, "launch": 12.0 if last else 0.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.1 if last else 0.05})
				var hz = Combat.hit_zone(c2, pj.gp(c2.global_position), c2.face_dir(), 3.2, 60.0, 3.0, info)
				if last:
					for e in hz:
						KA.koy(pj, KA.kur(ID, "yukari", 1.0), pj.gp(e.global_position))
					pj.shake(0.5)))


# ================================================================ Jikoku
static func jikoku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "jikoku"
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 2.75)
	pj._jump_at(c, tt, 0.0, 10.0 if tt and tt.global_position.distance_to(c.global_position) > 2.2 else 1.5)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj._kick_pose(c, 0.25)
	pj.after(0.16, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		Sfx.play("punch", cc.global_position, 1.0)
		var p = cc.global_position + UP * 1.0 + cc.face_dir() * 1.2
		var hs = pj.hit(cc, p, 2.0, pj.inf(cc, ID, 0.4, {"knock": 1.0, "kind": "light", "hitstop": 0.04, "stun": 0.5}))
		if not hs.is_empty():
			KA.koy(pj, KA.kur(ID, "tap", 1.0), p, _duz(cc.face_dir())))
	var close = func(cc: Node3D) -> void:
		var x = tw.get_ref() if tw else null
		if x != null and pj.live(x):
			pj._face(cc, x)
			if cc is CharacterBody3D:
				cc.velocity = cc.face_dir() * clampf((cc.global_position.distance_to(x.global_position) - 1.4) / 0.2, 0.0, 12.0)
	pj.after(0.3, func():   # dönen çift biçme (iki vuruş)
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		close.call(cc)
		var hh = pj._kubi_step(cc, 3, 1.3)
		for q in 2:
			pj.after(hh + q * 0.42, func():
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				_kubi(pj, c2, ID, "kesik_a" if q == 0 else "kesik_b")
				Sfx.play("swing_heavy", c2.global_position, 1.0)
				Combat.hit_zone(c2, pj.gp(c2.global_position), c2.face_dir(), 3.2, 80.0, 2.6, pj.inf(c2, ID, 0.55, {"knock": 1.5, "kind": "heavy", "bleed": 3.0, "hitstop": 0.05}))))
	for q in 2:   # dirsek, yumruk (boş sol el)
		pj.after(1.35 + q * 0.2, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			close.call(cc)
			pj.anim(cc, "hook" if q == 0 else "jab", 2.2)
			var p = cc.global_position + UP * 1.2 + cc.face_dir() * 1.1
			Sfx.play("punch", p, 1.1 - q * 0.1)
			var hs = pj.hit(cc, p, 1.9, pj.inf(cc, ID, 0.4, {"knock": 1.0, "kind": "light", "hitstop": 0.04}))
			if not hs.is_empty():
				KA.koy(pj, KA.kur(ID, "tap", 1.0), p, _duz(cc.face_dir())))
	pj.after(1.85, func():   # baş üstünden ağır iniş
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		close.call(cc)
		var hh = pj._kubi_step(cc, 5, 1.25)
		pj.after(hh, func():
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2):
				return
			var f: Vector3 = c2.face_dir()
			var at: Vector3 = pj.gp(c2.global_position + f * 2.2)
			_kubi(pj, c2, ID, "inis")
			var g0: Vector3 = pj.gp(c2.global_position)
			KA.koy(pj, KA.kur(ID, "yarik", 1.0), g0, _duz(f))   # boyuna yer yarığı: topaklar + iki yana toz
			KA.iz(pj, ID, pj.gp(c2.global_position + f * 3.9), Vector2(1.6, 6.2), 4.0, _duz(f), 0.0, "iz")
			pj.shake(0.7)
			Sfx.play("boom", at, 1.0)
			Combat.hit_zone(c2, pj.gp(c2.global_position), f, 3.6, 35.0, 3.0, pj.inf(c2, ID, 1.7, {"knock": 24.0, "launch": 2.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.12, "dir": f}))))
