extends RefCounted
## Ejder Katonları: Karyū Endan, Gōryūka, Ryūen Hōka, Karyūdan, Ryūka. Baş, boyun, patlama, iz ve korlar Blender'dan
## (plan/blender/katon/grup2.py); hasar, hız, dönüş ve süre satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _don() -> Vector3:
	return Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)


## Karyū Endan: geyik boynuzlu tek ejder yükselip süzülür, hedefe dalar; çarpınca çevresinde burularak göğe çıkar.
static func karyuu(js, c: Node3D, t: Node3D) -> void:
	const ID := "katon_karyuu"
	const S := 1.45
	var m = js._mult(c) * js._elem_bonus(c, "katon")
	Sfx.play("fire", c.global_position, 0.8)
	var mo = js._mouth(c)
	var d = js._aim(c, t)
	# --- oynanış (Jutsu.j_katon_karyuu'dan birebir)
	var pr = Projectile.new()
	pr.shooter = c
	pr.vel = (d + Vector3.UP * 0.35).normalized() * 14.0
	pr.radius = 1.4
	pr.life = 3.5
	pr.homing = t
	pr.homing_turn = 1.6
	pr.info = {"dmg": 28.0 * m, "element": "katon", "knock": 14.0, "launch": 5.0, "kind": "heavy", "hitstop": 0.08}
	pr.add_child(KA.kur(ID, "kafa", S, {"hale": 4.5, "hale_guc": 0.22, "dogus": 0.3}))
	pr.add_child(KatonGokakyu.isik_kur(5.0, 16.0))
	pr.add_child(KA.kor(ID, 60, 0.9, {"bir": false, "yon": Vector3(0, 0.3, 1), "ac": 50.0, "v0": 1.0, "v1": 5.0, "ya": 1.0, "boy": 0.28, "gy": 1.0}))
	var t0 = randf() * TAU
	pr.on_tick = func(p: Projectile, dt: float) -> void:
		var side = p.vel.cross(Vector3.UP).normalized()
		p.global_position += side * sin(Time.get_ticks_msec() * 0.007 + t0) * dt * 6.0 + Vector3.UP * cos(Time.get_ticks_msec() * 0.005 + t0) * dt * 2.0
	pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
		var g = js._ground(pos)
		var e = minf(pr.epic, 1.6)
		KA.koy(js, KA.kur(ID, "carpma", e, {"hale": 9.0, "hale_guc": 0.4, "hale_yer": Vector3(0, 2.5, 0)}), g if pos.y - g.y < 4.0 else pos - Vector3.UP * 1.5, _don())
		KA.isik(js, g + Vector3.UP * 3.0, 9.0, 24.0, 1.4)
		KA.kor_at(js, ID, g + Vector3.UP * 1.5, 110, 1.5, {"yon": Vector3.UP, "ac": 60.0, "v0": 5.0, "v1": 15.0, "ya": 1.6, "boy": 0.34, "gy": -5.0})
		KA.iz(js, ID, g, Vector2.ONE * 9.0 * e, 9.0)
		LazyFx.g("KatonFXA")._blast_marks(pos, 1.0 * pr.epic)
		LazyFx.g("KatonFXA")._crack_zone(g, 4.0 * pr.epic, 6.0)
		Combat.hit_sphere(c, pos, 4.0, {"dmg": 10.0 * m, "element": "katon", "knock": 12.0, "launch": 4.0, "kind": "heavy"}, pr.hit_list)
		if Game.world: Game.world.env.add_shake(0.6)
	js.get_tree().current_scene.add_child(pr)
	pr.global_position = mo + d * 1.5
	KA.iz_govde(js, ID, "boyun", pr, S, 22.0, 0.6, 0.25)


