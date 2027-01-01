extends RefCounted
## Alan ve duvar Katonları: Gōka Mekkyaku, Gōka Messhitsu, Enryūheki, Kaenbu, Bakufū Ranbu. Görünen her şey Blender'dan
## (plan/blender/katon/grup4.py); hasar, süre, menzil, yer ve yıkım satırları eski kayıtlarla birebir.

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _don() -> Vector3:
	return Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)


## Gōka Mekkyaku: kıyı dalgası gibi öne devrilen dev alev cephesi 65 m ilerler; ardında yanan zemin kalır.
static func mekkyaku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_goka_mekkyaku"
	const DUR := 2.8
	var FC = LazyFx.g("KatonFXC")
	FC._eyes(pj, c, 2.0)
	var d = pj.fwd(c, t)
	var side = d.cross(Vector3.UP).normalized()
	pj.busy(c, 2.8)
	pj.anim(c, "cast_out", 0.8)
	FC._cam_pull(c, 0.6, 0.5)
	var mo: Vector3 = Jutsu._mouth(c) + d * 0.8
	Sfx.play("fire", mo, 0.5, 1.6)
	var start: Vector3 = pj.gp(c.global_position)
	var dalga = KA.kur(ID, "dalga", 1.0, {"hale": 1.0, "hale_guc": 0.25})
	KA.koy(pj, dalga, start + d * 6.0, d)
	var nefes = KA.kur(ID, "nefes")
	KA.koy(pj, nefes, mo, d)
	var light = KatonGokakyu.isik_kur(7.0, 70.0)
	KatonLib.put(pj, light, start + d * 6.0 + Vector3.UP * 8.0)
	# cephe her karede pürüzsüz ilerler (vuruş adımları 0.05 sn'de bir)
	var st = {"y": start.y, "yama": 0}
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var light_kutu := [light]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var nefes_kutu := [nefes]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	dalga.tik = func(n: Node3D, dt: float) -> void:
		var light_can = VFX.canli(light_kutu)
		var nefes_can = VFX.canli(nefes_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		var k = minf(1.0, n.t / DUR)
		var reach = 6.0 + minf(1.0, k * 1.25) * 59.0
		var w = lerpf(5.0, 80.0, minf(1.0, k * 1.5))
		var h = lerpf(4.0, 26.0, minf(1.0, k * 1.7))
		var cen = pj.gp(start + d * reach * 0.85)
		st["y"] = lerpf(st["y"], cen.y, 1.0 - exp(-6.0 * dt))
		n.global_position = Vector3(start.x, st["y"] - h * 0.04, start.z) + d * reach
		n.mi.scale = Vector3(w / 40.0, h / 13.0, (w / 40.0 + h / 13.0) * 0.5)
		n.hale.scale = Vector3.ONE * w * 0.9
		n.hale.position = Vector3(0, h * 0.45, 2)
		if is_instance_valid(light_can):
			light_can.global_position = cen + Vector3.UP * 8.0
		if is_instance_valid(nefes_can) and pj.live(c_can):
			nefes_can.global_position = Jutsu._mouth(c_can) + d * 0.2
			nefes_can.mi.scale = Vector3(1.0 + k, 1.0 + k, maxf(0.15, (reach - 3.0) / 10.0))
		# dalganın ardında yanan zemin yamaları
		var dz = [8.0, 17.0, 27.0, 38.0, 50.0]
		if int(st["yama"]) < dz.size() and reach > float(dz[st["yama"]]) + 5.0:
			var u = float(dz[st["yama"]])
			st["yama"] += 1
			for x in [-1.0, 0.0, 1.0]:
				var q = start + d * u + side * x * u * 0.5
				KA.yer_atesi(pj, ID, "deniz", q, 1.0 + u * 0.02, DUR + 5.0 - n.t, d.rotated(Vector3.UP, randf_range(-0.4, 0.4)))
				KA.iz(pj, ID, q, Vector2.ONE * (15.0 + u * 0.25), 12.0, d.rotated(Vector3.UP, randf() * TAU))
	var hits = []
	var dalga_kutu := [dalga]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var light_kutu2 := [light]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var nefes_kutu2 := [nefes]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(DUR, 0.05, func(i, k):
		var dalga_can = VFX.canli(dalga_kutu)
		var light_can = VFX.canli(light_kutu2)
		var nefes_can = VFX.canli(nefes_kutu2)
		var ka = minf(1.0, k * 1.25)
		var reach = 6.0 + ka * 59.0
		var w = lerpf(5.0, 80.0, minf(1.0, k * 1.5))
		var cen = pj.gp(start + d * reach * 0.85)
		if i % 4 == 0:
			KA.kor_at(pj, ID, cen + Vector3.UP * w * 0.12, 26, 1.4, {"yon": Vector3.UP + d * 0.5, "ac": 40.0, "v0": 6.0, "v1": 16.0, "boy": 0.6, "gy": -3.0, "ani": 0.3, "kutu": Vector3(w * 0.06, 3, w * 0.06) + side.abs() * w * 0.4})
		if i % 3 == 0:
			for n in 7:
				var pq = cen + side * (n - 3) * w * 0.14
				GroundFX.add(pq, "cracked", 2.1, 5.0)
				WorldDamage.impact(pq, 5.0, {"dmg": 30.0, "element": "katon", "kind": "light"})
		for n in 11:
			var hp = cen + Vector3.UP * 2.0 + side * (n - 5) * w * 0.09
			for e in pj.hit(c, hp, 5.0, pj.inf(c, ID, 0.6, {"knock": 9.0, "kind": "heavy", "element": "katon", "burn": 3.0}), hits):
				hits.append(e)
		if i % 5 == 0:
			pj.shake(0.45)
		, func():
			var nefes_can = VFX.canli(nefes_kutu2)
			var dalga_can = VFX.canli(dalga_kutu)
			var light_can = VFX.canli(light_kutu2)
			for row in 4:
				for n in 7:
					GroundFX.add(pj.gp(start + d * (12.0 + row * 13.0) + side * (n - 3) * 10.0), "burning", 5.5, 6.0, c)
			if is_instance_valid(dalga_can):
				dalga_can.bitir(0.9)
			if is_instance_valid(nefes_can):
				nefes_can.bitir(0.3)
			if is_instance_valid(light_can):
				var tw = light_can.create_tween()
				tw.tween_property(light_can, "guc", 0.0, 0.8)
				tw.tween_callback(light_can.queue_free))


## Gōka Messhitsu: ağızdan yere vuran alev kök gibi dallanarak 26 m'lik yelpazeyi kızıl denize çevirir.
static func messhitsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_goka_messhitsu"
	pj.busy(c, 1.4)
	var d = pj.fwd(c, t)
	pj.anim(c, "push", 1.3)
	var o = c.global_position
	var g = KatonLib.floor_at(o)
	KA.koy(pj, KA.kur(ID, "deniz", 1.0, {"hale": 20.0, "hale_guc": 0.22, "hale_yer": Vector3(0, 2.5, -14)}), g, d)
	for k in 3:
		pj.after(0.1 + k * 0.28, func():
			var q = g + d * (6.0 + k * 7.5)
			KA.isik(pj, q + Vector3.UP * 3.0, 8.0, 24.0, 1.7)
			KA.kor_at(pj, ID, q + Vector3.UP, 60, 1.6, {"yon": Vector3.UP + d * 0.4, "ac": 50.0, "v0": 2.0, "v1": 9.0, "boy": 0.34, "gy": -1.0, "ani": 0.2, "kutu": Vector3(5.0 + k * 4.0, 0.5, 4.0)}))
	# izin kökü kullanıcının ayağında, yelpazesi ileride (resmin alt kenarı = kök)
	pj.after(0.5, func(): KA.iz(pj, ID, o + d * 13.0, Vector2(44, 27), 9.0, d))
	# --- oynanış (p_katon_goka_messhitsu'dan birebir)
	Combat.hit_zone(c, c.global_position, d, 26.0, 60.0, 5.0, pj.inf(c, ID, 2.2, {"knock": 14.0, "kind": "heavy", "element": "katon", "burn": 4.0}))
	pj.after(0.5, func():
		pj.shake(1.2))
	Sfx.play("fire", c.global_position, 0.4)


## Enryūheki: yelpaze kulaklı alev ejderi çember çizer, geçtiği yerden duvar yükselir; duvar mermileri çene gibi kapar.
static func enryuheki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_enryuheki"
	const R := 5.2
	const SUR := 4.0
	pj.busy(c, 0.8)
	var d = pj.fwd(c, t)
	var center = pj.gp(c.global_position + d * 3.0)
	var a0 = atan2(-d.x, -d.z) + PI       # çember kullanıcının arkasından başlar
	var yer = func(a: float) -> Vector3: return center + Vector3(-sin(a), 0, -cos(a)) * R
	var head = Node3D.new()
	pj.scene_add(head, yer.call(a0) + Vector3.UP * 0.6)
	head.add_child(KA.kur(ID, "kafa", 1.15, {"hale": 3.2, "hale_guc": 0.2, "dogus": 0.2}))
	head.add_child(KatonGokakyu.isik_kur(3.5, 11.0))
	head.add_child(KA.kor(ID, 40, 0.9, {"bir": false, "yon": Vector3(0, 0.5, 1), "ac": 60.0, "v0": 1.0, "v1": 4.0, "ya": 0.6, "boy": 0.24, "gy": 1.0}))
	KA.iz_govde(pj, ID, "boyun", head, 1.15, 15.0, 0.4)
	var duvar = [null, null, null, null, null, null]
	KA.iz(pj, ID, center, Vector2.ONE * R * 2.36, 7.0)
	KA.isik(pj, center + Vector3.UP * 2.0, 5.0, 16.0, 4.6)
	var st = {"t": 0.0}
	# --- oynanış (p_katon_enryuheki'den birebir)
	var head_kutu := [head]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(SUR, 1.0 / 30.0, func(_i, k):
		var head_can = VFX.canli(head_kutu)
		st["t"] = k * SUR
		if is_instance_valid(head_can):
			var a = a0 - float(st["t"]) * 30.0 / R
			var np = yer.call(a) + Vector3.UP * 0.0
			np.y = KatonLib.floor_at(np).y + 1.6 + 0.55 * sin(a * 3.0)
			var mv = np - head_can.global_position
			head_can.global_position = np
			if mv.length() > 0.01:
				head_can.look_at(np + mv, Vector3.UP)
			var sn = int((a0 - a) / (PI / 3.0))
			for q in mini(sn, 6):
				if duvar[q] == null:
					var am = a0 - (q + 0.5) * PI / 3.0
					var dz = KA.kur(ID, "duvar", 1.0, {"omur": SUR - float(st["t"]) + 0.1, "sonme": 0.7, "hale": 3.6, "hale_guc": 0.2, "hale_yer": Vector3(0, 1.5, -R)})
					duvar[q] = dz
					var yy = KatonLib.floor_at(yer.call(am)).y
					KA.koy(pj, dz, Vector3(center.x, yy - 0.15, center.z), Vector3(-sin(am), 0, -cos(am)))
					dz.tik = func(n, _dt: float) -> void:
						n.mi.scale.y = smoothstep(0.0, 0.28, n.t) * (1.0 - 0.6 * smoothstep(0.0, 0.7, n.t - n.omur))
		for e in pj.enemies_near(c, center, 5.5):
			if pj.live(e) and e.has_method("apply_status"):
				e.apply_status("burn", 0.6)
		for pr in c.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(pr) and pr.get("shooter") != c and pr.global_position.distance_to(center + Vector3.UP * 1.8) < 5.0:
				KA.koy(pj, KA.kur(ID, "isir", 1.0, {"hale": 2.2, "hale_guc": 0.35}), pr.global_position, d)
				KA.kor_at(pj, ID, pr.global_position, 14, 0.6, {"yon": Vector3.UP, "ac": 160.0, "v0": 2.0, "v1": 7.0, "boy": 0.2})
				LazyFx.g("KatonFXB")._blast_marks(pr.global_position, 0.5)
				pr.queue_free(), func():
		var head_can = VFX.canli(head_kutu)
		if is_instance_valid(head_can):
			head_can.queue_free())
	Sfx.play("fire", center, 0.7)


## Kaenbu: ince kızıl gaz lifleri döner, içten tutuşur; beş boynuz gibi kıvrılan alev kolu üç saniye çevrede dans eder.
static func kaenbu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_kaenbu"
	pj.busy(c, 1.0)
	var at = pj.gp(c.global_position)
	KA.koy(pj, KA.kur(ID, "tutus"), at, Vector3.FORWARD)
	pj.after(0.48, func():
		var n = KA.kur(ID, "dans", 1.0, {"omur": 2.4, "sonme": 0.5, "hale": 7.0, "hale_guc": 0.22, "hale_yer": Vector3(0, 1.6, 0)})
		KA.koy(pj, n, at, Vector3.FORWARD)
		n.tik = func(q, dt: float) -> void: q.rotation.y += dt * 0.9
		KA.isik(pj, at + Vector3.UP * 1.8, 6.0, 14.0, 2.9)
		var kr = KA.kor(ID, 70, 1.3, {"bir": false, "yon": Vector3.UP, "ac": 35.0, "v0": 1.5, "v1": 5.0, "boy": 0.24, "gy": 0.5, "kutu": Vector3(3.4, 0.4, 3.4), "savur": 4.0})
		n.add_child(kr))
	pj.after(0.3, func(): KA.iz(pj, ID, at, Vector2.ONE * 10.0, 5.5))
	# --- oynanış (element_fx'teki eski kayıttan birebir)
	pj.every(3.0, 0.1, func(_i, _k):
		if _i % 2 == 1:
			return
		for e in pj.enemies_near(c, at, 4.5):
			if pj.live(e):
				if e.has_method("lose_target"):
					e.lose_target(0.6)
				pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, ID, 0.15, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 1.0})), Callable())
	Sfx.play("fire", at, 0.9)


