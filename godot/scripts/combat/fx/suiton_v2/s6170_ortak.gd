extends RefCounted
## Suiton rehberi 061-070 kartlarının küçük ortak yardımcıları (tekniklerin KENDİ meshleriyle çalışır; hazır efekt yok).
##  - yol gövdesi: Blender'da düz (Godot -Z boyunca 0..uz) modellenen kırbaç / ip / boyun meshi, her kare verilen 24 dünya noktasından
##    geçen yumuşak eğri boyunca gölgelendiricide bükülür (60 kare/sn+, CPU'da mesh kurulmaz). Işık ve bantlar ortak su malzemesiyle aynı.
##  - kısa ıslak leke (kendi dokusu; yeni ıslaklık durumu / su kaynağı DEĞİL), normalden taban.

const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")

const YOL_SH := """
shader_type spatial;
render_mode cull_disabled, specular_disabled, world_vertex_coords;
uniform vec3 c0 : source_color = vec3(0.071, 0.275, 0.404);
uniform vec3 c1 : source_color = vec3(0.157, 0.608, 0.749);
uniform vec3 c2 : source_color = vec3(0.765, 0.957, 0.98);
uniform float kopuk_esik = 0.6;
uniform vec3 P[24];
uniform float uz = 1.0;        // meshin boyu (yerel -Z, 0..uz)
uniform float kalin = 1.0;     // kesit çarpanı
uniform float bas_u = 0.0;     // bu u'dan önceki kısım kökte toplanır (uç geri çekilirken)
instance uniform float sonum = 0.0;
instance uniform float akis = 1.5;
instance uniform float dalga = 0.03;
instance uniform float salinim = 0.0;
instance uniform float kopuk = 1.0;
instance uniform float evre = 0.0;
varying vec4 vc;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
vec3 cr(vec3 a, vec3 b, vec3 c, vec3 d, float t) {
	return 0.5 * ((2.0 * b) + (-a + c) * t + (2.0 * a - 5.0 * b + 4.0 * c - d) * t * t + (-a + 3.0 * b - 3.0 * c + d) * t * t * t);
}
vec3 yolda(float u) {
	float f = clamp(u, 0.0, 1.0) * 23.0;
	int i = clamp(int(floor(f)), 0, 22);
	float t = f - float(i);
	return cr(P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, 23)], t);
}
void vertex() {
	vc = COLOR;
	float u = clamp(-VERTEX.z / uz, 0.0, 1.0);
	u = max(u, bas_u);
	vec3 c = yolda(u);
	vec3 T = yolda(u + 0.012) - yolda(u - 0.012);
	T = length(T) > 1e-5 ? normalize(T) : vec3(0.0, 0.0, -1.0);
	vec3 ur = abs(T.y) > 0.95 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0);
	vec3 sd = normalize(cross(T, ur));
	vec3 up = cross(sd, T);
	float t = TIME + vc.b * 6.0 + evre;
	vec3 lp = vec3(VERTEX.x, VERTEX.y, 0.0) * kalin;
	lp.x += sin(t * 6.0 + vc.r * 4.0) * salinim * vc.r * vc.r;
	lp.y += cos(t * 5.1 + vc.r * 3.0 + 1.1) * salinim * vc.r * vc.r;
	vec3 nl = NORMAL;
	vec3 w = c + sd * lp.x + up * lp.y;
	vec3 nw = normalize(sd * nl.x + up * nl.y - T * nl.z);
	float n = n3(w * 2.2 + vec3(t * akis * 0.6, 0.0, -t * akis)) - 0.5;
	VERTEX = w + nw * n * dalga * (0.3 + vc.r);
	NORMAL = nw;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + vc.b * 6.0 + evre;
	float lek = n3(vec3(UV.x * 6.0 - t * akis, UV.y * 5.0, vc.b * 7.0));
	float d = vc.a + (lek - 0.5) * 0.15 - sonum * 1.15;
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	
	float kp = vc.g * kopuk + (lek - 0.5) * 0.35;
	float fw = clamp(fwidth(kp) * 0.75, 1e-4, 0.08);
	float f = smoothstep(kopuk_esik - fw, kopuk_esik + fw, kp);
	ALBEDO = mix(c1, c2, f);
	ROUGHNESS = 0.6;
	EMISSION = c2 * f * 0.25;

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c0, c1, smoothstep(-0.1 - w, -0.1 + w, nl));
	b = mix(b, mix(c1, c2, 0.45), smoothstep(0.62 - w, 0.62 + w, nl));
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c1, vec3(0.02)) * 0.85;
	float r = 1.0 - max(dot(NORMAL, VIEW), 0.0);
	float rw = clamp(fwidth(r), 1e-3, 0.05);
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * smoothstep(0.78 - rw, 0.78 + rw, r) * max(nl + 0.3, 0.0) * 0.6;
}
"""

