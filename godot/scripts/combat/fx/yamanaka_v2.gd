class_name YamanakaV2
## Yamanaka klanı (klan 337-345): soluk, üst üste binen profil çizgileri ve içi boş odak. İkinci yüz çizgisi hedefe oturunca
## konturlar birleşir; geride kalan tek işaret bakışın yön değiştirmesidir. Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const Z = preload("res://scripts/combat/fx/lib/zincir_lib.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const PAL := [Color("554A79"), Color("B6A5DE"), Color("F9EFFF")]
const SIFA := [Color("2F6E4E"), Color("86DCA0"), Color("F2FFE8")]
const PEN_R := {"RightUpperArm": Vector3(-0.10, 0.16, 0.98), "RightLowerArm": Vector3(0.40, 0.34, 0.85)}   # iki el yüz hizasında birleşir
const PEN_L := {"LeftUpperArm": Vector3(0.10, 0.16, 0.98), "LeftLowerArm": Vector3(-0.40, 0.34, 0.85)}
const DUS_R := {"RightUpperArm": Vector3(-0.10, -0.98, 0.12), "RightLowerArm": Vector3(0.02, -0.98, 0.16)}
const DUS_L := {"LeftUpperArm": Vector3(0.16, -0.98, 0.05), "LeftLowerArm": Vector3(0.02, -0.96, 0.24)}
const SAKAK_R := {"RightUpperArm": Vector3(-0.72, -0.05, 0.60), "RightLowerArm": Vector3(0.62, 0.76, -0.10)}   # iki parmak şakakta

