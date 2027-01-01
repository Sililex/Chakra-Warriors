shader_type spatial;
// Suna-Garasu: koyu kuma dönen beden, üstünde kopuk rüzgâr izi çizgileri (dinlenme konumu CUSTOM0)
render_mode cull_disabled, depth_draw_always;
uniform float isi = 1.0;
uniform float head_cut = 9.0;
uniform float chest_y = 1.2;
uniform float grow = 0.004;
uniform float sac = 0.0;
uniform float ort = 0.80;
varying vec3 rp;
float h3(vec3 p) { uvec3 q = uvec3(ivec3(floor(p)) + 4096); uint n = q.x * 1597334677u ^ q.y * 3812015801u ^ q.z * 2798796415u; n = (n ^ (n >> 15u)) * 2246822519u; return float(n >> 8u) / 16777215.0; }
float ns(vec3 p) { vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(p), h3(p + vec3(1,0,0)), f.x), mix(h3(p + vec3(0,1,0)), h3(p + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(p + vec3(0,0,1)), h3(p + vec3(1,0,1)), f.x), mix(h3(p + vec3(0,1,1)), h3(p + vec3(1,1,1)), f.x), f.y), f.z); }
void vertex() { rp = sac > 0.5 ? VERTEX : CUSTOM0.xyz; VERTEX += NORMAL * grow;
	if (sac < 0.5) { vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX += inverse(mat3(MODEL_MATRIX)) * (normalize(CAMERA_POSITION_WORLD - w) * 0.005); } }   // ters yüzlü kayış / eldiven de örtülsün
void fragment() {
	if (rp.y > head_cut) discard;
	float w = rp.y * 58.0 + rp.x * 24.0 + rp.z * 14.0 + (ns(rp * 6.0) - 0.5) * 11.0 + TIME * 0.45;
	float s = 0.5 + 0.5 * sin(w);
	float yer = smoothstep(0.55, 0.05, abs(rp.y - chest_y));
	float kopuk = smoothstep(0.38, 0.56, ns(rp * 6.5 + vec3(3.0, 0.0, 7.0)) + yer * 0.13 - 0.05);
	float cizgi = smoothstep(0.90, 0.985, s) * kopuk * (1.0 - 0.6 * sac);
	float tane = ns(rp * 210.0), leke = ns(rp * 9.0);
	ALBEDO = mix(vec3(0.095, 0.052, 0.026), vec3(0.27, 0.155, 0.070), leke * 0.6 + 0.4 * smoothstep(0.2, 0.9, s) * (1.0 - sac)) * (0.70 + 0.6 * tane);
	ALPHA = sac > 0.5 ? 0.94 : ort;   // kıyafetin kendi deseni ve kıvrımı kumun altından seçilir
	ROUGHNESS = 0.95; SPECULAR = 0.15;
	float fr = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.2);
	EMISSION = vec3(1.0, 0.44, 0.10) * (cizgi * 3.4 * (0.75 + 0.25 * sin(TIME * 2.6 + rp.y * 9.0)) + fr * 0.95 + 0.10 * smoothstep(0.86, 0.97, s) * kopuk) * isi + ALBEDO * vec3(0.30, 0.14, 0.03);
}
