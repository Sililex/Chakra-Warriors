// 4-10 kuyruklu modların ortak hesapları: gürültü + kuyruk çizgisi (her kuyruk 12 nokta; köşe = E1, E2, T kaçıklığı, UV = yer, kuyruk sırası)
uniform vec3 pts[120];
uniform vec3 sirt[120];
uniform float sis = 1.0;
uniform float isi = 1.0;
uniform float catlak = 0.0;
float h3(vec3 p) { uvec3 q = uvec3(ivec3(floor(p)) + 4096); uint n = q.x * 1597334677u ^ q.y * 3812015801u ^ q.z * 2798796415u; n = (n ^ (n >> 15u)) * 2246822519u; return float(n >> 8u) / 16777215.0; }
float ns(vec3 p) { vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(p), h3(p + vec3(1,0,0)), f.x), mix(h3(p + vec3(0,1,0)), h3(p + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(p + vec3(0,0,1)), h3(p + vec3(1,0,1)), f.x), mix(h3(p + vec3(0,1,1)), h3(p + vec3(1,1,1)), f.x), f.y), f.z); }
vec3 yol(int b, float s) { float x = clamp(s, 0.0, 1.0) * 10.9999; int i = int(x); float u = x - float(i);
	vec3 p0 = pts[b + max(i - 1, 0)], p1 = pts[b + i], p2 = pts[b + min(i + 1, 11)], p3 = pts[b + min(i + 2, 11)];
	return 0.5 * (2.0 * p1 + (p2 - p0) * u + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * u * u + (3.0 * p1 - p0 - 3.0 * p2 + p3) * u * u * u); }
void kuyruk(inout vec3 v, inout vec3 n, vec2 uv) {
	int b = int(uv.y + 0.5) * 12; float s = uv.x;
	vec3 p = yol(b, s), T = normalize(yol(b, min(s + 0.02, 1.0)) - yol(b, max(s - 0.02, 0.0)) + vec3(0.0, 0.00001, 0.0));
	float x = clamp(s, 0.0, 1.0) * 10.9999; int i = int(x);
	vec3 E1 = mix(sirt[b + i], sirt[b + min(i + 1, 11)], x - float(i)); E1 = normalize(E1 - T * dot(E1, T)); vec3 E2 = cross(E1, T);
	v = p + (E1 * v.x + E2 * v.y) * sis + T * v.z; n = normalize(E1 * n.x + E2 * n.y + T * n.z);
}
