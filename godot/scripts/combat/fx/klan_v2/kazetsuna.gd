extends RefCounted
## Kazetsuna klanı (Tanigakure): çelik tel, tuzak ve vadi rüzgârı. Teller gerçek çizgi: neredeyse orada tutar; rüzgâr ince hat demeti.
## Parçalar plan/blender/klan5/kazetsuna.py → data/fx_kazetsuna.bin. Malzemeler: celik, kagit (etiket), hat (rüzgâr), duman, ahsap.
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const ALAN := preload("res://scripts/combat/fx/klan_v2/alan.gd")
static var _m := {}

const CELIK := """shader_type spatial;
render_mode cull_disabled;
instance uniform float gergin = 0.0;
instance uniform float sonum = 0.0;
varying vec4 vc; varying float boy;
void vertex() { vc = COLOR; boy = VERTEX.z; float s = length(MODEL_MATRIX[2].xyz);
	VERTEX.x += sin(VERTEX.z * 9.0 + TIME * 45.0) * gergin * 2.5 * sin(clamp(-VERTEX.z, 0.0, 1.0) * PI); }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float par = hd_sm(0.93, 1.0, sin(boy * 5.0 + TIME * 3.0));
	{ hd_k *= (hd_ken((fract(boy * 7.3 + vc.b)) - (sonum))); }
	ALBEDO = vec3(0.62, 0.68, 0.74); METALLIC = 0.7; ROUGHNESS = 0.25;
	EMISSION = vec3(0.75, 0.9, 1.0) * (0.22 + par * 1.6 + gergin * 1.5);
	if (hd_k < 0.5) { discard; }
}
"""
const KAGIT := """shader_type spatial;
render_mode cull_disabled;
instance uniform float kor = 0.0;
instance uniform float evre = 0.0;
varying vec4 vc;
void vertex() { vc = COLOR; VERTEX.z += sin(TIME * 5.0 + evre + vc.r * 4.0) * 0.05 * vc.r; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

void fragment() {
	float im = ke_ad(0.5, vc.g);
	ALBEDO = mix(vec3(0.86, 0.79, 0.62), vec3(0.45, 0.07, 0.05), im);
	ROUGHNESS = 0.9;
	EMISSION = mix(vec3(1.0, 0.35, 0.08) * 0.25, vec3(1.0, 0.5, 0.12) * 3.0, im) * kor;
}
"""
const HAT := """shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
instance uniform float hiz = 2.0;
varying vec4 vc;
void vertex() { vc = COLOR; }
void fragment() {
	float ak = fract(vc.r - TIME * hiz + vc.b * 7.0 + evre);
	float iz = smoothstep(0.0, 0.25, ak) * smoothstep(1.0, 0.45, ak);
	ALBEDO = mix(vec3(0.62, 0.88, 0.8), vec3(1.0), iz) * (0.9 + 0.6 * iz);
	ALPHA = clamp(vc.a * 1.3, 0.0, 1.0) * mix(0.3, 1.0, iz) * (1.0 - sonum);
}
"""
const DUMAN := """shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
uniform sampler2D derin : hint_depth_texture, repeat_disable, filter_nearest;
instance uniform float yogun = 0.9;
instance uniform float evre = 0.0;
instance uniform float kor = 0.0;
varying vec4 vc; varying vec3 wp;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) { vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
void vertex() { vc = COLOR; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX += NORMAL * (n3(wp * 1.6 + vec3(0, -TIME * 0.5, evre)) - 0.4) * 0.2; }
void fragment() {
	float n = n3(wp * 1.8 + vec3(TIME * 0.15, -TIME * 0.4, evre)) * 0.6 + n3(wp * 5.0 + vec3(0, -TIME * 0.7, evre)) * 0.4;
	float y = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(derin, SCREEN_UV).r, 1.0);
	float yum = clamp((VERTEX.z - v.z / v.w) * 1.6, 0.0, 1.0);
	float isik = clamp(dot(NORMAL, normalize((VIEW_MATRIX * vec4(0.3, 1.0, 0.2, 0.0)).xyz)) * 0.5 + 0.5, 0.0, 1.0);
	vec3 r = mix(vec3(0.07, 0.075, 0.085), vec3(0.5, 0.5, 0.49), clamp(isik * n * 1.9 - 0.18, 0.0, 1.0));
	ALBEDO = mix(r, mix(vec3(1.0, 0.28, 0.04), vec3(1.0, 0.9, 0.55), n), kor);
	ALPHA = smoothstep(0.08, 0.95, y) * smoothstep(0.3, 0.74, n + 0.1) * 0.8 * yogun * yum * clamp(-VERTEX.z * 0.6 - 0.3, 0.0, 1.0);
}
"""


