extends RefCounted
## Sentō v2 (Suiton rehberi kart 006): Yagura'nın sopasıyla su sarılı üç darbe, sonra kanca ile rakibi baş üstünden arkaya fırlatış.
## Oynanış eskisiyle birebir (suiton_g15.sento): hedef 9 m, meşgul 1.35, hedefe atılış (2.3 m'den uzaksa 11); 0.1 + k·0.22 sn'de üç darbe
## (slash_a / slash_b / slash_a, 2.4 hız; sopa ucu + 0.2 yukarı, 2.0 m, çarpan 0.45, itme 1.5, hafif, duraklama 0.04);
## 0.82 sn'de kanca (hook 1.6): rakip 3.4 m içindeyse 0.16 sn'de 2.4 m üstüne, 0.17 sn sonra 0.35 sn'de 6 m arkaya + vuruş (1.5, itme 26,
## kaldırma 5, ağır, duraklama 0.1, yön arka); değilse sopa ucunda 2.2 m (1.0, itme 18, ağır).
## Görsel: plan/blender/suiton/v2/sento.py → data/fx_sento.bin (sarmal su sopayı sarar, darbe yayında hilal, kanca yayı, su kuyruğu).

const ID := "sento"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	# --- oynanış (eski kayıttan birebir)
	var tt = pj.tg(c, t, 9.0)
	pj.busy(c, 1.35)
	pj._jump_at(c, tt, 0.0, 11.0 if tt and tt.global_position.distance_to(c.global_position) > 2.3 else 1.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var keys = ["slash_a", "slash_b", "slash_a"]
	for k in 3:
		pj.after(0.1 + k * 0.22, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			if x != null and pj.live(x):
				pj._face(cc, x)
			pj.anim(cc, keys[k], 2.4)
			_sarili(pj, v, cc)
			_yay(v, cc, pj.hand_pos(cc), cc.face_dir(), k)
			var p = pj._club_tip(cc) + Vector3.UP * 0.2
			Sfx.play("water", p, 1.4)
			var hs = pj.hit(cc, p, 2.0, pj.inf(cc, ID, 0.45, {"knock": 1.5, "kind": "light", "element": "suiton", "hitstop": 0.04}))
			if not hs.is_empty():
				_sap(v, hs[0].global_position + Vector3.UP * 1.0, cc.face_dir(), 0.8))
	pj.after(0.82, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		pj.anim(cc, "hook", 1.6)
		_kanca(v, cc.global_position, cc.face_dir())
		if x != null and pj.live(x) and x.global_position.distance_to(cc.global_position) < 3.4:
			var back: Vector3 = -cc.face_dir()
			var xt = x.create_tween()
			xt.tween_property(x, "global_position", cc.global_position + Vector3.UP * 2.4, 0.16)
			pj.after(0.17, func():
				var c2 = cw.get_ref()
				var x2 = tw.get_ref() if tw else null
				if c2 == null or x2 == null or not pj.live(c2) or not pj.live(x2):
					return
				var xt2 = x2.create_tween()
				xt2.tween_property(x2, "global_position", x2.global_position + back * 6.0 + Vector3.UP * 0.5, 0.35).set_ease(Tween.EASE_OUT)
				_sap(v, x2.global_position, back, 1.2)
				_kuyruk(v, x2, back)
				Sfx.play("swing_staff", x2.global_position, 0.8)
				x2.take_hit(pj.inf(c2, ID, 1.5, {"knock": 26.0, "launch": 5.0, "kind": "heavy", "element": "suiton", "hitstop": 0.1, "dir": back})))
		else:
			var hs = pj.hit(cc, pj._club_tip(cc), 2.2, pj.inf(cc, ID, 1.0, {"knock": 18.0, "kind": "heavy", "element": "suiton"}))
			if not hs.is_empty():
				_sap(v, hs[0].global_position + Vector3.UP * 1.0, cc.face_dir(), 1.2))


## Sopayı saran sarmal: 0.25 sn boyunca el → uç hattını izler, döner, sonra uçtan çözülür
static func _sarili(pj, v: Dictionary, cc: Node3D) -> void:
	if v.is_empty():
		return
	var n := O.mi(v, "sarili", O.su("W"), {"dalga": 0.02, "akis": 4.0})
	O.sahne().add_child(n)
	var tut := {"c": weakref(cc)}
	O.surec(n, 0.3, func(x: float):
		var c2: Node3D = (tut["c"] as WeakRef).get_ref()
		if c2 == null:
			n.visible = false
			return
		var h: Vector3 = pj.hand_pos(c2)
		var tip: Vector3 = pj._club_tip(c2)
		var L := maxf(0.6, h.distance_to(tip))
		var b := Basis.looking_at((tip - h).normalized(), Vector3.UP).rotated((tip - h).normalized(), x * 18.0)
		n.global_transform = Transform3D(b.scaled(Vector3(1, 1, L / 1.6)), h)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.18) / 0.12, 0.0, 1.0)))


