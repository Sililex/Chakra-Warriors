extends RefCounted
## Kōsetsu klanı (Shimogakure): kar, kırağı ve iğne buz. Parçalar plan/blender/klan5/kosetsu.py → data/fx_kosetsu.bin.
## Üç kendi malzemesi: buz (içi koyu, kenarı parlak), kar (mat, pırıltılı), soğuk hava (yumuşak, yere yatan).
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const ALAN := preload("res://scripts/combat/fx/klan_v2/alan.gd")
static var _m := {}

const GURULTU := """
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) { vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
"""
const BUZ := """shader_type spatial;
render_mode cull_back;
instance uniform float evre = 0.0;
instance uniform float sonum = 0.0;
instance uniform float buyu = 1.0;   // kökten uca büyüme
varying vec4 vc; varying vec3 wp;
""" + GURULTU + """
void vertex() { vc = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	if (vc.r > buyu + 0.02) discard;
	float n = n3(wp * 7.0) * 0.6 + n3(wp * 19.0) * 0.4;
	if (n < sonum * 1.1) discard;
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.2);
	float damar = smoothstep(0.47, 0.5, n3(wp * vec3(9.0, 2.5, 9.0) + evre)) * smoothstep(0.55, 0.51, n3(wp * vec3(9.0, 2.5, 9.0) + evre));
	ALBEDO = mix(vec3(0.16, 0.42, 0.56), vec3(0.86, 0.96, 1.0), clamp(f * 0.8 + vc.g * 0.45 + damar * 0.5, 0.0, 1.0));
	ROUGHNESS = 0.12; SPECULAR = 0.7;
	EMISSION = vec3(0.45, 0.82, 1.0) * (f * 0.7 + damar * 0.35 + smoothstep(0.12, 0.0, abs(vc.r - buyu)) * 1.6 * step(buyu, 0.98));
}
"""
const KAR := """shader_type spatial;
render_mode cull_disabled;
instance uniform float evre = 0.0;
instance uniform float sonum = 0.0;
instance uniform float isi = 0.12;
instance uniform float serit = 0.0;   // 1: rüzgârda uzayan yırtık kar çizgileri
varying vec4 vc; varying vec3 wp;
""" + GURULTU + """
void vertex() { vc = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float n = n3(wp * 5.0 + evre);
	ALPHA = clamp(vc.a * 1.6 - sonum * 1.7 + (n - 0.5) * 0.9, 0.0, 1.0);
	float cz = n3(vec3(UV.x * 11.0 + TIME * 0.8, UV.y * 13.0, evre)) * 0.6 + n3(vec3(UV.x * 34.0 + TIME * 2.0, UV.y * 30.0, evre)) * 0.4;
	ALPHA *= mix(1.0, smoothstep(0.42, 0.72, cz) * 0.8, serit);
	ALBEDO = mix(vec3(0.66, 0.79, 0.9), vec3(0.97, 0.99, 1.0), clamp(0.35 + vc.g * 0.6 + n * 0.3, 0.0, 1.0));
	ROUGHNESS = 0.9;
	float pir = step(0.965, h3(floor(wp * 55.0))) * (1.0 - smoothstep(0.22, 0.5, length(fract(wp * 55.0) - 0.5))) * (0.5 + 0.5 * sin(TIME * 5.0 + h3(floor(wp * 55.0)) * 90.0));
	EMISSION = vec3(0.7, 0.9, 1.0) * (isi * (0.4 + vc.g) + pir * 1.4);
}
"""
const SOGUK := """shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform sampler2D derin : hint_depth_texture, repeat_disable, filter_nearest;
instance uniform float evre = 0.0;
instance uniform float yogun = 0.6;
varying vec4 vc; varying vec3 wp;
""" + GURULTU + """
void vertex() { vc = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX.y += (n3(wp * 0.7 + vec3(TIME * 0.3, 0, evre)) - 0.4) * 0.25 * vc.a; }
void fragment() {
	float n = n3(wp * vec3(0.8, 1.6, 0.8) + vec3(TIME * 0.22, -TIME * 0.05, evre)) * 0.65 + n3(wp * 2.6 - vec3(TIME * 0.35, 0, 0)) * 0.35;
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(derin, SCREEN_UV).r, 1.0);
	float yum = clamp((VERTEX.z - v.z / v.w) * 1.4, 0.0, 1.0);
	ALBEDO = mix(vec3(0.58, 0.74, 0.86), vec3(0.95, 0.985, 1.0), n);
	ALPHA = clamp(vc.a * 1.5, 0.0, 1.0) * smoothstep(0.2, 0.75, n) * yogun * yum * clamp(-VERTEX.z * 0.5 - 0.3, 0.0, 1.0);
}
"""


