extends RefCounted
## Raiton v2 ortak altyapı (Raiton rehberi 2026-12-22, C:\Users\serpe\Desktop\Chakra-Warriors-Raiton.md): her tekniğin KENDİ Blender modeli
## (data/fx_<id>.bin, plan/blender/raiton/v2/<id>.py); burada yalnız malzeme ve altyapı, hazır efekt (şimşek / çarpma / mermi) YOK.
## Köşe rengi (rehber): R = ileri hareket (kökten uca), G = dal yoğunluğu (1 = ana omurga, 0 = ince lif), B = faz, A = çözülme sırası.
## Ana kırıklar birkaç kare korunur, ince lifler sırayla değişir (her karede bütün yol yeniden çizilmez). Kesit: iki yüzlü dar şerit / üçgen prizma.

const FR := preload("res://scripts/combat/fx/raiton_v2/firca.gd")
const KO := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const YI := preload("res://scripts/world/yer_izi.gd")

## Rehber paletleri: [koyu dış, ana, açık çekirdek]
const AILE := {
	"E": ["225BD7", "64CFFF", "E8FCFF"],   # standart
	"A": ["224CB8", "4FAFFF", "CBF9FF"],   # beden
	"J": ["335978", "6AD4FF", "EDFAFF"],   # silah
	"B": ["090B16", "202344", "B9E6FF"],   # kara
	"V": ["482184", "AC61FF", "F5DFFF"],   # mor
	"G": ["263C67", "559CED", "D9F5FF"],   # gök ve alan
	"D": ["1656A4", "40C9EF", "D6FFFF"],   # canlı form
	"DY": ["085C49", "36DA87", "C6FFCE"],  # canlı form, sennin yılanı
	"F": ["303856", "8497BF", "DDEBFF"],   # yanılsama
	"L": ["B87117", "FFD647", "FFF6D0"],   # altın
}

static var _mat := {}

