extends RefCounted
## Suiton v2 ortak altyapı (Suiton rehberi 2026-12-22, C:\Users\serpe\Desktop\Chakra-Warriors-Suiton.md): her tekniğin KENDİ Blender modeli
## (data/fx_<id>.bin, plan/blender/suiton/v2/<id>.py); burada yalnız malzeme ve altyapı, hazır efekt (sıçrama / dalga / mermi / sis) YOK.
## Köşe rengi (rehber): R = kökten uca esneme, G = köpük (yalnız kırılan kenar; ≥0.6 köpük), B = faz, A = çözülme sırası.
## Su elle boyanmış görünür (2026-12-26 stylized): koyu derinlik + akış boyunca fırça izi + kopuk köpük çizgisi; her teknik kendi fırça değerini verir.

const KO := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const FR := preload("res://scripts/combat/fx/suiton_v2/firca.gd")
const YI := preload("res://scripts/world/yer_izi.gd")

## Rehber paletleri: [koyu taban, ana, açık tepe / köpük]
const AILE := {
	"W": ["124667", "289BBF", "C3F4FA"],   # su kütlesi
	"D": ["143C60", "258BAA", "ADF4EF"],   # canlı form
	"J": ["126484", "40C5DE", "E1FFFF"],   # basınç ve kesiş
	"B": ["5BAECC", "B9F4FF", "F2C7E0"],   # kabarcık
	"K": ["425F73", "8BAFBF", "D9ECEE"],   # sis ve yağış
	"Y": ["24586A", "5CA69C", "DAF7DA"],   # yoğun sıvı
	"R": ["511F39", "953954", "D88C93"],   # kızıl akış
	"G": ["085F55", "27BC8A", "C6FFDB"],   # kutsal su
}

static var _mat := {}
## su malzemesinin bütün ayarları (kendi köşe hareketini ekleyen teknikler buradan kopyalar)
const UNI := ["c0", "c1", "c2", "kopuk_esik", "sik", "kontrast", "yirt", "delik", "kontur", "derin", "genis"]

const SU_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.071, 0.275, 0.404);
uniform vec3 c1 : source_color = vec3(0.157, 0.608, 0.749);
uniform vec3 c2 : source_color = vec3(0.765, 0.957, 0.98);
uniform float kopuk_esik = 0.6;
// fırça değerleri: her teknik kendi sayısını su(aile, eşik, {…}) ile verir
uniform vec2 sik = vec2(2.0, 7.0);    // fırça izinin boyu (akış yönü) ve eni
uniform float kontrast = 1.7;
uniform float yirt = 0.30;            // uca doğru yırtılma
uniform float delik = 0.0;            // gövdede açıklık: arkası görünür
uniform float kontur = 0.09;          // kesilen kenarda koyu çizgi
uniform float derin = 1.0;            // koyu bölgenin payı
uniform float genis = 0.0;            // büyük yüzey (göl, sel, dalga): gerçek ölçekte köpük ağı + akış çizgisi (0 = kapalı)
varying vec3 yz;                      // yüzeyin yerel yeri, metre
instance uniform float sonum = 0.0;   // 0 tam, 1 dağıldı (A sırasıyla, uçtan; kesik kenar)
instance uniform float akis = 1.5;    // yüzey deseninin kökten uca akışı (UV.x boyunca)
instance uniform float dalga = 0.05;  // yüzey kıpırtısı (m)
instance uniform float salinim = 0.0; // uçlarda yana dalga (m, R ile artar)
instance uniform float kopuk = 1.0;   // köpük miktarı çarpanı (0 = sakin su)
instance uniform float evre = 0.0;
varying vec4 vc;
varying vec3 dn;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
	vc = COLOR;
	yz = VERTEX * vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	float t = TIME + vc.b * 6.0 + evre;
	float n = n3(VERTEX * 2.2 + vec3(t * akis * 0.6, 0.0, -t * akis)) - 0.5;
	VERTEX += NORMAL * n * dalga * (0.3 + vc.r);
	VERTEX.x += sin(t * 6.0 + vc.r * 4.0) * salinim * vc.r * vc.r;
	VERTEX.y += cos(t * 5.1 + vc.r * 3.0 + 1.1) * salinim * vc.r * vc.r;
	dn = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
