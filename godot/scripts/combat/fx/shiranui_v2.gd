class_name ShiranuiV2
## Shiranui (klan 264-274). Senbon: keskin tek uç, ince metal gövde, kısacık koyu arka iz; uç hep rotaya paralel.
## Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const PAL := [Color("394251"), Color("8897A5"), Color("E9F4FD")]
const KOYU := [Color("141922"), Color("262D39"), Color("556172")]
const DUGUM := [Color("2B5C86"), Color("7FC4EC"), Color("F2FBFF")]

const IGNE_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
""" + I.RENK + """
instance uniform float koyu = 0.0;
instance uniform float isik = 0.0;
varying float boyu;
varying vec3 wn;
void vertex() {
	boyu = UV.x;
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}
void fragment() {
	float ust = wn.y * 0.5 + 0.5;
	vec3 col = mix(c0, c1, smoothstep(0.15, 0.65, ust));
	col = mix(col, c2, smoothstep(0.55, 0.95, ust) * 0.8 + smoothstep(0.72, 1.0, boyu) * 0.7);
	float pr = smoothstep(0.16, 0.0, abs(fract(TIME * 1.7) * 1.6 - 0.3 - boyu));
	col += c2 * pr * 0.5 * (1.0 - koyu);
	col = mix(col, c0 * 0.35, koyu * 0.85);
	ALBEDO = mix(col, c2 * 1.3, isik);
}
"""

const KUYRUK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
void fragment() {
	float y = 1.0 - abs(UV.y - 0.5) * 2.0;
	ALBEDO = mix(c0 * 0.5, c0, UV.x);
	ALPHA = pow(1.0 - UV.x, 1.5) * smoothstep(0.0, 0.5, y) * 0.75;
}
"""


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func _bk(d: Vector3) -> Basis:   # uç (-Z) d yönüne
	var z := d.normalized() if d.length() > 0.001 else Vector3.DOWN
	return Basis.looking_at(z, UP if absf(z.y) < 0.98 else Vector3.RIGHT)


static func ses(p: Vector3, t := 1.0, g := 1.0) -> void:   # ince çelik + kısa nefes
	Sfx.play("throw_kunai", p, 1.75 * t, g)


## Ucu keskin, ortası dolgun, kuyruğu incelen altı köşe iğne: uç -Z'de, boy L
static func igne_mesh() -> ArrayMesh:
	return I.cached("shr_igne", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var P = [[0.30, 0.003], [0.27, 0.010], [0.05, 0.0135], [-0.16, 0.012], [-0.34, 0.0]]
		for i in 4:
			for k in 6:
				for q in [[0, 0], [1, 1], [0, 1], [0, 0], [1, 0], [1, 1]]:
					var p = P[i + q[0]]
					var a = TAU * (k + q[1]) / 6.0
					st.set_normal(Vector3(cos(a), sin(a), 0))
					st.set_uv(Vector2((0.30 - p[0]) / 0.64, 0))
					st.add_vertex(Vector3(cos(a) * p[1], sin(a) * p[1], p[0]))
		return st.commit())


static func mat() -> ShaderMaterial:
	return I.cached("shr_mat", func(): return Y._mal(IGNE_SH, "shr_igne", PAL))


static func igne(iz := true, koyu := 0.0) -> Node3D:
	var r = Node3D.new()
	var m = I.mi(igne_mesh(), mat())
	r.add_child(m)
	m.set_instance_shader_parameter("koyu", koyu)
	if iz:   # kısacık koyu arka iz: çapraz iki ince yaprak
		for k in 2:
			var t = I.mi(I.cached("shr_kuyruk", func():
				var st = SurfaceTool.new()
				st.begin(Mesh.PRIMITIVE_TRIANGLES)
				for q in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
					st.set_uv(Vector2(q[0], q[1]))
					st.add_vertex(Vector3((q[1] - 0.5) * lerpf(0.030, 0.008, q[0]), 0, 0.22 + q[0] * 0.75))
				return st.commit()), I.cached("shr_kmat", func(): return Y._mal(KUYRUK_SH, "shr_kuyruk", PAL)))
			r.add_child(t)
			t.rotation.z = k * PI * 0.5
	return r


static func atis(pj, c: Node3D, from: Vector3, dir: Vector3, info: Dictionary, hedef: Node3D = null, degince := Callable(), hiz := 60.0, koyu := 0.0) -> Projectile:
	var on = func(p, h):
		if degince.is_valid():
			degince.call(p, h)
		if h != null and is_instance_valid(h) and pj.live(h):
			sapla(pj, h, p, dir, 0.9)
		else:
			I.sac(pj, I.kiymik_mesh(), PAL, p, 3, 2.4, 0.2, 0.035, {"yon": -dir, "dus": 6.0})
	var pr = pj.shot(c, from, dir, hiz, igne(true, koyu), info, hedef, false, 1.0, on)
	pr.radius = 0.25
	return pr