static func mat(ad: String) -> Material:
	if not _m.has(ad):
		if ad == "ahsap":
			var a := StandardMaterial3D.new()
			a.albedo_color = Color(0.32, 0.22, 0.15); a.roughness = 0.9
			_m[ad] = a
		elif ad == "yaprak":
			var y := StandardMaterial3D.new()
			y.albedo_color = Color(0.4, 0.55, 0.2); y.roughness = 0.8; y.cull_mode = BaseMaterial3D.CULL_DISABLED
			_m[ad] = y
		else:
			var s := Shader.new()
			s.code = Game.sh({"celik": CELIK, "kagit": KAGIT, "hat": HAT, "duman": DUMAN}[ad])
			var m := ShaderMaterial.new()
			m.shader = s
			_m[ad] = m
	return _m[ad]


static func parca(ad: String, m: String, ust: Node = null, prm := {}) -> MeshInstance3D:
	var n := O.mi(O.yukle("kazetsuna"), ad, mat(m), prm)
	(ust if ust != null else O.sahne()).add_child(n)
	return n


static func _k() -> float:
	return sqrt(maxf(1.0, VFX.yog))


static func isilt(at: Vector3, enerji: float, menzil: float, sure := 0.4, renk := Color(0.75, 1.0, 0.92)) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = at
	var l = O.isik(n, enerji, menzil, renk)
	O.surec(n, sure, func(x: float):
		if l != null and is_instance_valid(l):
			l.light_energy = enerji * (1.0 - x / sure))


## Teli iki dünya noktası arasına gerer
static func ger(t: Node3D, a: Vector3, b: Vector3, kal := 0.02) -> void:
	var d := b - a
	var l := d.length()
	if l < 0.05 or not is_instance_valid(t):
		return
	# look_at konuma göre karşılaştırır: haritanın ucunda (18 km) 20 cm'lik teli "aynı nokta" sayıp çevirmiyordu
	t.global_transform = Transform3D(Basis.looking_at(d / l, Vector3.RIGHT if absf(d.y / l) > 0.98 else Vector3.UP) * Basis.from_scale(Vector3(kal, kal, l)), a)


static func tel(a: Vector3, b: Vector3, ust: Node = null, kal := 0.02) -> MeshInstance3D:
	var t := parca("sert_tel", "celik", ust)
	ger(t, a, b, kal)
	return t


static func duman(at: Vector3, boy: float, sure: float, kor := 0.0, yogun := 0.9) -> void:
	var d := parca("duman_dil", "duman", null, {"yogun": 0.0})
	d.global_position = at
	d.rotation.y = randf() * TAU
	O.surec(d, sure, func(x: float):
		var u := x / sure
		d.scale = Vector3.ONE * boy * (0.25 + 0.75 * (1.0 - pow(1.0 - u, 4.0)))
		d.global_position = at + Vector3.UP * boy * 0.35 * u
		d.set_instance_shader_parameter("kor", kor * clampf(1.0 - x / 0.22, 0.0, 1.0))
		d.set_instance_shader_parameter("yogun", yogun * clampf(u * 12.0, 0.0, 1.0) * pow(1.0 - u, 0.8)))


static func yapraklar(at: Vector3, boy: float, sure: float) -> void:
	var y := parca("sert_yaprak", "yaprak")
	O.surec(y, sure, func(x: float):
		var u := x / sure
		y.global_position = at + Vector3.UP * (0.5 * sin(u * PI))
		y.rotation.y = 7.0 * (1.0 - pow(1.0 - u, 2.0))
		y.scale = Vector3.ONE * boy * (0.5 + 0.8 * u) * clampf((1.0 - u) * 4.0, 0.01, 1.0))


static func _oyna(e, yeni: Vector3) -> void:   # duvardan geçirmeden kaydır
	if e is CharacterBody3D:
		e.move_and_collide(yeni - e.global_position)
	elif e is Node3D:
		e.global_position = yeni


static func _yer(pj, c: Node3D, t, uzak: float) -> Vector3:
	var tt = pj.tg(c, t, uzak + 6.0)
	return pj.gp(tt.global_position if tt != null and pj.live(tt) else c.global_position + pj.fwd(c, tt) * uzak * 0.6)


