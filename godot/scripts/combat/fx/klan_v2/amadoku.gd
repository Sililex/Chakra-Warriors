extends RefCounted
## Amadoku klanı (Amegakure): yağmura karışan zehir. Zehir birikir (1-5 kademe = oyunun gerçek zehir süresi); klanın öbür teknikleri bunu okur.
## Parçalar plan/blender/klan5/amadoku.py → data/fx_amadoku.bin. Malzemeler: gaz (mor öz, ekşi yeşil kıyı), sıvı, damar, semender derisi.
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const ALAN := preload("res://scripts/combat/fx/klan_v2/alan.gd")
const DOKU := preload("res://scripts/combat/fx/doku_fx.gd")
const KADEME := 2.8   # bir zehir kademesi kaç saniyelik zehir
static var _m := {}

const GUR := """
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) { vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
"""
const GAZ := """shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
uniform sampler2D derin : hint_depth_texture, repeat_disable, filter_nearest;
instance uniform float evre = 0.0;
instance uniform float yogun = 0.8;
instance uniform float yanik = 0.0;
varying vec4 vc; varying vec3 wp;
""" + GUR + """
void vertex() { vc = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX += NORMAL * (n3(wp * 1.3 + vec3(0, -TIME * 0.7, evre)) - 0.45) * 0.22; }
void fragment() {
	float n = n3(wp * 1.5 + vec3(TIME * 0.2, -TIME * 0.45, evre)) * 0.6 + n3(wp * 4.1 + vec3(0, -TIME * 0.8, evre)) * 0.4;
	float y = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(derin, SCREEN_UV).r, 1.0);
	float yum = clamp((VERTEX.z - v.z / v.w) * 1.6, 0.0, 1.0);
	float isik = clamp(dot(NORMAL, normalize((VIEW_MATRIX * vec4(0.3, 1.0, 0.2, 0.0)).xyz)) * 0.5 + 0.5, 0.0, 1.0);
	vec3 r = mix(vec3(0.05, 0.012, 0.085), vec3(0.3, 0.1, 0.4), clamp(isik * n * 1.7 - 0.12, 0.0, 1.0));
	float ic = n3(wp * 2.6 + vec3(TIME * 0.25, TIME * 0.5, evre + 9.0));   // gazın içinden süzülen asit yeşili damarlar (kenar halkası değil)
	r = mix(r, vec3(0.42, 0.72, 0.08), smoothstep(0.6, 0.78, ic) * 0.6 * isik);
	ALBEDO = mix(r, mix(vec3(1.0, 0.3, 0.05), vec3(1.0, 0.86, 0.45), n), yanik);
	ALPHA = smoothstep(0.08, 0.92, y) * smoothstep(0.3, 0.7, n + 0.1) * yogun * yum * clamp(-VERTEX.z * 0.6 - 0.4, 0.0, 1.0);
}
"""
const SIVI := """shader_type spatial;
render_mode cull_disabled;
instance uniform float evre = 0.0;
instance uniform float sonum = 0.0;
instance uniform float parla = 0.4;
varying vec4 vc; varying vec3 wp;
""" + GUR + """
void vertex() { vc = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float n = n3(wp * 5.0 + vec3(0, -TIME * 0.6, evre));
	if (n < sonum * 1.1) discard;
	float f = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.0);
	float kab = smoothstep(0.7, 0.78, n3(wp * 6.0 + vec3(0, -TIME * 0.35, 0))) ;
	ALBEDO = mix(vec3(0.09, 0.015, 0.14), vec3(0.3, 0.1, 0.38), clamp(f + kab * 0.6 + vc.g * 0.3, 0.0, 1.0));
	ROUGHNESS = 0.28; SPECULAR = 0.35;
	EMISSION = vec3(0.42, 0.85, 0.05) * (f * 0.35 + kab * 0.5 + vc.g * vc.g * 0.35) * parla * 2.0;
}
"""
const DAMAR := """shader_type spatial;
render_mode unshaded, cull_disabled;
instance uniform float buyu = 1.0;
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
varying vec4 vc;
void vertex() { vc = COLOR; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float ke_k = 1.0;
	ke_k *= ke_ad(vc.r, buyu); if (ke_k <= 0.004) { discard; }
	float nb = 0.5 + 0.5 * sin(vc.r * 22.0 - TIME * 9.0 + evre);
	ALBEDO = mix(vec3(0.28, 0.07, 0.36), vec3(0.78, 1.0, 0.2) * 1.7, nb * 0.55 + hd_sm(0.12, 0.0, buyu - vc.r));
	ALPHA = 1.0 - sonum;
	ALPHA *= ke_k;
}
"""
const DERI := """shader_type spatial;
render_mode cull_disabled;
instance uniform float hiz = 1.0;
instance uniform float agiz = 0.0;
instance uniform float isik = 1.0;
instance uniform float evre = 0.0;
varying vec4 vc; varying vec3 lp;
void vertex() { vc = COLOR; lp = VERTEX;
	float k = smoothstep(0.18, 1.0, vc.r);
	VERTEX.x += sin(TIME * 5.0 * hiz - vc.r * 8.0 + evre) * (0.05 + 0.5 * k) ;
	VERTEX.y += agiz * 0.16 * smoothstep(0.25, 0.0, vc.r) * step(0.4, lp.y); }
void fragment() {
	float ben = smoothstep(0.35, 0.75, vc.g);
	float leke = sin(lp.x * 21.0 + sin(lp.z * 9.0) * 2.0) * sin(lp.z * 13.0);
	vec3 sirt = mix(vec3(0.1, 0.11, 0.17), vec3(0.2, 0.15, 0.27), smoothstep(0.1, 0.5, leke));
	ALBEDO = mix(mix(vec3(0.86, 0.37, 0.24), sirt, smoothstep(0.16, 0.36, vc.b)), vec3(0.85, 1.0, 0.4), ben);
	ROUGHNESS = 0.22; SPECULAR = 0.6;
	EMISSION = vec3(0.6, 1.0, 0.18) * ben * (1.0 + 0.6 * sin(TIME * 4.0 + vc.r * 10.0)) * isik + vec3(0.3, 0.35, 0.5) * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0) * 0.4;
}
"""