static func mat(ad: String) -> ShaderMaterial:
	if not _m.has(ad):
		var s := Shader.new()
		s.code = Game.sh({"buz": BUZ, "kar": KAR, "soguk": SOGUK}[ad])
		var m := ShaderMaterial.new()
		m.shader = s
		_m[ad] = m
	return _m[ad]


static func parca(ad: String, m: String, ust: Node = null, prm := {}) -> MeshInstance3D:
	var n := O.mi(O.yukle("kosetsu"), ad, mat(m), prm)
	(ust if ust != null else O.sahne()).add_child(n)
	return n


static func _k() -> float:
	return sqrt(maxf(1.0, VFX.yog))


## Havada süzülen kırağı pulları (altıgen küçük pul; ışıkta parlar, yavaş döner)
static func pullar(at: Vector3, adet: int, yaricap: float, hiz: float, sure := 1.4, yon := Vector3.UP, ac := 80.0) -> void:
	var p := GPUParticles3D.new()
	p.amount = adet; p.lifetime = sure; p.one_shot = true; p.explosiveness = 0.92
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = yaricap; pm.direction = yon; pm.spread = ac
	pm.initial_velocity_min = hiz * 0.35; pm.initial_velocity_max = hiz
	pm.damping_min = hiz * 0.8; pm.damping_max = hiz * 1.4
	pm.gravity = Vector3(0.3, -0.9, 0.1); pm.angle_max = 360.0; pm.angular_velocity_min = -120.0; pm.angular_velocity_max = 120.0
	pm.scale_min = 0.35; pm.scale_max = 1.0
	var c := Curve.new(); c.add_point(Vector2(0, 0.3)); c.add_point(Vector2(0.15, 1)); c.add_point(Vector2(1, 0))
	var ct := CurveTexture.new(); ct.curve = c; pm.scale_curve = ct
	p.process_material = pm
	var d := CylinderMesh.new(); d.top_radius = 0.035; d.bottom_radius = 0.035; d.height = 0.006; d.radial_segments = 6; d.rings = 0
	if not _m.has("pul"):
		var sm := StandardMaterial3D.new()
		sm.albedo_color = Color(0.9, 0.97, 1.0); sm.emission_enabled = true; sm.emission = Color(0.5, 0.8, 1.0); sm.emission_energy_multiplier = 0.8; sm.roughness = 0.2
		_m["pul"] = sm
	d.material = _m["pul"]; p.draw_pass_1 = d
	O.sahne().add_child(p)
	p.global_position = at
	p.emitting = true
	p.get_tree().create_timer(sure + 0.3).timeout.connect(p.queue_free)


static func ay(at: Vector3, enerji: float, menzil: float, sure: float) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = at
	var l = O.isik(n, enerji, menzil, Color(0.55, 0.85, 1.0))
	O.surec(n, sure, func(x: float):
		if l != null and is_instance_valid(l):
			l.light_energy = enerji * (1.0 - x / sure))


static func usut(pj, hedefler: Array, sure: float) -> void:
	for e in hedefler:
		pj.st(e, "chilled", sure)


static func _yer(pj, c: Node3D, t, uzak: float) -> Vector3:
	var tt = pj.tg(c, t, uzak + 6.0)
	return pj.gp(tt.global_position if tt != null and pj.live(tt) else c.global_position + pj.fwd(c, tt) * uzak * 0.6)


