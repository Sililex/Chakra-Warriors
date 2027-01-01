class_name YilanYoluV2B
## Efsane Yolu: Yılan, beden ve mühür teknikleri (007, 009, 011, 012, 013, 019-025). Hasar, süre, menzil eskisiyle aynı.

const I = preload("res://scripts/combat/fx/lib/inton_lib.gd")
const Y = preload("res://scripts/combat/fx/yang_v2.gd")
const J = preload("res://scripts/combat/fx/jugo_v2.gd")
const J3 = preload("res://scripts/combat/fx/jugo_v3.gd")
const H = preload("res://scripts/combat/fx/hiden_v2.gd")
const A = preload("res://scripts/combat/fx/yilan_yolu_v2.gd")
const IK = preload("res://scripts/combat/fx/lib/ikiz_lib.gd")
const YS = preload("res://scripts/combat/fx/lib/yilan_suru.gd")
const KUM = preload("res://scripts/combat/fx/lib/kum_lib.gd")
const LG = preload("res://scripts/combat/style_legs.gd")
const UP := Vector3.UP
const MOR := YS.MOR
const TEN := [Color("9C8A8C"), Color("DDCFC4"), Color("FFF6E8")]
const MIDE := [Color("3A0C1E"), Color("8E2F48"), Color("E59A98")]


static func _golge(kod: String, ad: String, pal: Array) -> ShaderMaterial:
	var ms := ShaderMaterial.new()
	ms.shader = I.cached("yyb_sh_" + ad, func():
		var s := Shader.new()
		s.code = Game.sh(kod)
		return s)
	for i in 3:
		ms.set_shader_parameter("c%d" % i, pal[i])
	return ms


static func _kare() -> Mesh:
	return I.cached("yyb_kare", func():
		var q := QuadMesh.new()
		q.size = Vector2(2, 2)
		return q)


