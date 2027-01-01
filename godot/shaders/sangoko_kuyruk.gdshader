shader_type spatial;
// Sangokō kuyruğu: üst üste binen kabuk halkaları, altı kızıl zar; dikenler ve uçtaki parmaklar aynı örgüde (COLOR.a = 1)
render_mode cull_disabled;
uniform vec3 pts[8];
uniform vec3 sirt[8];
uniform float kalin = 1.0;
uniform float sis = 0.0;
uniform float isi = 1.0;
uniform float catlak = 0.0;
const float SEG = 15.0;
varying vec4 kv;
varying vec3 qv;
vec3 yol(float s) { float x = clamp(s, 0.0, 1.0) * 6.9999; int i = int(x); float u = x - float(i);
	vec3 a = pts[max(i - 1, 0)], b = pts[i], c = pts[min(i + 1, 7)], d = pts[min(i + 2, 7)];
	return 0.5 * (2.0 * b + (c - a) * u + (2.0 * a - 5.0 * b + 4.0 * c - d) * u * u + (3.0 * b - a - 3.0 * c + d) * u * u * u); }
float yar(float s) { return (0.040 + 0.036 * smoothstep(0.0, 0.35, s) - 0.030 * smoothstep(0.55, 1.0, s)) * kalin * (1.0 + sis * smoothstep(0.05, 0.3, s)); }
float h3(vec3 p) { uvec3 q = uvec3(ivec3(floor(p)) + 4096); uint n = q.x * 1597334677u ^ q.y * 3812015801u ^ q.z * 2798796415u; n = (n ^ (n >> 15u)) * 2246822519u; return float(n >> 8u) / 16777215.0; }
float ns(vec3 p) { vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(p), h3(p + vec3(1,0,0)), f.x), mix(h3(p + vec3(0,1,0)), h3(p + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(p + vec3(0,0,1)), h3(p + vec3(1,0,1)), f.x), mix(h3(p + vec3(0,1,1)), h3(p + vec3(1,1,1)), f.x), f.y), f.z); }
// ışıyan kabuk boyası: olk = plaka kenarı (kızıl), zar = kuyruk altı zarı, ton = plaka tonu
void kabuk(vec3 q_, float olk, float zar, float ton, vec3 N, vec3 V, float isi_, float cat_, out vec3 alb, out vec3 em) {
	float n = ns(q_) * 0.6 + ns(q_ * 2.7 + 4.0) * 0.4;
	float fr = pow(1.0 - clamp(abs(dot(N, V)), 0.0, 1.0), 1.7);
	alb = mix(vec3(0.030, 0.065, 0.095), vec3(0.20, 0.33, 0.39), smoothstep(0.30, 0.78, n + 0.18 * ton));
	alb = mix(alb, vec3(0.33, 0.010, 0.018), zar);
	vec3 buz = vec3(0.30, 0.75, 0.95), kiz = vec3(1.0, 0.045, 0.060);
	float nab = 0.85 + 0.15 * sin(TIME * 2.6 + q_.y);
	em = buz * (0.34 * smoothstep(0.42, 0.75, n) + 1.25 * fr) * (1.0 - zar) + kiz * (2.1 * smoothstep(0.45, 1.0, olk) + zar * (0.45 + 1.5 * smoothstep(0.3, 0.75, n))) * nab;
	float k = smoothstep(0.47, 0.50, ns(q_ * 1.4 + 9.0)) * (1.0 - smoothstep(0.50, 0.53, ns(q_ * 1.4 + 9.0)));   // şimşek yiyince çatlar
	em = mix(em, em * 0.22, cat_) + vec3(0.6, 0.85, 1.0) * k * cat_ * 1.6;
	em *= isi_;
}
void vertex() {
	bool dik = COLOR.a > 0.5;
	float s = dik ? UV2.x : UV.y, t = dik ? UV2.y : UV.x * TAU;
	vec3 p = yol(s), T = normalize(yol(min(s + 0.012, 1.0)) - yol(max(s - 0.012, 0.0)) + vec3(0.0, 0.00001, 0.0));
	float x = s * 6.9999; int i = int(x);
	vec3 U = mix(sirt[i], sirt[min(i + 1, 7)], x - float(i)); U = normalize(U - T * dot(U, T)); vec3 Ek = cross(T, U);
	vec3 yon = Ek * cos(t) + U * sin(t) * 0.86;
	if (dik) {
		float v = UV.y, a = UV.x * TAU, uz = COLOR.r * 0.3 * (0.6 + 0.4 * kalin) * (1.0 + 0.4 * sis), w = COLOR.g * 0.05 * kalin * pow(1.0 - v, 0.8);
		vec3 d = normalize(yon), ek = normalize(mix(d, T, COLOR.b)), e1 = normalize(cross(ek, abs(ek.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0))), e2 = cross(ek, e1);
		vec3 n = e1 * cos(a) + e2 * sin(a);
		VERTEX = p + d * yar(s) * (s > 0.99 ? COLOR.g : 0.95) + ek * uz * v + (s > 0.99 ? -U : T) * uz * 0.32 * v * v + n * w; NORMAL = n;
		kv = vec4(clamp(1.0 - v * 5.0, 0.0, 1.0) * 0.75, 0.0, 0.85, 1.0); qv = vec3(cos(a), v * 3.0 + s * 40.0, sin(a));
	} else {
		float kay = 0.32 * abs(fract(UV.x * 5.0) - 0.5) * 2.0, fr = fract(s * SEG + kay), zar = 1.0 - smoothstep(-0.62, -0.35, sin(t)), r0 = yar(s);
		float r = r0 * (1.0 + (1.0 - zar) * (-0.10 + 0.42 * pow(fr, 1.4)) * (1.0 - 0.35 * s) + zar * (0.03 * sin(s * SEG * TAU) - 0.10)) * (1.0 - smoothstep(0.985, 1.0, s));
		VERTEX = p + yon * r; NORMAL = normalize(yon - T * (1.0 - zar) * r0 * 3.6 * pow(fr, 0.4));
		kv = vec4((clamp(1.0 - fr / 0.18, 0.0, 1.0)) * (1.0 - zar), zar * (0.45 + 0.55 * step(-0.6, sin(s * SEG * TAU))), fract(floor(s * SEG + kay) * 0.618), 0.0); qv = vec3(cos(t) * 1.6, s * 34.0, sin(t) * 1.6);
	}
}
void fragment() {
	vec3 a, e, n = normalize(FRONT_FACING ? NORMAL : -NORMAL); kabuk(qv, kv.r, kv.g, kv.b, n, VIEW, isi, catlak, a, e);
	ALBEDO = a; EMISSION = e; ROUGHNESS = 0.34; NORMAL = n;
}