# 1 — Kagi-ito: üç dişli kancanın arkasında çelik tel; saplanınca rakip telin boyundan uzağa gidemez, kaçarsa gerilip geri çekilir
static func kagi_ito(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.4)
	var tt = pj.tg(c, t, 24.0)
	var el: Vector3 = c.global_position + Vector3.UP * 1.35
	var fw: Vector3 = pj.fwd(c, tt)
	if tt != null and pj.live(tt):
		fw = (tt.global_position + Vector3.UP * 1.1 - el).normalized()
	var pr := Projectile.new()
	pr.shooter = c; pr.vel = fw * 46.0; pr.radius = 0.28; pr.life = 0.65
	pr.info = pj.inf(c, "kazetsuna_kagi_ito", 0.45, {"knock": 1.0, "kind": "light", "dir": fw})
	var kn := parca("sert_kanca", "celik", pr)
	kn.scale = Vector3.ONE * 1.5
	var bag := O.zb(c)
	var tl := tel(el, el + fw * 0.2, null, 0.018)
	var h := {"bitti": false}
	pr.on_tick = func(p, _dt):
		var cc = bag.get_ref()
		if cc != null and is_instance_valid(tl):
			ger(tl, cc.global_position + Vector3.UP * 1.2 + fw * 0.4, p.global_position, 0.018)
		if is_instance_valid(kn): kn.rotate_object_local(Vector3.FORWARD, 0.4)
	pr.on_hit = func(p: Vector3, hd):
		h["bitti"] = true
		if hd == null or not pj.live(hd) or bag.get_ref() == null:
			if is_instance_valid(tl): O.surec(tl, 0.35, func(x: float): tl.set_instance_shader_parameter("sonum", x / 0.35))
			return
		var be := O.zb(hd)
		var L := clampf(hd.global_position.distance_to(bag.get_ref().global_position), 3.0, 9.0)
		pj.st(hd, "slow", 1.2)
		var kk := parca("sert_kanca", "celik", tl)   # telin çocuğu: onunla birlikte silinir (önce silinen parça her karede hata yazdırıyordu)
		kk.top_level = true
		kk.scale = Vector3.ONE * 1.2
		Sfx.play("chain", p, 1.4, 0.8)
		O.surec(tl, 4.5, func(x: float):
			var cc = bag.get_ref()
			var e = be.get_ref()
			if not pj.live(cc) or not pj.live(e):
				tl.visible = false
				kk.visible = false
				return
			var a: Vector3 = cc.global_position + Vector3.UP * 1.15
			var b: Vector3 = e.global_position + Vector3.UP * 1.1
			var ge := clampf((a.distance_to(b) - L + 0.6) / 0.6, 0.0, 1.0)
			ger(tl, a, b, 0.018)
			tl.set_instance_shader_parameter("gergin", ge)
			tl.set_instance_shader_parameter("sonum", clampf((x - 4.2) / 0.3, 0.0, 1.0))
			var yk := (b - a).normalized() if a.distance_to(b) > 0.05 else Vector3.FORWARD
			kk.global_transform = Transform3D(Basis.looking_at(yk, Vector3.RIGHT if absf(yk.y) > 0.98 else Vector3.UP).scaled(Vector3.ONE * 1.2), b - yk * 0.22)
			kk.visible = x <= 4.2
			var d: Vector3 = (e.global_position - cc.global_position) * Vector3(1, 0, 1)
			if d.length() > L:
				_oyna(e, e.global_position - d.normalized() * minf(d.length() - L, 0.35))
				if e.get("velocity") is Vector3: e.velocity = (e.velocity as Vector3) * Vector3(0.5, 1, 0.5))
	pj.get_tree().current_scene.add_child(pr)
	pr.global_position = el + fw * 0.6
	pr.look_at(pr.global_position + fw, Vector3.UP)
	pj.after(0.75, func():
		if not h["bitti"] and is_instance_valid(tl): tl.queue_free())
	Sfx.play("throw", el, 1.2, 0.9)


## İki kazık + aralarında tel(ler): tuzak gövdesi. Alanın çocuğu; [kazıklar, teller] döner
static func _hat_kur(pj, a: Node3D, p1: Vector3, p2: Vector3, yuk: Array) -> Array:
	var kz := []
	var tl := []
	for p in [p1, p2]:
		var k := parca("sert_kazik", "ahsap", a)
		k.global_position = pj.gp(p)
		k.scale = Vector3(1.3, 1.9, 1.3)
		kz.append(k)
	for y in yuk:
		tl.append(tel(pj.gp(p1) + Vector3.UP * y, pj.gp(p2) + Vector3.UP * y, a, 0.016))
	return [kz, tl]


static func _hatta(e: Node3D, p1: Vector3, p2: Vector3, pay := 0.75) -> bool:
	var s := Geometry2D.get_closest_point_to_segment(Vector2(e.global_position.x, e.global_position.z), Vector2(p1.x, p1.z), Vector2(p2.x, p2.z))
	return s.distance_to(Vector2(e.global_position.x, e.global_position.z)) < pay and absf(e.global_position.y - (p1.y + p2.y) * 0.5) < 2.2


static func _uclar(pj, c: Node3D, t, uzak: float, yari: float) -> Array:
	var tt = pj.tg(c, t, 18.0)
	var fw: Vector3 = pj.fwd(c, tt)
	var mes := uzak
	if tt != null and pj.live(tt):
		mes = clampf(c.global_position.distance_to(tt.global_position) * 0.55, 2.2, 9.0)
	var o: Vector3 = c.global_position + fw * mes
	var y := fw.cross(Vector3.UP)
	return [pj.gp(o - y * yari), pj.gp(o + y * yari), pj.gp(o)]