# 1 — Shimogiri: nefesle yere yayılan buz gibi hava; içindeki klan ninjası seçilmez, düşman üşür. Rüzgâr dağıtır, ateş ısıtır.
static func shimogiri(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.7)
	var r := 10.0 * _k()
	var at: Vector3 = pj.gp(c.global_position)
	var a = ALAN.kur(c, at, r, {"dogal": 0.028, "ates_k": 0.9, "ruzgar_k": 1.2})
	var ys := []
	for i in 13:
		var ac := i * 2.4
		var u := r * 0.72 * sqrt(i / 13.0)
		var y := parca("sis", "soguk", a, {"yogun": 0.0})
		y.global_position = pj.gp(at + Vector3(cos(ac) * u, 0, sin(ac) * u)) + Vector3.UP * (0.05 + 0.32 * (i % 3))
		y.rotation.y = ac
		ys.append([y, 1.0 + u * 0.05, r * (0.4 + 0.08 * (i % 3))])
	a.ciz = func(al, _dt):
		for s in ys:
			var g := clampf((al.yas * 9.0 - (s[1] - 1.0) * 20.0) / 6.0, 0.0, 1.0)
			s[0].scale = Vector3(s[2] * (0.35 + 0.65 * g), 3.4 * g + 0.2, s[2] * (0.35 + 0.65 * g))
			s[0].set_instance_shader_parameter("yogun", 0.75 * g * clampf(al.guc * 2.2, 0.0, 1.0))
	a.tik = func(al, ic):
		usut(pj, ic, 1.2)
		var cc = al.sahip()
		if cc != null and al.icinde(cc.global_position):
			_buff(cc, "kosetsu_shimogiri", 0.9, {"stealth": 0.9})
	pullar(at + Vector3.UP * 0.8, 60, 2.5, 6.0, 2.6)
	Sfx.play("wind", at, 0.7, 0.9)
	Sfx.play("th_ice", at, 0.7, 0.4)


static func _buff(c: Node3D, ad: String, sure: float, m: Dictionary) -> void:
	if c is Player:
		Buffs.add(ad, sure, m)
	elif c.has_method("add_buff"):
		c.add_buff(ad, sure, m)


# 2 — Tsurara: parmak aralarında donan üç saçak buzu; saplandığı yer kırağı tutar
static func tsurara(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.35)
	var tt = pj.tg(c, t, 30.0)
	var el: Vector3 = c.global_position + Vector3.UP * 1.35
	var fw: Vector3 = pj.fwd(c, tt)
	if tt != null and pj.live(tt):
		fw = (tt.global_position + Vector3.UP * 1.0 - el).normalized()
	for i in 3:
		var y := fw.rotated(Vector3.UP, (i - 1) * 0.055)
		pj.after(0.07 * i, func():
			if not pj.live(c):
				return
			var pr := Projectile.new()
			pr.shooter = c; pr.vel = y * 44.0; pr.radius = 0.28; pr.life = 1.0
			pr.info = pj.inf(c, "kosetsu_tsurara", 0.3, {"knock": 2.0, "kind": "light", "element": "hyoton", "dir": y})
			var g := parca("sert_tsurara", "buz", pr)
			g.scale = Vector3.ONE * 2.3 * _k()
			var hz := {"t": 0.0}
			pr.on_tick = func(pp, dt):
				hz["t"] += dt
				if is_instance_valid(g):
					g.rotate_object_local(Vector3.FORWARD, dt * 16.0)
				if hz["t"] > 0.018:   # arkasında asılı kalan kırağı çizgisi
					hz["t"] = 0.0
					pullar(pp.global_position, 3, 0.05, 0.5, 0.6, -y, 25.0)
			pr.on_hit = func(p: Vector3, h):
				pullar(p, 22, 0.12, 4.5, 0.8)
				Sfx.play("th_ice", p, 1.3, 0.6)
				if h != null:
					pj.st(h, "chilled", 2.5)
				else:
					_egrelti(pj, p, 4, 0.9, 5.0)
			pj.get_tree().current_scene.add_child(pr)
			pr.global_position = el + fw * 0.6 + fw.cross(Vector3.UP) * (i - 1) * 0.16
			pr.look_at(pr.global_position + y, Vector3.UP)
			Sfx.play("throw_kunai", el, 1.2, 0.7))


## Yerde uzayan eğrelti kırağı (camdaki buz çiçeği): kökten uca büyür, sonra yavaş erir
static func _egrelti(pj, at: Vector3, adet: int, boy: float, sure: float) -> void:
	for i in adet:
		var e := parca("egrelti", "buz", null, {"buyu": 0.0})
		e.global_position = pj.gp(at) + Vector3.UP * 0.02
		e.rotation.y = TAU * i / adet + randf() * 0.5
		e.scale = Vector3(boy, 1.6, boy) * randf_range(0.8, 1.2)
		O.surec(e, sure, func(x: float):
			e.set_instance_shader_parameter("buyu", clampf(x / 0.45, 0.0, 1.05))
			e.set_instance_shader_parameter("sonum", clampf((x - sure + 1.2) / 1.2, 0.0, 1.0)))


