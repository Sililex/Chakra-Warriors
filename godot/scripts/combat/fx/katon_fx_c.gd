class_name KatonFXC
extends RefCounted
## Katon grubu C: on beş tekniğin görselleri. Ateş malzemesi / yapı taşı KatonLib'den; şekil, hareket ve sahne her tekniğin kendisinin.
## Kanon ayrımları: Amaterasu / Enton KARA alev (bu dosyanın kendi kara alev gölgelendiricileri; KatonLib alevinin renk değişimi değil),
## Gudōdama / Gudōkasa Arayış Topu (ateş değil: kendi mat-siyah sıvı küre gölgelendiricisi + silinen madde kırıntısı),
## Susanoo: Kaien gerçek Susanoo'nun matkabını kullanır, alev sargısı burada. Ortak efekt yardımcısı yok.
## Oynanış (hasar çağrıları, durumlar, süreler, menzil, hedefleme, mermi davranışı) ana ağaçtaki işleyicilerden satır satır taşındı.

const FIRE_L := Color(1.0, 0.58, 0.2)
const CRIM_L := Color(1.0, 0.28, 0.16)

static var _cache := {}


## Arayış Topu (Gudōdama): ateş değil — mat zifiri sıvı küre; ince gri cel kenar ışığı, keskin dış mürekkep konturu,
## tek parlak benek. wob: yüzeyin sıvı gibi dalgalanması (biçim değiştirirken artar).
const TSB_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;

instance uniform float wob = 0.04;
instance uniform float seed = 0.0;

KNOISE

void vertex() {
	float n = kn(VERTEX.xy * 3.0 + VERTEX.zz * 2.0 + vec2(seed, TIME * 1.5));
	VERTEX += NORMAL * (n - 0.5) * wob;
}

void fragment() {
	vec3 nn = normalize(NORMAL);
	float fv = clamp(dot(nn, VIEW), 0.0, 1.0);
	vec3 col = vec3(0.026, 0.026, 0.032);
	if (fv < 0.3) {
		col = vec3(0.12, 0.12, 0.13);
	}
	if (fv < 0.12) {
		col = vec3(0.008, 0.008, 0.01);
	}
	vec3 lv = normalize(vec3(-0.45, 0.7, 0.55));
	float sp = dot(normalize(lv + VIEW), nn);
	if (sp > 0.965) {
		col = vec3(0.36, 0.36, 0.38);
	}
	ALBEDO = col;
}
"""

## Yağ seli (şerit mesh; UV.x boy, UV.y en): koyu amber, akan parlak yağ çizgileri; ignite ilerledikçe yağ uçtan uca alev
## rampasına döner (tutuşma cephesi akıntı boyunca koşar).
const OIL_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

instance uniform float head = 1.0;
instance uniform float ignite = 0.0;
instance uniform float fade = 1.0;
instance uniform float seed = 0.0;
instance uniform float tiles = 10.0;

KNOISE

float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float ke_k = 1.0;
	float u = UV.x;
	float v = UV.y * 2.0 - 1.0;
	ke_k *= ke_ad(u, head); if (ke_k <= 0.004) { discard; }
	// gürültü metre ölçeğinde ince (tiles = şeridin metre boyu): dev mesh'te kocaman leke olmasın
	float n = kn(vec2(u * tiles * 1.6 - TIME * 3.0, v * 3.0 + seed));
	float edge = 1.0 - abs(v + (n - 0.5) * 0.18);
	ke_k *= ke_ad(0.02, edge); if (ke_k <= 0.004) { discard; }
	// yuvarlak, parlak amber akış: kenara doğru koyulaşır, ortada akan ince parlak çizgi
	vec3 col = mix(vec3(0.36, 0.2, 0.04), vec3(0.62, 0.4, 0.09), smoothstep(0.15, 0.6, edge));
	float gl = kn(vec2(u * tiles * 3.0 - TIME * 4.5, seed * 3.0));
	float band = 1.0 - hd_sm(0.0, 0.12, abs(v + 0.3));
	col = mix(col, vec3(0.92, 0.78, 0.42), band * smoothstep(0.45, 0.75, gl) * 0.85);
	float burn = ignite * 1.2 - u - (n - 0.5) * 0.08;
	if (burn > 0.0) {
		// tutuşan yağ: kararır, içinde kızgın kor damarları (asıl alev üstündeki dillerde)
		float f = kn(vec2(u * tiles * 2.2 - TIME * 2.0, v * 4.0 + seed));
		col = mix(vec3(0.16, 0.06, 0.02), vec3(0.95, 0.38, 0.06), smoothstep(0.55, 0.8, f) * smoothstep(0.2, 0.6, edge));
	}
	ALBEDO = pow(col, vec3(2.2));
	ALPHA = 0.92 * fade * smoothstep(0.02, 0.35, edge) * smoothstep(1.0, 5.0, -VERTEX.z);
	ALPHA *= ke_k;
}
"""

## Yer halkası (PlaneMesh 2x2). kind 0: kuchiyose mühür çemberi (fırça izli çift halka + yazı çentikleri, mürekkep);
## kind 1: Arayış Topu silme dalgası (koyu, kenarı dağınık halka).
const RING_SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

instance uniform float fade = 1.0;
instance uniform float grow = 1.0;
instance uniform float seed = 0.0;
instance uniform float kind = 0.0;

KNOISE

