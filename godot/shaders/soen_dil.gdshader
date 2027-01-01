shader_type spatial;
// Sōen: kuyruk boyunca geriye yatan alev dilleri. UV = (halka, boy), UV2 = (kuyruktaki yer, açı), COLOR = (uzunluk, genişlik, faz, dışa açılma)
render_mode blend_mix, cull_disabled, depth_draw_never, unshaded, shadows_disabled;
uniform vec3 pts[8];
uniform float kalin = 1.0;
uniform float isi = 1.0;
varying float t; varying float fz;
vec3 yol(float s) { float x = clamp(s, 0.0, 1.0) * 6.9999; int i = int(x); float u = x - float(i);
	vec3 a = pts[max(i - 1, 0)], b = pts[i], c = pts[min(i + 1, 7)], d = pts[min(i + 2, 7)];
	return 0.5 * (2.0 * b + (c - a) * u + (2.0 * a - 5.0 * b + 4.0 * c - d) * u * u + (3.0 * b - a - 3.0 * c + d) * u * u * u); }
float yar(float s) { return (0.034 + 0.044 * smoothstep(0.0, 0.55, s) + 0.020 * smoothstep(0.55, 0.84, s)) * pow(1.0 - smoothstep(0.80, 1.0, s), 0.8) + 0.030 * exp(-s * 20.0) + 0.001; }
float h2(vec2 p) { uvec2 q = uvec2(ivec2(floor(p)) + 4096); uint n = q.x * 1597334677u ^ q.y * 3812015801u; n = (n ^ (n >> 15u)) * 2246822519u; return float(n >> 8u) / 16777215.0; }
float n2(vec2 p) { vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(p), h2(p + vec2(1,0)), f.x), mix(h2(p + vec2(0,1)), h2(p + vec2(1,1)), f.x), f.y); }
void vertex() {
	float s = UV2.x, a = UV2.y; t = UV.y; fz = COLOR.b * TAU;
	vec3 T = normalize(yol(min(s + 0.02, 1.0)) - yol(max(s - 0.02, 0.0)) + vec3(0.0, 0.00001, 0.0));
	vec3 E1 = normalize(vec3(1.0, 0.0, 0.0) - T * T.x), E2 = cross(T, E1), d = E1 * cos(a) + E2 * sin(a), yan = cross(T, d);
	float w = TIME * 8.0 + fz, uz = COLOR.r * kalin * (0.85 + 0.15 * sin(w * 0.7)), en = COLOR.g * kalin;
	vec3 y = normalize(T + d * COLOR.a);
	vec3 o = yol(s) + d * yar(s) * kalin * 0.70 + y * uz * t + vec3(0.0, 0.20, 0.0) * uz * t * t + yan * uz * 0.16 * sin(5.0 * t + fz - w) * t + d * uz * 0.05 * sin(w * 1.3 - 4.0 * t) * t;
	float g = en * 1.5 * pow(sin(PI * (0.08 + 0.92 * t)), 0.9) * pow(max(1.0 - t, 0.0), 0.75), h = UV.x * TAU;
	VERTEX = o + yan * cos(h) * g + d * sin(h) * g * 0.5; NORMAL = d;
}
void fragment() {
	float x = t + (n2(vec2(UV.x * 5.0 + fz, t * 5.0 - TIME * 5.0)) - 0.5) * 0.35;
	vec3 r = mix(mix(vec3(0.02, 0.16, 1.0), vec3(0.16, 0.58, 1.0), smoothstep(0.0, 0.20, x)), mix(vec3(0.02, 0.22, 1.0), vec3(0.01, 0.04, 0.62), smoothstep(0.42, 0.85, x)), smoothstep(0.18, 0.45, x));
	ALBEDO = r * mix(3.0, 1.0, smoothstep(0.15, 0.75, x)) * isi;
	ALPHA = smoothstep(-0.02, 0.18, t) * (1.0 - smoothstep(0.50, 1.0, x)) * 0.90;
}
