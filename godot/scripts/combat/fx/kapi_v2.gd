class_name KapiV2
## Efsane Yolu: Sekiz Kapı (051-057). Hasar, bedel, süre, menzil ve kapı sırası eskisiyle aynı; görünüş ve hareket baştan.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const J3 = preload("res://scripts/combat/fx/jugo_v3.gd")
const SU = preload("res://scripts/combat/fx/silah_ustasi.gd")
const K = preload("res://scripts/combat/fx/kuchi_fx.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const HAVA := [Color("35507E"), Color("A9C4DE"), Color("FBFEFF")]
const SARGI := [Color("8A7C66"), Color("D8CDB4"), Color("FFFBF0")]
const KOR := [Color("8E2A0E"), Color("F0822A"), Color("FFF0B0")]
const KIZIL := [Color("5E0E14"), Color("D23A30"), Color("FFD2BE")]
const YESIL := [Color("1E6A34"), Color("63D472"), Color("EFFFE0")]
const MAVI := [Color("164A86"), Color("4FB0F0"), Color("EAF8FF")]
const TEKME := {
	"LeftUpperLeg": Vector3(0.12, -0.96, 0.22), "LeftLowerLeg": Vector3(0.04, -0.94, -0.32), "LeftFoot": Vector3(0.05, -0.45, 0.89),
	"RightUpperLeg": Vector3(-0.10, 0.10, 0.99), "RightLowerLeg": Vector3(-0.04, 0.04, 1.0), "RightFoot": Vector3(-0.05, 0.80, 0.60)}
const DIZ := {   # dizler kapanır, topuklar kalkar
	"LeftUpperLeg": Vector3(-0.04, -0.62, 0.78), "LeftLowerLeg": Vector3(-0.02, -0.66, -0.75), "LeftFoot": Vector3(0.0, -0.72, 0.69),
	"RightUpperLeg": Vector3(0.04, -0.62, 0.78), "RightLowerLeg": Vector3(0.02, -0.66, -0.75), "RightFoot": Vector3(0.0, -0.72, 0.69)}


static func _don(c: Node3D, d: Vector3) -> void:
	if "facing" in c and Vector2(d.x, d.z).length() > 0.01:
		c.facing = atan2(-d.x, -d.z)


static func _yk(y: Vector3) -> Basis:   # +Y'yi yöne çevirir
	y = y.normalized()
	return Basis(Quaternion(UP, y)) if absf(y.y) < 0.999 else Basis(Vector3.RIGHT, PI if y.y < 0.0 else 0.0)


# ------------------------------------------------------------------ ortak: yerden kalkan iri taş dilimleri
static func _dilim(pj, p: Vector3, n: int, r: float, s: float, kal: float, yon := Vector3.ZERO, ac := PI) -> void:
	var k: Color = preload("res://scripts/combat/fx/lib/doton_lib.gd").pal(p)["body"]
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.albedo_color = Color.from_hsv(k.h, k.s * 0.62, minf(1.0, k.v * 1.05))   # kırık yüz yüzey toprağından solgun
	m.roughness = 1.0
	m.metallic_specular = 0.0
	m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
	var a0 := atan2(yon.x, yon.z) if yon.length() > 0.01 else randf() * TAU
	for i in n:
		var x: MeshInstance3D = K.parca("kapi_hayvan", "dilim", i % 3)
		x.material_override = m
		var a := a0 + (lerpf(-ac, ac, (i + 0.5) / n) if ac < PI - 0.01 else TAU * i / n) + randf_range(-0.12, 0.12)
		var d := Vector3(sin(a), 0, cos(a))
		var q: Vector3 = pj.gp(p + d * r * randf_range(0.82, 1.15))
		var b := s * randf_range(0.75, 1.3)
		var eg := randf_range(0.65, 1.05)
		pj.scene_add(x, q)
		var ciz := func(u: float):
			x.global_transform = Transform3D(Basis(UP, a + PI) * Basis(Vector3.RIGHT, -eg * u) * Basis.from_scale(Vector3.ONE * b), q - UP * b * 0.62 * (1.0 - u))
		ciz.call(0.0)
		var tw := x.create_tween()
		tw.tween_method(ciz, 0.0, 1.0, 0.16 + 0.02 * (i % 4)).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_interval(kal + randf() * 0.4)
		tw.tween_method(ciz, 1.0, -0.4, 0.7).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_callback(x.queue_free)


static func _alcak_toz(pj, p: Vector3, n: int, r: float, dur: float, pal := Y.YER) -> void:   # yalnız yere yakın, eşitsiz
	for i in n:
		var a := TAU * i / n + randf_range(-0.25, 0.25)
		var d := Vector3(cos(a), 0, sin(a))
		Y._toz(pj, pj.gp(p + d * r * 0.3) + UP * 0.18, r * randf_range(0.22, 0.38), dur * randf_range(0.8, 1.2), d * r * randf_range(0.5, 0.9) + UP * 0.12, pal, 0.55)


# ------------------------------------------------------------------ kapı açık: saçak ve buhar (055-056'nın şartı da budur)
static func _pal(g: int) -> Array:
	return KIZIL if g >= 8 else (MAVI if g >= 7 else (YESIL if g >= 6 else HAVA))


## Buhar tutamı: bedenden ya da yerden kalkıp ortadan kopan ince kıvrım
static func _buhar(pj, p: Vector3, v: Vector3, en: float, dur: float, pal: Array, a := 0.75) -> void:
	var f := randf() * TAU
	var sd := v.cross(UP)
	sd = sd.normalized() if sd.length() > 0.05 else Vector3.RIGHT.rotated(UP, f)
	I.serit(pj, dur, en, pal, func(u: float) -> Array:
		var b := smoothstep(0.35, 1.0, u)
		var e := 1.0 - pow(1.0 - minf(u * 1.6, 1.0), 2.0)
		var o := []
		for i in 11:
			var s := lerpf(b * 0.9, e, i / 10.0)
			o.append(p + v * s + sd * sin(s * 5.0 + f - u * 3.0) * 0.10 * v.length() * s)
		return o, {"sa": func(u: float, s: float): return a * (1.0 - smoothstep(0.55, 1.0, u)) * (0.4 + 0.6 * s)})


## Açık kapının görünüşü: KapiGorunum (Blender örgüleri); kapılar kapanınca kendisi söner
static func _kapi(_pj, c: Node3D) -> void:
	if is_instance_valid(c) and PathJutsu.gate_level(c) > 0:
		LazyFx.g("KapiGorunum").kur(c)


## Kapılar kapanınca yükselen buhar sütunları ortadan parçalanır
static func _kapanis(pj, c: Node3D, pal: Array) -> void:
	var g: Vector3 = c.global_position
	for i in 4:
		var a := 0.6 + i * 1.7
		var o := g + Vector3(cos(a), 0, sin(a)) * (0.35 + 0.12 * i)
		var h := 1.5 + 0.35 * (i % 3)
		for q in 4:                                            # her sütun baştan ayrı parçalardan
			var y0 := h * q / 4.0
			var d := Vector3(cos(a + q * 2.0), 0.25, sin(a + q * 2.0)) * (0.2 + 0.35 * q)
			I.serit(pj, 0.9, 0.16, pal, func(u: float) -> Array:
				var ay := smoothstep(0.35, 1.0, u)
				var e := smoothstep(0.0, 0.25, u - q * 0.05)
				if e < 0.02:
					return []
				var o2 := []
				for s in 6:
					var k := s / 5.0
					o2.append(o + UP * (y0 + (h / 4.0) * k * e * (1.0 - 0.3 * ay)) + d * ay * (0.6 + 0.8 * k) + Vector3(sin(k * 4.0 + q + a), 0, cos(k * 3.0 + a)) * 0.05)
				return o2, {"incel": 0.55, "sa": func(u: float, _s: float): return 0.7 * (1.0 - smoothstep(0.45, 1.0, u))})
	Sfx.play("th_steam", g, 0.8, 0.6)


static func _ode(pj, c: Node3D, bedel: float) -> void:
	if PathJutsu.gate_level(c) < 1:
		if c is Player:
			c.hp = maxf(1.0, c.hp - c.max_hp * bedel)
		c.set_meta("gates", 1)
		c.set_meta("gates_until", Game.now() + 8.0)
	_kapi(pj, c)
	c.set_meta("kfx_gate_pump", 1.0)


# ------------------------------------------------------------------ 051 Omote Renge (sıra ve sargı ArcaneFX'te; burası onun havası, burgusu ve zemini)
## Yayın kısa basınç kesiği: bir yandan açılıp kapanan orak
static func _orak(pj, m: Callable, x: Vector3, y: Vector3, r: float, a0: float, a1: float, en: float, dur: float, pal := HAVA) -> void:
	I.serit(pj, dur, en, pal, func(u: float) -> Array:
		var o: Vector3 = m.call()
		var e := 1.0 - pow(1.0 - minf(u * 2.2, 1.0), 3.0)
		var b := smoothstep(0.35, 1.0, u)
		var P := []
		for i in 15:
			var a := lerpf(a0, a1, lerpf(b, e, i / 14.0))
			P.append(o + (x * cos(a) + y * sin(a)) * r)
		return P)


static func omote_kalkis(pj, c: Node3D, a: Vector3, b: Vector3) -> void:
	var d := (b - a) * Vector3(1, 0, 1)
	d = d.normalized() if d.length() > 0.05 else c.face_dir()
	var sd := d.cross(UP).normalized()
	var g: Vector3 = pj.gp(a)
	# kalkılan yerde: dizleri kapanmış kısa gölge ve ayak ucundan çıkan basınç kesiği
	var gl: Node3D = I.kopya(pj, c, HAVA, {"govde": 0.30, "kenar": 0.75})
	gl.global_position = a
	gl.scale = Vector3(1, 0.80, 1)
	I.kop_git(gl, "sil", 0.0, 1.0, 0.22, 0.04)
	I.sil(gl, 0.30)
	for s in [-1.0, 1.0]:
		_orak(pj, func(): return g + UP * 0.07, sd * s, d, 0.55, -0.2, 1.45, 0.13, 0.26)
	I.serit(pj, 0.24, 0.20, HAVA, func(u: float) -> Array:
		var o := []
		for i in 9:
			var k := lerpf(smoothstep(0.2, 1.0, u), minf(u * 3.0, 1.0), i / 8.0)
			o.append(a.lerp(b, k) + UP * (0.16 + 0.30 * k * k))
		return o)
	_alcak_toz(pj, a - d * 0.3, 3, 0.8, 0.5)


static func omote_tekme(pj, tt: Node3D) -> void:
	var g: Vector3 = pj.gp(tt.global_position)
	var kt := [tt]
	var son := [g]
	var m := func() -> Vector3:
		var x = VFX.canli(kt)
		if x != null:
			son[0] = x.global_position
		return son[0]
	for i in 3:                                              # yükselen tekmenin ardında üç farklı boyda burulan hava dili
		var a := i * 2.1 + 0.4
		I.serit(pj, 0.55, 0.16 - 0.03 * i, HAVA, func(u: float) -> Array:
			var h: float = maxf((m.call() as Vector3).y - g.y, 0.2)
			var o := []
			for q in 13:
				var k := lerpf(smoothstep(0.3, 1.0, u), 1.0, q / 12.0)
				var an := a + k * 2.4
				o.append(g + UP * h * k + Vector3(cos(an), 0, sin(an)) * lerpf(0.55, 0.22, k))
			return o)
	_dilim(pj, g, 4, 0.55, 0.34, 0.5)
	_alcak_toz(pj, g, 6, 1.3, 0.6)


static func omote_golge(pj, c: Node3D) -> void:
	var gl: Node3D = I.kopya(pj, c, HAVA, {"govde": 0.25, "kenar": 0.8})
	I.kop_git(gl, "sil", 0.0, 1.0, 0.28, 0.05)
	I.sil(gl, 0.36)


static func omote_burgu(pj, S: Dictionary, dur: float) -> void:   # iki beden tek baş aşağı burgu: eşit olmayan iki kalın, iki ince hava kolu
	var hs: float = S["hs"]
	for k in 4:
		var ph: float = k * 1.57 + [0.0, 0.35, -0.2, 0.5][k]
		var kal: bool = k % 2 == 0
		I.serit(pj, dur, (0.24 if kal else 0.10) * hs, HAVA if kal else SARGI, func(u: float) -> Array:
			if not S.has("ct") or S["slam"]:
				return []
			var cen: Vector3 = S["ct"]
			var o := []
			for i in 25:
				var s := i / 24.0
				var a := ph + s * TAU * 1.35 - u * dur * 26.0
				var r := lerpf(0.10, 1.25 if kal else 0.95, pow(s, 0.8)) * hs
				o.append(cen + Vector3(cos(a) * r, -0.95 * hs + s * (3.6 if kal else 4.8) * hs, sin(a) * r))
			return o, {"sa": func(u: float, s: float): return smoothstep(0.0, 0.15, u) * (1.0 - 0.75 * s)})


static func omote_yer(pj, p: Vector3, s: float) -> void:
	# sıkışan burgu yere değince sönüp dışa açılır: sargı uçları kıvrılarak yatar, taş dilimleri taç gibi kalkar
	for i in 7:
		var a := i * 0.90 + randf_range(-0.15, 0.15)
		var d := Vector3(cos(a), 0, sin(a))
		var sd := d.cross(UP)
		var uz := randf_range(1.5, 2.6) * s
		I.serit(pj, 1.5, 0.15 * s, SARGI, func(u: float) -> Array:
			var e := 1.0 - pow(1.0 - minf(u * 3.2, 1.0), 3.0)
			var ys := smoothstep(0.18, 0.55, u)
			var o := []
			for q in 13:
				var k := q / 12.0
				var h := (sin(k * PI * 0.9) * 1.1 + k * 0.7) * (1.0 - ys) * e + 0.06 + 0.10 * sin(k * 9.0 + i) * (1.0 - ys * 0.6) * k
				o.append(p + d * uz * k * e + sd * (sin(k * 5.0 + i) * 0.22 + k * k * 0.5 * (1.0 - e)) * s + UP * maxf(h, 0.05) * s)
			return o, {"incel": 0.35, "sa": func(u: float, _s: float): return 1.0 - smoothstep(0.75, 1.0, u)})
	_dilim(pj, p, 9, 1.35 * s, 1.0 * s, 2.4)
	_dilim(pj, p, 6, 2.5 * s, 0.6 * s, 2.0)
	J.catlak(pj, p, 3.4 * s, 5.0, 0.0)
	Y._ezik(pj, p, 1.5 * s, 6.0)
	_alcak_toz(pj, p, 9, 3.2 * s, 1.0)
	Y._tas(pj, p + UP * 0.3, int(12 * s), 8.0, 0.16 * s)


static func omote_bos(pj, c: Node3D) -> void:   # ıska: boşa savrulan tekme, tek orak
	var kc := [c]
	J.poz(pj, c, 0.75, 0.1, [J.K(0.0, 0.30, -14, 10, J.G_R, J.G_L, DIZ), J.K(0.12, 0.42, -20, 14, J.G_R, J.G_L, DIZ), J.K(0.24, 0.05, 20, -16, J.C_R, J.G_L, TEKME), J.K(0.42, 0.08, 24, -14, J.C_R, J.G_L, TEKME), J.K(0.75, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var d: Vector3 = c.face_dir()
	pj.after(0.18, func():
		var x = VFX.canli(kc)
		if x != null:
			_orak(pj, func(): return x.global_position + UP * 0.7 if is_instance_valid(x) else c.global_position, d, UP, 1.15, -0.7, 1.5, 0.22, 0.32))


# ------------------------------------------------------------------ 052 Ura Renge
static func ura_renge(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 14.0)
	if tt == null:   # yakında rakip yok: teknik başlamaz, kapı bedeli ödenmez
		pj.lotus_no_target(c, "Ura Renge")
		return
	_ode(pj, c, 0.1)
	pj.busy(c, 1.8)
	if not pj._lotus_open(c, tt):   # Arka Lotus da havaya kaldırılmış rakibe (Ön Lotus ile aynı şart)
		return
	var fd: Vector3 = pj.fwd(c, tt)
	var a0 := c.global_position
	# ayak arkasında iki ters hava bıçağı
	var ay: Callable = func(): return a0 + UP * 0.12 - fd * 0.25
	var sd := fd.cross(UP).normalized()
	_orak(pj, ay, -fd, sd, 0.75, -0.35, 1.35, 0.20, 0.34)
	_orak(pj, ay, -fd, -sd, 0.60, -0.35, 1.35, 0.15, 0.30)
	c.global_position = pj.gp(tt.global_position - fd * 1.0)
	_don(c, fd)
	var K_ := [J.K(0.0, 0.40, -10, 12, J.G_R, J.G_L, DIZ), J.K(0.08, 0.04, 18, -14, J.C_R, J.G_L, TEKME)]
	for k in 6:   # her vuruşun kendi uzvu: yumruk / tekme değişir
		var tk := 0.25 + k * 0.13
		var sg := k % 2 == 0
		K_.append(J.K(tk - 0.045, 0.30, -26 if sg else 26, 6, J.C_R if sg else J.G_R, J.G_L if sg else J.C_L, LG.HOP))
		K_.append(J.K(tk + 0.02, 0.12, 30 if sg else -30, 14 if k % 3 != 2 else -14, J.V_R if sg else J.G_R, J.G_L if sg else J.V_L, TEKME if k % 3 == 2 else LG.STEPIN))
	K_.append(J.K(1.05, 0.25, -30, -18, J.C_R, J.G_L, LG.HOP))
	K_.append(J.K(1.17, 0.62, 26, 30, J.V_R, J.C_L, LG.LOW))
	K_.append(J.K(1.55, 0.50, 18, 20, J.V_R, J.C_L, LG.LOW))
	K_.append(J.K(1.85, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT))
	J.poz(pj, c, 1.85, 0.05, K_)
	tt.take_hit(pj.inf(c, "ura_renge", 0.2, {"launch": 16.0, "knock": 0.0, "kind": "heavy"}))
	Sfx.play("hit_heavy", tt.global_position, 1.1, 0.8)
	var base: Vector3 = pj.gp(tt.global_position)
	_dilim(pj, base, 5, 0.6, 0.38, 0.8)
	_alcak_toz(pj, base, 6, 1.6, 0.7)
	var kc := [c]
	var kt := [tt]
	var last := [c.global_position]
	var KS := []                                              # vuruş köşeleri (hedefe göre)
	# kesik çokgen: vuruş köşelerini bağlayan, uçları kopuk düz kenarlar; son iniş öncesi dikleşen tek çizgiye toplanır
	I.suru(pj, I.kiymik_mesh(), HAVA, 6, 0.98, func(i: int, u: float) -> Array:
		var e = VFX.canli(kt)
		var el := 0.25 + u * 0.98
		if e == null or KS.size() <= i:
			return SU._gizli()
		var a: Vector3 = KS[i]
		var b: Vector3 = KS[i + 1] if KS.size() > i + 1 else a.rotated(UP, 2.1)
		var top := smoothstep(1.00, 1.14, el)
		var m: Vector3 = e.global_position + UP * 0.8
		var pa := (m + a * 1.05).lerp(m + UP * (1.6 - 0.5 * i), top)
		var pb := (m + b * 1.05).lerp(m + UP * (1.1 - 0.5 * i), top)
		var tz := el - (0.25 + i * 0.13)
		var d2 := pb - pa
		if d2.length() < 0.02:
			return SU._gizli()
		return [Transform3D(_yk(d2) * Basis.from_scale(Vector3(0.9, d2.length() * 0.78 * smoothstep(0.0, 0.05, tz), 0.9)), (pa + pb) * 0.5), 0.55 + 0.45 * exp(-tz * 7.0), (0.45 + 0.55 * exp(-tz * 5.0)) * (1.0 - smoothstep(1.16, 1.22, el))])
	for k in 6:
		pj.after(0.25 + k * 0.13, func():
			var x: Node3D = VFX.canli(kc)
			var e = VFX.canli(kt)
			if not pj.live(e) or not pj.live(x):
				return
			var side := Vector3(cos(k * 2.1), 0.4, sin(k * 2.1)) * 1.2
			# eski pozun kısa kaması: gidilen yöne uzayıp incelen gölge
			var gl: Node3D = I.kopya(pj, x, HAVA if k % 2 == 0 else _pal(maxi(3, PathJutsu.gate_level(x))), {"govde": 0.55, "kenar": 0.9})
			var y1: Vector3 = e.global_position + side
			var mv := y1 - x.global_position
			if mv.length() > 0.1:
				var ye := mv.normalized()
				var p0: Vector3 = x.global_position + UP * 0.9
				var tw := gl.create_tween()
				tw.tween_method(func(u: float):
					var B := Basis.IDENTITY
					var bz := 1.0 - 0.80 * u
					var uz := 1.0 + 0.9 * u
					for q in 3:
						var ek := Vector3.ZERO
						ek[q] = 1.0
						B[q] = ek * bz + ye * ye[q] * (uz - bz)
					gl.global_transform = Transform3D(B, p0 + mv * 0.35 * u - B * (UP * 0.9)), 0.0, 1.0, 0.18)
			I.kop_git(gl, "fade", 1.0, 0.0, 0.12, 0.08)
			I.sil(gl, 0.22)
			x.global_position = y1
			last[0] = y1
			KS.append(side)
			_don(x, -side)
			var hp: Vector3 = e.global_position + UP * 0.8
			J.carp(pj, hp, -side.normalized(), 0.55 + 0.05 * k, true)
			Sfx.play("punch", e.global_position, 1.2 + k * 0.05)
			e.take_hit(pj.inf(x, "ura_renge", 0.22, {"knock": 0.0, "launch": 2.0, "kind": "light", "hitstop": 0.03})))
	pj.after(1.15, func():
		var x: Node3D = VFX.canli(kc)
		var e = VFX.canli(kt)
		if not pj.live(x):
			return
		var p: Vector3 = pj.gp(e.global_position if pj.live(e) else x.global_position)
		var sky: Vector3 = e.global_position if pj.live(e) else p + UP * 4.0
		x.global_position = p + UP * 0.2
		if pj.live(e):
			e.global_position = p
		I.serit(pj, 0.30, 0.55, HAVA, func(u: float) -> Array:   # dikleşen iniş hattı
			var o := []
			for i in 9:
				o.append((sky + UP * 1.6).lerp(p + UP * 0.1, lerpf(smoothstep(0.25, 1.0, u), 1.0, i / 8.0)))
			return o)
		_dilim(pj, p, 11, 2.0, 0.85, 2.6)
		_dilim(pj, p, 8, 3.4, 0.5, 2.2)
		J.catlak(pj, p, 5.0, 6.0, 0.0)
		Y._ezik(pj, p, 2.0, 7.0)
		_alcak_toz(pj, p, 12, 5.0, 1.2)                         # toz yalnız zeminde
		Y._tas(pj, p + UP * 0.3, 14, 9.0, 0.18)
		pj.shake(1.3)
		Sfx.play("boom", p, 0.6)
		pj.hit(x, p + UP * 0.6, 4.0, pj.inf(x, "ura_renge", 1.8, {"knock": 12.0, "kind": "heavy"}), [e] if pj.live(e) else [])
		if pj.live(e):   # hedefe kilitli: yere çakılan hedef kaymış olsa da son darbe onu bulur
			e.take_hit(pj.inf(x, "ura_renge", 1.8, {"knock": 12.0, "kind": "heavy"})))


# ------------------------------------------------------------------ 053 Hachimon Tonkō no Jin
static func _kabuk(pj, c: Node3D, pal: Array) -> void:   # eski kabuk bedenden ayrılıp dışa açılır
	var gl: Node3D = I.kopya(pj, c, pal, {"govde": 0.20, "kenar": 1.0})
	var o := gl.global_position
	var tw := gl.create_tween()
	tw.tween_method(func(u: float):
		var e := 1.0 - pow(1.0 - u, 3.0)
		gl.scale = Vector3(1.0 + 0.55 * e, 1.0 + 0.16 * e, 1.0 + 0.55 * e)
		gl.global_position = o - UP * 0.10 * e, 0.0, 1.0, 0.45)
	I.kop_git(gl, "sil", 0.0, 1.0, 0.34, 0.10)
	I.sil(gl, 0.48)


static func _ac(pj, c: Node3D, g: int, ilk: bool) -> void:
	var pal := _pal(g)
	var p: Vector3 = pj.gp(c.global_position)
	# açılış hareketi Blender'dan (plan/blender/anim/kapi_dovus.py "ac"): 1-3 Lee, 4-6 Ura Renge, 7 Kyōmon, 8 Shimon
	var ha: Dictionary = preload("res://scripts/combat/temel_bm.gd").measured("tai_kapi_ac_%d" % (0 if g <= 3 else 1 if g <= 6 else g - 5))
	var an: float = ha["hit"]
	LazyFx.g("KapiGorunum").kur(c, an + 0.1)   # patlama anında _kapi açar
	var ov = Y._ov(c)
	if ov != null:
		ov.play_keys(ha, 1.0)
		var ko := [ov]
		pj.after(float(ha["len"]) + 0.02, func():
			var o = VFX.canli(ko)
			if o != null and is_same(o.key_anim, ha):   # araya vuruş girdiyse onu kesme
				o.stop_keys())
	var kc := [c]
	# karından başa yükselen kısa basınç düğümü: birbirine dolanan iki kıvrım
	for q in 2:
		J3.hortum(pj, 0.40, func(el: float) -> Array:
			var x = VFX.canli(kc)
			if x == null:
				return []
			var u := el / 0.40
			var y0 := lerpf(0.42, 0.74, smoothstep(0.0, 0.9, u)) * I.boy(x)
			var o := []
			for i in 13:
				var s := i / 12.0
				var a := s * 7.5 + q * PI + el * 14.0
				o.append(x.global_position + UP * (y0 + (s - 0.5) * 0.20) + (x.face_dir() * (0.17 + 0.05 * sin(a)) + x.face_dir().cross(UP) * 0.09 * cos(a)))
			return o, func(s: float) -> float: return 0.030 * sin(clampf(s, 0.02, 0.98) * PI), func(_e: float, _s: float) -> float: return 0.0, func(el: float) -> float: return smoothstep(0.0, 0.08, el) * (1.0 - smoothstep(0.32, 0.40, el)), pal)
	pj.after(an, func():
		var x: Node3D = VFX.canli(kc)
		if not pj.live(x):
			return
		_kabuk(pj, x, pal)
		_kapi(pj, x)
		x.set_meta("kfx_gate_pump", 1.6)
		var r := 2.2 + 0.35 * g
		_alcak_toz(pj, p, 7 + int(g / 2.0), r, 0.9)
		J.catlak(pj, p, r * 0.55, 2.2, 0.0)
		_dilim(pj, p, 4 + int(g / 2.0), r * 0.42, 0.26 + 0.03 * g, 1.4)
		Y._tas(pj, p + UP * 0.2, 5 + g, 4.0 + 0.5 * g, 0.12)
		pj.shake(0.8 if ilk else 0.5 + g * 0.08)
		Sfx.play("th_steam", p, 0.7, 0.8)
		Sfx.play("boom", p, 1.3, 0.4))


static func hachimon_tonko_no_jin(pj, c: Node3D, _t: Node3D) -> void:
	# kanon: kapılar sırayla açılır. İlk açılış Yaşam Kapısı'na (3) kadar; açıkken tekrar: 6. (Görüş), 7. (Hayret), 8. (Ölüm)
	if c is Player and c.combat.modes.gates > 0:   # kapılar B ile zaten açık: teknik aynı kapıları sürdürür, sıradakini açar
		c.combat.cooldowns["hachimon_tonko_no_jin"] = 1.5
		c.combat.modes.next_gate()
		return
	var cur: int = PathJutsu.gate_level(c)
	var nxt := 3 if cur < 3 else (6 if cur < 6 else (7 if cur < 7 else 8))
	if cur >= 8:
		return
	var KF = LazyFx.g("KinjutsuFXA")
	if cur > 0:   # kapı yükseltme: kısa bekleme, aynı akış devam eder
		c.set_meta("gates", nxt)
		KF._gate_buff(c, nxt, maxf(float(c.get_meta("gates_until", 0.0)), Game.now() + (14.0 if nxt == 8 else 10.0)) - Game.now())
		c.set_meta("gates_until", maxf(float(c.get_meta("gates_until", 0.0)), Game.now() + (14.0 if nxt == 8 else 10.0)))
		_ac(pj, c, nxt, false)
		Combat.popup_text(c.global_position + UP * 2.6, "%d. Kapı: %s Kapısı açıldı!" % [nxt, PathJutsu.GATE_NAMES[nxt]], _pal(nxt)[1])
		if nxt >= 8:
			var ko := [c]
			pj.after(maxf(0.5, float(c.get_meta("gates_until", 0.0)) - Game.now()), func():
				var x: Node3D = VFX.canli(ko)
				if pj.live(x):   # Ölüm Kapısı kapanınca beden tükenir (kanon: kullanıcı ölür; oyunda can 1, uzun yavaşlık)
					x.hp = 1.0
					pj.st(x, "slow", 15.0)
					Combat.popup_text(x.global_position + UP * 2.4, "Ölüm Kapısı'nın bedeli: beden tükendi", Color(1, 0.4, 0.35)))
		if c is Player:
			c.combat.cooldowns["hachimon_tonko_no_jin"] = 1.5
		elif c.get("jcd") is Dictionary:
			c.jcd["hachimon_tonko_no_jin"] = Game.now() + 1.5
		return
	c.set_meta("gates", nxt)
	c.set_meta("gates_until", Game.now() + 25.0)
	if c is Player:
		Combat.popup_text(c.global_position + UP * 2.6, "%d. Kapı: %s Kapısı açıldı!" % [nxt, PathJutsu.GATE_NAMES[nxt]], PathJutsu.GATE_GREEN)
	pj.busy(c, 0.8)
	_ac(pj, c, nxt, true)
	# kapılar açıkken bütün ten kızarır (Modlar'daki kapılarla aynı oran: oyuncu ve NPC); her tikte yeniden uygulanır, sönmez
	var PM = load("res://scripts/combat/player_modes.gd")
	var mdl = c.get("model")
	if mdl and mdl.has_method("set_skin_tint"):
		mdl.set_skin_tint(PM.GATE_RED, PM.gate_red_k(nxt))
	KF._gate_buff(c, nxt, 25.0)
	var kc := [c]
	pj.every(25.0, 0.4, func(_i, _k):
		var x: Node3D = VFX.canli(kc)
		if pj.live(x):
			var gl: int = PathJutsu.gate_level(x)
			if gl == 0:
				return
			var md2 = x.get("model")
			if md2 and is_instance_valid(md2) and md2.has_method("set_skin_tint"):
				md2.set_skin_tint(PM.GATE_RED, PM.gate_red_k(gl))
			# açık kapı başına can akışı (8. kapı: ölüm kapısı, hızla yakar)
			x.hp = maxf(1.0, x.hp - x.max_hp * (0.0015 * gl + (0.01 if gl >= 8 else 0.0))), func():
		var x: Node3D = VFX.canli(kc)
		var md3 = x.get("model") if is_instance_valid(x) else null
		if md3 and is_instance_valid(md3) and md3.has_method("set_skin_tint"):
			md3.set_skin_tint(PM.GATE_RED, 0.0)
		# kanon (Lee, Ura Renge sonrası): kapılar kapanınca kaslar yırtılmış, beden kımıldayamaz; yüksek kapı = uzun bitkinlik
		if pj.live(x):
			var gl2 := int(x.get_meta("gates", 0))
			if gl2 >= 1:   # Modlar'daki kapı bitkinliğiyle aynı kayıt ve formül
				var MD = LazyFx.g("Modes")
				var ex: float = MD.kapi_yorgun(x, gl2)
				if ex <= 0.0:
					return   # beden bu kapılara alışkın (Gai: 1-5 yormaz)
				if x is Player:
					Buffs.add("mode_tired", ex, MD.TIRED_MODS)
				elif x.has_method("add_buff"):
					x.add_buff("mode_tired", ex, MD.TIRED_MODS))


# ------------------------------------------------------------------ 054 Asakujaku
const TUY_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
instance uniform float yan = -1.0;       // >=0: tek tüy, uçtan köke sönme
varying float son;
varying float ton;
varying float al;
""" + I.GUR + """
void vertex() { son = yan < 0.0 ? 1.0 - COLOR.a : yan; ton = yan < 0.0 ? COLOR.r : 0.7; al = 1.0; }
void fragment() {
	vec2 q = vec2(UV.x * 2.0 - 1.0, UV.y);                       // x -1..1, y kök 0 .. uç 1
	float en = 0.16 + 0.80 * sin(pow(q.y, 1.5) * 2.75);           // uca doğru genişleyen tavus tüyü
	en *= smoothstep(1.0, 0.90, q.y) * 0.35 + 0.65;
	float dis = step(0.5, fract((q.y * 1.0 - abs(q.x) * 0.16) * 21.0)) * 0.13 * smoothstep(0.1, 0.4, q.y);   // ayrık ince dal uçları
	float x = abs(q.x);
	if (x > en - dis && x > 0.055) { discard; }
	float n = ivn(vec3(q * vec2(5.0, 9.0), ton * 9.0));
	float yn = 1.0 - son * 1.12;                                   // sönme sınırı uçtan iner
	if (q.y > yn + (n - 0.5) * 0.12) { discard; }
	vec2 b = vec2(q.x, (q.y - 0.74) / 0.150);
	float badem = abs(b.x) - 0.30 * (1.0 - b.y * b.y);              // koyu badem boşluğu
	vec3 c = mix(c0, c1, smoothstep(0.15, 0.55, 1.0 - x / max(en, 0.05) + n * 0.25 + q.y * 0.15));
	c = mix(c, c2, smoothstep(0.050, 0.025, x) * 0.9);
	if (abs(b.y) < 1.0) {
		c = mix(c, c2, smoothstep(0.17, 0.11, badem));
		c = mix(c, vec3(0.13, 0.035, 0.045), smoothstep(0.02, -0.02, badem));
		c = mix(c, c1, smoothstep(0.02, -0.02, abs(b.x) - 0.10 * (1.0 - b.y * b.y * 4.0)) * step(abs(b.y), 0.5));
	}
	float kn = smoothstep(yn - 0.10, yn - 0.01, q.y) * step(0.01, son);
	ALBEDO = mix(c, c2, kn);
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""


static func _tuy_ag() -> ArrayMesh:   # kökü başlangıçta, +Y'ye uzanır, ucu arkaya kıvrılır, iki kanat hafif V
	return I.cached("kapi_tuy", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 9:
			for s in [-1.0, 0.0]:
				for w in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
					var y: float = (i + w[0]) / 9.0
					var x: float = s + w[1]
					st.set_uv(Vector2(x * 0.5 + 0.5, y))
					st.add_vertex(Vector3(x * 0.20, y - 0.05 * y * y, -0.16 * y * y + absf(x) * 0.05))
		return st.commit())


static func _tuy_mat() -> ShaderMaterial:
	return I.cached("kapi_tuy_m", func(): return Y._mal(TUY_SH, "kapi_tuy", KOR))


static func asakujaku(pj, c: Node3D, t: Node3D) -> void:
	_ode(pj, c, 0.12)
	pj.busy(c, 1.6)
	var d: Vector3 = pj.fwd(c, t)
	_don(c, d)
	var right := d.cross(UP).normalized()
	var tt = pj.tg(c, t, 18.0)
	var aim: Vector3 = (tt.global_position + UP) if tt else c.global_position + d * 12.0 + UP
	var ger := [{"RightUpperArm": Vector3(-0.55, -0.55, -0.63), "RightLowerArm": Vector3(-0.05, -0.05, 1.0)}, {"LeftUpperArm": Vector3(0.55, -0.55, -0.63), "LeftLowerArm": Vector3(0.05, -0.05, 1.0)}]
	var K_ := [J.K(0.0, 0.25, 0, 8, J.G_R, J.G_L, LG.FIGHT), J.K(0.20, 0.48, 0, 16, ger[0], ger[1], LG.LOW), J.K(0.50, 0.50, 0, 12, ger[0], ger[1], LG.LOW)]
	for k in 11:                                             # sol sağ yumruk yağmuru
		var sg := k % 2 == 0
		K_.append(J.K(0.56 + k * 0.07, 0.40, 20 if sg else -20, 14, J.V_R if sg else ger[0], ger[1] if sg else J.V_L, LG.STEPIN if sg else LG.LOW))
	K_.append(J.K(1.42, 0.35, 8, 10, J.V_R, J.C_L, LG.STEPIN))
	K_.append(J.K(1.75, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT))
	J.poz(pj, c, 1.75, 0.2, K_)
	var hr: Callable = J.kon(pj, c, "RightHand", 2.1)
	var hl: Callable = J.kon(pj, c, "LeftHand", 2.1)
	var kc := [c]
	# yumruklarda biriken ince kor
	I.suru(pj, I.kiymik_mesh(), KOR, 12, 1.5, func(i: int, u: float) -> Array:
		if VFX.canli(kc) == null:
			return SU._gizli()
		var el := u * 1.5
		var h: Vector3 = ((hr if i % 2 == 0 else hl).call() as Transform3D).origin
		var a := i * 1.05 + el * 9.0
		var s := smoothstep(0.0, 0.45, el) * (1.0 - smoothstep(1.35, 1.5, el))
		var o := (right * cos(a) + UP * sin(a)) * (0.10 + 0.10 * (1.0 - smoothstep(0.0, 0.4, el))) - d * 0.04 * (i % 3)
		return [Transform3D(_yk((right * -sin(a) + UP * cos(a)) - d * 0.8) * Basis.from_scale(Vector3(0.40, 0.17, 0.40) * s), h + o), 0.5 + 0.08 * (i % 6), s])
	const N := 22
	var F := []
	for k in N:                                              # yelpaze: ortadan dışa sırayla açılır, boylar eşit değil
		var a := lerpf(-1.42, 1.42, k / float(N - 1))
		F.append([(right * sin(a) + UP * cos(a)), 2.1 + 0.55 * [0.2, 1.0, 0.55][k % 3] + 0.5 * cos(a), a])
	# her yumrukla bir tüy yerinden kopar
	var x_: MultiMeshInstance3D = I.suru(pj, _tuy_ag(), KOR, N, 1.40, func(k: int, u: float) -> Array:
		var x = VFX.canli(kc)
		if x == null:
			return SU._gizli()
		var el := u * 1.40
		var t0 := 0.08 + 0.012 * absf(k - 10.5)
		var ac := I_cik((el - t0) / 0.26)
		var ts := 0.55 + k * 0.035
		if ac < 0.02 or el > ts:
			return SU._gizli()
		var f: Vector3 = F[k][0]
		var s := smoothstep(0.0, 1.0, clampf((el - t0) / 0.40, 0.0, 1.0))
		var yn := UP.slerp(f, s) if f.dot(UP) > -0.99 else f     # kapalı demet dışa açılır
		var gr := 1.0 - 0.35 * smoothstep(ts - 0.05, ts, el)
		var z := (-d + f * 0.05).normalized()
		var xx := yn.cross(z).normalized()
		var bz := Basis(xx, yn, xx.cross(yn)) * Basis(UP, 0.18 * sin(el * 6.0 + k))
		return [Transform3D(bz * Basis.from_scale(Vector3(1.5, float(F[k][1]) * ac * gr, 1.3)), x.global_position + UP * 1.05 - d * 0.42), 0.3 + 0.6 * float(k % 3) / 2.0, 1.0])
	x_.material_override = _tuy_mat()
	for k in N:
		pj.after(0.55 + k * 0.035, func():
			var x: Node3D = VFX.canli(kc)
			if not pj.live(x):
				return
			var from: Vector3 = x.global_position + UP * 1.3 + (F[k][0] as Vector3) * 1.35 - d * 0.35
			# her yumruk atıldığı an hedefin ŞİMDİKİ yerine + kaçış yönüne nişan alır
			var aim_now := aim
			if pj.live(tt):
				var tv: Vector3 = tt.velocity if "velocity" in tt else Vector3.ZERO
				aim_now = tt.global_position + UP + Vector3(tv.x, 0, tv.z) * (from.distance_to(tt.global_position) / 44.0)
			var target := aim_now + right * randf_range(-0.9, 0.9) + UP * randf_range(-0.5, 0.8)
			var n := I.mi(_tuy_ag(), _tuy_mat())
			n.set_instance_shader_parameter("yan", 0.0)
			n.basis = Basis(Vector3.BACK, float(F[k][2]) * -1.0) * Basis(Vector3.RIGHT, -PI * 0.5) * Basis.from_scale(Vector3(1.25, 1.35, 1.25))
			n.position = Vector3(0, 0, 0.9)
			pj.shot(x, from, (target - from).normalized(), 44.0, n, pj.inf(x, "asakujaku", 0.16, {"element": "katon", "burn": 1.5, "knock": 2.0, "kind": "light"}), null, false, 0.6, func(hp: Vector3, _h): _son_tuy(pj, hp, (target - from).normalized(), float(F[k][2])))
			if k % 4 == 0:
				Sfx.play("fire", from, 1.4, 0.4)
			if k % 2 == 0:
				Sfx.play("swing_heavy", from, 1.5, 0.35))
	pj.after(1.36, func():                                   # son korlar bileğin gerisine dökülür
		if VFX.canli(kc) == null:
			return
		for h in [hr, hl]:
			I.sac(pj, I.kiymik_mesh(), KOR, (h.call() as Transform3D).origin, 7, 1.8, 0.55, 0.12, {"yon": -d * 1.6 + UP * 0.2, "dus": 6.0}))


static func I_cik(u: float) -> float:   # taşıp oturan açılma
	u = clampf(u, 0.0, 1.0)
	return 1.0 + 2.2 * pow(u - 1.0, 3.0) + 1.2 * pow(u - 1.0, 2.0)


static func _son_tuy(pj, p: Vector3, d: Vector3, a: float) -> void:
	var n := I.mi(_tuy_ag(), _tuy_mat())
	pj.scene_add(n, p - d * 1.15)
	n.global_basis = _yk(d) * Basis(UP, a) * Basis.from_scale(Vector3(1.4, 1.25, 1.4))
	I.git(n, "yan", 0.0, 1.0, 0.26, 0.03)
	I.sil(n, 0.32)
	I.nokta(pj, p, 0.42, KOR, 0.02, 0.02, 0.10, {"yildiz": 1.0})
	I.sac(pj, I.kiymik_mesh(), KOR, p, 4, 3.0, 0.35, 0.10, {"yon": -d * 0.8, "dus": 7.0})


# ------------------------------------------------------------------ 055 Hirudora
const KAPLAN_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
instance uniform float ac = 0.0;        // yüzün basınç çanağına açılması
instance uniform float sil = 0.0;
instance uniform float yl = 0.0;        // yele: 1, 2, 3
instance uniform float cn = 0.0;        // alt çene
varying vec3 lp;
varying vec3 wn;
varying float dg;
""" + I.GUR + """
void vertex() {
	vec3 p = VERTEX;
	lp = p;
	float g = max(0.0, p.z);                                              // geriye doğru
	float ak = sin(g * 3.2 - TIME * 15.0 + p.x * 2.0) * 0.055 * g * step(0.5, yl) + sin(g * 6.0 - TIME * 22.0) * 0.02 * g;
	p.y += ak;
	p.x += ak * 0.6 * sign(p.x);
	// çene iki yana açılır, bütün yüz kenara gerilip çukur bir çanağa döner
	float a = ac;
	float ys = sign(p.x + 0.0001);
	p.x += ys * a * (cn > 0.5 ? 1.25 * smoothstep(0.0, 0.6, a) : 0.25);
	vec2 y = p.xy - vec2(0.0, 0.1);
	float r = length(y);
	vec2 yn = r > 0.001 ? y / r : vec2(0.0, 1.0);
	float rh = r * (1.0 + a * 1.7) + a * a * (0.7 + 0.35 * yl);
	p.xy = mix(p.xy, vec2(0.0, 0.1) + yn * rh, smoothstep(0.0, 0.7, a));
	p.z = mix(p.z, 0.35 - 0.16 * rh * rh * 0.55 + p.z * 0.12, smoothstep(0.15, 1.0, a));
	dg = a;
	VERTEX = p;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec3 nn = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	float is = dot(nn, normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	float ck = ivn(vec3(lp.x * 3.5, lp.y * 3.5, lp.z * 1.1 - TIME * 6.0));    // geriye akan hava damarı
	float t = is + (ck - 0.5) * 0.34;
	vec3 gol = c0 * 1.35;
	vec3 c = mix(gol, c1, smoothstep(0.30, 0.42, t));
	c = mix(c, mix(c1, c2, 0.65), smoothstep(0.66, 0.74, t));
	float agz = COLOR.r, ciz = COLOR.g, cik = COLOR.b;
	if (yl > 0.5) {
		c = mix(c, c0 * 1.2, smoothstep(0.62, 0.72, ciz + (ck - 0.5) * 0.4) * 0.55);
		c = mix(c, c2, smoothstep(0.62, 0.80, cik + (ck - 0.5) * 0.3) * 0.7);
	} else {
		c = mix(c, c0 * 0.75, smoothstep(0.35, 0.60, ciz) * 0.92);
		c = mix(c, c2, smoothstep(0.25, 0.45, cik));                        // beyaz kaş ve burun sırtı
		c = mix(c, vec3(0.035, 0.055, 0.15), smoothstep(0.25, 0.45, agz));    // lacivert boş ağız ve göz
	}
	float es = max(sil, dg > 0.01 ? smoothstep(0.45, 1.0, dg) : 0.0);
	float dl = ivn(lp * vec3(2.6, 2.6, 1.0) + vec3(0.0, 0.0, -TIME * 1.5));
	float yt = yl > 0.5 ? smoothstep(0.60, 1.0, cik) * 0.62 * step(0.42, ck) : 0.0;   // tüy uçları seyrelir
	if (dl < max(es * 1.05, 0.0) || yt > 0.5) { discard; }
	c = mix(c, c2, smoothstep(0.10, 0.0, dl - es) * step(0.01, es));
	ALBEDO = c;
}
"""


static func _kaplan(s: float) -> Node3D:
	var k := Node3D.new()
	var m: ShaderMaterial = I.cached("kapi_kaplan_m", func(): return Y._mal(KAPLAN_SH, "kapi_kaplan", HAVA))
	for ad in ["kaplan", "cene", "yele0", "yele1", "yele2"]:
		var n: MeshInstance3D = K.parca("kapi_hayvan", ad)
		n.material_override = m
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		n.name = ad
		if ad.begins_with("yele"):
			n.set_instance_shader_parameter("yl", float(int(ad.right(1)) + 1))
		if ad == "cene":
			n.set_instance_shader_parameter("cn", 1.0)
		k.add_child(n)
	k.scale = Vector3.ONE * s
	return k


static func hirudora(pj, c: Node3D, t: Node3D) -> void:
	_ode(pj, c, 0.15)
	pj.busy(c, 1.1)
	var d: Vector3 = pj.fwd(c, t)
	_don(c, d)
	var sd := d.cross(UP).normalized()
	var A := {"RightUpperArm": Vector3(-0.30, -0.62, 0.45), "RightLowerArm": Vector3(0.55, 0.45, 0.62)}
	var B := {"LeftUpperArm": Vector3(0.30, -0.62, 0.45), "LeftLowerArm": Vector3(-0.55, 0.45, 0.62)}
	var A2 := {"RightUpperArm": Vector3(-0.22, -0.10, 0.96), "RightLowerArm": Vector3(0.10, 0.10, 0.99)}
	var B2 := {"LeftUpperArm": Vector3(0.22, -0.10, 0.96), "LeftLowerArm": Vector3(-0.10, 0.10, 0.99)}
	J.poz(pj, c, 1.2, 0.25, [J.K(0.0, 0.25, 0, 6, J.G_R, J.G_L, LG.FIGHT), J.K(0.16, 0.50, 0, -4, A, B, LG.SHIFT), J.K(0.30, 0.55, 0, 2, A, B, LG.SHIFT), J.K(0.38, 0.42, 0, 26, A2, B2, LG.STEPIN), J.K(0.85, 0.44, 0, 22, A2, B2, LG.STEPIN), J.K(1.2, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var hr: Callable = J.kon(pj, c, "RightHand", 1.0)
	var hl: Callable = J.kon(pj, c, "LeftHand", 1.0)
	for q in 2:                                              # avuçlar arasında birbirini ezen iki hava kıvrımı
		J3.hortum(pj, 0.40, func(el: float) -> Array:
			if VFX.canli(kc) == null:
				return []
			var a: Vector3 = (hr.call() as Transform3D).origin
			var b: Vector3 = (hl.call() as Transform3D).origin
			var m := (a + b) * 0.5 + d * 0.16
			var ez := smoothstep(0.08, 0.32, el)
			var s0 := 1.0 if q == 0 else -1.0
			var o := []
			for i in 15:
				var s := i / 14.0
				var an := s0 * (s * 5.2 + el * 16.0) + q * PI
				var r := (0.05 + 0.20 * s) * (1.0 - 0.45 * ez)
				o.append(m + sd * s0 * 0.10 * (1.0 - ez) + (sd * cos(an) + UP * sin(an)) * r + d * (s - 0.5) * 0.10 * s0)
			return o, func(s: float) -> float: return 0.045 * sin(clampf(s, 0.02, 0.98) * PI), func(_e: float, _s: float) -> float: return 0.0, func(el: float) -> float: return smoothstep(0.0, 0.08, el) * (1.0 - smoothstep(0.35, 0.40, el)), HAVA if q == 0 else [Color("243A66"), Color("7E9CC4"), Color("E4F0FA")])
	Sfx.play("wind", c.global_position, 0.7, 0.6)
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var from: Vector3 = c.global_position + UP * 1.4 + d * 1.6
		var node := _kaplan(0.35)
		var son := {"b": false, "p": from}
		var pr = pj.shot(c, from, d, 24.0, node, pj.inf(c, "hirudora", 2.2, {"knock": 22.0, "launch": 6.0, "kind": "heavy", "hitstop": 0.1}), pj.tg(c, t, 30.0), true, 1.5, func(pos: Vector3, hedef) -> void:
			if hedef != null:                                  # yol üstündeki her hedefte kısa hava yarılması
				J.carp(pj, pos, d, 1.0, false)
				return
			if son["b"]:
				return
			son["b"] = true
			_canak(pj, pos, d))
		pr.radius = 3.6   # kanon: göl dalgasını yaran dev hava basıncı — dar mermi değil
		node.create_tween().tween_property(node, "scale", Vector3.ONE * 1.75, 0.20).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		for i in 3:                                          # yele yayları hızla geride kalıp yetişir
			var yl: Node3D = node.get_node("yele%d" % i)
			yl.position.z = 0.9 + 0.7 * i
			yl.create_tween().tween_property(yl, "position:z", 0.0, 0.34 + 0.10 * i).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		var kp := [pr]
		var IZ := [from]
		var son_yon := [d]
		for i in 3:                                          # gövdenin arkasında üç incelen hava şeridi
			var a: float = [2.55, 0.55, -1.35][i]
			I.serit(pj, 1.62, [0.85, 0.58, 0.36][i], HAVA, func(u: float) -> Array:
				var x = VFX.canli(kp)
				if x != null and not x.dead:
					if i == 0 and (IZ[-1] as Vector3).distance_to(x.global_position) > 0.35:
						IZ.append(x.global_position)
						if IZ.size() > 26:
							IZ.pop_front()
					if x.vel.length() > 0.1:
						son_yon[0] = x.vel.normalized()
				elif IZ.size() > 2 and i == 0:
					IZ.pop_front()
				if IZ.size() < 4:
					return []
				var sg: Vector3 = (son_yon[0] as Vector3).cross(UP).normalized()
				var n := IZ.size()
				var o := []
				for q in n:
					var s := q / float(n - 1)
					var r := lerpf([0.35, 0.6, 0.9][i], 1.35, s)
					var an := a + (1.0 - s) * 0.9
					o.append((IZ[q] as Vector3) + (sg * cos(an) + UP * sin(an)) * r)
				return o, {"incel": 0.9, "sa": func(_u: float, s: float): return 0.85 * smoothstep(0.0, 0.5, s)})
		pj.every(1.5, 0.15, func(_i, _k):                      # altından geçtiği yer yarılır
			var x = VFX.canli(kp)
			if x == null or x.dead:
				return
			var g: Vector3 = pj.gp(x.global_position)
			if x.global_position.y - g.y > 5.0:
				return
			Y._ezik(pj, g, 1.1, 3.6, d * 1.2)
			for s in [-1.0, 1.0]:
				_dilim(pj, g + sd * s * 1.5, 1, 0.2, randf_range(0.45, 0.75), 1.6, sd * s, 0.3)
				Y._toz(pj, g + sd * s * 1.3 + UP * 0.2, 0.8, 0.7, sd * s * 1.6 + UP * 0.2, Y.YER, 0.5))
		J.carp(pj, from, d, 1.2, false)
		pj.shake(1.0)
		Sfx.play("wind", from, 0.5)
		Sfx.play("roar", from, 1.3, 0.6))


## Burun durur, çene iki yana açılır, bütün yüz ve yele geniş basınç çanağına döner
static func _canak(pj, p: Vector3, d: Vector3) -> void:
	var n := _kaplan(1.75)
	pj.scene_add(n, p)
	n.look_at(p + d, UP if absf(d.y) < 0.95 else Vector3.RIGHT)
	n.scale = Vector3.ONE * 1.75
	for e in n.get_children():
		I.git(e, "ac", 0.0, 1.0, 0.52, 0.06)
	I.sil(n, 0.62)
	var g: Vector3 = pj.gp(p)
	pj.after(0.10, func():
		_dilim(pj, g, 9, 2.6, 1.3, 2.4, d, 1.9)
		_dilim(pj, g + d * 1.6, 7, 3.6, 0.8, 2.0, d, 1.5)
		J.catlak(pj, g, 5.0, 5.0, 0.0)
		Y._ezik(pj, g, 2.2, 6.0, d)
		_alcak_toz(pj, g, 11, 5.0, 1.2)
		Y._tas(pj, g + UP * 0.4, 16, 11.0, 0.22, UP + d)
		pj.shake(1.2)
		Sfx.play("boom", p, 0.9))


# ------------------------------------------------------------------ 056 Sekizō
const SUTUN_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
instance uniform float on = 0.0;       // ilerleyen ağız 0..1
instance uniform float yir = 0.0;       // uçtan başlayan yırtılma
instance uniform float boy = 34.0;
instance uniform float th = 0.0;
instance uniform float dudak = 1.0;
varying vec2 q;
varying vec3 wn;
""" + I.GUR + """
void vertex() {
	q = UV;                                // x çevre, y boy (0 yumruk .. 1 uç)
	float ic = UV2.x;                       // iç duvar
	float r = mix(0.55, 1.75, pow(q.y, 0.7));
	float n = ivn(vec3(cos(q.x * 6.2832) * 1.6, sin(q.x * 6.2832) * 1.6 + th, q.y * boy * 0.35 - TIME * 9.0));
	r *= 0.82 + 0.36 * n;
	float hb = sin((q.x * 2.0 + q.y * boy * 0.085 - TIME * 2.6) * 6.2832);
	r *= 1.0 + 0.17 * hb * smoothstep(0.02, 0.15, q.y);
	r *= 1.0 + dudak * 0.75 * exp(-pow((q.y - on) * boy / 1.7, 2.0));         // ağızda dışa kıvrılan kalın dudak
	r *= 1.0 + yir * 0.9 * q.y;                                               // yırtılınca gevşer
	r *= mix(1.0, 0.58, ic);
	VERTEX = vec3(cos(q.x * 6.2832) * r, sin(q.x * 6.2832) * r, -q.y * boy);
	NORMAL = vec3(cos(q.x * 6.2832), sin(q.x * 6.2832), 0.0) * (1.0 - 2.0 * ic);
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	q.y = UV.y;
}
void fragment() {
	float ic = UV2.x;
	if (q.y > on) { discard; }
	float hel = q.x * 2.0 + q.y * boy * 0.085 - TIME * 2.6;
	float n = ivn(vec3(cos(q.x * 6.2832) * 2.2, sin(q.x * 6.2832) * 2.2 + th, q.y * boy * 0.45 - TIME * 12.0));
	float bn = sin(hel * 6.2832) * 0.5 + 0.5;                              // burgu sırtı 1, oluğu 0
	float is = dot(normalize(wn), normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	float st = ivn(vec3(cos(q.x * 6.2832) * 8.0, sin(q.x * 6.2832) * 8.0 + th, q.y * boy * 0.30 + q.x * 2.0 - TIME * 10.0));   // boyuna ince akış çizgileri
	float t = is * 0.42 + n * 0.22 + bn * 0.30 + st * 0.46;
	vec3 c = mix(c0 * 1.3, c1, smoothstep(0.46, 0.54, t));
	c = mix(c, c2, smoothstep(0.84, 0.92, t));
	c = mix(c, c0, smoothstep(0.24, 0.16, st) * 0.85);
	c = mix(c, c2, smoothstep(0.90, 0.97, bn) * 0.7);
	if (ic > 0.5) { c = mix(vec3(0.05, 0.08, 0.19), c0, smoothstep(0.55, 0.85, n)); }
	// yırtık: uçtan geriye, çevrede eşitsiz dişler; gövdede boyuna aralıklar
	float ds = ivn(vec3(q.x * 9.0, th * 3.0, 1.0)) * 0.55 + 0.45 * abs(fract(q.x * 5.0 + th) - 0.5) * 2.0;
	float sn = 1.0 - yir * 1.55 + ds * 0.5 * min(1.0, yir * 3.0);
	if (q.y > sn) { discard; }
	float ar = ivn(vec3(cos(q.x * 6.2832) * 2.6 + 7.0, sin(q.x * 6.2832) * 2.6, q.y * boy * 0.16 - TIME * 3.0 + th));
	ar = ar * 0.55 + bn * 0.25 + st * 0.20;
	if (ar < 0.24 + yir * 0.5) { discard; }
	c = mix(c, c2, smoothstep(0.05, 0.0, ar - 0.24 - yir * 0.5) * (1.0 - ic));
	c = mix(c, c2, smoothstep(0.05, 0.0, on - q.y) * (1.0 - ic * 0.6));
	ALBEDO = c;
}
"""


static func _sutun_ag() -> ArrayMesh:
	return I.cached("kapi_sutun", func() -> ArrayMesh:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for ic in 2:
			for i in 48:
				for j in 28:
					for w in [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]:
						st.set_uv(Vector2((j + w[1]) / 28.0, (i + w[0]) / 48.0))
						st.set_uv2(Vector2(ic, 0))
						st.set_normal(UP)
						st.add_vertex(Vector3(0, 0, -(i + w[0]) / 48.0))
		var m := st.commit()
		m.custom_aabb = AABB(Vector3(-5, -5, -46), Vector3(10, 10, 47))
		return m)


## Sekizō (kanon, Guy): beş adım, her adım tek hava topu. HER BASIŞ BİR YUMRUK: basışlar arasında yürünür, zıplanır, kaçılır, yer değiştirilir;
## 5 sn içinde basılmazsa sayım başa döner. Beşinci en ağırı. Her yumruk candan yer. Havada ya da yere doğru atılan yumruk atanı geri iter
## (Guy'ın havayı tekmeleyerek yükselmesi). Yapay zekâ beş adımı hedefini her seferinde yeniden nişanlayarak, arada yürüyerek atar.
const SEKIZO_ARA := 5.0
static func sekizo_adim(c: Node) -> int:
	return int(c.get_meta("sekizo_n", 0)) if Game.now() - float(c.get_meta("sekizo_t", -99.0)) < SEKIZO_ARA else 0


static func sekizo(pj, c: Node3D, t: Node3D) -> void:
	_ode(pj, c, 0.04)
	if c is Player:
		_sekizo_vur(pj, c, t, sekizo_adim(c))
		return
	for k in 5:
		pj.after(k * 0.5, func():
			if pj.live(c) and not c.has_status("stun") and String(c.get("state")) not in ["hitstun", "knockdown"]:
				_sekizo_vur(pj, c, t if pj.live(t) else null, k))


static func _sekizo_vur(pj, c: Node3D, t: Node3D, k: int) -> void:
	c.set_meta("sekizo_n", (k + 1) % 5)
	c.set_meta("sekizo_t", Game.now())
	if k > 0:   # ilk adımın bedeli kapının kendisi
		c.hp = maxf(1.0, c.hp - c.max_hp * 0.015)
	pj.busy(c, 0.16)
	var dd: Vector3 = pj.aim_at(c, t, c.global_position + UP * 1.3)
	_don(c, dd)
	var d := Vector3(dd.x, 0, dd.z)
	d = d.normalized() if d.length() > 0.05 else c.face_dir()
	var o: Vector3 = c.global_position + UP * 1.3 + dd * 0.8
	var sg := k % 2 == 0
	J.poz(pj, c, 0.42, 0.03, [J.K(0.0, 0.40, -28 if sg else 28, 10, J.C_R if sg else J.G_R, J.G_L if sg else J.C_L, LG.STEPIN),
		J.K(0.04, 0.46, 32 if sg else -32, 20, J.V_R if sg else J.G_R, J.C_L if sg else J.V_L, LG.PIVOT if sg else LG.PIVOT_L),
		J.K(0.22, 0.44, 30 if sg else -30, 18, J.V_R if sg else J.G_R, J.C_L if sg else J.V_L, LG.PIVOT if sg else LG.PIVOT_L),
		J.K(0.42, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	_buhar(pj, c.global_position + UP * 1.15 + d * 0.35, -d * 1.6 + UP * 0.35, 0.22, 0.5, _pal(maxi(3, PathJutsu.gate_level(c))), 0.8)
	var L := 34.0 + k * 2.0
	var n := I.mi(_sutun_ag(), I.cached("kapi_sutun_m", func(): return Y._mal(SUTUN_SH, "kapi_sutun", HAVA)))
	pj.scene_add(n, o)
	n.global_basis = Basis.looking_at(dd, UP)
	n.set_instance_shader_parameter("boy", L)
	n.set_instance_shader_parameter("th", 3.7 * k)
	n.set_instance_shader_parameter("dudak", 2.3 if k == 4 else 1.0)     # beşinci darbenin geniş kenarı
	n.scale = Vector3(1.35, 1.35, 1.0) if k == 4 else Vector3.ONE
	var b := {"y": 0.0, "hz": 1.0 / 0.95, "yan": Vector3.ZERO}
	var kn := [n]
	var tw := n.create_tween()
	tw.tween_method(func(u: float): n.set_instance_shader_parameter("on", 1.0 - pow(1.0 - u, 2.0)), 0.0, 1.0, 0.16)
	tw.tween_interval(0.08 if k < 4 else 0.20)
	var p0 := o
	pj.every(2.2, 1.0 / 60.0, func(i, _k):
		var x = VFX.canli(kn)
		if x == null:
			return
		var el: float = i / 60.0 - (0.24 if k < 4 else 0.40)
		if el < 0.0:
			return
		b["y"] = minf(1.0, float(b["y"]) + float(b["hz"]) / 60.0)
		x.set_instance_shader_parameter("yir", b["y"])
		x.global_position = p0 + (b["yan"] as Vector3) * float(b["y"])
		if float(b["y"]) >= 1.0:
			x.queue_free())
	J.carp(pj, o + dd * 0.3, dd, 1.0 if k < 4 else 1.7, false)
	var fd := Vector3(dd.x, 0, dd.z).normalized()
	for j in 5:
		var q: Vector3 = pj.gp(c.global_position + fd * (4.0 + j * 4.5))
		var ys := fd.cross(UP) * (1.0 if (j + k) % 2 == 0 else -1.0)
		_dilim(pj, q + ys * 1.3, 1, 0.2, randf_range(0.5, 0.9) * (1.4 if k == 4 else 1.0), 1.4, ys, 0.3)
		Y._toz(pj, q + ys * 0.8 + UP * 0.2, 1.0 + 0.15 * j, 0.8, ys * 1.5 + fd * 1.5 + UP * 0.2, Y.YER, 0.5)
	Y._ezik(pj, pj.gp(c.global_position + fd * 9.0), 0.8, 4.5, fd * 7.0)
	pj.shake(0.6 + k * 0.12)
	Sfx.play("boom", o, 1.2 - k * 0.08, 0.6)
	Sfx.play("wind", o, 0.7, 0.5)
	var guc := 1.3 if k == 4 else 1.0
	var inf: Dictionary = pj.inf(c, "sekizo", 0.75 * guc, {"knock": 16.0 * guc, "launch": 3.0, "kind": "heavy", "hitstop": 0.05})
	if absf(dd.y) < 0.3:
		Combat.hit_zone(c, c.global_position + UP * 0.4, dd, L, 10.0, 5.0, inf)
	else:   # yukarı / aşağı atılan top: kendi hattı boyunca
		WorldDamage.impact(o + dd * minf(L, 9.0), 3.0, inf)
		for f in pj.get_tree().get_nodes_in_group("fighters"):
			if f == c or not Combat.hostile(c, f) or f.is_dead():
				continue
			var v: Vector3 = f.global_position + UP * float(f.height) * 0.5 - o
			var u := v.dot(dd)
			if u > 0.0 and u < L and (v - dd * u).length() < 1.0 + u * 0.16 + float(f.height) * 0.35:
				var q := inf.duplicate()
				q["attacker"] = c
				q["dir"] = dd
				f.take_hit(q)
	# tepki: havadayken ya da yere doğru vurunca hava topu atanı öbür yana fırlatır
	if c is Player and (not c.grounded or dd.y < -0.45):
		c.velocity = -dd * (11.0 + k * 1.5) + UP * 5.0


# ------------------------------------------------------------------ 057 Yagai
const EJDER_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
instance uniform float kur = 0.0;       // buharın hatlara kavuşması
instance uniform float sik = 0.0;       // topuk eksenine sıkışma
instance uniform float sil = 0.0;
varying vec3 lp;
varying vec3 wn;
""" + I.GUR + """
void vertex() {
	vec3 p = VERTEX;
	lp = p;
	float n = ivn(p * 2.2 + vec3(0.0, 0.0, -TIME * 7.0)) - 0.5;
	p += NORMAL * n * mix(0.75, 0.13, kur);
	p.z += (1.0 - kur) * 1.4 * (n + 0.5);
	p.xy *= 1.0 - 0.94 * sik * (1.0 - 0.10 * n);
	float a = sik * 2.6 * p.z;                                           // sıkışırken eksen çevresinde burulur
	p.xy = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * p.xy;
	VERTEX = p;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	float ck = ivn(vec3(lp.x * 3.0, lp.y * 3.0, lp.z * 1.0 - TIME * 7.0));
	float hat = COLOR.g, agz = COLOR.r;
	float is = dot(normalize(wn) * (FRONT_FACING ? 1.0 : -1.0), normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	float t = is * 0.8 + ck * 0.4;
	vec3 c = mix(c0, c1, smoothstep(0.36, 0.50, t));
	c = mix(c, mix(c1, c2, 0.5), smoothstep(0.78, 0.88, t));
	c = mix(c, c2, smoothstep(0.35, 0.60, hat) * (0.45 + 0.55 * step(0.45, is)));     // kaş ve çene hatları
	c = mix(c, vec3(0.12, 0.012, 0.03), smoothstep(0.30, 0.50, agz) * (1.0 - smoothstep(0.35, 0.6, hat)));
	float dol = max(hat * 1.1, 0.58 + 0.10 * COLOR.b);                                   // hatlar dolu, arası açık buhar
	float dl = ck * 0.75 + 0.25 * ivn(lp * 5.0 + vec3(0.0, 0.0, -TIME * 9.0));
	if (dl > dol * kur + 0.12 * kur) { discard; }
	if (sil > 0.0 && dl < sil * 1.05) { discard; }
	c = mix(c, c2, sik * 0.85);
	ALBEDO = c;
}
"""
const BUHAR_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
varying vec3 wn;
varying float g;
""" + I.GUR + """
void vertex() { wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); g = COLOR.a; }
void fragment() {
	float a = UV.y * 6.2832;
	float ck = ivn(vec3(cos(a) * 2.6, sin(a) * 2.6, UV.x * 11.0 - TIME * 7.0));
	float is = dot(normalize(wn), normalize(vec3(0.42, 0.80, 0.38))) * 0.5 + 0.5;
	float t = is * 0.6 + ck * 0.6;
	if (ck < 0.62 - 0.55 * UV.x || ck < 1.0 - g) { discard; }              // kuyruk seyrek, başa doğru sık
	vec3 c = mix(c0, c1, smoothstep(0.44, 0.54, t));
	c = mix(c, c2, smoothstep(0.88, 0.97, t));
	ALBEDO = mix(c, c2, smoothstep(0.06, 0.0, ck - 0.62 + 0.55 * UV.x) * 0.8);
}
"""
const BUK_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
uniform sampler2D ek : hint_screen_texture, repeat_disable, filter_linear_mipmap;
instance uniform float g = 0.0;
void fragment() {
	float r = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float m = smoothstep(1.0, 0.55, r);
	vec2 y = normalize(NORMAL.xy + vec2(0.0001));
	float b = sin(r * 9.0 - g * 5.0) * 0.5 + 0.7;
	vec2 uv = SCREEN_UV + vec2(-y.x, y.y) * m * g * 0.060 * b;
	ALBEDO = textureLod(ek, uv, 0.0).rgb;
	ALPHA = m;
}
"""


static func yagai(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 30.0)
	pj.busy(c, 1.8)
	_kapi(pj, c)
	c.set_meta("kfx_gate_pump", 1.6)
	var d0: Vector3 = pj.fwd(c, tt)
	_don(c, d0)
	var R0 := {"RightUpperArm": Vector3(-0.75, -0.35, -0.55), "RightLowerArm": Vector3(-0.35, -0.55, 0.75)}
	var L0 := {"LeftUpperArm": Vector3(0.45, -0.25, 0.86), "LeftLowerArm": Vector3(-0.35, 0.30, 0.88)}
	J.poz(pj, c, 2.0, 0.1, [J.K(0.0, 0.25, 0, 8, J.G_R, J.G_L, LG.FIGHT), J.K(0.25, 0.62, -22, 26, R0, L0, LG.LOW), J.K(0.75, 0.70, -30, 32, R0, L0, LG.LOW), J.K(0.88, 0.30, 0, 24, R0, L0, LG.STEPIN), J.K(0.96, 0.10, 26, -22, J.C_R, J.C_L, TEKME), J.K(1.45, 0.14, 24, -18, J.C_R, J.C_L, TEKME), J.K(1.75, 0.60, 0, 30, J.G_R, J.G_L, LG.LOW), J.K(2.0, 0.3, 0, 10, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var g0: Vector3 = pj.gp(c.global_position)
	J.catlak(pj, g0 + d0 * 0.3, 2.2, 3.0, 0.3)                  # ön ayak yere kilitlenir
	_dilim(pj, g0 + d0 * 0.35, 5, 0.55, 0.32, 1.0)
	Sfx.play("roar", c.global_position, 0.6)
	pj.shake(1.0)
	for q in 3:                                              # omuz üstünde yay gibi gerilen kızıl buhar
		J3.hortum(pj, 0.90, func(el: float) -> Array:
			var x = VFX.canli(kc)
			if x == null:
				return []
			var fd: Vector3 = x.face_dir()
			var sg := fd.cross(UP).normalized()
			var gr := smoothstep(0.10, 0.80, el)
			var o := []
			var h := I.boy(x) * 0.95
			for i in 17:
				var s := lerpf(0.5 - 0.5 * smoothstep(0.0, 0.25, el), 0.5 + 0.5 * smoothstep(0.0, 0.25, el), i / 16.0)
				var a := lerpf(-1.55, 1.55, s)
				# iki ucu öne çekilir, sırtı geri gerilir
				o.append(x.global_position + UP * (h + (0.16 + 0.13 * q) * cos(a)) + sg * sin(a) * (0.55 + 0.16 * q) * (1.0 - 0.20 * gr) + fd * (0.55 * sin(a) * sin(a) - (0.45 + 0.12 * q) * cos(a) * (0.4 + 0.9 * gr)) + UP * 0.03 * sin(s * 14.0 - el * 13.0 + q))
			return o, func(s: float) -> float: return (0.075 - 0.018 * q) * pow(sin(clampf(s, 0.02, 0.98) * PI), 0.7), func(el: float, s: float) -> float: return 0.35 * maxf(0.0, sin(s * 11.0 - el * 12.0 + q)), func(el: float) -> float: return smoothstep(0.0, 0.12, el), KIZIL)
	pj.every(0.9, 0.09, func(_i, k):
		var x = VFX.canli(kc)
		if x != null:
			var p: Vector3 = I.kemik(x, ["Hips", "LeftLowerLeg", "RightLowerLeg", "RightLowerArm"][randi() % 4], 0.5)
			_buhar(pj, p, UP * (0.9 + k) - x.face_dir() * 0.5, 0.13, 0.5, KIZIL, 0.8))
	var bas := func(kn: Array, p: Vector3, dd: Vector3, ol: float):
		var x = VFX.canli(kn)
		if x != null:
			x.global_transform = Transform3D(Basis.looking_at(dd, UP) * Basis.from_scale(Vector3.ONE * ol), p)
	pj.after(0.9, func():
		if not pj.live(c):
			return
		var d: Vector3 = pj.fwd(c, tt)
		_don(c, d)
		var start := c.global_position
		var dist: float = 26.0 if tt == null else c.global_position.distance_to(tt.global_position) + 6.0
		var end: Vector3 = pj.gp(start + d * dist)
		var sg := d.cross(UP).normalized()
		var bh := I.boy(c)
		# ejder: buhar koşu boyunca kaş ve çene hatlarına kavuşur, tekme uzadığında topuk eksenine sıkışır
		var ej: MeshInstance3D = K.parca("kapi_hayvan", "ejder")
		ej.material_override = I.cached("kapi_ejder_m", func(): return Y._mal(EJDER_SH, "kapi_ejder", KIZIL))
		ej.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ej.extra_cull_margin = 20.0
		pj.scene_add(ej, start)
		var ke := [ej]
		const KOS := 0.34
		var yol := func(u: float) -> Vector3:
			return start.lerp(end, u) + UP * (bh * 0.75 + sin(u * PI) * 0.9) + sg * sin(u * TAU) * 0.55
		var tw := ej.create_tween()
		tw.tween_method(func(u: float):
			var e := pow(u, 0.85)
			ej.set_instance_shader_parameter("kur", smoothstep(0.0, 0.75, u))
			var a: Vector3 = yol.call(e)
			var b: Vector3 = yol.call(minf(1.0, e + 0.03))
			var dd := (b - a).normalized() if (b - a).length() > 0.01 else d
			bas.call(ke, a, dd, lerpf(0.55, 1.45, smoothstep(0.0, 0.7, u))), 0.0, 1.0, KOS)
		tw.tween_method(func(u: float):
			ej.set_instance_shader_parameter("sik", pow(u, 1.6))
			bas.call(ke, end + UP * bh * 0.62 + d * 0.9 * u, d, 1.45), 0.0, 1.0, 0.16)
		tw.tween_method(func(u: float): ej.set_instance_shader_parameter("sil", u), 0.0, 1.0, 0.10)
		tw.tween_callback(ej.queue_free)
		for q in 2:                                          # gövde: başın arkasında iki eşit olmayan burgu, sonda uca çekilir
			J3.hortum(pj, KOS + 0.42, func(el: float) -> Array:
				var u := minf(el / KOS, 1.0)
				var ck := smoothstep(KOS - 0.04, KOS + 0.24, el)
				var o := []
				for i in 27:
					var s := i / 26.0
					var k := pow(u, 0.85) * lerpf(maxf(0.0, 1.0 - 9.0 / maxf(dist, 1.0)) * smoothstep(0.3, 1.0, u), 1.0, lerpf(s, 1.0, ck))
					var an := k * 11.0 + q * PI - el * 5.0
					o.append((yol.call(k) as Vector3) + (sg * cos(an) + UP * sin(an)) * (0.50 if q == 0 else 0.85) * sin(minf(s * 1.3, 1.0) * PI * 0.5) * (1.0 - ck) - d * 0.6 + Vector3(0, 0.001 * i, 0))
				return o, func(s: float) -> float: return (0.42 if q == 0 else 0.20) * pow(s, 0.6) * (1.0 - 0.45 * s * s), func(el: float, s: float) -> float: return 0.45 * maxf(0.0, sin(s * 13.0 - el * 20.0 + q * 2.0)), func(el: float) -> float: return 1.0 - smoothstep(KOS + 0.18, KOS + 0.30, el), KIZIL, I.cached("kapi_buhar_m", func(): return Y._mal(BUHAR_SH, "kapi_buhar", KIZIL)))
		for k in 7:                                          # yol boyunca yarılan zemin
			var q: Vector3 = pj.gp(start.lerp(end, k / 6.0))
			var ys := sg * (1.0 if k % 2 == 0 else -1.0)
			_dilim(pj, q + ys * 1.1, 2, 0.5, randf_range(0.6, 1.0), 1.8, ys, 0.6)
			Y._toz(pj, q + ys * 0.7 + UP * 0.2, 1.0, 0.9, ys * 1.4 + UP * 0.3, Y.YER, 0.5)
		Y._ezik(pj, pj.gp(start.lerp(end, 0.5)), 0.9, 6.0, d * dist * 0.45)
		c.global_position = end
		Combat.hit_zone(c, start, d, dist, 10.0, 4.0, pj.inf(c, "yagai", 6.0, {"knock": 30.0, "launch": 10.0, "kind": "heavy", "hitstop": 0.2}))
		pj.after(KOS + 0.10, func():                          # temas: yakın çizgiler bükülür, ince parlak kama, sonra buhar çöker
			var p := end + UP * bh * 0.62 + d * 1.0
			var sm := SphereMesh.new()
			sm.radius = 1.0
			sm.height = 2.0
			sm.radial_segments = 32
			sm.rings = 16
			var ms := ShaderMaterial.new()
			ms.shader = I.cached("kapi_buk", func():
				var s := Shader.new()
				s.code = Game.sh(BUK_SH)
				return s)
			var b := I.mi(sm, ms)
			pj.scene_add(b, p)
			var tb := b.create_tween()
			tb.tween_method(func(u: float):
				b.scale = Vector3.ONE * lerpf(1.2, 2.6, u)
				b.set_instance_shader_parameter("g", sin(u * PI)), 0.0, 1.0, 0.34)
			tb.tween_callback(b.queue_free)
			I.suru(pj, I.kiymik_mesh(), [KIZIL[1], Color("FF9A78"), Color("FFF6EC")], 1, 0.32, func(_i: int, u: float) -> Array:
				var uz := lerpf(2.0, 5.2, 1.0 - pow(1.0 - u, 3.0))
				return [Transform3D(_yk(d) * Basis.from_scale(Vector3(1.5 * (1.0 - u) + 0.05, uz, 1.5 * (1.0 - u) + 0.05)), p + d * (uz * 0.5 - 0.8)), 1.0, 1.0 - smoothstep(0.75, 1.0, u)])
			var ge: Vector3 = pj.gp(end + d * 1.5)
			_dilim(pj, ge, 11, 2.4, 1.35, 2.8, d, 2.2)
			_dilim(pj, ge + d * 1.5, 8, 4.0, 0.9, 2.4, d, 1.6)
			J.catlak(pj, ge, 6.0, 6.0, 0.4)
			_alcak_toz(pj, ge, 10, 6.0, 1.3)
			Y._tas(pj, ge + UP * 0.4, 16, 12.0, 0.24, UP + d)
			pj.shake(2.0)
			Sfx.play("boom", end, 0.4)
			pj.after(0.32, func():
				for i in 8:                                    # çöken buhar
					var a := i * 0.8
					var q := p - d * (0.3 * i) + Vector3(cos(a), 0.7 + 0.1 * i, sin(a)) * 0.8
					Y._toz(pj, q, 0.7 + 0.08 * i, 1.1, Vector3(cos(a) * 0.5, -(q.y - ge.y) * 0.8, sin(a) * 0.5), KIZIL, 0.45)))
		if c is Player:
			c.hp = minf(c.hp, c.max_hp * 0.1)
			pj.st(c, "slow", 12.0)
			Hud.msg("Gece Gayı'nın bedeli: bedenin tükendi.", Color(1, 0.4, 0.4)))
