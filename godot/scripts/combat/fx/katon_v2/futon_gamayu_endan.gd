extends RefCounted
## Fūton: Gamayu Endan v2 (Katon rehberi kart 61): ateşlenen kurbağa yağı seli + yağı yukarı kıvıran yanal rüzgâr kanatları.
## Oynanış eskisiyle birebir (katon_g9.futon_gamayu): meşguliyet 1.3; ağızdan yağ topağı (hız 30, ömür 0.7, yarıçap 1, 0.1 hasar);
## 0.4 sn'de sel, 0.85 sn'de 32 m / 20° koni 3.0 hasar (savurma 8, yanma 3), 8-14-20-26 m'de yanan zemin (5 m, 5 sn), sarsıntı 1.4.
## Görünüş: alt kol ağır kehribar yağ ağızdan yere iner, ilerledikçe genişler; üstte yırtık turuncu tepeler yana yatar; iki yandan açık
## renkli keskin hava şeritleri katılır; uçta rüzgâr ince alevleri dışa savurur; yağ zeminde birikinti olarak kalıp yanar.
## Sel boyu gerçek temasla sınırlı (önündeki duvarda durur); kısalırken doku sıkışmaz, yalnız köşe A eşiğiyle kesilir.
## Görsel: plan/blender/katon/v2/futon_gamayu_endan.py → data/fx_futon_gamayu_endan.bin. Palet Y gölgelendiricisi burada (yag()), Enshin Bakuha
## ve Goemon da bunu kullanır.