# 3 — Yuki Bunshin: sıkıştırılmış kar kopya; vurulunca çöken kar yakındakini üşütür
static func yuki_bunshin(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.4)
	for s in [-1.0, 1.0]:
		var p: Vector3 = pj.gp(c.global_position + c.global_transform.basis.x * 2.2 * s)
		_coken_kar(p, 0.7)
		pj.decoy(c, p, 25.0, func(at: Vector3):
			_coken_kar(at, 1.3)
			ay(at + Vector3.UP, 2.2, 6.0, 0.4)
			Sfx.play("th_ice", at, 0.8, 0.9)
			if pj.live(c):
				var h: Array = pj.hit(c, at + Vector3.UP, 3.6, pj.inf(c, "kosetsu_yuki_bunshin", 0.45, {"knock": 5.0, "kind": "light", "element": "hyoton"}))
				usut(pj, h, 3.5))
	Sfx.play("step_snow", c.global_position, 0.7, 1.0)


static func _coken_kar(at: Vector3, k: float) -> void:
	for i in 3:
		var t := parca("sert_topak", "kar")
		t.global_position = at
		t.rotation = Vector3(0, i * 2.1, 0)
		var yon := Vector3(cos(i * 2.1), 0, sin(i * 2.1))
		O.surec(t, 1.5, func(x: float):
			var u := 1.0 - pow(1.0 - minf(x / 0.5, 1.0), 3.0)
			t.global_position = at + yon * u * 0.8 * k + Vector3.UP * maxf(0.0, (1.5 * x - 3.2 * x * x) * k + 0.7 * (1.0 - u))
			t.scale = Vector3(1.0 + u * 0.8, 1.0 - 0.65 * u, 1.0 + u * 0.8) * k
			t.set_instance_shader_parameter("sonum", clampf((x - 0.7) / 0.8, 0.0, 1.0)))
	pullar(at + Vector3.UP * 0.9, 46, 0.5, 5.5 * k, 1.5)


# 4 — Itetsuchi: avuçtan yere geçen soğuk zemini levha levha dondurur; üstünde koşan kayar ve dengesi bozulur
static func itetsuchi(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.8)
	var r := 7.5 * _k()
	var at := _yer(pj, c, t, 11.0)
	var a = ALAN.kur(c, at, r, {"dogal": 0.02, "ates_k": 1.4})
	var lv := parca("sert_levha", "buz", a, {"buyu": 1.0})
	lv.position.y = 0.02
	for i in 14:
		var ac := TAU * i / 14.0
		var e := parca("egrelti", "buz", a, {"buyu": 0.0})
		e.position = Vector3(cos(ac), 0, sin(ac)) * r * 0.82 + Vector3.UP * 0.03
		e.rotation.y = -ac - PI * 0.5
		e.scale = Vector3(1.6, 1.8, 1.9)
	var kayan := {}
	a.ciz = func(al, _dt):
		var u := 1.0 - pow(1.0 - clampf(al.yas / 0.5, 0.0, 1.0), 3.0)
		lv.scale = Vector3(r * u, 1.6, r * u)
		var er := clampf(1.0 - al.guc * 3.0, 0.0, 1.0)
		for ch in al.get_children():
			ch.set_instance_shader_parameter("sonum", er)
			if ch != lv:
				ch.set_instance_shader_parameter("buyu", clampf((al.yas - 0.35) * 2.2, 0.0, 1.05))
	a.tik = func(al, ic):
		for e in ic:
			var v = e.get("velocity")
			var son: float = kayan.get(e.get_instance_id(), -9.0)
			if v is Vector3 and Vector2(v.x, v.z).length() > 3.5 and al.yas - son > 2.6:
				kayan[e.get_instance_id()] = al.yas
				Combat.denge_ekle(e, 34.0)
				pj.st(e, "stun", 0.55)
				pullar(e.global_position + Vector3.UP * 0.1, 16, 0.3, 3.5, 0.7)
				Sfx.play("th_ice", e.global_position, 1.5, 0.5)
	ay(at + Vector3.UP, 2.6, r * 1.3, 0.7)
	pullar(at + Vector3.UP * 0.2, 60, r * 0.6, 2.5, 1.8)
	Sfx.play("th_ice", at, 0.6, 1.1)


