extends RefCounted
## Suiton v2 kart 081-090 kabarcık MALZEMELERİ (yalnız malzeme; şekiller her tekniğin kendi Blender modelinden, data/fx_<id>.bin).
## Bu bir teknik dosyası değil (aynı adlı jutsu yok); Hōmatsu Tadayoi, Obore Awa, Sumi Awa, Kibaku Awa, Sekken Awa, Mekura Awa kullanır.
## Rehber paleti B (kabarcık): iç alan berrak (alfa kesme, saydam katman yok), kenarda keskin iki ton, üstte uzun soğuk yay,
## altta kısa sıcak yansıma, gökkuşağı yalnız en dar açıdaki ince kenarda. Zar sahne ışığını alır (gece kararır), ışık saçmaz.

const AILE_B := ["5BAECC", "B9F4FF", "F2C7E0"]
const YI := preload("res://scripts/world/yer_izi.gd")

static var _mat := {}

const ZAR_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled, depth_draw_opaque;
uniform vec3 c0 : source_color = vec3(0.357, 0.682, 0.8);
uniform vec3 c1 : source_color = vec3(0.725, 0.957, 1.0);
uniform vec3 c2 : source_color = vec3(0.949, 0.78, 0.878);
uniform vec3 su_c : source_color = vec3(0.157, 0.608, 0.749);
instance uniform float sonum = 0.0;     // 0 tam, 1 yırtıldı (A sırasıyla, kesik kenar)
instance uniform float titre = 0.015;   // zar yüzeyi yalpası (m)
instance uniform float sark = 0.0;      // alt yarı ağırlıkla sarkar (m)
instance uniform float ezik = 0.0;      // bir yönden içe çökme (m)
instance uniform vec3 ezik_yon = vec3(0.0, 0.0, -1.0);
instance uniform float kalin = 1.0;     // kenar bandı kalınlığı
instance uniform float seviye = -99.0;  // yerel su seviyesi: altında kenar suyla dolu (kalın, koyu)
instance uniform float cizgi = 0.0;     // dönen film çizgileri (Kibaku)
instance uniform float don = 0.0;       // çizgilerin dönüşü (rad)
instance uniform float evre = 0.0;
varying vec4 vc;
varying float ly;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
	vc = COLOR;
	float t = TIME + evre;
	vec3 n0 = normalize(VERTEX + vec3(0.0, 1e-5, 0.0));
	VERTEX += NORMAL * (sin(t * 2.3 + VERTEX.y * 6.0 + vc.b * 5.0) * 0.6 + sin(t * 1.6 + VERTEX.x * 5.0 + 2.0) * 0.4) * titre;
	VERTEX.y -= sark * pow(max(-n0.y, 0.0), 1.5);
	float f = max(dot(n0, ezik_yon), 0.0);
	VERTEX -= ezik_yon * f * f * ezik;
	ly = VERTEX.y;
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float fr = 1.0 - abs(dot(NORMAL, VIEW));
	vec2 nd = NORMAL.xy;
	float nl = length(nd);
	nd = nl > 1e-4 ? nd / nl : vec2(0.0, 1.0);
	float sualt = ke_ad(ly, seviye);
	float thr = 1.0 - 0.3 * kalin - sualt * 0.22;
	float e_rim = (fr - thr) * 4.0;
	// üstte uzun soğuk yay, altta kısa sıcak yansıma (görüş uzayında sabit: kabarcık dönse de ışık yerinde)
	float ac = dot(nd, vec2(-0.55, 0.835));
	float e_cool = min(min(fr - 0.30, 0.43 - fr) * 8.0, (ac - 0.55) * 1.5);
	float aw2 = dot(nd, vec2(0.6, -0.8));
	float e_warm = min(min(fr - 0.27, 0.36 - fr) * 8.0, (aw2 - 0.86) * 1.5);
	float e_line = -1.0;
	if (cizgi > 0.0) {
		float s = sin((UV.x * 2.0 + UV.y * 1.2) * 6.2832 + don);
		e_line = min((s - 0.9) * 3.0, (fr - 0.12) * 4.0) * cizgi;
	}
	float e = max(max(e_rim, e_line), max(e_cool, e_warm));
	float lek = n3(vec3(UV * vec2(9.0, 7.0), vc.b * 5.0 + evre));
	float d = vc.a + (lek - 0.5) * 0.2 - sonum * 1.2;
	e = min(e, d * 4.0);
	float aw = max(fwidth(e), 1e-4);
	{ hd_k *= (hd_ken((e) - (-aw))); }
	ALPHA = clamp(e / aw * 0.5 + 0.5, 0.0, 1.0);
	
	float w = max(fwidth(fr), 1e-4);
	vec3 col = mix(c1, c0, smoothstep(thr + (1.0 - thr) * 0.55 - w, thr + (1.0 - thr) * 0.55 + w, fr));
	// gökkuşağı yalnız en dar kenarda, çevre boyunca kesik
	float ir = ke_ad(0.955, fr) * ke_ad(0.35, sin(atan(nd.y, nd.x) * 3.0 + TIME * 0.7 + evre));
	col = mix(col, c2, ir);
	col = mix(col, mix(su_c, c0, 0.35), sualt);
	float hl = ke_ad(0.0, e_cool) * ke_ad(e_rim, 0.0);
	float hw = ke_ad(0.0, e_warm) * ke_ad(e_rim, 0.0);
	col = mix(col, vec3(0.93, 0.99, 1.0), hl);
	col = mix(col, c2, hw);
	ALBEDO = col;
	EMISSION = col * (hl + hw) * 0.3;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