static func mat(ad: String) -> ShaderMaterial:
	if not _m.has(ad):
		var s := Shader.new()
		s.code = Game.sh({"gaz": GAZ, "sivi": SIVI, "damar": DAMAR, "deri": DERI}[ad])
		var m := ShaderMaterial.new()
		m.shader = s
		_m[ad] = m
	return _m[ad]


static func parca(ad: String, m: String, ust: Node = null, prm := {}) -> MeshInstance3D:
	var n := O.mi(O.yukle("amadoku"), ad, mat(m), prm)
	(ust if ust != null else O.sahne()).add_child(n)
	return n


static func _k() -> float:
	return sqrt(maxf(1.0, VFX.yog))


static func kademe(e: Node) -> int:
	return clampi(int(ceil(DOKU.left(e) / KADEME)), 0, 5)


static func zehirle(pj, hedefler: Array, doz := KADEME) -> void:
	for e in hedefler:
		if not pj.live(e):
			continue
		var once := kademe(e)
		DOKU.add(e, doz)
		var son := kademe(e)
		if son > once:
			Combat.popup_text(e.global_position + Vector3.UP * 2.35, Lang.t("Zehir %d/5") % son, Color(0.72, 0.95, 0.3))


static func isilt(at: Vector3, enerji: float, menzil: float, sure := 0.4) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = at
	var l = O.isik(n, enerji, menzil, Color(0.68, 0.95, 0.3))
	O.surec(n, sure, func(x: float):
		if l != null and is_instance_valid(l):
			l.light_energy = enerji * (1.0 - x / sure))


static func _yer(pj, c: Node3D, t, uzak: float) -> Vector3:
	var tt = pj.tg(c, t, uzak + 6.0)
	return pj.gp(tt.global_position if tt != null and pj.live(tt) else c.global_position + pj.fwd(c, tt) * uzak * 0.6)


