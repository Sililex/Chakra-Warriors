shader_type spatial;
// Chakra modu kuyruğunun çevresindeki ışıma: aynı sekiz noktadan geçen daha kalın gövde, kenara doğru söner
render_mode blend_mix, cull_back, depth_draw_never, unshaded, shadows_disabled;
uniform vec3 pts[8];
uniform vec3 ic = vec3(0.3, 0.7, 1.0);
uniform vec3 dis = vec3(0.02, 0.2, 1.0);
uniform float kalin = 1.0;
uniform float isi = 1.0;
uniform float guc = 0.62;
uniform float taban = 0.05;
uniform float orta = 0.07;
vec3 yol(float s) { float x = clamp(s, 0.0, 1.0) * 6.9999; int i = int(x); float u = x - float(i);
	vec3 a = pts[max(i - 1, 0)], b = pts[i], c = pts[min(i + 1, 7)], d = pts[min(i + 2, 7)];
	return 0.5 * (2.0 * b + (c - a) * u + (2.0 * a - 5.0 * b + 4.0 * c - d) * u * u + (3.0 * b - a - 3.0 * c + d) * u * u * u); }
void vertex() {
	float s = UV.y, t = UV.x * TAU;
	vec3 p = yol(s), T = normalize(yol(min(s + 0.012, 1.0)) - yol(max(s - 0.012, 0.0)) + vec3(0.0, 0.00001, 0.0));
	vec3 E1 = normalize(vec3(1.0, 0.0, 0.0) - T * T.x), E2 = cross(T, E1), yon = E1 * cos(t) + E2 * sin(t);
	float r = (taban + orta * sin(PI * clamp(s * 0.95 + 0.03, 0.0, 1.0))) * (1.0 - smoothstep(0.86, 1.0, s)) + 0.03;
	VERTEX = p + yon * r * kalin * (1.0 + 0.16 * sin(3.0 * t + 14.0 * s - TIME * 5.0) * s); NORMAL = yon;
}
void fragment() {
	float d = clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	ALBEDO = mix(dis, ic, smoothstep(0.3, 0.9, d)) * 1.7 * isi;
	ALPHA = pow(d, 1.6) * mix(1.0, 0.0, smoothstep(0.50, 0.92, d)) * guc * smoothstep(0.0, 0.10, UV.y) * (1.0 - smoothstep(0.80, 1.0, UV.y)) * clamp(isi, 0.0, 1.0);
}
