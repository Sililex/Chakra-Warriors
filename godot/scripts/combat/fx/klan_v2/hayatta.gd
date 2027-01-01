extends RefCounted
## Yabanda kazanılan teknikler (core/kamp.gd: beceri 3 + kampta bir gece): klanı, hocası, parşömeni yok.
## Kusa-wana (ot ilmeği), Kehai-dachi (nefes gizleme), Yasō Chiryō (ot sargısı). Parçalar plan/blender/klan5/hayatta.py → data/fx_hayatta.bin.
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const ALAN := preload("res://scripts/combat/fx/klan_v2/alan.gd")
static var _m := {}

const OT := """shader_type spatial;
render_mode cull_disabled;
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
instance uniform float kuru = 0.35;
instance uniform float ozu = 0.0;
varying vec4 vc; varying vec3 lp;
float h1(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() { vc = COLOR; lp = VERTEX; VERTEX.x += sin(TIME * 2.6 + vc.b * 20.0 + evre) * 0.03 * vc.r * vc.r; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
uint hd_u(vec3 hd_vp) { uvec3 hd_vq = floatBitsToUint(hd_vp + vec3(0.5)); uint hd_vh = (hd_vq.x * 1597334677u) ^ ((hd_vq.y ^ (hd_vq.y >> 15u)) * 3812015801u) ^ ((hd_vq.z ^ (hd_vq.z >> 13u)) * 2798796415u); hd_vh = (hd_vh ^ (hd_vh >> 15u)) * 2246822519u; hd_vh = (hd_vh ^ (hd_vh >> 13u)) * 3266489917u; return hd_vh ^ (hd_vh >> 16u); }
float hd_c(vec3 hd_vi) { return float(hd_u(hd_vi) >> 8u) / 16777216.0; }
float hd_g(vec3 hd_vp) { vec3 hd_vi = floor(hd_vp), hd_vf = hd_vp - hd_vi; hd_vf = hd_vf * hd_vf * (3.0 - 2.0 * hd_vf); return clamp((mix(mix(mix(hd_c(hd_vi), hd_c(hd_vi + vec3(1.0, 0.0, 0.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 0.0)), hd_c(hd_vi + vec3(1.0, 1.0, 0.0)), hd_vf.x), hd_vf.y), mix(mix(hd_c(hd_vi + vec3(0.0, 0.0, 1.0)), hd_c(hd_vi + vec3(1.0, 0.0, 1.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 1.0)), hd_c(hd_vi + vec3(1.0, 1.0, 1.0)), hd_vf.x), hd_vf.y), hd_vf.z) - 0.5) * 1.5 + 0.5, 0.0, 1.0); }
float hd_e3(vec3 hd_vp) { return hd_g(hd_vp) * 0.68 + hd_g(hd_vp * 2.3 + vec3(7.0)) * 0.32; }
float hd_e2(vec2 hd_vp) { return hd_e3(vec3(hd_vp, 0.37)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= (hd_ken((hd_e3(lp * 33.0 + evre)) - (sonum * 1.02))); }
	vec3 yes = mix(vec3(0.1, 0.24, 0.07), vec3(0.42, 0.62, 0.17), vc.r * 0.7 + vc.b * 0.3);
	vec3 sar = mix(vec3(0.34, 0.25, 0.1), vec3(0.83, 0.7, 0.36), vc.r * 0.6 + vc.b * 0.4);
	ALBEDO = mix(yes, sar, clamp(kuru + (vc.b - 0.5) * 0.3, 0.0, 1.0)) * mix(0.8, 1.12, vc.g);
	ROUGHNESS = 0.85;
	BACKLIGHT = vec3(0.25, 0.35, 0.08);
	EMISSION = vec3(0.45, 1.0, 0.35) * ozu * (0.25 + vc.g);
	if (hd_k < 0.5) { discard; }
}
"""
const YAPRAK := """shader_type spatial;
render_mode cull_disabled;
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
instance uniform float kuru = 0.0;
instance uniform float ozu = 0.0;
varying vec4 vc; varying vec3 lp;
void vertex() { vc = COLOR; lp = VERTEX; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= (hd_ken((1.0 - sonum * 1.05) - (vc.r))); }
	float leke = sin(lp.x * 31.0 + evre) * sin(lp.y * 23.0 + evre * 2.0) * 0.5 + 0.5;
	vec3 r = mix(vec3(0.07, 0.27, 0.11), vec3(0.24, 0.5, 0.2), leke * 0.5 + (FRONT_FACING ? 0.1 : 0.4));
	r = mix(r, vec3(0.45, 0.33, 0.14), kuru);
	ALBEDO = mix(r, vec3(0.66, 0.82, 0.45), clamp(vc.g, 0.0, 1.0) * 0.7);
	ROUGHNESS = 0.5; SPECULAR = 0.4;
	BACKLIGHT = vec3(0.2, 0.4, 0.1);
	float ak = smoothstep(0.75, 1.0, sin(vc.r * 9.0 - TIME * 5.0 + evre));
	EMISSION = vec3(0.35, 1.0, 0.4) * ozu * (clamp(vc.g, 0.0, 1.0) * (0.5 + 1.8 * ak) + 0.06);
	if (hd_k < 0.5) { discard; }
}
"""
const CICEK := """shader_type spatial;
render_mode cull_disabled;
instance uniform float sonum = 0.0;
varying vec4 vc;
void vertex() { vc = COLOR; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= (hd_ken((1.0 - sonum * 1.05) - (vc.r))); }
	ALBEDO = mix(vec3(0.95, 0.72, 0.15), vec3(0.96, 0.97, 0.93), ke_ad(0.5, vc.g)) * mix(0.85, 1.0, vc.r);
	ROUGHNESS = 0.8; BACKLIGHT = vec3(0.4);
	if (hd_k < 0.5) { discard; }
}
"""
const BUGU := """shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
instance uniform float yogun = 0.6;
instance uniform float evre = 0.0;
varying vec4 vc;
void vertex() { vc = COLOR; VERTEX.x += sin(VERTEX.y * 4.0 + TIME * 2.0 + evre) * 0.06; }
void fragment() {
	float b = 0.5 + 0.5 * sin(UV.x * 17.0 + sin(UV.y * 9.0 - TIME * 2.2 + evre) * 2.4);
	ALBEDO = mix(vec3(0.35, 0.85, 0.4), vec3(0.93, 1.0, 0.8), b * 0.7);
	ALPHA = clamp(vc.a, 0.0, 1.0) * mix(0.25, 1.0, b) * yogun;
}
"""


