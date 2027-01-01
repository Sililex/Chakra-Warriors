extends RefCounted
## Küçük Katonlar: Enshōdan, En'arare, Kibaku Enjin, Tenka. Görünen her şey Blender'dan (plan/blender/katon/grup8.py);
## hasar, menzil, süre ve durum satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")

static var _kagit_mat: StandardMaterial3D


## Enshōdan: turuncu çatlaklarla bölünmüş akkor toplar yükselip tepeden dalar, çarpınca hücre hücre dağılır.
static func enshodan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_enshodan"
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 26.0)
	KA.isik(pj, KA.agiz(pj, c) + c.face_dir() * 0.3, 2.5, 5.0, 0.6)
	for k in 4:
		pj.after(0.2 + k * 0.1, func():
			if not pj.live(c):
				return
			var from = KA.agiz(pj, c)
			var b = KA.kur(ID, "top", 1.15, {"hale": 1.6, "hale_guc": 0.3, "dogus": 0.12})
			b.add_child(KatonGokakyu.isik_kur(1.8, 6.0))
			b.add_child(KA.kor(ID, 14, 0.6, {"bir": false, "yon": Vector3(0, 0, 1), "ac": 40.0, "v0": 0.5, "v1": 2.0, "ya": 0.2, "boy": 0.12, "gy": -2.0}))
			var dir = (pj.aim_at(c, tt, from) + Vector3.UP * 0.9 + c.face_dir().cross(Vector3.UP) * (k - 1.5) * 0.3).normalized()
			var pr = pj.shot(c, from, dir, 22.0, b, pj.inf(c, ID, 0.4, {"knock": 6.0, "kind": "heavy", "element": "katon", "burn": 2.0}), tt, false, 2.0)
			pr.homing_turn = 3.5
			var ep = pr.epic
			var sure := [0.0]
			pr.on_tick = func(p: Projectile, dt: float) -> void:
				sure[0] += dt
				if sure[0] > 0.22:
					p.homing_turn = 10.0   # yükselişten sonra hedefin üstüne dalar
			pr.on_hit = func(p: Vector3, _h: Node3D) -> void:
				KA.koy(pj, KA.kur(ID, "patla", 0.9 * ep, {"hale": 2.6, "hale_guc": 0.3}), p, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
				KA.kor_at(pj, ID, p, 16, 0.8, {"yon": Vector3.UP, "ac": 80.0, "v0": 3.0, "v1": 7.0, "boy": 0.16, "gy": -9.0})
				KA.isik(pj, p, 3.5, 6.0, 0.3)
				var g = KatonLib.floor_at(p)
				if p.y - g.y < 1.5:
					KA.iz(pj, ID, g, Vector2.ONE * 2.4, 3.0)
				LazyFx.g("KatonFXA")._blast_marks(p, 0.7 * ep))
	Sfx.play("fire", c.global_position, 1.1)


## En'arare: gökten ok biçimli, çengelli küçük alevler eğik yağar; saplandığı yerde kısa yassı sıçrama.
static func enarare(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_enarare"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 26.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	var mo = KA.agiz(pj, c)
	for q in 5:   # oklar önce ağızdan göğe çıkar
		var up: Vector3 = (Vector3.UP + c.face_dir() * 0.35 + Vector3(randf_range(-0.2, 0.2), 0, randf_range(-0.2, 0.2))).normalized()
		var o = KA.kur(ID, "ok", 1.3, {"omur": 0.35, "sonme": 0.15})
		KA.koy(pj, o, mo + c.face_dir() * 0.3, up)
		o.create_tween().tween_property(o, "global_position", mo + up * 13.0, 0.5).set_delay(q * 0.04)
	var egim: Vector3 = c.face_dir() * 0.35 + Vector3(randf_range(-0.15, 0.15), 0, randf_range(-0.15, 0.15))
	# --- oynanış (p_katon_enarare'den birebir)
	pj.every(1.8, 0.08, func(_i, _k):
		var q = at + Vector3(randf_range(-4, 4), 0, randf_range(-4, 4))
		for j in 3:
			_ok(pj, KatonLib.floor_at(q + Vector3(randf_range(-0.8, 0.8), 0, randf_range(-0.8, 0.8))), egim, j * 0.06)
		for e in pj.enemies_near(c, q, 1.5):
			if pj.live(e):
				pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, ID, 0.15, {"knock": 0.5, "kind": "light", "element": "katon", "burn": 1.0})), Callable())
	Sfx.play("fire", at, 1.1)


static func _ok(pj: PathJutsu, yer: Vector3, egim: Vector3, gec: float) -> void:
	const ID := "katon_enarare"
	var d := (Vector3.DOWN + egim).normalized()
	var o = KA.kur(ID, "ok", 1.5)
	KA.koy(pj, o, yer - d * 11.0, d)
	o.visible = false
	var tw = o.create_tween()
	tw.tween_interval(gec)
	tw.tween_callback(o.show)
	tw.tween_property(o, "global_position", yer + Vector3.UP * 0.1, 0.24).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		KA.koy(pj, KA.kur(ID, "sacil", randf_range(0.8, 1.2)), yer, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
		if randf() < 0.35:
			KA.iz(pj, ID, yer, Vector2.ONE * 1.3, 4.0)
		o.queue_free())


