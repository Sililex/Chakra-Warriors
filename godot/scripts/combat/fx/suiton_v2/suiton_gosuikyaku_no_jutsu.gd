extends RefCounted
## Suiton: Gōsuikyaku no Jutsu v2 (Suiton rehberi kart 018): uyluk ve baldırda toplanan su gücüyle düz tekme.
## Oynanış eskisiyle birebir (suiton_g17.gosuikyaku): menzil 16, 10 sn hız ×1.25 + yakın dövüş ×1.2 (oyuncu bufu / düşman add_buff),
## uyluk kemikleri 0.3 sn'de ×2.1 şişer, 9.4 sn sonra 0.3 sn'de söner; meşguliyet 0.85, "crouch" 2.0, 0.32 sn sonra düz hatta sıçrama
## (1.5 / 44), tekme pozu 0.45, 0.4 sn boyunca her kare 1.9 m küre: 3.2 hasar, savurma 22 / 4, sersemletme 0.8 (tek isabet), sarsıntı 0.6.
## Görsel: plan/blender/suiton/v2/suiton_gosuikyaku_no_jutsu.py → data/fx_suiton_gosuikyaku_no_jutsu.bin. Hazırlıkta her bacakta basınç
## bileziği ayak bileğinden kalçaya yürür; kalkışta topuktan iki alçak jet geriye açılır; tekmede su ayak tabanından yayılır (yalnız gerçek
## isabette); hız etkisi sürerken yalnız adımlarda kısa damlalar. Süre yenilenince ikinci görsel kök kurulmaz (aynı kök süresini tazeler).

const ID := "suiton_gosuikyaku_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 16.0)
	var m = c.get("model")
	var ov = m.overlay if m and m.get("overlay") else null
	if c is Player:
		Buffs.add("gosuikyaku", 10.0, {"speed": 1.25, "melee": 1.2, "_name": "Gōsuikyaku", "_desc": "su pompalanmış bacak kasları"})
	elif c.has_method("add_buff"):
		c.add_buff("gosuikyaku", 10.0, {"speed": 1.25, "melee": 1.2})
	if ov:
		var bones = ["RightUpperLeg", "LeftUpperLeg"]
		var mw = weakref(m)
		var setb = func(x: float):
			var mm = mw.get_ref()
			if mm != null and mm.get("overlay"):
				for bn in bones:
					mm.overlay.bulk[bn] = x
		var tw = c.create_tween()
		tw.tween_method(setb, 1.0, 2.1, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_interval(9.4)
		tw.tween_method(setb, 2.1, 1.0, 0.3)
		tw.tween_callback(func():
			var mm = mw.get_ref()
			if mm != null and mm.get("overlay"):
				for bn in bones:
					mm.overlay.bulk.erase(bn))
	_basinc(v, c)
	_adimlar(c)
	pj.busy(c, 0.85)
	pj.anim(c, "crouch", 2.0)
	Sfx.play("water", c.global_position, 1.3)
	Sfx.play("charge", c.global_position, 0.7, 0.35)   # basınç pompası
	var cw: WeakRef = weakref(c)
	var tw2 = weakref(tt) if tt else null
	var go = func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw2.get_ref() if tw2 else null
		var g0 = pj.gp(cc.global_position)
		var d = pj._jump_at(cc, x if x != null and pj.live(x) else null, 1.5, 44.0)   # düz hatta sıçrama
		pj._kick_pose(cc, 0.45)
		Sfx.play("whoosh", cc.global_position, 0.8)
		_jet(v, g0, _duz(d))
		var s = {"hit": false}
		var fly = func(_i, _k):
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2) or s["hit"]:
				return
			var hs = pj.hit(c2, c2.global_position + Vector3.UP * 1.0 + d * 1.4, 1.9, pj.inf(c2, ID, 3.2, {"knock": 22.0, "launch": 4.0, "kind": "heavy", "hitstop": 0.14, "melee": true, "stun": 0.8}))
			if hs.size() > 0:
				s["hit"] = true
				if c2 is CharacterBody3D:
					c2.velocity = Vector3.ZERO
				var o: Vector3 = hs[0].global_position + Vector3.UP * 1.0
				_koni(v, o - d * 0.6, d)
				pj.shake(0.6)
				Sfx.play("punch", o, 0.6)
				Sfx.play("water", o, 0.9)
		pj.every(0.4, 1.0 / 60.0, fly, Callable())
	pj.after(0.32, go)


## Kemiğin ekrandaki yeri (yoksa gövdeye göre tahmin)
static func _kemik(c: Node3D, ad: String, yedek: Vector3) -> Vector3:
	var m = c.get("model")
	if m and is_instance_valid(m) and m.get("skel"):
		var sk: Skeleton3D = m.skel
		var bi := sk.find_bone(ad)
		if bi >= 0:
			return (sk.global_transform * sk.get_bone_global_pose(bi)).origin
	return c.global_transform * yedek