## İğne bedende kalır: uç içeride, gövde atış hattında; kısa titrer
static func sapla(pj, h: Node3D, p: Vector3, dir: Vector3, kal: float, titre := 1.0) -> Node3D:
	var n = igne(false)
	h.add_child(n)
	var g: Vector3 = p
	var eks: Vector3 = h.global_position + UP * clampf(p.y - h.global_position.y, 0.3, I.boy(h) * 0.86)
	g = eks - _duz(dir) * 0.16 * ClanJutsu.body_scale(h)
	n.global_transform = Transform3D(_bk(dir), g - dir.normalized() * 0.10)
	var b0: Basis = n.basis
	var kn := [n]
	var tw = n.create_tween()
	tw.tween_method(func(u: float):
		var x = VFX.canli(kn)
		if x != null:
			x.basis = b0 * Basis(Vector3.RIGHT, sin(u * 70.0) * 0.16 * titre * (1.0 - u) * (1.0 - u)), 0.0, 1.0, 0.35)
	tw.tween_interval(maxf(0.05, kal - 0.35))
	tw.tween_callback(n.queue_free)
	return n


static func agiz(c: Node3D) -> Vector3:
	var IV = LazyFx.g("IntonV2")
	return IV.goz(c) - UP * 0.085 * IV.bs(c) + IV.on(c) * 0.07 * IV.bs(c)


static func basla(c: Node3D, yan: float) -> void:   # yalnız başın küçük oynaması
	var o = Y._ov(c)
	if o != null:
		o.hit_react(Vector3(yan, 0, -0.3), 0.40, 0, yan)


## Atış anındaki parıltı: 0 dört kollu, 1 yatık uzun, 2 kısa çapraz çizik
static func parla(pj, p: Vector3, d: Vector3, tur: int) -> void:
	if tur == 0:
		I.nokta(pj, p, 0.17, PAL, 0.02, 0.02, 0.10, {"yildiz": 1.0})
	elif tur == 1:
		var x := d.cross(UP).normalized()
		LazyFx.g("IntonV2").ciz(pj, p - x * 0.20 + d * 0.05, p + x * 0.20 + d * 0.10, 0.13, 0.035, PAL)
		I.nokta(pj, p, 0.08, PAL, 0.02, 0.02, 0.08)
	else:
		var x := (d.cross(UP) + UP * 1.4).normalized()
		LazyFx.g("IntonV2").ciz(pj, p - x * 0.13, p + x * 0.15, 0.12, 0.030, PAL)
		LazyFx.g("IntonV2").ciz(pj, p - d * 0.05, p + d * 0.75, 0.10, 0.022, PAL)


# ================================================================== 264 Fukibari
static func shiranui_fukibari(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.5)
	var id = "shiranui_fukibari"
	var tt = pj.tg(c, t, 22.0)
	var d: Vector3 = pj._face(c, tt)
	var cw = weakref(c)
	for k in 3:
		pj.after(k * 0.1, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x := d.cross(UP).normalized()
			var ko: float = [-1.0, 1.0, 0.0][k]   # dudağın sol kenarı, sağ kenarı, ortası
			basla(cc, 0.10 * ko + 0.02)
			var m: Vector3 = agiz(cc) + x * ko * 0.028
			atis(pj, cc, m + d * 0.12, pj.aim_at(cc, tt, m), pj.inf(cc, id, 0.5, {"knock": 0.5, "kind": "light", "bleed": 1.5, "hitstop": 0.02, "pierce_guard": true}), tt)
			parla(pj, m + d * 0.10, d, k)
			Y._toz(pj, m + d * 0.10, 0.10, 0.18, d * 0.25, PAL, 0.45)   # dudaktan çıkan kısa nefes
			ses(m, 1.0 + 0.08 * k, 0.8))


# ================================================================== iğne kümesi: fn(i, el) -> Transform3D ya da null (gizli)
static func kume(pj, n: int, dur: float, fn: Callable) -> void:
	var mm = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = igne_mesh()
	mm.instance_count = n
	var x = MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = mat()
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	x.extra_cull_margin = 40.0
	pj.get_tree().current_scene.add_child(x)
	x.global_transform = Transform3D.IDENTITY
	var yok := Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), Vector3.DOWN * 900.0)
	var g = func(el: float):
		for i in n:
			var r = fn.call(i, el)
			mm.set_instance_transform(i, yok if r == null else r)
	g.call(0.0)
	var tw = x.create_tween()
	tw.tween_method(g, 0.0, dur, dur)
	tw.tween_callback(x.queue_free)


