shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, fog_disabled, depth_draw_never;
// Akanebi'nin havaya yayılan yumuşak ışıması (hep kameraya bakar)
instance uniform float guc = 0.3;
void vertex() {
	float s = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]);
}
void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float k = pow(clamp(1.0 - d, 0.0, 1.0), 2.4);
	ALBEDO = mix(vec3(1.0, 0.16, 0.05), vec3(1.6, 0.75, 0.2), k) * k * guc;
}