## Tek gaz kümesi: büyür, yükselir, seyrelir
static func puf(at: Vector3, boy: float, sure: float, git := Vector3.ZERO, yogun := 0.85) -> void:
	var d := parca("duman", "gaz", null, {"yogun": 0.0})
	d.rotation.y = randf() * TAU
	O.surec(d, sure, func(x: float):
		var u := x / sure
		d.global_position = at + git * (1.0 - pow(1.0 - u, 2.0)) + Vector3.UP * 0.5 * u
		d.scale = Vector3.ONE * boy * (0.35 + 0.65 * (1.0 - pow(1.0 - u, 3.0)))
		d.set_instance_shader_parameter("yogun", yogun * clampf(u * 8.0, 0.0, 1.0) * pow(1.0 - u, 0.8)))


## Zehirli tacın patlaması + yerde kalan birikinti ve damar
static func patla(pj, at: Vector3, boy: float, iz := 6.0) -> void:
	var t := parca("tac", "sivi", null, {"parla": 0.9})
	t.global_position = at
	t.rotation.y = randf() * TAU
	O.surec(t, 0.65, func(x: float):
		var u := 1.0 - pow(1.0 - minf(x / 0.35, 1.0), 3.0)
		t.scale = Vector3(0.3 + 0.9 * u, 0.2 + 1.0 * sin(u * PI * 0.72), 0.3 + 0.9 * u) * boy
		t.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.35, 0.0, 1.0)))
	var yer: Vector3 = pj.gp(at)
	for q in [["gol", "sivi", 0.7], ["damar", "damar", 1.25]]:
		var g := parca(q[0], q[1], null, {"buyu": 0.0, "parla": 0.35})
		g.global_position = yer + Vector3.UP * 0.02
		g.rotation.y = randf() * TAU
		var b: float = boy * q[2]
		O.surec(g, iz, func(x: float):
			var u := 1.0 - pow(1.0 - minf(x / 0.4, 1.0), 3.0)
			g.scale = Vector3(b * maxf(u, 0.05), 1.0, b * maxf(u, 0.05))
			g.set_instance_shader_parameter("buyu", clampf(x / 0.5, 0.0, 1.05))
			g.set_instance_shader_parameter("sonum", clampf((x - iz + 1.4) / 1.4, 0.0, 1.0)))
	isilt(at + Vector3.UP * 0.6, 3.0, boy * 3.0)


## Yerde kalan zehirli hava: yavaş seyrelir, rüzgâr dağıtır, ateş değerse parlayıp yanar
static func bulut(pj, c: Node3D, at: Vector3, r: float, jid: String, dogal: float, doz: float) -> Node3D:
	var a = ALAN.kur(c, at, r, {"dogal": dogal, "ruzgar_k": 1.1, "ates_k": 0.2})
	var ps := []
	var n := clampi(int(r * 3.4), 10, 24)
	for i in n:
		var ac := i * 2.4
		var u := r * 0.72 * sqrt(float(i) / n)
		var d := parca("duman", "gaz", a, {"yogun": 0.0})
		d.position = Vector3(cos(ac) * u, 0.05 + 0.25 * (i % 3), sin(ac) * u)
		d.rotation.y = ac
		ps.append([d, r * (0.34 + 0.07 * (i % 4)), u / r, i])
	var h := {"yan": -1.0}
	a.ciz = func(al, dt):
		var y := 0.0
		if h["yan"] >= 0.0:
			h["yan"] += dt
			y = clampf(h["yan"] / 0.15, 0.0, 1.0)
		for s in ps:
			var g := 1.0 - pow(1.0 - clampf((al.yas - s[2] * 0.45) / 0.8, 0.0, 1.0), 3.0)
			s[0].scale = Vector3(1, 0.75, 1) * s[1] * maxf(0.05, g) * (1.0 + 0.25 * y)
			s[0].rotation.y += dt * 0.12 * (1 if s[3] % 2 else -1)
			s[0].set_instance_shader_parameter("yogun", 0.95 * g * clampf(al.guc * 2.5, 0.0, 1.0))
			s[0].set_instance_shader_parameter("yanik", y)
	a.tik = func(al, ic):
		if al.yas > 0.4 and h["yan"] < 0.0:
			zehirle(pj, ic, doz)
			var cc = al.sahip()
			if not ic.is_empty() and cc != null and jid != "":
				pj.hit(cc, al.global_position + Vector3.UP, al.r, pj.inf(cc, jid, 0.04, {"knock": 0.0, "kind": "light"}))
	a.ates_fn = func(al):
		if h["yan"] >= 0.0:
			return
		h["yan"] = 0.0
		al.dogal = 1.6
		var cc = al.sahip()
		if cc != null:
			pj.hit(cc, al.global_position + Vector3.UP, al.r, pj.inf(cc, "amadoku_dokugiri", 0.8, {"knock": 9.0, "launch": 4.0, "kind": "heavy", "element": "katon", "burn": 3.0}))
		Sfx.play("boom", al.global_position, 1.1, 0.9)
	return a