static func mat(ad: String) -> ShaderMaterial:
	if not _m.has(ad):
		var s := Shader.new()
		s.code = Game.sh({"ot": OT, "yaprak": YAPRAK, "cicek": CICEK, "bugu": BUGU}[ad])
		var m := ShaderMaterial.new()
		m.shader = s
		_m[ad] = m
	return _m[ad]


static func parca(ad: String, m: String, ust: Node = null, prm := {}) -> MeshInstance3D:
	var n := O.mi(O.yukle("hayatta"), ad, mat(m), prm)
	(ust if ust != null else O.sahne()).add_child(n)
	return n


## a'dan b'ye gerilen ot örgüsü (parça boyunca 1 m, ileri = -Z)
static func ger(d: Node3D, a: Vector3, b: Vector3, kal: float) -> void:
	var v := b - a
	var L := v.length()
	if L < 0.01:
		return
	d.global_transform = Transform3D(Basis.looking_at(v / L, Vector3.UP if absf(v.y / L) < 0.95 else Vector3.RIGHT).scaled_local(Vector3(kal, kal, L)), a)


# 1 — Kusa-wana: otları düğümleyip ilmek kurarsın. Görünmesi zor; basanın bileğine dolanır, yere bağlar. Ateş ilmeği yakar.
static func kusawana(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.6)
	var eski: Array = pj.get_tree().get_nodes_in_group("ot_ilmegi").filter(func(n): return n.sahip() == c)
	if eski.size() >= 3:   # en çok üç ilmek: en eskisi çözülür
		eski[0].remove_from_group("ot_ilmegi")
		eski[0].guc = 0.0
	var at: Vector3 = pj.gp(c.global_position + pj.fwd(c, null) * 1.7)
	var a = ALAN.kur(c, at, 1.5, {"dogal": 0.003, "ates_k": 1.4})
	a.add_to_group("ot_ilmegi")
	var ts := []
	for i in 5:
		var d := parca("sert_tutam", "ot", a, {"kuru": 0.45})
		var ac := i * TAU / 5.0 + 0.3
		d.position = Vector3(cos(ac), 0, sin(ac)) * 0.85
		d.rotation.y = -ac + PI * 0.5
		ts.append(d)
	a.ciz = func(al, _dt):
		var g := clampf(al.yas / 0.5, 0.05, 1.0)
		for d in ts:
			d.scale = Vector3(1.0, 0.75 + 0.05 * sin(al.yas * 1.7 + d.rotation.y), 1.0) * g
	a.tik = func(al, ic):
		if ic.is_empty() or al.yas < 0.8 or al.guc <= 0.0:
			return
		al.guc = 0.0
		var cc = al.sahip()
		for e in ic:
			dolan(pj, e, 2.4)
			pj.hit(cc, e.global_position + Vector3.UP * 0.6, 0.8, pj.inf(cc, "hayatta_kusawana", 0.3, {"knock": 0.0, "kind": "light"}))
			pj.st(e, "bind", 2.4)
		Sfx.play("chain", al.global_position, 0.8, 0.9)
	Sfx.play("pickup", at, 0.6, 0.7)


