extends RefCounted
## Yıkılır ve yanar ağaçlar (kullanıcı 2026-12-23). Haritanın ağaçları toplu çizilir (manzara.gd _agac); vurulan ağaç toplu
## çizimden çıkar, yerine aynı modelin kütük + gövde parçaları gelir (agac_yikim.gdshader). Dost / düşman ayrımı yok:
## WorldDamage.impact() her vuruşu buraya da iletir. Yanma sayaçla değil yakıtla biter: büyük ağaç uzun yanar, su söndürür.
const HC := 64.0
const EN_COK := 60          # sahnede duran kırık / kömür ağaç
static var kayit := {}      # Vector2i -> [toplu çizim kaydı]
static var durum := {}      # Vector3i -> ağaç durumu (blok boşalıp yeniden kurulsa da ağaç yıkık kalır)
static var _mat := {}
static var _temiz := 0


static func _hc(x: float, z: float) -> Vector2i:
	return Vector2i(floori(x / HC), floori(z / HC))


static func _kim(nm: String, p: Vector3) -> Vector3i:
	return Vector3i(roundi(p.x * 4.0), roundi(p.z * 4.0), nm.hash() & 0xffff)


## manzara.gd _agac her toplu çizimi buraya yazar
static func kaydet(kok: Node3D, nm: String, ms: Array, xfs: Array, mms: Array, govde: Node, o: Vector3, kucuk: bool) -> void:
	var lo := Vector2(INF, INF)
	var hi := Vector2(-INF, -INF)
	for x: Transform3D in xfs:
		lo = lo.min(Vector2(x.origin.x, x.origin.z))
		hi = hi.max(Vector2(x.origin.x, x.origin.z))
	var ab: AABB = (ms[0] as Mesh).get_aabb()
	var r := {"kok": kok, "nm": nm, "ms": ms, "xfs": xfs, "mms": mms, "govde": govde, "o": o, "kucuk": kucuk, "gizli": {}, "boy": ab.end.y, "tac": maxf(ab.size.x, ab.size.z) * 0.5}
	for cx in range(floori(lo.x / HC), floori(hi.x / HC) + 1):
		for cz in range(floori(lo.y / HC), floori(hi.y / HC) + 1):
			var k := Vector2i(cx, cz)
			if not kayit.has(k):
				kayit[k] = []
			kayit[k].append(r)
	if not durum.is_empty():
		for i in xfs.size():
			if durum.has(_kim(nm, (xfs[i] as Transform3D).origin)):
				r["gizli"][i] = true
				_govde(r, i, false)
		if not r["gizli"].is_empty():
			_yaz(r)


## Uzak kartlarda yıkık ağaç görünmesin (parsel.gd _kart_mi)
static func ayikla(nm: String, xfs: Array) -> Array:
	if durum.is_empty():
		return xfs
	return xfs.filter(func(x): return not durum.has(_kim(nm, (x as Transform3D).origin)))


## Toplu çizimin tamponunu asıl yerlerden yeniden yaz (ekran kartından geri okuma yok)
static func _yaz(r: Dictionary) -> void:
	var xfs: Array = r["xfs"]
	var o: Vector3 = r["o"]
	var buf := PackedFloat32Array()
	buf.resize(xfs.size() * 12)
	for i in xfs.size():
		var x: Transform3D = xfs[i]
		var k := 0.0 if r["gizli"].has(i) else 1.0
		var b := i * 12
		var bs := x.basis
		buf[b] = bs.x.x * k; buf[b + 1] = bs.y.x * k; buf[b + 2] = bs.z.x * k; buf[b + 3] = x.origin.x - o.x
		buf[b + 4] = bs.x.y * k; buf[b + 5] = bs.y.y * k; buf[b + 6] = bs.z.y * k; buf[b + 7] = x.origin.y - o.y
		buf[b + 8] = bs.x.z * k; buf[b + 9] = bs.y.z * k; buf[b + 10] = bs.z.z * k; buf[b + 11] = x.origin.z - o.z
	for mm in r["mms"]:
		(mm as MultiMesh).buffer = buf


## Ağacın kendi gövde çarpışması (ve dev ağacın dalları) aç / kapat
static func _govde(r: Dictionary, i: int, acik: bool) -> void:
	var g = r["govde"]
	if g == null or not is_instance_valid(g):
		return
	var n := -1
	var yer := Vector3.INF
	for c in (g as Node).get_children():
		if c is CollisionShape3D:
			n += 1
			if n == i:
				(c as CollisionShape3D).set_deferred("disabled", not acik)
				yer = (r["xfs"][i] as Transform3D).origin - (r["o"] as Vector3)
		elif n == i and c is StaticBody3D and (c as Node3D).position.distance_to(yer) < 0.1:
			(c as StaticBody3D).collision_layer = 1 if acik else 0