void light() {
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * 0.8;
}
"""

const OZ_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 c0 : source_color = vec3(1.0, 1.0, 1.0);
uniform vec3 c1 : source_color = vec3(0.62, 0.91, 1.0);
uniform vec3 c2 : source_color = vec3(0.29, 0.62, 0.85);
uniform float parlak = 1.6;
instance uniform float parla = 0.0;   // 1 = bembeyaz (patlama anı)
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
varying vec4 vc;
void vertex() { vc = COLOR; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float fr = 1.0 - abs(dot(NORMAL, VIEW));
	float ton = 1.0 - fr * 1.2 + parla * 0.8 + (1.0 - vc.r) * 0.25 - 0.2;
	float w = max(fwidth(ton), 1e-4);
	vec3 col = mix(c2, c1, smoothstep(0.25 - w, 0.25 + w, ton));
	col = mix(col, c0, smoothstep(0.6 - w, 0.6 + w, ton));
	float d = vc.a - sonum * 1.1;
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	ALBEDO = col * mix(1.0, parlak, smoothstep(0.6 - w, 0.6 + w, ton));

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""


static func _c(h) -> Color:
	return Color(h) if h is String else h


## Kabarcık zarı (palet B ya da 3 HEX); su = içi dolunca kenar tonu
static func zar(renk: Array = AILE_B, su := "289BBF") -> ShaderMaterial:
	var key := "zar|%s|%s" % [str(renk), su]
	if not _mat.has(key):
		if not _mat.has("_zsh"):
			var sh := Shader.new()
			sh.code = Game.sh(ZAR_SH)
			_mat["_zsh"] = sh
		var m := ShaderMaterial.new()
		m.shader = _mat["_zsh"]
		for k in 3:
			m.set_shader_parameter("c%d" % k, _c(renk[k]))
		m.set_shader_parameter("su_c", _c(su))
		_mat[key] = m
	return _mat[key]


## Parlayan öz (Kibaku'nun chakra düğümü, Mekura'nın ışık yıldızı): içten dışa 3 keskin bant, HDR payı
static func oz(renk: Array = ["FFFFFF", "9FE8FF", "4A9FD8"], parlak := 1.6) -> ShaderMaterial:
	var key := "oz|%s|%.2f" % [str(renk), parlak]
	if not _mat.has(key):
		if not _mat.has("_osh"):
			var sh := Shader.new()
			sh.code = Game.sh(OZ_SH)
			_mat["_osh"] = sh
		var m := ShaderMaterial.new()
		m.shader = _mat["_osh"]
		for k in 3:
			m.set_shader_parameter("c%d" % k, _c(renk[k]))
		m.set_shader_parameter("parlak", parlak)
		_mat[key] = m
	return _mat[key]


## Yerel yön (dünya yönünü düğümün yerel uzayına çevir; ezik_yon için)
static func yerel_yon(n: Node3D, dunya: Vector3) -> Vector3:
	if not n.is_inside_tree():
		return Vector3(0, 0, -1)
	var l := n.global_basis.inverse() * dunya
	return l.normalized() if l.length() > 1e-4 else Vector3(0, 0, -1)


## Yer / su tepkisi: suyun üstündeyse halka, değilse kısa ıslak zemin izi (yeni ıslaklık durumu yaratmaz; yalnız dünya görüntüsü)
static func islat(at: Vector3, r: float, omur := 6.0) -> void:
	var wl := WaterWaves.surface_at(at, 1.2)
	if not is_nan(wl):
		WaterWaves.react(Vector3(at.x, wl, at.z), r * 0.6, "water")
		return
	var yer := Game.terrain_height(at.x, at.z)
	if at.y - yer < 1.5:
		YI.ekle(Vector3(at.x, yer, at.z), maxf(0.45, r), YI.SU, omur)
