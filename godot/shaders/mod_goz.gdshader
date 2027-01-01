shader_type spatial;
// Chakra modunda gözün ışıması: iris çevresinde yumuşak parıltı, ön saçın arasından da seçilir; arkadan görünmez
render_mode blend_add, cull_disabled, depth_draw_never, unshaded, shadows_disabled;
uniform vec3 renk = vec3(1.0, 0.6, 0.15);
uniform float isi = 1.0;
varying float on;
void vertex() {
	vec3 c = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz, f = normalize((MODELVIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz);
	on = smoothstep(0.25, 0.75, dot(f, normalize(-c)));
	POSITION = PROJECTION_MATRIX * vec4(c + vec3(VERTEX.xy, 0.0) + normalize(-c) * 0.07, 1.0);
}
void fragment() {
	vec2 q = UV * 2.0 - 1.0; float r = length(q * vec2(1.0, 1.7));
	float g = exp(-r * r * 9.0) * 0.75 + exp(-r * r * 2.6) * 0.16;
	ALBEDO = renk * g * on * isi * (1.0 - smoothstep(0.8, 1.0, length(q))) * (0.92 + 0.08 * sin(TIME * 7.0)); ALPHA = 1.0;
}