const SIMSEK_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.133, 0.357, 0.843);
uniform vec3 c1 : source_color = vec3(0.392, 0.812, 1.0);
uniform vec3 c2 : source_color = vec3(0.91, 0.988, 1.0);
uniform float parlak = 1.6;           // HDR payı (çekirdek), tam ekran flaş yok
uniform float kirik = 0.10;           // keskin köşeli zikzak (m): kanal solucan gibi değil, kırık kırık
uniform float centik = 0.25;
uniform float bogum = 14.0;           // boy boyunca kırık sayısı
instance uniform float sonum = 0.0;   // 0 tam, 1 söndü: önce ince lifler (G düşük), en son ana omurga
instance uniform float yuru = 2.0;    // 0..1+: kanalın kökten uca ilerleyişi (R ile kırpılır); 2 = tamamı açık
instance uniform float titre = 0.04;  // yana kırık titreşimi (m), uca doğru artar
instance uniform float sik = 18.0;    // ince liflerin değişim sıklığı (kez/sn); ana omurga sik/4
instance uniform float evre = 0.0;
instance uniform float guc = 1.0;     // 0..1: kanal kalınlığı / parlaklık (yüklenme)
varying vec4 vc;
float h1(float n) { uint krm_h = floatBitsToUint(n) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() {
	vc = COLOR;
	// ana kırıklar birkaç kare sabit (adım), ince lifler daha sık değişir
	float hz = mix(sik, sik * 0.25, vc.g);
	float adim = floor((TIME + evre) * hz);
	float k = h1(adim + vc.b * 31.0 + floor(vc.r * 9.0) * 7.0) - 0.5;
	float k2 = h1(adim * 1.7 + vc.b * 17.0 + floor(vc.r * 9.0) * 3.0) - 0.5;
	float u = vc.r * (1.0 - vc.r) * 4.0;
	VERTEX += vec3(k, k2, k * k2) * titre * (0.4 + u) * (1.6 - vc.g);
	// keskin köşeli kırık: iki rastgele nokta arası DÜZ çizgi (yumuşak dalga değil); ana omurga seyrek, lif sık yenilenir
	float yer = vc.r * bogum + vc.b * 5.0;
	float ko = floor(yer);
	float kf = yer - ko;
	float zm = floor((TIME + evre) * mix(sik, sik * 0.35, vc.g) * 0.6) * 3.7 + vc.b * 11.0;
	vec3 z0 = vec3(h1(ko * 1.3 + zm), h1(ko * 2.1 + zm + 5.0), h1(ko * 3.7 + zm + 9.0)) - 0.5;
	vec3 z1 = vec3(h1((ko + 1.0) * 1.3 + zm), h1((ko + 1.0) * 2.1 + zm + 5.0), h1((ko + 1.0) * 3.7 + zm + 9.0)) - 0.5;
	VERTEX += mix(z0, z1, kf) * 2.0 * kirik * min(1.0, u * 2.2) * min(1.0, titre * 25.0);
	VERTEX *= mix(1.0, 0.35 + 0.65 * guc, 1.0 - vc.g * 0.5);
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	// ilerleyiş (yuru) ve sönüm: kesik kenar, kenar yumuşatmalı
	float m0 = 1.0 - abs(UV.y * 2.0 - 1.0);
	float d1 = yuru - vc.r;
	// sönüş: kanal kenarlarından incelir ve boğum boğum kopar (hepsi aynı anda eşikte kalıp taranmış görünmez)
	float kop = hd_sm(0.0, 0.12, sonum);
	float d2 = vc.a + vc.g * 0.6 - sonum * 1.6 - kop * ((1.0 - m0) * 0.45 + h1(floor(vc.r * bogum + vc.b * 5.0) * 2.3 + vc.b * 7.0) * 0.35);
	float d = min(d1, d2);
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	// kesit: UV.y 0..1 şerit genişliği; orta çekirdek açık, kenar koyu kontur (3 keskin bant)
	float m = 1.0 - abs(UV.y * 2.0 - 1.0);
	float w = clamp(fwidth(m) * 0.75, 1e-4, 0.1);
	float cek = smoothstep(0.62 - vc.g * 0.12 - w, 0.62 - vc.g * 0.12 + w, m * (0.6 + 0.4 * guc));
	float ana = smoothstep(0.22 - w, 0.22 + w, m);
	vec3 col = mix(c0, c1, ana);
	col = mix(col, c2 * parlak, cek);
	// morumsu lacivert çentik: bazı boğumlarda beyaz çekirdeği çapraz keser
	float yc = vc.r * bogum + vc.b * 5.0;
	float cc = abs(fract(yc) - 0.5 + (UV.y - 0.5) * 0.45);
	float cw = clamp(fwidth(yc), 1e-4, 0.2);
	float kes = (1.0 - smoothstep(0.07 - cw, 0.07 + cw, cc)) * step(1.0 - centik, h1(floor(yc) * 1.9 + vc.b * 13.0));
	col = mix(col, c0 * vec3(0.42, 0.30, 0.55), kes * ana);
	ALBEDO = col;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""


## Kanalın çevresindeki ışıma: aynı kırık yolu izler, yalnız kendi renginde yumuşak parıltı ekler (örnek değişken sırası kanalla AYNI)
const HALE_SH := """
shader_type spatial;
render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled;
uniform vec3 c0 : source_color; uniform vec3 c1 : source_color;
uniform float hale = 0.09; uniform float hale_guc = 0.5;
uniform float kirik = 0.10;           // keskin köşeli zikzak (m): kanal solucan gibi değil, kırık kırık
uniform float bogum = 14.0;           // boy boyunca kırık sayısı
instance uniform float sonum = 0.0;
instance uniform float yuru = 2.0;
instance uniform float titre = 0.04;
instance uniform float sik = 18.0;
instance uniform float evre = 0.0;
instance uniform float guc = 1.0;
varying vec4 vc;
float h1(float n) { uint krm_h = floatBitsToUint(n) * 1597334677u; krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
void vertex() {
	vc = COLOR;
	// ana kırıklar birkaç kare sabit (adım), ince lifler daha sık değişir
	float hz = mix(sik, sik * 0.25, vc.g);
	float adim = floor((TIME + evre) * hz);
	float k = h1(adim + vc.b * 31.0 + floor(vc.r * 9.0) * 7.0) - 0.5;
	float k2 = h1(adim * 1.7 + vc.b * 17.0 + floor(vc.r * 9.0) * 3.0) - 0.5;
	float u = vc.r * (1.0 - vc.r) * 4.0;
	VERTEX += vec3(k, k2, k * k2) * titre * (0.4 + u) * (1.6 - vc.g);
	// keskin köşeli kırık: iki rastgele nokta arası DÜZ çizgi (yumuşak dalga değil); ana omurga seyrek, lif sık yenilenir
	float yer = vc.r * bogum + vc.b * 5.0;
	float ko = floor(yer);
	float kf = yer - ko;
	float zm = floor((TIME + evre) * mix(sik, sik * 0.35, vc.g) * 0.6) * 3.7 + vc.b * 11.0;
	vec3 z0 = vec3(h1(ko * 1.3 + zm), h1(ko * 2.1 + zm + 5.0), h1(ko * 3.7 + zm + 9.0)) - 0.5;
	vec3 z1 = vec3(h1((ko + 1.0) * 1.3 + zm), h1((ko + 1.0) * 2.1 + zm + 5.0), h1((ko + 1.0) * 3.7 + zm + 9.0)) - 0.5;
	VERTEX += mix(z0, z1, kf) * 2.0 * kirik * min(1.0, u * 2.2) * min(1.0, titre * 25.0);
	VERTEX *= mix(1.0, 0.35 + 0.65 * guc, 1.0 - vc.g * 0.5);
	VERTEX += NORMAL * hale / max(length(MODEL_MATRIX[1].xyz), 0.05);
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

void fragment() {
	float ke_k = 1.0;
	ke_k *= ke_ad(0.0, min(yuru - vc.r, vc.a + vc.g * 0.6 - sonum * 1.6)); if (ke_k <= 0.004) { discard; }
	float k = abs(dot(normalize(NORMAL), normalize(VIEW)));
	ALBEDO = mix(c0, c1, k * 0.6);
	ALPHA = k * k * hale_guc * mix(0.6, 1.0, vc.g) * guc;
	ALPHA *= ke_k;
}
"""


static func yukle(id: String) -> Dictionary:
	var v := KO.yukle(id)
	if not v.is_empty():
		v["kim"] = id   # mi() tekniğin kendi şimşek çizgisini buradan bulur
	return v


static func _renk(aile) -> Array:
	return AILE.get(aile, AILE["E"]) if aile is String else aile


## Elektrik kanalı malzemesi (kendi ışığıyla, gölgesiz). aile: E A J B V G D DY F L ya da 3 HEX'lik dizi [koyu, ana, çekirdek]
static func simsek(aile = "E", parlak := 1.6, fr := {}) -> ShaderMaterial:
	var r := _renk(aile)
	var key := "simsek|%s|%.2f|%s" % [str(r), parlak, str(fr)]
	if not _mat.has(key):
		if not _mat.has("_sh"):
			var sh := Shader.new()
			sh.code = Game.sh(SIMSEK_SH)
			_mat["_sh"] = sh
		var m := ShaderMaterial.new()
		m.shader = _mat["_sh"]
		for k in 3:
			m.set_shader_parameter("c%d" % k, Color(r[k]))
		m.set_shader_parameter("parlak", parlak)
		firca(m, r, fr)
		_mat[key] = m
	return _mat[key]


## Kanala ışıma katını ve tekniğin kendi kırık / ışıma değerlerini takar
static func firca(m: ShaderMaterial, r: Array, fr: Dictionary) -> void:
	if not _mat.has("_hsh"):
		var sh := Shader.new()
		sh.code = Game.sh(HALE_SH)
		_mat["_hsh"] = sh
	var h := ShaderMaterial.new()
	h.shader = _mat["_hsh"]
	h.set_shader_parameter("c0", Color(r[0]))
	h.set_shader_parameter("c1", Color(r[1]))
	for k in fr:
		h.set_shader_parameter(k, fr[k])
		m.set_shader_parameter(k, fr[k])
	m.next_pass = h
	m.set_meta("simsek", r)


## Katı gövdeler (canlı formun koyu ana kütlesi, silah metali): Doton v2'deki ışık alan 3 bantlı malzeme
static func govde(renk3: Array) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/doton_v2/ortak.gd").tas(renk3)


static func mi(v: Dictionary, ad: String, mat: Material, prm := {}) -> MeshInstance3D:
	return KO.mi(v, ad, kendi(mat, String(v.get("kim", ""))), prm)


## Ortak şimşek malzemesinin tekniğe özel kopyası (bir kez üretilir, sonra aynısı kullanılır)
static func kendi(mat: Material, kim: String) -> Material:
	if mat == null or not mat.has_meta("simsek"):
		return mat
	var fr := FR.al(kim)
	if fr.is_empty():
		return mat
	var key := "k|%s|%d" % [kim, mat.get_instance_id()]
	if not _mat.has(key):
		var m: ShaderMaterial = mat.duplicate()
		firca(m, mat.get_meta("simsek"), fr)
		m.remove_meta("simsek")
		_mat[key] = m
	return _mat[key]


static func sahne() -> Node:
	return KO.sahne()


static func kamera_uzak(p: Vector3) -> float:
	return KO.kamera_uzak(p)


static func surec(n: Node, sure: float, fn: Callable) -> void:
	KO.surec(n, sure, fn)


## Gece mavi ışığı (zincirin her koluna değil; aynı anda en çok 4)
static func isik(at: Node3D, enerji: float, menzil: float, renk := Color(0.45, 0.75, 1.0)) -> OmniLight3D:
	return KO.isik(at, enerji, menzil, renk)


## Küçük keskin kıvılcım çizgileri (taşta / metalde temas); renkler [açık, ana]
static func kivilcim(adet: int, yaricap: float, yon: Vector3, ac: float, v0: float, v1: float, renkler := ["E8FCFF", "64CFFF"], tek := true) -> GPUParticles3D:
	var p := KO.kor(adet, yaricap, yon, ac, v0, v1, tek, true)
	var pm: ParticleProcessMaterial = p.process_material
	pm.gravity = Vector3(0, -4.0, 0)
	var gr := Gradient.new()
	gr.offsets = PackedFloat32Array([0.0, 1.0])
	gr.colors = PackedColorArray([Color(renkler[0]), Color(renkler[1])])
	var gt := GradientTexture1D.new()
	gt.gradient = gr
	pm.color_ramp = gt
	p.lifetime = 0.25
	return p
