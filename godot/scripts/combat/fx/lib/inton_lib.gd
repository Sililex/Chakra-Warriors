extends RefCounted
## Inton yapı taşları: gölge gövde (büyüyen, ucu incelen boru), gölge el, yere yatık gölge, ince ışık şeridi, donmuş beden
## kopyası, kayan / bükülen / ters dönen manzara dilimi, taç yaprağı ve tüy sürüsü. Her renk kartın üç tonundan gelir.

const GOLGE := [Color("141422"), Color("262538"), Color("514C61")]
const KIZIL := [Color("1A131D"), Color("AE2533"), Color("EF635D")]
const KAN := [Color("1B111D"), Color("8F1728"), Color("EF484F")]
const SIS := [Color("39404B"), Color("889BA7"), Color("E6ECEE")]
const CICEK := [Color("3A384D"), Color("9D5067"), Color("F0B5BA")]
const YANG := [Color("5D3428"), Color("C47844"), Color("F8D979")]
const MOR := [Color("241A36"), Color("7A56B4"), Color("D8C4F4")]
const BAG := [Color("17141F"), Color("3B3350"), Color("8E7FB0")]
const KIRAZ := [Color("1F1524"), Color("C2476F"), Color("FFC1D6")]
const KABUS := [Color("1B1014"), Color("6E2A22"), Color("E07A3C")]
const SES := [Color("24343A"), Color("6FA7A4"), Color("DDF5EC")]
const ANI := [Color("2E2A26"), Color("9C8B6C"), Color("EFE3C2")]

static var _c := {}


static func cached(k: String, f: Callable):
	if not _c.has(k):
		_c[k] = f.call()
	return _c[k]


const GUR := """
float ih(vec3 p) {
	p = mod(p, 241.0);   // harita merkezinden uzakta sayı hassasiyeti düşüp desen hücre hücre kırılmasın
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.x + p.y) * p.z);
}
float ivn(vec3 x) {
	vec3 i = floor(x);
	vec3 f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(ih(i), ih(i + vec3(1, 0, 0)), f.x), mix(ih(i + vec3(0, 1, 0)), ih(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(ih(i + vec3(0, 0, 1)), ih(i + vec3(1, 0, 1)), f.x), mix(ih(i + vec3(0, 1, 1)), ih(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
"""

const RENK := """
uniform vec3 c0 : source_color = vec3(0.08, 0.08, 0.13);
uniform vec3 c1 : source_color = vec3(0.15, 0.15, 0.22);
uniform vec3 c2 : source_color = vec3(0.32, 0.30, 0.38);
"""

## Gövde: CUSTOM0 = halkanın merkezi. bas / kuy arasında görünür, iki uca doğru incelir. egil: tepe kayması (y² ile)
const GOVDE_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, shadows_disabled;
""" + RENK + """
uniform float lif = 0.0;
instance uniform float bas = 1.0;
instance uniform float kuy = 0.0;
instance uniform float fade = 1.0;
instance uniform float parla = 0.0;
instance uniform float yakin = 1.2;
instance uniform vec3 egil = vec3(0.0);
instance uniform float boy = 4.0;
instance uniform float titre = 0.0;
varying vec3 wp;
varying vec3 wn;
""" + GUR + """
void vertex() {
	float k = smoothstep(bas, bas - 0.16, UV.x);
	if (bas >= 1.0) {
		k = 1.0;
	}
	if (kuy > 0.0) {
		k *= smoothstep(kuy, kuy + 0.14, UV.x);
	}
	VERTEX = mix(CUSTOM0.xyz, VERTEX, k);
	float yy = clamp(VERTEX.y / boy, 0.0, 1.5);
	VERTEX += egil * yy * yy;
	VERTEX += vec3(sin(TIME * 41.0 + UV.x * 23.0), 0.0, cos(TIME * 37.0 + UV.x * 19.0)) * titre;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}
