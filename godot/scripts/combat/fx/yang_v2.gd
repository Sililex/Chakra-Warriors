class_name YangV2
## Yang (708-713), Banbutsu Sōzō (714) ve Hōzuki'nin Suika + Kijō no Rōkaku'su (732-733). Oynanış sayıları eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const KumLib = preload("res://scripts/combat/fx/lib/kum_lib.gd")
const UP := Vector3.UP
const YER := [Color("4A3222"), Color("8E6A46"), Color("CDA878")]
const SU := [Color("124B70"), Color("4CB0CC"), Color("D5F8FD")]
const MUR := [Color("1B1020"), Color("33203A"), Color("6B4A5E")]

## Bedenin üstüne binen boya: mod 0 = kemerden kaburgaya yürüyen sıcak kuşak, 1 = avuçtan yayılan altın damarlar + kontur
const BEDEN_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
""" + I.RENK + """
uniform float mod_ = 0.0;
uniform float y0 = 0.0;
uniform float en = 0.12;
uniform float guc = 1.0;
uniform vec3 el = vec3(0.0);
uniform float yay = 0.0;
varying vec3 wp;
""" + I.GUR + """
float cat(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	float a = 9.0;
	float b = 9.0;
	for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
		vec3 o = vec3(float(x), float(y), float(z));
		vec3 r = o + vec3(ih(i + o), ih(i + o + 17.0), ih(i + o + 41.0)) - f;
		float d = dot(r, r);
		if (d < a) { b = a; a = d; } else if (d < b) { b = d; }
	}
	return sqrt(b) - sqrt(a);
}
void vertex() {
	VERTEX += NORMAL * 0.004;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float n = ivn(wp * 7.0 + vec3(0.0, -TIME * 1.5, 0.0));
	if (mod_ < 0.5) {
		float d = (wp.y - y0) / en + (n - 0.5) * 0.7;
		float on = smoothstep(1.0, 0.75, d) * smoothstep(-2.6, 0.9, d);
		float cz = smoothstep(0.25, 0.0, abs(d - 0.75));
		ALBEDO = mix(mix(c0, c1, smoothstep(0.0, 0.6, on)), c2 * 1.25, cz);
		ALPHA = clamp(on * 0.78 + cz * 0.4, 0.0, 0.95) * guc;
	} else {
		float d = distance(wp, el);
		float ic = smoothstep(0.0, 0.10, yay - d + (n - 0.5) * 0.18);
		float c = cat(wp * 8.5 + n * 0.5);
		float ks = ivn(wp * 5.0);   // damar yer yer incelip kopar
		float da = (1.0 - smoothstep(0.006, 0.012 + 0.055 * ks, c)) * smoothstep(0.32, 0.50, ks);
		float uc = smoothstep(0.30, 0.0, yay - d) * ic;
		float ko = smoothstep(0.52, 0.80, fr);
		ALBEDO = mix(c1, c2 * 1.35, clamp(da + uc + ko * 0.6, 0.0, 1.0));
		ALPHA = clamp(da * 0.95 + ko * 0.9 + uc * 0.35, 0.0, 1.0) * ic * guc;
	}
}
"""

## Su beden: delik (dünya noktası, yarıçap), kenarında kalın kırılma çizgisi; yuk altında beden birleşmiş
const SU_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + I.RENK + """
uniform sampler2D ekran : hint_screen_texture, repeat_disable, filter_linear;
uniform float ort = 0.0;          // 1: bedenin üstüne ince su katı
uniform vec4 delik = vec4(0.0);
uniform vec3 yon = vec3(0.0, 0.0, 1.0);
uniform float yuk = -999.0;
uniform float ust = 9999.0;       // suya dönüşün indiği yükseklik (üstü su)
uniform float alt_ = -9999.0;     // çekilirken: üstü bitti
varying vec3 wp;
""" + I.GUR + """
float dl(vec3 p) {
	vec3 k = p - delik.xyz;
	k -= yon * dot(k, yon);
	float a = atan(k.y, dot(k, cross(vec3(0.0, 1.0, 0.0), yon)));
	float r = delik.w * smoothstep(yuk - 0.10, yuk + 0.35, p.y);
	return length(k * vec3(1.0, 0.62, 1.0)) - r * (1.0 + 0.16 * sin(a * 3.0 + TIME * 9.0) + 0.08 * sin(a * 5.0 - TIME * 13.0));
}
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 nn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	w += nn * (0.012 + 0.014 * (ivn(w * 6.0 + vec3(0.0, TIME * 2.2, 0.0)) - 0.5));
	if (delik.w > 0.001) {   // iki dudak yana ve geriye açılır
		vec3 sg = cross(vec3(0.0, 1.0, 0.0), yon);
		float q = smoothstep(0.42, 0.0, dl(w)) * smoothstep(yuk - 0.10, yuk + 0.35, w.y);
		w += (sg * sign(dot(w - delik.xyz, sg)) * 0.55 - yon * 0.25) * delik.w * q;
	}
	wp = w;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