# ================================================================== 265 Senbon Ame
static func shiranui_senbon_ame(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var id = "shiranui_senbon_ame"
	var tt = pj.tg(c, t, 22.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "throw", 1.4)
	var cw = weakref(c)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 9.0)
	var R := 3.0
	var h0: Vector3 = pj.hand_pos(c)
	var tepe := at.lerp(h0, 0.25) + UP * 8.6
	Sfx.play("whoosh", c.global_position, 1.6)
	ses(h0, 0.8)
	parla(pj, h0, UP, 0)
	var N := 54
	var T = []
	for i in N:
		var a = randf() * TAU
		var r = sqrt(randf()) * R
		var yer: Vector3 = pj.gp(at + Vector3(cos(a) * r, 0, sin(a) * r))
		T.append({"yer": yer, "ust": tepe + (yer - at) * 0.75 + UP * randf_range(-0.5, 0.7), "de": Vector3(cos(i * 2.4), sin(i * 2.4) * 0.5, sin(i * 2.4)) * 0.05 * sqrt(i % 12), "g": randf_range(0.0, 0.05), "in": 0.34 + 0.42 * float(i) / N, "eg": Vector3(randf_range(-0.16, 0.16), 0, randf_range(-0.16, 0.16)), "s": false})
	kume(pj, N, 1.75, func(i: int, el: float):
		var q: Dictionary = T[i]
		var e = el - q["g"]
		if e < 0.0:
			return null
		if e < 0.30:   # tek demet hâlinde yükselir; tepede çiçek gibi açılır
			var u = 1.0 - pow(1.0 - e / 0.30, 1.8)
			var p: Vector3 = (h0 + q["de"]).lerp(tepe + q["de"] * 3.0, u)
			p = p.lerp(q["ust"], smoothstep(0.62, 1.0, u))
			return Transform3D(_bk((tepe - h0).normalized().lerp(((q["ust"] as Vector3) - tepe).normalized() * 0.8 + UP * 0.3, smoothstep(0.6, 1.0, u))), p)
		var yo: Vector3 = ((q["ust"] as Vector3) - tepe).normalized()
		if e < q["in"]:   # tepede yatık dönen iğne: ucu aşağı dönmeye başlar
			var u = (e - 0.30) / maxf(0.01, q["in"] - 0.30)
			return Transform3D(_bk((yo + UP * 0.2).lerp(yo * 0.7 + Vector3.DOWN * 0.8, u)), (q["ust"] as Vector3) + yo * 0.25 * u)
		var f = (e - q["in"]) / 0.20
		var bas_: Vector3 = (q["ust"] as Vector3) + yo * 0.25
		var son: Vector3 = (q["yer"] as Vector3) + UP * 0.16
		if f < 1.0:   # düştükçe dikleşir
			return Transform3D(_bk((yo * 0.7 + Vector3.DOWN * 0.8).lerp(Vector3.DOWN + q["eg"], minf(1.0, f * 1.6))), bas_.lerp(son, f * f))
		if not q["s"]:
			q["s"] = true
			if i % 4 == 0:
				Y._toz(pj, q["yer"] + UP * 0.06, 0.22, 0.3, UP * 0.12, Y.YER, 0.5)
				ses(q["yer"], randf_range(1.0, 1.25), 0.35)
		if e > 1.35 + 0.25 * fmod(i * 0.37, 1.0):
			return null
		return Transform3D(_bk(Vector3.DOWN + q["eg"]) , son))
	pj.every(0.8, 0.04, func(i, _k):
		if i < 5:
			return
		var cc = cw.get_ref()
		if i % 3 == 0 and cc != null and pj.live(cc):
			for e in pj.enemies_near(cc, at, R):
				e.take_hit(pj.inf(cc, id, 0.22, {"knock": 0.0, "kind": "light", "bleed": 1.0, "hitstop": 0.0})))


# ================================================================== 266 Tenketsu Bari
## Chakra düğümü: parlak öz + dört kısa damar. sn > 0 ışık; iğne oturunca kararır ve damarlar içe çekilir
static func _dugum(pj, h: Node3D, p: Vector3, d: Vector3, kal: float) -> void:
	var r = Node3D.new()
	h.add_child(r)
	r.global_position = p
	var bs = ClanJutsu.body_scale(h)
	var x := d.cross(UP).normalized()
	var kr := [r]
	var hx := r.to_local(p + x) - r.to_local(p)
	var hy := r.to_local(p + UP) - r.to_local(p)
	I.nokta(pj, Vector3.ZERO, 0.20 * bs, DUGUM, 0.02, 0.10, 0.14, {"yildiz": 0.8, "ana": r})
	I.nokta(pj, Vector3.ZERO, 0.11 * bs, KOYU, 0.16, kal - 0.4, 0.4, {"koyu": 1.0, "ana": r})   # sönmüş düğüm
	for k in 5:   # damarlar: önce ışıklı, sonra uçtan düğüme sönerek kararır
		var a = -0.4 + k * 1.3
		var P = []
		for i in 9:
			var u = i / 8.0
			P.append((hx * cos(a + 0.5 * sin(u * 5.0 + k)) + hy * sin(a + 0.5 * sin(u * 5.0 + k))) * u * (0.15 + 0.05 * (k % 2)) * bs)
		for tur in 2:
			I.serit(pj, 0.42 if tur == 0 else kal, (0.030 if tur == 0 else 0.022) * bs, DUGUM if tur == 0 else KOYU, func(u: float) -> Array:
				var q = VFX.canli(kr)
				if q == null or not q.is_inside_tree():
					return []
				var kes = 1.0
				if tur == 0:
					kes = 1.0 - smoothstep(0.35, 1.0, u)
				else:
					var el = u * kal
					kes = smoothstep(0.15, 0.42, el) * (1.0 - smoothstep(kal - 0.4, kal, el))
				var o = []
				for i in 9:
					o.append(q.to_global((P[i] as Vector3) * (kes if tur == 0 else 1.0)))
				return o if kes > 0.03 else [], {"mod": float(tur), "sa": func(u: float, _s): return 1.0 if tur == 0 else smoothstep(0.15, 0.42, u * kal) * (1.0 - smoothstep(kal - 0.4, kal, u * kal))})
	pj.free_after(kal + 0.1, r)


