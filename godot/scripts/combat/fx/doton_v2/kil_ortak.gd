extends RefCounted
## Bakuton kil kartları (Doton rehberi 076-081, 083, 087; palet K) ortak MALZEMESİ — şekil yok, her teknik kendi Blender modelini yükler.
## kil()      : figür gövdesi = Doton ortak taş malzemesi K ailesi (sahne ışığı alır; kizar = tetikte kabuk dikişleri kızarır)
## patlama()  : kabaran patlama gövdesi: opak, enerji özü parlar (beyaz çekirdek → soluk sarı → turuncu kenar), ısı düştükçe bantlar
##              içe çekilir ve kenardan kesik çözülür (saydam katman yok; yalnız alfa kesme). Loblar her karede kaynar.
## duman()    : patlama sonrası katı gri topak (sahne ışığı alır, kesik kenarla erir)
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")

static var _m := {}

const PATLA_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 c0 : source_color = vec3(1.0, 1.0, 0.957);
uniform vec3 c1 : source_color = vec3(1.0, 0.914, 0.627);
uniform vec3 c2 : source_color = vec3(1.0, 0.69, 0.29);
uniform vec3 c3 : source_color = vec3(0.62, 0.36, 0.2);
uniform float guc = 1.6;
instance uniform float isi = 1.0;     // 1 beyaz-sıcak, 0 soğudu (turuncu-kahve kenar)
instance uniform float sonum = 0.0;   // 0 tam, 1 çözüldü (A sırasıyla, kesik kenar)
instance uniform float evre = 0.0;
instance uniform float dalga = 0.08;  // lob kaynaması (gövde ölçeğine oranlı)
varying vec4 vc;
varying vec3 lp;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
	vc = COLOR;
	lp = VERTEX;
	float t = TIME * 2.4 + evre;
	VERTEX += NORMAL * (n3(VERTEX * 2.1 + vec3(0.0, -t, t * 0.5)) - 0.5) * dalga * (0.4 + vc.r);
}
void fragment() {
	float n = n3(lp * 2.6 + vec3(evre, -TIME * 0.6, 0.0));
	float n2 = n3(lp * vec3(5.0, 9.0, 5.0) + vec3(0.0, -TIME * 1.4, evre));
	float ndv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec3 wn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	// sıcakken: lob araları akkor, sırtlar alev, dış kenar koyu; soğurken üstten ışık alan duman
	float ic = ndv * 0.55 + (1.0 - vc.r) * 0.28 + (n - 0.5) * 0.55 + (n2 - 0.5) * 0.22 + (isi - 0.55) * 0.75;
	vec3 hot = mix(vec3(0.18, 0.025, 0.02), vec3(0.79, 0.145, 0.028), smoothstep(0.02, 0.32, ic));
	hot = mix(hot, vec3(1.0, 0.58, 0.11), smoothstep(0.36, 0.64, ic));
	hot = mix(hot, vec3(1.0, 0.93, 0.62), smoothstep(0.68, 0.98, ic));
	float isik = wn.y * 0.40 + 0.46 + (n - 0.5) * 0.7 + (vc.r - 0.5) * 0.25;
	vec3 smk = mix(vec3(0.075, 0.045, 0.05), vec3(0.30, 0.205, 0.17), smoothstep(0.12, 0.50, isik));
	smk = mix(smk, vec3(0.68, 0.53, 0.42), smoothstep(0.55, 0.95, isik));
	float sicak = smoothstep(0.12, 0.62, isi * 1.1 + (n - 0.5) * 0.7);
	ALBEDO = mix(smk, hot * (1.0 + (guc - 1.0) * isi), sicak);
	float cut = sonum * 1.3;
	ALPHA = smoothstep(0.02, 0.36, ndv) * smoothstep(cut - 0.28, cut + 0.02, vc.a + (n - 0.5) * 0.5) * 0.97;
}
"""


## Kil figür gövdesi (K ailesi; kizar = kabuk dikişleri tetikte kızarır, sonum = kendi kabuğunu dağıtır)
static func kil() -> ShaderMaterial:
	return O.tas("K")


static func patlama() -> ShaderMaterial:
	if not _m.has("patlama"):
		var sh := Shader.new()
		sh.code = Game.sh(PATLA_SH)
		var m := ShaderMaterial.new()
		m.shader = sh
		_m["patlama"] = m
	return _m["patlama"]


## Patlama sonrası katı gri topak (sahne ışığı alır)
static func duman() -> ShaderMaterial:
	return O.tas(["A8A29B", "6E6863", "3A3634"])


## Kara kil külü (C0 bedenden yükselen, Shī Ō)
static func kul() -> ShaderMaterial:
	return O.tas(["5A5550", "34302E", "1C1A1A"])
