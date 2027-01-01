shader_type spatial;
// Yaratma ekranındaki sokağın zemini: gölge, tepedeki mavi göğün değil zeminin kendi renginin koyusu (oyundaki arazi gibi)
render_mode ambient_light_disabled, specular_disabled;
uniform sampler2D doku : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 renk = vec3(1.0);
uniform vec2 olcek = vec2(225.0);
void fragment() {
	ALBEDO = texture(doku, UV * olcek).rgb * renk;
	ROUGHNESS = 1.0;
}
void light() {
	float t = smoothstep(0.0, 0.12, dot(NORMAL, LIGHT)) * ATTENUATION;
	DIFFUSE_LIGHT += LIGHT_COLOR * (LIGHT_IS_DIRECTIONAL ? mix(vec3(0.40, 0.42, 0.52), vec3(1.0), t) : vec3(t)) / PI;
}