# 2 — Shibari-ito: yola üç kat gergin tel; ilk değen rakip dolanır, teller üstüne sarılır
static func shibari_ito(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.55)
	var u := _uclar(pj, c, t, 4.0, 3.4 * _k())
	var a = ALAN.kur(c, u[2], 4.0 * _k(), {"dogal": 0.008})
	var hk := _hat_kur(pj, a, u[0], u[1], [0.25, 0.62, 1.05])
	var h := {"son": -1.0}
	a.ciz = func(al, _dt):
		var g := clampf(al.yas / 0.25, 0.02, 1.0)
		for i in 3:
			if h["son"] < 0.0:
				ger(hk[1][i], u[0] + Vector3.UP * [0.25, 0.62, 1.05][i], u[0].lerp(u[1], g) + Vector3.UP * [0.25, 0.62, 1.05][i], 0.016)
		if h["son"] >= 0.0 or al.yas < 0.45 or al.sahip() == null:
			return
		for e in pj.enemies_near(al.sahip(), al.global_position, al.r + 1.0):
			if not _hatta(e, u[0], u[1]):
				continue
			h["son"] = al.yas
			al.guc = 0.0
			sar(pj, e, 1.9)
			pj.hit(al.sahip(), e.global_position + Vector3.UP, 0.7, pj.inf(al.sahip(), "kazetsuna_shibari_ito", 0.4, {"knock": 0.0, "kind": "light"}))
			pj.st(e, "bind", 1.9)
			Sfx.play("chain", e.global_position, 1.2, 1.0)
			return
	Sfx.play("throw_kunai", c.global_position, 1.0, 0.8)
	Sfx.play("clink", u[1], 1.0, 0.6)


## Rakibin gövdesine çapraz dolanan tel halkaları (gerçek tel parçaları: gövdenin çevresinde altıgen dolanış)
static func sar(pj, e: Node3D, sure: float) -> void:
	var bag := O.zb(e)
	var ts := []
	for i in 24:
		ts.append(parca("sert_tel", "celik"))
	O.surec(ts[0], sure, func(x: float):
		var ee = bag.get_ref()
		if not pj.live(ee):
			for q in ts:
				if is_instance_valid(q): q.visible = false
			return
		var o: Vector3 = ee.global_position
		var r := lerpf(1.3, 0.36, 1.0 - pow(1.0 - clampf(x / 0.18, 0.0, 1.0), 3.0)) + 0.012 * sin(x * 45.0) * clampf(1.0 - x, 0.0, 1.0)
		for i in 24:
			if not is_instance_valid(ts[i]):
				continue
			var a0 := TAU * i / 6.0
			var a1 := TAU * (i + 1) / 6.0
			var y0 := 0.35 + 1.05 * i / 24.0
			ger(ts[i], o + Vector3(cos(a0) * r, y0 + 0.06 * sin(a0), sin(a0) * r), o + Vector3(cos(a1) * r, y0 + 0.044 + 0.06 * sin(a1), sin(a1) * r), 0.012)
			ts[i].set_instance_shader_parameter("sonum", clampf((x - sure + 0.3) / 0.3, 0.0, 1.0)))
	pj.after(sure + 0.05, func():
		for q in ts:
			if is_instance_valid(q): q.queue_free())


# 3 — Tsunawatari: kancayı baktığın yere atar, tele tutunup oraya çekilirsin; varınca hızın bir kısmı kalır
static func tsunawatari(pj, c: Node3D, t) -> void:
	var el: Vector3 = c.global_position + Vector3.UP * 1.3
	var hedef: Vector3
	if c is Player:
		var cam = c.get_viewport().get_camera_3d()
		var yon: Vector3 = -cam.global_transform.basis.z if cam != null else pj.fwd(c, null)
		var q := PhysicsRayQueryParameters3D.create(el, el + yon * 34.0, 1)
		var cp: Dictionary = c.get_world_3d().direct_space_state.intersect_ray(q)
		hedef = cp["position"] + cp["normal"] * 0.7 if not cp.is_empty() else Vector3.INF
		if hedef == Vector3.INF:   # tutunacak yer yok: önündeki toprağa
			hedef = pj.gp(c.global_position + (yon * Vector3(1, 0, 1)).normalized() * 16.0) + Vector3.UP * 0.2
	else:   # yapay zekâ: rakibin yan arkasına geçer
		var tt = pj.tg(c, t, 26.0)
		var f: Vector3 = pj.fwd(c, tt)
		hedef = (tt.global_position if tt != null and pj.live(tt) else c.global_position + f * 10.0) + f.rotated(Vector3.UP, 0.9) * 3.5
		hedef = pj.gp(hedef) + Vector3.UP * 0.2
	pj.busy(c, 0.8)
	pj.anim(c, "dash", 1.4)
	var tl := tel(el, el + Vector3.UP * 0.2, null, 0.018)
	var kn := parca("sert_kanca", "celik", tl)   # telin çocuğu: onunla birlikte silinir
	kn.top_level = true
	kn.scale = Vector3.ONE * 1.4
	var bag := O.zb(c)
	var bas: Vector3 = c.global_position
	var yol := bas.distance_to(hedef)
	var at_s := 0.12 + yol / 260.0
	var cek := clampf(yol / 38.0, 0.18, 0.9)
	var h := {"vardi": false}
	O.surec(tl, at_s + cek + 0.3, func(x: float):
		var cc = bag.get_ref()
		if not pj.live(cc):
			tl.visible = false
			return
		var uc: Vector3 = el.lerp(hedef, clampf(x / at_s, 0.0, 1.0))
		kn.global_position = uc
		if hedef.distance_to(el) > 0.3: kn.look_at(uc + (hedef - el).normalized(), Vector3.UP if absf((hedef - el).normalized().y) < 0.98 else Vector3.RIGHT)
		if x > at_s and not h["vardi"]:
			var u := clampf((x - at_s) / cek, 0.0, 1.0)
			var p := bas.lerp(hedef, u * u * (3.0 - 2.0 * u)) + Vector3.UP * sin(u * PI) * minf(1.2, yol * 0.05)
			_oyna(cc, p)
			if cc.get("velocity") is Vector3: cc.velocity = Vector3.ZERO
			if u >= 1.0 or cc.global_position.distance_to(hedef) < 1.1:
				h["vardi"] = true
				if cc.get("velocity") is Vector3: cc.velocity = (hedef - bas).normalized() * 6.0 + Vector3.UP * 3.0
				yapraklar(cc.global_position + Vector3.UP * 0.5, 0.9, 0.7)
				Sfx.play("land", cc.global_position, 1.1, 0.6)
		ger(tl, cc.global_position + Vector3.UP * 1.4, uc, 0.018)
		tl.set_instance_shader_parameter("sonum", clampf((x - at_s - cek) / 0.3, 0.0, 1.0)))
	Sfx.play("throw", el, 1.1, 0.9)
	pj.after(at_s, func(): Sfx.play("whoosh", hedef, 1.1, 0.8))


