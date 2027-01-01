class_name AkimichiV2
## Akimichi (klan 015-018, 024, 025). Oynanış sayıları eskisiyle aynı; beden büyümesi aşama aşama, top = kendi kumaşı + dikiş + taşan saç / kuşak.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const K = preload("res://scripts/combat/fx/lib/kum_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const UP := Vector3.UP
const AKI := [Color("5D3428"), Color("C47844"), Color("F8D979")]

const KANAT_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
uniform float alt = 0.0;
instance uniform float ac = 1.0;     // kökten uca açılır
instance uniform float son = 1.2;    // damar ışığının ulaştığı uzaklık (uçtan söner)
instance uniform float fade = 1.0;
varying vec2 q;
""" + I.GUR + """
void vertex() {
	q = UV;
	float g = sin(TIME * (alt > 0.5 ? 5.2 : 4.0) - UV.x * 1.6 - alt * 0.8);
	VERTEX.z -= (0.10 + 0.26 * g) * UV.x * UV.x * 1.4;     // kök sabit, uç serbest ve gecikmeli
	VERTEX.y += 0.05 * sin(TIME * 7.0 + UV.y * 9.0) * UV.x * UV.x;
	VERTEX *= mix(0.05, 1.0, ac);
}
float dam(float x, float w) {
	return 1.0 - smoothstep(0.0, w, abs(x));
}
void fragment() {
	float n = ivn(vec3(q * vec2(5.0, 4.0), alt * 7.0));
	float kol = alt > 0.5 ? 4.0 : 6.0;
	float a = q.y * kol + (n - 0.5) * 0.35 * q.x;
	float w = 0.055 / max(q.x, 0.25);
	float v = dam(fract(a) - 0.5, w);
	float c = fract(a * 2.0) - 0.5;                          // uca doğru çatallanan ince damarlar
	v = max(v, dam(c, w * 0.8) * smoothstep(0.40, 0.55, q.x) * 0.8);
	float h = fract(q.x * (alt > 0.5 ? 3.0 : 4.0) + sin(q.y * kol * 6.283) * 0.12);
	v = max(v, dam(h - 0.5, 0.06) * 0.55 * smoothstep(0.25, 0.4, q.x));
	float ken = max(smoothstep(0.93, 0.985, q.x), max(smoothstep(0.05, 0.0, q.y), smoothstep(0.95, 1.0, q.y)));
	v = max(v, ken);
	float canli = smoothstep(son + 0.04, son - 0.16, q.x);
	vec3 zar = mix(c0, c1, smoothstep(0.1, 0.9, n * 0.5 + q.x * 0.55));
	zar = mix(zar, c2, smoothstep(0.55, 1.0, q.x) * 0.45 * canli);
	vec3 col = mix(zar, mix(c0, c2 * 1.35, canli), v);
	ALBEDO = col;
	float leke_ = smoothstep(0.62, 0.70, ivn(vec3(q * vec2(4.0, 7.0), 3.0 + alt)));   // alt kanat yer yer delik
	ALPHA = clamp(mix(0.62 + 0.15 * canli, 1.0, v) - leke_ * alt * (1.0 - v) * 0.55, 0.0, 1.0) * fade * mix(0.55, 1.0, canli) * smoothstep(0.35, 1.0, -VERTEX.z);
}
"""


const KANAT_YOL := "res://assets/fx_bl/kelebek_kanat/kelebek_kanat.glb"   # Blender: plan/blender/akimichi/kelebek_kanat.py (kendi tasarımımız)
const KANAT2_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + I.RENK + """
uniform float alt = 0.0;
instance uniform float son = 1.2;    // damar ışığının ulaştığı uzaklık (uçtan söner)
instance uniform float fade = 1.0;
varying vec2 q;
""" + I.GUR + """
void vertex() {
	q = UV;
}
float dam(float x, float w) {
	return 1.0 - smoothstep(0.0, w, abs(x));
}
void fragment() {
	float n = ivn(vec3(q * vec2(5.0, 4.0) + vec2(-TIME * 0.35, 0.0), alt * 7.0));      // zarda kökten uca akan chakra
	float kol = alt > 0.5 ? 4.0 : 6.0;
	float a = q.y * kol + (n - 0.5) * 0.35 * q.x;
	float w = 0.050 / max(q.x, 0.25);
	float v = dam(fract(a) - 0.5, w);
	float c = fract(a * 2.0) - 0.5;
	v = max(v, dam(c, w * 0.8) * smoothstep(0.40, 0.55, q.x) * 0.8);
	float h = fract(q.x * (alt > 0.5 ? 3.0 : 4.0) + sin(q.y * kol * 6.283) * 0.12);
	v = max(v, dam(h - 0.5, 0.06) * 0.5 * smoothstep(0.25, 0.4, q.x));
	float ken = max(smoothstep(0.92, 0.985, q.x), max(smoothstep(0.05, 0.0, q.y), smoothstep(0.95, 1.0, q.y)));
	v = max(v, ken);
	float canli = smoothstep(son + 0.04, son - 0.16, q.x);
	vec3 zar = mix(c0, c1, smoothstep(0.1, 0.9, n * 0.5 + q.x * 0.55));
	zar = mix(zar, c2, smoothstep(0.55, 1.0, q.x) * 0.40 * canli);
	vec3 col = mix(zar, mix(c1, c2 * 1.3, canli), v);
	ALBEDO = col;
	ALPHA = clamp(mix(0.56 + 0.18 * canli, 1.0, v), 0.0, 1.0) * fade * mix(0.5, 1.0, canli) * smoothstep(0.35, 1.0, -VERTEX.z);
}
"""


static func _kanat_mesh(sx: float, alt: bool) -> ArrayMesh:
	return I.cached("aki_kanat%d%s" % [int(sx), alt], func():
		return K.izgara(18, 34, func(u, v):
			var a: float
			var L: float
			if alt:   # kısa, üç parçalı
				a = lerpf(-1.25, 0.10, v)
				L = 1.15 * (0.60 + 0.40 * pow(absf(sin(v * PI * 3.0)), 0.55)) * (0.72 + 0.35 * sin(v * PI))
			else:     # dik ve uzun, ucu sivri
				a = lerpf(0.20, 1.36, v)
				L = 2.25 * (0.55 + 0.45 * pow(sin(PI * clampf(v * 0.62 + 0.24, 0.0, 1.0)), 2.0)) * (1.0 - 0.05 * absf(sin(v * PI * 5.0)))
			var r = 0.03 + u * L
			return Vector3(sx * cos(a) * r, sin(a) * r, 0.0)))


static func kanat_ac(n: Node3D, ad: String, a: float, b: float, sn: float, bekle := 0.0) -> void:
	if not is_instance_valid(n):
		return
	var tw = n.create_tween()
	if bekle > 0.0:
		tw.tween_interval(bekle)
	tw.tween_method(func(v: float): K.par(n, ad, v), a, b, sn).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


## Kelebek Modu chakrası (kanon: kanatlar görünür chakradır; animede erkekte mavi, kadında pembe)
static func chakra_renk(c: Node3D, alt := false) -> Array:
	var m = c.get("model") if c != null and is_instance_valid(c) else null
	var kiz: bool = m != null and m.get("look") is Dictionary and String(m.look.get("gender", "m")) == "f"
	if kiz:
		return [Color("8E1F60"), Color("F25AAE"), Color("FFD6EE")] if alt else [Color("7A1656"), Color("EC4FA6"), Color("FFCCE8")]
	return [Color("10368C"), Color("2F86F2"), Color("C6EBFF")] if alt else [Color("0C2C7E"), Color("2A7CF0"), Color("BCE6FF")]


## Kalori chakrasından iki çift kanat (Blender modeli, kendi tasarımımız): sırtta küçük belirir, açılır ('ac'), ağır ağır çırpar ('cirp');
## 'topla' ile küçük kanada sıkışır. Renk kanondan: erkekte mavi, kadında pembe chakra.
static func kanat(pj, c: Node3D, dur: float, k := 1.0) -> Node3D:
	var root = Node3D.new()
	LazyFx.g("AkijugoFXA")._on_bone(pj, c, "UpperChest", root, dur, Vector3(0, 1.35, -0.2))
	root.position += Vector3(0, 0.02, -0.10)
	root.scale = Vector3.ONE * k * clampf(I.boy(c) / 1.75, 0.6, 1.3)
	var sc: Node3D = (load(KANAT_YOL) as PackedScene).instantiate()
	sc.rotation.y = PI   # Blender önü -Z; sırt +Z tarafında kalsın
	root.add_child(sc)
	for mi in sc.find_children("*", "MeshInstance3D", true, false):
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for si in (mi as MeshInstance3D).mesh.get_surface_count():
			var alt := si == 1
			var pal: Array = chakra_renk(c, alt)
			var m = I.cached("aki_kanat2_mat%s%s" % [alt, pal[1].to_html()], func():
				var x = ShaderMaterial.new()
				x.shader = I.cached("aki_kanat2_sh", func():
					var sh = Shader.new()
					sh.code = Game.sh(KANAT2_SH)
					return sh)
				for i in 3:
					x.set_shader_parameter("c%d" % i, pal[i])
				x.set_shader_parameter("alt", 1.0 if alt else 0.0)
				return x)
			mi.set_surface_override_material(si, m)
	var ap: AnimationPlayer = sc.find_child("AnimationPlayer", true, false)
	if ap:
		if ap.has_animation("cirp"):
			ap.get_animation("cirp").loop_mode = Animation.LOOP_LINEAR
		ap.play("ac")
		ap.queue("cirp")
	root.set_meta("ap", ap)
	if dur > 1.0:
		pj.after(dur - 0.45, func():
			if is_instance_valid(root):
				kanat_ac(root, "son", 1.2, 0.0, 0.40)
				kanat_ac(root, "fade", 1.0, 0.0, 0.42))
	return root


## Kanatlar küçük kanada sıkışır (kanon) ya da yeniden açılır
static func kanat_topla(kn: Node3D, topla: bool) -> void:
	if not is_instance_valid(kn) or not kn.has_meta("ap"):
		return
	var ap = kn.get_meta("ap")
	if not is_instance_valid(ap) or not ap.has_animation("topla"):
		return
	if topla:
		ap.play("topla")
	else:
		ap.play_backwards("topla")
		ap.queue("cirp")


# ================================================================== 015 Baika no Jutsu
static func baika(pj, c: Node3D, _t: Node3D) -> void:
	var p0 = pj.gp(c.global_position)
	var f = I.yon2(c.face_dir())
	var sg = f.cross(UP)
	Sfx.play("th_growth", c.global_position, 0.8)
	if c is Player:
		c.combat.modes.set_size(3.0, 20.0)
		Buffs.add("baika", 20.0, {"melee": 1.45, "speed": 0.85, "armor": 0.85, "reach": 2.2})
		Hud.msg("Baika no Jutsu! (20 sn dev)", Color(1, 0.8, 0.5))
		var m = c.model
		var son: Vector3 = m.scale
		var ov = Y._ov(c)
		var km := [m]
		m.create_tween().tween_method(func(u: float):   # taban açılır -> pelvis yükselir -> göğüs, omuz, kol genişler
			if not is_instance_valid(km[0]):
				return
			var a = smoothstep(0.0, 0.32, u)
			var b = smoothstep(0.18, 0.72, u)
			var g = lerpf(0.36, 1.0, a) * (1.0 + 0.10 * sin(PI * smoothstep(0.1, 0.8, u)))
			km[0].scale = son * Vector3(g, lerpf(0.34, 1.0, b) * (1.0 + 0.05 * sin(PI * smoothstep(0.6, 1.0, u))), g)
			if ov != null and is_instance_valid(ov):
				var k = smoothstep(0.38, 0.75, u) * (1.0 - smoothstep(0.86, 1.0, u))
				for q in ["UpperChest", "Chest"]:
					ov.bulk[q] = 1.0 + 0.22 * k
				for q in ["LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm"]:
					ov.bulk[q] = 1.0 + 0.38 * smoothstep(0.50, 0.82, u) * (1.0 - smoothstep(0.88, 1.0, u)), 0.0, 1.0, 0.62)
		pj.after(0.66, func():
			if ov != null and is_instance_valid(ov):
				for q in ["UpperChest", "Chest", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm"]:
					ov.bulk.erase(q))
	var kc := [c]
	for s in [-1.0, 1.0]:   # tabanlar yana kayarken toprağı iter
		for k in 3:
			pj.after(k * 0.06, func(): Y._toz(pj, p0 + sg * s * (0.3 + k * 0.25) + UP * 0.25, 0.7, 0.7, sg * s * 1.0 + UP * 0.3))
	for k in 5:   # kaburgadan omuza yükselen sıcak yaylar: iki yarım, kapalı halka değil
		var a = -0.9 if k % 2 else PI - 0.9
		pj.after(0.12 + k * 0.07, func():
			var x = VFX.canli(kc)
			if x == null:
				return
			var h = I.boy(x)
			var o = x.global_position + UP * h * (0.25 + k * 0.13)
			LazyFx.g("IntonV2").yay(pj, 0.34, 0.10 * h / 1.8, AKI, func(): return o, sg, f, func(t: float):
				return [h * lerpf(0.20, 0.30, t), a + t * 1.3, a + t * 1.3 + 1.7 * sin(PI * minf(1.0, t * 1.4)), 1.0 - t]))
	pj.after(0.45, func():
		if not is_instance_valid(c):
			return
		var p = pj.gp(c.global_position)
		var h = I.boy(c)
		for s in [-1.0, 1.0]:   # iki ayrı ayak çukuru
			var ay = pj.gp(p + sg * s * 0.19 * h)
			cukur(pj, ay, 0.17 * h, f, 7.0)
			Y._tas(pj, ay, 11, 6.5, 0.15)
			for k in 5:
				var a = TAU * k / 5.0
				Y._toz(pj, ay + Vector3(cos(a), 0.3, sin(a)) * 0.7, 1.1, 0.9, Vector3(cos(a), 0.25, sin(a)) * 1.7)
		pj.hit(c, p + UP, 5.0, pj.inf(c, "baika", 1.4, {"knock": 14.0, "launch": 5.0, "kind": "heavy", "element": "doton"}))
		pj.shake(0.9)
		Sfx.play("boom", p, 0.6))


## Ayak biçimli ezik: koyu taban + kenara itilmiş toprak dudağı
static func cukur(pj, p: Vector3, r: float, f: Vector3, dur: float) -> void:
	I.leke(pj, p, r, [Color("2C1D15"), Color("4B3423"), Color("7D5E40")], 0.07, dur, 0.8, f * 0.75)
	var n = I.mi(I.cached("aki_dudak", func(): return K.izgara(40, 5, func(u, v):
		var a = u * TAU
		var r2 = 0.80 + v * 0.42 + 0.05 * sin(a * 7.0)
		return Vector3(cos(a) * r2, 0.16 * sin(PI * v) * (0.7 + 0.3 * sin(a * 5.0 + 1.0)), sin(a) * r2 * 1.55))), K.mat("tane", {}, Y.YER))
	I.koy(pj, n, p + UP * 0.02)
	n.rotation.y = atan2(f.x, f.z)
	n.scale = Vector3(r * 0.5, 0.01, r * 0.5)
	var tw = n.create_tween()
	tw.tween_property(n, "scale", Vector3.ONE * r, 0.10).set_ease(Tween.EASE_OUT)
	tw.tween_interval(dur)
	tw.tween_property(n, "scale:y", 0.01, 0.6)
	tw.tween_callback(n.queue_free)


# ================================================================== top: kapanmış beden (kumaş + dikiş + diz / kol kabarıkları + taşan saç ve kuşak)
static func top_kur(c: Node3D, r: float) -> Node3D:
	var AK = LazyFx.g("AkijugoFXA")
	var gy: Color = AK._model_col(c, "top", Color(0.55, 0.18, 0.2))
	var sac: Color = AK._model_col(c, "hair", Color(0.32, 0.18, 0.10))
	var kok = Node3D.new()
	var top = Node3D.new()
	top.name = "top"
	kok.add_child(top)
	var pal = [gy.darkened(0.55), gy, gy.lightened(0.42)]
	var gov = I.mi(I.cached("aki_top", func(): return K.izgara(52, 30, func(u, v):
		var a = -u * TAU
		var e = lerpf(-PI * 0.5, PI * 0.5, v)
		var d = Vector3(sin(e), cos(e) * cos(a), cos(e) * sin(a))   # dönme ekseni X
		var b = 1.0 - 0.035 * pow(absf(cos(a * 3.0)), 14.0) * cos(e)   # dikişte çöken kumaş
		for q in [[0.42, 0.75, 0.52], [-0.42, 0.75, 0.52], [0.62, -0.10, -0.78], [-0.62, -0.10, -0.78]]:   # iki diz, iki kol
			b += 0.085 * exp(-pow(d.distance_to(Vector3(q[0], q[1], q[2]).normalized()) / 0.36, 2.0))
		return d * b)), K.mat("yuz", {"akis": 0.0}, pal))
	gov.set_instance_shader_parameter("lob", 0.03)
	gov.set_instance_shader_parameter("yakin", 1.4)
	gov.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	gov.scale = Vector3.ONE * r
	top.add_child(gov)
	var dik = I.mat("govde", [gy.darkened(0.78), gy.darkened(0.55), gy.darkened(0.25)])   # dikiş: kumaşın kendi koyu ipi (parlamaz)
	for k in 6:   # dikiş: kesik kesik ip (dönüş hızını bunlar gösterir)
		var a = PI / 6.0 + k * PI / 3.0
		for i in 7:
			var e0 = -1.05 + i * 0.30
			var P = []
			for q in 4:
				var e = e0 + q * 0.065
				P.append(Vector3(sin(e), cos(e) * cos(a), cos(e) * sin(a)) * r * (0.995 + 0.012 * sin(PI * q / 3.0)))
			var n = I.mi(I.cached("aki_dikis%d_%d_%.2f" % [k, i, r], func(): return I.boru(P, [0.010 * r, 0.016 * r, 0.016 * r, 0.010 * r], 6)), dik)
			n.set_instance_shader_parameter("yakin", 1.4)
			top.add_child(n)
	# eksenin bir ucundan taşan kısa kalın saç tutamları (eksene doğru dışarı, dönüşün tersine hafif yatık); öbür uçta iki kuşak ucu
	var sm = I.mat("govde", [sac.darkened(0.5), sac, sac.lightened(0.4)], {"lif": 0.7})
	for k in 9:
		var a = TAU * k / 9.0 + 0.3 * sin(k * 1.7)
		var d = Vector3(0, cos(a), sin(a))
		var g = Vector3(0, -sin(a), cos(a))
		var uz = r * (0.24 + 0.08 * sin(k * 2.3))
		var o = Vector3(r * 0.80, 0, 0) + d * r * (0.30 + 0.06 * sin(k * 3.1))
		var X = Vector3(r, 0, 0)
		var P = [o, o + X * 0.10 + d * uz * 0.30, o + X * 0.19 + d * uz * 0.55 - g * uz * 0.14, o + X * 0.24 + d * uz * 0.72 - g * uz * 0.30]
		var n = I.mi(I.boru(P, [0.11 * r, 0.10 * r, 0.06 * r, 0.008], 8, 0.35), sm)
		n.set_instance_shader_parameter("yakin", 1.4)
		top.add_child(n)
	for k in 2:   # kuşak ucu: yassı iki şerit, dönerken arkada savrulur
		var a = 2.2 + k * 0.5
		var d = Vector3(0, cos(a), sin(a))
		var o = Vector3(-r * 0.92, 0, 0) + d * r * 0.18
		var P = [o, o + Vector3(-0.10 * r, 0, 0) + d * r * 0.22, o + Vector3(-0.14 * r, 0, 0) + d * r * 0.42, o + Vector3(-0.12 * r, 0, 0) + d * r * 0.58]
		var n = I.mi(I.boru(P, [0.07 * r, 0.065 * r, 0.06 * r, 0.03 * r], 6), I.mat("govde", pal))
		n.scale = Vector3(1.0, 1.0, 1.0)
		n.set_instance_shader_parameter("yakin", 1.4)
		top.add_child(n)
	return kok


static func _kapan(top: Node3D, sn := 0.16) -> void:
	top.scale = Vector3(0.45, 0.30, 0.45)
	var tw = top.create_tween()
	tw.tween_property(top, "scale", Vector3(1.08, 0.92, 1.08), sn * 0.65).set_ease(Tween.EASE_OUT)
	tw.tween_property(top, "scale", Vector3.ONE, sn * 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


static func _hiz_izi(pj, p: Vector3, d: Vector3, r: float) -> void:   # topun iki yanından akan kısa sıcak çizgiler
	for s in [-1.0, 1.0]:
		var q = p + d.cross(UP) * s * r * 0.72 + UP * randf_range(-0.5, 0.75) * r
		LazyFx.g("IntonV2").ciz(pj, q + d * 0.3, q - d * r * 1.8, 0.20, 0.11, AKI)


static func _temas(pj, g: Vector3, d: Vector3, r: float) -> void:   # kısa basık temas lekesi + iki yana toprak
	Y._ezik(pj, g, r * 0.55, 1.3, d * 0.8)
	for s in [-1.0, 1.0]:
		Y._toz(pj, g + d.cross(UP) * s * r * 0.5 - d * 0.5 + UP * 0.25, r * 0.5, 0.55, d.cross(UP) * s * 0.9 - d * 0.7 + UP * 0.35)
	Y._tas(pj, g - d * 0.6, 4, 4.5, 0.09, UP - d * 0.7)


static func _darbe(pj, p: Vector3, d: Vector3, s := 1.0) -> void:   # basılan yönde yassılan sıcak yarım yaylar
	var sg = d.cross(UP)
	Y._yay_dalga(pj, p, sg, UP, 0.4 * s, 2.0 * s, PI * 0.42, 0.26, 0.26 * s, AKI)
	Y._yay_dalga(pj, p - d * 0.3, sg, -UP, 0.3 * s, 1.5 * s, PI * 0.30, 0.22, 0.18 * s, AKI)
	I.nokta(pj, p - d * 0.4, 0.95 * s, AKI, 0.02, 0.05, 0.16, {"yildiz": 0.6})
	Y._tas(pj, pj.gp(p), int(9 * s), 6.0, 0.11, d + UP * 0.3)


# ================================================================== 016 Nikudan Sensha
static func nikudan(jt, c: Node3D, t: Node3D) -> void:
	var pj = LazyFx.g("PathJutsu").get_pinst()
	var m = jt._mult(c)
	var r := 1.6
	var kok = top_kur(c, r)
	c.add_child(kok)
	kok.position = UP * r
	var top = kok.get_node("top")
	_kapan(top)
	pj.anim(c, "crouch", 3.0)   # dizler göğse
	var kc := [c, kok, top]
	pj.after(0.05, func():
		var x = VFX.canli([kc[0]])
		if x != null and is_instance_valid(kc[1]):
			x.model.visible = false)
	Sfx.play("earth", c.global_position, 0.8)
	var hits = []
	var n = {"i": 0, "a": 0.0}
	jt._dash(c, t, 1.3, 22.0, func(pt):
		n["i"] += 1
		n["a"] -= 0.12 + 0.18 * minf(1.0, n["i"] / 30.0)
		var d = I.yon2(pt - c.global_position - UP)
		if is_instance_valid(kok):
			kok.global_rotation = Vector3(0, atan2(-d.x, -d.z), 0)
			top.rotation.x = n["a"]
		if n["i"] % 7 == 2:
			_temas(pj, pj.gp(c.global_position), d, r)
		if n["i"] % 4 == 0:
			_hiz_izi(pj, c.global_position + UP * r, d, r)
		for h in Combat.hit_sphere(c, pt, 2.2, {"dmg": 18.0 * m, "knock": 16.0, "launch": 5.0, "kind": "heavy", "hitstop": 0.06}, hits):
			hits.append(h)
			_darbe(pj, h.global_position + UP * 1.1, d), func():
		if is_instance_valid(kok):
			var g = kok.create_tween()
			g.tween_property(top, "scale", Vector3(0.5, 0.35, 0.5), 0.10).set_ease(Tween.EASE_IN)
			g.tween_callback(kok.queue_free)
		if is_instance_valid(c):
			c.model.visible = true
			var p = pj.gp(c.global_position)
			var d = I.yon2(c.face_dir())
			Y._ezik(pj, p + d * 0.5, 1.0, 2.0, d * 1.2)
			for k in 4:
				Y._toz(pj, p + d * 0.8 + d.cross(UP) * (k - 1.5) * 0.7 + UP * 0.35, 0.95, 0.75, d * 1.8 + d.cross(UP) * (k - 1.5) * 0.7 + UP * 0.4))


# ================================================================== 017 Chōdan Bakugeki
static func chodan_bakugeki(pj, c: Node3D, t: Node3D) -> void:
	# kanon: yalnız Kelebek Modu'nda — kanatlardaki chakra yumruğa toplanır; hapla girilmiş modda yumruk chakrayı tüketir
	var in_mode = (c is Player and Buffs.has("cho_modo")) or (not (c is Player) and c.get("buffs") != null and c.buffs.has("cho_modo"))
	if not in_mode:
		if c is Player:
			Hud.msg("Chōdan Bakugeki yalnız Kelebek Modu'nda (Chō Mōdo) yapılır.", Color(0.6, 0.8, 1.0))
		return
	if c is Player and Buffs.has("hap_togarashi"):
		pj.after(1.4, func():
			Buffs.remove("cho_modo")
			Hud.msg("Kanatlardaki bütün chakra yumrukta tükendi.", Color(0.6, 0.8, 1.0)))
	var at = pj.gp(Jutsu._aim_ground(c, t, 8.0, 18.0))
	var kn = c.get_meta("cho_kanat") if c.has_meta("cho_kanat") else null
	if not is_instance_valid(kn):
		kn = kanat(pj, c, 1.7)
	kanat_ac(kn, "son", 1.2, 0.10, 0.55, 0.05)   # damarlar uçtan köke söner
	kanat_topla(kn, true)                         # kanon: kanat chakrası yumruğa akarken kanatlar küçülür
	pj.after(2.4, func():
		if is_instance_valid(kn):
			kanat_ac(kn, "son", 0.10, 1.2, 0.8)
			kanat_topla(kn, false))
	pj.busy(c, 1.2)
	c.velocity.y = 16.0
	Sfx.play("th_growth", c.global_position, 1.2)
	var kc := [c]
	for k in 4:   # yumruk boğumları sırayla yanar
		pj.after(0.18 + k * 0.10, func():
			var ba = pj.bone_attach(kc[0], "RightHand") if is_instance_valid(kc[0]) else null
			if ba == null:
				return
			var n = I.mi(K.topak(k), I.mat("govde", chakra_renk(kc[0])))
			n.set_instance_shader_parameter("parla", 0.45)
			ba.add_child(n)
			n.position = Vector3((k - 1.5) * 0.026, 0.115, 0.018)
			n.scale = Vector3.ONE * 0.004
			n.create_tween().tween_property(n, "scale", Vector3.ONE * 0.021, 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			var y = I.nokta(pj, n.position, 0.17, chakra_renk(kc[0]), 0.05, 0.5, 0.3, {"yildiz": 0.7, "ana": ba})
			y.scale = Vector3.ONE * 0.17
			pj.free_after(1.15 - k * 0.10, ba))
	pj.after(0.55, func():
		if not is_instance_valid(c):
			return
		c.global_position = at + UP * 8.0
		c.velocity = Vector3(0, -40, 0)
		# anime: gerçek kol ve yumruk devleşir (kemik büyümesi)
		pj.anim(c, "throw", 1.3)
		pj._aki_arm(c, true, [1.5, 1.6, 3.0], 0.15, 0.45, 0.4, true)
		for k in 5:
			var a = TAU * k / 5.0
			var q = at + Vector3(cos(a), 0, sin(a)) * 0.8
			LazyFx.g("IntonV2").ciz(pj, q + UP * 9.0, q + UP * 1.0, 0.30, 0.13, chakra_renk(c))
		pj.after(0.25, func():
			if not is_instance_valid(c):
				return
			_yer_yar(pj, at, 6.5)
			pj.hit(c, at + UP, 9.5, pj.inf(c, "chodan_bakugeki", 2.0, {"knock": 18.0, "launch": 8.0, "kind": "heavy", "hitstop": 0.12}))
			pj.shake(1.4)
			Sfx.play("boom", at, 0.5)))


## Yeri yaran darbe: dışa kalkan toprak dilimleri, aralarında sıcak yarıklar, dışa koşan kırık yaylar
static func _yer_yar(pj, at: Vector3, r: float) -> void:
	cukur(pj, at, r * 0.38, Vector3.FORWARD, 6.0)
	for k in 11:
		var a = TAU * k / 11.0 + randf_range(-0.12, 0.12)
		var d = Vector3(cos(a), 0, sin(a))
		var L = r * randf_range(0.55, 1.0)
		var P = []
		var R = []
		for i in 7:
			var u = i / 6.0
			P.append(pj.gp(at + d * (r * 0.22 + L * u) + d.cross(UP) * sin(u * 7.0 + k) * 0.30) - at + UP * 0.05)
			R.append(0.16 * (1.0 - u) + 0.02)
		var y = I.mi(I.boru(P, R, 6, 0.4), I.mat("govde", [Color("6A2F14"), Color("E08A3A"), Color("FFF0B8")]))
		I.koy(pj, y, at)
		I.git(y, "bas", 0.0, 1.0, 0.12)
		I.git(y, "kuy", 0.0, 1.0, 0.9, 0.7 + randf() * 0.4)
		I.sil(y, 2.2)
		if k % 2 == 0:   # yandan kalkan levha
			var n = I.mi(K.topak(k % 4), K.mat("tane", {}, Y.YER))
			I.koy(pj, n, at + d * r * 0.42 - UP * 0.6)
			n.scale = Vector3(0.9, 0.42, 1.3)
			n.rotation = Vector3(0.0, atan2(d.x, d.z), 0)
			var tw = n.create_tween().set_parallel()
			tw.tween_property(n, "global_position", at + d * r * 0.50 + UP * 0.25, 0.12).set_ease(Tween.EASE_OUT)
			tw.tween_property(n, "rotation:x", -0.65, 0.14)
			tw.chain().tween_interval(3.5)
			tw.chain().tween_property(n, "global_position", at + d * r * 0.50 - UP * 1.0, 1.0)
			tw.chain().tween_callback(n.queue_free)
	for k in 3:
		var a = TAU * k / 3.0
		Y._yay_dalga(pj, at + UP * (0.25 + k * 0.12), Vector3(cos(a), 0, sin(a)), Vector3(-sin(a), 0, cos(a)), 1.0, r * (1.25 - k * 0.12), 0.85, 0.42, 0.42, AKI)
	I.nokta(pj, at + UP * 0.9, 3.4, AKI, 0.02, 0.06, 0.28, {"yildiz": 0.5})
	Y._tas(pj, at, 34, 13.0, 0.26)
	for k in 12:
		var a = TAU * k / 12.0
		Y._toz(pj, at + Vector3(cos(a), 0.2, sin(a)) * r * 0.35, 1.8, 1.2, Vector3(cos(a), 0.35, sin(a)) * 3.6)


# ================================================================== 018 Chō Mōdo
static func cho_modo(pj, c: Node3D, _t: Node3D) -> void:
	var MD = LazyFx.g("Modes")
	var D: float = MD.mode_s("cho_modo")
	var snap: Dictionary = MD.fx_begin(c)
	c.set_meta("cho_kanat", kanat(pj, c, D, 1.3))
	var fxn: Array = MD.fx_new(c, snap)
	if c is Player:
		Buffs.add("cho_modo", D, {"melee": 1.6, "speed": 1.15, "armor": 0.8, "reach": 1.6})
	elif c.has_method("add_buff"):
		c.add_buff("cho_modo", D, {"melee": 1.6, "speed": 1.15, "armor": 0.8, "reach": 1.6})
	var kr: Array = chakra_renk(c, false)
	LazyFx.g("ModlarV3").izle(pj, c, "cho_modo", "cho", "cho", D, [Color(kr[2]).lerp(Color.WHITE, 0.4), Color(kr[1])])   # hareket + ışıltı 2026-12-31 (Blender)
	# kalori (can) yanar: süre uzadı (kanon: Chōji dövüşün sonuna dek), oran düştü — toplam ~%45
	var ov = Y._ov(c)
	if ov != null and is_instance_valid(ov):
		c.create_tween().tween_method(func(k: float): _ince(ov, k), 0.0, 1.0, 0.7).set_trans(Tween.TRANS_SINE)
	MD.watch(c, "cho_modo", D, 1.0, func(_i):
		if is_instance_valid(c):
			c.hp = maxf(1.0, c.hp - c.max_hp * 0.005), func():
		MD.fx_kill(fxn)
		if ov != null and is_instance_valid(ov):
			var g = ov.create_tween()
			g.tween_method(func(k: float): _ince(ov, k), 1.0, 0.0, 0.8).set_trans(Tween.TRANS_SINE))
	var p = pj.gp(c.global_position)
	Sfx.play("th_growth", p, 1.1)
	for k in 6:   # bedenden kanat köklerine toplanan sıcak çizgiler
		var a = TAU * k / 6.0
		var q = c.global_position + UP * (0.5 + 0.12 * k) + Vector3(cos(a), 0, sin(a)) * 0.55
		LazyFx.g("IntonV2").ciz(pj, q, c.global_position + UP * 1.32 - I.yon2(c.face_dir()) * 0.12, 0.30, 0.05, chakra_renk(c), 0.15, k * 0.03)
	Y._yay_dalga(pj, p + UP * 0.15, Vector3.RIGHT, Vector3.BACK, 0.4, 3.0, 0.9, 0.40, 0.22, chakra_renk(c))
	Y._yay_dalga(pj, p + UP * 0.15, Vector3.LEFT, Vector3.FORWARD, 0.4, 3.0, 0.9, 0.40, 0.22, chakra_renk(c))
	MD.watch(c, "cho_modo", D, 0.45, func(_i):   # kanat ucundan kopan ince pullar
		if not pj.live(c):
			return
		var back = -I.yon2(c.face_dir())
		var s = 1.0 if randf() < 0.5 else -1.0
		var q = I.kemik(c, "UpperChest", 0.75) + back * randf_range(0.3, 0.8) + back.cross(UP) * s * randf_range(0.7, 1.6) + UP * randf_range(0.2, 1.6)
		I.sac(pj, I.yaprak_mesh(), chakra_renk(c), q, 2, 0.5, 1.2, 0.05, {"dus": 0.8}))
	Hud.msg("Chō Mōdo! Kalorilerin yanıyor", Color(0.6, 0.8, 1.0))


## Kalori yanmış beden (kanon: Kelebek Modu'nda kullanan incelir): bel ve göğüs kesiti daralır, kol / bacak incelir; baş ve eller aynı
static func _ince(ov, k: float) -> void:
	if not is_instance_valid(ov):
		return
	var G: Dictionary = ov.grow
	var ad := ["Spine", "Chest", "Neck", "LeftUpperArm", "RightUpperArm", "LeftUpperLeg", "RightUpperLeg"]
	if k <= 0.001:
		for b in ad:
			G.erase(b)
		return
	var kar := Vector3(1.0 - 0.22 * k, 1.0, 1.0 - 0.26 * k)
	var gog := Vector3(1.0 - 0.10 * k, 1.0, 1.0 - 0.12 * k)
	G["Spine"] = kar
	G["Chest"] = gog / kar
	G["Neck"] = Vector3.ONE / gog
	var kol := Vector3.ONE * (1.0 - 0.10 * k) / ((gog.x + gog.z) * 0.5)
	G["LeftUpperArm"] = kol
	G["RightUpperArm"] = kol
	G["LeftUpperLeg"] = Vector3(1.0 - 0.12 * k, 1.0, 1.0 - 0.12 * k)
	G["RightUpperLeg"] = G["LeftUpperLeg"]


# ================================================================== 024 Daburu Nikudan Sensha
static func daburu_nikudan_sensha(pj, c: Node3D, t: Node3D) -> void:
	const ID := "daburu_nikudan_sensha"
	var partner: Node3D = null
	var best = 21.0
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if f == c or f.is_dead() or Combat.hostile(c, f) or f is TailedBeast or f.get("team") != c.get("team"):
			continue
		var dd = f.global_position.distance_to(c.global_position)
		if dd < best:
			best = dd
			partner = f
	if partner == null:
		if c is Player:
			Hud.msg("Daburu Nikudan Sensha iki kişilik tekniktir: yakında bir ortak (takım arkadaşı, gölge klon, çağrı) olmalı.", Color(1.0, 0.7, 0.4))
		return
	pj.busy(c, 1.6)
	var tt = pj.tg(c, t, 24.0)
	var goal = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var gd = I.yon2(goal - c.global_position)
	var r := 1.6
	var users = [c, partner]
	for i in 2:
		var u: Node3D = users[i]
		var ball = top_kur(u, r)
		var top = ball.get_node("top")
		_kapan(top)
		pj.get_tree().current_scene.add_child(ball)
		var side = gd.cross(UP) * (1.0 if i == 0 else -1.0)
		var start = pj.gp(u.global_position) + UP * r
		var mid = goal + side * 1.65 + UP * r
		var dis = start.lerp(mid, 0.55) + side * 4.5   # iki yandan gelen yay
		ball.global_position = start
		if u.get("model"):
			u.model.visible = false
		var hitd = {}
		var gs = {"carp": false, "a": 0.0}
		var kb := [ball, u, top]
		pj.every(1.4, 1.0 / 30.0, func(k, kk):
			var b = VFX.canli([kb[0]])
			var x = VFX.canli([kb[1]])
			if b == null or not is_instance_valid(c):
				return
			var p: Vector3
			if kk < 0.62:
				var q = pow(minf(1.0, kk / 0.60), 1.35)
				p = start.lerp(dis, q).lerp(dis.lerp(mid, q), q)
			else:   # temastan sonra ters yönlere seker
				var q = (kk - 0.62) / 0.38
				p = mid + (side * 5.0 + gd * 1.6) * (1.0 - pow(1.0 - q, 2.0))
			var eski: Vector3 = b.global_position
			var yer = pj.gp(p)
			b.global_position = yer + UP * (r + (sin(PI * minf(1.0, (kk - 0.62) / 0.26)) * 1.3 if kk > 0.62 else 0.0))
			var v = b.global_position - eski
			v.y = 0.0
			var yn = v.normalized() if v.length() > 0.02 else gd
			b.rotation.y = atan2(-yn.x, -yn.z)
			gs["a"] -= clampf(v.length() / r, 0.12, 0.75)
			kb[2].rotation.x = gs["a"]
			if x != null:
				x.global_position = yer
			if k % 4 == 1:
				_temas(pj, yer, yn, r)
				_hiz_izi(pj, b.global_position, yn, r)
			if kk >= 0.60 and not gs["carp"]:
				gs["carp"] = true
				if i == 0:   # iki dönüş izi ortada karşılaşır
					var o = goal + UP * r
					for s in [-1.0, 1.0]:
						Y._yay_dalga(pj, o + gd.cross(UP) * s * 0.2, gd, UP, 0.5, 3.2, PI * 0.36, 0.32, 0.36, AKI)
						Y._yay_dalga(pj, o + gd.cross(UP) * s * 0.2, -gd, UP, 0.5, 3.2, PI * 0.36, 0.32, 0.36, AKI)
					I.nokta(pj, o, 2.4, AKI, 0.02, 0.05, 0.22, {"yildiz": 0.6})
					Y._tas(pj, goal, 22, 9.0, 0.18)
					cukur(pj, goal, 1.5, gd, 3.0)
					pj.shake(0.7)
					Sfx.play("hit_heavy", goal, 0.6)
			for e in pj.enemies_near(c, b.global_position, 2.2):
				if pj.live(e) and Time.get_ticks_msec() - int(hitd.get(e.get_instance_id(), 0)) > 400:
					hitd[e.get_instance_id()] = Time.get_ticks_msec()
					pj.hit(c, e.global_position + UP, e.radius + 0.4, pj.inf(c, ID, 0.6, {"knock": 6.0, "launch": 2.0, "kind": "heavy", "pierce_guard": true}))
					_darbe(pj, e.global_position + UP, yn, 0.8), func():
			var b = VFX.canli([kb[0]])
			var x = VFX.canli([kb[1]])
			if b != null:
				for k in 4:
					var a = TAU * k / 4.0
					Y._toz(pj, pj.gp(b.global_position) + Vector3(cos(a), 0.4, sin(a)) * 0.9, 1.0, 0.7, Vector3(cos(a), 0.4, sin(a)))
				b.queue_free()
			if x != null and x.get("model"):
				x.model.visible = true)
	Sfx.play("whoosh", c.global_position, 0.6)


# ================================================================== 025 Nikudan Yōyō
static func nikudan_yoyo(pj, c: Node3D, t: Node3D) -> void:
	const ID := "nikudan_yoyo"
	var tt = pj.tg(c, t, 22.0)
	pj.busy(c, 2.0)
	if tt == null:
		return
	var r := 1.75
	var ball = top_kur(c, r)
	var top = ball.get_node("top")
	_kapan(top)
	pj.get_tree().current_scene.add_child(ball)
	var home = c.global_position + UP * 2.0
	ball.global_position = home
	if c.get("model"):
		c.model.visible = false
	var kb := [ball, tt, top]
	var dr = {"u": 0.0, "a": 0.0, "yan": 1.0}
	var hed = func() -> Vector3:
		return kb[1].global_position + UP * 1.6 if is_instance_valid(kb[1]) and pj.live(kb[1]) else home
	var yer = func(u: float) -> Vector3:   # gidiş ve dönüş aynı yay
		var a = home
		var b: Vector3 = hed.call()
		var sg = I.yon2(b - a).cross(UP) * dr["yan"]
		return a.lerp(b, u) + sg * sin(PI * u) * 1.8 + UP * sin(PI * u) * 0.5
	# gölge ip: yolda gevşek dalgalanır, dönüş noktasında cetvel gibi gerilir
	I.serit(pj, 1.95, 0.30, I.GOLGE, func(_u: float) -> Array:
		if not is_instance_valid(kb[0]):
			return []
		var a = pj.gp(home) + UP * 0.12
		var b: Vector3 = kb[0].global_position
		var g = 1.0 - smoothstep(0.80, 1.0, dr["u"])
		var sg = I.yon2(b - a).cross(UP) if b.distance_to(a) > 2.2 else Vector3.RIGHT
		var o = []
		for i in 25:
			var s = i / 24.0
			o.append(a.lerp(b, s) + (sg * sin(s * 9.0 + Time.get_ticks_msec() * 0.02) * 0.45 - UP * 0.5 * sin(PI * s)) * g * sin(PI * s) + sg * dr["yan"] * sin(PI * s) * 0.9 * g)
		return o, {"mod": 1.0, "incel": 0.0})
	I.leke(pj, pj.gp(home), 1.3, I.GOLGE, 0.15, 1.8, 0.3)
	Sfx.play("th_growth", c.global_position, 0.9)
	var kos = func(u: float):
		if not is_instance_valid(kb[0]):
			return
		var e: Vector3 = kb[0].global_position
		dr["u"] = u
		var p: Vector3 = yer.call(u)
		kb[0].global_position = p
		var v = p - e
		var d = I.yon2(hed.call() - home)
		kb[0].rotation.y = atan2(-d.x, -d.z)
		dr["a"] -= signf(v.dot(d)) * minf(0.7, v.length() / r)
		kb[2].rotation.x = dr["a"]
	var tw = ball.create_tween()
	for k in 3:
		tw.tween_callback(func(): dr["yan"] = 1.0 if k % 2 == 0 else -1.0)
		tw.tween_method(kos, 0.0, 1.0, 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_callback(func():
			if is_instance_valid(kb[1]) and pj.live(kb[1]):
				var e = kb[1]
				var d = I.yon2(e.global_position - home)
				e.take_hit(pj.inf(c, ID, 0.8, {"knock": 9.0, "launch": 3.0, "kind": "heavy", "hitstop": 0.06}))
				_darbe(pj, e.global_position + UP, d, 1.1)
				Y._ezik(pj, pj.gp(e.global_position), 1.1, 2.0, d * 0.6)
				if is_instance_valid(kb[2]):   # çarpınca yassılır
					var q = kb[0].create_tween()
					q.tween_property(kb[0], "scale", Vector3(1.12, 1.12, 0.78), 0.05)
					q.tween_property(kb[0], "scale", Vector3.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
				Sfx.play("hit_heavy", e.global_position, 0.8))
		tw.tween_method(kos, 1.0, 0.0, 0.3).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_callback(func():
		if is_instance_valid(ball):
			ball.queue_free()
		if pj.live(c) and c.get("model"):
			c.model.visible = true
		for k in 5:
			var a = TAU * k / 5.0
			Y._toz(pj, pj.gp(home) + Vector3(cos(a), 0.4, sin(a)) * 0.7, 0.9, 0.7, Vector3(cos(a), 0.4, sin(a))))
