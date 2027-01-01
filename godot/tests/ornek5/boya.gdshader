shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_opaque;
// elle boyanmis kutle: %60 orta, %30 koyu donus yuzu, %10 acik kenar. Kenar kesik maske (yari saydam degil). UV.x boyunca, UV.y enine
uniform vec3 koyu; uniform vec3 orta; uniform vec3 acik; uniform vec3 uc_renk;
uniform float hiz = 2.0; uniform float sik = 5.0;
uniform float bicak = 1.0;      // 1: iki kenari incelen yaprak, 0: kapali govde
uniform float yirt = 0.6;       // uca dogru yirtilma
uniform float uboy = 1.0;       // UV.x bir tam boya cevrilir
uniform float kontrast = 0.95;
uniform float kopuk = 0.0;      // su: yirtilan kenarda beyaz cizgi
instance uniform float erime = 0.0; instance uniform float acil = 1.3; instance uniform float tohum = 0.0; instance uniform float isi = 0.0;
varying vec3 dn;
float rnd(vec2 p) { p = fract(p * vec2(0.1731, 0.2417)); p += dot(p, p.yx + 27.19); return fract(p.x * p.y * 91.7); }
float gur(vec2 p, float s) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); float a = mod(i.y, s), b = mod(i.y + 1.0, s);
	return mix(mix(rnd(vec2(i.x, a)), rnd(vec2(i.x + 1.0, a)), f.x), mix(rnd(vec2(i.x, b)), rnd(vec2(i.x + 1.0, b)), f.x), f.y); }
void vertex() { dn = normalize(mat3(MODEL_MATRIX) * NORMAL); }
void fragment() {
	float u = UV.x / uboy, t = TIME * hiz + tohum * 9.0;
	float iri = gur(vec2(UV.x * 3.0 - t, UV.y * sik), sik);
	float ince = gur(vec2(UV.x * 5.0 - t * 1.6, UV.y * sik * 3.0 + iri), sik * 3.0);
	float f = iri * 0.68 + ince * 0.32;
	float k = mix(1.0, 1.0 - abs(UV.y * 2.0 - 1.0), bicak);
	float g = k * 1.25 + (f - 0.5) * 1.5 - smoothstep(0.35, 1.0, u) * yirt + mix(0.45, -0.10, bicak);
	g -= erime * 2.1 * (0.4 + f) + smoothstep(acil - 0.12, acil, u) * 2.0;
	if (g < 0.0) discard;
	vec3 n = normalize(dn) * (FRONT_FACING ? 1.0 : -1.0);
	float T = 0.46 + 0.36 * dot(n, normalize(vec3(0.35, 0.85, 0.40))) + (f - 0.5) * kontrast + isi;
	vec3 c = mix(koyu, orta, smoothstep(0.24, 0.29, T));
	c = mix(c, acik, smoothstep(0.66, 0.71, T));
	c = mix(c, uc_renk, smoothstep(0.93, 0.98, T));
	c = mix(c, kopuk > 0.5 ? uc_renk : koyu, 1.0 - smoothstep(0.05, 0.13, g));
	ALBEDO = c;
}
