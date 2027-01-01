extends RefCounted
## Katon v2 kart 51-57 yardımcıları (yalnız Kaenbu, Ryūka, Homura Ryūsei, Enshōdan, Enryūheki, Hobaku-en, En'arare kullanır).
## Hazır efekt YOK: eğri boyunca bükülen bantlı alev / çelik tel gölgelendiricisi (Ryūka teli, Hobaku-en yayları), tekniğin KENDİ dokusundan
## yer izi (decal), yerel döngü sesi. Görünen her şey tekniğin kendi Blender meshinden (data/fx_<id>.bin).

const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
static var _mat := {}

## Eğri gölgelendiricisi: mesh Blender'da +Y boyunca 0..1 (Godot -Z) kurulur; her karede ikinci derece Bezier (p0, p1, p2) üstünde
## [ua, ub] aralığına bükülür. Kesit x / y = eğriye dik iki eksen. Düğüm dünyanın sıfırında, birim dönüşümle durur.
const EGRI_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, world_vertex_coords;
uniform vec3 c0 : source_color = vec3(1.0, 0.969, 0.808);
uniform vec3 c1 : source_color = vec3(1.0, 0.894, 0.345);
uniform vec3 c2 : source_color = vec3(1.0, 0.698, 0.110);
uniform vec3 c3 : source_color = vec3(1.0, 0.447, 0.078);
uniform vec3 c4 : source_color = vec3(0.937, 0.224, 0.047);
uniform vec3 c5 : source_color = vec3(0.725, 0.118, 0.043);
uniform float parlak = 1.15;
uniform bool tel = false;              // çelik tel: koyu metal, kızan bölüm [kor_a, kor_b]
instance uniform vec3 p0 = vec3(0.0);
instance uniform vec3 p1 = vec3(0.0, 0.0, -0.5);
instance uniform vec3 p2 = vec3(0.0, 0.0, -1.0);
instance uniform float ua = 0.0;
instance uniform float ub = 1.0;
instance uniform float kalin = 1.0;
instance uniform float kor_a = 0.0;
instance uniform float kor_b = 0.0;
instance uniform float sonum = 0.0;
instance uniform float isi = 1.0;
instance uniform float akis = 2.6;
instance uniform float dalga = 0.03;
instance uniform float ton_kay = 0.0;
instance uniform float evre = 0.0;
varying vec3 vc;
varying float vw;

float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	vc = COLOR.rgb;
	float t = TIME + vc.g * 7.0 + evre;
	vec3 v = VERTEX;
	float n = n3(v * 3.0 - vec3(0.0, 0.0, -t * akis)) - 0.5;
	v.xy += normalize(v.xy + vec2(0.0001)) * n * dalga * (0.35 + vc.r);
	float w = mix(ua, ub, clamp(-v.z, 0.0, 1.0));
	vw = w;
	vec3 a = mix(p0, p1, w);
	vec3 b = mix(p1, p2, w);
	vec3 T = normalize(b - a + vec3(0.0, 0.0, 0.00001));
	vec3 up = abs(T.y) > 0.95 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0);
	vec3 X = normalize(cross(up, T));
	vec3 Y = cross(T, X);
	VERTEX = mix(a, b, w) + (X * v.x + Y * v.y) * kalin;
}