# 1 — Dokuiki: ağızdan koni biçiminde ağır zehirli nefes
static func dokuiki(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.95)
	var tt = pj.tg(c, t, 12.0)
	var k := _k()
	Sfx.play("th_smoke", c.global_position, 0.8, 0.9)
	for i in 9:
		pj.after(0.07 * i, func():
			if not pj.live(c):
				return
			var fw: Vector3 = pj.fwd(c, tt).rotated(Vector3.UP, sin(i * 2.2) * 0.24)
			puf(c.global_position + Vector3.UP * 1.45 + fw * 0.5, (1.7 + 0.26 * i) * k, 1.7, fw * (7.0 + 0.4 * i) * k - Vector3.UP * 1.2)
			if i % 3 == 2:
				var h := []
				for q in 3:
					h.append_array(pj.hit(c, c.global_position + Vector3.UP + fw * (2.0 + 2.6 * q) * k, 1.3 + 0.7 * q, pj.inf(c, "amadoku_dokuiki", 0.18, {"knock": 2.0, "kind": "light", "dir": fw}), h))
				zehirle(pj, h, 1.6))


# 2 — Dokubari: kesesi dolu beş kıvrık iğne; her saplanan bir kademe zehir bırakır
static func dokubari(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.4)
	var tt = pj.tg(c, t, 28.0)
	for i in 5:
		pj.after(0.05 * i, func():
			if not pj.live(c):
				return
			var el: Vector3 = c.global_position + Vector3.UP * 1.35
			var fw: Vector3 = pj.fwd(c, tt)
			if tt != null and pj.live(tt):
				fw = (tt.global_position + Vector3.UP * 1.05 - el).normalized()
			fw = fw.rotated(Vector3.UP, (i - 2) * 0.035)
			var pr := Projectile.new()
			pr.shooter = c; pr.vel = fw * 48.0; pr.radius = 0.24; pr.life = 0.9
			pr.info = pj.inf(c, "amadoku_dokubari", 0.13, {"knock": 1.0, "kind": "light", "dir": fw})
			var g := parca("sert_igne", "sivi", pr, {"parla": 1.6})
			g.scale = Vector3.ONE * 2.2
			var iz := parca("damla", "sivi", pr, {"parla": 1.5})
			iz.rotation.x = PI * 0.5
			iz.scale = Vector3(0.8, 3.2, 0.8)
			pr.on_hit = func(p: Vector3, hd):
				puf(p, 0.5, 0.7)
				if hd != null: zehirle(pj, [hd], KADEME * 0.7)
			pj.get_tree().current_scene.add_child(pr)
			pr.global_position = el + fw * 0.6 + fw.cross(Vector3.UP) * (i - 2) * 0.1
			pr.look_at(pr.global_position + fw, Vector3.UP)
			Sfx.play("throw_shuriken", el, 1.4, 0.6))


# 3 — Dokugiri: alana çöken zehirli sis
static func dokugiri(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.9)
	var at := _yer(pj, c, t, 14.0)
	bulut(pj, c, at, 7.5 * _k(), "amadoku_dokugiri", 0.045, 1.1)
	Sfx.play("th_smoke", at, 0.6, 1.1)