# 5 — Shimogoromo: omuz, kol ve göğüste üst üste binen kırağı pulları. Belli bir darbe kadarını üstüne alır, dolunca çatlayıp saçılır.
static func shimogoromo(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.5)
	_buff(c, "kosetsu_shimogoromo", 40.0, {"armor": 0.72})
	var takili := []
	if c.get("model") and c.model.skel:
		for b in [["LeftUpperArm", 1.0], ["RightUpperArm", 1.0], ["LeftLowerArm", 0.8], ["RightLowerArm", 0.8], ["UpperChest", 1.45], ["Spine", 1.2]]:
			if c.model.skel.find_bone(b[0]) < 0:
				continue
			var ba := BoneAttachment3D.new()
			ba.bone_name = b[0]
			c.model.skel.add_child(ba)
			takili.append(ba)
			for s in ([0.0, PI] if b[1] > 1.0 else [0.0, TAU / 3.0, TAU * 2.0 / 3.0]):
				var p := parca("sert_pul", "buz", ba, {"buyu": 1.0, "sonum": 1.0})
				p.basis = Basis(Vector3.UP, s) * Basis(Vector3.RIGHT, PI * 0.5)
				p.position = Vector3(0, 0.13, 0) + Basis(Vector3.UP, s) * Vector3(0, 0, 0.065 if b[1] < 1.1 else 0.135)
				p.scale = Vector3.ONE * b[1] * 0.85
	Sfx.play("th_ice", c.global_position, 0.9, 0.9)
	pullar(c.global_position + Vector3.UP, 40, 0.6, 2.0, 1.4)
	var bag := O.zb(c)
	var h := {"bitti": false}
	pj.every(40.0, 0.1, func(i, _k2):
		if h["bitti"]:
			return
		for ba in takili:
			if is_instance_valid(ba):
				for p in ba.get_children():
					p.set_instance_shader_parameter("sonum", clampf(1.0 - i * 0.22, 0.0, 1.0))
		var cc = bag.get_ref()
		var sh: Dictionary = cc.get_meta("shields", {}) if cc != null else {}
		if cc == null or (i > 2 and float((sh.get("kosetsu_shimogoromo", {}) as Dictionary).get("hp", 0.0)) <= 0.0):
			h["bitti"] = true
			_kabuk_kir(pj, cc, takili), func():
		if not h["bitti"]:
			_kabuk_kir(pj, null, takili))


static func _kabuk_kir(pj, c, takili: Array) -> void:
	for ba in takili:
		if is_instance_valid(ba):
			if c != null:
				for i in 2:
					var p := parca("sert_parca", "buz")
					var at: Vector3 = ba.global_position
					var v: Vector3 = (at - c.global_position - Vector3.UP).normalized() * 4.0 + Vector3(randf_range(-2, 2), 3.0, randf_range(-2, 2))
					O.surec(p, 0.9, func(x: float):
						p.global_position = at + v * x + Vector3.DOWN * 6.0 * x * x
						p.rotation = Vector3(x * 9.0, x * 7.0 + i, 0)
						p.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.4, 0.0, 1.0)))
			ba.queue_free()
	if c != null and pj.live(c):
		usut(pj, pj.enemies_near(c, c.global_position, 3.2), 2.5)
		pullar(c.global_position + Vector3.UP * 1.1, 50, 0.5, 6.0, 1.1)
		Sfx.play("th_ice", c.global_position, 1.1, 1.0)


