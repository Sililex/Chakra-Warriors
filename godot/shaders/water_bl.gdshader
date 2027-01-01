// YENİ DÜNYA 1c: anime su (Blender dokularıyla). Eski water.gdshader ile aynı derinlik / kıyı hesabı; görünüş:
// derinliğe göre kademeli renk (sığ turkuaz -> derin lacivert, yumuşak bantlar), iki yönde kayan Blender dalga normali,
// güneşe bakan yerde uzun beyaz parıltı çizgileri, kıyıda Blender köpük deseni, akıntıda akış çizgileri.
shader_type spatial;
render_mode cull_disabled, diffuse_toon, specular_schlick_ggx, depth_draw_always;

uniform vec4 deep : source_color = vec4(0.10, 0.33, 0.50, 1.0);
uniform vec4 mid : source_color = vec4(0.17, 0.50, 0.62, 1.0);
uniform vec4 shallow : source_color = vec4(0.38, 0.72, 0.74, 1.0);
uniform sampler2D depth_tex : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D wave_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D glint_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D foam_tex : filter_linear_mipmap, repeat_enable;
uniform sampler2D flow_tex : filter_linear_mipmap, repeat_enable;
uniform float murk = 0.12;
uniform float surface_displacement : hint_range(0.0, 1.0) = 1.0;
uniform float shore_foam_width : hint_range(0.05, 3.0) = 0.9;
uniform vec2 flow = vec2(0.0, 0.0);
uniform bool flow_from_color = false;   // nehir: yön köşe renginden (rg = yön, b = hız oranı) — kıvrımda su kendi yatağında akar
varying vec2 vflow;      // akıntı (m/sn, dünya xz); göl/deniz 0
uniform vec3 sun_dir = vec3(0.3, 0.6, 0.7);
uniform vec3 sun_col : source_color = vec3(1.0, 0.96, 0.88);
uniform vec3 sky_col : source_color = vec3(0.62, 0.78, 0.92);   // yatık bakışta suya düşen gök rengi (ortam her karede günceller)
global uniform float g_dark_night;

#include "res://shaders/water_ripples.gdshaderinc"

varying vec3 wpos;

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX.y += surface_displacement * (sin(wp.x * 0.08 + TIME * 1.2) * 0.10 + cos(wp.z * 0.07 + TIME) * 0.10);
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vflow = flow_from_color ? (COLOR.rg * 2.0 - 1.0) * length(flow) : flow;
}

