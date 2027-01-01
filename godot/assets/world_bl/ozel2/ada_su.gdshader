shader_type spatial;
render_mode cull_disabled;
// Kabuk Pınarı suyu: opak, üç keskin mavi bant + kesik kenarlı beyaz köpük; akış UV.y boyunca (m). COLOR.r diklik, g köpük, b kenar
varying vec3 v_w;
float hs(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float gr(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hs(i), hs(i + vec2(1.0, 0.0)), f.x), mix(hs(i + vec2(0.0, 1.0)), hs(i + vec2(1.0)), f.x), f.y); }
float kes(float a, float b) { float w = max(fwidth(b), 0.001); return smoothstep(a - w, a + w, b); }
void vertex() { v_w = VERTEX; }
void fragment() {
	float dik = clamp(COLOR.r, 0.0, 1.0);
	float akis = UV.y - TIME * mix(1.1, 6.5, step(0.3, dik));
	// düz yerde yayvan dalga, düşüşte uzun şerit
	float yer = gr(v_w.xz * 0.9 + vec2(0.0, -TIME * 0.7)) * 0.6 + gr(v_w.xz * 2.3 + vec2(TIME * 0.35, 0.0)) * 0.4;
	float serit = gr(vec2(UV.x * 17.0, akis * 0.16)) * 0.65 + gr(vec2(UV.x * 41.0, akis * 0.4)) * 0.35;
	float d = mix(yer, serit, smoothstep(0.2, 0.5, dik));
	vec3 c = mix(vec3(0.05, 0.24, 0.42), vec3(0.11, 0.43, 0.63), kes(0.42, d));
	c = mix(c, vec3(0.36, 0.71, 0.84), kes(0.60, d));
	float kopuk = max(COLOR.g * (0.55 + 0.75 * gr(v_w.xz * 2.6 - vec2(0.0, TIME * 1.4))), COLOR.b * (0.35 + 0.8 * gr(vec2(akis * 1.3, UV.x * 6.0))));
	kopuk = max(kopuk, dik * (0.18 + 0.75 * gr(vec2(UV.x * 23.0, akis * 0.22))));
	c = mix(c, vec3(0.93, 0.98, 1.0), kes(0.62, kopuk));
	ALBEDO = c;
	ROUGHNESS = 0.35;
	SPECULAR = 0.35;
}