void fragment() {
	if (UV.x > bas || UV.x < kuy) {
		discard;
	}
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float n = ivn(wp * vec3(2.6, 1.7, 2.6) + vec3(0.0, -TIME * 0.5, 0.0));
	n = mix(n, ivn(wp * vec3(11.0, 0.9, 11.0)) * 0.75 + n * 0.25, lif);
	float ust = wn.y * 0.5 + 0.5;
	vec3 col = mix(c0, c1, smoothstep(0.30, 1.0, ust * 0.7 + n * 0.5));
	col = mix(col, c2, smoothstep(0.38, 0.95, fr + (n - 0.5) * 0.4) * 0.95);
	col = mix(col, c2 * 1.25, parla);
	ALBEDO = col;
	ALPHA = fade * smoothstep(yakin * 0.35, yakin, -VERTEX.z);
}
"""

## Yere yatık gölge lekesi: kenarı yumuşak, dalgalı; içinde hafif akan ton
const LEKE_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + RENK + """
instance uniform float bas = 1.0;
instance uniform float fade = 1.0;
instance uniform float tohum = 0.0;
instance uniform float isik = 0.0;
varying vec3 wp;
""" + GUR + """
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float d = length(p);
	float a = atan(p.y, p.x);
	float n = ivn(vec3(cos(a) * 1.7, sin(a) * 1.7, tohum + TIME * 0.35)) * 0.6 + ivn(vec3(cos(a) * 4.0, sin(a) * 4.0, tohum - TIME * 0.5)) * 0.3;
	float r = bas * (0.62 + n * 0.36);
	float ic = 1.0 - smoothstep(r - 0.16, r, d);
	float kenar = smoothstep(r - 0.24, r - 0.10, d) * ic;
	float ak = ivn(vec3(wp.xz * 1.6, TIME * 0.4));
	vec3 col = mix(c0, c1, ak * 0.7);
	col = mix(col, c2, kenar * 0.75);
	ALBEDO = col * (1.0 + isik * 0.8);
	ALPHA = ic * fade * (0.80 + 0.12 * ak) * smoothstep(0.4, 1.2, -VERTEX.z);
}
"""

## Şerit: UV.x boyunca, UV.y enine. mod 0 ışık (parlak ince öz + yumuşak hale), mod 1 gölge (koyu gövde + aydınlık kenar)
const SERIT_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + RENK + """
uniform float mod_ = 0.0;
uniform float guc = 1.0;
varying vec3 wp;
""" + GUR + """
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	float y = abs(UV.y * 2.0 - 1.0);
	float n = ivn(vec3(wp * 3.0) + vec3(TIME * 0.4));
	if (mod_ < 0.5) {
		float oz = 1.0 - smoothstep(0.05, 0.42, y);
		float hale = pow(1.0 - y, 2.0);
		vec3 col = mix(c1, c2, smoothstep(0.1, 0.8, hale + (n - 0.5) * 0.2));
		col = mix(col, c2 + vec3(0.12), oz);
		ALBEDO = col * (1.0 + oz * 0.7 * guc);
		ALPHA = clamp(hale * 0.7 + oz, 0.0, 1.0) * COLOR.a;
	} else {
		float g = 1.0 - smoothstep(0.62 + (n - 0.5) * 0.3, 0.96, y);
		float ke = smoothstep(0.40, 0.72, y) * g;
		vec3 col = mix(mix(c0, c1, n * 0.8), c2, ke * 0.7);
		ALBEDO = col;
		ALPHA = g * COLOR.a * 0.96;
	}
	ALPHA *= smoothstep(0.35, 1.1, -VERTEX.z);
}
"""

## Donmuş beden: govde = iç dolgu, kenar = çevre ışığı, alt = alttan silinme, sil = parçalı sönme, dilim = yatay sis dilimi,
## soy = kâğıt gibi yandan soyulma
const KOPYA_SH := """
shader_type spatial;
render_mode unshaded, cull_back, depth_prepass_alpha, shadows_disabled;
""" + RENK + """
instance uniform float fade = 1.0;
instance uniform float govde = 0.5;
instance uniform float kenar = 0.9;
instance uniform float alt = 0.0;
instance uniform float sil = 0.0;
instance uniform float dilim = 0.0;
instance uniform float soy = 0.0;
instance uniform float boy = 1.8;
instance uniform vec3 taban = vec3(0.0);
varying vec3 lp;
varying float sy;
""" + GUR + """
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	lp = w - taban;
	vec3 sag = INV_VIEW_MATRIX[0].xyz;
	float q = floor(lp.y * 7.0);
	float yon = mod(q, 2.0) * 2.0 - 1.0;
	w += sag * yon * dilim * (0.45 + 0.55 * ih(vec3(q, 3.0, 1.0)));
	// soyulma: sağ kenardan başlayan kıvrılma
	float x = dot(lp, sag) / boy + 0.5;
	sy = smoothstep(0.0, 0.35, soy * 1.5 - (1.0 - x));
	w += (INV_VIEW_MATRIX[2].xyz * 0.30 + sag * 0.35 + vec3(0.0, 0.18, 0.0)) * sy * sy * boy * 0.5;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