# 6 — Shimobashira: toprağın suyu iğne iğne donup hedefin altından zemini kaldırır; demet eriyene dek katı kalır
static func shimobashira(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.9)
	var son := _yer(pj, c, t, 16.0)
	var bas: Vector3 = pj.gp(c.global_position)
	var yon := (son - bas) * Vector3(1, 0, 1)
	var n := clampi(int(yon.length() / 2.6), 2, 6)
	var vurulan := []
	for i in n:
		var p: Vector3 = pj.gp(bas + yon * (float(i + 1) / n))
		var s := (0.6 + 0.75 * float(i + 1) / n) * _k()
		pj.after(0.25 + 0.075 * i, func():
			if not pj.live(c):
				return
			var a = ALAN.kur(c, p, 1.1 * s, {"dogal": 0.05, "ates_k": 1.6})
			var ig := parca("sert_igne", "buz", a, {"buyu": 0.0})
			var kp := parca("sert_kapak", "buz", a)
			kp.material_override = _toprak()
			for q in [ig, kp]:
				q.rotation.y = i * 1.7
			var govde := StaticBody3D.new()
			var cs := CollisionShape3D.new(); cs.shape = ig.mesh.create_convex_shape(true, true); govde.add_child(cs); a.add_child(govde)
			govde.scale = Vector3.ONE * s * 0.86
			a.ciz = func(al, _dt):
				var u := 1.0 - pow(1.0 - clampf(al.yas / 0.16, 0.0, 1.0), 3.0)
				var er := clampf(1.0 - al.guc * 2.5, 0.0, 1.0)
				ig.scale = Vector3(s, s * maxf(0.05, u * (1.0 - er * 0.7)), s)
				kp.scale = ig.scale
				ig.set_instance_shader_parameter("buyu", 1.0)
				ig.set_instance_shader_parameter("sonum", er)
				if er > 0.5: kp.visible = false
			var h: Array = pj.hit(c, p + Vector3.UP * 0.9 * s, 1.35 * s, pj.inf(c, "kosetsu_shimobashira", 0.75, {"knock": 2.0, "launch": 9.0, "kind": "heavy", "element": "hyoton", "hitstop": 0.05}), vurulan)
			vurulan.append_array(h)
			usut(pj, h, 3.0)
			pullar(p + Vector3.UP * s, 20, 0.5 * s, 4.0, 1.0)
			if i == n - 1:
				ay(p + Vector3.UP, 3.0, 8.0, 0.5)
				_egrelti(pj, p, 7, 1.7, 9.0)
			Sfx.play("th_ice", p, 0.8 + 0.06 * i, 0.9))
	Sfx.play("earth", bas, 1.4, 0.4)


static func _toprak() -> StandardMaterial3D:
	if not _m.has("toprak"):
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(0.27, 0.22, 0.18); m.roughness = 1.0
		_m["toprak"] = m
	return _m["toprak"]


# 7 — Rikka: altı kollu dev kar kristali yerde kol kol açılır; dalların üstünde duran donar gibi yavaşlar ve yıpranır
static func rikka(pj, c: Node3D, t) -> void:
	pj.busy(c, 1.0)
	var r := 8.0 * _k()
	var at := _yer(pj, c, t, 13.0)
	var a = ALAN.kur(c, at, r, {"dogal": 0.045, "ates_k": 1.3})
	var gb := parca("sert_gobek", "buz", a, {"buyu": 1.0})
	var kollar := []
	for i in 6:
		var k := parca("sert_kol", "buz", a, {"buyu": 0.0})
		k.rotation.y = TAU * i / 6.0
		kollar.append(k)
	a.ciz = func(al, _dt):
		var er := clampf(1.0 - al.guc * 2.5, 0.0, 1.0)
		var g := 1.0 - pow(1.0 - clampf(al.yas / 0.3, 0.0, 1.0), 3.0)
		gb.scale = Vector3(r * 0.9, r * 0.5, r * 0.9) * g
		gb.set_instance_shader_parameter("sonum", er)
		for i in 6:
			var u := clampf((al.yas - 0.18 - i * 0.05) / 0.5, 0.0, 1.0)
			u = 1.0 - pow(1.0 - u, 2.0)
			kollar[i].scale = Vector3(r * (0.35 + 0.65 * u), r * 0.42, r * maxf(0.02, u))
			kollar[i].set_instance_shader_parameter("buyu", 1.0)
			kollar[i].set_instance_shader_parameter("sonum", er)
	a.tik = func(al, ic):
		var cc = al.sahip()
		if al.yas < 0.6 or cc == null:
			return
		if not ic.is_empty():
			pj.hit(cc, al.global_position + Vector3.UP, al.r, pj.inf(cc, "kosetsu_rikka", 0.055, {"knock": 0.0, "kind": "light", "element": "hyoton"}))
		usut(pj, ic, 1.4)
	pj.after(0.45, func():
		if pj.live(c):
			usut(pj, pj.hit(c, at + Vector3.UP * 0.6, r * 0.9, pj.inf(c, "kosetsu_rikka", 0.5, {"knock": 3.0, "launch": 4.0, "kind": "heavy", "element": "hyoton"})), 3.0))
	ay(at + Vector3.UP * 1.5, 4.0, r * 1.6, 1.1)
	pullar(at + Vector3.UP * 0.4, 90, r * 0.5, 4.0, 2.4)
	Sfx.play("th_ice", at, 0.55, 1.2)
	Sfx.play("chakra", at, 1.4, 0.5)