## Ot örgüsü bilekten bele spiral dolanır, dört kök yere gerilir
static func dolan(pj, e: Node3D, sure: float) -> void:
	var bag := O.zb(e)
	var ts := []
	for i in 22:
		ts.append(parca("sert_orgu", "ot", null, {"kuru": 0.25 + 0.3 * randf()}))
	var tt := parca("sert_tutam", "ot", null, {"kuru": 0.3})
	ts.append(tt)
	O.surec(ts[0], sure + 0.4, func(x: float):
		var ee = bag.get_ref()
		if not pj.live(ee):
			for q in ts:
				if is_instance_valid(q): q.visible = false
			return
		var o: Vector3 = ee.global_position
		var son := clampf((x - sure) / 0.4, 0.0, 1.0)
		var titre := 0.014 * sin(x * 38.0) * (1.0 - son)
		for i in 18:
			if not is_instance_valid(ts[i]):
				continue
			var g := clampf((x - 0.018 * i) / 0.16, 0.0, 1.0)
			var r := lerpf(0.95, 0.27 + 0.05 * sin(i * 0.9), 1.0 - pow(1.0 - g, 3.0)) + titre
			var a0 := TAU * i / 7.0
			var a1 := TAU * (i + 1) / 7.0
			var y := 0.1 + 0.05 * i
			ts[i].visible = g > 0.0
			ger(ts[i], o + Vector3(cos(a0) * r, y, sin(a0) * r), o + Vector3(cos(a1) * r, y + 0.05, sin(a1) * r), 1.9)
			ts[i].set_instance_shader_parameter("sonum", son)
		for i in 4:   # yere gerilen kökler
			var q = ts[18 + i]
			if is_instance_valid(q):
				var ac := i * PI * 0.5 + 0.5
				ger(q, pj.gp(o + Vector3(cos(ac), 0, sin(ac)) * 1.15), o + Vector3(cos(ac) * 0.26, 0.75 + titre, sin(ac) * 0.26), 1.6)
				q.set_instance_shader_parameter("sonum", son)
		if is_instance_valid(tt):
			tt.global_position = o
			tt.scale = Vector3(1.9, 1.3 * clampf(x / 0.2, 0.05, 1.0), 1.9)
			tt.set_instance_shader_parameter("sonum", son))
	pj.after(sure + 0.45, func():
		for q in ts:
			if is_instance_valid(q): q.queue_free())


