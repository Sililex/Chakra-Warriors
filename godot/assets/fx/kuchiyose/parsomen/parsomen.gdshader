shader_type spatial;
render_mode cull_back, specular_disabled;
// Parşömen: kâğıt / kumaş / mil. Boyunca on iki noktada ölçülen zemine oturur; mürekkep elin değdiği yerden uca koyulaşır.
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D yazi : filter_linear_mipmap_anisotropic, hint_default_black;
uniform bool yazili = false;
uniform float yaz = 0.0;
uniform float boy = 4.0;          // ölçülen uzunluk (-Z boyunca m)
uniform vec2 yer[12];             // sol / sağ kenarın altındaki zemin (köke göre m)
varying vec2 uv0;
void vertex() {
	uv0 = UV;
	float s = clamp(-VERTEX.z / boy, 0.0, 1.0) * 11.0;
	int i = min(int(s), 10);
	vec2 h = mix(yer[i], yer[i + 1], s - float(i));
	VERTEX.y += mix(h.x, h.y, clamp(VERTEX.x / 0.6 + 0.5, 0.0, 1.0));
}
void fragment() {
	vec3 c = texture(tex, uv0).rgb;
	if (yazili) {
		vec4 t = texture(yazi, uv0);
		float g = smoothstep(t.g, t.g + 0.12, yaz);
		c = mix(c, mix(vec3(0.16, 0.07, 0.035), vec3(0.012, 0.009, 0.011), g), smoothstep(0.2, 0.7, t.r) * smoothstep(t.g - 0.03, t.g + 0.04, yaz));
	}
	ALBEDO = c;
	ROUGHNESS = 1.0;
}
void light() {
	float l = smoothstep(-0.04, 0.14, dot(NORMAL, LIGHT)) * smoothstep(0.1, 0.6, ATTENUATION);
	if (LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += LIGHT_COLOR * mix(vec3(0.62, 0.6, 0.7), vec3(1.0), l) / PI;
	else DIFFUSE_LIGHT += LIGHT_COLOR * l * ATTENUATION * 0.5 / PI;
}
