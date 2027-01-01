class_name RanjinFXA
extends RefCounted
## Ranton (Fırtına Salınımı — Kumo, Ikazuchi ışınları) ve Jinton (Toz Salınımı — Ōnoki / Mū) grubu.
## Her tekniğin görüntüsü bu dosyada sıfırdan üretilir; iki doğanın yapı taşları ayrıdır:
##   RANTON: su gibi bükülen camgöbeği "sıvı şimşek" ışını (kendi tüp geometrisi + akan parlak bant gölgelendiricisi,
##           ışın boyunca yanıp sönen şimşek kıvılcımları), cel fırtına bulutu (koyu kontur), ıslak halka izi, zikzak çatlak şimşek.
##   JINTON: yarı saydam keskin kenarlı geometrik kabuk (küp / küre / koni / silindir — kenar ve halka çizgileri
##           gölgelendiricide nesne uzayından), içte genişleyen beyaz-sıcak çekirdek ışığı, moleküllerine ayrılan ince tanecikler.
## Oynanış ana ağaçtaki işleyicilerden (path_jutsu p_* + clan_jutsu c_*) satır satır taşındı — yalnız görünüş yeni.
## Okunurluk: tüm gölgelendiricilerde kameraya yakın kısım yumuşakça söner (near); hiçbir parça ekranı kaplamaz.

const RAN_CORE := Color(0.90, 0.965, 1.0, 1.0)
const RAN_TEAL := Color(0.384, 0.545, 0.984, 1.0)
const RAN_DEEP := Color(0.204, 0.192, 0.42, 1.0)
const RAN_LIGHT := Color(0.62, 0.76, 1.0, 1.0)
const RAN_SPARK := Color(0.30, 0.42, 0.95, 1.0)
const STORM_INK := Color(0.09, 0.08, 0.20, 1.0)
const CLOUD_DARK := Color(0.36, 0.40, 0.66, 1.0)
const CLOUD_DARK_B := Color(0.12, 0.11, 0.27, 1.0)
const CLOUD_PALE := Color(0.80, 0.87, 1.0, 1.0)
const CLOUD_PALE_B := Color(0.40, 0.45, 0.76, 1.0)
const JIN_HOT := Color(1.0, 1.0, 1.0, 1.0)
const JIN_EDGE := Color(0.78, 0.9, 1.0, 1.0)
const JIN_BODY := Color(0.88, 0.95, 1.0, 0.1)
const JIN_MOTE := Color(0.79, 0.96, 1.0, 1.0)
const STONE := Color(0.56, 0.5, 0.44, 1.0)
const STONE_INK := Color(0.12, 0.1, 0.08, 1.0)

static var _sh := {}
static var _mc := {}


# ================================================================== gölgelendiriciler
## RANTON ışını (tüp; UV.x boy 0..1, UV.y çevre): beyaz öz, camgöbeği gövde, koyu kenar; boy boyunca su gibi akan
## kabarık dalga + ıslak parlaklık şeridi; kısa süre yanıp sönen zikzak şimşek kıvılcımları. head/tail ile büyür / çekilir.
const BEAM_SHADER := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;

uniform vec4 tint : source_color = vec4(0.384, 0.545, 0.984, 1.0);
uniform vec4 core : source_color = vec4(0.90, 0.965, 1.0, 1.0);
uniform vec4 ink : source_color = vec4(0.204, 0.192, 0.42, 1.0);
uniform float head = 1.0;
uniform float tail = 0.0;
uniform float len_m = 10.0;
uniform float flow = 3.0;
uniform float seed = 0.0;
uniform float fade = 1.0;
uniform float near = 2.5;
uniform float oz = 0.90;      // akkor özün başladığı yer (büyük = ince öz)
uniform float ak = 0.0;       // beyazlama

