extends RefCounted
## Raiton grup 4. Görünen her şey Blender'dan: plan/blender/raiton/grup_e.py (2. tur canlı şimşek dili).
## Hasar, menzil, süre, sersemletme eski kayıttaki (RaitonFXA/B) değerlerle; yalnız görünüş ve ses yeni.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")
const G1 = preload("res://scripts/combat/fx/raiton_g1.gd")
const MAVI := Color(0.45, 0.75, 1.0)


## a -> b köprü parçası (+Y 0..1, boy L); yükseklik ölçeği 'kal'
static func _kunai() -> Node3D:   # oyundaki kunai modeli (kabza 0, namlu +Z) → kök -Z'ye bakan düğüm (KA.koy ile aynı yön)
	var n := Node3D.new()
	var mi := MeshInstance3D.new()
	mi.mesh = CharacterModel.bl_weapon_mesh("kunai")
	mi.rotation_degrees = Vector3(0, 180, 0)
	n.add_child(mi)
	return n


static func _kopru(pj: Node, id: String, ad: String, a: Vector3, b: Vector3, o := {}, kal := 1.0) -> Node3D:
	var L := a.distance_to(b)
	var oo := o.duplicate()
	oo["boy"] = Vector3(kal, kal, maxf(L, 0.05)) / maxf(1.0, VFX.yog)
	var d = KA.kur(id, ad, 1.0, oo)
	KatonLib.put(pj, d, a)
	if L > 0.05:
		d.look_at(b, Vector3.UP if absf((b - a).normalized().y) < 0.98 else Vector3.RIGHT)
	return d


# ================================================================ Raiton: Kaminari Shibari
static func kaminari_shibari(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "raiton_kaminari_shibari"
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.7)
	if tt == null:
		return
	_kopru(pj, ID, "firlat", pj.hand_pos(c, true), tt.global_position + Vector3.UP)
	pj.st(tt, "bind", 3.0)
	var h = tt.get("height")
	tt.add_child(KA.kur(ID, "zincir", (float(h) / 1.75 if h != null else 1.0) / maxf(1.0, VFX.yog), {"omur": 3.0, "sonme": 0.15, "dogus": 0.1}))
	G1._isik(pj, tt.global_position + Vector3.UP, 4.0, 8.0, 0.25, MAVI)
	var tw: WeakRef = weakref(tt)
	var cw: WeakRef = weakref(c)
	pj.every(3.0, 0.5, func(_i, _k):
		var tx = tw.get_ref()
		var cx = cw.get_ref()
		if tx != null and cx != null and pj.live(tx):
			tx.take_hit(pj.inf(cx, ID, 0.2, {"knock": 0.0, "kind": "light", "element": "raiton"})), Callable())
	Sfx.play("thunder", tt.global_position, 1.3)


# ================================================================ Denkō Sekka
static func denko_sekka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "denko_sekka"
	pj.busy(c, 0.3)
	var tt = pj.tg(c, t, 18.0)
	var a: Vector3 = c.global_position
	var b: Vector3 = pj.gp((tt.global_position - (tt.global_position - a).normalized() * 1.5) if tt else a + c.face_dir() * 14.0)
	_kopru(pj, ID, "cizgi", a + Vector3.UP, b + Vector3.UP)
	c.global_position = b
	KA.koy(pj, KA.kur(ID, "varis", 0.8), b + Vector3.UP, G1._yassi(b - a))
	G1._isik(pj, b + Vector3.UP, 6.0, 10.0, 0.2, MAVI)
	for e in pj.enemies_near(c, a.lerp(b, 0.5), a.distance_to(b) * 0.5 + 1.5):
		if pj.live(e):
			for h in pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c, ID, 0.8, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.6})):
				G1._isabet(h, ID, 0.6)
	Sfx.play("chidori", b, 1.6, 0.5)


