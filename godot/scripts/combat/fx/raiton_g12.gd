extends RefCounted
## Raiton grup 12. Görünen her şey Blender'dan: plan/blender/raiton/grup_m.py (2. tur canlı şimşek dili; Raikage modu beyaz-altın).
## Hasar, menzil, süre, sersemletme eski kayıttaki değerlerle; yalnız görünüş ve ses yeni (ekran parlaması / gök karartma kalktı).

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const G4 = preload("res://scripts/combat/fx/raiton_g4.gd")
const G6 = preload("res://scripts/combat/fx/raiton_g6.gd")
const MAVI := Color(0.45, 0.75, 1.0)
const ALTIN := Color(1.0, 0.92, 0.6)


# ================================================================ Raisō: Ikazuchi no Utage
static func _tut(c: Node3D, id: String, sn: float, el := "Right") -> Node3D:   # oyundaki silah modeli ele (Blender silahı varsa o)
	var m = c.get("model")
	return m.hold_temp(id, sn, el) if m != null and m.has_method("hold_temp") else null


static func ikazuchi_no_utage(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiso_ikazuchi_no_utage"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 30.0)
	var at := pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var cw: WeakRef = weakref(c)
	var tw = weakref(tt) if tt else null
	for k in 10:
		pj.after(0.3 + k * 0.12, func():
			var cc = cw.get_ref()
			var x = tw.get_ref() if tw else null
			var p: Vector3 = at + Vector3(randf_range(-6, 6), 0, randf_range(-6, 6))
			if k % 3 == 0 and x != null and pj.live(x):
				p = x.global_position
			p = pj.gp(p)
			var yon := Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)
			KA.koy(pj, KA.kur(ID, "cakma%d" % (k % 3)), p, yon)
			KA.iz(pj, ID, p, Vector2(2.8, 2.8) * VFX.yog, 7.0, yon)
			G1._isik(pj, p + Vector3.UP * 3.0, 6.0, 14.0, 0.2, MAVI)
			Sfx.play("thunder", p, randf_range(0.9, 1.2))
			if cc != null and pj.live(cc):
				for e in pj.hit(cc, p + Vector3.UP, 2.6, pj.inf(cc, ID, 0.35, {"knock": 6.0, "launch": 3.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
					G1._isabet(e, ID, 0.6))
	pj.shake(0.8)
	Sfx.play("thunder", at, 0.9)


# ================================================================ Raiton: Kage Bunshin no Jutsu
static func kage_bunshin(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "raiton_kage_bunshin_no_jutsu"
	pj.busy(c, 0.4)
	var at := pj.gp(c.global_position + c.face_dir().cross(Vector3.UP) * 2.5)
	KA.koy(pj, KA.kur(ID, "inis"), at, c.face_dir())   # klon bir yıldırımla iner
	G1._isik(pj, at + Vector3.UP, 5.0, 8.0, 0.3, MAVI)
	var d = pj.decoy(c, at, 10.0, func(pos):
		_bosal(pj, c, pos))
	if d:
		d.set_meta("no_smoke", true)   # dağılınca duman değil, kendi boşalması
		var h = d.get("height")
		d.add_child(KA.kur(ID, "beden", (float(h) / 1.75 if h != null else 1.0) / maxf(1.0, VFX.yog), {"omur": 10.0, "sonme": 0.2}))
	Sfx.play("chidori", at, 1.2)


static func _bosal(pj: PathJutsu, c: Node3D, pos: Vector3) -> void:
	const ID := "raiton_kage_bunshin_no_jutsu"
	var g := pj.gp(pos)
	KA.koy(pj, KA.kur(ID, "bosal"), g, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
	KA.iz(pj, ID, g, Vector2(6.0, 6.0) * VFX.yog, 9.0)
	G1._isik(pj, pos + Vector3.UP, 9.0, 12.0, 0.35, MAVI)
	if not is_instance_valid(c):
		return
	for e in pj.hit(c, pos + Vector3.UP, 4.0, pj.inf(c, ID, 1.2, {"knock": 6.0, "kind": "heavy", "element": "raiton"})):
		pj.st(e, "stun", 2.0)
		G1._isabet(e, ID, 2.0)


# ================================================================ Raiton: Rengō Raibakudan
static func rengo_raibakudan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_rengo_raibakudan"
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 30.0)
	var at: Vector3 = (tt.global_position + Vector3.UP * 1.2) if tt else c.global_position + pj.fwd(c, t) * 12.0 + Vector3.UP * 1.2
	for k in 5:   # beş kürecik yapanın çevresinde belirir, sonra hedefte birleşir
		var a := TAU * k / 5.0
		var p0: Vector3 = c.global_position + Vector3(cos(a) * 2.0, 2.2, sin(a) * 2.0)
		var orb = KA.kur(ID, "kure", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.85, "sonme": 0.02, "dogus": 0.15})
		KatonLib.put(pj, orb, p0)
		var otw = orb.create_tween()
		otw.tween_interval(0.3)
		otw.tween_property(orb, "global_position", at, 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	pj.after(0.85, func():
		var yon := Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)
		KA.koy(pj, KA.kur(ID, "bomba"), at, yon)
		G1._isik(pj, at, 14.0, 24.0, 0.4, MAVI)
		var g: Vector3 = Game.jutsu_floor_at(at)
		if at.y - g.y < 4.0:
			KA.koy(pj, KA.kur(ID, "kaya"), g, yon)
			pj.after(0.5, func():
				KA.koy(pj, KA.kur(ID, "yarik", 1.0, {"omur": 10.0, "sonme": 0.8}), g, yon))
			KA.iz(pj, ID, g, Vector2(8.0, 8.0) * VFX.yog, 12.0, yon)
		if pj.live(c):
			for e in pj.hit(c, at, 7.0, pj.inf(c, ID, 2.4, {"knock": 14.0, "launch": 6.0, "kind": "heavy", "element": "raiton", "stun": 1.2})):
				G1._isabet(e, ID, 1.2)
		Sfx.play("thunder", at, 0.6)
		pj.shake(1.2))
	Sfx.play("thunder", c.global_position, 1.0)


# ================================================================ Raiton Chakura Mōdo
static func chakura_modo(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	const ID := "raiton_chakura_modo"
	pj.busy(c, 0.6)
	var MD = LazyFx.g("Modes")
	var D: float = MD.mode_s(ID)
	var snap: Dictionary = MD.fx_begin(c)
	var h = c.get("height")
	c.add_child(KA.kur(ID, "manto", (float(h) / 1.75 if h != null else 1.0) / maxf(1.0, VFX.yog), {"omur": D, "sonme": 0.3, "dogus": 0.1}))
	var isik := OmniLight3D.new()
	isik.light_color = ALTIN
	isik.light_energy = 2.0
	isik.omni_range = 6.0
	isik.position = Vector3.UP * 1.1
	c.add_child(isik)
	var fxn: Array = MD.fx_new(c, snap)
	var g := pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "ates"), g, c.face_dir())
	KA.iz(pj, ID, g, Vector2(6.0, 6.0) * VFX.yog, 9.0, c.face_dir())
	G1._isik(pj, c.global_position + Vector3.UP, 8.0, 14.0, 0.3, ALTIN)
	if c is Player:
		Buffs.add(ID, D, {"speed": 1.3, "melee": 1.25, "armor": 0.9, "_desc": "refleks şimşek kaçışı, sana vuranı çarpar"})
	elif c.has_method("add_buff"):
		c.add_buff(ID, D, {"speed": 1.3, "melee": 1.25, "armor": 0.9})
	c.set_meta("rai_reflex", 0.3)
	var cw: WeakRef = weakref(c)
	MD.watch(c, ID, D, 0.25, func(_i):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		for e in pj.enemies_near(cc, cc.global_position, 2.2):   # yakına gelen çarpılır
			if pj.live(e):
				G4._kopru(pj, ID, "carp", cc.global_position + Vector3.UP, e.global_position + Vector3.UP)
				pj.hit(cc, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(cc, ID, 0.12, {"knock": 2.0, "kind": "light", "element": "raiton", "stun": 0.4})), func():
		var cc = cw.get_ref()
		if cc != null:
			cc.remove_meta("rai_reflex")
		MD.fx_kill(fxn))
	Sfx.play("chidori", c.global_position, 0.7)


# ================================================================ Chidori Kōken
static func chidori_koken(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "chidori_koken"
	pj.busy(c, 0.9)
	var d: Vector3 = pj.fwd(c, t)
	_tut(c, "chokuto", 0.85)   # oyundaki chokuto elde
	var ba = pj.bone_attach(c, "RightHand")
	if ba:   # kılıca akan Chidori ışıktan bıçak gibi uzar
		var k = KA.kur(ID, "kilic", 1.0 / maxf(1.0, VFX.yog), {"omur": 0.8, "sonme": 0.08, "dogus": 0.12})
		k.rotation_degrees = Vector3(90, 0, 0)
		ba.add_child(k)
		pj.free_after(0.85, ba)
	pj.after(0.35, func():
		if not pj.live(c):
			return
		pj.anim(c, "slash_c", 1.5)
		var at: Vector3 = c.global_position + Vector3.UP * 1.2
		KA.koy(pj, KA.kur(ID, "supur"), at, d)
		G1._isik(pj, at + d * 2.0, 5.0, 9.0, 0.2, MAVI)
		for e in Combat.hit_zone(c, c.global_position, d, 4.5, 120.0, 2.0, pj.inf(c, ID, 1.8, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.8, "dir": d})):
			if e is Node3D:
				G1._isabet(e, ID, 0.8))
	Sfx.play("chidori", c.global_position, 1.1)
