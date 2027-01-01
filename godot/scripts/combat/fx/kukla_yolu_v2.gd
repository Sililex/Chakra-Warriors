class_name KuklaYoluV2
## Efsane Yolu: Kukla Ustası (137-150). Kuklalar lib/kukla_lib.gd, yeni parçalar plan/blender/kukla/yol.py. Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const KL = preload("res://scripts/combat/fx/lib/kukla_lib.gd")
const SV = preload("res://scripts/combat/fx/shirogane_v2.gd")
const SU = preload("res://scripts/combat/fx/silah_ustasi.gd")
const KB = preload("res://scripts/combat/fx/kurbaga_v2.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const CEL := [Color("3E4656"), Color("A9B6C6"), Color("FFFFFF")]
const ZHR := [Color("3A1E4E"), Color("8449A0"), Color("D9A8EC")]
const SUYU := [Color("0D3A66"), Color("2E8FCB"), Color("E6FAFF")]
const KUM := [Color("0B0C12"), Color("2A2B38"), Color("8E93A8")]
const CK := [Color("2A7FB4"), Color("8FE0F4"), Color("FFFFFF")]


static func _p(ad: String) -> MeshInstance3D:
	var m: Mesh = I.cached("kyl_" + ad, func():
		var n: Node = (load("res://assets/fx_bl/kukla/yol.glb") as PackedScene).instantiate()
		var g: MeshInstance3D = n.find_child(ad, true, false)
		var q: Mesh = g.mesh
		n.free()
		return q)
	var x := MeshInstance3D.new()
	x.mesh = m
	x.material_override = KL.mat()
	return x


static func _ahsap(pj, ad: String, n: int, dur: float, fn: Callable) -> MultiMeshInstance3D:   # çok kopyalı ahşap parça; fn(i, el) -> Transform3D ya da null
	var x: MultiMeshInstance3D = I.suru(pj, _p(ad).mesh, SV.PAL, n, dur, func(i: int, u: float) -> Array:
		var t = fn.call(i, u * dur)
		return SU._gizli() if t == null else [t, 1.0, 1.0])
	x.material_override = KL.mat()
	return x


static func _yap(n: Node3D, dur: float, fn: Callable, bitti := Callable()) -> void:   # her kare fn(el); düğüm silinirse durur
	var kn := [n]
	var tw := n.create_tween()
	tw.tween_method(func(u: float):
		if VFX.canli(kn) != null:
			fn.call(u * dur), 0.0, 1.0, dur)
	if bitti.is_valid():
		tw.tween_callback(bitti)
	else:
		tw.tween_callback(n.queue_free)


static func _el(pj, c: Node3D, sag: bool) -> Callable:
	var kc := [c]
	var son := [pj.hand_pos(c, sag)]
	return func() -> Vector3:
		var x = VFX.canli(kc)
		if x != null and pj.live(x):
			son[0] = pj.hand_pos(x, sag)
		return son[0]


static func _kem(c: Node3D, ad: String, oran: float) -> Callable:
	var kc := [c]
	var son := [I.kemik(c, ad, oran)]
	return func() -> Vector3:
		var x = VFX.canli(kc)
		if x != null and x.is_inside_tree():
			son[0] = I.kemik(x, ad, oran)
		return son[0]


static func _igne() -> Node3D:   # zehirli çelik iğne + kısa iz (eksen -Z)
	var k := Node3D.new()
	var m: Mesh = I.cached("kyl_igne", func(): return I.boru([Vector3(0, 0, 0.26), Vector3(0, 0, 0.12), Vector3(0, 0, -0.10), Vector3(0, 0, -0.30)], [0.006, 0.013, 0.012, 0.001], 6))
	k.add_child(I.mi(m, I.mat("govde", CEL)))
	var z := I.mi(I.cached("kyl_iz", func(): return I.boru([Vector3(0, 0, 0.18), Vector3(0, 0, 0.8), Vector3(0, 0, 1.5)], [0.012, 0.007, 0.001], 5)), I.mat("govde", ZHR))
	k.add_child(z)
	return k


static func _nokta_yer(pj, p: Vector3) -> void:   # iğnenin saplandığı yerde ince nokta
	I.sac(pj, I.kiymik_mesh(), CEL, p, 2, 2.4, 0.22, 0.030, {"dus": 9.0})
	I.leke(pj, pj.gp(p), 0.085, [Color("2A1636"), Color("4E2A62"), Color("8449A0")], 0.03, 0.9, 0.4)


# ================================================================== 137 Gishu Senbon
static func gishu_senbon(pj, c: Node3D, t: Node3D) -> void:
	var tt: Node3D = pj.tg(c, t, 20.0)
	pj.busy(c, 0.9)
	var A := {"RightUpperArm": Vector3(-0.22, -0.10, 0.97), "RightLowerArm": Vector3(-0.05, 0.02, 1.0)}
	var L := {"LeftUpperArm": Vector3(0.25, -0.35, 0.90), "LeftLowerArm": Vector3(-0.70, 0.10, 0.70)}
	J.poz(pj, c, 1.2, 0.18, [J.K(0.0, 0.20, 18, 6, J.C_R, L, LG.SHIFT), J.K(0.14, 0.30, 24, 10, A, L, LG.LOW), J.K(0.24, 0.30, -10, 2, A, L, LG.STEPIN), J.K(0.82, 0.30, -10, 2, A, L, LG.STEPIN), J.K(0.92, 0.32, 6, 0, A, L, LG.STEPIN), J.K(1.2, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var d: Vector3 = pj.fwd(c, t)
	var el := _el(pj, c, true)
	var bil := _kem(c, "RightHand", 0.6)
	var kol := _p("onkol")
	I.koy(pj, kol, el.call())
	kol.scale = Vector3.ONE * 0.01
	var hal := _p("halka")
	I.koy(pj, hal, bil.call())
	var S := {"son": 0.0, "f": 0.0, "hv": Vector3.ZERO, "hp": Vector3.ZERO, "sek": 0}
	var by := I.boy(c) / 1.8
	_yap(kol, 1.02, func(e: float) -> void:                                          # ipin ucunda dönen ön kol: çıkar, saçar, geri çekilip oturur
		var o: Vector3 = el.call()
		var cik := 1.0 - pow(1.0 - clampf((e - 0.12) / 0.10, 0.0, 1.0), 3.0)
		var don := smoothstep(0.78, 0.96, e)
		var uz := 1.25 * cik * (1.0 - don * don)
		S["f"] += (e - float(S["son"])) * lerpf(26.0, 9.0, smoothstep(0.66, 0.9, e)) * cik
		S["son"] = e
		kol.global_position = o + d * (0.12 + uz) + UP * (0.20 * cik * (1.0 - don) + 0.04 * sin(e * 21.0) * cik)
		kol.global_basis = SV._bak((d + UP * 0.05 * sin(e * 17.0)).normalized()) * Basis(Vector3.BACK, float(S["f"])) * Basis.from_scale(Vector3.ONE * maxf(0.02, cik) * by * 1.65 * (1.0 - 0.95 * smoothstep(0.96, 1.02, e)))
		if e < 0.94:                                                                  # halka: önce döner kilidi açar, sonunda takılıp yere sekerek düşer
			hal.global_position = bil.call()
			hal.global_basis = SV._bak(d) * Basis(Vector3.BACK, smoothstep(0.0, 0.14, e) * 5.2 - don * 5.2) * Basis.from_scale(Vector3.ONE * by * (1.0 + 0.25 * smoothstep(0.10, 0.14, e) * (1.0 - don))))
	for w in 2:
		KL.tel(pj, el, func() -> Vector3: return kol.global_position - d * 0.02 + UP * (0.05 - 0.10 * w) if is_instance_valid(kol) else el.call(), 0.98, {"sark": 0.10, "ger": func(e: float) -> float: return smoothstep(0.10, 0.2, e) * (1.0 - 0.6 * smoothstep(0.76, 0.85, e)), "en": 0.020})
	pj.after(0.96, func():
		S["hp"] = hal.global_position
		S["hv"] = d * 0.7 + UP * 1.4
		var yr: float = pj.gp(hal.global_position).y + 0.03
		_yap(hal, 0.95, func(e: float) -> void:
			var dt := 1.0 / 60.0
			S["hv"] = (S["hv"] as Vector3) + Vector3.DOWN * 11.0 * dt
			S["hp"] = (S["hp"] as Vector3) + (S["hv"] as Vector3) * dt
			if (S["hp"] as Vector3).y < yr:
				S["hp"] = Vector3((S["hp"] as Vector3).x, yr, (S["hp"] as Vector3).z)
				S["hv"] = Vector3((S["hv"] as Vector3).x * 0.5, 2.1 if int(S["sek"]) == 0 else 0.0, (S["hv"] as Vector3).z * 0.5)      # bir kez seker
				if int(S["sek"]) == 0:
					Sfx.play("clink", S["hp"], 1.6, 0.4)
				S["sek"] += 1
			hal.global_position = S["hp"]
			hal.global_basis = Basis(UP, e * 6.0) * Basis(Vector3.RIGHT, minf(e * 9.0, PI * 0.5)) * Basis.from_scale(Vector3.ONE * by * (1.0 - smoothstep(0.75, 0.95, e)))))
	for k in 14:
		pj.after(0.2 + k * 0.04, func():
			if not pj.live(c) or not is_instance_valid(kol):
				return
			var o: Vector3 = kol.global_position
			var dir: Vector3 = pj.aim_at(c, tt, el.call() + UP * 0.2).rotated(UP, (k - 7) * 0.06)
			var a := k * 2.4
			var ag := o + d * 0.28 * by + (d.cross(UP) * cos(a) + UP * sin(a)) * 0.10 * by          # deliğin ağzı
			I.nokta(pj, ag + dir * 0.10, 0.075, CEL, 0.01, 0.02, 0.05, {"yildiz": 1.0})
			pj.shot(c, ag, dir, 40.0, _igne(), pj.inf(c, "gishu_senbon", 0.15, {"knock": 1.0, "kind": "light", "poison": 1.5}), null, false, 0.7, func(p: Vector3, _h): _nokta_yer(pj, p))
			if k % 3 == 0:
				Sfx.play("throw_kunai", ag, 1.7 + 0.02 * k, 0.35))
	Sfx.play("clink", c.global_position + UP, 1.1, 0.6)
	Sfx.play("throw_kunai", c.global_position, 1.6)


# ================================================================== 138 Shinshin Happa
static func shikomi_shinshin_happa(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 1.2)
	var d: Vector3 = pj.fwd(c, t)
	var sg := d.cross(UP).normalized()
	SV.yonet(pj, c, 1.9)
	var pup = KL.kur(2, 0.78)
	var at: Vector3 = pj.gp(c.global_position + d * 2.0) + UP * 2.35
	I.koy(pj, pup, at)
	pup.global_basis = SV._bak(d)
	KL.belir(pj, pup, 0.18, false)
	SV.teller(pj, c, [[0, pup, "bas"], [1, pup, "kapakR"], [2, pup, "sgovde", Vector3(0.4, 1.6, 0)], [6, pup, "kapakL"], [7, pup, "sgovde", Vector3(-0.4, 1.6, 0)]], 2.1, [0.14, 0.3, 0.5, 0.7, 0.9, 1.1])
	SV.emir(pj, c, 0.10)
	pj.after(0.12, func(): SV.kapak(pup, 128.0, 0.16))
	var N := []
	for i in 4:                                                                    # dört namlu sırası, kapakların arkasında üst menteşeden eğilir
		var x := _p("namlu")
		pup.add_child(x)
		x.position = Vector3(0, 0.78 + 0.33 * i, -0.24)
		x.rotation.x = -1.35
		x.scale = Vector3.ONE * 1.25
		N.append(x)
	var S := {"v": [-9.0, -9.0, -9.0, -9.0]}
	_yap(N[0], 2.0, func(e: float) -> void:
		for i in 4:
			var x: Node3D = N[i]
			if not is_instance_valid(x):
				continue
			var z: float = e - float(S["v"][i])
			var ac := smoothstep(0.20 + 0.025 * i, 0.30 + 0.025 * i, e) * (1.0 - smoothstep(1.30 + 0.05 * i, 1.45 + 0.05 * i, e))
			var tep := smoothstep(0.0, 0.03, z) * (1.0 - smoothstep(0.03, 0.16, z)) if z < 0.3 else 0.0
			x.rotation.x = lerpf(-1.35, 0.30 - 0.42 * tep, ac)
			x.position.z = -0.24 - 0.10 * ac + 0.10 * tep, func(): pass)
	for w in 8:
		pj.after(0.3 + w * 0.1, func():
			if not pj.live(c) or not is_instance_valid(pup):
				return
			var i := w % 4
			S["v"][i] = 0.3 + w * 0.1
			var hz: Node3D = N[i]
			var from: Vector3 = hz.global_position + d * 0.25
			var base: Vector3 = pj.aim_at(c, tt, pup.global_position + UP * 1.2)
			for q in 4:
				var x := (q - 1.5) / 1.5
				var dir := (base.rotated(UP, x * 0.35 * (0.75 + 0.25 * sin(w * 1.9))) + UP * (0.10 * sin(w * 2.3 + q) - 0.02 * i)).normalized()
				var ag := from + sg * x * 0.24
				pj.shot(c, ag, dir, 36.0, _igne(), pj.inf(c, "shikomi_shinshin_happa", 0.12, {"knock": 1.0, "kind": "light", "poison": 2.0}), null, false, 0.8, func(p: Vector3, _h): _nokta_yer(pj, p))
			I.nokta(pj, from, 0.13, CEL, 0.01, 0.02, 0.06, {"yildiz": 1.0})
			SV.emir(pj, c)
			Sfx.play("throw_kunai", from, 1.4 + 0.07 * i, 0.55))
	pj.after(1.5, func():
		if is_instance_valid(pup):
			SV.kapak(pup, 0.0, 0.14, 0.12)                                               # en son sol kapak oturur
			Sfx.play("clink", pup.global_position + UP, 0.9, 0.6))
	var kp := [pup]
	pj.after(2.0, func(): KL.git(pj, VFX.canli(kp)))
	KL.ses(at)


# ================================================================== 139 Hiruko
static func kugutsu_hiruko(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 9.0)
	pj.busy(c, 0.8)
	var md: Node3D = c.get("model") if c.get("model") else c
	var by := I.boy(c) / 1.8
	J.poz(pj, c, 1.0, 0.35, [J.K(0.0, 0.30, 0, 18, J.G_R, J.G_L, LG.LOW), J.K(0.20, 0.42, 0, 26, J.G_R, J.G_L, LG.LOW), J.K(0.36, 0.34, 0, 30, J.G_R, J.G_L, LG.LOW), J.K(1.0, 0.24, 0, 16, J.G_R, J.G_L, LG.FIGHT)])
	if c is Player:
		Buffs.add("hiruko", 15.0, {"armor": 0.65, "speed": 0.7, "_name": "Hiruko", "_desc": "zırh kuklasının içindesin"})
	var kok := Node3D.new()
	md.add_child(kok)
	kok.scale = Vector3.ONE * by * 1.20
	var hr := _p("hirR")
	var hl := _p("hirL")
	var yz := _p("hiryuz")
	for x in [hr, hl, yz]:
		kok.add_child(x)
	var kc := [c]
	var S := {"f": 0.0, "son": 0.0, "o": c.global_position, "h": 0.0, "v": -9.0, "hed": Vector3.ZERO, "kap": 0.0}
	const T := 15.0
	_yap(kok, T + 0.55, func(el: float) -> void:                                       # iki yandan kapanır, yüz en son düşer; adımla ağır yalpalar
		var x = VFX.canli(kc)
		if x == null:
			return
		var dt: float = maxf(el - float(S["son"]), 0.0001)
		S["son"] = el
		var hz: float = ((x.global_position - (S["o"] as Vector3)) * Vector3(1, 0, 1)).length() / dt
		S["o"] = x.global_position
		S["h"] = lerpf(S["h"], clampf(hz / 6.0, 0.0, 1.0), 0.12)
		S["f"] += dt * 7.5 * float(S["h"])
		var kp := smoothstep(0.02, 0.24, el)
		kp = kp * kp * (1.0 - smoothstep(T, T + 0.35, el))
		var ac := 1.0 - kp
		for w in [1.0, -1.0]:
			var q: Node3D = hr if w > 0.0 else hl
			q.position = Vector3(w * 1.05 * ac, 0.12 * ac, 0.35 * ac)
			q.rotation = Vector3(0, -w * 1.1 * ac, w * -0.25 * ac)
			q.scale = Vector3.ONE * lerpf(0.55, 1.0, kp)
		var yk := smoothstep(0.22, 0.34, el) * (1.0 - smoothstep(T - 0.15, T + 0.1, el))
		var ks: Vector3 = kok.to_local(I.kemik(x, "Head", 0.90))                                 # başlık başı izler
		yz.position = Vector3(ks.x, ks.y + 0.34 + 0.9 * (1.0 - yk), ks.z - 0.01)
		yz.scale = Vector3.ONE * maxf(yk, 0.02) * 1.12
		yz.rotation = Vector3(-0.10 + 0.05 * sin(el * 1.9) + 0.7 * (1.0 - yk), 0.10 * sin(el * 0.9), 0)
		kok.rotation.z = 0.075 * sin(float(S["f"])) * float(S["h"])                            # kısa ağır adım
		kok.position.y = -0.055 * absf(cos(float(S["f"]))) * float(S["h"])
		if el > T:
			for g in [hr, hl, yz]:
				g.set_instance_shader_parameter("solma", smoothstep(T + 0.1, T + 0.5, el)))
	pj.after(0.23, func():
		if is_instance_valid(kok):
			KL.kiymik(pj, kok.global_position + UP * 0.9, 9, 3.2, 0.07)
			LazyFx.g("KapiV2")._alcak_toz(pj, pj.gp(kok.global_position), 6, 0.9 * by, 0.6)
			KL.ses(kok.global_position, 0.7, 0.9))
	# kuyruk: 13 omur; gövdeden bağımsız S; vuruşta doğrulur, dönüşte halka halka bükülür
	const NB := 13
	var kk := [kok]
	var egri := func(el: float) -> Array:
		var k = VFX.canli(kk)
		if k == null or not k.is_inside_tree():
			return []
		var X: Transform3D = k.global_transform
		var z: float = el - float(S["v"])
		var ac := smoothstep(0.24, 0.50, el) * (1.0 - smoothstep(T - 0.4, T, el))
		if ac < 0.03:
			return []
		var P := []
		for i in NB + 1:
			var s := i / float(NB)
			var a := s * 3.1 - 0.35 + 0.16 * sin(el * 1.7 - s * 3.0)                        # sırttan yukarı, başın üstünden öne S
			var p := Vector3(0.42 * sin(el * 1.15 - s * 3.4) * s, 0.62 + 0.55 * s + 1.35 * sin(minf(a, 2.2) * 0.72) * s, 1.05 + 0.85 * sin(s * PI * 0.8) - 1.55 * s * s)
			p = Vector3(0, 0.62, 1.05).lerp(p, ac)
			var w: Vector3 = X * p
			if z >= 0.0 and z < 1.0:
				var gt := 1.0 - pow(1.0 - clampf(z / 0.06, 0.0, 1.0), 2.0)
				var gb := smoothstep(0.16 + 0.34 * (1.0 - s), 0.42 + 0.34 * (1.0 - s), z)          # uçtan başlayıp halka halka toplanır
				var ks: Vector3 = X * Vector3(0, 0.62, 1.05)
				var ust: Vector3 = X * Vector3(0, 2.15, 0.35)
				var dz := ks.lerp(ust, s * 2.6) if s < 0.385 else ust.lerp(S["hed"], (s - 0.385) / 0.615)
				w = w.lerp(dz, gt * (1.0 - gb))
			P.append(w)
		return P
	var son := {"el": -1.0, "P": []}
	var al := func(el: float) -> Array:
		if son["el"] != el:
			son["el"] = el
			son["P"] = egri.call(el)
		return son["P"]
	_ahsap(pj, "omur", NB - 1, T, func(i: int, el: float):
		var P: Array = al.call(el)
		if P.size() < NB + 1:
			return null
		var v: Vector3 = (P[i + 1] as Vector3) - (P[i] as Vector3)
		var r := lerpf(0.36, 0.17, i / float(NB)) * by
		return Transform3D(KB._yb(v, Vector3.RIGHT) * Basis.from_scale(Vector3(r, maxf(v.length(), 0.02), r)), P[i]))
	_ahsap(pj, "igne", 1, T, func(_i: int, el: float):
		var P: Array = al.call(el)
		if P.size() < NB + 1:
			return null
		var v: Vector3 = (P[NB] as Vector3) - (P[NB - 1] as Vector3)
		return Transform3D(KB._yb(v, Vector3.RIGHT) * Basis.from_scale(Vector3.ONE * 0.26 * by), P[NB - 1]))
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var a = c.global_position + UP * 1.6 - c.face_dir() * 0.6
		var b2: Vector3 = (tt.global_position + UP if is_instance_valid(tt) else a + pj.fwd(c, t) * 8.0)
		S["hed"] = b2
		S["v"] = 0.35
		pj.after(0.06, func():
			var dd := (b2 - (a as Vector3)).normalized()
			LazyFx.g("IntonV2").ciz(pj, b2 - dd * 1.1 + UP * 0.10, b2 + dd * 0.7 - UP * 0.05, 0.16, 0.085, ZHR)
			I.sac(pj, I.kiymik_mesh(), ZHR, b2, 7, 4.5, 0.35, 0.06, {"yon": dd, "dus": 9.0}))
		pj.hit(c, b2, 1.6, pj.inf(c, "kugutsu_hiruko", 1.2, {"knock": 8.0, "kind": "heavy", "poison": 5.0})))
	Sfx.play("blade", c.global_position, 0.7)


# ================================================================== 140 Doku Kemuri
static func sasori_doku_kemuri(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var d: Vector3 = pj.fwd(c, t)
	var sg := d.cross(UP).normalized()
	var at: Vector3 = pj.gp(c.global_position + d * 6.0)
	SV.yonet(pj, c, 1.3)
	var pup = KL.kur(1, 1.0)
	I.koy(pj, pup, pj.gp(c.global_position + d * 1.7) + UP * 0.05)
	pup.global_basis = SV._bak(d)
	KL.belir(pj, pup, 0.16)
	SV.teller(pj, c, [[1, pup, "bas"], [2, pup, "cene"], [0, pup, "ustR0"], [6, pup, "ustL0"]], 2.0, [0.22])
	SV.emir(pj, c, 0.18)
	pj.after(0.18, func():                                                             # çene alt menteşeden düşer, gövde öne eğilir
		KL.poz(pup, {"cene": Vector3(-66, 0, 0), "bas": Vector3(-24, 0, 0), "govde": Vector3(-34, 0, 0), "ustR0": Vector3(-36, 0, 46), "ustL0": Vector3(-36, 0, -46), "butR": Vector3(38, 0, 8), "baldirR": Vector3(-46, 0, 0)}, 0.10, 0.0)
		Sfx.play("clink", pup.global_position + UP * 1.6, 0.8, 0.6))
	var kp := [pup]
	var kc := [c]
	pj.after(0.3, func():
		var p = VFX.canli(kp)
		var ag: Vector3 = (KL.p(p, "cene").global_position + d * 0.10) if p != null else c.global_position + d * 1.9 + UP * 1.3
		var CP := [[at - sg * 2.95 - d * 0.5, 1.55], [at + d * 1.7, 1.85], [at + sg * 2.8 - d * 0.9, 1.40]]          # üç ayrı cep
		const N := 54
		var T := []
		for i in N:
			var a := i * 2.39996
			var r := sqrt(fposmod(i * 0.618, 1.0))
			T.append([i % 3, Vector3(cos(a), 0, sin(a)) * r, fposmod(i * 0.377, 1.0), randf_range(0.8, 1.2)])
		LazyFx.g("IburiV2").duman(pj, N, 5.6, func(i: int, el: float) -> Array:
			var q: Array = T[i]
			var cp: Array = CP[q[0]]
			var gc := 0.10 * int(q[0]) + 0.25 * float(q[2])
			var u := clampf((el - gc) / 0.75, 0.0, 1.0)
			if u <= 0.0:
				return [ag, Vector3.ONE * 0.01, Vector3.ZERO, 0.5, 1.0, 0.0]
			var k := 1.0 - pow(1.0 - u, 2.6)
			var h := 0.28 + 0.85 * float(q[2]) * (1.0 - 0.75 * (q[1] as Vector3).length())
			var gd: Vector3 = (cp[0] as Vector3) + (q[1] as Vector3) * float(cp[1]) * 0.86 + UP * h
			var ps := ag.lerp(gd, k) + UP * -0.35 * sin(k * PI) + Vector3(sin(el * 0.6 + i), 0, cos(el * 0.5 + i * 1.3)) * 0.14
			var r2: float = (0.24 + 0.72 * k) * float(q[3]) * (0.85 + 0.5 * (1.0 - float(q[2])))
			var oy := smoothstep(4.0 + 1.1 * (1.0 - float(q[2])), 4.7 + 0.9 * (1.0 - float(q[2])), el)              # üstten oyularak biter
			return [ps, Vector3(r2 * 1.25, r2 * lerpf(0.9, 0.58, k), r2 * 1.25), Vector3.ZERO, clampf(0.28 + 0.50 * float(q[2]) + 0.12 * k, 0.0, 1.0), oy, 0.0], ZHR)
		# temas sınırı: üç cebin dış hattında ince açık kenar
		var K0 := []
		for i in 72:
			var a := TAU * i / 71.0
			var yn := Vector3(cos(a), 0, sin(a))
			var en := 0.0
			for cp in CP:
				var v: Vector3 = (cp[0] as Vector3) - at
				var b := yn.dot(v)
				var dl: float = b * b - v.length_squared() + pow(float(cp[1]) * 1.18, 2.0)
				if dl > 0.0:
					en = maxf(en, b + sqrt(dl))
			K0.append(pj.gp(at + yn * en) + UP * 0.07)
		I.serit(pj, 5.2, 0.13, [Color("8449A0"), Color("D9A8EC"), Color("F7E6FF")], func(u: float) -> Array:
			var a := smoothstep(0.06, 0.20, u)
			var P := []
			for i in 72:
				P.append(at.lerp(K0[i], a) + UP * 0.05)
			return P if a > 0.1 else [], {"yer": true, "incel": 0.0, "sa": func(u: float, s: float) -> float: return (0.45 + 0.35 * sin(s * 40.0)) * (1.0 - smoothstep(0.80, 1.0, u))})
		pj.every(5.0, 0.5, func(_i, _k):
			var x: Node3D = VFX.canli(kc)
			if not is_instance_valid(x):
				return
			for e in pj.enemies_near(x, at, 4.5):
				if is_instance_valid(e) and not e.is_dead():
					e.take_hit(pj.inf(x, "sasori_doku_kemuri", 0.12, {"knock": 0.0, "kind": "light", "poison": 3.0})), Callable()))
	pj.after(1.7, func():
		var p = VFX.canli(kp)
		if p != null:
			KL.poz(p, {"cene": Vector3.ZERO, "govde": Vector3(6, 0, 0)}, 0.10)
		pj.after(0.25, func(): KL.git(pj, VFX.canli(kp))))
	Sfx.play("smoke", c.global_position, 0.8)


# ---------------------------------------------------------------- avuçta açılan düzenek (iki kapak + boru)
static func _avuc(pj, c: Node3D, sag: bool, dur: float, yon: Vector3) -> void:
	var el := _el(pj, c, sag)
	var by := I.boy(c) / 1.8
	var k := Node3D.new()
	I.koy(pj, k, el.call())
	var br := _p("boru")
	k.add_child(br)
	var P := []
	for w in [1.0, -1.0]:
		var m := Node3D.new()
		k.add_child(m)
		m.position = Vector3(-w * 0.055, 0, -0.03)
		var g := _p("avuc")
		g.scale.x = w
		m.add_child(g)
		P.append([m, w])
	_yap(k, dur, func(e: float) -> void:
		k.global_position = el.call() + yon * 0.05 * by
		k.global_basis = SV._bak(yon) * Basis.from_scale(Vector3.ONE * by * 1.45)
		var ac := smoothstep(0.04, 0.15, e) * (1.0 - smoothstep(dur - 0.16, dur - 0.05, e))
		var b2 := smoothstep(0.12, 0.24, e) * (1.0 - smoothstep(dur - 0.28, dur - 0.15, e))
		for q in P:
			(q[0] as Node3D).rotation.y = float(q[1]) * 2.35 * ac                             # kapaklar dışa döner
		br.position.z = 0.16 * (1.0 - b2) - 0.02
		br.rotation.z = (1.0 - b2) * 4.0
		br.visible = b2 > 0.05)


# ================================================================== 141 Kaen Hōsha
const HORTUM_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
varying float al;
varying float no;
""" + I.GUR + """
void vertex() {
	al = COLOR.a; no = COLOR.r;
	float n = ivn(vec3(UV.x * 9.0 - TIME * 9.0, UV.y * 6.0, no * 9.0));
	VERTEX += NORMAL * (n - 0.45) * 0.55 * smoothstep(0.05, 0.6, UV.x);
}
void fragment() {
	float s = UV.x;
	float ak = ivn(vec3(s * 7.0 - TIME * 11.0, UV.y * 5.0, no * 9.0)) * 0.65 + ivn(vec3(s * 18.0 - TIME * 17.0, UV.y * 9.0, no * 5.0)) * 0.35;
	float ke = abs(dot(normalize(NORMAL), VIEW));
	float t = ke * 0.85 + (ak - 0.5) * 0.9 - 0.35 * smoothstep(0.45, 1.0, s) - (1.0 - al) * 1.3;
	if (t < 0.06) { discard; }
	vec3 c = mix(vec3(0.55, 0.05, 0.03), vec3(0.95, 0.27, 0.05), smoothstep(0.18, 0.28, t));      // kızıl dış kabuk
	c = mix(c, vec3(1.0, 0.62, 0.14) * 1.1, smoothstep(0.46, 0.56, t));
	c = mix(c, vec3(1.0, 0.95, 0.72) * 1.35, smoothstep(0.76, 0.86, t + 0.18 * (1.0 - s)));
	ALBEDO = c;
}
"""


static func kaen_hosha(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, t)
	var sg := d.cross(UP).normalized()
	var A := {"RightUpperArm": Vector3(-0.40, -0.25, 0.88), "RightLowerArm": Vector3(-0.05, 0.02, 1.0)}
	var B := {"LeftUpperArm": Vector3(0.40, -0.25, 0.88), "LeftLowerArm": Vector3(0.05, 0.02, 1.0)}
	J.poz(pj, c, 1.45, 0.3, [J.K(0.0, 0.26, 0, 10, J.G_R, J.G_L, LG.SHIFT), J.K(0.14, 0.40, 0, -4, A, B, LG.LOW), J.K(0.30, 0.44, 0, 14, A, B, LG.LOW), J.K(0.40, 0.46, 0, 6, A, B, LG.LOW), J.K(1.05, 0.46, 0, 8, A, B, LG.LOW), J.K(1.45, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	for s in [true, false]:
		_avuc(pj, c, s, 1.45, d)
	var kc := [c]
	pj.after(0.3, func():
		if not pj.live(c):
			return
		var hm: Material = I.cached("kyl_hortum_m", func():
			var m := ShaderMaterial.new()
			m.shader = Shader.new()
			m.shader.code = Game.sh(HORTUM_SH)
			return m)
		var eR := _el(pj, c, true)
		var eL := _el(pj, c, false)
		var bas := func(k: int) -> Vector3: return (eR.call() if k == 0 else eL.call()) + d * 0.32
		var YOL := func(k: int, el: float) -> Array:                                       # iki ayrı hortum, birbirine karışmaz
			var on := minf(1.0, el / 0.42)
			var ar := smoothstep(0.62, 0.95, el)
			if on - ar < 0.05:
				return []
			var w := 1.0 if k == 0 else -1.0
			var o: Vector3 = bas.call(k)
			var P := []
			for i in 18:
				var s := lerpf(ar, on, i / 17.0)
				P.append(o + d * 13.6 * s + sg * w * (0.95 * s + 0.12 * sin(s * 9.0 - el * 15.0) * s) + UP * (0.5 * s * s + 0.10 * sin(s * 7.0 - el * 13.0 + k) * s))
			return P
		KB.teller(pj, 0.95, 2, YOL, func(_k: int, s: float) -> float: return 0.055 + 0.62 * pow(s, 0.8) * sqrt(maxf(0.0, 1.0 - pow(s, 8.0))), hm, func(el: float) -> float: return 1.0 - 0.7 * smoothstep(0.7, 0.95, el), 1.0, 12)
		KB.diller(pj, 40, 1.0, func(i: int, el: float) -> Array:                             # dışa kıvrılan kızıl kabuklar
			var k := i % 2
			var z := fposmod(el * 2.1 + i * 0.137, 1.0)
			var on := minf(1.0, el / 0.42)
			var s := 0.12 + 0.86 * fposmod(i * 0.618, 1.0) + z * 0.10
			if s > on or el > 0.72 + 0.25 * s or (el > 0.62 and s < smoothstep(0.62, 0.95, el)):
				return SU._gizli()
			var w := 1.0 if k == 0 else -1.0
			var a := i * 2.4
			var dis := (sg * cos(a) + UP * sin(a)).normalized()
			var r := (0.10 + 0.58 * s) * (0.7 + 0.9 * z)
			var o: Vector3 = bas.call(k)
			var p := o + d * 13.6 * s + sg * w * 0.95 * s + UP * 0.5 * s * s + dis * r
			var y := (d * (1.0 - z) * 0.9 + dis * (0.5 + z) - d * z * 0.6).normalized()
			var b := (0.35 + 0.75 * s) * sin(z * PI)
			return [Transform3D(KB._yb(y, d) * Basis.from_scale(Vector3(b * 0.55, b, b * 0.55)), p), 0.2 if i % 5 == 0 else 0.7, 1.0 - 0.5 * z])
		var uc: Vector3 = pj.gp(c.global_position + d * 13.0)
		pj.after(0.36, func():                                                              # uçlar yüzeye yayılır
			KB.diller(pj, 26, 0.75, func(i: int, el: float) -> Array:
				var u := el / 0.75
				var w := 1.0 if i % 2 == 0 else -1.0
				var a := (fposmod(i * 0.618, 1.0) - 0.5) * 3.0
				var yn := (d * cos(a) + sg * sin(a)).normalized()
				var e2 := 1.0 - pow(1.0 - u, 2.5)
				var p := uc + sg * w * 1.1 + yn * (0.3 + 2.2 * e2 * fposmod(i * 0.377, 1.0)) + UP * 0.05
				var b := (0.7 + 0.6 * fposmod(i * 0.23, 1.0)) * sin(clampf(u * 1.05, 0.0, 1.0) * PI)
				return [Transform3D(KB._yb((yn * 0.8 + UP * (0.45 + u)).normalized(), yn) * Basis.from_scale(Vector3(b * 0.7, b, b * 0.7)), p), 0.2 if i % 4 == 0 else 0.7, 1.0 - u * 0.6])
			I.leke(pj, uc, 1.9, [Color("1C120E"), Color("3A2218"), Color("7A3A1C")], 0.3, 2.6, 0.8, d * 0.6))
		pj.after(1.0, func():                                                               # besleme kesilince ağızda iki küçük kor
			for k in 2:
				var x = VFX.canli(kc)
				if x != null:
					var kr := I.nokta(pj, bas.call(k), 0.075, [Color("7A1E0A"), Color("F0661C"), Color("FFD88A")], 0.03, 0.22, 0.25)
					_yap(kr, 0.48, func(_e: float) -> void: kr.global_position = bas.call(k), func(): pass))
		Combat.hit_zone(c, c.global_position, d, 14.0, 14.0, 2.5, pj.inf(c, "kaen_hosha", 1.4, {"knock": 6.0, "kind": "heavy", "element": "katon", "burn": 3.0})))
	Sfx.play("clink", c.global_position + UP, 1.2, 0.4)
	Sfx.play("fire", c.global_position, 0.8)


# ================================================================== 142 Suiryū Hōsha
static func suiryu_hosha(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 24.0)
	pj.busy(c, 0.9)
	var d: Vector3 = pj.fwd(c, t)
	var by := I.boy(c) / 1.8
	var A := {"RightUpperArm": Vector3(-0.35, -0.20, 0.92), "RightLowerArm": Vector3(0.05, 0.04, 1.0)}
	var B := {"LeftUpperArm": Vector3(0.35, -0.20, 0.92), "LeftLowerArm": Vector3(-0.05, 0.04, 1.0)}
	J.poz(pj, c, 1.3, 0.3, [J.K(0.0, 0.24, 14, 8, J.C_R, J.C_L, LG.SHIFT), J.K(0.18, 0.36, 0, 12, J.C_R, J.C_L, LG.LOW), J.K(0.30, 0.40, 0, 4, A, B, LG.STEPIN), J.K(0.36, 0.42, 0, -4, A, B, LG.STEPIN), J.K(0.85, 0.40, 0, 0, A, B, LG.STEPIN), J.K(1.3, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	for s in [true, false]:                                                              # bilekteki valf kısılır
		var bl := _kem(c, "RightHand" if s else "LeftHand", 0.6)
		var eh := _el(pj, c, s)
		var v := _p("valf")
		I.koy(pj, v, bl.call())
		_yap(v, 1.25, func(e: float) -> void:
			var y: Vector3 = (eh.call() as Vector3) - (bl.call() as Vector3)
			y = y.normalized() if y.length() > 0.02 else d
			v.global_position = bl.call()
			var sk := smoothstep(0.05, 0.28, e) * (1.0 - smoothstep(0.85, 1.1, e))
			v.global_basis = SV._bak(y) * Basis(Vector3.BACK, sk * 2.6) * Basis.from_scale(Vector3(1.25 - 0.28 * sk, 1.25 - 0.28 * sk, 1.1) * by * (1.0 - smoothstep(1.12, 1.25, e))))
	Sfx.play("clink", c.global_position + UP, 1.5, 0.4)
	pj.after(0.3, func():
		for s in [true, false]:
			if pj.live(c):
				_su_jeti(pj, c, s, tt))
	Sfx.play("water", c.global_position, 1.4)


static func _su_jeti(pj, c: Node3D, sag: bool, tt) -> void:
	var el := _el(pj, c, sag)
	var o: Vector3 = el.call()
	var dr: Vector3 = pj.aim_at(c, tt, o)
	const OM := 0.9
	var S := {"bas": o, "bit": -1.0, "el": 0.0}
	var pr = pj.shot(c, o, dr, 44.0, Node3D.new(), pj.inf(c, "suiryu_hosha", 0.9, {"knock": 5.0, "kind": "heavy", "element": "suiton", "bleed": 2.0}), tt, false, OM, func(p: Vector3, _h):
		S["bit"] = S["el"]
		S["bas"] = p
		_kopuk(pj, p, dr, sag))
	pr.radius = 0.5
	var kp := [pr]
	var HAT := func(e: float, w: float) -> Array:                                          # sabit, dümdüz basınç çizgisi
		S["el"] = e
		var x = VFX.canli(kp)
		if x != null:
			S["bas"] = x.global_position
		elif S["bit"] < 0.0:
			S["bit"] = e
		var a: Vector3 = el.call() + dr * 0.10
		var b: Vector3 = S["bas"]
		var bs := smoothstep(0.10, 0.34, e - float(S["bit"])) if S["bit"] >= 0.0 else 0.0           # basınç düşer: hat ağızdan kopup iner
		a = a.lerp(b, bs)
		if a.distance_to(b) < 0.12:
			return []
		var P := []
		for i in 14:
			var u := i / 13.0
			P.append(a.lerp(b, u) + UP * (w - 0.30 * bs * sin(u * PI)))
		return P
	KB.teller(pj, OM + 0.4, 1, func(_k: int, e: float) -> Array: return HAT.call(e, 0.0), func(_k: int, s: float) -> float: return 0.042 + 0.018 * s, KB.tel_m([Color("1C6FAE"), Color("6CC4EC"), Color("FFFFFF")], 1.0), Callable(), 1.0, 8)
	KB.teller(pj, OM + 0.4, 1, func(_k: int, e: float) -> Array: return HAT.call(e, -0.040), func(_k: int, s: float) -> float: return 0.036 + 0.014 * s, KB.tel_m([Color("072544"), Color("0F4272"), Color("1F6BA4")]), Callable(), 1.0, 7)      # koyu alt kenar
	KB.teller(pj, OM + 0.4, 2, func(k: int, e: float) -> Array:                                 # gövdeye dolanan ince akış telleri: basınç ileri akar
		var P: Array = HAT.call(e, 0.0)
		if P.is_empty():
			return []
		var L := (P[0] as Vector3).distance_to(P[13])
		var x := dr.cross(UP).normalized()
		var Q := []
		for i in 40:
			var u := i / 39.0
			var q := (P[0] as Vector3).lerp(P[13], u) + UP * ((P[int(u * 13.0)] as Vector3).y - (P[0] as Vector3).lerp(P[13], int(u * 13.0) / 13.0).y)
			var a := u * L * 2.6 - e * 46.0 + k * PI
			Q.append(q + (x * cos(a) + UP * sin(a)) * (0.055 + 0.030 * u))
		return Q, func(_k: int, s: float) -> float: return 0.016 + 0.012 * sin(s * 40.0), KB.tel_m([Color("7CCBEF"), Color("E4F8FF"), Color("FFFFFF")], 1.0), Callable(), 1.0, 5)
	var N0 := randf() * 9.0
	KB._damlalar(pj, SUYU, 26, OM, func(i: int, e: float) -> Array:                              # hat boyunca kopan serpinti
		if S["bit"] >= 0.0 and e > float(S["bit"]) + 0.12:
			return SU._gizli()
		var z := fposmod(e * 4.0 + i * 0.618 + N0, 1.0)
		var u := fposmod(i * 0.377 + floorf(e * 4.0 + i * 0.618 + N0) * 0.29, 1.0)
		var a: Vector3 = el.call()
		var f := i * 2.4
		var yn := (dr.cross(UP).normalized() * cos(f) + UP * sin(f)) * 0.55 + dr * 1.3
		var r := 0.026 * (1.0 - z)
		return [Transform3D(KB._yb(yn, UP) * Basis.from_scale(Vector3(r, r * 2.6, r)), a.lerp(S["bas"], u) + yn * z * 0.5 + Vector3.DOWN * 0.35 * z * z), 0.8, 1.0])


static func _kopuk(pj, p: Vector3, d: Vector3, sag: bool) -> void:   # kesim yönüne dik köpük levhası, sonra düşen damlalar
	var x := d.cross(UP).normalized()
	var y := x.cross(d).normalized()
	var f := 0.6 if sag else 2.1
	KB.teller(pj, 0.42, 13, func(k: int, el: float) -> Array:
		var u := el / 0.42
		var e := 1.0 - pow(1.0 - u, 3.0)
		var a := TAU * k / 13.0 + f + 0.2 * sin(k * 2.7)
		var L := (0.75 + 0.55 * absf(sin(k * 1.9 + f))) * e
		var yn := x * cos(a) + y * sin(a)
		var P := []
		for i in 8:
			var s := lerpf(0.75 * u, 1.0, i / 7.0)
			P.append(p - d * 0.12 + yn * L * s - d * 0.16 * sin(s * 2.6) * e + Vector3.DOWN * 0.55 * u * u * s)
		return P, func(k: int, s: float) -> float: return (0.075 + 0.045 * sin(k * 2.0)) * (0.35 + 0.65 * sin(clampf(s * 1.15, 0.0, 1.0) * PI * 0.62)) * (1.0 - smoothstep(0.93, 1.0, s) * 0.7), KB.tel_m([Color("3AA0D8"), Color("C2EEFB"), Color("FFFFFF")], 1.0), func(el: float) -> float: return 1.0 - smoothstep(0.24, 0.42, el), 0.35, 7)
	var T := []
	for i in 14:
		var a := randf() * TAU
		T.append([(x * cos(a) + y * sin(a)) * randf_range(1.0, 3.6) - d * randf_range(0.2, 1.6), randf_range(0.03, 0.07), randf_range(0.0, 0.14)])
	var yr: float = pj.gp(p).y + 0.03
	KB._damlalar(pj, SUYU, 14, 0.85, func(i: int, el: float) -> Array:
		var z: float = el - float(T[i][2])
		if z < 0.0:
			return SU._gizli()
		var v: Vector3 = T[i][0]
		var q := p + v * z + Vector3.DOWN * 5.5 * z * z
		var r: float = float(T[i][1]) * (1.0 - smoothstep(0.55, 0.7, z))
		if q.y < yr:
			return [Transform3D(Basis.from_scale(Vector3(r * 2.0, r * 0.15, r * 2.0)), Vector3(q.x, yr, q.z)), 0.7, 1.0]
		return [Transform3D(KB._yb(v + Vector3.DOWN * 11.0 * z, x) * Basis.from_scale(Vector3(r, r * 1.9, r)), q), 0.7, 1.0])
	Sfx.play("water", p, 1.6, 0.5)


# ---------------------------------------------------------------- insan biçimli kukla: ipe asılı sarkar, duruşuna kilitlenir, biterken dizine çöker
const SARK_R := {"RightUpperArm": Vector3(-0.30, -0.92, 0.25), "RightLowerArm": Vector3(0.05, -0.95, 0.30)}
const SARK_L := {"LeftUpperArm": Vector3(0.30, -0.92, 0.25), "LeftLowerArm": Vector3(-0.05, -0.95, 0.30)}


static func _insan(pj, c: Node3D, at: Vector3, nm: String, dur: float, pow_k: float, el0: int) -> EdoWarrior:
	var w := EdoWarrior.new()
	w.kendi = true
	w.team = c.team
	w.owner_f = c
	var lk = EdoWarrior.edo_look(nm.length())
	lk.merge({"skin": Color(0.72, 0.58, 0.42), "eye": Color(0.1, 0.08, 0.06), "top": Color(0.16, 0.14, 0.15), "band_style": ""}, true)
	w.look = lk
	w.life = dur
	w.power = (Stats.jutsu_mult(Game.profile) if c is Player else 1.0) * pow_k
	pj.get_tree().current_scene.add_child(w)
	w.global_position = pj.gp(at)
	w.facing = atan2(-c.face_dir().x, -c.face_dir().z)
	J.poz(pj, w, 0.95, 0.5, [J.K(0.0, 0.85, 10, 62, SARK_R, SARK_L, LG.LOW), J.K(0.30, 0.50, -6, 46, SARK_R, SARK_L, LG.LOW), J.K(0.44, 0.10, 0, -12, SARK_R, SARK_L, LG.FIGHT), J.K(0.52, 0.22, 0, 4, J.G_R, J.G_L, LG.FIGHT), J.K(0.95, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kw := [w]
	if w.model:                                                                  # ağırlıkla sarkar, ip gerilince doğrulur
		var m: Node3D = w.model
		var s0: Vector3 = m.scale
		var y0: float = m.position.y
		var tw := m.create_tween()
		tw.tween_method(func(u: float):
			if VFX.canli(kw) != null:
				m.scale = s0 * lerpf(0.55, 1.0, minf(1.0, u * 2.4))
				m.position.y = y0 + 0.75 * sin(minf(u * 1.25, 1.0) * PI) * (1.0 - 0.4 * u), 0.0, 1.0, 0.44)
		tw.tween_callback(func():
			if VFX.canli(kw) != null:
				m.scale = s0
				m.position.y = y0
				LazyFx.g("KapiV2")._alcak_toz(pj, w.global_position, 4, 0.5, 0.45)
				KL.ses(w.global_position, 1.3, 0.6))
	for q in [["LeftLowerArm", 0.72], ["RightLowerArm", 0.72], ["LeftLowerLeg", 0.85], ["RightLowerLeg", 0.85], ["LeftHand", 0.60], ["RightHand", 0.60]]:      # eklem halkaları
		var ba = pj.bone_attach(w, q[0])
		if ba:
			var h := _p("halka")
			ba.add_child(h)
			h.rotation.x = PI * 0.5
			h.scale = Vector3.ONE * float(q[1])
	var V := func() -> bool:
		var x = VFX.canli(kw)
		return x != null and not x.dead and x.crumbled <= 0.0
	var L := [["Head", 0.95], ["RightHand", 0.6], ["LeftHand", 0.6], ["UpperChest", 0.72], ["RightLowerLeg", 0.28]]
	for i in L.size():
		KL.tel(pj, KL.parmak(c, (el0 + i) % 10), _kem(w, L[i][0], L[i][1]), dur, {"sark": 0.05, "ger": func(e: float) -> float: return smoothstep(0.28, 0.44, e) * (1.0 - smoothstep(0.6, 0.9, e)), "var": V, "en": 0.015})
	w.olay = func() -> void:                                                          # ağırlık dizlere biner, ipler yukarı sıyrılır
		var x = VFX.canli(kw)
		if x == null:
			return
		J.poz(pj, x, 1.2, 1.0, [J.K(0.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.25, 0.75, 6, 48, SARK_R, SARK_L, LG.LOW), J.K(0.5, 1.0, 12, 74, SARK_R, SARK_L, LG.LOW), J.K(1.2, 1.0, 12, 78, SARK_R, SARK_L, LG.LOW)])
		for i in 5:
			var a: Vector3 = I.kemik(x, L[i][0], L[i][1])
			I.serit(pj, 0.7, 0.016, KL.IPLIK, func(u: float) -> Array:
				var y := 2.6 * pow(clampf(u * 1.3 - i * 0.05, 0.0, 1.0), 1.7)
				var P := []
				for j in 8:
					var s := j / 7.0
					P.append(a + UP * (y + 1.4 * s * (1.0 - 0.5 * u)) + Vector3(0.06 * sin(s * 7.0 + u * 9.0 + i), 0, 0.06 * cos(s * 6.0 + i)))
				return P, {"sa": func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.55, 1.0, u)})
	Combat.popup_text(w.global_position + UP * 2.8, nm, Color(0.85, 0.72, 0.55))
	return w


# ================================================================== 143 Sandaime Kazekage
static func _kum_bicim(i: int, n: int, bc: int, el: float, hd: Vector3) -> Array:   # [yer (merkeze göre), büyüklük]
	var u := i / float(n)
	var h1 := fposmod(i * 0.618, 1.0) - 0.5
	var h2 := fposmod(i * 0.377, 1.0) - 0.5
	match bc:
		0:                                                                    # eğik yörünge: kalın-ince akan kuşak
			var a := u * TAU + el * 2.6
			var r := 1.0 + 0.13 * sin(a * 3.0 - el * 2.0) + h1 * 0.16
			return [Basis(Vector3(0.35, 0, 1).normalized(), 0.42) * Vector3(cos(a) * r, h2 * (0.10 + 0.22 * (0.5 + 0.5 * sin(a * 2.0 + el))), sin(a) * r), 1.0]
		1:                                                                    # üç kama
			var k := i % 3
			var a := TAU * k / 3.0 + el * 1.8
			var s := fposmod(i * 0.618, 1.0)
			var y := Vector3(cos(a), 0.25 * sin(a * 2.0), sin(a))
			var t := y.cross(UP).normalized()
			return [y * 1.05 + (t * (s * 1.3 - 0.65) + UP * h2 * 0.42 * (1.0 - s) + y * h1 * 0.22 * (1.0 - s)), 1.1]
		_:                                                                    # hedefe dönük mızrak
			var s := fposmod(i * 0.618, 1.0)
			var t := hd.cross(UP).normalized()
			var a := i * 2.4 + s * 9.0 - el * 7.0
			var r := 0.24 * (1.0 - s) + 0.03
			return [hd * (0.5 + 1.6 * s) + (t * cos(a) + UP * sin(a)) * r + UP * 0.25, 1.15]


static func kugutsu_sandaime(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var d: Vector3 = pj.fwd(c, t)
	SV.yonet(pj, c, 1.6)
	_parsomen(pj, pj.gp(c.global_position + d * 2.2) + UP * 0.05, d.cross(UP).normalized(), 1.3)
	pj.after(0.4, func():
		if not pj.live(c):
			return
		var w := _insan(pj, c, c.global_position + d * 2.2, "Üçüncü Kazekage", 25.0, 1.8, 0)
		SV.emir(pj, c, 0.30)
		var kw := [w]
		const N := 96
		var S := {"son": 0.0, "k": 1.0, "ay": Vector3.ZERO, "o": w.global_position}
		var kum := I.suru(pj, I.kiymik_mesh(), KUM, N, 25.0, func(i: int, u: float) -> Array:
			var el := u * 25.0
			var x = VFX.canli(kw)
			if x == null or x.dead or x.crumbled > 0.0:
				return SU._gizli()
			if i == 0:
				var h = x.tgt
				var yk: bool = is_instance_valid(h) and h is Node3D and not h.is_dead() and h.global_position.distance_to(x.global_position) < 5.0
				S["k"] = clampf(float(S["k"]) + (el - float(S["son"])) * (2.4 if yk else -1.6), 0.0, 1.0)          # hamlede biçim değişir, bitince yörüngeye toplanır
				S["son"] = el
			var gc := smoothstep(0.0, 1.0, clampf(float(S["k"]) * 1.6 - 0.6 * fposmod(i * 0.23, 1.0), 0.0, 1.0))
			var a: Array = _kum_bicim(i, N, 0, el, x.face_dir())
			var b: Array = _kum_bicim(i, N, 1 + int(el / 3.0) % 2, el, x.face_dir())
			var p := (a[0] as Vector3).lerp(b[0], gc)
			var ac := smoothstep(0.35 + 0.4 * fposmod(i * 0.377, 1.0), 0.9 + 0.4 * fposmod(i * 0.377, 1.0), el)
			var r: float = (0.11 + 0.09 * fposmod(i * 0.71, 1.0)) * lerpf(a[1], b[1], gc) * smoothstep(0.0, 0.3, ac) * (1.0 - smoothstep(24.2, 25.0, el))
			var don := Basis(Vector3(sin(i * 1.3), cos(i * 2.1), 0.4).normalized(), el * 3.0 + i)
			return [Transform3D(don * Basis.from_scale(Vector3(r * 3.4, r * 1.3, r * 3.4)), x.global_position + UP * (1.05 * ac + 0.05) + p * lerpf(0.25, 1.0, ac)), 0.35 + 0.5 * fposmod(i * 0.31, 1.0), 1.0])
		kum.extra_cull_margin = 80.0)
	Sfx.play("th_paper", c.global_position, 0.9)


static func _parsomen(pj, p: Vector3, en: Vector3, dur: float) -> void:   # yere serilen tomar (mürekkep çizimi olmadan, tek mühür çizgisi)
	LazyFx.g("MurekkepV2")._tomar(pj, p, en, Vector2(1.9, 0.8), 1, 1, dur)


# ================================================================== 144 Jikki Uematsu
static func jikki_uematsu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.5)
	var tt = pj.tg(c, t, 26.0)
	var at: Vector3 = pj.gp(tt.global_position if pj.live(tt) else c.global_position + pj.fwd(c, tt) * 10.0)
	SV.yonet(pj, c, 1.9)
	var S := {"hit": Vector3(at.x, at.y + 0.2, at.z)}
	var D := []
	var bas0: Vector3 = c.global_position + UP * 0.5
	for k in 10:
		var kk := k
		var a := TAU * k / 10.0
		var u = KL.kur(k % 2, 0.98)
		I.koy(pj, u, bas0)
		KL.dur(u, KL.KATLI)
		KL.par(u, "kumas", 1.0)
		var yn := Vector3(cos(a), 0, sin(a))
		var tp: Vector3 = at + yn * 5.5 + UP * (5.2 + 0.8 * sin(a * 2.0))
		var bl := KL.parca("uzunbicak")
		var on = KL.p(u, "onR0")
		if on != null:
			on.add_child(bl)
			bl.position = Vector3(0, -0.22, 0)
			bl.rotation.x = PI * 0.96
		D.append(u)
		pj.after(0.18 + k * 0.022, func():
			if is_instance_valid(u):
				KL.poz(u, {"bas": Vector3(-14, 0, 0), "govde": Vector3(20, 0, 0), "ustR0": Vector3(150, 0, 30), "onR0": Vector3(30, 0, 0), "ustL0": Vector3(40, 0, -64), "onL0": Vector3(40, 0, 0), "ustR1": Vector3(-10, 0, 50), "ustL1": Vector3(-10, 0, -50),
					"butR": Vector3(40, 0, 10), "baldirR": Vector3(-70, 0, 0), "butL": Vector3(-14, 0, -8), "baldirL": Vector3(-40, 0, 0)}, 0.18, 0.05)
				bl.create_tween().tween_property(bl, "rotation:x", 0.1, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT))
		_yap(u, 1.95, func(el: float) -> void:
			var z := clampf((el - k * 0.022) / 0.48, 0.0, 1.0)
			var e := 1.0 - pow(1.0 - z, 3.0)
			var g: Vector3 = (S["hit"] as Vector3) + yn * (0.95 + 0.25 * (k % 2))
			var dl := clampf((el - 0.95 - k * 0.012) / 0.18, 0.0, 1.0)
			dl *= dl
			var p := bas0.lerp(tp, e) + UP * (1.6 * sin(z * PI) + 0.07 * sin(el * 5.0 + k * 1.7) * z * (1.0 - dl))
			p = p.lerp(g, dl)
			var ck := smoothstep(1.52, 1.90, el)
			p += UP * 3.4 * ck * ck                                                          # vuruştan sonra ip yukarı çeker
			u.global_position = p
			var bk := ((S["hit"] as Vector3) - p) * Vector3(1, 0, 1)
			if bk.length() > 0.05:
				u.global_basis = SV._bak(bk.normalized()) * Basis(Vector3.RIGHT, -0.85 * sin(dl * PI * 0.5) * (1.0 - smoothstep(1.13, 1.22, el)) - 0.20 * e * (1.0 - dl))
			KL.par(u, "solma", smoothstep(1.62, 1.92, el)))
		# on ip ayrı açıdan: parmaktan başa ve bileğe
		SV.teller(pj, c, [[kk, u, ["bas", "govde", "ustR0", "ustL0"][k % 4]]], 1.75, [0.5, 0.93])
	SV.emir(pj, c, 0.42)
	SV.emir(pj, c, 0.88)
	Sfx.play("clink", c.global_position, 0.7, 0.9)
	pj.after(0.95, func():
		if pj.live(tt):
			var p: Vector3 = pj.gp(tt.global_position)
			S["hit"] = Vector3(p.x, p.y + 0.2, p.z)
		var hit_at: Vector3 = S["hit"]                                                      # bu andan sonra nokta yerinde kalır
		for u in D:
			if is_instance_valid(u):
				KL.poz(u, {"ustR0": Vector3(58, 0, -20), "onR0": Vector3(6, 0, 0), "ustL0": Vector3(70, 0, 14), "onL0": Vector3(20, 0, 0), "govde": Vector3(-34, 0, 0), "bas": Vector3(16, 0, 0), "butR": Vector3(-24, 0, 6), "baldirR": Vector3(-30, 0, 0), "butL": Vector3(-34, 0, -6)}, 0.09, 0.02, 0.10)
		pj.after(0.3, func():
			for k in 10:                                                                 # on kesik tek noktada
				var a := TAU * k / 10.0 + 0.2
				var yn := Vector3(cos(a), 0.0, sin(a))
				var ug := UP * (0.75 + 0.35 * (k % 3))
				if k % 2 == 0:
					LazyFx.g("IntonV2").ciz(pj, hit_at + yn * 1.25 + ug + UP * 0.35, hit_at - yn * 0.7 + ug - UP * 0.25, 0.17, 0.07, CEL)
			KL.kiymik(pj, hit_at + UP * 0.9, 14, 5.5, 0.08)
			LazyFx.g("KapiV2")._alcak_toz(pj, hit_at, 8, 1.6, 0.7)
			J.catlak(pj, pj.gp(hit_at), 1.7, 2.5, 0.0)
			if pj.live(c):
				pj.hit(c, hit_at + UP * 0.9, 1.9, pj.inf(c, "jikki_uematsu", 1.35, {"knock": 9.0, "kind": "heavy", "stun": 0.5, "melee": false}))
			pj.shake(0.6)
			Sfx.play("hit_heavy_weapon", hit_at, 0.8, 0.9)))


# ================================================================== 145 Senju Sōbu
static func senju_sobu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 1.4)
	var d: Vector3 = pj.fwd(c, t)
	var sg := d.cross(UP).normalized()
	SV.yonet(pj, c, 2.2)
	var pup = KL.kur(0, 1.05)
	I.koy(pj, pup, pj.gp(c.global_position + d * 2.2) + UP * 0.10)
	pup.global_basis = SV._bak(d)
	KL.belir(pj, pup, 0.18)
	SV.teller(pj, c, [[0, pup, "bas"], [1, pup, "ustR0"], [2, pup, "elR0"], [6, pup, "ustL0"], [7, pup, "elL0"]], 2.3, [0.2, 0.4, 1.0])
	SV.emir(pj, c, 0.34)
	pj.after(0.2, func(): KL.poz(pup, {"govde": Vector3(-10, 26, 0), "ustL0": Vector3(86, 0, -60), "onL0": Vector3(10, 0, 0), "ustR0": Vector3(-30, 0, 24), "bas": Vector3(0, -18, 0)}, 0.12, 0.02))
	var om := KL.nokta(pup, "ustL0", Vector3.ZERO)
	_ahsap(pj, "yelpaze", 6, 2.2, func(i: int, el: float):                                  # omuz plakası küçük yelpazeye ayrılır
		var ac := smoothstep(0.12, 0.30, el) * (1.0 - smoothstep(1.95, 2.15, el))
		if ac < 0.02:
			return null
		var a := (i - 2.5) * 0.42 * ac
		var y := (UP * cos(a) + d * sin(a)).normalized()
		return Transform3D(Basis(y.cross(-sg), y, -sg).orthonormalized() * Basis.from_scale(Vector3.ONE * (0.6 + 0.65 * ac)), (om.call() as Vector3) - sg * 0.07 + y * 0.05))
	var hd := func() -> Vector3:
		return tt.global_position + UP * I.boy(tt) * 0.58 if tt != null and is_instance_valid(tt) and pj.live(tt) else c.global_position + d * 13.0 + UP * 1.1
	var S := {"g": hd.call(), "el": -1.0, "Q": {}}
	const KOL := 5
	const NA := 6      # kök zinciri
	const NB := 5      # her çatal
	var nok := func(k: int, s: float, el: float) -> Vector3:                                # büyük kol: omuzdan yelpaze gibi açılıp hedefe
		var o: Vector3 = om.call()
		var g: Vector3 = S["g"]
		var L := maxf(1.0, o.distance_to(g))
		var y := (g - o) / L
		var ys := y.cross(UP).normalized()
		var a := (k - 2) * 0.62
		var bom := sin(clampf(s, 0.0, 1.0) * PI)
		var ge := smoothstep(0.75, 0.95, el) * (1.0 - smoothstep(1.4, 1.6, el))                     # kavrayınca dış kollar gerilir
		var ac := (0.9 + L * 0.13) * (1.0 - 0.55 * ge * (0.4 + 0.3 * absf(k - 2.0)))
		return o + y * L * s + (ys * sin(a) + UP * cos(a) * 0.75) * bom * ac + (ys * sin(el * 9.0 + k * 2.0 + s * 5.0) + UP * cos(el * 8.0 + k + s * 6.0)) * 0.07 * bom
	var cat := func(k: int, w: int, s: float, el: float) -> Vector3:                           # çatal: %52'den sonra ikiye ayrılan ince dirsek zinciri
		var b: Vector3 = nok.call(k, s, el)
		var g: Vector3 = S["g"]
		var y := (g - (om.call() as Vector3)).normalized()
		var ys := y.cross(UP).normalized()
		var u := clampf((s - 0.52) / 0.48, 0.0, 1.0)
		var a := TAU * (k * 2 + w) / 10.0
		return b + (ys * cos(a) + UP * sin(a)) * (0.75 * sin(u * PI) + 0.26 * u * u) * (1.0 if w == 0 else 1.15)
	var uz := func(el: float, ince: bool) -> float:
		S["g"] = hd.call() if el < 0.95 else S["g"]
		var L: float = (om.call() as Vector3).distance_to(S["g"])
		var ck := clampf((el - 0.36) / clampf(L / 30.0, 0.22, 0.6), 0.0, 1.0)
		ck = 1.0 - pow(1.0 - ck, 1.8)
		var gr := smoothstep(1.50, 1.80, el) if ince else smoothstep(1.74, 2.10, el)            # ince eller yuvaya önce girer
		return ck * (1.0 - gr) if ince else ck * (1.0 - gr)
	var BAG := func(a: Vector3, b: Vector3, r: float):
		var v := b - a
		return Transform3D(KB._yb(v, UP if absf(v.normalized().y) < 0.9 else Vector3.RIGHT) * Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3(r, r, v.length() * 1.04)), a)
	_ahsap(pj, "zkol", KOL * NA, 2.2, func(i: int, el: float):
		var k := i / NA
		var j := i % NA
		var u: float = uz.call(el, false)
		var sa := 0.52 * j / NA
		var sb := 0.52 * (j + 1) / NA
		if u * 1.0 < sa + 0.01:
			return null
		return BAG.call(nok.call(k, sa, el), nok.call(k, minf(sb, u), el), lerpf(0.95, 0.70, j / float(NA))))
	_ahsap(pj, "zkol", KOL * 2 * NB, 2.2, func(i: int, el: float):
		var k := i / (2 * NB)
		var w := (i / NB) % 2
		var j := i % NB
		var u: float = uz.call(el, true)
		var sa := 0.52 + 0.48 * j / NB
		var sb := 0.52 + 0.48 * (j + 1) / NB
		if u < sa + 0.01:
			return null
		return BAG.call(cat.call(k, w, sa, el), cat.call(k, w, minf(sb, u), el), lerpf(0.52, 0.36, j / float(NB))))
	_ahsap(pj, "zel", KOL * 2, 2.2, func(i: int, el: float):                                   # uç eller hedefe kapanır
		var u: float = uz.call(el, true)
		if u < 0.54:
			return null
		var p: Vector3 = cat.call(i / 2, i % 2, u, el)
		var q: Vector3 = cat.call(i / 2, i % 2, u - 0.03, el)
		var v := (p - q).normalized()
		if u > 0.97:
			v = (v + ((S["g"] as Vector3) - p).normalized() * 1.5).normalized()
		var r := 0.52 + 0.10 * sin(el * 16.0 + i) * (1.0 - smoothstep(0.8, 0.9, el))
		return Transform3D(KB._yb(v, UP if absf(v.y) < 0.9 else Vector3.RIGHT) * Basis(Vector3.RIGHT, -PI * 0.5) * Basis(Vector3.BACK, i * 1.1) * Basis.from_scale(Vector3.ONE * r), p))
	pj.after(0.4, func():
		for k in 28:
			pj.after(k * 0.02, func():
				if not pj.live(c):
					return
				var from: Vector3 = (pup.global_position if is_instance_valid(pup) else c.global_position + d * 2.2) + UP * 1.3
				var dir : Vector3 = (pj.aim_at(c, tt, from) + Vector3(randf_range(-0.5, 0.5), randf_range(-0.2, 0.5), randf_range(-0.5, 0.5))).normalized()
				var n := Node3D.new()
				var e := _p("zel")                                                          # fırlayan küçük eller: ileri uzanan bilek
				e.rotation.y = PI
				e.scale = Vector3.ONE * 0.34
				n.add_child(e)
				var b := _p("zkol")
				b.position.z = 0.42
				b.rotation.y = PI
				b.scale = Vector3(0.30, 0.30, 0.42)
				n.add_child(b)
				pj.shot(c, from, dir, 28.0, n, pj.inf(c, "senju_sobu", 0.12, {"knock": 2.0, "kind": "light"}), tt if k % 3 == 0 else null, false, 0.7, func(p: Vector3, h):
					if h != null and is_instance_valid(h) and h is Node3D and h.has_method("apply_status"):
						pj.st(h, "bind", 1.5)
					KL.kiymik(pj, p, 2, 2.4, 0.05))))
	var kp := [pup]
	pj.after(2.2, func(): KL.git(pj, VFX.canli(kp)))
	KL.ses(c.global_position, 0.8)


# ================================================================== 146 Hitokugutsu
static func hitokugutsu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, t)
	var bodies: Array = Game.profile.get("kugutsu_bodies", []) if c is Player else ["İnsan Kuklası"]
	if bodies.is_empty():
		Hud.msg("Hitokugutsu: henüz kuklaya çevrilmiş bir beden yok — güçlü, isimli bir rakibi yen.", Color(0.85, 0.65, 0.5))
		return
	var use = bodies.slice(maxi(0, bodies.size() - 2))
	var side := d.cross(UP).normalized()
	SV.yonet(pj, c, 1.6)
	for k in use.size():
		var at: Vector3 = c.global_position + d * 2.0 + side * (k * 2.4 - 1.2 * (use.size() - 1))
		var el := KL.parmak(c, 1 + 5 * k)
		for q in 4:                                                                # önce boşlukta asılı ip kümesi
			I.serit(pj, 0.42 + 0.2 * k, 0.016, KL.IPLIK, func(u: float) -> Array:
				var a: Vector3 = el.call()
				var uc := at + UP * (2.1 - 0.35 * q) + side * (q - 1.5) * 0.24
				var on := smoothstep(0.0, 0.5, u)
				var P := []
				for i in 11:
					var s := i / 10.0 * on
					P.append(a.lerp(uc, s) + UP * (0.55 * sin(s * PI) - 0.35 * s * s) + side * 0.05 * sin(s * 9.0 + u * 8.0 + q))
				return P, {"incel": 0.15})
		pj.after(0.3 + k * 0.2, func():
			if pj.live(c):
				_insan(pj, c, at, "İnsan Kuklası: " + String(use[k]), 30.0, 2.0, 5 * k)
				SV.emir(pj, c, 0.30))
	Sfx.play("th_puppet", c.global_position, 0.8)


# ================================================================== 147 Hyakki no Sōen
static func akahigi_hyakki_no_soen(pj, c: Node3D, _t: Node3D) -> void:
	var d: Vector3 = (c.face_dir() * Vector3(1, 0, 1)).normalized()
	var sg := d.cross(UP).normalized()
	var o: Vector3 = c.global_position
	var A := {"RightUpperArm": Vector3(-0.92, 0.15, 0.10), "RightLowerArm": Vector3(-0.60, 0.50, 0.62)}
	var B := {"LeftUpperArm": Vector3(0.92, 0.15, 0.10), "LeftLowerArm": Vector3(0.60, 0.50, 0.62)}
	J.poz(pj, c, 1.3, 0.45, [J.K(0.0, 0.40, 0, 30, SARK_R, SARK_L, LG.LOW), J.K(0.22, 0.46, 0, 34, SARK_R, SARK_L, LG.LOW), J.K(0.45, 0.16, 0, -16, A, B, LG.FIGHT), J.K(0.95, 0.16, 0, -12, A, B, LG.FIGHT), J.K(1.3, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	# sırttan çıkan ip demetleri geniş yaya bölünür
	var sr := _kem(c, "UpperChest", 0.72)
	var SR := [[5.2, 14, 1.0], [7.4, 18, 0.98], [9.8, 21, 0.96], [12.4, 24, 0.94], [15.2, 17, 0.92]]      # arka sıralar: yarıçap, sayı, boy = 94 kukla
	const T := 7.4
	var YER := func(q: int, i: int, el: float) -> Array:                                       # [konum, belirme, sönme, eğim]
		var r: Array = SR[q]
		var a := lerpf(-1.32, 1.32, (i + 0.5) / float(r[1])) + 0.05 * sin(i * 2.7 + q)
		var yn := (-d * cos(a) + sg * sin(a)).normalized()
		var ge := 0.35 + 0.16 * q + 0.05 * absf(a)
		var bl := smoothstep(ge, ge + 0.32, el)
		var il := smoothstep(1.3 + 0.22 * q, 2.7 + 0.22 * q, el) * (3.6 + 0.35 * q)                       # dalga hâlinde ilerler
		var dg := 0.55 * sin(el * 2.6 - q * 1.1) * smoothstep(2.4, 3.0, el)
		var cz := smoothstep(4.6 + 0.24 * (4 - q), 5.5 + 0.24 * (4 - q), el)                              # en arka sıra önce çekilir
		var p := o + yn * float(r[0]) + d * (il + dg) * (1.0 - cz)
		var yk := 0.30 + 0.16 * q + 0.10 * sin(el * 4.0 + i * 1.9 + q) * bl
		return [p + UP * yk, bl, cz, 0.16 * sin(el * 3.1 + i * 2.3) + 0.22 * smoothstep(1.3, 1.8, el) * (1.0 - cz)]
	var G := {}
	for q in 5:
		for i in int(SR[q][1]):
			G[Vector2i(q, i)] = pj.gp(YER.call(q, i, 1.0)[0]).y - o.y
	for tur in 2:
		var L := []
		for q in 5:
			for i in int(SR[q][1]):
				if (i + q) % 2 == tur:
					L.append(Vector2i(q, i))
		_ahsap(pj, "uzak%d" % tur, L.size(), T, func(j: int, el: float):
			var g: Vector2i = L[j]
			var R: Array = YER.call(g.x, g.y, el)
			var bl: float = R[1]
			var cz: float = R[2]
			if bl < 0.02 or cz > 0.98:
				return null
			var kt := smoothstep(0.55, 1.0, cz)
			var s: float = float(SR[g.x][2]) * lerpf(0.5, 1.0, bl)
			var p: Vector3 = R[0]
			p.y += float(G[g])
			return Transform3D(SV._bak(d) * Basis(UP, 0.35 * sin(g.y * 1.9)) * Basis(Vector3.RIGHT, -float(R[3]) - 0.9 * kt) * Basis.from_scale(Vector3(s, s * maxf(0.04, bl) * (1.0 - 0.92 * kt), s)), p + UP * 1.2 * sin(bl * PI) * 0.5))
	for q in 5:
		for i in range(0, int(SR[q][1]), 2 if q < 2 else 4):                                      # görünür ipler sırayla söner
			I.serit(pj, T - 0.5, 0.014 if q < 2 else 0.020, KL.IPLIK, func(u: float) -> Array:
				var el := u * (T - 0.5)
				var R: Array = YER.call(q, i, el)
				var on := smoothstep(0.10 + 0.07 * q, 0.42 + 0.10 * q, el)
				if float(R[2]) > 0.9 or on < 0.03 or (sr.call() as Vector3).distance_to(o) > 30.0:
					return []
				var a: Vector3 = sr.call()
				var b: Vector3 = (R[0] as Vector3) + UP * (1.6 + float(G[Vector2i(q, i)]))
				var P := []
				for j in 9:
					var s := j / 8.0 * on
					P.append(a.lerp(b, s) + UP * (0.9 + 0.12 * q) * sin(s * PI))
				return P, {"incel": 0.1, "sa": func(u: float, _s: float) -> float: return 0.62 - 0.08 * q - 0.6 * smoothstep(4.4 + 0.24 * (4 - q), 5.3 + 0.24 * (4 - q), u * (T - 0.5))})
	var list = ClanConstruct.spawn(c, "puppet", 6, Jutsu._jd("akahigi_hyakki_no_soen"))
	if list is Array:                                                                 # ön sıra: tek tek eklemli savaşçılar
		for u in list:
			u.global_position += Vector3(randf_range(-3, 3), 0, randf_range(-3, 3))
			u.dmg *= 0.3   # denge: 6 kukla aynı rütbenin ~10 katı vuruyordu (ölçüldü) -> ~3 kat
			KL.par(u.kukla, "kumas", 1.0)
	Hud.msg("Yüz Kukla Gösterisi!", Color(0.9, 0.45, 0.45))
	for i in 5:
		pj.after(0.35 + 0.16 * i, func(): KL.ses(o - d * (4.0 + 2.0 * i), 0.8 + 0.08 * i, 0.5))
	Sfx.play("clink", c.global_position, 0.5)


# ================================================================== 148 Chichi to Haha
static func kugutsu_chichi_to_haha(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	SV.yonet(pj, c, 1.6)
	var fd: Vector3 = c.face_dir()
	_parsomen(pj, pj.gp(c.global_position + fd * 1.5) + UP * 0.05, fd.cross(UP).normalized(), 0.9)
	var list = ClanConstruct.spawn(c, "puppet", 2, Jutsu._jd("kugutsu_chichi_to_haha"))
	KL.ses(c.global_position, 0.9)
	var at: Vector3 = tt.global_position if tt else c.global_position + fd * 8.0
	if list is Array and list.size() == 2:
		var o: Vector3 = pj.gp(c.global_position + fd * 1.8)
		var d := (at - o) * Vector3(1, 0, 1)
		var uz := maxf(d.length(), 2.0)
		d = d.normalized() if d.length() > 0.05 else fd
		var sg := d.cross(UP).normalized()
		var ku := [list[0]]
		var kv := [list[1]]
		var kt := [tt]
		const T := 1.46
		var G := [0.55, 1.15, 1.55]                                                        # üç geçiş, üç yükseklik
		list[0].set_physics_process(false)                                                    # el ele gösteri boyunca yürütülür, sonra kendi başlarına dövüşürler
		list[1].set_physics_process(false)
		var S := {"at": at}
		var sur := Node3D.new()
		pj.scene_add(sur, o)
		_yap(sur, T, func(el: float) -> void:
			var h = VFX.canli(kt) if tt else null
			if h != null and pj.live(h):
				S["at"] = h.global_position
			var ac := smoothstep(0.24, 0.42, el)
			var g2 := sin((el - 0.45) / 0.32 * PI)
			var y := lerpf(0.0, 1.0, smoothstep(0.30, 0.45, el))
			var m: Vector3 = o.lerp((S["at"] as Vector3) + d * 1.9 * g2, y)
			for w in 2:
				var x = VFX.canli(ku if w == 0 else kv)
				if x == null or not is_instance_valid(x):
					continue
				var yn := 1.0 if w == 0 else -1.0
				var ar := lerpf(0.28, 2.3, ac)
				x.global_position = pj.gp(m + sg * yn * ar) + UP * 0.16 * absf(sin(el * 15.0 + w))
				x.facing = atan2(-d.x * signf(g2 + 0.001), -d.z * signf(g2 + 0.001)) if el > 0.45 else atan2(sg.x * yn, sg.z * yn)
				x.rotation.y = x.facing
				if x.get("kukla") and is_instance_valid(x.kukla):
					var iv := "L0" if (w == 0) == (el < 0.45) else "R0"
					KL.dur(x.kukla, {"ustL0": Vector3(70, 0, -40) if iv == "L0" else Vector3(20, 0, -80), "ustR0": Vector3(70, 0, 40) if iv == "R0" else Vector3(20, 0, 80), "onL0": Vector3(14, 0, 0), "onR0": Vector3(14, 0, 0), "govde": Vector3(-12, 0, 0)}), func():
			for q in [ku, kv]:
				var x = VFX.canli(q)
				if x != null and is_instance_valid(x):
					x.rotation.y = 0.0
					x.set_physics_process(true)
					KL.poz(x.kukla, KL.DUR, 0.2, 0.04)
			sur.queue_free())
		var bilegi := func(q: Array, el: float) -> Vector3:
			var x = VFX.canli(q)
			if x == null:
				return S["at"]
			var gz := clampi(int(clampf((el - 0.40) / 0.32, 0.0, 2.99)), 0, 2)
			var h := lerpf(1.05, G[gz], smoothstep(0.36, 0.5, el))
			return x.global_position + UP * h
		I.serit(pj, T + 0.15, 0.040, [Color("9FB4C8"), Color("FFFFFF"), Color("FFFFFF")], func(u: float) -> Array:      # gerilince tek beyaz çizgi, gevşeyince sönük sarkan tel
			var el := u * (T + 0.15)
			if el < 0.18 or VFX.canli(ku) == null or VFX.canli(kv) == null:
				return []
			var a: Vector3 = bilegi.call(ku, el)
			var b: Vector3 = bilegi.call(kv, el)
			var ger := smoothstep(0.34, 0.44, el) * (1.0 - smoothstep(1.36, 1.46, el))
			var P := []
			for i in 13:
				var s := i / 12.0
				P.append(a.lerp(b, s) + Vector3.DOWN * 0.55 * (1.0 - ger) * sin(s * PI) + UP * 0.012 * ger * sin(el * 90.0 + s * 9.0))
			return P, {"incel": 0.0, "sa": func(u: float, _s: float) -> float: return 0.35 + 0.65 * smoothstep(0.34, 0.44, u * (T + 0.15)) * (1.0 - smoothstep(1.34, 1.44, u * (T + 0.15)))})
	for w in 6:
		pj.after(0.45 + w * 0.16, func():
			if not pj.live(c):
				return
			var h: float = [0.55, 1.15, 1.55][w / 2]
			for q in pj.hit(c, at + UP, 2.6, pj.inf(c, "kugutsu_chichi_to_haha", 0.12, {"knock": 1.0, "kind": "light", "bleed": 2.0, "hitstop": 0.02})):
				if is_instance_valid(q):
					var p: Vector3 = q.global_position + UP * h
					var y := (p - c.global_position).cross(UP).normalized()
					LazyFx.g("IntonV2").ciz(pj, p - y * 0.55, p + y * 0.55, 0.14, 0.045, [Color("9FB4C8"), Color("FFFFFF"), Color("FFFFFF")])
			Sfx.play("slash", at, randf_range(1.0, 1.2), 0.5))


# ================================================================== 149 Haruchūgeki
static func kugutsu_haruchugeki(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 1.0)
	SV.yonet(pj, c, 1.4)
	if tt == null:
		if c is Player:
			Hud.msg("Hedef yok.", Color(0.8, 0.8, 0.8))
		return
	var actor: Node3D = pj._ally_for(c)
	var ak := [actor]
	SV.emir(pj, c, 0.02)
	KL.ses(c.global_position)
	var a0: Vector3 = actor.global_position
	var land: Vector3 = pj.gp(tt.global_position)
	var yd := (land - a0) * Vector3(1, 0, 1)
	yd = yd.normalized() if yd.length() > 0.05 else actor.face_dir()
	if actor is CharacterBody3D:
		actor.velocity = Vector3.ZERO
	if actor.get("facing") != null:
		actor.facing = atan2(-yd.x, -yd.z)
	var T_R := {"RightUpperArm": Vector3(-0.55, 0.55, -0.62), "RightLowerArm": Vector3(-0.35, 0.80, -0.20)}
	var T_L := {"LeftUpperArm": Vector3(0.55, -0.20, 0.80), "LeftLowerArm": Vector3(0.20, 0.20, 0.95)}
	var V_R := {"RightUpperArm": Vector3(-0.10, -0.45, 0.88), "RightLowerArm": Vector3(0.0, -0.75, 0.66)}
	J.poz(pj, actor, 1.35, 0.75, [J.K(0.0, 0.50, 0, 30, SARK_R, SARK_L, LG.LOW), J.K(0.16, 0.05, 10, -22, SARK_R, SARK_L, LG.HOP), J.K(0.38, 0.25, 30, -12, T_R, T_L, LG.HOP), J.K(0.60, 0.35, 20, 30, T_R, T_L, LG.HOP), J.K(0.75, 0.80, -24, 56, V_R, J.G_L, LG.LOW), J.K(0.98, 0.72, -20, 46, V_R, J.G_L, LG.LOW), J.K(1.35, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	for i in 6:                                                                        # ipler ağırlık merkezinde gerilir, vuruştan sonra gecikerek gevşer
		var yy := Vector3(cos(i * 1.05), 0, sin(i * 1.05)) * 0.16
		var hp := _kem(actor, "Hips", 0.55)
		var ps := KL.parmak(c, i if i < 5 else 7)
		if actor == c:
			ps = func() -> Vector3: return a0 + yd * (-2.2 + 0.2 * i) + yd.cross(UP) * (i - 2.5) * 0.9 + UP * 6.5
		KL.tel(pj, ps, func() -> Vector3: return (hp.call() as Vector3) + yy, 1.55, {"sark": 0.10, "ger": func(e: float) -> float: return smoothstep(0.0, 0.10, e) * (1.0 - smoothstep(0.85 + 0.06 * i, 1.15 + 0.06 * i, e)), "en": 0.022})
	var yu := _el(pj, actor, true)
	var S := {"v": yd, "o": a0}
	KB.teller(pj, 0.86, 3, func(k: int, el: float) -> Array:                                    # tepede yumruğun önüne oturan chakra kaması
		var ac := smoothstep(0.30, 0.44, el)
		var x = VFX.canli(ak)
		if x == null or ac < 0.03:
			return []
		if k == 0:
			var v: Vector3 = x.global_position - (S["o"] as Vector3)
			S["o"] = x.global_position
			if v.length() > 0.02:
				S["v"] = (S["v"] as Vector3).slerp((v.normalized() + Vector3.DOWN * 0.6 + yd * 0.25).normalized(), 0.25).normalized()
		var y: Vector3 = S["v"]
		var ys := y.cross(UP).normalized()
		var us := ys.cross(y)
		var o: Vector3 = yu.call() + y * 0.05
		var P := []
		for i in 8:
			var s := i / 7.0
			var yn := [Vector3.ZERO, ys * 0.30 + us * 0.18, -ys * 0.30 + us * 0.18][k] as Vector3
			P.append(o + y * (0.85 if k == 0 else 0.55) * ac * (1.0 - s) + yn * s * ac * (1.0 + 0.4 * s) - y * (0.55 if k == 0 else 0.95) * ac * s)
		return P, func(k: int, s: float) -> float: return (0.20 if k == 0 else 0.095) * pow(sin(clampf(s * 0.86 + 0.04, 0.0, 1.0) * PI), 0.8), KB.tel_m(CK), func(el: float) -> float: return 1.0 - smoothstep(0.76, 0.86, el), 0.55, 8)
	var tw = actor.create_tween()
	tw.tween_method(func(u: float):
		var x = VFX.canli(ak)
		if pj.live(x):
			x.global_position = a0.lerp(land - (land - a0).normalized() * 0.8, u) + UP * sin(u * PI) * 9.0, 0.0, 1.0, 0.75).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(func():
		if not pj.live(c):
			return
		LazyFx.g("KapiV2")._dilim(pj, land, 13, 1.9, 0.75, 3.2, yd * 0.4, PI)                          # kırık çanak
		LazyFx.g("KapiV2")._alcak_toz(pj, land, 9, 2.4, 0.9)
		J.catlak(pj, land, 2.9, 4.0, 0.0)
		LazyFx.g("IntonV2").ciz(pj, land + UP * 2.0 - yd * 0.9, land + UP * 0.25 + yd * 0.2, 0.16, 0.16, CK)
		I.sac(pj, I.kiymik_mesh(), CK, land + UP * 0.5, 9, 5.5, 0.30, 0.08, {"dus": 8.0})
		for h in pj.hit(c, land + UP, 2.4, pj.inf(c, "kugutsu_haruchugeki", 1.4, {"knock": 14.0, "launch": 5.0, "kind": "heavy", "armor_break": true, "pierce_guard": true, "hitstop": 0.12})):
			if h.has_method("apply_status"):
				h.apply_status("armor_break", 4.0)
		Sfx.play("hit_heavy", land, 0.75)
		pj.shake(0.8))


# ================================================================== 150 Hitomi Gokū
static func soen_hitomi_goku(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var actor: Node3D = pj._ally_for(c)
	const T := 18.0
	SV.yonet(pj, c, 1.1)
	SV.emir(pj, c, 0.34)
	var E := [["Head", 0.95], ["UpperChest", 0.72], ["RightHand", 0.55], ["LeftHand", 0.55], ["RightFoot", 0.06], ["LeftFoot", 0.06]]
	var ak := [actor]
	var kc := [c]
	var F := []
	var B := []
	for k in 6:
		F.append(KL.parmak(c, [1, 0, 2, 7, 3, 8][k]))
		B.append(_kem(actor, E[k][0], E[k][1]))
	var H := {"p": [], "v": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "son": 0.0, "k": -1, "g": 0.0}
	var YOL := func(k: int, el: float) -> Array:                                                # altı uç ayrı yönden dolanıp ekleme oturur
		if VFX.canli(kc) == null or VFX.canli(ak) == null:
			return []
		var a: Vector3 = F[k].call()
		var b: Vector3 = B[k].call()
		var on := clampf((el - 0.05 * k) / 0.40, 0.0, 1.0)
		on = 1.0 - pow(1.0 - on, 2.2)
		var ck := smoothstep(T - 0.75, T - 0.1, el)                                              # bitişte ışık kaynağa kayar, bedende çizgi kalmaz
		var ys := b - a
		ys = ys.cross(UP).normalized() if ys.length() > 0.3 else actor.face_dir()
		var an := TAU * k / 6.0
		var dl := (1.0 - smoothstep(0.32, 0.62, el - 0.05 * k)) * 1.45 + (0.24 if actor == c else 0.05)
		var P := []
		for i in 15:
			var s := i / 14.0 * on * (1.0 - ck)
			P.append(a.lerp(b, s) + (ys * cos(an) + UP * sin(an)) * dl * sin(s * PI) + Vector3.DOWN * a.distance_to(b) * 0.03 * sin(s * PI))
		return P if on * (1.0 - ck) > 0.03 else []
	for k in 6:
		I.serit(pj, T, 0.028, [Color("2A7FA0"), Color("7FD6E6"), Color("E4FBFF")], func(u: float) -> Array: return YOL.call(k, u * T), {"incel": 0.1, "sa": func(u: float, _s: float) -> float: return 0.62 + 0.38 * (1.0 - smoothstep(0.04, 0.07, u))})
	I.serit(pj, T, 0.062, KL.IPLIK, func(u: float) -> Array:                                    # yalnız harekete yön veren tel parlar
		var x = VFX.canli(ak)
		var el := u * T
		if x == null or el < 0.6:
			return []
		var dt: float = maxf(el - float(H["son"]), 0.001)
		H["son"] = el
		var g: Vector3 = x.global_position
		var yeni := []
		var en := 1.6
		var se := -1
		for k in 6:
			yeni.append((B[k].call() as Vector3) - g)
			if (H["p"] as Array).size() == 6:
				H["v"][k] = lerpf(H["v"][k], ((yeni[k] as Vector3) - (H["p"][k] as Vector3)).length() / dt, 0.25)
			if float(H["v"][k]) > en:
				en = H["v"][k]
				se = k
		H["p"] = yeni
		if se >= 0 and (H["k"] == se or float(H["g"]) < 0.15):
			H["k"] = se
			H["g"] = minf(1.0, float(H["g"]) + dt * 9.0)
		else:
			H["g"] = maxf(0.0, float(H["g"]) - dt * 5.0)
		return YOL.call(H["k"], el) if int(H["k"]) >= 0 and float(H["g"]) > 0.05 else [], {"incel": 0.1, "sa": func(_u: float, _s: float) -> float: return float(H["g"])})
	for k in 6:                                                                              # oturma anı: eklemde kısa düğüm
		pj.after(0.36 + 0.05 * k, func():
			if VFX.canli(ak) != null:
				I.nokta(pj, B[k].call(), 0.22, KL.IPLIK, 0.03, 0.07, 0.16, {"yildiz": 1.0})
				Sfx.play("clink", B[k].call(), 1.5 + 0.1 * k, 0.2))
		pj.after(T - 0.75, func():
			if VFX.canli(ak) == null or VFX.canli(kc) == null:
				return
			var n := I.nokta(pj, B[k].call(), 0.12, KL.IPLIK, 0.02, 0.55, 0.08)
			_yap(n, 0.65, func(e: float) -> void:
				var u := smoothstep(0.0, 0.62, e)
				n.global_position = (B[k].call() as Vector3).lerp(F[k].call(), u), func(): pass))
	var mods = {"speed": 1.2, "melee": 1.25, "armor": 0.85}
	if actor is Player:
		Buffs.add("soen_hitomi_goku", T, mods)
	elif actor.has_method("add_buff"):
		actor.add_buff("soen_hitomi_goku", T, mods)
	Combat.popup_text(actor.global_position + UP * 2.4, "Kukla gösterisi!", Color(0.85, 0.95, 1.0))
	Sfx.play("th_puppet", actor.global_position, 1.1)
