shader_type spatial;
// Gudōdama: ışığı yutan mat kara küre, yalnız çok ince mor kenar
uniform float isi = 1.0;
void fragment() { float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0); ALBEDO = vec3(0.004, 0.004, 0.006); ROUGHNESS = 0.32; EMISSION = vec3(0.45, 0.30, 1.0) * smoothstep(0.72, 1.0, f) * 1.2 * isi; }