float ke_ad(float ke_a, float ke_b) { float ke_d = ke_b - ke_a; return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0); }

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + vc.b * 6.0 + evre;
	float iri = n3(vec3(UV.x * sik.x - t * akis * 0.45, UV.y * sik.y, vc.b * 7.0));
	float ince = n3(vec3(UV.x * sik.x * 1.8 - t * akis * 0.80, UV.y * sik.y * 3.2 + iri * 1.5, vc.b * 4.0));
	float lek = iri * 0.64 + ince * 0.36;
	// uçtan çözülme (A) + uca doğru fırça gibi yırtılma (R); yarı saydam katman yok, kesik kenar
	float d = min(vc.a + 0.30, 1.0) + (lek - 0.5) * 0.75 - vc.r * vc.r * yirt - delik - sonum * 1.55;
	{ hd_k *= (hd_ken((d) - (0.0))); }
	vec3 n = normalize(dn) * (FRONT_FACING ? 1.0 : -1.0);
	float T = 0.50 + 0.25 * dot(n, normalize(vec3(0.35, 0.85, 0.40))) + (lek - 0.5) * kontrast - 0.10 * derin;
	float ag = 0.0;
	if (genis > 0.0) {
		// yatan yüzey: bükülmüş gürültünün sırt çizgileri kopuk köpük ağı olur; dik yüzey: aşağı akan ince uzun çizgiler
		float yat = smoothstep(0.55, 0.80, abs(n.y));
		vec3 q = vec3(yz.x, 0.0, yz.z + t * akis * 0.25);
		float w1 = n3(q * 0.55 + vec3(0.0, t * 0.10, 0.0));
		float w2 = n3(q * vec3(1.5, 1.0, 1.1) + vec3(w1 * 2.6, t * 0.16, w1 * -2.2));
		float w3 = n3(q * vec3(3.4, 1.0, 2.4) + vec3(w2 * 1.8, t * 0.2, w1 * 2.0));
		float cz = n3(vec3(yz.x * 3.4, yz.y * 0.22 + t * akis * 0.4, yz.z * 3.4)) * 0.6 + n3(vec3(yz.x * 8.0, yz.y * 0.40 + t * akis * 0.7, yz.z * 8.0)) * 0.4;
		float yt = w2 * 0.55 + w3 * 0.45;
		T = mix(T, 0.46 + (T - 0.46) * 0.55, yat);   // yatan su sakin: az leke, asıl çizimi köpük ağı yapar
		T += (mix(cz, yt, yat) - 0.5) * mix(1.15, 0.62, yat);
		float sirt = 1.0 - abs(w2 - 0.5) * 2.0;
		float w4 = n3(q * vec3(0.9, 1.0, 0.7) + vec3(w1 * -2.0, t * 0.12 + 9.0, w1 * 2.4));
		float sirt2 = 1.0 - abs(w4 - 0.5) * 2.0;
		ag = yat * max(hd_sm(0.88, 0.92, sirt - (1.0 - w3) * 0.10) * hd_sm(0.36, 0.44, w1), hd_sm(0.93, 0.95, sirt2 - (1.0 - w3) * 0.08) * hd_sm(0.62, 0.54, w1));
		// uzun şerit (sel yatağı, ıslak film): yanları cetvel gibi değil, dil dil yırtık
		if (genis > 1.5) {
			float kn = min(UV.y, 1.0 - UV.y);
			float yr = kn - 0.02 - 0.16 * w2 * w1 - 0.03 * w3;
			{ hd_k *= (hd_ken((yr) - (0.0))); }
			ag = max(ag, ke_ad(yr, 0.022));
		}
	}
	vec3 koyu = c0 * 0.62;
	vec3 orta = mix(c0, c1, 0.62);
	vec3 acik = c1 * 1.75 + c2 * 0.10;
	vec3 col = mix(koyu, orta, hd_sm(0.27, 0.32, T));
	col = mix(col, acik, hd_sm(0.60, 0.65, T));
	// köpük: kırılan kenarda akışla uzayan kopuk beyaz çizgiler; düz beyaz levha değil
	float kp = vc.g * kopuk + (lek - 0.5) * 1.15;
	float f = smoothstep(kopuk_esik + 0.08, kopuk_esik + 0.12, kp);
	col = mix(col, c2 * 1.45, max(f, ke_ad(0.35, ag) * ke_ad(0.05, kopuk)));
	ALBEDO = mix(koyu, col, smoothstep(kontur * 0.4, kontur, d));
	if (hd_k < 0.5) { discard; }
}
"""


## Sis / buhar yüzeyi: yumuşak, içinden görünen katman (yere ve kişiye değdiği yerde yumuşar, kameranın dibinde açılır)
const SIS_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, depth_draw_never;
uniform vec3 c0 : source_color; uniform vec3 c1 : source_color; uniform vec3 c2 : source_color;
uniform float opak = 0.6;
uniform float olcek = 0.45;
uniform sampler2D derinlik : hint_depth_texture, filter_nearest, repeat_disable;
instance uniform float sonum = 0.0; instance uniform float akis = 1.5; instance uniform float dalga = 0.05;
instance uniform float salinim = 0.0; instance uniform float kopuk = 1.0; instance uniform float evre = 0.0;
varying vec4 vc; varying vec3 wp;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void vertex() {
	vc = COLOR;
	float t = TIME + vc.b * 6.0 + evre;
	VERTEX += NORMAL * (n3(VERTEX * 1.4 + vec3(t * 0.4, 0.0, -t * 0.3)) - 0.5) * dalga * 2.0;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float t = TIME * 0.35 + vc.b * 6.0 + evre;
	vec3 q = wp * vec3(olcek, olcek * 1.9, olcek);
	float a1 = n3(q + vec3(t * 0.5, -t * 0.12, 0.0));
	float a2 = n3(q * 2.6 + vec3(-t * 0.6, a1 * 1.8, t * 0.3));
	float f = a1 * 0.65 + a2 * 0.35;
	float yuz = smoothstep(0.02, 0.70, abs(dot(normalize(NORMAL), normalize(VIEW))));
	float dz = texture(derinlik, SCREEN_UV).x;
	vec4 up = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, dz, 1.0);
	float temas = clamp((VERTEX.z - up.z / up.w) * 0.9, 0.0, 1.0);
	float yakin = smoothstep(0.6, 3.5, -VERTEX.z);
	float k = smoothstep(0.26, 0.62, f) * yuz * min(1.0, vc.a * 1.5 + 0.35) * (1.0 - vc.r * vc.r * 0.35);
	ALPHA = clamp(k * opak * temas * yakin * (1.0 - smoothstep(0.0, 1.0, sonum + (1.0 - f) * sonum * 0.5)), 0.0, 1.0);
	// boyanmış his: yumuşak ama üç tonu seçilen kıvrımlar
	vec3 c = mix(c0, c1, hd_sm(0.34, 0.46, f));
	ALBEDO = mix(c, c2, hd_sm(0.52, 0.64, f + (normalize(NORMAL).y) * 0.06));
}
"""


