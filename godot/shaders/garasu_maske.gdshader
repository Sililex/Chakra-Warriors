shader_type spatial;
// Suna-Garasu maskesi: yüz açık; yalnız yanak, çene ve alın kenarında ışıyan kum çatlakları (dinlenme konumu CUSTOM0)
render_mode blend_mix, cull_back, depth_draw_never, unshaded, shadows_disabled;
uniform float isi = 1.0;
uniform vec3 goz_a = vec3(0.03, 1.5, 0.1);
uniform vec3 goz_b = vec3(-0.03, 1.5, 0.1);
varying vec3 rp;
vec3 h33(vec3 p) { uvec3 q = uvec3(ivec3(p) + 4096); q = q * uvec3(1597334677u, 3812015801u, 2798796415u); uint n = (q.x ^ q.y ^ q.z); n = (n ^ (n >> 15u)) * 2246822519u; uint m = (n ^ (n >> 13u)) * 3266489917u; uint k = (m ^ (m >> 16u)) * 668265263u; return vec3(float(n >> 8u), float(m >> 8u), float(k >> 8u)) / 16777215.0; }
void vertex() { rp = CUSTOM0.xyz; VERTEX += NORMAL * 0.0065; }
void fragment() {
	vec3 x = rp * vec3(24.0, 19.0, 24.0) + 0.37, ip = floor(x), fp = fract(x); float d1 = 9.0, d2 = 9.0; vec3 id = vec3(0.0);
	for (int i = 0; i < 27; i++) { vec3 o = vec3(float(i % 3), float((i / 3) % 3), float(i / 9)) - 1.0; vec3 c = h33(ip + o); vec3 v = o + c - fp; float d = dot(v, v);
		if (d < d1) { d2 = d1; d1 = d; id = c; } else if (d < d2) d2 = d; }
	float dikis = 1.0 - smoothstep(0.015, 0.060, sqrt(d2) - sqrt(d1));
	vec3 o = (goz_a + goz_b) * 0.5; vec2 q = (rp.xy - o.xy) * vec2(1.0, 0.72);
	float kenar = smoothstep(0.034, 0.062, length(q - vec2(0.0, -0.018)));   // göz, burun, ağız çevresi temiz kalır
	ALBEDO = mix(vec3(1.0, 0.30, 0.04), vec3(1.0, 0.66, 0.24), dikis) * 2.6 * isi;
	ALPHA = clamp(dikis * 1.2 + 0.10, 0.0, 1.0) * kenar;
}
