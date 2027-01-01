class_name UzumakiV2
## Uzumaki klanı (klan 327-336): delikli altın zincirler ve koyu fırça mühürleri. Merkezden dışa işleyen formül kilitlenince son çizgi
## ilkine değer. Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const Z = preload("res://scripts/combat/fx/lib/zincir_lib.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const PAL := Z.PAL
const MUR := Z.MUREKKEP
const KANLI := [Color("3A070A"), Color("8E1216"), Color("E8543A")]
const ALEV := [Color("7A2C10"), Color("F07A1E"), Color("FFE9A8")]
const YERE_R := {"RightUpperArm": Vector3(-0.38, -0.72, 0.58), "RightLowerArm": Vector3(0.05, -0.95, 0.30)}
const YERE_L := {"LeftUpperArm": Vector3(0.38, -0.72, 0.58), "LeftLowerArm": Vector3(-0.05, -0.95, 0.30)}
const ACIK_R := {"RightUpperArm": Vector3(-0.72, -0.10, 0.60), "RightLowerArm": Vector3(-0.35, 0.35, 0.85)}
const ACIK_L := {"LeftUpperArm": Vector3(0.72, -0.10, 0.60), "LeftLowerArm": Vector3(0.35, 0.35, 0.85)}


static func _yer(k: Array, son: Array) -> Callable:   # kişi silinirse son yeri
	return func() -> Vector3:
		var x = VFX.canli(k)
		if x != null:
			son[0] = x.global_position
		return son[0]


static func _ses(p: Vector3, g := 1.0) -> void:
	Sfx.play("chain", p, 0.85, 0.8 * g)
	Sfx.play("clink", p, 0.55, 0.5 * g)


static func _sar(T: Vector3, a0: float, tur: float, r0: float, r1: float, y0: float, y1: float, n: int) -> Array:
	var o := []
	for i in n:
		var u := i / float(n - 1)
		var a := a0 + tur * TAU * u
		o.append(T + Vector3(cos(a), 0, sin(a)) * lerpf(r0, r1, u) + UP * lerpf(y0, y1, u))
	return o