static func shiranui_tenketsu_bari(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.5)
	var id = "shiranui_tenketsu_bari"
	var tt = pj.tg(c, t, 22.0)
	pj._face(c, tt)
	pj.anim(c, "throw", 2.0)
	var from: Vector3 = pj.hand_pos(c)
	var dir: Vector3 = pj.aim_at(c, tt, from)
	parla(pj, from, dir, 1)
	atis(pj, c, from, dir, pj.inf(c, id, 0.5, {"knock": 0.0, "kind": "light", "hitstop": 0.05, "pierce_guard": true}), tt, func(p, h):
		if h and is_instance_valid(h) and pj.live(h):
			pj.st(h, "sealed", 4.0)
			Combat.popup_text(h.global_position + Vector3.UP * (I.boy(h) + 1.0), "Chakra noktaları kapandı!", DUGUM[1])
			var on: Vector3 = h.global_position + UP * clampf(p.y - h.global_position.y, 0.3, I.boy(h) * 0.86) - _duz(dir) * 0.17 * ClanJutsu.body_scale(h)
			_dugum(pj, h, on, dir, 1.6)
			Sfx.play("clink", p, 2.2, 0.4)
			pj.after(0.14, func(): Sfx.play("th_shadow", p, 1.5, 0.5)), 70.0)
	ses(from, 1.12)


