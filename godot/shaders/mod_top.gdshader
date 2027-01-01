shader_type spatial;
// Arayış topu: ışığı yutan kara küre; yalnız kenarında ince bir hat ve yüzeyinde ağır, zar zor seçilen bir dolanma
render_mode unshaded, cull_back, shadows_disabled;
#include "res://shaders/kmod_ns.gdshaderinc"
uniform vec3 kenar = vec3(0.35, 0.33, 0.42);
varying vec3 lp;
void vertex() { lp = VERTEX; }
void fragment() { float f = 1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0), n = fb(lp * 2.6 + vec3(TIME * 0.35, -TIME * 0.2, 0.0)); ALBEDO = mix(vec3(0.008, 0.007, 0.012) + kenar * 0.05 * n, kenar, pow(f, 4.5)); }