const CIZ_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color;
uniform vec3 c1 : source_color;
uniform vec3 c2 : source_color;
varying vec4 cs;
void vertex() { cs = INSTANCE_CUSTOM; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float f = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float t = f * (0.55 + 0.45 * cs.x);
	vec3 c = mix(c0, c1, smoothstep(0.15, 0.55, t));
	c = mix(c, c2 * 1.35, smoothstep(0.50, 0.88, t));
	ALBEDO = c;
	float uc = hd_sm(0.0, 0.10, UV.x) * smoothstep(1.0, 0.86, UV.x);   // uçlar incelip kaybolur
	ALPHA = smoothstep(0.02, 0.70, f) * cs.y * uc * ke_ad(UV.x, cs.z);
}
"""


static func _profil() -> Mesh:   # alın, burun, dudak, çene, boyun: +Z'ye bakar, başın ortası köken
	return I.cached("yam_profil", func():
		var o := []
		for p in [[-0.050, 0.124], [0.010, 0.128], [0.058, 0.108], [0.084, 0.072], [0.091, 0.038], [0.084, 0.016], [0.098, -0.002], [0.114, -0.018], [0.094, -0.029], [0.100, -0.041], [0.090, -0.050], [0.096, -0.061], [0.082, -0.074],
				[0.086, -0.096], [0.066, -0.110], [0.028, -0.098], [0.000, -0.078], [-0.012, -0.108], [-0.014, -0.150]]:
			o.append(Vector3(0, p[1], p[0]))
		var r := []
		for i in o.size():
			r.append(0.0112)
		return I.boru(o, r, 7))


static func _yay() -> Mesh:   # yarıçapı 1, yarım turdan az kısa açık yay (yatay), ortası +X
	return I.cached("yam_yay", func():
		var o := []
		var r := []
		for i in 17:
			var a := deg_to_rad(lerpf(-84.0, 84.0, i / 16.0))
			o.append(Vector3(cos(a), 0, sin(a)))
			r.append(0.075)
		return I.boru(o, r, 7))


## fn(i, el) -> [Transform3D, parlaklık 0..1, alfa 0..1, (isteğe bağlı) çizilme 0..1]
static func cizgiler(pj, mesh: Mesh, n: int, sure: float, fn: Callable, pal := PAL) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = n
	var x := MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = Z.boya("yam_ciz", CIZ_SH, pal)
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	x.extra_cull_margin = 60.0
	pj.get_tree().current_scene.add_child(x)
	x.global_transform = Transform3D.IDENTITY
	var g := func(u: float):
		for i in n:
			var r: Array = fn.call(i, u * sure)
			mm.set_instance_transform(i, r[0])
			mm.set_instance_custom_data(i, Color(r[1], clampf(r[2], 0.0, 1.0), r[3] if r.size() > 3 else 1.1, 0))
	g.call(0.0)
	var tw := x.create_tween()
	tw.tween_method(g, 0.0, 1.0, sure)
	tw.tween_callback(x.queue_free)
	return x


static func _bas(pj, n: Node3D, sure: float) -> Callable:   # başın ortası (kişi yok olursa son yeri)
	var k: Callable = J.kon(pj, n, "Head", sure)
	var kn := [n]
	var bs: float = pj.body_scale(n)
	var f := [n.face_dir() if n.has_method("face_dir") else Vector3.FORWARD]
	return func() -> Array:
		var x = VFX.canli(kn)
		if x != null and x.has_method("face_dir"):
			f[0] = x.face_dir()
		return [(k.call() as Transform3D).origin + (UP * 0.075 + (f[0] as Vector3) * 0.02) * bs, f[0], bs]


static func _bak(f: Vector3) -> Basis:
	var z := f.normalized() if f.length() > 0.01 else Vector3.BACK
	var x := UP.cross(z)
	x = x.normalized() if x.length() > 0.01 else Vector3.RIGHT
	return Basis(x, z.cross(x), z)


static func _nefes(p: Vector3) -> void:   # içe çekilen nefes ve ince yankı
	Sfx.play("absorb", p, 1.5, 0.45)
	Sfx.play("genjutsu", p, 1.35, 0.55)


## Zihin aktarımı: göndericinin alnından üç soluk profil ayrılır, uçuşta üst üste kayar, hedefin yüzüne oturunca birleşir.
static func aktar(pj, bas: Callable, c_gec: float, tt: Node3D, sure: float, son := Callable(), n := 3) -> void:
	var hed := _bas(pj, tt, c_gec + sure + 0.7)
	var a0: Array = bas.call()
	var b0: Array = hed.call()
	var yan: Vector3 = ((b0[0] as Vector3) - (a0[0] as Vector3)).cross(UP).normalized()
	cizgiler(pj, _profil(), n * 2, c_gec + sure + 0.40, func(i: int, el: float) -> Array:
		var e := el - c_gec
		var A: Array = bas.call()
		var B: Array = hed.call()
		var iz := i / n   # ikinci katman biraz geriden gelen soluk iz
		var k := i % n - (n - 1) * 0.5
		var u := clampf(e / sure - iz * 0.10, 0.0, 1.0)
		u = u * u * (3.0 - 2.0 * u)
		var bir := smoothstep(0.0, 0.16, e - sure)   # oturma: konturlar birleşir
		var p := (A[0] as Vector3).lerp(B[0], u) + (yan * k * 0.20 + UP * absf(k) * 0.10) * sin(u * PI) * (1.0 + 0.5 * iz)
		var yol := (B[0] as Vector3) - (A[0] as Vector3)
		var z: Vector3 = yol.normalized().slerp(B[1], smoothstep(0.82, 1.0, u)) if yol.length() > 0.05 and yol.normalized().dot(B[1]) > -0.98 else (yol if u < 0.9 else B[1])
		var bb := _bak(z).rotated(UP, k * 0.55 * (1.0 - bir))
		var s := lerpf(1.0, 1.0 + 0.85 * sin(u * PI), 1.0) * lerpf(A[2], B[2], u) * (1.0 + 0.10 * bir)
		var al := smoothstep(-0.12, 0.0, e) * (0.85 if iz == 0 else 0.35) * (1.0 - smoothstep(0.12, 0.36, e - sure))
		if iz == 1:
			al *= 1.0 - smoothstep(-0.02, 0.08, e - sure)
		return [Transform3D(bb.scaled(Vector3.ONE * s), p), 0.55 + 0.45 * bir - 0.25 * iz, al, smoothstep(-0.12, 0.05, e) * 1.1])
	pj.after(maxf(0.01, c_gec), func():   # geride kalan yumuşak iz: iki ince tül, ortası boş
		for q in 2:
			I.serit(pj, sure + 0.22, 0.13, PAL, func(w: float) -> Array:
				var e := w * (sure + 0.22)
				var u0 := clampf(e / sure, 0.0, 1.0)
				u0 = u0 * u0 * (3.0 - 2.0 * u0)
				var k0 := clampf((e - 0.16) / sure, 0.0, 1.0)
				k0 = k0 * k0 * (3.0 - 2.0 * k0)
				if u0 - k0 < 0.01:
					return []
				var A: Vector3 = bas.call()[0]
				var B: Vector3 = hed.call()[0]
				var o := []
				for j in 18:
					var s := lerpf(k0, u0, j / 17.0)
					o.append(A.lerp(B, s) + (yan * (q * 2.0 - 1.0) * 0.16 + UP * 0.06 * sin(s * 9.0 + q * 2.0)) * sin(s * PI))
				return o, {"sa": func(_w, s): return 0.50 * s}))
	var kt := [tt]
	if son.is_valid():
		pj.after(c_gec + sure, func():
			var x = VFX.canli(kt)
			if x != null:
				son.call(x))


## İçi boş odak: iki kısa yay kapanıp gözbebeği hizasında bir an kalır
static func odak(pj, yer: Callable, r: float, sure: float, ac: float, ters := false, dik := true) -> void:
	cizgiler(pj, _yay(), 2, sure, func(i: int, el: float) -> Array:
		var q: Array = yer.call()
		var k := smoothstep(0.0, ac, el)
		if ters:
			k = 1.0 - k
		var b := _bak(q[1])
		if dik:   # yüzün önünde dik duran odak
			b = b * Basis(Vector3.RIGHT, PI * 0.5)
		b = b * Basis(UP, (PI if i == 1 else 0.0) + 0.5 * (1.0 - k))
		var R: float = r * float(q[2])
		return [Transform3D(b.scaled(Vector3.ONE * R), (q[0] as Vector3) + b.x * R * 0.75 * (1.0 - k)), 0.4 + 0.6 * k, smoothstep(0.0, 0.08, el) * (1.0 - smoothstep(sure - 0.25, sure, el))])


static func _sure(c: Node3D, t: Node3D) -> float:
	return clampf((Jutsu._hand(c) + UP * 0.2).distance_to(t.global_position) / 30.0, 0.15, 0.7)


static func _bakis(x: Node3D, yan: float) -> void:   # tek net işaret: baş ve göz yön değiştirir
	LazyFx.g("IntonV2").bas_cevir(x, yan)


# ------------------------------------------------------------------ 337 Shintenshin
static func shintenshin(pj, c: Node3D, t: Node3D) -> void:
	if t == null or not t is Enemy or t is Boss:
		Hud.msg("Shintenshin: sıradan bir düşmanı hedefle (boss'lar dirençli)", Color(0.8, 0.7, 1))
		return
	if c.has_method("face_to"):
		c.face_to(t.global_position)
	var ds := _sure(c, t)
	J.poz(pj, c, 0.80, 0.30, [J.K(0.0, 0.20, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT), J.K(0.12, 0.24, 0.0, 1.7, PEN_R, PEN_L, LG.STEPIN), J.K(0.32, 0.24, 0.0, 2.3, PEN_R, PEN_L, LG.STEPIN),
		J.K(0.46, 0.55, -10.3, 19.5, DUS_R, PEN_L, LG.STEPIN), J.K(0.62, 0.95, -5.7, 29.8, DUS_R, DUS_L, LG.LOW), J.K(0.80, 1.05, 0.0, 31.5, DUS_R, DUS_L, LG.LOW)])
	_nefes(t.global_position)
	var er: Callable = J.kon(pj, c, "RightHand", 0.8)
	var el: Callable = J.kon(pj, c, "LeftHand", 0.8)
	var kc := [c]
	odak(pj, func() -> Array:   # parmakların arasındaki açıklık hedefin yüzünü çerçeveler
		var a: Vector3 = (er.call() as Transform3D).origin
		var b: Vector3 = (el.call() as Transform3D).origin
		var x = VFX.canli(kc)
		var f: Vector3 = x.face_dir() if x != null else Vector3.FORWARD
		return [(a + b) * 0.5 + f * 0.09 + UP * 0.03, f, 1.0], 0.075, 0.42, 0.22)
	odak(pj, _bas(pj, t, 0.8), 0.17, 0.30 + ds, 0.26)
	aktar(pj, _bas(pj, c, 1.6), 0.26, t, ds, func(x):
		_bakis(x, 1.0)
		if x.get("model"):
			x.model.play("hit_head", 0.05, 1.0, true))
	# ruh bedenden çıktı: Yamanaka'nın bedeni yerde savunmasız (hareket edemez); bedene darbe gelirse ruh geri çekilir
	pj.after(0.66, func():
		var x = VFX.canli(kc)
		if x != null and x.get("model") and x.has_meta("shintenshin_t") == (x is Player):
			x.model.play("sit", 0.2))
	var dur := 12.0
	if c is Player:
		c.input_locked = dur
		c.set_meta("shintenshin_t", t)
		t.set_meta("possessed_by", c)
	Jutsu.possess(t, c, dur)   # taraf kaydı ortak: yapan ölse de süre bitince asıl tarafına döner
	t.state = "chase"
	Combat.popup_text(t.global_position + UP * 2.6, "Zihin ele geçirildi!", Color(0.8, 0.65, 1))


# ------------------------------------------------------------------ 338 Shinranshin
static func _kargasa(pj, x: Node3D, yon := 1.0) -> void:   # omuz öne giderken baş geride kalır, dirsek birden yön değiştirir
	var a := yon
	var ACI := {"RightUpperArm": Vector3(-0.85, 0.05, 0.50), "RightLowerArm": Vector3(-0.10, 0.90, 0.40)}
	var TERS := {"RightUpperArm": Vector3(-0.60, -0.45, -0.65), "RightLowerArm": Vector3(-0.95, -0.25, -0.10)}
	var SOL := {"LeftUpperArm": Vector3(0.70, -0.60, -0.35), "LeftLowerArm": Vector3(0.45, 0.10, 0.88)}
	var SOLT := {"LeftUpperArm": Vector3(0.85, 0.20, 0.45), "LeftLowerArm": Vector3(0.20, -0.95, 0.20)}
	J.poz(pj, x, 1.25, 0.16, [J.K(0.0, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT), J.K(0.16, 0.32, rad_to_deg(0.95 * a), 11.5, ACI, SOL, LG.SHIFT), J.K(0.34, 0.34, rad_to_deg(1.02 * a), 12.6, ACI, SOL, LG.SHIFT), J.K(0.39, 0.40, rad_to_deg(0.70 * a), 2.9, TERS, SOLT, LG.SHIFT),
		J.K(0.62, 0.36, rad_to_deg(-0.75 * a), 10.3, TERS, SOLT, LG.PIVOT), J.K(0.67, 0.42, rad_to_deg(-0.90 * a), 5.7, ACI, SOL, LG.PIVOT), J.K(0.95, 0.30, rad_to_deg(-0.30 * a), 2.9, ACI, SOLT, LG.SHIFT), J.K(1.25, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	_bakis(x, -1.2 * a)
	var kx := [x]
	pj.after(0.40, func():
		var y = VFX.canli(kx)
		if y != null:
			_bakis(y, 1.3 * a))


static func shinranshin_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	if tt == null or not tt is Enemy:
		Hud.msg("Shinranshin: bir düşmanı hedefle", Color(0.8, 0.7, 1))
		return
	J.poz(pj, c, 0.75, 0.28, [J.K(0.0, 0.2, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.28, 0.0, 2.9, PEN_R, PEN_L, LG.FIGHT), J.K(0.30, 0.30, 0.0, 4.6, PEN_R, PEN_L, LG.FIGHT),
		J.K(0.42, 0.34, 20.1, 2.9, {"RightUpperArm": Vector3(-0.55, 0.05, 0.83), "RightLowerArm": Vector3(-0.30, 0.10, 0.95)}, J.G_L, LG.SHIFT), J.K(0.75, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var ds := _sure(c, tt)
	_nefes(tt.global_position)
	aktar(pj, _bas(pj, c, 1.4), 0.06, tt, ds, func(x):
		_kargasa(pj, x)
		_titre(pj, x, 1.1))
	var sid := Combat.sway(tt, "kargasa", 6.5)   # herkese düşman
	Combat.popup_text(tt.global_position + UP * 2.6, "Zihni karıştı!", Color(0.85, 0.6, 1))
	var kt := [tt]
	pj.every(6.0, 0.5, func(_i, _k):
		var x = VFX.canli(kt)
		if x != null and pj.live(x) and (x.target == null or not is_instance_valid(x.target)):
			var best = null
			for e in pj.enemies_near(x, x.global_position, 20.0):
				if e != x:
					best = e
			x.target = best, func():
		var x = VFX.canli(kt)
		if x != null:
			Combat.unsway(x, sid))


## Karışan zihin: başın çevresinde birbirine oturamayan iki profil
static func _titre(pj, x: Node3D, sure: float) -> void:
	var b := _bas(pj, x, sure + 0.1)
	cizgiler(pj, _profil(), 3, sure, func(i: int, el: float) -> Array:
		var q: Array = b.call()
		var f := floorf(el * 7.0)   # kesik kesik yer değiştirir
		var a := sin(f * 12.9 + i * 4.1) * 1.1 + (i - 1) * 0.8
		return [Transform3D(_bak(q[1]).rotated(UP, a).scaled(Vector3.ONE * 1.18 * float(q[2])), (q[0] as Vector3) + Vector3(sin(f * 7.7 + i), 0.0, cos(f * 5.3 + i)) * 0.05), 0.4, 0.6 * (1.0 - smoothstep(sure * 0.6, sure, el))])


# ------------------------------------------------------------------ 339 Shindenshin
static func shindenshin_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	J.poz(pj, c, 0.95, 0.22, [J.K(0.0, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT), J.K(0.18, 0.20, 6.9, 3.4, SAKAK_R, DUS_L, LG.FIGHT), J.K(0.70, 0.20, 6.9, 4.6, SAKAK_R, DUS_L, LG.FIGHT), J.K(0.95, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	odak(pj, _bas(pj, c, 1.0), 0.20, 0.75, 0.30, false, false)
	var n := 0
	for e in pj.enemies_near(c, c.global_position, 60.0):
		pj.st(e, "marked", 15.0)
		# uzak uçta aynı yay ters yönde açılır; ardından başın üstünde küçük açık yay çifti kalır
		if n < 12:
			var ke := [e]
			pj.after(0.30 + minf(0.5, c.global_position.distance_to(e.global_position) / 60.0), func():
				var x = VFX.canli(ke)
				if x != null:
					odak(pj, _bas(pj, x, 0.9), 0.20, 0.75, 0.34, true, false))
		var ky := _bas(pj, e, 15.0)
		cizgiler(pj, _yay(), 2, 15.0, func(i: int, el: float) -> Array:
			var q: Array = ky.call()
			var b := Basis(UP, el * 1.1) * Basis(Vector3.RIGHT, PI * 0.5) * Basis(UP, PI * i)
			var g := smoothstep(0.7, 1.1, el) * (1.0 - smoothstep(14.5, 15.0, el))
			return [Transform3D(b.scaled(Vector3(0.15, 0.15, 0.15) * float(q[2]) * maxf(0.01, g)), (q[0] as Vector3) + UP * (0.42 + 0.03 * sin(el * 2.2)) * float(q[2]) + b.x * 0.05), 0.75, g])
		n += 1
	Hud.msg("Zihin ağı: düşmanların yerini görüyorsun", Color(0.85, 0.7, 1.0))
	_nefes(c.global_position)


# ------------------------------------------------------------------ 340 Shinten Kugutsu Juin
const BEBEK_SH := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled;
uniform sampler2D atlas : filter_linear_mipmap, repeat_disable;
uniform vec3 c0 : source_color;
uniform vec3 c1 : source_color;
uniform vec3 c2 : source_color;
instance uniform float isi = 0.0;
varying vec3 vp;
void vertex() { vp = VERTEX; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec3 c = COLOR.rgb;
	float kg = ke_ad(0.5, COLOR.a);
	vec2 u = vec2(0.5 - vp.x / 0.060, (0.336 - vp.y) / 0.110);
	float ink = 0.0;
	if (kg > 0.5) {   // kâğıtta tek büyük mühür harfi ve kenar çizgisi
		vec2 q = clamp(vec2(u.x, u.y * 1.7 - 0.30), 0.02, 0.98);
		ink = smoothstep(0.3, 0.6, textureLod(atlas, (q + vec2(3.0, 3.0)) * 0.25, 1.0).r) * ke_ad(0.18, u.y) * ke_ad(u.y, 0.76);
		ink = max(ink, hd_sm(0.05, 0.02, abs(min(u.x, 1.0 - u.x) - 0.09)));
		c = mix(c, c0 * 0.35, ink);
	}
	ALBEDO = c * 0.9;
	EMISSION = c * vec3(0.34, 0.24, 0.15) + kg * isi * mix(c1 * 0.30, c2 * 1.25, ink);
	ROUGHNESS = 1.0;
}
"""


