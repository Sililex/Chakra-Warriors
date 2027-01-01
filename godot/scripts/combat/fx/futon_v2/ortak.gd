extends RefCounted
## Fūton v2 ortak altyapı (Fūton rehberi 2026-12-22, C:\Users\serpe\Desktop\Chakra-Warriors-Fuuton.md): her tekniğin KENDİ Blender modeli
## (data/fx_<id>.bin, plan/blender/futon/v2/<id>.py); burada yalnız malzeme ve altyapı, hazır efekt (akım / bıçak / hortum / toz) YOK.
## Köşe rengi (rehber): R = ileri hareket (kökten uca), G = kenar yoğunluğu (1 = keskin ön kenar), B = faz, A = çözülme.
## Rüzgârın ortasında arka plan seçilir: dolgu yok, yalnız kesik kenarlı şerit / çizgi + küçük alanda kırılma. Saydam bulanık katman yok.

const FR := preload("res://scripts/combat/fx/futon_v2/firca.gd")
const KO := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const YI := preload("res://scripts/world/yer_izi.gd")

## Rehber paletleri: [koyu alt kenar, ana, açık ön kenar]
const AILE := {
	"H": ["2B6F92", "74C3DC", "F0FCFF"],   # basınç
	"B": ["1C857C", "6FE3C6", "F4FFFB"],   # kesici
	"V": ["286386", "63B7D2", "E8FBFF"],   # girdap
	"R": ["236AA3", "65CCED", "E0FCFF"],   # sarmal (Rasen)
	"S": ["7A4C2C", "C8904E", "F5D392"],   # kum
	"D": ["1E8874", "68DBB2", "F0FFF8"],   # biçimli akım
	"VAKUM": ["4B8589", "B9EDB2", "F1FFF0"],
	"SENNIN": ["8A4A1E", "F6AA55", "FFE9C8"],
	"RIKUDO": ["8F7232", "F8DA87", "FFF8E2"],
}

static var _mat := {}