# ------------------------------------------------------------------ 007 Gogyō Fūin
const KILIT_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
uniform float don = 0.0;
uniform float ac = 0.0;      // kolların açılması
uniform float son = 0.0;     // son kolun içe kapanması
uniform float coz = 0.0;
""" + I.GUR + """
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float n = ivn(vec3(p * 5.0, 1.0));
	r += (n - 0.5) * 0.03;
	float a = atan(p.y, p.x) + don;
	float m = 1.0;
	for (int i = 0; i < 5; i++) {
		float kap = i == 4 ? son : 1.0;
		float a0 = float(i) * 1.25664;
		float s = clamp((r - 0.22) / 0.62, 0.0, 1.0);
		float bk = a0 + s * 1.55 * mix(0.35, 1.0, kap) + (1.0 - kap) * 0.5;      // kıvrılan kol
		float da = mod(a - bk + 3.14159, 6.28318) - 3.14159;
		float en = mix(0.105, 0.012, smoothstep(0.35, 1.0, s)) * (0.8 + 0.5 * n);
		float d = abs(da) * r - en;
		d = max(d, 0.20 - r);
		d = max(d, r - mix(0.25, 0.86, ac));
		vec2 uc = vec2(cos(a0 + 1.05), sin(a0 + 1.05)) * 0.60;                      // kol koynundaki kancalı damla
		vec2 q = vec2(cos(a), sin(a)) * r;
		float dm = max(length(q - uc) - 0.085 * ac, -(length(q - uc * 0.93 - vec2(-uc.y, uc.x) * 0.10) - 0.075));
		m = min(m, min(d, dm));
	}
	m = min(m, abs(r - 0.17) - 0.030);
	m = min(m, length(p) - 0.055);
	if (m > 0.022 || n < coz * 1.2) { discard; }
	vec3 c = mix(c0 * 0.7, c0, n);
	c = mix(c, c1, smoothstep(-0.030, -0.004, m) * 0.75);
	c = mix(c, c2, smoothstep(0.004, 0.018, m) * (0.55 + 0.45 * sin(r * 9.0 - TIME * 2.6)));
	ALBEDO = c;
	ALPHA = 1.0 - smoothstep(0.010, 0.022, m);
}
"""
const ELEMENT := [Color("E8703A"), Color("54A6D8"), Color("B88A5A"), Color("F2E27A"), Color("9FE0C0")]


static func gogyo_fuin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 9.0)
	if tt == null:
		Hud.msg("Gogyō Fūin: hedef en fazla 9 metrede olmalı", Color(0.85, 0.75, 1.0))
		return
	pj.busy(c, 0.8)
	var kal := {"RightUpperArm": Vector3(-0.45, -0.25, 0.50), "RightLowerArm": Vector3(-0.05, 0.92, 0.38)}
	J.poz(pj, c, 1.15, 0.47, [J.K(0.0, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT), J.K(0.12, 0.18, -14, -2, kal, J.G_L, LG.FIGHT), J.K(0.32, 0.24, -26, 4, J.C_R, J.G_L, LG.FIGHT), J.K(0.46, 0.46, 24, 16, J.V_R, J.C_L, LG.STEPIN),
		J.K(0.80, 0.44, 20, 14, J.V_R, J.C_L, LG.STEPIN), J.K(1.15, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	# beş parmak ucunda beş ayrı mürekkep kıvrımı
	var kc := [c]
	var bs: float = pj.body_scale(c)
	var PR := ["RightThumbDistal", "RightIndexDistal", "RightMiddleDistal", "RightRingDistal", "RightLittleDistal"]
	var el_: Callable = J.kon(pj, c, "RightHand", 1.0)
	var KP := []
	for a in PR:
		KP.append(J.kon(pj, c, a, 1.0))
	for k in 5:
		var pal := [MOR[0], (MOR[1] as Color).lerp(ELEMENT[k], 0.62), (MOR[2] as Color).lerp(ELEMENT[k], 0.25)]
		J3.hortum(pj, 0.60, func(el: float) -> Array:
			var u := smoothstep(0.03 * k, 0.03 * k + 0.13, el)
			if u < 0.03 or VFX.canli(kc) == null:
				return []
			var p: Vector3 = (KP[k].call() as Transform3D).origin
			var h: Vector3 = (el_.call() as Transform3D).origin
			var y := (p - h).normalized()
			var x := y.cross(Vector3(0.2, 0.3, 0.9)).normalized()
			var z := x.cross(y)
			var bas := smoothstep(0.40, 0.48, el)
			var o := []
			for i in 13:   # parmak ucunda açılan küçük sarmal
				var s := i / 12.0
				var ac := s * 5.4 * u + el * 5.0
				var rr := (0.012 + 0.030 * s) * bs * (1.0 - 0.6 * bas)
				o.append(p + y * (0.022 + 0.050 * s * u) * bs + (x * cos(ac) + z * sin(ac)) * rr)
			return o, func(s: float): return 0.0085 * bs * (1.0 - s * 0.75), func(_e: float, _s: float): return 0.0, func(el: float): return 1.0 - smoothstep(0.47, 0.56, el), pal)
	Sfx.play("th_ink", c.global_position, 1.2, 0.8)
	pj.after(0.35, func():
		if not pj.live(tt) or not pj.live(c):
			return
		c.global_position = pj.gp(tt.global_position - (tt.global_position - c.global_position).normalized() * (tt.radius + 0.9))
		if c is Player:
			c.combat.face_to(tt)
		pj.after(0.12, func():
			if not pj.live(tt) or not pj.live(c):
				return
			var belly: Vector3 = tt.global_position + UP * tt.height * 0.5
			var dn: Vector3 = (tt.global_position - c.global_position) * Vector3(1, 0, 1)
			dn = dn.normalized() if dn.length() > 0.01 else c.face_dir()
			pj.hit(c, belly, tt.radius + 0.5, pj.inf(c, "gogyo_fuin", 0.9, {"knock": 7.0, "kind": "heavy", "hitstop": 0.12}))
			_kilit(pj, tt, 12.0)
			for k in 5:
				var a := k * TAU / 5.0 + 0.3
				var v := dn.cross(UP) * cos(a) + UP * sin(a)
				LazyFx.g("IntonV2").ciz(pj, belly - dn * 0.2 + v * 0.14, belly - dn * 0.32 + v * 0.52, 0.22, 0.045, [MOR[0], ELEMENT[k], MOR[2]], 0.12, 0.0)
			Combat.popup_text(belly + UP * 1.2, "Beş Element Mühürü: chakra kilitlendi!", Color(0.85, 0.65, 1.0))
			Sfx.play("th_palm", belly, 0.9)
			Sfx.play("seal", belly, 0.8)))


static func _kilit(pj, tt: Node3D, dur: float) -> void:
	pj.st(tt, "sealed", dur)
	Combat.popup_text(tt.global_position + UP * (tt.height + 1.0), "Chakra noktaları kapandı!", Color(0.85, 0.55, 1.0))
	var bs: float = pj.body_scale(tt)
	var ms := _golge(KILIT_SH, "kilit", MOR)
	var n := I.mi(_kare(), ms)
	var fl := H.on_yerel(tt, "Spine")
	J.bagla(pj, tt, "Spine", n, dur + 0.9, func(b: Transform3D, el: float) -> Transform3D:
		ms.set_shader_parameter("ac", smoothstep(0.0, 0.16, el))
		ms.set_shader_parameter("don", PI * (1.0 - pow(1.0 - clampf(el / 0.65, 0.0, 1.0), 3.0)))
		ms.set_shader_parameter("son", smoothstep(0.45, 0.65, el))   # son kol içe kapanır: kilit
		ms.set_shader_parameter("coz", smoothstep(dur, dur + 0.8, el))
		var f: Vector3 = (b.basis.orthonormalized() * fl).normalized()
		var y := b.basis.y.normalized()
		f = (f - y * f.dot(y)).normalized()
		var s := (0.250 + 0.06 * (1.0 - smoothstep(0.0, 0.18, el))) * bs
		return Transform3D(Basis(y.cross(f) * s, y * s, f * s), b.origin + y * 0.02 * bs + f * 0.165 * bs))
	pj.after(0.62, func():
		if pj.live(tt):
			Sfx.play("click", tt.global_position, 0.7))
	var kt := [tt]
	pj.after(dur + 0.1, func():
		var x = VFX.canli(kt)
		if x != null:
			I.sac(pj, I.kiymik_mesh(), MOR, x.global_position + UP * I.boy(x) * 0.56 + x.face_dir() * 0.2, 9, 0.8, 0.8, 0.06, {"dus": 2.0, "r": 0.12}))


# ------------------------------------------------------------------ bedene giyilen desenler (009, 012, 013)
const BEDEN := ["Head", "UpperChest", "RightUpperArm", "RightLowerArm", "LeftUpperArm", "LeftLowerArm"]
const YOL := """
uniform mat4 k[6];
varying vec3 wp;
varying vec3 wn;
// bedende mühürden uzaklık (0 boyun .. 1 bilek) ve o parçanın düz (boy, çevre) koordinatı
bool yol(vec3 w, out float u, out vec2 q, out float par) {
	for (int i = 3; i > 0; i -= 2) {
		for (int s = 0; s < 2; s++) {
			vec3 b = (k[(i == 3 ? 3 : 2) + s * 2] * vec4(w, 1.0)).xyz;
			if (length(b.xz) < 0.105 && b.y > (i == 3 ? 0.0 : 0.015) && b.y < 0.30) {
				u = (i == 3 ? 0.62 : 0.27) + b.y / 0.26 * 0.36;
				q = vec2(b.y + (i == 3 ? 0.26 : 0.0), atan(b.x, b.z) * 0.050);
				par = i == 3 ? 3.0 : 2.0;
				return true;
			}
		}
	}
	vec3 h = (k[0] * vec4(w, 1.0)).xyz;
	if (abs(h.x) < 0.15 && h.y > -0.075 && h.y < 0.20 && abs(h.z) < 0.17) {
		u = 0.20 + (h.y + 0.07) * 2.4 + max(0.0, 0.07 - h.x) * 1.8;
		q = vec2(h.y * 0.9, atan(h.x, h.z) * 0.085);
		par = 0.0;
		return true;
	}
	vec3 g = (k[1] * vec4(w, 1.0)).xyz;
	if (abs(g.x) < 0.26 && g.y > -0.34 && g.y < 0.22 && abs(g.z) < 0.24) {
		vec3 m = g - vec3(0.055, 0.115, 0.0);
		u = length(m) * 1.05;
		q = vec2(length(m), atan(m.x, -m.y) * 0.16);
		par = 1.0;
		return true;
	}
	return false;
}
"""
const JUIN_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
uniform float bas = 0.0;
uniform float kap = 0.0;
uniform float kor = 0.0;
""" + I.GUR + YOL + """
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float dal(vec2 q, float f) {        // dalgalı ana dal + dibe dönük ters kancalar
	q.y += sin(q.x * 21.0) * 0.010 + sin(q.x * 47.0 + 1.0) * 0.004;
	float ko = floor(q.y / f + 0.5);
	float y = q.y - ko * f;
	float x = q.x + ko * 0.041;
	float d = abs(y) - (0.0052 + 0.0030 * sin(x * 60.0));
	float cx = x / 0.075;
	float s = mod(floor(cx), 2.0) * 2.0 - 1.0;
	vec2 c = vec2((fract(cx) - 0.55) * 0.075, y * s - 0.0165);
	float r = length(c);
	float a = atan(c.y, c.x);
	float kn = abs(r - 0.0150) - 0.0058 * smoothstep(-3.0, 1.2, a) * step(-1.9, a) + 0.0002;
	if (a < -1.9 || a > 2.2) { kn = 1.0; }
	return min(d, kn);
}
void fragment() {
	float u; vec2 q; float par;
	if (!yol(wp, u, q, par)) { discard; }
	if (par < 0.5) {                                                         // yüzde yalnız çene ve sol yanak: saç boyanmaz
		vec3 y = (k[0] * vec4(wp, 1.0)).xyz;
		if (y.y > 0.040 || y.z < -0.01) { discard; }
	}
	float n = ivn(wp * 22.0);
	float d = dal(q, par > 1.5 ? 0.105 : (par < 0.5 ? 0.150 : 0.175)) + (n - 0.5) * 0.0035;
	vec3 g = (k[1] * vec4(wp, 1.0)).xyz - vec3(0.055, 0.115, 0.0);
	float muh = length(g) - 0.030;                                         // boyundaki üç virgüllü mühür
	float sinir = min(bas * 1.45, (1.0 - kap) * 1.35);
	d = max(d, (u + (n - 0.5) * 0.10 - sinir) * 0.05);
	if (d > 0.0035) { discard; }
	float ke = smoothstep(-0.0040, -0.0005, d);
	float na = 0.5 + 0.5 * sin(u * 7.0 - TIME * 3.1);                       // yalnız kenar nabız atar
	vec3 c = c0 * 0.22;
	c = mix(c, c1, ke * (0.20 + 0.55 * na * na));
	float uc = smoothstep(0.16, 0.0, sinir - u) * step(bas, 0.98) * (1.0 - kap);   // koşan uç kor
	c = mix(c, vec3(1.0, 0.42, 0.12), max(uc * ke, kor * smoothstep(0.10, 0.0, muh) * ke));
	ALBEDO = c;
	ALPHA = 0.94 * (1.0 - smoothstep(0.0005, 0.0035, d));
}
"""
const PUL_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
uniform float bas = 0.0;
uniform float kap = 0.0;
uniform float vur = -1.0;     // saldırıda bileğe koşan parıltı
""" + I.GUR + YOL + """
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; }
void fragment() {
	float u; vec2 q; float par;
	if (!yol(wp, u, q, par)) { discard; }
	if (par < 0.5 && q.x > 0.02) { discard; }                               // yüz açık, yalnız çene altı ve boyun
	float ban = fract(q.y / (par > 1.5 ? 0.314 : 0.62) + q.x * (par > 1.5 ? 2.1 : 1.3) + 0.15);
	float ke = min(ban, 0.66 - ban);                                        // omuzdan ele çapraz inen pul kuşağı
	vec2 g = vec2(q.x / 0.026, q.y / 0.024);
	g.x += mod(floor(g.y), 2.0) * 0.5;
	vec2 id = floor(g);
	vec2 f = fract(g) - vec2(0.5, 0.5);
	float d = length(vec2(f.x * 0.95 + abs(f.y) * 0.35, f.y)) - 0.46;       // damla biçimli iri pul
	float h = ih(vec3(id, par));
	if (d > 0.0 || ke < 0.03 + 0.09 * h) { discard; }
	float sir = u + h * 0.16;
	if (sir > bas * 1.5) { discard; }
	float mat_ = smoothstep(sir - 0.10, sir + 0.05, kap * 1.5);             // bitişte sırayla matlaşır, sonra düşer
	if (kap * 1.5 > sir + 0.28) { discard; }
	float is = clamp(dot(normalize(wn), normalize(vec3(0.45, 0.80, 0.40))) * 0.5 + 0.5, 0.0, 1.0);
	float t = is * 0.7 + f.x * 0.45 + (h - 0.5) * 0.22;
	vec3 c = mix(c0, c1, smoothstep(0.10, 0.32, t));
	c = mix(c, c2, smoothstep(0.42, 0.72, t));
	c = mix(c, vec3(0.86, 0.74, 0.98), smoothstep(0.25, 0.0, abs(t - 0.40)) * 0.35);   // sedef
	c = mix(c, c0, smoothstep(-0.10, -0.01, d) * 0.75);
	c = mix(c, vec3(1.0), smoothstep(0.10, 0.0, abs(u - vur)) * 0.8);
	c = mix(c, vec3(0.42, 0.40, 0.44), mat_ * 0.8);
	ALBEDO = c;
	ALPHA = 1.0;
}
"""


## Desen bedende kaldıkça kemiklere oturur; acik() bitince geri toplanır. her(el, ms): kare başı ek iş
static func _giy(pj, c: Node3D, ms: ShaderMaterial, dur: float, ac: float, kp: float, acik: Callable, her := Callable()) -> void:
	var sil: Callable = Y._kat(c, ms)
	var mdl = c.get("model")
	if mdl == null or mdl.get("skel") == null:
		sil.call()
		return
	var kem: Callable = H._kemikler(pj, c, BEDEN, dur + kp + 1.0)
	var t0 := Combat.saat_ms()
	var bit := [-1.0]
	var dug := Node.new()
	mdl.add_child(dug)
	var kd := [dug]
	var tw = Game.safe_loops(dug.create_tween())
	tw.tween_callback(func():
		var el := (Combat.saat_ms() - t0) / 1000.0
		ms.set_shader_parameter("k", kem.call())
		if bit[0] < 0.0 and el > 0.3 and (not acik.call() or el > dur):
			bit[0] = el
		var kk: float = 0.0 if bit[0] < 0.0 else (el - bit[0]) / kp
		ms.set_shader_parameter("bas", clampf(el / ac, 0.0, 1.0))
		ms.set_shader_parameter("kap", clampf(kk, 0.0, 1.0))
		if her.is_valid():
			her.call(el, ms)
		if kk >= 1.0:
			sil.call()
			var x = VFX.canli(kd)
			if x != null:
				x.queue_free())
	tw.tween_interval(1.0 / 60.0)


static func _acik(c: Node3D, buf: String, meta_: String) -> Callable:
	var kc := [c]
	return func() -> bool:
		var x = VFX.canli(kc)
		if x == null or x.is_dead():
			return false
		if x is Player:
			return Buffs.has(buf)
		return x.has_meta(meta_) and Game.now() < float(x.get_meta(meta_)) if meta_ != "" else (x.get("buffs") != null and x.buffs.has(buf))


# ------------------------------------------------------------------ 009 Ten no Juin: Ichi no Dankai
static func ten_no_juin(pj, c: Node3D, _t: Node3D) -> void:
	if c.has_meta("fuja_until") and Time.get_ticks_msec() < int(c.get_meta("fuja_until")):   # Fūja Hōin bastırdı
		if c is Player:
			Hud.msg("Lanet mührü Fūja Hōin ile bastırılmış — şimdilik uyanmıyor.", Color(0.85, 0.3, 0.3))
		return
	for st in ["juin1_until", "juin2_until"]:
		if c.has_meta(st) and Game.now() < float(c.get_meta(st)):
			if c is Player:
				Hud.msg("Lanetli mühür zaten uyanık.", Color(0.8, 0.55, 0.95))
			return
	var dur: float = LazyFx.g("Modes").mode_s("juin1")
	c.set_meta("juin1_until", Game.now() + dur)
	var kc1 := [c]
	pj.after(LazyFx.g("JuinGorunum").ac(pj, c, 4), func():   # boynundaki mührü tutup doğrulur (Blender)
		var x = VFX.canli(kc1)
		if x != null and not x.is_dead():
			LazyFx.g("JuinGorunum").patla(x, 0.8, 0.8))
	_giy(pj, c, _golge(JUIN_SH, "juin", MOR), dur, 1.05, 0.7, _acik(c, "juin1", "juin1_until"), func(el: float, ms: ShaderMaterial): ms.set_shader_parameter("kor", 1.0 - smoothstep(0.5, 1.2, el)))
	Sfx.play("genjutsu", c.global_position, 0.5)
	Sfx.play("heartbeat", c.global_position, 0.8, 0.8)
	if c is Player:
		Buffs.add("juin1", dur, {"melee": 1.15, "jutsu": 1.12, "speed": 1.07, "_desc": "her sn canın %0.2'si erir"})
		Hud.msg("Lanetli mühür uyandı: güç akıyor... ama bedel ağır.", Color(0.8, 0.55, 0.95))
	elif c.has_method("add_buff"):   # bedeli ödeyen NPC gücünü de alır (oyuncuyla aynı)
		c.add_buff("juin1", dur, {"melee": 1.15, "jutsu": 1.12, "speed": 1.07})
	LazyFx.g("Modes").watch(c, "juin1", dur, 1.0, func(_i):
		if is_instance_valid(c) and c.hp > c.max_hp * 0.15 and (not c is Player or Buffs.has("juin1")):
			c.hp -= c.max_hp * 0.002
		elif c is Player:
			Buffs.remove("juin1"), Callable())


# ------------------------------------------------------------------ 011 Orochimaru-Ryū no Kawarimi
const KABUK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.2);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.8);
uniform vec3 taban = vec3(0.0);
uniform vec3 on_ = vec3(0.0, 0.0, 1.0);
uniform float boy = 1.7;
uniform float ac = 0.0;       // yarığın açılması: ağızdan başlar
uniform float cok = 0.0;      // yassılma
uniform float yan = 1.0;
uniform float coz = 0.0;
varying vec3 lp;
varying float kv;
""" + I.GUR + """
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - taban;
	vec3 sg = normalize(cross(vec3(0.0, 1.0, 0.0), on_));
	lp = vec3(dot(w, sg), w.y, dot(w, on_));
	float ag = 1.0 - smoothstep(0.0, 0.95, abs(lp.y / boy - 0.88) * (1.0 - 0.75 * ac));
	float k = ac * ag * smoothstep(-0.16, 0.14, lp.z);                     // önden iki yana kıvrılır, sırt dikişi menteşe
	kv = k;
	float a = yan * k * 1.9;
	vec2 m = vec2(yan * 0.02, -0.13);
	vec2 q = vec2(lp.x, lp.z) - m;
	q = vec2(q.x * cos(a) + q.y * sin(a), -q.x * sin(a) + q.y * cos(a)) + m;
	q.x += yan * k * 0.10;
	float h = lp.y / boy;
	float yy = lp.y * mix(1.0, 0.05, cok) + 0.10 * cok * sin(h * 9.0) * (1.0 - cok * 0.6);
	q.y += cok * (1.0 - cok) * h * 0.9 + cok * h * 0.55;                      // öne katlanarak yığılır
	q.x += cok * yan * 0.12 * sin(h * 5.0);
	vec3 r = sg * q.x + vec3(0.0, yy + 0.01, 0.0) + on_ * q.y;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(r + taban, 1.0)).xyz;
}
void fragment() {
	if (lp.x * yan < -0.004) { discard; }
	float n = ivn(lp * 9.0);
	float n2 = ivn(lp * vec3(26.0, 8.0, 26.0));
	if (n < coz * 1.15) { discard; }
	vec2 g = vec2(lp.x * 1.3 + lp.z, lp.y) * 26.0;
	g.x += mod(floor(g.y), 2.0) * 0.5;
	vec2 f = fract(g) - 0.5;
	float pul = smoothstep(0.62, 0.40, abs(f.x) + abs(f.y));                // kuru deride kalan pul izi
	float is = clamp(dot((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz * (FRONT_FACING ? 1.0 : -1.0), normalize(vec3(0.45, 0.8, 0.4))) * 0.5 + 0.5, 0.0, 1.0);
	float t = is * 0.75 + n2 * 0.25 + pul * 0.10 - 0.05;
	vec3 c = mix(c0, c1, smoothstep(0.22, 0.45, t));
	c = mix(c, c2, smoothstep(0.62, 0.86, t));
	if (!FRONT_FACING) { c = mix(c0, c1, 0.55) * 0.85; }
	float kn = smoothstep(0.022, 0.0, abs(lp.x)) * step(0.02, kv);
	c = mix(c, c2 * 1.1, max(kn, smoothstep(coz * 1.15 + 0.06, coz * 1.15, n) * step(0.001, coz)) * 0.8);
	ALBEDO = c;
}
"""