## Noktanın çevresindeki ağaçlar: [[kayıt, sıra]]
static func yakin(p: Vector3, r: float) -> Array:
	var out: Array = []
	var gor := {}
	for cx in range(floori((p.x - r) / HC), floori((p.x + r) / HC) + 1):
		for cz in range(floori((p.z - r) / HC), floori((p.z + r) / HC) + 1):
			var k := Vector2i(cx, cz)
			if not kayit.has(k):
				continue
			var l: Array = kayit[k]
			for q in range(l.size() - 1, -1, -1):
				var e: Dictionary = l[q]
				if not is_instance_valid(e["kok"]):
					l.remove_at(q)
					continue
				var id: int = (e["kok"] as Node).get_instance_id() ^ hash(e["nm"]) ^ hash(e["o"])
				if gor.has(id):
					continue
				gor[id] = true
				var xfs: Array = e["xfs"]
				for i in xfs.size():
					var o: Vector3 = (xfs[i] as Transform3D).origin
					if absf(o.x - p.x) < r and absf(o.z - p.z) < r and Vector2(o.x - p.x, o.z - p.z).length() < r:
						out.append([e, i])
	return out


## Vuruş (WorldDamage.impact): ateş yakar, ağır darbe ve kesici rüzgâr devirir
static func vur(wd: Node, pos: Vector3, radius: float, fire: bool, wind: bool, force: float, dmg: float) -> void:
	for st in durum.values():   # kırılmış / kömürleşmiş ağaca yeni vuruş
		if st["hal"] in ["yan", "komur"] and is_instance_valid(st["dugum"]) and not st.has("dus"):
			var b: Vector3 = st["xf"].origin
			if Vector2(b.x - pos.x, b.z - pos.z).length() < radius + st["kal"] + 0.4 and pos.y < b.y + st["h"] and not fire and force >= _direnc(st["h"]) * 0.6:
				_devir(st, pos, force)
	var n := 0
	for a in yakin(pos, radius + 9.0):
		var e: Dictionary = a[0]
		var i: int = a[1]
		if e["gizli"].has(i):
			continue
		var x: Transform3D = e["xfs"][i]
		var s := x.basis.get_scale().x
		var h: float = e["boy"] * s
		if h < 0.5 or pos.y < x.origin.y - 3.0 or pos.y > x.origin.y + h + 2.0:
			continue
		var kal := clampf(h * 0.028, 0.15, 1.8)
		var d := Vector2(x.origin.x - pos.x, x.origin.z - pos.z).length()
		var tac: float = e["tac"] * s if pos.y > x.origin.y + h * 0.4 else 0.0
		if fire:
			if durum.size() >= EN_COK and not durum.values().any(func(q): return q["hal"] != "yan"):
				break
			if dmg >= 5.0 and d < radius + kal + tac * 0.7 + 0.8:
				tutustur(wd, e, i, 0)
				n += 1
		elif not e["kucuk"] and d < radius + kal + 0.4 and force >= _direnc(h) * (0.7 if wind else 1.0):
			_devir(_ayir(e, i), pos, force)
			n += 1
		if n >= 14:   # tek vuruşta yeter: kalanlar bir sonraki dalgada
			break


## Devirmek için gereken güç: ince ağaç kolay, dev ağaç zor
static func _direnc(h: float) -> float:
	return clampf(8.0 + h * 1.9, 16.0, 150.0)


## Ağacı toplu çizimden çıkar, kendi parçasıyla değiştir
static func _ayir(e: Dictionary, i: int) -> Dictionary:
	var x: Transform3D = e["xfs"][i]
	var id := _kim(e["nm"], x.origin)
	if durum.has(id):
		return durum[id]
	e["gizli"][i] = true
	_yaz(e)
	if durum.size() >= EN_COK:
		_en_eski()
	var s := x.basis.get_scale().x
	var st := {"id": id, "nm": e["nm"], "e": e, "i": i, "xf": x, "h": e["boy"] * s, "boy": e["boy"], "s": s, "tac": e["tac"] * s, "kal": clampf(e["boy"] * s * 0.028, 0.15, 1.8),
		"hal": "ayakta", "t": Time.get_ticks_msec() * 0.001, "yan": 0.0}
	st["dugum"] = _parca(e, x)
	durum[id] = st
	return st