const AKIM_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform vec3 c0 : source_color = vec3(0.396, 0.537, 0.576);
uniform vec3 c1 : source_color = vec3(0.706, 0.843, 0.859);
uniform vec3 c2 : source_color = vec3(0.91, 0.98, 0.98);
uniform float lif = 6.0;      // şerit eninde boyalı lif sayısı
uniform float boy = 0.8;      // lif sıklığı (küçük = uzun lif)
uniform float dolgu = 0.5;    // gövdenin örtücülüğü (rüzgârın arkası seçilir)
uniform float parlak = 1.4;   // ön kenar ışığı
uniform float yirt = 0.4;     // kuyruğun lif lif dağılması
instance uniform float sonum = 0.0;   // 0 tam, 1 söndü (lif lif incelerek)
instance uniform float yuru = 2.0;    // kökten uca ilerleyiş (R ile kırpılır); 2 = tamamı açık
instance uniform float akis = 4.0;    // liflerin şerit boyunca akış hızı
instance uniform float bosluk = 0.45; // lif aralarındaki açıklık (0 = dolu, 0.8 = seyrek)
instance uniform float salinim = 0.0; // uçlarda dalga (m)
instance uniform float evre = 0.0;
varying vec4 vc;
float h2(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n2(vec2 x) { vec2 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void vertex() {
	vc = COLOR;
	float t = TIME + vc.b * 5.0 + evre;
	VERTEX.x += sin(t * 7.0 + vc.r * 5.0) * salinim * vc.r;
	VERTEX.y += cos(t * 6.1 + vc.r * 4.0) * salinim * vc.r;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float t = TIME + vc.b * 5.0 + evre;
	float s = UV.x * 6.0 * boy - t * akis * 0.6 * boy;
	float v = UV.y;
	float m = 1.0 - abs(v * 2.0 - 1.0);
	// uzun, içe kıvrılan lifler: iri akım + ince kuru fırça
	float k1 = n2(vec2(s * 0.7, v * lif * 0.55 + vc.b * 17.0));
	float k2 = n2(vec2(s * 1.5 + 9.0, v * lif * 1.9 + k1 * 1.6 + vc.b * 31.0));
	float f = k1 * 0.45 + k2 * 0.55;
	// örtü: boşluk arttıkça lif araları açılır; uca doğru incelir, kuyrukta lif lif kopar
	float es = 0.18 + bosluk * 0.55 + sonum * 0.75;
	float uc = m - vc.r * 0.55 + 0.05;
	float ac = hd_sm(0.0, 0.10, uc - (1.0 - k2) * 0.16);
	float on = yuru - vc.r;
	ac *= smoothstep(0.0, 0.03 + yirt * 0.05, on - (1.0 - k2) * yirt * 0.06);
	ac *= 1.0 - smoothstep(0.75, 1.0, sonum) ;
	float lf = smoothstep(es - 0.10, es + 0.10, f);
	// gövde yarı saydam; liflerin sırtı dolgun; ön kenar (G) keskin ve ışıklı
	float sirt = smoothstep(es + 0.16, es + 0.21, f);
	float kn = hd_sm(0.66, 0.74, vc.g * m + 0.25 * m + (k2 - 0.5) * 0.34);
	float a = ac * lf * mix(min(0.85, dolgu * 1.3) * mix(0.55, 1.0, m), 0.95, max(sirt * 0.7, kn));
	a *= hd_sm(0.0, 0.12, vc.a + vc.g * 0.4 - sonum * 1.4 + 0.12);
	if (a < 0.01) { discard; }
	vec3 col = mix(c0, c1, hd_sm(0.30, 0.42, m * 0.55 + f * 0.45));
	col = mix(col, mix(c1, c2, 0.38), sirt * 0.8);
	col = mix(col, c2 * parlak, kn * smoothstep(0.30, 0.45, f + m * 0.25));
	ALBEDO = col;
	ALPHA = a;
}
"""


static func yukle(id: String) -> Dictionary:
	var v := KO.yukle(id)
	if not v.is_empty():
		v["kim"] = id   # mi() tekniğin kendi hava fırçasını buradan bulur
	return v


static func _renk(aile) -> Array:
	return AILE.get(aile, AILE["H"]) if aile is String else aile


## Hava akımı / bıçak şeridi (kendi rengi, gölgesiz, kesik çizgi). aile: H B V R S D VAKUM SENNIN RIKUDO ya da 3 HEX
static func akim(aile = "H") -> ShaderMaterial:
	var r := _renk(aile)
	var key := "akim|" + str(r)
	if not _mat.has(key):
		if not _mat.has("_sh"):
			var sh := Shader.new()
			sh.code = Game.sh(AKIM_SH)
			_mat["_sh"] = sh
		var m := ShaderMaterial.new()
		m.shader = _mat["_sh"]
		for k in 3:
			m.set_shader_parameter("c%d" % k, Color(r[k]))
		m.set_meta("akim", true)
		_mat[key] = m
	return _mat[key]


## Basınç merceği / görünmez kılıç: yalnız kırılma (renk eklemez); QuadMesh ile kameraya döner, instance uniform guc
static func kirilma_mat() -> ShaderMaterial:
	return KO.isi_mat()


## Katı chakra kütlesi (Rasenshuriken çekirdeği gibi kısa süreli basınç): Katon'un bantlı unshaded gölgelendiricisi, 6 tonlu dizi
static func kutle(renk6: Array, parlak := 1.2) -> ShaderMaterial:
	return KO.alev(renk6, parlak)


static func mi(v: Dictionary, ad: String, mat: Material, prm := {}) -> MeshInstance3D:
	return KO.mi(v, ad, kendi(mat, String(v.get("kim", ""))), prm)


## Ortak hava malzemesinin tekniğe özel kopyası (bir kez üretilir)
static func kendi(mat: Material, kim: String) -> Material:
	if mat == null or not mat.has_meta("akim"):
		return mat
	var fr := FR.al(kim)
	if fr.is_empty():
		return mat
	var key := "k|%s|%d" % [kim, mat.get_instance_id()]
	if not _mat.has(key):
		var m: ShaderMaterial = mat.duplicate()
		for k in fr:
			m.set_shader_parameter(k, fr[k])
		m.remove_meta("akim")
		_mat[key] = m
	return _mat[key]


static func sahne() -> Node:
	return KO.sahne()


static func kamera_uzak(p: Vector3) -> float:
	return KO.kamera_uzak(p)


static func surec(n: Node, sure: float, fn: Callable) -> void:
	KO.surec(n, sure, fn)


## Toz / yaprak zerresi (opak, iki ton): ortam rengini ver (kumda kum, ormanda yaprak)
static func zerre(adet: int, yaricap: float, yon: Vector3, ac: float, v0: float, v1: float, renkler := ["B9A88C", "6E6250"], tek := true) -> GPUParticles3D:
	var p := preload("res://scripts/combat/fx/doton_v2/ortak.gd").toz(adet, yaricap, yon, ac, v0, v1, renkler, tek, 1.0)
	(p.process_material as ParticleProcessMaterial).gravity = Vector3(0, -2.5, 0)
	return p


## Yumuşak kum / toz kütlesi: lobların içinden arka plan seçilir, tortu tortu kıvrılır (düz lekeli kabuk değil)
static func toz_kutle(renk3: Array, opak := 0.85) -> ShaderMaterial:
	var key := "toz|%s|%.2f" % [str(renk3), opak]
	if not _mat.has(key):
		if not _mat.has("_tsh"):
			var sh := Shader.new()
			# ton tortudan ve yüzün baktığı yönden gelir: alt / oyuk koyu, üst sırtlar açık
			sh.code = Game.sh((preload("res://scripts/combat/fx/suiton_v2/ortak.gd").SIS_SH as String) \
				.replace("	vec3 c = mix(c0, c1, smoothstep(0.34, 0.46, f));", "	float ty = a2 * 0.60 + (normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz).y * 0.5 + 0.5) * 0.45 - vc.b * 0.05;\n	vec3 c = mix(c0, c1, smoothstep(0.32, 0.52, ty));") \
				.replace("smoothstep(0.52, 0.64, f + (normalize(NORMAL).y) * 0.06)", "smoothstep(0.54, 0.76, ty)"))
			_mat["_tsh"] = sh
		var m := ShaderMaterial.new()
		m.shader = _mat["_tsh"]
		for k in 3:
			m.set_shader_parameter("c%d" % k, Color(renk3[k]))
		m.set_shader_parameter("opak", opak)
		m.set_shader_parameter("olcek", 0.85)
		_mat[key] = m
	return _mat[key]
