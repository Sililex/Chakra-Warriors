shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://shaders/pelerin.gdshaderinc"
uniform vec3 oz : source_color; uniform vec3 kenar : source_color; uniform float t = 0.0;
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float d = length(p); float a = atan(p.y, p.x);
	float y = 1.0 - pow(1.0 - min(1.0, t * 1.7), 3.0);
	float br = pn3(vec3(p * 5.0, t * 3.0)) * 0.10;
	float h = exp(-pow((d + br - y * 0.86) * 15.0, 2.0)) * (1.0 - smoothstep(0.25, 0.75, t));
	float iz = exp(-abs(pn3(vec3(p * 4.2, 3.0)) - 0.5) * 60.0) + 0.6 * exp(-abs(pn3(vec3(p * 9.0, 9.0)) - 0.5) * 60.0);
	iz *= step(d, y * 0.8) * (1.0 - smoothstep(0.30, 0.78, d)) * pow(1.0 - t, 1.6);
	float g = exp(-d * d * 9.0) * pow(1.0 - t, 3.0);
	ALBEDO = mix(kenar, oz, clamp(h * 0.7 + g + iz * 0.35, 0.0, 1.0));
	ALPHA = clamp(h * 0.9 + iz * 0.75 + g * 0.7, 0.0, 1.0) * (1.0 - smoothstep(0.92, 1.0, d));
}