# 4 — Dokushō: avucundaki keseyi rakibin göğsünde patlatır; rakip ne kadar zehirliyse o kadar ağır
static func dokusho(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.5)
	var tt = pj.tg(c, t, 5.0)
	var fw: Vector3 = pj.fwd(c, tt)
	var bas: Vector3 = c.global_position
	var git := 1.4
	if tt != null and pj.live(tt):
		git = clampf((tt.global_position - bas).length() - 1.1, 0.0, 4.0)
	pj.every(0.1, 0.016, func(_i, k):
		if pj.live(c): c.global_position = Vector3(bas.x, c.global_position.y, bas.z) + fw * git * k)
	pj.after(0.13, func():
		if not pj.live(c):
			return
		var el: Vector3 = c.global_position + Vector3.UP * 1.2 + fw * 0.9
		var kd := kademe(tt) if tt != null and is_instance_valid(tt) else 0
		var h: Array = pj.hit(c, el, 1.4, pj.inf(c, "amadoku_dokusho", 0.5 + 0.22 * kd, {"knock": 5.0 + kd, "kind": "heavy", "melee": true, "dir": fw, "hitstop": 0.05 + 0.012 * kd}))
		zehirle(pj, h, KADEME)
		patla(pj, el - Vector3.UP * 0.1, 0.7 + 0.16 * kd, 4.0)
		puf(el + fw * 0.6, 1.0 + 0.2 * kd, 1.0, fw * 1.5)
		Sfx.play("th_palm", el, 0.75, 1.0)
		Sfx.play("water", el, 1.5, 0.5))


# 5 — Doku Bunshin: içi gaz dolu kopya
static func doku_bunshin(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.4)
	var p: Vector3 = pj.gp(c.global_position + c.global_transform.basis.x * 2.0)
	puf(p + Vector3.UP * 0.6, 1.3, 0.8)
	pj.decoy(c, p, 25.0, func(at: Vector3):
		patla(pj, at, 1.5)
		Sfx.play("poof", at, 0.6, 1.0)
		if pj.live(c):
			zehirle(pj, pj.hit(c, at + Vector3.UP, 3.8, pj.inf(c, "amadoku_doku_bunshin", 0.5, {"knock": 6.0, "kind": "heavy"})), KADEME)
			bulut(pj, c, at, 4.2, "", 0.12, 0.8))
	Sfx.play("th_smoke", p, 1.1, 0.7)


# 6 — Dokuame: dar bir alana yağan zehir; yerde biriken göller büyür
static func dokuame(pj, c: Node3D, t) -> void:
	pj.busy(c, 1.2)
	var r := 8.5 * _k()
	var at := _yer(pj, c, t, 16.0)
	var a = ALAN.kur(c, at, r, {"dogal": 0.085, "ruzgar_k": 0.4})
	var p := GPUParticles3D.new()
	p.amount = 700; p.lifetime = 0.55; p.position.y = 9.0; p.preprocess = 0.1
	p.visibility_aabb = AABB(Vector3(-r, -11, -r), Vector3(r * 2, 13, r * 2))
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	pm.emission_ring_axis = Vector3.UP; pm.emission_ring_height = 0.5; pm.emission_ring_radius = r; pm.emission_ring_inner_radius = 0.0
	pm.direction = Vector3.DOWN; pm.spread = 1.0; pm.initial_velocity_min = 16.0; pm.initial_velocity_max = 18.0; pm.gravity = Vector3.ZERO
	pm.scale_min = 0.6; pm.scale_max = 1.2
	p.process_material = pm
	p.draw_pass_1 = (O.yukle("amadoku")["m"] as Dictionary).get("damla")
	p.material_override = mat("sivi")
	a.add_child(p)
	var gl := []
	for i in 7:
		var ac := i * 2.4
		var g := parca("gol", "sivi", a, {"parla": 0.3})
		g.position = Vector3(cos(ac), 0, sin(ac)) * r * 0.75 * sqrt(i / 7.0) + Vector3.UP * 0.025
		g.rotation.y = ac
		gl.append(g)
	for i in 6:
		var b := parca("duman", "gaz", a, {"yogun": 0.55})
		b.position = Vector3(cos(i * 1.05), 0, sin(i * 1.05)) * r * 0.5 + Vector3.UP * 9.2
		b.scale = Vector3(r * 0.5, r * 0.22, r * 0.5)
	a.ciz = func(al, _dt):
		p.emitting = al.guc > 0.12
		for i in gl.size():
			var b := r * 0.36 * clampf(al.yas / (1.5 + 0.5 * i), 0.02, 1.0)
			gl[i].scale = Vector3(b, 1.0, b)
			gl[i].set_instance_shader_parameter("sonum", clampf(1.0 - al.guc * 7.0, 0.0, 1.0))
	a.tik = func(al, ic):
		var cc = al.sahip()
		if cc == null or al.yas < 0.6 or al.guc < 0.1:
			return
		if not ic.is_empty():
			pj.hit(cc, al.global_position + Vector3.UP, al.r, pj.inf(cc, "amadoku_dokuame", 0.075, {"knock": 0.0, "kind": "light"}))
			zehirle(pj, ic, 1.2)
		Sfx.play("water", al.global_position, 1.7, 0.35)
	Sfx.play("water", at, 0.8, 0.8)


