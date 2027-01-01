shader_type spatial;
// Sangokō: bedene derili kabuk plakaları ve dikenler (COLOR: r kenar, g zar, b ton)
render_mode cull_disabled;
uniform float isi = 1.0;
uniform float catlak = 0.0;
varying vec3 rp;
varying vec3 kv;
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
void vertex() { rp = VERTEX; kv = COLOR.rgb; }
void fragment() {
	vec3 a, e; vec3 n = FRONT_FACING ? NORMAL : -NORMAL; kabuk(rp * 22.0, kv.r, kv.g, kv.b, normalize(n), VIEW, isi, catlak, a, e);
	ALBEDO = a; EMISSION = e; ROUGHNESS = 0.34; NORMAL = n;
}