static func yukle(id: String) -> Dictionary:
	var v := KO.yukle(id)
	if not v.is_empty():
		v["kim"] = id   # mi() tekniğin kendi fırça ayarını buradan bulur
	return v


static func _renk(aile) -> Array:
	return AILE.get(aile, AILE["W"]) if aile is String else aile


## Su / sıvı malzemesi (ışık alan 3 bant, kesik köpük, sönüm). aile: W D J B K Y R G ya da 3 HEX'lik dizi
static func su(aile = "W", kopuk_esik := 0.6, firca := {}) -> ShaderMaterial:
	var r := _renk(aile)
	var key := "su|%s|%.2f|%s" % [str(r), kopuk_esik, str(firca)]
	if not _mat.has(key):
		if not _mat.has("_sh"):
			var sh := Shader.new()
			sh.code = Game.sh(SU_SH)
			_mat["_sh"] = sh
		var m := ShaderMaterial.new()
		m.shader = _mat["_sh"]
		for k in 3:
			m.set_shader_parameter("c%d" % k, Color(r[k]))
		m.set_shader_parameter("kopuk_esik", kopuk_esik)
		for k in firca:
			m.set_shader_parameter(k, firca[k])
		m.set_meta("su", [aile, kopuk_esik])
		_mat[key] = m
	return _mat[key]


static func sis(aile = "K", opak := 0.6) -> ShaderMaterial:
	var r := _renk(aile)
	var key := "sis|%s|%.2f" % [str(r), opak]
	if not _mat.has(key):
		if not _mat.has("_ssh"):
			var sh := Shader.new()
			sh.code = Game.sh(SIS_SH)
			_mat["_ssh"] = sh
		var m := ShaderMaterial.new()
		m.shader = _mat["_ssh"]
		for k in 3:
			m.set_shader_parameter("c%d" % k, Color(r[k]))
		m.set_shader_parameter("opak", opak)
		_mat[key] = m
	return _mat[key]


## Yakın küçük alanda kırılma (ekran dokusu dalgalanır; ekranı dolduran yüzeylerde kullanma)
static func kirilma_mat() -> ShaderMaterial:
	return KO.isi_mat()