void fragment() {
	float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float n = ivn(lp * vec3(5.0, 3.0, 5.0) + vec3(0.0, -TIME * 0.4, 0.0));
	float h = clamp(lp.y / boy, 0.0, 1.0);
	vec3 col = mix(c0, c1, smoothstep(0.1, 1.0, h * 0.7 + n * 0.5));
	float ke = smoothstep(0.35, 0.95, fr);
	col = mix(col, c2, clamp(ke * kenar + sy * 0.6, 0.0, 1.0));
	float a = clamp(govde + ke * kenar, 0.0, 1.0);
	a *= smoothstep(alt - 0.18, alt + 0.22, h + (n - 0.5) * 0.25 + 0.0001) * step(0.0001, alt) + step(alt, 0.0001);
	float es = sil * 1.25 - 0.12;
	a *= smoothstep(es, es + 0.12, n * 0.6 + (1.0 - h) * 0.4) * step(0.0001, sil) + step(sil, 0.0001);
	a *= 1.0 - smoothstep(0.55, 1.0, sy);
	if (dilim > 0.001) {
		float b = abs(fract(lp.y * 7.0) - 0.5) * 2.0;
		a *= 1.0 - smoothstep(0.75 - dilim, 1.0 - dilim * 0.6, b);
	}
	ALBEDO = col;
	ALPHA = clamp(a * fade, 0.0, 1.0) * smoothstep(0.4, 1.2, -VERTEX.z);
}
"""

## Manzara dilimi: arkasındaki görüntüyü kaydırır / içe büker / ters çevirir. bicim 0 yumuşak elips, 1 dikey dilim (iki ince kenar)
const DILIM_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + RENK + """
uniform sampler2D ekran : hint_screen_texture, repeat_disable, filter_linear;
uniform float bicim = 0.0;
instance uniform vec2 kay = vec2(0.0);
instance uniform float buk = 0.0;
instance uniform float ayna = 0.0;
instance uniform float ton = 0.0;
instance uniform float cizgi = 0.0;
instance uniform float fade = 1.0;
varying vec2 mrk;
""" + GUR + """
void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(INV_VIEW_MATRIX[0].xyz * length(MODEL_MATRIX[0].xyz), 0.0), vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0),
		vec4(INV_VIEW_MATRIX[2].xyz, 0.0), MODEL_MATRIX[3]);
	vec4 cl = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0));
	mrk = cl.xy / max(cl.w, 0.001) * vec2(0.5, 0.5) + 0.5;
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	vec2 m = vec2(mrk.x, 1.0 - mrk.y);
	float d = length(p);
	float ic = bicim < 0.5 ? 1.0 - smoothstep(0.55, 1.0, d) : (1.0 - smoothstep(0.93, 1.0, abs(p.x))) * (1.0 - smoothstep(0.45, 1.0, abs(p.y)));
	vec2 uv = SCREEN_UV;
	uv += (uv - m) * vec2(-2.0 * ayna, 0.0);
	uv += (uv - m) * buk * ic;
	uv += kay * (bicim < 0.5 ? ic : 1.0);
	uv = 1.0 - abs(1.0 - abs(uv));   // ekran kenarında çizgi çizgi uzamasın: aynala
	vec3 col = textureLod(ekran, clamp(uv, vec2(0.002), vec2(0.998)), 0.0).rgb;
	float g = dot(col, vec3(0.3, 0.55, 0.15));
	vec3 boya = mix(c0, c1, smoothstep(0.02, 0.35, g));
	boya = mix(boya, c2, smoothstep(0.3, 0.9, g));
	col = mix(col, boya, ton);
	float kn = bicim < 0.5 ? smoothstep(0.78, 0.805, d) * (1.0 - smoothstep(0.805, 0.84, d)) : smoothstep(0.90, 0.955, abs(p.x)) * (1.0 - smoothstep(0.955, 1.0, abs(p.x))) * (1.0 - smoothstep(0.2, 0.9, abs(p.y)));
	col = mix(col, c2 * 1.2, kn * cizgi);
	ALBEDO = col;
	ALPHA = clamp(ic + kn * cizgi * 0.5, 0.0, 1.0) * fade * smoothstep(0.6, 1.6, -VERTEX.z);
}
"""

## Kameraya dönük yumuşak ışık lekesi; yildiz > 0 ince dört kol
const NOKTA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
""" + RENK + """
instance uniform float fade = 1.0;
instance uniform float yildiz = 0.0;
instance uniform float koyu = 0.0;
instance uniform float sis = 0.0;
uniform sampler2D derin : hint_depth_texture, filter_nearest;
varying vec3 oz;
varying vec2 oy;
""" + GUR + """
void vertex() {
	oz = MODEL_MATRIX[3].xyz;
	oy = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz));
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * length(MODEL_MATRIX[0].xyz), INV_VIEW_MATRIX[1] * length(MODEL_MATRIX[1].xyz), INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float d = length(p);
	float h = pow(clamp(1.0 - d, 0.0, 1.0), 2.0);
	float kol = clamp(1.0 - abs(p.x) * 14.0 * (0.3 + abs(p.y)) - abs(p.y), 0.0, 1.0) + clamp(1.0 - abs(p.y) * 14.0 * (0.3 + abs(p.x)) - abs(p.x), 0.0, 1.0);
	float m = mix(h, max(h * 0.5, kol), yildiz);
	vec3 ac = mix(c1, c2 * 1.35, smoothstep(0.25, 0.9, m));
	vec3 ko = mix(c1, c0, smoothstep(0.1, 0.7, m));
	ALBEDO = mix(ac, ko, koyu);
	float al = clamp(m * 1.25, 0.0, 1.0);
	if (sis > 0.5) {   // düz tonlu, kenarı yırtık sis: parlak merkez yok
		float n = ivn(vec3(p * oy * 1.3 + oz.xz * 3.0, TIME * 0.35)) * 0.65 + ivn(vec3(p * oy * 3.2 - oz.zx * 2.0, TIME * 0.5)) * 0.35;
		al = (1.0 - smoothstep(0.25, 0.98, d + (n - 0.5) * 0.9)) * (1.0 - smoothstep(0.60, 0.97, d)) * 0.62;
		ALBEDO = mix(mix(c0, c1, 0.75), c2, smoothstep(0.30, 0.75, n * 0.7 + (0.5 - p.y * 0.5) * 0.45));
	}
	if (sis > 0.5) {   // yere / bedene girdiği yerde düz kesik kalmasın
		float dz = textureLod(derin, SCREEN_UV, 0.0).r;
		vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, dz, 1.0);
		al *= smoothstep(0.0, 0.55, VERTEX.z - v.z / v.w);
	}
	if (al * fade < 0.006) {
		discard;
	}
	ALPHA = al * fade * smoothstep(0.35, 1.0, -VERTEX.z);
}
"""

## Taç yaprağı / tüy / kırpıntı sürüsü: COLOR.r ton, COLOR.a görünürlük; UV2.x > 0.5 sap (en son silinir)
const PUL_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + RENK + """
void fragment() {
	float ton = COLOR.r * 0.6 + UV.x * 0.5;
	vec3 col = mix(c0, c1, smoothstep(0.0, 0.45, ton));
	col = mix(col, c2, smoothstep(0.35, 0.95, ton));
	float a = COLOR.a;
	float zar = clamp(a * 2.0 - 1.0, 0.0, 1.0);
	float sap = clamp(a * 2.0, 0.0, 1.0);
	ALBEDO = col;
	ALPHA = (UV2.x > 0.5 ? sap : (UV2.y > 0.5 ? zar : a)) * smoothstep(0.4, 1.2, -VERTEX.z);
}
"""


## Kalın taç yaprağı: tabandan uca aydınlanır, ince damarlar, ışıklı kenar
const TAC_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + RENK + """
instance uniform float ton = 0.0;
instance uniform float fade = 1.0;
varying vec3 wn;
""" + GUR + """
void vertex() {
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}
void fragment() {
	float x = abs(UV.x * 2.0 - 1.0);
	float dam = 1.0 - smoothstep(0.0, 0.18, abs(fract(UV.x * 5.0 + sin(UV.y * 3.0) * (UV.x - 0.5) * 0.8) - 0.5) * 2.0);
	float n = ivn(vec3(UV * vec2(9.0, 3.0), 2.0));
	float ar = FRONT_FACING ? 0.0 : 1.0;
	vec3 nn = wn * (FRONT_FACING ? 1.0 : -1.0);
	float is = clamp(dot(normalize(nn), normalize(vec3(0.35, 0.85, 0.4))) * 0.5 + 0.5, 0.0, 1.0);
	vec3 col = mix(c0, c1, smoothstep(0.0, 0.42, UV.y + (n - 0.5) * 0.2));
	col = mix(col, c2, smoothstep(0.25, 1.05, UV.y * 0.65 + is * 0.55 + ton + (n - 0.5) * 0.2));
	col = mix(col, c1, dam * 0.28 * smoothstep(1.0, 0.3, UV.y));
	col = mix(col, c2 * 1.12, smoothstep(0.80, 0.97, x) * 0.7);
	col *= mix(1.0, 0.72, ar);
	ALBEDO = col;
	ALPHA = fade * smoothstep(0.5, 1.4, -VERTEX.z);
}
"""