## Bakufū Ranbu: ağızdan beslenen alev gökte galaksi gibi sarmal açar, hedefe savrulup çöker; yerde tavus kuyruğu gibi kollar açılır.
static func ranbu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	const ID := "katon_bakufu_ranbu"
	var FC = LazyFx.g("KatonFXC")
	var GROW: float = FC.BKR_GROW
	var FLY: float = FC.BKR_FLY
	var FALL: float = FC.BKR_FALL
	var RR: float = FC.BKR_R
	pj.busy(c, 1.35)
	var d = pj.fwd(c, t)
	FC._bkr_shake(pj, c.global_position, 0.25)
	Sfx.play("fire", c.global_position, 0.5)
	pj.after(0.25, func():
		if not pj.live(c):
			return
		var mo = KA.agiz(pj, c)
		var g0 = pj.gp(c.global_position)
		var root = KA.kur(ID, "sarmal", 1.0, {"hale": 11.0, "hale_guc": 0.2})
		KA.koy(pj, root, mo + d * 1.4, d)
		var light = KatonGokakyu.isik_kur(3.0, 30.0)
		root.add_child(light)
		root.add_child(KA.kor(ID, 110, 1.0, {"bir": false, "yon": Vector3(0, 0.3, 1), "ac": 60.0, "v0": 2.0, "v1": 8.0, "boy": 0.36, "gy": -1.0, "kutu": Vector3(7, 7, 0.6)}))
		# --- hedef noktası: savrulma başında hedefin o anki yeri (8..34 m), yoksa 26 m ileri
		var stt = {"P": c.global_position + d * 26.0, "hit": [], "rot": 0.0, "scorch": 0.0}
		var c_rise = g0 + Vector3.UP * (RR * 0.85 + 0.6) + d * 6.0
		var tot = GROW + FLY + FALL
		var info = pj.inf(c, ID, 1.6, {"knock": 12.0, "kind": "heavy", "element": "katon", "burn": 3.0})
		var root_kutu := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var fin = func():
			var root_can = VFX.canli(root_kutu)
			if is_instance_valid(root_can):
				root_can.queue_free()
			_ranbu_carp(pj, c, d, stt["P"], info, stt["hit"])
		var root_kutu2 := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var t_kutu := [t]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var tick = func(fi: int, k: float):
			var root_can = VFX.canli(root_kutu2)
			var t_can: Node3D = VFX.canli(t_kutu)
			if not is_instance_valid(root_can):
				return
			var tm = k * tot
			var dt = 1.0 / 30.0
			var s = 1.0
			var cpos: Vector3
			if tm < GROW:
				var q = tm / GROW
				var e = 1.0 - pow(1.0 - q, 2.2)
				s = lerpf(0.14, 1.0, e)
				cpos = (mo + d * 1.4).lerp(c_rise, smoothstep(0.0, 1.0, q))
				stt["rot"] = float(stt["rot"]) + dt * lerpf(9.0, 4.0, q)
				light.guc = lerpf(3.0, 9.0, q)
				if fi % 9 == 0:
					FC._bkr_shake(pj, root_can.global_position, 0.18)
			elif tm < GROW + FLY:
				if not stt.has("c1"):
					stt["c1"] = root_can.global_position
					var P = c.global_position + d * 26.0
					if pj.live(t_can) and t_can != c:
						var tv = t_can.global_position - c.global_position
						tv.y = 0.0
						P = c.global_position + d * clampf(tv.dot(d), 8.0, 34.0)
					stt["P"] = pj.gp(P)
					Sfx.play("whoosh", root_can.global_position, 0.8)
				var q2 = (tm - GROW) / FLY
				var e2 = q2 * q2 * (3.0 - 2.0 * q2)
				var P2: Vector3 = stt["P"]
				var c_end = P2 + Vector3.UP * (RR * 0.55) - d * 2.0
				cpos = (stt["c1"] as Vector3).lerp(c_end, e2)
				s = lerpf(1.0, 1.15, q2)
				stt["rot"] = float(stt["rot"]) + dt * 6.5
				light.guc = 10.0
				# hasar: sarmal diskin altındaki koridor (görünen çapla aynı), herkes bir kez
				var gc = pj.gp(cpos) + Vector3.UP * 1.5
				var got = Combat.hit_sphere(c, gc, RR * 0.78 * s, info, stt["hit"])
				for h in got:
					(stt["hit"] as Array).append(h)
			else:
				var q3 = (tm - GROW - FLY) / FALL
				var P3: Vector3 = stt["P"]
				cpos = root_can.global_position.lerp(P3 + Vector3.UP * 1.5, minf(1.0, q3 * 1.4))
				s = lerpf(1.15, 0.2, q3 * q3)
				stt["rot"] = float(stt["rot"]) + dt * lerpf(10.0, 22.0, q3)
				root_can.global_basis = Basis.looking_at(d.lerp(Vector3.DOWN, q3 * 0.75).normalized(), d if q3 > 0.5 else Vector3.UP)
			root_can.global_position = cpos
			root_can.mi.scale = Vector3.ONE * s
			root_can.mi.rotation.z = -float(stt["rot"])
		pj.every(tot, 1.0 / 30.0, tick, fin)
		pj.free_after(tot + 1.5, root))