float rh3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float rn3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(rh3(i), rh3(i + vec3(1, 0, 0)), f.x), mix(rh3(i + vec3(0, 1, 0)), rh3(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(rh3(i + vec3(0, 0, 1)), rh3(i + vec3(1, 0, 1)), f.x), mix(rh3(i + vec3(0, 1, 1)), rh3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float u = UV.x;
	{ hd_k *= (hd_ken((head) - (u))); hd_k *= (hd_ken((u) - (tail))); }
	float s = u * len_m;
	float fc = clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	float a6 = UV.y * 6.2832;
	float n = rn3(vec3(s * 1.4 - TIME * flow * 3.0 + seed, cos(a6) * 1.3, sin(a6) * 1.3));
	float n2 = rn3(vec3(s * 4.0 - TIME * flow * 7.0, cos(a6) * 2.0 + seed, sin(a6) * 2.0));
	float g = fc + (n - 0.5) * 0.34;
	vec3 c = mix(ink.rgb, tint.rgb, smoothstep(0.12, 0.58, g));
	float o = smoothstep(oz - 0.2 - ak * 0.4, oz + 0.12 - ak * 0.4, g + (n2 - 0.5) * 0.12);
	c = mix(c, core.rgb * 1.55, o);
	float uc = smoothstep(head - 0.07, head, u) * ke_ad(head, 0.999);
	c = mix(c, core.rgb * 1.9, uc);
	c = mix(c, vec3(1.7, 1.75, 1.8), ak * 0.8);
	float a = smoothstep(0.03, 0.42, fc + (n - 0.5) * 0.15) * mix(0.72, 1.0, o);
	a *= mix(1.0, smoothstep(tail, tail + 0.12, u), ke_ad(0.001, tail));
	ALBEDO = c;
	ALPHA = clamp(a * tint.a * fade * smoothstep(near * 0.4, near, length(VERTEX)), 0.0, 1.0);
	if (hd_k < 0.01) { discard; }
	ALPHA *= hd_k;
}
"""

## RANTON sıvı gövde (herhangi bir mesh: tazı, ejder başı, küre): dünya uzayında akan dalga, beyaz öz, koyu kenar, yanıp sönen kıvılcım.
const LIQUID_SHADER := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_always, shadows_disabled;

uniform vec4 tint : source_color = vec4(0.384, 0.545, 0.984, 1.0);
uniform vec4 core : source_color = vec4(0.90, 0.965, 1.0, 1.0);
uniform vec4 ink : source_color = vec4(0.204, 0.192, 0.42, 1.0);
uniform float flick = 1.0;
uniform float fade = 1.0;
uniform float near = 2.0;

varying vec3 lp;
varying vec3 wn;

float rh3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float rn3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(rh3(i), rh3(i + vec3(1, 0, 0)), f.x), mix(rh3(i + vec3(0, 1, 0)), rh3(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(rh3(i + vec3(0, 0, 1)), rh3(i + vec3(1, 0, 1)), f.x), mix(rh3(i + vec3(0, 1, 1)), rh3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	lp = VERTEX * length(MODEL_MATRIX[0].xyz);
	wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float fr = 1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	float ust = dot(normalize(wn), normalize(vec3(0.35, 0.9, 0.25))) * 0.5 + 0.5;
	float n = rn3(lp * 2.2 + vec3(0.0, -TIME * 1.8, TIME * 2.6));
	float n2 = rn3(lp * 5.0 + vec3(TIME * 1.1, 0.0, TIME * 4.0));
	vec3 c = mix(ink.rgb, tint.rgb, smoothstep(0.22, 0.72, ust * 0.62 + n * 0.45));
	c = mix(c, core.rgb, smoothstep(0.66, 0.98, ust * 0.62 + n * 0.22 + n2 * 0.30));
	float v = abs(rn3(lp * 2.6 + vec3(TIME * 1.7, floor(TIME * 11.0) * 3.1, 0.0)) - 0.5);
	float dam = (1.0 - hd_sm(0.008, 0.05, v)) * smoothstep(0.42, 0.66, rn3(lp * 1.3 + vec3(0.0, TIME * 3.0, 9.0)));
	c = mix(c, vec3(1.35, 1.5, 1.7), dam * flick);
	c += tint.rgb * pow(fr, 3.0) * 0.55;
	ALBEDO = c * COLOR.rgb;
	ALPHA = clamp(mix(tint.a, 1.0, max(dam * flick, pow(fr, 2.0) * 0.8)) * COLOR.a * fade * smoothstep(near * 0.4, near, length(VERTEX)), 0.0, 1.0);
}
"""

## RANTON cel bulut: iki ton (üst açık / alt koyu), içten şimşekle aydınlanan alt yüz (glow), kameraya yakın söner.
const CLOUD_SHADER := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;

uniform vec4 tint : source_color = vec4(0.36, 0.40, 0.66, 1.0);
uniform vec4 dark : source_color = vec4(0.12, 0.11, 0.27, 1.0);
uniform vec4 glow_col : source_color = vec4(0.62, 0.76, 1.0, 1.0);
uniform float glow = 0.0;
uniform float fade = 1.0;
uniform float near = 3.0;
uniform float kabar = 0.30;
uniform float olcek = 0.9;
uniform vec4 cep0 = vec4(0.0);     // ışık cepleri: dünya konumu + güç
uniform vec4 cep1 = vec4(0.0);
uniform vec4 cep2 = vec4(0.0);
uniform vec4 cep3 = vec4(0.0);

varying vec3 wn;
varying vec3 wp;

float rh3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float rn3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(rh3(i), rh3(i + vec3(1, 0, 0)), f.x), mix(rh3(i + vec3(0, 1, 0)), rh3(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(rh3(i + vec3(0, 0, 1)), rh3(i + vec3(1, 0, 1)), f.x), mix(rh3(i + vec3(0, 1, 1)), rh3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

float cep(vec4 q, vec3 p) { return q.w * exp(-dot(p - q.xyz, p - q.xyz) * 0.32); }

void vertex() {
	vec3 w0 = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float n = rn3(w0 * olcek + vec3(TIME * 0.25, -TIME * 0.18, 0.0)) * 0.65 + rn3(w0 * olcek * 2.3 + vec3(0.0, TIME * 0.3, 0.0)) * 0.35;
	VERTEX += NORMAL * (n - 0.45) * kabar;
	wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float n = rn3(wp * olcek * 1.5 + vec3(TIME * 0.22, 0.0, -TIME * 0.15));
	float n2 = rn3(wp * olcek * 3.6 - vec3(0.0, TIME * 0.35, 0.0));
	float l = dot(normalize(wn), normalize(vec3(0.3, 1.0, 0.2))) * 0.5 + 0.5;
	vec3 c = mix(dark.rgb, tint.rgb, smoothstep(0.32, 0.98, l * 0.75 + n * 0.32 + n2 * 0.12));
	float g = glow * 0.55 * (0.25 + 0.75 * smoothstep(0.55, 0.15, l)) * smoothstep(0.25, 0.75, n) + cep(cep0, wp) + cep(cep1, wp) + cep(cep2, wp) + cep(cep3, wp);
	c = mix(c, glow_col.rgb * 1.35, clamp(g, 0.0, 1.0));
	float fc = clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	float a = smoothstep(0.06, 0.62, fc + (n2 - 0.5) * 0.55 + (n - 0.5) * 0.3);
	ALBEDO = c;
	ALPHA = clamp(a * 0.96 * tint.a * fade * smoothstep(near * 0.4, near, length(VERTEX)), 0.0, 1.0);
}
"""

## Koyu cel kontur (ters kabuk) — bulut ve kaya için
const INK_SHADER := """
shader_type spatial;
render_mode unshaded, cull_front, depth_draw_always, shadows_disabled;

uniform vec4 ink : source_color = vec4(0.04, 0.05, 0.08, 1.0);
uniform float width = 0.04;
uniform float fade = 1.0;
uniform float near = 3.0;

void vertex() {
	VERTEX += NORMAL * width;
}

void fragment() {
	ALBEDO = ink.rgb;
	ALPHA = clamp(ink.a * fade * smoothstep(near * 0.4, near, length(VERTEX)), 0.0, 1.0);
}
"""

## Toplamalı ışıma (kıvılcım, halka, çekirdek); soft > 0: kenara doğru söner (küre ışıma)
const GLOW_SHADER := """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec4 tint : source_color = vec4(1.0);
uniform float soft = 0.0;
uniform float fade = 1.0;
uniform float near = 2.0;

void fragment() {
	float fc = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float a = tint.a * COLOR.a * fade * mix(1.0, pow(fc, 1.6), soft);
	ALBEDO = tint.rgb * COLOR.rgb;
	ALPHA = clamp(a * smoothstep(near * 0.4, near, length(VERTEX)), 0.0, 1.0);
}
"""

## Zemin izi (yatay disk, UV): genişleyen halkalar, isteğe bağlı yanık yıldız ışınları, ortada leke.
const RIPPLE_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec4 tint : source_color = vec4(0.384, 0.545, 0.984, 1.0);
uniform vec4 ink : source_color = vec4(0.204, 0.192, 0.42, 1.0);
uniform vec4 hi_col : source_color = vec4(1.0);
uniform float prog = 0.5;
uniform float rings = 2.0;
uniform float rays = 0.0;
uniform float pool_a = 0.35;
uniform float pool_r = 0.35;
uniform float seed = 0.0;
uniform float fade = 1.0;
uniform float near = 2.0;

float rh3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float rn3(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(rh3(i), rh3(i + vec3(1, 0, 0)), f.x), mix(rh3(i + vec3(0, 1, 0)), rh3(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(rh3(i + vec3(0, 0, 1)), rh3(i + vec3(1, 0, 1)), f.x), mix(rh3(i + vec3(0, 1, 1)), rh3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	float d = length(q);
	float n = rn3(vec3(q * 3.2, seed + TIME * 0.6));
	float n2 = rn3(vec3(q * 9.0, seed * 2.0 - TIME));
	float dd = d + (n - 0.5) * 0.05;
	float kuv = 0.0;
	for (int i = 0; i < 3; i++) {
		if (float(i) < rings) {
			float pr = prog * (1.0 - float(i) * 0.3);
			float x = (dd - pr) / (dd > pr ? 0.045 : 0.13);
			kuv = max(kuv, exp(-x * x) * (1.0 - float(i) * 0.28) * mix(0.45, 1.0, smoothstep(0.2, 0.75, n2 * 0.5 + n * 0.5)));
		}
	}
	vec3 c = mix(ink.rgb, tint.rgb, smoothstep(0.0, 0.45, kuv));
	c = mix(c, hi_col.rgb * 1.3, smoothstep(0.62, 0.98, kuv));
	float a = smoothstep(0.02, 0.55, kuv);
	if (rays > 0.0) {
		float ang = atan(q.y, q.x) + (n - 0.5) * 0.5;
		float sr = pow(abs(cos(ang * rays * 0.5 + seed)), 22.0) * smoothstep(prog, prog * 0.15, d);
		c = mix(c, ink.rgb, smoothstep(0.1, 0.5, sr) * (1.0 - a));
		a = max(a, smoothstep(0.08, 0.6, sr) * 0.8);
	}
	float pool = smoothstep(prog * pool_r * 1.5, prog * pool_r * 0.3, dd) * pool_a;
	c = mix(mix(ink.rgb, tint.rgb, n), c, clamp(a / max(a + pool, 0.001), 0.0, 1.0));
	a = max(a, pool);
	ALBEDO = c;
	ALPHA = clamp(a * fade * hd_sm(1.0, 0.9, d) * smoothstep(near * 0.4, near, length(VERTEX)), 0.0, 1.0);
}
"""

## Kalem çizgi: baştan sona aynı ince beyaz öz; parlaklık yalnız iki uçta yükselir
const SEN_SHADER := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
uniform float boy = 1.0;
uniform float ince = 1.0;
varying float y;
varying float L;
void vertex() {
	y = VERTEX.y * 0.5 + 0.5;
	L = length(MODEL_MATRIX[1].xyz) * 2.0;
	VERTEX.xz *= ince;
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

void fragment() {
	float ke_k = 1.0;
	ke_k *= ke_ad(y, boy); if (ke_k <= 0.004) { discard; }
	float uc = min(y, boy - y) * L;
	float parlak = exp(-uc * 7.0);
	float fc = clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	vec3 c = mix(vec3(0.127, 0.271, 0.341), vec3(0.72, 0.95, 1.0), smoothstep(0.05, 0.40, fc));
	c = mix(c, vec3(1.0, 1.0, 0.94), smoothstep(0.35, 0.75, fc));
	ALBEDO = c * (1.0 + parlak * 2.2);
	ALPHA = 0.98;
	ALPHA *= ke_k;
}
"""

## JINTON kabuğu: yarı saydam beden + keskin parlak kenarlar + kayan halka çizgileri; glow = içten dolan beyaz-sıcak ışık.
## kind: 0 küp, 1 küre, 2 koni (Y ekseni boyunca, uç +Y), 3 silindir. half_ext: mesh'in yerel yarı boyu.
const JIN_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

uniform int kind = 0;               // 0 küp / prizma, 1 küre, 2 koni (uç +Y), 3 silindir
uniform vec3 half_ext = vec3(0.5);
uniform float edge_w = 0.035;
uniform float kose = 1.0;           // köşeler sırayla belirir, sonra kenarlar kapanır
uniform float yuz = 1.0;            // saydam yüzler
uniform float glow = 0.0;           // iç hacmin dolması
uniform float kesit = -2.0;         // silindirde inen üst kesit
uniform float fade = 1.0;
uniform float near = 3.0;

varying vec3 lp;
varying vec3 ln;
varying vec3 hs;

void vertex() {
	lp = VERTEX;
	ln = NORMAL;
	hs = half_ext * vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz));
}

float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	vec3 q = lp / half_ext;
	float fr = 1.0 - clamp(abs(dot(normalize(NORMAL), VIEW)), 0.0, 1.0);
	float rad = length(q.xz);
	float en = max(min(hs.x, min(hs.y, hs.z)), 0.02);
	float w = clamp(en * edge_w, 0.012, 0.09);
	w = max(w, fwidth(lp.x + lp.y + lp.z) * length(hs / half_ext) * 0.5);
	float d = 100.0;
	float cizgi = 0.0;
	float gor = 1.0;
	float u = 0.5;
	if (kind == 0) {
		vec3 ds = (1.0 - abs(q)) * hs;
		float a1 = min(ds.x, min(ds.y, ds.z));
		float a3 = max(ds.x, max(ds.y, ds.z));
		d = ds.x + ds.y + ds.z - a1 - a3;       // yüzde en yakın kenara uzaklık
		float no = ke_ad(0.0, q.x) + 2.0 * ke_ad(0.0, q.z) + 4.0 * ke_ad(0.0, q.y);
		float acik = clamp(kose * 9.0 - no, 0.0, 1.0);
		gor = 1.0 - smoothstep(acik * 1.05 - 0.05, acik * 1.05 + 0.01, a3 / max(hs.x, max(hs.y, hs.z)));
	} else if (kind == 1) {
		cizgi = hd_sm(0.86, 0.95, fr);
	} else {
		bool kapak = abs(normalize(ln).y) > 0.98;
		d = kapak ? (1.0 - rad) * min(hs.x, hs.z) : (1.0 - abs(q.y)) * hs.y;
		if (kind == 2) {
			d = kapak ? d : (1.0 + q.y) * hs.y;
			u = (1.0 - q.y) * 0.5;
		}
		cizgi = kapak ? 0.0 : hd_sm(0.90, 0.98, fr);
	}
	cizgi = max(cizgi, 1.0 - smoothstep(w * 0.55, w * 1.25, d));
	float hale = max(1.0 - smoothstep(0.0, w * 7.0, d), smoothstep(0.45, 1.0, fr) * (kind == 0 ? 0.35 : 0.9));
	float dolu = glow;
	if (kind == 2) {
		dolu = 1.0 - smoothstep(glow * 1.15 - 0.16, glow * 1.15 + 0.001, u);   // ışık dar uçtan ağza yürür
	}
	float ust = 1.0;
	if (kesit > -1.5) {
		float kd = abs(q.y - kesit) * hs.y;
		bool yan = abs(normalize(ln).y) < 0.98;
		cizgi = max(cizgi, yan ? 1.0 - smoothstep(0.08, 0.30, kd) : 0.0);
		hale = max(hale, yan ? 1.0 - smoothstep(0.0, 1.8, kd) : 0.0);
		ust = mix(0.25, 1.0, smoothstep(kesit - 0.02, kesit + 0.02, q.y));
	}
	vec3 koyu = vec3(0.127, 0.271, 0.341);
	vec3 orta = vec3(0.584, 0.913, 1.0);
	vec3 ak = vec3(1.0, 1.0, 0.94);
	vec3 c = mix(orta, koyu, clamp(hale, 0.0, 1.0) * 0.85);
	float a = yuz * ust * (0.09 + 0.34 * hale);
	// dolan hacim düz kâğıt değil: ortası akkor, kenara doğru camgöbeği derinlik, içinde yavaş kayan ışık damarları
	float ort = kind == 0 ? smoothstep(0.0, 0.85, d / en) : 1.0 - smoothstep(0.25, 1.0, fr);
	float dam = 0.5 + 0.5 * sin(q.x * 5.0 + sin(q.y * 4.0 + TIME * 2.0) * 1.6 + q.z * 4.0 - TIME * 1.5);
	vec3 icr = mix(vec3(0.30, 0.66, 0.80), vec3(1.35, 1.45, 1.40), clamp(ort * 0.85 + dam * 0.25, 0.0, 1.0));
	c = mix(c, icr, clamp(dolu, 0.0, 1.0) * 0.94);
	a = max(a, dolu * mix(0.42, 0.82, clamp(ort + dam * 0.2, 0.0, 1.0)));
	float cz = cizgi * gor * (kind == 0 ? 1.0 : mix(0.0, 1.0, kose));
	c = mix(c, ak, cz);
	a = max(a, cz * 0.97);
	ALBEDO = c;
	ALPHA = clamp(a * fade * smoothstep(near * 0.4, near, length(VERTEX)), 0.0, 1.0);
}
"""


# ================================================================== malzeme yardımcıları
static func _shader(key: String, code: String) -> Shader:
	var k := "sh:" + key
	if not _sh.has(k):
		var s := Shader.new()
		s.code = Game.sh(code)
		_sh[k] = s
	return _sh[k]


static func _mat(key: String, code: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = _shader(key, code)
	return m


static func set_fade(m: Material, v: float) -> void:
	var q := m
	while q != null:
		if q is ShaderMaterial:
			(q as ShaderMaterial).set_shader_parameter("fade", v)
		q = q.next_pass


## delay sonra dur sürede söner, sonra silinir
static func _fade_out(n, m: Material, delay: float, dur: float) -> void:
	if n == null or not is_instance_valid(n) or not n.is_inside_tree():
		return
	var tw: Tween = n.create_tween()
	if delay > 0.0:
		tw.tween_interval(delay)
	var f := func(v: float) -> void:
		set_fade(m, v)
	tw.tween_method(f, 1.0, 0.0, maxf(dur, 0.01))
	tw.tween_callback(n.queue_free)


static func _beam_mat(L: float, tint := RAN_TEAL, flow := 3.0) -> ShaderMaterial:
	var m := _mat("beam", BEAM_SHADER)
	m.set_shader_parameter("tint", tint)
	m.set_shader_parameter("core", RAN_CORE)
	m.set_shader_parameter("ink", RAN_DEEP)
	m.set_shader_parameter("len_m", L)
	m.set_shader_parameter("flow", flow)
	m.set_shader_parameter("seed", randf() * 40.0)
	return m


static func _liquid_mat(flick := 1.0) -> ShaderMaterial:
	var m := _mat("liquid", LIQUID_SHADER)
	m.set_shader_parameter("tint", RAN_TEAL)
	m.set_shader_parameter("core", RAN_CORE)
	m.set_shader_parameter("ink", RAN_DEEP)
	m.set_shader_parameter("flick", flick)
	return m


static func _cloud_mat(light: Color, dark: Color, outline: float) -> ShaderMaterial:
	var m := _mat("cloud", CLOUD_SHADER)
	m.set_shader_parameter("tint", light)
	m.set_shader_parameter("dark", dark)
	m.set_shader_parameter("glow_col", RAN_LIGHT)
	m.set_shader_parameter("kabar", 0.30 if outline >= 0.0 else 0.10)   # eksi: ince bulut şeridi
	return m


static func _glow_mat(col: Color, soft := 0.0, near := 2.0) -> ShaderMaterial:
	var m := _mat("glow", GLOW_SHADER)
	m.set_shader_parameter("tint", col)
	m.set_shader_parameter("soft", soft)
	m.set_shader_parameter("near", near)
	return m


static func _ripple_mat(tint: Color, ink: Color, rings := 2.0, rays := 0.0) -> ShaderMaterial:
	var m := _mat("ripple", RIPPLE_SHADER)
	m.set_shader_parameter("tint", tint)
	m.set_shader_parameter("ink", ink)
	m.set_shader_parameter("rings", rings)
	m.set_shader_parameter("rays", rays)
	m.set_shader_parameter("seed", randf() * 6.0)
	return m


static func _jin_mat(kind: int, half: Vector3, lines := 5.0, edge_w := 0.035) -> ShaderMaterial:
	var m := _mat("jin", JIN_SHADER)
	m.set_shader_parameter("kind", kind)
	m.set_shader_parameter("half_ext", half)
	m.set_shader_parameter("body", JIN_BODY)
	m.set_shader_parameter("edge", JIN_EDGE)
	m.set_shader_parameter("hot", JIN_HOT)
	m.set_shader_parameter("lines", lines)
	m.set_shader_parameter("edge_w", edge_w)
	return m


static func _mote_mat() -> StandardMaterial3D:
	var k := "mat:mote"
	if not _mc.has(k):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.vertex_color_use_as_albedo = true
		m.albedo_color = Color(1, 1, 1, 1)
		_mc[k] = m
	return _mc[k]


static func _stone_mat() -> Material:
	var k := "mat:stone"
	if not _mc.has(k):
		_mc[k] = Props.toon()
	return _mc[k]


static func _flat_mat(col: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = col
	m.vertex_color_use_as_albedo = true
	if col.a < 1.0:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	return m


# ================================================================== düğüm / geometri yapı taşları
static func _put(pj: PathJutsu, n: Node3D, pos: Vector3, parent: Node = null) -> Node3D:
	(parent if parent else pj.get_tree().current_scene).add_child(n)
	n.global_position = pos
	return n


static func _mi(mesh: Mesh, m: Material) -> MeshInstance3D:
	var x := MeshInstance3D.new()
	x.mesh = mesh
	x.material_override = m
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return x


static func _light(pj: PathJutsu, pos: Vector3, col: Color, energy: float, rng: float, dur: float) -> void:
	var l := OmniLight3D.new()
	l.light_color = col
	l.light_energy = energy
	l.omni_range = rng
	l.shadow_enabled = false
	_put(pj, l, pos)
	var tw := l.create_tween()
	tw.tween_property(l, "light_energy", 0.0, maxf(dur, 0.05)).set_ease(Tween.EASE_IN)
	tw.tween_callback(l.queue_free)


static func _cached(key: String, fn: Callable) -> Mesh:
	var k := "mesh:" + key
	if not _mc.has(k):
		_mc[k] = fn.call()
	return _mc[k]


static func _basis_y(d: Vector3) -> Basis:
	var y := d.normalized()
	var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized()
	var z := x.cross(y)
	return Basis(x, y, z)


## a→b arası birim silindir dönüşümü (w: çap)
static func _seg_xf(a: Vector3, b: Vector3, w: float) -> Transform3D:
	var d := b - a
	var L := maxf(d.length(), 0.001)
	var y := d / L
	var x := y.cross(Vector3.UP if absf(y.y) < 0.95 else Vector3.RIGHT).normalized()
	var z := x.cross(y)
	return Transform3D(Basis(x * w, y * L, z * w), (a + b) * 0.5)


static func _poly_len(pts: Array) -> float:
	var L := 0.0
	for i in pts.size() - 1:
		L += (pts[i + 1] as Vector3).distance_to(pts[i])
	return maxf(L, 0.01)


## Tüp: pts boyunca halkalar (paralel taşımalı çerçeve — dikey ışında burulma yok). UV.x boy, UV.y çevre.
## r0 → r1 boyunca incelir; uçlarda taper oranında sivrilir.
static func _tube(pts: Array, r0: float, r1: float, sides := 16, taper := 0.08, son := 0.0) -> ArrayMesh:

	sides = maxi(sides, 14) if sides >= 6 else sides   # yakından köşeli durmasın (3-5 kenar: bilerek köşeli iğne / kristal)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := pts.size()
	var t0: Vector3 = (pts[1] - pts[0])
	if t0.length() < 0.0001:
		t0 = Vector3.FORWARD
	t0 = t0.normalized()
	var sx := t0.cross(Vector3.UP if absf(t0.y) < 0.95 else Vector3.RIGHT).normalized()
	for i in n:
		var p: Vector3 = pts[i]
		var tn: Vector3 = (pts[mini(i + 1, n - 1)] - pts[maxi(i - 1, 0)])
		if tn.length() < 0.0001:
			tn = t0
		tn = tn.normalized()
		sx = (sx - tn * sx.dot(tn))
		if sx.length() < 0.001:
			sx = tn.cross(Vector3.RIGHT)
		sx = sx.normalized()
		var sy := tn.cross(sx).normalized()
		var u := float(i) / float(n - 1)
		var rr := lerpf(r0, r1, u) * clampf(minf(u, 1.0 - u) / maxf(taper, 0.001), 0.2, 1.0) * (1.0 - son * smoothstep(0.62, 0.95, u))
		for s in sides + 1:
			var a := TAU * float(s) / float(sides)
			var nrm := sx * cos(a) + sy * sin(a)
			st.set_uv(Vector2(u, float(s) / float(sides)))
			st.set_normal(nrm)
			st.add_vertex(p + nrm * rr)
	var ring := sides + 1
	for i in n - 1:
		for s in sides:
			var a0 := i * ring + s
			var b0 := a0 + ring
			st.add_index(a0)
			st.add_index(b0)
			st.add_index(a0 + 1)
			st.add_index(a0 + 1)
			st.add_index(b0)
			st.add_index(b0 + 1)
	return st.commit()


static func _bez(a: Vector3, m: Vector3, b: Vector3, n: int) -> Array:
	var pts := []
	for i in n:
		var f := float(i) / float(n - 1)
		pts.append(a.lerp(m, f).lerp(m.lerp(b, f), f))
	return pts


## Su gibi kıvrılan eğri: bezier + uçlarda sönen iki eksenli yılankavi salınım
static func _liquid_curve(a: Vector3, m: Vector3, b: Vector3, n: int, wob: float, phase: float) -> Array:
	var pts := []
	var d := b - a
	var sd := d.cross(Vector3.UP)
	if sd.length() < 0.01:
		sd = Vector3.RIGHT
	sd = sd.normalized()
	var up := sd.cross(d).normalized()
	for i in n:
		var f := float(i) / float(n - 1)
		var p := a.lerp(m, f).lerp(m.lerp(b, f), f)
		var env := sin(PI * f)
		p += (sd * sin(f * TAU * 1.5 + phase) + up * cos(f * TAU + phase * 0.7) * 0.6) * wob * env
		pts.append(p)
	return pts


## Zikzak şimşek noktaları
static func _zig(a: Vector3, b: Vector3, segs: int, jit: float) -> Array:
	var pts := [a]
	for i in range(1, segs):
		var f := float(i) / float(segs)
		pts.append(a.lerp(b, f) + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * jit)
	pts.append(b)
	return pts


static func _add_bolt(b: MB, pts: Array, w: float) -> void:
	var n := pts.size() - 1
	for i in n:
		var g := w * (1.0 - 0.75 * float(i) / float(n))   # uca doğru incelir
		b.add_xf("cyl", _seg_xf(pts[i], pts[i + 1], g * 3.0), Color(RAN_SPARK, 0.55), 6)
		b.add_xf("cyl", _seg_xf(pts[i], pts[i + 1], g), Color(1, 1, 1), 5)


## Genel parçacık salıcı (kendi ayarları): tek seferlik patlama
static func _spray(pj: PathJutsu, pos: Vector3, mesh: Mesh, m: Material, n: int, life: float, o := {}) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.mesh = mesh
	p.material_override = m
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.amount = maxi(1, n)
	p.lifetime = life
	p.one_shot = bool(o.get("one_shot", true))
	p.explosiveness = float(o.get("expl", 0.9))
	p.local_coords = false
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = float(o.get("r", 0.3))
	var dv: Vector3 = o.get("dir", Vector3.UP)
	p.direction = dv.normalized() if dv.length() > 0.001 else Vector3.UP
	p.spread = float(o.get("spread", 180.0))
	p.initial_velocity_min = float(o.get("vmin", 1.0))
	p.initial_velocity_max = float(o.get("vmax", 3.0))
	p.gravity = o.get("g", Vector3(0, -6, 0))
	p.damping_min = float(o.get("damp", 0.0))
	p.damping_max = float(o.get("damp", 0.0))
	p.radial_accel_min = float(o.get("radial", 0.0))
	p.radial_accel_max = float(o.get("radial", 0.0))
	p.scale_amount_min = float(o.get("smin", 0.7))
	p.scale_amount_max = float(o.get("smax", 1.3))
	if o.get("align", false):
		p.particle_flag_align_y = true
	else:
		p.particle_flag_rotate_y = true
		p.angle_min = 0.0
		p.angle_max = 360.0
		var sp := float(o.get("spin", 90.0))
		p.angular_velocity_min = -sp
		p.angular_velocity_max = sp
	var g := Gradient.new()
	var c0: Color = o.get("c0", Color(1, 1, 1, 1))
	var c1: Color = o.get("c1", Color(1, 1, 1, 0))
	g.set_color(0, c0)
	g.set_color(1, c1)
	g.add_point(float(o.get("hold", 0.6)), c0.lerp(c1, 0.25))
	p.color_ramp = g
	var cv := Curve.new()
	cv.add_point(Vector2(0.0, float(o.get("start_scale", 1.0))))
	cv.add_point(Vector2(1.0, float(o.get("end_scale", 0.4))))
	p.scale_amount_curve = cv
	var parent: Node = o.get("parent", null)
	_put(pj, p, pos, parent)
	p.emitting = true
	if p.one_shot:
		pj.free_after(life + 0.6, p)
	return p


# ================================================================== RANTON yapı taşları
static func _m_drop() -> Mesh:
	return _cached("drop", func():
		var b := MB.new()
		b.add("sphere", Vector3.ZERO, Vector3(0.12, 0.2, 0.12), Color.WHITE, Vector3.ZERO, 8)
		return b.build())


static func _m_puff() -> Mesh:
	return _cached("puff", func():
		var s := SphereMesh.new()
		s.radius = 0.5
		s.height = 1.0
		s.radial_segments = 24
		s.rings = 12
		return s)


static func _m_ring() -> Mesh:
	return _cached("ring", func():
		var t := TorusMesh.new()
		t.inner_radius = 0.46
		t.outer_radius = 0.5
		t.rings = 40
		t.ring_segments = 6
		return t)


static func _m_disc() -> Mesh:
	return _cached("disc", func():
		var p := PlaneMesh.new()
		p.size = Vector2(2, 2)
		return p)


static func _m_glow_ball() -> Mesh:
	return _cached("gball", func():
		var s := SphereMesh.new()
		s.radius = 0.5
		s.height = 1.0
		s.radial_segments = 16
		s.rings = 8
		return s)


## Sıvı-şimşek ışını: pts boyunca tüp; grow sürede baştan uca akar, hold kalır, out sürede kuyruktan çekilir.
static func _beam(pj: PathJutsu, pts: Array, r: float, grow: float, hold: float, out: float, o := {}) -> MeshInstance3D:
	var L := _poly_len(pts)
	var m := _beam_mat(L, o.get("tint", RAN_TEAL), float(o.get("flow", 3.0)))
	m.set_shader_parameter("near", float(o.get("near", 2.5)))
	var x := _mi(_tube(pts, r, float(o.get("r1", r)), int(o.get("sides", 8)), float(o.get("taper", 0.06)), float(o.get("son", 0.0))), m)
	m.set_shader_parameter("oz", float(o.get("oz", 0.90)))
	_put(pj, x, Vector3.ZERO)
	m.set_shader_parameter("head", 0.0 if grow > 0.0 else 1.0)
	var tw := x.create_tween()
	if grow > 0.0:
		var g := func(v: float) -> void:
			m.set_shader_parameter("head", v)
		tw.tween_method(g, 0.0, 1.0, grow).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_interval(maxf(hold, 0.0))
	var w := func(v: float) -> void:
		m.set_shader_parameter("tail", v)
		m.set_shader_parameter("fade", 1.0 - v * 0.5)
	tw.tween_method(w, 0.0, 1.0, maxf(out, 0.05)).set_ease(Tween.EASE_IN)
	tw.tween_callback(x.queue_free)
	return x


## Çatırdayan şimşek: src.call() → çapa noktaları; her 0.05 sn rastgele çapalardan reach boyunda zikzak çatlak + kol
static func _crackle(pj: PathJutsu, src: Callable, n: int, dur: float, w: float, reach: float) -> void:
	var m := _glow_mat(Color(1, 1, 1, 1), 0.0, 2.5)
	var x := _mi(ArrayMesh.new(), m)
	_put(pj, x, Vector3.ZERO)
	var x_kutu := [x]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var tick := func(_i: int, _k: float) -> void:
		var x_can = VFX.canli(x_kutu)
		if not is_instance_valid(x_can):
			return
		var anchors: Array = src.call()
		if anchors.is_empty():
			x_can.mesh = null
			return
		var b := MB.new()
		for j in n:
			if randf() < 0.35:
				continue
			var a: Vector3 = anchors[randi() % anchors.size()]
			var e := a + Vector3(randf_range(-1, 1), randf_range(-0.6, 0.6), randf_range(-1, 1)).normalized() * reach * randf_range(0.6, 1.0)
			var pts := _zig(a, e, 5, reach * 0.16)
			_add_bolt(b, pts, w)
			if randf() < 0.6:
				var k0: Vector3 = pts[2]
				_add_bolt(b, _zig(k0, k0 + (e - a).rotated(Vector3.UP, randf_range(-1.2, 1.2)) * 0.4, 3, reach * 0.08), w * 0.6)
		x_can.mesh = b.build()
	var x_kutu2 := [x]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var done := func() -> void:
		var x_can = VFX.canli(x_kutu2)
		if is_instance_valid(x_can):
			x_can.queue_free()
	pj.every(dur, 0.05, tick, done)


## Tek parlak zikzak şimşek (kısa ömür) — a'dan b'ye, dallı
static func _bolt(pj: PathJutsu, a: Vector3, b: Vector3, w: float, life: float) -> void:
	var mb := MB.new()
	var pts := _zig(a, b, 7, a.distance_to(b) * 0.07)
	_add_bolt(mb, pts, w)
	for j in 2:
		var k0: Vector3 = pts[2 + j * 2]
		_add_bolt(mb, _zig(k0, k0 + (b - a).normalized().rotated(Vector3.UP, randf_range(-1.4, 1.4)) * a.distance_to(b) * 0.25 + Vector3.UP * randf_range(-0.5, 0.5), 3, 0.3), w * 0.55)
	var m := _glow_mat(Color(1, 1, 1, 1), 0.0, 2.5)
	var x := _mi(mb.build(), m)
	_put(pj, x, Vector3.ZERO)
	_fade_out(x, m, life * 0.4, life * 0.6)


## Islak zemin halkası (ve isteğe bağlı yanık yıldız)
static func _ripple(pj: PathJutsu, pos: Vector3, r: float, dur: float, o := {}) -> MeshInstance3D:
	var m := _ripple_mat(o.get("tint", RAN_TEAL), o.get("ink", RAN_DEEP), float(o.get("rings", 2.0)), float(o.get("rays", 0.0)))
	m.set_shader_parameter("pool_a", float(o.get("pool", 0.3)))
	m.set_shader_parameter("hi_col", o.get("hi", Color(1, 1, 1)))
	var x := _mi(_m_disc(), m)
	_put(pj, x, pos + Vector3.UP * float(o.get("lift", 0.05)))
	x.scale = Vector3.ONE * r
	var tw := x.create_tween()
	var pf := func(v: float) -> void:
		m.set_shader_parameter("prog", v)
	tw.tween_method(pf, float(o.get("p0", 0.12)), float(o.get("p1", 0.95)), dur * 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	var ff := func(v: float) -> void:
		m.set_shader_parameter("fade", v)
	tw.tween_method(ff, 1.0, 0.0, dur * 0.45)
	tw.tween_callback(x.queue_free)
	return x


## Sıvı damla sıçraması
static func _droplets(pj: PathJutsu, pos: Vector3, n: int, vmin: float, vmax: float, dir := Vector3.UP, spread := 70.0) -> void:
	var m := _liquid_mat(0.0)
	_spray(pj, pos, _m_drop(), m, n, 0.7, {"r": 0.25, "dir": dir, "spread": spread, "vmin": vmin, "vmax": vmax, "g": Vector3(0, -16, 0),
		"align": true, "smin": 0.7, "smax": 1.5, "end_scale": 0.3, "c0": Color(1, 1, 1, 1), "c1": Color(1, 1, 1, 0)})


## Yatık parlak halka (ref: Reizā Sākasu'da ellerin çevresindeki elips halka) — axis halkanın normali
static func _halo(pj: PathJutsu, pos: Vector3, axis: Vector3, r: float, dur: float, squash := 0.55) -> void:
	var m := _glow_mat(Color(0.66, 0.78, 1.0, 0.8), 0.0, 2.0)
	var x := _mi(_m_ring(), m)
	_put(pj, x, pos)
	x.global_basis = _basis_y(axis)
	x.scale = Vector3(r * 0.4, 1.0, r * 0.4 * squash)
	var tw := x.create_tween()
	tw.tween_property(x, "scale", Vector3(r * 2.0, 1.0, r * 2.0 * squash), dur).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	_fade_out(x, m, dur * 0.4, dur * 0.6)


## Elde sıvı-şimşek topağı: bone_attach'e eklenir (ağaca girdikten sonra canlandırılır), life sonra silinir
static func _attach_orb(pj: PathJutsu, c: Node3D, side: String, r: float, life: float) -> void:
	var ba := pj.bone_attach(c, side)
	if ba == null:
		return
	var root := Node3D.new()
	ba.add_child(root)
	var body := _mi(_m_glow_ball(), _liquid_mat())
	body.scale = Vector3.ONE * r
	root.add_child(body)
	var halo := _mi(_m_glow_ball(), _glow_mat(Color(0.42, 0.55, 1.0, 0.55), 1.0, 1.5))
	halo.scale = Vector3.ONE * r * 2.0
	root.add_child(halo)
	for k in 3:
		var ring := _mi(_m_ring(), _glow_mat(Color(0.8, 1.0, 1.0, 0.8), 0.0, 1.5))
		ring.scale = Vector3.ONE * r * (1.2 + k * 0.25)
		ring.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		root.add_child(ring)
		var tw := Game.safe_loops(ring.create_tween(), int(life / (0.35 + k * 0.1)) + 1)
		tw.tween_property(ring, "rotation:y", ring.rotation.y + TAU, 0.35 + k * 0.1).from(ring.rotation.y)
	var pt := Game.safe_loops(body.create_tween(), int(life / 0.14) + 1)
	pt.tween_property(body, "scale", Vector3.ONE * r * 1.2, 0.07)
	pt.tween_property(body, "scale", Vector3.ONE * r * 0.9, 0.07)
	pj.free_after(life, ba)


## Cel bulut kümesi: offs (yerel konum) / sizes; ortak malzeme meta "mat"
static func _cloud(pj: PathJutsu, pos: Vector3, offs: Array, sizes: Array, light: Color, dark: Color, outline: float, near := 3.0) -> Node3D:
	var root := Node3D.new()
	_put(pj, root, pos)
	var m := _cloud_mat(light, dark, outline)
	m.set_shader_parameter("near", near)
	if m.next_pass:
		(m.next_pass as ShaderMaterial).set_shader_parameter("near", near)
	root.set_meta("mat", m)
	var puffs := []
	for i in offs.size():
		var x := _mi(_m_puff(), m)
		root.add_child(x)
		x.position = offs[i]
		var s: float = sizes[i]
		x.scale = Vector3.ONE * s * 0.15
		x.set_meta("s", s)
		var tw := x.create_tween()
		tw.tween_interval(randf() * 0.25)
		tw.tween_property(x, "scale", Vector3(s, s * 0.82, s), randf_range(0.3, 0.55)).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		puffs.append(x)
	root.set_meta("puffs", puffs)
	return root


## Bulut içi şimşek ışığı: alt yüz camgöbeği parlar, sönümlenir
static func _cloud_flash(root, amt: float) -> void:
	if root == null or not is_instance_valid(root):
		return
	var m: ShaderMaterial = root.get_meta("mat")
	var tw: Tween = root.create_tween()
	var gf := func(v: float) -> void:
		m.set_shader_parameter("glow", v)
	tw.tween_method(gf, amt, 0.0, 0.25)


## Bulut kabarması: her puf kendi evresinde nefes alır
static func _cloud_breathe(root, t: float) -> void:
	if root == null or not is_instance_valid(root):
		return
	var puffs: Array = root.get_meta("puffs")
	for i in puffs.size():
		var x: MeshInstance3D = puffs[i] if is_instance_valid(puffs[i]) else null
		if is_instance_valid(x):
			var s: float = x.get_meta("s")
			var w := 1.0 + 0.06 * sin(t * 2.3 + i * 1.7)
			x.scale = x.scale.lerp(Vector3(s * w, s * 0.82 * w, s * w), 0.25)


static func _cloud_end(root, dur: float) -> void:
	if root == null or not is_instance_valid(root):
		return
	var m: ShaderMaterial = root.get_meta("mat")
	var tw: Tween = root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(root, "scale", Vector3(1.15, 0.6, 1.15), dur)
	var ff := func(v: float) -> void:
		set_fade(m, v)
	tw.tween_method(ff, 1.0, 0.0, dur)
	tw.chain().tween_callback(root.queue_free)


static func _ellipsoid_offsets(n: int, rx: float, ry: float, rz: float, smin: float, smax: float) -> Array:
	var offs := []
	var sizes := []
	for i in n:
		var a := randf() * TAU
		var rr := sqrt(randf()) if i > 0 else 0.0
		offs.append(Vector3(cos(a) * rx * rr, randf_range(-ry, ry) * (1.0 - rr * 0.5), sin(a) * rz * rr))
		sizes.append(randf_range(smin, smax) * (1.0 - rr * 0.35))
	return [offs, sizes]


## Bulutta ışık cebi yakar (no 0..3): o yer içten aydınlanıp söner
static func _cep(root, no: int, yer: Vector3, guc: float, sure: float) -> void:
	if root == null or not is_instance_valid(root):
		return
	var m: ShaderMaterial = root.get_meta("mat")
	var tw: Tween = root.create_tween()
	var f := func(v: float) -> void:
		m.set_shader_parameter("cep%d" % no, Vector4(yer.x, yer.y, yer.z, v))
	tw.tween_method(f, guc, guc * 0.35, sure * 0.25)
	tw.tween_method(f, guc * 0.8, 0.0, sure * 0.75)


## İki elin önünde tek parlak düğüm: elleri izler, sönerek kapanır
static func _dugum(pj: PathJutsu, c: Node3D, r: float, life: float) -> Node3D:
	var root := Node3D.new()
	var yer := func(k) -> Vector3:
		return (pj.hand_pos(k, true) + pj.hand_pos(k, false)) * 0.5 + k.face_dir() * 0.32
	_put(pj, root, yer.call(c))
	var oz := _mi(_m_glow_ball(), _liquid_mat())
	oz.scale = Vector3.ONE * r * 1.5
	root.add_child(oz)
	var hale := _mi(_m_glow_ball(), _glow_mat(Color(0.42, 0.55, 1.0, 0.6), 1.0, 1.5))
	hale.scale = Vector3.ONE * r * 4.6
	root.add_child(hale)
	var ak := _mi(_m_glow_ball(), _glow_mat(Color(1.2, 1.3, 1.5, 0.9), 1.0, 1.5))
	ak.scale = Vector3.ONE * r * 2.1
	root.add_child(ak)
	root.scale = Vector3.ONE * 0.05
	var tw := root.create_tween()
	tw.tween_property(root, "scale", Vector3.ONE, 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(maxf(life - 0.34, 0.05))
	tw.tween_property(root, "scale", Vector3.ONE * 0.03, 0.22).set_ease(Tween.EASE_IN)
	tw.tween_callback(root.queue_free)
	var kutu := [root, c]
	var izle := func(_i: int, _k: float) -> void:
		var x = VFX.canli([kutu[0]])
		var k = VFX.canli([kutu[1]])
		if is_instance_valid(x) and pj.live(k):
			x.global_position = yer.call(k)
	pj.every(life, 1.0 / 60.0, izle, Callable())
	return root


## Takip eden sıvı gövde/iz: mermi geçmişinden her kare tüp (baş kalın, kuyruk ince); mermi bitince kuyruktan çekilir
static func _follow_tube(pj: PathJutsu, pr: Projectile, r0: float, r1: float, n: int, off := Vector3.ZERO, flow := 4.0, sides := 16) -> void:

	sides = maxi(sides, 14) if sides >= 6 else sides   # yakından köşeli durmasın (3-5 kenar: bilerek köşeli iğne / kristal)
	var hist: Array = [pr.global_position + off]
	var m := _beam_mat(1.0, RAN_TEAL, flow)
	var x := _mi(ArrayMesh.new(), m)
	_put(pj, x, Vector3.ZERO)
	var wx = weakref(x)   # mermi / tüp silinince lambda yakalaması her karede hata basıyordu
	var wpr = weakref(pr)
	var tick := func(_i: int, _k: float) -> void:
		var x2 = wx.get_ref()
		var p2 = wpr.get_ref()
		if x2 == null or not is_instance_valid(x2):
			return
		if p2 != null and is_instance_valid(p2) and not p2.dead:
			hist.push_front(p2.global_position + off)
			if hist.size() > n:
				hist.pop_back()
		elif hist.size() > 0:
			hist.pop_back()
		if hist.size() < 3:
			x2.visible = false
			return
		x2.visible = true
		x2.mesh = _tube(hist, r0, r1, sides, 0.05)
		m.set_shader_parameter("len_m", _poly_len(hist))
	var done := func() -> void:
		var x2 = wx.get_ref()
		if x2 != null and is_instance_valid(x2):
			x2.queue_free()
	pj.every(pr.life + 0.6, 1.0 / 30.0, tick, done)


## Islak çatlak damarları (Ranton): koyu yarık + içinde parlayan camgöbeği damar
static func _ran_fissure(pj: PathJutsu, pos: Vector3, r: float, dur: float) -> void:
	var dk := MB.new()
	var gl := MB.new()
	for k in 7:
		var a := k * TAU / 7.0 + randf_range(-0.3, 0.3)
		var p0 := Vector3(cos(a), 0, sin(a)) * 0.4
		var pts := [p0]
		var cur := p0
		var ang := a
		for s in 4:
			ang += randf_range(-0.45, 0.45)
			cur = cur + Vector3(cos(ang), 0, sin(ang)) * r * randf_range(0.16, 0.26)
			pts.append(cur)
		for i in pts.size() - 1:
			var w := 0.32 * (1.0 - float(i) / pts.size())
			var q0: Vector3 = pts[i]
			var q1: Vector3 = pts[i + 1]
			var xf := _seg_xf(q0, q1, w)
			dk.add_xf("box", Transform3D(xf.basis.scaled(Vector3(1, 0.08, 1)), xf.origin), STORM_INK)
			var xg := _seg_xf(q0 + Vector3.UP * 0.02, q1 + Vector3.UP * 0.02, w * 0.4)
			gl.add_xf("box", Transform3D(xg.basis.scaled(Vector3(1, 0.1, 1)), xg.origin), RAN_LIGHT)
	var dm := _flat_mat(Color(1, 1, 1, 0.92))
	var x := _mi(dk.build(), dm)
	_put(pj, x, pos + Vector3.UP * 0.04)
	var gm := _glow_mat(Color(1, 1, 1, 1), 0.0, 2.0)
	var y := _mi(gl.build(), gm)
	_put(pj, y, pos + Vector3.UP * 0.05)
	_fade_out(y, gm, dur * 0.3, dur * 0.5)
	var tw := x.create_tween()
	tw.tween_interval(dur * 0.6)
	tw.tween_property(dm, "albedo_color:a", 0.0, dur * 0.4)
	tw.tween_callback(x.queue_free)


# ================================================================== RANTON: Reizā Sākasu (Lazer Sirki)
## ref: Darui — avuçlarda parlak düğüm, çevresinde elips halka; bir düzine kalın ışın yelpaze gibi açılıp su gibi kıvrılarak
## ayrı hedeflere iner, yollarında ince dallar ayrılır; uçlarda ıslak sıçrama.
static func ranton_reiza_sakasu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	_dugum(pj, c, 0.17, 0.95)
	# --- c_ranton_reiza_sakasu (mekanik aynen)
	var list = pj.enemies_near(c, c.global_position, 35.0)
	pj.busy(c, 0.9)
	var hand: Vector3 = Jutsu._hand(c)
	var fwd_d: Vector3 = Jutsu._aim(c, t)
	var side_v := fwd_d.cross(Vector3.UP).normalized()
	for k in 12:
		var target = list[k % list.size()] if not list.is_empty() else null
		var end: Vector3 = (target.global_position + Vector3.UP * 1.0) if target else hand + (fwd_d + side_v * randf_range(-0.5, 0.5) + Vector3.UP * randf_range(-0.1, 0.3)).normalized() * 26.0
		# her ışın kendi yönüne açılır, kendi yarıçapıyla döner
		var ay := TAU * (k + 0.5) / 12.0
		var uz := clampf(hand.distance_to(end) / 14.0, 0.35, 1.5)
		var ilk: Vector3 = (fwd_d * (0.25 + 0.2 * (k % 3)) + side_v * cos(ay) + Vector3.UP * (sin(ay) * 0.55 + 0.42)).normalized()
		var acilim: float = [3.2, 7.4, 4.6, 9.0, 5.6][k % 5] * uz
		var son_y: Vector3 = side_v * cos(ay) * (0.5 + 0.35 * (k % 4)) + Vector3.UP * (0.3 + 0.5 * (k % 3))
		var tt = target
		var e2 := end
		var kk := k
		var fire := func() -> void:
			if not is_instance_valid(c):
				return
			var h0: Vector3 = Jutsu._hand(c)
			var p1: Vector3 = h0 + ilk * acilim
			var p2: Vector3 = e2 - fwd_d * minf(h0.distance_to(e2) * 0.3, 4.0) + son_y * uz * 2.0
			var pts := []
			for q in 34:
				var f := q / 33.0
				pts.append(h0 * pow(1.0 - f, 3.0) + p1 * 3.0 * f * pow(1.0 - f, 2.0) + p2 * 3.0 * f * f * (1.0 - f) + e2 * f * f * f)
			_beam(pj, pts, 0.10 + 0.03 * (kk % 3), 0.13, 0.2, 0.3, {"flow": 3.5, "son": 0.68})
			_droplets(pj, e2, 6, 3.0, 6.0, (h0 - e2).normalized() + Vector3.UP, 60.0)
			_ripple(pj, e2, 0.9, 0.5, {"rings": 1.0, "pool": 0.0, "lift": 0.0})
			_light(pj, e2, Color(0.6, 0.85, 1.0), 4.0, 8.0, 0.3)
			if tt and is_instance_valid(tt) and not tt.is_dead():
				tt.take_hit(pj.inf(c, "ranton_reiza_sakasu", 0.3, {"knock": 4.0, "kind": "heavy", "element": "ranton", "stun": 0.4}))
		pj.get_tree().create_timer(0.08 + k * 0.03).timeout.connect(fire)
	_light(pj, hand, Color(0.8, 0.92, 1.0), 6.0, 10.0, 0.6)
	Sfx.play("chidori", c.global_position, 1.7)


# ================================================================== RANTON: Reizā Ame (Lazer Yağmuru)
## Elden göğe ince bir ışın yükselir; 14 m yukarıda açık gri, alt yüzü camgöbeği parlayan cel bulut kabarır, ortasında
## sıvı ışık düğümü; 2 sn boyunca ince ışınlar su gibi bükülerek yere yağar, her biri ıslak halka + damla sıçratır.
static func ikazuchi_reiza_ame(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var hp: Vector3 = Jutsu._hand(c)
	_light(pj, hp, Color(0.6, 0.85, 1.0), 4.0, 8.0, 0.4)
	# --- c_ikazuchi_reiza_ame
	var center: Vector3 = pj.gp(Jutsu._aim_ground(c, t, 12.0, 26.0))
	var top := center + Vector3.UP * 14.0
	_beam(pj, _liquid_curve(hp, hp.lerp(top, 0.5) + Vector3.UP * 2.0, top, 20, 0.6, randf() * TAU), 0.12, 0.18, 0.1, 0.25, {"r1": 0.06})
	_light(pj, top, Color(0.6, 0.85, 1.0), 6.0, 30.0, 2.4)
	var od: Array = _ellipsoid_offsets(12, 7.0, 0.7, 5.0, 3.2, 4.8)
	var cloud := _cloud(pj, top + Vector3.UP * 1.0, od[0], od[1], CLOUD_PALE, CLOUD_PALE_B, 0.06, 4.0)
	var rain := func(i: int, _k: float) -> void:
		_cloud_breathe(cloud, i * 0.1)
		var list = pj.enemies_near(c, center, 10.0)
		var p: Vector3 = (list[randi() % list.size()].global_position if not list.is_empty() and randf() < 0.6 else center + Vector3(randf_range(-9, 9), 0, randf_range(-9, 9)))
		# bulut tabanından dümdüz iner, yalnız alt bölümde hedefe bükülür
		var sap := Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized() * randf_range(2.2, 4.2)
		var a := Vector3(clampf(p.x + sap.x, center.x - 6.5, center.x + 6.5), top.y + 0.4, clampf(p.z + sap.z, center.z - 5.0, center.z + 5.0))
		var bk := Vector3(a.x, p.y + 4.4, a.z)
		var yol := []
		for q in 7:
			yol.append(a.lerp(bk, q / 7.0))
		yol.append_array(_bez(bk, bk - Vector3.UP * 3.0, p + Vector3.UP * 0.2, 14))
		_beam(pj, yol, 0.13, 0.08, 0.1, 0.16, {"r1": 0.11, "flow": 5.0, "taper": 0.02})
		_cep(cloud, i % 4, a, 0.9, 0.35)
		pj.hit(c, p + Vector3.UP * 0.8, 1.4, pj.inf(c, "ikazuchi_reiza_ame", 0.12, {"knock": 2.0, "element": "ranton"}))
		var g: Vector3 = pj.gp(p)
		_ripple(pj, g, 1.3, 0.7, {"rings": 2.0, "pool": 0.25})
		_droplets(pj, g + Vector3.UP * 0.1, 5, 2.5, 5.0, Vector3.UP, 45.0)
	var stop := func() -> void:
		_cloud_end(cloud, 0.6)
	pj.every(2.0, 0.1, rain, stop)
	Sfx.play("thunder", center, 1.1)


# ================================================================== RANTON: Kōga (Işık Dişi)
## Sıvı ışıktan tazı: kendi gövde geometrisi (göğüs, gövde, baş, burun, kulak, sırt yelesi, kuyruk, dört bacak) — dörtnala
## bacak salınımı, zikzak koşu yönüne döner; ardında yere yakın ince ıslak iz ve pati izleri; çarpınca sıçrayan ıslak ısırık.
static func _hound(s: float) -> Node3D:
	var k := s / 2.6
	var root := Node3D.new()
	var m := _liquid_mat(0.7)
	var ekle := func(ust: Node3D, ad: String, pts: Array, rr: Array, kn := 8) -> void:
		var olc := func() -> Mesh: return JitonLib.tube_mesh(pts, rr, kn, 0.06, pts.size())
		ust.add_child(_mi(_cached("tazi_" + ad, olc), m))
	var g := Node3D.new()
	root.add_child(g)
	g.scale = Vector3.ONE * k
	ekle.call(g, "govde", [Vector3(0, 1.0, 0.88), Vector3(0, 1.05, 0.55), Vector3(0, 1.03, 0.08), Vector3(0, 1.0, -0.38), Vector3(0, 1.18, -0.74), Vector3(0, 1.44, -0.98)], [0.13, 0.25, 0.2, 0.36, 0.27, 0.17])
	ekle.call(g, "bas", [Vector3(0, 1.47, -0.9), Vector3(0, 1.55, -1.1), Vector3(0, 1.49, -1.32), Vector3(0, 1.42, -1.66)], [0.17, 0.2, 0.125, 0.06])
	ekle.call(g, "cene", [Vector3(0, 1.38, -1.08), Vector3(0, 1.27, -1.3), Vector3(0, 1.2, -1.54)], [0.1, 0.07, 0.03], 6)
	ekle.call(g, "kuyruk", [Vector3(0, 1.06, 0.84), Vector3(0, 1.2, 1.18), Vector3(0, 1.46, 1.5), Vector3(0, 1.5, 1.95)], [0.08, 0.13, 0.09, 0.008], 6)
	for sx in [-1.0, 1.0]:
		ekle.call(g, "kulak%d" % int(sx), [Vector3(0.11 * sx, 1.66, -1.02), Vector3(0.17 * sx, 1.88, -0.88), Vector3(0.16 * sx, 1.98, -0.66)], [0.075, 0.06, 0.006], 6)
	for j in 4:   # geriye yatan su yelesi
		ekle.call(g, "yele%d" % j, [Vector3(0, 1.5 - j * 0.13, -0.82 + j * 0.2), Vector3(0.05 * (j % 2 * 2 - 1), 1.66 - j * 0.13, -0.56 + j * 0.22), Vector3(0, 1.7 - j * 0.15, -0.2 + j * 0.24)], [0.13, 0.085, 0.006], 6)
	var gz := _glow_mat(Color(1.3, 1.45, 1.7, 1.0), 0.0, 1.0)
	for sx in [-1.0, 1.0]:
		var e := _mi(_m_glow_ball(), gz)
		g.add_child(e)
		e.position = Vector3(0.115 * sx, 1.575, -1.22)
		e.scale = Vector3(0.05, 0.045, 0.1)
	var legs := []
	for hi in 4:
		var on := hi < 2
		var sx := -1.0 if hi % 2 == 0 else 1.0
		var pivot := Node3D.new()
		pivot.position = Vector3(0.2 * sx, 0.98, -0.42) if on else Vector3(0.18 * sx, 1.0, 0.62)
		if on:
			ekle.call(pivot, "on_bacak", [Vector3(0, 0.05, 0), Vector3(0, -0.3, 0.06), Vector3(0, -0.6, 0.0), Vector3(0, -0.88, 0.02), Vector3(0, -0.93, -0.14)], [0.15, 0.11, 0.065, 0.05, 0.055], 6)
		else:
			ekle.call(pivot, "arka_bacak", [Vector3(0, 0.05, 0), Vector3(0, -0.3, -0.1), Vector3(0, -0.58, 0.16), Vector3(0, -0.9, 0.04), Vector3(0, -0.95, -0.12)], [0.19, 0.14, 0.065, 0.05, 0.055], 6)
		g.add_child(pivot)
		legs.append(pivot)
	root.set_meta("legs", legs)
	return root


## Sırt şimşeği: tazının omurgasından çıkar, eski konumların izinde kalır; ani dönüşte geriden savrulan kamçı olur
static func _sirt_simsek(pj: PathJutsu, pr: Projectile, sure: float) -> void:
	var x := _mi(ArrayMesh.new(), _glow_mat(Color(1, 1, 1, 1), 0.0, 2.0))
	_put(pj, x, Vector3.ZERO)
	var kutu := [x, pr]
	var iz: Array = []
	var tik := func(_i: int, _k: float) -> void:
		var x2 = kutu[0] if is_instance_valid(kutu[0]) else null
		var p2 = kutu[1] if is_instance_valid(kutu[1]) else null
		if x2 == null:
			return
		if p2 == null or p2.dead:
			x2.visible = false
			return
		iz.push_front(p2.global_position)
		if iz.size() > 9:
			iz.pop_back()
		if iz.size() < 4:
			return
		var v: Vector3 = p2.vel
		v.y = 0.0
		var yn := v.normalized().cross(Vector3.UP)
		var b := MB.new()
		for kol in 2:
			var pts := []
			for q in iz.size():
				var f := float(q) / float(iz.size() - 1)
				var geri: float = (iz[q] - iz[0]).dot(yn)
				pts.append(iz[q] + yn * (geri * f * 0.9 + (kol * 2 - 1) * 0.10 * f) + Vector3.UP * (0.36 + 0.5 * sin(f * 2.4) + kol * 0.12) + Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * 0.13 * (0.3 + f))
			_add_bolt(b, pts, 0.055 - kol * 0.02)
		x2.mesh = b.build()
	var bit := func() -> void:
		if is_instance_valid(kutu[0]):
			kutu[0].queue_free()
	pj.every(sure, 1.0 / 30.0, tik, bit)


static func ikazuchi_koga(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	# hazırlık: sağ elde sıvı-şimşek toplanır (içe çekilen damlalar)
	var hpos := pj.hand_pos(c, true)
	_spray(pj, hpos, _m_drop(), _liquid_mat(0.0), 14, 0.45, {"r": 1.4, "vmin": 0.0, "vmax": 0.2, "radial": -9.0, "g": Vector3.ZERO, "expl": 0.6, "align": true, "end_scale": 0.2})
	_light(pj, hpos, RAN_LIGHT, 3.0, 5.0, 0.6)
	# --- c_ikazuchi_koga
	var d := pj.fwd(c, t)
	var head := Node3D.new()
	var hound := _hound(2.6)
	hound.position.y = -0.9
	head.add_child(hound)
	var spd := 17.0
	var hit_fx := func(p: Vector3, _h) -> void:
		_droplets(pj, p, 16, 4.0, 9.0, Vector3.UP, 80.0)
		_ripple(pj, pj.gp(p), 2.2, 0.7, {"rings": 3.0, "pool": 0.3})
		_crackle(pj, func() -> Array: return [p], 4, 0.25, 0.05, 1.6)
		_light(pj, p, RAN_LIGHT, 5.0, 9.0, 0.35)
	var pr: Projectile = pj.shot(c, pj.gp(c.global_position + d) + Vector3.UP * 0.9, d, spd, head, pj.inf(c, "ikazuchi_koga", 1.1, {"knock": 8.0, "kind": "heavy", "element": "ranton", "stun": 1.2}), pj.tg(c, t, 30.0), false, 2.2, hit_fx)
	_follow_tube(pj, pr, 0.2, 0.02, 7, Vector3(0, -0.62, 0), 5.0, 6)
	_sirt_simsek(pj, pr, 2.4)
	var st0 := {"t": 0.0, "off": 0.0, "paw": 0.0}
	var legs: Array = hound.get_meta("legs")
	var tick := func(p, dt) -> void:
		st0["t"] += dt
		var v: Vector3 = p.vel
		v.y = 0.0
		var side := v.normalized().cross(Vector3.UP) if v.length() > 0.1 else d.cross(Vector3.UP)
		var w := 6.5
		var zik := asin(sin(st0["t"] * w) * 0.985) / (PI * 0.5) * 1.12   # köşeli dönüş: sinüs değil testere
		var off := clampf(zik, -1.0, 1.0) * 1.8
		p.global_position += side * (off - st0["off"])
		st0["off"] = off
		p.global_position.y = Game.jutsu_floor_at(p.global_position).y + 0.9
		if is_instance_valid(hound):
			var yon_y := -atan2(signf(cos(st0["t"] * w)) * 1.8 * w * 0.72, spd)
			hound.rotation.y = lerp_angle(hound.rotation.y, yon_y, clampf(dt * 26.0, 0.0, 1.0))
			hound.rotation.z = lerpf(hound.rotation.z, yon_y * 0.5, clampf(dt * 14.0, 0.0, 1.0))
			# dörtnala: ön ve arka bacak çiftleri karşıt evrede
			var ph: float = st0["t"] * 16.0
			for li in legs.size():
				var lg: Node3D = legs[li] if is_instance_valid(legs[li]) else null
				if is_instance_valid(lg):
					lg.rotation.x = sin(ph + (0.0 if li < 2 else PI) + (li % 2) * 0.4) * 0.75
			hound.position.y = -0.9 + absf(sin(ph)) * 0.12
		# pati izleri: ıslak parlayan küçük halkalar
		st0["paw"] += dt
		if st0["paw"] > 0.11:
			st0["paw"] = 0.0
			_ripple(pj, pj.gp(p.global_position) + side * randf_range(-0.3, 0.3), 0.45, 0.6, {"rings": 1.0, "pool": 0.45})
	pr.on_tick = tick
	Sfx.play("thunder", c.global_position, 1.5, 0.6)


# ================================================================== RANTON: Raiun (Gök Gürültüsü Bulutu)
## 8 sn boyunca hedef bölgenin üstünde kabaran koyu cel kara bulut (kalın koyu kontur), içinde çatırdayan zikzak şimşekler,
## alt yüzü her çakışta camgöbeği aydınlanır; saniyede bir içindeki her düşmana kalın sıvı ışın iner,
## yerde yanık yıldız + ıslak halka kalır.
static func ikazuchi_raiun(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var hp: Vector3 = Jutsu._hand(c)
	_light(pj, hp, Color(0.6, 0.85, 1.0), 4.0, 8.0, 0.4)
	_halo(pj, hp + Vector3.UP * 0.5, Vector3.UP, 1.0, 0.5, 1.0)
	# --- c_ikazuchi_raiun
	var center: Vector3 = pj.gp(Jutsu._aim_ground(c, t, 10.0, 24.0))
	var top := center + Vector3.UP * 7.2   # alçak bulut
	var od: Array = _ellipsoid_offsets(26, 7.6, 0.8, 7.6, 3.0, 4.8)
	var cloud := _cloud(pj, top, od[0], od[1], CLOUD_DARK, CLOUD_DARK_B, 0.08, 4.0)
	var cepler := []   # bulutun içindeki dört ışık cebi
	for q in 4:
		var ca := TAU * (q + 0.3) / 4.0
		cepler.append(top + Vector3(cos(ca) * 4.2, -1.0, sin(ca) * 4.2))
	var anchors := func() -> Array:
		var out := []
		for j in 4:
			out.append(top + Vector3(randf_range(-6, 6), randf_range(-1.2, 0.2), randf_range(-6, 6)))
		return out
	_crackle(pj, anchors, 2, 8.0, 0.035, 2.2)
	var cloud_kutu := [cloud]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var drift := func(i: int, _k: float) -> void:
		var cloud_can = VFX.canli(cloud_kutu)
		_cloud_breathe(cloud_can, i * 0.1)
		if i % 4 == 0:   # cepler sırayla, aralıklı yanar
			var no := (i / 4) % 4
			_cep(cloud_can, no, cepler[no], 0.85, 0.45)
			_light(pj, cepler[no] - Vector3.UP * 1.2, RAN_LIGHT, 3.0, 9.0, 0.3)
			if i % 8 == 0:   # boşa inen ince dal: her cebin kendi dalı
				var yr: Vector3 = pj.gp(cepler[no] + Vector3(randf_range(-2.0, 2.0), 0, randf_range(-2.0, 2.0)))
				_bolt(pj, cepler[no], yr, 0.03, 0.22)
				_ripple(pj, yr, 0.9, 0.6, {"rings": 1.0, "pool": 0.2})
	var gone := func() -> void:
		_cloud_end(cloud, 0.8)
	pj.every(8.0, 0.1, drift, gone)
	var strike := func(vi: int, _k: float) -> void:
		var sira := vi
		for e in pj.enemies_near(c, center, 12.0):
			var no := sira % 4
			sira += 1
			var a: Vector3 = cepler[no]
			var b: Vector3 = e.global_position + Vector3.UP
			_cep(cloud, no, a, 1.6, 0.6)
			_bolt(pj, a, b, 0.085, 0.42)
			_bolt(pj, a, a.lerp(b, 0.45) + Vector3(randf_range(-1.6, 1.6), 0, randf_range(-1.6, 1.6)), 0.04, 0.3)
			_light(pj, b, RAN_LIGHT, 6.0, 9.0, 0.3)
			var g: Vector3 = pj.gp(b)
			_ripple(pj, g, 2.4, 1.6, {"rings": 2.0, "rays": 7.0, "pool": 0.35, "ink": STORM_INK})
			_droplets(pj, b, 10, 3.0, 7.0, Vector3.UP, 75.0)
			pj.hit(c, b, 1.0, pj.inf(c, "ikazuchi_raiun", 0.35, {"knock": 2.0, "element": "ranton", "stun": 0.5}))
		Sfx.play("thunder", center, 1.0, 0.7)
	pj.every(8.0, 1.0, strike, Callable())


# ================================================================== RANTON: Kōsen (Bükülen Işın)
## İki elde topak; tek kalın ışın yukarı kemer çizip engellerin üstünden aşar ve hedefe dikine dalar; kemerden ıslak damlalar
## süzülür, iniş noktasında taç biçimli sıçrama + çok katlı halka.
static func ikazuchi_kosen(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	for side in ["RightHand", "LeftHand"]:
		_attach_orb(pj, c, side, 0.24, 0.8)
	# --- c_ikazuchi_kosen
	var tt := pj.tg(c, t, 40.0)
	var a: Vector3 = Jutsu._hand(c)
	var b: Vector3 = tt.global_position + Vector3.UP if tt else a + Jutsu._aim(c, t) * 25.0
	# dik çıkar, tepede geniş yay çizer, son bölümde hedefe dikine iner
	var yk := maxf(a.y, b.y) + 3.6 + a.distance_to(b) * 0.13
	var duz := func(f: float, y: float) -> Vector3:
		var q := a.lerp(b, f)
		return Vector3(q.x, y, q.z)
	var pts: Array = JitonLib._sik([a, duz.call(0.10, lerpf(a.y, yk, 0.55)), duz.call(0.30, lerpf(a.y, yk, 0.93)), duz.call(0.56, yk), duz.call(0.82, lerpf(b.y, yk, 0.93)), duz.call(0.97, lerpf(b.y, yk, 0.70)), duz.call(1.0, lerpf(b.y, yk, 0.35)), b], 6)
	_beam(pj, pts, 0.24, 0.16, 0.32, 0.3, {"r1": 0.30, "flow": 4.5, "sides": 12, "taper": 0.03})
	# kemerden süzülen damlalar
	for j in 4:
		var dp: Vector3 = pts[8 + j * 5]
		_spray(pj, dp, _m_drop(), _liquid_mat(0.0), 5, 0.9, {"r": 0.3, "vmin": 0.0, "vmax": 0.6, "g": Vector3(0, -12, 0), "expl": 0.3, "align": true, "end_scale": 0.5})
	pj.hit(c, b, 1.6, pj.inf(c, "ikazuchi_kosen", 1.8, {"knock": 8.0, "kind": "heavy", "element": "ranton", "stun": 0.8, "hitstop": 0.08}))
	var g: Vector3 = pj.gp(b)
	_droplets(pj, g + Vector3.UP * 0.2, 22, 5.0, 10.0, Vector3.UP, 30.0)
	_ripple(pj, g, 3.0, 1.0, {"rings": 3.0, "pool": 0.4})
	_halo(pj, b, Vector3.UP, 1.6, 0.4, 1.0)
	_light(pj, b, Color(0.7, 0.9, 1.0), 6.0, 10.0, 0.4)
	Sfx.play("chidori", a, 1.9)


# ================================================================== RANTON: Arashi Kyū (Fırtına Küresi)
## Su ve şimşek karışık küre: sıvı yüzeyli çekirdek, çevresinde dönen damla halkası ve iki çapraz akış halkası, ardında
## ince ıslak iz; çarpınca sekiz kısa ışın yıldız gibi dışarı kıvrılır, yerde geniş halka.
static func ikazuchi_ranton_kyu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var tt := pj.tg(c, t, 28.0)
	var hpos := pj.hand_pos(c, true)
	_spray(pj, hpos, _m_drop(), _liquid_mat(0.0), 12, 0.3, {"r": 1.0, "vmin": 0.0, "vmax": 0.2, "radial": -10.0, "g": Vector3.ZERO, "expl": 0.5, "align": true, "end_scale": 0.2})
	var go := func() -> void:
		if not pj.live(c):
			return
		var from := pj.hand_pos(c, true)
		var orb := Node3D.new()
		var su := _liquid_mat(0.25)
		su.set_shader_parameter("tint", Color(RAN_TEAL, 0.42))
		var core := _mi(_m_glow_ball(), su)
		core.scale = Vector3.ONE * 1.5
		orb.add_child(core)
		var halo := _mi(_m_glow_ball(), _glow_mat(Color(0.42, 0.55, 1.0, 0.35), 1.0, 2.0))
		halo.scale = Vector3.ONE * 2.4
		orb.add_child(halo)
		# içteki yıldırım: merkezden çıkar, su yüzeyine değince yüzey boyunca yürür
		var ic := _mi(ArrayMesh.new(), _glow_mat(Color(1, 1, 1, 1), 0.0, 1.5))
		ic.material_override.render_priority = 2
		orb.add_child(ic)
		var ic_yap := func() -> void:
			if not is_instance_valid(ic):
				return
			var b := MB.new()
			for j in 5:
				var d0 := Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)).normalized()
				var pts := _zig(Vector3.ZERO, d0 * 0.74, 4, 0.10)
				var ek := d0.cross(Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1))).normalized()
				for q in 4:
					pts.append(d0.rotated(ek, 0.28 * (q + 1)) * (0.77 + randf_range(-0.02, 0.04)))
				_add_bolt(b, pts, 0.032)
			ic.mesh = b.build()
		ic_yap.call()
		var boom := func(p, _h) -> void:
			for k in 14:   # ışınlar küreden dışarı düz, eşit aralıkla açılır
				var a := k * TAU / 10.0
				var yn := Vector3(cos(a), 0.08, sin(a)) if k < 10 else Vector3(cos(a * 2.5) * 0.6, 0.85, sin(a * 2.5) * 0.6)
				var e: Vector3 = p + yn.normalized() * (4.0 if k < 10 else 2.8)
				_beam(pj, _bez(p, p.lerp(e, 0.5), e, 8), 0.15, 0.09, 0.08, 0.22, {"r1": 0.02, "sides": 6})
			_droplets(pj, p, 18, 4.0, 9.0, Vector3.UP, 90.0)
			_ripple(pj, pj.gp(p), 4.0, 0.9, {"rings": 3.0, "pool": 0.2})
			_light(pj, p, Color(0.6, 0.85, 1.0), 5.0, 12.0, 0.3)
			pj.hit(c, p, 4.0, pj.inf(c, "ikazuchi_ranton_kyu", 0.6, {"knock": 6.0, "kind": "heavy", "element": "ranton"}))
		var pr: Projectile = pj.shot(c, from, pj.aim_at(c, tt, from), 26.0, orb, pj.inf(c, "ikazuchi_ranton_kyu", 1.4, {"knock": 8.0, "kind": "heavy", "element": "ranton", "stun": 0.5}), tt, false, 1.6, boom)
		_follow_tube(pj, pr, 0.4, 0.03, 10, Vector3.ZERO, 5.0, 8)
		var sayac := {"t": 0.0}
		var sp := func(_p, dt) -> void:
			sayac["t"] += dt
			if sayac["t"] > 0.045:
				sayac["t"] = 0.0
				ic_yap.call()
		pr.on_tick = sp
	pj.after(0.3, go)
	Sfx.play("thunder", c.global_position, 1.3)


# ================================================================== RANTON: Kaminari Ryū (Şimşek Ejderi)
## Göğe kalkan elin üstünde küçük kara bulut düğümü çatırdar; içinden sıvı ışıktan ejder başı (çene, boynuz, bıyık, diş)
## doğar, kalın akışkan gövdesi kıvrılarak peşinden gelir; inişte geniş ıslak sıçrama ve parlayan çatlak damarları.
static func _dragon_head(s: float) -> Node3D:
	var k := s / 2.2
	var root := Node3D.new()
	var g := Node3D.new()
	root.add_child(g)
	g.scale = Vector3.ONE * k * 1.15
	var m := _liquid_mat(0.8)
	var ekle := func(ust: Node3D, ad: String, pts: Array, rr: Array, kn := 8) -> void:
		var olc := func() -> Mesh: return JitonLib.tube_mesh(pts, rr, kn, 0.05, pts.size() + 3)
		ust.add_child(_mi(_cached("ran_ejder_" + ad, olc), m))
	ekle.call(g, "kafa", [Vector3(0, 0.0, 0.95), Vector3(0, 0.12, 0.45), Vector3(0, 0.17, -0.05), Vector3(0, 0.07, -0.5), Vector3(0, 0.02, -0.95), Vector3(0, 0.07, -1.32)], [0.52, 0.5, 0.41, 0.25, 0.19, 0.13])
	ekle.call(g, "kas", [Vector3(-0.36, 0.30, 0.1), Vector3(-0.2, 0.36, -0.28), Vector3(0, 0.27, -0.5), Vector3(0.2, 0.36, -0.28), Vector3(0.36, 0.30, 0.1)], [0.05, 0.11, 0.08, 0.11, 0.05], 6)
	var cene := Node3D.new()
	cene.position = Vector3(0, -0.16, 0.2)
	g.add_child(cene)
	ekle.call(cene, "cene", [Vector3(0, 0.0, 0.1), Vector3(0, -0.1, -0.35), Vector3(0, -0.12, -0.85), Vector3(0, -0.02, -1.32)], [0.26, 0.21, 0.145, 0.05])
	for sx in [-1.0, 1.0]:
		ekle.call(g, "boynuz%d" % int(sx), [Vector3(0.26 * sx, 0.42, 0.25), Vector3(0.48 * sx, 0.78, 0.7), Vector3(0.5 * sx, 0.95, 1.3), Vector3(0.32 * sx, 1.32, 1.85)], [0.12, 0.10, 0.065, 0.006], 6)
		ekle.call(g, "yanak%d" % int(sx), [Vector3(0.42 * sx, -0.05, 0.3), Vector3(0.68 * sx, -0.1, 0.72), Vector3(0.72 * sx, 0.05, 1.3)], [0.13, 0.09, 0.006], 6)
		ekle.call(g, "biyik%d" % int(sx), [Vector3(0.14 * sx, 0.02, -1.22), Vector3(0.55 * sx, 0.15, -1.1), Vector3(0.85 * sx, -0.05, -0.5), Vector3(1.0 * sx, 0.2, 0.3)], [0.04, 0.035, 0.028, 0.005], 5)
	var db := MB.new()
	var db2 := MB.new()
	for sx in [-1.0, 1.0]:
		for j in 5:
			var uz := 0.26 if j == 0 else 0.15
			db.add("cone", Vector3(0.13 * sx, -0.12 - uz * 0.3, -1.2 + j * 0.19), Vector3(0.07, uz, 0.07), Color.WHITE, Vector3(180, 0, 0), 6)
			db2.add("cone", Vector3(0.095 * sx, 0.05 + uz * 0.2, -1.2 + j * 0.2), Vector3(0.06, uz * 0.8, 0.06), Color.WHITE, Vector3.ZERO, 6)
	var dm := _flat_mat(Color(0.93, 0.97, 1.0))
	g.add_child(_mi(db.build(), dm))
	cene.add_child(_mi(db2.build(), dm))
	var gz := _glow_mat(Color(1.4, 1.5, 1.8, 1.0), 0.0, 1.0)
	for sx in [-1.0, 1.0]:
		var e := _mi(_m_glow_ball(), gz)
		g.add_child(e)
		e.position = Vector3(0.27 * sx, 0.22, -0.34)
		e.scale = Vector3(0.09, 0.07, 0.2)
	root.set_meta("cene", cene)
	return root


## Ejder boynuna dolanan kara bulut şeritleri: gövdenin izini iki sarmal hâlinde sarar
static func _bulut_sargi(pj: PathJutsu, pr: Projectile, r: float, n: int) -> void:
	var ml := []
	for q in 2:
		var x := _mi(ArrayMesh.new(), _cloud_mat(CLOUD_DARK, CLOUD_DARK_B, -1.0))
		x.material_override.render_priority = 1
		_put(pj, x, Vector3.ZERO)
		ml.append(x)
	var iz: Array = []
	var kutu := [pr]
	var tik := func(i: int, _k: float) -> void:
		var p2 = kutu[0] if is_instance_valid(kutu[0]) else null
		if p2 != null and not p2.dead:
			iz.push_front(p2.global_position)
			if iz.size() > n:
				iz.pop_back()
		elif iz.size() > 0:
			iz.pop_back()
		for q in 2:
			if not is_instance_valid(ml[q]):
				continue
			ml[q].visible = iz.size() > 4
			if iz.size() <= 4:
				continue
			var pts := []
			for j in range(1, iz.size()):
				var tg: Vector3 = (iz[j - 1] - iz[mini(j + 1, iz.size() - 1)]).normalized()
				var sx := tg.cross(Vector3.UP if absf(tg.y) < 0.95 else Vector3.RIGHT).normalized()
				var sy := tg.cross(sx)
				var a := j * 0.62 + q * PI - i * 0.12
				pts.append(iz[j] + (sx * cos(a) + sy * sin(a)) * r * (1.0 - 0.45 * float(j) / n))
			ml[q].mesh = _tube(pts, 0.36, 0.16, 8, 0.12)
	var bit := func() -> void:
		for x in ml:
			if is_instance_valid(x):
				x.queue_free()
	pj.every(pr.life + 0.6, 1.0 / 30.0, tik, bit)


static func ikazuchi_kaminari_ryu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.1)
	var tt := pj.tg(c, t, 32.0)
	var at := c.global_position + Vector3.UP * 7.0
	var od: Array = _ellipsoid_offsets(9, 2.2, 0.6, 2.2, 1.6, 2.4)
	var knot := _cloud(pj, at, od[0], od[1], CLOUD_DARK, CLOUD_DARK_B, 0.05, 3.0)
	_crackle(pj, func() -> Array: return [at + Vector3(randf_range(-1.5, 1.5), randf_range(-0.6, 0.6), randf_range(-1.5, 1.5))], 3, 0.8, 0.04, 1.8)
	var flick := func(_i: int, _k: float) -> void:
		_cloud_flash(knot, 1.0)
	pj.every(0.6, 0.15, flick, Callable())
	_light(pj, at, Color(0.6, 0.85, 1.0), 6.0, 20.0, 0.9)
	var close := func() -> void:
		_cloud_end(knot, 0.3)
	pj.after(0.6, close)
	_beam(pj, _liquid_curve(pj.hand_pos(c, true), at.lerp(pj.hand_pos(c, true), 0.5) + Vector3.RIGHT * 0.8, at, 14, 0.4, 0.0), 0.1, 0.15, 0.15, 0.2, {"r1": 0.05})
	var go := func() -> void:
		if not pj.live(c):
			return
		var head := Node3D.new()
		var bas := _dragon_head(2.2)
		head.add_child(bas)
		var glow := _mi(_m_glow_ball(), _glow_mat(Color(0.42, 0.55, 1.0, 0.35), 1.0, 2.5))
		glow.scale = Vector3.ONE * 3.2
		glow.position.z = 0.6
		head.add_child(glow)
		var uc := _mi(ArrayMesh.new(), _glow_mat(Color(1, 1, 1, 1), 0.0, 1.5))
		head.add_child(uc)
		var land := func(p, _h) -> void:
			var g: Vector3 = pj.gp(p)
			_droplets(pj, p, 28, 5.0, 12.0, Vector3.UP, 85.0)
			_ripple(pj, g, 5.5, 1.4, {"rings": 3.0, "pool": 0.35})
			_ran_fissure(pj, g, 6.0, 2.6)
			_bolt(pj, p + Vector3.UP * 0.5, g + Vector3(randf_range(-3, 3), 0, randf_range(-3, 3)), 0.06, 0.35)
			_light(pj, p, RAN_LIGHT, 7.0, 14.0, 0.5)
		var pr: Projectile = pj.shot(c, at, pj.aim_at(c, tt, at), 24.0, head, pj.inf(c, "ikazuchi_kaminari_ryu", 2.4, {"knock": 14.0, "launch": 4.0, "kind": "heavy", "element": "ranton", "stun": 1.0}), tt, false, 2.0, land)
		_follow_tube(pj, pr, 0.72, 0.08, 18, Vector3.ZERO, 3.0, 12)
		_bulut_sargi(pj, pr, 0.72, 16)
		var st0 := {"t": 0.0, "u": 0.0}
		var cene: Node3D = bas.get_meta("cene")
		var sway := func(p, dt) -> void:
			st0["t"] += dt
			var v: Vector3 = p.vel.normalized() if p.vel.length() > 0.1 else Vector3.FORWARD
			var sd := v.cross(Vector3.UP).normalized()
			p.global_position += (sd * cos(st0["t"] * 7.0) * 0.35 + Vector3.UP * sin(st0["t"] * 5.0) * 0.2)
			# yıldırım ucu: çene açılıp öne uzanır, önünde çatal şimşek
			if is_instance_valid(cene):
				var ac := smoothstep(0.0, 0.35, float(st0["t"]))
				cene.rotation.x = -0.52 * ac + sin(st0["t"] * 22.0) * 0.04
				cene.position.z = 0.2 - 0.42 * ac
			st0["u"] += dt
			if st0["u"] > 0.05 and is_instance_valid(uc):
				st0["u"] = 0.0
				var b := MB.new()
				for q in 3:
					_add_bolt(b, _zig(Vector3(0, -0.12, -1.35), Vector3(randf_range(-0.8, 0.8), randf_range(-0.7, 0.5), -2.9 - randf() * 0.8), 5, 0.16), 0.05)
				uc.mesh = b.build()
		pr.on_tick = sway
	pj.after(0.5, go)
	Sfx.play("thunder", c.global_position, 0.8)


# ================================================================== RANTON: Arashi Kabe (Fırtına Kafesi)
## Çevrede aralıklı dik ışın çubukları; biri aradan geçmeye kalkınca o aralık beyaza keser.
static func ikazuchi_arashi_kabe(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.8)
	var at: Vector3 = c.global_position
	var R := 7.0
	var dilim := TAU / 8.0
	var mats := []
	for k in 8:
		var st := SurfaceTool.new()
		for j in 4:
			var a := (k + (j + 0.5) / 4.0) * dilim
			var q: Vector3 = pj.gp(at + Vector3(cos(a), 0, sin(a)) * R)
			var h := 3.4 if j % 2 == 0 else 2.9
			var pts := []
			for i in 9:
				pts.append(q + Vector3.UP * (h * i / 8.0 - 0.45))   # sivri dip toprağın içinde kalır
			st.append_from(_tube(pts, 0.17, 0.13, 8, 0.07), 0, Transform3D.IDENTITY)
		var m := _beam_mat(3.4, RAN_TEAL, 2.4)
		m.set_shader_parameter("head", 0.0)
		m.set_shader_parameter("oz", 0.92)
		var x := _mi(st.commit(), m)
		_put(pj, x, Vector3.ZERO)
		mats.append(m)
		var tw := x.create_tween()
		tw.tween_interval(0.05 * k)
		tw.tween_method(func(v: float) -> void: m.set_shader_parameter("head", v), 0.0, 1.0, 0.22).set_ease(Tween.EASE_OUT)
		tw.tween_interval(5.5 - 0.05 * k)
		tw.tween_method(func(v: float) -> void: m.set_shader_parameter("tail", v), 0.0, 1.0, 0.4)
		tw.tween_callback(x.queue_free)
	_ripple(pj, pj.gp(at), R * 1.12, 1.1, {"rings": 1.0, "pool": 0.0, "p1": 0.88})
	var beyaz := []
	beyaz.resize(8)
	beyaz.fill(0.0)
	var c_kutu := [c]
	var tik := func(i: int, _k: float) -> void:
		var c_can: Node3D = VFX.canli(c_kutu)
		if not is_instance_valid(c_can):
			return
		var yakin: Array = pj.enemies_near(c_can, at, 8.0)
		for e in yakin:
			var dv: Vector3 = e.global_position - at
			if dv.length() > 5.5:
				var no := int(fposmod(atan2(dv.z, dv.x), TAU) / dilim) % 8
				if beyaz[no] < 0.3:
					_light(pj, e.global_position + Vector3.UP, RAN_LIGHT, 5.0, 7.0, 0.3)
					_crackle(pj, func() -> Array: return [at + dv + Vector3.UP], 3, 0.25, 0.035, 1.2)
				beyaz[no] = 1.0
				if i % 4 == 0:
					pj.st(e, "stun", 0.5)
					e.take_hit(pj.inf(c_can, "ikazuchi_arashi_kabe", 0.35, {"knock": 6.0, "kind": "light", "element": "ranton"}))
		for k in 8:
			beyaz[k] = maxf(0.0, beyaz[k] - 0.16)
			mats[k].set_shader_parameter("ak", clampf(beyaz[k], 0.0, 1.0))
	pj.every(6.0, 0.12, tik, Callable())
	Sfx.play("thunder", at, 1.0)


## Bulut halkasının iç kenarından gövdeye yürüyen dalga: tepesi içe kıvrık halka
static func _ic_dalga(pj: PathJutsu, c: Node3D, R: float) -> void:
	var olc := func() -> Mesh:
		var hal := []
		var us := []
		for i in 49:
			var a := TAU * i / 48.0
			var h := 1.0 + 0.22 * sin(a * 5.0) + 0.14 * sin(a * 9.0 + 1.0)
			var r := PackedVector3Array()
			for q in [[1.10, 0.0], [1.0, 0.24], [0.88, 0.50], [0.74, 0.58], [0.66, 0.50], [0.76, 0.40], [0.84, 0.22], [0.86, 0.0]]:
				r.append(Vector3(cos(a) * q[0], q[1] * h, sin(a) * q[0]))
			hal.append(r)
			us.append(i / 48.0)
		return JitonLib.kapali_mesh(hal, us, Vector3(0.95, 0.2, 0), Vector3(0.95, 0.2, 0))
	var m := _liquid_mat(1.0)
	m.set_shader_parameter("tint", Color(RAN_TEAL, 0.8))
	var x := _mi(_cached("ran_ic_dalga", olc), m)
	c.add_child(x)
	x.position = Vector3(0, 0.02, 0)
	x.scale = Vector3(R, 0.25, R)
	var tw := x.create_tween()
	tw.tween_property(x, "scale", Vector3(R * 0.62, 1.25, R * 0.62), 0.45).set_ease(Tween.EASE_IN)
	tw.tween_property(x, "scale", Vector3(0.62, 0.5, 0.62), 0.45).set_ease(Tween.EASE_IN)
	tw.parallel().tween_method(func(v: float) -> void: set_fade(m, v), 1.0, 0.0, 0.45).set_ease(Tween.EASE_IN)
	tw.tween_callback(x.queue_free)


# ================================================================== RANTON: Raiunkūha (Gök Gürültüsü Bulutu İç Dalgası)
## ref: Darui — kişinin çevresinde kabarık, kalın koyu konturlu kömür rengi cel bulut halkası; içinde sürekli çatırdayan
## beyaz-camgöbeği zikzak şimşekler. Yaklaşan zikzak şimşekle itilir; mermiler bulutta söner (kısa çatırtı);
## arada bir buluttan en yakın düşmana sıvı ışın fırlar.
static func ranton_raiunkuha(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.7)
	var R := 3.4
	Sfx.play("thunder", c.global_position, 0.8, 0.8)
	var offs := []
	var sizes := []
	for k in 20:
		var a := k * TAU / 20.0 + randf_range(-0.08, 0.08)
		offs.append(Vector3(cos(a) * R, randf_range(-0.9, 1.0), sin(a) * R))
		sizes.append(randf_range(1.5, 2.3))
	for k in 8:
		var a := randf() * TAU
		offs.append(Vector3(cos(a) * R * 1.05, randf_range(1.0, 1.7), sin(a) * R * 1.05))
		sizes.append(randf_range(1.1, 1.6))
	var cloud := _cloud(pj, c.global_position + Vector3.UP * 1.2, offs, sizes, CLOUD_DARK, CLOUD_DARK_B, 0.07, 3.2)
	var ring_pts := func() -> Array:
		var out := []
		if is_instance_valid(c):
			var o: Vector3 = c.global_position + Vector3.UP * 1.2
			for j in 3:
				var a := randf() * TAU
				out.append(o + Vector3(cos(a) * R, randf_range(-0.6, 0.8), sin(a) * R))
		return out
	_crackle(pj, ring_pts, 3, 8.0, 0.045, 1.8)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var cloud_kutu := [cloud]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var cloud_tick := func(i: int, _k: float) -> void:
		var c_can: Node3D = VFX.canli(c_kutu)
		var cloud_can = VFX.canli(cloud_kutu)
		if not pj.live(c_can):
			return
		var o: Vector3 = c_can.global_position + Vector3.UP * 1.2
		if is_instance_valid(cloud_can):
			cloud_can.global_position = o
			cloud_can.rotate_y(0.02)
			_cloud_breathe(cloud_can, i * 0.1)
		if i % 10 == 0:
			_ic_dalga(pj, c_can, R * 0.92)
		if i % 6 == 0:
			var ca := randf() * TAU
			var cy := o + Vector3(cos(ca) * R, -0.1, sin(ca) * R)
			_cep(cloud_can, (i / 6) % 4, cy, 1.0, 0.5)
			_light(pj, cy, RAN_LIGHT, 4.0, 7.0, 0.2)
		# çevre: yaklaşan çarpılır, geri itilir; fırlatılanlar bulutta söner
		if i % 5 == 0:
			for e in pj.enemies_near(c_can, c_can.global_position, R + 0.9):
				var b: Vector3 = e.global_position + Vector3.UP
				_bolt(pj, o + (b - o).normalized() * R * 0.8, b, 0.05, 0.22)
				e.take_hit(pj.inf(c_can, "ranton_raiunkuha", 0.25, {"knock": 13.0, "kind": "heavy", "element": "ranton", "stun": 0.4}))
			for p in pj.get_tree().get_nodes_in_group("projectiles"):
				if is_instance_valid(p) and p.get("shooter") != c_can and p.global_position.distance_to(o) < R + 0.7:
					var pp: Vector3 = p.global_position
					_crackle(pj, func() -> Array: return [pp], 3, 0.2, 0.04, 1.0)
					_light(pj, pp, RAN_LIGHT, 3.0, 4.0, 0.15)
					p.queue_free()
		# şimşek atışı: en yakın düşmana buluttan
		if i % 12 == 6:
			var best: Node3D = null
			var bd := 18.0
			for e in pj.enemies_near(c_can, c_can.global_position, 18.0):
				var dd: float = e.global_position.distance_to(c_can.global_position)
				if dd < bd:
					bd = dd
					best = e
			if best:
				var b: Vector3 = best.global_position + Vector3.UP
				var dir := (b - o)
				dir.y = 0.0
				var a := o + dir.normalized() * R
				_beam(pj, _liquid_curve(a, a.lerp(b, 0.5) + Vector3.UP * randf_range(0.8, 2.0), b, 18, 0.4, randf() * TAU), 0.2, 0.08, 0.14, 0.22, {"r1": 0.14, "flow": 4.0})
				_bolt(pj, a, b, 0.04, 0.25)
				_droplets(pj, b, 10, 3.0, 7.0, Vector3.UP, 80.0)
				_ripple(pj, pj.gp(b), 1.8, 0.7, {"rings": 2.0, "pool": 0.3})
				best.take_hit(pj.inf(c_can, "ranton_raiunkuha", 0.6, {"knock": 4.0, "kind": "heavy", "element": "ranton", "stun": 0.5}))
				Sfx.play("thunder", b, 1.2, 0.6)
	var fin := func() -> void:
		_cloud_end(cloud, 0.6)
	pj.every(8.0, 0.1, cloud_tick, fin)


# ================================================================== JINTON yapı taşları
static func _m_jcube() -> Mesh:
	return _cached("jcube", func():
		var bm := BoxMesh.new()
		bm.size = Vector3.ONE
		return bm)


static func _m_jsphere() -> Mesh:
	return _cached("jsphere", func():
		var s := SphereMesh.new()
		s.radius = 1.0
		s.height = 2.0
		s.radial_segments = 40
		s.rings = 20
		return s)


static func _m_jcone() -> Mesh:
	return _cached("jcone", func():
		var cm := CylinderMesh.new()
		cm.top_radius = 0.0
		cm.bottom_radius = 1.0
		cm.height = 2.0
		cm.radial_segments = 24
		cm.rings = 8
		return cm)


static func _m_jcyl() -> Mesh:
	return _cached("jcyl", func():
		var cm := CylinderMesh.new()
		cm.top_radius = 1.0
		cm.bottom_radius = 1.0
		cm.height = 2.0
		cm.radial_segments = 48
		cm.rings = 6
		return cm)


static func _m_mote() -> Mesh:
	return _cached("mote", func():
		var bm := BoxMesh.new()
		bm.size = Vector3.ONE * 0.06
		return bm)


static func _m_chip() -> Mesh:
	return _cached("chip", func():
		var b := MB.new()
		b.add("box", Vector3.ZERO, Vector3(0.26, 0.18, 0.22), STONE, Vector3(18, 30, 9))
		b.add("box", Vector3(0.05, 0.06, 0.02), Vector3(0.14, 0.12, 0.13), STONE.darkened(0.2), Vector3(-20, 10, 35))
		return b.build())


## Jinton kabuğu: kind 0 küp (yarı boy 0.5), 1 küre / 2 koni / 3 silindir (yarı boy 1)
static func _jin_shell(kind: int, lines := 5.0, edge_w := 0.035) -> MeshInstance3D:
	var mesh: Mesh = _m_jcube()
	var half := Vector3.ONE * 0.5
	if kind == 1:
		mesh = _m_jsphere()
		half = Vector3.ONE
	elif kind == 2:
		mesh = _m_jcone()
		half = Vector3.ONE
	elif kind == 3:
		mesh = _m_jcyl()
		half = Vector3.ONE
	return _mi(mesh, _jin_mat(kind, half, lines, edge_w))


static func _jin_glow(x, v: float) -> void:
	if is_instance_valid(x):
		(x.material_override as ShaderMaterial).set_shader_parameter("glow", v)


## Beyaz-sıcak çekirdek: yumuşak ışıma küresi + iki ince çapraz parıltı + ışık
static func _jin_core(r: float, energy := 3.0) -> Node3D:
	var root := Node3D.new()
	var ball := _mi(_m_glow_ball(), _glow_mat(Color(0.79, 0.96, 1.0, 0.85), 1.0, 2.0))   # yumuşak hâle
	ball.scale = Vector3.ONE * r
	root.add_child(ball)
	var inner := _mi(_m_glow_ball(), _glow_mat(Color(1, 1, 0.97, 1), 0.3, 2.0))
	inner.scale = Vector3.ONE * r * 0.42
	root.add_child(inner)
	var l := OmniLight3D.new()
	l.light_color = Color(0.79, 0.96, 1.0)
	l.light_energy = energy
	l.omni_range = r * 6.0 + 3.0
	l.shadow_enabled = false
	root.add_child(l)
	return root


## Kabuk parametresi: şimdi yaz / sürede yürüt
static func _jp(x, ad: String, v: float) -> void:
	if is_instance_valid(x):
		(x.material_override as ShaderMaterial).set_shader_parameter(ad, v)


static func _jt(tw: Tween, x: MeshInstance3D, ad: String, a: float, b: float, t: float) -> MethodTweener:
	return tw.tween_method(func(v: float): _jp(x, ad, v), a, b, t)


## İki avucun ortası
static func _avuc(pj: PathJutsu, c: Node3D) -> Vector3:
	return (pj.hand_pos(c, true) + pj.hand_pos(c, false)) * 0.5 + c.face_dir() * 0.28


## Avuç arasında duran hazırlık hacmi (her karede ellerin ortasına oturur); süre bitince fn(son yer) çağrılır
static func _avucta(pj: PathJutsu, c: Node3D, x: Node3D, dur: float, fn: Callable) -> void:
	_put(pj, x, _avuc(pj, c))
	var kutu := [c, x]
	pj.every(dur, 1.0 / 60.0, func(_i: int, _k: float) -> void:
		if is_instance_valid(kutu[0]) and is_instance_valid(kutu[1]) and kutu[0].is_inside_tree():
			(kutu[1] as Node3D).global_position = _avuc(pj, kutu[0]), func() -> void:
		if is_instance_valid(kutu[1]):
			fn.call())


## Moleküllerine ayrılan madde: küçük küp tanecikleri yükselir, döner, küçülerek kaybolur
static func _motes(pj: PathJutsu, pos: Vector3, r: float, n: int, life: float, o := {}) -> CPUParticles3D:
	var q := {"r": r, "vmin": float(o.get("vmin", 0.3)), "vmax": float(o.get("vmax", 1.6)), "g": o.get("g", Vector3(0, 0.9, 0)),
		"damp": 0.8, "spin": 220.0, "smin": 0.6, "smax": 1.6, "end_scale": 0.0, "expl": float(o.get("expl", 0.85)),
		"c0": JIN_MOTE, "c1": Color(0.7, 0.75, 0.82, 0.0), "hold": 0.5, "radial": float(o.get("radial", 0.0)),
		"dir": o.get("dir", Vector3.UP), "spread": float(o.get("spread", 180.0)), "one_shot": bool(o.get("one_shot", true))}
	if o.has("parent"):
		q["parent"] = o["parent"]
	return _spray(pj, pos, _m_mote(), _mote_mat(), n, life, q)


## Kenarda genişleyen ince silinme halkası (axis = halkanın normali)
static func _jin_ring(pj: PathJutsu, pos: Vector3, axis: Vector3, r0: float, r1: float, dur: float) -> void:
	var m := _glow_mat(Color(0.9, 0.96, 1.0, 0.9), 0.0, 2.5)
	var x := _mi(_m_ring(), m)
	_put(pj, x, pos)
	x.global_basis = _basis_y(axis)
	x.scale = Vector3(r0 * 2.0, 1.0, r0 * 2.0)
	var tw := x.create_tween()
	tw.tween_property(x, "scale", Vector3(r1 * 2.0, 1.0, r1 * 2.0), dur).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	_fade_out(x, m, dur * 0.35, dur * 0.65)


## Silinmiş zemin: pürüzsüz soluk disk, keskin beyaz kenar halkası; yavaş söner
static func _jin_scar(pj: PathJutsu, pos: Vector3, r: float, dur: float) -> void:
	var m := _ripple_mat(Color(0.92, 0.95, 1.0), Color(0.62, 0.66, 0.72), 1.0, 0.0)
	m.set_shader_parameter("pool_a", 0.28)
	m.set_shader_parameter("pool_r", 1.0)
	m.set_shader_parameter("prog", 0.96)
	var x := _mi(_m_disc(), m)
	_put(pj, x, pos + Vector3.UP * 0.04)
	x.scale = Vector3.ONE * r
	_fade_out(x, m, dur * 0.5, dur * 0.5)


## Hazırlık: el önünde tekniğin kendi şeklinde küçük kabuk döner, çekirdek büyür, toz tanecikleri içe çekilir
static func _jin_prep(pj: PathJutsu, c: Node3D, kind: int, dur: float) -> void:
	var root := Node3D.new()
	var shell := _jin_shell(kind, 3.0, 0.07)
	_jp(shell, "near", 0.6)
	if kind == 2:
		shell.scale = Vector3(0.16, 0.26, 0.16)
	elif kind == 3:
		shell.scale = Vector3(0.17, 0.20, 0.17)
	else:
		shell.scale = Vector3.ONE * (0.36 if kind == 0 else 0.20)
	root.add_child(shell)
	var core := _jin_core(0.16, 1.2)
	root.add_child(core)
	core.scale = Vector3.ONE * 0.3
	_avucta(pj, c, root, dur, func() -> void: root.queue_free())
	var fd: Vector3 = c.face_dir()
	root.global_basis = _basis_y(-fd) if kind == 2 else Basis.looking_at(fd, Vector3.UP)
	var tw := root.create_tween().set_parallel(true)
	_jt(tw, shell, "kose", 0.0, 1.0, dur * 0.55)
	tw.tween_property(core, "scale", Vector3.ONE, dur).set_ease(Tween.EASE_IN)


## Toz silme mekaniği (_atomize ile aynı: her düşmana vuruş, yapı hasarı, sarsıntı) + kendi taneciklerimiz
static func _jin_erase(pj: PathJutsu, c: Node3D, pos: Vector3, r: float, id: String, mul: float) -> void:
	for e in pj.enemies_near(c, pos, r):
		pj.hit(c, e.global_position + Vector3.UP, 1.0, pj.inf(c, id, mul, {"knock": 1.0, "kind": "heavy", "hitstop": 0.1}))
		_motes(pj, e.global_position + Vector3.UP, 0.5, 40, 1.3, {"vmin": 0.4, "vmax": 2.2})
	WorldDamage.impact(pos, r, {"dmg": 260.0, "kind": "heavy"})
	_motes(pj, pos, r * 0.8, int(clampf(r * 18.0, 40.0, 160.0)), 1.8, {"vmin": 0.5, "vmax": 3.0})
	if Game.world:
		Game.world.env.screen_flash(0.2)
	pj.shake(0.9)


## Taş sütun (Ryōiki): pürüzlü kaya + sivri tepe, yerden fırlar, sonra çöker
static func _stone_pillar(pj: PathJutsu, p: Vector3, h: float, w: float, tilt: Vector3, dur: float) -> MeshInstance3D:
	var b := MB.new()
	b.add("crag", Vector3(0, h * 0.5, 0), Vector3(w, h, w), STONE, Vector3.ZERO, randi() % 6)
	b.add("cone", Vector3(0, h * 1.02, 0), Vector3(w * 0.5, h * 0.22, w * 0.5), STONE.lightened(0.12), Vector3.ZERO, 6)
	var x := _mi(b.build(), _stone_mat())
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_put(pj, x, p)
	x.rotation_degrees = tilt
	x.scale = Vector3(1, 0.05, 1)
	var tw := x.create_tween()
	tw.tween_property(x, "scale", Vector3.ONE, 0.12).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.tween_interval(dur)
	tw.tween_property(x, "scale", Vector3(1, 0.02, 1), 0.35).set_ease(Tween.EASE_IN)
	tw.tween_callback(x.queue_free)
	return x


static func _chips(pj: PathJutsu, p: Vector3, n: int, spd: float) -> void:
	_spray(pj, p, _m_chip(), _stone_mat(), n, 1.1, {"r": 0.6, "dir": Vector3.UP, "spread": 60.0, "vmin": spd * 0.4, "vmax": spd, "g": Vector3(0, -18, 0),
		"spin": 300.0, "end_scale": 0.7, "c0": Color(1, 1, 1, 1), "c1": Color(1, 1, 1, 1), "hold": 0.9})


## Taş golem yumruğu: avuç + dört boğum + başparmak
static func _stone_fist(s: float) -> MeshInstance3D:
	var b := MB.new()
	b.add("crag", Vector3(0, 0.02, 0.05) * s, Vector3(0.92, 0.80, 0.62) * s, STONE, Vector3(0, 0, 0), 3)
	for j in 4:
		var x := (-0.345 + j * 0.23) * s
		var k := 1.0 - absf(j - 1.4) * 0.07
		b.add("sphere", Vector3(x, -0.36 * s * k, -0.12 * s), Vector3(0.27, 0.27, 0.30) * s * k, STONE.lightened(0.10), Vector3.ZERO, 8)
		b.add("sphere", Vector3(x, -0.38 * s * k, -0.40 * s), Vector3(0.225, 0.24, 0.40) * s * k, STONE.lightened(0.04), Vector3(8, 0, 0), 8)
		b.add("sphere", Vector3(x, -0.12 * s, -0.50 * s), Vector3(0.21, 0.40, 0.23) * s * k, STONE.darkened(0.04), Vector3(-6, 0, 0), 8)
		b.add("sphere", Vector3(x, 0.10 * s, -0.40 * s), Vector3(0.19, 0.20, 0.28) * s * k, STONE.darkened(0.14), Vector3.ZERO, 7)
	b.add("sphere", Vector3(0.42, 0.10, -0.30) * s, Vector3(0.26, 0.28, 0.46) * s, STONE, Vector3(0, 24, 0), 8)
	b.add("sphere", Vector3(0.22, 0.06, -0.62) * s, Vector3(0.46, 0.24, 0.22) * s, STONE.lightened(0.05), Vector3(0, -12, 6), 8)
	b.add("cone", Vector3(0, 0.72, 0.08) * s, Vector3(0.62, 0.95, 0.58) * s, STONE.darkened(0.08), Vector3(180, 0, 0), 9)
	b.add("crag", Vector3(0, 1.05, 0.08) * s, Vector3(0.70, 0.80, 0.66) * s, STONE.darkened(0.12), Vector3.ZERO, 2)
	var x2 := _mi(b.build(), _stone_mat())
	x2.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return x2


## Taş çatlakları (koyu yarıklar) — Ryōiki yumruğu
static func _stone_cracks(pj: PathJutsu, pos: Vector3, r: float, dur: float) -> void:
	var b := MB.new()
	for k in 9:
		var ang := k * TAU / 9.0 + randf_range(-0.25, 0.25)
		var cur := Vector3.ZERO
		for s in 4:
			var nxt := cur + Vector3(cos(ang), 0, sin(ang)) * r * randf_range(0.14, 0.26)
			var xf := _seg_xf(cur, nxt, 0.22 * (1.0 - s * 0.2))
			b.add_xf("box", Transform3D(xf.basis.scaled(Vector3(1, 0.08, 1)), xf.origin), STONE_INK)
			cur = nxt
			ang += randf_range(-0.5, 0.5)
	var m := _flat_mat(Color(1, 1, 1, 0.9))
	var x := _mi(b.build(), m)
	_put(pj, x, pos + Vector3.UP * 0.04)
	var tw := x.create_tween()
	tw.tween_interval(dur * 0.6)
	tw.tween_property(m, "albedo_color:a", 0.0, dur * 0.4)
	tw.tween_callback(x.queue_free)


# ================================================================== JINTON: Genkai Hakuri no Jutsu — Ryōiki
## Altı taş sütun hedefin çevresinden çapraz fırlar, taş golem yumruğu yay çizerek iner (çatlak + kaya parçası);
## sonra hedefte kanonik Toz KÜPÜ: keskin beyaz kenarlı yarı saydam küp patlarcasına açılır, içinde beyaz-sıcak çekirdek
## parlar, içindeki her şey (sütunlar dahil) taneciklere ayrılarak silinir; yerde pürüzsüz silinmiş iz kalır.
static func jinton_genkai_hakuri_ryoiki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.8)
	var tt := pj.tg(c, t, 20.0)
	var d := pj._face(c, tt)
	var cen: Vector3 = pj.gp(tt.global_position if tt else c.global_position + d * 9.0)
	Sfx.play("earth", cen, 0.8)
	var pillars := []
	for k in 6:
		var kk := k
		var rise := func() -> void:
			var a := kk * TAU / 6.0 + 0.4
			var p: Vector3 = pj.gp(cen + Vector3(cos(a), 0, sin(a)) * 2.2)
			pillars.append(_stone_pillar(pj, p, randf_range(3.2, 4.6), 1.1, Vector3(-sin(a) * 16.0, 0, cos(a) * 16.0), 1.6))
			_chips(pj, p, 6, 7.0)
			if pj.live(c):
				pj.hit(c, p + Vector3.UP, 1.9, pj.inf(c, "jinton_genkai_hakuri_ryoiki", 0.15, {"knock": 0.0, "launch": 2.0, "kind": "heavy", "element": "doton"}))
		pj.after(0.1 + k * 0.07, rise)
	# golemin yumruğu: yandan yükselir, hedefin üstüne iner
	var fist_go := func() -> void:
		var from: Vector3 = pj.gp(cen - d * 5.0) + Vector3.UP * 0.5
		var fist := _stone_fist(3.0)
		_put(pj, fist, from)
		_chips(pj, from, 10, 8.0)
		var fist_kutu := [fist]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var arc := func(_i: int, k: float) -> void:
			var fist_can = VFX.canli(fist_kutu)
			if is_instance_valid(fist_can):
				fist_can.global_position = from.lerp(cen + Vector3.UP * 1.2, k) + Vector3.UP * sin(k * PI) * 5.0
				fist_can.rotation.x = -k * 1.2
		var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var fist_kutu2 := [fist]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		var slam := func() -> void:
			var c_can: Node3D = VFX.canli(c_kutu)
			var fist_can = VFX.canli(fist_kutu2)
			if is_instance_valid(fist_can):
				_chips(pj, fist_can.global_position, 16, 11.0)
				fist_can.queue_free()
			_stone_cracks(pj, cen, 6.0, 5.0)
			if pj.live(c_can):
				pj.hit(c_can, cen + Vector3.UP, 3.2, pj.inf(c_can, "jinton_genkai_hakuri_ryoiki", 0.7, {"knock": 0.0, "kind": "heavy", "element": "doton", "stun": 1.0, "hitstop": 0.1}))
			pj.shake(0.9)
			Sfx.play("boom", cen, 0.8)
		pj.every(0.4, 1.0 / 60.0, arc, slam)
	pj.after(0.6, fist_go)
	_jin_prep(pj, c, 0, 1.5)
	var finish := func() -> void:
		if not pj.live(c):
			return
		var sil := _jin_shell(3, 6.0, 0.03)
		_put(pj, sil, cen + Vector3.UP * 4.2)
		sil.scale = Vector3(3.6, 4.2, 3.6)
		_jp(sil, "kose", 0.0)
		_jp(sil, "yuz", 0.0)
		var tw := sil.create_tween()
		_jt(tw, sil, "kose", 0.0, 1.0, 0.10)
		_jt(tw.parallel(), sil, "yuz", 0.0, 1.0, 0.18)
		_jt(tw, sil, "glow", 0.0, 1.0, 0.02)
		var hit_now := func() -> void:
			_jin_erase(pj, c, cen + Vector3.UP * 1.5, 3.6, "jinton_genkai_hakuri_ryoiki", 1.8)
			for pl in pillars:
				if is_instance_valid(pl):
					_motes(pj, (pl as Node3D).global_position + Vector3.UP * 2.0, 1.2, 40, 1.4)
					(pl as Node3D).queue_free()
			_jin_scar(pj, cen, 3.8, 4.0)
		tw.tween_callback(hit_now)
		tw.tween_interval(0.16)
		_jt(tw, sil, "glow", 1.0, 0.0, 0.22)               # önce iç hacim boşalır
		_jt(tw.parallel(), sil, "yuz", 1.0, 0.0, 0.26)
		tw.tween_interval(0.12)
		_jt(tw, sil, "fade", 1.0, 0.0, 0.30)               # sonra daire kenarlar silinir
		tw.tween_callback(sil.queue_free)
		Sfx.play("genjutsu", cen, 1.5)
	pj.after(1.3, finish)


# ================================================================== JINTON: Sōsai (Toz Kalkanı)
## Önünde iç içe iki küp: dış küp yavaşça yuvarlanır, iç küp ters döner, ortada beyaz-sıcak çekirdek; gelen teknikler küpe
## değince keskin bir halka çakıp taneciklere ayrılır; içine giren düşman dağılır.
static func jinton_sosai(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.5)
	var root := Node3D.new()
	_put(pj, root, c.global_position + Vector3.UP * 1.3 + c.face_dir() * 1.9)
	var yarim := []
	for sg in [-1.0, 1.0]:   # biri senden, biri karşıdan gelen iki hacim
		var h := _jin_shell(0, 4.0, 0.03)
		h.scale = Vector3(2.5, 2.5, 1.5)
		h.position.z = sg * 1.9
		root.add_child(h)
		yarim.append(h)
	var cube := _jin_shell(0, 2.0, 0.03)   # kesişim: ince parlak düzlem
	cube.scale = Vector3(2.5, 2.5, 0.07)
	root.add_child(cube)
	_jp(cube, "fade", 0.0)
	var isk := OmniLight3D.new()
	isk.light_color = Color(0.79, 0.96, 1.0)
	isk.light_energy = 1.6
	isk.omni_range = 6.0
	root.add_child(isk)
	var parla := {"v": 0.0}
	Sfx.play("genjutsu", c.global_position, 2.0)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var root_kutu := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var guard := func(i: int, k: float) -> void:
		var c_can: Node3D = VFX.canli(c_kutu)
		var root_can = VFX.canli(root_kutu)
		if not is_instance_valid(root_can) or not pj.live(c_can):
			return
		var o: Vector3 = c_can.global_position + Vector3.UP * 1.3 + c_can.face_dir() * 1.9
		root_can.global_position = o
		root_can.global_basis = Basis.looking_at(c_can.face_dir(), Vector3.UP)
		var giris := 1.0 - pow(1.0 - clampf(k * 7.0, 0.0, 1.0), 3.0)
		var son := clampf((1.0 - k) * 7.0, 0.0, 1.0)
		parla["v"] = move_toward(float(parla["v"]), 0.0, 0.07)
		for q in 2:
			var sg := -1.0 if q == 0 else 1.0
			yarim[q].position.z = sg * lerpf(1.9, 0.62, giris)
			yarim[q].scale.z = lerpf(1.5, 1.15, giris)
			_jp(yarim[q], "yuz", 0.75 * son)
			_jp(yarim[q], "fade", son * lerpf(1.0, 0.55, giris))   # iki taraf birlikte söner
		_jp(cube, "fade", smoothstep(0.7, 1.0, giris) * son)
		_jin_glow(cube, 0.42 + 0.58 * float(parla["v"]))
		isk.light_energy = (1.2 + 3.0 * float(parla["v"])) * son
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if is_instance_valid(p) and p.get("shooter") != c_can and p.global_position.distance_to(o) < 2.8:
				var pp: Vector3 = p.global_position
				_motes(pj, pp, 0.35, 22, 0.9, {"vmin": 0.5, "vmax": 2.5})
				_jin_ring(pj, pp, (pp - o).normalized(), 0.1, 0.9, 0.3)
				parla["v"] = 1.0
				p.queue_free()
		if i % 16 == 8:
			for e in pj.enemies_near(c_can, o, 2.2):
				_jin_erase(pj, c_can, e.global_position + Vector3.UP, 1.0, "jinton_sosai", 0.45)
	var root_kutu2 := [root]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var end := func() -> void:
		var root_can = VFX.canli(root_kutu2)
		if is_instance_valid(root_can):
			_motes(pj, root_can.global_position, 0.9, 40, 1.0)
			root_can.queue_free()
	pj.every(2.5, 1.0 / 40.0, guard, end)


# ================================================================== JINTON: Kyū (Toz Küresi)
## Yavaş ilerleyen yarı saydam küre: parlak dış çizgi, kayan enlem halkaları, ekvator çizgisi, içte beyaz-sıcak çekirdek;
## ardında sürekli dağılan tanecik izi, geçtiği zeminde pürüzsüz silinmiş daireler kalır.
static func jinton_kyu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var d := pj.fwd(c, t)
	_jin_prep(pj, c, 1, 0.7)
	Sfx.play("genjutsu", c.global_position, 1.4)
	var go := func() -> void:
		if not pj.live(c):
			return
		var ball := Node3D.new()
		var shell := _jin_shell(1, 6.0, 0.03)
		shell.scale = Vector3.ONE * 2.0
		ball.add_child(shell)
		ball.add_child(_jin_core(0.62, 2.6))
		var from := c.global_position + Vector3.UP * 2.2 + d * 3.0
		var on_hit := func(p, _h) -> void:
			_motes(pj, p, 0.6, 40, 1.1, {"vmin": 1.0, "vmax": 4.0})
		var pr: Projectile = pj.shot(c, from, d, 8.0, ball, pj.inf(c, "jinton_kyu", 2.8, {"knock": 1.0, "kind": "heavy", "element": "jinton", "hitstop": 0.08}), null, true, 3.6, on_hit)
		if pr:
			pr.radius = 2.1
			pr.blockable = false
			_motes(pj, ball.global_position, 1.8, 40, 1.2, {"one_shot": false, "expl": 0.0, "vmin": 0.1, "vmax": 0.8, "parent": ball})
			shell.scale = Vector3.ONE * 0.2
			var gt := shell.create_tween()
			gt.tween_property(shell, "scale", Vector3.ONE * 2.0, 0.25).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
			var acc := {"t": 0.0}
			var tick := func(p, dt) -> void:
				acc["t"] += dt
				if is_instance_valid(shell):
					shell.rotate_y(dt * 0.8)
				for q in pj.get_tree().get_nodes_in_group("projectiles"):
					if q != p and is_instance_valid(q) and q.get("shooter") != c and q.global_position.distance_to(p.global_position) < 2.5:
						_motes(pj, q.global_position, 0.3, 18, 0.8, {"vmin": 0.5, "vmax": 2.0})
						_jin_glow(shell, 0.8)
						q.queue_free()
				if acc["t"] > 0.4:
					acc["t"] = 0.0
					WorldDamage.impact(p.global_position, 2.2, {"dmg": 260.0, "kind": "heavy"})
					_jin_scar(pj, pj.gp(p.global_position), 2.0, 2.4)
					_jin_glow(shell, 0.0)
			pr.on_tick = tick
	pj.after(0.6, go)


# ================================================================== JINTON: Sen (Toz Konisi)
## El önünde küçük koni hızla döner; sonra kalem inceliğinde, uca doğru daralan 30 m'lik keskin kenarlı koni ışın:
## boyunca kayan halka çizgileri, dipte beyaz-sıcak parlama; değdiği her hedefte iğne deliği kadar silinme + ince halka.
static func jinton_sen(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.6)
	var tt := pj.tg(c, t, 30.0)
	_jin_prep(pj, c, 2, 0.24)
	var go := func() -> void:
		if not pj.live(c):
			return
		var a := pj.hand_pos(c)
		var d := pj.aim_at(c, tt if pj.live(tt) else null, a)
		var cz := _mi(_m_jcyl(), _mat("sen", SEN_SHADER))
		_put(pj, cz, a + d * 15.0)
		cz.global_basis = _basis_y(d)
		cz.scale = Vector3(0.055, 15.0, 0.055)
		var tw := cz.create_tween()
		tw.tween_method(func(v: float): _jp(cz, "boy", v), 0.0, 1.0, 0.05)
		tw.tween_interval(0.16)
		tw.tween_method(func(v: float): _jp(cz, "ince", v), 1.0, 0.0, 0.14)
		tw.tween_callback(cz.queue_free)
		_light(pj, a, Color(0.79, 0.96, 1.0), 2.5, 4.0, 0.25)
		for e in pj.enemies_near(c, a + d * 15.0, 17.0):
			var rel: Vector3 = e.global_position + Vector3.UP - a
			var along := rel.dot(d)
			if along > 0.0 and along < 30.0 and (rel - d * along).length() < 1.1:
				var o: Vector3 = e.global_position + Vector3.UP
				_motes(pj, o, 0.2, 18, 0.9, {"vmin": 1.0, "vmax": 3.0, "dir": d, "spread": 35.0})
				e.take_hit(pj.inf(c, "jinton_sen", 2.7, {"knock": 2.0, "kind": "heavy", "element": "jinton", "armor_break": 0.3, "unblockable": true}))
		Sfx.play("genjutsu", a, 2.4)
	pj.after(0.22, go)


# ================================================================== JINTON: Entō (Toz Silindiri)
## Ellerin arasında küçük silindir döner; gökten 14 m yarıçaplı dev yarı saydam silindir iner (alt ve üst kenar daireleri
## keskin beyaz, gövdede aşağı akan halka çizgileri), yere değince içi beyaz-sıcak dolar, tüm alan taneciklere ayrılır,
## zeminde geniş halka yayılır ve pürüzsüz silinmiş daire uzun süre kalır.
static func jinton_ento(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	_jin_prep(pj, c, 3, 0.9)
	# --- c_jinton_ento
	var center: Vector3 = pj.gp(Jutsu._aim_ground(c, t, 18.0, 40.0))
	var cyl := _jin_shell(3, 14.0, 0.02)
	_jp(cyl, "near", 5.0)
	_jp(cyl, "kesit", 1.0)
	_jp(cyl, "yuz", 0.0)
	_put(pj, cyl, center + Vector3.UP * 14.0)
	cyl.scale = Vector3(14.0, 14.0, 14.0)
	var tw := cyl.create_tween()
	_jt(tw, cyl, "yuz", 0.0, 1.0, 0.12)                                     # yerdeki ve gökteki daire + iki yan çizgi
	_jt(tw, cyl, "kesit", 1.0, -1.0, 0.38).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)   # üst kesit beyaz çemberle iner
	var land := func() -> void:
		_jin_erase(pj, c, center + Vector3.UP * 2.0, 14.0, "jinton_ento", 3.5)
		_jin_scar(pj, center, 14.0, 6.0)
		_light(pj, center + Vector3.UP * 4.0, Color(0.79, 0.96, 1.0), 5.0, 40.0, 0.9)
	tw.tween_callback(land)
	_jt(tw, cyl, "glow", 0.0, 0.72, 0.10)
	tw.tween_interval(0.12)
	_jt(tw, cyl, "glow", 0.72, 0.0, 0.30)
	_jt(tw.parallel(), cyl, "yuz", 1.0, 0.0, 0.34)
	_jt(tw, cyl, "fade", 1.0, 0.0, 0.30)
	tw.tween_callback(cyl.queue_free)
	pj.busy(c, 1.0)
	Sfx.play("genjutsu", c.global_position, 1.5)


# ================================================================== JINTON: Genkai Hakuri no Jutsu
## Avuçlar arasında ışık noktası + küçük küp; eller ayrılınca küp hedefe gider ve büyür, nokta son anda hacmi doldurur,
## yüzler söner, kenar çizgileri en son kapanır. Süre ve hasar eskisiyle aynı (1.45 sn).
static func jinton_genkai_hakuri_no_jutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt := pj.tg(c, t, 40.0)
	var pos: Vector3 = (tt.global_position + Vector3.UP) if tt else Jutsu._aim_ground(c, t, 18.0, 40.0) + Vector3.UP
	pj.after(1.2, func() -> void: WorldDamage.impact(pos, 5.0, {"dmg": 260.0, "kind": "heavy"}))
	var root := Node3D.new()
	var kup := _jin_shell(0, 5.0, 0.03)
	_jp(kup, "near", 0.6)
	kup.scale = Vector3.ONE * 0.42
	root.add_child(kup)
	var core := _jin_core(0.20, 1.6)
	root.add_child(core)
	core.scale = Vector3.ONE * 0.4
	var k0 := kup.create_tween()
	_jt(k0, kup, "kose", 0.0, 1.0, 0.4)
	core.create_tween().tween_property(core, "scale", Vector3.ONE, 0.6)
	var git := func() -> void:
		var tw := root.create_tween()
		tw.tween_property(root, "global_position", pos, 0.25).set_ease(Tween.EASE_IN_OUT).set_trans(Tween.TRANS_QUAD)
		tw.tween_callback(func() -> void: _jp(kup, "near", 3.0))
		tw.tween_property(kup, "scale", Vector3.ONE * 8.0, 0.25).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
		tw.parallel().tween_property(core, "scale", Vector3.ONE * 3.0, 0.25)
		tw.tween_interval(0.20)
		tw.tween_property(core, "scale", Vector3.ONE * 34.0, 0.15).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		_jt(tw.parallel(), kup, "glow", 0.0, 1.0, 0.15)
		tw.tween_callback(func() -> void:
			core.queue_free()
			if is_instance_valid(c):
				Combat.hit_sphere(c, pos, 5.0, Jutsu._inf(c, "jinton_genkai_hakuri_no_jutsu", 3.0, {"knock": 2.0}))
			_motes(pj, pos, 3.4, 130, 1.8, {"vmin": 0.5, "vmax": 3.0})
			_jin_scar(pj, pj.gp(pos), 4.0, 4.0)
			pj.shake(1.0))
		_jt(tw, kup, "glow", 1.0, 0.0, 0.18)
		_jt(tw.parallel(), kup, "yuz", 1.0, 0.0, 0.22)
		tw.tween_interval(0.10)
		_jt(tw, kup, "fade", 1.0, 0.0, 0.28)
		tw.tween_callback(root.queue_free)
	_avucta(pj, c, root, 0.6, git)
	root.global_basis = Basis.looking_at(c.face_dir(), Vector3.UP)
	Sfx.play("genjutsu", c.global_position, 1.6)


# ================================================================== JINTON: Kaku
## Sekiz köşe sırayla yanar, kenarlar kapanır, saydam yüzler oluşur; iç kütle büyürken dış kare sınırı yerinde kalır.
static func jinton_kaku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	_jin_prep(pj, c, 0, 0.35)
	var pos: Vector3 = pj.gp(Jutsu._aim_ground(c, t, 16.0, 40.0)) + Vector3.UP * 4.0
	var kup := _jin_shell(0, 6.0, 0.022)
	_put(pj, kup, pos)
	kup.global_basis = Basis.looking_at(c.face_dir(), Vector3.UP)
	kup.scale = Vector3.ONE * 9.0
	_jp(kup, "kose", 0.0)
	_jp(kup, "yuz", 0.0)
	var ic := _jin_shell(0, 2.0, 0.01)   # iç kütle
	_put(pj, ic, pos)
	ic.global_basis = kup.global_basis.orthonormalized()
	ic.scale = Vector3.ONE * 0.05
	_jp(ic, "kose", 0.0)
	var tw := kup.create_tween()
	_jt(tw, kup, "kose", 0.0, 1.0, 0.40)
	_jt(tw, kup, "yuz", 0.0, 1.0, 0.25)
	tw.tween_property(ic, "scale", Vector3.ONE * 8.7, 0.30).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_jt(tw.parallel(), ic, "glow", 0.35, 1.0, 0.30)
	tw.tween_callback(func() -> void:
		if is_instance_valid(c):
			_jin_erase(pj, c, pos, 5.5, "jinton_kaku", 3.0)
		_jin_scar(pj, pj.gp(pos), 4.6, 4.0))
	_jt(tw, ic, "fade", 1.0, 0.0, 0.25)
	_jt(tw.parallel(), kup, "yuz", 1.0, 0.0, 0.25)
	tw.tween_callback(ic.queue_free)
	tw.tween_interval(0.12)
	_jt(tw, kup, "fade", 1.0, 0.0, 0.3)
	tw.tween_callback(kup.queue_free)
	Sfx.play("genjutsu", c.global_position, 1.7)


# ================================================================== JINTON: Ensui
## Ellerin arasında tek tepe noktası, ileride elips taban; iç ışık dar uçtan geniş ağza yürür.
static func jinton_ensui(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var d: Vector3 = Jutsu._aim(c, t)
	var a: Vector3 = Jutsu._hand(c)
	var koni := _jin_shell(2, 6.0, 0.05)
	_put(pj, koni, a + d * 20.0)
	var yan := d.cross(Vector3.UP).normalized()
	koni.global_basis = Basis(yan, -d, yan.cross(-d))
	koni.scale = Vector3(2.7, 20.0, 1.7)
	_jp(koni, "yuz", 0.0)
	var uc := _jin_core(0.42, 3.0)
	_put(pj, uc, a)
	var tw := koni.create_tween()
	_jt(tw, koni, "yuz", 0.0, 1.0, 0.10)
	_jt(tw, koni, "glow", 0.0, 1.0, 0.15)
	tw.tween_interval(0.22)
	_jt(tw, koni, "fade", 1.0, 0.0, 0.25)
	tw.tween_callback(koni.queue_free)
	var ut := uc.create_tween()
	ut.tween_interval(0.4)
	ut.tween_property(uc, "scale", Vector3.ONE * 0.02, 0.2)
	ut.tween_callback(uc.queue_free)
	pj.after(0.25, func() -> void:
		if not is_instance_valid(c):
			return
		for k in 8:
			_jin_erase(pj, c, a + d * (5.0 + k * 5.0), 2.2 + k * 0.1, "jinton_ensui", 0.9))
	pj.busy(c, 0.7)
	Sfx.play("genjutsu", a, 1.9)


# ================================================================== JINTON: Bunretsu
## Bölünen iki yarımdan aynı hedefe gelen iki düz ışın: birleşim noktası hedef yüksekliğinde bir küre olarak tutulur.
static func bunretsu_isin(pj: PathJutsu, a: Vector3, b: Vector3) -> void:
	var L := maxf(0.2, a.distance_to(b))
	var x := _jin_shell(3, 4.0, 0.05)
	_put(pj, x, a.lerp(b, 0.5))
	x.global_basis = _basis_y(b - a)
	x.scale = Vector3(0.05, L * 0.5, 0.05)
	_jp(x, "glow", 0.55)
	var tw := x.create_tween()
	tw.tween_property(x, "scale", Vector3(0.62, L * 0.5, 0.62), 0.12).set_ease(Tween.EASE_OUT)
	tw.tween_interval(0.3)
	_jt(tw, x, "fade", 1.0, 0.0, 0.18)
	tw.tween_callback(x.queue_free)


static func bunretsu_birlesim(pj: PathJutsu, c: Node3D, mid: Vector3) -> void:
	var kure := _jin_shell(1, 4.0, 0.04)
	_put(pj, kure, mid)
	kure.scale = Vector3.ONE * 0.15
	var core := _jin_core(1.2, 4.0)
	_put(pj, core, mid)
	core.scale = Vector3.ONE * 0.3
	var tw := kure.create_tween()
	tw.tween_interval(0.12)
	tw.tween_property(kure, "scale", Vector3.ONE * 3.0, 0.22).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(core, "scale", Vector3.ONE * 2.2, 0.22)
	tw.tween_callback(func() -> void:
		if is_instance_valid(c):
			_jin_erase(pj, c, mid, 4.2, "jinton_bunretsu_genkai_hakuri", 3.4))
	_jt(tw, kure, "glow", 0.0, 0.9, 0.08)
	tw.tween_interval(0.12)
	_jt(tw, kure, "fade", 1.0, 0.0, 0.25)
	tw.parallel().tween_property(core, "scale", Vector3.ONE * 0.02, 0.2)
	tw.tween_callback(core.queue_free)
	tw.tween_callback(kure.queue_free)


## Chōhōtai prizması: dört uzun kenar paralel, dar uç yüzü parlak
static func chohotai_prizma(L: float) -> Node3D:
	var root := Node3D.new()
	var pz := _jin_shell(0, 4.0, 0.07)
	pz.scale = Vector3(1.1, 1.1, L)
	pz.position.z = -L * 0.5
	root.add_child(pz)
	var ozu := _jin_shell(0, 2.0, 0.02)
	ozu.scale = Vector3(0.34, 0.34, L * 0.995)
	ozu.position.z = -L * 0.5
	_jp(ozu, "glow", 0.75)
	root.add_child(ozu)
	var uc := _jin_shell(0, 2.0, 0.10)   # dar uç yüzü
	uc.scale = Vector3(1.12, 1.12, 0.10)
	uc.position.z = -L
	_jp(uc, "glow", 0.8)
	root.add_child(uc)
	return root
