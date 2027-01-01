class_name KilKalpV2
## Efsane Yolu: Patlayıcı kil uçuşları (079, 082) ve kara iplikli kalpler (091, 094-098). Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const SU = preload("res://scripts/combat/fx/silah_ustasi.gd")
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const KB = preload("res://scripts/combat/fx/kurbaga_v2.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const KIL := [Color("8C8578"), Color("D6CFBE"), Color("FBF8EC")]
const PAT := [Color("B4541E"), Color("FFC56A"), Color("FFFBE8")]
const IPLK := [Color("08080C"), Color("1D1C26"), Color("5C5A6E")]


static func _kil(ad: String) -> MeshInstance3D:
	return KB.yontu(ad, KIL, Color("1E1B1A"), Color("A2968A"), Color("FFFDF4"), 0.35)


# ------------------------------------------------------------------ kil patlaması: kabuk çatlar, iri parçalar açılır, içinden kısa sıcak dil
static func _kil_patla(pj, p: Vector3, s: float) -> void:
	I.nokta(pj, p, 1.25 * s, PAT, 0.02, 0.03, 0.12, {"yildiz": 1.0})
	const N := 24
	var T := []
	for i in N:
		var f := i * 2.39996
		var y := 1.0 - 1.5 * (i + 0.5) / N
		var h := sqrt(maxf(0.0, 1.0 - y * y))
		T.append([Vector3(cos(f) * h, y, sin(f) * h), randf_range(0.7, 1.3), randf_range(0.18, 0.42), randf() * TAU])
	var yr: float = pj.gp(p).y
	var x: MultiMeshInstance3D = I.suru(pj, _parca(), KIL, N, 1.15, func(i: int, u: float) -> Array:
		var el := u * 1.15
		var q: Array = T[i]
		var d: Vector3 = q[0]
		var cat := smoothstep(0.0, 0.05, el)                             # önce yerinde çatlayıp aralanır
		var z := maxf(0.0, el - 0.05)
		var v := d * 6.5 * float(q[1]) * s + UP * 1.5
		var o := p + d * 0.30 * s * (0.8 + 0.3 * cat) + v * (1.0 - exp(-z * 2.6)) / 2.6 - UP * 6.0 * z * z
		var y := o.y < yr + 0.06
		o.y = maxf(o.y, yr + 0.06)
		var b := KB._yb(d, UP) if z <= 0.0 else KB._yb(d, UP) * Basis.from_euler(Vector3(z * 7.0, z * 5.0, float(q[3])) * (0.4 if y else 1.0))
		return [Transform3D(b * Basis.from_scale(Vector3.ONE * float(q[2]) * s * (1.0 - smoothstep(0.75, 1.15, el))), o), fposmod(float(q[3]), 1.0), 1.0])
	x.material_override = I.cached("klk_parca_m", func(): return Y._mal(KB.TUTAM_SH, "krb_tutam", KIL))
	KB.diller(pj, 14, 0.40, func(i: int, el: float) -> Array:                 # parçaların arasından çıkan kısa sıcaklık
		var d: Vector3 = T[(i * 5) % N][0]
		var u := el / 0.40
		return [Transform3D(KB._yb(d + UP * 0.3, UP.cross(d)) * Basis.from_scale(Vector3(1.1, 0.9 + 0.9 * u, 1.1) * s * (1.0 - 0.4 * u)), p + d * 0.35 * s * (1.0 + 2.0 * u)), 0.3 + 0.7 * fposmod(i * 0.37, 1.0), 1.0 - smoothstep(0.15, 1.0, u)])
	LazyFx.g("KapiV2")._alcak_toz(pj, pj.gp(p), 7, 1.5 * s, 0.8, [Color("8A8172"), Color("BDB4A2"), Color("E6DFCE")])
	I.leke(pj, pj.gp(p), 1.1 * s, [Color("1C1714"), Color("3A302A"), Color("5E5146")], 0.08, 3.0, 0.8)
	Sfx.play("boom", p, 1.15, minf(1.0, 0.5 + 0.2 * s))


static func _parca() -> ArrayMesh:   # kalın kil kabuk parçası: beş köşeli, ortası şişkin
	return I.cached("klk_parca", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var R := []
		for i in 5:
			var a := TAU * i / 5.0 + 0.3 * sin(i * 2.3)
			var r := 0.75 + 0.28 * sin(i * 3.7)
			R.append(Vector3(cos(a) * r, 0, sin(a) * r))
		for i in 5:
			var a: Vector3 = R[i]
			var b: Vector3 = R[(i + 1) % 5]
			for q in [[a, b, Vector3(0.05, 0.42, 0)], [b, a, Vector3(0, -0.28, 0.06)]]:
				var n := ((q[1] - q[0]) as Vector3).cross(q[2] - q[0]).normalized() * -1.0
				var uv := [Vector2(0.6, 0.1), Vector2(0.6, 0.9), Vector2(1.0, 0.5)]
				for k in 3:
					st.set_normal(n)
					st.set_uv(uv[k])
					st.add_vertex(q[k])
		return st.commit())


## Yoğrulma: bir topaktan esneyerek kurulan ölçek (0..1)
static func _yogur(u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	return 1.0 + 2.6 * pow(u - 1.0, 3.0) + 1.6 * pow(u - 1.0, 2.0)


## Kanatlı kil gövde: {kok, govde, ic:[l,r], uc:[l,r]}
static func _kus(s: float) -> Dictionary:
	var kok := Node3D.new()
	var gv := _kil("kus")
	kok.add_child(gv)
	var D := {"kok": kok, "govde": gv, "ic": [], "uc": []}
	for w in [-1.0, 1.0]:
		var ic := Node3D.new()
		ic.position = Vector3(0.52 * w, 0.13, -0.22)
		gv.add_child(ic)
		var a := _kil("kus_kanat")
		a.scale.x = w
		ic.add_child(a)
		var uc := Node3D.new()
		uc.position = Vector3(1.18 * w, 0.0, 0.0)
		ic.add_child(uc)
		var b := _kil("kus_uc")
		b.scale.x = w
		uc.add_child(b)
		D["ic"].append(ic)
		D["uc"].append(uc)
	kok.scale = Vector3.ONE * s
	return D


static func _kanat(D: Dictionary, ic: float, uc: float, sup: float, ac := 1.0, ucac := 1.0) -> void:   # açılar: yukarı +
	for k in 2:
		var w := -1.0 if k == 0 else 1.0
		var a: Node3D = D["ic"][k]
		var b: Node3D = D["uc"][k]
		a.basis = Basis(UP, -w * sup) * Basis(Vector3.BACK, w * ic) * Basis.from_scale(Vector3(maxf(ac, 0.02), lerpf(1.6, 1.0, ac), lerpf(0.5, 1.0, ac)))
		b.basis = Basis(UP, -w * sup * 0.8) * Basis(Vector3.BACK, w * uc) * Basis.from_scale(Vector3(maxf(ucac, 0.02), 1.0, lerpf(0.5, 1.0, ucac)))


## Küçük güdümlü kuş: gövde + çırpan kanat (ata düğüm mermidir, -Z ileri)
static func _kucuk_kus(s: float) -> Node3D:
	var D := _kus(s)
	var kk := [D["kok"]]
	var tw: Tween = Game.safe_loops((D["kok"] as Node3D).create_tween())
	tw.tween_method(func(f: float):
		if VFX.canli(kk) != null:
			_kanat(D, 0.75 * sin(f), 0.55 * sin(f - 0.9) - 0.2, 0.25), 0.0, TAU, 0.24)
	return D["kok"]


static func _bomba_dus(pj, c: Node3D, ad: String, s: float, p0: Vector3, sure: float, patla: Callable) -> void:
	var n := _kil(ad)
	pj.scene_add(n, p0)
	n.scale = Vector3.ONE * 0.05
	var g: Vector3 = pj.gp(p0)
	var kn := [n]
	var tw := n.create_tween()
	tw.tween_method(func(u: float):
		var x = VFX.canli(kn)
		if x == null:
			return
		var e := smoothstep(0.0, 0.18, u)                                 # göbekten sünerek kopar
		x.scale = Vector3(e, e * (1.0 + 0.8 * (1.0 - smoothstep(0.15, 0.4, u))), e) * s
		x.global_position = p0.lerp(g + UP * 0.3, u * u)
		x.rotation = Vector3(-PI * 0.5 * smoothstep(0.1, 0.5, u) if ad == "bomba" else 0.25 * sin(u * 9.0), u * 5.0, 0), 0.0, 1.0, sure)
	tw.tween_callback(func():
		patla.call(g)
		n.queue_free())


static func _dokul(pj, p: Vector3, s: float) -> void:   # biten kil: ufalanıp dökülen topaklar
	I.sac(pj, _parca(), KIL, p, 16, 2.6 * s, 0.9, 0.16 * s, {"r": 0.8 * s, "dus": 9.0})


# ------------------------------------------------------------------ 079 Kil Kuşu Uçuşu
static func kil_ucan_kus(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var binen: bool = c is Player and c.has_method("start_flight")
	var fd: Vector3 = c.face_dir()
	var ks: Node3D = C2.yap_yol(KUS_YOL, 0.03, "dogus")
	if binen and "model" in c and c.model:
		c.model.add_child(ks)
	else:
		pj.get_tree().current_scene.add_child(ks)
		ks.global_position = c.global_position + fd * 1.0 + UP * 1.0
		ks.look_at(ks.global_position + fd, UP)
	var CO := {"RightUpperArm": Vector3(-0.55, -0.55, 0.62), "RightLowerArm": Vector3(-0.10, -0.75, 0.65)}
	var CL := {"LeftUpperArm": Vector3(0.55, -0.55, 0.62), "LeftLowerArm": Vector3(0.10, -0.75, 0.65)}
	J.poz(pj, c, 0.95, 0.2, [J.K(0.0, 0.30, 0, 20, CO, CL, LG.LOW), J.K(0.18, 0.55, 0, 34, CO, CL, LG.LOW), J.K(0.50, 0.38, 0, 14, CO, CL, LG.LOW), J.K(0.95, 0.15, 0, 4, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("th_paper", c.global_position, 0.5, 0.6)
	if binen:
		c.start_flight("kil_kus", {"drain": 0.0, "speed": 22.0, "dur": 20.0, "stand": true, "min_h": 2.2})
	var kc := [c]
	var kk := [ks]
	var S := {"b": -9.0, "son": 0.0, "z": 0.0, "bit": 19.2, "vy": 0.0}
	var tw := ks.create_tween()
	tw.tween_method(func(el: float):
		var x = VFX.canli(kk)
		var y = VFX.canli(kc)
		if x == null:
			return
		var dt := el - float(S["son"])
		S["son"] = el
		S["z"] = el
		var bz: float = el - float(S["bit"])
		if bz > 1.0:
			_dokul(pj, x.call("kemik", "govde").origin, 1.6)
			x.queue_free()
			return
		if bz > 0.0:
			x.call("sonum", clampf(bz / 0.9, 0.0, 1.0))
		var gs: float = lerpf(0.03, KUS_OLC, smoothstep(0.0, 0.6, el))
		var v := Vector3.ZERO
		if y != null and "velocity" in y:
			v = y.velocity
		var hz := clampf(Vector2(v.x, v.z).length() / 18.0, 0.0, 1.0)
		if x.get_parent() is Node3D and x.get_parent() != pj.get_tree().current_scene:
			x.call("binek_izle", gs, v, dt)
			S["vy"] = lerpf(float(S["vy"]), v.y, minf(1.0, dt * 4.0))
		else:                                                                         # uçamayan kullanan: kuş üstünde süzülür
			x.scale = Vector3.ONE * gs
			if y != null:
				var yfd: Vector3 = y.face_dir() if y.has_method("face_dir") else fd
				var hedef: Vector3 = y.global_position + UP * (2.2 + 1.5 * smoothstep(0.3, 1.0, el)) - yfd * 0.8
				x.global_position = x.global_position.lerp(hedef, minf(1.0, dt * 3.0))
				var b0: Basis = x.global_basis.orthonormalized()
				var b1: Basis = Basis.looking_at(yfd, UP)
				x.global_basis = b0.slerp(b1, minf(1.0, dt * 3.0)).scaled(Vector3.ONE * gs)
		if el > 0.8:
			if hz > 0.3 or float(S["vy"]) > 2.0:
				x.call("dongu", "fly", lerpf(1.0, 1.6, hz))
			elif float(S["vy"]) < -7.0:                                                  # hızlı alçalış: yarı katlı pike
				x.call("dongu", "dive", 1.0)
			elif float(S["vy"]) < -2.0:
				x.call("dongu", "glide", 1.0)
			else:                                                                     # yerinde asılı: yavaş çırpış
				x.call("dongu", "idle", 1.0), 0.0, 21.0, 21.0)
	tw.tween_callback(ks.queue_free)
	var bitir := func(): S["bit"] = minf(float(S["bit"]), float(S["z"]))
	pj.every(20.0, 0.2, func(_i, _k):
		var x = VFX.canli(kk)
		var y: Node3D = VFX.canli(kc)
		if x == null:
			return
		if not pj.live(y) or (binen and y.get("fly_src") != "kil_kus"):
			S["bit"] = minf(float(S["bit"]), float(S["z"]))
			return
		if float(S["z"]) > float(S["bit"]) or float(S["z"]) - float(S["b"]) < 1.4 or float(S["z"]) < 1.0:
			return
		if binen and y.global_position.y - pj.gp(y.global_position).y < 2.5:            # alçakta bırakmaz: bomba uçarken alta düşer
			return
		S["b"] = S["z"]
		_kus_bomba(pj, kc, x.call("kemik", "govde").origin - UP * 0.4), bitir)


static func _kus_bomba(pj, kc: Array, p0: Vector3) -> void:   # kuşun karnından düşen C1 bombası
	var y = VFX.canli(kc)
	if y == null:
		return
	var g: Vector3 = pj.gp(p0)
	_bomba_dus(pj, y, "bomba", 0.85, p0, maxf(0.2, (p0.y - g.y) * 0.06), func(q: Vector3):
		var z: Node3D = VFX.canli(kc)
		_kil_patla(pj, q + UP * 0.5, 1.0)
		if z != null:
			pj.hit(z, q + UP, 3.0, pj.inf(z, "kil_ucan_kus", 0.6, {"knock": 8.0, "launch": 3.0, "kind": "heavy", "element": "bakuton"})))


# ------------------------------------------------------------------ 082 Shī Tsū: Hikō
## Kanon mekanik: avuçtaki kil topu kil ejdere (kil/c2_ejder.gd, Blender modeli, iskeletli) açılır; kullanan ejderin
## BAŞININ TEPESİNDE durur ve onu uçurur. Kanat çırpışı hızla artar, süzülürken kanatlar açık kalır. Ejder ağzından güdümlü küçük
## ejder füzeleri tükürür (çene açılır), alçaktan geçerken ağzından kil mayınları kusar: mayın yarı gömülür, yaklaşan düşmanın
## altında patlar (sayaç yok; kullanan düşer / uzaklaşırsa ufalanır). İnince ya da kil bitince ejder ufalanıp dağılır.
## Yapay zekâ (uçamaz): ejder kullananın üstünde süzülür, aynı füze ve mayınları atar.
const C2 = preload("res://scripts/combat/fx/kil/c2_ejder.gd")
const HIKO_OLC := 0.5
const KUS_YOL := "res://assets/chars/kil/kil_kus/kil_kus.glb"
const KUS_OLC := 0.62      # 7 m kanat açıklığı, kullanan sırtta durur


static func shi_tsu_hiko(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var binen: bool = c is Player and c.has_method("start_flight")
	var fd: Vector3 = c.face_dir()
	var dr: Node3D = C2.yap(0.03, "dogus")
	var holder: Node3D = c.model if binen and "model" in c and c.model else null
	if holder:
		holder.add_child(dr)
	else:
		pj.get_tree().current_scene.add_child(dr)
		dr.global_position = c.global_position + fd * 1.2 + UP * 1.0
		dr.look_at(dr.global_position + fd, UP)
	var CO := {"RightUpperArm": Vector3(-0.60, -0.45, 0.65), "RightLowerArm": Vector3(-0.15, -0.70, 0.70)}
	var CL := {"LeftUpperArm": Vector3(0.60, -0.45, 0.65), "LeftLowerArm": Vector3(0.15, -0.70, 0.70)}
	J.poz(pj, c, 1.1, 0.2, [J.K(0.0, 0.35, 0, 24, CO, CL, LG.LOW), J.K(0.20, 0.60, 0, 36, CO, CL, LG.LOW), J.K(0.60, 0.42, 0, 14, CO, CL, LG.LOW), J.K(1.1, 0.15, 0, 4, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("roar", c.global_position, 1.1)
	if binen:
		c.start_flight("c2_ejder", {"drain": 0.0, "speed": 24.0, "dur": 25.0, "name": "C2 Ejderhası", "stand": true, "min_h": 2.6})
	var kc := [c]
	var kd := [dr]
	var S := {"son": 0.0, "z": 0.0, "bit": 24.2, "vy": 0.0, "kanat": 0.0}
	var tw := dr.create_tween()
	tw.tween_method(func(el: float):
		var x = VFX.canli(kd)
		var y = VFX.canli(kc)
		if x == null:
			return
		var dt := el - float(S["son"])
		S["son"] = el
		S["z"] = el
		var bz: float = el - float(S["bit"])
		if bz > 1.3:
			_dokul(pj, x.call("kemik", "govde").origin, 3.0)
			x.queue_free()
			return
		if bz > 0.0:
			x.call("sonum", clampf(bz / 1.2, 0.0, 1.0))
		var gs: float = lerpf(0.03, HIKO_OLC, smoothstep(0.0, 0.7, el))
		var v := Vector3.ZERO
		if y != null and "velocity" in y:
			v = y.velocity
		var hz := clampf(Vector2(v.x, v.z).length() / 20.0, 0.0, 1.0)
		if x.get_parent() is Node3D and x.get_parent() != pj.get_tree().current_scene:
			x.call("binek_izle", gs, v, dt)
			S["vy"] = lerpf(float(S["vy"]), v.y, minf(1.0, dt * 4.0))
		else:                                                                         # uçamayan kullanan: üstünde süzülür
			x.scale = Vector3.ONE * gs
			if y != null:
				var yfd: Vector3 = y.face_dir() if y.has_method("face_dir") else fd
				var hedef: Vector3 = y.global_position + UP * (2.6 + 2.0 * smoothstep(0.3, 1.0, el)) - yfd * 1.5
				x.global_position = x.global_position.lerp(hedef, minf(1.0, dt * 3.0))
				var b0: Basis = x.global_basis.orthonormalized()
				var b1: Basis = Basis.looking_at(yfd, UP)
				x.global_basis = b0.slerp(b1, minf(1.0, dt * 3.0)).scaled(Vector3.ONE * gs)
		if el > 0.9:                                                                    # açıldıktan sonra uçuş klibi
			if hz > 0.35 or float(S["vy"]) > 2.0:
				x.call("dongu", "fly", lerpf(0.9, 1.5, hz))
			elif float(S["vy"]) < -3.0:                                                  # alçalırken kanat açık süzülür
				x.call("dongu", "glide", 1.0)
			else:                                                                     # yerinde asılı: yavaş çırpış
				x.call("dongu", "idle", 1.0)
		S["kanat"] = float(S["kanat"]) - dt
		if float(S["kanat"]) <= 0.0 and el > 1.0 and bz < 0.0 and hz > 0.35:
			S["kanat"] = 1.2 / lerpf(0.9, 1.5, hz)
			_kanat_hava(pj, x, gs), 0.0, 26.0, 26.0)
	tw.tween_callback(dr.queue_free)
	var st0 := {"k": 0}
	var tt0 = pj.tg(c, t, 40.0)
	var bitir := func(): S["bit"] = minf(float(S["bit"]), float(S["z"]))
	pj.every(25.0, 0.2, func(_i, _k):
		var x = VFX.canli(kd)
		var y: Node3D = VFX.canli(kc)
		if x == null:
			return
		if not pj.live(y) or (binen and y.get("fly_src") != "c2_ejder"):
			S["bit"] = minf(float(S["bit"]), float(S["z"]))
			return
		if float(S["z"]) > float(S["bit"]) or float(S["z"]) < 1.0:
			return
		st0["k"] += 1
		var k: int = st0["k"]
		var yfd: Vector3 = y.face_dir()
		if k % 8 == 6:
			x.call("bir_kez", "spit", "fly", 0.15)                                 # çene açılır, 0.4 sn sonra füze çıkar
		if k % 8 == 0:                                                           # 1.6 sn'de bir: ağızdan güdümlü küçük ejder
			var tt = pj.tg(y, t, 40.0)
			var from: Vector3 = x.call("agiz")
			from.y = maxf(from.y, pj.gp(from).y + 0.9)
			var fz: Node3D = C2.yap(0.02, "fly", true)
			var pr = pj.shot(y, from, pj.aim_at(y, tt, from) if tt else (yfd - UP * 0.4).normalized(), 22.0, fz, pj.inf(y, "shi_tsu_hiko", 0.6, {"knock": 10.0, "launch": 3.0, "kind": "heavy", "element": "bakuton"}), tt, false, 3.0, func(p: Vector3, _h):
				_kil_patla(pj, p, 1.5)
				var z: Node3D = VFX.canli(kc)
				if z != null:
					pj.hit(z, p, 3.2, pj.inf(z, "shi_tsu_hiko", 0.35, {"knock": 8.0, "kind": "heavy", "element": "bakuton"})))
			pr.homing_turn = 3.0
			fz.call("oynat", "fly", 0.0, 2.4)
			fz.create_tween().tween_property(fz, "scale", Vector3.ONE * 0.1, 0.25)
			Sfx.play("whoosh", from, 1.2, 0.6)
		if k % 10 == 5 and (not binen or y.global_position.y - pj.gp(y.global_position).y > 3.0):   # 2 sn'de bir: ağızdan kil mayını
			x.call("bir_kez", "kus", "fly", 0.15)
			var hp: Vector3 = tt0.global_position if is_instance_valid(tt0) and pj.live(tt0) else y.global_position + yfd * 8.0
			pj.after(0.5, func(): _hiko_mayin(pj, kc, kd, hp))
			pj.after(0.8, func(): _hiko_mayin(pj, kc, kd, hp)), bitir)


static func _hiko_mayin(pj, kc: Array, kd: Array, hp: Vector3) -> void:   # ağızdan kusulan kil mayını
	var xx = VFX.canli(kd)
	var yy = VFX.canli(kc)
	if xx == null or not pj.live(yy):
		return
	C2.mayin(pj, yy, xx.call("agiz"), hp + Vector3(randf_range(-5.0, 5.0), 0, randf_range(-5.0, 5.0)), func(q: Vector3):
		_kil_patla(pj, q + UP * 0.6, 1.7)
		var z: Node3D = VFX.canli(kc)
		if z != null:
			pj.hit(z, q + UP, 4.0, pj.inf(z, "shi_tsu_hiko", 0.7, {"knock": 10.0, "launch": 4.0, "kind": "heavy", "element": "bakuton"})))


static func _kanat_hava(pj, x: Node3D, s: float) -> void:   # iki kanadın altında aşağı kıvrılan birkaç kısa hava şeridi
	var o: Vector3 = x.call("kemik", "gogus").origin
	var sg := x.global_basis.x.normalized()
	var bo := s * 20.0                                               # ejder boyu (m)
	for w in [-1.0, 1.0]:
		for k in 2:
			var a: Vector3 = o + sg * w * bo * (0.18 + 0.13 * k)
			I.serit(pj, 0.42, 0.16 - 0.05 * k, [Color("9FB4BE"), Color("DDE8EA"), Color("FFFFFF")], func(u: float) -> Array:
				var P := []
				for i in 9:
					var q := i / 8.0
					var z := clampf(u * 1.5 - (1.0 - q) * 0.5, 0.0, 1.0)
					P.append(a + Vector3.DOWN * z * 2.3 + sg * w * 0.9 * z * z)
				return P, {"sa": func(u: float, _s: float) -> float: return 0.55 * (1.0 - u)})


# ------------------------------------------------------------------ 091 Jiongu: Ito Muchi
static func jiongu_ito_kirbac(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 16.0)
	var d: Vector3 = pj.fwd(c, t)
	var sg := d.cross(UP).normalized()
	var A := {"RightUpperArm": Vector3(-0.92, 0.20, -0.32), "RightLowerArm": Vector3(-0.70, 0.35, -0.62)}
	var A2 := {"RightUpperArm": Vector3(-0.40, 0.10, 0.91), "RightLowerArm": Vector3(0.30, 0.02, 0.95)}
	var A3 := {"RightUpperArm": Vector3(0.15, -0.10, 0.98), "RightLowerArm": Vector3(0.75, 0.05, 0.66)}
	J.poz(pj, c, 1.15, 0.2, [J.K(0.0, 0.20, 48, -8, A, J.G_L, LG.SHIFT), J.K(0.08, 0.26, 52, -10, A, J.G_L, LG.SHIFT), J.K(0.20, 0.34, -10, 16, A2, J.C_L, LG.STEPIN), J.K(0.42, 0.30, -40, 10, A3, J.C_L, LG.STEPIN), J.K(1.15, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var kt := [tt]
	var son := [tt.global_position + UP * I.boy(tt) * 0.58 if tt else c.global_position + UP * 1.2 + d * 9.0]
	_dikis(pj, c, 0.95)
	KB.teller(pj, 0.98, 9, func(k: int, el: float) -> Array:
		var x = VFX.canli(kc)
		if x == null:
			return []
		var h = VFX.canli(kt) if tt else null
		if h != null and el < 0.60:
			son[0] = h.global_position + UP * I.boy(h) * 0.58
		var o := I.kemik(x, "RightHand", 0.7)
		var dr := I.kemik(x, "RightLowerArm", 0.75)
		var kk := o.lerp(dr, 0.25 + 0.5 * fposmod(k * 0.37, 1.0))
		var e: Vector3 = son[0]
		var L := maxf(o.distance_to(e), 0.5)
		var yn := (e - o) / L
		var ys := yn.cross(UP).normalized()
		var uz := lerpf(0.16, 1.0, smoothstep(0.04, 0.19, el)) * (1.0 - smoothstep(0.46, 0.90, el))
		if uz < 0.02:
			return []
		var svr := lerpf(1.55, 0.0, smoothstep(0.06, 0.20, el))                       # arkadan öne tek demet savrulur
		var kir := smoothstep(0.20, 0.27, el) * (1.0 - smoothstep(0.40, 0.7, el))           # isabette uçlar ters kırılır
		var a := (k - 4) / 4.0
		var P := []
		for i in 20:
			var s := i / 19.0
			var g := s * uz
			var q := svr * (0.35 + 0.65 * g)                                             # uç geride kalır
			var yo := (yn * cos(q) + ys * sin(q)).normalized()
			var p := kk.lerp(o + yo * L * g, smoothstep(0.0, 0.12, s))
			var yel := smoothstep(0.62, 1.0, s)                                            # yelpaze
			p += (ys * a + UP * sin(k * 2.1) * 0.7) * (0.05 + 0.10 * sin(g * 9.0 + k) + 0.62 * yel * uz)
			p += (UP * sin(g * 13.0 - el * 20.0 + k * 1.7) + ys * cos(g * 10.0 - el * 17.0 + k)) * 0.13 * sin(s * PI)
			if s > 0.80 and kir > 0.0:
				p += (-yn * 1.9 + ys * a * 1.6 + UP * (0.6 * sin(k * 2.1) + 0.5)) * (s - 0.80) * 2.4 * kir
			if el > 0.46:                                                                   # boştaki lifler bileğe kıvrılır
				var z := smoothstep(0.46, 0.85, el)
				var aa := s * 9.0 + k * 0.7
				p = p.lerp(o.lerp(dr, s * 0.8) + (ys * cos(aa) + UP * sin(aa)) * 0.075, z * z)
			P.append(p)
		return P, func(k: int, s: float) -> float: return (0.034 + 0.010 * (k % 3)) * (1.0 - 0.75 * s), KB.tel_m(IPLK), Callable(), 1.0, 5)
	if tt:
		pj.after(0.2, func():
			var h = VFX.canli(kt)
			if pj.live(h) and pj.live(c):
				h.take_hit(pj.inf(c, "jiongu_ito_kirbac", 1.2, {"knock": 0.0, "kind": "heavy", "bleed": 2.0}))
				_iplik_kesik(pj, h.global_position + UP * I.boy(h) * 0.58, sg, d)
				var tw: Tween = h.create_tween()
				tw.tween_property(h, "global_position", pj.gp(c.global_position + c.face_dir() * 2.0), 0.35))
	Sfx.play("blade", c.global_position, 1.2)


static func _dikis(pj, c: Node3D, dur: float) -> void:   # ön koldaki dikişler aralanır: kısa çapraz iplik uçları
	var kc := [c]
	KB.teller(pj, dur, 6, func(k: int, el: float) -> Array:
		var x = VFX.canli(kc)
		if x == null:
			return []
		var a := I.kemik(x, "RightLowerArm", 0.75)
		var b := I.kemik(x, "RightHand", 0.7)
		var y := (b - a).normalized()
		var yn := y.cross(UP).normalized()
		var on := yn.cross(y)
		var m := a.lerp(b, 0.22 + 0.13 * k)
		var ac := sin(clampf(el / dur, 0.0, 1.0) * PI)
		var P := []
		for i in 7:
			var q := (i / 6.0 - 0.5) * 2.6
			P.append(m + (yn * sin(q) + on * cos(q)) * (0.052 + 0.045 * ac * (0.5 + 0.5 * sin(el * 30.0 + k))) + y * 0.03 * (i / 6.0 - 0.5) * (1.0 if k % 2 == 0 else -1.0))
		return P, func(_k: int, s: float) -> float: return 0.012 * sin(clampf(s, 0.05, 0.95) * PI), KB.tel_m(IPLK), Callable(), 1.0, 4)


static func _iplik_kesik(pj, p: Vector3, sg: Vector3, d: Vector3) -> void:   # dokuz ince, eşitsiz çizik; kan rengi yalnız ortada
	var x: MultiMeshInstance3D = I.suru(pj, I.kiymik_mesh(), [Color("16131C"), Color("5A2028"), Color("D9C8C4")], 9, 0.26, func(i: int, u: float) -> Array:
		var a := (i - 4) * 0.16
		var y := (sg * cos(a) + UP * sin(a)).normalized()
		return [Transform3D(Basis(Quaternion(UP, y)) * Basis.from_scale(Vector3(0.32, 1.0 + 0.4 * sin(i * 2.7), 0.32) * (1.0 - 0.75 * u)), p + UP * (i - 4) * 0.065 - d * 0.35 + sg * (u * 1.2 - 0.4)), 0.2 + 0.09 * i, 1.0 - u * u])
	x.sorting_offset = 1.0


# ------------------------------------------------------------------ 094 Jiongu: Shinzō Ubai
static func kakuzu_kalp_calma(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 8.0)
	var ceset := false
	if c is Player:   # yerdeki taze beden: canlı hedef yoksa ya da beden ondan yakınsa kalp cesetten alınır
		var en_y: float = tt.global_position.distance_to(c.global_position) if tt != null else 1e9
		for f in c.get_tree().get_nodes_in_group("cesetler"):
			if is_instance_valid(f) and not f.is_queued_for_deletion() and not f.has_meta("kalbi_yok"):
				var uz: float = f.global_position.distance_to(c.global_position)
				if uz < 6.0 and uz < en_y:
					en_y = uz
					tt = f
					ceset = true
	pj.busy(c, 1.0)
	if tt == null:
		return
	var d: Vector3 = pj._jump_at(c, tt, 0.4, 8.0)
	var A := {"RightUpperArm": Vector3(-0.60, -0.55, -0.58), "RightLowerArm": Vector3(-0.25, -0.35, 0.90)}
	var U := {"RightUpperArm": Vector3(-0.12, 0.05, 0.99), "RightLowerArm": Vector3(0.05, 0.05, 1.0)}
	var G := {"RightUpperArm": Vector3(-0.55, -0.55, 0.25), "RightLowerArm": Vector3(0.30, 0.55, 0.78)}
	J.poz(pj, c, 1.45, 0.35, [J.K(0.0, 0.30, -30, 30, A, J.C_L, LG.SHIFT), J.K(0.16, 0.36, -36, 34, A, J.C_L, LG.SHIFT), J.K(0.32, 0.40, 30, 18, U, J.C_L, LG.STEPIN), J.K(0.52, 0.38, 26, 12, U, J.C_L, LG.STEPIN), J.K(0.85, 0.20, -8, -8, G, J.G_L, LG.FIGHT), J.K(1.45, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var kt := [tt]
	var S := {"ok": false}
	var son := [tt.global_position + UP * I.boy(tt) * 0.70]
	KB.teller(pj, 1.42, 7, func(k: int, el: float) -> Array:                         # el ipler üstünde uzar: beş uç parmak gibi açılıp kapanır
		var x = VFX.canli(kc)
		if x == null:
			return []
		var h = VFX.canli(kt)
		if h != null and el < 0.55:
			son[0] = h.global_position + UP * I.boy(h) * 0.70
		var o := I.kemik(x, "RightHand", 0.7)
		var dr := I.kemik(x, "RightLowerArm", 0.75)
		var e: Vector3 = (son[0] as Vector3) - d * 0.16
		var L := maxf(o.distance_to(e), 0.05)
		var yn := (e - o) / L
		var ys := yn.cross(UP)
		ys = ys.normalized() if ys.length() > 0.05 else Vector3.RIGHT
		var ust := ys.cross(yn)
		var uz := smoothstep(0.16, 0.34, el) * (1.0 - smoothstep(0.55, 1.30, el))
		var ger := smoothstep(0.20, 0.34, el) * (1.0 - smoothstep(0.58, 0.9, el))
		var kap := smoothstep(0.33, 0.44, el)
		var P := []
		for i in 18:
			var s := i / 17.0
			var a := TAU * k / 5.0 + 0.4
			var p := dr.lerp(o, minf(s * 3.0, 1.0)).lerp(o + yn * L * uz * clampf((s - 0.15) / 0.85, 0.0, 1.0), smoothstep(0.1, 0.35, s))
			var ay := (ys * cos(a) + ust * sin(a))
			var pr := smoothstep(0.72, 0.90, s) * (1.0 - smoothstep(0.92, 1.0, s) * lerpf(0.25, 0.95, kap)) if k < 5 else 0.0
			p += ay * (0.045 + 0.26 * pr * uz)
			var gv := (1.0 - ger) * (0.10 + 0.22 * sin(s * PI))                                     # gevşekken elin arkasından sarkar
			p += (UP * (-0.9 * sin(s * PI)) + ys * sin(s * 9.0 + k * 2.0 + el * 9.0) * 0.5 - yn * 0.6 * sin(s * PI)) * gv
			P.append(p)
		return P, func(k: int, s: float) -> float: return (0.036 if k < 5 else 0.022) * (1.0 - 0.55 * s), KB.tel_m(IPLK), func(el: float) -> float: return 1.0 - smoothstep(1.25, 1.42, el), 1.0, 6)
	pj.after(0.35, func():
		if not pj.live(c) or not is_instance_valid(tt) or not (ceset or pj.live(tt)):
			return
		_iplik_kesik(pj, son[0], d.cross(UP).normalized(), d)
		if ceset:
			tt.set_meta("kalbi_yok", true)   # bir bedenden tek kalp
		else:
			tt.take_hit(pj.inf(c, "kakuzu_kalp_calma", 4.0, {"knock": 6.0, "kind": "heavy", "bleed": 6.0, "hitstop": 0.2}))
		# anime: kalp ancak sökülebilecek kadar yıpranmış (ya da ölmüş) güçlü birinden alınır; sahibinin doğası kalple gelir
		var weak: bool = tt.get("dead") == true or (tt.get("hp") != null and tt.get("max_hp") != null and float(tt.hp) <= float(tt.max_hp) * 0.3)
		if weak and not tt is TrainingDummy:
			_cekirdek(pj, c, son[0], d)
		if c is Player:
			if tt is TrainingDummy:   # kuklanın kalbi yok (oyuncu bildirimi 2026-12-12)
				Combat.popup_text(tt.global_position + UP * 2.4, "Kuklanın kalbi yok", Color(0.9, 0.6, 0.6))
			elif weak:
				ClanMech.steal_heart(tt)
			else:
				Combat.popup_text(tt.global_position + UP * 2.4, "Kalp sökülemedi — önce yıprat (%30)", Color(0.9, 0.6, 0.6))
			pj.heal(c, c.max_hp * 0.1))
	Sfx.play("blade", c.global_position, 0.5)


## Stilize mühür çekirdeği: ipli elin avucunda çıkar, elle geri gelir, sırttaki yuvaya döner
static func _cekirdek(pj, c: Node3D, a: Vector3, d: Vector3) -> void:
	var n := KB.yontu("cekirdek", [Color("5A0A18"), Color("C6283A"), Color("FF9A7A")], Color("16080C"), Color("FFE9C8"), Color("FFC4A0"), 0.7)
	pj.scene_add(n, a)
	var kn := [n]
	var kc := [c]
	var tw := n.create_tween()
	tw.tween_method(func(el: float):
		var x = VFX.canli(kn)
		var y = VFX.canli(kc)
		if x == null or y == null:
			return
		var el2 := I.kemik(y, "RightHand", 0.7)
		var fd: Vector3 = y.face_dir()
		var sr := I.kemik(y, "UpperChest", 0.74) - fd * 0.17 + UP * 0.04
		var u := smoothstep(0.12, 0.62, el)
		var v := smoothstep(0.66, 1.0, el)
		var sg := fd.cross(UP)
		x.global_position = a.lerp(el2 + fd * 0.10, u).lerp(sr, v) + (sg * 0.55 + UP * 0.25) * sin(v * PI)
		var nb := maxf(0.0, sin(el * 17.0)) * 0.12
		x.global_basis = Basis(UP, el * 5.0) * Basis(Vector3.RIGHT, 0.4) * Basis.from_scale(Vector3.ONE * 1.35 * smoothstep(0.0, 0.10, el) * (1.0 + nb) * (1.0 - 0.75 * smoothstep(0.94, 1.08, el)))
		x.set_instance_shader_parameter("parla", nb * 4.0), 0.0, 1.10, 1.10)
	tw.tween_callback(func():
		n.queue_free()
		var y = VFX.canli(kc)
		if y != null:
			I.nokta(pj, I.kemik(y, "UpperChest", 0.74) - y.face_dir() * 0.2, 0.38, [Color("5A0A18"), Color("E0503C"), Color("FFE3C0")], 0.03, 0.02, 0.16, {"yildiz": 1.0}))


# ------------------------------------------------------------------ iplikli maske: omuz arkasında ipler üstünde eğik kalkar
const MASKE := {
	"katon": [[Color("5E1210"), Color("B8322A"), Color("F07A5A")], Color("120608"), Color("F2D7B0"), Color("E8543C")],
	"futon": [[Color("6E7672"), Color("C9CFC4"), Color("FAFBF2")], Color("16191A"), Color("6FA08C"), Color("FFFFFF")],
	"raiton": [[Color("1A2140"), Color("3E4F86"), Color("8FA6DC")], Color("06070F"), Color("E9F0FF"), Color("6D84C8")],
	"suiton": [[Color("16475E"), Color("2F8FB0"), Color("9ADCE6")], Color("061019"), Color("EAFBFF"), Color("5CC0D8")],
}


## döner: {n: düğüm, agiz: func() -> Vector3, ac: çene (0..1) kutusu}
static func _maske(pj, c: Node3D, side: float, ad: String, dur := 2.0) -> Dictionary:
	var m: Array = MASKE[ad]
	var n := Node3D.new()
	n.add_child(KB.yontu("maske_" + ad, m[0], m[1], m[2], m[3], 0.35))
	var cn: Node3D = null
	if ad != "futon":
		cn = Node3D.new()
		cn.position = Vector3(0, -0.20, 0.10)
		n.add_child(cn)
		var x := KB.yontu("cene_" + ad, m[0], m[1], m[2], m[3], 0.35)
		x.position = -cn.position
		cn.add_child(x)
	pj.scene_add(n, c.global_position + UP * 1.3)
	var kn := [n]
	var kc := [c]
	var kj := [cn]
	var R := {"n": n, "ac": 0.0, "tep": 0.0, "cen": cn}
	var d0: Vector3 = c.face_dir()
	var tw := n.create_tween()
	tw.tween_method(func(el: float):
		var x = VFX.canli(kn)
		var y = VFX.canli(kc)
		if x == null or y == null:
			return
		var fd: Vector3 = y.face_dir()
		var sg := fd.cross(UP).normalized()
		var by := I.boy(y) / 1.8
		var cik := _yogur(el / 0.30) * (1.0 - smoothstep(dur - 0.05, dur + 0.32, el))
		var sr := I.kemik(y, "UpperChest", 0.72) - fd * 0.16
		var ye: Vector3 = y.global_position + (sg * side * 0.92 - fd * 0.42 + UP * (2.18 + 0.05 * sin(el * 4.0))) * by
		var tp: float = R["tep"]
		R["tep"] = lerpf(tp, 0.0, 0.14)
		x.global_position = sr.lerp(ye, cik) - fd * 0.30 * tp + UP * 0.10 * tp
		x.global_basis = Basis(UP, atan2(-fd.x, -fd.z)) * Basis(Vector3.BACK, -side * lerpf(0.9, 0.24, cik)) * Basis(Vector3.RIGHT, lerpf(0.9, -0.10, cik) + 0.35 * tp) * Basis.from_scale(Vector3.ONE * maxf(0.03, 1.12 * cik) * by)
		var j = VFX.canli(kj) if cn != null else null
		if j != null:
			j.rotation.x = -0.50 * float(R["ac"]) if ad != "raiton" else 0.0
			j.position = Vector3(0, -0.20 - (0.10 if ad == "raiton" else 0.05) * float(R["ac"]), 0.10), 0.0, dur + 0.34, dur + 0.34)
	tw.tween_callback(n.queue_free)
	KB.teller(pj, dur + 0.33, 7, func(k: int, el: float) -> Array:              # sırttan maskenin kenarına kalın ve ince ipler
		var x = VFX.canli(kn)
		var y = VFX.canli(kc)
		if x == null or y == null:
			return []
		var fd: Vector3 = y.face_dir()
		var a := I.kemik(y, "UpperChest", 0.72) - fd * 0.10 + UP * 0.05 * sin(k * 2.0)
		var B: Basis = x.global_basis
		var q := TAU * k / 7.0 + 0.5
		var cek := 0.0
		if ad == "futon":
			cek = smoothstep(0.12, 0.32, el) * (1.0 - smoothstep(0.42, 0.52, el))         # yan ipler içeri çekilir
		var b: Vector3 = x.global_position + B * Vector3(cos(q) * 0.42 * (1.0 - 0.35 * cek), sin(q) * 0.50, 0.12)
		var L := a.distance_to(b)
		if L < 0.12:
			return []
		var yn := (b - a) / L
		var ys := yn.cross(UP).normalized()
		var P := []
		for i in 14:
			var s := i / 13.0
			var sal := 0.26 * sin(s * PI) * (1.0 - 0.8 * cek)
			P.append(a.lerp(b, s) + (ys * cos(q + s * 3.0) + UP * sin(q * 1.7 - s * 2.0)) * sal + (ys * sin(s * 11.0 + el * 6.0 + k) * 0.035) - fd * 0.22 * sin(s * PI))
		return P, func(k: int, s: float) -> float: return ([0.060, 0.030, 0.044, 0.024, 0.052, 0.028, 0.036][k]) * (1.0 - 0.45 * s), KB.tel_m(IPLK), Callable(), 1.0, 6)
	return R


static func _cagir(pj, c: Node3D, t: Node3D, side: float, vur: float) -> Vector3:   # öne eğilip omzunu maskeye açar
	var d: Vector3 = pj.fwd(c, t)
	var A := {"RightUpperArm": Vector3(-0.40, -0.80, 0.42), "RightLowerArm": Vector3(0.35, 0.10, 0.92)}
	var B := {"LeftUpperArm": Vector3(0.40, -0.80, 0.42), "LeftLowerArm": Vector3(-0.35, 0.10, 0.92)}
	var A2 := {"RightUpperArm": Vector3(-0.85, -0.45, -0.20), "RightLowerArm": Vector3(-0.60, -0.55, 0.55)}
	var B2 := {"LeftUpperArm": Vector3(0.85, -0.45, -0.20), "LeftLowerArm": Vector3(0.60, -0.55, 0.55)}
	J.poz(pj, c, 1.5, vur, [J.K(0.0, 0.25, 0, 18, A, B, LG.FIGHT), J.K(0.12, 0.42, 18 * side, 34, A, B, LG.LOW), J.K(vur, 0.46, -10 * side, 16, A2, B2, LG.LOW), J.K(vur + 0.10, 0.52, -14 * side, 24, A2, B2, LG.LOW), J.K(1.1, 0.40, -8 * side, 14, A2, B2, LG.LOW), J.K(1.5, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	return d


# ------------------------------------------------------------------ 095 Katon Zukokku
const KABUK_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
varying vec3 lp;
varying float cu;
""" + I.GUR + """
void vertex() {
	vec3 p = VERTEX * vec3(1.0, 1.0, 1.0);
	float n = ivn(normalize(VERTEX) * 3.4 + vec3(0.0, 0.0, TIME * 2.2));
	cu = n;
	VERTEX += NORMAL * (n - 0.45) * 0.42;
	VERTEX.z += max(VERTEX.z, 0.0) * 0.85 * (0.6 + n);       // arkaya akan eşitsiz kütle
	lp = normalize(p);
}
void fragment() {
	vec3 q = lp * 3.4 + vec3(0.0, 0.0, TIME * 2.2);
	float n = ivn(q) * 0.7 + ivn(q * 2.7 + 5.0) * 0.3;
	vec3 c = mix(vec3(0.09, 0.03, 0.035), vec3(0.24, 0.06, 0.05), smoothstep(0.52, 0.62, n));      // koyu kabuk
	float ya = smoothstep(0.44, 0.37, n);                                                      // kabuk yarıkları
	c = mix(c, vec3(0.93, 0.24, 0.04), ya);
	c = mix(c, vec3(1.0, 0.74, 0.22) * 1.2, smoothstep(0.36, 0.29, n));
	c = mix(c, vec3(1.0, 0.95, 0.75) * 1.25, smoothstep(0.27, 0.21, n));
	float ke = 1.0 - abs(dot(normalize(NORMAL), VIEW));
	c = mix(c, vec3(0.90, 0.22, 0.05), smoothstep(0.66, 0.80, ke) * 0.85);
	ALBEDO = c;
}
"""

const DIS_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
varying vec3 wn;
void vertex() { wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float is = dot(normalize(wn) * (FRONT_FACING ? 1.0 : -1.0), normalize(vec3(0.4, 0.8, 0.4))) * 0.5 + 0.5;
	vec3 c = mix(vec3(0.95, 0.42, 0.06), vec3(1.0, 0.78, 0.18), hd_sm(0.35, 0.45, is));
	c = mix(c, vec3(1.0, 0.96, 0.66) * 1.15, hd_sm(0.66, 0.74, is));
	ALBEDO = mix(c, vec3(0.80, 0.16, 0.04), smoothstep(0.22, 0.0, UV.x));
}
"""


static func _dis() -> MeshInstance3D:
	return I.mi(KB._tutam(), I.cached("klk_dis_m", func():
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = Game.sh(DIS_SH)
		return m))


static func _ates_kutle(s: float) -> Node3D:
	var n := Node3D.new()
	var g := I.mi(I.cached("klk_kure", func():
		var k: SphereMesh = SphereMesh.new()
		k.radius = 1.0
		k.height = 2.0
		k.radial_segments = 40
		k.rings = 24
		return k), I.cached("klk_kabuk_m", func():
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = Game.sh(KABUK_SH)
		return m))
	g.extra_cull_margin = 3.0
	n.add_child(g)
	for i in 3:                                                    # önünde üç sarı diş
		var a: float = [-0.62, 0.10, 0.70][i]
		var x := _dis()
		x.position = Vector3(sin(a) * 0.80, [0.18, -0.34, 0.24][i], -cos(a) * 0.82)
		x.basis = KB._yb(Vector3(-sin(a) * 0.35, [-0.35, 0.42, -0.35][i], -1.0), UP * [1.0, -1.0, 1.0][i]) * Basis.from_scale(Vector3(0.52, [0.95, 1.15, 0.85][i], 0.52))
		n.add_child(x)
	n.scale = Vector3.ONE * s
	return n


static func kakuzu_maske_katon(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 26.0)
	_cagir(pj, c, t, 1.0, 0.2)
	var R := _maske(pj, c, 1.0, "katon")
	c.create_tween().tween_method(func(v: float): R["ac"] = v, 0.0, 1.0, 0.18)
	var kn := [R["n"]]
	pj.after(0.2, func():
		var m = VFX.canli(kn)
		if not pj.live(c) or m == null:
			return
		var fd: Vector3 = c.face_dir()
		var from: Vector3 = m.global_position + fd * 0.6 - UP * 0.35
		R["tep"] = 1.0
		KB.diller(pj, 14, 0.30, func(i: int, el: float) -> Array:                       # ağızdan taşan ilk alev
			var f := i * 2.4
			var u := el / 0.30
			var yn := (fd + (fd.cross(UP) * cos(f) + UP * sin(f)) * 0.55).normalized()
			return [Transform3D(KB._yb(yn, UP) * Basis.from_scale(Vector3(1.0, 0.8 + 0.9 * u, 1.0) * (1.0 - 0.5 * u)), from + yn * 0.6 * u), fposmod(f, 1.0), 1.0 - u])
		var g := _ates_kutle(1.15)
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 34.0, g, pj.inf(c, "kakuzu_maske_katon", 2.2, {"knock": 16.0, "launch": 4.0, "kind": "heavy", "element": "katon", "burn": 4.0}), tt, false, 1.6, func(p: Vector3, _h):
			_zukokku(pj, p, fd)
			pj.hit(c, p, 6.0, pj.inf(c, "kakuzu_maske_katon", 0.8, {"knock": 10.0, "launch": 4.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
			pj.shake(0.8))
		pr.radius = 1.2
		g.scale = Vector3.ONE * 0.3
		g.create_tween().tween_property(g, "scale", Vector3.ONE * 1.15, 0.12)
		var kp := [pr]
		KB.diller(pj, 30, 0.95, func(i: int, el: float) -> Array:                       # geride kopan alev etekleri
			var q = VFX.canli(kp)
			var z := el - 0.022 * i
			if z < 0.0 or z > 0.26:
				return SU._gizli()
			var ad := "e%d" % i
			if not R.has(ad):
				if q == null:
					return SU._gizli()
				R[ad] = [q.global_position, q.vel.normalized()]
			var v: Vector3 = R[ad][1]
			var f := i * 2.4
			var yan := (v.cross(UP) * cos(f) + UP * sin(f)).normalized()
			return [Transform3D(KB._yb(-v + yan * 0.45 + UP * 0.3, UP) * Basis.from_scale(Vector3(1.3, 1.5, 1.3) * (1.0 - z * 2.4)), (R[ad][0] as Vector3) + yan * (0.55 + z) + UP * z * 1.2), fposmod(f, 1.0), 1.0 - z / 0.26]))
	pj.after(0.85, func(): c.create_tween().tween_method(func(v: float): R["ac"] = v, 1.0, 0.0, 0.3) if is_instance_valid(c) else null)
	Sfx.play("fire", c.global_position, 0.7)


static func _zukokku(pj, p: Vector3, d: Vector3) -> void:   # dişler yana açılır, kabuk yırtılır; geride kısa siyah is kıvrımı
	var sg := d.cross(UP).normalized()
	var yer: Vector3 = pj.gp(p)
	for i in 3:
		var w: float = [-1.0, 0.12, 1.0][i]
		var x := _dis()
		I.koy(pj, x, p)
		var kx := [x]
		var tw := x.create_tween()
		tw.tween_method(func(u: float):
			var y = VFX.canli(kx)
			if y == null:
				return
			var e := 1.0 - pow(1.0 - u, 3.0)
			var yn := d.slerp((sg * w + UP * (0.45 if i != 1 else 1.3)).normalized(), 0.25 + 0.75 * e)
			y.global_basis = KB._yb(yn, d) * Basis.from_scale(Vector3(1.0, 1.6 + 2.6 * e, 1.0) * (1.0 - smoothstep(0.45, 1.0, u)))
			y.global_position = p + yn * 1.0 * e, 0.0, 1.0, 0.48)
		tw.tween_callback(x.queue_free)
	KB.diller(pj, 52, 0.85, func(i: int, el: float) -> Array:
		var f := i * 2.39996
		var hh := fposmod(i * 0.618, 1.0)
		var u := el / (0.50 + 0.35 * hh)
		if u > 1.0:
			return SU._gizli()
		var e := 1.0 - pow(1.0 - u, 3.0)
		var yn := Vector3(cos(f), 0.15 + 1.1 * hh, sin(f)).normalized()
		var o := p.lerp(yer + UP * 0.3, 0.5 * (1.0 - hh)) + yn * (0.6 + 3.1 * e) * (0.75 + 0.4 * sin(i * 1.9))
		return [Transform3D(KB._yb(yn.lerp(UP, 0.5 * u), d) * Basis(UP, f) * Basis.from_scale(Vector3(2.5, 2.4 + 1.2 * e, 2.5) * (1.0 - 0.5 * u)), o), 0.12 + 0.88 * fposmod(f * 0.71, 1.0), 1.0 - smoothstep(0.3, 1.0, u)])
	pj.after(0.22, func():
		KB.teller(pj, 1.35, 4, func(k: int, el: float) -> Array:                       # is kıvrımı
			var P := []
			var a := k * 1.7 + 0.4
			for i in 15:
				var s := i / 14.0
				var h := s * (0.7 + 1.9 * (1.0 - exp(-el * 2.5))) + 0.5 * el
				var r := 0.25 + 0.55 * s * (0.4 + el * 0.7)
				P.append(yer + Vector3(cos(a), 0, sin(a)) * 0.7 + Vector3(cos(a + s * 5.0 + el * 1.6), 0, sin(a + s * 5.0 + el * 1.6)) * r + UP * (0.3 + h))
			return P, func(_k: int, s: float) -> float: return 0.11 * sin(clampf(s * 0.9 + 0.08, 0.0, 1.0) * PI), KB.tel_m([Color("0B090A"), Color("1C1718"), Color("463430")]), func(el: float) -> float: return 1.0 - smoothstep(0.15, 0.95, el), 1.0, 7))
	I.leke(pj, yer, 3.6, [Color("0E0A09"), Color("231713"), Color("43281C")], 0.12, 4.0, 1.0)
	Sfx.play("boom", p, 0.7)


# ------------------------------------------------------------------ 096 Fūton Atsugai
const RUZ_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.4);
uniform vec3 c1 : source_color = vec3(0.7);
uniform vec3 c2 : source_color = vec3(1.0);
varying float al;
varying float no;
""" + I.GUR + """
void vertex() { al = COLOR.a; no = COLOR.r; }
void fragment() {
	float v = abs(fract(UV.y * 2.0) * 2.0 - 1.0);
	float n = ivn(vec3(UV.x * 7.0 - TIME * 6.0, UV.y * 9.0, no * 23.0));
	float e = v * 0.65 + n * 0.55 - smoothstep(0.72, 1.0, UV.x) * 0.6 - smoothstep(0.10, 0.0, UV.x) * 0.5;
	float a = smoothstep(0.42, 0.50, e);
	if (a * al < 0.02) { discard; }
	vec3 c = mix(c0, c1, smoothstep(0.46, 0.56, e));
	c = mix(c, c2 * 1.1, smoothstep(0.80, 0.90, e));
	ALBEDO = c;
	ALPHA = a * al * mix(0.55, 0.92, smoothstep(0.55, 0.85, e));
}
"""
const RUZ := [Color("4E8276"), Color("A9D8C6"), Color("F6FFF8")]


static func kakuzu_maske_futon(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var d := _cagir(pj, c, t, -1.0, 0.45)
	var R := _maske(pj, c, -1.0, "futon")
	var kn := [R["n"]]
	pj.after(0.45, func():
		var m = VFX.canli(kn)
		if not pj.live(c) or m == null:
			return
		R["tep"] = 1.0
		var o: Vector3 = m.global_position + d * 0.45 - UP * 0.36
		var ye: Vector3 = pj.gp(c.global_position + d * 9.0)
		var sg := d.cross(UP).normalized()
		var hd := (ye + UP * 1.3 - o).normalized()
		var ys := hd.cross(UP).normalized()
		var ust := ys.cross(hd)
		var rm: Material = I.cached("klk_ruz_m", func(): return Y._mal(RUZ_SH, "klk_ruz", RUZ))
		KB.teller(pj, 0.82, 7, func(k: int, el: float) -> Array:                      # dar boğum → boş merkezli, açılan burgu
			var u1 := 1.0 - pow(1.0 - clampf((el - 0.012 * k) / 0.34, 0.0, 1.0), 2.0)
			var u0 := smoothstep(0.28, 0.80, el)
			if u1 - u0 < 0.03:
				return []
			var svr := smoothstep(0.42, 0.82, el) * (1.0 if k < 4 else 0.0)                    # üst şeritler yana savrulur
			var P := []
			for i in 26:
				var s := lerpf(u0, u1, i / 25.0)
				var bg := 0.30 * exp(-pow((s - 0.07) / 0.05, 2.0))                            # ağızdaki sıkı boğum
				var r := 0.16 + bg * 0.5 + 4.3 * pow(s, 1.55) * (0.88 + 0.12 * sin(k * 2.0))
				var a := TAU * k / 7.0 + 0.25 * sin(k * 5.0) + s * 7.5 - el * 13.0
				var q := (ys * cos(a) + ust * sin(a)) * r
				var p := o + hd * s * 19.5 + q
				p += sg * (1.0 if sin(k * 2.7) > 0.0 else -1.0) * svr * svr * 3.0 * s + UP * svr * 0.8 * s
				var g: float = ye.y - 0.4
				p.y = maxf(p.y, g + 0.45)
				P.append(p)
			return P, func(k: int, s: float) -> float: return (0.22 + 1.25 * s) * [1.0, 0.55, 0.85, 0.42, 1.1, 0.6, 0.75][k], rm, func(el: float) -> float: return 1.0 - smoothstep(0.55, 0.82, el), 0.30, 8)
		I.nokta(pj, o + hd * 0.3, 0.55, RUZ, 0.02, 0.03, 0.10, {"yildiz": 1.0, "a": 0.8})
		for i in 3:                                                                 # tabanda yassı basınç izi
			var q: Vector3 = pj.gp(c.global_position + d * (4.5 + 5.0 * i) + sg * [0.0, 1.2, -1.0][i])
			pj.after(0.06 + 0.07 * i, func():
				I.leke(pj, q, 0.55 + 0.25 * i, [Color("8A5F44"), Color("B07C58"), Color("D6A47C")], 0.10, 0.7, 0.6, d * (1.6 + 0.4 * i))
				LazyFx.g("KapiV2")._alcak_toz(pj, q, 5, 1.6 + 0.6 * i, 0.7))
		Combat.hit_zone(c, c.global_position, d, 20.0, 30.0, 4.0, pj.inf(c, "kakuzu_maske_futon", 2.2, {"knock": 22.0, "launch": 5.0, "kind": "heavy", "element": "fuuton", "bleed": 2.0}))
		pj.shake(0.8))
	Sfx.play("wind", c.global_position, 0.7)


# ------------------------------------------------------------------ 097 Raiton Gian
const GIAN_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform float zikzak = 5.5;
varying float al;
""" + I.GUR + """
void vertex() { al = COLOR.a; }
float zk(float x) { return abs(fract(x) * 2.0 - 1.0) * 2.0 - 1.0; }
void fragment() {
	float y = UV.y * 2.0 - 1.0;
	float f = floor(TIME * 24.0);
	float k = zk(UV.x * zikzak + ih(vec3(f, 1.0, 2.0)) * 0.35) * 0.44 + (ih(vec3(floor(UV.x * zikzak * 4.0), f, 3.0)) - 0.5) * 0.22;
	float dis = 0.80 + 0.20 * zk(UV.x * zikzak * 2.3 + 0.3);                     // kırıklı dış kenar
	float e = abs(y) / dis;
	if (e > 1.0 || al < 0.02) { discard; }
	vec3 c = mix(vec3(0.035, 0.045, 0.13), vec3(0.10, 0.15, 0.42), smoothstep(0.55, 0.80, e));      // koyu kalın omurga
	c = mix(c, vec3(0.36, 0.58, 1.0) * 1.1, smoothstep(0.84, 0.90, e));
	float z = abs(y - k);
	c = mix(c, vec3(0.42, 0.66, 1.0) * 1.2, smoothstep(0.26, 0.16, z));
	c = mix(c, vec3(0.97, 0.99, 1.0) * 1.35, smoothstep(0.13, 0.08, z));                 // içindeki beyaz zikzak
	ALBEDO = c;
	ALPHA = al;
}
"""


static func _gian_m(zz: float) -> ShaderMaterial:
	return I.cached("klk_gian%d" % int(zz * 10), func():
		var m: ShaderMaterial = Y._mal(GIAN_SH, "klk_gian", RUZ)
		m.set_shader_parameter("zikzak", zz)
		return m)


static func kakuzu_maske_raiton(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 30.0)
	_cagir(pj, c, t, 1.0, 0.45)
	var R := _maske(pj, c, 1.0, "raiton")
	c.create_tween().tween_method(func(v: float): R["ac"] = v, 0.0, 1.0, 0.40)              # dişler arasında yarık gerilir
	var kn := [R["n"]]
	var yarik := I.serit(pj, 0.47, 0.22, RUZ, func(u: float) -> Array:
		var m = VFX.canli(kn)
		if m == null or u < 0.35:
			return []
		var B: Basis = m.global_basis
		var o: Vector3 = m.global_position + B * Vector3(0, -0.27, -0.24)
		var P := []
		for i in 9:
			P.append(o + B.x * (i / 8.0 - 0.5) * 0.50 * smoothstep(0.35, 0.7, u))
		return P)
	yarik.material_override = _gian_m(2.0)
	pj.after(0.45, func():
		var m = VFX.canli(kn)
		if not pj.live(c) or m == null:
			return
		R["tep"] = 1.0
		var from: Vector3 = m.global_position - UP * 0.30
		var d: Vector3 = pj.aim_at(c, tt, from)
		var ys := d.cross(UP).normalized()
		var ust := ys.cross(d)
		var x := I.serit(pj, 0.46, 1.05, RUZ, func(u: float) -> Array:
			var on := clampf(u / 0.16, 0.0, 1.0)
			var ke := 1.0 - smoothstep(0.52, 1.0, u)                                        # ışın uçtan geri kesilir
			var L := 26.0 * minf(on, ke)
			if L < 0.4:
				return []
			var P := []
			for i in 27:
				var s := i / 26.0
				var q := s * L
				P.append(from + d * q + (ys * sin(q * 1.9 + 1.0) + ust * sin(q * 1.3)) * 0.10 * minf(q, 1.0))
			return P, {"incel": 0.55})
		x.material_override = _gian_m(9.0)
		I.nokta(pj, from + d * 0.4, 0.75, [Color("141B44"), Color("5E8CFF"), Color("FFFFFF")], 0.02, 0.05, 0.12, {"yildiz": 1.0})
		for i in 5:                                                                     # omurgadan kopan az sayıda koyu dal
			var q := 3.0 + i * 4.6
			_catal(pj, from + d * q, (ys * (1.0 if i % 2 == 0 else -1.0) + d * 0.8 + ust * sin(i * 2.1) * 0.5).normalized(), 1.5, 0.05 + 0.02 * i, 0.30)
		var L2 = Combat.hit_zone(c, from - UP * 1.9, d, 26.0, 8.0, 2.0, pj.inf(c, "kakuzu_maske_raiton", 2.4, {"knock": 12.0, "kind": "heavy", "element": "raiton", "stun": 1.0}))
		if L2 is Array:
			for e in L2.slice(0, 5):
				if is_instance_valid(e):                                                      # doğrulanan her temasta yan çatal
					var p: Vector3 = e.global_position + UP * I.boy(e) * 0.6
					_catal(pj, p, (ys + ust * 0.5).normalized(), 1.9, 0.0, 0.42)
					_catal(pj, p, (-ys * 0.6 + ust + d * 0.4).normalized(), 1.3, 0.05, 0.34)
		pj.shake(0.6))
	Sfx.play("thunder", c.global_position, 1.0)


static func _catal(pj, p: Vector3, y: Vector3, L: float, en: float, dur: float) -> void:
	var yn := y.cross(UP)
	yn = yn.normalized() if yn.length() > 0.05 else Vector3.RIGHT
	var f := randf() * 9.0
	pj.after(maxf(0.01, en), func():
		var x := I.serit(pj, dur, 0.34, RUZ, func(u: float) -> Array:
			var a := clampf(u / 0.18, 0.0, 1.0)
			var b := smoothstep(0.35, 1.0, u)
			if a - b < 0.04:
				return []
			var P := []
			for i in 8:
				var s := lerpf(b, a, i / 7.0)
				P.append(p + y * L * s + yn * 0.30 * (1.0 if i % 2 == 0 else -1.0) * sin(s * PI + 0.3) * (0.6 + 0.4 * sin(f + i)))
			return P)
		x.material_override = _gian_m(3.0))


# ------------------------------------------------------------------ 098 Suiton Mizu Kiba
const SUDIS_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
varying vec3 wn;
""" + I.GUR + """
void vertex() { wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; }
void fragment() {
	float is = dot(normalize(wn) * (FRONT_FACING ? 1.0 : -1.0), normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	float ak = ivn(vec3(UV.x * 9.0 + TIME * 7.0, UV.y * 7.0, 1.0));
	vec3 c = mix(vec3(0.03, 0.20, 0.34), vec3(0.09, 0.47, 0.67), smoothstep(0.32, 0.42, is + (ak - 0.5) * 0.3));
	c = mix(c, vec3(0.40, 0.80, 0.90), smoothstep(0.62, 0.70, is + (ak - 0.5) * 0.4));
	float sar = fract(UV.y * 3.0 + UV.x * 2.2 - TIME * 2.6 + (ak - 0.5) * 0.25);                                             // gövdeye dolanan akış bantları
	c = mix(c, vec3(0.02, 0.13, 0.27), smoothstep(0.55, 0.62, sar) * smoothstep(0.92, 0.84, sar) * 0.85);
	c = mix(c, vec3(0.88, 0.98, 1.0), smoothstep(0.10, 0.14, sar) * smoothstep(0.24, 0.20, sar));
	c = mix(c, vec3(0.96, 1.0, 1.0) * 1.1, clamp(smoothstep(0.86, 0.90, is) + smoothstep(0.66, 0.84, UV.x) * step(0.42, ak), 0.0, 1.0));       // uç köpüğü
	if (ak < smoothstep(0.22, 0.0, UV.x) * 0.75) { discard; }                                                          // boyun arkada kopar
	ALBEDO = c;
}
"""


static func _su_dis() -> ArrayMesh:   # -Z'ye uçar: ince boyun, şişen gövde, öne-aşağı bakan kavisli uç
	return I.cached("klk_sudis", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var H := []
		for i in 19:
			var s := i / 18.0
			var o := Vector3(0, 0.42 * sin(s * 2.7) - 0.55 * pow(s, 4.0), lerpf(2.1, -1.15, s))
			var r := 0.055 + 0.42 * pow(sin(clampf((s - 0.18) / 0.82, 0.0, 1.0) * PI * 0.94 + 0.02), 1.5) if s > 0.18 else lerpf(0.015, 0.055, s / 0.18)
			if s > 0.72:
				r *= 1.0 - pow((s - 0.72) / 0.28, 1.6) * 0.97
			H.append([o, r])
		for i in 18:
			for j in 12:
				var F := func(a: int, b: int) -> void:
					var an := TAU * b / 12.0
					var n := Vector3(cos(an), sin(an), 0)
					st.set_normal(n)
					st.set_uv(Vector2(a / 18.0, b / 12.0))
					st.add_vertex((H[a][0] as Vector3) + n * float(H[a][1]) * Vector3(0.72, 1.0, 1.0))
				for w in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j], [i + 1, j + 1], [i, j + 1]]:
					F.call(w[0], w[1])
		return st.commit())


static func kakuzu_maske_suiton(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 26.0)
	_cagir(pj, c, t, 1.0, 0.45)
	var R := _maske(pj, c, 1.0, "suiton")
	var kn := [R["n"]]
	var sm: Material = I.cached("klk_sudis_m", func():
		var m := ShaderMaterial.new()
		m.shader = Shader.new()
		m.shader.code = Game.sh(SUDIS_SH)
		return m)
	var su := I.mi(I.cached("klk_su_yatak", func():                                  # alt çenede biriken su
		var k: SphereMesh = SphereMesh.new()
		k.radius = 0.5
		k.height = 1.0
		k.radial_segments = 20
		k.rings = 10
		return k), sm)
	(R["n"] as Node3D).add_child(su)
	su.position = Vector3(0, -0.42, -0.20)
	su.scale = Vector3(0.01, 0.01, 0.01)
	var ts := su.create_tween()
	ts.tween_property(su, "scale", Vector3(0.54, 0.24, 0.46), 0.40).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	ts.tween_property(su, "scale", Vector3(0.34, 0.12, 0.30), 0.32)
	ts.tween_property(su, "scale", Vector3(0.01, 0.01, 0.01), 0.2)
	c.create_tween().tween_method(func(v: float): R["ac"] = v, 0.0, 0.55, 0.35)
	for k in 3:
		pj.after(0.45 + k * 0.15, func():
			var m = VFX.canli(kn)
			if not pj.live(c) or m == null:
				return
			R["tep"] = 0.7
			var from: Vector3 = m.global_position - UP * 0.30 + c.face_dir() * 0.4
			var dr: Vector3 = pj.aim_at(c, tt, from).rotated(UP, (k - 1) * 0.12)
			var n := Node3D.new()
			var g := I.mi(_su_dis(), sm)
			g.scale = Vector3(0.95, 0.95, 0.2)
			g.rotation.z = (k - 1) * -0.55
			n.add_child(g)
			g.create_tween().tween_property(g, "scale", Vector3(0.95, 0.95, 1.05), 0.12)
			var pr = pj.shot(c, from, dr, 34.0, n, pj.inf(c, "kakuzu_maske_suiton", 0.9, {"knock": 9.0, "kind": "heavy", "element": "suiton"}), tt, false, 1.2, func(p: Vector3, _h):
				_kopuk(pj, p, dr))
			pr.radius = 0.5)
	Sfx.play("water", c.global_position, 0.9)


static func _kopuk(pj, p: Vector3, d: Vector3) -> void:   # uç yassılaşır, iki yandan köpük püskürür
	var sg := d.cross(UP).normalized()
	var T := []
	for i in 22:
		var w := -1.0 if i % 2 == 0 else 1.0
		T.append([(sg * w * randf_range(0.8, 1.3) + UP * randf_range(-0.15, 0.75) - d * randf_range(0.0, 0.35)) * randf_range(3.0, 6.5), randf_range(0.10, 0.24)])
	KB._damlalar(pj, [Color("1C6E90"), Color("8FD8E6"), Color("FFFFFF")], 22, 0.55, func(i: int, el: float) -> Array:
		var v: Vector3 = T[i][0]
		var q := p + v * (1.0 - exp(-el * 3.0)) / 3.0 * 1.4 + Vector3.DOWN * 6.0 * el * el
		var s: float = float(T[i][1]) * (1.0 - smoothstep(0.25, 0.55, el))
		return [Transform3D(KB._yb(v + Vector3.DOWN * 9.0 * el, d) * Basis.from_scale(Vector3(s, s * 1.8, s)), q), 0.5, 1.0])
	var x: MultiMeshInstance3D = I.suru(pj, I.cached("klk_yassi", func():
		var k: SphereMesh = SphereMesh.new()
		k.radius = 0.5
		k.height = 1.0
		k.radial_segments = 18
		k.rings = 8
		return k), RUZ, 1, 0.22, func(_i: int, u: float) -> Array:
		var e := 1.0 - pow(1.0 - u, 2.0)
		return [Transform3D(KB._yb(d, sg) * Basis.from_scale(Vector3(0.5 + 0.9 * e, 0.5 * (1.0 - e) + 0.05, 0.6 + 1.9 * e) * (1.0 - smoothstep(0.6, 1.0, u))), p), 0.5, 1.0])
	x.material_override = I.cached("krb_dml_su", func(): return Y._mal(KB.DAMLA_SH, "krb_damla", [Color("1C6E90"), Color("8FD8E6"), Color("FFFFFF")]))
	I.leke(pj, pj.gp(p), 1.0, [Color("20323C"), Color("33505E"), Color("5C8494")], 0.1, 2.2, 0.8, sg * 0.8)
	Sfx.play("water", p, 1.2, 0.6)
