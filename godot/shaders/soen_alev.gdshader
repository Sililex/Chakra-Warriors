shader_type spatial;
// Sōen: tek alev dili (UV.y kökten uca, COLOR.r faz). Kökü ve ucu saydam, ortası parlak; ucu salınır.
render_mode blend_mix, cull_disabled, depth_draw_never, unshaded, shadows_disabled;
uniform float isi = 1.0;
uniform float boy = 0.2;
varying float t; varying float fz; varying vec3 lp;
float h3(vec3 p) { uvec3 q = uvec3(ivec3(floor(p)) + 4096); uint n = q.x * 1597334677u ^ q.y * 3812015801u ^ q.z * 2798796415u; n = (n ^ (n >> 15u)) * 2246822519u; return float(n >> 8u) / 16777215.0; }
float ns(vec3 p) { vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(p), h3(p + vec3(1,0,0)), f.x), mix(h3(p + vec3(0,1,0)), h3(p + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(p + vec3(0,0,1)), h3(p + vec3(1,0,1)), f.x), mix(h3(p + vec3(0,1,1)), h3(p + vec3(1,1,1)), f.x), f.y), f.z); }
void vertex() { t = UV.y; fz = COLOR.r * TAU + float(INSTANCE_ID % 97) * 2.39996; lp = VERTEX / boy;
	float w = TIME * 9.0 + fz; VERTEX += vec3(sin(w - 3.5 * t), 0.35 * sin(w * 1.7 - 5.0 * t), cos(w * 0.8 - 3.0 * t)) * boy * 0.11 * t * t; }
void fragment() {
	float x = t + (ns(lp * vec3(7.0, 4.0, 7.0) + vec3(fz, -TIME * 5.0, 0.0)) - 0.5) * 0.35;
	vec3 r = mix(mix(vec3(0.02, 0.16, 1.0), vec3(0.16, 0.58, 1.0), smoothstep(0.0, 0.20, x)), mix(vec3(0.02, 0.22, 1.0), vec3(0.01, 0.04, 0.62), smoothstep(0.42, 0.85, x)), smoothstep(0.18, 0.45, x));
	ALBEDO = r * mix(3.2, 1.0, smoothstep(0.15, 0.75, x)) * isi;
	ALPHA = smoothstep(-0.02, 0.16, t) * (1.0 - smoothstep(0.50, 1.0, x)) * 0.92 * clamp(isi, 0.35, 1.0);
}