static func _parca(e: Dictionary, x: Transform3D) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = e["ms"][0]
	for si in mi.mesh.get_surface_count():
		mi.set_surface_override_material(si, malzeme(mi.mesh.surface_get_material(si), e["boy"]))
	mi.visibility_range_end = 420.0
	Game.get_tree().current_scene.add_child(mi)
	mi.global_transform = x
	return mi


static func malzeme(m0: Material, boy: float) -> Material:
	var k := "%d|%.1f" % [m0.get_instance_id() if m0 else 0, boy]
	if _mat.has(k):
		return _mat[k]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/agac_yikim.gdshader")
	m.set_shader_parameter("boy", boy)
	if m0 is ShaderMaterial:
		m.set_shader_parameter("yaprak", true)
		m.set_shader_parameter("tex", (m0 as ShaderMaterial).get_shader_parameter("tex"))
		m.set_shader_parameter("kose_renk", true)
		var es = (m0 as ShaderMaterial).get_shader_parameter("esik")
		m.set_shader_parameter("esik", es if es != null else 0.5)
		var ty = (m0 as ShaderMaterial).get_shader_parameter("tac_y")
		m.set_shader_parameter("tac_y", ty if ty != null else boy * 0.6)
	elif m0 is StandardMaterial3D:
		var sm := m0 as StandardMaterial3D
		m.set_shader_parameter("tex", sm.albedo_texture)
		m.set_shader_parameter("dokulu", sm.albedo_texture != null)
		m.set_shader_parameter("renk", sm.albedo_color)
		m.set_shader_parameter("kose_renk", sm.vertex_color_use_as_albedo)
		m.set_shader_parameter("uv_olcek", sm.uv1_scale)
	_mat[k] = m
	return m


## Devrilme: gövde vurulan yerden kırılır, kütük kalır; üst parça darbenin tersine, kendi ağırlığıyla hızlanarak iner
static func _devir(st: Dictionary, pos: Vector3, force: float) -> void:
	if st.has("dus") or not is_instance_valid(st["dugum"]):
		return
	var x: Transform3D = st["xf"]
	var yon := Vector3(x.origin.x - pos.x, 0, x.origin.z - pos.z)
	yon = yon.normalized() if yon.length() > 0.2 else Vector3(sin(x.origin.x), 0, cos(x.origin.z)).normalized()
	var kes := clampf((pos.y - x.origin.y) / float(st["s"]), 0.05 * st["boy"], 0.22 * st["boy"])
	var ust: MeshInstance3D = st["dugum"]
	var kutuk := _parca(st["e"], x)
	kutuk.set_instance_shader_parameter("kes", Vector2(-1000.0, kes))
	kutuk.set_instance_shader_parameter("yan", st["yan"])
	ust.set_instance_shader_parameter("kes", Vector2(kes, 1000.0))
	st["kutuk"] = kutuk
	var mentese: Vector3 = x.origin + Vector3.UP * kes * float(st["s"])
	# arazide nereye kadar iner: gövde boyunca toprağa değdiği açı; taç yastık olur, gövde tam yatmaz
	var uz: float = st["h"] - kes * st["s"]
	var son := deg_to_rad(100.0)
	for f in [0.35, 0.6, 0.85]:
		var q: Vector3 = mentese + yon * uz * f
		var gy := Game.ground_height(q.x, q.z) + float(st["kal"]) * 0.7
		son = minf(son, PI * 0.5 - atan2(gy - mentese.y, uz * f))
	son -= atan2(float(st["tac"]) * (0.0 if st["hal"] == "komur" else 0.12), uz * 0.75)
	st["dus"] = {"yon": yon, "eksen": Vector3.UP.cross(yon).normalized(), "aci": 0.02, "hiz": clampf(force / _direnc(st["h"]), 1.0, 4.0) * 0.16, "son": maxf(son, 0.9), "mente": mentese,
		"uz": uz, "sek": 0, "xf": ust.global_transform}
	if st["hal"] == "ayakta":
		st["hal"] = "yik"
	st["t"] = Time.get_ticks_msec() * 0.001
	Sfx.play("th_wood", mentese, 1.0, 0.7)
	VFX.debris(mentese, Color(0.72, 0.52, 0.3), clampi(int(st["h"] * 0.6), 5, 16), 7.0, clampf(st["kal"] * 0.5, 0.12, 0.5))
	var e: Dictionary = st["e"]
	if not e.is_empty() and is_instance_valid(e.get("kok")):
		_govde(e, st["i"], false)


