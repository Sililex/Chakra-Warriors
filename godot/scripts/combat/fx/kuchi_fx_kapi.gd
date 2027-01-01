extends RefCounted
## KUCHIYOSE — çağrılan kapılar (tek / üçlü / beşli). Kapı oyunun mevcut kapı modeli ve mevcut çarpışması; toprağın yarılması, toz,
## mühür ve çarpan merminin kırıntısı bu tekniğin kendi Blender parçaları. Engel, savurma, mermi yakalama ve süreler eskisiyle aynı.
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const DUNYA := "res://scripts/combat/fx/kensum_fx_a.gd"
const FPS := 30.0
const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const GOLGE := [Color("120D10"), Color("2E2422"), Color("5A463A")]
static var _is := -1
static var _ag := []


## Kapının ağı el mühürleri sürerken arka çekirdekte örülür
static func hazirla() -> void:
	var pj = LazyFx.g("PathJutsu").get_pinst()
	if _is >= 0 or not _ag.is_empty() or pj == null or pj._mcache.has("rashomon"):
		return
	var m := Props.toon()
	var s = load(DUNYA)
	_is = WorkerThreadPool.add_task(func(): _ag.append(s._rashomon_mb().build(m)), true, "kapi")


static func ag(pj) -> ArrayMesh:
	if _is >= 0:
		WorkerThreadPool.wait_for_task_completion(_is)
		_is = -1
	if not pj._mcache.has("rashomon") and not _ag.is_empty():
		pj._mcache["rashomon"] = _ag[0]
	_ag.clear()
	return pj.cached("rashomon", func(): return load(DUNYA)._rashomon_mb())


