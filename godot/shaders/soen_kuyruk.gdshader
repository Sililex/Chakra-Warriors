shader_type spatial;
// Sōen kuyruğu: sekiz denetim noktasından geçen mavi alev gövde, üstünde siyah sarmal desen (UV.x çevre, UV.y boy)
render_mode cull_back, unshaded;
uniform vec3 pts[8];
uniform float kalin = 1.0;
uniform float isi = 1.0;
uniform sampler2D desen : hint_default_black, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec2 u2;
vec3 yol(float s) { float x = clamp(s, 0.0, 1.0) * 6.9999; int i = int(x); float u = x - float(i);
	vec3 a = pts[max(i - 1, 0)], b = pts[i], c = pts[min(i + 1, 7)], d = pts[min(i + 2, 7)];
	return 0.5 * (2.0 * b + (c - a) * u + (2.0 * a - 5.0 * b + 4.0 * c - d) * u * u + (3.0 * b - a - 3.0 * c + d) * u * u * u); }
float yar(float s) { return (0.034 + 0.044 * smoothstep(0.0, 0.55, s) + 0.020 * smoothstep(0.55, 0.84, s)) * pow(1.0 - smoothstep(0.80, 1.0, s), 0.8) + 0.030 * exp(-s * 20.0) + 0.001; }
float h3(vec3 p) { uvec3 q = uvec3(ivec3(floor(p)) + 4096); uint n = q.x * 1597334677u ^ q.y * 3812015801u ^ q.z * 2798796415u; n = (n ^ (n >> 15u)) * 2246822519u; return float(n >> 8u) / 16777215.0; }
float ns(vec3 p) { vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(p), h3(p + vec3(1,0,0)), f.x), mix(h3(p + vec3(0,1,0)), h3(p + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(p + vec3(0,0,1)), h3(p + vec3(1,0,1)), f.x), mix(h3(p + vec3(0,1,1)), h3(p + vec3(1,1,1)), f.x), f.y), f.z); }
void vertex() {
	float s = UV.y, t = UV.x * TAU;
	vec3 p = yol(s), T = normalize(yol(min(s + 0.012, 1.0)) - yol(max(s - 0.012, 0.0)) + vec3(0.0, 0.00001, 0.0));
	vec3 E1 = normalize(vec3(1.0, 0.0, 0.0) - T * T.x), E2 = cross(T, E1), yon = E1 * cos(t) + E2 * sin(t);
	VERTEX = p + yon * yar(s) * kalin * (1.0 + 0.06 * sin(3.0 * t + 22.0 * s - TIME * 6.0)); NORMAL = yon; u2 = UV;
}
void fragment() {
	vec3 q = vec3(cos(u2.x * TAU) * 1.3, u2.y * 15.0 - TIME * 1.5, sin(u2.x * TAU) * 1.3);
	float a = ns(q + ns(q * 1.7 + 5.0) * 1.4) * 0.65 + ns(q * 2.6 + vec3(0.0, -TIME, 0.0)) * 0.35;
	float fr = 1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	a = a * 1.15 + 0.05 - fr * 0.22 + 0.25 * smoothstep(0.75, 1.0, u2.y);
	vec3 r = mix(vec3(0.004, 0.022, 0.36), vec3(0.008, 0.10, 0.95), smoothstep(0.22, 0.45, a));
	r = mix(r, vec3(0.04, 0.34, 1.0), smoothstep(0.45, 0.62, a)); r = mix(r, vec3(0.42, 0.84, 1.0), smoothstep(0.62, 0.86, a));
	vec2 d = texture(desen, u2).rg;
	ALBEDO = mix(r * (1.25 + 1.9 * smoothstep(0.5, 0.85, a)) * isi * (1.0 - 0.35 * d.g), vec3(0.0015, 0.003, 0.014), d.r);
}
