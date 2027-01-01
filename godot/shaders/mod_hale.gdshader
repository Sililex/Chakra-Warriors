shader_type spatial;
// Chakra modlarının bedenden taşan ışıması: bedenin şişmiş kopyası, dış kenara doğru sönerek kaybolur (kabuk kenarı görünmez)
render_mode blend_mix, cull_back, depth_draw_never, unshaded, shadows_disabled;
uniform vec3 ic = vec3(0.3, 0.7, 1.0);
uniform vec3 dis = vec3(0.02, 0.2, 1.0);
uniform float isi = 1.0;
uniform float grow = 0.042;
uniform float guc = 0.42;
uniform float head_cut = 9.0;
uniform float hiz = 1.4;
varying vec3 rp;
float h3(vec3 p) { uvec3 q = uvec3(ivec3(floor(p)) + 4096); uint n = q.x * 1597334677u ^ q.y * 3812015801u ^ q.z * 2798796415u; n = (n ^ (n >> 15u)) * 2246822519u; return float(n >> 8u) / 16777215.0; }
float ns(vec3 p) { vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(p), h3(p + vec3(1,0,0)), f.x), mix(h3(p + vec3(0,1,0)), h3(p + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(p + vec3(0,0,1)), h3(p + vec3(1,0,1)), f.x), mix(h3(p + vec3(0,1,1)), h3(p + vec3(1,1,1)), f.x), f.y), f.z); }
void vertex() { rp = CUSTOM0.xyz; float n = ns(rp * 7.0 + vec3(0.0, -TIME * hiz, 0.0)); VERTEX += NORMAL * grow * (0.45 + 1.1 * n) + vec3(0.0, grow * 0.5 * n, 0.0); }
void fragment() {
	if (rp.y > head_cut) discard;
	float d = clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	float n = ns(rp * 9.0 + vec3(0.0, -TIME * hiz * 1.6, 0.0));
	float k = smoothstep(0.02, 0.50, d) * mix(1.0, 0.0, smoothstep(0.30, 0.72, d));
	ALBEDO = mix(dis, ic, smoothstep(0.25, 0.65, d) * 0.6 + 0.4 * n) * (1.3 + 0.9 * n) * isi;
	ALPHA = k * guc * (0.55 + 0.75 * n) * clamp(isi, 0.0, 1.0);
}
