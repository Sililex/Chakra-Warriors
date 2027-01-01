extends RefCounted
## Doton v2 ortak altyapı (Doton rehberi 2026-12-22, C:\Users\serpe\Desktop\Chakra-Warriors-Doton.md):
## her tekniğin KENDİ Blender modeli (data/fx_<id>.bin, plan/blender/doton/v2/<id>.py) yüklenir; burada yalnız malzeme ve altyapı var,
## hazır efekt (çarpma / mermi / duman / kaya kalıbı) YOK. Yükleyici, mi(), surec(), isik() Katon v2 ortağından gelir (aynı .bin biçimi).
## Köşe rengi (rehber): R = yüzeye yakınlık (0 kök/gömülü, 1 dış yüz), G = kırık kenar (1 = ışık alan sırt), B = hareket evresi, A = çözülme sırası.
## Katılar SAHNE IŞIĞI alır (gece / gündüz), 3 keskin bant (geçiş tek piksel, kenar yumuşatmalı). Hareket her karede (60+ FPS).

const KO := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const FR := preload("res://scripts/combat/fx/doton_v2/firca.gd")
const YI := preload("res://scripts/world/yer_izi.gd")

## Rehber paletleri: [ışık alan sırt, ana yüz, koyu kök]
const AILE := {
	"T": ["D0A274", "90664B", "49362F"],   # toprak ve kaya
	"S": ["BA9268", "82604B", "3C302C"],   # yapı
	"M": ["AE8052", "704C37", "392B28"],   # balçık ve kum
	"Y": ["AE9574", "68503F", "302825"],   # yer altı
	"A": ["ABB2B9", "656779", "303039"],   # beden ve ağırlık
	"D": ["C19668", "846349", "45372F"],   # eklemli gövde
	"K": ["F3EDD3", "D9C8A5", "8E785F"],   # kil
}

static var _mat := {}