# 4 — Bakusen: telin üstünde üç düğümlü patlayıcı etiket; biri değince ya da fitili bitince sırayla patlar
static func bakusen(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.55)
	var u := _uclar(pj, c, t, 5.0, 3.0 * _k())
	var a = ALAN.kur(c, u[2], 4.0, {"dogal": 0.11, "ates_k": 3.0})
	var hk := _hat_kur(pj, a, u[0], u[1], [0.95])
	var et := []
	for i in 3:
		var s := parca("serit", "kagit", a, {"kor": 0.15})
		s.global_position = u[0].lerp(u[1], 0.2 + 0.3 * i) + Vector3.UP * 0.95
		s.look_at(s.global_position + (u[1] - u[0]).cross(Vector3.UP).normalized(), Vector3.UP)
		s.scale = Vector3.ONE * 1.6
		et.append(s)
	a.ciz = func(al, _dt):
		ger(hk[1][0], u[0] + Vector3.UP * 0.95, u[0].lerp(u[1], clampf(al.yas / 0.2, 0.02, 1.0)) + Vector3.UP * 0.95, 0.016)
		var k: float = 1.0 - al.guc
		for s in et:
			if is_instance_valid(s): s.set_instance_shader_parameter("kor", 0.15 + k * (0.6 + 0.4 * sin(al.yas * (4.0 + 22.0 * k))))
		if al.yas < 0.5 or al.sahip() == null:
			return
		for e in pj.enemies_near(al.sahip(), al.global_position, al.r + 1.0):
			if _hatta(e, u[0], u[1], 0.85):
				al.guc = 0.0
				return
	a.bitti = func(al):
		var cc = al.sahip()
		for i in 3:
			var p: Vector3 = u[0].lerp(u[1], 0.2 + 0.3 * i) + Vector3.UP * 0.8
			pj.after(0.07 * i, func():
				infilak(p, 2.2 * _k())
				if cc != null and pj.live(cc):
					pj.hit(cc, p, 2.7, pj.inf(cc, "kazetsuna_bakusen", 0.55, {"knock": 9.0, "launch": 4.0, "kind": "heavy", "burn": 1.5, "hitstop": 0.05})))
	Sfx.play("throw_kunai", c.global_position, 0.9, 0.8)


## Etiketin patlaması: kor özlü duman dilleri + dışa saçılan ince rüzgâr hatları + yanık ışığı
static func infilak(p: Vector3, boy: float) -> void:
	duman(p, boy * 1.35, 1.3, 1.0)
	duman(p + Vector3.UP * 0.2, boy * 0.8, 0.5, 1.6, 1.0)
	for i in 5:
		var d := Vector3(cos(i * 1.257), 0.35 + 0.25 * (i % 2), sin(i * 1.257)).normalized()
		var o := parca("ruzgar_ok", "hat", null, {"hiz": 5.0})
		O.surec(o, 0.28, func(x: float):
			var u := x / 0.28
			o.global_position = p + d * boy * (0.4 + 1.6 * (1.0 - pow(1.0 - u, 3.0)))
			o.look_at(o.global_position + d, Vector3.UP)
			o.scale = Vector3(1.5, 1.5, 0.9) * boy * 0.5
			o.set_instance_shader_parameter("sonum", u * u))
	isilt(p, 6.0, boy * 5.0, 0.4, Color(1.0, 0.6, 0.25))
	Sfx.play("boom", p, 1.35, 0.9)