float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
uint hd_u(vec3 hd_vp) { uvec3 hd_vq = floatBitsToUint(hd_vp + vec3(0.5)); uint hd_vh = (hd_vq.x * 1597334677u) ^ ((hd_vq.y ^ (hd_vq.y >> 15u)) * 3812015801u) ^ ((hd_vq.z ^ (hd_vq.z >> 13u)) * 2798796415u); hd_vh = (hd_vh ^ (hd_vh >> 15u)) * 2246822519u; hd_vh = (hd_vh ^ (hd_vh >> 13u)) * 3266489917u; return hd_vh ^ (hd_vh >> 16u); }
float hd_c(vec3 hd_vi) { return float(hd_u(hd_vi) >> 8u) / 16777216.0; }
float hd_g(vec3 hd_vp) { vec3 hd_vi = floor(hd_vp), hd_vf = hd_vp - hd_vi; hd_vf = hd_vf * hd_vf * (3.0 - 2.0 * hd_vf); return clamp((mix(mix(mix(hd_c(hd_vi), hd_c(hd_vi + vec3(1.0, 0.0, 0.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 0.0)), hd_c(hd_vi + vec3(1.0, 1.0, 0.0)), hd_vf.x), hd_vf.y), mix(mix(hd_c(hd_vi + vec3(0.0, 0.0, 1.0)), hd_c(hd_vi + vec3(1.0, 0.0, 1.0)), hd_vf.x), mix(hd_c(hd_vi + vec3(0.0, 1.0, 1.0)), hd_c(hd_vi + vec3(1.0, 1.0, 1.0)), hd_vf.x), hd_vf.y), hd_vf.z) - 0.5) * 1.5 + 0.5, 0.0, 1.0); }
float hd_e3(vec3 hd_vp) { return hd_g(hd_vp) * 0.68 + hd_g(hd_vp * 2.3 + vec3(7.0)) * 0.32; }
float hd_e2(vec2 hd_vp) { return hd_e3(vec3(hd_vp, 0.37)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + vc.g * 7.0 + evre;
	if (tel) {
		// çelik: iki koyu ton + ince parlak çizgi; alevin geçtiği bölüm kızarır, başa yakın sarı
		vec3 col = mix(vec3(0.27, 0.26, 0.30), vec3(0.13, 0.12, 0.15), hd_ken((UV.y) - (0.5)));
		col = mix(col, vec3(0.55, 0.54, 0.58), hd_ken((0.06) - (abs(UV.y - 0.25))));
		if (vw > kor_a && vw < kor_b) {
			float k = (vw - kor_a) / max(0.001, kor_b - kor_a);
			col = mix(mix(c5 * 0.8, c3, hd_ken((k) - (0.45))), c1, hd_ken((k) - (0.85)));
		}
		{ hd_k *= ((sonum > 0.0) ? hd_ken((hd_e3(vec3((vw * 60.0)*0.55, 1.0, 2.0))) - (sonum)) : 1.0); }
		ALBEDO = col;
	} else {
		float r = vc.r;
		float lek = n3(vec3(UV.x * 5.0 - t * akis * 0.8, UV.y * 6.0, vc.g * 9.0));
		float ton = vc.b + (lek - 0.5) * 0.42 - r * 0.45 + 0.12 + ton_kay - (1.0 - isi) * 0.45;
		float yirt = n3(vec3(UV.x * 7.0 - t * 3.0, UV.y * 9.0, vc.g * 5.0));
		{ float _d = yirt - (r * r * 0.55 - 0.2 + sonum * 1.25); float _w = max(fwidth(_d), 1e-4); { hd_k *= (hd_ken((_d) - (-_w))); } ALPHA = clamp(_d / _w * 0.5 + 0.5, 0.0, 1.0);  }
		vec3 col = c5;
		col = mix(col, c4, hd_ken((ton) - (0.30)));
		col = mix(col, c3, hd_ken((ton) - (0.44)));
		col = mix(col, c2, hd_ken((ton) - (0.58)));
		col = mix(col, c1, hd_ken((ton) - (0.72)));
		col = mix(col, c0, hd_ken((ton) - (0.86)));
		ALBEDO = col * mix(1.0, parlak, ke_ad(0.58, ton));
	}

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""


## Eğri malzemesi: aile kodu ya da 6 HEX dizisi; tel = çelik tel görünüşü
static func egri_mat(aile = "F", tel := false, parlak := 1.15) -> ShaderMaterial:
	var renk: Array = O.AILE.get(aile, O.AILE["F"]) if aile is String else aile
	var key := "egri|%s|%s|%.2f" % [str(renk), tel, parlak]
	if _mat.has(key):
		return _mat[key]
	if not _mat.has("_sh"):
		var sh := Shader.new()
		sh.code = Game.sh(EGRI_SH)
		_mat["_sh"] = sh
	var m := ShaderMaterial.new()
	m.shader = _mat["_sh"]
	for k in 6:
		m.set_shader_parameter("c%d" % k, Color(renk[k]))
	m.set_shader_parameter("parlak", parlak)
	m.set_shader_parameter("tel", tel)
	_mat[key] = m
	return m


## Eğriye bükülen mesh örneği (sahneye eklenir, birim dönüşüm); kesim alanı geniş tutulur
static func egri_mi(v: Dictionary, ad: String, mat: Material, prm := {}) -> MeshInstance3D:
	var m := O.mi(v, ad, mat, prm)
	m.custom_aabb = Game.yol_kutusu()   # köşeler dünyaya bükülür: kendi kutusu haritanın ortasında kalıyordu
	O.sahne().add_child(m)
	m.global_transform = Transform3D.IDENTITY
	return m


static func egri_ver(m: MeshInstance3D, p0: Vector3, p1: Vector3, p2: Vector3, ua := 0.0, ub := 1.0) -> void:
	m.set_instance_shader_parameter("p0", p0)
	m.set_instance_shader_parameter("p1", p1)
	m.set_instance_shader_parameter("p2", p2)
	m.set_instance_shader_parameter("ua", ua)
	m.set_instance_shader_parameter("ub", ub)


static func bez(p0: Vector3, p1: Vector3, p2: Vector3, w: float) -> Vector3:
	return p0.lerp(p1, w).lerp(p1.lerp(p2, w), w)


## Yer izi: tekniğin kendi dokusu (v["t"][ad]); kor = ayrı ışıyan doku adı (soğuma: ışıma kademeli söner)
static func iz(v: Dictionary, ad: String, at: Vector3, boy: float, omur: float, kor := "", kor_sure := 2.5) -> Decal:
	var tx: Dictionary = v.get("t", {})
	if not tx.has(ad):
		return null
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx[ad]
	dc.size = Vector3(boy, 2.0, boy)
	dc.cull_mask = 0xFFFFF
	if kor != "" and tx.has(kor):
		dc.texture_emission = tx[kor]
		dc.emission_energy = 2.5
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	if dc.texture_emission:
		tw.tween_property(dc, "emission_energy", 0.0, kor_sure).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
		tw.tween_interval(maxf(0.0, omur - kor_sure))
	else:
		tw.tween_interval(omur)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
	return dc


## Yerel döngü sesi (konumda kalır ya da düğümü izler); sure sonunda kısa geçişle kapanır
static func dongu_ses(at: Node3D, ad: String, sure: float, vol := 0.6, pitch := 1.0) -> AudioStreamPlayer3D:
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick(ad)
	if a.stream == null:
		a.free()
		return null
	a.unit_size = 6.0
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * vol))
	a.pitch_scale = pitch
	a.autoplay = true
	at.add_child(a)
	var tw := a.create_tween()
	tw.tween_interval(maxf(0.0, sure - 0.25))
	tw.tween_property(a, "volume_db", -40.0, 0.25)
	tw.tween_callback(a.queue_free)
	return a


## Kor / kül parçacığı: ortak kor() + kendi renk geçişi
static func kor_renk(p: GPUParticles3D, renkler: Array) -> GPUParticles3D:
	var gr := Gradient.new()
	var pc := PackedColorArray()
	var of := PackedFloat32Array()
	for i in renkler.size():
		pc.append(Color(renkler[i]))
		of.append(float(i) / maxf(1.0, renkler.size() - 1))
	gr.offsets = of
	gr.colors = pc
	var gt := GradientTexture1D.new()
	gt.gradient = gr
	(p.process_material as ParticleProcessMaterial).color_ramp = gt
	return p


## Bir süre sonra yay ve sil (parçacık)
static func birak(p: GPUParticles3D, sure: float) -> void:
	var pw = weakref(p)   # parçacık sahibiyle erken silinebilir: zamanlayıcı onu doğrudan yakalamasın
	p.get_tree().create_timer(sure).timeout.connect(func():
		var p2 = pw.get_ref()
		if is_instance_valid(p2):
			p2.emitting = false
			p2.get_tree().create_timer(0.8).timeout.connect(p2.queue_free))