static func _yere(st: Dictionary) -> void:
	var d: Dictionary = st["dus"]
	var uz: float = d["uz"]
	var a: Vector3 = d["mente"]
	var u: Vector3 = Vector3.UP.rotated(d["eksen"], d["aci"])
	var orta := a + u * uz * 0.5
	Sfx.play("earth", orta, 1.0, clampf(1.3 - st["h"] * 0.02, 0.6, 1.2))
	for f in [0.25, 0.5, 0.75, 1.0]:
		var q: Vector3 = a + u * uz * f
		q.y = Game.ground_height(q.x, q.z) + 0.3
		FX.dust(q, clampf(st["h"] * 0.09, 0.8, 3.5))
	if Game.player and Game.player.global_position.distance_to(orta) < 45.0 and st["h"] > 9.0:
		Game.world.env.add_shake(clampf(st["h"] * 0.012, 0.08, 0.4))
	# altında kalan ezilir: dost düşman ayrımı yok
	for f in Game.get_tree().get_nodes_in_group("fighters"):
		if not (f is Node3D) or not f.has_method("take_hit"):
			continue
		var p: Vector3 = (f as Node3D).global_position + Vector3.UP * 0.9
		var y: Vector3 = Geometry3D.get_closest_point_to_segment(p, a, a + u * uz)
		if y.distance_to(p) < float(st["kal"]) + 1.0:
			f.take_hit({"dmg": 8.0 + st["h"] * 1.4, "knock": 3.0, "kind": "heavy", "element": "", "dir": d["yon"], "world": true})
	# yatan gövde katıdır: arkasına saklanılır, üstüne çıkılır
	var b := StaticBody3D.new()
	b.collision_layer = 1
	var cs := CollisionShape3D.new()
	var cy := CylinderShape3D.new()
	cy.radius = st["kal"]
	cy.height = uz * 0.6
	cs.shape = cy
	b.add_child(cs)
	Game.get_tree().current_scene.add_child(b)
	var z := u.cross(Vector3.RIGHT if absf(u.x) < 0.9 else Vector3.FORWARD).normalized()
	b.global_transform = Transform3D(Basis(z.cross(u).normalized() * -1.0, u, z).orthonormalized(), a + u * uz * 0.3)
	st["cisim"] = b


# ------------------------------------------------------------------ yanma
static func tutustur(wd: Node, e: Dictionary, i: int, kus: int) -> void:
	var st := _ayir(e, i)
	yak(wd, st, kus)


static func yak(wd: Node, st: Dictionary, kus: int) -> void:
	if st["hal"] in ["yan", "komur"]:
		return
	st["hal"] = "yan"
	st["kus"] = kus
	st["omur"] = clampf(7.0 + st["h"] * 0.75, 4.0, 34.0) * (0.7 if wd._raining() else 1.0)   # yakıt: odunun boyu kadar
	st["yt"] = 0.0
	if wd.blazes.size() < wd.MAX_BLAZE and st["h"] > 2.0:
		var h: float = minf(st["h"], 24.0)
		var pts: Array = []
		for k in clampi(int(h / 2.6), 2, 6):
			var a := randf() * TAU
			pts.append([Vector3(cos(a) * st["kal"], 0.5 + h * 0.6 * k / 6.0, sin(a) * st["kal"]), clampf(h * 0.11, 0.8, 2.6) * randf_range(0.8, 1.15)])
		for k in 8:   # tacın dış yüzünü sarar: ortadaki alev yaprakların içinde kalıp yalnız tepeden çıkıyordu
			var a := TAU * k / 8.0 + randf_range(-0.3, 0.3)
			var y := randf_range(0.42, 0.78)
			var u: float = st["tac"] * (0.92 - absf(y - 0.55) * 1.1)
			pts.append([Vector3(cos(a) * u, h * y, sin(a) * u), clampf(st["tac"] * 0.24, 0.6, 1.7) * randf_range(0.8, 1.2)])
		st["alev"] = wd._blaze((st["xf"] as Transform3D).origin, pts, clampf(st["tac"] * 0.55, 1.2, 6.0), st["omur"], h * 0.8, false, -1.0)
	Sfx.play("fire", (st["xf"] as Transform3D).origin, 0.7, 0.9)


## Su: yanan ağaç olduğu yerde söner, yanmış kısmı kömür kalır
static func sondur(pos: Vector3, r: float) -> void:
	for st in durum.values():
		if st["hal"] == "yan" and Vector2(st["xf"].origin.x - pos.x, st["xf"].origin.z - pos.z).length() < r + float(st["tac"]):
			st["hal"] = "komur"
			st["sond"] = 0.0


