shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, specular_disabled;
// Yere işleyen mürekkep. Doku: A mürekkep, R yazılma anı (elin değdiği yerden uca). Ağ arazinin kendisine serilidir.
uniform sampler2D yazi : filter_linear_mipmap, repeat_disable;
uniform vec3 renk : source_color = vec3(0.045, 0.035, 0.04);
uniform float yaz = 0.0;       // 0..1.15
uniform float sol = 0.0;       // 0..1 toprağa çekilir
varying vec3 wp;
float h3(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float n3(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z);
}
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	float m = length(v.xyz);
	v.xyz *= 1.0 - min(0.05 + m * 0.004, m * 0.3) / m;   // engebede toprağa gömülmesin: derinlikte kameraya hafif yakın
	POSITION = PROJECTION_MATRIX * v;
}
void fragment() {
	vec4 t = texture(yazi, UV);
	float n = n3(wp * 9.0) * 0.6 + n3(wp * 31.0) * 0.4;
	float a = smoothstep(0.25, 0.75, t.a) * smoothstep(t.r, t.r + 0.10, yaz);
	ALPHA = a * smoothstep(sol * 1.3 - 0.3, sol * 1.3, n) * mix(0.82, 0.97, n);
	ALBEDO = renk * mix(1.5, 0.9, n);
	ROUGHNESS = 1.0;
}