static func _ranbu_carp(pj: PathJutsu, c: Node3D, d: Vector3, P: Vector3, info: Dictionary, hit: Array) -> void:
	const ID := "katon_bakufu_ranbu"
	var FC = LazyFx.g("KatonFXC")
	var g = pj.gp(P)
	KA.koy(pj, KA.kur(ID, "disk"), g, d)
	KA.koy(pj, KA.kur(ID, "yelpaze", 1.0, {"hale": 14.0, "hale_guc": 0.35, "hale_yer": Vector3(0, 4, 0)}), g + Vector3.UP * 0.05, d)
	KA.isik(pj, g + Vector3.UP * 3.0, 11.0, 40.0, 3.0)
	KA.kor_at(pj, ID, g + Vector3.UP, 160, 1.9, {"yon": Vector3.UP, "ac": 80.0, "v0": 6.0, "v1": 20.0, "ya": 2.5, "boy": 0.4, "gy": -6.0})
	KA.iz(pj, ID, g, Vector2.ONE * 21.0, 16.0)
	KA.yer_atesi(pj, ID, "yer", g, 1.3, 5.0)
	FC._bkr_shake(pj, g, 1.3)
	Sfx.play("boom", g, 1.4)
	Dangle.blast(g, 60.0, 10.0)
	# --- oynanış (_bkr_impact'ten birebir)
	if pj.live(c):
		var got = Combat.hit_sphere(c, g + Vector3.UP * 1.5, 7.0, info, hit)
		for h in got:
			hit.append(h)
	var binf = pj.inf(c, ID, 0.12, {"kind": "light", "element": "katon", "burn": 1.5}) if is_instance_valid(c) else info
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(3.0, 0.75, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if pj.live(c_can):
			Combat.hit_sphere(c_can, g + Vector3.UP * 1.2, 4.5, binf))
