shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
// sancak gibi ruzgar seridi: ust yuz acik, alt yuz koyu, kesik desen geriye akar, bosluk seklin parcasi
instance uniform float acil = 0.0; instance uniform float kok = 0.0; instance uniform float tohum = 0.0;
float rnd(vec2 p) { p = fract(p * vec2(0.1731, 0.2417)); p += dot(p, p.yx + 27.19); return fract(p.x * p.y * 91.7); }
float gur(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(rnd(i), rnd(i + vec2(1, 0)), f.x), mix(rnd(i + vec2(0, 1)), rnd(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	float u = UV.x, v = UV.y, t = TIME * 5.5;
	if (u > acil || u < kok) discard;
	float k = 1.0 - abs(v * 2.0 - 1.0);
	float dal = gur(vec2(u * 5.0 - t * 0.6 + tohum * 30.0, tohum * 9.0)) - 0.5;
	float vv = v + dal * 0.10;
	float tel = gur(vec2(u * 3.2 - t + tohum * 20.0, vv * 15.0 + tohum * 40.0));      // boydan boya uzun teller
	float iri = gur(vec2(u * 6.0 - t * 1.3 + tohum * 11.0, vv * 3.5));
	float en = smoothstep(0.0, 0.50, acil - u + (tel - 0.5) * 0.30) * smoothstep(0.0, 0.40, u - kok + 0.03);
	float g = tel * 1.25 + iri * 0.60 + k * 0.42 * en - 1.24 - (1.0 - en) * 0.75;
	float on = smoothstep(0.0, 0.03, 0.045 * smoothstep(0.15, 0.8, en) * smoothstep(0.30, 0.55, iri) - abs(v - 0.90));   // hizli on kenar cizgisi
	float perde = smoothstep(-0.50, 0.10, g) * 0.16 * en * smoothstep(0.0, 0.25, k);
	float ana = smoothstep(0.0, 0.05, g);
	vec3 c = FRONT_FACING ? mix(vec3(0.20, 0.52, 0.50), vec3(1.5, 1.9, 1.8), smoothstep(0.05, 0.16, g)) : mix(vec3(0.04, 0.17, 0.22), vec3(0.30, 0.68, 0.64), smoothstep(0.08, 0.20, g));
	ALBEDO = mix(c, vec3(2.0, 2.3, 2.2), on);
	ALPHA = max(max(ana * 0.92, perde), on);
	if (ALPHA < 0.01) discard;
}