## Hazırlık 0.3 sn: her bacakta bilezik ayak bileğinden (alt bacak ucu) dize, dizden kalçaya yürür; kaslar şişerken çözülür
static func _basinc(v: Dictionary, c: Node3D) -> void:
	var kok := Node3D.new()
	c.add_child(kok)
	var cw: WeakRef = weakref(c)
	var bil: Array = []
	for yan in ["Left", "Right"]:
		var m := O.mi(v, "basinc", O.su("J"), {"akis": 3.0, "dalga": 0.01, "sonum": 0.0})
		kok.add_child(m)
		bil.append([m, yan])
	O.surec(kok, 0.4, func(x: float):
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc):
			return
		var u := clampf(x / 0.3, 0.0, 1.0)
		for e in bil:
			var m: MeshInstance3D = e[0]
			var yan: String = e[1]
			var sx := -0.12 if yan == "Left" else 0.12
			var ayak := _kemik(cc, yan + "Foot", Vector3(sx, 0.12, 0))
			var diz := _kemik(cc, yan + "LowerLeg", Vector3(sx, 0.5, 0))
			var kalca := _kemik(cc, yan + "UpperLeg", Vector3(sx, 0.95, 0))
			var p := ayak.lerp(diz, u * 2.0) if u < 0.5 else diz.lerp(kalca, (u - 0.5) * 2.0)
			var ek := (diz - ayak) if u < 0.5 else (kalca - diz)
			m.global_position = p
			if ek.length() > 0.05:
				var yy := ek.normalized()
				var xx := yy.cross(Vector3.FORWARD if absf(yy.z) < 0.9 else Vector3.RIGHT).normalized()
				m.global_basis = Basis(xx, yy, xx.cross(yy))
			m.scale = Vector3.ONE * (0.9 + 0.6 * u)
			m.set_instance_shader_parameter("sonum", clampf((x - 0.28) / 0.12, 0.0, 1.0)))


## Kalkış: topuktan iki alçak jet geriye açılır
static func _jet(v: Dictionary, g0: Vector3, d: Vector3) -> void:
	var m := O.mi(v, "jet", O.su("J"), {"akis": 6.0, "dalga": 0.03, "salinim": 0.04})
	O.sahne().add_child(m)
	m.global_position = g0
	m.look_at(g0 - d, Vector3.UP)   # +Y (Godot -Z) jet yönü = geri
	O.surec(m, 0.45, func(x: float):
		var u := clampf(x / 0.1, 0.0, 1.0)
		m.scale = Vector3(1.0, 1.0, 0.2 + 0.8 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0)))
	O.YI.ekle(g0, 1.2, O.YI.SU, 3.0, -d)
	var wl := WaterWaves.surface_at(g0, 1.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(g0.x, wl, g0.z), 1.2, "water")


## Tekme: su ayak tabanından yayılır (tekme yönünde açılan, geriye kıvrılan dudaklar)
static func _koni(v: Dictionary, at: Vector3, d: Vector3) -> void:
	var m := O.mi(v, "koni", O.su("J"), {"akis": 4.0, "dalga": 0.04, "salinim": 0.04})
	O.sahne().add_child(m)
	m.global_position = at
	var n := d.normalized() if d.length() > 0.01 else Vector3.FORWARD
	m.look_at(at + n, Vector3.UP if absf(n.y) < 0.98 else Vector3.RIGHT)   # Blender +Y (açılma) = Godot -Z = tekme yönü
	O.surec(m, 0.5, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.14, 0.0, 1.0), 2.0)
		m.scale = Vector3.ONE * (0.4 + 1.1 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.14) / 0.36, 0.0, 1.0)))
	if O.kamera_uzak(at) < 40.0:
		var dm := O.damla(14, 0.3, (n + Vector3.UP * 0.3).normalized(), 35.0, 4.0, 8.0, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(dm)
		dm.global_position = at
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)


## Hız etkisi (10 sn): yalnız adımlarda kısa damlalar; tek kök (yenilenince süresi tazelenir)
static func _adimlar(c: Node3D) -> void:
	var var_olan = c.get_meta("gosuikyaku_v2") if c.has_meta("gosuikyaku_v2") else null
	if var_olan != null and is_instance_valid(var_olan):
		var_olan.set_meta("bitis", Game.now() + 10.0)
		return
	var kok := Node3D.new()
	c.add_child(kok)
	kok.set_meta("bitis", Game.now() + 10.0)
	c.set_meta("gosuikyaku_v2", kok)
	var cw: WeakRef = weakref(c)
	var st := {"t": 0.0, "yan": 0}
	var tw := Game.safe_loops(kok.create_tween())
	tw.tween_method(func(_x: float):
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc) or Game.now() > float(kok.get_meta("bitis", 0.0)):
			if cc != null and is_instance_valid(cc):
				cc.remove_meta("gosuikyaku_v2")
			kok.queue_free()
			return
		st["t"] = float(st["t"]) + 1.0 / 60.0
		var hz: Vector3 = cc.get("velocity") if cc.get("velocity") is Vector3 else Vector3.ZERO
		hz.y = 0.0
		if hz.length() < 3.0 or float(st["t"]) < 0.28 or O.kamera_uzak(cc.global_position) > 40.0:
			return
		st["t"] = 0.0
		st["yan"] = 1 - int(st["yan"])
		var ayak := _kemik(cc, "LeftFoot" if int(st["yan"]) == 0 else "RightFoot", Vector3(0, 0.05, 0))
		var dm := O.damla(4, 0.08, (Vector3.UP - hz.normalized() * 0.5).normalized(), 30.0, 1.0, 2.2, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(dm)
		dm.global_position = ayak
		dm.get_tree().create_timer(0.7).timeout.connect(dm.queue_free), 0.0, 1.0, 1.0)