## Kibaku Enjin: seksen patlayıcı kâğıt yere halka halka dizilir, sırayla patlar; ortada isli kara dumanı yaran kor sütun yükselir.
static func kibaku_enjin(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_kibaku_enjin"
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 8.0)
	if _kagit_mat == null:
		_kagit_mat = StandardMaterial3D.new()
		_kagit_mat.vertex_color_use_as_albedo = true
		_kagit_mat.roughness = 1.0
		_kagit_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = KA.kareler(ID, "etiket")[0]
	var yol: Array = []
	var el: Vector3 = pj.hand_pos(c, true) - at
	for h in [[1.3, 10], [2.1, 17], [2.9, 23], [3.7, 30]]:
		for i in int(h[1]):
			var a: float = i * TAU / float(h[1]) + float(h[0])
			var son: Vector3 = pj.gp(at + Vector3(cos(a), 0, sin(a)) * float(h[0])) - at + Vector3.UP * 0.03
			yol.append([son, (el + son) * 0.5 + Vector3(randf_range(-1.5, 1.5), randf_range(1.8, 3.0), randf_range(-1.5, 1.5)), -a + PI * 0.5, randf_range(-14.0, 14.0), yol.size() * 0.004])
	mm.instance_count = yol.size()
	var kg := MultiMeshInstance3D.new()
	kg.multimesh = mm
	kg.material_override = _kagit_mat
	kg.custom_aabb = AABB(Vector3(-12, -3, -12), Vector3(24, 12, 24)).merge(AABB(el - Vector3.ONE, Vector3.ONE * 2.0))
	pj.scene_add(kg, at)
	var ser := func(s: float) -> void:
		for i in yol.size():
			var y: Array = yol[i]
			var u := clampf((s - float(y[4])) / 0.42, 0.0, 1.0)
			var b := Basis(Vector3.UP, float(y[2])) * Basis(Vector3.RIGHT, float(y[3]) * (1.0 - u))
			mm.set_instance_transform(i, Transform3D(b, el.lerp(y[1], u).lerp((y[1] as Vector3).lerp(y[0], u), u)))
	ser.call(0.0)
	kg.create_tween().tween_method(ser, 0.0, 0.76, 0.76)
	for k in 10:   # dış halka sırayla patlar
		pj.after(0.85 + k * 0.03, func():
			var a := k * TAU / 10.0
			var p: Vector3 = KatonLib.floor_at(at + Vector3(cos(a), 0, sin(a)) * 3.3)
			KA.koy(pj, KA.kur(ID, "pat", 1.0, {"hale": 1.8, "hale_guc": 0.15}), p, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)))
	KA.isik(pj, at + Vector3.UP * 1.5, 1.5, 8.0, 1.1)
	pj.after(1.15, func():
		if is_instance_valid(kg):
			kg.queue_free()
		KA.koy(pj, KA.kur(ID, "sutun", 1.0, {"hale": 9.0, "hale_guc": 0.22, "hale_yer": Vector3(0, 3, 0)}), at, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
		KA.kor_at(pj, ID, at + Vector3.UP, 120, 1.7, {"yon": Vector3.UP, "ac": 65.0, "v0": 7.0, "v1": 19.0, "ya": 1.6, "boy": 0.3, "gy": -10.0})
		KA.isik(pj, at + Vector3.UP * 3.0, 13.0, 28.0, 1.1)
		KA.iz(pj, ID, at, Vector2.ONE * 13.0, 12.0)
		# --- oynanış (p_katon_kibaku_enjin'den birebir: patlama + kil patlaması + yarık + flaş)
		var FB = LazyFx.g("KatonFXB")
		FB._blast_marks(at + Vector3.UP * 1.2, 4.2)
		if Game.world:
			Game.world.env.add_shake(0.6 * 4.0)
		FB._crack_zone(at, 9.0, 6.0)
		if Game.world:
			Game.world.env.screen_flash(0.2)
		pj.shake(1.6)
		for h in pj.hit(c, at + Vector3.UP, 6.5, pj.inf(c, ID, 2.6, {"knock": 22.0, "launch": 8.0, "kind": "heavy", "element": "katon", "burn": 3.0, "hitstop": 0.12})):
			pj.st(h, "stun", 0.6)
		Sfx.play("boom", at, 0.6))
	Sfx.play("whoosh", c.global_position, 1.2)


## Tenka'nın görüneni: göğüste ak-mavi kıvılcım
static func tenka_nokta(pj: Node, yer: Vector3) -> void:
	KA.koy(pj, KA.kur("katon_tenka", "nokta", 1.0, {"hale": 0.9, "hale_guc": 0.4}), yer)


## ve hedefi ayak dibinden saran mavi köklü tek alev; hedefle birlikte yürür
static func tenka_alev(pj: Node, at: Vector3, tt: Node3D) -> void:
	const ID := "katon_tenka"
	var n = KA.kur(ID, "alev", maxf(1.0, float(tt.get("radius") if tt.get("radius") != null else 0.5) / 0.5), {"hale": 2.0, "hale_guc": 0.14, "hale_yer": Vector3(0, 1, 0)})
	KA.koy(pj, n, at, Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU))
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	n.tik = func(q, _dt: float) -> void:
		var tt_can: Node3D = VFX.canli(tt_kutu)
		if is_instance_valid(tt_can):
			q.global_position = tt_can.global_position
	KA.kor_at(pj, ID, at + Vector3.UP * 0.8, 16, 0.9, {"yon": Vector3.UP, "ac": 30.0, "v0": 1.5, "v1": 4.0, "ya": 0.4, "boy": 0.12, "gy": 0.6})
	KA.isik(pj, at + Vector3.UP * 1.2, 4.0, 7.0, 1.0)
	KA.iz(pj, ID, at, Vector2.ONE * 2.4, 4.0)
