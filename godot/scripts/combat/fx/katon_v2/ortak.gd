extends RefCounted
## Katon v2 ortak altyapı (Katon rehberi 2026-12-22): her tekniğin KENDİ Blender modellerini (data/fx_<id>.bin, plan/blender/katon/v2/<id>.py)
## yükler; aile paletli bantlı alev gölgelendiricisi, köz parçacığı, ısı kırılması, ışık sınırı (aynı anda en çok 4), zamanlı süreç.
## Görünen şekil her zaman tekniğin kendi meshinden; burada hazır efekt (çarpma / akış / mermi / duman) YOK.
## Gölgelendirici köşe rengi: R = kökten uca (deformasyon / soğuma / yırtılma), G = evre, B = katman tonu. Hareket her karede (60+ FPS).

const ISIK_RENK := Color(1.0, 0.6, 0.25)
const YI := preload("res://scripts/world/yer_izi.gd")

## Rehber paletleri (açık → koyu). F için kullanıcı Endan tarifinin 6 tonu.
const AILE := {
	"F": ["FFF7CE", "FFE458", "FFB21C", "FF7214", "EF390C", "B91E0B"],
	"Y": ["FFD35D", "FFD35D", "BA5A19", "BA5A19", "542A1D", "542A1D"],
	"K": ["CCA079", "CCA079", "796458", "796458", "382F34", "382F34"],
	"B": ["83529D", "83529D", "2B1A3E", "2B1A3E", "0B0911", "0B0911"],
	"M": ["97F6FF", "97F6FF", "167DEB", "167DEB", "162890", "162890"],
	"O": ["C8C9DB", "C8C9DB", "242432", "242432", "07070A", "07070A"],
	"S": ["FFCA63", "FFCA63", "D83220", "D83220", "52141D", "52141D"],
	"I": ["FFD39A", "FFD39A", "DA4742", "DA4742", "53213F", "53213F"],
	"DUMAN": ["594039", "594039", "594039", "383438", "383438", "383438"],
}

static var _v := {}          # id -> {"m": {ad: ArrayMesh}, "t": {ad: ImageTexture}}
static var _mat := {}        # anahtar -> Material
static var _isik_say := 0

const ALEV_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// tarif paleti: krem beyaz, parlak sarı, altın sarısı, turuncu, kızıl turuncu, koyu kırmızı
uniform vec3 c0 : source_color = vec3(1.0, 0.969, 0.808);
uniform vec3 c1 : source_color = vec3(1.0, 0.894, 0.345);
uniform vec3 c2 : source_color = vec3(1.0, 0.698, 0.110);
uniform vec3 c3 : source_color = vec3(1.0, 0.447, 0.078);
uniform vec3 c4 : source_color = vec3(0.937, 0.224, 0.047);
uniform vec3 c5 : source_color = vec3(0.725, 0.118, 0.043);
uniform float parlak = 1.15;          // HDR payı: hafif parlama, içi bembeyaz olmasın
instance uniform float sonum = 0.0;   // 0 tam, 1 tamamen eridi (kesik kenarla)
instance uniform float isi = 1.0;     // 1 taze (sarı ağırlıklı), 0 soğumuş (turuncu / kırmızı)
instance uniform float akis = 2.6;    // yüzey lekelerinin önden arkaya akış hızı
instance uniform float dalga = 0.06;  // yüzey kıpırtısı (m)
instance uniform float salinim = 0.1; // uçlarda yana dalga (m)
instance uniform float kivir = 0.0;   // uçların yukarı kıvrılması (patlama kolları, m)
instance uniform float ton_kay = 0.0; // anlık parlama: bütün tonu yukarı iter
instance uniform float evre = 0.0;
varying vec3 vc;