# 7 — Dokuwana: toprağa gömülen lake kapsül; üstüne basılınca açılır
static func dokuwana(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.5)
	var eski: Array = pj.get_tree().get_nodes_in_group("amadoku_tuzak").filter(func(n): return n.sahip() == c)
	if eski.size() >= 3:   # en çok üç kapsül: en eskisi sökülür
		eski[0].remove_from_group("amadoku_tuzak")
		eski[0].guc = 0.0
	var at: Vector3 = pj.gp(c.global_position + pj.fwd(c, null) * 1.6)
	var a = ALAN.kur(c, at, 1.9, {"dogal": 0.004})
	a.add_to_group("amadoku_tuzak")
	var tz := parca("sert_tuzak", "sivi", a, {"parla": 0.9})
	tz.scale = Vector3.ONE * 1.6
	a.ciz = func(al, _dt):
		tz.position.y = 0.12 - 0.17 * clampf((al.yas - 0.5) / 1.2, 0.0, 1.0)   # toprağa gömülür, yalnız ışığı görünür
		tz.set_instance_shader_parameter("parla", 0.5 + 0.4 * sin(al.yas * 3.0))
	a.tik = func(al, ic):
		if ic.is_empty() or al.yas < 1.0 or al.guc <= 0.0:
			return
		al.guc = 0.0
		var cc = al.sahip()
		var p: Vector3 = al.global_position
		patla(pj, p, 2.1, 8.0)
		Sfx.play("pop", p, 0.6, 1.0)
		var h: Array = pj.hit(cc, p + Vector3.UP, 3.6, pj.inf(cc, "amadoku_dokuwana", 0.8, {"knock": 3.0, "launch": 5.0, "kind": "heavy"}))
		zehirle(pj, h, KADEME * 2.0)
		bulut(pj, cc, p, 5.0, "amadoku_dokuwana", 0.09, 0.9)
	Sfx.play("click", at, 0.8, 0.8)