static func tek(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = pj.fwd(c, t)
	pj.busy(c, 0.6)
	_yaz(pj, c, d, 1.5)
	# kanon boyu (kullanıcı 2026-12-21: "animeye accurate boy"; refs/rashomon: beşli kapılar ormanın üstünden 2/3 boyu yükselir ->
	# ~35-40 m; tekli Sakon-Ukon / Orochimaru kapısı ~20-25 m). Model 13 m: s = 1.7 -> 22 m
	esikler(pj, c.global_position + d * 8.0, d, 1.7, 8.0)
	pj.after(0.2, func(): dik(pj, c, c.global_position + d * 8.0, d, 1.7, 8.0, "kuchiyose_rashomon"))


static func sanju(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = pj.fwd(c, t)
	var o := c.global_position
	pj.busy(c, 1.0)
	_yaz(pj, c, d, 1.9)
	for k in 3:
		pj.after(k * 0.07, func():                       # art arda üç ağır eşik gölgesi: her biri kendi kapısı çıkana dek yerde
			var g: Vector3 = pj.gp(o + d * (8.0 + k * 7.0))
			I.leke(pj, g, 1.5 + 0.25 * k, GOLGE, 0.10, 0.25 + k * 0.21, 0.5, d.cross(Vector3.UP).normalized() * (3.6 + 0.5 * k))
			Sfx.play("earth", g, 0.42 + 0.05 * k, 0.5))
		pj.after(0.15 + k * 0.28, func(): dik(pj, c, o + d * (8.0 + k * 7.0), d, 1.8 + k * 0.3, 10.0, "kuchiyose_sanju_rashomon", k))   # 23 / 27 / 31 m, kat kat


static func goju(pj, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = pj.fwd(c, t)
	var yan := d.cross(Vector3.UP).normalized()
	var o := c.global_position
	pj.busy(c, 0.5)
	_yaz(pj, c, d, 2.4)
	# kademeli yay: ortadaki önde, yandakiler geride ve dışa dönük (saldırıyı saptırır)
	var yer := [[0.0, 5.0], [-1.0, 6.5], [1.0, 6.5], [-2.0, 8.5], [2.0, 8.5]]
	for k in 5:
		var q: Array = yer[k]
		pj.after(0.05 * k, func(): 
			var yr: Vector3 = o + d * float(q[1]) * 2.4 + yan * float(q[0]) * 8.5
			dik(pj, c, yr, (d + yan * float(q[0]) * 0.18).normalized(), [3.0, 2.86, 2.86, 2.70, 2.70][k], 10.0, "kuchiyose_goju_rashomon", k)   # ~36 m; saçaklar derine doğru küçülür
			esik(pj, yr, d, yan))
	Sfx.play("earth", o, 0.5)
	pj.shake(0.6)


## Avuç yere değince bitişik duran iki taş eşik ayrılır, kapı aradan çıkar; kapıyla birlikte batar
static func esikler(pj, pos: Vector3, d: Vector3, s: float, dur: float) -> void:
	var yan := d.cross(Vector3.UP).normalized()
	Sfx.play("earth", pos, 0.8, 0.5)
	for q in [-1.0, 1.0]:
		var n: MeshInstance3D = K.parca("kapi_ek", "esik")
		pj.get_tree().current_scene.add_child(n)
		n.global_basis = Basis(Vector3.UP, atan2(-d.x, -d.z)).scaled(Vector3.ONE * s)
		var ci := func(u: float):
			var g: Vector3 = pj.gp(pos + yan * q * lerpf(2.85, 4.2, u) * s)
			n.global_position = g + Vector3.UP * lerpf(-0.42, 0.02, minf(u * 2.5, 1.0)) * s
		ci.call(0.0)
		var tw := n.create_tween()
		tw.tween_method(ci, 0.0, 1.0, 0.24).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tw.tween_interval(dur)
		tw.tween_property(n, "position:y", -1.2 * s, 0.5).as_relative().set_ease(Tween.EASE_IN)
		tw.tween_callback(n.queue_free)


## Eşikten iki yana itilen toz: kapı yere oturunca basınç yanlardan kaçar
static func esik(pj, p: Vector3, d: Vector3, yan: Vector3) -> void:
	var Y = preload("res://scripts/combat/fx/yang_v2.gd")
	pj.after(0.20, func():
		Sfx.play("th_palm", p, 0.4, 0.9)
		for q in [-1.0, 1.0]:
			for i in 5:
				var g: Vector3 = pj.gp(p + yan * q * (3.0 + i * 3.4) - d * 1.2)
				Y._toz(pj, g + Vector3.UP * (0.8 + 0.25 * i), 3.6 + 0.5 * i, 1.0 + 0.12 * i, yan * q * (6.5 - i * 0.6) + Vector3.UP * 0.5, Y.YER, 0.7))


static func _yaz(pj, c: Node3D, d: Vector3, r: float) -> void:
	K.muhur(pj, K.avuc(pj, c), atan2(-d.x, -d.z), maxf(r, 2.2))
	Sfx.play("poof", c.global_position, 0.8)


static func dik(pj, c: Node3D, pos: Vector3, d: Vector3, s: float, dur: float, id: String, v := 0) -> void:
	var yan := d.cross(Vector3.UP).normalized()
	var orta: Vector3 = pj.gp(pos)
	var yer := orta
	for q in [-5.6, 5.6]:                              # eğimde alçak uca göre oturur: direğin altı boşta kalmaz
		yer.y = minf(yer.y, pj.gp(pos + yan * q * s + Vector3.UP).y)
	yer.y = maxf(yer.y, orta.y - 3.0 * s)
	var kok := Node3D.new()
	pj.get_tree().current_scene.add_child(kok)
	kok.global_position = yer - Vector3.UP * 13.0 * s
	var kapi: MeshInstance3D = K.parca("rashomon", "kapi", v % 5)   # Blender: demir iblis yüzü + katın kendi oyma deseni (plan/blender/kuchiyose/rashomon.py)
	kok.add_child(kapi)
	kapi.scale = Vector3.ONE * s
	var cat: MeshInstance3D = K.parca("rashomon", "catlak")
	cat.name = "catlak"
	cat.visible = false
	kapi.add_child(cat)
	var tok := []
	if id != "kuchiyose_goju_rashomon":                # beşli kapının kendi tasarımı ayrı
		kapi.add_child(K.parca("kapi_ek", "sacak", v % 3))
		for q in [-1.0, 1.0]:
			var tk: MeshInstance3D = K.parca("kapi_ek", "tokmak")
			tk.position = Vector3(2.85 * q, 6.05, -0.95)
			kapi.add_child(tk)
			tok.append(tk)
	pj.toward(kok, d)
	kok.add_child(pj.rashomon_body(s))
	var tw := kok.create_tween()
	tw.tween_property(kok, "global_position", yer, 0.28).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	var yon := atan2(-d.x, -d.z)
	var Y = preload("res://scripts/combat/fx/yang_v2.gd")
	for i in 7:                                                      # yarılan topraktan kabaran yumuşak toz
		var u := (i - 3) / 3.0
		Y._toz(pj, pj.gp(orta + yan * u * 5.0 * s - d * 0.8) + Vector3.UP * 0.7, 1.5 * s, 1.0, -d * (1.6 + 0.4 * (i % 2)) + yan * u * 2.2 + Vector3.UP * 0.8, Y.YER, 0.65)
	K.topak(pj, "kapi_yarik", 7, orta, d.cross(Vector3.UP), Vector2(2.0, 5.0), Vector2(3.0, 6.0), 1.2 * s, PI)
	K.yer_izi(pj, "kapi_yarik", orta, Vector2(10.0, 9.0) * s, 9.0, d)
	pj.shake(0.7 * s)
	Sfx.play("earth", pos, 0.6)
	for e in pj.enemies_near(c, pos, 6.5 * s):
		pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.5, pj.inf(c, id, 0.6, {"knock": 10.0, "launch": 9.0, "kind": "heavy", "hitstop": 0.06}))
	var n := Bekci.new()
	n.pj = pj
	n.c = c
	n.kok = kok
	n.s = s
	n.sure = dur
	n.kapi = kapi
	n.tok = tok
	n.kaldir = 1.5 if id == "kuchiyose_sanju_rashomon" else 0.75
	n.vt = 0.12                                          # kapı yerine çarpınca da tokmaklar bir kez sekip oturur
	kok.add_child(n)


## Kapı ayakta kaldıkça çarpan mermileri söndürür; süre bitince ya da çağıran düşünce toprağa geri batar
class Bekci extends Node:
	var pj
	var c: Node3D
	var kok: Node3D
	var s := 1.0
	var sure := 8.0
	var t := 0.0
	var sira := 0.0
	var kapi: MeshInstance3D
	var darbe := 0
	var tok := []
	var kaldir := 0.75
	var vt := -9.0
	var tz := 0.0

	func _tokmak() -> void:
		var el := t - vt
		if el < 0.0 or el > 2.4:
			return
		var g := exp(-2.1 * el)
		for k in tok.size():
			if is_instance_valid(tok[k]):
				var f := 7.4 + 0.9 * k                         # iki halka ayrı hızda, birbirine ters
				tok[k].rotation = Vector3(absf(sin(el * f * 0.62)) * kaldir * g, 0.0, (1.0 if k == 0 else -1.0) * sin(el * f) * 0.55 * g)
		if el > 2.3:
			for x in tok:
				if is_instance_valid(x):
					x.rotation = Vector3.ZERO

	## Dipte yere yapışık, yana uzayan toz yarıkları
	func _dip(yer: Vector3) -> void:
		if t < tz:
			return
		tz = t + 0.22
		vt = t
		Sfx.play("clink", yer, 0.45, 0.8)
		var Y = preload("res://scripts/combat/fx/yang_v2.gd")
		var on := -kok.global_basis.z.normalized()
		var yn := kok.global_basis.x.normalized()
		var x := clampf((yer - kok.global_position).dot(yn), -3.5 * s, 3.5 * s)
		for q in [-1.0, 1.0]:
			var g: Vector3 = pj.gp(kok.global_position + yn * (x + q * randf_range(1.0, 1.9) * s) + on * randf_range(1.0, 1.5) * s)
			I.leke(pj, g, 0.32 * s, GOLGE, 0.08, 0.9, 0.6, (yn * q + on * randf_range(0.1, 0.5)).normalized() * randf_range(3.0, 4.6))
			Y._toz(pj, g + Vector3.UP * 0.18, 0.75 * s, 0.7, yn * q * 1.5 * s + on * 0.5 * s, Y.YER, 0.6)

	func _physics_process(dt: float) -> void:
		if Game.paused:
			return
		t += dt
		_tokmak()
		if t >= sure:
			set_physics_process(false)
			if darbe >= 10:                               # çok darbe almış kapı batmaz, demir dilimlere kırılır
				for i in 7:
					var pr := K.parca("rashomon", "kirik", i)
					kok.get_parent().add_child(pr)
					pr.global_position = kok.global_position + Vector3(randf_range(-4, 4), randf_range(1, 10), 0).rotated(Vector3.UP, kok.rotation.y) * s
					pr.scale = Vector3.ONE * s
					var v := Vector3(randf_range(-4, 4), randf_range(2, 6), randf_range(-4, 4))
					var p0 := pr.global_position
					var tq := pr.create_tween()
					tq.tween_method(func(q: float): pr.global_position = p0 + v * q + Vector3.DOWN * 4.9 * q * q; pr.rotation = v * q * 0.6, 0.0, 1.2, 1.2)
					tq.tween_property(pr, "scale", Vector3.ONE * 0.01, 0.6)
					tq.tween_callback(pr.queue_free)
				K.topak(pj, "kapi_yarik", 6, kok.global_position, kok.global_basis.z, Vector2(2.0, 4.0), Vector2(2.0, 5.0), s, PI)
				kok.queue_free()
				return
			var tw := kok.create_tween()
			tw.tween_property(kok, "global_position", kok.global_position - Vector3.UP * 14.0 * s, 0.5).set_ease(Tween.EASE_IN)
			tw.tween_callback(kok.queue_free)
			return
		if t < sira:
			return
		sira = t + 0.05
		var o := kok.global_position + Vector3.UP * 6.0 * s
		for pr in get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(pr) and pr is Projectile and not pr.is_queued_for_deletion() and pr.shooter != c and pr.global_position.distance_to(o) < 7.0 * s:
				var y: Vector3 = pr.global_position - o
				K.oynat(pj, "kapi/carp", pr.global_position, atan2(-y.x, -y.z), 1.2)
				Sfx.play("metal", pr.global_position, 1.2, 0.5)
				pr.queue_free()
				darbe += 1
				_dip(pr.global_position)
				if darbe == 4 and is_instance_valid(kapi):   # yüzü çatlar
					kapi.get_node("catlak").visible = true