static func _kabuk(pj, c: Node3D, f: Vector3, bekle: float) -> void:   # eski deri: yarılır, iki yana kıvrılır, çöker, kâğıt gibi parçalanır
	var ilk = I.kopya(pj, c, TEN)
	var p: Vector3 = c.global_position
	var iki = I.cogalt(pj, ilk, p, TEN)
	for q in 2:
		var root: Node3D = [ilk, iki][q]
		var ms := _golge(KABUK_SH, "kabuk", TEN)
		ms.set_shader_parameter("taban", p)
		ms.set_shader_parameter("on_", f)
		ms.set_shader_parameter("boy", I.boy(c))
		ms.set_shader_parameter("yan", 1.0 if q == 0 else -1.0)
		for e in root.get_children():
			if e is MeshInstance3D:
				e.material_override = ms
				e.extra_cull_margin = 3.0
		var tw := root.create_tween()
		var ad := func(el: float):
			ms.set_shader_parameter("ac", smoothstep(bekle, bekle + 0.34, el))
			ms.set_shader_parameter("cok", smoothstep(bekle + 0.42, bekle + 1.05, el))
			ms.set_shader_parameter("coz", smoothstep(bekle + 1.7, bekle + 3.0, el))
		ad.call(0.0)
		tw.tween_method(ad, 0.0, bekle + 3.0, bekle + 3.0)
		tw.tween_callback(root.queue_free)
	for k in 3:
		pj.after(bekle + 1.1 + k * 0.5, func():
			I.sac(pj, I.kiymik_mesh(), TEN, p + UP * 0.12, 8, 0.9, 1.2, 0.10, {"r": 0.5, "dus": 0.5, "yon": UP * 0.4}))