# 8 — Shibire: ağır, yapışkan tek zehir topu; kaslara işler, kademe arttıkça felç uzar
static func shibire(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.55)
	var tt = pj.tg(c, t, 22.0)
	var el: Vector3 = c.global_position + Vector3.UP * 1.4
	var fw: Vector3 = pj.fwd(c, tt)
	if tt != null and pj.live(tt):
		fw = (tt.global_position + Vector3.UP * 1.1 - el).normalized()
	var pr := Projectile.new()
	pr.shooter = c; pr.vel = fw * 27.0; pr.radius = 0.5; pr.life = 1.3
	pr.info = pj.inf(c, "amadoku_shibire", 0.35, {"knock": 1.0, "kind": "light", "dir": fw})
	var g := parca("gol", "sivi", pr, {"parla": 1.3})
	var g2 := parca("gol", "sivi", pr, {"parla": 1.3})
	g2.rotation = Vector3(PI, 0.7, 0)
	pr.on_tick = func(p, dt):
		for q in [g, g2]:
			if is_instance_valid(q):
				q.scale = Vector3(0.42 + 0.05 * sin(p.life * 40.0), 7.0, 0.42 - 0.05 * sin(p.life * 40.0))
				q.rotate_object_local(Vector3.UP, dt * 5.0)
		if randf() < dt * 22.0: puf(p.global_position, 0.45, 0.6, Vector3.ZERO, 0.6)
	pr.on_hit = func(p: Vector3, hd):
		patla(pj, p - Vector3.UP * 0.5, 1.0)
		Sfx.play("water", p, 0.8, 0.8)
		if hd != null:
			zehirle(pj, [hd], KADEME)
			pj.st(hd, "paralyze", 0.6 + 0.3 * kademe(hd))
			pj.st(hd, "stun", 0.6 + 0.3 * kademe(hd))
			var d := parca("damar", "damar", hd, {"buyu": 0.0})
			d.position = Vector3(0, 1.1, -0.3)
			d.rotation.x = PI * 0.5
			d.scale = Vector3.ONE * 0.75
			O.surec(d, 1.8, func(x: float):
				d.set_instance_shader_parameter("buyu", clampf(x / 0.4, 0.0, 1.05))
				d.set_instance_shader_parameter("sonum", clampf((x - 1.3) / 0.5, 0.0, 1.0)))
	pj.get_tree().current_scene.add_child(pr)
	pr.global_position = el + fw * 0.7
	Sfx.play("throw", el, 0.7, 0.9)


# 9 — Dokubaku: rakiplerdeki birikmiş zehri bir anda patlatır; zehir harcanır
static func dokubaku(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.6)
	var n := 0
	for e in pj.enemies_near(c, c.global_position, 24.0):
		var kd := kademe(e)
		if kd <= 0:
			continue
		n += 1
		var bag := O.zb(e)
		var d := parca("damar", "damar", null, {"buyu": 0.0})
		O.surec(d, 0.5, func(x: float):
			var ee = bag.get_ref()
			if ee != null:
				d.global_position = pj.gp(ee.global_position) + Vector3.UP * 0.04
			d.scale = Vector3.ONE * (0.8 + 0.4 * kd)
			d.set_instance_shader_parameter("buyu", clampf(1.05 - x / 0.4, 0.0, 1.05)))
		pj.after(0.42, func():
			var ee = bag.get_ref()
			if ee == null or not pj.live(c) or not pj.live(ee):
				return
			var p: Vector3 = ee.global_position
			(ee.statuses as Dictionary).erase("poison")
			pj.hit(c, p + Vector3.UP, 0.9 + 0.2 * kd, pj.inf(c, "amadoku_dokubaku", 0.34 * kd, {"knock": 4.0 + 2.0 * kd, "launch": 2.0 + kd, "kind": "heavy", "hitstop": 0.03 * kd}))
			patla(pj, p + Vector3.UP * 0.3, 0.8 + 0.42 * kd, 7.0)
			for q in 3: puf(p + Vector3.UP, 0.8 + 0.25 * kd, 1.1, Vector3(cos(q * 2.1), 0.4, sin(q * 2.1)) * (1.0 + 0.4 * kd))
			Sfx.play("boom", p, 1.5 - 0.12 * kd, 0.5 + 0.12 * kd))
	if n == 0:
		Combat.popup_text(c.global_position + Vector3.UP * 2.2, Lang.t("Yakında zehirli rakip yok"), Color(0.75, 0.85, 0.5))
	Sfx.play("chakra", c.global_position, 0.7, 0.7)