const ID := "futon_gamayu_endan"
const BOYA := {
	"kanat": [Vector3(0.2, 0.27, 0.3), Vector3(0.46, 0.58, 0.62), Vector3(0.85, 0.98, 1), Vector3(1.5, 1.6, 1.6), {"sik": Vector2(0.6, 8), "kontrast": 1.3, "yirt": 0.62, "delik": 0.22, "kontur": 0.04}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## rüzgâr kanatları: açık, soğuk hava tonları (ateşten ayrı okunur)
const RUZGAR := ["FFFFFF", "F4FBFA", "E1F1EF", "C9E4E2", "A9D1D2", "86B8BE"]
const L := 32.0
const H0 := 1.5

## Palet Y (yağ ve sıcak zemin): 3 keskin ton + kızgın yarık tonu. Köşe A = yayılma eşiği (uzan). yansima = 1: sıvıdaki ince parlak
## çizgi akış kıvrımına kilitli (u = akış, v = çevre); 0: kuru toprak (yansıma kapalı). Saydamlık yok, yalnız kesme.
const YAG_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 koyu = vec3(0.085, 0.020, 0.008);
uniform vec3 orta = vec3(0.62, 0.150, 0.016);
uniform vec3 acik = vec3(2.0, 0.74, 0.045);
uniform vec3 uc_renk = vec3(4.4, 3.2, 0.85);
uniform float yansima = 1.0;
instance uniform float uzan = 2.0;
instance uniform float sonum = 0.0;
instance uniform float isi = 1.0;
instance uniform float akis = 1.2;
instance uniform float dalga = 0.05;
instance uniform float salinim = 0.05;
instance uniform float kivir = 0.0;
instance uniform float ton_kay = 0.0;
instance uniform float evre = 0.0;
varying vec4 vc;
float h3(vec3 p) { uvec3 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u) ^ ((krm_q.z ^ (krm_q.z >> 13u)) * 2798796415u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }
float n3(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h3(i), h3(i + vec3(1, 0, 0)), f.x), mix(h3(i + vec3(0, 1, 0)), h3(i + vec3(1, 1, 0)), f.x), f.y),
	           mix(mix(h3(i + vec3(0, 0, 1)), h3(i + vec3(1, 0, 1)), f.x), mix(h3(i + vec3(0, 1, 1)), h3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() {
	vc = COLOR;
	float t = TIME + vc.g * 7.0 + evre;
	float r = vc.r;
	// ağır, yavaş kabaran yüzey (yağ); dillerin ucu kendi evresiyle yana yatar
	float n = n3(VERTEX * 1.3 - vec3(0.0, 0.0, t * akis)) - 0.5;
	VERTEX += NORMAL * n * dalga * (0.4 + r);
	VERTEX.x += sin(t * 6.5 + r * 4.0) * salinim * r * r;
	VERTEX.y += cos(t * 5.3 + r * 3.0 + 1.1) * salinim * r * r + kivir * r * r;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float t = TIME + vc.g * 7.0 + evre;
	float r = vc.r;
	// akış boyunca uzayan fırça izleri: iri leke yerine uzun, kopuk çizgiler
	float iri = n3(vec3(UV.x * 2.6 - t * akis * 0.40, UV.y * 9.0, vc.g * 9.0));
	float ince = n3(vec3(UV.x * 5.0 - t * akis * 0.70, UV.y * 26.0 + iri * 1.6, vc.g * 5.0));
	float f = iri * 0.62 + ince * 0.38;
	{ hd_k *= (hd_ken((uzan + (iri - 0.5) * 0.08) - (vc.a))); }                 // yayılma ucu: kesik kenar
	float d = 0.30 + f - r * r * 0.45 - sonum * 1.35 - (1.0 - isi) * 0.42;   // soğurken düz levha kalmaz, çizgi çizgi açılır
	{ hd_k *= (hd_ken((d) - (0.0))); }
	float T = 0.40 + (f - 0.5) * 1.7 + (vc.b - 0.5) * 0.45 - r * 0.16 + ton_kay - (1.0 - isi) * 0.22;
	vec3 col = mix(koyu, orta, hd_sm(0.24, 0.29, T));
	col = mix(col, acik, hd_sm(0.58, 0.63, T));
	col = mix(col, uc_renk, hd_sm(0.88, 0.93, T));
	// sıvı yansıması: akış kıvrımına kilitli ince sıcak çizgi
	float gl = abs(fract(UV.y * 2.0 + 0.12 * sin(UV.x * 9.0 + vc.g * 6.0) - t * 0.05) - 0.5);
	if (yansima > 0.5 && gl < 0.018 * isi && T > 0.32) { col = mix(acik, uc_renk, 0.6); }
	ALBEDO = mix(koyu, col, hd_sm(0.03, 0.09, d));
	if (hd_k < 0.5) { discard; }
}
"""
static var _mats := {}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


## Palet Y gölgelendiricisi: sivi = true yağ (yansıma), false kuru zemin
static func yag(sivi := true) -> ShaderMaterial:
	var k := "s" if sivi else "k"
	if not _mats.has(k):
		if not _mats.has("_sh"):
			var sh := Shader.new()
			sh.code = Game.sh(YAG_SH)
			_mats["_sh"] = sh
		var m := ShaderMaterial.new()
		m.shader = _mats["_sh"]
		m.set_shader_parameter("yansima", 1.0 if sivi else 0.0)
		_mats[k] = m
	return _mats[k]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	pj.busy(c, 1.3)
	var d = pj.fwd(c, t)
	var v := O.yukle(ID)
	var govde := Node3D.new()
	if not v.is_empty():
		var yg := O.mi(v, "yag", yag(true), {"dalga": 0.06, "salinim": 0.04, "akis": 1.6})
		govde.add_child(yg)
	var pr = pj.shot(c, KA.agiz(pj, c), d, 30.0, govde, pj.inf(c, ID, 0.1, {"element": "katon"}), null, false, 0.7, func(p, _h):
		if not v.is_empty():
			_birikinti(v, Game.jutsu_floor_at(p), 1.6, 0.8, false))
	pr.radius = maxf(0.5, 1.0)
	pj.after(0.4, func():
		var c_l1: Node3D = __cw.get_ref()
		if not pj.live(c_l1):
			return
		var mo: Vector3 = KA.agiz(pj, c_l1)
		if not v.is_empty():
			_sel(c_l1, v, mo, d)
		# --- oynanış (eski kayıttan birebir)
		pj.after(0.45, func():
			var c_l2: Node3D = __cw.get_ref()
			Combat.hit_zone(c_l2, c_l2.global_position, d, 32.0, 20.0, 4.0 * 1.5, pj.inf(c_l2, ID, 3.0, {"knock": 8.0, "kind": "heavy", "element": "katon", "burn": 3.0, "dir": d})))
		for k in 4:
			var gy: Vector3 = c_l1.global_position + d * (8.0 + k * 6.0)
			GroundFX.add(gy, "burning", 5.0, 5.0, c_l1)
			pj.after(0.15 + k * 0.1, func():
				if not v.is_empty():
					_birikinti(v, Game.jutsu_floor_at(gy + d.cross(Vector3.UP) * (1.5 if k % 2 else -1.5)), 3.5, 5.0, true))
		pj.shake(1.4))
	Sfx.play("fire", c.global_position, 0.4)


## Sel: ağızdan 32 m; 0-0.45 sn yayılır (önünde duvar varsa orada durur), kanatlar 0.1-0.35'te yandan katılır, uçta savrulma; 1.1 sn'den sonra söner
static func _sel(c: Node3D, v: Dictionary, mo: Vector3, d: Vector3) -> void:
	var yer := Game.jutsu_floor_at(mo)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var bas := Vector3(mo.x, yer.y, mo.z) + d * 0.2
	kok.global_position = bas
	var son := Game.jutsu_floor_at(bas + d * L)
	var egim := clampf(atan2(son.y - bas.y, L), -0.35, 0.35)   # yer eğimine uy
	kok.look_at(bas + d, Vector3.UP)
	kok.rotate_object_local(Vector3.RIGHT, egim)
	kok.scale = Vector3(1.0, clampf((mo.y - yer.y) / H0, 0.5, 3.0), 1.0)
	# gerçek temas: önündeki engel seli kısaltır (dünya katmanı)
	var boy := 1.0
	var ss := c.get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(mo, mo + d * L + Vector3.UP * (son.y - bas.y), 1)
	var h := ss.intersect_ray(q)
	if not h.is_empty():
		boy = clampf(mo.distance_to(h["position"]) / L, 0.12, 1.0)
	var uzak := O.kamera_uzak(bas + d * 10.0)
	var Y := yag(true)
	var sel := O.mi(v, "sel", Y, {"uzan": 0.0, "dalga": 0.12, "salinim": 0.05, "akis": 1.0})
	var tepe := O.mi(v, "tepe", Y, {"uzan": 0.0, "dalga": 0.08, "salinim": 0.45, "akis": 2.2, "ton_kay": 0.1})
	var kanat := O.mi(v, "kanat", _boya("kanat"), {"dalga": 0.05, "salinim": 0.35, "akis": 6.0, "sonum": 1.0})
	kok.add_child(sel)
	kok.add_child(tepe)
	if uzak < 60.0:
		kok.add_child(kanat)
	var uc: MeshInstance3D = null
	if uzak < 40.0:
		uc = O.mi(v, "uc", Y, {"dalga": 0.05, "salinim": 0.5, "akis": 2.5, "sonum": 1.0})
		uc.position = Vector3(0, 0, -L * (boy - 1.0))   # ucu gerçek temasa çek
		uc.scale = Vector3.ONE * 0.01
		kok.add_child(uc)
	var isi: MeshInstance3D = null
	if uzak < 20.0:
		isi = MeshInstance3D.new()
		var qm := QuadMesh.new()
		qm.size = Vector2(5.0, 4.0)
		isi.mesh = qm
		isi.material_override = O.isi_mat()
		isi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		isi.position = Vector3(0, 2.0, -7.0)
		kok.add_child(isi)
	var l1 := O.isik(kok, 0.0, 16.0)
	if l1:
		l1.position = Vector3(0, 2.0, -8.0)
	var l2 := O.isik(kok, 0.0, 26.0)
	if l2:
		l2.position = Vector3(0, 3.0, -22.0 * boy)
	if uzak < 40.0:
		for z in [10.0, 22.0]:
			if z / L > boy:
				continue
			var kr := O.kor(16 if uzak < 15.0 else 6, 2.5, Vector3(0, 0.4, -1), 35.0, 4.0, 12.0)
			kr.position = Vector3(0, 1.2, -z)
			kok.add_child(kr)
			var krw = weakref(kr)   # zamanlayıcı silinmiş közü doğrudan yakalamasın
			kr.get_tree().create_timer(1.3).timeout.connect(func():
				var kr2 = krw.get_ref()
				if is_instance_valid(kr2):
					kr2.emitting = false)
	Sfx.play("water", mo, 0.6, 0.8)
	Sfx.play("wind", mo, 0.75, 0.9)
	Sfx.play("fire", mo + d * 6.0, 0.55, 0.9)
	O.surec(kok, 3.0, func(x: float):
		# yayılma: 0.45 sn'de gerçek boya varır (hasar anı), uçta hafif yavaşlar
		var u := clampf(x / 0.45, 0.0, 1.0)
		var uz := (1.0 - pow(1.0 - u, 1.6)) * boy
		sel.set_instance_shader_parameter("uzan", uz + 0.01)
		tepe.set_instance_shader_parameter("uzan", maxf(0.0, uz - 0.04))
		# kanatlar iki yandan katılır (ateşle kesişince), uçta incelir
		var ka := clampf((x - 0.1) / 0.25, 0.0, 1.0)
		kanat.set_instance_shader_parameter("sonum", 1.0 - ka + clampf((x - 1.0) / 0.5, 0.0, 1.0))
		kanat.position = Vector3(0, 0, 3.0 * (1.0 - ka))
		# uç: sel varınca rüzgâr ince alevleri dışa savurur
		if uc:
			var us := clampf((x - 0.42) / 0.2, 0.0, 1.0)
			uc.scale = Vector3.ONE * maxf(0.01, us) * Vector3(1.0 + 0.4 * us, 1.0, 1.0)
			uc.set_instance_shader_parameter("sonum", 1.0 - us + clampf((x - 0.9) / 0.5, 0.0, 1.0))
		# söner: tepeler 1.1-1.8, alt kol soğuyup 1.6-3.0 kesik kenarla erir (yağ birikintileri ayrı kalır)
		var so := clampf((x - 1.1) / 0.7, 0.0, 1.0)
		tepe.set_instance_shader_parameter("sonum", so)
		tepe.set_instance_shader_parameter("isi", 1.0 - 0.6 * so)
		sel.set_instance_shader_parameter("isi", 1.0 - 0.7 * clampf((x - 1.0) / 1.0, 0.0, 1.0))
		sel.set_instance_shader_parameter("sonum", clampf((x - 1.6) / 1.4, 0.0, 1.0))
		if isi:
			isi.set_instance_shader_parameter("guc", 1.2 * clampf(x / 0.3, 0.0, 1.0) * (1.0 - so))
		if l1:
			l1.light_energy = 6.0 * u * (1.0 - so)
		if l2:
			l2.light_energy = 9.0 * clampf((x - 0.3) / 0.2, 0.0, 1.0) * (1.0 - so))


## Yerde kalan yağ birikintisi; yanan = üstünde kısa alev dilleri (yanan zemin süresince), sonra soğuyup erir
static func _birikinti(v: Dictionary, at: Vector3, R: float, sure: float, yanan: bool) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at + Vector3.UP * 0.03
	kok.rotation.y = randf() * TAU
	var g := O.mi(v, "gol", yag(true), {"dalga": 0.02, "salinim": 0.0, "akis": 0.6})
	g.scale = Vector3(R, 1.0, R) * 0.2
	kok.add_child(g)
	var a: MeshInstance3D = null
	if yanan and O.kamera_uzak(at) < 40.0:
		a = O.mi(v, "alevcik", yag(true), {"dalga": 0.03, "salinim": 0.12, "akis": 2.5, "ton_kay": 0.12})
		a.scale = Vector3.ONE * 0.01
		kok.add_child(a)
	O.surec(kok, sure + 0.8, func(x: float):
		var s := 1.0 - pow(1.0 - clampf(x / 0.25, 0.0, 1.0), 3.0)
		g.scale = Vector3(R * (0.2 + 0.8 * s), 1.0, R * (0.2 + 0.8 * s))
		g.set_instance_shader_parameter("isi", 1.0 - 0.6 * clampf(x / sure, 0.0, 1.0))
		g.set_instance_shader_parameter("sonum", clampf((x - sure) / 0.8, 0.0, 1.0))
		if a:
			var ab := clampf((x - 0.1) / 0.3, 0.0, 1.0) * (1.0 - clampf((x - sure + 0.6) / 0.6, 0.0, 1.0))
			a.scale = Vector3(R * 0.7, R * 0.7 * maxf(0.01, ab), R * 0.7))
