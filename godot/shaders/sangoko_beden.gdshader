shader_type spatial;
// Sangokō bedeni: kıyafetin üstüne inen koyu lacivert örtü, kenarında kızıl ışıma (dinlenme konumu CUSTOM0)
render_mode cull_disabled, depth_draw_always;
uniform float isi = 1.0;
uniform float head_cut = 9.0;
uniform float grow = 0.004;
uniform float sac = 0.0;
uniform float ort = 0.92;
varying vec3 rp;
float h3(vec3 p) { uvec3 q = uvec3(ivec3(floor(p)) + 4096); uint n = q.x * 1597334677u ^ q.y * 3812015801u ^ q.z * 2798796415u; n = (n ^ (n >> 15u)) * 2246822519u; return float(n >> 8u) / 16777215.0; }
float ns(vec3 p) { vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(p), h3(p + vec3(1,0,0)), f.x), mix(h3(p + vec3(0,1,0)), h3(p + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(p + vec3(0,0,1)), h3(p + vec3(1,0,1)), f.x), mix(h3(p + vec3(0,1,1)), h3(p + vec3(1,1,1)), f.x), f.y), f.z); }
void vertex() { rp = sac > 0.5 ? VERTEX : CUSTOM0.xyz; VERTEX += NORMAL * grow;
	if (sac < 0.5) { vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX += inverse(mat3(MODEL_MATRIX)) * (normalize(CAMERA_POSITION_WORLD - w) * 0.005); } }
void fragment() {
	if (rp.y > head_cut) discard;
	float a = ns(rp * 24.0) * 0.5 + ns(rp * 7.0) * 0.5;
	ALBEDO = mix(vec3(0.006, 0.009, 0.014), vec3(0.030, 0.040, 0.054), a);
	ALPHA = sac > 0.5 ? 0.90 : ort; ROUGHNESS = 0.5; SPECULAR = 0.4;
	float fr = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 2.0);
	float ak = ns(rp * 6.0 + vec3(0.0, -TIME * 0.6, 0.0));
	EMISSION = (vec3(1.0, 0.045, 0.06) * fr * (0.6 + 1.5 * smoothstep(0.35, 0.7, ak)) + vec3(0.02, 0.09, 0.13) * (0.2 + smoothstep(0.4, 0.8, ak))) * isi * mix(1.0, 0.35, sac);
}
