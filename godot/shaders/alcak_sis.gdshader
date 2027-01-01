// Alçak sisin tam ekran katmanı: suyun üstüne, saydam efektlerin altına çizilir (yakındaki jutsu, arkasındaki sis kadar solmasın).
shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, fog_disabled, blend_mix, shadows_disabled;

uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform vec3 alcak_renk = vec3(0.5);
#include "res://shaders/alcak_sis.gdshaderinc"

void vertex() {
	POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0);
}

void fragment() {
	ALBEDO = alcak_renk;
	ALPHA = alcak_sis(SCREEN_UV, texture(depth_tex, SCREEN_UV).r, INV_PROJECTION_MATRIX, INV_VIEW_MATRIX, CAMERA_POSITION_WORLD);
}
