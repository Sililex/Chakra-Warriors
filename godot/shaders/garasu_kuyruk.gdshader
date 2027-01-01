shader_type spatial;
// sekiz denetim noktasından geçen kum kuyruk; UV.x çevre, UV.y boy. Uca doğru cama döner.
render_mode cull_back;
uniform vec3 pts[8];
uniform float kalin = 1.0;
uniform float isi = 1.0;
varying vec2 u2; varying float sirt; varying float cam; varying vec3 lp;
vec3 yol(float s) { float x = clamp(s, 0.0, 1.0) * 6.9999; int i = int(x); float u = x - float(i);
	vec3 a = pts[max(i - 1, 0)], b = pts[i], c = pts[min(i + 1, 7)], d = pts[min(i + 2, 7)];
	return 0.5 * (2.0 * b + (c - a) * u + (2.0 * a - 5.0 * b + 4.0 * c - d) * u * u + (3.0 * b - a - 3.0 * c + d) * u * u * u); }
float h2(vec2 p) { uvec2 q = uvec2(ivec2(floor(p)) + 4096); uint n = q.x * 1597334677u ^ q.y * 3812015801u; n = (n ^ (n >> 15u)) * 2246822519u; return float(n >> 8u) / 16777215.0; }
void vertex() {
	float s = UV.y, t = UV.x * TAU;
	vec3 p = yol(s), T = normalize(yol(min(s + 0.012, 1.0)) - yol(max(s - 0.012, 0.0)) + vec3(0.0, 0.00001, 0.0));
	vec3 E1 = normalize(vec3(1.0, 0.0, 0.0) - T * T.x), E2 = cross(T, E1);
	float w = TIME * 2.1;
	float r = (0.050 + 0.080 * pow(max(sin(PI * clamp(s * 1.02, 0.0, 1.0)), 0.0), 0.8)) * pow(1.0 - smoothstep(0.60, 1.0, s), 0.85) + 0.035 * exp(-s * 20.0) + 0.0012;   // dip kalçaya genişleyerek oturur
	float b = 1.0 + (1.0 - 0.75 * smoothstep(0.74, 0.90, s)) * (0.095 * sin(4.0 * t + 34.0 * s - w) + 0.030 * sin(8.0 * t + 68.0 * s + 1.9 - 2.0 * w));
	cam = smoothstep(0.76, 0.93, s + 0.035 * sin(5.0 * t + 9.0 * s));
	vec3 yon = E1 * cos(t) + E2 * sin(t);
	VERTEX = p + yon * r * b * kalin; NORMAL = yon; sirt = b; u2 = UV; lp = VERTEX;
}
void fragment() {
	float tane = h2(u2 * vec2(420.0, 1500.0));
	float si = clamp((sirt - 0.88) / 0.24, 0.0, 1.0), dip = clamp((0.915 - sirt) / 0.03, 0.0, 1.0) * (0.35 + 0.65 * u2.y) * (1.0 - cam);
	vec3 kum = mix(mix(vec3(0.16, 0.065, 0.022), vec3(0.44, 0.235, 0.085), si * 2.0), vec3(0.78, 0.50, 0.22), max(si * 2.0 - 1.0, 0.0)) * (0.78 + 0.44 * tane);
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX))); n *= sign(dot(n, VIEW) + 0.0001);
	NORMAL = normalize(mix(NORMAL, n, 0.35 + 0.65 * cam));
	ALBEDO = mix(kum, vec3(0.78, 0.27, 0.035), cam); ROUGHNESS = mix(0.95, 0.10, cam); SPECULAR = mix(0.2, 0.8, cam);
	EMISSION = vec3(1.0, 0.40, 0.075) * (dip * 3.4 + 0.55 * pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0) + cam * (0.12 + 0.5 * smoothstep(0.93, 1.0, u2.y))) * isi + ALBEDO * vec3(0.32, 0.14, 0.03);
}
