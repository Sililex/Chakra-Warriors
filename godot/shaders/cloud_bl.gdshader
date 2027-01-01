// Blender bulut modelleri için anime bulut gölgelendiricisi.
// Köşe rengi (Blender'da pişirilmiş): R ortam kapatması, G iç derinlik, B alt yüz.
// Güneş yönüne göre 3 ton (aydınlık beyaz / orta mavi-gri / gölge), güneşe bakan kenarda parlak hat, uzakta gök rengine
// karışır; dış kenar yumuşak (bakış açısıyla saydamlaşır) -> boyanmış pamuk görünüşü, sert plastik değil.
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque, blend_mix, fog_disabled;

uniform vec3 sun_dir = vec3(0.3, 0.6, 0.7);
uniform vec3 lit_col : source_color = vec3(1.0, 1.0, 1.0);
uniform vec3 mid_col : source_color = vec3(0.80, 0.85, 0.95);
uniform vec3 shade_col : source_color = vec3(0.58, 0.65, 0.82);
uniform vec3 rim_col : source_color = vec3(1.0, 0.97, 0.9);
uniform vec3 haze_col : source_color = vec3(0.75, 0.86, 0.97);
uniform float haze_near = 2500.0;
uniform float haze_far = 9000.0;
uniform float opacity = 1.0;
uniform float soft_edge = 0.55;

instance uniform float true_dist = 0.0;
varying vec3 wpos;
varying vec3 vcol;

float h21(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vcol = COLOR.rgb;
}

void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec3 L = normalize(sun_dir);
	float ndl = dot(n, L) * 0.5 + 0.5;
	float ao = vcol.r;
	float bottom = vcol.b;
	// ışık terimi: güneş + iç gölge (AO) + alt yüz koyu
	float l = ndl * mix(0.55, 1.0, ao) - bottom * 0.25;
	// anime 3 ton: yumuşak geçişli kademeler
	vec3 col = mix(shade_col, mid_col, smoothstep(0.36, 0.44, l));
	col = mix(col, lit_col, smoothstep(0.60, 0.68, l));
	// kenar parlaması: güneşe bakan siluet
	vec3 V = normalize(CAMERA_POSITION_WORLD - wpos);
	float fres = 1.0 - clamp(dot(n, V), 0.0, 1.0);
	float rim = smoothstep(0.55, 0.9, fres) * smoothstep(0.35, 0.8, dot(n, L) * 0.5 + 0.5);
	col = mix(col, rim_col, rim * 0.7);
	// uzaklık pusu
	float dist = max(true_dist, length(CAMERA_POSITION_WORLD - wpos));
	col = mix(col, haze_col, smoothstep(haze_near, haze_far, dist) * 0.75);
	ALBEDO = col;
	// yumuşak dış kenar: siluete yakın saydamlık (titreşimsiz: düzenli eşik değil, sabit gürültü)
	float edge = 1.0 - smoothstep(soft_edge, 1.0, fres);
	float grain = h21(floor(FRAGCOORD.xy * 0.5)) * 0.15;
	ALPHA = clamp(edge + grain * (1.0 - edge), 0.0, 1.0) * opacity;
}