static var _sh: Shader = null


## Yol gövdesi örneği: v = yukle(id), ad = mesh adı (Godot -Z boyunca 0..uz modellenmiş). Düğüm sahnede başlangıçta (kimlik dönüşümü) durur.
static func yol_govde(v: Dictionary, ad: String, aile = "W", uz := 1.0, kopuk_esik := 0.6, prm := {}) -> MeshInstance3D:
	if _sh == null:
		_sh = Shader.new()
		_sh.code = Game.sh(O.boyali(YOL_SH, true))
	var m := ShaderMaterial.new()
	m.shader = _sh
	var r: Array = O.AILE.get(aile, O.AILE["W"]) if aile is String else aile
	for k in 3:
		m.set_shader_parameter("c%d" % k, Color(r[k]))
	m.set_shader_parameter("kopuk_esik", kopuk_esik)
	m.set_shader_parameter("uz", uz)
	var mi := O.mi(v, ad, m, prm)
	mi.custom_aabb = Game.yol_kutusu()   # gövde gölgelendiricide bükülür: elenmesin
	O.sahne().add_child(mi)
	mi.global_transform = Transform3D.IDENTITY
	return mi


## 24 dünya noktası ver (daha az / fazla ise yeniden örneklenir)
static func yol_ver(mi: MeshInstance3D, pts: PackedVector3Array) -> void:
	if not is_instance_valid(mi) or pts.size() < 2:
		return
	var o := pts
	if pts.size() != 24:
		o = PackedVector3Array()
		o.resize(24)
		for i in 24:
			var f := float(i) / 23.0 * float(pts.size() - 1)
			var a := int(floor(f))
			var b := mini(a + 1, pts.size() - 1)
			o[i] = pts[a].lerp(pts[b], f - a)
	(mi.material_override as ShaderMaterial).set_shader_parameter("P", o)


static func yol_prm(mi: MeshInstance3D, ad: String, deger) -> void:
	if is_instance_valid(mi):
		(mi.material_override as ShaderMaterial).set_shader_parameter(ad, deger)


## Sonra çalışan lambdalar (after / every / surec / on_tick) silinebilen düğümü (yapan, hedef, geçici mesh) DOĞRUDAN yakalamaz:
## tut({"c": c, "t": tt}) sözlüğü yakalanır, al(h, "c") geçerliyse düğümü, silinmişse null döndürür ("Lambda capture was freed" yok).
static func al(h: Dictionary, k: String):
	var n = h.get(k)
	if n == null or not is_instance_valid(n):
		return null
	return n


## Y ekseni n olan taban
static func taban(n: Vector3) -> Basis:
	n = n.normalized() if n.length() > 0.01 else Vector3.UP
	var ref := Vector3.FORWARD if absf(n.dot(Vector3.FORWARD)) < 0.9 else Vector3.RIGHT
	var x := ref.cross(n).normalized()
	return Basis(x, n, x.cross(n))


## Kısa ıslak leke (tekniğin kendi dokusu): toprağı koyulaştırır, sonra solar. Yalnız görüntü.
static func islak(v: Dictionary, doku: String, at: Vector3, r: float, omur := 4.0) -> void:
	var tx = (v.get("t", {}) as Dictionary).get(doku)
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(r * 2.0, 1.6, r * 2.0)
	dc.cull_mask = 0xFFFFF
	dc.albedo_mix = 0.85
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.3
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(omur * randf_range(0.8, 1.1))
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)


## Yerde mi (havada çarpan su yerde iz bırakmaz)
static func yerde(at: Vector3, pay := 0.7) -> bool:
	return at.y - Game.terrain_height(at.x, at.z) < pay
