class_name JitonLib
extends RefCounted
## Mıknatıs doğası (Jiton) malzeme / şekil kütüphanesi: Sandaime Kazekage'nin demir kumu (Satetsu), Rasa'nın altın tozu (Sakin).
## Ortak efekt yardımcısı kullanmaz; her şey bu dosyanın kendi shader'ları ve kendi ürettiği geometrisidir:
##   demir kumu  : neredeyse siyah, taneli kütle; gri-mor metalik parıltı bandı, ince tane benekleri (büyük yüzeyde de ince doku:
##                 tane boyu nesne ölçeğinden bağımsız), koyu kontur (ters kabuk), akış kaydırması, taneli dağılma (melt),
##                 kökten uca büyüme (reach / tail), kameraya çok yakın kısım noktalı inceltilir (ekranı kaplamaz)
##   altın tozu  : sarı-altın taneli kütle, kahve kontur, zamanla yanıp sönen ışıltı taneleri
##   biçimler    : kristal diken (piramit), yassı kıymık / tüy, pürüzlü topak, boru (akış kolu, parmak), sıradağ kaması,
##                 kıvrık dalga levhası, yıldız / leke (düz, dikenli kenar)
##   parçacık    : kendi çizdiğimiz tane / topak / ışıltı dokuları; toplanma (merkeze çekilen kabuk), bulut, saçılma, sürekli akış
##   çizgiler    : manyetik akış çizgisi (kesikli, akan), mühür yazısı bandı, manyetik ark, iz şeridi
##   zemin izi   : demir kumu serpintisi, altın tozu tabakası, dikenli darbe izi
##   mıknatıslama: hedefe iz bırakır; atanın mermileri ona çekilir (oyun kuralı aynen), görseli bu dosyada
## Kompozisyon (şekil, hareket, sahne) her tekniğin kendi dosyasındadır; burası yalnız malzeme + yapı taşı verir.

static var _cache := {}

const IRON := Color(0.102, 0.122, 0.161)
const IRON_MID := Color(0.278, 0.314, 0.365)
const SHEEN := Color(0.569, 0.612, 0.667)
const IRON_LINE := Color(0.060, 0.072, 0.100)
const GOLD := Color(0.537, 0.329, 0.129)
const GOLD_HI := Color(0.835, 0.608, 0.192)
const GOLD_DEEP := Color(0.44, 0.26, 0.10)
const GOLD_LINE := Color(0.36, 0.20, 0.08)
const GLINT := Color(1.0, 0.886, 0.545)
const FIELD := Color(0.62, 0.72, 1.0)
const STEEL := Color(0.46, 0.48, 0.54)

# ================================================================== shader parçaları
const JNOISE := """
float jh(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }

float jn(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = mix(jh(i), jh(i + vec2(1.0, 0.0)), f.x);
	float b = mix(jh(i + vec2(0.0, 1.0)), jh(i + vec2(1.0, 1.0)), f.x);
	return mix(a, b, f.y);
}

float jf(vec2 p) {
	float s = 0.0;
	float a = 0.5;
	for (int i = 0; i < 3; i++) {
		s += a * jn(p);
		p = p * 2.07 + vec2(3.1, 7.7);
		a *= 0.5;
	}
	return s;
}

const mat3 JR = mat3(vec3(0.0, 0.8, 0.6), vec3(-0.8, 0.36, -0.48), vec3(-0.6, -0.48, 0.64));

float jh3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }

float jn3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = mix(mix(jh3(i), jh3(i + vec3(1.0, 0.0, 0.0)), f.x), mix(jh3(i + vec3(0.0, 1.0, 0.0)), jh3(i + vec3(1.0, 1.0, 0.0)), f.x), f.y);
	float b = mix(mix(jh3(i + vec3(0.0, 0.0, 1.0)), jh3(i + vec3(1.0, 0.0, 1.0)), f.x), mix(jh3(i + vec3(0.0, 1.0, 1.0)), jh3(i + vec3(1.0)), f.x), f.y);
	return mix(a, b, f.z);
}

float jf3(vec3 p) {
	float s = 0.0;
	float a = 0.5;
	p = JR * p;
	for (int i = 0; i < 3; i++) {
		s += a * jn3(p);
		p = JR * p * 2.07 + vec3(3.1, 7.7, 1.9);
		a *= 0.5;
	}
	return s;
}

"""

## Taneli kütle (demir kumu / altın tozu / çelik): cel iki ton, büyük leke, ince tane benekleri, kenarda metalik parıltı bandı,
## glitter > 0.5 iken yanıp sönen ışıltı. Tane boyu metre başına sabit (eksen ölçekleri hesaba katılır).
const BODY_SHADER := """
shader_type spatial;
render_mode unshaded, cull_back;

uniform vec3 c_base = vec3(0.07, 0.068, 0.085);
uniform vec3 c_mid = vec3(0.2, 0.19, 0.245);
uniform vec3 c_sheen = vec3(0.56, 0.52, 0.7);
uniform float glitter = 0.0;
uniform float grain = 10.0;
uniform float flow = 0.0;
instance uniform float seed = 0.0;
instance uniform float melt = 0.0;
instance uniform float reach = 2.0;
instance uniform float tail = -1.0;
instance uniform float near_fade = 1.4;
instance uniform float kiris = 0.0;      // tepeden tabana inen sıkışma kırışığı (0..1)
instance uniform float parla = 0.0;      // sertleşirken geçen ışık

JNOISE

varying vec3 lp;

void vertex() {
	vec3 sc = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	lp = VERTEX * sc;
	// UV.y: 1 pürüzsüz ağ, 0 yarı köşeli kristal, -1 keskin yüzlü kütle
	NORMAL = normalize(mix(NORMAL, TANGENT.xyz, UV.y < -0.5 ? 0.10 : 0.55) + vec3(0.0001));
}

float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	vec3 q3 = lp + vec3(seed * 3.7, seed * 1.3 - TIME * flow, seed * 2.1);
	float big = jf3(q3 * 0.7);
	float sinir = (big - 0.45) * 0.22;   // uç düz kesilmez, tane tane ilerler
	{ hd_k *= (hd_ken((reach + sinir) - (UV.x))); hd_k *= (hd_ken((UV.x) - (tail + sinir))); }
	float dist = -VERTEX.z;
	{ hd_k *= ((dist < near_fade) ? clamp((dist - near_fade * 0.3) / (near_fade * 0.7), 0.0, 1.0) : 1.0); }
	float med = jn3(JR * q3 * 2.6 + vec3(5.3, 1.1, 2.0));
	float fq = grain * 6.0;
	float aa = clamp(1.4 - length(fwidth(q3 * fq)) * 1.2, 0.0, 1.0);
	float g = mix(0.5, jn3(q3 * fq), aa);
	float g2 = jn3(JR * q3 * fq * 0.4 + vec3(17.0, 5.0, 3.0));
	if (melt > 0.001) {
		float m = g2 * 0.45 + big * 0.55;
		{ hd_k *= (hd_ken((m) - (melt))); }
	}
	vec3 wn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float d = dot(wn, normalize(vec3(0.4, 0.85, 0.35)));
	// boyalı tortu: üç kart rengi arasında yumuşak geçiş, akış yönünde fırça izi, ince tane
	float firca = jn3(vec3(q3.x * 4.2 + q3.y * 0.9, q3.y * 1.2, q3.z * 4.2 - q3.y * 0.6)) - 0.5;
	float ton = d * 0.42 + 0.42 + (big - 0.5) * 0.55 + firca * 0.26 + (med - 0.5) * 0.18;
	vec3 col = mix(c_base * 0.62, c_base, smoothstep(0.0, 0.30, ton));
	col = mix(col, c_mid, smoothstep(0.30, 0.62, ton));
	col = mix(col, c_sheen, smoothstep(0.70, 1.02, ton) * (0.55 + 0.45 * glitter));
	col *= mix(1.0, 0.58, smoothstep(-0.12, -0.75, wn.y));   // alt kenarda koyu pah
	col *= 1.0 + (g - 0.5) * 0.24 * aa;
	float fr = 1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	col = mix(col, c_sheen, smoothstep(0.55, 1.0, fr) * smoothstep(-0.2, 0.6, d) * 0.55);
	if (glitter > 0.5) {
		float tw = jh3(floor(q3 * fq * 0.5) + vec3(floor(TIME * 7.0), 1.0, 2.0));
		col = mix(col, vec3(1.0, 0.96, 0.78), hd_sm(0.86, 0.92, g) * ke_ad(0.72, tw) * aa * smoothstep(0.35, 0.7, ton));
	}
	if (kiris > 0.0) {
		float yol = smoothstep(1.0 - kiris - 0.10, 1.0 - kiris + 0.04, UV.x);
		float dalga = sin(UV.x * 42.0 + (big - 0.5) * 9.0 + (med - 0.5) * 3.0);
		col = mix(col, c_base * 0.62, smoothstep(0.25, 0.95, dalga) * yol * 0.75);
		col = mix(col, c_sheen, smoothstep(0.55, 1.0, -dalga) * yol * 0.40);
	}
	col = mix(col, c_sheen * 1.12, clamp(parla, 0.0, 1.0) * (0.35 + 0.65 * smoothstep(0.3, 0.8, fr + med * 0.4)));
	if (melt > 0.001) {
		col = mix(col, c_sheen, (1.0 - smoothstep(melt, melt + 0.10, g2 * 0.45 + big * 0.55)) * 0.7);
	}
	ALBEDO = pow(clamp(col, 0.0, 1.0), vec3(2.2));
	if (hd_k < 0.5) { discard; }
}
"""

## Koyu kontur: ters kabuk, TANGENT'a gömülü ortalama normal boyunca şişer; gövdeyle aynı büyüme / dağılma / yakın kesme
const LINE_SHADER := """
shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;

uniform float ow = 0.03;
uniform vec3 ocol = vec3(0.015, 0.012, 0.03);
uniform float grain = 10.0;
uniform float flow = 0.0;
instance uniform float seed = 0.0;
instance uniform float melt = 0.0;
instance uniform float reach = 2.0;
instance uniform float tail = -1.0;
instance uniform float near_fade = 1.4;

JNOISE

varying vec3 lp;

void vertex() {
	vec3 sc = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
	lp = VERTEX * sc;
	VERTEX += TANGENT * (ow * 0.38 / max(sc.x, 0.0001));   // ince, koyu tonlu kenar; siyah çizgi değil
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	vec3 q3 = lp + vec3(seed * 3.7, seed * 1.3 - TIME * flow, seed * 2.1);
	float big = jf3(q3 * 0.7);
	float sinir = (big - 0.45) * 0.22;
	{ hd_k *= (hd_ken((reach + sinir) - (UV.x))); hd_k *= (hd_ken((UV.x) - (tail + sinir))); }
	float dist = -VERTEX.z;
	{ hd_k *= ((dist < near_fade) ? clamp((dist - near_fade * 0.3) / (near_fade * 0.7), 0.0, 1.0) : 1.0); }
	{ hd_k *= ((melt > 0.001) ? hd_ken((jn3(JR * q3 * grain * 2.4 + vec3(17.0, 5.0, 3.0)) * 0.45 + big * 0.55) - (melt + 0.03)) : 1.0); }
	ALBEDO = pow(ocol, vec3(2.2));
	if (hd_k < 0.5) { discard; }
}
"""