# 8 — Yukiwatari: ayağın altında donan ince kar kabuğunda kayış; arkada kalan ize basan üşür
static func yukiwatari(pj, c: Node3D, t) -> void:
	var tt = pj.tg(c, t, 18.0)
	var fw: Vector3 = pj.fwd(c, tt)
	pj.busy(c, 0.42)
	pj.anim(c, "dash", 1.5)
	if "evade_t" in c:
		c.evade_t = maxf(float(c.evade_t), 0.34)
	var bas: Vector3 = c.global_position
	var yr := parca("yarik", "kar", null, {"isi": 0.3})
	var h := {"son": bas, "y": 0}
	var bag := O.zb(c)
	pj.every(0.36, 0.018, func(i, k):
		var cc = bag.get_ref()
		if cc == null or not pj.live(cc):
			return
		var kv := sin(k * PI) * 1.6
		var p: Vector3 = bas + fw * 17.0 * k + fw.cross(Vector3.UP) * kv
		var g: Vector3 = pj.gp(p)
		cc.global_position = Vector3(p.x, maxf(g.y, cc.global_position.y - 0.4), p.z)
		if is_instance_valid(yr):
			yr.global_position = g
			yr.look_at(g + (p - h["son"] if p.distance_to(h["son"]) > 0.05 else fw) * Vector3(1, 0, 1), Vector3.UP)
			yr.scale = Vector3.ONE * (1.0 + 0.5 * sin(k * PI))
		h["son"] = p
		if i % 4 == 0:
			var a = ALAN.kur(cc, g, 1.3, {"dogal": 0.12, "ates_k": 2.0})
			var iz := parca("egrelti", "buz", a, {"buyu": 0.0})
			iz.look_at(iz.global_position + fw.rotated(Vector3.UP, 0.5 if i % 8 == 0 else -0.5), Vector3.UP)
			iz.scale = Vector3(2.8, 2.6, 2.9)
			a.ciz = func(al, _dt):
				iz.set_instance_shader_parameter("buyu", clampf(al.yas * 3.0, 0.0, 1.05))
				iz.set_instance_shader_parameter("sonum", clampf(1.0 - al.guc * 3.0, 0.0, 1.0))
			a.tik = func(_al, ic): usut(pj, ic, 2.2)
			pullar(g + Vector3.UP * 0.3, 10, 0.4, 3.0, 0.9), func():
		if is_instance_valid(yr):
			O.surec(yr, 0.35, func(x: float): yr.set_instance_shader_parameter("sonum", x / 0.35)))
	Sfx.play("step_snow", bas, 0.8, 1.0)
	Sfx.play("whoosh", bas, 1.1, 0.7)


# 9 — Fubuki: dar alanda dönen tipi. İçindekini yıpratır ve üşütür, içinden geçen mermiyi savurur.
static func fubuki(pj, c: Node3D, t) -> void:
	pj.busy(c, 1.2)
	var r := 8.5 * _k()
	var at := _yer(pj, c, t, 14.0)
	var a = ALAN.kur(c, at, r, {"dogal": 0.075, "ates_k": 0.7, "ruzgar_k": 0.9})
	var ks := []
	for i in 22:
		var k := parca("kusak", "kar", a, {"isi": 0.3, "sonum": 1.0, "serit": 1.0})
		k.position.y = 0.1 + 0.27 * i
		k.rotation = Vector3(0.2 * sin(i * 2.0), i * 1.9, 0.2 * cos(i * 1.7))
		ks.append([k, r * (0.3 + 0.035 * ((i * 7) % 20)), 6.4 - 0.16 * i])
	a.add_child(_tane(r))
	for i in 6:
		var y := parca("sis", "soguk", a, {"yogun": 0.5})
		y.position = Vector3(cos(i * 1.05) * r * 0.45, 0.2 + 0.5 * (i % 3), sin(i * 1.05) * r * 0.45)
		y.scale = Vector3(r * 0.55, 6.0, r * 0.55)
	a.ciz = func(al, dt):
		var g := minf(clampf(al.yas / 0.6, 0.0, 1.0), clampf(al.guc * 3.0, 0.0, 1.0))
		for s in ks:
			s[0].rotate_y(s[2] * dt)
			s[0].scale = Vector3(s[1], 3.6, s[1]) * (0.5 + 0.5 * g)
			s[0].set_instance_shader_parameter("sonum", 1.0 - g)
		for pr in al.get_tree().get_nodes_in_group("projectiles"):   # tipi mermiyi yolundan alır
			if al.icinde(pr.global_position) and pr.get("shooter") != al.sahip() and "vel" in pr:
				pr.vel = (pr.vel as Vector3).rotated(Vector3.UP, 2.6 * dt) * (1.0 - 1.5 * dt)
	a.tik = func(al, ic):
		var cc = al.sahip()
		if cc == null:
			return
		if not ic.is_empty():
			pj.hit(cc, al.global_position + Vector3.UP, al.r, pj.inf(cc, "kosetsu_fubuki", 0.075, {"knock": 0.0, "kind": "light", "element": "hyoton"}))
		usut(pj, ic, 1.4)
		pullar(al.global_position + Vector3.UP * 2.0, 26, r * 0.7, 7.0, 1.0)
		if int(al.yas / 0.4) % 5 == 0:
			Sfx.play("wind", al.global_position, 0.8, 0.9)
	Sfx.play("wind", at, 0.6, 1.2)


