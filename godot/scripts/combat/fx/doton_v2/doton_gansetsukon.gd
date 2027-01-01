extends RefCounted
## Doton: Gansetsukon v2 (Doton rehberi kart 056): önkoldan uzayan çift vuruşlu taş mızrak.
## Oynanış eskisiyle birebir (DotonFXC.gansetsukon): hedef menzili 6, meşguliyet 0.8, 0.20 ve 0.45 sn'de iki vuruş (slash_a / slash_b
## hareketi 1.6 hız), her biri göğüs boyunda 2.2 m önde 2.4 m alana hasar 0.9 (savurma 8, ağır); başka temas yok. Ses aynı.
## Görsel: plan/blender/doton/v2/doton_gansetsukon.py → data/fx_doton_gansetsukon.bin. Sağ ele (gerçek kemik) üçgen taban oturur,
## dört iç içe taş boğum KAYARAK uzar (esnemez): ilk itiş → omuz kısa toplanır (mızrak yarıya çekilir, açı değişir) → ikinci itiş
## farklı açıdan; her gerçek temas kendi küçük kırığını bırakır (ıskada hiçbir şey); sonda mızrak tabana çekilir, taban ufalanır.

const ID := "doton_gansetsukon"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const OFF := [0.1, 0.62, 1.14, 1.66]   # tam uzamada boğum tabanları (m, el ekseni boyunca)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var _tt = pj.tg(c, t, 6.0)
	pj.busy(c, 0.8)
	var v := O.yukle(ID)
	if not v.is_empty():
		_mizrak(pj, c, v)
	var h := {"c": c}   # gecikmeli işlev serbest kalmış düğüm yakalamasın
	for k in 2:
		pj.after(0.2 + k * 0.25, func():
			var c2 = h["c"]
			if not is_instance_valid(c2) or not pj.live(c2):
				return
			pj.anim(c2, "slash_a" if k == 0 else "slash_b", 1.6)
			var at = c2.global_position + Vector3.UP * 1.1 + c2.face_dir() * 2.2
			Sfx.play("whoosh", at, 1.5 + 0.15 * k, 0.35)
			var hs = pj.hit(c2, at, 2.4, pj.inf(c2, ID, 0.9, {"knock": 8.0, "kind": "heavy", "element": "doton"}))
			if not v.is_empty():
				for e in hs:
					if is_instance_valid(e):
						_kirik(v, (e as Node3D).global_position + Vector3.UP * 1.1, c2.face_dir()))
	Sfx.play("earth", c.global_position, 1.2)


static func _sm(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


## Uzama oranı (0 tabanda, 1 tam boy) ve ikinci açıya geçiş, zamana göre (vuruş anları 0.20 / 0.45)
static func _uzama(x: float) -> float:
	if x < 0.13:
		return 0.0
	if x < 0.2:
		return 1.0 - pow(1.0 - (x - 0.13) / 0.07, 3.0)
	if x < 0.27:
		return 1.0
	if x < 0.36:
		return lerpf(1.0, 0.35, _sm((x - 0.27) / 0.09))   # omuz kısa toplanır
	if x < 0.38:
		return 0.35
	if x < 0.45:
		return lerpf(0.35, 1.0, 1.0 - pow(1.0 - (x - 0.38) / 0.07, 3.0))
	if x < 0.55:
		return 1.0
	return lerpf(1.0, 0.0, _sm((x - 0.55) / 0.15))     # tabana çekilir


static func _kok(ba: Node3D) -> Node3D:
	var root := Node3D.new()
	ba.add_child(root)
	var p = ba.get_parent()
	if p is Node3D:
		var sc: Vector3 = (p as Node3D).global_basis.get_scale()
		var k := (sc.x + sc.y + sc.z) / 3.0
		if k > 0.0001:
			root.scale = Vector3.ONE / k
	return root


static func _mizrak(pj, c: Node3D, v: Dictionary) -> void:
	var ba = pj.bone_attach(c, "RightHand")
	if ba == null:
		return
	var root := _kok(ba)
	var mat := O.tas("A")
	var yon := Node3D.new()   # eski sopanın yönü (kemik kökünde -90° X: mızrak el kemiğinin -Z'sine uzar)
	root.add_child(yon)
	yon.rotation_degrees = Vector3(-90, 0, 0)
	var sp := Node3D.new()
	yon.add_child(sp)
	var taban := O.mi(v, "sert_taban", mat, {"sonum": 1.0})
	sp.add_child(taban)
	var bog: Array = []
	for i in 4:
		var m := O.mi(v, "sert_mz%d" % i, mat, {"sonum": 1.0})
		sp.add_child(m)
		bog.append(m)
	var b2 := Basis.from_euler(Vector3(deg_to_rad(-12.0), 0.0, deg_to_rad(10.0)))   # ikinci itişin açısı
	var rw: WeakRef = weakref(root)
	var dokuldu := [false]
	O.surec(root, 0.8, func(x: float):
		if rw.get_ref() == null:
			return
		taban.scale = Vector3.ONE * (0.7 + 0.3 * _sm(x / 0.06))
		taban.set_instance_shader_parameter("sonum", 1.0 - _sm(x / 0.06) if x < 0.7 else clampf((x - 0.7) / 0.08, 0.0, 1.0))
		var e := _uzama(x)
		sp.basis = Basis.IDENTITY.slerp(b2, _sm((x - 0.27) / 0.11))
		for i in 4:
			var m: MeshInstance3D = bog[i]
			m.position = Vector3(0, float(OFF[i]) * e, 0)
			m.set_instance_shader_parameter("sonum", clampf(1.0 - e * 1.15 + i * 0.04, 0.0, 1.0))
		if x >= 0.72 and not dokuldu[0]:
			dokuldu[0] = true
			for k in 3:
				_kirik(v, taban.global_position, Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized()))
	pj.free_after(0.8, ba)


## Temas kırığı: o noktada küçük taş parçaları dışa sıçrar, düşer, çözülür (yalnız gerçek isabette)
static func _kirik(v: Dictionary, p: Vector3, yon: Vector3) -> void:
	if O.kamera_uzak(p) > 40.0:
		return
	var mat := O.tas("A")
	for i in 4:
		var m := O.mi(v, "kirik%d" % (i % 2), mat, {}, false)
		O.sahne().add_child(m)
		m.global_position = p
		var vel0 := (yon * randf_range(1.0, 3.0) + Vector3(randf_range(-1.5, 1.5), randf_range(1.0, 3.0), randf_range(-1.5, 1.5)))
		var sp := Vector3(randf_range(-10, 10), randf_range(-10, 10), randf_range(-10, 10))
		var st := {"p": p, "v": vel0, "t": 0.0, "otur": -1.0}
		var yer: float = DotonLib.floor_at(p).y + 0.04
		var mw: WeakRef = weakref(m)
		O.surec(m, 1.1, func(x: float):
			var dt := clampf(x - float(st["t"]), 0.0, 0.05)
			st["t"] = x
			var mm = mw.get_ref()
			if mm == null:
				return
			if float(st["otur"]) < 0.0:
				var vel: Vector3 = st["v"] + Vector3.DOWN * 18.0 * dt
				var q: Vector3 = st["p"] + vel * dt
				mm.rotation += sp * dt
				if q.y < yer and vel.y < 0.0:
					q.y = yer
					st["otur"] = x
				st["v"] = vel
				st["p"] = q
				mm.global_position = q
			else:
				mm.set_instance_shader_parameter("sonum", clampf((x - float(st["otur"]) - 0.15) / 0.35, 0.0, 1.0)))
