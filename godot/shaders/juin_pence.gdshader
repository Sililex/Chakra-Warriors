shader_type spatial;
// Kanatlı biçimin pençesi: havada kalan üç kesik; özü beyaza yakın, kenarı mor-kara
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, blend_mix;
uniform float t = 0.0;
void fragment() {
	float g = t * 1.9, s = UV.x, b = smoothstep(g, g - 0.12, s) * smoothstep(g - 1.05, g - 0.30, s), y = abs(UV.y * 2.0 - 1.0);
	float en = sin(clamp(s, 0.0, 1.0) * 3.14159) * (1.0 - 0.6 * t), o = 1.0 - smoothstep(en * 0.25, max(en, 0.02), y);
	ALBEDO = mix(vec3(0.20, 0.03, 0.40), vec3(1.0, 0.93, 1.0), smoothstep(0.55, 1.0, o)) * 1.3; ALPHA = o * b * (1.0 - t * t);
}