static func orochimaru_ryu_no_kawarimi_no_jutsu(pj, c: Node3D, _t: Node3D) -> void:
	var m = c.get("model")
	if m == null or not is_instance_valid(m):
		return
	var d: Vector3 = c.face_dir()
	var p0: Vector3 = c.global_position
	_kabuk(pj, c, d, 0.0)
	Sfx.play("water", p0, 0.6)
	Sfx.play("th_paper", p0, 0.7)
	c.global_position = pj.gp(p0 + d * 2.0)
	# yeni beden yarıktan öne basar: ilk karelerde eğik ve ince, topuk oturunca dik
	var kr := {"RightUpperArm": Vector3(-0.30, -0.90, 0.20), "RightLowerArm": Vector3(-0.10, -0.75, 0.60)}
	var kl := {"LeftUpperArm": Vector3(0.30, -0.90, 0.20), "LeftLowerArm": Vector3(0.10, -0.75, 0.60)}
	J.poz(pj, c, 0.85, 0.3, [J.K(0.0, 0.66, 0, 44, kr, kl, LG.LOW), J.K(0.18, 0.60, 0, 36, kr, kl, LG.STEPIN), J.K(0.38, 0.40, 10, 10, kr, J.G_L, LG.STEPIN), J.K(0.52, 0.30, 0, -8, J.C_R, J.C_L, LG.STEPIN), J.K(0.85, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	m.scale = Vector3(0.55, 0.62, 0.55) * m.age_scale
	m.position -= m.get_parent().global_transform.basis.inverse() * d * 1.7
	var son: Vector3 = Vector3.ZERO
	var tw = m.create_tween().set_parallel()
	tw.tween_property(m, "scale", Vector3.ONE * m.age_scale, 0.34).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(m, "position", son, 0.30).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	J3.hortum(pj, 0.55, func(el: float) -> Array:   # ağızdan ayrılırken gerilen ıslak zar
		if not is_instance_valid(c) or el > 0.45:
			return []
		var a := p0 + UP * I.boy(c) * 0.80
		var b: Vector3 = p0.lerp(c.global_position, smoothstep(0.0, 0.30, el)) + UP * I.boy(c) * 0.62
		var o := []
		for i in 9:
			o.append(a.lerp(b, i / 8.0) - UP * sin(i / 8.0 * PI) * 0.12)
		return o, func(s: float): return lerpf(0.10, 0.035, sin(s * PI)), func(el: float, s: float): return 0.3 * sin(s * 9.0 - el * 14.0), func(el: float): return 1.0 - smoothstep(0.26, 0.42, el), TEN)
	pj.heal(c, c.max_hp * 0.45)
	for s in ["burn", "bind", "slow", "stun", "sealed", "poison", "marked", "fear", "frozen", "chilled", "shocked", "mud"]:
		if c.get("statuses") is Dictionary:
			c.statuses.erase(s)
	if c is Player:
		c.combat.invuln = 1.2
	Combat.popup_text(c.global_position + UP * 2.4, "Kabuk değiştirdi!", Color(0.85, 0.95, 0.8))


# ------------------------------------------------------------------ 012 Hakuja Sennin Mōdo
static func hakuja_sennin_modo(pj, c: Node3D, _t: Node3D) -> void:
	var F2 = LazyFx.g("FinalFX2")
	var dur: float = LazyFx.g("Modes").mode_s("hakuja")
	F2._sage_face(pj, c, 2, dur, "hakuja")
	var V := {"t": -9.0}
	var t0 := Combat.saat_ms()
	Sfx.play("heal", c.global_position, 0.7)
	Sfx.play("th_snake", c.global_position, 0.8, 0.8)
	# Bilge Modu gücü + Muki Tensei: ölümcül yarada bir kez eski deriyi bırakıp kurtulur
	var hmods := {"melee": 1.45, "speed": 1.15, "armor": 0.92, "jutsu": 1.3}
	if c is Player:
		var pm := hmods.duplicate()
		pm["_desc"] = "canın %30'un altına inince bir kez Muki Tensei ile yenilenirsin"
		Buffs.add("hakuja", dur, pm)
	elif c.has_method("add_buff"):
		c.add_buff("hakuja", dur, hmods)
	LazyFx.g("ModlarV3").izle(pj, c, "hakuja", "hak", "hak", dur)   # görünüş 2026-12-31: dört boynuz, belden çıkan ak yılan (Blender)
	var shed := {"used": false}
	LazyFx.g("Modes").watch(c, "hakuja", dur, 0.2, func(_i):
		if shed["used"] or not pj.live(c) or c.get("hp") == null:
			return
		if float(c.hp) < float(c.max_hp) * 0.3:
			shed["used"] = true
			c.hp = minf(float(c.max_hp), float(c.hp) + float(c.max_hp) * 0.3)
			if c.get("invuln") != null:
				c.invuln = maxf(float(c.invuln), 1.0)
			Combat.popup_text(c.global_position + UP * 2.3, "Muki Tensei!", Color(0.92, 0.92, 1.0))
			_kabuk(pj, c, c.face_dir(), 0.0))
	for e in pj.enemies_near(c, c.global_position, 34.0):
		pj.st(e, "marked", dur)
		Combat.popup_text(e.global_position + UP * (e.height + 0.8), "Sezildi", Color(0.9, 0.9, 1.0))
	LazyFx.g("Modes").watch(c, "hakuja", dur, 1.4, func(i):
		if not is_instance_valid(c) or (c is Player and not Buffs.has("hakuja")):
			return
		if i % 2 == 0:
			pj.heal(c, c.max_hp * 0.01)
		if i % 2 == 1:
			return
		var near: Array = pj.enemies_near(c, c.global_position, 13.0)
		if near.is_empty():
			return
		V["t"] = (Combat.saat_ms() - t0) / 1000.0
		_pul_yilani(pj, c, near[i % near.size()], i % 4 == 0), Callable())


static func _pul_yilani(pj, c: Node3D, e: Node3D, sag: bool) -> void:   # koldaki pul hattı küçük bir yılan başına açılır
	var kc := [c]
	var ke := [e]
	var kol: Callable = J.kon(pj, c, "RightLowerArm" if sag else "LeftLowerArm", 1.0)
	var son := [e.global_position + UP * e.height * 0.6]
	var yn := randf_range(-0.22, 0.22)
	Sfx.play("th_snake", c.global_position, 1.3, 0.5)
	YS.suru(pj, 1, 0.92, YS.AK, func(_i: int, el: float) -> Array:
		if VFX.canli(kc) == null:
			return []
		var x = VFX.canli(ke)
		if x != null:
			son[0] = x.global_position + UP * x.height * 0.6
		var T: Transform3D = kol.call()
		var P0 := T.origin + T.basis.y.normalized() * 0.12
		var yd := ((son[0] as Vector3) - P0).normalized()
		var C: Vector3 = son[0] - yd * 0.45
		var AB := YS.s_kavis(P0, C, yn, 0.14)
		var u := YS.cik(el / 0.25) * (1.0 - smoothstep(0.60, 0.88, el))
		return [P0, AB[0], AB[1], C, 0.052, 0.0, maxf(0.02, u), smoothstep(0.3, 0.7, u) * (1.0 - smoothstep(0.25, 0.31, el)), 0.07, el * 14.0, 0.0], {"bas": 1})
	pj.after(0.25, func():
		if pj.live(e) and pj.live(c):
			pj.hit(c, e.global_position + UP * e.height * 0.6, e.radius + 0.6, pj.inf(c, "hakuja_sennin_modo", 0.35, {"knock": 1.0, "kind": "light", "burn": 3.0, "hitstop": 0.03}))
			A._isir(pj, son[0] - (e.global_position - c.global_position).normalized() * 0.15, (e.global_position - c.global_position).normalized()))


# ------------------------------------------------------------------ 013 Juin: Ni no Dankai
static func juin_ni_no_dankai(pj, c: Node3D, _t: Node3D) -> void:
	if c.has_meta("fuja_until") and Time.get_ticks_msec() < int(c.get_meta("fuja_until")):
		if c is Player:
			Hud.msg("Lanet mührü Fūja Hōin ile bastırılmış — şimdilik uyanmıyor.", Color(0.85, 0.3, 0.3))
		return
	if c.has_meta("juin2_until") and Game.now() < float(c.get_meta("juin2_until")):
		if c is Player:
			Hud.msg("Lanetli mühür zaten ikinci aşamada.", Color(0.8, 0.55, 0.95))
		return
	var dur: float = LazyFx.g("Modes").mode_s("juin2")
	c.set_meta("juin2_until", Game.now() + dur)
	c.remove_meta("juin1_until")
	var snap: Dictionary = LazyFx.g("Modes").fx_begin(c)
	var form = "kanat"
	if c is Player:
		form = LazyFx.g("JuinGorunum").oyuncu_bicimi()   # açmadan önce listeden seçti
		LazyFx.g("JuinForms").desc_sync()
	else:
		form = LazyFx.g("JuinGorunum").npc_bicimi(c)
	c.set_meta("juin_bicim", form)
	var an: float = LazyFx.g("JuinGorunum").ac(pj, c, LazyFx.g("JuinGorunum").ACILIS[form])
	pj.shake(0.8)
	Sfx.play("roar", c.global_position, 0.8)
	Sfx.play("th_flesh", c.global_position, 0.5)
	# desen koyulaşıp ten griye dönerken bir kez bedene kapanır (ikinci aşamada çizgi değil düz gri ten kalır)
	var kc := [c]
	var tt0 := Game.now()
	_giy(pj, c, _golge(JUIN_SH, "juin", MOR), 1.15, 0.45, 0.45, func() -> bool: return Game.now() - tt0 < 1.1)
	# yalnız tekniğin o an ekledikleri: kapanışta toplanınca arada yenilenen bedenin (kıyafet, göz değişimi) bütün parçaları siliniyordu
	var fxn: Array = LazyFx.g("Modes").fx_new(c, snap)
	var F = PathJutsu.JUIN_FORMS[form]
	var skin_mats := []
	var m = c.get("model")
	if m and is_instance_valid(m):
		var ratio: Color = m._skin_ratio()
		for sm in m.materials:
			if sm is ShaderMaterial:
				var tv = sm.get_shader_parameter("tint")
				if tv != null and tv is Color and tv == ratio:
					skin_mats.append(sm)
		var gri: Color = F["skin"]
		var tw = m.create_tween()   # gri ton bedende ilerler
		tw.tween_method(func(u: float):
			for sm in skin_mats:
				if is_instance_valid(sm):
					CharacterModel.ten_yaz(sm, "tint", ratio.lerp(gri, u)), 0.0, 1.0, 0.85)
	var B := {"b": {"nodes": [], "undo": Callable()}, "son": false}
	pj.after(an, func():   # doğrulduğu an beden biçim değiştirir
		if is_instance_valid(c) and not c.is_dead() and not B["son"]:
			LazyFx.g("JuinGorunum").patla(c, 1.25 if form == "kaya" else 1.05)
			Y._ezik(pj, pj.gp(c.global_position), 1.1, 2.5)
			J.catlak(pj, pj.gp(c.global_position) + UP * 0.05, 1.8, 4.0, 0.0)
			pj.shake(0.5)
			B["b"] = preload("res://scripts/combat/juin_forms.gd").build(c, form, F["skin"])
			Sfx.play("th_growth", c.global_position, 0.7))
	if c is Player:
		var mods: Dictionary = (F["mods"] as Dictionary).duplicate()
		mods["_name"] = "Lanetli Mühür II — %s" % F["name"]
		mods["_desc"] = F["desc"]
		Buffs.add("juin2", dur, mods)
		Buffs.remove("juin1")
		if form == "kanat":
			# 2026-12-31 kullanıcı: açınca kendiliğinden uçmasın; yerde kalır, oyuncu havada Space'e basınca uçar (Player)
			pj.after(an + 0.35, func():
				if is_instance_valid(c) and not c.is_dead() and not B["son"]:
					Hud.msg("Kanatların açık: havada Space ile uç, yere değene dek Ctrl ile alçal.", Color(0.85, 0.7, 1.0), 4.0))
			c.set_meta("juin_wings_end", Game.now() + dur)
		Hud.msg("İkinci aşama — %s! %s. Canın hızla eriyor!" % [F["name"], F["desc"]], Color(0.85, 0.55, 1.0))
	elif c.has_method("add_buff"):
		c.buffs.erase("juin1")
		c.add_buff("juin2", dur, (F["mods"] as Dictionary).duplicate())
	LazyFx.g("Modes").watch(c, "juin2", dur, 1.0, func(i):
		if is_instance_valid(c) and c.hp > c.max_hp * 0.1:
			c.hp -= c.max_hp * 0.004
		# kanon bedeli: sürenin %60'ından sonra her sn artan ihtimalle 2.5 sn kasılma. Oyuncu ve NPC aynı.
		var el := float(i)
		if is_instance_valid(c) and el > dur * 0.6 and not c.is_dead() and randf() < 0.04 + 0.12 * (el - dur * 0.6) / maxf(1.0, dur * 0.4):
			c.apply_status("stun", 2.5)
			c.hp = maxf(1.0, c.hp - c.max_hp * 0.03)
			Combat.popup_text(c.global_position + UP * 2.4, "Mühür bedenini ele geçiriyor!", Color(0.75, 0.3, 0.95))
			if c is Player:
				Hud.msg("Lanetli mühür bilincini yutuyor — kasılıp kalıyorsun!", Color(0.8, 0.4, 1.0), 2.5), func():
		if is_instance_valid(c) and not c.is_dead():
			if c is Player:
				Buffs.add("juin_bitkin", 40.0, {"speed": 0.7, "melee": 0.75, "jutsu": 0.75, "_name": "Mühür Bitkinliği", "_desc": "ikinci aşamanın bedeli: beden ve chakra tükendi"})
				Hud.msg("Mühür geri çekildi: bedenin bitkin, chakran tükendi.", Color(0.75, 0.55, 0.9), 4.0)
			else:
				c.apply_status("slow", 12.0)
			if "chakra" in c:
				c.chakra = float(c.chakra) * 0.4
		LazyFx.g("Modes").fx_kill(fxn)
		B["son"] = true
		for sm in skin_mats:
			if is_instance_valid(m):
				CharacterModel.ten_yaz(sm, "tint", m._skin_ratio())
		var bb: Dictionary = B["b"]
		for q in bb.get("kapa", []):   # parmaklar dıştan içe kapanır, kanat sırta gömülür
			if is_instance_valid(q[0]):
				q[0].hedef = 0.0
				var tw: Tween = q[1].create_tween()
				tw.tween_interval(0.42)
				tw.tween_property(q[1], "scale", Vector3.ONE * 0.03, 0.16)
		var N: Array = bb["nodes"]
		if bb.has("kapa") and is_instance_valid(pj):
			pj.after(0.62, func():
				for w in N:
					if is_instance_valid(w):
						w.queue_free())
		else:
			for w in N:
				if is_instance_valid(w):
					w.queue_free()
		if (bb["undo"] as Callable).is_valid():
			(bb["undo"] as Callable).call()
		if is_instance_valid(c):
			c.remove_meta("juin2_until")
			c.remove_meta("juin_bicim")
			c.remove_meta("juin_par")
		if is_instance_valid(c) and c is Player:
			c.remove_meta("juin_wings_end")
			if c.flight_source() == "juin":
				c.stop_flight())


# ------------------------------------------------------------------ 019 Sennyū
static func sennyu_no_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.9)
	var a: Vector3 = pj.gp(c.global_position)
	var kop: Node3D = I.kopya(pj, c, YS.KARA, {"govde": 1.0, "kenar": 0.8})
	var cik: Node3D = I.cogalt(pj, kop, a, YS.KARA, {"govde": 1.0, "kenar": 0.8})
	cik.visible = false
	var tw := kop.create_tween()   # beden tabana doğru düzleşir
	tw.tween_property(kop, "scale", Vector3(1.10, 0.55, 1.10), 0.09).set_ease(Tween.EASE_OUT)
	tw.tween_property(kop, "scale", Vector3(1.9, 0.015, 1.9), 0.15).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(kop.queue_free)
	I.leke(pj, a, 0.72, YS.KARA, 0.16, 0.30, 0.22)
	if c.get("model"):
		c.model.visible = false
	if c is Player:
		Buffs.add("sennyu", 0.9, {"stealth": 1.0, "armor": 0.0, "_desc": "yüzeyin içindesin"})
	var dest: Vector3 = pj.gp((tt.global_position - pj.fwd(c, t) * 1.5) if is_instance_valid(tt) else a + pj.fwd(c, t) * 12.0)
	pj.free_after(0.78, cik)
	pj.after(0.56, func():
		if is_instance_valid(cik):   # çıkış: ters yükselen silüet
			cik.global_position = dest
			cik.visible = true
			I.kop(cik, "taban", dest)
			cik.scale = Vector3(1.8, 0.02, 1.8)
			var t2 := cik.create_tween()
			t2.tween_property(cik, "scale", Vector3(0.90, 1.12, 0.90), 0.14).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
			t2.tween_interval(0.02)
			t2.tween_callback(cik.queue_free)
		I.leke(pj, dest, 0.60, YS.KARA, 0.10, 0.45, 0.35))
	pj.after(0.7, func():
		if not is_instance_valid(c):
			return
		c.global_position = dest + UP * 0.1
		if c.get("model"):
			c.model.visible = true
		var ust := {"RightUpperArm": Vector3(-0.12, 0.62, 0.78), "RightLowerArm": Vector3(0.02, 0.72, 0.70)}
		J.poz(pj, c, 0.55, 0.02, [J.K(0.0, 0.34, 26, -12, ust, J.C_L, LG.STEPIN), J.K(0.05, 0.12, 30, -14, ust, J.C_L, LG.STEPIN), J.K(0.28, 0.14, 22, -8, ust, J.C_L, LG.STEPIN), J.K(0.55, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
		var hs: Array = pj.hit(c, dest + UP + c.face_dir(), 1.6, pj.inf(c, "sennyu_no_jutsu", 1.0, {"knock": 6.0, "kind": "heavy"}))
		if not hs.is_empty():
			var e: Node3D = hs[0]
			var p: Vector3 = e.global_position + UP * I.boy(e) * 0.72 - c.face_dir() * 0.2
			LazyFx.g("IntonV2").ciz(pj, p - UP * 0.75, p + UP * 0.75, 0.26, 0.13, YS.MOR, 0.18, 0.0)
			I.sac(pj, I.kiymik_mesh(), YS.KARA, p, 7, 4.5, 0.4, 0.09, {"yon": UP * 1.2 + c.face_dir(), "uzun": 2.4, "dus": 6.0})
			Sfx.play("punch", p, 0.9)
			pj.shake(0.3))
	Sfx.play("earth", c.global_position, 1.3)
	Sfx.play("th_ink", c.global_position, 0.7, 0.7)


# ------------------------------------------------------------------ 020 Satsui no Shisen
static func satsui_no_shisen(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var ar := {"RightUpperArm": Vector3(-0.30, -0.95, 0.05), "RightLowerArm": Vector3(-0.15, -0.97, 0.20)}
	var al := {"LeftUpperArm": Vector3(0.30, -0.95, 0.05), "LeftLowerArm": Vector3(0.15, -0.97, 0.20)}
	J.poz(pj, c, 0.85, 0.12, [J.K(0.0, 0.05, -34, 10, ar, al, LG.FIGHT), J.K(0.12, 0.10, 0, 14, ar, al, LG.FIGHT), J.K(0.6, 0.10, 0, 12, ar, al, LG.FIGHT), J.K(0.85, 0.05, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	LazyFx.g("NinjutsuFXG")._red_eyes(pj, c, 2.0)
	var n := 0
	for e in pj.enemies_near(c, c.global_position, 14.0):
		var v: Vector3 = (e.global_position - c.global_position) * Vector3(1, 0, 1)
		if v.normalized().dot(c.face_dir()) > 0.2:
			pj.st(e, "fear", 3.0)
			pj.st(e, "stun", 2.0)
			if n < 4:
				_olum_golgesi(pj, e, v.normalized())
			n += 1
			Combat.popup_text(e.global_position + UP * 2.4, "Korkudan donakaldı!", Color(0.85, 0.3, 0.35))
	Sfx.play("genjutsu", c.global_position, 0.3)
	Sfx.play("heartbeat", c.global_position, 0.6)


static func _olum_golgesi(pj, e: Node3D, d: Vector3) -> void:   # kurbanın kendi silüeti geriye düşer, yere çivilenir, ince çizgiye katlanır
	var pal := [Color("0B0710"), Color("3A1626"), Color("A03348")]
	var bs := I.boy(e) / 1.75
	for k in 2:
		var g: Node3D = I.kopya(pj, e, pal, {"govde": 0.92 - 0.35 * k, "kenar": 0.7})
		var p: Vector3 = e.global_position - d * 0.02
		var ek := UP.cross(d).normalized()
		var tut := g.global_transform.basis
		var ad := func(el: float):
			var dus := pow(clampf((el - 0.05 - 0.05 * k) / 0.42, 0.0, 1.0), 2.2)
			var sek := sin(clampf((el - 0.47) / 0.18, 0.0, 1.0) * PI) * 0.05
			var a := (dus * 0.487 - sek) * PI
			var uz := 1.0 + (0.55 + 0.25 * k) * dus
			var ince := 1.0 - smoothstep(1.75, 1.98, el)
			var b := Basis(ek, a)
			g.global_transform = Transform3D(b * (Basis(ek * maxf(0.02, ince), UP * uz, d * lerpf(1.0, 0.25, dus)) * Basis(ek, UP, d).inverse()) * tut, p + UP * 0.05)
			I.kop(g, "taban", p)
		ad.call(0.0)
		var tw := g.create_tween()
		tw.tween_method(ad, 0.0, 2.0, 2.0)
		tw.tween_callback(g.queue_free)
	pj.after(0.50, func():   # yere çivi
		Sfx.play("hit_chain", e.global_position if is_instance_valid(e) else Vector3.ZERO, 0.6, 0.7))
	var o: Vector3 = e.global_position
	var sd := d.cross(UP)
	var C := [[1.45, 0.0], [2.05, 0.42], [2.05, -0.42]]
	I.suru(pj, I.kiymik_mesh(), pal, 3, 2.0, func(i: int, u: float) -> Array:
		var el := u * 2.0
		var q := smoothstep(0.42 + 0.03 * i, 0.50 + 0.03 * i, el)
		var s := q * (1.0 - smoothstep(1.7, 1.85, el))
		var p := o + (d * float(C[i][0]) + sd * float(C[i][1])) * bs + UP * (0.22 + 1.6 * (1.0 - q))
		return [Transform3D(Basis(Vector3(0.6, 0, 0.8).normalized(), 0.18 * (i - 1)) * Basis.from_scale(Vector3(0.55, 0.62, 0.55) * maxf(0.01, s) * bs), p), 0.9, 1.0 if s > 0.02 else 0.0])


# ------------------------------------------------------------------ 021 Hebi Nyoro
static func hebi_nyoro(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 0.9)
	var a: Vector3 = c.global_position + UP * 1.2
	var d: Vector3 = pj.fwd(c, t)
	var b2: Vector3 = (tt.global_position + UP if is_instance_valid(tt) else a + d * 14.0)
	var yd := (b2 - a).normalized()
	Sfx.play("whoosh", c.global_position, 0.8)
	Sfx.play("th_snake", c.global_position, 0.9)
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var hs: Array = pj.hit(c, b2, 1.8, pj.inf(c, "hebi_nyoro", 1.6, {"knock": 14.0, "kind": "heavy"}))
		if not hs.is_empty():
			Sfx.play("hit_heavy", b2, 0.8)
			J.carp(pj, b2 - yd * 0.2, yd, 1.0, true))
	var m = c.get("model")
	if m == null or not is_instance_valid(m) or m.get("skel") == null:
		return
	const DUR := 0.80
	const YOK := 0.001
	var kc := [c]
	var bs: float = pj.body_scale(c)
	var sd := yd.cross(UP).normalized()
	var kalca: Vector3 = c.global_position + UP * 0.93 * bs
	# ucun yeri: çık 0.35, geri 0.30
	var uc := func(el: float) -> float: return YS.cik(el / 0.35) if el < 0.38 else 1.0 - smoothstep(0.40, 0.74, el)
	var orta := func(el: float) -> Vector3:   # gövdenin uçtaki yeri (göğüs altı)
		var u: float = uc.call(el)
		var son := b2 - yd * 0.62 - UP * 0.10
		return (kalca + UP * 0.16 * bs).lerp(son, u) + sd * sin(u * PI) * -0.9 + sd * 0.16 * sin(clampf(el / 0.08, 0.0, 1.0) * PI)
	var bacak = IK.ikiz(pj, c, DUR, func(_el: float) -> Dictionary: return {"olc": {"Spine": YOK}})
	var govde = IK.ikiz(pj, c, DUR, func(el: float) -> Dictionary:
		var u: float = uc.call(el)
		var o: Vector3 = orta.call(el) - kalca - UP * 0.16 * bs
		var v := smoothstep(0.02, 0.24, el) * (1.0 - smoothstep(0.42, 0.72, el))
		var yy := {"RightUpperArm": [Vector3(-0.18, 0.10, 1.0), v], "RightLowerArm": [Vector3(0.10, 0.05, 1.0), v], "LeftUpperArm": [Vector3(0.18, 0.10, 1.0), v], "LeftLowerArm": [Vector3(-0.10, 0.05, 1.0), v]}
		var yt := Basis(UP.cross(yd).normalized(), 0.95 * v)   # göğüs öne yatar: uçta ağırlık kazanır
		var pv := kalca + UP * 0.16 * bs
		return {"yon": yy, "yumruk": ["Right", "Left"], "olc": {"LeftUpperLeg": YOK, "RightUpperLeg": YOK, "Hips": Vector3.ONE}, "ofs": Transform3D(yt, pv - yt * pv + o)})
	m.visible = false
	var geri := func():
		if is_instance_valid(m):
			m.visible = true
	pj.after(DUR - 0.03, geri)
	pj.get_tree().create_timer(DUR + 0.5).timeout.connect(geri)
	# kalçadan göğse uzanan geniş S beden (kendi teninde)
	var tn: Color = m.look["skin"] if m.get("look") is Dictionary and (m.look as Dictionary).has("skin") else Color("E8B890")
	YS.suru(pj, 1, DUR - 0.04, [tn.darkened(0.45), tn.darkened(0.08), tn.lightened(0.35)], func(_i: int, el: float) -> Array:
		if VFX.canli(kc) == null:
			return []
		var u: float = uc.call(el)
		var C: Vector3 = orta.call(el)
		var L := kalca.distance_to(C)
		if L < 0.35:
			return []
		var gec: float = uc.call(maxf(0.0, el - 0.07))   # kavis omuzdan bele gecikmeyle yürür
		var ez := 1.0 + 0.7 * sin(clampf((el - 0.35) / 0.12, 0.0, 1.0) * PI)
		var S := 0.24 * L * ez * lerpf(1.0, 0.75, u)
		return [kalca, kalca + yd * L * 0.28 + sd * S + UP * 0.18 * L * gec, kalca + yd * L * 0.70 - sd * S * 1.15 + UP * 0.05 * L, C, 0.150 * bs, -0.16, 1.05, 0.0, 0.0, 0.0, 0.0], {"bas": 0, "golge": true, "m": {"bas_k": 0.02}})


# ------------------------------------------------------------------ 022 Chakura Kyūin
static func chakura_kyuin_jutsu(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 6.0)
	pj.busy(c, 1.2)
	if tt == null:
		return
	pj._jump_at(c, tt, 0.0, 6.0)
	J.poz(pj, c, 1.35, 0.1, [J.K(0.0, 0.24, -18, 4, J.C_R, J.G_L, LG.STEPIN), J.K(0.10, 0.34, 20, 12, J.V_R, J.G_L, LG.STEPIN), J.K(0.55, 0.38, 16, 6, J.V_R, J.C_L, LG.STEPIN), J.K(1.02, 0.36, 12, 2, J.V_R, J.C_L, LG.STEPIN), J.K(1.35, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	var kc := [c]
	var kt := [tt]
	var el_: Callable = J.kon(pj, c, "RightHand", 1.6)
	var fl := H.on_yerel(c, "RightHand")
	# parmak aralarında koyu mor kıvrımlar (avuçta toplanır)
	for k in 4:
		J3.hortum(pj, 1.35, func(el: float) -> Array:
			if VFX.canli(kc) == null:
				return []
			var T: Transform3D = el_.call()
			var y := T.basis.y.normalized()
			var f: Vector3 = (T.basis.orthonormalized() * fl)
			var x := y.cross(f).normalized()
			var z := x.cross(y)
			var o := []
			for i in 11:
				var s := i / 10.0
				var a := el * 7.0 + k * 1.571 + s * 2.6
				var r := 0.030 + 0.050 * (1.0 - s)
				o.append(T.origin + y * (0.085 + 0.035 * sin(s * 3.0)) + (x * cos(a) + z * sin(a)) * r)
			return o, func(s: float): return 0.013 * sin(clampf(s + 0.05, 0.0, 1.0) * PI), func(_e: float, _s: float): return 0.0, func(el: float): return smoothstep(0.0, 0.1, el) * (1.0 - smoothstep(1.05, 1.3, el)), YS.KARA)
	# hedef yüzeyinden kopan ince açık şeritler: avuca yaklaştıkça hızlanır; el ayrılınca kaynaktan kesilip bileğe emilir
	for k in 7:
		var a0 := k * TAU / 7.0
		var yk: float = [0.78, 0.60, 0.42, 0.70, 0.30, 0.52, 0.86][k]
		var bk := 0.05 * k
		I.serit(pj, 1.36, 0.050 + 0.016 * (k % 3), [Color("8964AB"), Color("CDB4E6"), Color("FFF6DC")], func(u: float) -> Array:
			var x = VFX.canli(kc)
			var e = VFX.canli(kt)
			if x == null or e == null:
				return []
			var el := u * 1.36 - 0.06 - bk
			if el < 0.0:
				return []
			var h: Vector3 = (el_.call() as Transform3D).origin
			var g: Vector3 = e.global_position
			var v := (h - g) * Vector3(1, 0, 1)
			v = v.normalized() if v.length() > 0.05 else Vector3.FORWARD
			var q := v.rotated(UP, 1.25 * sin(a0))
			var src := g + q * 0.20 + UP * I.boy(e) * yk
			var uz := pow(clampf(el / 0.20, 0.0, 1.0), 2.0)
			var kes := smoothstep(1.0, 1.24, u * 1.36)
			var o := []
			for i in 17:
				var s := lerpf(kes, uz, i / 16.0)
				var ks := s * s * (3.0 - 2.0 * s) * 0.5 + s * s * 0.5
				var bel := sin(s * PI)
				o.append(src.lerp(h, ks) + (q * 0.42 + UP * 0.24 * sin(a0 * 1.7)) * bel + q.cross(UP) * 0.07 * sin(s * 10.0 - el * 16.0 + a0) * bel)
			return o, {"sa": func(u: float, s: float): return (1.0 - smoothstep(1.18, 1.34, u * 1.36)) * smoothstep(0.0, 0.10, s)})
	pj.every(1.0, 0.1, func(_i, _k):
		var x: Node3D = VFX.canli(kc)
		var e = VFX.canli(kt)
		if pj.live(x) and pj.live(e):
			if _i % 2 == 0:
				I.nokta(pj, (el_.call() as Transform3D).origin + x.face_dir() * 0.06, 0.13, MOR, 0.04, 0.03, 0.10, {"a": 0.8})
			e.take_hit(pj.inf(x, "chakura_kyuin_jutsu", 0.15, {"knock": 0.0, "kind": "light"}))
			if x is Player:
				x.chakra = minf(x.max_chakra, x.chakra + x.max_chakra * 0.04)
			pj.st(e, "slow", 0.3))
	Sfx.play("absorb", c.global_position, 0.8)


# ------------------------------------------------------------------ 023 Jaguchi Shibari
const MIDE_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
varying vec3 wn;
varying float ac;
""" + I.GUR + """
void vertex() { wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; ac = COLOR.a; }
void fragment() {
	float n = ivn(vec3(UV.x * 14.0, UV.y * 6.0, 3.0));
	float h = fract(UV.x * 13.0 + (n - 0.5) * 0.7);                            // enine et halkaları
	float kab = sin(h * 3.1416);
	float yiv = smoothstep(0.42, 0.10, kab);
	vec3 w = normalize(wn) + vec3(0.0, (0.5 - h) * 1.1, 0.0);
	float is = clamp(dot(normalize(w), normalize(vec3(0.45, 0.80, 0.40))) * 0.5 + 0.5, 0.0, 1.0);
	float ic = FRONT_FACING ? 0.0 : 0.25;
	vec3 c = mix(c0, c1, smoothstep(0.30, 0.46, is - ic));
	c = mix(c, mix(c1, c2, 0.55), smoothstep(0.66, 0.78, is - ic + n * 0.10));
	c = mix(c, c0 * 0.6, yiv);
	float dm = smoothstep(0.035, 0.0, abs(fract(UV.y * 3.0 + sin(UV.x * 19.0) * 0.10 + n * 0.3) - 0.5));   // boyuna damar
	c = mix(c, c0 * 1.3, dm * 0.6 * (1.0 - yiv));
	float is2 = smoothstep(0.86, 0.92, is) * smoothstep(0.60, 0.80, kab) * step(0.50, ivn(vec3(UV.x * 40.0, UV.y * 9.0 - TIME * 0.25, 9.0)));   // ıslak kesik parlaklık
	c = mix(c, vec3(1.0, 0.90, 0.84), is2 * 0.9);
	if (n > ac * 1.3) { discard; }
	ALBEDO = c;
}
"""


static func jaguchi_shibari(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 16.0)
	pj.busy(c, 1.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 7.0)
	var ar := {"RightUpperArm": Vector3(-0.30, -0.70, 0.65), "RightLowerArm": Vector3(-0.05, -0.75, 0.65)}
	var al := {"LeftUpperArm": Vector3(0.30, -0.70, 0.65), "LeftLowerArm": Vector3(0.05, -0.75, 0.65)}
	J.poz(pj, c, 1.2, 0.1, [J.K(0.0, 0.3, 0, 4, J.G_R, J.G_L, LG.FIGHT), J.K(0.12, 0.78, 0, 34, ar, al, LG.LOW), J.K(0.75, 0.76, 0, 32, ar, al, LG.LOW), J.K(1.2, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	pj.shake(0.35)
	Sfx.play("genjutsu", at, 0.5)
	Sfx.play("th_flesh", at, 0.45)
	I.leke(pj, at, 3.2, [MIDE[0], MIDE[0], MIDE[1]], 0.35, 4.6, 0.5)
	var S := {"d": 0.0, "yon": Vector3.FORWARD}
	const SURE := 5.05
	# birbirine geçen yivli yaylar: her biri yerden kalkar, tepede içe döner, komşusunun üstüne biner; atana bakan yanda dar ağız kalır
	var o0: Vector3 = (c.global_position - at) * Vector3(1, 0, 1)
	var a_on := atan2(o0.z, o0.x)
	for k in 9:
		var a := a_on + (k + 1.0) * TAU / 10.0 + 0.02
		var egi := 0.62 if k % 2 == 0 else -0.62
		var bk := 0.05 * absf(k - 4.0) * 0.5
		J3.hortum(pj, SURE, func(el: float) -> Array:
			var u := YS.cik((el - bk) / 0.5)
			var kp := smoothstep(4.55, 4.98, el)   # kıvrımlar birbirinden sıyrılır
			var rr := (2.75 - 0.85 * smoothstep(0.5, 4.4, el) + 0.07 * sin(el * 3.4 + k * 0.4)) * (1.0 + 0.35 * kp)
			var o := []
			for i in 30:
				var s := i / 29.0
				var yk := sin(s * PI * 0.60) * 3.7
				var r2 := rr * (0.94 + 0.16 * sin(s * PI * 0.7)) * lerpf(1.0, 0.42, smoothstep(0.55, 1.0, s))
				var aa := a + egi * (s - 0.35) * (1.0 - 0.5 * kp)
				var dv := Vector3(cos(aa), 0, sin(aa))
				var cuk: float = float(S["d"]) * 0.55 * pow(maxf(0.0, dv.dot(S["yon"])), 6.0) * exp(-pow((yk - 1.2) / 0.8, 2.0))   # değdiği yerde çukurlaşır
				o.append(at + dv * (r2 + cuk) + UP * ((yk + 0.05) * u - 0.45 * (1.0 - u) - 3.0 * kp * s))
			return o, func(s: float): return lerpf(0.52, 0.17, s * s) * (1.0 + 0.10 * absf(sin(s * PI * 13.0))), func(el: float, s: float): return 0.12 * sin(s * 9.0 - el * 4.0 + k), func(el: float): return minf(1.0, el * 6.0) * (1.0 - smoothstep(4.9, 5.03, el)), MIDE, _golge(MIDE_SH, "mide", MIDE))
	pj.every(4.5, 0.5, func(_i, _k):
		S["d"] = 0.0
		for e in pj.enemies_near(c, at, 2.4):
			pj.st(e, "bind", 0.6)
			e.take_hit(pj.inf(c, "jaguchi_shibari", 0.25, {"knock": 0.0, "kind": "light", "poison": 2.0}))
			var v: Vector3 = (e.global_position - at) * Vector3(1, 0, 1)
			S["yon"] = v.normalized() if v.length() > 0.15 else Vector3(cos(_i * 2.1), 0, sin(_i * 2.1))
			S["d"] = 1.0
			I.sac(pj, KUM.topak(1), [MIDE[0], Color("B8A24A"), Color("EFE39A")], e.global_position + UP * 1.6, 5, 0.8, 0.7, 0.05, {"r": 0.25, "dus": 7.0})   # damlayan özsu
		Sfx.play("th_flesh", at, 0.5, 0.5))


# ------------------------------------------------------------------ 024 Shikokujaijin
const DUVAR_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.1);
uniform vec3 c1 : source_color = vec3(0.5);
uniform vec3 c2 : source_color = vec3(0.9);
instance uniform float yuk = 0.0;
instance uniform float dar = 9.0;       // son darbeden beri geçen süre
instance uniform vec2 dyer = vec2(0.5, 0.2);
""" + I.GUR + """
void fragment() {
	vec2 p = vec2(UV.x, 1.0 - UV.y);
	if (p.y > yuk) { discard; }
	vec2 m = p * vec2(4.0, 6.0);
	float x = UV.x;
	float ger = m.x + 0.35 * sin(m.y * 1.05 + 0.6) * (1.0 - abs(x - 0.5) * 1.4);
	float dil = fract(ger * 0.62 + m.y * 0.21);                               // sert kenarlı eğik gergi yüzleri
	float id = floor(ger * 0.62 + m.y * 0.21);
	float t = mix(0.25, 0.85, ih(vec3(id, 2.0, 1.0)));
	vec3 c = mix(c0, c1, smoothstep(0.30, 0.34, t + (dil - 0.5) * 0.5));
	float al = 0.30 + 0.16 * step(0.5, t);
	float cz = smoothstep(0.045, 0.0, dil);
	c = mix(c, c2, cz * 0.75);
	al = max(al, cz * 0.75);
	vec2 q = (p - dyer) * vec2(4.0, 6.0);
	float kare = max(abs(q.x + q.y * 0.35), abs(q.y - q.x * 0.35));            // köşeli dalga: yalnız vurulan yüz
	float dl = smoothstep(0.30, 0.0, abs(kare - dar * 5.5)) * (1.0 - smoothstep(0.15, 0.75, dar));
	c = mix(c, c2, dl);
	al = max(al, dl * 0.9);
	float kn = max(smoothstep(0.022, 0.006, min(x, 1.0 - x)), smoothstep(0.030, 0.008, abs(yuk - p.y)));
	c = mix(c, mix(c1, c2, 0.6), kn);
	al = max(al, kn * 0.95);
	al *= smoothstep(0.0, 0.05, p.y) * 0.6 + 0.4;
	ALBEDO = c;
	ALPHA = al * smoothstep(0.5, 1.4, -VERTEX.z);
}
"""


static func shikokujaijin(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 1.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 7.0)
	var ar := {"RightUpperArm": Vector3(-0.50, -0.55, 0.65), "RightLowerArm": Vector3(-0.25, 0.10, 0.96)}
	var al := {"LeftUpperArm": Vector3(0.50, -0.55, 0.65), "LeftLowerArm": Vector3(0.25, 0.10, 0.96)}
	var ur := {"RightUpperArm": Vector3(-0.55, 0.30, 0.75), "RightLowerArm": Vector3(-0.20, 0.85, 0.48)}
	var ul := {"LeftUpperArm": Vector3(0.55, 0.30, 0.75), "LeftLowerArm": Vector3(0.20, 0.85, 0.48)}
	J.poz(pj, c, 1.2, 0.3, [J.K(0.0, 0.3, 0, 8, J.G_R, J.G_L, LG.FIGHT), J.K(0.14, 0.44, 0, 18, ar, al, LG.LOW), J.K(0.42, 0.20, 0, -8, ur, ul, LG.LOW), J.K(0.85, 0.22, 0, -4, ur, ul, LG.LOW), J.K(1.2, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("seal", at, 0.7)
	Sfx.play("th_snake", at, 0.7)
	var KO := [Vector3(2, 0, 2), Vector3(-2, 0, 2), Vector3(-2, 0, -2), Vector3(2, 0, -2)]
	for k in 4:
		A._fiskir(pj, pj.gp(at + KO[k]), 0.8)
	var ylk := func(el: float) -> float: return YS.cik((el - 0.10) / 0.36) * (1.0 - smoothstep(5.38, 5.68, el))
	# dört köşede dört kara yılan sütun olur, başlar tepede içe dönüp gergiyi dişler
	YS.suru(pj, 4, 5.75, YS.KARA, func(k: int, el: float) -> Array:
		var p: Vector3 = at + KO[k]
		var u: float = maxf(0.05 * smoothstep(0.0, 0.1, el), ylk.call(el))
		var ic: Vector3 = ((KO[(k + 1) % 4] as Vector3) - KO[k]).normalized()
		var C := p + UP * 6.12 + ic * 0.55
		return [p - UP * 0.6, p + UP * 2.2 + ic * -0.18, p + UP * 7.1 - ic * 0.55, C, 0.115, 0.0, u, 0.15 + 0.25 * smoothstep(0.35, 0.5, el) * (1.0 - smoothstep(0.5, 0.6, el)), 0.045, el * 2.5 + k, 0.05], {"bas": 0, "m": {"dal": 3.0, "goz": Color("D7A6FF")}})
	var W := []
	var mt = Y._mal(DUVAR_SH, "yyb_duvar", MOR)
	var dq: Mesh = I.cached("yyb_dq", func():
		var q := QuadMesh.new()
		q.size = Vector2(4, 6)
		return q)
	for k in 4:
		var w := I.mi(dq, mt)
		var a: Vector3 = KO[k]
		var b: Vector3 = KO[(k + 1) % 4]
		I.koy(pj, w, at + (a + b) * 0.5 + UP * 3.0)
		var n := ((a + b) * 0.5).normalized()
		w.global_basis = Basis(UP.cross(n), UP, n)
		W.append([w, -9.0, n])
	var t0 := Combat.saat_ms()
	var ku := func(_u: float):
		var el := (Combat.saat_ms() - t0) / 1000.0
		for q in W:
			if is_instance_valid(q[0]):
				q[0].set_instance_shader_parameter("yuk", ylk.call(el) * 1.001)
				q[0].set_instance_shader_parameter("dar", el - float(q[1]))
	ku.call(0.0)
	var tw = W[0][0].create_tween()
	tw.tween_method(ku, 0.0, 1.0, 5.72)
	for q in W:
		pj.free_after(5.75, q[0])
	pj.every(5.4, 0.2, func(_i, _k):
		for e in pj.enemies_near(c, at, 2.2):
			if not pj.live(e):
				continue
			pj.st(e, "bind", 0.3)
			if _i % 5 == 0:
				var v: Vector3 = (e.global_position - at) * Vector3(1, 0, 1)
				if v.length() < 0.3:
					v = (KO[(_i / 5) % 4] as Vector3) + (KO[(_i / 5 + 1) % 4] as Vector3)
				var en = W[0]
				for q in W:
					if (q[2] as Vector3).dot(v.normalized()) > (en[2] as Vector3).dot(v.normalized()):
						en = q
				en[1] = (Combat.saat_ms() - t0) / 1000.0   # yalnız darbeyi yiyen yüz dalgalanır
				if is_instance_valid(en[0]):
					en[0].set_instance_shader_parameter("dyer", Vector2(0.5 + randf_range(-0.15, 0.15), 0.20))
				Sfx.play("th_ice", at, 1.4, 0.5)
				e.take_hit(pj.inf(c, "shikokujaijin", 0.2, {"knock": 0.0, "kind": "light"})))


# ------------------------------------------------------------------ 025 Hebi Saisetsugō
static func hebi_saisetsugo(pj, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.0)
	var ar := {"RightUpperArm": Vector3(-0.62, -0.62, 0.15), "RightLowerArm": Vector3(-0.35, -0.60, 0.72)}
	var al := {"LeftUpperArm": Vector3(0.62, -0.62, 0.15), "LeftLowerArm": Vector3(0.35, -0.60, 0.72)}
	J.poz(pj, c, 1.15, 0.6, [J.K(0.0, 0.2, 0, 14, ar, al, LG.FIGHT), J.K(0.20, 0.36, 0, 18, ar, al, LG.FIGHT), J.K(0.60, 0.34, 0, 14, ar, al, LG.FIGHT), J.K(0.72, 0.14, 0, -10, J.C_R, J.C_L, LG.FIGHT), J.K(1.15, 0.1, 0, 0, J.G_R, J.G_L, LG.FIGHT)])
	Sfx.play("genjutsu", c.global_position, 0.7)
	Sfx.play("th_snake", c.global_position, 1.3, 0.7)
	var kc := [c]
	var bs: float = pj.body_scale(c)
	var g: Callable = J.kon(pj, c, "UpperChest", 2.4)
	var fl := H.on_yerel(c, "UpperChest")
	var yz := func(u: float, v: float, dis: float) -> Vector3:   # yara: sol omuzdan sağ böğre eğik
		var T: Transform3D = g.call()
		var y := T.basis.y.normalized()
		var f: Vector3 = T.basis.orthonormalized() * fl
		f = (f - y * f.dot(y)).normalized()
		var l := y.cross(f)
		var xx := (lerpf(-0.11, 0.11, u) + v * 0.75) * bs
		return T.origin + y * (lerpf(-0.17, 0.08, u) - v * 0.65) * bs + l * xx + f * (0.150 * sqrt(maxf(0.1, 1.0 - pow(xx / (0.22 * bs), 2.0))) + dis) * bs
	for q in [-1.0, 1.0]:   # iki ayrık gölge: yaranın iki dudağı, son düğümde kapanır
		J3.hortum(pj, 1.5, func(el: float) -> Array:
			if VFX.canli(kc) == null:
				return []
			var ay := lerpf(0.0, 0.034, smoothstep(0.0, 0.10, el)) * (1.0 - smoothstep(0.52, 0.64, el))
			var o := []
			for i in 11:
				var s := i / 10.0
				o.append(yz.call(s, q * ay * sin(s * PI) + 0.002, 0.002))
			return o, func(s: float): return 0.013 * bs * sin(clampf(s, 0.05, 0.95) * PI), func(_e: float, _s: float): return 0.0, func(el: float): return 1.0 - smoothstep(0.60, 0.72, el), [Color("1A0B12"), Color("4A1224"), Color("9C3044")])
	# beyaz yılanlar karşılıklı geçerek çapraz diker
	YS.suru(pj, 8, 1.05, YS.AK, func(k: int, el: float) -> Array:
		if VFX.canli(kc) == null:
			return []
		var e := el - k * 0.05
		if e < 0.0:
			return []
		var s := 1.0 if k % 2 == 0 else -1.0
		var u := (k + 0.7) / 8.6
		var gir := YS.cik(e / 0.30)
		var P0: Vector3 = yz.call(u - 0.05, s * 0.095, 0.03)
		var C: Vector3 = yz.call(u + 0.05, -s * 0.075, 0.004)
		var ort: Vector3 = yz.call(u, 0.0, 0.10 * (1.0 - smoothstep(0.25, 0.45, e)) + 0.015)
		var sn := smoothstep(0.62, 0.80, el)
		return [P0, P0.lerp(ort, 0.8), C.lerp(ort, 0.7), C, 0.0125 * bs * (1.0 - sn), 0.0, gir, 0.35 * (1.0 - smoothstep(0.2, 0.3, e)), 0.006, e * 20.0, 0.0], {"bas": 1})
	pj.after(0.6, func() -> void:
		if pj.live(c):
			pj.heal(c, c.max_hp * 0.4)
			Sfx.play("heal", c.global_position, 1.0, 0.8)
			I.serit(pj, 0.85, 0.034 * bs, [Color("D8CFC2"), Color("FFF6DC"), Color("FFFFFF")], func(u: float) -> Array:   # dikişler tek açık çizgiye iner
				if VFX.canli(kc) == null:
					return []
				var o := []
				for i in 11:
					o.append(yz.call(i / 10.0, 0.002, 0.012))
				return o, {"sa": func(u: float, s: float): return smoothstep(0.0, 0.12, u) * (1.0 - smoothstep(0.35 + 0.5 * absf(s - 0.5), 0.6 + 0.8 * absf(s - 0.5), u))}))