# ================================================================ Raiton: Denki Ito Wana
static func kaminarimon_denki_ito(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kaminarimon_denki_ito"
	pj.busy(c, 0.6)
	var d: Vector3 = pj.fwd(c, t)
	var side := d.cross(Vector3.UP).normalized()
	var ga := pj.gp(c.global_position + d * 6.0 + side * 4.0)
	var gb := pj.gp(c.global_position + d * 6.0 - side * 4.0)
	var a := ga + Vector3.UP
	var b := gb + Vector3.UP
	for q in [ga, gb]:   # iki kunai yere saplanır; tel sap hizasından gerilir
		var k = _kunai()   # oyundaki kunai, ucu yere saplı
		pj.get_tree().current_scene.add_child(k)
		k.global_position = q + Vector3.UP * 0.25
		k.look_at(q - Vector3.UP, d)
		pj.free_after(8.0, k)
	_kopru(pj, ID, "tel", a, b, {"omur": 8.0, "sonme": 0.3})
	var cw: WeakRef = weakref(c)
	pj.every(8.0, 0.15, func(_i, _k):
		var cx = cw.get_ref()
		if cx == null:
			return
		for e in pj.enemies_near(cx, (a + b) * 0.5, 4.5):
			var p: Vector3 = e.global_position + Vector3.UP
			var ab := b - a
			var tpar := clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
			if (a + ab * tpar).distance_to(p) < 1.0:
				pj.st(e, "stun", 1.0)
				e.take_hit(pj.inf(cx, ID, 0.3, {"knock": 2.0, "kind": "light", "element": "raiton"}))
				_kopru(pj, ID, "atla", a + ab * tpar, p)
				G1._isabet(e, ID, 0.35), Callable())
	Sfx.play("chidori", c.global_position, 1.6)


# ================================================================ Raiton: Raikō Sō
static func kaminarimon_raikou(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kaminarimon_raikou"
	pj.busy(c, 0.5)
	var d: Vector3 = pj.fwd(c, t)
	var start: Vector3 = c.global_position
	var end := pj.gp(start + d * 16.0)
	_kopru(pj, ID, "serit", start + Vector3.UP, end + Vector3.UP)
	var yd := G1._yassi(end - start)
	KA.iz(pj, ID, pj.gp((start + end) * 0.5), Vector2(1.8, start.distance_to(end)), 6.0, yd)
	c.global_position = end
	G1._isik(pj, end + Vector3.UP, 5.0, 9.0, 0.2, MAVI)
	for e in Combat.hit_zone(c, start, d, 16.0, 10.0, 2.0, pj.inf(c, ID, 1.4, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 0.5})):
		if e is Node3D:
			G1._isabet(e, ID, 0.5)
	Sfx.play("thunder", c.global_position, 1.4)


# ================================================================ Raiton: Raikyū no Ame
static func kaminarimon_raikyu_ame(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "kaminarimon_raikyu_ame"
	pj.busy(c, 0.9)
	var at := pj.gp(Jutsu._aim_ground(c, t, 10.0, 20.0))
	for k in 10:
		pj.after(0.2 + k * 0.1, func():
			var q: Vector3 = pj.gp(at + Vector3(randf_range(-5, 5), 0, randf_range(-5, 5)))
			var top = KA.kur(ID, "top", 1.2, {"omur": 0.4, "sonme": 0.05})
			KatonLib.put(pj, top, q + Vector3.UP * 14.0)
			var tw = top.create_tween()
			tw.tween_property(top, "global_position", q + Vector3.UP * 0.4, 0.35).set_ease(Tween.EASE_IN)
			tw.tween_callback(func():
				KA.koy(pj, KA.kur(ID, "patla"), q, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
				KA.iz(pj, ID, q, Vector2(3.0, 3.0) * VFX.yog, 6.0)
				G1._isik(pj, q + Vector3.UP, 4.0, 8.0, 0.2, MAVI)
				if pj.live(c):
					for e in pj.hit(c, q + Vector3.UP, 2.2, pj.inf(c, ID, 0.6, {"knock": 4.0, "kind": "heavy", "element": "raiton", "stun": 0.3})):
						G1._isabet(e, ID, 0.3)))
	Sfx.play("thunder", at, 0.9)