const DUZ_SH := """
shader_type spatial;
render_mode unshaded, shadows_disabled;
""" + RENK + """
void fragment() {
	ALBEDO = c0;
}
"""

## Etiket: açık kâğıt, ortada kızıl yazı çizgileri
const ETIKET_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
""" + RENK + """
varying vec3 lp;
void vertex() {
	lp = VERTEX;
}
void fragment() {
	vec2 q = vec2(lp.x / 0.08, lp.y / 0.18);
	float yz = (1.0 - smoothstep(0.30, 0.42, abs(q.x))) * step(0.35, fract(q.y * 2.6 + sin(q.x * 9.0) * 0.12)) * step(abs(q.y), 0.78);
	float kn = smoothstep(0.80, 0.90, max(abs(q.x), abs(q.y)));
	ALBEDO = mix(mix(c2, c1, yz), c2 * 0.82, kn);
}
"""

## Karga: koyu gövde, üstten ve kenardan kızıl ışık
const KARGA_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;
""" + RENK + """
varying vec3 wn;
void vertex() {
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}
void fragment() {
	float fr = 1.0 - abs(dot(NORMAL, VIEW));
	vec3 col = mix(c0 * 0.55, c0 * 1.5, wn.y * 0.5 + 0.5);
	col = mix(col, c1, smoothstep(0.55, 1.0, fr) * 0.55);
	ALBEDO = col;
	ALPHA = smoothstep(0.4, 1.2, -VERTEX.z);
}
"""