# 5 — Kazeutsushi: rüzgârdan kopya; vurulunca boşalan hava rakibi savurur, sersemletir, gözüne toz doldurur
static func kazeutsushi(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.35)
	var p: Vector3 = pj.gp(c.global_position + c.global_transform.basis.x * 1.9)
	donus(p, 1.0, 0.7)
	pj.decoy(c, p, 25.0, func(at: Vector3):
		donus(at, 2.4, 0.9)
		yapraklar(at + Vector3.UP * 0.4, 2.0, 1.2)
		Sfx.play("wind", at, 1.3, 1.1)
		if pj.live(c):
			for e in pj.hit(c, at + Vector3.UP, 3.6, pj.inf(c, "kazetsuna_kazeutsushi", 0.35, {"knock": 7.0, "launch": 2.0, "kind": "heavy", "element": "fuuton"})):
				pj.st(e, "stun", 0.9)
				pj.st(e, "blind", 1.6))
	Sfx.play("wind", p, 1.5, 0.6)


## Yerden kalkan kısa hat girdabı
static func donus(at: Vector3, r: float, sure: float, yon := 1.0) -> void:
	for q in 2:
		var k := parca("ruzgar_kafes", "hat", null, {"evre": q * 0.5, "hiz": 2.6})
		O.surec(k, sure, func(x: float):
			var u := x / sure
			k.global_position = at
			k.rotation.y = yon * (x * 9.0 + q * 1.4)
			var b := r * (0.45 + 0.75 * (1.0 - pow(1.0 - u, 2.5))) * (1.0 - 0.25 * q)
			k.scale = Vector3(b, 0.55 + 0.35 * r, b)
			k.set_instance_shader_parameter("sonum", clampf((u - 0.5) / 0.5, 0.0, 1.0)))


# 6 — Tanikaze: dar vadiden boşalan rüzgâr gibi geniş, kesen yay; önündeki herkesi geri sürer
static func tanikaze(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 12.0)
	var fw: Vector3 = pj.fwd(c, tt)
	var p0: Vector3 = c.global_position + Vector3.UP * 1.0
	var R := 9.0 * _k()
	for q in 3:
		var y := parca("ruzgar_yay" if q < 2 else "hilal", "hat", null, {"evre": q * 0.4, "hiz": 3.5})
		O.surec(y, 0.6, func(x: float):
			var u := clampf((x - 0.03 * q) / 0.55, 0.0, 1.0)
			var g := 1.0 - pow(1.0 - u, 2.2)
			y.global_position = p0 + Vector3.UP * (0.25 * q - 0.2)
			y.look_at(y.global_position + fw, Vector3.UP)
			y.rotate_object_local(Vector3.FORWARD, [0.12, -0.1, 0.05][q])
			var b := 1.2 + (R - 1.2) * g
			y.scale = Vector3(b, 2.2 + b * 0.35, b)
			y.set_instance_shader_parameter("sonum", clampf((u - 0.55) / 0.45, 0.0, 1.0)))
	var h := {"vur": []}
	pj.every(0.4, 0.05, func(_i, k):
		if not pj.live(c):
			return
		var m := 1.5 + (R - 1.5) * (1.0 - pow(1.0 - k, 2.2))
		for e in pj.enemies_near(c, c.global_position, m):
			var d: Vector3 = (e.global_position - c.global_position) * Vector3(1, 0, 1)
			if not e in h["vur"] and d.length() > 0.1 and d.normalized().dot(fw) > 0.35:
				h["vur"].append(e)
				h["vur"].append_array(pj.hit(c, e.global_position + Vector3.UP, 0.6, pj.inf(c, "kazetsuna_tanikaze", 0.7, {"knock": 16.0, "launch": 3.0, "kind": "heavy", "dir": d.normalized(), "element": "fuuton"}), h["vur"].filter(func(z): return z != e))))
	yapraklar(p0 + fw * 2.5, 2.2, 1.0)
	pj.after(0.18, func(): yapraklar(p0 + fw * 5.5, 2.6, 1.1))
	ALAN.etkile(c.global_position + fw * 4.0, 5.0, "ruzgar_k", 0.7)
	SavasSisi.ruzgar(c.get_tree(), c.global_position + fw * 4.0, 5.0, fw)
	Sfx.play("wind", p0, 1.1, 1.3)
	Sfx.play("whoosh", p0, 0.7, 1.0)


