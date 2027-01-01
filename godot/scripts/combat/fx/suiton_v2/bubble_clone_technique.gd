extends RefCounted
## Bubble Clone Technique v2 (Suiton rehberi kart 054): insan silüetini tutan köpük klonu.
## Oynanış eskisiyle birebir (suiton_g11.bubble_clone): meşguliyet 0.5; klon kullanıcının 2.5 m yanında, 0.6 sn sonra doğar (yem klon,
## süresiz, duman çıkarmaz); dokununca patlar: 3.5 m içinde hasar 0.5 (itme 6, ağır, suiton) + 1.5 sn sersemletme.
## Görsel: plan/blender/suiton/v2/bubble_clone_technique.py → data/fx_bubble_clone_technique.bin + bu dosyadaki kabarcık gölgelendiricisi
## (içi berrak = alfa kesme; yalnız kenar, üstte uzun soğuk yay, altta kısa sıcak yansıma, dar kenarda gökkuşağı; saydam katman yok).
## Kuruluş: tabandan sarmal yükselen kabarcıklar bel ve omuz hattında sıklaşır, klon doğunca içine çekilir. Klon (mevcut klonun kendi
## iskeleti): kenarlarında gezinen küçük gökkuşağı yayları, yüz ortası temiz. Patlama: en yakın düşman tarafı çöker, zar parçaları ve
## kabarcıklar ters yöne savrulur, ince zar halkası; temastan sonra ikinci klon / iz kalmaz (klonla aynı ömür).

const ID := "bubble_clone_technique"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const B := ["5BAECC", "B9F4FF", "F2C7E0"]

