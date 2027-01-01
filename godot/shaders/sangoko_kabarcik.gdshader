shader_type spatial;
// Sangokō su kabarcığı / damlası: içi saydam, kenarı ışıklı
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled;
void fragment() { float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0); ALBEDO = vec3(0.45, 0.88, 1.0) * 1.5; ALPHA = (0.05 + 0.85 * smoothstep(0.35, 0.95, f)) * COLOR.a; }