const TAS_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled;
uniform vec3 c0 : source_color = vec3(0.816, 0.635, 0.455);
uniform vec3 c1 : source_color = vec3(0.565, 0.4, 0.294);
uniform vec3 c2 : source_color = vec3(0.286, 0.212, 0.184);
instance uniform float sonum = 0.0;    // 0 tam, 1 tamamen çözüldü (A sırasıyla, kesik kenar)
instance uniform float evre = 0.0;
instance uniform float titre = 0.0;    // anlık sarsıntı (m): yükselişte / darbede kısa titreşim
instance uniform float kizar = 0.0;    // 0-1: kırık sırtlarda sıcak çizgi (yalnız gerçek patlama / ısı)
varying vec4 vc;
// boya değerleri (her teknik kendi sayısını firca.gd'den alır)
uniform float olcek = 1.0;      // desen sıklığı (metre başına)
uniform float katman = 0.35;    // yatay tortu tabakası
uniform float catlak = 0.5;     // koyu kılcal çatlak
uniform float kontrast = 1.0;   // fırça lekesi
uniform float kenar = 1.0;      // yontulmuş kenar ışığı
varying vec3 yz;
varying vec3 yuz;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
vec3 h33(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; uint krm_i = (krm_h ^ 2654435769u) * 2246822519u; krm_i ^= krm_i >> 15u; uint krm_j = (krm_i ^ 1640531527u) * 3266489917u; krm_j ^= krm_j >> 14u; return vec3(float(krm_h >> 8u) / 16777216.0, float(krm_i >> 8u) / 16777216.0, float(krm_j >> 8u) / 16777216.0); }
// köşeli yontma: en yakın hücrenin rastgele tonu + iki hücre arasındaki kırık çizgisi
vec2 yont(vec3 p) {
	vec3 i0 = floor(p - 0.5);
	float d1 = 9.0; float d2 = 9.0; float ton = 0.0;
	for (int k = 0; k < 8; k++) {
		vec3 g = i0 + vec3(float(k & 1), float((k >> 1) & 1), float(k >> 2));
		vec3 r = h33(g);
		vec3 f = g + 0.5 + (r - 0.5) * 0.85 - p;
		float dd = dot(f, f);
		if (dd < d1) { d2 = d1; d1 = dd; ton = r.x; } else if (dd < d2) { d2 = dd; }
	}
	return vec2(ton, sqrt(d2) - sqrt(d1));
}
void vertex() {
	vc = COLOR;
	yuz = mat3(MODEL_MATRIX) * NORMAL;
	yz = VERTEX * vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	if (titre > 0.0) {
		float t = TIME * 61.0 + vc.b * 13.0 + evre;
		VERTEX += vec3(sin(t), cos(t * 1.3), sin(t * 0.7 + 1.0)) * titre * (0.3 + vc.r);
	}
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float d = vc.a - sonum * 1.02;
	if (sonum > 0.0) {
		float aw = max(fwidth(d), 1e-4);
		{ hd_k *= (hd_ken((d) - (-aw))); }
		ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
		
	}
	// boyanmış taş: eğik fırça darbeleri, tortu katları, kılcal çatlak, kırık kırık kenar ışığı
	vec3 q = yz * olcek + vc.b * 7.0;
	vec3 sk = q + q.yzx * vec3(0.35, 0.0, -0.30);
	float a = n3(sk * vec3(0.9, 1.4, 0.9));
	float b = n3(sk * vec3(2.4, 6.5, 2.4) + a * 1.6);
	float e = n3(sk * vec3(7.0, 15.0, 7.0));
	float kat = fract(q.y * 1.7 + a * 1.1);
	// şekli yontulmuş YÜZLER taşır: her yüz yönüne göre bir ton alır, fırça yalnız kenarlarını kemirir
	vec3 yn = normalize(yuz);
	float yon_t = 0.50 + yn.y * 0.17 + yn.x * 0.09 - yn.z * 0.07;
	vec2 y1 = yont(sk * vec3(1.15, 1.0, 1.15) + (b - 0.5) * 0.12);
	vec2 y2 = yont(sk * vec3(2.9, 2.3, 2.9) + (b - 0.5) * 0.15 + 5.0);
	float T = yon_t + ((y1.x - 0.5) * 0.30 + (y2.x - 0.5) * 0.17 + (e - 0.5) * 0.10) * kontrast - katman * 0.13 * hd_sm(0.50, 0.56, kat);
	vec3 golge = mix(c1, c2, 0.50);
	vec3 aydin = mix(c1, c0, 0.52);
	vec3 col = mix(golge, c1, hd_sm(0.40, 0.45, T));
	col = mix(col, aydin, hd_sm(0.60, 0.66, T));
	col *= 0.93 + 0.14 * smoothstep(0.45, 0.60, e * 0.6 + b * 0.4);   // tonun içinde kuru fırça taraması
	// iri kırık çizgisi: incelip kaybolur; hemen altında ince ışıklı dudak
	float ck = y1.y - 0.030 - 0.05 * (a - 0.5);
	col = mix(col, aydin * 1.12, hd_sm(0.085, 0.060, ck) * smoothstep(0.35, 0.60, a) * 0.55 * catlak);
	col = mix(col, c2 * 0.55, hd_sm(0.022, 0.006, ck) * hd_sm(0.34, 0.46, a) * catlak);
	// kenar ışığı yalnız ışık alan yontmada: bütün yüzü krem boyamaz
	float kn = hd_sm(0.55, 0.62, vc.g + (b - 0.5) * 0.45) * hd_sm(0.52, 0.60, T + (y2.x - 0.5) * 0.35);
	col = mix(col, c0, kn * 0.62 * kenar);
	col = mix(col, c2 * 0.62, (1.0 - smoothstep(0.10, 0.34, vc.r + (b - 0.5) * 0.22)) * 0.90);
	ALBEDO = col;
	ROUGHNESS = 1.0;
	if (kizar > 0.0) { EMISSION = vec3(1.0, 0.45, 0.12) * 2.2 * kn * kizar; }

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
void light() {
	// 3 bant; ışık boyayı patlatmaz (eski: ışık alan yüz krem kartona dönüyordu)
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	float b = mix(0.10, 0.34, smoothstep(-0.12 - w, -0.12 + w, nl));
	b = mix(b, 0.60, smoothstep(0.40 - w, 0.40 + w, nl));
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b;
}
"""

const CAMUR_SH := """
shader_type spatial;
render_mode cull_disabled;
uniform vec3 c0 : source_color = vec3(0.682, 0.502, 0.322);
uniform vec3 c1 : source_color = vec3(0.439, 0.298, 0.216);
uniform vec3 c2 : source_color = vec3(0.224, 0.169, 0.157);
uniform float parla = 1.0;             // 1 ıslak çamur (kısa koyu yansıma), 0 kuru kum (yansıma yok)
instance uniform float sonum = 0.0;
instance uniform float evre = 0.0;
instance uniform float akis = 1.0;     // lob akış hızı
instance uniform float dalga = 0.05;   // ağır lob kıpırtısı (m)
instance uniform float sark = 0.0;     // uçların aşağı sarkması (m, R ile artar)
varying vec4 vc;
uniform float olcek = 1.0;
uniform float kontrast = 1.0;
varying vec3 yz;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
	vc = COLOR;
	yz = VERTEX * vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	float t = TIME * akis + vc.b * 6.0 + evre;
	float n = n3(VERTEX * 1.7 + vec3(0.0, -t, t * 0.6)) - 0.5;
	VERTEX += NORMAL * n * dalga * (0.4 + vc.r);
	VERTEX.y -= sark * vc.r * vc.r;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME * akis * 0.5 + evre;
	float d = vc.a + (n3(vec3(UV * 7.0, t)) - 0.5) * 0.12 - sonum * 1.1;
	if (sonum > 0.0) {
		float aw = max(fwidth(d), 1e-4);
		{ hd_k *= (hd_ken((d) - (-aw))); }
		ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
		
	}
	// boyanmış balçık: ağır, uzun kıvrımlar; ıslakken kısa parlak çizgi
	vec3 q = yz * olcek + vec3(vc.b * 5.0, 0.0, 0.0);
	float a = n3(q * vec3(0.8, 1.0, 0.8) + vec3(0.0, t * 0.20, 0.0));
	float b = n3(q * vec3(2.0, 2.6, 1.5) + vec3(a * 3.2, t * 0.35, -a * 2.6));
	float e = n3(vec3(UV.x * 3.0 - t * 0.5, UV.y * 16.0, vc.b * 5.0) + a);
	float T = 0.50 + ((a - 0.5) * 0.35 + (b - 0.5) * 0.50 + (e - 0.5) * 0.40) * kontrast;
	vec3 col = mix(mix(c1, c2, 0.48), c1, hd_sm(0.40, 0.44, T));
	col = mix(col, mix(c1, c0, 0.42), hd_sm(0.60, 0.66, T));
	float pr = 1.0 - abs(b - 0.56) * 2.0;
	col = mix(col, c0 * 1.45, hd_sm(0.955, 0.970, pr + (e - 0.5) * 0.06) * hd_sm(0.45, 0.55, a) * parla * 0.85);
	col = mix(col, c0, hd_sm(0.62, 0.68, vc.g + (b - 0.5) * 0.4) * hd_sm(0.48, 0.56, T) * 0.55);
	ALBEDO = mix(c2 * 0.70, col, smoothstep(0.10, 0.30, vc.r + (b - 0.5) * 0.2));
	ROUGHNESS = 1.0;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	float b = mix(0.12, 0.36, smoothstep(-0.05 - w, -0.05 + w, nl));
	b = mix(b, 0.58, smoothstep(0.45 - w, 0.45 + w, nl));
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b;
	float s = dot(reflect(-LIGHT, NORMAL), VIEW);
	float sw = clamp(fwidth(s), 1e-3, 0.05);
	SPECULAR_LIGHT += LIGHT_COLOR * ATTENUATION * smoothstep(0.93 - sw, 0.93 + sw, s) * 0.22 * parla;
}
"""


## Tekniğin kendi modelleri (Katon v2 ile aynı .bin biçimi)
static func yukle(id: String) -> Dictionary:
	var v := KO.yukle(id)
	if not v.is_empty():
		v["kim"] = id
	return v


static func _renk(aile) -> Array:
	return AILE.get(aile, AILE["T"]) if aile is String else aile


## Bantlı, sahne ışığı alan taş / toprak / yapı / beden malzemesi. aile: T S M Y A D K ya da 3 HEX'lik dizi
static func tas(aile = "T", firca := {}) -> ShaderMaterial:
	var r := _renk(aile)
	var key := "tas|" + str(r) + str(firca)
	if not _mat.has(key):
		if not _mat.has("_tas"):
			var sh := Shader.new()
			sh.code = Game.sh(TAS_SH)
			_mat["_tas"] = sh
		var m := ShaderMaterial.new()
		m.shader = _mat["_tas"]
		for k in 3:
			m.set_shader_parameter("c%d" % k, Color(r[k]))
		for k in firca:
			m.set_shader_parameter(k, firca[k])
		m.set_meta("tas", [aile])
		_mat[key] = m
	return _mat[key]


## Ağır çamur (ıslak = 1, kısa koyu yansıma) ya da kuru kum (0); loblar her karede akar
static func camur(aile = "M", islak := 1.0, firca := {}) -> ShaderMaterial:
	var r := _renk(aile)
	var key := "camur|%s|%.2f|%s" % [str(r), islak, str(firca)]
	if not _mat.has(key):
		if not _mat.has("_camur"):
			var sh := Shader.new()
			sh.code = Game.sh(CAMUR_SH)
			_mat["_camur"] = sh
		var m := ShaderMaterial.new()
		m.shader = _mat["_camur"]
		for k in 3:
			m.set_shader_parameter("c%d" % k, Color(r[k]))
		m.set_shader_parameter("parla", islak)
		for k in firca:
			if k in ["olcek", "kontrast"]:
				m.set_shader_parameter(k, firca[k])
		m.set_meta("camur", [aile, islak])
		_mat[key] = m
	return _mat[key]


## Tekniğin kendi meshinden örnek (gölge düşürür: katı madde). prm = instance uniform (sonum, titre, kizar / akis, dalga, sark)
static func mi(v: Dictionary, ad: String, mat: Material, prm := {}, golge := true) -> MeshInstance3D:
	var fr := FR.al(String(v.get("kim", "")), ad)
	if not fr.is_empty() and mat is ShaderMaterial:
		if mat.has_meta("tas"):
			mat = tas(mat.get_meta("tas")[0], fr)
		elif mat.has_meta("camur"):
			mat = camur(mat.get_meta("camur")[0], mat.get_meta("camur")[1], fr)
	var m := KO.mi(v, ad, mat, prm)
	if golge:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return m


## Kenar yumuşatma yardımcıları (hd_ken / hd_sm): birleştirilen boyada tam bir kez bulunsun
const HD_YARDIM := "float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }\nfloat hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }\n"


static func _hdsiz(kod: String) -> String:
	var c := PackedStringArray()
	for s in kod.split("\n"):
		if not (s.begins_with("float hd_ken(") or s.begins_with("float hd_sm(")):
			c.append(s)
	return "\n".join(c)


## Kendi köşe hareketi olan taş gölgelendiricisine (zemine yatan plaka) aynı boyalı yüzeyi takar
static func tas_boyali(kod: String) -> String:
	var ek := TAS_SH.substr(TAS_SH.find("// boya değerleri"), TAS_SH.find("float h3(") - TAS_SH.find("// boya değerleri"))
	var gur := TAS_SH.substr(TAS_SH.find("float h3("), TAS_SH.find("void vertex()") - TAS_SH.find("float h3("))
	kod = _hdsiz(kod)
	kod = kod.replace("varying vec4 vc;", "varying vec4 vc;\n" + ek + _hdsiz(gur) + HD_YARDIM)
	kod = kod.replace("\tvc = COLOR;", "\tvc = COLOR;\n\tyuz = mat3(MODEL_MATRIX) * NORMAL;\n\tyz = VERTEX * vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));")
	return kod.substr(0, kod.find("void fragment()")) + TAS_SH.substr(TAS_SH.find("void fragment()"))


static func sahne() -> Node:
	return KO.sahne()


static func kamera_uzak(p: Vector3) -> float:
	return KO.kamera_uzak(p)


static func surec(n: Node, sure: float, fn: Callable) -> void:
	KO.surec(n, sure, fn)


static func isik(at: Node3D, enerji: float, menzil: float, renk := Color(1.0, 0.85, 0.6)) -> OmniLight3D:
	return KO.isik(at, enerji, menzil, renk)


## Toz / ince kırıntı zerresi: opak, kesik kenarlı küçük yassı parça (bulanık sis değil); iki ton, ayak altında kalır.
## adet ~24 (rehber), uzakta tekniğin kendisi azaltır. renkler: [açık, koyu] HEX
static func toz(adet: int, yaricap: float, yon: Vector3, ac: float, v0: float, v1: float, renkler := ["C9A57E", "7A5A45"], tek := true, omur := 0.9) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = maxi(1, adet)
	p.lifetime = omur
	p.one_shot = tek
	p.explosiveness = 0.85 if tek else 0.0
	p.local_coords = false
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = yaricap
	pm.direction = yon
	pm.spread = ac
	pm.initial_velocity_min = v0
	pm.initial_velocity_max = v1
	pm.gravity = Vector3(0, -6.0, 0)
	pm.damping_min = 2.0
	pm.damping_max = 5.0
	pm.angle_min = 0.0
	pm.angle_max = 360.0
	pm.angular_velocity_min = -240.0
	pm.angular_velocity_max = 240.0
	pm.lifetime_randomness = 0.5
	var gr := Gradient.new()
	gr.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	gr.offsets = PackedFloat32Array([0.0, 0.5])
	gr.colors = PackedColorArray([Color(renkler[0]), Color(renkler[1])])
	var gt := GradientTexture1D.new()
	gt.gradient = gr
	pm.color_initial_ramp = gt
	var cv := Curve.new()
	cv.add_point(Vector2(0, 1))
	cv.add_point(Vector2(0.75, 0.85))
	cv.add_point(Vector2(1, 0))
	var ct := CurveTexture.new()
	ct.curve = cv
	pm.scale_curve = ct
	pm.scale_min = 0.5
	pm.scale_max = 1.4
	p.process_material = pm
	p.draw_pass_1 = _zerre_mesh()
	return p


## Düzensiz beşgen yassı zerre (kameraya döner), köşe rengini alır
static func _zerre_mesh() -> ArrayMesh:
	if _mat.has("_zerre"):
		return _mat["_zerre"]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var r := [0.06, 0.045, 0.07, 0.04, 0.055]
	var pts := []
	for k in 5:
		var a := TAU * k / 5.0 + 0.3 * sin(k * 2.1)
		pts.append(Vector3(cos(a) * r[k], sin(a) * r[k], 0))
	for k in 5:
		st.add_vertex(Vector3.ZERO)
		st.add_vertex(pts[k])
		st.add_vertex(pts[(k + 1) % 5])
	var am := st.commit()
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	am.surface_set_material(0, m)
	_mat["_zerre"] = am
	return am