# 2 — Kehai-dachi: nefesini ve chakranı kısarsın; adımın duyulmaz, hayvan bile fark etmez. Saldırınca ya da vurulunca bozulur.
static func kehaidachi(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.4)
	var bag := O.zb(c)
	var a = ALAN.kur(c, pj.gp(c.global_position), 1.4, {"dogal": 0.012})
	var hl := parca("sert_halka", "ot", a, {"kuru": 0.55})
	var can0: float = c.hp
	var ys := []
	for i in 7:   # üstüne konan birkaç yaprak: hareketsizliğin işareti
		var y := parca("sert_yaprak", "yaprak", a, {"kuru": 0.3 + 0.4 * randf()})
		y.scale = Vector3.ONE * randf_range(0.1, 0.17)
		ys.append([y, randf() * TAU, randf_range(0.4, 1.3), randf_range(1.6, 2.6)])
	a.ciz = func(al, _dt):
		var cc = bag.get_ref()
		if cc == null or not pj.live(cc) or cc.hp < can0 - 1.0:
			al.guc = 0.0
			return
		can0 = maxf(can0, cc.hp)
		if al.yas > 0.6 and cc is Player and cc.combat != null and String(cc.combat.action) in ["attack", "cast", "throw"]:
			al.guc = 0.0
			return
		if cc is Player:
			Buffs.add("hayatta_kehaidachi", 0.5, {"stealth": 0.92})
		else:
			cc.add_buff("hayatta_kehaidachi", 0.5, {"stealth": 0.92})
		al.global_position = pj.gp(cc.global_position)
		var u := clampf(al.yas / 0.7, 0.0, 1.0)
		hl.scale = Vector3(0.4 + 1.1 * u, 1.0 - 0.4 * u, 0.4 + 1.1 * u)
		hl.set_instance_shader_parameter("sonum", clampf((al.yas - 0.9) / 0.9, 0.0, 1.0))
		for s in ys:
			var k: float = fposmod(al.yas / s[3] + s[1], 1.0)
			s[0].position = Vector3(cos(s[1] + k * 2.2) * s[2], 1.9 * (1.0 - k) + 0.02, sin(s[1] + k * 2.2) * s[2])
			s[0].rotation = Vector3(sin(k * 9.0 + s[1]) * 0.9, s[1] + k * 4.0, cos(k * 7.0) * 0.6)
			s[0].set_instance_shader_parameter("sonum", clampf((k - 0.85) / 0.15, 0.0, 1.0))
	Sfx.play("heartbeat", c.global_position, 0.7, 0.6)


# 3 — Yasō Chiryō: ezilen yaban otları yaraya sarılır; zehir, yanık ve kanama kesilir, can yavaş yavaş döner. Yakındaki dosta da yarar.
static func yasochiryo(pj, c: Node3D, _t) -> void:
	pj.busy(c, 0.9)
	var kimler := [c]
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if f != c and f is Fighter and not f.is_dead() and f.team == c.team and f.global_position.distance_to(c.global_position) < 4.0:
			kimler.append(f)
	for k in kimler.slice(0, 3):
		sargi(pj, k)
	Sfx.play("heal", c.global_position, 0.8, 0.9)