const KAB_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled, diffuse_lambert;
uniform vec3 c0 : source_color = vec3(0.357, 0.682, 0.8);
uniform vec3 c1 : source_color = vec3(0.725, 0.957, 1.0);
uniform vec3 c2 : source_color = vec3(0.949, 0.78, 0.878);
instance uniform float sonum = 0.0;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
uint hd_u(vec3 hd_vp) { uvec3 hd_vq = floatBitsToUint(hd_vp + vec3(0.5)); uint hd_vh = (hd_vq.x * 1597334677u) ^ ((hd_vq.y ^ (hd_vq.y >> 15u)) * 3812015801u) ^ ((hd_vq.z ^ (hd_vq.z >> 13u)) * 2798796415u); hd_vh = (hd_vh ^ (hd_vh >> 15u)) * 2246822519u; hd_vh = (hd_vh ^ (hd_vh >> 13u)) * 3266489917u; return hd_vh ^ (hd_vh >> 16u); }
float hd_c(vec3 hd_vi) { return float(hd_u(hd_vi) >> 8u) / 16777216.0; }
float hd_g(vec3 hd_vp) { vec3 hd_vi = floor(hd_vp), hd_vf = hd_vp - hd_vi; hd_vf = hd_vf * hd_vf * (3.0 - 2.0 * hd_vf); return clamp((mix(mix(mix(hd_c(hd_vi), hd_c(hd_vi + vec3(1.0, 0.0, 0.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 0.0)), hd_c(hd_vi + vec3(1.0, 1.0, 0.0)), hd_vf.x), hd_vf.y), mix(mix(hd_c(hd_vi + vec3(0.0, 0.0, 1.0)), hd_c(hd_vi + vec3(1.0, 0.0, 1.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 1.0)), hd_c(hd_vi + vec3(1.0, 1.0, 1.0)), hd_vf.x), hd_vf.y), hd_vf.z) - 0.5) * 1.5 + 0.5, 0.0, 1.0); }
float hd_e3(vec3 hd_vp) { return hd_g(hd_vp) * 0.68 + hd_g(hd_vp * 2.3 + vec3(7.0)) * 0.32; }
float hd_e2(vec2 hd_vp) { return hd_e3(vec3(hd_vp, 0.37)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec3 col = c1;
	float on = 0.0;
	if (fr > 0.8) { col = fr > 0.94 ? c0 : c1; on = 1.0; }
	else if (NORMAL.y > 0.35 && NORMAL.x < 0.2 && fr > 0.42 && fr < 0.58) { col = vec3(0.93, 1.0, 1.0); on = 1.0; }
	else if (NORMAL.y < -0.55 && NORMAL.x > 0.05 && fr > 0.5 && fr < 0.6) { col = c2; on = 1.0; }
	if (on > 0.5 && fr > 0.86 && fr < 0.94) {
		col = mix(c1, c2, step(0.5, fract(atan(NORMAL.y, NORMAL.x) * 0.95 + TIME * 0.35)));
	}
	{ hd_k *= (hd_ken((on) - (0.5))); }
	{ hd_k *= ((sonum > 0.0) ? hd_ken((hd_e3((NORMAL * 7.0)*0.55 + 0.37)) - (sonum)) : 1.0); }
	ALBEDO = col;
	if (hd_k < 0.5) { discard; }
}
void light() {
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * 0.75;
}
"""

const ORT_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled, diffuse_lambert;
uniform vec3 c1 : source_color = vec3(0.725, 0.957, 1.0);
uniform vec3 c2 : source_color = vec3(0.949, 0.78, 0.878);
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	{ hd_k *= (hd_ken((fr) - (0.74))); }
	float a = atan(wp.x, wp.z);
	float b = sin(wp.y * 6.5 - TIME * 2.2 + a * 2.0);
	{ hd_k *= (hd_ken((b) - (0.72))); }
	ALBEDO = mix(c1, c2, ke_ad(0.86, b));
	if (hd_k < 0.5) { discard; }
}
void light() {
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * 0.8;
}
"""

static var _mat := {}


static func _sh(ad: String, kod: String) -> ShaderMaterial:
	if not _mat.has(ad):
		var sh := Shader.new()
		sh.code = Game.sh(kod)
		var m := ShaderMaterial.new()
		m.shader = sh
		_mat[ad] = m
	return _mat[ad]


static func kab_mat() -> ShaderMaterial:
	return _sh("kab", KAB_SH)


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	var at = pj.gp(c.global_position + c.face_dir().cross(Vector3.UP) * 2.5)
	_kurulus(v, at)
	Sfx.play("water", at, 1.7, 0.35)
	var hc := {"c": c}   # sonra çalışan lambdalar düğüm yakalamasın (serbest kalan yakalama hatası)
	pj.after(0.6, func():
		var cc = hc["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var d = pj.decoy(cc, at, 15.0, func(pos):
			_patla(pj, v, pj.gp(pos), hc)
			var ca = hc["c"]
			if is_instance_valid(ca):
				for e in pj.hit(ca, pos + Vector3.UP, 3.5, pj.inf(ca, ID, 0.5, {"knock": 6.0, "kind": "heavy", "element": "suiton"})):
					pj.st(e, "stun", 1.5)
			Sfx.play("water", pos, 1.3))
		if d:
			d.set("timed", false)
			d.set_meta("no_smoke", true)
			_ortu(d)
			var wd: WeakRef = weakref(d)
			d.get_tree().create_timer(0.3).timeout.connect(func():
				var x = wd.get_ref()
				if x != null and is_instance_valid(x):
					_ortu(x)))


## Tabandan sarmal yükselen kabarcıklar; bel (1.0) ve omuz (1.4) hattında sıklaşır; 0.6-0.78 sn klonun içine çekilir
static func _kurulus(v: Dictionary, at: Vector3) -> void:
	if O.kamera_uzak(at) > 60.0:
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var veri: Array = []
	var n := 16
	for i in n:
		var k := O.mi(v, "kab", kab_mat())
		kok.add_child(k)
		var hedef_y: float = [0.35, 0.7, 1.0, 1.0, 1.05, 1.15, 1.35, 1.4, 1.42, 1.45, 1.6, 0.95, 1.25, 1.4, 1.0, 0.55][i]
		var gen := 0.32 if hedef_y > 1.3 and hedef_y < 1.5 else (0.2 if hedef_y > 1.55 else 0.25)
		veri.append([k, randf() * TAU, hedef_y, gen * randf_range(0.6, 1.1), randf_range(0.06, 0.15), randf_range(0.0, 0.18)])
		k.scale = Vector3.ONE * 0.001
	O.surec(kok, 0.8, func(x: float):
		for e in veri:
			var k: MeshInstance3D = e[0]
			var g0: float = e[5]
			var u := clampf((x - g0) / 0.42, 0.0, 1.0)
			var s := u * u * (3.0 - 2.0 * u)
			var a: float = e[1] + (1.0 - s) * 3.2
			var r: float = lerpf(0.6, float(e[3]), s)
			k.position = Vector3(cos(a) * r, lerpf(0.05, float(e[2]), s), sin(a) * r * 0.7)
			var sk: float = e[4] * clampf(u * 4.0, 0.0, 1.0)
			if x > 0.6:
				sk *= 1.0 - clampf((x - 0.6) / 0.18, 0.0, 1.0)
				k.position = k.position.lerp(Vector3(0, k.position.y, 0), clampf((x - 0.6) / 0.18, 0.0, 1.0))
			k.scale = Vector3.ONE * maxf(0.001, sk))


## Klonun kendi modeline kenar yayı örtüsü (klonla birlikte silinir)
static func _ortu(d: Node) -> void:
	var m = d.get("model")
	if m == null or not is_instance_valid(m):
		return
	var om := _sh("ortu", ORT_SH)
	for mi in m.find_children("*", "MeshInstance3D", true, false):
		if (mi as MeshInstance3D).material_overlay == null:
			(mi as MeshInstance3D).material_overlay = om


## Patlama: temas tarafı (en yakın düşman) çöker, zar parçaları ve kabarcıklar ters yöne; ince zar halkası; ağır damlalar
static func _patla(pj, v: Dictionary, g: Vector3, hc: Dictionary) -> void:
	var uzak := O.kamera_uzak(g)
	if uzak > 80.0:
		return
	var p := g + Vector3.UP * 1.0
	var yon := Vector3.FORWARD
	var ca = hc["c"]
	if is_instance_valid(ca):
		var en: float = 99.0
		for e in pj.enemies_near(ca, p, 8.0):
			var dd: float = e.global_position.distance_to(p)
			if dd < en:
				en = dd
				yon = e.global_position - p
	yon.y = 0.0
	yon = yon.normalized() if yon.length() > 0.05 else Vector3.FORWARD
	var ters := -yon
	# zar halkası: temasa bakar, hızla açılır
	var h := O.mi(v, "halka", O.su(B), {"dalga": 0.01, "akis": 2.0})
	O.sahne().add_child(h)
	h.global_position = p + yon * 0.15
	h.look_at(h.global_position + yon, Vector3.UP)   # halka düzlemi temasa bakar
	O.surec(h, 0.3, func(x: float):
		h.scale = Vector3.ONE * (0.4 + 1.4 * (1.0 - pow(1.0 - x / 0.3, 2.0)))
		h.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.2, 0.0, 1.0)))
	# zar parçaları: temasın tersine yarım kürede savrulur, dönerek söner
	var n := 9 if uzak < 30.0 else 4
	for i in n:
		var z := O.mi(v, "zar%d" % (i % 3), O.su(B), {"dalga": 0.01, "akis": 1.5})
		O.sahne().add_child(z)
		var dy := (ters * randf_range(0.4, 1.0) + Vector3(randf_range(-0.8, 0.8), randf_range(-0.6, 0.9), randf_range(-0.8, 0.8))).normalized()
		var p0 := p + dy * randf_range(0.15, 0.45) + Vector3.UP * randf_range(-0.6, 0.6)
		z.global_position = p0
		z.look_at(p0 + dy, Vector3.UP if absf(dy.y) < 0.95 else Vector3.RIGHT)
		var s0 := randf_range(0.18, 0.32)
		var hiz := randf_range(2.5, 5.0)
		var don := Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9))
		z.scale = Vector3.ONE * s0
		O.surec(z, 0.5, func(x: float):
			z.global_position = p0 + dy * hiz * x - Vector3.UP * 3.0 * x * x
			z.rotation += don / 60.0
			z.scale = Vector3.ONE * s0 * (1.0 - 0.5 * x / 0.5)
			z.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.35, 0.0, 1.0)))
	# temas tarafından fırlayan küçük kabarcıklar (patlayarak söner)
	for i in (6 if uzak < 30.0 else 2):
		var k := O.mi(v, "kab", kab_mat())
		O.sahne().add_child(k)
		var dk := (ters + Vector3(randf_range(-0.7, 0.7), randf_range(0.0, 0.9), randf_range(-0.7, 0.7))).normalized()
		var k0 := p + Vector3.UP * randf_range(-0.4, 0.5)
		var ks := randf_range(0.05, 0.12)
		var son := randf_range(0.35, 0.7)
		O.surec(k, son, func(x: float):
			k.global_position = k0 + dk * 2.2 * x + Vector3.UP * 0.4 * x
			k.scale = Vector3.ONE * ks * (1.0 + 0.3 * x)
			k.set_instance_shader_parameter("sonum", clampf((x - son + 0.08) / 0.08, 0.0, 1.0)))
	if uzak < 40.0:
		var dm := O.damla(10, 0.3, ters + Vector3.UP * 0.4, 70.0, 2.0, 4.5, [B[1], B[0]])
		O.sahne().add_child(dm)
		dm.global_position = p
		dm.get_tree().create_timer(1.2).timeout.connect(dm.queue_free)
	if g.y - Game.terrain_height(g.x, g.z) < 0.4:
		O.YI.ekle(g, 1.2, O.YI.SU, 3.0)
	Sfx.play("pop", p, 1.0, 0.5)
