shader_type spatial;
// Baryon'da bedenden kopan ömür korları: parlak öz, yumuşak kenar
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled;
uniform vec3 renk = vec3(1.0, 0.3, 0.2);
void vertex() { MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * length(MODEL_MATRIX[0].xyz), INV_VIEW_MATRIX[1] * length(MODEL_MATRIX[1].xyz), INV_VIEW_MATRIX[2], MODEL_MATRIX[3]); }
void fragment() { float r = length(UV - 0.5) * 2.0; ALBEDO = mix(renk, vec3(1.0), smoothstep(0.45, 0.0, r)) * COLOR.a; ALPHA = pow(max(0.0, 1.0 - r), 1.8) * COLOR.a; }