static func sargi(pj, e: Node3D) -> void:
	var bag := O.zb(e)
	var DK = load("res://scripts/combat/fx/doku_fx.gd")
	for s in ["poison", "burn", "bleed"]:
		if e.statuses.has(s):
			e.statuses.erase(s)
	DK.cure(e, 0.0)
	const SURE := 6.0
	var ys := []
	for i in 11:
		var y := parca("sert_yaprak", "yaprak", null, {"ozu": 1.0})
		ys.append(y)
	var cs := []
	for i in 9:
		cs.append(parca("sert_cicek", "cicek"))
	var h := {"t": 0.0}
	O.surec(ys[0], SURE, func(x: float):
		var ee = bag.get_ref()
		if not pj.live(ee):
			for q in ys + cs:
				if is_instance_valid(q): q.visible = false
			return
		var o: Vector3 = ee.global_position
		var son := clampf((x - SURE + 0.9) / 0.9, 0.0, 1.0)
		for i in ys.size():
			if not is_instance_valid(ys[i]):
				continue
			var g := 1.0 - pow(1.0 - clampf((x - 0.05 * i) / 0.55, 0.0, 1.0), 3.0)
			var ac: float = i * 2.4 + (1.0 - g) * 3.5 + ee.rotation.y
			var r := lerpf(1.5, 0.25, g)
			var yk := lerpf(0.1, 0.72 + 0.075 * i, g) - 0.5 * son * son
			ys[i].global_position = o + Vector3(cos(ac) * r, yk, sin(ac) * r)
			# yaprak gövdeye yatar: boyu çevreyi dolanır, üst yüzü dışa bakar
			var dis := Vector3(cos(ac), 0.12, sin(ac)).normalized()
			var tey := Vector3(-sin(ac), 0.22 if i % 2 else -0.2, cos(ac)).normalized()
			ys[i].global_transform.basis = Basis(tey.cross(dis).normalized(), dis, -tey).orthonormalized().scaled(Vector3.ONE * (0.3 + 0.12 * g))
			ys[i].set_instance_shader_parameter("ozu", 0.9 * g * (1.0 - son))
			ys[i].set_instance_shader_parameter("kuru", clampf((x - 3.0) / 3.0, 0.0, 0.85))
			ys[i].set_instance_shader_parameter("sonum", son)
		for i in cs.size():
			if is_instance_valid(cs[i]):
				var k: float = fposmod(x * 0.5 + i * 0.37, 1.0)
				var ac := i * 2.4 + k * 2.0
				cs[i].global_position = o + Vector3(cos(ac) * (0.5 + 0.5 * k), 0.4 + 1.7 * k, sin(ac) * (0.5 + 0.5 * k))
				cs[i].rotation = Vector3(k * 5.0, ac, k * 3.0)
				cs[i].scale = Vector3.ONE * (0.9 * sin(k * PI))
				cs[i].set_instance_shader_parameter("sonum", son)
		if x - h["t"] > 0.45 and son <= 0.0:
			h["t"] = x
			pj.heal(ee, ee.max_hp * 0.018)
			var b := parca("oz", "bugu", null, {"yogun": 0.0})
			var ac := randf() * TAU
			b.global_position = o + Vector3(cos(ac), 0.2, sin(ac)) * 0.35
			b.rotation.y = randf() * TAU
			O.surec(b, 1.1, func(z: float):
				b.global_position += Vector3.UP * 0.006
				b.scale = Vector3.ONE * (0.6 + 0.4 * z)
				b.set_instance_shader_parameter("yogun", 0.55 * sin(z / 1.1 * PI))))
	pj.after(SURE + 0.05, func():
		for q in ys + cs:
			if is_instance_valid(q): q.queue_free())
	var l := OmniLight3D.new()
	l.light_color = Color(0.5, 1.0, 0.5)
	l.omni_range = 4.0
	l.light_energy = 0.0
	O.sahne().add_child(l)
	O.surec(l, 2.2, func(x: float):
		var ee = bag.get_ref()
		if ee != null and is_instance_valid(ee):
			l.global_position = ee.global_position + Vector3.UP
		l.light_energy = 1.5 * sin(minf(1.0, x / 2.2) * PI))
