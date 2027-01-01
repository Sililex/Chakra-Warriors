shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform float sol = 1.0;
varying vec3 v;
void vertex() { v = VERTEX; }
void fragment() { float a = atan(v.z, v.x), f = ns(vec3(cos(a) * 5.0, sin(a) * 5.0, sol * 3.0)); ALBEDO = mix(vec3(1.0, 0.70, 0.55), vec3(1.0), sol); ALPHA = clamp(sol * 1.4 - f * 0.9, 0.0, 1.0) * 0.8; }