void fragment() {
	if (wp.y < ust && ort > 0.5) {
		discard;
	}
	if (wp.y > alt_ && alt_ > -9000.0) {
		discard;
	}
	float dd = 9.0;
	if (delik.w > 0.001) {
		dd = dl(wp);
		if (dd < 0.0) {
			discard;
		}
	}
	float fr = 1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0);
	float n = ivn(wp * vec3(6.0, 2.2, 6.0) + vec3(0.0, TIME * 2.4, 0.0));
	float t = ivn(wp * vec3(13.0, 3.0, 13.0) + vec3(0.0, TIME * 3.6, 0.0));
	vec3 col = mix(c0, c1, smoothstep(0.25, 0.75, n * 0.7 + (NORMAL.y * 0.5 + 0.5) * 0.4));
	col = mix(col, c2, smoothstep(0.70, 0.86, t) * 0.85);
	col = mix(col, c2, smoothstep(0.55, 0.92, fr) * 0.9);
	float ke = smoothstep(0.060, 0.040, dd);
	col = mix(col, c0 * 0.8, smoothstep(0.13, 0.065, dd) * (1.0 - ke) * 0.8);
	col = mix(col, c2 * 1.25, ke);
	if (ort < 0.5) {
		vec3 ar = texture(ekran, SCREEN_UV + NORMAL.xy * 0.045).rgb;
		col = mix(ar, col, clamp(0.62 + fr * 0.4 + ke, 0.0, 1.0));
	}
	float cz = smoothstep(0.10, 0.0, abs(wp.y - ust)) * step(ust, 9000.0);
	ALBEDO = mix(col, c2 * 1.3, cz);
	ALPHA = ort > 0.5 ? clamp(0.50 + fr * 0.4 + cz, 0.0, 0.95) : 1.0;
}
"""


static func _mal(kod: String, ad: String, pal: Array) -> ShaderMaterial:
	var m = ShaderMaterial.new()
	m.shader = I.cached("ysh_" + ad, func():
		var s = Shader.new()
		s.code = Game.sh(kod)
		return s)
	for i in 3:
		m.set_shader_parameter("c%d" % i, pal[i])
	return m


static func _parcalar(c: Node3D) -> Array:
	var m = c.get("model")
	if m == null or not is_instance_valid(m):
		return []
	return (m as Node).find_children("*", "MeshInstance3D", true, false).filter(func(x): return not x.mesh is QuadMesh)


## Bedene kat sürer; silen çağrıyı döndürür
static func _kat(c: Node3D, m: ShaderMaterial) -> Callable:
	var L = []
	for x in _parcalar(c):
		L.append([x, x.material_overlay])
		x.material_overlay = m
	return func():
		for q in L:
			if is_instance_valid(q[0]) and q[0].material_overlay == m:
				q[0].material_overlay = q[1]


static func _ov(c: Node3D):
	var m = c.get("model")
	return m.overlay if m != null and is_instance_valid(m) and m.get("overlay") != null else null


static func _toz(pj, p: Vector3, r: float, dur: float, v: Vector3, pal := YER, a := 0.7) -> void:
	var n = I.nokta(pj, p, r, pal, dur * 0.15, dur * 0.2, dur * 0.65, {"sis": 1.0, "a": a})
	n.scale = Vector3(r, r * 0.7, r) * 0.55
	var tw = n.create_tween().set_parallel()
	tw.tween_property(n, "scale", Vector3(r * 1.3, r * 0.85, r), dur).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(n, "global_position", p + v, dur).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)


static func _tas(pj, p: Vector3, n: int, hiz: float, s: float, yon := Vector3.UP) -> void:   # yerden kopan taşlar
	var T = []
	for i in n:
		var d = (Vector3(randf_range(-1, 1), randf_range(0.1, 1), randf_range(-1, 1)).normalized() + yon * 0.7).normalized()
		T.append([d * hiz * randf_range(0.4, 1.0), randf() * TAU, randf_range(0.5, 1.3) * s])
	var x = I.suru(pj, KumLib.topak(1), YER, n, 1.1, func(i: int, u: float) -> Array:
		var t = u * 1.1
		var v: Vector3 = T[i][0]
		var q = p + v * t + Vector3.DOWN * 9.0 * t * t
		q.y = maxf(q.y, p.y + T[i][2] * 0.4)
		return [Transform3D(Basis.from_euler(Vector3(T[i][1] + t * 7.0, T[i][1] * 2.0, t * 5.0)).scaled(Vector3(1, 0.7, 0.85) * T[i][2] * (1.0 - smoothstep(0.75, 1.0, u))), q), 0.5, 1.0])
	x.material_override = KumLib.mat("tane", {}, YER)


## Yerde ezik: r yarıçaplı çukur görünümü + kabaran dudak
static func _ezik(pj, p: Vector3, r: float, dur: float, uz := Vector3.ZERO) -> void:
	I.leke(pj, p, r, [Color("33231A"), Color("5A412C"), Color("7D5E40")], 0.08, dur, 0.6, uz)


static func _yay_dalga(pj, m: Vector3, u: Vector3, v: Vector3, r0: float, r1: float, a: float, sn: float, en: float, pal: Array) -> void:
	LazyFx.g("IntonV2").yay(pj, sn, en, pal, func(): return m, u, v, func(t: float):
		var k = 1.0 - pow(1.0 - t, 2.5)
		return [lerpf(r0, r1, k), -a * minf(1.0, t * 5.0), a * minf(1.0, t * 5.0), 1.0 - smoothstep(0.45, 1.0, t)])


# ================================================================== 708 Karorī Kontorōru
static func karori_kontororu(pj, c: Node3D, _t: Node3D) -> void:
	var cost = c.max_hp * 0.15
	c.hp = maxf(1.0, c.hp - cost)
	pj.chakra_gain(c, cost * 2.5)
	if c is Player:
		Buffs.add("karori", 15.0, {"jutsu": 1.15, "melee": 1.1})
	Sfx.play("th_growth", c.global_position, 0.8, 0.8)
	var h = I.boy(c)
	var m = _mal(BEDEN_SH, "beden", I.YANG)
	m.set_shader_parameter("en", 0.085 * h)
	var sil = _kat(c, m)
	var ov = _ov(c)
	var kc := [c]
	var bel = func(k: float):   # bel kesiti: üst gövde eski ölçüsünde kalır
		if is_instance_valid(ov):
			ov.grow["Spine"] = Vector3(k, 1.0, k)
			ov.grow["Chest"] = Vector3(1.0 / k, 1.0, 1.0 / k)
	var tw = c.create_tween()
	for d in 3:
		var a0 = [1.0, 1.10, 1.0][d]
		var a1 = [1.10, 1.0, 0.88][d]
		tw.tween_method(func(u: float):
			var x = VFX.canli(kc)
			if x == null:
				return
			m.set_shader_parameter("y0", x.global_position.y + h * lerpf(0.50, 0.80, u))
			m.set_shader_parameter("guc", minf(1.0, u * 6.0) * (1.0 - smoothstep(0.75, 1.0, u)))
			bel.call(lerpf(a0, a1, smoothstep(0.1, 0.8, u)) + 0.05 * sin(u * PI)), 0.0, 1.0, 0.5).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(sil)
	for k in 6:   # kaburgadan çıkan sıcak soluk
		pj.after(0.35 + k * 0.2, func():
			if pj.live(c):
				var a = randf() * TAU
				_toz(pj, c.global_position + UP * h * 0.78 + Vector3(cos(a), 0, sin(a)) * 0.22, 0.32, 0.8, Vector3(cos(a) * 0.3, 0.7, sin(a) * 0.3), I.YANG, 0.55))
	pj.after(15.0, func():
		if is_instance_valid(c) and is_instance_valid(ov):
			var g = c.create_tween()
			g.tween_method(bel, 0.88, 1.0, 0.6)
			g.tween_callback(func():
				if is_instance_valid(ov):
					ov.grow.erase("Spine")
					ov.grow.erase("Chest")))


# ================================================================== 709 Bubun Baika
static func _kas_halka(pj, c: Node3D, sn: float) -> void:   # dirsekten boğumlara yürüyen kas kabarması
	for k in 3:
		var ba = pj.bone_attach(c, "RightLowerArm")
		if ba == null:
			return
		var P = []
		var R = []
		for i in 21:
			var a = TAU * i / 20.0
			P.append(Vector3(cos(a) * 0.052, 0.0, sin(a) * 0.052))
			R.append(0.010 * (0.75 + 0.45 * absf(sin(a * 1.5 + k))))
		var n = I.mi(I.cached("kas%d" % k, func(): return I.boru(P, R, 7)), I.mat("govde", I.YANG))
		n.set_instance_shader_parameter("yakin", 0.6)
		n.set_instance_shader_parameter("parla", 0.5)
		ba.add_child(n)
		var tw = n.create_tween()
		tw.tween_interval(maxf(0.001, k * 0.07))
		tw.tween_method(func(u: float):
			n.position.y = lerpf(0.02, 0.26, u)
			n.scale = Vector3(1, 1, 1) * (0.9 + 0.35 * sin(u * PI))
			n.set_instance_shader_parameter("fade", minf(1.0, u * 8.0) * (1.0 - smoothstep(0.7, 1.0, u))), 0.0, 1.0, sn)
		tw.tween_callback(ba.queue_free)


static func bubun_baika_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	const ID := "bubun_baika_no_jutsu"
	var dur = 20.0 if c is Player else 8.0
	if c is Player:
		Buffs.add("bubun_baika", dur, {"reach": 2.6, "melee": 1.25})
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 14.0)
	pj.anim(c, "throw", 0.75)
	# dirsek arkası dar, kas gövdesi geniş; büyüme omuzdan boğumlara dalga hâlinde iner (el toplamı eskisiyle aynı: ~x12)
	pj._aki_arm(c, true, [Vector3(1.35, 1.6, 1.35), Vector3(2.15, 1.85, 2.15), Vector3(4.08, 4.0, 4.08)], 0.3, dur, 0.45, true, false, 0.35)
	Sfx.play("th_growth", c.global_position, 0.9)
	_kas_halka(pj, c, 0.34)
	pj.after(0.58, func():
		if not pj.live(c):
			return
		var hp = pj._aki_hand(c)
		var at = pj.gp(hp)
		if hp.distance_to(at) > 4.0 and pj.live(tt):
			at = pj.gp(tt.global_position)
		var d = I.yon2(at - c.global_position)
		var sg = d.cross(UP)
		_ezik(pj, at, 1.9, 5.0)
		for k in 4:   # dört boğum izi öne düşer
			_ezik(pj, at + d * 1.25 + sg * (k - 1.5) * 0.62, 0.46, 5.0)
		for k in 3:
			_yay_dalga(pj, at + UP * (0.25 + k * 0.28), d, sg, 0.8, 4.6 - k * 0.7, 1.15 - k * 0.2, 0.36, 0.42 - k * 0.09, I.YANG)
		_tas(pj, at + UP * 0.2, 26, 9.0, 0.16)
		for k in 8:
			var a = TAU * k / 8.0
			_toz(pj, at + Vector3(cos(a), 0.3, sin(a)) * 1.3, 1.25, 0.95, Vector3(cos(a) * 1.8, 0.7, sin(a) * 1.8))
		pj.hit(c, at + UP, 3.6, pj.inf(c, ID, 1.6, {"knock": 10.0, "launch": 2.0, "kind": "heavy", "hitstop": 0.08}))
		pj.shake(0.7)
		Sfx.play("boom", at, 0.7))


# ================================================================== 710 Rikudō no Yō no Chikara
static func rikudo_no_yo_no_chikara(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.0)
	var m = _mal(BEDEN_SH, "beden", [Color("8A4E14"), Color("F0B23C"), Color("FFF0B8")])
	m.set_shader_parameter("mod_", 1.0)
	var kc := [c]
	var avuc = func() -> Vector3:
		var x = VFX.canli(kc)
		return I.kemik(x, "RightHand", 0.62) if x != null else Vector3.ZERO
	# avuçta küçük altın disk: kalın kenar + dolu göbek
	var ba = pj.bone_attach(c, "RightHand")
	var disk: Node3D = null
	if ba:
		disk = Node3D.new()
		ba.add_child(disk)
		disk.position = Vector3(0, 0.085, 0.045)
		var P = []
		var R = []
		for i in 25:
			var a = TAU * i / 24.0
			P.append(Vector3(cos(a), sin(a), 0) * 0.052)
			R.append(0.0085)
		var pal = [Color("B06A18"), Color("F6BC44"), Color("FFF3C4")]
		var hk = I.mi(I.cached("yang_disk", func(): return I.boru(P, R, 8)), I.mat("govde", pal))
		hk.set_instance_shader_parameter("yakin", 0.5)
		disk.add_child(hk)
		var gb = I.mi(KumLib.topak(0), I.mat("govde", pal))
		gb.scale = Vector3(0.026, 0.026, 0.012)
		gb.set_instance_shader_parameter("yakin", 0.5)
		gb.set_instance_shader_parameter("parla", 0.8)
		disk.add_child(gb)
		disk.scale = Vector3.ONE * 0.01
		var dt = disk.create_tween()
		dt.tween_property(disk, "scale", Vector3.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		dt.parallel().tween_property(disk, "rotation:z", TAU * 2.0, 2.1)
	var sil = _kat(c, m)
	var tw = c.create_tween()
	var kur = func(v: float):
		m.set_shader_parameter("el", avuc.call())
		m.set_shader_parameter("yay", v)
	tw.tween_method(kur, 0.0, 0.42, 0.40).set_trans(Tween.TRANS_SINE)   # ince damarlar avuçtan kola
	tw.tween_method(kur, 0.42, 2.3, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)   # temas: eksik kontur tamamlanır
	tw.tween_method(kur, 2.3, 2.3, 0.35)
	tw.tween_method(kur, 2.3, 0.12, 0.60).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)   # ışık en son avuçta kalır
	tw.tween_method(kur, 0.12, 0.0, 0.25)
	tw.tween_callback(func():
		sil.call()
		if is_instance_valid(ba):
			var kp = disk.create_tween()
			kp.tween_property(disk, "scale", Vector3.ONE * 0.01, 0.25).set_ease(Tween.EASE_IN)
			kp.tween_callback(ba.queue_free))
	pj.after(0.4, func():
		if not pj.live(c):
			return
		I.nokta(pj, avuc.call(), 0.42, I.YANG, 0.04, 0.08, 0.35)
		pj.heal(c, c.max_hp * 0.7)
		if c is Player:
			Buffs.add("rikudo_yo", 6.0, {"armor": 0.4, "_name": "Yang Gücü", "_desc": "yaşam enerjisi: hasar azalır"}))
	Sfx.play("heal", c.global_position, 0.7)


# ================================================================== 711 Nikudan Hari Sensha
static func _ip(r: float, k: int) -> ArrayMesh:   # topu çapraz saran kapalı ip
	return I.cached("hari_ip%d" % k, func():
		var ax = Basis(Vector3.BACK, [0.0, 1.05, -1.05, 0.52, -0.52][k]) * Basis(Vector3.RIGHT, 0.12 * k)
		var P = []
		var R = []
		for i in 45:
			var a = TAU * i / 44.0
			P.append(ax * Vector3(0, cos(a), sin(a)) * r * 1.012)
			R.append(0.052 + 0.010 * sin(i * 2.9))
		return I.boru(P, R, 7))


static func nikudan_hari_sensha(pj, c: Node3D, t: Node3D) -> void:
	const ID := "nikudan_hari_sensha"
	var AK = LazyFx.g("AkijugoFXA")
	var gy: Color = AK._model_col(c, "top", Color(0.55, 0.18, 0.2))
	var r := 1.6
	var kok = Node3D.new()
	c.add_child(kok)
	kok.position = Vector3(0, r, 0)
	var top = Node3D.new()
	kok.add_child(top)
	var gov = I.mi(I.cached("hari_top", func():
		var s = SphereMesh.new()
		s.radius = 1.0
		s.height = 2.0
		s.radial_segments = 56
		s.rings = 32
		return KumLib.izgara(48, 28, func(u, v):   # ip aralarında kabaran kumaş
			var a = -u * TAU
			var e = lerpf(-PI * 0.5, PI * 0.5, v)
			return Vector3(cos(e) * cos(a), sin(e), cos(e) * sin(a)) * (1.0 + 0.035 * absf(sin(a * 3.0)) * cos(e)))), KumLib.mat("yuz", {"akis": 0.0}, [gy.darkened(0.55), gy, gy.lightened(0.45)]))
	gov.set_instance_shader_parameter("lob", 0.05)
	gov.set_instance_shader_parameter("yakin", 1.4)
	gov.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	gov.scale = Vector3.ONE * r
	top.add_child(gov)
	for k in 5:
		var n = I.mi(_ip(r, k), I.mat("govde", [Color("5D3428"), Color("B58A54"), Color("F0D9A2")], {"lif": 0.6}))
		top.add_child(n)
		I.git(n, "bas", 0.0, 1.0, 0.16, k * 0.03)   # ipler çapraz sarılır
	var uc = []
	for k in 18:   # ip düğümlerine takılı kunailer: önce yüzeye yatık, hızlanınca dışarı açılır
		var a = TAU * k / 6.0 + int(k / 6) * 0.5
		var ax = Basis(Vector3.BACK, [0.0, 1.05, -1.05][int(k / 6)]) * Basis(Vector3.RIGHT, 0.12 * int(k / 6))
		var d: Vector3 = ax * Vector3(0, cos(a), sin(a))
		var teg: Vector3 = ax * Vector3(0, -sin(a), cos(a))
		var pv = Node3D.new()
		top.add_child(pv)
		pv.position = d * r * 1.03
		var kn: Node3D = (load("res://assets/weapons_bl/kunai.glb") as PackedScene).instantiate()   # oyunun kendi kunaisi
		kn.rotation.y = PI   # namlu -Z
		kn.scale = Vector3.ONE * 2.6
		kn.position = Vector3(0, 0, -0.12)
		pv.add_child(kn)
		uc.append([pv, d, teg])
	var ac = func(u: float):
		for q in uc:
			if is_instance_valid(q[0]):
				var y: Vector3 = (q[2] as Vector3).slerp(q[1], u).normalized()
				q[0].basis = Basis.looking_at(y, (q[2] as Vector3).cross(q[1]).normalized())
				q[0].position = q[1] * r * (1.03 + 0.10 * u)
	ac.call(0.0)
	top.scale = Vector3.ONE * 0.35
	top.create_tween().tween_property(top, "scale", Vector3.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var at = kok.create_tween()
	at.tween_interval(0.22)
	at.tween_method(ac, 0.0, 1.0, 0.28).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	c.model.visible = false
	var kd := [c, kok, top]
	kok.create_tween().tween_method(func(u: float):
		if is_instance_valid(kd[0]) and is_instance_valid(kd[1]) and is_instance_valid(kd[2]):
			kd[1].global_rotation = Vector3(0, atan2(-kd[0].face_dir().x, -kd[0].face_dir().z), 0)
			var v: Vector3 = kd[0].velocity if "velocity" in kd[0] else Vector3.ZERO
			if Vector2(v.x, v.z).length() > 1.0:
				var q = I.yon2(v)
				kd[1].global_rotation = Vector3(0, atan2(-q.x, -q.z), 0)
			kd[2].rotation.x = -30.0 * (u * u * 0.7 + u * 0.3), 0.0, 1.0, 1.8)
	var last = {}
	var n = {"i": 0}
	Jutsu._dash(c, t, 1.6, 24.0, func(pt):
		n["i"] += 1
		var g = pj.gp(c.global_position)
		var d = I.yon2(c.velocity if "velocity" in c and Vector2(c.velocity.x, c.velocity.z).length() > 1.0 else c.face_dir())
		if n["i"] % 4 == 0:
			_ezik(pj, g, 0.75, 2.5, d * 1.6)
			for s in [-1.0, 1.0]:   # kunailerin iki yanda söktüğü toprak
				_toz(pj, g + d.cross(UP) * s * 0.7 - d * 0.6 + UP * 0.3, 0.85, 0.7, d.cross(UP) * s * 0.9 - d * 0.6 + UP * 0.5)
			_tas(pj, g - d * 0.8, 7, 6.0, 0.09, UP - d * 0.6)
		for e in pj.enemies_near(c, pt, 2.4):
			if not last.has(e.get_instance_id()):   # hedef başına tek, tam darbe
				last[e.get_instance_id()] = true
				var dv = I.yon2(e.global_position - c.global_position)
				var p = e.global_position + UP
				for k in 5:   # yırtık çizgileri
					var q = p + Vector3(0, (k - 2) * 0.24, 0) + dv.cross(UP) * randf_range(-0.2, 0.2)
					LazyFx.g("IntonV2").ciz(pj, q - dv.cross(UP) * 0.7 - UP * 0.25, q + dv.cross(UP) * 0.7 + UP * 0.25, 0.22, 0.10, I.YANG, 0.0, k * 0.02)
				_yay_dalga(pj, p, dv.cross(UP), UP, 0.5, 2.3, PI, 0.28, 0.30, I.YANG)
				_tas(pj, pj.gp(p), 10, 6.0, 0.10, dv)
				pj.hit(c, p, 1.0, pj.inf(c, ID, 2.0, {"knock": 9.0, "launch": 3.0, "kind": "heavy", "bleed": 3.0})), func():
		if is_instance_valid(kok):
			var g = kok.create_tween()
			g.tween_property(top, "scale", Vector3.ONE * 0.3, 0.10).set_ease(Tween.EASE_IN)
			g.tween_callback(kok.queue_free)
		if is_instance_valid(c):
			c.model.visible = true
			var g2 = pj.gp(c.global_position)
			for k in 5:
				var a = TAU * k / 5.0
				_toz(pj, g2 + Vector3(cos(a), 0.4, sin(a)) * 0.8, 0.9, 0.7, Vector3(cos(a), 0.4, sin(a)) * 1.1))
	Sfx.play("earth", c.global_position, 0.8)


# ================================================================== 712 Chō Baika
static func cho_baika_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "cho_baika_no_jutsu"
	var p0 = pj.gp(c.global_position)
	var f = I.yon2(c.face_dir())
	var sg = f.cross(UP)
	Sfx.play("th_growth", c.global_position, 0.6)
	if not c is Player:   # düşmanda beden boyu değişmiyordu (eski kural): yalnız kilitlenen tabanlar ve yükselen sıcaklık
		for s in [-1.0, 1.0]:
			_ezik(pj, p0 + sg * s * 0.25, 0.5, 2.0, f * 0.5)
		for k in 6:
			var a = TAU * k / 6.0
			_toz(pj, p0 + Vector3(cos(a), 0.4, sin(a)) * 0.8, 1.0, 0.9, Vector3(cos(a), 0.6, sin(a)), I.YANG, 0.5)
		return
	c.combat.modes.set_size(7.0, 15.0)
	Buffs.add("cho_baika", 15.0, {"melee": 1.8, "speed": 0.8, "armor": 0.75, "reach": 3.6})
	# beden iki dayanışta büyür; tabanlar yere kilitli
	var m = c.model
	var son: Vector3 = m.scale
	var tw = m.create_tween()
	tw.tween_method(func(v: float): m.scale = son * v, 0.16, 0.42, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_method(func(v: float): m.scale = son * v, 0.42, 1.0, 0.48).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	for s in [-1.0, 1.0]:
		var ay = p0 + sg * s * 1.05
		_ezik(pj, ay, 1.35, 7.0, f * 0.7)
		pj.after(0.26, func(): _tas(pj, ay, 16, 9.0, 0.26))
	# omuzların gölgesi bedenden kameraya doğru uzar ve onu geçer
	var cam = pj.get_viewport().get_camera_3d()
	var kd = I.yon2(cam.global_position - p0) if cam != null else -f
	var gl = I.leke(pj, p0 + kd * 2.0 + UP * 0.05, 1.0, MUR, 0.05, 0.95, 0.5)
	gl.set_instance_shader_parameter("fade", 0.62)
	gl.rotation.y = atan2(kd.x, kd.z)
	var gt = gl.create_tween().set_parallel()
	gt.tween_property(gl, "scale", Vector3(9.0, 1.0, 17.0), 0.72).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	gt.tween_property(gl, "global_position", p0 + kd * 13.0 + UP * 0.10, 0.72).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	pj.after(0.62, func():
		for k in 14:
			var a = TAU * k / 14.0
			_toz(pj, p0 + Vector3(cos(a), 0, sin(a)) * 3.0 + UP * 0.9, 2.8, 1.3, Vector3(cos(a), 0.15, sin(a)) * 4.5)
		pj.shake(0.6))
	var kc := [c]
	var ad := [1.0]
	pj.every(15.0, 0.9, func(_i, _k):
		var x: Node3D = VFX.canli(kc)
		if x == null:
			return
		var p = pj.gp(x.global_position)
		if Vector2(x.velocity.x, x.velocity.z).length() > 1.0:
			var d = I.yon2(x.velocity)
			ad[0] = -ad[0]
			var ay = p + d.cross(UP) * ad[0] * 1.1
			_ezik(pj, ay, 1.3, 4.0, d * 0.7)
			_tas(pj, ay, 9, 6.0, 0.20)
			for k in 7:
				var a = TAU * k / 7.0
				_toz(pj, ay + Vector3(cos(a), 0.3, sin(a)) * 1.6, 1.6, 0.9, Vector3(cos(a), 0.2, sin(a)) * 2.4)
			pj.hit(x, p + UP, 8.0, pj.inf(x, ID, 0.5, {"knock": 8.0, "launch": 3.0, "kind": "heavy"}))
			pj.shake(0.35), Callable())
	Hud.msg("Chō Baika! (15 sn dağ gibi)", Color(1, 0.8, 0.5))


# ================================================================== 713 Chōharite
## Önce avuç topuğu iner, geride kalan parmaklar sonra kapanır
static func choharite(pj, c: Node3D, t: Node3D) -> void:
	const ID := "choharite"
	var d = pj.fwd(c, t)
	pj.busy(c, 1.0)
	var _tt = pj.tg(c, t, 10.0)
	pj.anim(c, "hook", 0.85)
	pj._aki_arm(c, true, [Vector3(1.25, 1.4, 1.25), Vector3(1.9, 1.7, 1.9), 3.8], 0.28, 0.6, 0.4, false, true, 0.3)
	Sfx.play("th_growth", c.global_position, 1.0, 0.8)
	_kas_halka(pj, c, 0.28)
	var ov = _ov(c)
	pj.after(0.42, func():
		if not pj.live(c):
			return
		var hp = pj._aki_hand(c)
		var g = pj.gp(c.global_position)
		var sg = d.cross(UP)
		# topuk: tek kalın basınç hilali
		_yay_dalga(pj, Vector3(hp.x, hp.y, hp.z) - d * 0.6, d, sg, 0.6, 5.2, 0.95, 0.34, 0.95, I.YANG)
		_yay_dalga(pj, Vector3(hp.x, hp.y, hp.z) - d * 0.6, d, UP, 0.5, 2.6, 0.9, 0.26, 0.42, I.YANG)
		_ezik(pj, g + d * 2.6, 1.7, 3.0, d * 0.4)
		for k in 9:
			var a = lerpf(-1.3, 1.3, k / 8.0)
			var v = d.rotated(UP, a)
			_toz(pj, g + v * 2.2 + UP * 0.5, 1.35, 0.9, v * 3.4 + UP * 0.5)
		_tas(pj, g + d * 2.4, 18, 8.0, 0.13, d)
		for e in pj.enemies_near(c, c.global_position, 6.0):
			var to = e.global_position - c.global_position
			to.y = 0.0
			if to.length() < 0.5 or to.normalized().dot(d) > -0.15:   # önündeki yarım daire
				pj.hit(c, e.global_position + UP, e.radius + 0.3, pj.inf(c, ID, 1.3, {"knock": 14.0, "launch": 0.0, "kind": "heavy", "hitstop": 0.1}))
		pj.shake(0.6)
		Sfx.play("boom", c.global_position, 1.1)
		pj.after(0.08, func():   # parmaklar kapanır: dört ince hava çizgisi arkadan yetişir
			if not is_instance_valid(c):
				return
			if is_instance_valid(ov) and ov.fist.has("Right"):
				c.create_tween().tween_method(func(v: float):
					if is_instance_valid(ov) and ov.fist.has("Right"):
						ov.fist["Right"] = v, -1.0, 0.62, 0.13)
			for k in 4:
				_yay_dalga(pj, hp - d * 0.5 + UP * (0.55 - k * 0.36), d, sg, 0.9, 3.7 - k * 0.2, 0.62, 0.26, 0.13, I.YANG)))


# ================================================================== 714 Banbutsu Sōzō
static func _halka_cizgi(r: float, y: float, kal: float) -> ArrayMesh:
	var P = []
	var R = []
	for i in 29:
		var a = TAU * i / 28.0
		P.append(Vector3(cos(a) * r, y, sin(a) * r * 0.8))
		R.append(kal * (0.65 + 0.35 * sin(i * 1.7)))
	return I.boru(P, R, 6)


## Eller arasındaki boşluğa koyu kontur çizilir, içinden aydınlık katlar yükselir; ayak gölgesi oturunca taslak çekilir
static func banbutsu_sozo_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.6)
	var f = pj.fwd(c, t)
	var at: Vector3 = pj.gp(c.global_position + f * 3.0)
	var core_p := at + UP * 1.2
	var KON = [Color("120C18"), Color("241A2C"), Color("4C3A50")]
	var KAT = [Color("C79A54"), Color("F4DDA4"), Color("FFFBEA")]
	var kc := [c]
	var orta = func() -> Vector3:
		var x = VFX.canli(kc)
		return (I.kemik(x, "LeftHand", 0.6) + I.kemik(x, "RightHand", 0.6)) * 0.5 + x.face_dir() * 0.18 if x != null else core_p
	# yumurta biçimli boşluğun konturu: dikey üç koyu çizgi + iki kuşak
	var bos = Node3D.new()
	I.koy(pj, bos, orta.call())
	var cz = []
	for k in 3:
		var P = []
		var R = []
		for i in 27:
			var a = TAU * i / 26.0
			var e = Vector3(sin(a) * 0.62, cos(a) * (1.0 if cos(a) > 0 else 0.85), 0).rotated(UP, PI * k / 3.0)
			P.append(e)
			R.append(0.026 * (0.6 + 0.4 * sin(i * 1.3 + k)))
		var n = I.mi(I.boru(P, R, 6), I.mat("govde", KON))
		n.set_instance_shader_parameter("yakin", 0.6)
		bos.add_child(n)
		I.git(n, "bas", 0.0, 1.0, 0.42, k * 0.10)
		cz.append(n)
	bos.scale = Vector3.ONE * 0.24
	var kat = []
	for k in 7:   # içeride alttan yukarı dizilen aydınlık malzeme katları
		var y = -0.72 + k * 0.24
		var r = 0.55 * sqrt(maxf(0.05, 1.0 - y * y * 0.95))
		var n = I.mi(KumLib.topak(k % 4), I.mat("govde", [KAT[0], KAT[0].lerp(KAT[1], 0.25 + k * 0.12), KAT[1].lerp(KAT[2], k / 6.0)]))
		n.set_instance_shader_parameter("yakin", 0.6)
		bos.add_child(n)
		n.position = Vector3(0, -0.8, 0)
		n.scale = Vector3(0.01, 0.01, 0.01)
		var tw = n.create_tween()
		tw.tween_interval(0.45 + k * 0.10)
		tw.tween_property(n, "scale", Vector3(r, 0.15, r * 0.92), 0.20).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(n, "position", Vector3(0, y, 0), 0.20).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		kat.append(n)
	var bt = bos.create_tween()
	bt.tween_method(func(_v: float): bos.global_position = orta.call(), 0.0, 1.0, 0.9)   # ellerin arasında durur
	bt.tween_property(bos, "global_position", core_p, 0.42).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	bt.parallel().tween_property(bos, "scale", Vector3.ONE * 1.05, 0.55).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	bt.parallel().tween_property(bos, "rotation:y", 1.4, 0.7)
	pj.after(1.6, func():
		if not is_instance_valid(bos):
			return
		if not pj.live(c):
			bos.queue_free()
			return
		var pool = []
		for cid in Contracts.DEFS:
			var tiers: Dictionary = Contracts.DEFS[cid]["tiers"]
			for tk in tiers:
				var sd: Dictionary = tiers[tk]
				if String(sd.get("role", "")) != "staff" and float(sd.get("h", 2.0)) <= 12.0:
					pool.append([cid, int(tk), sd])
		if pool.is_empty():
			bos.queue_free()
			return
		var pick = pool.pick_random()
		var sm = Summon.new()
		sm.contract = pick[0]
		sm.tier = pick[1]
		sm.def = pick[2]
		sm.owner_f = c
		sm.team = c.team
		pj.get_tree().current_scene.add_child(sm)
		var g = pj.gp(core_p)
		sm.global_position = g
		sm.facing = c.facing if c.get("facing") != null else 0.0
		sm.say("...", 1.5)
		var h = float(pick[2].get("h", 2.0))
		Combat.popup_text(core_p + UP * 1.5, "Yaratıldı: %s" % String(pick[2].get("name", "")), Color(0.6, 1.0, 0.65))
		# taslak varlığın boyuna büyür; katlar beden olur
		var tw = bos.create_tween()
		tw.tween_property(bos, "scale", Vector3(h * 0.62, h * 0.56, h * 0.62), 0.30).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(bos, "global_position", g + UP * h * 0.50, 0.30)
		for k in kat.size():
			I.git(kat[k], "fade", 1.0, 0.0, 0.30, 0.10 + k * 0.05)
		for k in 4:   # çevrede yükselen kesit halkaları
			var n = I.mi(_halka_cizgi(h * 0.40, 0.0, 0.022 * maxf(1.0, h * 0.4)), I.mat("govde", KON))
			I.koy(pj, n, g + UP * 0.05)
			I.git(n, "bas", 0.0, 1.0, 0.18, k * 0.05)
			n.create_tween().tween_property(n, "global_position", g + UP * h * (0.15 + k * 0.24), 0.32).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			I.git(n, "kuy", 0.0, 1.0, 0.22, 0.62 + (3 - k) * 0.05)
			I.sil(n, 1.1)
		var md = sm.get("model")
		if md is Node3D:   # beden tabandan yukarı kat kat dolar
			var s0: Vector3 = md.scale
			md.scale = Vector3(s0.x * 0.9, s0.y * 0.04, s0.z * 0.9)
			md.create_tween().tween_property(md, "scale", s0, 0.42).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		I.leke(pj, g, h * 0.55, MUR, 0.40, 0.75, 0.5)   # ayak gölgesi oturur
		for n in cz:   # ... sonra taslak çizgileri çekilir
			I.git(n, "kuy", 0.0, 1.0, 0.32, 0.50)
		I.sil(bos, 1.0))
	Sfx.play("genjutsu", c.global_position, 0.6)


# ================================================================== 732 Suika
static func suika(_j, c: Node3D, _t: Node3D) -> void:
	if c is Player:
		Buffs.add("suika", 15.0, {"_desc": "Hafif darbeler içinden geçer (chakra yer), ağır darbe yarı hasar; Raiton 2x hasar ve bedeni dağıtır"})
		Hud.msg("Suika no Jutsu: 15 sn hafif darbeler içinden geçer (chakra harcar). Raiton'a karşı çok zayıf!", Color(0.5, 0.75, 1))
	else:
		c.set_meta("suika_until", Time.get_ticks_msec() / 1000.0 + 15.0)
	su_beden(c, 15.0)
	Sfx.play("water", c.global_position, 1.2)


static func _acik(c: Node3D) -> bool:
	if c is Player:
		return Buffs.has("suika")
	return c.has_meta("suika_until") and float(c.get_meta("suika_until")) > Time.get_ticks_msec() / 1000.0


static func su_beden(c: Node3D, dur: float) -> void:
	var pj = PathJutsu.get_pinst()
	var h = I.boy(c)
	var m = _mal(SU_SH, "su", SU)
	m.set_shader_parameter("ort", 1.0)
	var sil = _kat(c, m)
	var kc := [c]
	c.create_tween().tween_method(func(u: float):   # baştan ayağa suya döner
		m.set_shader_parameter("ust", c.global_position.y + h * lerpf(1.15, -0.1, u) if u < 1.0 else -9999.0), 0.0, 1.0, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_golcuk(pj, c, 0.9)
	var bitti := [false]
	var coz = func():
		if bitti[0]:
			return
		bitti[0] = true
		var x = VFX.canli(kc)
		if x == null or not x.is_inside_tree():
			sil.call()
			return
		_golcuk(pj, x, 1.1)
		var tw = x.create_tween()
		tw.tween_method(func(u: float): m.set_shader_parameter("alt_", x.global_position.y + h * lerpf(1.15, -0.1, u)), 0.0, 1.0, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_callback(sil)
	pj.every(dur, 0.12, func(i, _k):
		var x = VFX.canli(kc)
		if x == null or bitti[0]:
			return
		if i > 3 and not _acik(x):   # raiton / chakra bitişi: su hemen çekilir
			coz.call()
			return
		if i % 3 == 0:
			_damla(pj, x.global_position + Vector3(randf_range(-0.2, 0.2), h * randf_range(0.35, 0.8), randf_range(-0.2, 0.2)), 2, 0.4), coz)


static func _golcuk(pj, c: Node3D, r: float) -> void:
	I.leke(pj, pj.gp(c.global_position), r, SU, 0.3, 1.3, 0.8)


static func _damla(pj, p: Vector3, n: int, hiz: float, yon := Vector3.DOWN) -> void:
	var T = []
	for i in n:
		T.append([p + Vector3(randf_range(-0.08, 0.08), randf_range(-0.08, 0.08), randf_range(-0.08, 0.08)), (yon + Vector3(randf_range(-0.5, 0.5), randf_range(-0.2, 0.4), randf_range(-0.5, 0.5))) * hiz * randf_range(0.5, 1.2), randf_range(0.6, 1.3)])
	var x = I.suru(pj, KumLib.topak(0), SU, n, 0.6, func(i: int, u: float) -> Array:
		var t = u * 0.6
		var v: Vector3 = T[i][1] + Vector3.DOWN * 9.0 * t
		var q: Vector3 = T[i][0] + T[i][1] * t + Vector3.DOWN * 4.5 * t * t
		var y = v.normalized() if v.length() > 0.1 else Vector3.DOWN
		var b = Basis(Quaternion(Vector3.DOWN, y)) if y.dot(UP) < 0.999 else Basis.IDENTITY
		return [Transform3D(b * Basis.from_scale(Vector3(0.022, 0.045, 0.022) * T[i][2] * (1.0 - smoothstep(0.7, 1.0, u))), q), 0.8, 1.0])
	x.material_override = I.mat("govde", SU)
	x.set_instance_shader_parameter("yakin", 0.4)


## Darbe bedeni deler: iki su dudağı açılır, kenarda kalın kırılma çizgisi, altta çekilen damlalar; ayaktan omza birleşir
static func delik(c: Node3D) -> void:
	if c == null or not is_instance_valid(c) or not c.is_inside_tree() or c.has_meta("su_delik"):
		return
	var L = []
	var m = _mal(SU_SH, "su", SU)
	for x in _parcalar(c):
		if x.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			continue
		L.append([x, x.material_override, x.material_overlay])
	if L.is_empty():
		return
	c.set_meta("su_delik", true)
	var pj = PathJutsu.get_pinst()
	var at = (c.get_meta("hit_by") as WeakRef).get_ref() if c.has_meta("hit_by") else null
	var d = I.yon2(at.global_position - c.global_position) if at is Node3D and at != c else c.face_dir()
	var h = I.boy(c)
	var ye = Vector3(randf_range(-0.05, 0.05), h * randf_range(0.62, 0.74), 0)
	for q in L:
		q[0].material_override = m
		q[0].material_overlay = null
	m.set_shader_parameter("yon", d)
	var kc := [c]
	var kur = func(r: float, y: float):
		var x = VFX.canli(kc)
		if x != null:
			var p = x.global_position + ye
			m.set_shader_parameter("delik", Vector4(p.x, p.y, p.z, r))
			m.set_shader_parameter("yuk", x.global_position.y + y)
	kur.call(0.001, -1.0)
	var tw = c.create_tween()
	tw.tween_method(func(u: float): kur.call(0.29 * h / 1.8 * u, -1.0), 0.0, 1.0, 0.07).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.12)
	tw.tween_method(func(u: float): kur.call(0.29 * h / 1.8, lerpf(0.0, h * 1.15, u)), 0.0, 1.0, 0.36).set_trans(Tween.TRANS_SINE)
	tw.finished.connect(func():
		for q in L:
			if is_instance_valid(q[0]) and q[0].material_override == m:
				q[0].material_override = q[1]
				q[0].material_overlay = q[2]
		if is_instance_valid(c):
			c.remove_meta("su_delik"))
	var p = c.global_position + ye
	_damla(pj, p - d * 0.25, 14, 3.2, -d + UP * 0.2)
	for k in 4:   # deliğin altından aşağı çekilen damlalar
		pj.after(0.05 + k * 0.06, func():
			if is_instance_valid(c):
				_damla(pj, c.global_position + ye - UP * 0.24, 4, 0.3))


# ================================================================== 733 Magen: Kijō no Rōkaku
static func _kabuk() -> ArrayMesh:   # ışınsal oluklu tek kapak: menteşe arkada (z=+1), ağız önde
	return I.cached("istiridye", func():
		return KumLib.izgara(60, 20, func(u, v):
			var a = lerpf(-1.62, 1.62, u)
			var ol = 0.045 * absf(sin(a * 9.0)) * v
			var r = v * (1.55 + 0.10 * cos(a * 9.0) * v)
			return Vector3(sin(a) * r * 1.05, 0.62 * sin(PI * pow(v, 0.75) * 0.86) * (1.0 - 0.18 * absf(a)) + ol, 0.85 - cos(a) * r)))


static func magen_kijo_no_rokaku(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.9)
	pj.anim(c, "seal", 1.0)
	var at = pj.gp(c.global_position - c.face_dir() * 3.0)
	# vurulabilir dev istiridye (kanon: yanılsamayı bitirmenin tek yolu istiridyeyi yenmek)
	var units = ClanConstruct.spawn(c, "clam", 1, Jutsu._jd("magen_kijo_no_rokaku"))
	var clam = units[0] if units is Array and not units.is_empty() else null
	var ust: Node3D = null
	var on = c.face_dir()
	if clam:
		clam.global_position = at
		clam.life = 14.5
		for x in (clam as Node).find_children("*", "MeshInstance3D", true, false):
			x.visible = false
		var kok = Node3D.new()
		clam.add_child(kok)
		kok.global_basis = Basis.looking_at(on, UP)
		var KP = [Color("3E4B5C"), Color("8FA3AE"), Color("E6EEF0")]
		var mt = KumLib.mat("yuz", {"akis": 0.0}, KP)
		var alt = I.mi(_kabuk(), mt)
		alt.scale = Vector3(1, -0.75, 1)
		alt.position = Vector3(0, 0.46, 0)
		kok.add_child(alt)
		ust = Node3D.new()
		kok.add_child(ust)
		ust.position = Vector3(0, 0.50, 0.85)
		var uk = I.mi(_kabuk(), mt)
		uk.position = Vector3(0, 0, -0.85)
		uk.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		ust.add_child(uk)
		var et = I.mi(KumLib.topak(2), I.mat("govde", [Color("8C5560"), Color("D9A3A2"), Color("F8DFD6")]))   # içteki et
		et.scale = Vector3(1.05, 0.16, 0.95)
		et.position = Vector3(0, 0.48, -0.05)
		kok.add_child(et)
		kok.scale = Vector3.ONE * 0.2
		kok.create_tween().tween_property(kok, "scale", Vector3.ONE * 1.12, 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		var tw = Game.safe_loops(ust.create_tween())
		tw.tween_property(ust, "rotation:x", 0.40, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_interval(0.9)
		tw.tween_property(ust, "rotation:x", 0.14, 0.6).set_trans(Tween.TRANS_SINE)
	I.leke(pj, at, 2.0, SU, 0.3, 13.5, 0.8)
	var dur = 14.0
	Sfx.play("th_steam", at, 0.8)
	var BUHAR = [Color("8FB6C8"), Color("CFE6EE"), Color("F5FCFF")]
	var buhar = func(s: float):   # kabuk aralığından yalnız yatay çıkar
		for k in 3:
			var d = on.rotated(UP, randf_range(-1.15, 1.15))
			_toz(pj, at + d * 1.25 + UP * 0.58, 1.15 * s, 2.0, d * randf_range(3.0, 5.0) * s + UP * 0.12, BUHAR, 0.55)
	for k in 5:
		pj.after(k * 0.10, func(): buhar.call(1.2))
	var mirages = []
	for k in 3:
		var a = TAU * k / 3.0
		var q = pj.gp(c.global_position + Vector3(cos(a), 0, sin(a)) * 4.5)
		var dc = pj.decoy(c, q, dur)
		if dc:
			dc.set_meta("no_smoke", true)
			mirages.append(dc)
			_serap(pj, dc)
	var ended = {"v": false}
	var end_fx = func(broken: bool):
		if ended["v"]:
			return
		ended["v"] = true
		for m in mirages:
			if is_instance_valid(m):
				for k in 3:
					_toz(pj, m.global_position + UP * (0.4 + k * 0.5), 0.9, 0.9, Vector3(randf_range(-0.8, 0.8), 0.2, randf_range(-0.8, 0.8)), BUHAR, 0.6)
				m.queue_free()
		if broken:
			Combat.popup_text(at + UP * 2.0, "İstiridye düştü: yanılsama bozuldu!", Color(0.8, 0.9, 1.0))
		elif is_instance_valid(clam) and not clam.dead:
			buhar.call(1.0)
			clam.vanish()
	var c_kutu := [c]
	var clam_kutu := [clam]
	pj.every(dur, 0.4, func(i, _k):
		var clam_can = VFX.canli(clam_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if ended["v"]:
			return
		if clam_can == null or not is_instance_valid(clam_can) or clam_can.dead:
			end_fx.call(true)
			return
		buhar.call(1.0)
		for e in pj.enemies_near(c_can, c_can.global_position, 14.0):
			if i % 3 == 0:
				pj.st(e, "slow", 1.4)
				if randf() < 0.3:
					pj.st(e, "fear", 0.8)   # seraplar arasında yön şaşar
		if not pj.live(c_can):
			end_fx.call(false), func():
		end_fx.call(false))


## Serap katları: kopyanın iki soluk katı bakış açısı değiştikçe yana kayar
static func _serap(pj, dc: Node3D) -> void:
	pj.after(0.10, func():
		if not is_instance_valid(dc):
			return
		var katlar = []
		for k in 2:
			var g = I.kopya(pj, dc, SU, {"fade": 0.42 - k * 0.12, "govde": 0.35, "kenar": 0.9})
			g.reparent(dc)
			katlar.append(g)
		var kd := [dc]
		var tm := Timer.new()
		tm.wait_time = 0.03
		tm.autostart = true
		dc.add_child(tm)
		tm.timeout.connect(func():
			var x = VFX.canli(kd)
			var cam = x.get_viewport().get_camera_3d() if x != null and x.is_inside_tree() else null
			if cam == null:
				return
			var b = cam.global_position - x.global_position
			var ac = atan2(b.x, b.z)
			var sag = cam.global_basis.x
			for k in 2:
				if is_instance_valid(katlar[k]):
					katlar[k].global_position = x.global_position + sag * sin(ac * 4.0 + k * 1.3) * (0.30 + k * 0.32) + UP * (0.04 + 0.05 * k)
					I.kop(katlar[k], "taban", katlar[k].global_position)))