# ================================================================== 267 Kasumi Bari
static func shiranui_kasumi_bari(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var id = "shiranui_kasumi_bari"
	var tt = pj.tg(c, t, 24.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "throw", 1.8)
	var cw = weakref(c)
	for k in 4:
		pj.after(k * 0.05, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var from: Vector3 = pj.hand_pos(cc)
			var yan := 1.0 if k % 2 == 0 else -1.0
			var gen := 1.25 + 0.35 * (k / 2)
			var x := d.cross(UP).normalized() * yan
			var dir := d.rotated(UP, -yan * 0.4 * (1.0 + k * 0.1))
			var pr = atis(pj, cc, from, dir, pj.inf(cc, id, 0.4, {"knock": 0.5, "kind": "light", "bleed": 1.5, "hitstop": 0.02}), null, Callable(), 40.0)
			parla(pj, from, d, 2)
			var kp := [pr]
			var kt := [tt]
			var s := {"f": 0}
			if tt != null:   # yanından geçer, arkasında içeri kıvrılıp saplanır
				pj.every(1.2, 1.0 / 60.0, func(_i, _k):
					var p = VFX.canli(kp)
					var e = VFX.canli(kt)
					if p == null or e == null or p.dead or not pj.live(e):
						return
					if (e.get("evade_t") != null and float(e.get("evade_t")) > 0.0) or (e is Enemy and e.state == "dodge"):
						kt[0] = null
						return
					var bs = ClanJutsu.body_scale(e)
					var o: Vector3 = e.global_position + UP * I.boy(e) * 0.55
					var h: Vector3 = [o + x * gen * bs - d * 0.2, o + x * gen * 0.85 * bs + d * 1.0 * bs, o + d * 1.25 * bs + x * 0.25, o][s["f"]]
					if s["f"] < 3 and p.global_position.distance_to(h) < 0.75 * bs:
						s["f"] += 1
					p.vel = p.vel.lerp((h - p.global_position).normalized() * 40.0, 0.30 + 0.17 * s["f"]).normalized() * 40.0)
			var H = []
			I.serit(pj, 0.75, 0.030, PAL, func(u: float) -> Array:   # yayı okutan soluk çelik iz
				var p = VFX.canli(kp)
				if p != null and p.is_inside_tree() and not p.dead:
					H.append(p.global_position)
				elif H.size() > 0:
					H.pop_front()
				if H.size() > 12:
					H.pop_front()
				return H.duplicate() if H.size() > 2 else []))
	ses(c.global_position, 0.9)


# ================================================================== 268 Kage Bari
static func shiranui_kage_bari(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.5)
	var id = "shiranui_kage_bari"
	var tt = pj.tg(c, t, 22.0)
	pj._face(c, tt)
	pj.anim(c, "throw", 2.0)
	var cw = weakref(c)
	var from: Vector3 = pj.hand_pos(c)
	var dir: Vector3 = pj.aim_at(c, tt, from)
	atis(pj, c, from, dir, pj.inf(c, id, 0.4, {"knock": 0.0, "kind": "light", "hitstop": 0.02}), tt)
	parla(pj, from, dir, 1)
	pj.after(0.04, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var pr2 = atis(pj, cc, from - dir * 0.3, dir, pj.inf(cc, id, 0.9, {"knock": 1.0, "kind": "heavy", "bleed": 2.0, "hitstop": 0.05, "pierce_guard": true}), tt, func(p, h):
			if h != null and is_instance_valid(h) and pj.live(h):
				I.sac(pj, I.kiymik_mesh(), KOYU, p, 6, 3.4, 0.25, 0.05, {"yon": -dir, "dus": 5.0})
				Sfx.play("th_shadow", p, 1.6, 0.5), 60.0, 1.0)
		var kp := [pr2]
		var kt := [tt]
		pj.every(1.0, 1.0 / 60.0, func(_i, _k):   # ilkinin izdüşümünde gider; son üç metrede aradan sıyrılır
			var p = VFX.canli(kp)
			var e = VFX.canli(kt)
			if p == null or e == null:
				return
			var u: float = p.global_position.distance_to(e.global_position + UP * 1.0)
			if p.get_child_count() > 0:
				var g: Node3D = null
				for q in p.get_children():
					if q is Node3D and not q is CollisionShape3D:
						g = q
						break
				if g != null:
					g.position = Vector3(0.10, -0.16, 0) * smoothstep(4.2, 1.2, u)))
	ses(from, 1.08)


# ================================================================== 269 Kagenui Bari
## Ayak çevresine dışa eğik saplanan iğneler; her birinin gölgesi ortadaki tek lekede buluşur
static func civile(pj, x: Node3D, from: Vector3, n: int, kal: float, ucus := 0.10) -> void:
	var at: Vector3 = pj.gp(x.global_position)
	var bs = ClanJutsu.body_scale(x)
	var r := 0.46 * lerpf(1.0, bs, 0.8)
	var kay = I.leke(pj, at, 0.62 * bs, KOYU, 0.14, kal, 0.3)
	kay.set_instance_shader_parameter("fade", 0.9)
	for k in n:
		var a = TAU * k / n + 0.25
		var o := Vector3(cos(a), 0, sin(a))
		var p: Vector3 = pj.gp(at + o * r)
		var yn := (Vector3.DOWN - o * 0.62).normalized()   # uç içeri, kuyruk dışa yatık
		var ig = igne(true)
		I.koy(pj, ig, from)
		ig.scale = Vector3.ONE * lerpf(1.0, bs, 0.7)
		ig.global_basis = _bk(p - from).scaled(ig.scale)
		var son: Vector3 = p - yn * 0.21 * ig.scale.x
		var tw = ig.create_tween()
		tw.tween_interval(0.01 * k)
		tw.tween_property(ig, "global_position", son, ucus)
		tw.tween_callback(func():
			ig.global_basis = _bk(yn).scaled(ig.scale)
			for q in range(1, ig.get_child_count()):
				ig.get_child(q).visible = false
			ses(p, 1.0 + 0.05 * k, 0.5)
			Y._toz(pj, p + UP * 0.05, 0.20, 0.3, o * 0.12, Y.YER, 0.5)
			I.yer_golge(pj, func(): return p, func(): return at, kal - 0.1, 0.13 * bs, KOYU, 0.12, 0.3))
		tw.tween_interval(kal)
		tw.tween_property(ig, "global_position", son - UP * 0.4, 0.2)
		tw.tween_callback(ig.queue_free)


static func shiranui_kagenui_bari(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var id = "shiranui_kagenui_bari"
	var tt = pj.tg(c, t, 20.0)
	var _d = pj._face(c, tt)
	pj.anim(c, "throw", 1.8)
	if tt == null:
		return
	var cw = weakref(c)
	var tw = weakref(tt)
	var from: Vector3 = pj.hand_pos(c)
	parla(pj, from, _d, 1)
	civile(pj, tt, from, 6, 1.8)
	pj.after(0.1, func():
		var cc = cw.get_ref()
		var x = tw.get_ref()
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		pj.st(x, "bind", 1.8)
		x.take_hit(pj.inf(cc, id, 0.5, {"knock": 0.0, "kind": "light", "bleed": 1.0, "hitstop": 0.04}))
		Sfx.play("th_shadow", x.global_position, 1.0, 0.7))


# ================================================================== 270 Mahi Bari
static func _kilit(pj, x: Node3D, sn: float) -> void:   # hareket ortada donar; diz iki köşeli kelepçeyle kilitli okunur
	var m = x.get("model")
	if m != null and is_instance_valid(m):
		for ap in m.find_children("*", "AnimationPlayer", true, false):
			var ka := [ap]
			var es: float = ap.speed_scale
			if es <= 0.01:
				continue
			ap.speed_scale = 0.0
			pj.after(sn, func():
				var q = VFX.canli(ka)
				if q != null:
					q.speed_scale = es)
	for by in ["LeftLowerLeg", "RightLowerLeg"]:
		var k: Callable = J.kon(pj, x, by, sn)
		var bs = ClanJutsu.body_scale(x)
		for q in 2:
			I.serit(pj, sn, 0.050 * bs, PAL if by == "RightLowerLeg" else KOYU, func(u: float) -> Array:
				var o: Vector3 = k.call().origin
				var ac = lerpf(0.30, 0.13, smoothstep(0.0, 0.07, u)) * bs
				var P = []
				var f := _duz(x.face_dir()) if is_instance_valid(x) and x.has_method("face_dir") else Vector3.FORWARD
				var yn := f.cross(UP).normalized() * (1.0 if q == 0 else -1.0)
				P.append(o + yn * ac * 0.35 + UP * 0.12 * bs + f * 0.10 * bs)
				P.append(o + yn * ac + UP * 0.05 * bs + f * 0.10 * bs)
				P.append(o + yn * ac - UP * 0.05 * bs + f * 0.10 * bs)
				P.append(o + yn * ac * 0.35 - UP * 0.12 * bs + f * 0.10 * bs)
				return P, {"incel": 0.4, "sa": func(u: float, _s): return smoothstep(0.0, 0.04, u) * (1.0 - smoothstep(0.75, 1.0, u))})


static func shiranui_mahi_bari(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.5)
	var id = "shiranui_mahi_bari"
	var tt = pj.tg(c, t, 22.0)
	pj._face(c, tt)
	pj.anim(c, "throw", 2.0)
	var from: Vector3 = pj.hand_pos(c)
	var dir: Vector3 = pj.aim_at(c, tt, from)
	parla(pj, from, dir, 0)
	atis(pj, c, from, dir, pj.inf(c, id, 0.5, {"knock": 0.0, "kind": "light", "stun": 1.4, "hitstop": 0.05, "pierce_guard": true}), tt, func(p, h):
		if h and is_instance_valid(h) and pj.live(h):
			pj.st(h, "slow", 3.0)
			Combat.popup_text(h.global_position + Vector3.UP * 2.3, "Felç", Color(0.9, 0.9, 0.6))
			var n = sapla(pj, h, h.global_position + UP * I.boy(h) * 0.50, dir, 1.5, 2.6)   # sinir noktası: bel kökü, belirgin titreşim
			n.scale *= 1.1
			var kx := [h]
			pj.after(0.10, func():
				var x = VFX.canli(kx)
				if x != null and pj.live(x):
					_kilit(pj, x, 1.1)
					Sfx.play("th_bone", x.global_position, 1.6, 0.6))
			Sfx.play("clink", p, 2.4, 0.4), 70.0)
	ses(from, 1.2)


# ================================================================== 271 Senbon Ōgi
static func shiranui_senbon_ogi(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var id = "shiranui_senbon_ogi"
	var tt = pj.tg(c, t, 18.0)
	var d: Vector3 = pj._face(c, tt)
	pj.anim(c, "cross", 1.8)
	var cw = weakref(c)
	var IL = []
	for k in 12:
		var g = igne(false)
		I.koy(pj, g, c.global_position)
		IL.append(g)
	var kc := [c]
	var yer = func(cc: Node3D, k: int, u: float) -> Transform3D:   # dipler ortak küçük yayda, uçlar açılan yelpaze
		var o: Vector3 = (pj.live_hand(cc, true) + pj.live_hand(cc, false)) * 0.5 + d * 0.06
		var a = lerpf(-0.5, 0.5, k / 11.0) * u
		var z := d.rotated(UP, a * 1.9)
		return Transform3D(_bk(z + UP * 0.05), o + z * (0.10 + 0.32) + UP * 0.02)
	pj.every(0.12, 1.0 / 60.0, func(i, _k):
		var cc = VFX.canli(kc)
		if cc == null:
			return
		for k in 12:
			if is_instance_valid(IL[k]):
				IL[k].global_transform = yer.call(cc, k, smoothstep(0.0, 5.0, float(i))))
	Sfx.play("clink", c.global_position, 1.9, 0.5)
	pj.after(0.12, func():
		for g in IL:
			if is_instance_valid(g):
				g.queue_free()
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var m: Vector3 = cc.global_position + UP * 1.3 + d * 0.5
		for k in 12:
			var dir := d.rotated(UP, lerpf(-0.5, 0.5, k / 11.0)) + UP * randf_range(-0.04, 0.06)
			atis(pj, cc, m + dir.normalized() * 0.15, dir.normalized(), pj.inf(cc, id, 0.28, {"knock": 0.5, "kind": "light", "bleed": 1.0, "hitstop": 0.01}), null, Callable(), 50.0)
		var x := d.cross(UP).normalized()   # iki elin ayrıldığı yay
		LazyFx.g("IntonV2").yay(pj, 0.20, 0.045, PAL, func(): return m - d * 0.25, d, x, func(tt2: float): return [0.55 + 1.3 * tt2, -0.95, 0.95, 1.0 - tt2])
		ses(m, 0.85))


# ================================================================== 272 Kuchibari Kaeshi
static func shiranui_kuchibari_kaeshi(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 2.0)
	var id = "shiranui_kuchibari_kaeshi"
	pj.anim(c, "guard", 1.0)
	var cw = weakref(c)
	var ig = igne(false)
	I.koy(pj, ig, agiz(c))
	var kn := [ig]
	var IV = LazyFx.g("IntonV2")
	var s := {"y": IV.on(c), "f": 9.0}
	pj.every(2.0, 1.0 / 60.0, func(_i, _k):   # dudaktaki iğne: en yakın atışın eksenine döner
		var cc = cw.get_ref()
		var g = VFX.canli(kn)
		if g == null:
			return
		if cc == null or not pj.live(cc):
			g.queue_free()
			return
		s["f"] += 1.0 / 60.0
		var m := agiz(cc)
		var h: Vector3 = IV.on(cc)
		var yk := 9.0
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != cc and p.global_position.distance_to(m) < yk:
				yk = p.global_position.distance_to(m)
				h = (p.global_position - m).normalized()
		s["y"] = (s["y"] as Vector3).slerp(h, 0.35).normalized() if (s["y"] as Vector3).dot(h) > -0.95 else h
		var fis = smoothstep(0.16, 0.0, s["f"])   # fiske: iğne ucu yukarı savrulur
		g.global_transform = Transform3D(_bk((s["y"] as Vector3) + UP * (0.10 + 0.8 * fis)).scaled(Vector3.ONE * 0.62), m + (s["y"] as Vector3) * 0.15), func():
		if is_instance_valid(ig):
			ig.queue_free())
	pj.every(2.0, 0.03, func(_i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		if cc is CharacterBody3D:
			cc.velocity = Vector3.ZERO
		var m: Vector3 = cc.global_position + UP * 1.55
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if not is_instance_valid(p) or p.get("shooter") == cc or p.has_meta("shira_ref"):
				continue
			if p.global_position.distance_to(m) < 3.5:
				var sh = p.get("shooter")
				var pp: Vector3 = p.global_position
				var ag := agiz(cc)
				var yn := (pp - ag).normalized()
				s["f"] = 0.0
				IV.ciz(pj, ag + yn * 0.2, pp, 0.14, 0.030, PAL)
				var sp = igne(false)   # fiskelenen iğne atışa çarpıp yana seker
				I.koy(pj, sp, pp)
				var sek := (yn.cross(UP) * (1.0 if randf() < 0.5 else -1.0) + UP * 0.8).normalized()
				var w = sp.create_tween()
				w.tween_method(func(u: float):
					sp.global_transform = Transform3D(_bk(sek.rotated(yn, u * 14.0)), pp + sek * 1.7 * u + Vector3.DOWN * 2.2 * u * u), 0.0, 1.0, 0.32)
				w.tween_callback(sp.queue_free)
				I.nokta(pj, pp, 0.26, PAL, 0.02, 0.02, 0.12, {"yildiz": 1.0})
				I.sac(pj, I.kiymik_mesh(), PAL, pp, 6, 4.2, 0.25, 0.045, {"yon": yn, "dus": 7.0})
				Sfx.play("clink", pp, 1.6)
				basla(cc, 0.12 * (1.0 if randf() < 0.5 else -1.0))   # baş hafif geri çekilir
				p.queue_free()
				if sh != null and is_instance_valid(sh) and sh is Node3D and pj.live(sh):
					var dir: Vector3 = ((sh.global_position + UP * 1.2) - m).normalized()
					atis(pj, cc, ag + dir * 0.1, dir, pj.inf(cc, id, 0.7, {"knock": 1.0, "kind": "light", "bleed": 1.5, "hitstop": 0.03, "pierce_guard": true}), sh)
					ses(ag, 1.05))


# ================================================================== 273 Hiraijin
## El ele kurulan çokgen: kenarlar temas noktalarını bağlar; ac: k 0 -> 1 açılır, değilse ortaya kapanır
static func ucgen(pj, noktalar: Callable, dur: float, ac: bool) -> void:
	var fn = func(u: float, h: float) -> Array:
		var P: Array = noktalar.call(h)
		if P.size() < 2:
			return []
		var m := Vector3.ZERO
		for p in P:
			m += p
		m /= P.size()
		var k = (1.0 - pow(1.0 - minf(1.0, u * 2.4), 3.0)) if ac else (1.0 - pow(maxf(0.0, u - 0.72) / 0.28, 2.0))
		var o = []
		for i in P.size() + 1:
			var a: Vector3 = P[i % P.size()]
			var b: Vector3 = P[(i + 1) % P.size()]
			if i == P.size():
				o.append(m.lerp(a, k))
				break
			for q in 6:
				o.append(m.lerp(a.lerp(b, q / 6.0), k))
		return o if k > 0.02 else []
	var sa = func(u: float, _s): return (1.0 - smoothstep(0.6, 1.0, u)) if ac else smoothstep(0.0, 0.2, u)
	I.serit(pj, dur, 0.10, PAL, func(u: float): return fn.call(u, 1.1), {"incel": 0.0, "sa": sa})
	I.serit(pj, dur, 0.20, KOYU, func(u: float): return fn.call(u, 0.08), {"incel": 0.0, "mod": 1.0, "sa": sa})


static func hiraijin_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	var allies = []
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if f != c and is_instance_valid(f) and f is Enemy and not f.dead and f.get("team") == c.get("team") and f.global_position.distance_to(c.global_position) < 6.0:
			allies.append(f)
	if allies.size() < 2:
		if c is Player:
			Hud.msg("Hiraijin üç kişiyle yapılır: yanında (6 m) en az iki takım arkadaşın olmalı.", Color(1, 0.75, 0.45), 5.0)
		return
	if Interiors.inst and Interiors.inst.inside != "":
		if c is Player:
			Hud.msg("Kapalı bir yerdesin: işarete ışınlanmak için dışarıda ol.", Color(1, 0.75, 0.45))
		return
	if c is Player and Orgs.is_rogue():
		Hud.msg("İşaret köyünün Kage'sinde — kaçak bir ninjaya o halka açılmaz.", Color(1, 0.6, 0.5))
		return
	var vid = Progress.home() if c is Player else String(c.get("look").get("village", "konoha") if c.get("look") is Dictionary else "konoha")
	var dest = Missions.open_ground(Exams.find_point(["mission_board"], vid), 25.0)
	var group = [c] + allies.slice(0, 5)
	pj.busy(c, 1.0)
	pj.anim(c, "seal", 1.0)
	var ort := Vector3.ZERO
	for g in group:
		ort += g.global_position
	ort /= group.size()
	var L = []
	for g in group:
		var o: Vector3 = g.global_position - ort
		L.append([atan2(o.z, o.x), g])
		if g != c and g.get("model") and g.model.get("overlay"):
			g.model.overlay.set_pose("seal", 1.0)
			var kg := [g]
			pj.after(0.6, func():
				var q = VFX.canli(kg)
				if q != null and q.get("model"):
					q.model.overlay.set_pose("seal", 0.0))
	L.sort_custom(func(x, y): return x[0] < y[0])
	ucgen(pj, func(h: float) -> Array:
		var P = []
		for q in L:
			if is_instance_valid(q[1]) and q[1].is_inside_tree():
				P.append(q[1].global_position + UP * h)
		return P, 0.55, false)
	for q in L:   # temas noktaları birlikte kilitlenir
		I.nokta(pj, q[1].global_position + UP * 1.1, 0.16, PAL, 0.12, 0.25, 0.15, {"yildiz": 0.7})
	Sfx.play("seal", c.global_position, 1.1, 0.7)
	ses(c.global_position, 0.8)
	pj.after(0.55, func():
		var V = []
		for i in group.size():
			var g = group[i]
			if not is_instance_valid(g):
				continue
			var a = TAU * i / group.size()
			var q: Vector3 = pj.gp(dest + Vector3(cos(a), 0, sin(a)) * 2.2)
			_ayril(pj, g.global_position)
			g.global_position = q + Vector3.UP * 0.1
			if g is CharacterBody3D:
				g.velocity = Vector3.ZERO
			if g.has_method("reset_physics_interpolation"):
				g.reset_physics_interpolation()
			if g is Enemy:
				g.home = q
				g.target = null
			if g is Player:
				g.cam_pivot.global_position = q + Vector3.UP * 1.6 * g.model.age_scale
			V.append(q)
			Y._toz(pj, q + UP * 0.15, 0.7, 0.5, Vector3(cos(a), 0.1, sin(a)) * 0.7, Y.YER, 0.5)
			I.nokta(pj, q + UP * 1.1, 0.16, PAL, 0.02, 0.12, 0.2, {"yildiz": 0.7})
		ucgen(pj, func(h: float) -> Array: return V.map(func(p): return p + UP * h), 0.75, true)   # aynı üçgen varışta ortadan dışa açılır
		Sfx.play("th_teleport", pj.gp(dest), 1.2)
		if c is Player:
			Hud.msg("Hiraijin — takım %s Kulesi'nin önüne indi." % Progress.kage_title(vid), Color(1, 0.9, 0.5)))


static func _ayril(pj, p: Vector3) -> void:   # beden gidince kalan dik ince çelik kesik + ayak tozu
	LazyFx.g("IntonV2").ciz(pj, p + UP * 0.1, p + UP * 1.9, 0.20, 0.09, PAL)
	Y._toz(pj, pj.gp(p) + UP * 0.12, 0.6, 0.45, UP * 0.2, Y.YER, 0.5)