## Şerit: rmode 0 kesikli akan manyetik akış çizgisi, 1 mühür yazısı bandı (nokta + kanca), 2 manyetik ark (parlak çekirdek),
## 3 iz şeridi (başta dolu, uca incelir)
const RIBBON_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

instance uniform vec3 rcol = vec3(0.62, 0.72, 1.0);
instance uniform float seed = 0.0;
instance uniform float rmode = 0.0;
instance uniform float fade = 0.0;
instance uniform float speed = 1.0;
instance uniform float reps = 6.0;

float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

void fragment() {
	float dist = -VERTEX.z;
	float nearf = smoothstep(1.0, 3.5, dist);
	float u = UV.x;
	float v = UV.y * 2.0 - 1.0;
	float a = 0.0;
	vec3 col = rcol;
	if (rmode < 0.5) {
		float dash = step(0.42, fract(u * reps - TIME * speed));
		float body = 1.0 - smoothstep(0.5, 1.0, abs(v));
		a = body * dash * 0.85;
		col = mix(rcol, vec3(1.0), (1.0 - smoothstep(0.0, 0.45, abs(v))) * 0.5);
	} else if (rmode < 1.5) {
		vec2 q = vec2(fract(u * reps - TIME * speed) - 0.5, v * 0.5);
		float rr = length(q);
		float dotm = 1.0 - ke_ad(0.1, rr);
		float ang = atan(q.y, q.x);
		float hook = (1.0 - ke_ad(0.04, abs(rr - 0.25))) * ke_ad(0.1, sin(ang + 0.9));
		float tl = (1.0 - ke_ad(0.035, abs(q.y + 0.2 + q.x * 0.5))) * ke_ad(q.x, -0.08) * ke_ad(-0.46, q.x);
		a = max(dotm, max(hook, tl));
	} else if (rmode < 2.5) {
		float core = 1.0 - smoothstep(0.0, 0.3, abs(v));
		float glow = 1.0 - smoothstep(0.25, 1.0, abs(v));
		a = max(core, glow * 0.5);
		col = mix(rcol, vec3(1.0), core);
	} else {
		float body = 1.0 - smoothstep(0.4, 1.0, abs(v));
		a = body * (1.0 - u) * 0.8;
		col = mix(rcol, vec3(1.0), (1.0 - smoothstep(0.0, 0.5, abs(v))) * 0.4 * (1.0 - u));
	}
	a *= (1.0 - fade) * nearf;
	if (a < 0.03) {
		discard;
	}
	ALBEDO = pow(clamp(col, 0.0, 1.0), vec3(2.2));
	ALPHA = clamp(a, 0.0, 1.0);
}
"""

## Zemin izi: gmode 0 demir kumu serpintisi, 1 altın tozu tabakası (ışıltılı), 2 dikenli darbe izi. fade: taneli silinme
const PATCH_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

instance uniform float gmode = 0.0;
instance uniform float fade = 0.0;
instance uniform float grow = 1.0;
instance uniform float seed = 0.0;

JNOISE

float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float ke_k = 1.0;
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p) / max(grow, 0.001);
	float ang = atan(p.y, p.x);
	vec2 gq = floor(UV * 110.0);
	float g = jn(UV * 140.0 + vec2(seed * 7.0));
	ke_k *= ke_ad(fade, jn(UV * 60.0 + vec2(seed * 2.0, 3.0))); if (ke_k <= 0.004) { discard; }
	vec3 col = vec3(0.05);
	float al = 1.0;
	float dal = jf(p * 3.0 + vec2(seed));
	float dal2 = jn(vec2(ang * 5.0 + seed, r * 7.0));
	if (gmode < 1.5) {
		float edge = 0.62 + 0.22 * jn(vec2(ang * 2.5 + seed, seed)) + 0.14 * dal2;
		float serpme = ke_ad(0.80, g) * (1.0 - smoothstep(edge, edge + 0.32, r));
		al = max(1.0 - smoothstep(edge - 0.22, edge, r + (g - 0.5) * 0.10), serpme);
		float t = dal * 0.9 + dal2 * 0.25 + (g - 0.5) * 0.18;
		if (gmode < 0.5) {
			col = mix(vec3(0.075, 0.090, 0.120), vec3(0.278, 0.314, 0.365), smoothstep(0.30, 0.80, t));
			col = mix(col, vec3(0.569, 0.612, 0.667), hd_sm(0.88, 0.94, g) * 0.6);
		} else {
			col = mix(vec3(0.537, 0.329, 0.129), vec3(0.835, 0.608, 0.192), smoothstep(0.25, 0.62, t));
			col = mix(col, vec3(1.0, 0.886, 0.545), smoothstep(0.66, 0.92, t) * 0.8);
			col = mix(col, vec3(1.0, 0.97, 0.80), hd_sm(0.86, 0.90, g) * step(0.7, jh(gq + vec2(floor(TIME * 6.0), seed))));
		}
	} else {
		float k = ang / 6.2831853 * 11.0;
		float id = floor(k);
		float sl = 0.45 + 0.5 * jh(vec2(id, seed));
		float w = (1.0 - r / sl) * 0.5;
		float inside = (1.0 - smoothstep(w * 0.6, w, abs(fract(k) - 0.5))) * ke_ad(r, sl);
		float core = 1.0 - smoothstep(0.22, 0.38, r + (dal - 0.5) * 0.2);
		al = max(max(inside, core), ke_ad(0.82, g) * (1.0 - smoothstep(0.6, 0.95, r)));
		col = mix(vec3(0.075, 0.090, 0.120), vec3(0.278, 0.314, 0.365), smoothstep(0.35, 0.8, dal + (g - 0.5) * 0.3));
	}
	if (al < 0.02) {
		discard;
	}
	ALBEDO = pow(clamp(col, 0.0, 1.0), vec3(2.2));
	ALPHA = 0.92 * al;
	ALPHA *= ke_k;
}
"""

## Mıknatıs Rasengan küresi: dönen mavi çakra çizgileri, koyu mavi kenar, yüzeyde kara mühür işaretleri (nokta + kanca)
const RASEN_SHADER := """
shader_type spatial;
render_mode unshaded, cull_back;

instance uniform float seed = 0.0;
instance uniform float marks = 1.0;

JNOISE

varying vec3 on;

void vertex() {
	on = normalize(VERTEX);
}

float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float dist = -VERTEX.z;
	{ hd_k *= ((dist < 1.2) ? clamp((dist - 0.4) / 0.8, 0.0, 1.0) : 1.0); }
	vec3 n = normalize(on);
	float lat = asin(clamp(n.y, -1.0, 1.0));
	float lon = atan(n.z, n.x);
	float sw = jf(vec2(lon * 3.0 + lat * 4.0 + TIME * 9.0, lat * 10.0 - TIME * 4.0));
	float fr = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	vec3 col = mix(vec3(0.38, 0.62, 1.0), vec3(0.86, 0.95, 1.0), smoothstep(0.35, 0.8, sw));
	col = mix(col, vec3(1.0), smoothstep(0.8, 1.0, fr) * 0.55);
	col = mix(vec3(0.2, 0.36, 0.85), col, smoothstep(0.0, 0.35, fr));
	vec2 cell = vec2((lon + TIME * 1.3) / 6.2831853 * 9.0, (lat / 3.14159265 + 0.5) * 5.0);
	vec2 id = floor(cell);
	vec2 q = fract(cell) - 0.5;
	q.x += (jh(id + vec2(seed)) - 0.5) * 0.2;
	float rr = length(q);
	float dotm = 1.0 - ke_ad(0.1, rr);
	float ang = atan(q.y, q.x) + jh(id + vec2(3.0, seed)) * 6.28;
	float hook = (1.0 - ke_ad(0.045, abs(rr - 0.27))) * ke_ad(0.0, sin(ang));
	float m = max(dotm, hook) * marks;
	col = mix(col, vec3(0.04, 0.05, 0.13), m);
	ALBEDO = pow(clamp(col, 0.0, 1.0), vec3(2.2));
	if (hd_k < 0.5) { discard; }
}
"""

## Rasengan çevresinde ışınsal çizgiler (kameraya bakan kart)
const HALO_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_add;

instance uniform vec3 hcol = vec3(0.5, 0.75, 1.0);
instance uniform float seed = 0.0;
instance uniform float fade = 0.0;

JNOISE

void vertex() {
	float s = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]);
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
}