# 10 — Kuchiyose: Hitomoshi Imori: birikintiden çıkan fenerli semender hedefe süzülür, ısırır, felç eden gaz üfler, suya geri dalar
static func hitomoshi_imori(pj, c: Node3D, t) -> void:
	pj.busy(c, 1.1)
	var tt = pj.tg(c, t, 26.0)
	var fw: Vector3 = pj.fwd(c, tt)
	var bas: Vector3 = pj.gp(c.global_position + fw * 2.2 + fw.cross(Vector3.UP) * 2.2)
	var son: Vector3 = pj.gp(tt.global_position if tt != null and pj.live(tt) else bas + fw * 10.0)
	var yon := (son - bas) * Vector3(1, 0, 1)
	yon = yon.normalized() if yon.length() > 0.5 else fw
	son = pj.gp(son - yon * 3.4)
	var k := 2.3 * _k()
	for q in [bas, son]:
		var g := parca("gol", "sivi", null, {"parla": 0.4})
		g.global_position = q + Vector3.UP * 0.03
		var gec := 0.0 if q == bas else 2.6
		O.surec(g, 5.4, func(x: float):
			var u := clampf((x - gec) / 0.5, 0.0, 1.0)
			g.scale = Vector3(4.6 * maxf(u, 0.01), 1.4, 4.6 * maxf(u, 0.01))
			g.set_instance_shader_parameter("sonum", clampf((x - 4.4) / 1.0, 0.0, 1.0)))
	var im := Node3D.new()
	O.sahne().add_child(im)
	im.scale = Vector3.ONE * k
	var gv := []
	for ad in ["imori_govde", "imori_solungac", "imori_cene"]:
		var m := parca(ad, "deri", im)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		gv.append(m)
	var h := {"isir": false, "gaz": 0}
	var bag := O.zb(c)
	O.surec(im, 5.2, func(x: float):
		var cc = bag.get_ref()
		var cik := 1.0 - pow(1.0 - clampf((x - 0.25) / 0.45, 0.0, 1.0), 3.0)
		var yol := smoothstep(0.7, 1.35, x)
		var bat := smoothstep(4.2, 5.0, x)
		var p: Vector3 = pj.gp(bas.lerp(son, yol))
		im.global_position = p + Vector3.UP * ((cik - 1.0) * 1.3 - bat * 1.3) * k
		im.look_at(im.global_position + yon, Vector3.UP)
		im.rotate_object_local(Vector3.RIGHT, 0.5 * (1.0 - cik) - 0.35 * bat)
		var ag := clampf(sin(clampf((x - 1.0) / 0.45, 0.0, 1.0) * PI) * 1.2 + (0.8 if x > 1.7 and x < 3.7 else 0.0), 0.0, 1.0)
		for m in gv:
			m.set_instance_shader_parameter("hiz", 2.6 if yol > 0.0 and yol < 1.0 else 0.8)
			m.set_instance_shader_parameter("agiz", ag)
			m.set_instance_shader_parameter("isik", 1.2 + 1.8 * ag)
		gv[2].rotation.x = -0.35 * ag
		if x > 1.3 and not h["isir"] and pj.live(cc):
			h["isir"] = true
			var e: Array = pj.hit(cc, p + yon * 1.8 * k * 0.6 + Vector3.UP * 1.2, 2.9, pj.inf(cc, "amadoku_hitomoshi_imori", 1.1, {"knock": 6.0, "launch": 3.0, "kind": "heavy", "dir": yon, "hitstop": 0.1}))
			zehirle(pj, e, KADEME * 1.6)
			Sfx.play("bite", p, 0.7, 1.1)
		if x > 1.8 + 0.14 * h["gaz"] and h["gaz"] < 13 and pj.live(cc):
			h["gaz"] += 1
			var a: Vector3 = p + yon * 1.0 * k + Vector3.UP * 0.4 * k
			puf(a, 1.9 + 0.08 * h["gaz"], 1.9, yon.rotated(Vector3.UP, sin(h["gaz"] * 1.7) * 0.5) * 8.0)
			if h["gaz"] % 3 == 0:
				var e2: Array = pj.hit(cc, a + yon * 4.0, 4.6, pj.inf(cc, "amadoku_hitomoshi_imori", 0.14, {"knock": 1.0, "kind": "light", "dir": yon}))
				zehirle(pj, e2, 1.8)
				for q in e2: pj.st(q, "stun", 0.55))
	isilt(bas + Vector3.UP, 3.0, 9.0, 1.2)
	Sfx.play("summon", bas, 1.0, 0.8)
	Sfx.play("water", bas, 0.7, 1.0)
	pj.after(1.75, func(): Sfx.play("th_smoke", son, 0.6, 1.2))