# 7 — Kemuridama: yere çarpan toplardan fışkıran kalın duman; içinde seçilmezsin, rakip göremez; rüzgâr açar
static func kemuridama(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.35)
	var r := 5.5 * _k()
	var at: Vector3 = pj.gp(c.global_position)
	var a = ALAN.kur(c, at, r, {"dogal": 0.075, "ruzgar_k": 1.3})
	var ds := []
	for i in 15:
		var ac := i * 2.4
		var u := r * 0.7 * sqrt(i / 15.0)
		var d := parca("duman_dil", "duman", a, {"yogun": 0.0, "evre": i * 1.7})
		d.position = Vector3(cos(ac) * u, 0.15, sin(ac) * u)
		d.rotation.y = ac
		ds.append([d, r * (0.34 + 0.07 * (i % 4)), 0.02 * i, 1.0 if i % 2 else -1.0])
	a.ciz = func(al, dt):
		for s in ds:
			var g := 1.0 - pow(1.0 - clampf((al.yas - s[2]) / 0.45, 0.0, 1.0), 4.0)
			s[0].scale = Vector3(1, 0.8, 1) * s[1] * maxf(0.03, g) * (1.0 + 0.04 * al.yas)
			s[0].rotation.y += dt * 0.32 * s[3]
			s[0].set_instance_shader_parameter("yogun", 0.95 * g * clampf(al.guc * 2.5, 0.0, 1.0))
		var cc = al.sahip()
		if cc != null and al.icinde(cc.global_position):
			if cc is Player:
				Buffs.add("kazetsuna_kemuridama", 0.6, {"stealth": 0.95})
			elif cc.has_method("add_buff"):
				cc.add_buff("kazetsuna_kemuridama", 0.6, {"stealth": 0.95})
	a.tik = func(_al, ic):
		for e in ic:
			pj.st(e, "blind", 0.9)
	Sfx.play("poof", at, 0.6, 1.1)
	Sfx.play("th_smoke", at, 0.8, 1.0)


# 8 — Kazaori: rakibin çevresinde dönen hatlar; dışarı adım atanı keser ve içeri iter
static func kazaori(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.7)
	var at := _yer(pj, c, t, 18.0)
	var r := 2.6
	var a = ALAN.kur(c, at, r + 1.2, {"dogal": 0.24})
	var ks := []
	for q in 4:
		var k := parca("ruzgar_kafes", "hat", a, {"evre": q * 0.31, "hiz": 2.2})
		k.position.y = 0.05 + 0.75 * (q % 2)
		ks.append(k)
	var h := {"kes": 0.0}
	a.ciz = func(al, dt):
		var g := 1.0 - pow(1.0 - clampf(al.yas / 0.35, 0.0, 1.0), 3.0)
		for q in 4:
			ks[q].rotation.y += dt * (5.5 if q % 2 else -4.6)
			ks[q].scale = Vector3(r * (2.2 - 1.2 * g) * (1.0 + 0.09 * q), 1.25, r * (2.2 - 1.2 * g) * (1.0 + 0.09 * q))
			ks[q].set_instance_shader_parameter("sonum", 1.0 - g * clampf(al.guc * 5.0, 0.0, 1.0))
		h["kes"] = maxf(0.0, h["kes"] - dt)
		var cc = al.sahip()
		if cc == null or al.yas < 0.3 or al.guc < 0.12:
			return
		for e in pj.enemies_near(cc, al.global_position, r + 0.9):
			var d: Vector3 = (e.global_position - al.global_position) * Vector3(1, 0, 1)
			if d.length() > r - 0.35 and d.length() < r + 0.7:
				_oyna(e, al.global_position + d.normalized() * (r - 0.5) + Vector3.UP * (e.global_position.y - al.global_position.y))
				if e.get("velocity") is Vector3: e.velocity = -d.normalized() * 2.0
				if h["kes"] <= 0.0:
					h["kes"] = 0.35
					pj.hit(cc, e.global_position + Vector3.UP, 0.6, pj.inf(cc, "kazetsuna_kazaori", 0.16, {"knock": 0.0, "kind": "light", "element": "fuuton"}))
					pj.st(e, "bleed", 1.5)
					Sfx.play("slash", e.global_position, 1.4, 0.6)
	yapraklar(at + Vector3.UP * 0.3, r, 3.2)
	pj.after(0.35, func():
		if pj.live(c): pj.hit(c, at + Vector3.UP, r, pj.inf(c, "kazetsuna_kazaori", 0.3, {"knock": 0.0, "kind": "light", "element": "fuuton"})))
	Sfx.play("wind", at, 0.8, 1.2)