static func mi(v: Dictionary, ad: String, mat: Material, prm := {}) -> MeshInstance3D:
	var fr := FR.al(String(v.get("kim", "")), ad)
	if not fr.is_empty() and mat is ShaderMaterial:
		if mat.has_meta("su"):
			var b: Array = mat.get_meta("su")
			if fr.has("sis"):
				return KO.mi(v, ad, sis(b[0], fr["sis"]), prm)
			mat = su(b[0], b[1], fr)
		elif _boyali(mat.shader):   # kendi köşe hareketi olan tekniğin malzemesi zaten yalnız onundur
			for k in fr:
				(mat as ShaderMaterial).set_shader_parameter(k, fr[k])
	return KO.mi(v, ad, mat, prm)


static func _boyali(sh: Shader) -> bool:
	if sh == null:
		return false
	var key := "b%d" % sh.get_instance_id()
	if not _mat.has(key):
		_mat[key] = sh.code.contains("uniform float derin")
	return _mat[key]


## Kenar yumuşatma yardımcıları (hd_ken / hd_sm): birleştirilen boyada tam bir kez bulunsun
const HD_YARDIM := "float ke_ad(float ke_a, float ke_b) { float ke_d = ke_b - ke_a; return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0); }\nfloat hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }\nfloat hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }\n"


static func _hdsiz(kod: String) -> String:
	var c := PackedStringArray()
	for s in kod.split("\n"):
		if not (s.begins_with("float ke_ad(") or s.begins_with("float hd_ken(") or s.begins_with("float hd_sm(")):
			c.append(s)
	return "\n".join(c)


## Kendi köşe hareketi olan gölgelendiriciye (yola bükülen gövde, sarmal ejder) aynı fırça yüzeyini takar
static func boyali(kod: String, dunya := false) -> String:
	var ek := SU_SH.substr(SU_SH.find("uniform vec2 sik"), SU_SH.find("instance uniform float sonum") - SU_SH.find("uniform vec2 sik"))
	kod = _hdsiz(kod)
	kod = kod.replace("cull_disabled, specular_disabled", "unshaded, cull_disabled, shadows_disabled")
	kod = kod.replace("varying vec4 vc;", ek + "varying vec4 vc;\nvarying vec3 dn;\n" + HD_YARDIM + ("" if kod.contains("float akis") else "\nconst float akis = 2.5;"))
	kod = kod.substr(0, kod.find("void fragment() {"))
	kod = kod.substr(0, kod.rfind("}")) + ("\tdn = NORMAL;\n\tyz = vec3(0.0);\n}\n" if dunya else "\tdn = normalize(mat3(MODEL_MATRIX) * NORMAL);\n\tyz = vec3(0.0);\n}\n")
	return kod + SU_SH.substr(SU_SH.find("void fragment() {"))


static func sahne() -> Node:
	return KO.sahne()


static func kamera_uzak(p: Vector3) -> float:
	return KO.kamera_uzak(p)


static func surec(n: Node, sure: float, fn: Callable) -> void:
	KO.surec(n, sure, fn)


## Damla / sekme zerresi: hızına doğru uzayan parlak su damlası (opak, iki ton), yerçekimiyle düşer
static func damla(adet: int, yaricap: float, yon: Vector3, ac: float, v0: float, v1: float, renkler := ["C3F4FA", "289BBF"], tek := true) -> GPUParticles3D:
	var p := preload("res://scripts/combat/fx/doton_v2/ortak.gd").toz(adet, yaricap, yon, ac, v0, v1, renkler, tek, 0.7)
	var pm := p.process_material as ParticleProcessMaterial
	pm.gravity = Vector3(0, -12.0, 0)
	pm.angle_max = 0.0
	pm.angular_velocity_min = 0.0
	pm.angular_velocity_max = 0.0
	p.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	p.draw_pass_1 = _damla_mesh()
	return p


static func _damla_mesh() -> ArrayMesh:
	if not _mat.has("_damla"):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var k := [Vector3(0, 0.075, 0), Vector3(0.020, 0.040, 0), Vector3(0.017, 0.012, 0), Vector3(0, -0.12, 0), Vector3(-0.017, 0.012, 0), Vector3(-0.020, 0.040, 0)]
		for i in range(1, 5):
			st.add_vertex(k[0])
			st.add_vertex(k[i])
			st.add_vertex(k[i + 1])
		var am := st.commit()
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.vertex_color_use_as_albedo = true
		m.vertex_color_is_srgb = true
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		am.surface_set_material(0, m)
		_mat["_damla"] = am
	return _mat["_damla"]
