shader_type spatial;
// Kuyruk ucunun savruluş şeridi: uçta parlak, geriye ve dibe doğru erir
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 renk = vec3(1.0, 0.6, 0.2);
void fragment() { float a = UV.x * UV.x * pow(1.0 - UV.y, 1.4); ALBEDO = mix(renk, vec3(1.0), pow(1.0 - UV.y, 6.0) * UV.x * 0.8) * 1.5; ALPHA = clamp(a * 0.85, 0.0, 1.0); }