float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float ang = atan(p.y, p.x);
	float k = (ang / 6.2831853 + 0.5) * 48.0;
	float id = floor(k);
	float lw = 1.0 - hd_ken((abs(fract(k) - 0.5)) - (0.3));
	float ln = 0.62 + 0.36 * jh(vec2(id, floor(TIME * 14.0)));
	float a = lw * ke_ad(0.48, r) * (1.0 - smoothstep(ln - 0.1, ln, r));
	float nearf = smoothstep(1.0, 3.0, -VERTEX.z);
	a *= (1.0 - fade) * nearf * 0.85;
	if (a < 0.02) {
		discard;
	}
	ALBEDO = pow(hcol, vec3(2.2));
	ALPHA = a;
}
"""


# ================================================================== malzemeler
static func _shader(key: String, code: String) -> Shader:
	var k = "sh_" + key
	if _cache.has(k):
		return _cache[k]
	var sh = Shader.new()
	sh.code = Game.sh(code.replace("JNOISE", JNOISE))
	_cache[k] = sh
	return sh


static func line_mat(ow: float, col: Color, grain := 10.0, flow := 0.0) -> ShaderMaterial:
	var key = "ln_%.3f_%s_%.1f_%.2f" % [ow, col.to_html(false), grain, flow]
	if _cache.has(key):
		return _cache[key]
	var m = ShaderMaterial.new()
	m.shader = _shader("line", LINE_SHADER)
	m.set_shader_parameter("ow", ow)
	m.set_shader_parameter("ocol", v3(col))
	m.set_shader_parameter("grain", grain)
	m.set_shader_parameter("flow", flow)
	_cache[key] = m
	return m


static func _body(key: String, base: Color, mid: Color, sheen: Color, glit: float, grain: float, flow: float, ow: float, ocol: Color) -> ShaderMaterial:
	var k = "%s_%.3f_%.2f" % [key, ow, flow]
	if _cache.has(k):
		return _cache[k]
	var m = ShaderMaterial.new()
	m.shader = _shader("body", BODY_SHADER)
	m.set_shader_parameter("c_base", v3(base))
	m.set_shader_parameter("c_mid", v3(mid))
	m.set_shader_parameter("c_sheen", v3(sheen))
	m.set_shader_parameter("glitter", glit)
	m.set_shader_parameter("grain", grain)
	m.set_shader_parameter("flow", flow)
	if ow > 0.0:
		m.next_pass = line_mat(ow, ocol, grain, flow)
	_cache[k] = m
	return m


## Demir kumu (flow > 0: yüzey taneleri akar)
static func iron_mat(ow := 0.035, flow := 0.0) -> ShaderMaterial:
	return _body("iron", IRON, IRON_MID, SHEEN, 0.0, 10.0, flow, ow, IRON_LINE)


## Altın tozu (yanıp sönen ışıltı)
static func gold_mat(ow := 0.035, flow := 0.0) -> ShaderMaterial:
	return _body("gold", GOLD, GOLD_HI, GLINT, 1.0, 9.0, flow, ow, GOLD_LINE)


## Mıknatısla taşınan çelik (yassı plaka)
static func steel_mat(ow := 0.02) -> ShaderMaterial:
	return _body("steel", STEEL, Color(0.66, 0.68, 0.74), Color(0.95, 0.97, 1.0), 0.0, 3.0, 0.0, ow, Color(0.1, 0.1, 0.13))


static func ribbon_mat() -> ShaderMaterial:
	if not _cache.has("ribbon"):
		var m = ShaderMaterial.new()
		m.shader = _shader("ribbon", RIBBON_SHADER)
		_cache["ribbon"] = m
	return _cache["ribbon"]


static func patch_mat() -> ShaderMaterial:
	if not _cache.has("patch"):
		var m = ShaderMaterial.new()
		m.shader = _shader("patch", PATCH_SHADER)
		_cache["patch"] = m
	return _cache["patch"]


static func rasen_mat() -> ShaderMaterial:
	if not _cache.has("rasen"):
		var m = ShaderMaterial.new()
		m.shader = _shader("rasen", RASEN_SHADER)
		m.next_pass = line_mat(0.02, Color(0.08, 0.14, 0.4))
		_cache["rasen"] = m
	return _cache["rasen"]


static func halo_mat() -> ShaderMaterial:
	if not _cache.has("halo"):
		var m = ShaderMaterial.new()
		m.shader = _shader("halo", HALO_SHADER)
		_cache["halo"] = m
	return _cache["halo"]


# ================================================================== temel yardımcılar
static func v3(c: Color) -> Vector3:
	return Vector3(c.r, c.g, c.b)


static func put(host: Node, n: Node3D, pos: Vector3) -> Node3D:
	host.get_tree().current_scene.add_child(n)
	n.global_position = pos
	preload("res://scripts/combat/fx/lib/ground_drape.gd").auto(n)   # yere serili düz efekt engebeli araziye oturur
	return n


static func kill(host: Node, sec: float, n: Node) -> void:
	var w = weakref(n)
	host.get_tree().create_timer(sec).timeout.connect(func():
		var x = w.get_ref()
		if x != null and is_instance_valid(x):
			x.queue_free())


static func gi(mesh: Mesh, mat: Material) -> MeshInstance3D:
	var mi = MeshInstance3D.new()
	mi.mesh = mesh
	if mat:
		mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.set_instance_shader_parameter("seed", randf() * 20.0)
	return mi


## Örnek shader parametresini tween'leyen ayarlayıcı
static func pf(mi: GeometryInstance3D, k: String) -> Callable:
	return func(v: float) -> void:
		if is_instance_valid(mi):
			mi.set_instance_shader_parameter(k, v)


static func floor_at(p: Vector3) -> Vector3:
	return Game.jutsu_floor_at(p)


static func side_of(d: Vector3) -> Vector3:
	var s = d.cross(Vector3.UP)
	if s.length() < 0.01:
		return Vector3.RIGHT
	return s.normalized()


## Düğümün +Y eksenini dirv yönüne çevirir (diken / kıymık / boru +Y boyunca üretilir)
static func aim_y(n: Node3D, dirv: Vector3) -> void:
	if not is_instance_valid(n) or dirv.length() < 0.0001:
		return
	var y = dirv.normalized()
	var ref = Vector3.FORWARD if absf(y.dot(Vector3.FORWARD)) < 0.95 else Vector3.RIGHT
	var x = ref.cross(y).normalized()
	var z = x.cross(y).normalized()
	var sc = n.scale
	n.global_basis = Basis(x, y, z).scaled(sc)


static func cam_pos(host: Node) -> Vector3:
	var cam = host.get_viewport().get_camera_3d() if host.is_inside_tree() else null
	return cam.global_position if cam else Vector3(0, 1000, 0)


## Kameraya yakın inceltme mesafesi (büyük gövdeler: 8 m) — düğüm ağacındaki tüm gövdelere
static func near_fade(root: Node, dist: float) -> void:
	var list = root.find_children("*", "MeshInstance3D", true, false)
	if root is MeshInstance3D:
		list.append(root)
	for n in list:
		n.set_instance_shader_parameter("near_fade", minf(dist, 2.2))   # yalnız kameranın dibinde incelir


## Büyüme açılışı: reach 0 → 1 (UV.x boyunca kökten uca)
static func grow_in(mi: GeometryInstance3D, t: float, delay := 0.0) -> void:
	mi.set_instance_shader_parameter("reach", -0.2)
	var tw = mi.create_tween()
	if delay > 0.0:
		tw.tween_interval(delay)
	tw.tween_method(pf(mi, "reach"), -0.1, 1.16, t).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


## Taneli dağılıp silinme: delay sonra melt 0 → 1, sonra düğüm silinir
static func crumble(mi: GeometryInstance3D, delay: float, t: float, node: Node = null) -> void:
	var tw = mi.create_tween()
	tw.tween_interval(delay)
	tw.tween_method(pf(mi, "melt"), 0.0, 1.0, t).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	var target = node if node != null else mi
	tw.tween_callback(func():
		if is_instance_valid(target):
			target.queue_free())


# ================================================================== geometri
## Yüzlü ağ kurucu: üçgen başına "dışa" yön verilir, sargı ona göre düzeltilir. Düz (yüz) normal; TANGENT'a aynı
## konumdaki yüzlerin ortalama normali gömülür (kontur şişirmesi). UV.x: büyüme ekseni (reach / tail).
class G:
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var idx := PackedInt32Array()
	var want := PackedVector3Array()
	var sert := 0.0   # UV.y: -1 keskin yüzlü kütle

	func pt(p: Vector3, u := 0.0) -> int:
		v.append(p)
		uv.append(Vector2(u, sert))
		return v.size() - 1

	func tri(a: int, b: int, c: int, w: Vector3) -> void:
		idx.append(a)
		idx.append(b)
		idx.append(c)
		want.append(w)

	func quad(a: int, b: int, c: int, d: int, w: Vector3) -> void:
		tri(a, b, c, w)
		tri(a, c, d, w)

	func mesh() -> ArrayMesh:
		var acc := {}
		var order := PackedInt32Array()
		var fns := PackedVector3Array()
		for t in range(0, idx.size(), 3):
			var ia = idx[t]
			var ib = idx[t + 1]
			var ic = idx[t + 2]
			var nrm = (v[ib] - v[ia]).cross(v[ic] - v[ia])
			if nrm.dot(want[t / 3]) < 0.0:
				var tmp = ib
				ib = ic
				ic = tmp
				nrm = -nrm
			order.append(ia)
			order.append(ib)
			order.append(ic)
			var nn = nrm.normalized() if nrm.length() > 0.0000001 else Vector3.UP
			fns.append(nn)
			for id in [ia, ib, ic]:
				var key = v[id].snapped(Vector3.ONE * 0.001)
				acc[key] = acc.get(key, Vector3.ZERO) + nn
		var pv = PackedVector3Array()
		var pn = PackedVector3Array()
		var ptg = PackedFloat32Array()
		var puv = PackedVector2Array()
		for t in range(0, order.size(), 3):
			var fn: Vector3 = fns[t / 3]
			for k in [0, 2, 1]:   # Godot ön yüzü saat yönünde
				var id = order[t + k]
				pv.append(v[id])
				pn.append(fn)
				var sm: Vector3 = acc.get(v[id].snapped(Vector3.ONE * 0.001), fn)
				sm = sm.normalized() if sm.length() > 0.0001 else fn
				ptg.append_array([sm.x, sm.y, sm.z, 1.0])
				puv.append(uv[id])
		var arr = []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = pv
		arr[Mesh.ARRAY_NORMAL] = pn
		arr[Mesh.ARRAY_TANGENT] = ptg
		arr[Mesh.ARRAY_TEX_UV] = puv
		var m = ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		return m


static func _rng(sd: int) -> RandomNumberGenerator:
	var r = RandomNumberGenerator.new()
	r.seed = sd
	return r


## Kristal diken (+Y boyunca): pürüzlü taban, yüzlü bel, eğik uç. UV.x = yükseklik oranı
static func spike_mesh(h: float, r: float, sides := 5, jit := 0.2, sd := 0, mid := 0.45) -> ArrayMesh:
	var key = "sp_%.2f_%.2f_%d_%.2f_%d_%.2f" % [h, r, sides, jit, sd, mid]
	if _cache.has(key):
		return _cache[key]
	var rng = _rng(sd + 11)
	var g = G.new()
	var base = []
	var mr = []
	for i in sides:
		var a = TAU * (i + rng.randf_range(-0.22, 0.22)) / sides
		var rr = r * rng.randf_range(1.0 - jit, 1.0 + jit)
		base.append(g.pt(Vector3(cos(a) * rr, -0.04 * h, sin(a) * rr), 0.0))
		var a2 = a + rng.randf_range(-0.18, 0.18)
		var r2 = rr * rng.randf_range(0.42, 0.6)
		mr.append(g.pt(Vector3(cos(a2) * r2, h * (mid + rng.randf_range(-0.06, 0.06)), sin(a2) * r2), mid))
	var tip = g.pt(Vector3(rng.randf_range(-0.06, 0.06) * r, h, rng.randf_range(-0.06, 0.06) * r), 1.0)
	var bc = g.pt(Vector3(0, -0.05 * h, 0), 0.0)
	for i in sides:
		var j = (i + 1) % sides
		var cen = (g.v[base[i]] + g.v[base[j]] + g.v[mr[i]] + g.v[mr[j]]) * 0.25
		g.quad(base[i], base[j], mr[j], mr[i], Vector3(cen.x, 0.0, cen.z))
		var c2 = (g.v[mr[i]] + g.v[mr[j]]) * 0.5
		g.tri(mr[i], mr[j], tip, Vector3(c2.x, r * 0.3 / maxf(h, 0.01), c2.z))
		g.tri(bc, base[j], base[i], Vector3.DOWN)
	var m = g.mesh()
	_cache[key] = m
	return m


## Yassı kıymık / tüy (+Y boyunca, genişlik X, kalınlık Z): taban dar, 0.3'te en geniş, uca sivrilir; jag kenar tırtığı
static func blade_mesh(L: float, w: float, th: float, sd := 0, jag := 0.15) -> ArrayMesh:
	var key = "bl_%.2f_%.2f_%.2f_%d_%.2f" % [L, w, th, sd, jag]
	if _cache.has(key):
		return _cache[key]
	var rng = _rng(sd + 23)
	var g = G.new()
	var st = [0.0, 0.18, 0.32, 0.5, 0.68, 0.84]
	var wf = [0.35, 0.85, 1.0, 0.82, 0.55, 0.28]
	var rings = []
	for i in st.size():
		var y = st[i] * L
		var ww = w * 0.5 * wf[i] * rng.randf_range(1.0 - jag, 1.0 + jag * 0.5)
		var ww2 = w * 0.5 * wf[i] * rng.randf_range(1.0 - jag, 1.0 + jag * 0.5)
		var t2 = th * 0.5 * wf[i]
		var cx = rng.randf_range(-0.05, 0.05) * w
		rings.append([g.pt(Vector3(cx + ww, y + rng.randf_range(-0.03, 0.03) * L, 0), st[i]), g.pt(Vector3(cx, y, t2), st[i]),
			g.pt(Vector3(cx - ww2, y + rng.randf_range(-0.03, 0.03) * L, 0), st[i]), g.pt(Vector3(cx, y, -t2), st[i])])
	var tip = g.pt(Vector3(rng.randf_range(-0.04, 0.04) * w, L, 0), 1.0)
	var bc = g.pt(Vector3(0, -0.02 * L, 0), 0.0)
	for i in st.size() - 1:
		var A = rings[i]
		var B = rings[i + 1]
		for k in 4:
			var k2 = (k + 1) % 4
			var cen = (g.v[A[k]] + g.v[A[k2]] + g.v[B[k]] + g.v[B[k2]]) * 0.25
			var axis = Vector3(0, cen.y, 0)
			g.quad(A[k], A[k2], B[k2], B[k], cen - axis + Vector3(0, 0.001, 0))
	var Lr = rings[st.size() - 1]
	for k in 4:
		var k2 = (k + 1) % 4
		var cen = (g.v[Lr[k]] + g.v[Lr[k2]]) * 0.5
		g.tri(Lr[k], Lr[k2], tip, Vector3(cen.x, 0.2, cen.z))
	var F = rings[0]
	for k in 4:
		g.tri(bc, F[(k + 1) % 4], F[k], Vector3.DOWN)
	var m = g.mesh()
	_cache[key] = m
	return m


## Pürüzlü topak (enlem-boylam küre, ışınsal gürültü). UV.x = 0.5 (büyüme yok)
static func lump_mesh(r: float, sd := 0, rough := 0.22, nu := 10, nv := 7) -> ArrayMesh:
	var key = "lm_%.2f_%d_%.2f_%d_%d" % [r, sd, rough, nu, nv]
	if _cache.has(key):
		return _cache[key]
	var N = clampi(nu * 2, 16, 32)
	var M = clampi(nv * 2, 12, 22)
	var rings = []
	var us = []
	for j in range(1, M):
		var th = PI * float(j) / M
		var row = PackedVector3Array()
		for i in N:
			var ph = TAU * i / N
			var dv = Vector3(sin(th) * cos(ph), cos(th), sin(th) * sin(ph))
			row.append(dv * r * (1.0 - rough * 0.45 + rough * 0.75 * _puruz(dv, sd)))
		rings.append(row)
		us.append(0.5)
	var up = Vector3.UP * r * (1.0 - rough * 0.45 + rough * 0.75 * _puruz(Vector3.UP, sd))
	var dn = Vector3.DOWN * r * (1.0 - rough * 0.45 + rough * 0.75 * _puruz(Vector3.DOWN, sd))
	var m = kapali_mesh(rings, us, up, dn)
	_cache[key] = m
	return m


## Yumuşak yön gürültüsü (-1..1): komşu noktalar birlikte oynar, yüzey kırılmaz
static func _puruz(dv: Vector3, sd: int) -> float:
	var a = sd * 1.7
	return (sin(dv.x * 2.3 + dv.y * 1.7 + a) + sin(dv.y * 2.9 - dv.z * 2.1 + a * 1.3) + 0.6 * sin(dv.z * 4.3 + dv.x * 3.7 + a * 0.7) + 0.4 * sin(dv.x * 6.1 - dv.y * 5.3 + a * 2.1)) / 3.0


## Halkalardan kapalı, yumuşak normalli ağ. rings: eşit uzunlukta PackedVector3Array dizisi, us: halka başına UV.x (sayı ya da
## PackedFloat32Array), c0 / c1: iki uçtaki kapak noktası. Yön, toplam hacmin işaretinden kendiliğinden düzelir.
static func kapali_mesh(rings: Array, us: Array, c0: Vector3, c1: Vector3) -> ArrayMesh:
	var n = rings.size()
	var m = (rings[0] as PackedVector3Array).size()
	var pv = PackedVector3Array()
	var uv = PackedVector2Array()
	for i in n:
		pv.append_array(rings[i])
		for k in m:
			uv.append(Vector2(us[i] if not us[i] is PackedFloat32Array else us[i][k], 1.0))
	var i0 = pv.size()
	pv.append(c0)
	pv.append(c1)
	uv.append(Vector2(uv[0].x, 1.0))
	uv.append(Vector2(uv[(n - 1) * m].x, 1.0))
	var ix = PackedInt32Array()
	for i in n - 1:
		for k in m:
			var k2 = (k + 1) % m
			var a = i * m + k
			var b = (i + 1) * m + k
			var cc = i * m + k2
			var dd = (i + 1) * m + k2
			ix.append_array([a, b, cc, cc, b, dd])
	for k in m:
		var k2 = (k + 1) % m
		ix.append_array([i0, k, k2, i0 + 1, (n - 1) * m + k2, (n - 1) * m + k])
	var hac = 0.0
	var nr = PackedVector3Array()
	nr.resize(pv.size())
	for t in range(0, ix.size(), 3):
		var A = pv[ix[t]]
		var B = pv[ix[t + 1]]
		var C = pv[ix[t + 2]]
		hac += A.dot(B.cross(C))
		var f = (B - A).cross(C - A)
		nr[ix[t]] += f
		nr[ix[t + 1]] += f
		nr[ix[t + 2]] += f
	var yon = 1.0 if hac > 0.0 else -1.0
	var tg = PackedFloat32Array()
	for i in nr.size():
		var v = nr[i] * yon
		v = v.normalized() if v.length() > 0.0000001 else Vector3.UP
		nr[i] = v
		tg.append_array([v.x, v.y, v.z, 1.0])
	if hac > 0.0:   # Godot ön yüzü saat yönünde
		for t in range(0, ix.size(), 3):
			var x = ix[t + 1]
			ix[t + 1] = ix[t + 2]
			ix[t + 2] = x
	var arr = []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = pv
	arr[Mesh.ARRAY_NORMAL] = nr
	arr[Mesh.ARRAY_TANGENT] = tg
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_INDEX] = ix
	var am = ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return am


## Nokta dizisini Catmull-Rom ile sıklaştırır (kat: aradaki bölme sayısı)
static func _sik(pts: Array, kat: int) -> Array:
	if kat <= 1 or pts.size() < 3:
		return pts
	var o = []
	var n = pts.size()
	for i in n - 1:
		var p0 = pts[maxi(i - 1, 0)]
		var p1 = pts[i]
		var p2 = pts[i + 1]
		var p3 = pts[mini(i + 2, n - 1)]
		for j in kat:
			var t = float(j) / kat
			o.append((p1 * 2.0 + (p2 - p0) * t + (p0 * 2.0 - p1 * 5.0 + p2 * 4.0 - p3) * t * t + (p1 * 3.0 - p0 - p2 * 3.0 + p3) * t * t * t) * 0.5)
	o.append(pts[n - 1])
	return o


## Boru: noktalar boyunca halka halka (yarıçap listesi), pürüzlü; son yarıçap küçükse sivri uç. UV.x = uzunluk oranı.
## Önbelleğe alınmaz (her çağrı kendi eğrisi).
static func tube_mesh(pts: Array, radii: Array, sides := 16, jit := 0.15, sd := 0) -> ArrayMesh:

	sides = maxi(sides, 14) if sides >= 6 else sides   # yakından köşeli durmasın (3-5 kenar: bilerek köşeli iğne / kristal)
	var kat = clampi(int(ceil(26.0 / maxf(1.0, pts.size() - 1))), 1, 5)
	var P = _sik(pts, kat)
	var rf = []
	for r in radii:
		rf.append(float(r))
	var Rr = _sik(rf, kat)
	var N = 6 if sides <= 5 else clampi(sides * 2, 12, 20)
	var n = P.size()
	var total = 0.0
	var cum = [0.0]
	for i in range(1, n):
		total += (P[i] - P[i - 1]).length()
		cum.append(total)
	total = maxf(total, 0.001)
	var rings = []
	var us = []
	var prev_n = Vector3.ZERO
	var ilk = Vector3.UP
	var son = Vector3.UP
	for i in n:
		var tg: Vector3 = (P[mini(i + 1, n - 1)] - P[maxi(i - 1, 0)]).normalized()
		var nx: Vector3
		if prev_n == Vector3.ZERO:
			var ref = Vector3.UP if absf(tg.y) < 0.9 else Vector3.RIGHT
			nx = tg.cross(ref).normalized()
			ilk = tg
		else:
			nx = (prev_n - tg * prev_n.dot(tg)).normalized()
		prev_n = nx
		son = tg
		var ny = tg.cross(nx).normalized()
		var r0 = maxf(float(Rr[i]), 0.004)
		var ring = PackedVector3Array()
		for k in N:
			var a = TAU * k / N
			var ce = nx * cos(a) + ny * sin(a)
			var pr = _puruz(Vector3(cos(a), sin(a), cum[i] / maxf(r0, 0.05) * 0.35), sd)
			ring.append(P[i] + ce * r0 * (1.0 - jit * 0.35 + jit * 0.9 * pr))
		rings.append(ring)
		us.append(cum[i] / total)
	# yuvarlanan uçlar: kesik boru ağzı yok
	var b0 = PackedVector3Array()
	var b1 = PackedVector3Array()
	var rs = float(Rr[0])
	var re = float(Rr[n - 1])
	for k in N:
		b0.append(P[0].lerp(rings[0][k], 0.62) - ilk * rs * 0.35)
		b1.append(P[n - 1].lerp(rings[n - 1][k], 0.62) + son * re * 0.45)
	rings.push_front(b0)
	us.push_front(0.0)
	rings.append(b1)
	us.append(1.0)
	return kapali_mesh(rings, us, P[0] - ilk * rs * 0.5, P[n - 1] + son * maxf(re * 0.7, 0.02))


## Sıradağ kaması: X boyunca tepe / vadi silüeti, kesiti üçgen (keskin sırt, tabanda derinlik). UV.x = yükseklik oranı
static func ridge_mesh(width: float, hmax: float, depth: float, peaks: int, sd := 0) -> ArrayMesh:
	var rng = _rng(sd + 61)
	var g = G.new()
	var n = peaks * 2 + 1
	var tops = []
	var bf = []
	var bb = []
	for i in n:
		var x = lerpf(-width * 0.5, width * 0.5, float(i) / (n - 1))
		var edge = absf(x) / (width * 0.5)
		var y: float
		if i == 0 or i == n - 1:
			y = hmax * 0.18
		elif i % 2 == 1:
			y = hmax * rng.randf_range(0.6, 1.0) * (1.0 - edge * 0.45)
		else:
			y = hmax * rng.randf_range(0.25, 0.45) * (1.0 - edge * 0.3)
		var xj = x + (rng.randf_range(-0.25, 0.25) * width / n if i > 0 and i < n - 1 else 0.0)
		tops.append(g.pt(Vector3(xj, y, rng.randf_range(-0.08, 0.08) * depth), y / hmax))
		bf.append(g.pt(Vector3(x, -0.6, depth * 0.5 * rng.randf_range(0.85, 1.1)), 0.0))
		bb.append(g.pt(Vector3(x, -0.6, -depth * 0.5 * rng.randf_range(0.85, 1.1)), 0.0))
	for i in n - 1:
		g.quad(tops[i], tops[i + 1], bf[i + 1], bf[i], Vector3(0, 0.15, 1))
		g.quad(tops[i], bb[i], bb[i + 1], tops[i + 1], Vector3(0, 0.15, -1))
		g.quad(bf[i], bf[i + 1], bb[i + 1], bb[i], Vector3.DOWN)
	g.tri(tops[0], bf[0], bb[0], Vector3.LEFT)
	g.tri(tops[n - 1], bb[n - 1], bf[n - 1], Vector3.RIGHT)
	return g.mesh()


## Kıvrık dalga levhası: prof (z, y) noktaları boyunca, X genişliğinde, kalın levha; tepe kenarı tırtıklı. UV.x = profil oranı
static func curl_mesh(width: float, prof: Array, thick: Array, nx := 9, sd := 0, jag := 0.8) -> ArrayMesh:
	var key = "cu_%.2f_%s_%s_%d_%d_%.2f" % [width, str(prof).md5_text(), str(thick).md5_text(), nx, sd, jag]
	if _cache.has(key):
		return _cache[key]
	var kat = 2 if prof.size() > 6 else 3
	var P = _sik(prof, kat)
	var tf = []
	for t in thick:
		tf.append(float(t))
	var T = _sik(tf, kat)
	var n = P.size()
	var N = nx * 2 + 1
	var rings = []
	var us = []
	var c0 = Vector3.ZERO
	var c1 = Vector3.ZERO
	for j in N:
		var u = float(j) / (N - 1)
		var kenar = pow(absf(u * 2.0 - 1.0), 4.0)
		var x = lerpf(-width * 0.5, width * 0.5, u)
		# tepe kenarı: iri diş + ince pürüz
		var dis = absf(fposmod(u * nx * 0.5 + sd * 0.37, 1.0) * 2.0 - 1.0)
		var ext = jag * (dis * 0.65 + 0.35 * (0.5 + 0.5 * _puruz(Vector3(u * 9.0, 1.0, 0.0), sd)))
		var on = PackedVector3Array()
		var ar = PackedVector3Array()
		var uo = PackedFloat32Array()
		var ua = PackedFloat32Array()
		for i in n:
			var tv: Vector2 = (P[mini(i + 1, n - 1)] - P[maxi(i - 1, 0)]).normalized()
			var nn = Vector2(tv.y, -tv.x)
			var ui = float(i) / (n - 1)
			var p2: Vector2 = P[i] + tv * ext * smoothstep(0.75, 1.0, ui)
			var kab = _puruz(Vector3(u * 5.0, ui * 4.0, 0.6), sd + 3)
			var th = float(T[i]) * 0.5 * (1.0 + 0.28 * kab) * (1.0 - 0.45 * kenar)
			var b = Vector3(x + 0.12 * kab, p2.y * (1.0 - 0.10 * kenar) + 0.05 * kab * p2.y * 0.3, p2.x)
			on.append(b + Vector3(0, nn.y, nn.x) * th)
			ar.append(b - Vector3(0, nn.y, nn.x) * th)
			uo.append(ui)
			ua.append(ui)
		ar.reverse()
		ua.reverse()
		on.append_array(ar)
		uo.append_array(ua)
		rings.append(on)
		us.append(uo)
		if j == 0 or j == N - 1:
			var o = Vector3.ZERO
			for q in on:
				o += q
			o /= on.size()
			if j == 0:
				c0 = o
			else:
				c1 = o
	var m = kapali_mesh(rings, us, c0, c1)
	_cache[key] = m
	return m


## İri çokyüzlü (düzensiz yirmi yüzlü) köşeleri: ilk iki köşe üst ve alt uç
static func cokyuz_nokta(r: float, sd := 0) -> Array:
	var rng = _rng(sd + 131)
	var o = [Vector3.UP * r, Vector3.DOWN * r]
	for i in 10:
		var a = TAU * i / 10.0
		var y = 0.45 if i % 2 == 0 else -0.45
		o.append(Vector3(cos(a) * 0.9, y, sin(a) * 0.9) * r * rng.randf_range(0.86, 1.14))
	return o


static func cokyuz_mesh(r: float, sd := 0) -> ArrayMesh:
	var key = "ck_%.2f_%d" % [r, sd]
	if _cache.has(key):
		return _cache[key]
	var g = G.new()
	g.sert = -1.0
	var ids = []
	for q in cokyuz_nokta(r, sd):
		ids.append(g.pt(q, 0.5))
	for i in 10:
		var a = ids[2 + i]
		var b = ids[2 + (i + 1) % 10]
		var c = ids[2 + (i + 2) % 10]
		g.tri(a, b, c, g.v[a] + g.v[b] + g.v[c])
		var uc = ids[0] if i % 2 == 0 else ids[1]
		g.tri(a, c, uc, g.v[a] + g.v[c] + g.v[uc])
	var m = g.mesh()
	_cache[key] = m
	return m


## Keskin yüzlü pahlı prizma (+Y boyunca): çekiç başı, kama gövdesi. prof: [y, yarıçap] halkaları, düz kapaklar
static func prizma_mesh(prof: Array, sides: int, donme := 0.0, basik := 1.0) -> ArrayMesh:
	var key = "pr_%s_%d_%.2f_%.2f" % [str(prof).md5_text(), sides, donme, basik]
	if _cache.has(key):
		return _cache[key]
	var g = G.new()
	g.sert = -1.0
	var R = []
	var y0 = float(prof[0][0])
	var y1 = float(prof[prof.size() - 1][0])
	for pr in prof:
		var row = []
		for k in sides:
			var a = TAU * (k + donme) / sides
			row.append(g.pt(Vector3(cos(a) * float(pr[1]), float(pr[0]), sin(a) * float(pr[1]) * basik), clampf((float(pr[0]) - y0) / maxf(0.001, y1 - y0), 0.0, 1.0)))
		R.append(row)
	for i in R.size() - 1:
		for k in sides:
			var k2 = (k + 1) % sides
			var o = (g.v[R[i][k]] + g.v[R[i][k2]] + g.v[R[i + 1][k]] + g.v[R[i + 1][k2]]) * 0.25
			g.quad(R[i][k], R[i][k2], R[i + 1][k2], R[i + 1][k], Vector3(o.x, 0.0, o.z))
	var a0 = g.pt(Vector3(0, y0, 0), 0.0)
	var a1 = g.pt(Vector3(0, y1, 0), 1.0)
	for k in sides:
		g.tri(a0, R[0][k], R[0][(k + 1) % sides], Vector3.DOWN)
		g.tri(a1, R[R.size() - 1][k], R[R.size() - 1][(k + 1) % sides], Vector3.UP)
	var m = g.mesh()
	_cache[key] = m
	return m


## Ortası delikli, eğik dişli çark (XZ düzleminde, Y ekseninde döner)
static func cark_mesh(dis: int, r_ic: float, r_dis: float, r_uc: float, kal: float) -> ArrayMesh:
	var key = "cr_%d_%.2f_%.2f_%.2f_%.2f" % [dis, r_ic, r_dis, r_uc, kal]
	if _cache.has(key):
		return _cache[key]
	var g = G.new()
	g.sert = -1.0
	var n = dis * 4
	var ust = []
	var alt = []
	var icu = []
	var ica = []
	for k in n:
		var a = TAU * k / n
		var f = k % 4
		var r = r_uc if f == 2 else (r_dis * 1.04 if f == 1 else r_dis)
		var a2 = a + (0.22 * TAU / dis if f == 2 else 0.0)   # dişler dönüş yönüne yatık
		var inc = 0.18 if f == 2 else 0.6
		ust.append(g.pt(Vector3(cos(a2) * r, kal * 0.5 * inc, sin(a2) * r), 0.5))
		alt.append(g.pt(Vector3(cos(a2) * r, -kal * 0.5 * inc, sin(a2) * r), 0.5))
		icu.append(g.pt(Vector3(cos(a) * r_ic, kal * 0.5, sin(a) * r_ic), 0.5))
		ica.append(g.pt(Vector3(cos(a) * r_ic, -kal * 0.5, sin(a) * r_ic), 0.5))
	for k in n:
		var k2 = (k + 1) % n
		g.quad(icu[k], icu[k2], ust[k2], ust[k], Vector3.UP)
		g.quad(ica[k], ica[k2], alt[k2], alt[k], Vector3.DOWN)
		var o = g.v[ust[k]] + g.v[ust[k2]]
		g.quad(ust[k], ust[k2], alt[k2], alt[k], Vector3(o.x, 0, o.z))
		var ic = g.v[icu[k]] + g.v[icu[k2]]
		g.quad(icu[k], icu[k2], ica[k2], ica[k], -Vector3(ic.x, 0, ic.z))
	var m = g.mesh()
	_cache[key] = m
	return m


## Tek ağızlı testere kılıç (+Y boyunca): sırt düz ve kalın, ağız +X'te tırtıklı
static func testere_mesh(L: float, w: float, th: float, dis: int) -> ArrayMesh:
	var key = "ts_%.2f_%.2f_%.2f_%d" % [L, w, th, dis]
	if _cache.has(key):
		return _cache[key]
	var g = G.new()
	g.sert = -1.0
	var R = []
	var n = dis * 2
	for i in n:
		var u = float(i) / n
		var en = w * (0.62 + 0.38 * sin(minf(u * 1.5, 1.0) * PI * 0.5)) * (1.0 - pow(u, 5.0) * 0.6)
		var ag = en * (1.0 if i % 2 == 1 else 0.70)
		var y = L * (u + (0.35 / n if i % 2 == 1 else 0.0))
		var eg = w * 0.55 * u * u   # hafif geriye kavis
		R.append([g.pt(Vector3(ag - eg, y, 0), u), g.pt(Vector3(-0.05 * w - eg, L * u, th * 0.5), u), g.pt(Vector3(-0.38 * w - eg, L * u, 0), u), g.pt(Vector3(-0.05 * w - eg, L * u, -th * 0.5), u)])
	var uc = g.pt(Vector3(-w * 0.60, L, 0), 1.0)
	var dp = g.pt(Vector3(0, -0.02 * L, 0), 0.0)
	for i in n - 1:
		for k in 4:
			var k2 = (k + 1) % 4
			var o = (g.v[R[i][k]] + g.v[R[i][k2]] + g.v[R[i + 1][k]] + g.v[R[i + 1][k2]]) * 0.25
			var mk = (g.v[R[i][1]] + g.v[R[i][3]] + g.v[R[i + 1][1]] + g.v[R[i + 1][3]]) * 0.25
			g.quad(R[i][k], R[i][k2], R[i + 1][k2], R[i + 1][k], Vector3(o.x - mk.x, 0, o.z))
	for k in 4:
		var k2 = (k + 1) % 4
		var o = (g.v[R[n - 1][k]] + g.v[R[n - 1][k2]]) * 0.5
		var mk = (g.v[R[n - 1][1]] + g.v[R[n - 1][3]]) * 0.5
		g.tri(R[n - 1][k], R[n - 1][k2], uc, Vector3(o.x - mk.x, 0.05, o.z))
		g.tri(dp, R[0][k2], R[0][k], Vector3.DOWN)
	var m = g.mesh()
	_cache[key] = m
	return m


## Gövdeyle birlikte oynayan yuva: çocukları ayaktan ölçülen gövde uzayına (+Z ön, Y yukarı) konur. İskelet yoksa kişiye takılır.
static func yuva(pj: PathJutsu, c: Node3D, kemik: String, dur: float) -> Node3D:
	var m = c.get("model")
	if m != null and is_instance_valid(m) and m.get("skel") != null and m.skel.find_bone(kemik) >= 0:
		var ba = m._attach(kemik, Transform3D.IDENTITY)
		pj.free_after(dur, ba)
		return ba.get_child(0)
	var n = Node3D.new()
	pj.attach(c, n, dur, Vector3.ZERO)
	return n


## Üstüne ağırlık binmesi: diz ve omuz duruşu v'ye (0..1) sn içinde gider; duruş kancası olmayan hedefte iş yapmaz
static func agirlik(pj: PathJutsu, c: Node3D, v: float, sn: float) -> void:
	var m = c.get("model") if is_instance_valid(c) else null
	if m == null or not is_instance_valid(m) or m.get("overlay") == null:
		return
	var ov = m.overlay
	pj.create_tween().tween_method(func(x: float):
		if is_instance_valid(ov):
			ov.agir = x, float(ov.agir), v, sn).set_trans(Tween.TRANS_BACK if v > float(ov.agir) else Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)


## Eğimli yay plaka (gövde çevresi): orta açı a0, yay genişliği ac, yarıçap rx / rz, yükseklik h
static func plaka_mesh(a0: float, ac: float, rx: float, rz: float, h: float, kal: float) -> ArrayMesh:
	var pts = []
	var yz = []
	var gen = []
	for i in 13:
		var u = i / 12.0
		var a = a0 + (u - 0.5) * ac
		pts.append(Vector3(sin(a) * rx, -0.10 * h * cos((u - 0.5) * PI), cos(a) * rz))
		yz.append(Vector3(sin(a), 0.12, cos(a)))
		gen.append(h * (0.55 + 0.45 * sin(u * PI)))
	return kusak_mesh(pts, yz, gen, kal)


## Yassı şerit (kalınlıklı kuşak): pts boyunca; yuz: her noktada geniş yüzün baktığı yön, gen: genişlik listesi, kal: kalınlık
static func kusak_mesh(pts: Array, yuz: Array, gen: Array, kal: float) -> ArrayMesh:
	var n = pts.size()
	var rings = []
	var us = []
	for i in n:
		var tg = (pts[mini(i + 1, n - 1)] - pts[maxi(i - 1, 0)]).normalized()
		var f: Vector3 = yuz[i]
		f = (f - tg * f.dot(tg)).normalized()
		var y = tg.cross(f).normalized()
		var w = float(gen[i]) * 0.5
		var h = kal * 0.5
		var ring = PackedVector3Array()
		for q in [[-1.0, 0.25], [-0.86, 0.9], [-0.3, 1.0], [0.3, 1.0], [0.86, 0.9], [1.0, 0.25], [1.0, -0.25], [0.86, -0.9], [0.0, -1.0], [-0.86, -0.9], [-1.0, -0.25]]:
			ring.append(pts[i] + y * w * q[0] + f * h * q[1])
		rings.append(ring)
		us.append(float(i) / (n - 1))
	return kapali_mesh(rings, us, pts[0], pts[n - 1])


## Kat kat yükselen tepe (+Y): kat sayısı kadar basamaklı, tabanı yayvan, tepesi küt. UV.x = yükseklik oranı
static func tepe_mesh(R: float, H: float, kat: int, sd := 0) -> ArrayMesh:
	var key = "tp_%.2f_%.2f_%d_%d" % [R, H, kat, sd]
	if _cache.has(key):
		return _cache[key]
	var rings = []
	var us = []
	var n = kat * 5
	for i in n:
		var u = float(i) / n
		var ku = u * kat
		var f = fposmod(ku, 1.0)
		var bas = (floorf(ku) + smoothstep(0.45, 1.0, f)) / kat   # her katın yanağı dik, omzu yatık
		var r = R * (1.0 - pow(bas, 1.15)) * (1.0 + 0.05 * sin(f * PI)) + 0.18 * R * (1.0 - u)
		var ring = PackedVector3Array()
		for k in 34:
			var a = TAU * k / 34.0
			var pr = _puruz(Vector3(cos(a) * 1.4, floorf(ku) * 0.7, sin(a) * 1.4), sd)
			ring.append(Vector3(cos(a) * r * (1.0 + 0.10 * pr), H * u - (0.3 if i == 0 else 0.0), sin(a) * r * (1.0 + 0.10 * pr)))
		rings.append(ring)
		us.append(u)
	var m = kapali_mesh(rings, us, Vector3(0, -0.3, 0), Vector3(0, H * 1.0, 0))
	_cache[key] = m
	return m


## Düz yıldız / leke (XY düzleminde, Z kalınlık): n kol, iç / dış yarıçap, düzensizlik. UV.x = merkezden uzaklık oranı
static func star_mesh(n: int, rin: float, rout: float, th: float, sd := 0, irr := 0.35) -> ArrayMesh:
	var key = "st_%d_%.2f_%.2f_%.2f_%d_%.2f" % [n, rin, rout, th, sd, irr]
	if _cache.has(key):
		return _cache[key]
	var rng = _rng(sd + 83)
	var g = G.new()
	var cf = g.pt(Vector3(0, 0, th * 0.5), 0.0)
	var cb = g.pt(Vector3(0, 0, -th * 0.5), 0.0)
	var rim = []
	for i in n * 2:
		var a = TAU * (i + rng.randf_range(-irr, irr) * 0.5) / (n * 2)
		var rr = (rout * rng.randf_range(1.0 - irr, 1.0 + irr * 0.4)) if i % 2 == 0 else (rin * rng.randf_range(1.0 - irr * 0.5, 1.0 + irr * 0.5))
		rim.append(g.pt(Vector3(cos(a) * rr, sin(a) * rr, 0), rr / rout))
	var m2 = rim.size()
	for i in m2:
		var j = (i + 1) % m2
		g.tri(cf, rim[i], rim[j], Vector3.BACK)
		g.tri(cb, rim[j], rim[i], Vector3.FORWARD)
	var m = g.mesh()
	_cache[key] = m
	return m


# ================================================================== şeritler
## Kameraya bakan şerit ağı (yerel koordinat): pts boyunca, w genişlik; taper: uca incelir
static func ribbon_mesh(pts: Array, w: float, face: Vector3, taper := false) -> ArrayMesh:
	var pv = PackedVector3Array()
	var puv = PackedVector2Array()
	var n = pts.size()
	for i in n:
		var a: Vector3 = pts[maxi(i - 1, 0)]
		var b: Vector3 = pts[mini(i + 1, n - 1)]
		var tg = (b - a).normalized()
		var sd = tg.cross(face)
		if sd.length() < 0.001:
			sd = tg.cross(Vector3.UP if absf(tg.y) < 0.9 else Vector3.RIGHT)
		sd = sd.normalized() * w * 0.5 * ((1.0 - float(i) / n * 0.85) if taper else 1.0)
		var u = float(i) / maxf(1.0, n - 1)
		pv.append(pts[i] + sd)
		puv.append(Vector2(u, 0.0))
		pv.append(pts[i] - sd)
		puv.append(Vector2(u, 1.0))
	var idx = PackedInt32Array()
	for i in n - 1:
		var a0 = i * 2
		idx.append_array([a0, a0 + 1, a0 + 2, a0 + 1, a0 + 3, a0 + 2])
	var arr = []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = pv
	arr[Mesh.ARRAY_TEX_UV] = puv
	arr[Mesh.ARRAY_INDEX] = idx
	var m = ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


static func ribbon(host: Node, pts: Array, w: float, col: Color, mode: float, life: float, o := {}) -> MeshInstance3D:
	if pts.size() < 2:
		return null
	var org: Vector3 = pts[0]
	var loc = []
	for p in pts:
		loc.append(p - org)
	var face = (cam_pos(host) - org).normalized()
	var mi = gi(ribbon_mesh(loc, w, face, bool(o.get("taper", false))), ribbon_mat())
	mi.set_instance_shader_parameter("rcol", v3(col))
	mi.set_instance_shader_parameter("rmode", mode)
	mi.set_instance_shader_parameter("fade", 0.0)
	mi.set_instance_shader_parameter("speed", float(o.get("speed", 1.5)))
	mi.set_instance_shader_parameter("reps", float(o.get("reps", 6.0)))
	put(host, mi, org)
	var tw = mi.create_tween()
	tw.tween_interval(life * 0.55)
	tw.tween_method(pf(mi, "fade"), 0.0, 1.0, life * 0.45)
	tw.tween_callback(mi.queue_free)
	return mi


## Manyetik ark: a → b arası kırık çizgi (parlak çekirdek)
static func arc(host: Node, a: Vector3, b: Vector3, w: float, life: float, col := FIELD) -> void:
	var pts = []
	var segs = 8
	var d = b - a
	var sd = side_of(d)
	var up = d.cross(sd).normalized()
	for i in segs + 1:
		var k = float(i) / segs
		var off = Vector3.ZERO
		if i > 0 and i < segs:
			var amp = d.length() * 0.08 * sin(PI * k)
			off = sd * randf_range(-amp, amp) + up * randf_range(-amp, amp)
		pts.append(a + d * k + off)
	ribbon(host, pts, w, col, 2.0, life)


## Dipol akış çizgileri: center çevresinde axis ekseninde n halka, dışa doğru akan kesikli çizgi
static func field_loops(host: Node, center: Vector3, axis: Vector3, R: float, n: int, life: float, col := FIELD, w := 0.06) -> void:
	var ax = axis.normalized()
	var b1 = side_of(ax) if absf(ax.y) < 0.95 else Vector3.RIGHT
	var b2 = ax.cross(b1).normalized()
	for i in n:
		var ph = TAU * (i + randf_range(-0.15, 0.15)) / n
		var rad = b1 * cos(ph) + b2 * sin(ph)
		var rr = R * randf_range(0.8, 1.15)
		var pts = []
		for s in 17:
			var th = lerpf(0.13 * PI, 0.87 * PI, float(s) / 16.0)
			var sn = sin(th)
			pts.append(center + rad * (rr * sn * sn * sn) + ax * (rr * sn * sn * cos(th)))
		ribbon(host, pts, w, col, 0.0, life, {"speed": 2.2, "reps": 5.0})


## İz şeridi: hedef düğümü dur sn izler (en çok seg nokta), hedef silinince geriden kısalıp söner
static func trail(host: Node, target: Node3D, dur: float, width: float, col: Color, seg := 10) -> void:
	var im = ImmediateMesh.new()
	var mi = gi(im, ribbon_mat())
	mi.set_instance_shader_parameter("rcol", v3(col))
	mi.set_instance_shader_parameter("rmode", 3.0)
	mi.set_instance_shader_parameter("fade", 0.0)
	host.get_tree().current_scene.add_child(mi)
	mi.global_transform = Transform3D.IDENTITY
	var pts: Array = []
	var wt = weakref(target)
	var tw = mi.create_tween()
	var mi_kutu := [mi]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(_x: float) -> void:
		var mi_can = VFX.canli(mi_kutu)
		if not is_instance_valid(mi_can):
			return
		var tn = wt.get_ref()
		if tn != null and is_instance_valid(tn) and tn.is_inside_tree():
			pts.push_front(tn.global_position)
		elif pts.size() > 0:
			pts.pop_back()
		while pts.size() > seg:
			pts.pop_back()
		im.clear_surfaces()
		if pts.size() < 2:
			return
		var cp = cam_pos(mi_can)
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		var n = pts.size()
		for i in n:
			var a: Vector3 = pts[maxi(i - 1, 0)]
			var b: Vector3 = pts[mini(i + 1, n - 1)]
			var tg = (a - b)
			var sd = tg.cross(cp - pts[i])
			if sd.length() < 0.0001:
				sd = Vector3.UP
			sd = sd.normalized() * width * 0.5 * (1.0 - float(i) / n)
			var u = float(i) / (n - 1)
			im.surface_set_uv(Vector2(u, 0.0))
			im.surface_add_vertex(pts[i] + sd)
			im.surface_set_uv(Vector2(u, 1.0))
			im.surface_add_vertex(pts[i] - sd)
		im.surface_end(), 0.0, 1.0, dur)
	tw.tween_callback(mi.queue_free)


# ================================================================== parçacıklar
## Kendi çizdiğimiz parçacık dokuları: 0 tane (küçük pürüzlü), 1 topak (büyük pürüzlü, koyu kenar), 2 ışıltı (dört kollu)
static func _tex(kind: int) -> ImageTexture:
	var key = "tex%d" % kind
	if _cache.has(key):
		return _cache[key]
	var S = 32
	var img = Image.create_empty(S, S, false, Image.FORMAT_RGBA8)
	var rng = _rng(77 + kind)
	var lob = []
	for i in 12:
		lob.append(rng.randf_range(0.55, 1.0) if kind == 1 else rng.randf_range(0.78, 1.0))
	for y in S:
		for x in S:
			var p = Vector2(x + 0.5, y + 0.5) / S * 2.0 - Vector2.ONE
			var r = p.length()
			if kind == 2:
				var sx = absf(p.x)
				var sy = absf(p.y)
				var star = maxf(1.0 - (sx * 7.0 + sy * 1.15), 1.0 - (sy * 7.0 + sx * 1.15))
				var a = clampf(maxf(star, 1.0 - r * 3.2), 0.0, 1.0)
				img.set_pixel(x, y, Color(1, 1, 1, a))
			else:
				var ang = atan2(p.y, p.x)
				var lr = 0.80 + 0.07 * sin(ang * 2.0 + 0.8) + 0.05 * sin(ang * 3.0 + 2.1) + (0.04 * sin(ang * 5.0 + 0.4) if kind == 1 else 0.0)
				var a2 = 1.0 if r < lr else 0.0
				# yuvarlak topak: sol üstten ışık, altta koyu pah
				var isik = clampf(0.5 - (p.x * 0.45 + p.y * 0.85) * 0.75, 0.0, 1.0)
				var shade = lerpf(0.42, 1.0, isik * isik * (3.0 - 2.0 * isik)) if kind == 1 else lerpf(0.65, 1.0, isik)
				img.set_pixel(x, y, Color(shade, shade, shade, a2))
	var tex = ImageTexture.create_from_image(img)
	_cache[key] = tex
	return tex


static func grain_mat(kind: int) -> StandardMaterial3D:
	var key = "gm%d" % kind
	if _cache.has(key):
		return _cache[key]
	var m = StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = _tex(kind)
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	if kind == 2:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	else:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		m.alpha_scissor_threshold = 0.5
	m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER
	m.distance_fade_min_distance = 0.8
	m.distance_fade_max_distance = 2.8
	m.disable_receive_shadows = true
	_cache[key] = m
	return m


static func _shrink_curve() -> CurveTexture:
	if not _cache.has("shrink"):
		var cv = Curve.new()
		cv.add_point(Vector2(0.0, 1.0))
		cv.add_point(Vector2(0.7, 0.85))
		cv.add_point(Vector2(1.0, 0.1))
		var ct = CurveTexture.new()
		ct.curve = cv
		_cache["shrink"] = ct
	return _cache["shrink"]


static func _ramp(cols: Array) -> GradientTexture1D:
	var gr = Gradient.new()
	gr.set_color(0, cols[0])
	gr.set_color(1, cols[cols.size() - 1])
	if cols.size() > 2:
		for i in range(1, cols.size() - 1):
			gr.add_point(float(i) / (cols.size() - 1), cols[i])
	var gt = GradientTexture1D.new()
	gt.gradient = gr
	return gt


## Tane parçacıkları (en çok 260). o: kind (0 tane / 1 topak / 2 ışıltı), gold, cols, dir, spread, vmin, vmax, g, r, shell,
## radial, swirl, damp, life, size, burst (1 = hepsi birden), loop (sürekli; parent'a eklenir)
static func grains(host: Node, p: Vector3, n: int, o := {}) -> GPUParticles3D:
	n = clampi(n, 1, 260)
	var kind = int(o.get("kind", 0))
	var gold = bool(o.get("gold", false))
	var life = float(o.get("life", 1.0))
	var pm = ParticleProcessMaterial.new()
	pm.direction = o.get("dir", Vector3.UP)
	pm.spread = float(o.get("spread", 60.0))
	pm.initial_velocity_min = float(o.get("vmin", 2.0))
	pm.initial_velocity_max = float(o.get("vmax", 6.0))
	pm.gravity = Vector3(0, -float(o.get("g", 9.0)), 0)
	pm.damping_min = float(o.get("damp", 0.0))
	pm.damping_max = float(o.get("damp", 0.0)) * 1.3
	pm.radial_accel_min = float(o.get("radial", 0.0))
	pm.radial_accel_max = float(o.get("radial", 0.0)) * 1.2
	pm.tangential_accel_min = float(o.get("swirl", 0.0))
	pm.tangential_accel_max = float(o.get("swirl", 0.0)) * 1.3
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE_SURFACE if bool(o.get("shell", false)) else ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = maxf(0.01, float(o.get("r", 0.3)))
	pm.scale_min = 0.6
	pm.scale_max = 1.4
	pm.scale_curve = _shrink_curve()
	pm.angle_min = -35.0 if kind == 1 else 0.0
	pm.angle_max = 35.0 if kind == 1 else 360.0
	var cols: Array = o.get("cols", [])
	if cols.is_empty():
		if kind == 2:
			cols = [GLINT, Color(1.0, 0.9, 0.5)] if gold else [Color(0.85, 0.85, 1.0), SHEEN]
		elif gold:
			cols = [GOLD_HI, GOLD, GOLD_DEEP]
		else:
			cols = [IRON, IRON_MID, Color(0.04, 0.04, 0.05)]
	pm.color_initial_ramp = _ramp(cols)
	var ps = GPUParticles3D.new()
	ps.process_material = pm
	ps.amount = n
	ps.lifetime = life
	var loop = bool(o.get("loop", false))
	ps.one_shot = not loop
	ps.explosiveness = float(o.get("burst", 1.0)) if not loop else 0.0
	ps.local_coords = false
	var q = QuadMesh.new()
	var sz = float(o.get("size", 0.1 if kind != 1 else 0.45))
	q.size = Vector2(sz, sz)
	ps.draw_pass_1 = q
	ps.material_override = grain_mat(kind)
	ps.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ps.visibility_aabb = AABB(Vector3(-14, -8, -14), Vector3(28, 22, 28))
	if loop:
		var par: Node3D = o.get("parent", null)
		if par != null and is_instance_valid(par):
			par.add_child(ps)
			ps.position = p
		else:
			put(host, ps, p)
	else:
		put(host, ps, p)
		kill(host, life + 0.5, ps)
	ps.emitting = true
	return ps


## Toplanma: r yarıçaplı kabuktan merkeze çekilen, dönerek gelen taneler (hazırlık)
static func gather(host: Node, p: Vector3, r: float, n: int, life: float, gold := false) -> void:
	var t = maxf(0.15, life * 0.75)
	grains(host, p, n, {"gold": gold, "shell": true, "r": r, "vmin": 0.0, "vmax": 0.3, "g": 0.0, "radial": -2.0 * r / (t * t),
		"swirl": r * 3.0, "damp": 0.0, "life": life, "size": 0.09, "burst": 0.6})
	grains(host, p, maxi(4, n / 5), {"gold": gold, "kind": 1, "shell": true, "r": r * 0.8, "vmin": 0.0, "vmax": 0.2, "g": 0.0,
		"radial": -1.6 * r / (t * t), "swirl": r * 2.0, "life": life, "size": 0.32, "burst": 0.7})
	if gold:
		grains(host, p, maxi(4, n / 4), {"gold": true, "kind": 2, "shell": true, "r": r, "vmin": 0.0, "vmax": 0.2, "g": 0.0,
			"radial": -2.0 * r / (t * t), "life": life, "size": 0.16, "burst": 0.5})


## Asılı yoğun bulut: topaklar + ince taneler; yavaş kıvrılır
static func cloud(host: Node, p: Vector3, r: float, n: int, life: float, gold := false) -> void:
	grains(host, p, n, {"gold": gold, "kind": 1, "r": r, "vmin": 0.1, "vmax": 0.6, "g": 0.0, "swirl": 0.8, "damp": 0.5,
		"life": life, "size": 0.75, "burst": 0.85, "spread": 180.0})
	grains(host, p, n * 2, {"gold": gold, "r": r * 1.15, "vmin": 0.2, "vmax": 1.0, "g": 0.0, "swirl": 1.4, "life": life,
		"size": 0.1, "burst": 0.7, "spread": 180.0})


## Fırlayan katı parça: yerçekimiyle uçar, döner, yere değince durur; sonra taneli dağılıp silinir
static func fling(host: Node, mi: GeometryInstance3D, p0: Vector3, v: Vector3, life: float, g := 18.0) -> void:
	put(host, mi, p0)
	var spin = Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9))
	var r0 = mi.rotation
	var stt = {"land": false}
	var tw = mi.create_tween()
	var mi_kutu := [mi]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(tm: float) -> void:
		var mi_can = VFX.canli(mi_kutu)
		if not is_instance_valid(mi_can) or stt["land"]:
			return
		var pos = p0 + v * tm + Vector3.DOWN * 0.5 * g * tm * tm
		var fy = Game.jutsu_floor_at(pos).y + 0.05
		if pos.y < fy and tm > 0.06 and v.y - g * tm < 0.0:
			pos.y = fy
			stt["land"] = true
		mi_can.global_position = pos
		mi_can.rotation = r0 + spin * tm, 0.0, life, life)
	tw.tween_method(pf(mi, "melt"), 0.0, 1.0, 0.5)
	tw.tween_callback(mi.queue_free)


## Saçılan topak parçalar (halka)
static func shards(host: Node, p: Vector3, n: int, s: float, spd: float, gold := false, up := 0.9, life := 1.0) -> void:
	for i in n:
		var a = TAU * (i + randf_range(-0.3, 0.3)) / maxf(1.0, float(n))
		var dv = Vector3(cos(a), up * randf_range(0.6, 1.4), sin(a)).normalized()
		var mi = gi(lump_mesh(0.5, randi() % 6, 0.35, 6, 4), gold_mat(0.02) if gold else iron_mat(0.02))
		mi.scale = Vector3.ONE * s * randf_range(1.2, 2.4)
		fling(host, mi, p + Vector3(cos(a), 0.1, sin(a)) * s, dv * spd * randf_range(0.7, 1.15), life)


# ================================================================== zemin izi
## gmode 0 demir kumu serpintisi, 1 altın tozu tabakası, 2 dikenli darbe izi
static func patch(host: Node, p: Vector3, r: float, gmode: int, life: float, grow_t := 0.25) -> MeshInstance3D:
	if not _cache.has("plane"):
		var pm = PlaneMesh.new()
		pm.size = Vector2(2.0, 2.0)
		_cache["plane"] = pm
	var mi = gi(_cache["plane"], patch_mat())
	mi.set_instance_shader_parameter("gmode", float(gmode))
	mi.set_instance_shader_parameter("fade", 0.0)
	mi.set_instance_shader_parameter("grow", 0.0)
	put(host, mi, floor_at(p) + Vector3.UP * (0.04 + gmode * 0.01))
	mi.rotation.y = randf() * TAU
	mi.scale = Vector3(r, 1.0, r)
	var tw = mi.create_tween()
	tw.tween_method(pf(mi, "grow"), 0.0, 1.0, grow_t).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_interval(maxf(0.0, life - grow_t - 0.8))
	tw.tween_method(pf(mi, "fade"), 0.0, 1.0, 0.8)
	tw.tween_callback(mi.queue_free)
	return mi


# ================================================================== mıknatıslama (oyun kuralı aynen, görsel kendi)
## Hedef dur sn mıknatıslanır: atanın menzildeki (30 m) mermileri ona güdümlenir, engellenemez olur.
## style 0: göğsü saran dönen akış çizgileri; 1: göğüste / sırtta kara demir kumu lekesi
static func magnetize(pj: PathJutsu, c: Node3D, tt: Node3D, dur: float, text: String, style := 0) -> void:
	if not pj.live(tt):
		return
	if float(tt.get_meta("magnet_t", 0.0)) < Game.now():
		Combat.popup_text(tt.global_position + Vector3.UP * 2.6, text, Color(0.6, 0.75, 1.0))
	tt.set_meta("magnet_t", Game.now() + dur)
	pj.st(tt, "marked", dur)
	var mark = pj.bone_attach(tt, "UpperChest")
	if mark == null:   # iskeleti olmayan hedef (kukla, eşya): göğüs yüksekliğine takılır
		mark = Node3D.new()
		tt.add_child(mark)
		mark.position = Vector3.UP * 1.2
		mark.scale = Vector3.ONE * 1.7
	if mark:
		if style == 1:
			for zz in [-0.17, 0.17]:
				var iz = Node3D.new()
				mark.add_child(iz)
				iz.position = Vector3(0, 0.02, zz)
				for k in 15:   # sabit, düzensiz tane lekesi
					var a = k * 2.4 + randf_range(-0.4, 0.4)
					var ro = 0.036 * sqrt(float(k)) * randf_range(0.7, 1.25)
					var tn = gi(lump_mesh(1.0, 900 + k % 5, 0.4, 7, 5), iron_mat(0.006))
					tn.position = Vector3(cos(a) * ro * 1.25, sin(a) * ro, 0)
					var bo = randf_range(0.024, 0.050) * (1.2 - k * 0.03)
					tn.scale = Vector3(bo, bo * randf_range(0.7, 1.1), bo * 0.6)
					iz.add_child(tn)
				for k in 11:   # çevredeki kıymıklar işarete doğru yatar
					var a = TAU * k / 11.0 + randf_range(-0.2, 0.2)
					var yer = Vector3(cos(a) * randf_range(0.21, 0.28), sin(a) * randf_range(0.17, 0.24), signf(zz) * 0.01)
					var ky = gi(spike_mesh(1.0, 0.5, 4, 0.2, 910 + k % 4, 0.4), iron_mat(0.004))
					iz.add_child(ky)
					var y = (-yer + Vector3(0, 0, signf(zz) * 0.10)).normalized()
					var x = y.cross(Vector3.BACK).normalized()
					var bo = randf_range(0.07, 0.13)
					ky.transform = Transform3D(Basis(x * 0.022, y * bo, x.cross(y) * 0.022), yer * 1.7)
					ky.create_tween().tween_property(ky, "position", yer, 0.25 + k * 0.012).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
				iz.scale = Vector3.ONE * 1.6
				iz.create_tween().tween_property(iz, "scale", Vector3.ONE, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		else:
			var spin = Node3D.new()
			mark.add_child(spin)
			for k in 2:
				var pts = []
				for s in 25:
					var a = TAU * s / 24.0
					pts.append(Vector3(cos(a) * 0.42, sin(a * 2.0) * 0.05, sin(a) * 0.3))
				var rb = gi(ribbon_mesh(pts, 0.045, Vector3.UP.rotated(Vector3.RIGHT, 0.4 + k * 1.1)), ribbon_mat())
				rb.set_instance_shader_parameter("rcol", v3(FIELD))
				rb.set_instance_shader_parameter("rmode", 0.0)
				rb.set_instance_shader_parameter("speed", 1.6)
				rb.set_instance_shader_parameter("reps", 9.0)
				rb.rotation = Vector3(0.3 + k * 0.9, k * 1.2, 0)
				spin.add_child(rb)
			var tw = Game.safe_loops(spin.create_tween(), int(dur / 1.2) + 1)
			tw.tween_property(spin, "rotation:y", TAU, 1.2).as_relative()
	var wt = weakref(tt)
	var wc = weakref(c)
	var wm = weakref(mark) if mark else null
	var tick = func(_i, _k):
		var e = wt.get_ref()
		var cc = wc.get_ref()
		if e == null or cc == null or not pj.live(e) or float(e.get_meta("magnet_t", 0.0)) < Game.now():
			return
		for q in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(q) and q.get("shooter") == cc and q.homing != e and q.global_position.distance_to(e.global_position) < 30.0:
				q.homing = e
				q.homing_turn = maxf(float(q.homing_turn), 7.0)
				q.blockable = false
		if randf() < 0.35:
			var o = e.global_position + Vector3.UP * randf_range(0.6, 1.5)
			if style == 1:
				grains(pj, o, 6, {"shell": true, "r": 0.7, "vmin": 0.0, "vmax": 0.1, "g": 0.0, "radial": -9.0, "life": 0.3, "size": 0.06})
			else:
				var a = randf() * TAU
				var r0 = Vector3(cos(a), 0, sin(a))
				ribbon(pj, [o + r0 * 0.25, o + r0 * 0.55 + Vector3.UP * 0.25, o + r0 * 0.7 + Vector3.UP * 0.6, o + r0 * 0.5 + Vector3.UP * 0.9],
					0.04, FIELD, 0.0, 0.3, {"reps": 3.0, "speed": 3.0})
	var done = func():
		var mk = wm.get_ref() if wm else null
		if mk != null:
			mk.queue_free()
	pj.every(dur, 0.1, tick, done)
