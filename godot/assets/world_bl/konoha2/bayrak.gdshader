shader_type spatial;
render_mode cull_disabled;
// caddeyi aşan köy bayrakları (plan/blender/konoha2/cadde.py): ip direkte sabit, ortada salınır; bez ipten aşağı dalgalanır
uniform sampler2D doku : source_color, filter_linear_mipmap;
uniform float yari = 7.8;
uniform float tepe = 6.7;
uniform float sark = 0.85;
void vertex() {
	float x = VERTEX.x / yari;
	float w = max(0.0, cos(clamp(x, -1.0, 1.0) * 1.5708));
	float f = MODEL_MATRIX[3].x * 0.31 + MODEL_MATRIX[3].z * 0.17;
	float asagi = clamp((tepe - sark * (1.0 - x * x) - VERTEX.y) / 1.75, 0.0, 1.0);
	float ruzgar = 0.6 + 0.4 * sin(TIME * 0.37 + f);
	float bez = sin(VERTEX.x * 2.3 - TIME * 2.6 + f + asagi * 2.2) * 0.17 + sin(VERTEX.x * 5.1 - TIME * 4.3 + f * 2.0) * 0.05;
	VERTEX.z += w * sin(TIME * 1.1 + f) * 0.12 + (bez + 0.16) * asagi * ruzgar;
	VERTEX.y += asagi * asagi * ruzgar * (0.05 + 0.04 * sin(TIME * 2.1 + VERTEX.x * 1.9 + f));
	NORMAL = normalize(NORMAL + vec3(cos(VERTEX.x * 2.3 - TIME * 2.6 + f + asagi * 2.2) * 0.45 * asagi * sign(NORMAL.z), 0.0, 0.0));
}
void fragment() {
	vec3 c = texture(doku, UV).rgb * COLOR.rgb;
	ALBEDO = c;
	ROUGHNESS = 0.95;
	SPECULAR = 0.15;
	BACKLIGHT = c * 0.35;      // güneş arkadan vurunca bez ışığı geçirir
}