static func _yay(wd: Node, st: Dictionary) -> void:
	var p: Vector3 = (st["xf"] as Transform3D).origin
	var n := 0
	for a in yakin(p, float(st["tac"]) * 2.0 + 4.0):
		if n >= 2 or durum.size() >= EN_COK:   # hepsi yanarken en eski ağaç geri alınamıyor, yangın 170 ağaca çıkıyordu
			return
		if a[0]["gizli"].has(a[1]) or randf() > 0.5:
			continue
		n += 1
		tutustur(wd, a[0], a[1], int(st["kus"]) + 1)


static func adim(wd: Node, dt: float) -> void:
	if durum.is_empty():
		return
	for id in durum.keys():
		if not durum.has(id):   # yayılma / temizlik bu turda sildi
			continue
		var st: Dictionary = durum[id]
		if not is_instance_valid(st["dugum"]):   # sahne değişti
			durum.erase(id)
			continue
		var g: MeshInstance3D = st["dugum"]
		if st["hal"] == "yan":
			st["yt"] += dt
			st["yan"] = clampf(st["yt"] / float(st["omur"]), 0.0, 1.0)
			_ver(st, "yan", st["yan"])
			if st["yan"] > 0.4 and not st.has("yayildi") and int(st["kus"]) < 4 and not wd._raining():
				st["yayildi"] = true
				_yay(wd, st)
			if st["yan"] >= 1.0:
				st["hal"] = "komur"
				st["sond"] = 0.0
		elif st["hal"] == "komur" and st.has("sond"):
			st["sond"] += dt / 5.0
			_ver(st, "kor", clampf(1.0 - st["sond"], 0.0, 1.0))
			if st["sond"] >= 1.0:
				st.erase("sond")
				if st.has("alev") and is_instance_valid(st["alev"]) and st["alev"] in wd.blazes:
					wd._end_blaze(st["alev"])
				st.erase("alev")
		if st.has("dus") and not st["dus"].has("bitti"):
			var d: Dictionary = st["dus"]
			d["hiz"] += 14.7 / maxf(d["uz"], 2.0) * sin(d["aci"]) * dt
			d["aci"] += d["hiz"] * dt
			if d["aci"] >= d["son"]:
				d["aci"] = d["son"]
				if d["sek"] == 0:
					_yere(st)
				d["sek"] += 1
				d["hiz"] *= -0.16
				if d["sek"] > 2 or absf(d["hiz"]) < 0.03:
					d["bitti"] = true
			var x: Transform3D = d["xf"]
			var b := Basis(d["eksen"], d["aci"])
			g.global_transform = Transform3D(b * x.basis, d["mente"] + b * (x.origin - d["mente"]))
	_temiz += 1
	if _temiz % 120 == 0:
		for id in durum.keys():
			var p: Vector3 = (durum[id]["xf"] as Transform3D).origin
			if durum[id]["hal"] != "yan" and wd.may_renew_t(p, Time.get_ticks_msec() * 0.001 - float(durum[id]["t"])):
				_geri(id)


static func _ver(st: Dictionary, ad: String, v: float) -> void:
	for k in ["dugum", "kutuk"]:
		if st.has(k) and is_instance_valid(st[k]):
			(st[k] as MeshInstance3D).set_instance_shader_parameter(ad, v)


## Ağaç geri gelir (oyuncu uzaktayken): toplu çizime döner
static func _geri(id: Vector3i) -> void:
	var st: Dictionary = durum[id]
	_at(st)
	durum.erase(id)
	for r in kayit.get(_hc(st["xf"].origin.x, st["xf"].origin.z), []):
		if r["nm"] != st["nm"] or not is_instance_valid(r["kok"]):
			continue
		for i in r["gizli"].keys():
			if _kim(r["nm"], (r["xfs"][i] as Transform3D).origin) == id:
				r["gizli"].erase(i)
				_yaz(r)
				_govde(r, i, true)


static func _at(st: Dictionary) -> void:
	for k in ["dugum", "kutuk", "cisim"]:
		if st.has(k) and is_instance_valid(st[k]):
			(st[k] as Node).queue_free()


## Sınır dolunca en eski yıkık ağaç geri gelir
static func _en_eski() -> void:
	var en = null
	for id in durum:
		if durum[id]["hal"] != "yan" and (en == null or durum[id]["t"] < durum[en]["t"]):
			en = id
	if en != null:
		_geri(en)