## Gōryūka: boğa boynuzlu üç dev ejder sırayla göğe çıkar, tepeden dalar; düştüğü yerde taç gibi krater patlar.
static func goryuka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_goryuka_no_jutsu"
	const S := 1.9
	pj.busy(c, 1.4)
	var tt = pj.tg(c, t, 34.0)
	for k in 3:
		pj.after(0.25 + k * 0.18, func():
			if not pj.live(c):
				return
			pj.anim(c, "push", 1.4)
			var fd = c.face_dir()
			var sd = fd.cross(Vector3.UP)
			var from = KA.agiz(pj, c) + fd * 0.8
			var up_dir = (fd * 0.7 + Vector3.UP * 0.8 + sd * (k - 1) * 0.45).normalized()
			var head = Node3D.new()
			head.add_child(KA.kur(ID, "kafa", S, {"hale": 5.0, "hale_guc": 0.2, "dogus": 0.35}))
			head.add_child(KatonGokakyu.isik_kur(4.5, 18.0))
			head.add_child(KA.kor(ID, 30, 0.9, {"bir": false, "yon": Vector3(0, 0, 1), "ac": 50.0, "v0": 1.0, "v1": 4.0, "ya": 1.2, "boy": 0.34, "gy": -2.0}))
			KA.kor_at(pj, ID, from, 24, 0.6, {"yon": up_dir, "ac": 35.0, "v0": 6.0, "v1": 14.0, "boy": 0.3})
			var off = sd * (k - 1) * 3.0
			var pr = pj.shot(c, from, up_dir, 22.0, head, pj.inf(c, ID, 0.9, {"knock": 14.0, "launch": 5.0, "kind": "heavy", "element": "katon", "burn": 3.0}), null, false, 3.0, func(p, _h):
				var g = KatonLib.floor_at(p)
				KA.koy(pj, KA.kur(ID, "carpma", 0.95, {"hale": 10.0, "hale_guc": 0.4, "hale_yer": Vector3(0, 2, 0)}), g if p.y - g.y < 4.0 else p, _don())
				KA.isik(pj, g + Vector3.UP * 3.0, 9.0, 24.0, 1.3)
				KA.kor_at(pj, ID, g + Vector3.UP, 70, 1.5, {"yon": Vector3.UP, "ac": 55.0, "v0": 7.0, "v1": 18.0, "ya": 1.5, "boy": 0.42, "gy": -13.0})
				KA.iz(pj, ID, g, Vector2.ONE * 12.0, 10.0)
				if p.y - g.y < 4.0:
					for q in 3:
						KA.yer_atesi(pj, ID, "yer", g + Vector3(randf_range(-2.6, 2.6), 0, randf_range(-2.6, 2.6)), randf_range(0.8, 1.3), 2.4)
				LazyFx.g("KatonFXA")._blast_marks(p, 2.6)
				LazyFx.g("KatonFXA")._bolt_marks(pj, p, 2.2, 1.0)
				LazyFx.g("KatonFXA")._crack_zone(pj.gp(p), 6.0)
				pj.hit(c, p, 5.0, pj.inf(c, ID, 0.6, {"knock": 12.0, "launch": 4.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
				pj.shake(0.8))
			pr.radius = 1.6
			KA.iz_govde(pj, ID, "boyun", pr, S, 17.0, 0.9)
			var age = {"t": 0.0}
			var tt_k := [tt]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
			pr.on_tick = func(p2, dt):
				var tt_g = VFX.canli(tt_k)
				age["t"] += dt
				if age["t"] > 0.5:
					var goal = ((tt_g.global_position + Vector3.UP) if tt_g and pj.live(tt_g) else pj.gp(c.global_position + fd * 22.0)) + off * maxf(0.0, 1.0 - (age["t"] - 0.5) * 1.5)
					p2.vel = p2.vel.lerp((goal - p2.global_position).normalized() * 30.0, minf(1.0, dt * 4.5)))
	Sfx.play("roar", c.global_position, 0.9)
	Sfx.play("fire", c.global_position, 0.6)


## Ryūen Hōka: yuvarlak gözlü küçük ejder başları sürüsü; her biri ayrı yaydan iner, çarpınca yıldız gibi dağılır.
static func ryuen(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_ryuen_hoka_no_jutsu"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 28.0)
	for k in 5:
		pj.after(k * 0.12, func():
			if not pj.live(c):
				return
			var fd = c.face_dir()
			var sd = fd.cross(Vector3.UP)
			var head = KA.kur(ID, "kafa", 1.15, {"hale": 2.8, "hale_guc": 0.22, "dogus": 0.18})
			head.add_child(KatonGokakyu.isik_kur(2.0, 8.0))
			var from = KA.agiz(pj, c) + sd * (k - 2) * 0.4
			var up_dir = (fd * 0.6 + Vector3.UP * 0.9 + sd * (k - 2) * 0.35).normalized()
			var pr = pj.shot(c, from, up_dir, 24.0, head, pj.inf(c, ID, 0.6, {"knock": 9.0, "launch": 3.0, "kind": "heavy", "element": "katon", "burn": 2.0}), tt, false, 2.4, func(p, _h):
				KA.koy(pj, KA.kur(ID, "carpma", 1.0, {"hale": 4.5, "hale_guc": 0.4}), p, _don())
				KA.isik(pj, p, 5.0, 12.0, 0.6)
				KA.kor_at(pj, ID, p, 34, 0.8, {"yon": Vector3.UP, "ac": 180.0, "v0": 6.0, "v1": 15.0, "boy": 0.24, "gy": -8.0})
				if p.y - KatonLib.floor_at(p).y < 2.5:
					KA.iz(pj, ID, p, Vector2.ONE * 4.6, 5.0)
				LazyFx.g("KatonFXB")._impact_marks(pj, p, 1.6)
				LazyFx.g("KatonFXB")._blast_marks(p, 1.4, false))
			pr.homing_turn = 0.0
			pr.radius = 1.1
			var age = {"t": 0.0}
			var tt_k := [tt]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
			pr.on_tick = func(p2, dt):
				var tt_g = VFX.canli(tt_k)
				age["t"] += dt
				if age["t"] > 0.4:
					# dalış: hedefe (yoksa önündeki yere) güçlü dönüş, hızlanarak iner
					var goal = (tt_g.global_position + Vector3.UP) if tt_g and pj.live(tt_g) else pj.gp(c.global_position + fd * 18.0)
					p2.vel = p2.vel.lerp((goal - p2.global_position).normalized() * 34.0, minf(1.0, dt * 6.0)))
	Sfx.play("fire", c.global_position, 0.6)



## Karyūdan: ağızdaki mavi-beyaz kökten art arda beş dümdüz, bıçak gibi ince alev hattı; çarpınca uzun kavisli şeritler açılır.
static func karyudan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_karyudan"
	pj.busy(c, 1.1)
	var tt = pj.tg(c, t, 26.0)
	var kok = KA.kur(ID, "kok", 0.75, {"omur": 1.1, "sonme": 0.15, "dogus": 0.12, "hale": 0.8, "hale_guc": 0.2})
	KA.koy(pj, kok, KA.agiz(pj, c), c.face_dir())
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	kok.tik = func(q, _dt: float) -> void:
		var c_can: Node3D = VFX.canli(c_kutu)
		var tt_can = VFX.canli(tt_kutu)
		if pj.live(c_can):
			q.global_position = KA.agiz(pj, c_can)
			var aim = pj.aim_at(c_can, tt_can, q.global_position)
			if aim is Vector3 and aim.length() > 0.1 and absf(aim.normalized().y) < 0.98:
				q.global_basis = Basis.looking_at(aim, Vector3.UP)
	for k in 5:
		pj.after(0.35 + k * 0.16, func():
			if pj.live(c):
				var mouth: Vector3 = KA.agiz(pj, c)
				var body_fn = func() -> Node3D:
					var r = KA.kur(ID, "mermi", 1.0, {"hale": 1.2, "hale_guc": 0.2})
					r.tik = func(q, _dt: float) -> void: q.mi.scale = Vector3(1, 1, clampf(q.t * 30.0 / 5.0, 0.05, 1.0))   # kuyruk ağızdan uzar, kişinin arkasına taşmaz
					r.add_child(KatonGokakyu.isik_kur(1.6, 7.0))
					return r
				var boom_fn = func(p: Vector3, ep: float) -> void:
					KA.koy(pj, KA.kur(ID, "carpma", 0.95 * ep, {"hale": 3.6, "hale_guc": 0.3}), p - (p - mouth).normalized() * 0.4, p - mouth)
					KA.isik(pj, p, 4.5, 10.0, 0.5)
					KA.kor_at(pj, ID, p, 30, 0.7, {"yon": (p - mouth).normalized(), "ac": 30.0, "v0": 8.0, "v1": 18.0, "boy": 0.22, "gy": -6.0})
					if p.y - KatonLib.floor_at(p).y < 2.5:
						KA.iz(pj, ID, p + (p - mouth).normalized(), Vector2(2.2, 4.6) * ep, 4.0, p - mouth)
				LazyFx.g("KatonFXA")._bolt(pj, c, ID, tt, mouth, 1.2, 30.0, 0.5, {"burn": 2.0}, 1.1, 0.04, body_fn, Callable(), boom_fn))
	Sfx.play("roar", KA.agiz(pj, c), 1.1)


## Ryūka: alev gergin tel boyunca koşar, ucunda yedi yapraklı alev çiçeği açar.
static func ryuka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_ryuka"
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 26.0)
	var wtt = weakref(tt) if tt else null   # hedef silinince yakalanmış düğüm her adımda hata basıyordu
	var wc0 = weakref(c)
	var last_end = {"p": c.global_position}
	var end_of = func() -> Vector3:
		var t2 = wtt.get_ref() if wtt != null else null
		if t2 != null and pj.live(t2):
			return t2.global_position + Vector3.UP
		var c2 = wc0.get_ref()
		if c2 != null and is_instance_valid(c2):
			last_end["p"] = KA.agiz(pj, c2) + c2.face_dir() * 20.0 if pj.live(c2) else c2.global_position
		return last_end["p"]
	var tel = KA.kur(ID, "tel", 1.0, {"yol": true, "omur": 1.0, "sonme": 0.2})
	var alev = KA.kur(ID, "kosu", 1.0, {"yol": true, "omur": 0.75, "sonme": 0.2})
	for n in [tel, alev]:
		KatonLib.put(pj, n, Vector3.ZERO)
	var isk = KatonGokakyu.isik_kur(4.0, 12.0)
	KatonLib.put(pj, isk, KA.agiz(pj, c))
	var st = {"u": 0.0, "done": false, "kuy": 0.0}
	var alev_kutu := [alev]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var isk_kutu := [isk]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var tel_kutu := [tel]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var tick = func(_i, _k):
		var alev_can = VFX.canli(alev_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		var isk_can = VFX.canli(isk_kutu)
		var tel_can = VFX.canli(tel_kutu)
		if not pj.live(c_can):
			return
		var mo = KA.agiz(pj, c_can)
		var end: Vector3 = end_of.call()
		var mid = mo.lerp(end, 0.5) - Vector3.UP * 0.3
		var yer = func(w: float) -> Vector3: return mo.lerp(mid, w).lerp(mid.lerp(end, w), w)
		var p1 = PackedVector3Array()
		var p2 = PackedVector3Array()
		if not st["done"]:
			st["u"] = minf(1.0, float(st["u"]) + 0.075)
		else:
			st["kuy"] = minf(0.93, float(st["kuy"]) + 0.1)
		for i in 24:
			p1.append(yer.call(i / 23.0))
			p2.append(yer.call(lerpf(st["u"], st["kuy"], i / 23.0)))
		if is_instance_valid(tel_can):
			tel_can.yol_ver(p1)
		if is_instance_valid(alev_can):
			alev_can.yol_ver(p2)
		if is_instance_valid(isk_can):
			isk_can.global_position = yer.call(st["u"])
		if st["done"] or st["u"] < 1.0:
			return
		st["done"] = true
		KA.koy(pj, KA.kur(ID, "cicek", 1.0, {"hale": 7.0, "hale_guc": 0.4}), end, _don())
		KA.isik(pj, end + Vector3.UP, 8.0, 18.0, 1.1)
		KA.kor_at(pj, ID, end, 80, 1.1, {"yon": Vector3.UP, "ac": 100.0, "v0": 4.0, "v1": 13.0, "ya": 0.8, "boy": 0.28, "gy": -7.0})
		if end.y - KatonLib.floor_at(end).y < 3.0:
			KA.iz(pj, ID, end, Vector2.ONE * 8.0, 6.0)
		pj.hit(c_can, end, 2.8, pj.inf(c_can, ID, 1.8, {"knock": 10.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
	var isk_kutu2 := [isk]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var done = func():
		var isk_can = VFX.canli(isk_kutu2)
		if is_instance_valid(isk_can):
			isk_can.queue_free()
	tick.call(0, 0.0)
	pj.every(1.0, 0.03, tick, done)
	Sfx.play("fire", c.global_position, 0.8)
