shader_type spatial;
// Sangokō mercanı: dipten uca açılan ışıklı mercan; buyu 0-1 ile yerden biter (COLOR.r = dipten uzaklık)
uniform float buyu = 1.0;
uniform float isi = 1.0;
uniform float ezik = 0.0;
varying float h;
void vertex() { h = COLOR.r; float g = fract(float(INSTANCE_ID) * 0.618034), b = clamp(buyu * 1.45 - g * 0.45, 0.0, 1.0);
	b = b * (1.0 + 0.30 * sin(b * PI)); VERTEX *= b; VERTEX.xz += vec2(sin(VERTEX.y * 30.0 + g * 9.0), cos(VERTEX.y * 26.0)) * ezik * 0.012; }
void fragment() {
	vec3 r = mix(vec3(0.10, 0.008, 0.015), vec3(0.72, 0.035, 0.055), smoothstep(0.0, 0.6, h)); r = mix(r, vec3(1.0, 0.42, 0.34), smoothstep(0.55, 1.0, h));
	ALBEDO = r * (1.0 - 0.5 * ezik); EMISSION = r * (0.10 + 0.95 * h) * isi * (1.0 - 0.8 * ezik); ROUGHNESS = 0.45;
}
