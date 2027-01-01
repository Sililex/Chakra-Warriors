class_name MomochiV2
## Momochi (klan 220-223). Kılıcın hareketi ışık değil, siste oyulan koyu boşluktur; boşluktan çıkan ağızda tek kısa parlak kenar.
## İz, eldeki kılıcın gerçek yolundan çizilir. Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const MT = preload("res://scripts/combat/fx/mitarashi_v2.gd")
const UP := Vector3.UP
const PAL := [Color("293842"), Color("69818E"), Color("CBD6D8")]

const OYUK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
""" + I.GUR + """
varying vec3 wp;
void vertex() { wp = mod((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz, 241.0); }
void fragment() {
	float yas = UV.x;            // 0 eski .. 1 kılıcın şimdiki yeri
	float en = UV.y;             // 0 sap tarafı .. 1 uç
	float n = ivn(wp * vec3(3.2, 5.5, 3.2)) * 0.6 + ivn(wp * 9.0) * 0.4;
	float kenar = min(en * 3.0, (1.0 - en) * 5.0);
	float a = smoothstep(0.10, 0.42, yas * COLOR.a + (n - 0.5) * 0.55) * smoothstep(0.0, 0.35, kenar + (n - 0.5) * 0.35);
	vec3 col = mix(c0 * 0.42, c0, smoothstep(0.35, 0.75, n));
	col = mix(col, c1, smoothstep(0.42, 0.12, kenar) * 0.65);          // boşluğun ağzında sis tonu
	float ag = smoothstep(0.90, 0.985, yas) * smoothstep(0.45, 0.72, en) * smoothstep(1.0, 0.94, en) * step(0.6, COLOR.a);
	col = mix(col, c2 * 1.25, ag);                                       // tek kısa parlak kenar
	ALBEDO = col;
	ALPHA = clamp(a * 0.86 * COLOR.a + ag * a, 0.0, 0.96);
}
"""


static func _duz(v: Vector3) -> Vector3:
	var f := Vector3(v.x, 0.0, v.z)
	return f.normalized() if f.length() > 0.01 else Vector3.FORWARD


static func kilic(c: Node3D) -> Node3D:   # eldeki Kubikiribōchō
	var m = c.get("model") if is_instance_valid(c) else null
	if m == null or not is_instance_valid(m) or m.get("weapons") == null:
		return null
	for w in m.weapons:
		if is_instance_valid(w.get("node")) and String(w.get("id", "")) == "kubikiribocho":
			return w["node"]
	return null


## Kılıcın süpürdüğü yüzey: kısa ömürlü oyuk
static func oyuk(pj, c: Node3D, sn: float, bekle := 0.0, iz_ := 0.16, r0 := 0.75, r1 := 1.88) -> void:
	if bekle > 0.0:
		var cw = weakref(c)
		pj.after(bekle, func():
			var cc = cw.get_ref()
			if cc != null and pj.live(cc):
				oyuk(pj, cc, sn, 0.0, iz_, r0, r1))
		return
	var k = kilic(c)
	var el = null if k != null else J.kon(pj, c, "RightHand", sn + 0.1)
	var kk := [k]
	var kc := [c]
	var im = ImmediateMesh.new()
	var n = I.mi(im, Y._mal(OYUK_SH, "mom_oyuk", PAL))
	n.extra_cull_margin = 20.0
	I.koy(pj, n, Vector3.ZERO)
	var H = []
	var kn := [n]
	var tw = n.create_tween()
	var top = sn + iz_
	tw.tween_method(func(el_: float):
		var x = VFX.canli(kn)
		if x == null:
			return
		if el_ < sn:
			var s = VFX.canli(kk)
			var q = VFX.canli(kc)
			if s != null and s.is_inside_tree():
				H.append([el_, (s as Node3D).global_transform])
				if q != null:   # ortak parlak iz bu sırada çizilmez: hareket koyu boşluk
					s.set_meta("iz_sus", Time.get_ticks_msec() + 220)
			elif el != null and q != null:
				var b: Transform3D = el.call()
				H.append([el_, Transform3D(Basis(b.basis.x.normalized(), b.basis.z.normalized(), b.basis.y.normalized()), b.origin)])
		while H.size() > 0 and el_ - float(H[0][0]) > iz_:
			H.pop_front()
		im.clear_surfaces()
		if H.size() < 3:
			return
		var o: Vector3 = (H[0][1] as Transform3D).origin
		x.global_position = o
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		var m = H.size()
		for i in m - 1:
			for w in 8:
				var u = w / 8.0
				var g: Transform3D = (H[i][1] as Transform3D).interpolate_with(H[i + 1][1], u)   # açı boyunca ara konum: köşesiz süpürme
				var a: Vector3 = g * Vector3(0, -0.05, r0)
				var b2: Vector3 = g * Vector3(0, -0.12, r1)
				var ys = 1.0 - (el_ - lerpf(H[i][0], H[i + 1][0], u)) / iz_
				for z in 2:
					im.surface_set_color(Color(1, 1, 1, 1.0 if el_ < sn else 0.55))
					im.surface_set_uv(Vector2(clampf(ys, 0.0, 1.0), z))
					im.surface_add_vertex((a if z == 0 else b2) - o)
		im.surface_end(), 0.0, top, top)
	tw.tween_callback(n.queue_free)


static func sis(pj, p: Vector3, d: Vector3, n := 5, s := 1.0) -> void:   # boşluğun oyulduğu alçak sis
	for q in n:
		var a = (q - (n - 1) * 0.5) * 0.7
		var v = d.rotated(UP, a)
		Y._toz(pj, p + v * 0.5 * s + UP * (0.25 + 0.15 * (q % 2)), 1.0 * s, 0.75, v * 1.1 * s + UP * 0.1, PAL, 0.42)


static func ses(p: Vector3, g := 1.0) -> void:   # ağır hava + çelik
	Sfx.play("swing_heavy", p, 0.75, g)
	Sfx.play("whoosh", p, 0.55, g * 0.7)


static func celik(pj, p: Vector3, d: Vector3, s := 1.0) -> void:   # temasta ağır çelik: kısa kalın kama, az kıymık
	Sfx.play("clink", p, 0.6, 0.6)
	var x = d.cross(UP).normalized()
	LazyFx.g("IntonV2").ciz(pj, p - x * 0.55 * s + UP * 0.16 * s, p + x * 0.6 * s - UP * 0.12 * s, 0.15, 0.13 * s, PAL)
	I.sac(pj, I.kiymik_mesh(), PAL, p, int(6 * s), 3.6, 0.3, 0.06 * s, {"yon": d * 0.8, "dus": 9.0})


static func cek(c: Node3D) -> void:   # kınındaysa silah o an ele gelir
	if c is Player and c.combat != null:
		c.combat._quick_draw()
	elif c.get("model") and c.model.has_method("set_drawn"):
		c.model.set_drawn(true, false)


static func adim(c: Node3D, i: int, spd := 1.0, cok := 0.0) -> float:   # gerçek kombo adımı; cok: bedeni daha alçakta tutar
	var K = preload("res://scripts/combat/keyed_combos.gd")
	var st: Array = K.steps("kubikiribocho")
	cek(c)
	if st.is_empty() or c.get("model") == null or c.model.get("overlay") == null:
		return PathJutsu.get_pinst()._kubi_step(c, i, spd)
	var ks: Dictionary = (st[clampi(i, 0, st.size() - 1)] as Dictionary).duplicate(true)
	if cok != 0.0:
		var L = ks["keys"].size()
		for q in L:
			if q > 0 and q < L - 1:
				ks["keys"][q]["crouch"] = clampf(float(ks["keys"][q].get("crouch", 0.4)) + cok, 0.0, 1.1)
	var sp = K.speed("kubikiribocho") * spd
	c.model.overlay.play_keys(ks, sp)
	return float(ks["hit"]) / sp


static func donus(c: Node3D, sn: float) -> void:
	if c.get("model"):
		var m = c.model
		var w = m.create_tween()
		w.tween_property(m, "rotation:y", TAU, sn).from(0.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		w.tween_callback(func(): m.rotation.y = 0.0)


# ================================================================== 220 Ryūbikyaku
static func ryubikyaku(pj, c: Node3D, t: Node3D) -> void:
	const ID := "ryubikyaku"
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 1.35)
	pj._jump_at(c, tt, 0.0, 10.0 if tt and tt.global_position.distance_to(c.global_position) > 2.6 else 1.5)
	var cw = weakref(c)
	var h = adim(c, 1, 1.25)
	sis(pj, pj.gp(c.global_position), _duz(c.face_dir()))
	oyuk(pj, c, 0.26, maxf(0.0, h - 0.10), 0.20)
	pj.after(h, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		ses(cc.global_position)
		var hz = Combat.hit_zone(cc, pj.gp(cc.global_position), cc.face_dir(), 3.3, 75.0, 2.4, pj.inf(cc, ID, 1.9, {"knock": 2.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.09}))
		for e in hz:
			if is_instance_valid(e):
				celik(pj, e.global_position + UP * 1.25, _duz(cc.face_dir())))
	pj.after(h + 0.3, func():   # yatay iz topukla sürer: aynı yükseklikte
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		donus(cc, 0.22)
		pj._kick_pose(cc, 0.3)
		MT.iz(pj, cc, "RightFoot", 0.36, 0.42, [PAL[0], PAL[0].lightened(0.12), PAL[1]], 0.08, 14)
		MT.iz(pj, cc, "RightFoot", 0.30, 0.07, PAL, 0.18, 6)
		sis(pj, pj.gp(cc.global_position), _duz(cc.face_dir()), 4, 0.8))
	pj.after(h + 0.46, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var f: Vector3 = cc.face_dir()
		var p = cc.global_position + UP * 1.1 + f * 1.3
		pj.shake(0.5)
		Sfx.play("punch", p, 0.7)
		var hs = pj.hit(cc, p, 2.2, pj.inf(cc, ID, 1.5, {"knock": 22.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.1, "dir": f}))
		if not hs.is_empty():
			MT.vurus(pj, p, _duz(f), 1.3, PAL)
			for q in 3:
				Y._toz(pj, pj.gp(p) + UP * 0.25, 0.9, 0.6, _duz(f).rotated(UP, (q - 1) * 0.5) * 2.4, Y.YER, 0.55))


# ================================================================== 221 Tenkoku
static func tenkoku(pj, c: Node3D, t: Node3D) -> void:
	const ID := "tenkoku"
	var tt = pj.tg(c, t, 6.0)
	cek(c)
	pj.busy(c, 2.2)
	pj._jump_at(c, tt, 0.0, 10.0 if tt and tt.global_position.distance_to(c.global_position) > 2.2 else 1.5)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj._kick_pose(c, 0.25)
	MT.iz(pj, c, "RightFoot", 0.28, 0.16, PAL, 0.05, 8)
	pj.after(0.16, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var f: Vector3 = cc.face_dir()
		Sfx.play("punch", cc.global_position, 1.0)
		var p: Vector3 = cc.global_position + UP * 1.0 + f * 1.2
		if not pj.hit(cc, p, 2.0, pj.inf(cc, ID, 0.45, {"knock": 1.0, "kind": "light", "hitstop": 0.04, "stun": 0.5})).is_empty():
			MT.vurus(pj, p, _duz(f), 0.7, PAL))
	var seq = [[0, 0.3], [3, 0.92], [2, 1.55]]
	for k in 3:
		pj.after(float(seq[k][1]), func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			if x != null and pj.live(x):
				pj._face(cc, x)
				if cc is CharacterBody3D:
					cc.velocity = cc.face_dir() * clampf((cc.global_position.distance_to(x.global_position) - 1.8) / 0.2, 0.0, 12.0)
			var hh = adim(cc, int(seq[k][0]), 1.35, [0.25, 0.0, 0.0][k])   # basamak: alçak, bel, tepeye
			var last = k == 2
			oyuk(pj, cc, 0.24 if not last else 0.30, maxf(0.0, hh - 0.09), 0.15 + 0.05 * k)
			pj.after(hh, func():
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				ses(c2.global_position, 0.8 + 0.1 * k)
				var f: Vector3 = _duz(c2.face_dir())
				var r = f.cross(UP)
				var m: Vector3 = c2.global_position + f * 1.6
				# üç basamak: her kesik bir öncekinin bittiği yükseklikten başlar
				var y0 = [0.45, 0.95, 1.35][k]
				var y1 = [0.95, 1.35, 3.0][k]
				var sg = 1.0 if k % 2 == 0 else -1.0
				LazyFx.g("IntonV2").ciz(pj, m - r * 0.8 * sg * (0.35 if last else 1.0) + UP * y0, m + r * 0.8 * sg * (0.1 if last else 1.0) + UP * y1, 0.18, 0.10 + 0.05 * k, PAL)
				var info = pj.inf(c2, ID, 1.9 if last else 0.6, {"knock": 2.0 if last else 1.5, "launch": 12.0 if last else 0.0, "kind": "heavy", "bleed": 3.0, "hitstop": 0.1 if last else 0.05})
				var hz = Combat.hit_zone(c2, pj.gp(c2.global_position), c2.face_dir(), 3.2, 60.0, 3.0, info)
				for e in hz:
					if is_instance_valid(e):
						celik(pj, e.global_position + UP * [0.8, 1.1, 1.5][k], f, 0.8 + 0.25 * k)
				if last:
					sis(pj, pj.gp(m), f, 5, 1.2)
					I.sac(pj, I.kiymik_mesh(), Y.YER, pj.gp(m), 9, 5.0, 0.7, 0.10, {"yon": UP * 1.6, "dus": 9.0, "r": 0.4})
					pj.shake(0.5)))


# ================================================================== 222 Jikoku
static func jikoku(pj, c: Node3D, t: Node3D) -> void:
	const ID := "jikoku"
	var tt = pj.tg(c, t, 6.0)
	cek(c)
	pj.busy(c, 2.75)
	pj._jump_at(c, tt, 0.0, 10.0 if tt and tt.global_position.distance_to(c.global_position) > 2.2 else 1.5)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	pj._kick_pose(c, 0.25)
	MT.iz(pj, c, "RightFoot", 0.28, 0.16, PAL, 0.05, 8)
	pj.after(0.16, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		Sfx.play("punch", cc.global_position, 1.0)
		var p = cc.global_position + UP * 1.0 + cc.face_dir() * 1.2
		var hs = pj.hit(cc, p, 2.0, pj.inf(cc, ID, 0.4, {"knock": 1.0, "kind": "light", "hitstop": 0.04, "stun": 0.5}))
		if not hs.is_empty():
			MT.vurus(pj, p, _duz(cc.face_dir()), 0.7, PAL))
	var close = func(cc: Node3D) -> void:
		var x = tw.get_ref() if tw else null
		if x != null and pj.live(x):
			pj._face(cc, x)
			if cc is CharacterBody3D:
				cc.velocity = cc.face_dir() * clampf((cc.global_position.distance_to(x.global_position) - 1.4) / 0.2, 0.0, 12.0)
	pj.after(0.3, func():   # iki alçak dönüş
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		close.call(cc)
		var hh = adim(cc, 3, 1.3, 0.42)
		oyuk(pj, cc, 0.62, maxf(0.0, hh - 0.12), 0.22)
		sis(pj, pj.gp(cc.global_position), _duz(cc.face_dir()), 6)
		for q in 2:
			pj.after(hh + q * 0.42, func():
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				ses(c2.global_position, 0.85)
				var hz = Combat.hit_zone(c2, pj.gp(c2.global_position), c2.face_dir(), 3.2, 80.0, 2.6, pj.inf(c2, ID, 0.55, {"knock": 1.5, "kind": "heavy", "bleed": 3.0, "hitstop": 0.05}))
				for e in hz:
					if is_instance_valid(e):
						celik(pj, e.global_position + UP * 0.7, _duz(c2.face_dir()), 0.8)))
	for q in 2:   # dirsek, yumruk: izi kısa, son darbeye alan açık
		pj.after(1.35 + q * 0.2, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			close.call(cc)
			pj.anim(cc, "hook" if q == 0 else "jab", 2.2)
			MT.iz(pj, cc, "LeftLowerArm" if q == 0 else "LeftHand", 0.14, 0.07, PAL, 0.05, 4)
			var p = cc.global_position + UP * 1.2 + cc.face_dir() * 1.1
			Sfx.play("punch", p, 1.1 - q * 0.1)
			var hs = pj.hit(cc, p, 1.9, pj.inf(cc, ID, 0.4, {"knock": 1.0, "kind": "light", "hitstop": 0.04}))
			if not hs.is_empty():
				MT.vurus(pj, p, _duz(cc.face_dir()), 0.45, PAL))
	pj.after(1.85, func():   # baş üstünden ağır iniş
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		close.call(cc)
		var hh = adim(cc, 5, 1.25)
		oyuk(pj, cc, 0.22, maxf(0.0, hh - 0.10), 0.24, 0.45, 1.9)
		pj.after(hh, func():
			var c2 = cw.get_ref()
			if c2 == null or not pj.live(c2):
				return
			var f: Vector3 = _duz(c2.face_dir())
			var at: Vector3 = pj.gp(c2.global_position + f * 2.2)
			ses(c2.global_position, 1.1)
			LazyFx.g("InuzukaV2").oluk(pj, pj.gp(c2.global_position + f * 0.9), pj.gp(c2.global_position + f * 5.4), 0.55, 0.08, 4.0, 0.26)
			yar(pj, at, f, 1.0)
			pj.shake(0.7)
			Sfx.play("boom", at, 1.0)
			var hz = Combat.hit_zone(c2, pj.gp(c2.global_position), f, 3.6, 35.0, 3.0, pj.inf(c2, ID, 1.7, {"knock": 24.0, "launch": 2.0, "kind": "heavy", "bleed": 4.0, "hitstop": 0.12, "dir": f}))
			for e in hz:
				if is_instance_valid(e):
					celik(pj, e.global_position + UP * 1.1, f, 1.5)))


static func yar(pj, at: Vector3, f: Vector3, s: float) -> void:   # ağız yere iner: taş ve toz iki yana açılır
	var r = f.cross(UP)
	for yan in [-1.0, 1.0]:
		Y._tas(pj, at + r * yan * 0.4 * s, int(7 * s), 6.0 * s, 0.15 * s, (r * yan + UP * 0.7).normalized())
		for q in 3:
			Y._toz(pj, at + f * (q - 1) * 0.9 * s + r * yan * 0.3 + UP * 0.2, 1.1 * s, 0.8, (r * yan * 2.4 + UP * 0.35) * s, Y.YER, 0.6)


# ================================================================== 223 Dankoku
static func dankoku(pj, c: Node3D, t: Node3D) -> void:
	const ID := "dankoku"
	var tt = pj.tg(c, t, 14.0)
	pj.busy(c, 1.6)
	var d = pj._face(c, tt)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	var L = c.global_position.distance_to(tt.global_position) - 1.8 if tt else 6.0
	if c is CharacterBody3D:
		c.velocity = d * clampf(L / 0.62, 0.0, 22.0) + UP * 9.0   # sıçrayış
	for q in 4:
		Y._toz(pj, pj.gp(c.global_position) + UP * 0.15, 0.8, 0.55, _duz(-d).rotated(UP, (q - 1.5) * 0.7) * 1.5, Y.YER, 0.5)
	Sfx.play("leap", c.global_position, 0.9)
	var hh = minf(adim(c, 5, 1.1), 0.8)
	# dev bıçak tepede: altındaki yere düşen gölge, sıçrayışı ve ineceği yeri okutur
	if tt != null:
		var kx := [tt]
		pj.after(0.12, func():
			var x = VFX.canli(kx)
			if x != null:
				I.leke(pj, pj.gp(x.global_position), 1.2, [PAL[0].darkened(0.5), PAL[0], PAL[0].lightened(0.1)], hh - 0.1, hh - 0.02, 0.2, _duz(d) * 0.9))
	oyuk(pj, c, 0.24, maxf(0.0, hh - 0.12), 0.26, 0.35, 1.9)
	pj.after(hh, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		if x != null and pj.live(x):
			pj._face(cc, x)
		if cc is CharacterBody3D:
			cc.velocity = Vector3.DOWN * 18.0
		var f: Vector3 = _duz(cc.face_dir())
		var r = f.cross(UP)
		var at: Vector3 = pj.gp(cc.global_position + f * 2.3)
		ses(at, 1.2)
		LazyFx.g("InuzukaV2").oluk(pj, pj.gp(at - f * 1.4), pj.gp(at + f * 1.7), 0.6, 0.05, 4.0, 0.30)
		for yan in [-1.0, 1.0]:   # zemin ağızdan iki yana çatlar
			J.catlak(pj, pj.gp(at + r * yan * 1.7), 2.1, 4.0, 0.0)
			LazyFx.g("InuzukaV2").oluk(pj, pj.gp(at + r * yan * 0.4), pj.gp(at + r * yan * 3.6 + f * 0.5 * yan), 0.30, 0.10, 4.0, 0.16)
		yar(pj, at, f, 1.5)
		I.sac(pj, I.kiymik_mesh(), Y.YER, at, 14, 6.0, 0.9, 0.13, {"yon": UP * 1.2, "dus": 9.5, "r": 0.8})
		pj.shake(1.0)
		Sfx.play("boom", at, 0.7)
		var hz = Combat.hit_zone(cc, pj.gp(cc.global_position), f, 4.2, 30.0, 3.4, pj.inf(cc, ID, 2.8, {"knock": 6.0, "launch": 2.5, "kind": "heavy", "stun": 1.0, "bleed": 4.0, "hitstop": 0.14}))
		for e in hz:
			if is_instance_valid(e):
				celik(pj, e.global_position + UP * 1.2, f, 1.6)
		for e in pj.enemies_near(cc, at, 3.4):   # ezilen zemin çevreyi de sarsar
			if e in hz:
				continue
			e.take_hit(pj.inf(cc, ID, 0.6, {"knock": 8.0, "launch": 3.0, "kind": "heavy"})))