void fragment() {
	vec2 p = wpos.xz;
	float t = TIME;
	float dist_cam = length(VERTEX);
	float near = 1.0 - smoothstep(60.0, 300.0, dist_cam);
	vec2 fo = vflow * t;
	vec3 n1 = texture(wave_n, (p + fo) / 14.0 + vec2(t * 0.012, t * 0.007)).xyz * 2.0 - 1.0;
	vec3 n2 = texture(wave_n, (p + fo * 1.3) / 31.0 - vec2(t * 0.006, -t * 0.011)).xyz * 2.0 - 1.0;
	vec2 sl = (n1.xy * 0.6 + n2.xy * 0.4) * mix(0.25, 0.9, near);
	vec4 rf = ripple_field(p);
	vec3 n = normalize(vec3(sl.x - rf.y, 1.0, sl.y - rf.z));
	if (!FRONT_FACING) {
		n = -n;
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float d = textureLod(depth_tex, SCREEN_UV, 0.0).r;
	#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
		vec3 ndc = vec3(SCREEN_UV, d) * 2.0 - 1.0;
	#else
		vec3 ndc = vec3(SCREEN_UV * 2.0 - 1.0, d);
	#endif
	vec4 v = INV_PROJECTION_MATRIX * vec4(ndc, 1.0);
	float thick = 1.0;
	float shore = 0.0;
	float edge = 1.0;
	if (d > 0.0 && abs(v.w) > 1e-8) {
		vec3 scene_view = v.xyz / v.w;
		if (scene_view.z < VERTEX.z - 0.005) {
			float path = length(scene_view - VERTEX);
			thick = 1.0 - exp(-path * max(murk, 0.001) * 1.6);
			vec3 scene_world = (INV_VIEW_MATRIX * vec4(scene_view, 1.0)).xyz;
			float bottom = wpos.y - scene_world.y;
			edge = smoothstep(0.0, 0.18, max(bottom, 0.0));   // kıyı çizgisi yumuşak: toprağa bıçak gibi kesilmez
			if (bottom >= -0.025 && FRONT_FACING) {
				shore = 1.0 - smoothstep(0.05, max(shore_foam_width, 0.06), max(bottom, 0.0));
			}
		}
	}
	// anime: renk 3 yumuşak bantta
	vec3 c = mix(shallow.rgb, mid.rgb, smoothstep(0.18, 0.32, thick));
	c = mix(c, deep.rgb, smoothstep(0.62, 0.78, thick));
	// akış çizgileri (yalnız akıntılı suda)
	float fl = length(vflow);
	if (fl > 0.01) {
		vec2 fd = vflow / fl;
		vec2 fuv = vec2(dot(p, vec2(fd.y, -fd.x)), dot(p, fd)) / vec2(6.0, 10.0);
		float f = texture(flow_tex, fuv - vec2(0.0, t * fl * 0.1)).r;
		c = mix(c, vec3(0.85, 0.95, 1.0), smoothstep(0.55, 0.95, f) * 0.1 * near);
	}
	// kıyı köpüğü: Blender köpük deseni, kıyı çizgisine doğru yoğun
	float fm = texture(foam_tex, p / 5.0 + vec2(t * 0.02, 0.0)).r;
	float foam = clamp(smoothstep(0.35, 0.65, fm * shore * 0.8 + shore * 0.3) + rf.w * 0.85, 0.0, 1.0) * mix(0.5, 1.0, near);
	// güneş parıltısı: güneşin yansıdığı şeritte uzun beyaz çizgiler
	vec3 V = normalize(CAMERA_POSITION_WORLD - wpos);
	vec3 R = reflect(-V, n);
	float spec = pow(max(dot(R, normalize(sun_dir)), 0.0), 60.0);
	float gl = texture(glint_tex, p / vec2(9.0, 3.5) + vec2(t * 0.01, t * 0.004)).r;
	float glint = smoothstep(0.62, 0.95, gl) * smoothstep(0.1, 0.7, spec) * (1.0 - g_dark_night) * step(0.0, sun_dir.y);
	float cos_theta = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float grazing = pow(1.0 - cos_theta, 5.0);
	// gök yansıması (anime: yatık bakışta su göğün rengini alır, 2 yumuşak ton); gece söner
	float fres = smoothstep(0.08, 0.6, grazing + (1.0 - cos_theta) * 0.35);
	c = mix(c, sky_col * mix(1.0, 0.35, g_dark_night), fres * 0.3);
	ALBEDO = mix(c, vec3(0.92, 0.97, 1.0), foam * 0.8) * mix(1.0, 0.42, g_dark_night);   // gece ay ışığında mavi su çimenden çok parlıyordu
	EMISSION = sun_col * glint * 0.55 * mix(0.4, 1.0, near) + sky_col * fres * 0.08 * (1.0 - g_dark_night);
	// yarı saydam sığ su altındaki kahverengi yatağı gösterip nehri çamur rengine boyuyordu: su gövdesi daha örtücü,
	// yalnız kıyı çizgisinde incelir
	ALPHA = clamp(mix(mix(0.82, 0.97, thick), 0.98, grazing * 0.9) + foam * 0.25, 0.0, 1.0) * mix(0.35, 1.0, edge);
	ROUGHNESS = mix(0.2, 0.4, foam);
	METALLIC = 0.0;
	SPECULAR = mix(0.55, 0.3, g_dark_night);
}