float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float ke_k = 1.0;
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p) / max(grow, 0.001);
	ke_k *= ke_ad(r, 1.0); if (ke_k <= 0.004) { discard; }
	float a = atan(p.y, p.x);
	float br = kn(vec2(a * 6.0 + seed, r * 9.0));
	float m = 0.0;
	vec3 col = vec3(0.05, 0.04, 0.04);
	if (kind < 0.5) {
		m = ke_ad(0.86, r + (br - 0.5) * 0.03) * ke_ad(r, 0.95);
		m = max(m, ke_ad(0.56, r) * ke_ad(r, 0.6 + (br - 0.5) * 0.02));
		float sec = fract(a / 6.2831853 * 14.0 + seed);
		m = max(m, ke_ad(0.63, r) * ke_ad(r, 0.82) * ke_ad(abs(sec - 0.5), 0.06 + br * 0.04));
		m *= ke_ad(0.18, br);
	} else {
		m = smoothstep(0.7, 0.9, r + (br - 0.5) * 0.12) * (1.0 - hd_sm(0.95, 1.0, r));
		col = vec3(0.02, 0.02, 0.025);
	}
	float al = m * fade;
	if (al < 0.01) {
		discard;
	}
	ALBEDO = col;
	ALPHA = al;
	ALPHA *= ke_k;
}
"""


static func _mat(key: String, code: String) -> ShaderMaterial:
	if _cache.has(key):
		return _cache[key]
	var sh = Shader.new()
	sh.code = Game.sh(code.replace("KNOISE", KatonLib.KNOISE))
	var m = ShaderMaterial.new()
	m.shader = sh
	_cache[key] = m
	return m


static func _sphere_mesh() -> SphereMesh:
	if not _cache.has("sph"):
		var s = SphereMesh.new()
		s.radius = 1.0
		s.height = 2.0
		s.radial_segments = 24
		s.rings = 12
		_cache["sph"] = s
	return _cache["sph"]


# ================================================================== yapı taşları: kara alev
## Kalıcı kara alev dili (düğüme iliştirmek için)
static func _black_tongue_mi(h: float, w: float, ax: Vector3, heat := 1.0) -> MeshInstance3D:
	# 2026-11-24: opak alev dili, kara palet (zifiri gövde, mor-bordo kenar) — Katon ateşleriyle aynı yapı
	return KatonLib.tongue_mi(h, w, ax, KatonLib.PAL_BLACK, 3, 0.0, heat)


## Sahnede yaşayan kara alev dili: doğar, ağır ağır kabarır, ısısı düşüp kısalır, söner
static func _black_tongue(host: Node, p: Vector3, h: float, w: float, life: float, ax := Vector3.UP, vel := Vector3.ZERO) -> MeshInstance3D:
	var mi = _black_tongue_mi(h * 0.3, w * 0.6, ax, 1.1)
	KatonLib.put(host, mi, p)
	var tw = mi.create_tween().set_parallel()
	tw.tween_property(mi, "scale", Vector3(w, h, w), life * 0.35).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_method(KatonLib.pf(mi, "heat"), 1.1, 0.0, life).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	if vel != Vector3.ZERO:
		tw.tween_property(mi, "position", p + vel * life, life).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.chain().tween_callback(mi.queue_free)
	return mi


## Kara alev kütlesi örneği (küre): yarıçap r
static func _black_mass_mi(r: float, _wob := 0.3) -> MeshInstance3D:
	# opak kabaran kara alev kütlesi (ateş topu malzemesi, kara palet)
	return KatonLib.lump_mi(r, KatonLib.PAL_BLACK, 1.1)


## Kara alev küresi: kütle + tepesinden kalkan üç ağır kara dil (çocuk düğüm, birlikte ölçeklenir)
static func _black_orb(r: float) -> Node3D:
	# kara alev küresi: küçük zifiri çekirdek + çevresinden yukarı yalayan ince kara alev dilleri (topak mürekkep lekesi gibi duruyordu)
	var root = Node3D.new()
	root.add_child(_black_mass_mi(r * 0.55, 0.28))
	for k in 8:
		var a = k * TAU / 8.0 + randf() * 0.4
		var tg = _black_tongue_mi(r * randf_range(1.6, 2.6), r * 0.55, Vector3(cos(a) * 0.3, 1.0, sin(a) * 0.3), 1.1)
		tg.position = Vector3(cos(a) * r * 0.4, -r * 0.3, sin(a) * r * 0.4)
		root.add_child(tg)
	return root


## Kara alev patlaması: dışa / yukarı savrulan ağır kara diller + yere çöken koyu leke (ışık yok)
static func _black_burst(host: Node, p: Vector3, s: float) -> void:
	for k in 12:
		var a = k * TAU / 12.0 + randf() * 0.4
		var ax = Vector3(cos(a), randf_range(0.6, 1.4), sin(a)).normalized()
		_black_tongue(host, p, randf_range(1.2, 2.0) * s, randf_range(0.8, 1.2) * s, randf_range(0.45, 0.7), ax, ax * 1.5 * s)
	var core = _black_mass_mi(0.12 * s, 0.4)   # küçük çekirdek: dev kara küre mürekkep lekesi gibi duruyordu
	KatonLib.put(host, core, p)
	var tw = core.create_tween().set_parallel()
	tw.tween_property(core, "scale", Vector3.ONE * 0.35 * s, 0.2).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_method(KatonLib.pf(core, "fade"), 1.0, 0.0, 0.25).set_delay(0.2)   # kara alev kül/duman bırakmaz: söner
	tw.chain().tween_callback(core.queue_free)


# ================================================================== yapı taşları: Arayış Topu
static func _tsb_mi(mesh: Mesh, wob := 0.04) -> MeshInstance3D:
	var mi = KatonLib.gi(mesh, _mat("tsb", TSB_SHADER))
	mi.set_instance_shader_parameter("seed", randf() * 10.0)
	mi.set_instance_shader_parameter("wob", wob)
	return mi


static func _tsb_ball(r: float) -> MeshInstance3D:
	var mi = _tsb_mi(_sphere_mesh(), 0.05)
	mi.scale = Vector3.ONE * r
	return mi


## Arayış Topundan şakujō / mızrak (ileri = -Z): ince sap, ucunda yaprak biçimli ağız, arkada halka düğüm
static func _tsb_staff() -> Node3D:
	if not _cache.has("staff_mesh"):
		var b = MB.new()
		var k = Color(0.05, 0.05, 0.06)
		b.add("cyl", Vector3(0, 0, 0.1), Vector3(0.09, 2.6, 0.09), k, Vector3(90, 0, 0), 8)
		b.add("sphere", Vector3(0, 0, -1.35), Vector3(0.26, 0.1, 0.55), k, Vector3.ZERO, 10)
		b.add("cone", Vector3(0, 0, -1.8), Vector3(0.16, 0.5, 0.06), k, Vector3(-90, 0, 0), 6)
		b.add("sphere", Vector3(0, 0, 1.35), Vector3(0.16, 0.16, 0.16), k, Vector3.ZERO, 8)
		_cache["staff_mesh"] = b.build(null)
	var root = Node3D.new()
	root.add_child(_tsb_mi(_cache["staff_mesh"], 0.02))
	return root


## Silinen madde kırıntıları (anime: Arayış Topunun değdiği şey gri-beyaz pul pul dağılıp yok olur): yavaş sarmal savrulma
static func _erase_flakes(host: Node, p: Vector3, n: int, spread: float, bias := Vector3.ZERO) -> void:
	if not _cache.has("flake_mesh"):
		var b = MB.new()
		b.add("box", Vector3.ZERO, Vector3(0.12, 0.16, 0.02), Color(0.82, 0.83, 0.85))
		b.add("box", Vector3(0.05, -0.05, 0.0), Vector3(0.07, 0.09, 0.02), Color(0.6, 0.61, 0.63), Vector3(0, 0, 30))
		_cache["flake_mesh"] = b.build(KatonLib.flat_mat())
	for i in n:
		var mi = KatonLib.gi(_cache["flake_mesh"], null)
		var dirv = (Vector3(randf_range(-1, 1), randf_range(-0.3, 1), randf_range(-1, 1)).normalized() + bias).normalized()
		var p0 = p + dirv * randf_range(0.1, 0.5)
		KatonLib.put(host, mi, p0)
		mi.scale = Vector3.ONE * randf_range(0.6, 1.5)
		mi.rotation = Vector3(randf() * TAU, randf() * TAU, randf() * TAU)
		var life = randf_range(0.6, 1.2)
		var swirl = randf_range(-2.5, 2.5)
		var dist = spread * randf_range(0.5, 1.0)
		var tw = mi.create_tween()
		var mi_kutu := [mi]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		tw.tween_method(func(x: float) -> void:
			var mi_can = VFX.canli(mi_kutu)
			if not is_instance_valid(mi_can):
				return
			var off = dirv.rotated(Vector3.UP, swirl * x) * dist * (1.0 - pow(1.0 - x, 2.0))
			mi_can.global_position = p0 + off + Vector3.UP * x * 0.6
			mi_can.rotation += Vector3(0.2, 0.3, 0.1)
			mi_can.scale = Vector3.ONE * maxf(0.02, 1.0 - x * x) * 1.1, 0.0, 1.0, life)
		tw.tween_callback(mi.queue_free)


## Silme anı: madde Arayış Topuna çekilir gibi içe çöken siyah nokta + dağınık koyu halka + kırıntılar
static func _tsb_erase(host: Node, p: Vector3, s: float) -> void:
	var dot = _tsb_ball(0.15 * s)
	KatonLib.put(host, dot, p)
	var tw = dot.create_tween()
	tw.tween_property(dot, "scale", Vector3.ONE * 0.75 * s, 0.08).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(dot, "scale", Vector3.ONE * 0.02, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	tw.tween_callback(dot.queue_free)
	_ring(host, p, 1.6 * s, 0.35, 1.0, Vector3.ZERO)
	_erase_flakes(host, p, int(14 * s) + 4, 2.2 * s)


## Yer / hava halkası: kind 0 mühür, 1 silme dalgası. nrm sıfırsa kameraya bakar (silme dalgası), değilse o düzlemde yatar
static func _ring(host: Node, p: Vector3, r: float, life: float, kind: float, nrm: Vector3) -> MeshInstance3D:
	var mi = KatonLib.gi(KatonLib._plane(), _mat("ring", RING_SHADER))
	mi.set_instance_shader_parameter("kind", kind)
	mi.set_instance_shader_parameter("seed", randf() * 10.0)
	mi.set_instance_shader_parameter("fade", 1.0)
	mi.set_instance_shader_parameter("grow", 0.2)
	KatonLib.put(host, mi, p)
	var n = nrm
	if n == Vector3.ZERO:
		var cam = host.get_viewport().get_camera_3d()
		n = (cam.global_position - p).normalized() if cam else Vector3.UP
	mi.global_basis = KatonLib.axis_basis(n) * Basis.from_scale(Vector3(r, 1.0, r))
	var tw = mi.create_tween()
	tw.tween_method(KatonLib.pf(mi, "grow"), 0.2, 1.0, life * 0.45).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_method(KatonLib.pf(mi, "fade"), 1.0, 0.0, life * 0.55)
	tw.tween_callback(mi.queue_free)
	return mi


# ================================================================== ortak oynanış (eski görsel çağrıların oyun etkisi)
## Eski ateş patlamasının oyun tarafı: saç/kumaş savrulur, zemine yakınsa yanan zemin, sarsıntı
static func _blast_marks(pos: Vector3, s: float) -> void:
	Dangle.blast(pos, 40.0 * s, 6.0 * s)
	var g = KatonLib.floor_at(pos)
	if pos.y - g.y < 3.0 * s:
		GroundFX.add(g + Vector3.UP * 0.12, "burning", 1.2 * s + 0.8, 4.0)
	if Game.world:
		Game.world.env.add_shake(0.7 * s)
	Sfx.play("boom", pos, 1.3)


## Eski sinematik geri çekilmenin karşılığı: oyuncu kamerası kısa süre geri çekilir
static func _cam_pull(c: Node3D, extra: float, hold: float) -> void:
	if not "cam_dist" in c or c.has_meta("cine"):
		return
	var base: float = c.cam_dist
	c.set_meta("cine", true)
	var tw = c.create_tween().set_ignore_time_scale(true)
	tw.tween_property(c, "cam_dist", base + extra, 0.18).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_interval(hold)
	tw.tween_property(c, "cam_dist", base, 0.4).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(func(): c.remove_meta("cine"))


static func _eye_mat() -> StandardMaterial3D:
	if not _cache.has("eye"):
		var m = StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color(1.0, 0.08, 0.08)
		_cache["eye"] = m
	return _cache["eye"]


## Sharingan anı: iki gözde kızıl parıltı (baş kemiğine bağlı), şakaktan geriye kısa kızıl çizgi
static func _eyes(pj: PathJutsu, c: Node3D, dur: float) -> void:
	var hb = pj.bone_attach(c, "Head")
	if hb == null:
		return
	for sx in [-1.0, 1.0]:
		var mi = KatonLib.gi(_sphere_mesh(), _eye_mat())
		mi.position = Vector3(sx * 0.032, 0.065, 0.095)
		mi.scale = Vector3(0.011, 0.008, 0.004)
		hb.add_child(mi)
		var gl = KatonLib.glow_mi(Color(1.0, 0.12, 0.1), 0.05)
		gl.position = Vector3(sx * 0.034, 0.065, 0.1)
		hb.add_child(gl)
		var tw = gl.create_tween()
		tw.tween_property(gl, "scale", Vector3.ONE * 0.16, 0.12).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tw.tween_property(gl, "scale", Vector3.ONE * 0.06, 0.3)
	pj.free_after(dur, hb)


# ================================================================== 1) Bakufu Ranbu
## Patlama Dalgası Çılgın Dansı (kaynak: anime, Obito ↔ Kakashi / Gai, refs/bakufu_ranbu): Tora mührü → ağızdan çıkan TEK kalın
## alev akımı kullanıcının önünde hedefe bakan dik bir sarmala sarılır; dış kol dönerek açılır (3 tur, ~20 m çap, tepesi ~19 m),
## kolun ortası sarı, kenarı yırtık koyu kızıl; savaş alanı turuncuya boyanır, rüzgâr kaya kırıklarını kaldırır. Sarmal hedefe
## doğru savrulup üstüne çöker (içinde dönen alev diski), çarptığı noktadan yelpaze gibi açılan uzun alev dilleri bir süre yanar.
## Yerde sarmal yanık + yanan zemin; ağaç / ev tutuşması savaş sisteminin dünya çarpışmasıyla.
const BKR_R := 10.0        # sarmalın son yarıçapı (m)
const BKR_W := 1.45        # dış kolun yarı eni (m)
const BKR_TURNS := 3.0
const BKR_GROW := 1.0      # ağızdan beslenip açılma
const BKR_FLY := 0.6       # hedefe savrulma
const BKR_FALL := 0.3      # hedefin üstüne çökme

static func _bkr_shake(pj: PathJutsu, at: Vector3, s: float) -> void:
	var pl = Game.player
	var f = 1.0
	if pl != null and is_instance_valid(pl):
		f = clampf(1.0 - at.distance_to(pl.global_position) / 70.0, 0.12, 1.0)
	pj.shake(s * f)


## Sarmal kolu: yerel XY düzleminde (yerel -Z hedefe), içten dışa; dış kollar hedefe doğru öne kıvrılır (yatık huni)
static func _bkr_arm_pts(n: int) -> Array:
	var pts = PackedVector3Array()
	var wid = PackedFloat32Array()
	var us = PackedFloat32Array()
	for i in n:
		var u = float(i) / (n - 1)
		var ang = u * TAU * BKR_TURNS
		var r = 0.35 + u * BKR_R
		pts.append(Vector3(cos(ang) * r, sin(ang) * r, -u * u * 3.5))
		wid.append(0.28 + 0.72 * pow(u, 0.7))
		us.append(u)
	return [pts, wid, us]


static func _bkr_rock_mesh() -> Mesh:
	if _cache.has("bkr_rock"):
		return _cache["bkr_rock"]
	var m = PrismMesh.new()
	m.size = Vector3(1.0, 0.7, 0.8)
	m.left_to_right = 0.3
	var mat = StandardMaterial3D.new()
	mat.albedo_color = Color(0.42, 0.32, 0.24)
	mat.roughness = 1.0
	m.material = mat
	_cache["bkr_rock"] = m
	return m


static func katon_bakufu_ranbu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g4.gd").ranbu(pj, c, t)


## Çarpma: parlama + alev mantarı, sarmal yanık, kalkan kaya kırıkları, uzun yelpaze alev dilleri (anime 2:30-2:33), yanan zemin
static func _bkr_impact(pj: PathJutsu, c: Node3D, d: Vector3, P: Vector3, info: Dictionary, hit: Array) -> void:
	var g = pj.gp(P)
	KatonLib.flash_ball(pj, g + Vector3.UP * 2.5, 7.0)
	# çöken sarmalın son dönüşü: yere basık alev diski içe doğru dönerek kabarır (anime 2:28, kamera alevin içinde); kurum / duman yok
	var side0 = d.cross(Vector3.UP).normalized()
	for k in 18:
		var a = k * TAU / 18.0 + randf() * 0.3
		var rr = randf_range(2.0, 7.5)
		var ov = side0 * cos(a) + d * sin(a)
		var tg = (side0 * -sin(a) + d * cos(a))
		KatonLib.fire_puff(pj, g + ov * rr + Vector3.UP * randf_range(0.6, 2.2), 1.0, randf_range(1.8, 2.8), randf_range(0.4, 0.6), tg * rr * 2.2 - ov * rr * 0.6 + Vector3.UP * 2.5, 0.0, 1.2, 0.95)
	KatonLib.scorch(pj, g, BKR_R * 1.15, 22.0, 1.0, 0.0, 0.35)
	KatonLib.scorch(pj, g, 5.5, 22.0, 0.0, 0.0, 0.2)
	KatonLib.embers(pj, g + Vector3.UP * 1.0, 90, 4.0, 0.0, {"vmin": 5.0, "vmax": 14.0, "spread": 120.0, "life": 1.6, "size": 0.14})
	KatonLib.light(pj, g + Vector3.UP * 3.0, FIRE_L, 14.0, 45.0, 1.4)
	_bkr_shake(pj, g, 1.3)
	Sfx.play("boom", g, 1.4)
	Dangle.blast(g, 60.0, 10.0)
	# kalkan kaya kırıkları (patlama rüzgârı)
	for k in 7:
		var a = randf() * TAU
		var rk = KatonLib.gi(_bkr_rock_mesh(), null)
		rk.scale = Vector3.ONE * randf_range(0.2, 0.45)
		var v = Vector3(cos(a), 0, sin(a)) * randf_range(4.0, 11.0) + Vector3.UP * randf_range(7.0, 15.0)
		KatonLib.toss(pj, rk, g + Vector3(cos(a), 0.3, sin(a)) * randf_range(0.5, 3.0), v, randf_range(1.6, 2.6))
	if pj.live(c):
		var got = Combat.hit_sphere(c, g + Vector3.UP * 1.5, 7.0, info, hit)
		for h in got:
			hit.append(h)
	# yelpaze alevi: tek noktadan açılan, uca doğru incelip dışa kıvrılan uzun diller
	var side = d.cross(Vector3.UP).normalized()
	var fan = Node3D.new()
	KatonLib.put(pj, fan, g + Vector3.UP * 0.1)
	var tongues: Array = []
	var nt = 11
	for j in nt:
		var f = (float(j) / (nt - 1)) * 2.0 - 1.0          # -1 .. 1 (yelpaze açısı)
		var phi = f * 1.25 + randf_range(-0.08, 0.08)       # dikeyden sapma (rad)
		var yaw = randf_range(-0.5, 0.5)                    # yelpaze düzleminden çıkma (3B taç)
		var outd = (side * cos(yaw) + d * sin(yaw)).normalized() * signf(f if absf(f) > 0.01 else 1.0)
		var L = randf_range(8.5, 11.0) * (1.0 - 0.3 * absf(f))
		var tp = PackedVector3Array()
		var tw = PackedFloat32Array()
		for i in 16:
			var u = i / 15.0
			var ph = absf(phi) * (0.55 + 0.75 * u)
			tp.append(Vector3.UP * (L * u * cos(ph)) + outd * (L * u * sin(ph)))
			tw.append(sin(PI * clampf(u * 1.5, 0.0, 1.0) * 0.5) * (1.0 - u * 0.92))
		var tm = KatonLib.ribbon_mi(tp, 1.05, 0.0, {"twin": true, "flow": 3.0, "tiles": 3.5, "rag": 0.45, "widths": tw, "heat": 1.2})
		tm.set_instance_shader_parameter("head", 0.0)
		fan.add_child(tm)
		tongues.append(tm)
		var tw2 = tm.create_tween()
		tw2.tween_interval(randf_range(0.0, 0.12))
		tw2.tween_method(KatonLib.pf(tm, "head"), 0.0, 1.0, 0.28).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw2.tween_interval(2.3)
		tw2.tween_method(KatonLib.pf(tm, "heat"), 1.2, 0.0, 0.9).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	# diller rüzgârda dalgalanır
	var fan_kutu := [fan]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(3.5, 1.0 / 20.0, func(i, _k):
		var fan_can = VFX.canli(fan_kutu)
		if not is_instance_valid(fan_can):
			return
		var tt = i / 20.0
		for j in tongues.size():
			var tm2: MeshInstance3D = tongues[j]
			tm2.rotation = Vector3(sin(tt * 5.0 + j * 1.7) * 0.06, sin(tt * 2.3 + j) * 0.12, sin(tt * 4.1 + j * 0.9) * 0.07))
	pj.free_after(3.7, fan)
	# taban: kaynayan alev topakları + yanan zemin (yanma hasarı ve dünya etkisi KatonLib.burn_patch + savaş sistemi)
	for k in 6:
		var a2 = randf() * TAU
		KatonLib.fire_puff(pj, g + Vector3(cos(a2), 0.4, sin(a2)) * 1.2, 0.6, randf_range(1.2, 1.8), randf_range(0.8, 1.2), Vector3.UP * 0.8, 0.0, 1.15, 0.9)
	KatonLib.burn_patch(pj, g, 6.0, 5.0, 0.0, 0.1, 1.8)
	var binf = pj.inf(c, "katon_bakufu_ranbu", 0.12, {"kind": "light", "element": "katon", "burn": 1.5}) if is_instance_valid(c) else info
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(3.0, 0.75, func(_i, _k):
		var c_can: Node3D = VFX.canli(c_kutu)
		if pj.live(c_can):
			Combat.hit_sphere(c_can, g + Vector3.UP * 1.2, 4.5, binf))


# ================================================================== 2) Gōka Mekkyaku
## Büyük Ateş Yok Ediş (ref refs/fx/katon_goka_mekkyaku): derin nefes (göğüste kabaran ısı, sıcak hava titrer, kor zerreleri
## ağza çekilir); ağızdan kesintisiz alev ileri akar ve ufku kaplayan bir alev tsunamisine dönüşür: gövdesi üst üste kabaran
## kalın alev topaklarından (sarı çekirdek, turuncu dış), üstünde üç sıra yalayan dil (ortadaki en yüksek ve en parlak);
## cephe 80 m genişliğe, 26 m boya açılıp 65 m yürür, dibinde iri topaklar yuvarlanır, arkasında alev denizi, yerde kavrulmuş şeritler.
static func katon_goka_mekkyaku(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g4.gd").mekkyaku(pj, c, t)


# ================================================================== 3) Gōen no Jutsu
## Büyük Alev (ref: dikey alev perdesi): ağızdan 1.5 sn, bakılan yönü izleyen alev seli; sel ilerledikçe önünde yükselen
## yan yana dikey alev sütunları uzaktan bir perde gibi görünür (uzaktaki sütunlar daha yüksek); yerde yanık şeritleri.
static func katon_goen_no_jutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g1.gd").goen(pj, c, t)


# ================================================================== 4) Haijingakure no Jutsu
## Küle Saklanma (ref): ağızdan savrulan kül topak topak kabaran gri bir buluta döner; topakların arasındaki yarıklarda
## turuncu kor damarları parlar, yarıklardan kısa alev dilleri yalar, kor zerreleri sürüklenir. Kullanıcı bulutta kaybolur.
static func katon_haijingakure_no_jutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g6.gd").haijingakure(pj, c, t)


# ================================================================== 5) Hōsenka Tsumabeni
## Ateş topu: küçük alev çekirdeği + çevresine açılmış beş taç yaprağı dili (ref: her shuriken bir alev çiçeğinin içinde)
static func _flower_ball(s: float) -> Node3D:
	var root = Node3D.new()
	root.add_child(KatonLib.mass_mi(0.32 * s, 0.0, 1.0, 2.0))
	for k in 5:
		var a = k * TAU / 5.0
		var ax = Vector3(cos(a) * 0.9, sin(a) * 0.9, 0.55)
		var pt = KatonLib.tongue_mi(0.9 * s, 0.55 * s, ax, 0.0, 3, 0.2, 0.95)
		root.add_child(pt)
	return root


static func _petal_pop(pj: PathJutsu, p: Vector3) -> void:
	for k in 6:
		var a = k * TAU / 6.0 + randf() * 0.4
		var ax = Vector3(cos(a), 0.7, sin(a)).normalized()
		KatonLib.tongue(pj, p, 1.1, 0.6, 0.35, ax, ax * 2.5, 0.0, 3, 1.0)
	KatonLib.glow(pj, p, 1.6, FIRE_L, 0.35)
	KatonLib.embers(pj, p, 10, 0.3, 0.0, {"vmin": 2.0, "vmax": 5.0, "life": 0.6})


## Hōsenka Tsumabeni (ref, Itachi): ağızdan yelpaze gibi alev çiçekleri yağar; her çiçeğin ortasında bir shuriken, shuriken
## alevden sıyrılıp ardında alev kuyruğuyla hedefe kıvrılır. Hazırlıkta ağızda dönen küçük taç yaprakları.
static func katon_hosenka_tsumabeni(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g3.gd").tsumabeni(pj, c, t)


# ================================================================== 6) Uchiha Kaenjin
## Uchiha Alev Düzeni (ref: kızıl alev sütunu): parmak uçlarında kızıl alev, avuç yere: alev halka hâlinde dışa koşar, zemin
## çatlar; kullanıcının çevresinde kızıl, yoğun iki katlı alev perdesi yükselir (dış halka uzun diller, iç halka sık perde).
## Bariyer: dışarıdan gelen mermiler duvarda kızıl parlamayla yanar, değen düşman tutuşup dışarı savrulur.
static func uchiha_kaenjin(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g9.gd").kaenjin(pj, c, _t)


# ================================================================== 7) Uchiha Ryū: Higasa no Mai (MsArts)
## Uchiha Tarzı Hale Dansı (ref, Storm): tantō alev alır (bıçak boyunca yalayan diller); tek hızlı savuruşla öne doğru
## açılan güneş halesi yayı salınır: kalın alev yayı + dışında ince parlak korona çizgisi; yayın kenarından alev
## dilleri kopar, ardında kor kalır.
static func uchiha_ryu_higasa_no_mai(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g9.gd").higasa(pj, c, t)


# ================================================================== 8) Gamayu Endan
## Kuchiyose mühür çemberi: mürekkep halkası yerde açılır, söner
static func _seal_circle(pj: PathJutsu, p: Vector3, r: float, life: float) -> void:
	_ring(pj, KatonLib.floor_at(p) + Vector3.UP * 0.06, r, life, 0.0, Vector3.UP)
	Sfx.play("poof", p, 0.8)


## Kurbağa Yağı Alev Mermisi (anime: Jiraiya + Gamabunta): arkada mühür çemberinden dev kurbağa kabarır, ağzından kalın
## amber yağ seli yere akar; kullanıcı alev üfler — tutuşma cephesi yağ boyunca koşar, sel alev tufanına döner, yer yanan
## yağ gölüyle kaplanır.
static func gamayu_endan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g1.gd").gamayu(pj, c, t)


# ================================================================== 9) Bashōsen: Hi no Maki
## Bashōsen (kuşanılan silah modeli) elde açılır; sırttaki gizlenir, chakra emilir (bashosen_fan'ın oynanışı birebir).
## Savuruşta yelpaze tüylerinden kor saçılır.
static func _fan(pj: PathJutsu, c: Node3D) -> Node3D:
	var root = Node3D.new()
	var mi = MeshInstance3D.new()
	mi.mesh = CharacterModel.weapon_mesh("bashosen")
	mi.rotation_degrees = Vector3(-90, 0, 0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mi)
	pj.after(0.2, func():
		if is_instance_valid(root):
			var fp = root.global_position + Vector3.UP * 0.8
			KatonLib.embers(pj, fp, 20, 0.8, 0.0, {"vmin": 2.0, "vmax": 5.0, "life": 0.5, "spread": 90.0})
			KatonLib.glow(pj, fp, 1.4, FIRE_L, 0.3))
	var md = c.get("model")
	var hidden = []
	if md and "weapons" in md:
		for w in md.weapons:
			if String(w.get("id", "")) == "bashosen" and is_instance_valid(w["node"]) and w["node"].visible:
				w["node"].visible = false
				hidden.append(w["node"])
	pj.after(1.9, func():
		for n in hidden:
			if is_instance_valid(n):
				n.visible = true)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(root)
		root.rotation_degrees = Vector3(-90, 0, 0)
	else:
		pj.scene_add(root, pj.hand_pos(c, true))
	root.scale = Vector3.ONE * 0.05
	var tw = root.create_tween()
	tw.tween_property(root, "scale", Vector3.ONE * 1.25, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(1.4)
	tw.tween_property(root, "scale", Vector3.ONE * 0.05, 0.25)
	tw.tween_callback(func():
		if is_instance_valid(ba):
			ba.queue_free()
		elif is_instance_valid(root):
			root.queue_free())
	if c is Player:
		c.chakra = maxf(0.0, c.chakra - c.max_chakra * 0.15)
		Combat.popup_text(c.global_position + Vector3.UP * 2.4, "Bashōsen chakranı emiyor!", Color(0.95, 0.85, 0.5))
	pj.busy(c, 1.1)
	pj.anim(c, "slash_a", 1.0)
	return root


## Bashōsen Ateş Sargısı (ref: yeri kaplayan geniş sarı-turuncu alev ırmağı, içinde damar damar akış): yelpaze savrulur,
## 22 m genişliğinde üç katlı kıvrılan alev sargısı (alt kat kalın, üst katlar geriye yatık) ileri yuvarlanır; sırtında
## kemer gibi yükselen diller, geçtiği yer kavrulur.
static func bashosen_hi_no_maki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g9.gd").bashosen(pj, c, t)


# ================================================================== 10) Gudōdama
## Arayış Topu (ref: zifiri siyah, mat, sıvı gibi biçim değiştiren küreler; değdiği şey pul pul silinir): sırtta dokuz küre
## sıvı gibi damlayarak belirir; her biri sırayla fırlar, üçte biri yolda şakujō mızrağına uzar. Ardında koyu damlacık izi;
## çarptığı yerde madde içe çöküp gri-beyaz pullara dağılır (ateş değil, şimşek değil).
static func gudodama(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 30.0)
	var balls = []
	for k in 9:
		var bb = _tsb_ball(0.01)
		bb.set_instance_shader_parameter("wob", 0.25)
		c.add_child(bb)
		var a = PI + (k - 4) * 0.3
		bb.position = Vector3(sin(a) * 1.0, 1.5 + cos(k * 0.7) * 0.25, cos(a) * 0.8 - 0.4)
		var gtw = bb.create_tween()
		gtw.tween_interval(k * 0.025)
		gtw.tween_property(bb, "scale", Vector3.ONE * 0.225, 0.22).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)
		gtw.tween_method(KatonLib.pf(bb, "wob"), 0.25, 0.04, 0.2)
		balls.append(bb)
	for k in 9:
		pj.after(0.4 + k * 0.09, func():
			if not pj.live(c):
				return
			var bb = balls[k]
			if not is_instance_valid(bb):
				return
			var from = bb.global_position
			bb.queue_free()
			var proj: Node3D
			if k % 3 == 1:
				proj = _tsb_staff()
				proj.scale = Vector3(1.0, 1.0, 0.2)
			else:
				proj = Node3D.new()
				proj.add_child(_tsb_ball(0.5))
			var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 36.0, proj, pj.inf(c, "gudodama", 0.55, {"knock": 6.0, "kind": "heavy"}), null, false, 1.2, func(p, _h):
				_tsb_erase(pj, p, 1.3))
			if k % 3 == 1:
				proj.create_tween().tween_property(proj, "scale", Vector3.ONE, 0.12).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)   # top yolda mızrağa uzar
			var cnt = {"n": 0}
			pr.on_tick = func(prj, _dt):
				cnt["n"] += 1
				if cnt["n"] % 3 != 0 or not is_instance_valid(prj):
					return
				var drop = _tsb_ball(0.12)
				KatonLib.put(pj, drop, prj.global_position + Vector3(randf_range(-0.1, 0.1), randf_range(-0.1, 0.1), randf_range(-0.1, 0.1)))
				var dtw = drop.create_tween()
				dtw.tween_property(drop, "scale", Vector3.ONE * 0.01, 0.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
				dtw.tween_callback(drop.queue_free))
	Sfx.play("chakra", c.global_position, 0.5)


# ================================================================== 11) Gudōkasa
## Arayış Şemsiyesi mesh'i: tepe +Y, düzensiz dalgalı kenarlı basık kubbe (çift yüz)
static func _umbrella_mesh() -> ArrayMesh:
	if _cache.has("umb"):
		return _cache["umb"]
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var NA = 40
	var NR = 6
	var ring = func(ri: int, ai: int) -> Vector3:
		var u = float(ri) / NR
		var a = TAU * ai / NA
		var rr = 2.4 * u * (1.0 + (0.08 * sin(a * 7.0) + 0.05 * sin(a * 3.0 + 1.3) + 0.04 * sin(a * 11.0)) * u * u)
		var y = 0.45 * (1.0 - u * u) - 0.12 * u * u * absf(sin(a * 5.0))
		return Vector3(cos(a) * rr, y, sin(a) * rr)
	for ri in NR:
		for ai in NA:
			var p00: Vector3 = ring.call(ri, ai)
			var p01: Vector3 = ring.call(ri, ai + 1)
			var p10: Vector3 = ring.call(ri + 1, ai)
			var p11: Vector3 = ring.call(ri + 1, ai + 1)
			for tri in [[p00, p10, p11], [p00, p11, p01]]:
				var nrm = (tri[1] - tri[0]).cross(tri[2] - tri[0]).normalized()
				if nrm.y < 0.0:
					nrm = -nrm
				for v in tri:
					st.set_normal(nrm)
					st.add_vertex(v)
	var m = st.commit()
	_cache["umb"] = m
	return m


## Arayış Şemsiyesi (ref: avuçtan uzanan sapın ucunda dalgalı kenarlı siyah kalkan): küre önde sıvı gibi yayılıp şemsiyeye
## açılır; gelen mermi yüzeyine değince içe çöker, pul pul silinir ve yüzey dalgalanır. Kapanırken şemsiye küreye
## büzülür, önüne koyu silme dalgası ve pullar savrulur.
static func gudokasa(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 0.6)
	var um = Node3D.new()
	c.add_child(um)
	um.position = Vector3(0, 1.4, 1.4)
	um.rotation.x = PI * 0.5
	um.scale = Vector3.ONE * 0.05
	var disc = _tsb_mi(_umbrella_mesh(), 0.25)
	um.add_child(disc)
	var shaft = _tsb_mi(_sphere_mesh(), 0.01)
	shaft.scale = Vector3(0.05, 0.8, 0.05)
	shaft.position = Vector3(0, -0.6, 0)
	um.add_child(shaft)
	var tw = um.create_tween()
	tw.tween_property(um, "scale", Vector3.ONE, 0.2).set_trans(Tween.TRANS_BACK)
	tw.parallel().tween_method(KatonLib.pf(disc, "wob"), 0.25, 0.05, 0.35)
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var um_kutu := [um]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(5.0, 0.06, func(_i, _k):
		var um_can = VFX.canli(um_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if not (pj.live(c_can) and is_instance_valid(um_can)):
			return
		for p in pj.get_tree().get_nodes_in_group("projectiles"):
			if p.get("shooter") != c_can and p.global_position.distance_to(um_can.global_position) < 2.8:
				_tsb_erase(pj, p.global_position, 0.7)
				var rw = disc.create_tween()
				rw.tween_method(KatonLib.pf(disc, "wob"), 0.3, 0.05, 0.3)
				p.queue_free(), func():
		var um_can = VFX.canli(um_kutu)
		var c_can: Node3D = VFX.canli(c_kutu)
		if is_instance_valid(um_can):
			var at = um_can.global_position
			var fd = c_can.face_dir()
			var blob = _tsb_ball(1.2)
			KatonLib.put(pj, blob, at)
			var bt = blob.create_tween()
			bt.tween_property(blob, "scale", Vector3.ONE * 0.05, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
			bt.tween_callback(blob.queue_free)
			for q in 3:
				_ring(pj, at + fd * (1.0 + q * 1.8), 1.6 + q * 1.2, 0.35 + q * 0.08, 1.0, fd)
			_erase_flakes(pj, at + fd * 1.0, 22, 6.0, fd * 1.2)
			if pj.live(c_can):
				Combat.hit_zone(c_can, c_can.global_position, c_can.face_dir(), 7.0, 80.0, 3.0, pj.inf(c_can, "gudokasa", 1.0, {"knock": 14.0, "kind": "heavy"}))
			um_can.queue_free())
	if c is Player:
		Buffs.add("gudokasa", 5.0, {"armor": 0.7, "_name": "Arayış Şemsiyesi", "_desc": "önden gelen her şey engellenir"})


# ================================================================== 12) Senpō: Gokashin Ensen
## Bilge Sanatı Beş Ateş Tanrısı Yelpazesi (ref: kullanıcının arkasında göğe yükselen sarı-turuncu alev duvarı): ayak
## çevresinden doğa enerjisi alev zerreleri olarak ağza tırmanır; ağızdan beş kalın alev kolu yelpaze gibi açılır, her
## kolun ucunda gökyüzüne uzanan bir alev tanrısı sütunu yükselir; yerde beş kavruk iz.
static func senpo_gokashin_ensen(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g9.gd").gokashin(pj, c, t)


# ================================================================== 13) Enton: Honoikazuchi (MsArts)
## Enton: Honoikazuchi (ref: gövdeden her yöne saplanan kırık kenarlı kara dikenler): Amaterasu kara alevi bedeni sarar
## (ağır kara diller), sonra on iki kara alev dikenine dönüşüp çevreyi deler; diken uçlarından kara diller yalar.
static func enton_honoikazuchi(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	pj.busy(c, 1.1)
	MsArts._anim(c, "cast", 1.1)
	Amaterasu.focus_flash(c)
	var wrap = Node3D.new()
	c.add_child(wrap)
	wrap.position = Vector3(0, 0.1, 0)
	for k in 7:
		var a = k * TAU / 7.0
		var tg = _black_tongue_mi(randf_range(1.3, 2.3), randf_range(0.9, 1.3), Vector3(cos(a) * 0.2, 1.0, sin(a) * 0.2), 1.0)
		tg.position = Vector3(cos(a) * 0.45, 0.0, sin(a) * 0.45)
		wrap.add_child(tg)
	wrap.scale = Vector3(1.0, 0.1, 1.0)
	wrap.create_tween().tween_property(wrap, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	MsArts._later(1.0, func():
		if is_instance_valid(wrap):
			wrap.queue_free())
	Sfx.play("fire", c.global_position, 0.6)
	MsArts._later(0.38, func():
		if not MsArts._alive(c):
			return
		MsArts._anim(c, "cast_out", 1.5)
		var ctr = c.global_position + Vector3.UP * 0.9
		var R = 5.2
		# Amaterasu dikenleri: düz koni değil — gövdeden dışa fırlayan uzun, dalgalı kara alev dilleri (kanca uçlu)
		for k in 12:
			var a = k * TAU / 12.0 + randf_range(-0.12, 0.12)
			var dir = (Vector3(sin(a), 0, cos(a)) + Vector3.UP * randf_range(0.05, 0.45)).normalized()
			var len = R * randf_range(0.8, 1.1)
			var sp = _black_tongue_mi(1.0, 1.0, dir, 1.15)
			MsArts._scene().add_child(sp)
			var y = dir
			var x = y.cross(Vector3.UP).normalized()
			var z = x.cross(y)
			var sp_kutu := [sp]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
			var place = func(l: float, w: float):
				var sp_can = VFX.canli(sp_kutu)
				if is_instance_valid(sp_can):
					sp_can.global_transform = Transform3D(Basis(x * w, y * l, z * w), ctr + dir * 0.3)
			place.call(0.05, 1.1)
			var tw = sp.create_tween()
			tw.tween_method(func(v: float): place.call(v * len, 1.1), 0.05, 1.0, 0.09).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
			tw.tween_callback(func():
				if k % 2 == 0:
					_black_tongue(pj, ctr + dir * (0.3 + len * 0.85), 1.0, 0.7, 0.5, dir + Vector3.UP * 0.4, dir * 0.8))
			tw.tween_interval(0.45)
			tw.tween_method(KatonLib.pf(sp, "heat"), 1.15, 0.0, 0.25)
			tw.tween_callback(sp.queue_free)
		var small = MsArts._inf(c, "enton_honoikazuchi", 0.08, {"knock": 0.0, "launch": 0.0, "kind": "light", "hitstop": 0.0, "element": "katon"})
		for f in Combat.hit_sphere(c, ctr, R, MsArts._inf(c, "enton_honoikazuchi", 1.0, {"knock": 10.0, "launch": 2.0, "kind": "heavy", "element": "katon", "bleed": 3.0, "hitstop": 0.09, "pierce_guard": true})):
			if MsArts._alive(f):
				Amaterasu.ignite(c, f, f.global_position, 6.0, small)
		MsArts._shake(0.7)
		Sfx.play("hit_blade", ctr, 0.7))


# ================================================================== 14) Amaterasu: Zanka (MsArts)
## Amaterasu Kalıntı Ateşi (ref: Susanoo'nun elinde kara alev küresi; etrafa saçılan kara alev tuzakları): gerçek Susanoo
## eli yukarı kalkar, avucunda kara alev küresi kabarır; küreden kopan küçük kara alev küreleri yay çizip yere iner,
## yerinde salınarak bekler, yaklaşana kara alev patlamasıyla Amaterasu bulaştırır.
static func amaterasu_zanka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var sn = Susanoo.of(c, "amaterasu_zanka")
	if sn == null:
		return
	var H = sn.h()
	var S = H / 1.8
	var tg = Jutsu._tg(c, t, 30.0 + H)
	var aim = MsArts._aim_fn(c, tg, 12.0 + H * 0.4)
	var d = MsArts._turn(c, aim.call())
	pj.busy(c, 1.2)
	MsArts._anim(c, "cast", 1.0)
	sn.hide_weapons(1.6)
	var ad = (d + Vector3.UP * 0.25).normalized()
	sn.pose({"arms": Susanoo.arm(true, ad, ad, Vector3.UP), "spine": 6.0}, 1.4, true)
	Amaterasu.focus_flash(c)
	var big = _black_orb(S * 0.3)
	MsArts._scene().add_child(big)
	big.scale = Vector3.ONE * 0.1
	big.create_tween().tween_property(big, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK)
	sn.follow_fx(big, 1.3, func(): return sn.hand(true) + Vector3.UP * S * 0.35)
	MsArts._later(1.3, func():
		if is_instance_valid(big):
			_black_burst(pj, big.global_position, S * 0.4)
			big.queue_free())
	Sfx.play("fire", c.global_position, 0.5)
	var boom = MsArts._inf(c, "amaterasu_zanka", 0.3, {"knock": 6.0, "launch": 2.0, "kind": "heavy", "element": "katon", "hitstop": 0.05})
	var small = MsArts._inf(c, "amaterasu_zanka", 0.06, {"knock": 0.0, "launch": 0.0, "kind": "light", "hitstop": 0.0, "element": "katon"})
	for k in 5:
		MsArts._later(0.45 + k * 0.14, func():
			if not (MsArts._alive(c) and is_instance_valid(big)):
				return
			var ctr: Vector3 = aim.call()
			var a = k * TAU / 4.0 + 0.4
			var spot = Jutsu._ground(ctr + (Vector3(sin(a), 0, cos(a)) * 3.2 if k > 0 else Vector3.ZERO)) + Vector3.UP * 0.9
			var from = big.global_position
			var orb = _black_orb(0.5)
			MsArts._scene().add_child(orb)
			orb.global_position = from
			var stt = {"live": true, "t": 0.0}
			var pop = func():
				if not stt["live"] or not is_instance_valid(orb):
					return
				stt["live"] = false
				var p = orb.global_position
				orb.queue_free()
				_black_burst(pj, p, 1.2)
				Sfx.play("fire", p, 1.2, 0.7)
				if MsArts._alive(c):
					for f in Combat.hit_sphere(c, p, 3.0, boom):
						if MsArts._alive(f):
							Amaterasu.ignite(c, f, f.global_position, 6.0, small)
			var tw = orb.create_tween()
			var orb_kutu := [orb]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
			tw.tween_method(func(x: float):
				var orb_can = VFX.canli(orb_kutu)
				if is_instance_valid(orb_can):
					orb_can.global_position = from.lerp(spot, x) + Vector3.UP * sin(x * PI) * 3.0, 0.0, 1.0, 0.45)
			# tuzak: 8 sn bekler, yaklaşana patlar
			var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
			var orb_kutu2 := [orb]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
			tw.tween_method(func(x: float):
				var orb_can = VFX.canli(orb_kutu2)
				var c_g: Node3D = VFX.canli(c_k)
				if not stt["live"] or not is_instance_valid(orb_can):
					return
				orb_can.global_position = spot + Vector3.UP * sin(x * 40.0) * 0.12
				if x * 8.0 - stt["t"] >= 0.15 and is_instance_valid(c_g):
					stt["t"] = x * 8.0
					if not MsArts._foes(c_g, spot, 1.7).is_empty():
						pop.call(), 0.0, 1.0, 8.0)
			tw.tween_callback(func():
				if stt["live"] and is_instance_valid(orb):
					stt["live"] = false
					orb.queue_free()))


# ================================================================== 15) Susanoo: Kaien (MsArts)
## Susanoo: Kaien (Storm 4): GERÇEK Susanoo'nun matkap mızrağı (Susanoo malzemesi) — üzerine iki sarmal alev şeridi
## sarılır, gövdesinden geriye alev dilleri akar; mızrak dönerek saplanır, her dönüşte ucunda dışa açılan alev halkası.
static func susanoo_kaien(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var sn = Susanoo.of(c, "susanoo_kaien")
	if sn == null:
		return
	var H = sn.h()
	var S = H / 1.8
	var tg = Jutsu._tg(c, t, 16.0 + H * 1.5)
	var aim = MsArts._aim_fn(c, tg, 6.0 + H * 0.8)
	var d = MsArts._turn(c, aim.call())
	var side = d.cross(Vector3.UP).normalized()
	pj.busy(c, 1.7)
	MsArts._anim(c, "cast", 0.9)
	sn.hide_weapons(2.0)
	sn.pose({"arms": Susanoo.arm(true, -d * 0.5 + Vector3.UP * 0.3 + side * 0.5, d * 0.4 + Vector3.UP * 0.2), "spine": -14.0}, 0.5, true)   # geri çekiş
	# matkap: Susanoo'nun kendi mızrağı ve malzemesi
	var mb = MB.new()
	Susanoo._drill(mb, Vector3.ZERO, Vector3(0, 0, -1), 2.6, 0.34, Color.WHITE)
	var dr = sn.chakra_mesh(mb, 1.5)
	MsArts._scene().add_child(dr)
	dr.scale = Vector3.ONE * S * 0.55
	# alev sargısı: iki sarmal şerit (matkapla birlikte döner) + geriye akan diller
	for s in 2:
		var pts = PackedVector3Array()
		var wid = PackedFloat32Array()
		for i in 22:
			var u = i / 21.0
			var a = s * PI + u * TAU * 2.2
			var rr = lerpf(0.5, 0.08, u)
			pts.append(Vector3(cos(a) * rr, sin(a) * rr, -u * 2.6))
			wid.append(1.0 - u * 0.7)
		var rb = KatonLib.ribbon_mi(pts, 0.16, 0.0, {"flow": 5.0, "tiles": 5.0, "rag": 0.45, "widths": wid, "heat": 1.0})
		dr.add_child(rb)
	for i in 5:
		var a = i * TAU / 5.0
		var tgm = KatonLib.tongue_mi(1.1, 0.5, Vector3(cos(a) * 0.4, sin(a) * 0.4, 1.0), 0.0, 4, 0.0, 0.95)
		tgm.position = Vector3(cos(a) * 0.3, sin(a) * 0.3, -0.4 - i * 0.35)
		dr.add_child(tgm)
	var L = 2.6 * S * 0.55   # matkabın boyu
	var st = {"spin": 0.0, "reach": 0.0}
	sn.follow_fx(dr, 1.75, func(): return sn.hand(true) + d * st["reach"] * S, func(): return aim.call() - dr.global_position)
	var spin_tw = MsArts._tw()
	var dr_kutu := [dr]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	spin_tw.tween_method(func(x: float):
		var dr_can = VFX.canli(dr_kutu)
		if is_instance_valid(dr_can):
			dr_can.rotate_object_local(Vector3(0, 0, 1), 0.55), 0.0, 1.0, 1.7)
	Sfx.play("fire", c.global_position, 0.8)
	MsArts._later(0.5, func():
		if sn == null or c == null or not MsArts._alive(c):
			return
		sn.pose({"arms": Susanoo.arm(true, d * 0.95 + Vector3.UP * 0.05, d), "spine": 16.0}, 1.1, true)   # saplama
		var rt = MsArts._tw()
		rt.tween_method(func(x: float): st["reach"] = x, 0.0, 0.5, 0.18).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
		MsArts._shake(0.5))
	var inf = MsArts._inf(c, "susanoo_kaien", 0.14, {"knock": 0.6, "kind": "heavy", "element": "katon", "burn": 3.0, "hitstop": 0.02})
	for k in 7:
		MsArts._later(0.62 + k * 0.12, func():
			if dr == null or c == null or not MsArts._alive(c):
				return
			var ax: Vector3 = (aim.call() - dr.global_position).normalized()
			var tip: Vector3 = dr.global_position + ax * L
			var got: Array = []   # gövde boyunca: matkabın değdiği herkes (aynı vuruşta bir kez)
			for u in [0.35, 0.65, 0.95]:
				for f in Combat.hit_sphere(c, dr.global_position + ax * L * u, 1.2 + S * 0.3, inf.merged({"dir": d, "knock": 12.0 if k == 6 else 0.6}, true), got):
					got.append(f)
			KatonLib.embers(pj, tip, 12, 0.4, 0.0, {"dir": -ax, "spread": 70.0, "vmin": 4.0, "vmax": 9.0, "life": 0.5})
			if k % 2 == 0:
				var bs = KatonLib.axis_basis(ax)
				for q in 8:
					var a = q * TAU / 8.0 + k
					var ov = (bs.x * cos(a) + bs.z * sin(a)).normalized()
					KatonLib.tongue(pj, tip, (1.2 + S * 0.4), 0.7 + S * 0.2, 0.3, ov - ax * 0.3, ov * (3.0 + S), 0.0, 3, 1.0)
				KatonLib.glow(pj, tip, 2.0 + S, FIRE_L, 0.25)
				Sfx.play("fire", tip, 1.4, 0.5))
	MsArts._later(1.75, func():
		if dr != null:
			dr.queue_free())
