shader_type spatial;
// Gudōdama'nın sildiği yer: kara iç, mor çeper
render_mode unshaded, depth_draw_never, shadows_disabled, fog_disabled;
uniform float sol = 1.0;
void fragment() { float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0); ALBEDO = mix(vec3(0.0), vec3(0.62, 0.35, 1.0) * 1.8, smoothstep(0.55, 0.95, f)); ALPHA = sol * mix(0.92, 1.0 - smoothstep(0.93, 1.0, f), smoothstep(0.55, 0.95, f)); }