## Tipinin içinde dönerek savrulan kar taneleri (alan bitince kesilir)
static func _tane(r: float) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = 420; p.lifetime = 1.6; p.preprocess = 0.3; p.position.y = 2.4
	p.visibility_aabb = AABB(Vector3(-r, -4, -r) * 1.4, Vector3(r * 2, 9, r * 2) * 1.4)
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	pm.emission_ring_axis = Vector3.UP; pm.emission_ring_height = 5.5; pm.emission_ring_radius = r; pm.emission_ring_inner_radius = r * 0.15
	pm.direction = Vector3.UP; pm.spread = 40.0; pm.initial_velocity_min = 0.4; pm.initial_velocity_max = 1.6
	pm.orbit_velocity_min = 0.35; pm.orbit_velocity_max = 0.75; pm.gravity = Vector3(0, -1.2, 0); pm.scale_min = 0.5; pm.scale_max = 1.6
	p.process_material = pm
	var q := SphereMesh.new(); q.radius = 0.03; q.height = 0.045; q.radial_segments = 5; q.rings = 2
	var sm := StandardMaterial3D.new(); sm.albedo_color = Color(0.95, 0.98, 1.0); sm.emission_enabled = true; sm.emission = Color(0.55, 0.75, 0.95); sm.emission_energy_multiplier = 0.5
	q.material = sm; p.draw_pass_1 = q
	return p


# 10 — Setsujin: kol savuruşuyla ayrılan beş sıkışmış kar bıçağı (yelpaze); arkasında kar tozu bırakır
static func setsujin(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 26.0)
	var fw: Vector3 = pj.fwd(c, tt)
	var el: Vector3 = c.global_position + Vector3.UP * 1.15
	for i in 5:
		var y := fw.rotated(Vector3.UP, (i - 2) * 0.17)
		pj.after(0.05 * i, func():
			if not pj.live(c):
				return
			var pr := Projectile.new()
			pr.shooter = c; pr.vel = y * 36.0; pr.radius = 0.8; pr.life = 0.85
			pr.info = pj.inf(c, "kosetsu_setsujin", 0.34, {"knock": 6.0, "kind": "heavy", "element": "hyoton", "dir": y, "blade": true})
			var g := parca("bicak", "kar", pr, {"isi": 0.75})
			g.rotation.z = (i - 2) * 0.32
			var h := {"t": 0.0, "iz": 0.0}
			pr.on_tick = func(p, dt):
				h["t"] += dt; h["iz"] += dt
				if is_instance_valid(g):
					g.scale = Vector3.ONE * (0.7 + minf(h["t"] * 5.0, 1.0) * 1.2) * _k()
				if h["iz"] > 0.05:
					h["iz"] = 0.0
					pullar(p.global_position, 5, 0.5, 1.2, 0.8, -y, 40.0)
			pr.on_hit = func(p: Vector3, hd):
				_coken_kar(p - Vector3.UP * 0.8, 0.55)
				Sfx.play("th_ice", p, 1.0, 0.7)
				if hd != null:
					pj.st(hd, "chilled", 1.8)
			pj.get_tree().current_scene.add_child(pr)
			pr.global_position = el + y * 0.9
			pr.look_at(pr.global_position + y, Vector3.UP)
			Sfx.play("swing_blade", el, 1.1, 0.6))