# 9 — Hayategiri: art arda beş ince rüzgâr bıçağı tek çizgide; kısa kanama bırakır
static func hayategiri(pj, c: Node3D, t) -> void:
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 30.0)
	for i in 5:
		pj.after(0.085 * i, func():
			if not pj.live(c):
				return
			var el: Vector3 = c.global_position + Vector3.UP * (1.1 + 0.18 * sin(i * 2.3))
			var fw: Vector3 = pj.fwd(c, tt)
			if tt != null and pj.live(tt):
				fw = (tt.global_position + Vector3.UP * 1.05 - el).normalized()
			var pr := Projectile.new()
			pr.shooter = c; pr.vel = fw * 52.0; pr.radius = 0.45; pr.life = 0.75; pr.pierce = true
			pr.info = pj.inf(c, "kazetsuna_hayategiri", 0.24, {"knock": 2.0, "kind": "light", "dir": fw, "element": "fuuton"})
			var o := parca("ruzgar_ok", "hat", pr, {"hiz": 6.0, "evre": i * 0.2})
			o.scale = Vector3(2.2, 2.2, 1.7)
			var hl := parca("hilal", "hat", pr, {"hiz": 5.0})
			hl.scale = Vector3(0.75, 1.0, 0.95)
			hl.rotation.z = [0.5, -0.6, 1.3, -1.1, 0.1][i]
			pr.on_hit = func(p: Vector3, hd):
				if hd != null:
					pj.st(hd, "bleed", 2.4)
					Sfx.play("hit_blade", p, 1.3, 0.6)
			pj.get_tree().current_scene.add_child(pr)
			pr.global_position = el + fw * 0.8
			pr.look_at(pr.global_position + fw, Vector3.UP)
			Sfx.play("whoosh", el, 1.5 + 0.08 * i, 0.7))


# 10 — Taniami: sekiz kazıktan havada açılan dev tel ağ; içindekileri yere bağlar, sonra da ağ üstünde ağırlaştırır
static func taniami(pj, c: Node3D, t) -> void:
	pj.busy(c, 1.2)
	var at := _yer(pj, c, t, 20.0)
	var r := 8.0 * _k()
	var a = ALAN.kur(c, at, r, {"dogal": 0.085, "ates_k": 0.25})
	var uc := []
	for i in 8:
		var ac := TAU * i / 8.0 + 0.2
		var p: Vector3 = pj.gp(at + Vector3(cos(ac), 0, sin(ac)) * r)
		uc.append(p)
		var k := parca("sert_kazik", "ahsap", a)
		k.global_position = p
		k.scale = Vector3(1.8, 2.6, 1.8)
		k.rotation = Vector3(sin(ac) * -0.25, 0, cos(ac) * 0.25)
		if i % 2 == 0:
			var s := parca("serit", "kagit", a, {"evre": i})
			s.global_position = p + Vector3.UP * 0.9
			s.rotation.y = -ac + PI * 0.5
			s.scale = Vector3.ONE * 1.3
	var rad := []
	var hal := []
	for i in 8: rad.append(parca("sert_tel", "celik", a))
	for i in 32: hal.append(parca("sert_tel", "celik", a))
	var h := {"indi": false}
	var nokta := func(i: int, u: float, yk: float) -> Vector3:   # ağın i. kolunda u (0 orta..1 kazık) noktası; ortası kubbeli iner
		var p: Vector3 = at.lerp(uc[i % 8], u)
		return Vector3(p.x, lerpf(at.y, uc[i % 8].y, u) + 0.1 + (yk + 0.25) * (1.0 - u * u), p.z)
	a.ciz = func(al, _dt):
		var g := 1.0 - pow(1.0 - clampf(al.yas / 0.4, 0.0, 1.0), 3.0)
		var yk := 4.2 * (1.0 - smoothstep(0.35, 0.65, al.yas)) + 0.04 * sin(al.yas * 20.0)
		var son := clampf(1.0 - al.guc * 6.0, 0.0, 1.0)
		if al.yas < 1.2 or son > 0.0:   # yere oturduktan sonra ağ sabit: her kare yeniden gerilmez
			for i in 8:
				ger(rad[i], nokta.call(i, 0.0, yk), nokta.call(i, g, yk), 0.02)
				rad[i].set_instance_shader_parameter("sonum", son)
				for q in 4:
					var u := (0.24 + 0.22 * q) * g
					ger(hal[i * 4 + q], nokta.call(i, u, yk), nokta.call(i + 1, u, yk), 0.015)
					hal[i * 4 + q].set_instance_shader_parameter("sonum", son)
		if al.yas > 0.62 and not h["indi"]:
			h["indi"] = true
			var cc = al.sahip()
			if cc != null:
				for e in pj.hit(cc, al.global_position + Vector3.UP, r, pj.inf(cc, "kazetsuna_taniami", 0.85, {"knock": 0.0, "kind": "heavy", "hitstop": 0.05})):
					pj.st(e, "bind", 2.6)
					sar(pj, e, 2.6)
			for i in 6: yapraklar(at + Vector3(cos(i * 1.05), 0.1, sin(i * 1.05)) * r * 0.6, 1.4, 1.0)
			Sfx.play("chain", at, 0.7, 1.3)
			Sfx.play("land", at, 0.7, 0.9)
	a.tik = func(al, ic):
		if al.yas > 1.0:
			for e in ic: pj.st(e, "slow", 0.7)
	isilt(at + Vector3.UP * 3.0, 2.6, r * 1.5, 0.8)
	Sfx.play("throw_shuriken", at, 0.7, 1.0)
	Sfx.play("wind", at, 1.2, 0.8)
