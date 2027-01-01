shader_type spatial;
// Sōen bedeni: kıyafetin üstüne inen is karası, kenarında mavi yanma (dinlenme konumu CUSTOM0)
render_mode cull_disabled, depth_draw_always;
uniform float isi = 1.0;
uniform float head_cut = 9.0;
uniform float grow = 0.004;
uniform float sac = 0.0;
uniform float ort = 0.84;
varying vec3 rp;
float h3(vec3 p) { uvec3 q = uvec3(ivec3(floor(p)) + 4096); uint n = q.x * 1597334677u ^ q.y * 3812015801u ^ q.z * 2798796415u; n = (n ^ (n >> 15u)) * 2246822519u; return float(n >> 8u) / 16777215.0; }
float ns(vec3 p) { vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(p), h3(p + vec3(1,0,0)), f.x), mix(h3(p + vec3(0,1,0)), h3(p + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(p + vec3(0,0,1)), h3(p + vec3(1,0,1)), f.x), mix(h3(p + vec3(0,1,1)), h3(p + vec3(1,1,1)), f.x), f.y), f.z); }
void vertex() { rp = sac > 0.5 ? VERTEX : CUSTOM0.xyz; VERTEX += NORMAL * grow;
	if (sac < 0.5) { vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX += inverse(mat3(MODEL_MATRIX)) * (normalize(CAMERA_POSITION_WORLD - w) * 0.005); } }
void fragment() {
	if (rp.y > head_cut) discard;
	float is = ns(rp * 38.0) * 0.5 + ns(rp * 9.0) * 0.5;
	ALBEDO = mix(vec3(0.006, 0.008, 0.018), vec3(0.030, 0.038, 0.075), is);
	ALPHA = sac > 0.5 ? 0.90 : ort; ROUGHNESS = 0.62; SPECULAR = 0.35;
	float fr = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 3.0);
	float ak = ns(rp * 9.0 + vec3(0.0, -TIME * 1.2, 0.0)), ak2 = ns(rp * 4.5 + vec3(0.0, -TIME * 0.7, 3.0));
	fr = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 2.0);
	EMISSION = (vec3(0.04, 0.30, 1.0) * fr * (0.9 + 2.2 * smoothstep(0.35, 0.7, ak)) + vec3(0.010, 0.060, 0.30) * (0.35 + 1.4 * smoothstep(0.40, 0.75, ak2))) * isi * mix(1.0, 0.30, sac);
}