float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	vc = COLOR.rgb;
	float t = TIME + vc.g * 7.0 + evre;
	float r = vc.r;
	// akan yüzey: desen önden arkaya (+Z) kayar; kök sakin, uç oynak (merminin rotası sabit, dönüş hissi yüzeyden)
	float n = n3(VERTEX * 3.0 - vec3(0.0, 0.0, t * akis)) - 0.5;
	VERTEX += NORMAL * n * dalga * (0.35 + r);
	// alev dilleri aynı anda aynı yöne gitmez: her parçanın kendi evresi
	VERTEX.x += sin(t * 9.0 + r * 5.0) * salinim * r * r;
	VERTEX.y += cos(t * 7.3 + r * 4.0 + 1.3) * salinim * r * r + kivir * r * r;
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + vc.g * 7.0 + evre;
	float r = vc.r;
	// elle boyanmış bantlar: katman tonu + akan lekeler - uca doğru soğuma; geçiş yok, keskin bant
	float lek = n3(vec3(UV.x * 5.0 - t * akis * 0.8, UV.y * 6.0, vc.g * 9.0));
	float ton = vc.b + (lek - 0.5) * 0.42 - r * 0.45 + 0.12 + ton_kay - (1.0 - isi) * 0.45;
	// yırtık uç: uca doğru ve sönerken kesik kenarla erir (saydamlık yok, yalnız kesme)
	float yirt = n3(vec3(UV.x * 7.0 - t * 3.0, UV.y * 9.0, vc.g * 5.0));
	// kenar yumuşatma (kullanıcı 2026-12-22 "pikselleri görünüyor"): kesik kenar ve bant sınırı tek piksel genişliğinde
	// yumuşar; bant yine keskin, merdiven kalkar. Kenar MSAA açıkken alfa-kapsama ile pürüzsüz, kapalıyken kesme.
	float d = yirt - (r * r * 0.55 - 0.2 + sonum * 1.25);
	float aw = max(fwidth(d), 1e-4);
	{ hd_k *= (hd_ken((d) - (-aw))); }
	ALPHA = clamp(d / aw * 0.5 + 0.5, 0.0, 1.0);
	// ALPHA_ANTIALIASING_EDGE KULLANMA: motor nesneyi saydam sıraya atar (ateşin içinde siyah delik, taş duvar hayalet: 2026-12-23)
	
	float w = clamp(fwidth(ton) * 0.75, 1e-4, 0.05);
	vec3 col = c5;
	col = mix(col, c4, smoothstep(0.30 - w, 0.30 + w, ton));
	col = mix(col, c3, smoothstep(0.44 - w, 0.44 + w, ton));
	col = mix(col, c2, smoothstep(0.58 - w, 0.58 + w, ton));
	col = mix(col, c1, smoothstep(0.72 - w, 0.72 + w, ton));
	col = mix(col, c0, smoothstep(0.86 - w, 0.86 + w, ton));
	ALBEDO = col * mix(1.0, parlak, smoothstep(0.58 - w, 0.58 + w, ton));

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""

const ISI_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
uniform sampler2D ekran : hint_screen_texture, filter_linear_mipmap;
instance uniform float guc = 1.0;
void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