# ------------------------------------------------------------------ 327 Kongō Fūsa
static func chakra_chains(pj, c: Node3D, t: Node3D) -> void:
	var m = Jutsu._mult(c)
	if t == null or c.global_position.distance_to(t.global_position) > 28.0:
		Hud.msg("Chakra zincirleri: hedef çok uzak", Color(1, 0.85, 0.4))
		return
	var fd: Vector3 = c.face_dir() if c.has_method("face_dir") else Vector3.FORWARD
	J.poz(pj, c, 0.85, 0.30, [J.K(0.0, 0.30, 0.0, 14.3, J.G_R, J.G_L, LG.FIGHT), J.K(0.12, 0.55, 0.0, 24.1, J.C_R, J.C_L, LG.LOW),
		J.K(0.30, 0.35, 0.0, -10.3, ACIK_R, ACIK_L, LG.LOW), J.K(0.44, 0.48, 0.0, 5.7, J.C_R, J.C_L, LG.SHIFT), J.K(0.85, 0.2, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var bs: float = pj.body_scale(t)
	var sirt: Callable = J.kon(pj, c, "UpperChest", 5.1)
	var kc := [c]
	var kt := [t]
	var yt := _yer(kt, [t.global_position])
	var side := fd.cross(UP).normalized()
	const SURE := 5.0
	var ger := func(e): return smoothstep(0.42, 0.56, e)
	# sırttan üç ayrı çıkış, yerden iki
	for k in 5:
		var s: float = [1.0, -1.0, 0.0, 1.0, -1.0][k]
		var h: float = [1.30, 0.95, 1.55, 0.45, 0.72][k] * bs
		var yon := 1.0 if s >= 0.0 else -1.0
		var ry := 0.40 * bs
		var yerden := k >= 3
		var kok0: Vector3 = pj.gp(t.global_position + side * s * 2.6 - fd * 1.5) if yerden else Vector3.ZERO
		var gec := 0.03 * k
		if yerden:
			J.catlak(pj, kok0, 0.9, 4.4, 1.0)
			Y._tas(pj, kok0 + UP * 0.1, 6, 4.5, 0.12)
			Y._toz(pj, kok0 + UP * 0.2, 0.7, 0.6, UP * 0.5, Y.YER, 0.6)
		Z.zincir(pj, SURE, func(e: float) -> Array:
			var T: Vector3 = yt.call()
			var x = VFX.canli(kc)
			var f := fd
			if x != null and x.has_method("face_dir"):
				f = x.face_dir()
			var g: float = ger.call(e)
			var a0 := atan2(side.z, side.x) + (0.0 if s >= 0.0 else PI)   # hedefin yanı
			var giris: Vector3 = T + Vector3(cos(a0), 0, sin(a0)) * ry + UP * h
			var A: Vector3
			var P: Array
			if yerden:
				A = kok0
				P = Z.bez3(A - UP * 0.3, A + UP * (1.9 - 1.2 * g), giris + UP * (0.9 - 0.8 * g) + side * s * 0.7, giris, 14)
			else:
				var sr := f.cross(UP).normalized()
				A = (sirt.call() as Transform3D).origin - f * 0.12 + sr * s * 0.13 + UP * (0.03 if s != 0.0 else 0.12)
				var ark := A - f * lerpf(1.3, 0.45, g) + sr * s * lerpf(1.7, 0.5, g) + UP * lerpf(1.2 + 0.5 * absf(1.0 - absf(s)) * 2.0, 0.35, g)
				var on: Vector3 = giris - fd * lerpf(3.2, 1.6, g) * minf(1.0, A.distance_to(T) * 0.16) + side * s * lerpf(1.6, 0.25, g) + UP * lerpf(1.5, 0.05, g)
				P = Z.bez3(A, ark, on, giris, 24)
			# hedefi geçip arkadan sarar
			var W := _sar(T, a0, yon * -1.35, ry * lerpf(1.7, 1.0, g), ry * lerpf(1.35, 0.92, g), h, h + (0.16 if k % 2 == 0 else -0.14) * bs, 22)
			W.pop_front()
			P.append_array(W)
			return P, {"olc": 0.27, "maks": 150, "bag": kt, "uz": func(e): return clampf((e - gec) / 0.36, 0.0, 1.0), "ger": ger,
			"isi": func(e, q): return 0.9 * smoothstep(0.16, 0.0, absf(q - (e - 0.42) / 0.30)) + 0.25 * smoothstep(0.7, 0.3, e),
			"coz": func(e): return smoothstep(4.6, 5.0, e)})
	_ses(t.global_position)
	pj.after(0.46, func():
		_ses(yt.call(), 1.2)
		Y._toz(pj, pj.gp(yt.call()) + UP * 0.15, 0.8, 0.5, UP * 0.2, Y.YER, 0.5))
	if t.has_method("apply_status"):
		t.apply_status("bind", 5.0)
	Combat.hit_sphere(c, t.global_position + UP, 1.4, {"dmg": 12.0 * m, "knock": 0.0, "kind": "light"})
	Combat.popup_text(t.global_position + UP * 2.6, "Mühürlendi!", Color(1, 0.85, 0.4))


# ------------------------------------------------------------------ 328 Hakke no Fūin Shiki
static func hakke_no_fuin_shiki(pj, c: Node3D, t: Node3D) -> void:
	for q in ["ThumbDistal", "IndexDistal", "MiddleDistal", "RingDistal", "LittleDistal"]:   # beş parmak ucunda kor
		var ba = pj.bone_attach(c, "Right" + q)
		if ba != null:
			I.nokta(pj, Vector3(0, 0.02, 0), 0.055, PAL, 0.08, 0.55, 0.25, {"ana": ba})
			pj.free_after(1.0, ba)
	var tt = pj.tg(c, t, 6.0)
	J.poz(pj, c, 0.75, 0.25, [J.K(0.0, 0.30, 45.8, 2.9, J.C_R, J.V_L, LG.SHIFT), J.K(0.15, 0.36, 54.4, 3.4, J.C_R, J.G_L, LG.SHIFT),
		J.K(0.25, 0.48, -28.6, 12.6, {"RightUpperArm": Vector3(0.02, -0.42, 0.90), "RightLowerArm": Vector3(0.05, -0.10, 0.99)}, J.C_L, LG.PIVOT),
		J.K(0.50, 0.48, -27.5, 12.6, {"RightUpperArm": Vector3(0.02, -0.42, 0.90), "RightLowerArm": Vector3(0.05, -0.10, 0.99)}, J.C_L, LG.PIVOT), J.K(0.75, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	if tt == null:
		Hud.msg("Sekiz Trigram Mühürü: hedefe 6 metre içinde dokunmalısın", Color(0.9, 0.8, 0.6))
		return
	var bs: float = pj.body_scale(tt)
	var kt := [tt]
	var yt := _yer(kt, [tt.global_position])
	var f: Vector3 = tt.face_dir() if tt.has_method("face_dir") else -c.face_dir()
	# yerdeki yazı halkası daralıp göbeğe tırmanır
	Z.harfler(pj, 24, 0.95, func(i: int, e: float) -> Array:
		var T: Vector3 = yt.call()
		var kat := i % 2
		var a := i * TAU / 24.0 + e * (0.9 if kat == 0 else -0.9)
		var u := smoothstep(0.18, 0.55, e - i * 0.004)
		var d := Vector3(cos(a), 0, sin(a))
		var r := lerpf(2.5 - 0.55 * kat, 0.34, u) * bs
		var y := lerpf(0.07, 1.02 * bs, smoothstep(0.45, 1.0, u))
		var p := T + d * r
		if u < 0.4:
			p = pj.gp(p) + UP * 0.07
		else:
			p.y = T.y + y
		var dik := smoothstep(0.35, 0.8, u)
		var bb := Basis(Quaternion(Z.yatik(p, -d, 1.0).basis.get_rotation_quaternion()).slerp(Basis(UP.cross(d).normalized(), UP, d).get_rotation_quaternion(), dik))
		return [Transform3D(bb.scaled(Vector3.ONE * lerpf(0.42, 0.10, u) * bs), p), i * 5 + 3, smoothstep(0.0, 0.16, e - i * 0.004), 0.5 * smoothstep(0.35, 0.6, e), smoothstep(0.0, 0.06, e - i * 0.004) * (1.0 - smoothstep(0.88, 1.0, u))])
	Sfx.play("seal", tt.global_position, 1.1, 0.5)
	pj.after(0.25, func():
		var x = VFX.canli(kt)
		if x == null or not pj.live(x):
			return
		var y = Z.yama(1.0)
		I.koy(pj, y, x.global_position)
		var dr: Callable = Z.deri(pj, x, "Spine", 15.0, f, Vector3(0, 0.02, 0.112) * bs)
		var ky := [y]
		pj.every(15.0, 1.0 / 60.0, func(_i, _k):
			var n = VFX.canli(ky)
			if n != null:
				var q: Transform3D = dr.call()
				n.global_transform = Transform3D(q.basis.scaled(Vector3.ONE * 0.185 * bs), q.origin))
		I.git(y, "ac", 0.0, 1.0, 0.45)
		I.git(y, "isi", 0.0, 1.0, 0.10, 0.42)
		I.git(y, "isi", 1.0, 0.0, 0.9, 0.55)
		I.git(y, "fade", 1.0, 0.0, 0.6, 14.3)
		I.sil(y, 14.95)
		if x.get("power") != null:
			x.power = float(x.power) * 0.5
			pj.after(15.0, func():
				var z = VFX.canli(kt)
				if z != null:
					z.power = float(z.power) * 2.0)
		pj.after(0.42, func():
			var z = VFX.canli(kt)
			if z == null:
				return
			var o: Vector3 = (dr.call() as Transform3D).origin
			I.nokta(pj, o + f * 0.06, 0.42 * bs, PAL, 0.02, 0.05, 0.22, {"yildiz": 1.0})
			_ses(o, 0.7))
		Combat.popup_text(x.global_position + UP * 2.8, "Mühürlendi: güç yarıya indi", Color(0.9, 0.9, 1))
		Sfx.play("seal", x.global_position, 0.7))


# ------------------------------------------------------------------ 329 Fūja Hōin
static func fuja_hoin(pj, c: Node3D, t: Node3D) -> void:
	var had: bool = (Buffs.has("juin1") or Buffs.has("juin2")) if c is Player else (c.get("buffs") != null and (c.buffs.has("juin1") or c.buffs.has("juin2")))
	pj.c_fuja_hoin(c, t)
	if not had:
		return
	J.poz(pj, c, 1.5, 1.15, [J.K(0.0, 0.3, 0.0, 5.7, J.G_R, J.G_L, LG.FIGHT), J.K(0.22, 0.95, 0.0, 24.1, YERE_R, YERE_L, LG.LOW), J.K(0.95, 0.90, 0.0, 20.6, YERE_R, YERE_L, LG.LOW),
		J.K(1.15, 0.55, 20.1, -2.9, {"RightUpperArm": Vector3(-0.25, 0.25, 0.93), "RightLowerArm": Vector3(0.80, 0.58, -0.10)}, J.C_L, LG.LOW),
		J.K(1.5, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var bs: float = pj.body_scale(c)
	var f: Vector3 = c.face_dir()
	var sol := UP.cross(f).normalized()   # karakterin solu
	var yon := (sol * 0.92 + UP * 0.34 + f * 0.05).normalized()
	var dr: Callable = Z.deri(pj, c, "Neck", 5.2, yon, Vector3(0.0, -0.005, 0.066) * bs)
	var yt := _yer(kc, [c.global_position])
	const N := 60   # 12 satır x 5 harf: yerden bedene, boyundaki işaretin çevresine
	Z.harfler(pj, N, 1.45, func(i: int, e: float) -> Array:
		var sat := i / 5
		var sr := i % 5
		var a := sat * TAU / 12.0
		var d := Vector3(cos(a), 0, sin(a))
		var T: Vector3 = yt.call()
		var b := 0.012 * sat + 0.045 * (4 - sr)
		var yaz := smoothstep(0.0, 0.10, e - b)
		var u := smoothstep(0.42, 1.02, e - (4 - sr) * 0.03 * 0.0 - sr * 0.05)
		var p0: Vector3 = pj.gp(T + d * (0.75 + 0.42 * sr) * bs) + UP * 0.07
		var N0: Transform3D = dr.call()
		var ha := a + 0.0
		var p1: Vector3 = N0.origin + (N0.basis.x * cos(ha) + N0.basis.y * sin(ha)) * 0.115 * bs
		var p := p0
		var s := 0.34 * bs
		var bb := Z.yatik(p0, -d, 1.0).basis
		if u > 0.0:   # zeminden bedene tırmanır
			var orta := T + d * 0.42 * bs + UP * 0.75 * bs
			p = p0.lerp(orta, u).lerp(orta.lerp(p1, u), u)
			s = lerpf(0.34, 0.035, u) * bs
			bb = Basis(bb.get_rotation_quaternion().slerp(N0.basis.get_rotation_quaternion(), u))
		return [Transform3D(bb.scaled(Vector3.ONE * s), p), i * 7 + 2, yaz, 0.35 * smoothstep(0.5, 1.0, u), yaz * (1.0 - smoothstep(0.90, 1.0, u))], KANLI)
	Sfx.play("seal", c.global_position, 0.7, 0.6)
	# boyundaki işaret açıkta kalır; dış yazı halkası son çizgide içeri kilitlenir
	Z.harfler(pj, 14, 4.2, func(i: int, el: float) -> Array:
		var e := el - 0.95
		var N0: Transform3D = dr.call()
		var kil := smoothstep(0.30, 0.42, e)
		var a := i * TAU / 14.0 + 0.8 * (1.0 - kil) * (1.0 - smoothstep(0.0, 0.3, e)) + 0.45 * kil
		var r := lerpf(0.125, 0.082, kil) * bs
		var y := N0.basis.x * cos(a) + N0.basis.y * sin(a)
		var bb := Basis(y.cross(N0.basis.z), y, N0.basis.z)
		return [Transform3D(bb.scaled(Vector3.ONE * lerpf(0.046, 0.036, kil) * bs), N0.origin + y * r - N0.basis.z * r * r * 1.8), i * 3 + 1, smoothstep(0.0, 0.05, e - i * 0.018), 0.9 * (smoothstep(0.30, 0.40, e) - smoothstep(0.45, 1.0, e)),
			smoothstep(0.0, 0.03, e - i * 0.018) * (1.0 - smoothstep(2.6, 3.2, e))], KANLI)
	pj.after(1.34, func():
		if VFX.canli(kc) == null:
			return
		var o: Vector3 = (dr.call() as Transform3D).origin
		I.nokta(pj, o + yon * 0.04, 0.22 * bs, KANLI, 0.02, 0.05, 0.20, {"yildiz": 1.0})
		Sfx.play("seal", o, 1.2, 0.8)
		Sfx.play("click", o, 0.6, 0.8))


# ------------------------------------------------------------------ 331 Fūka Hōin
const KAGIT_SH := """
shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled, cull_disabled;
uniform sampler2D atlas : filter_linear_mipmap, repeat_disable;
uniform vec3 c0 : source_color;
uniform vec3 c1 : source_color;
uniform vec3 c2 : source_color;
instance uniform float ac = 0.0;
instance uniform float isi = 0.0;
instance uniform float dalga = 0.0;
float h1(float x) { uint krm_h = floatBitsToUint(x) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n2(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); float w = i.y * 57.0;
	return mix(mix(h1(i.x + w), h1(i.x + 1.0 + w), f.x), mix(h1(i.x + w + 57.0), h1(i.x + 58.0 + w), f.x), f.y); }
void vertex() {
	float x = UV.x * 2.0 - 1.0;
	VERTEX.x *= max(ac, 0.02);
	VERTEX.z += (0.05 * sin(x * 3.1 + 1.6) + 0.018 * sin(x * 9.0 + dalga)) * ac * (1.0 - x * x);
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec2 u = vec2((UV.x - 0.5) * ac, UV.y - 0.5);          // açıldıkça ortadan görünür
	vec2 p = vec2(u.x * 3.6, -u.y);
	if (!FRONT_FACING) { p.x = -p.x; }
	float g = n2(p * 9.0) * 0.6 + n2(p * 31.0) * 0.4;
	vec3 k = mix(vec3(0.60, 0.43, 0.24), vec3(0.92, 0.77, 0.52), smoothstep(0.15, 0.75, g));
	k *= 1.0 - 0.45 * hd_sm(0.40, 0.5, abs(p.y));
	float ink = hd_sm(0.012, 0.004, abs(abs(p.y) - 0.43));
	float r = length(p);
	if (abs(p.x) > 0.52) {                                   // iki yanda yazı sütunları
		vec2 h = vec2(p.x * 5.6, (p.y + 0.40) * 5.0);
		vec2 id = floor(h);
		if (h.y > 0.0 && h.y < 4.0) {
			float no = floor(h1(id.x * 3.1 + id.y * 17.0) * 16.0);
			vec2 q = vec2(fract(h.x), 1.0 - fract(h.y));
			ink = max(ink, smoothstep(0.3, 0.6, textureLod(atlas, (q * 0.98 + 0.01 + vec2(mod(no, 4.0), floor(no / 4.0))) * 0.25, 1.0).r));
		}
	}
	float orta = hd_sm(0.022, 0.012, abs(r - 0.36)) * ke_ad(abs(p.x), 0.5);
	orta = max(orta, hd_sm(0.012, 0.005, abs(r - 0.31)));
	vec2 q = p / 0.50 + 0.5;
	if (q.x > 0.0 && q.x < 1.0 && q.y > 0.0 && q.y < 1.0) {   // göbekteki harf
		orta = max(orta, smoothstep(0.3, 0.6, textureLod(atlas, (vec2(q.x, 1.0 - q.y) * 0.98 + 0.01 + vec2(1.0, 2.0)) * 0.25, 1.0).r));
	}
	vec3 c = mix(k, c0, max(ink, orta) * 0.92);
	float yan = smoothstep(0.62, 0.0, r - 0.10 * n2(p * 7.0)) * isi;
	ALBEDO = c * 0.85;
	EMISSION = c * vec3(0.26, 0.20, 0.12) + mix(c1, c2, clamp(isi, 0.0, 1.0)) * orta * isi * 1.1 + c1 * yan * 0.16;
	ROUGHNESS = 1.0;
}
"""


static func fuka_hoin(pj, c: Node3D, t: Node3D) -> void:
	var fd: Vector3 = c.face_dir() if c.has_method("face_dir") else Vector3.FORWARD
	var par := Node3D.new()
	pj.get_tree().current_scene.add_child(par)
	par.global_position = c.global_position + UP * 1.25 + fd * 0.65
	par.look_at(par.global_position + fd, UP)
	const EN := 1.62
	var k = I.mi(I.cached("uzu_kagit", func():
		var pm := PlaneMesh.new()
		pm.size = Vector2(EN, 0.45)
		pm.subdivide_width = 40
		pm.subdivide_depth = 2
		pm.orientation = PlaneMesh.FACE_Z
		return pm), I.cached("uzu_kagit_mat", func():
		var m = Y._mal(KAGIT_SH, "uzu_kagit", [Color("1C1012"), Color("E05A1C"), Color("FFE2A0")])
		m.set_shader_parameter("atlas", load("res://assets/fx_bl/uzumaki/harf.png"))
		return m))
	par.add_child(k)
	k.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var R := []
	for sx in [-1.0, 1.0]:
		var r = Z.rulo()
		par.add_child(r)
		r.scale = Vector3(1, 0.52, 1)
		r.set_meta("sx", sx)
		R.append(r)
	var kp := [par]
	var ac := func(v: float) -> void:   # iki yandan açılır: rulolar dönerek uzaklaşır, incelir
		if VFX.canli(kp) == null:
			return
		k.set_instance_shader_parameter("ac", v)
		for r in R:
			var sx: float = r.get_meta("sx")
			r.position = Vector3(sx * (EN * 0.5 * maxf(v, 0.02) + 0.03), 0, 0)
			r.rotation.y = sx * v * 9.0
			r.scale = Vector3(1.5 - 0.6 * v, 0.52, 1.5 - 0.6 * v)
	ac.call(0.0)
	par.create_tween().tween_method(ac, 0.0, 1.0, 0.26).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	J.poz(pj, c, 3.0, 0.2, [J.K(0.0, 0.3, 0.0, 5.7, J.V_R, J.V_L, LG.FIGHT), J.K(0.24, 0.35, 0.0, 0.0, ACIK_R, ACIK_L, LG.LOW), J.K(1.6, 0.40, 0.0, 2.3, ACIK_R, ACIK_L, LG.LOW), J.K(2.8, 0.36, 0.0, 0.0, ACIK_R, ACIK_L, LG.LOW), J.K(3.0, 0.2, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var store := {"fire": 0, "isi": 0.0}
	pj.busy(c, 3.0)
	var em := func(from: Vector3) -> void:
		store["fire"] += 1
		store["isi"] = 1.0
		_fitil(pj, kp, from)
	pj.every(3.0, 1.0 / 20.0, func(i, _k):
		var s = VFX.canli(kp)
		if s == null or not is_instance_valid(c):
			return
		store["isi"] = maxf(minf(0.45, 0.15 * store["fire"]), float(store["isi"]) - 0.04)
		k.set_instance_shader_parameter("isi", store["isi"])
		k.set_instance_shader_parameter("dalga", i * 0.22)
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and not n.dead and n.shooter != c and Combat.hostile(c, n.shooter) and String(n.info.get("element", "")) in ["katon", "yoton", "enton"]:
				var v: Vector3 = s.global_position - n.global_position
				if v.length() < 1.0:
					em.call(n.global_position)
					n.queue_free()
				elif v.length() < 14.0:
					n.vel = v.normalized() * maxf(n.vel.length(), 18.0)   # ateş parşömene çekilir
		# Amaterasu dahil: yakındaki yanan hedefin / yerin ateşi de çekilir
		for e in pj.get_tree().get_nodes_in_group("fighters"):
			if e != c and e.has_method("has_status") and e.has_status("burn") and e.global_position.distance_to(c.global_position) < 8.0:
				e.statuses.erase("burn")
				em.call(e.global_position + UP)
		, func():
		var s = VFX.canli(kp)
		if s == null:
			return
		var n: int = store["fire"]
		if n > 0 and is_instance_valid(c):
			I.git(k, "isi", 0.45, 1.3, 0.25)
			Combat.popup_text(s.global_position + UP * 0.6, "Ateş mühürlendi", Color(1, 0.8, 0.5))
			_bosalt(pj, c, t, s, 1.0 + n * 0.3, 4.0 * pj.mult(c) * n)
		pj.after(0.6 if n == 0 else 1.0 + n * 0.3, func():
			var s2 = VFX.canli(kp)
			if s2 != null:
				I.git(k, "isi", 0.4 if n > 0 else 0.0, 0.0, 0.2)
				var tw: Tween = s2.create_tween()
				tw.tween_method(ac, 1.0, 0.0, 0.28).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
				tw.tween_property(s2, "scale", Vector3.ONE * 0.01, 0.12)
				tw.tween_callback(s2.queue_free)))
	Sfx.play("seal", c.global_position, 0.8)
	Sfx.play("th_paper", c.global_position, 1.0, 0.8)


## Alev fitil kadar incelip parşömenin göbeğindeki yazıya iner
static func _fitil(pj, kp: Array, from: Vector3) -> void:
	var son := [from]
	var ph := randf() * TAU
	for q in 2:
		I.serit(pj, 0.62, 0.34 if q == 0 else 0.13, ALEV, func(u: float) -> Array:
			var s = VFX.canli(kp)
			if s != null:
				son[0] = s.global_position
			var to: Vector3 = son[0]
			var ax := (to - from).normalized()
			var x := ax.cross(UP if absf(ax.y) < 0.95 else Vector3.RIGHT).normalized()
			var y := ax.cross(x)
			var o := []
			for i in 24:
				var w := clampf(u * 1.7 - 0.7 + i / 23.0 * 0.7, 0.0, 1.0)
				var a := ph + w * TAU * 1.6 + q * 0.6
				o.append(from.lerp(to, w * w * (3.0 - 2.0 * w)) + (x * cos(a) + y * sin(a)) * 0.55 * pow(1.0 - w, 1.6))
			return o, {"sa": func(u: float, s: float): return smoothstep(0.0, 0.1, u) * (1.0 if q == 1 else (1.0 - smoothstep(0.35, 0.85, s)) * (1.0 - smoothstep(0.5, 0.9, u)))})
	Sfx.play("absorb", from, 1.2, 0.5)


## Mühürlenen ateş geri boşalır: göbekten çıkan üç alev kolu burula burula açılır (sayılar eski boşaltmayla aynı)
static func _bosalt(pj, c: Node3D, t: Node3D, s: Node3D, dur: float, tick_dmg: float) -> void:
	Sfx.play("fire", c.global_position)
	var kc := [c]
	var ks := [s]
	var kt := [t]
	var bit := [false]
	var agz := [s.global_position]
	var yn := [Jutsu._aim(c, t)]
	var IB = LazyFx.g("IburiV2")
	IB.duman(pj, 42, dur + 0.35, func(i: int, el: float) -> Array:
		var x = VFX.canli(ks)
		if x != null:
			agz[0] = x.global_position
		var d: Vector3 = yn[0]
		var kl := i % 3
		var tm := el / 0.62 + (i / 3) / 14.0
		var u := fposmod(tm, 1.0)
		var dog := el - u * 0.62
		var gor := 0.0 if dog >= -0.02 and dog < dur - 0.1 and not bit[0] else 1.0
		var a := kl * TAU / 3.0 + u * 5.5 + el * 3.0
		var x1 := d.cross(UP if absf(d.y) < 0.95 else Vector3.RIGHT).normalized()
		var x2 := d.cross(x1)
		var r := 0.05 + 0.95 * u
		var b := 0.16 + 0.80 * u
		return [agz[0] + d * (0.15 + 9.8 * u) + (x1 * cos(a) + x2 * sin(a)) * r, Vector3(b * 0.72, b * 1.25, b * 0.72), d + (x2 * cos(a) - x1 * sin(a)) * 0.5, clampf(1.25 - 1.15 * u, 0.0, 1.0), maxf(gor, smoothstep(0.55, 1.0, u)), 0.0], ALEV)
	var tw := pj.create_tween() as Tween
	for i in int(dur / 0.15):
		tw.tween_callback(func():
			var x = VFX.canli(kc)
			if x == null or bit[0]:
				return
			var d: Vector3 = Jutsu._aim(x, VFX.canli(kt))
			yn[0] = d
			for pr in pj.get_tree().get_nodes_in_group("projectiles"):
				if pr.dead or pr.element() == "" or pr.shooter == null or not is_instance_valid(pr.shooter) or not Combat.hostile(x, pr.shooter):
					continue
				var rel: Vector3 = pr.global_position - (x.global_position + UP * 1.2)
				var along := rel.dot(d)
				if along < 0.5 or along > 10.0 or (rel - d * along).length() > 1.2 + along * 0.2 + pr.radius:
					continue
				var r = Elements.clash({"el": "katon", "pow": tick_dmg * 6.0}, {"el": pr.element(), "pow": pr.power()})
				I.nokta(pj, pr.global_position, 0.7, ALEV, 0.02, 0.05, 0.18, {"yildiz": 1.0})
				pr.apply_clash(r["b_alive"], r["b_scale"])
				if not r["a_alive"]:
					bit[0] = true
					return
			for q in 4:
				Combat.hit_sphere(x, x.global_position + UP * 1.2 + d * (2.0 + q * 2.2), 1.2 + q * 0.4, {"dmg": tick_dmg, "element": "katon", "knock": 3.0, "kind": "light", "burn": 1.0}))
		tw.tween_interval(0.15)


# ------------------------------------------------------------------ 332 Uzumaki Fūinjutsu
static func uzumaki_fuinjutsu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.3)
	var tt = pj.tg(c, t, 16.0)
	var d = pj._face(c, tt)
	var cen: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 7.0)
	J.poz(pj, c, 1.3, 0.9, [J.K(0.0, 0.3, 17.2, -2.9, J.C_R, J.G_L, LG.SHIFT), J.K(0.12, 0.95, -8.6, 26.4, YERE_R, J.G_L, LG.LOW), J.K(0.78, 0.92, -5.7, 24.1, YERE_R, J.G_L, LG.LOW),
		J.K(0.90, 0.75, -17.2, 8.6, {"RightUpperArm": Vector3(-0.30, 0.10, 0.95), "RightLowerArm": Vector3(-0.05, 0.75, 0.65)}, J.C_L, LG.LOW), J.K(1.3, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var from: Vector3 = pj.gp(c.global_position + d * 0.7)
	var L := from.distance_to(cen)
	var R := 3.0
	var yl: Vector3 = (cen - from).normalized() if L > 0.3 else d
	var sd := yl.cross(UP).normalized()
	var uzak := maxf(0.4, L - R)
	var kol := clampi(int(uzak / 0.42), 1, 26)
	# avuçtan hedefe üç sütun harf ilerler
	Z.harfler(pj, kol * 3, 2.4, func(i: int, e: float) -> Array:
		var s := i / 3
		var q := i % 3 - 1
		var u := (s + 0.5) / kol
		var z := e - 0.10 - u * 0.36 - absf(q) * 0.03
		var p: Vector3 = pj.gp(from + yl * uzak * u + sd * q * 0.40 * (0.5 + 0.7 * u)) + UP * 0.075
		var isi := 0.55 * smoothstep(0.16, 0.0, absf(z - 0.05)) + 0.8 * smoothstep(0.10, 0.0, absf(e - 0.80 - (1.0 - u) * 0.0 + (1.0 - u) * 0.18))
		return [Z.yatik(p, -yl, 0.40 * (0.7 + 0.3 * smoothstep(0.0, 0.08, z))), i * 5 + s, smoothstep(0.0, 0.12, z), isi, smoothstep(0.0, 0.04, z) * (1.0 - smoothstep(1.9, 2.35, e))])
	# hedefin çevresindeki halka: yerde açılır, mühür çalışınca dikilir ve içeri bakar
	var N := 26
	Z.harfler(pj, N * 2, 3.6, func(i: int, e: float) -> Array:
		var kat := i / N
		var k := i % N
		var n0 := absf(fposmod(float(k) / N + 0.5, 1.0) - 0.5) * 2.0   # giriş noktasından iki yana
		var z := e - 0.46 - n0 * 0.24 - kat * 0.05
		var a := atan2(-yl.z, -yl.x) + k * TAU / N + (0.06 if kat == 1 else 0.0)
		var dik := smoothstep(0.90, 1.08, e - n0 * 0.05)
		dik = dik + 0.12 * sin(dik * PI)
		var ken := smoothstep(3.0, 3.35, e)
		var dn := (0.35 if kat == 0 else -0.35) * maxf(0.0, e - 1.05)
		var o := Vector3(cos(a + dn), 0, sin(a + dn))
		var p: Vector3 = pj.gp(cen + o * (R if kat == 0 else R - 0.62)) + UP * 0.075
		var s := 0.62 if kat == 0 else 0.44
		var tg := o.cross(UP)
		var yy := (-o * (1.0 - dik) + UP * dik).normalized() if dik < 1.0 else UP
		var bb := Basis(yy.cross(tg.cross(yy)).normalized() * -1.0, yy, Vector3.ZERO)
		bb.x = tg * -1.0
		bb.z = bb.x.cross(yy)
		p += yy * s * 0.5 * dik + UP * (0.25 + 0.75 * (1 - kat)) * dik * (1.0 - ken)
		var isi := 0.9 * smoothstep(0.14, 0.0, absf(e - 0.98)) + 0.30 * dik
		return [Transform3D(bb.scaled(Vector3.ONE * s), p), i * 3 + kat, smoothstep(0.0, 0.12, z), isi, smoothstep(0.0, 0.04, z) * (1.0 - ken)])
	Sfx.play("seal", c.global_position, 0.7)
	Sfx.play("genjutsu", c.global_position, 0.9, 0.5)
	pj.after(0.9, func():
		var x = VFX.canli(kc)
		if x == null or not pj.live(x):
			return
		var y = Z.yer(pj, cen, 2.1, 0.0)
		I.git(y, "ac", 0.0, 1.0, 0.22)
		I.git(y, "isi", 1.0, 0.0, 0.8, 0.20)
		I.git(y, "fade", 1.0, 0.0, 0.5, 2.1)
		I.sil(y, 2.65)
		for e in pj.enemies_near(x, cen, 3.3):
			e.take_hit(pj.inf(x, "uzumaki_fuinjutsu", 1.7, {"knock": 0.0, "kind": "heavy", "hitstop": 0.08}))
			pj.st(e, "bind", 2.5)
			pj.st(e, "sealed", 6.0)
			_kusak(pj, e, 2.5)
			Combat.popup_text(e.global_position + UP * 2.6, "Mühürlendi!", Color(0.8, 0.85, 1.0))
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != x and Vector2(p.global_position.x - cen.x, p.global_position.z - cen.z).length() < 3.3:
				I.nokta(pj, p.global_position, 0.4, MUR, 0.03, 0.08, 0.2, {"yildiz": 1.0})
				p.queue_free()
		Sfx.play("genjutsu", cen, 1.6, 0.5)
		_ses(cen, 0.8))


## Mühürlü kişinin belinde iki sıra yazı kuşağı
static func _kusak(pj, h: Node3D, sure: float) -> void:
	var bs: float = pj.body_scale(h)
	var yt := _yer([h], [h.global_position])
	Z.harfler(pj, 28, sure + 0.4, func(i: int, e: float) -> Array:
		var kat := i / 14
		var a := (i % 14) * TAU / 14.0 + (e * 0.5 + 2.0 * (1.0 - smoothstep(0.0, 0.35, e))) * (1.0 if kat == 0 else -1.0)
		var o := Vector3(cos(a), 0, sin(a))
		var r := lerpf(1.1, 0.42, smoothstep(0.0, 0.30, e)) * bs
		return [Transform3D(Basis(UP.cross(o), UP, o).scaled(Vector3.ONE * 0.19 * bs), (yt.call() as Vector3) + o * r + UP * (0.85 + 0.38 * kat) * bs), i * 5 + 1, 1.0, 0.8 * (1.0 - smoothstep(0.25, 0.8, e)), smoothstep(0.0, 0.1, e) * (1.0 - smoothstep(sure, sure + 0.35, e))])


# ------------------------------------------------------------------ 333 Kongō Fūsa: Rasen no Jin
static func kongo_fusa_rasen_no_jin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 20.0)
	if tt == null:
		if c == Game.player:
			Hud.msg("Kongō Fūsa: zincirlerin saracağı hedef yok", Color(1, 0.85, 0.4))
		return
	pj.busy(c, 1.2)
	var d: Vector3 = pj._face(c, tt)
	J.poz(pj, c, 1.15, 0.35, [J.K(0.0, 0.35, 0.0, 14.3, J.C_R, J.C_L, LG.LOW), J.K(0.20, 0.45, 0.0, -5.7, ACIK_R, ACIK_L, LG.LOW), J.K(0.55, 0.50, 0.0, 2.9, ACIK_R, ACIK_L, LG.LOW),
		J.K(0.72, 0.45, 0.0, 8.6, J.V_R, J.V_L, LG.LOW), J.K(1.15, 0.2, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var cen: Vector3 = pj.gp(tt.global_position)
	var R := 2.3
	var a0 := atan2(-d.z, -d.x)
	var sirt: Callable = J.kon(pj, c, "UpperChest", 3.6)
	var sd := d.cross(UP).normalized()
	# sırttan iki zincir halkalara bağlanır, ardından gerilir
	for q in 2:
		var s := -1.0 if q == 0 else 1.0
		Z.zincir(pj, 3.6, func(e: float) -> Array:
			var A: Vector3 = (sirt.call() as Transform3D).origin - d * 0.12 + sd * s * 0.13
			var B := cen + Vector3(cos(a0 + s * 0.5), 0, sin(a0 + s * 0.5)) * R + UP * (0.45 if q == 0 else 3.1)
			var g := smoothstep(0.55, 0.75, e)
			return Z.bez3(A, A - d * lerpf(1.2, 0.3, g) + sd * s * lerpf(1.6, 0.4, g) + UP * lerpf(1.2, 0.3, g), B - d * 1.6 + sd * s * lerpf(1.2, 0.2, g) + UP * lerpf(1.4, 0.1, g), B, 22), {"olc": 0.30, "uc": false,
			"uz": func(e): return clampf(e / 0.28, 0.0, 1.0), "ger": func(e): return smoothstep(0.55, 0.75, e), "isi": func(e, z): return smoothstep(0.2, 0.0, absf(z - (e - 0.55) / 0.3))})
	# altı tur: üsttekiler bir yöne, alttakiler ters yöne kayar; araları daralır
	for k in 6:
		var ust := k >= 3
		Z.zincir(pj, 3.6, func(e: float) -> Array:
			var g := smoothstep(0.30, 0.85, e)
			var y := lerpf(0.10 + k * 0.92, 0.25 + k * 0.64, g)
			var eg := 0.30 * (1.0 - g) + 0.13
			var fz := k * 2.1 + e * 0.4 * (1.0 if ust else -1.0)
			var o := []
			for i in 41:
				var a := a0 + i * TAU / 40.0 * (1.0 if ust else -1.0)
				o.append(cen + Vector3(cos(a), 0, sin(a)) * R * lerpf(1.18, 1.0, g) + UP * (y + eg * sin(a + fz)))
			return o, {"olc": 0.36, "uc": false, "maks": 90, "kapali": true, "uz": func(e): return clampf((e - 0.22 - (absf(k - 2.5) - 0.5) * 0.04) / 0.26, 0.0, 1.0),
			"kay": func(e): return e * 1.1, "ger": func(e): return smoothstep(0.5, 0.85, e),
			"isi": func(e, _z): return 0.8 * smoothstep(0.12, 0.0, absf(e - 0.85))})
	J.catlak(pj, cen, R * 1.25, 3.0, 0.6)
	_ses(cen)
	pj.after(0.82, func(): _ses(cen, 1.2))
	Combat.popup_text(cen + UP * 3.0, "Zincir bariyeri!", Color(1, 0.85, 0.3))
	var kt := [tt]
	var kc := [c]
	pj.every(3.0, 1.0 / 30.0, func(i, _k):
		var x: Node3D = VFX.canli(kc)
		if x == null or not pj.live(x):
			return
		for e in pj.enemies_near(x, cen, R + 0.6):
			var v: Vector3 = e.global_position - cen
			v.y = 0.0
			if v.length() > R - 0.7:   # zincire değen geri itilir, çıkamaz
				e.global_position = pj.gp(cen + v.normalized() * (R - 0.8))
			if i % 10 == 5:
				pj.st(e, "slow", 0.6)
				e.take_hit(pj.inf(x, "kongo_fusa_rasen_no_jin", 0.12, {"knock": 0.0, "kind": "light"}))
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != x:
				var pv: Vector3 = p.global_position - cen
				if absf(Vector2(pv.x, pv.z).length() - R) < 0.6 and pv.y < 4.0:
					I.nokta(pj, p.global_position, 0.4, PAL, 0.02, 0.05, 0.15, {"yildiz": 1.0})
					Sfx.play("clink", p.global_position, 0.9, 0.7)
					p.queue_free())
	pj.after(2.4, func():
		var x = VFX.canli(kc)
		if x == null or not pj.live(x):
			return
		var h = VFX.canli(kt)
		var at: Vector3 = (h.global_position if h != null and pj.live(h) else cen) + UP * 1.0
		Z.zincir(pj, 1.15, func(_e): return [at + UP * 9.5, at + UP * 4.0, at - UP * 0.55], {"olc": 0.46, "maks": 40, "uz": func(e): return clampf(e / 0.12, 0.0, 1.0) ** 2.0, "isi": func(e, z): return 1.1 * smoothstep(0.25, 0.0, absf(z - 1.0 + (e - 0.12) * 3.0)),
			"coz": func(e): return smoothstep(0.75, 1.15, e)})
		pj.after(0.12, func():
			var y = VFX.canli(kc)
			if y != null and pj.live(y):
				pj.hit(y, at, 2.0, pj.inf(y, "kongo_fusa_rasen_no_jin", 2.0, {"knock": 0.0, "launch": -14.0, "kind": "heavy", "bleed": 2.0, "hitstop": 0.12}))
				var g: Vector3 = pj.gp(at)
				J.catlak(pj, g, 1.8, 2.4, 1.0)
				Y._tas(pj, g + UP * 0.2, 12, 6.5, 0.15)
				for q in 6:
					var o := Vector3(cos(q * TAU / 6.0), 0, sin(q * TAU / 6.0))
					Y._toz(pj, g + o * 0.5 + UP * 0.2, 0.8, 0.6, o * 1.4 + UP * 0.3, Y.YER, 0.6)
				pj.shake(0.6)
				Sfx.play("earth", g, 1.0, 0.8)
				_ses(at, 1.2)))


# ------------------------------------------------------------------ 334 Chiyu Kōshō
static func chiyu_kosho(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.2)
	# yanında yaralı bir dost varsa o ısırır; yoksa kendi kolunu ısırır
	var who: Node3D = c
	var worst := 1.0
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if f != c and is_instance_valid(f) and not f.is_dead() and f.get("team") == c.get("team") and f.global_position.distance_to(c.global_position) < 2.8:
			var frac: float = f.hp / maxf(1.0, f.max_hp)
			if frac < worst and frac < c.hp / maxf(1.0, c.max_hp):
				worst = frac
				who = f
	Sfx.play("heal", c.global_position, 0.8)
	var kendi := who == c
	var agza := {"LeftUpperArm": Vector3(0.62, 0.22, 0.70), "LeftLowerArm": Vector3(-0.88, 0.46, -0.10)}   # önkol ağızda
	var uzat := {"LeftUpperArm": Vector3(0.10, -0.10, 0.99), "LeftLowerArm": Vector3(-0.10, 0.22, 0.97)}
	if not kendi and c.has_method("face_to"):
		c.face_to(who.global_position)
	var kl: Dictionary = agza if kendi else uzat
	J.poz(pj, c, 1.2, 0.18, [J.K(0.0, 0.2, 0.0, 2.9, J.G_R, J.G_L, LG.FIGHT), J.K(0.16, 0.42, -14.3, 14.9, {"RightUpperArm": Vector3(-0.25, -0.35, 0.90), "RightLowerArm": Vector3(0.75, 0.45, 0.45)}, kl, LG.LOW),
		J.K(0.95, 0.46, -12.6, 12.6, {"RightUpperArm": Vector3(-0.25, -0.35, 0.90), "RightLowerArm": Vector3(0.75, 0.45, 0.45)}, kl, LG.LOW), J.K(1.2, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var kw := [who]
	var bs: float = pj.body_scale(who)
	var el: Callable = J.kon(pj, c, "LeftHand", 1.6)
	var on: Callable = J.kon(pj, c, "LeftLowerArm", 1.6)
	var isir := func() -> Vector3: return (el.call() as Transform3D).origin.lerp((on.call() as Transform3D).origin, 0.45)
	var isik := [Color("8E2A18"), Color("F09A3C"), Color("FFF0CC")]
	pj.after(0.18, func():   # iki kısa diş izi: ortası boş, sıcak
		for s in [-1.0, 1.0]:
			I.serit(pj, 1.35, 0.024, isik, func(_u: float) -> Array:
				var A: Vector3 = (el.call() as Transform3D).origin
				var B: Vector3 = (on.call() as Transform3D).origin
				var ek := (B - A).normalized()
				var m: Vector3 = isir.call()
				var x = VFX.canli(kc)
				var f: Vector3 = x.face_dir() if x != null else Vector3.FORWARD
				var ds := (f - ek * f.dot(ek)).normalized()
				var yn := ek.cross(ds)
				var o := []
				for i in 7:
					var a := lerpf(-0.75, 0.75, i / 6.0)
					o.append(m + ek * s * (0.030 + 0.014 * cos(a)) + yn * sin(a) * 0.036 + ds * (0.040 + 0.010 * cos(a)))
				return o, {"incel": 0.6, "sa": func(u: float, _s): return smoothstep(0.0, 0.06, u) * smoothstep(1.0, 0.75, u)})
		I.sac(pj, I.kiymik_mesh(), I.KAN, isir.call(), 5, 1.2, 0.4, 0.018, {"dus": 9.0}))
	var gk: Callable = J.kon(pj, who, "Chest", 1.8)
	var yara := func() -> Vector3:
		var x = VFX.canli(kw)
		if x == null:
			return isir.call()
		var f: Vector3 = x.face_dir() if x.has_method("face_dir") else Vector3.FORWARD
		return (gk.call() as Transform3D).origin + (UP * 0.03 + f * 0.135) * bs
	for q in 5:   # sıcak ışık damarın içinden yaraya taşınır
		pj.after(0.22 + q * 0.16, func():
			I.serit(pj, 0.46, 0.085, isik, func(u: float) -> Array:
				var A: Vector3 = isir.call()
				var B: Vector3 = yara.call()
				var m: Vector3 = A.lerp(B, 0.5) + (c.face_dir() * 0.16 if kendi and is_instance_valid(c) else UP * 0.28) + (Vector3(0.16, 0, 0).rotated(UP, q * 1.3) if not kendi else Vector3.ZERO)
				var o := []
				for i in 12:
					var s := clampf(u * 1.5 - 0.5 + i / 11.0 * 0.5, 0.0, 1.0)
					o.append(A.lerp(m, s).lerp(m.lerp(B, s), s))
				return o)
			pj.after(0.36, func(): I.nokta(pj, yara.call(), 0.13 * bs, isik, 0.03, 0.06, 0.20)))
	# yara çizgisi içeriden kapanır
	I.serit(pj, 1.25, 0.045 * bs, isik, func(u: float) -> Array:
		var m: Vector3 = yara.call()
		var x = VFX.canli(kw)
		var f: Vector3 = x.face_dir() if x != null and x.has_method("face_dir") else Vector3.FORWARD
		var yn := (f.cross(UP) * 0.8 + UP * 0.6).normalized() * 0.17 * bs * (1.0 - smoothstep(0.25, 0.95, u))
		var o := []
		for i in 8:
			o.append(m + yn * (i / 3.5 - 1.0) + UP * 0.010 * sin(i * 0.9))
		return o, {"sa": func(u: float, _s): return smoothstep(0.12, 0.22, u) * smoothstep(1.0, 0.9, u)})
	pj.every(1.0, 0.055, func(i, _k):
		var x = VFX.canli(kw)
		var cc = VFX.canli(kc)
		if x == null or cc == null or not pj.live(x) or not pj.live(cc):
			return
		if i % 3 == 0:
			pj.heal(x, x.max_hp * 0.055)
			if "chakra" in cc:
				cc.chakra = maxf(0.0, cc.chakra - cc.max_chakra * 0.03))   # chakrası hızla erir


# ------------------------------------------------------------------ 335 Kinbaku Kingusari
static func kinbaku_kingusari_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	if tt == null:
		return
	J.poz(pj, c, 0.80, 0.36, [J.K(0.0, 0.3, 0.0, 11.5, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.30, 0.0, -11.5, ACIK_R, ACIK_L, LG.FIGHT), J.K(0.30, 0.34, 0.0, -5.7, J.V_R, J.V_L, LG.STEPIN),
		J.K(0.42, 0.60, 0.0, -12.6, J.C_R, J.C_L, LG.SHIFT), J.K(0.60, 0.58, 0.0, -10.3, J.C_R, J.C_L, LG.SHIFT), J.K(0.80, 0.2, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var bs: float = pj.body_scale(tt)
	var d: Vector3 = tt.global_position - c.global_position
	d.y = 0.0
	d = d.normalized() if d.length() > 0.1 else c.face_dir()
	var sd := d.cross(UP).normalized()
	var gog: Callable = J.kon(pj, c, "UpperChest", 4.1)
	var UZ := []
	for ad in ["RightHand", "LeftHand", "RightFoot", "LeftFoot"]:
		UZ.append(J.kon(pj, tt, ad, 4.1))
	var kt := [tt]
	for k in 4:   # çapraz: sağdan çıkan sola, soldan çıkan sağa; bileklerde düğümlenir
		var s: float = [1.0, -1.0, 1.0, -1.0][k]
		var kemik: Callable = UZ[[1, 0, 3, 2][k]]
		var alt := k >= 2
		Z.zincir(pj, 4.0, func(e: float) -> Array:
			var g := smoothstep(0.34, 0.46, e)
			var x = VFX.canli(kc)
			var f: Vector3 = x.face_dir() if x != null else d
			var A: Vector3 = (gog.call() as Transform3D).origin + f * 0.10 + f.cross(UP) * s * 0.11 - UP * (0.16 if alt else 0.0)
			var B: Vector3 = (kemik.call() as Transform3D).origin + (UP * 0.10 if alt else Vector3.ZERO)
			var P := Z.bez3(A, A + d * 1.1 + sd * s * lerpf(1.1, 0.12, g) + UP * lerpf(0.7, 0.0, g), B - d * 1.6 - sd * s * lerpf(-0.9, 0.12, g) + UP * lerpf(0.6 if not alt else 0.3, 0.02, g), B - d * 0.09, 22)
			var a0 := atan2(-d.z, -d.x)
			var W := _sar(B, a0, 2.2 * s, 0.10 * bs * lerpf(1.9, 1.0, g), 0.095 * bs * lerpf(1.7, 1.0, g), 0.05, -0.06, 20)
			W.pop_front()
			P.append_array(W)
			return P, {"olc": 0.19, "maks": 190, "bag": kt, "uc": false, "uz": func(e): return clampf((e - 0.02 * k) / 0.30, 0.0, 1.0), "ger": func(e): return smoothstep(0.34, 0.46, e),
			"isi": func(e, z): return 1.0 * smoothstep(0.16, 0.0, absf(z - (e - 0.36) / 0.22)) + 0.2 * smoothstep(0.5, 0.1, e)})
	pj.st(tt, "bind", 4.0)
	pj.st(tt, "stun", 1.0)
	pj.every(4.0, 0.5, func(_i, _k):
		var x = VFX.canli(kt)
		var cc = VFX.canli(kc)
		if x != null and cc != null and pj.live(x):
			pj.hit(cc, x.global_position + UP, 0.8, pj.inf(cc, "kinbaku_kingusari_no_jutsu", 0.18, {"knock": 0.0, "launch": 0.0, "kind": "light"})))   # bağlanan ayakta kalır
	_ses(tt.global_position)
	pj.after(0.42, func():
		var x = VFX.canli(kt)
		if x != null:
			_ses(x.global_position, 1.2)
			for q in 2:
				I.nokta(pj, (UZ[q].call() as Transform3D).origin - d * 0.12, 0.20, PAL, 0.01, 0.04, 0.12, {"yildiz": 1.0}))
	Combat.popup_text(tt.global_position + UP * 2.6, "Altın zincirler!", Color(1, 0.85, 0.3))


# ------------------------------------------------------------------ 336 Uzumaki Fūin
static func uzumaki_uzu_fuin(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 14.0)
	if tt == null:
		return
	pj._face(c, tt)
	J.poz(pj, c, 1.0, 0.12, [J.K(0.0, 0.3, 22.9, -5.7, {"RightUpperArm": Vector3(-0.35, 0.80, 0.30), "RightLowerArm": Vector3(0.05, 0.85, 0.50)}, J.G_L, LG.SHIFT), J.K(0.12, 1.0, -14.3, 28.6, YERE_R, J.C_L, LG.LOW),
		J.K(0.70, 0.96, -11.5, 26.4, YERE_R, J.C_L, LG.LOW), J.K(1.0, 0.15, 0.0, 0.0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("seal", c.global_position, 0.8)
	var from: Vector3 = pj.gp(c.global_position + c.face_dir() * 0.5)
	var kt := [tt]
	var kc := [c]
	var yt := _yer(kt, [tt.global_position])
	var bs: float = pj.body_scale(tt)
	pj.after(0.10, func():   # avucun altından fırça izi koşar
		Y._toz(pj, from + UP * 0.1, 0.5, 0.4, UP * 0.2, Y.YER, 0.5)
		I.serit(pj, 1.5, 0.52, [Color("0C0608"), Color("1E0D0E"), Color("3A1716")], func(u: float) -> Array:
			var e := u * 1.5
			var T: Vector3 = yt.call()
			var dd := T - from
			dd.y = 0.0
			var L := maxf(0.2, dd.length() - 1.45 * bs)
			dd = dd.normalized()
			var yn := dd.cross(UP)
			var bas := smoothstep(0.75, 1.3, e)
			var o := []
			for i in 26:
				var s := lerpf(bas, minf(1.0, e / 0.34), i / 25.0)
				var p: Vector3 = from + dd * L * s + yn * 0.35 * sin(s * PI * 1.5) * s
				p.y = Game.jutsu_floor_at(p).y + 0.07
				o.append(p)
			return o, {"yer": true}))
	pj.after(0.45, func():
		var cc = VFX.canli(kc)
		var x = VFX.canli(kt)
		if cc == null or x == null or not pj.live(cc) or not pj.live(x):
			return
		var T: Vector3 = pj.gp(x.global_position)
		var w = Z.yer(pj, T, 1.65 * bs, 0.0)
		I.git(w, "ac", 0.0, 1.0, 0.34)
		I.git(w, "isi", 0.0, 1.0, 0.08, 0.32)
		I.git(w, "isi", 1.0, 0.12, 0.7, 0.42)
		I.git(w, "fade", 1.0, 0.0, 0.4, 2.45)
		I.sil(w, 2.9)
		pj.after(0.33, func():
			I.nokta(pj, T + UP * 0.12, 0.6 * bs, PAL, 0.02, 0.06, 0.25, {"yildiz": 1.0})
			_ses(T, 0.8))
		var weak: bool = not x.has_meta("boss") and float(x.get("hp")) < float(x.get("max_hp")) * 0.35 and not (x is Player)
		if weak:
			Combat.popup_text(x.global_position + UP * 2.4, "Mühürlendi!", Color(0.9, 0.85, 0.7))
			I.git(w, "don", 0.0, -1.4, 0.6, 0.0)
			var m = x.get("model")
			if m:   # beden sarmalın dönüşüne kapılıp göbeğe çekilir
				var km := [m]
				var mt: Tween = m.create_tween()
				mt.tween_method(func(u: float):
					var y = VFX.canli(km)
					if y != null:
						y.rotation.y = u * u * 9.0
						y.scale = Vector3(1.0 - 0.94 * u * u, 1.0 - 0.96 * u * u, 1.0 - 0.94 * u * u), 0.0, 1.0, 0.5)
			pj.after(0.5, func():
				var y = VFX.canli(kt)
				if y != null and pj.live(y):
					y.die({"execute": true, "attacker": VFX.canli(kc), "dmg": 9999.0, "sealed": true}))
		else:
			_kusak(pj, x, 1.6)
			pj.st(x, "sealed", 6.0)
			pj.st(x, "stun", 0.8)
			x.take_hit(pj.inf(cc, "uzumaki_uzu_fuin", 1.0, {"knock": 0.0, "launch": 0.0, "kind": "light", "chakra_drain": 40.0})))