## Sis ağacı: gerçek ağaç modeli, üç tonlu soluk siluet; yaprak kartının kendi deliği korunur
const SISAGAC_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_always, shadows_disabled;
""" + RENK + """
uniform sampler2D dok : source_color, filter_linear_mipmap, repeat_enable;
uniform float dokulu = 0.0;
instance uniform float fade = 1.0;
varying vec3 lp;
varying vec3 wn;
void vertex() {
	lp = VERTEX;
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}
void fragment() {
	float a = dokulu > 0.5 ? texture(dok, UV).a : 1.0;
	if (a < 0.4) {
		discard;
	}
	vec3 col = mix(c0, c1, smoothstep(-0.6, 0.9, wn.y));
	col = mix(col, c2, 0.12 + smoothstep(3.0, 0.0, lp.y) * 0.45);
	ALBEDO = col;
	ALPHA = fade * (0.55 + 0.45 * smoothstep(0.0, 1.2, lp.y)) * smoothstep(0.8, 2.0, -VERTEX.z);
}
"""


static func mat(tur: String, pal: Array, kw := {}) -> ShaderMaterial:
	var k = "m_%s_%s_%s" % [tur, pal[1].to_html(), str(kw)]
	return cached(k, func():
		var kod = {"govde": GOVDE_SH, "leke": LEKE_SH, "serit": SERIT_SH, "kopya": KOPYA_SH, "dilim": DILIM_SH, "nokta": NOKTA_SH, "pul": PUL_SH, "karga": KARGA_SH, "tac": TAC_SH, "duz": DUZ_SH, "etiket": ETIKET_SH, "sisagac": SISAGAC_SH}[tur]
		var m = ShaderMaterial.new()
		m.shader = cached("sh_" + tur, func():
			var s = Shader.new()
			s.code = Game.sh(kod)
			return s)
		for i in 3:
			m.set_shader_parameter("c%d" % i, pal[i])
		for q in kw:
			m.set_shader_parameter(q, kw[q])
		return m)


static func mi(mesh: Mesh, m: Material) -> MeshInstance3D:
	var n = MeshInstance3D.new()
	n.mesh = mesh
	n.material_override = m
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.extra_cull_margin = 2.0
	return n


static func koy(pj: Node, n: Node3D, p: Vector3) -> void:
	pj.get_tree().current_scene.add_child(n)
	n.global_position = p


## n'in kabuk değerini a'dan b'ye götürür
static func git(n: GeometryInstance3D, ad: String, a, b, sn: float, bekle := 0.0) -> Tween:
	n.set_instance_shader_parameter(ad, a)
	var tw = n.create_tween()
	if bekle > 0.0:
		tw.tween_interval(bekle)
	tw.tween_method(func(v): n.set_instance_shader_parameter(ad, v), a, b, sn)
	return tw


static func sil(n: Node, bekle: float) -> void:
	var tw = n.create_tween()
	tw.tween_interval(maxf(0.01, bekle))
	tw.tween_callback(n.queue_free)


## sönüp silinme (kök altındaki bütün parçalar)
static func son(n: Node3D, bekle: float, sn: float) -> void:
	var L = n.find_children("*", "GeometryInstance3D", true, false)
	if n is GeometryInstance3D:
		L.append(n)
	var tw = n.create_tween()
	if bekle > 0.0:
		tw.tween_interval(bekle)
	tw.tween_method(func(v: float):
		for x in L:
			if is_instance_valid(x):
				x.set_instance_shader_parameter("fade", v), 1.0, 0.0, sn)
	tw.tween_callback(n.queue_free)


static func boy(n: Node3D) -> float:
	return float(n.get("height")) if n != null and is_instance_valid(n) and n.get("height") != null else 1.8


static func kemik(n: Node3D, ad: String, oran: float) -> Vector3:
	var m = n.get("model")
	if m != null and is_instance_valid(m) and m.get("skel") != null:
		var i = m.skel.find_bone(ad)
		if i >= 0:
			return (m.skel.global_transform * m.skel.get_bone_global_pose(i)).origin
	return n.global_position + Vector3.UP * boy(n) * oran


static func yon2(d: Vector3) -> Vector3:
	d.y = 0.0
	return d.normalized() if d.length() > 0.01 else Vector3.FORWARD


static func kam(pj: Node, p: Vector3) -> Vector3:
	var c = pj.get_viewport().get_camera_3d()
	return (c.global_position - p).normalized() if c else Vector3.BACK


# ================================================================== geometri
static func _sik(pts: Array, kat: int) -> Array:
	return JitonLib._sik(pts, kat)


## Büyüyen boru: UV.x boyunca 0..1, CUSTOM0 = halka merkezi. koseli: elmas kesit (keskin yüzler). yas: kesit basıklığı
static func boru(pts: Array, radii: Array, yanlar := 9, yas := 1.0, koseli := false) -> ArrayMesh:
	var kat = clampi(int(ceil(24.0 / maxf(1.0, pts.size() - 1))), 1, 6)
	var P = _sik(pts, kat)
	var rf = []
	for r in radii:
		rf.append(float(r))
	var R = _sik(rf, kat)
	var n = P.size()
	var cum = [0.0]
	for i in range(1, n):
		cum.append(cum[i - 1] + (P[i] - P[i - 1]).length())
	var top = maxf(cum[n - 1], 0.001)
	var hal = []
	var nrm = []
	var pn = Vector3.ZERO
	for i in n:
		var tg: Vector3 = (P[mini(i + 1, n - 1)] - P[maxi(i - 1, 0)]).normalized()
		var nx: Vector3 = tg.cross(Vector3.UP if absf(tg.y) < 0.9 else Vector3.RIGHT).normalized() if pn == Vector3.ZERO else (pn - tg * pn.dot(tg)).normalized()
		pn = nx
		var ny = tg.cross(nx).normalized()
		var a = []
		var b = []
		for k in yanlar:
			var t = TAU * k / yanlar
			var o = nx * cos(t) + ny * sin(t) * yas
			a.append(P[i] + o * maxf(float(R[i]), 0.002))
			b.append((nx * cos(t) * yas + ny * sin(t)).normalized())
		hal.append(a)
		nrm.append(b)
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_custom_format(0, SurfaceTool.CUSTOM_RGB_FLOAT)
	var kp = func(v: Vector3, nn: Vector3, u: float, m: Vector3):
		st.set_normal(nn)
		st.set_uv(Vector2(u, 0.5))
		st.set_custom(0, Color(m.x, m.y, m.z))
		st.add_vertex(v)
	for i in n - 1:
		var u0 = cum[i] / top
		var u1 = cum[i + 1] / top
		for k in yanlar:
			var j = (k + 1) % yanlar
			var na = nrm[i][k]
			var nb = nrm[i][j]
			var nc = nrm[i + 1][j]
			var nd = nrm[i + 1][k]
			if koseli:
				na = (na + nb).normalized()
				nb = na
				nc = na
				nd = na
			for q in [[hal[i][k], na, u0, P[i]], [hal[i + 1][j], nc, u1, P[i + 1]], [hal[i][j], nb, u0, P[i]],
					[hal[i][k], na, u0, P[i]], [hal[i + 1][k], nd, u1, P[i + 1]], [hal[i + 1][j], nc, u1, P[i + 1]]]:
				kp.call(q[0], q[1], q[2], q[3])
	for uc in 2:   # yuvarlak kapak
		var i = 0 if uc == 0 else n - 1
		var tg = (P[0] - P[1]).normalized() if uc == 0 else (P[n - 1] - P[n - 2]).normalized()
		var tp = P[i] + tg * float(R[i]) * 0.7
		for k in yanlar:
			var j = (k + 1) % yanlar
			var s = [hal[i][k], hal[i][j]] if uc == 0 else [hal[i][j], hal[i][k]]
			for v in [s[0], s[1], tp]:
				kp.call(v, tg if v == tp else (tg + (v - P[i]).normalized()).normalized(), float(uc), P[i])
	return st.commit()


## Gölge kol: yoldan boru, ucundan büyür
static func kol(pj: Node, pts: Array, radii: Array, pal: Array, sn: float, bekle := 0.0, kw := {}) -> MeshInstance3D:
	var n = mi(boru(pts, radii, int(kw.get("yan", 9)), float(kw.get("yas", 1.0)), bool(kw.get("koseli", false))), mat("govde", pal))
	koy(pj, n, kw.get("yer", Vector3.ZERO))
	n.set_instance_shader_parameter("yakin", float(kw.get("yakin", 1.2)))
	var tw = git(n, "bas", 0.0, 1.0, sn, bekle)
	tw.set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	return n


## Gölge kol geri çekilir (uçtan köke) ve silinir
static func cek(n: MeshInstance3D, bekle: float, sn: float) -> void:
	if not is_instance_valid(n):
		return
	var tw = n.create_tween()
	if bekle > 0.0:
		tw.tween_interval(bekle)
	tw.tween_method(func(v: float): n.set_instance_shader_parameter("bas", v), 1.0, 0.0, sn).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	tw.tween_callback(n.queue_free)


## Uzun parmaklı gölge el: kol +Y yönünden gelir, avuç +Z'ye bakar. el_kapa(n, 0 açık .. 1 kapalı)
static func el(pal: Array, olcek := 1.0) -> Node3D:
	var root = Node3D.new()
	var m = mat("govde", pal)
	root.add_child(mi(cached("el_avuc", func(): return boru([Vector3(0, -0.13, 0), Vector3(0, -0.05, 0.004), Vector3(0, 0.02, 0.008), Vector3(0, 0.09, 0.010), Vector3(0, 0.15, 0.004), Vector3(0, 0.185, 0.0)], [0.030, 0.036, 0.060, 0.074, 0.070, 0.040], 14, 0.40)), m))
	var ps = []
	for f in 5:
		var bp = f == 4
		var kk = Node3D.new()
		root.add_child(kk)
		kk.position = Vector3(-0.054 + f * 0.036, 0.165 - absf(f - 1.4) * 0.008, 0.0) if not bp else Vector3(0.070, 0.045, 0.012)
		kk.rotation.z = (0.16 - f * 0.11) if not bp else -0.95
		var L = [0.155, 0.180, 0.172, 0.138, 0.105][f]
		var a = mi(cached("el_b%d" % f, func(): return boru([Vector3(0, -0.02, 0), Vector3(0, L * 0.5, 0.004), Vector3(0, L, 0)], [0.021, 0.0165, 0.0165], 8)), m)
		kk.add_child(a)
		var u = Node3D.new()
		kk.add_child(u)
		u.position = Vector3(0, L, 0)
		u.add_child(mi(cached("el_u%d" % f, func(): return boru([Vector3(0, -0.006, 0), Vector3(0, L * 0.55, 0.008), Vector3(0, L * 1.2, 0.0)], [0.0165, 0.012, 0.001], 8)), m))
		ps.append([kk, u])
	root.set_meta("parmak", ps)
	root.scale = Vector3.ONE * olcek
	return root


static func el_kapa(n: Node3D, k: float) -> void:
	if not is_instance_valid(n):
		return
	var ps = n.get_meta("parmak")
	for f in ps.size():
		var gec = clampf(k * 1.35 - f * 0.08, -0.2, 1.0)   # parmaklar sırayla kapanır
		(ps[f][0] as Node3D).rotation.x = gec * (1.15 if f < 4 else 0.7)
		(ps[f][1] as Node3D).rotation.x = gec * (1.35 if f < 4 else 0.9)


## Yere yatık gölge lekesi (r: yarıçap)
static func leke(pj: Node, p: Vector3, r: float, pal: Array, ac: float, dur: float, kapan := 0.35, uzat := Vector3.ZERO) -> MeshInstance3D:
	var n = mi(cached("leke", func():
		var pm = PlaneMesh.new()
		pm.size = Vector2(2, 2)
		return pm), mat("leke", pal))
	koy(pj, n, p + Vector3.UP * 0.055)
	n.scale = Vector3(r, 1, r)
	if uzat.length() > 0.01:
		n.rotation.y = atan2(uzat.x, uzat.z)
		n.scale.z = r * (1.0 + uzat.length())
	n.set_instance_shader_parameter("tohum", randf() * 40.0)
	n.set_instance_shader_parameter("bas", 0.0)
	var tw = n.create_tween()
	tw.tween_method(func(v: float): n.set_instance_shader_parameter("bas", v), 0.0, 1.0, ac).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_interval(maxf(0.01, dur - ac))
	tw.tween_method(func(v: float): n.set_instance_shader_parameter("bas", v), 1.0, 0.0, kapan).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	tw.tween_callback(n.queue_free)
	return n


## Canlı şerit. yol(u 0..1) -> Array noktalar (dünya); en: metre; ucu incelir. kw: mod (1 gölge), yer (yere yatık), sa(u, s) -> görünürlük
static func serit(pj: Node, dur: float, en: float, pal: Array, yol: Callable, kw := {}) -> MeshInstance3D:
	var im = ImmediateMesh.new()
	var n = mi(im, mat("serit", pal, {"mod_": float(kw.get("mod", 0.0))}))
	n.extra_cull_margin = 60.0
	koy(pj, n, Vector3.ZERO)
	var yer = bool(kw.get("yer", false))
	var sa: Callable = kw.get("sa", Callable())
	var inc = float(kw.get("incel", 1.0))
	var kt := [n]
	var ciz = func(u: float):
		if not is_instance_valid(kt[0]):
			return
		im.clear_surfaces()
		var P: Array = yol.call(u)
		var m = P.size()
		if m < 2:
			return
		var cam = kt[0].get_viewport().get_camera_3d()
		var o: Vector3 = P[0]
		kt[0].global_position = o   # büyük dünya koordinatında titremesin
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i in m:
			var p: Vector3 = P[i]
			var d: Vector3 = P[mini(i + 1, m - 1)] - P[maxi(i - 1, 0)]
			var bk: Vector3 = Vector3.UP if yer or cam == null else (cam.global_position - p)
			var sd = d.cross(bk)
			sd = sd.normalized() if sd.length() > 0.00001 else Vector3.RIGHT
			var s = float(i) / (m - 1)
			var w = en * lerpf(1.0, pow(sin(clampf(s, 0.0, 1.0) * PI), 0.7) if not yer else sqrt(clampf((1.0 - s) * 9.0, 0.0, 1.0)), inc)
			var al = sa.call(u, s) if sa.is_valid() else 1.0
			for q in [1.0, -1.0]:
				im.surface_set_color(Color(1, 1, 1, al))
				im.surface_set_uv(Vector2(s, 0.5 + 0.5 * q))
				im.surface_add_vertex(p - o + sd * w * 0.5 * q)
		im.surface_end()
	ciz.call(0.0)
	var tw = n.create_tween()
	tw.tween_method(ciz, 0.0, 1.0, dur)
	tw.tween_callback(n.queue_free)
	return n


## Yerde uzanan gölge kuşağı: a_fn → b_fn. git: uzama süresi, don: geri çekilme süresi
static func yer_golge(pj: Node, a_fn: Callable, b_fn: Callable, dur: float, en: float, pal: Array, uza := 0.35, don := 0.4, kivrim := 0.0, dal := 0.0) -> MeshInstance3D:
	var f = [randf() * TAU]
	return serit(pj, dur, en, pal, func(u: float) -> Array:
		var el = u * dur
		var k = minf(1.0 - pow(1.0 - clampf(el / uza, 0.0, 1.0), 2.5), 1.0)
		if el > dur - don:
			k = 1.0 - pow((el - dur + don) / don, 2.0)
		var a: Vector3 = a_fn.call()
		var b: Vector3 = b_fn.call()
		var d = b - a
		d.y = 0.0
		var L = d.length()
		if L < 0.05 or k < 0.01:
			return []
		var yn = d / L
		var sd = yn.cross(Vector3.UP)
		var N = clampi(int(L * 2.5), 10, 44)
		var o = []
		for i in N + 1:
			var s = float(i) / N * k
			var p = a + yn * L * s + sd * (sin(s * PI) * kivrim * L + sin(s * L * 1.7 + f[0] + el * 2.0) * dal * sin(s * PI))
			p.y = Game.jutsu_floor_at(p).y + 0.07
			o.append(p)
		return o, {"mod": 1.0, "yer": true})


static func nokta(pj: Node, p: Vector3, r: float, pal: Array, ac: float, kal: float, kapan: float, kw := {}) -> MeshInstance3D:
	var n = mi(cached("dort", func():
		var q = QuadMesh.new()
		q.size = Vector2(2, 2)
		return q), mat("nokta", pal))
	var ana: Node3D = kw.get("ana", null)
	if ana:
		ana.add_child(n)
		n.position = p
	else:
		koy(pj, n, p)
	n.scale = Vector3.ONE * r
	n.set_instance_shader_parameter("yildiz", float(kw.get("yildiz", 0.0)))
	n.set_instance_shader_parameter("koyu", float(kw.get("koyu", 0.0)))
	n.set_instance_shader_parameter("sis", float(kw.get("sis", 0.0)))
	var a = float(kw.get("a", 1.0))
	n.set_instance_shader_parameter("fade", 0.0)
	var tw = n.create_tween()
	tw.tween_method(func(v: float): n.set_instance_shader_parameter("fade", v), 0.0, a, maxf(0.01, ac))
	tw.tween_interval(maxf(0.01, kal))
	tw.tween_method(func(v: float): n.set_instance_shader_parameter("fade", v), a, 0.0, maxf(0.01, kapan))
	tw.tween_callback(n.queue_free)
	return n


static func dilim(pj: Node, p: Vector3, sx: float, sy: float, pal: Array, bicim := 0.0) -> MeshInstance3D:
	var n = mi(cached("dort", func():
		var q = QuadMesh.new()
		q.size = Vector2(2, 2)
		return q), mat("dilim", pal, {"bicim": bicim}))
	koy(pj, n, p)
	n.scale = Vector3(sx, sy, 1)
	return n


## Donmuş beden kopyası (o anki poz). Aynı kopyadan cogalt() ile yenileri üretilir
static func kopya(pj: Node, c: Node3D, pal: Array, kw := {}) -> Node3D:
	var root = Node3D.new()
	koy(pj, root, c.global_position)
	var m = c.get("model")
	if m == null or not is_instance_valid(m):
		return root
	var ters = root.global_transform.affine_inverse()
	for x in (m as Node).find_children("*", "MeshInstance3D", true, false):
		var src := x as MeshInstance3D
		if src.mesh == null or not src.visible or src.mesh is QuadMesh or src.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or String(src.name) == "UzakYuz":
			continue   # gölge gövdesi, uzak yüzü ve bedene takılı ışık lekeleri kopyaya girmez
		var ms: Mesh = src.mesh
		if src.skin != null or src.get_node_or_null(src.skeleton) is Skeleton3D:
			var b = src.bake_mesh_from_current_skeleton_pose()
			if b == null:
				continue
			ms = b
		var e = mi(ms, null)
		root.add_child(e)
		e.transform = ters * src.global_transform
	kopya_boya(root, pal, kw)
	root.set_meta("boy", boy(c))
	return root


static func kopya_boya(root: Node3D, pal: Array, kw := {}) -> void:
	var mt = mat("kopya", pal)
	for e in root.get_children():
		if e is MeshInstance3D:
			e.material_override = mt
	for k in kw:
		kop(root, k, kw[k])
	kop(root, "taban", root.global_position)
	kop(root, "boy", float(root.get_meta("boy", 1.8)))


static func kop(root: Node3D, ad: String, v) -> void:
	if not is_instance_valid(root):
		return
	for e in root.get_children():
		if e is MeshInstance3D:
			e.set_instance_shader_parameter(ad, v)


static func kop_git(root: Node3D, ad: String, a, b, sn: float, bekle := 0.0) -> Tween:
	kop(root, ad, a)
	var tw = root.create_tween()
	if bekle > 0.0:
		tw.tween_interval(bekle)
	tw.tween_method(func(v): kop(root, ad, v), a, b, maxf(0.01, sn))
	return tw


static func cogalt(pj: Node, root: Node3D, p: Vector3, pal: Array, kw := {}) -> Node3D:
	var r = Node3D.new()
	koy(pj, r, p)
	for e in root.get_children():
		if e is MeshInstance3D:
			var y = mi(e.mesh, null)
			r.add_child(y)
			y.transform = e.transform
	r.set_meta("boy", root.get_meta("boy", 1.8))
	kopya_boya(r, pal, kw)
	return r


# ================================================================== sürüler
static func suru(pj: Node, mesh: Mesh, pal: Array, n: int, dur: float, fn: Callable) -> MultiMeshInstance3D:
	var mm = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = n
	var x = MultiMeshInstance3D.new()
	x.multimesh = mm
	x.material_override = mat("pul", pal)
	x.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	x.extra_cull_margin = 40.0
	pj.get_tree().current_scene.add_child(x)
	x.global_transform = Transform3D.IDENTITY
	var g = func(u: float):
		for i in n:
			var r: Array = fn.call(i, u)
			mm.set_instance_transform(i, r[0])
			mm.set_instance_color(i, Color(r[1], 1, 1, r[2]))
	g.call(0.0)
	var tw = x.create_tween()
	tw.tween_method(g, 0.0, 1.0, dur)
	tw.tween_callback(x.queue_free)
	return x


## Kıvrık taç yaprağı (boy ~1): UV.x tabandan uca aydınlanır, ucu çentikli
static func yaprak_mesh() -> ArrayMesh:
	return cached("yaprak", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var S = [[0.0, 0.03], [0.18, 0.20], [0.42, 0.36], [0.68, 0.38], [0.88, 0.27], [1.0, 0.12]]
		var nk = func(i: int, x: float) -> Vector3:
			var y = float(S[i][0])
			if i == S.size() - 1 and x == 0.0:
				y -= 0.09   # uç çentiği
			return Vector3(x * float(S[i][1]), y - 0.5, 0.20 * sin(y * PI) - absf(x) * 0.10)
		for i in S.size() - 1:
			for q in [[-1.0, 0.0], [0.0, 1.0]]:
				var v = [[i, q[0]], [i + 1, q[0]], [i + 1, q[1]], [i, q[0]], [i + 1, q[1]], [i, q[1]]]
				for w in v:
					st.set_uv(Vector2(float(S[w[0]][0]) * 0.9 + (0.1 if w[1] != 0.0 else 0.0), 0))
					st.set_uv2(Vector2.ZERO)
					st.add_vertex(nk.call(w[0], w[1]))
		return st.commit())


## Tüy: zar (UV2.y = 1) önce, sap (UV2.x = 1) en son silinir
static func tuy_mesh() -> ArrayMesh:
	return cached("tuy", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var N = 9
		var eg = func(y: float) -> Vector3: return Vector3(0.10 * y * y, y - 0.5, 0.10 * sin(y * PI))
		for s in [-1.0, 1.0]:
			for i in N:
				var y0 = 0.16 + 0.84 * i / N
				var y1 = 0.16 + 0.84 * (i + 1) / N
				var g0 = 0.17 * pow(sin(clampf((y0 - 0.10) / 0.92, 0.0, 1.0) * PI), 0.6)
				var g1 = 0.17 * pow(sin(clampf((y1 - 0.10) / 0.92, 0.0, 1.0) * PI), 0.6) * (0.86 if i % 3 == 1 else 1.0)
				var a = eg.call(y0)
				var b = eg.call(y1)
				var ka = a + Vector3(s * g0, g0 * 0.55, -0.02)
				var kb = b + Vector3(s * g1, g1 * 0.55, -0.02)
				for w in [[a, 0.45], [b, 0.5], [kb, 1.0], [a, 0.45], [kb, 1.0], [ka, 1.0]]:
					st.set_uv(Vector2(w[1], 0))
					st.set_uv2(Vector2(0, 1))
					st.add_vertex(w[0])
		for i in 8:
			var y0 = i / 8.0
			var y1 = (i + 1) / 8.0
			var a = eg.call(y0) + Vector3(0, 0, 0.006)
			var b = eg.call(y1) + Vector3(0, 0, 0.006)
			var w0 = Vector3(0.012 * (1.0 - y0 * 0.7), 0, 0)
			var w1 = Vector3(0.012 * (1.0 - y1 * 0.7), 0, 0)
			for v in [a - w0, b - w1, b + w1, a - w0, b + w1, a + w0]:
				st.set_uv(Vector2(0.2, 0))
				st.set_uv2(Vector2(1, 0))
				st.add_vertex(v)
		return st.commit())


## Kırılan çizgi parçası: iki ucu sivri ince elmas
static func kiymik_mesh() -> ArrayMesh:
	return cached("kiymik", func():
		var st = SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for q in [Vector3(0.09, 0, 0), Vector3(0, 0, 0.09)]:
			for v in [[Vector3(0, 0.5, 0), 1.0], [q, 0.5], [-q, 0.5], [Vector3(0, -0.5, 0), 0.2], [-q, 0.5], [q, 0.5]]:
				st.set_uv(Vector2(v[1], 0))
				st.set_uv2(Vector2.ZERO)
				st.add_vertex(v[0])
		return st.commit())


## p noktasından dışa saçılan pullar (yaprak / kıymık), yavaşlayarak dağılır
static func sac(pj: Node, mesh: Mesh, pal: Array, p: Vector3, n: int, hiz: float, dur: float, s: float, kw := {}) -> void:
	var T = []
	var yn: Vector3 = kw.get("yon", Vector3.ZERO)
	for i in n:
		var d = (Vector3(randf_range(-1, 1), randf_range(-0.5, 1), randf_range(-1, 1)).normalized() + yn).normalized()
		T.append([d, randf_range(0.5, 1.0) * hiz, randf() * TAU, randf_range(0.6, 1.2) * s, randf(), randf_range(0.0, float(kw.get("r", 0.2)))])
	var g = float(kw.get("dus", 1.6))
	var uzun = float(kw.get("uzun", 0.0))
	suru(pj, mesh, pal, n, dur, func(i: int, u: float) -> Array:
		var t = T[i]
		var el = u * dur
		var q = p + t[0] * (t[5] + t[1] * (1.0 - exp(-el * 3.0)) / 3.0) + Vector3.DOWN * g * el * el * 0.5
		var b: Basis
		if uzun > 0.0:   # yöne uzanan çizgi
			b = Basis(Quaternion(Vector3.UP, t[0])) * Basis.from_scale(Vector3(t[3], t[3] * uzun, t[3]) * (1.0 - u * 0.6))
		else:
			b = Basis.from_euler(Vector3(t[2] + el * 4.0, t[2] * 2.0 + el * 2.5, el * 3.0)).scaled(Vector3.ONE * t[3])
		return [Transform3D(b, q), t[4], minf(1.0, u * 14.0) * (1.0 - smoothstep(0.55, 1.0, u))])


## Oyuncu kurbansa / büyücüyse ekran kenarı
static func kenar(pj: Node, col: Color, dur: float, guc: float) -> void:
	GenjutsuFXA._vignette(pj, col, dur, guc)