void fragment() {
	// sıcak hava kırılması: arkadaki görüntü dalgalanır; ortası güçlü, kenarı sıfır (renk eklemez)
	vec2 c = UV - vec2(0.5, 0.55);
	float m = clamp(1.0 - length(c * vec2(1.0, 0.8)) * 2.0, 0.0, 1.0);
	m *= m;
	vec2 o = vec2(sin(UV.y * 34.0 + TIME * 15.0), cos(UV.x * 27.0 - TIME * 12.0)) * 0.007 * m * guc;
	ALBEDO = textureLod(ekran, SCREEN_UV + o, 0.0).rgb;
	ALPHA = ke_ad(0.01, m);
}
"""



## Tekniğin kendi modelleri: {"m": {ad: ArrayMesh}, "t": {ad: ImageTexture}}; dosya yoksa boş sözlük
static func yukle(id: String) -> Dictionary:
	if _v.has(id):
		return _v[id]
	var f := FileAccess.open("res://data/fx_%s.bin" % id, FileAccess.READ)
	if f == null:
		push_warning("Katon v2: data/fx_%s.bin yok" % id)
		_v[id] = {}
		return {}
	f.get_buffer(4)
	var ms := {}
	for _i in f.get_32():
		var ad := f.get_buffer(f.get_16()).get_string_from_utf8()
		var nv := f.get_32()
		var ni := f.get_32()
		# toplu okuma (2026-12-25): köşe köşe okumak ilk atışta oyunu donduruyordu
		var pv := f.get_buffer(nv * 12).to_vector3_array()
		var nv3 := f.get_buffer(nv * 12).to_vector3_array()
		var cv := f.get_buffer(nv * 16).to_color_array()
		var uv := f.get_buffer(nv * 8).to_vector2_array()
		var I := f.get_buffer(ni * 4).to_int32_array()
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = pv
		arr[Mesh.ARRAY_NORMAL] = nv3
		arr[Mesh.ARRAY_COLOR] = cv
		arr[Mesh.ARRAY_TEX_UV] = uv
		arr[Mesh.ARRAY_INDEX] = I
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		ms[ad] = am
	var ts := {}
	if f.get_position() < f.get_length():
		for _i in f.get_32():
			var ad := f.get_buffer(f.get_16()).get_string_from_utf8()
			var S := f.get_32()
			var img := Image.create_from_data(S, S, false, Image.FORMAT_RGBA8, f.get_buffer(S * S * 4))
			img.generate_mipmaps()
			ts[ad] = ImageTexture.create_from_image(img)
	_v[id] = {"m": ms, "t": ts}
	return _v[id]


## Bantlı alev malzemesi: aile kodu (F, Y, K, B, M, O, S, I, DUMAN) ya da 6 HEX'lik dizi; parlak = açık bantlara HDR payı
static func alev(aile = "F", parlak := 1.15) -> ShaderMaterial:
	var renk: Array = AILE.get(aile, AILE["F"]) if aile is String else aile
	var key := "alev|%s|%.2f" % [str(renk), parlak]
	if _mat.has(key):
		return _mat[key]
	if not _mat.has("_sh"):
		var sh := Shader.new()
		sh.code = Game.sh(ALEV_SH)
		_mat["_sh"] = sh
	var m := ShaderMaterial.new()
	m.shader = _mat["_sh"]
	for k in 6:
		m.set_shader_parameter("c%d" % k, Color(renk[k]))
	m.set_shader_parameter("parlak", parlak)
	_mat[key] = m
	return m


## Isı kırılması (ekran dokusu dalgalanır, renk eklemez); QuadMesh ile, kendiliğinden kameraya döner. instance uniform guc
static func isi_mat() -> ShaderMaterial:
	if not _mat.has("isi"):
		var sh := Shader.new()
		sh.code = Game.sh(ISI_SH)
		var m := ShaderMaterial.new()
		m.shader = sh
		_mat["isi"] = m
	return _mat["isi"]


static func duz_mat(col: Color) -> StandardMaterial3D:
	var key := "duz|" + col.to_html()
	if not _mat.has(key):
		var m := StandardMaterial3D.new()
		m.albedo_color = col
		_mat[key] = m
	return _mat[key]


static func _kor_mat() -> StandardMaterial3D:
	if not _mat.has("kor"):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.vertex_color_use_as_albedo = true
		m.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		_mat["kor"] = m
	return _mat["kor"]


## Tekniğin kendi meshinden örnek: prm = instance uniform (sonum, isi, akis, dalga, salinim, kivir, ton_kay)
static func mi(v: Dictionary, ad: String, mat: Material, prm := {}) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = (v.get("m", {}) as Dictionary).get(ad)
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.set_instance_shader_parameter("evre", randf() * 10.0)
	for k in prm:
		m.set_instance_shader_parameter(k, prm[k])
	return m


## Yoğrulan teknikte (tuş basılı) dünya merkezinde duran ölçekli tutucu: parçalar global konumunu korur, boyu büyür.
## Buraya eklenen parçanın yerini global_position ile yaz (position tutucunun ölçeğiyle çarpılır).
static var _tut := {}
static func sahne() -> Node:
	var sc := (Engine.get_main_loop() as SceneTree).current_scene
	if VFX.yog_g < 1.02:
		return sc
	var k := snappedf(VFX.yog_g, 0.05)
	for e in _tut.keys():
		if not is_instance_valid(_tut[e]):
			_tut.erase(e)
		elif e != k and _tut[e].get_child_count() == 0:
			_tut[e].queue_free()
			_tut.erase(e)
	if not _tut.has(k) or _tut[k].is_queued_for_deletion():
		var n := Node3D.new()
		n.name = "YogurmaTutucu"
		n.scale = Vector3.ONE * k
		sc.add_child(n)
		_tut[k] = n
	return _tut[k]


static func kamera_uzak(p: Vector3) -> float:
	var cam := (Engine.get_main_loop() as SceneTree).root.get_viewport().get_camera_3d()
	return cam.global_position.distance_to(p) if cam else 0.0


## Gecikmeli geri çağrı (after / every / on_tick / surec) için zayıf bağ: silinmiş düğümü doğrudan yakalayan lambda her çağrıda
## Godot hatası basar (günlük seli = kare takılması). Geçersiz / null düğüm için boş bağ (get_ref() = null)
## Düğüm değilse (sayı, vektör, sözlük) değerin kendisini taşır.
static func zb(n) -> Bag:
	var b := Bag.new()
	if is_instance_valid(n):
		b.w = weakref(n)
	elif typeof(n) == TYPE_OBJECT or typeof(n) == TYPE_NIL:
		b.w = WeakRef.new()
	else:
		b.v = n
	return b


class Bag extends RefCounted:
	var w: WeakRef = null
	var v = null

	func get_ref():
		return w.get_ref() if w != null else v


## Zamanlı süreç: fn(t) her kare (0..sure), bitince düğüm silinir
static func surec(n: Node, sure: float, fn: Callable) -> void:
	var tw := n.create_tween()
	var yg := VFX.yog_g
	if yg < 1.02:
		tw.tween_method(fn, 0.0, sure, sure)
	else:   # süreç içinde doğan parça da aynı boyda
		tw.tween_method(func(x: float):
			var o := VFX.yog_g
			VFX.yog_g = yg
			fn.call(x)
			VFX.yog_g = o, 0.0, sure, sure)
	tw.tween_callback(n.queue_free)


## Közler / kıvılcımlar: ince çizgi (hız yönünde uzamış) ve küçük parça; 0.2-0.6 sn'de söner, yavaşlayınca hafif yükselir
static func kor(adet: int, yaricap: float, yon: Vector3, ac: float, v0: float, v1: float, tek := false, cizgi := true) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = maxi(1, adet)
	p.lifetime = 0.6
	p.one_shot = tek
	p.explosiveness = 0.9 if tek else 0.0
	p.local_coords = false
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = yaricap
	pm.direction = yon
	pm.spread = ac
	pm.initial_velocity_min = v0
	pm.initial_velocity_max = v1
	pm.gravity = Vector3(0, 2.2, 0)
	pm.damping_min = 4.0
	pm.damping_max = 9.0
	pm.lifetime_randomness = 0.66
	pm.particle_flag_align_y = cizgi
	var gr := Gradient.new()
	gr.offsets = PackedFloat32Array([0.0, 0.4, 1.0])
	gr.colors = PackedColorArray([Color("FFE458"), Color("FF7214"), Color("B91E0B")])
	var gt := GradientTexture1D.new()
	gt.gradient = gr
	pm.color_ramp = gt
	var cv := Curve.new()
	cv.add_point(Vector2(0, 1))
	cv.add_point(Vector2(0.7, 0.8))
	cv.add_point(Vector2(1, 0))
	var ct := CurveTexture.new()
	ct.curve = cv
	pm.scale_curve = ct
	pm.scale_min = 0.6
	pm.scale_max = 1.3
	p.process_material = pm
	var q := QuadMesh.new()
	q.size = Vector2(0.035, 0.16) if cizgi else Vector2(0.07, 0.06)
	q.material = _kor_mat()
	p.draw_pass_1 = q
	p.emitting = true
	return p


## Gölgesiz hareketli ışık; aynı anda en çok 4 (rehber). Dolunca null
static func isik(at: Node3D, enerji: float, menzil: float, renk := ISIK_RENK) -> OmniLight3D:
	if _isik_say >= 4:
		return null
	var l := OmniLight3D.new()
	l.light_color = renk
	l.light_energy = enerji
	l.omni_range = menzil
	l.shadow_enabled = false
	_isik_say += 1
	l.tree_exiting.connect(func(): _isik_say -= 1)
	at.add_child(l)
	return l