static func bebek(pal := PAL) -> Array:   # [kök, sağ kol, sol kol, parçalar]
	var kok := Node3D.new()
	var n: Node = (load("res://assets/fx_bl/uzumaki/bebek.glb") as PackedScene).instantiate()
	var mt = I.cached("yam_bebek", func():
		var m = Y._mal(BEBEK_SH, "yam_bebek", pal)
		m.set_shader_parameter("atlas", load("res://assets/fx_bl/uzumaki/harf.png"))
		return m)
	var P := []
	var K := {}
	for ad in ["govde", "kolR", "kolL"]:
		var g: MeshInstance3D = n.find_child(ad, true, false)
		var y = I.mi(g.mesh, mt)
		kok.add_child(y)
		if ad != "govde":
			y.position = Vector3(0.046 if ad == "kolR" else -0.046, 0.200, 0)
		P.append(y)
		K[ad] = y
	n.free()
	return [kok, K["kolR"], K["kolL"], P]


static func shinten_kugutsu_juin_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	if tt == null or not tt is Enemy or tt is Boss:
		Hud.msg("Bu teknik sıradan bir düşmanı hedef almalı", Color(0.8, 0.7, 1))
		return
	if c.has_method("face_to"):
		c.face_to(tt.global_position)
	var ds := _sure(c, tt)
	var TUT := {"LeftUpperArm": Vector3(0.18, -0.10, 0.98), "LeftLowerArm": Vector3(-0.22, 0.42, 0.88)}
	var OYN := {"RightUpperArm": Vector3(-0.35, -0.25, 0.90), "RightLowerArm": Vector3(0.52, 0.40, 0.75)}   # sağ parmaklar kuklanın bileğini kaldırır
	var OYN2 := {"RightUpperArm": Vector3(-0.42, 0.05, 0.90), "RightLowerArm": Vector3(0.30, 0.72, 0.62)}
	J.poz(pj, c, 1.75, 0.45, [J.K(0.0, 0.2, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT), J.K(0.20, 0.28, 8.6, 2.3, OYN, TUT, LG.SHIFT), J.K(0.62, 0.28, 8.6, 3.4, OYN, TUT, LG.SHIFT), J.K(0.90, 0.30, 12.6, 1.1, OYN2, TUT, LG.SHIFT),
		J.K(1.45, 0.30, 12.6, 1.1, OYN2, TUT, LG.SHIFT), J.K(1.75, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var B := bebek()
	var kok: Node3D = B[0]
	var kc := [c]
	var bs: float = pj.body_scale(c)
	I.koy(pj, kok, c.global_position)
	var elk: Callable = J.kon(pj, c, "LeftHand", 1.9)
	var kb := [kok]
	var ur := J.kon(pj, tt, "RightUpperArm", 2.2)
	pj.every(1.80, 1.0 / 60.0, func(i, _k):
		var x = VFX.canli(kb)
		var cc = VFX.canli(kc)
		if x == null or cc == null:
			return
		var el: float = i / 60.0
		var f: Vector3 = cc.face_dir()
		var s := smoothstep(0.0, 0.14, el) * (1.0 - smoothstep(1.60, 1.78, el)) * 1.15 * bs
		x.global_transform = Transform3D(_bak(-f).scaled(Vector3.ONE * maxf(0.01, s)), (elk.call() as Transform3D).origin + UP * 0.05 * bs + f * 0.03)
		var k := smoothstep(0.62, 0.92, el)   # bebeğin kolu kalkar; hedefin kolu aynı anda aynı açıya gelir
		(B[1] as Node3D).rotation = Vector3(0, 0, 1.35 * k)
		(B[2] as Node3D).rotation = Vector3(0, 0, -0.25 * k))
	pj.free_after(1.85, kok)
	for p in B[3]:
		I.git(p, "isi", 0.0, 1.0, 0.22, 0.20)
		I.git(p, "isi", 1.0, 0.45, 0.4, 0.62)
	_nefes(tt.global_position)
	Sfx.play("th_paper", c.global_position, 1.1, 0.6)
	aktar(pj, func() -> Array:
		var x = VFX.canli(kb)
		var cc = VFX.canli(kc)
		return [(x.global_position if x != null else (elk.call() as Transform3D).origin) + UP * 0.30 * bs, cc.face_dir() if cc != null else Vector3.FORWARD, 0.55 * bs], 0.30, tt, ds, func(x):
			var KR := {"RightUpperArm": Vector3(-0.72, 0.62, 0.30), "RightLowerArm": Vector3(-0.35, 0.92, 0.15)}
			var SL := {"LeftUpperArm": Vector3(0.45, -0.88, 0.10), "LeftLowerArm": Vector3(0.25, -0.95, 0.15)}
			var g := maxf(0.02, 0.62 - 0.30 - ds)
			J.poz(pj, x, g + 1.15, g, [J.K(0.0, 0.15, 0.0, 0.0, DUS_R, DUS_L, LG.FIGHT), J.K(g, 0.12, 0.0, 9.2, DUS_R, DUS_L, LG.FIGHT), J.K(g + 0.30, 0.12, 0.0, 0.0, KR, SL, LG.FIGHT), J.K(g + 0.85, 0.12, 0.0, 0.0, KR, SL, LG.FIGHT), J.K(g + 1.15, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
			_bakis(x, 0.9)
			_muska(pj, x, 6.0))
	tt.power = float(tt.power) * 1.4
	Combat.popup_text(tt.global_position + UP * 2.6, "Zihin kuklası!", Color(0.8, 0.5, 1))
	var kt := [tt]
	Combat.sway(tt, String(c.team), 15.0, func():
		var x = VFX.canli(kt)
		if x != null and pj.live(x):
			x.power = float(x.power) / 1.4
			pj.st(x, "stun", 3.0)
			pj.seal_points(x, 6.0, Color(0.75, 0.4, 1.0)))


## Hedefin göğsündeki lanet mühür kâğıdı (kuklanın yüzündekinin eşi)
static func _muska(pj, x: Node3D, sure: float) -> void:
	const SH := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled, cull_disabled;
uniform sampler2D atlas : filter_linear_mipmap, repeat_disable;
uniform vec3 c0 : source_color;
uniform vec3 c1 : source_color;
uniform vec3 c2 : source_color;
instance uniform float isi = 0.0;
void vertex() { VERTEX.z -= UV.y * UV.y * 0.05 - 0.02 * sin(UV.y * 6.0 + TIME * 3.0) * UV.y; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec2 q = clamp(vec2(UV.x, UV.y * 1.9 - 0.42), 0.02, 0.98);
	float ink = smoothstep(0.3, 0.6, textureLod(atlas, (q + vec2(3.0, 3.0)) * 0.25, 1.0).r) * ke_ad(0.22, UV.y) * ke_ad(UV.y, 0.76);
	ink = max(ink, hd_sm(0.05, 0.02, abs(min(UV.x, 1.0 - UV.x) - 0.10)));
	vec3 c = mix(vec3(0.88, 0.76, 0.54), c0 * 0.35, ink);
	ALBEDO = c * 0.9;
	EMISSION = c * 0.10 + isi * mix(c1 * 0.25, c2, ink);
	ROUGHNESS = 1.0;
}
"""
	var n = I.mi(I.cached("yam_muska", func():
		var p := PlaneMesh.new()
		p.size = Vector2(0.15, 0.30)
		p.subdivide_depth = 6
		p.orientation = PlaneMesh.FACE_Z
		return p), I.cached("yam_muska_m", func():
		var m = Y._mal(SH, "yam_muska", PAL)
		m.set_shader_parameter("atlas", load("res://assets/fx_bl/uzumaki/harf.png"))
		return m))
	I.koy(pj, n, x.global_position)
	var bs: float = pj.body_scale(x)
	var f: Vector3 = x.face_dir()
	var d: Callable = Z.deri(pj, x, "Chest", sure, f, Vector3(0, 0.0, 0.150) * bs)
	var kn := [n]
	pj.every(sure, 1.0 / 60.0, func(_i, _k):
		var y = VFX.canli(kn)
		if y != null:
			var q: Transform3D = d.call()
			y.global_transform = Transform3D(q.basis.scaled(Vector3.ONE * bs), q.origin))
	I.git(n, "isi", 1.0, 0.15, 0.9)
	pj.free_after(sure, n)


# ------------------------------------------------------------------ 341 Shinran Enbu
static func shinran_enbu_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.9)
	var d: Vector3 = pj.fwd(c, t)
	var got := []
	for e in pj.enemies_near(c, c.global_position + d * 8.0, 10.0):
		if e is Enemy and not (e is Boss) and got.size() < 6:
			got.append(e)
	if got.is_empty():
		if c == Game.player:
			Hud.msg("Shinran Enbu: önünde zihni karışacak kimse yok", Color(0.8, 0.7, 1))
		return
	J.poz(pj, c, 0.95, 0.30, [J.K(0.0, 0.2, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT), J.K(0.12, 0.28, 0.0, 2.9, PEN_R, PEN_L, LG.FIGHT), J.K(0.24, 0.32, 48.7, 2.9, {"RightUpperArm": Vector3(0.45, -0.05, 0.90), "RightLowerArm": Vector3(0.60, 0.10, 0.80)}, J.C_L, LG.SHIFT),
		J.K(0.62, 0.36, -54.4, 2.9, {"RightUpperArm": Vector3(-0.85, 0.05, 0.50), "RightLowerArm": Vector3(-0.90, 0.10, 0.42)}, J.C_L, LG.PIVOT), J.K(0.95, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("absorb", c.global_position, 1.4, 0.5)
	Sfx.play("genjutsu", c.global_position, 1.2)
	var sd := d.cross(UP)
	var sira := got.duplicate()   # soldan sağa yelpaze sırası
	var o: Vector3 = c.global_position
	sira.sort_custom(func(a, b): return atan2((a.global_position - o).dot(sd), (a.global_position - o).dot(d)) < atan2((b.global_position - o).dot(sd), (b.global_position - o).dot(d)))
	var bs := _bas(pj, c, 1.6)
	const VUR := 0.92   # herkesin elinin savrulduğu ortak an
	for i in sira.size():
		var x: Node3D = sira[i]
		var g := 0.18 + 0.07 * i
		aktar(pj, bs, g - 0.12, x, 0.24, Callable(), 2)
		var y := 1.0 if i % 2 == 0 else -1.0
		var kx := [x]
		pj.after(g + 0.12, func():
			var q = VFX.canli(kx)
			if q == null:
				return
			var e := maxf(0.10, VUR - g - 0.12)
			var AR := {"RightUpperArm": Vector3(-0.35, 0.25, 0.90), "RightLowerArm": Vector3(0.55, 0.35, 0.75)}
			var AL := {"LeftUpperArm": Vector3(0.35, 0.25, 0.90), "LeftLowerArm": Vector3(-0.55, 0.35, 0.75)}
			var SR := {"RightUpperArm": Vector3(-0.92, 0.10, -0.35), "RightLowerArm": Vector3(-0.90, 0.35, -0.10)}
			var SL := {"LeftUpperArm": Vector3(0.92, 0.10, -0.35), "LeftLowerArm": Vector3(0.90, 0.35, -0.10)}
			J.poz(pj, q, e + 0.62, e, [J.K(0.0, 0.15, 0.0, 2.9, J.G_R, J.G_L, LG.FIGHT), J.K(0.16, 0.30, rad_to_deg(1.15 * y), 6.9, AR, AL, LG.SHIFT), J.K(e - 0.05, 0.34, rad_to_deg(1.22 * y), 8.0, AR, AL, LG.SHIFT), J.K(e + 0.06, 0.40, rad_to_deg(-0.75 * y), -2.9, SR, SL, LG.PIVOT),
				J.K(e + 0.32, 0.36, rad_to_deg(-0.85 * y), -1.1, SR, SL, LG.PIVOT), J.K(e + 0.62, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
			_bakis(q, -y))
		pj.after(VUR, func():
			var q = VFX.canli(kx)
			if q != null:
				_titre(pj, q, 0.8))
	pj.after(VUR, func(): Sfx.play("whoosh", o + d * 6.0, 0.9, 0.8))
	var refs := []
	for e in got:
		refs.append([weakref(e), Combat.sway(e, "kargasa", 5.5)])
		Combat.popup_text(e.global_position + UP * 2.6, "Zihni karıştı!", Color(0.85, 0.6, 1))
	var kc := [c]
	pj.every(5.0, 0.5, func(_i, _k):
		for r in refs:
			var x = r[0].get_ref()
			if x != null and pj.live(x) and (x.target == null or not is_instance_valid(x.target)):
				var best = null
				var bd := 99.0
				for q in pj.enemies_near(x, x.global_position, 20.0):
					var dd: float = q.global_position.distance_to(x.global_position)
					if q != x and q != VFX.canli(kc) and dd < bd:   # birbirlerine saldırırlar, tekniği yapana değil
						bd = dd
						best = q
				x.target = best, func():
		for r in refs:
			var x = r[0].get_ref()
			if x != null and is_instance_valid(x):
				Combat.unsway(x, r[1]))


# ------------------------------------------------------------------ 342 Shindenshōsen
static func shindenshosen_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 4.0)
	Sfx.play("absorb", c.global_position, 0.9, 0.4)
	Sfx.play("heal", c.global_position, 1.0)
	const RITIM := 1.6   # bir soluk
	var nef := func(el: float) -> float: return 0.5 - 0.5 * cos(el / RITIM * TAU)
	var AR := {"RightUpperArm": Vector3(-0.30, -0.70, 0.62), "RightLowerArm": Vector3(0.18, 0.12, 0.97)}
	var AL := {"LeftUpperArm": Vector3(0.30, -0.70, 0.62), "LeftLowerArm": Vector3(-0.18, 0.12, 0.97)}
	var KR := {"RightUpperArm": Vector3(-0.36, -0.52, 0.74), "RightLowerArm": Vector3(0.20, 0.34, 0.92)}
	var KL := {"LeftUpperArm": Vector3(0.36, -0.52, 0.74), "LeftLowerArm": Vector3(-0.20, 0.34, 0.92)}
	var Kz := [J.K(0.0, 0.2, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)]
	var tk := 0.30
	while tk < 3.7:   # göğüs ve eller solukla iner kalkar
		var ic: float = nef.call(tk)
		Kz.append(J.K(tk, 0.62 - 0.10 * ic, 0.0, rad_to_deg(0.16 - 0.16 * ic), KR if ic > 0.5 else AR, KL if ic > 0.5 else AL, LG.LOW))
		tk += RITIM * 0.5
	Kz.append(J.K(4.0, 0.2, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT))
	J.poz(pj, c, 4.0, 0.3, Kz)
	var kc := [c]
	var er: Callable = J.kon(pj, c, "RightHand", 4.1)
	var elk: Callable = J.kon(pj, c, "LeftHand", 4.1)
	var yer := func() -> Vector3:
		var x = VFX.canli(kc)
		var f: Vector3 = x.face_dir() if x != null else Vector3.FORWARD
		return ((er.call() as Transform3D).origin + (elk.call() as Transform3D).origin) * 0.5 + f * 0.10 + UP * 0.07
	_soluk(pj, yer, 4.0, 0.20, nef, 1.0)
	var bag := {}
	pj.every(4.0, 0.1, func(i, _k):
		var x = VFX.canli(kc)
		if x == null or not pj.live(x):
			return
		if "velocity" in x:
			x.velocity = Vector3.ZERO
		if i % 5 == 4:
			var who := [x]
			for f in pj.get_tree().get_nodes_in_group("fighters"):
				if f != x and is_instance_valid(f) and not f.is_dead() and f.get("team") == x.get("team") and f.global_position.distance_to(x.global_position) < 30.0:
					who.append(f)
			for f in who:
				if f.hp < f.max_hp:
					pj.heal(f, f.max_hp * 0.035)
				if f != x and not bag.has(f.get_instance_id()):   # dostun göğsünde aynı soluk
					bag[f.get_instance_id()] = true
					var kal: float = 4.0 - i * 0.1
					if kal > 0.4:
						var bas0: float = i * 0.1
						var g: Callable = J.kon(pj, f, "UpperChest", kal + 0.1)
						var fy: Vector3 = f.face_dir() if f.has_method("face_dir") else Vector3.FORWARD
						_soluk(pj, func() -> Vector3: return (g.call() as Transform3D).origin + fy * 0.16, kal, 0.17, func(e): return nef.call(e + bas0), 0.85))


## Soluk ritminde yanan yumuşak yeşil ışık: alırken toplanır, verirken yapraksı ışık dilimleri açılıp yükselir
static func _soluk(pj, yer: Callable, sure: float, r: float, nef: Callable, a: float) -> void:
	var n = I.nokta(pj, yer.call(), r, SIFA, 0.01, sure, 0.01, {"sis": 0.35})
	var li := OmniLight3D.new()
	li.light_color = SIFA[1]
	li.omni_range = 3.2
	li.light_energy = 0.0
	li.shadow_enabled = false
	n.add_child(li)
	var kn := [n]
	pj.every(sure, 1.0 / 60.0, func(i, _k):
		var x = VFX.canli(kn)
		if x == null:
			return
		var e: float = i / 60.0
		var z: float = nef.call(e)
		var kp := smoothstep(0.0, 0.3, e) * (1.0 - smoothstep(sure - 0.35, sure, e))
		x.global_position = yer.call()
		x.scale = Vector3.ONE * r * (0.80 + 0.45 * z)
		x.set_instance_shader_parameter("fade", kp * a * (0.35 + 0.65 * z))
		li.light_energy = 0.8 * kp * z * a)
	const M := 14
	cizgiler(pj, _yaprak(), M, sure, func(i: int, el: float) -> Array:
		var z: float = nef.call(el)
		var dz: float = nef.call(el + 0.05) - z
		var ph := i * TAU / M * 2.0 + floorf(el / 1.6) * 0.7
		var kat := 0.75 + 0.5 * fmod(i * 0.618, 1.0)
		var u := 1.0 - z   # verirken uzaklaşır
		var o := Vector3(cos(ph), 0.25 + 0.5 * fmod(i * 0.37, 1.0), sin(ph)).normalized()
		var p: Vector3 = (yer.call() as Vector3) + o * r * (0.5 + 3.4 * u * kat) + UP * 0.35 * u * u
		var al := sin(clampf(u, 0.0, 1.0) * PI) * (0.9 if dz < 0.0 else 0.45) * a * smoothstep(0.0, 0.3, el) * (1.0 - smoothstep(sure - 0.4, sure, el))
		return [Transform3D(Basis(Quaternion(UP, (o + UP * 0.6).normalized())).scaled(Vector3.ONE * r * 0.75 * kat), p), 0.6, al], SIFA)


static func _yaprak() -> Mesh:
	return I.cached("yam_yaprak", func(): return I.boru([Vector3(0, -0.5, 0), Vector3(0.10, -0.15, 0), Vector3(0.10, 0.2, 0), Vector3(0, 0.5, 0)], [0.01, 0.11, 0.09, 0.01], 8, 0.5))


# ------------------------------------------------------------------ 343 Chakura Kami Torappu
const SAC_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color;
uniform vec3 c1 : source_color;
uniform vec3 c2 : source_color;
instance uniform vec3 renk = vec3(0.8, 0.7, 0.4);
instance uniform float ac = 0.0;
instance uniform float fade = 1.0;
instance uniform float telno = -1.0;
instance uniform float isik = 2.0;
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float s = UV.x;
	float k = abs(UV.y * 2.0 - 1.0);
	vec3 c = mix(renk * 0.45, renk, smoothstep(0.85, 0.1, k)) * (0.75 + 0.35 * COLOR.g);
	float ak = pow(0.5 + 0.5 * sin(s * 26.0 - TIME * 5.0 + COLOR.g * 20.0), 6.0) * 0.45;   // tellerde yürüyen ince chakra
	float ben = ke_ad(abs(COLOR.r * 64.0 - telno), 1.1);
	float yu = ben * (smoothstep(0.14, 0.0, abs(s - isik)) + 0.45 * hd_sm(-0.02, 0.05, s - isik) * ke_ad(isik, 1.0));   // basılan telden köke giden ışık
	c = mix(c, c1, ak);
	c = mix(c, c2 * 1.15, clamp(yu, 0.0, 1.0));
	ALBEDO = c;
	ALPHA = smoothstep(1.0, 0.55, k) * smoothstep(ac, ac - 0.04, s) * fade * hd_sm(1.0, 0.90, s);
}
"""


static func _sac_yatagi(from: Vector3, goal: Vector3, d: Vector3, n: int) -> Array:   # [mesh, uç noktaları]
	var sd := d.cross(UP).normalized()
	var L := from.distance_to(goal)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var uc := []
	const M := 22
	var q := 0
	for i in n:
		var w := (i / float(n - 1)) * 2.0 - 1.0
		var ry := randf()
		var ucp := goal + sd * w * 1.6 + d * (1.35 * sqrt(maxf(0.0, 1.0 - w * w)) * randf_range(0.7, 1.05))
		var P := []
		for j in M:
			var u := j / float(M - 1)
			var ac := smoothstep(0.30, 1.0, u)   # önce sıkı demet, sonra yelpaze
			var p := from.lerp(goal, u) + (ucp - goal) * pow(ac, 1.35) + sd * (w * 0.10 * sin(u * 9.0 + ry * 6.0) * (1.0 - ac) + 0.05 * sin(u * 14.0 + ry * 30.0) * ac)
			p.y = Game.jutsu_floor_at(p).y + 0.05 + 0.02 * ry
			P.append(p)
		uc.append(P)
		var en := (0.030 + 0.022 * ry) * (1.0 if L < 9.0 else 1.25)
		for j in M:
			var u := j / float(M - 1)
			var t: Vector3 = (P[mini(j + 1, M - 1)] - P[maxi(j - 1, 0)])
			var x := t.cross(UP).normalized() * en * 0.5 * (1.0 - 0.7 * u)
			for s in [-1.0, 1.0]:
				st.set_color(Color(i / 64.0, ry, 0))
				st.set_uv(Vector2(u, 0.5 + 0.5 * s))
				st.set_normal(UP)
				st.add_vertex((P[j] as Vector3) - from + x * s)
			if j > 0:
				for z in [q - 2, q - 1, q, q, q - 1, q + 1]:
					st.add_index(z)
			q += 2
	return [st.commit(), uc]


static func chakura_kami_torappu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 14.0)
	var d: Vector3 = pj._face(c, tt)
	var sac: Color = c.model.look.get("hair", Color(0.95, 0.86, 0.5)) if c.get("model") else Color(0.95, 0.86, 0.5)
	var goal: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(c.global_position + d * 8.0)
	var from: Vector3 = pj.gp(c.global_position + d * 0.5)
	J.poz(pj, c, 0.85, 0.20, [J.K(0.0, 0.3, 11.5, 2.9, SAKAK_R, J.G_L, LG.SHIFT), J.K(0.14, 0.55, 0.0, 14.3, {"RightUpperArm": Vector3(-0.30, -0.30, 0.90), "RightLowerArm": Vector3(0.05, -0.45, 0.89)}, J.G_L, LG.LOW),
		J.K(0.24, 0.95, -11.5, 27.5, {"RightUpperArm": Vector3(-0.38, -0.72, 0.58), "RightLowerArm": Vector3(0.05, -0.95, 0.30)}, J.C_L, LG.LOW), J.K(0.60, 0.90, -11.5, 25.2, {"RightUpperArm": Vector3(-0.38, -0.72, 0.58), "RightLowerArm": Vector3(0.05, -0.95, 0.30)}, J.C_L, LG.LOW),
		J.K(0.85, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("throw_kunai", c.global_position, 1.4, 0.5)
	Sfx.play("absorb", c.global_position, 1.5, 0.4)
	var N := 34
	var y := _sac_yatagi(from, goal, d, N)
	var renk := sac.lightened(0.10).srgb_to_linear()
	var n = I.mi(y[0], I.cached("yam_sac", func(): return Y._mal(SAC_SH, "yam_sac", PAL)))
	I.koy(pj, n, from)
	n.set_instance_shader_parameter("renk", Vector3(renk.r, renk.g, renk.b))
	I.git(n, "ac", 0.0, 1.05, 0.34, 0.14)
	I.git(n, "fade", 1.0, 0.0, 0.5, 3.7)
	I.sil(n, 4.25)
	var kn := [n]
	var kc := [c]
	var sardi := {}   # durum almayan hedef (kukla, köpek) her adımda yeniden sarılmasın: kişi başına 3,5 sn'de bir
	pj.every(4.0, 0.15, func(_i, _k):
		var x = VFX.canli(kc)
		if x == null or not pj.live(x):
			return
		for e in pj.enemies_near(x, goal, 1.6):
			if not e.has_status("bind") and Game.now() >= float(sardi.get(e.get_instance_id(), 0.0)):
				sardi[e.get_instance_id()] = Game.now() + 3.5
				pj.st(e, "bind", 3.5)
				pj.st(e, "marked", 3.5)   # kıpırdayamayan kolay hedef
				var iy := 0
				var bd := 99.0
				for i in N:   # basılan tel
					for p in y[1][i]:
						var u: float = (p as Vector3).distance_to(e.global_position)
						if u < bd:
							bd = u
							iy = i
				var s = VFX.canli(kn)
				if s != null:
					s.set_instance_shader_parameter("telno", float(iy))
					I.git(s, "isik", 0.85, -0.2, 0.45)
				_sac_sar(pj, e, sac, 3.5)
				Combat.popup_text(e.global_position + UP * 2.4, "Saç tuzağı!", Color(0.95, 0.9, 0.6)))


static func _sac_sar(pj, e: Node3D, sac: Color, sure: float) -> void:   # teller bacaktan bele tırmanıp düğümlenir
	var ke := [e]
	var son := [e.global_position]
	var bs: float = pj.body_scale(e)
	var pal := [sac.darkened(0.45), sac, sac.lightened(0.35)]
	for k in 5:
		var isl := k == 4
		I.serit(pj, sure, (0.030 if not isl else 0.022) * bs, PAL if isl else pal, func(u: float) -> Array:
			var x = VFX.canli(ke)
			if x != null:
				son[0] = x.global_position
			var el := u * sure
			var g := smoothstep(0.0, 0.32, el - k * 0.03) * (1.0 - smoothstep(sure - 0.35, sure, el))
			if g < 0.03:
				return []
			var sk := 1.0 - 0.18 * smoothstep(0.25, 0.4, el)
			var o := []
			for j in 30:
				var s := j / 29.0 * g
				var a := k * TAU / 5.0 + s * TAU * (1.7 if k % 2 == 0 else -1.4)
				var r := lerpf(0.46, 0.21, smoothstep(0.0, 0.35, s)) * bs * sk
				o.append((son[0] as Vector3) + Vector3(cos(a) * r, 0.05 + s * 0.98 * bs, sin(a) * r))
			return o, {"incel": 0.4})


# ------------------------------------------------------------------ 344 Shinten Bunshin
static func shinten_bunshin_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	J.poz(pj, c, 1.0, 0.30, [J.K(0.0, 0.2, 0.0, 0.0, J.V_R, J.V_L, LG.FIGHT), J.K(0.14, 0.24, 0.0, 2.3, PEN_R, PEN_L, LG.STEPIN), J.K(0.70, 0.26, 0.0, 2.9, PEN_R, PEN_L, LG.STEPIN), J.K(1.0, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var tt = pj.tg(c, t, 20.0)
	if tt == null or not tt is Enemy:
		return
	var d: Vector3 = pj._face(c, tt)
	var others: Array = pj.enemies_near(c, tt.global_position, 25.0).filter(func(e): return e != tt)
	var ds := _sure(c, tt)
	_nefes(tt.global_position)
	var kc := [c]
	aktar(pj, _bas(pj, c, 1.6), 0.24, tt, ds, func(x): _bakis(x, 1.0))
	pj.after(0.20, func():   # iki klon aynı duruşta; her birinin alnından ayrı profil çıkar
		var x = VFX.canli(kc)
		if x == null:
			return
		var ana = I.kopya(pj, x, PAL, {"govde": 0.0, "kenar": 0.0})
		var sd := d.cross(UP)
		var bs: float = pj.body_scale(x)
		for i in 2:
			var s := -1.0 if i == 0 else 1.0
			var p: Vector3 = pj.gp(x.global_position + sd * s * 1.25 - d * 0.45)
			var k = I.cogalt(pj, ana, p, PAL, {"govde": 0.0, "kenar": 0.0})
			for q in [["govde", 0.26], ["kenar", 1.0]]:
				I.kop_git(k, q[0], 0.0, q[1], 0.12)
			pj.after(0.75 + ds, func():
				var y = VFX.canli([k])
				if y != null:
					I.kop_git(y, "govde", 0.26, 0.0, 0.25)
					I.kop_git(y, "kenar", 0.9, 0.0, 0.25))
			pj.free_after(1.05 + ds, k)
			var hed: Node3D = others[i] if i < others.size() and is_instance_valid(others[i]) else (tt if is_instance_valid(tt) else null)
			if hed != null:
				var y0 := p + UP * I.boy(x) * 0.93
				aktar(pj, func() -> Array: return [y0, d, bs], 0.12 + 0.08 * i, hed, _sure(x, hed), func(z): _bakis(z, 0.8 * s), 2)
		ana.queue_free())
	if others.is_empty():
		pj.st(tt, "stun", 2.5)
		return
	var kt := [tt]
	Combat.sway(tt, String(c.team), 1.2, func():
		var x = VFX.canli(kt)
		if x != null:
			pj.st(x, "stun", 1.5))
	var jl: Array = tt.arch.get("jutsu", []) if tt.get("arch") else []
	if jl.is_empty():
		pj.hit(tt, others[0].global_position + UP, 1.5, pj.inf(c, "shinten_bunshin_no_jutsu", 1.4, {"knock": 8.0, "kind": "heavy"}))
	else:
		Jutsu.execute(tt, jl.pick_random(), others[0])
	Combat.popup_text(tt.global_position + UP * 2.6, "Kendi dostuna saldırdı!", Color(0.8, 0.6, 1))


# ------------------------------------------------------------------ 345 Shindenshin no Jin
static func shindenshin_no_jin(pj, c: Node3D, _t: Node3D) -> void:
	J.poz(pj, c, 1.15, 0.22, [J.K(0.0, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT), J.K(0.18, 0.18, 8.6, 2.3, SAKAK_R, DUS_L, LG.FIGHT), J.K(0.90, 0.18, 8.6, 1.1, SAKAK_R, DUS_L, LG.FIGHT), J.K(1.15, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var allies := []
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if f != c and f.get("team") == c.team and f.global_position.distance_to(c.global_position) < 40.0:
			allies.append(f)
	for a in allies:
		if a.get("dmg") != null:
			a.dmg = float(a.dmg) * 1.5
	if c is Player:
		Buffs.add("shindenshin_no_jin", 20.0, {"jutsu": 1.2, "melee": 1.2})
	Hud.msg("Zihin ağı: %d müttefik bağlandı" % allies.size(), Color(0.85, 0.7, 1.0))
	_nefes(c.global_position)
	const S := 3.4
	var U := [_bas(pj, c, S + 0.1)]
	for i in mini(8, allies.size()):
		U.append(_bas(pj, allies[i], S + 0.1))
	var sak := func(q: Array, y: float) -> Vector3:   # şakak
		return (q[0] as Vector3) + ((q[1] as Vector3).cross(UP) * y * 0.092 + UP * 0.01) * float(q[2])
	# konuşanda tek düğüm
	var dg = I.nokta(pj, sak.call(U[0].call(), 1.0), 0.13, PAL, 0.10, S - 0.5, 0.35, {"yildiz": 0.5})
	var kd := [dg]
	pj.every(S, 1.0 / 60.0, func(_i, _k):
		var x = VFX.canli(kd)
		if x != null:
			x.global_position = sak.call(U[0].call(), 1.0))
	for i in range(1, U.size()):   # konuşandan herkese; komşular arasında ikinci ince yay
		for tur in (2 if i < U.size() - 1 else 1):
			var A: Callable = U[0] if tur == 0 else U[i]
			var B: Callable = U[i] if tur == 0 else U[i + 1]
			I.serit(pj, S, 0.045 if tur == 0 else 0.026, PAL, func(u: float) -> Array:
				var el := u * S - 0.12 - i * 0.07 - tur * 0.25
				if el <= 0.01:
					return []
				var qa: Array = A.call()
				var qb: Array = B.call()
				var a: Vector3 = sak.call(qa, 1.0)
				var b: Vector3 = sak.call(qb, -1.0)
				var L := a.distance_to(b)
				var m := smoothstep(0.0, 0.28, el)
				var o := []
				for j in 28:
					var s := j / 27.0 * m
					o.append(a.lerp(b, s) + UP * sin(s * PI) * (0.22 + 0.10 * L))
				return o, {"incel": 0.5, "sa": func(u: float, s: float): return (1.0 - smoothstep(0.80, 1.0, u)) * (0.55 + 0.45 * smoothstep(0.14, 0.0, absf(fposmod(u * S * 0.9, 1.4) - s)))})
	if allies.is_empty():
		odak(pj, U[0], 0.20, 0.9, 0.3, false, false)