## Darbe yayında kalan hilal şerit (slash_b ters yönde süpürür)
static func _yay(v: Dictionary, cc: Node3D, h: Vector3, f: Vector3, k: int) -> void:
	if v.is_empty():
		return
	var n := O.mi(v, "yay", O.su("W"), {"dalga": 0.02, "akis": 3.0})
	O.sahne().add_child(n)
	var b := Basis.looking_at(f, Vector3.UP).rotated(f, 0.35 if k == 1 else -0.35)
	var p := Vector3(cc.global_position.x, h.y, cc.global_position.z)
	n.global_transform = Transform3D(b.scaled(Vector3(-1.0 if k == 1 else 1.0, 1, 1)), p)
	O.surec(n, 0.32, func(x: float):
		n.set_instance_shader_parameter("sonum", clampf(x / 0.3, 0.0, 1.0)))


static func _sap(v: Dictionary, p: Vector3, d: Vector3, s: float) -> void:
	Sfx.play("water", p, 1.3, 0.6)
	if v.is_empty():
		return
	var n := O.mi(v, "sap", O.su("W"), {"dalga": 0.03, "akis": 2.0})
	O.sahne().add_child(n)
	var dn := d.normalized() if d.length() > 0.01 else Vector3.FORWARD
	var b := Basis.looking_at(dn, Vector3.UP if absf(dn.y) < 0.95 else Vector3.RIGHT)
	O.surec(n, 0.35, func(x: float):
		var k := s * (0.3 + 0.7 * pow(clampf(x / 0.1, 0.0, 1.0), 0.6))
		n.global_transform = Transform3D(b.scaled(Vector3(k, k, k)), p)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.25, 0.0, 1.0)))
	if O.kamera_uzak(p) < 35.0:
		var dm := O.damla(14, 0.3, dn + Vector3.UP * 0.3, 45.0, 3.0, 7.0)
		O.sahne().add_child(dm)
		dm.global_position = p
		dm.emitting = true
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)


## Kanca yayı: önden başın üstünden arkaya açılan su yarım çemberi (baştan sona çözülür)
static func _kanca(v: Dictionary, at: Vector3, f: Vector3) -> void:
	Sfx.play("water", at, 0.9, 0.7)
	if v.is_empty():
		return
	var n := O.mi(v, "kanca", O.su("W"), {"dalga": 0.03, "akis": -4.0})
	O.sahne().add_child(n)
	n.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), at)
	O.surec(n, 0.55, func(x: float):
		n.scale = Vector3(1, 0.85 + 0.15 * clampf(x / 0.15, 0.0, 1.0), 1)
		n.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.35, 0.0, 1.0)))
	var g := Game.jutsu_floor_at(at)
	O.YI.ekle(g, 1.6, O.YI.SU, 4.0, -f, 0.6)


## Savrulan rakibin ardında kuyruk (0.4 sn onu izler)
static func _kuyruk(v: Dictionary, x: Node3D, back: Vector3) -> void:
	if v.is_empty():
		return
	var n := O.mi(v, "kuyruk", O.su("W"), {"dalga": 0.05, "akis": 3.0, "salinim": 0.1})
	O.sahne().add_child(n)
	var tut := {"x": weakref(x)}
	var b := Basis.looking_at(back, Vector3.UP)
	O.surec(n, 0.55, func(k: float):
		var x2: Node3D = (tut["x"] as WeakRef).get_ref()
		if x2 != null and k < 0.4:
			n.global_transform = Transform3D(b.scaled(Vector3.ONE * (0.5 + 0.5 * clampf(k / 0.1, 0.0, 1.0))), x2.global_position + Vector3.UP * 1.0)
		n.set_instance_shader_parameter("sonum", clampf((k - 0.25) / 0.3, 0.0, 1.0)))
