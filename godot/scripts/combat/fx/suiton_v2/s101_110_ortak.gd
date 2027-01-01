extends RefCounted
## Suiton v2 kart 101-110 (Mizu Arare, Gekiryūdan, Suien klanı) küçük ortak araçları. Hazır efekt YOK: yalnız her tekniğin
## KENDİ Blender meshlerini (data/fx_<id>.bin) ve kendi dokularını yerleştirme yardımcıları + Suien görüş perdesi gölgelendiricisi.

const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")

static var _mat := {}


## Tekniğin kendi ıslak leke dokusundan (Blender'da üretildi) zemine kısa ıslaklık; sure sonra kesik söner. Yeni wet / su kaynağı yaratmaz.
static func islak(v: Dictionary, ad: String, at: Vector3, boyut: Vector2, sure: float, yon := Vector3.ZERO) -> void:
	var tx = (v.get("t", {}) as Dictionary).get(ad)
	if tx == null:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx
	dc.size = Vector3(boyut.x, 2.0, boyut.y)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = at + Vector3.UP * 0.4
	if yon.length() > 0.1:
		dc.rotation.y = atan2(yon.x, yon.z)
	else:
		dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(sure)
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)


## Yere yatırma: dört nokta zeminden eğim (havuz / huni / halka zemine oturur)
static func egim(pj, at: Vector3, r: float) -> Basis:
	var px: Vector3 = pj.gp(at + Vector3(r, 0, 0))
	var nx: Vector3 = pj.gp(at - Vector3(r, 0, 0))
	var pz: Vector3 = pj.gp(at + Vector3(0, 0, r))
	var nz: Vector3 = pj.gp(at - Vector3(0, 0, r))
	var n := (pz - nz).cross(px - nx).normalized()
	if n.y < 0.0:
		n = -n
	if n.y < 0.75:   # basamak / duvar: düz kal
		n = Vector3.UP
	var x := Vector3.RIGHT - n * n.dot(Vector3.RIGHT)
	x = x.normalized()
	return Basis(x, n, x.cross(n))


## Sert parça (gekiryūdan kayaları): 3 bant toprak taşı, sahne ışığı alır
const KAYA_SH := """
shader_type spatial;
render_mode specular_disabled;
uniform vec3 c0 : source_color;
uniform vec3 c1 : source_color;
uniform vec3 c2 : source_color;
void fragment() { ALBEDO = c1; ROUGHNESS = 0.9; }
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c0, c1, smoothstep(-0.05 - w, -0.05 + w, nl));
	b = mix(b, c2, smoothstep(0.6 - w, 0.6 + w, nl));
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c1, vec3(0.02)) * 0.9;
}
"""


static func kaya_mat() -> ShaderMaterial:
	if not _mat.has("kaya"):
		var sh := Shader.new()
		sh.code = Game.sh(KAYA_SH)
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("c0", Color("3D332C"))
		m.set_shader_parameter("c1", Color("6E5D4C"))
		m.set_shader_parameter("c2", Color("A38E74"))
		_mat["kaya"] = m
	return _mat["kaya"]


## Ryokuu görüş perdesi: kenardan içeri yürüyen KESİK yeşil yağmur bandı (yumuşak sis değil), üstünde düşen kesik çizgiler.
## k = 0..1 perde (oynanış değeri eskisiyle aynı yoldan gelir)
const PERDE_SH := """
shader_type canvas_item;
uniform float k = 0.0;
float h1(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n1(float x) { float i = floor(x); float f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(h1(vec2(i, 3.1)), h1(vec2(i + 1.0, 3.1)), f); }
void fragment() {
	vec2 q = UV - 0.5;
	q.x *= 1.6;
	float r = length(q) * 1.25;
	float a = atan(q.y, q.x);
	// kesik sınır: açıya göre dalgalı, yukarıdan damlayan dişler
	float sinir = 1.0 - k * 0.62 + (n1(a * 5.0 + TIME * 0.6) - 0.5) * 0.12 + (n1(a * 17.0 - TIME * 1.3) - 0.5) * 0.06;
	float w = fwidth(r) * 1.5;
	float dis = smoothstep(sinir - w, sinir + w, r);
	float ic = smoothstep(sinir + 0.07 - w, sinir + 0.07 + w, r);
	vec3 col = mix(vec3(0.15, 0.62, 0.45), vec3(0.03, 0.27, 0.21), ic);
	// düşen kesik yağmur çizgileri (ekranın her yerinde, k ile seyrek -> sık)
	float cid = floor(UV.x * 70.0);
	float yy = fract(UV.y * 2.2 - TIME * (1.8 + h1(vec2(cid, 1.0)) * 1.2) + h1(vec2(cid, 7.0)));
	float cx = abs(fract(UV.x * 70.0) - 0.5);
	float cizgi = step(yy, 0.16) * step(cx, 0.09) * step(1.0 - k * 0.45, h1(vec2(cid, 4.0)));
	float al = max(dis * 0.92, cizgi * 0.85) * step(0.01, k);
	COLOR = vec4(mix(col, vec3(0.78, 1.0, 0.86), cizgi * (1.0 - dis)), al);
}
"""


static func perde_mat() -> ShaderMaterial:
	if not _mat.has("perde_sh"):
		var sh := Shader.new()
		sh.code = Game.sh(PERDE_SH)
		_mat["perde_sh"] = sh
	var m := ShaderMaterial.new()
	m.shader = _mat["perde_sh"]
	return m


## Sürekli kaynak sesi (uçuşta gövdeye bağlı); düğümle birlikte gider
static func ses(n: Node3D, ad: String, pitch: float, vol: float, birim := 6.0) -> AudioStreamPlayer3D:
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick(ad)
	a.unit_size = birim
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * vol))
	a.pitch_scale = pitch
	a.autoplay = true
	n.add_child(a)
	return a
