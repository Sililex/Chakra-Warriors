class_name KatonFXA
extends RefCounted
## Katon grubu A: on beş ateş tekniğinin görselleri — malzeme ve yapı taşları KatonLib'den (kendi alev shader'ları),
## her tekniğin şekli / hareketi / sahnelenmesi burada ve birbirinden ayrı. Ortak efekt yardımcısı yok.
## Oynanış (hasar çağrıları, durumlar, süreler, menzil, hedefleme, mermi davranışı) ana ağaçtaki işleyicilerden satır satır taşındı.

const FIRE_L := Color(1.0, 0.6, 0.2)
const BLUE_L := Color(0.4, 0.6, 1.0)
const CRIM_L := Color(1.0, 0.25, 0.15)

static var _cache := {}


# ================================================================== ortak oynanış izleri (eski patlama / çatlak çağrılarının oyun etkisi)
## Eski ateş patlamasının oyun tarafı: yakın saç/kumaş savrulur, zemine yakınsa yanan zemin bölgesi, sarsıntı, patlama sesi
static func _blast_marks(pos: Vector3, s: float) -> void:
	Dangle.blast(pos, 40.0 * s, 6.0 * s)
	var g = KatonLib.floor_at(pos)
	if pos.y - g.y < 3.0 * s:
		GroundFX.add(g + Vector3.UP * 0.12, "burning", 1.2 * s + 0.8, 4.0)
	if Game.world:
		Game.world.env.add_shake(0.7 * s)
	Sfx.play("boom", pos)


## Eski zemin çatlağının oyun tarafı: büyük yarık zemin üstünden geçeni yavaşlatır
static func _crack_zone(pos: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


## Element mermisi çarpmasının oyun tarafı (ateş): patlama izi + zemine yakınsa yarık + sarsıntı
static func _bolt_marks(pj: PathJutsu, at: Vector3, s: float, ep: float) -> void:
	_blast_marks(at, 1.1 * s * ep)
	var g = KatonLib.floor_at(at)
	if at.y - g.y < 2.5:
		_crack_zone(g, 3.0 * s * ep, 6.0)
	pj.shake(0.25 + 0.25 * s)


## Element mermisi (eski ortak atışın oynanışı birebir): delay sonra ağızdan nişana, info/yarıçap/ömür aynı.
## body: mermi görselini kuran Callable, tick: uçuş görseli (p, dt), boom: çarpma görseli (pos, ep)
static func _bolt(pj: PathJutsu, c: Node3D, id: String, tt: Node3D, from: Vector3, size: float, speed: float, mul: float, extra: Dictionary, impact_s: float, delay: float, body: Callable, tick: Callable, boom: Callable) -> void:
	pj.after(delay, func():
		if not pj.live(c):
			return
		var info = {"knock": 8.0 * impact_s, "kind": "heavy", "element": "katon", "hitstop": 0.05}
		info.merge(extra, true)
		var pr = pj.shot(c, from, pj.aim_at(c, tt, from), speed, body.call(), pj.inf(c, id, mul, info), null, false, 1.6)
		pr.radius = 0.35 + size * 0.4
		var ep = pr.epic
		pr.on_hit = func(p: Vector3, _h: Node3D) -> void:
			boom.call(p, ep)
			_bolt_marks(pj, p, impact_s, ep)
		if tick.is_valid():
			pr.on_tick = tick)


## Yakın dövüş isabetinde (eski isabet kıvılcımı yerine) kısa ateş parlaması: hale + dışa yalayan diller + kor
static func _hit_flare(pj: PathJutsu, at: Vector3, s: float, pal := 0.0) -> void:
	KatonLib.glow(pj, at, 2.2 * s, KatonLib.pal_col(pal, 1), 0.3)
	for k in 5:
		var dv = Vector3(randf_range(-1, 1), randf_range(-0.2, 1.0), randf_range(-1, 1)).normalized()
		KatonLib.tongue(pj, at, randf_range(0.6, 1.1) * s, 0.45 * s, 0.3, dv, dv * 2.0, pal, 3)
	KatonLib.embers(pj, at, 10, 0.3, pal, {"vmin": 2.0, "vmax": 6.0, "spread": 160.0, "life": 0.7})


static func _dark_mat(col: Color) -> StandardMaterial3D:
	var key = "dark_%s" % col.to_html()
	if _cache.has(key):
		return _cache[key]
	var m = StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = col
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_cache[key] = m
	return m


static func _flat(b: MB) -> MeshInstance3D:
	var mi = MeshInstance3D.new()
	mi.mesh = b.build(KatonLib.flat_mat())
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


# ================================================================== 1) Hōsenka: gizli şurikenli küçük ateş topları
## Kanon: ağızdan art arda küçük, uzamış alev topları; her birinin içinde gizli bir şuriken — alev sönünce şuriken yoluna devam eder.
static func katon_housenka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g3.gd").housenka(pj, c, t)


## Uzamış küçük alev topu (-Z ileri): önde yoğun çekirdek, arkaya uzanan kuyruk kütlesi ve diller; içinde dönen şuriken
static func _housenka_body() -> Node3D:
	# Gōkakyū dili: küçük sarmal gövdeli ateş topu + akan taç (dışa açılan düz kart yok); içinde gizli şuriken
	var root = KatonLib.fireball_node(0.42, KatonLib.PAL_FIRE, 0.7)
	var star = Node3D.new()
	star.name = "star"
	star.position = Vector3(0, 0, -0.1)
	var b = MB.new()
	var steel = Color(0.32, 0.33, 0.38)
	for k in 4:
		var a = k * 90.0
		var off = Vector3(0, 0.15, 0).rotated(Vector3.BACK, deg_to_rad(a))
		b.add("cone", off, Vector3(0.1, 0.28, 0.02), steel, Vector3(0, 0, a), 4)
	b.add("cyl", Vector3.ZERO, Vector3(0.08, 0.025, 0.08), steel.darkened(0.4), Vector3(90, 0, 0), 8)
	star.add_child(_flat(b))
	root.add_child(star)
	return root


## Küçük patlama: alev kütlesi açılır, diller saçılır; içindeki şuriken alevden çıkıp yoluna devam eder ve yere düşer
static func _housenka_pop(pj: PathJutsu, pos: Vector3, vel: Vector3, ep: float) -> void:
	var s = 0.45 * ep
	var fwd = vel.normalized() if vel.length() > 0.1 else Vector3.FORWARD
	KatonLib.fireball_impact(pj, pos, 0.5 + s * 0.6, KatonLib.PAL_FIRE)
	var g = KatonLib.floor_at(pos)
	if pos.y - g.y < 1.5:
		KatonLib.scorch(pj, g, 0.9 + s, 3.0)
	# şuriken alevden kurtulur: dönerek ileri savrulur ve yere düşer
	var b = MB.new()
	var steel = Color(0.4, 0.41, 0.46)
	for k in 4:
		var a = k * 90.0
		b.add("cone", Vector3(0, 0.15, 0).rotated(Vector3.BACK, deg_to_rad(a)), Vector3(0.1, 0.28, 0.02), steel, Vector3(0, 0, a), 4)
	KatonLib.toss(pj, _flat(b), pos + fwd * 0.3, fwd * 6.0 + Vector3.UP * 2.5, 0.9, 16.0)
	_blast_marks(pos, s)


# ================================================================== 2) Endan: kabaran akan alev topları
## Ağızdan art arda üç yuvarlanan, arkasında kabaran alev bulutu bırakan alev topu; çarpınca yassı alev sıçraması ve kavruk iz.
static func katon_endan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g1.gd").endan(pj, c, t)


## Yassı alev sıçraması: çarptığı yüzeye yayılan geniş diller + açılan kütle + kor + ısı dalgası + kavruk iz
static func _endan_splash(pj: PathJutsu, p: Vector3, s: float) -> void:
	KatonLib.fireball_impact(pj, p, 0.9 * s, KatonLib.PAL_FIRE)
	var g = KatonLib.floor_at(p)
	if p.y - g.y < 2.5:
		KatonLib.scorch(pj, g, 2.0 * s, 5.0)


# ================================================================== 3) Enshōdan: kavisli atılan kor topakları
## Göğe doğru kavisle atılan dört akkor kor topağı; arkalarında kıvrılan alev şeridi; düşünce küçük patlama + etrafa saçılan yanan damlalar.
static func katon_enshodan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g8.gd").enshodan(pj, c, t)


## Kor topağı patlaması: küçük kabaran kütle + etrafa sekip düşen yanan damlalar (düştükleri yerde kısa diller); iz şeridi söner
static func _enshodan_pop(pj: PathJutsu, p: Vector3, rib: MeshInstance3D) -> void:
	if is_instance_valid(rib):
		var tw = rib.create_tween()
		tw.tween_method(KatonLib.pf(rib, "heat"), 1.1, 0.0, 0.35)
		tw.tween_callback(rib.queue_free)
	KatonLib.fireball_impact(pj, p, 0.45, KatonLib.PAL_FIRE)
	KatonLib.light(pj, p, FIRE_L, 3.5, 6.0, 0.3)
	for k in 6:
		var a = k * TAU / 6.0 + randf() * 0.5
		var v = Vector3(cos(a) * randf_range(2.0, 4.0), randf_range(3.0, 5.0), sin(a) * randf_range(2.0, 4.0))
		var drop = KatonLib.mass_mi(0.1, KatonLib.PAL_FIRE, 1.4, 2.0)
		KatonLib.toss(pj, drop, p, v, 0.6, 16.0)
		var land = KatonLib.floor_at(p + Vector3(v.x, 0, v.z) * 0.55)
		pj.after(0.55, func():
			KatonLib.tongue(pj, land, randf_range(0.4, 0.7), 0.35, 0.9, Vector3.UP, Vector3.ZERO, KatonLib.PAL_FIRE, 3))
	var g = KatonLib.floor_at(p)
	if p.y - g.y < 1.5:
		KatonLib.scorch(pj, g, 1.1, 3.0)


# ================================================================== 4) Kumo-ryū Kaengiri: alevli kılıç halkası
## Kılıca akan ateş çakrası (bıçak boyunca diller), dönerek çizilen 360° alev kesiği; kesik yere düşüp dışa yayılan alev halkasına dönüşür.
static func kumo_ryu_kaengiri(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g10.gd").kaengiri(pj, c, t)


# ================================================================== 5) Gōryūka: göğe süzülüp dalan ejder başları
## Ağza sarmal akan ateş, ağızdan art arda üç alev ejderi (boynuzlu açık çeneli baş + yeleli gövde) göğe kıvrılıp hedef bölgeye dalar.
static func katon_goryuka_no_jutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g2.gd").goryuka(pj, c, t)


## Ejder dalışı: başın gömüldüğü yerde yukarı fışkıran alev tacı, yayılan kütle, kavrulmuş geniş zemin
static func _goryuka_impact(pj: PathJutsu, p: Vector3) -> void:
	var g = KatonLib.floor_at(p)
	KatonLib.mass(pj, p, 1.0, 3.6, 0.8, Vector3.UP * 2.0, KatonLib.PAL_FIRE, 1.35, 1.4)
	for k in 14:
		var a = k * TAU / 14.0 + randf() * 0.2
		var dv = Vector3(cos(a), 0, sin(a))
		KatonLib.tongue(pj, KatonLib.floor_at(p + dv * randf_range(0.8, 2.2)), randf_range(2.4, 4.0), 1.2, 0.8, (Vector3.UP * 1.4 + dv).normalized(), dv * 3.0 + Vector3.UP * 2.0, KatonLib.PAL_FIRE, 6)
	KatonLib.embers(pj, p, 50, 1.5, KatonLib.PAL_FIRE, {"vmin": 4.0, "vmax": 11.0, "spread": 80.0, "life": 1.6})
	KatonLib.shimmer(pj, g + Vector3.UP * 3.0, 6.0, 6.0, 2.0)
	KatonLib.light(pj, p + Vector3.UP, FIRE_L, 10.0, 18.0, 0.9)
	if p.y - g.y < 3.0:
		KatonLib.burn_patch(pj, g, 3.6, 2.4, KatonLib.PAL_FIRE, 0.12, 1.3)


# ================================================================== 6) Nezumi Kedama: mavi alevli tüy fareler
const FUR_SHADER := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;

instance uniform float seed = 0.0;
varying vec3 lp;

float fh(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }

void vertex() {
	lp = VERTEX;
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float fv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float tw = floor(TIME * 9.0);
	float sp = fh(floor(lp.xy * 38.0 + lp.zz * 31.0) + vec2(seed + tw * 0.37, seed));
	float fz = fh(floor(UV * 80.0) + vec2(seed, tw * 0.11));
	{ hd_k *= ((fv < 0.4) ? hd_ken((fv * 2.3) - (fz)) : 1.0); }
	vec3 col = vec3(0.03, 0.04, 0.1);
	if (sp > 0.94) {
		col = vec3(0.62, 0.78, 1.0);
	} else if (sp > 0.82) {
		col = vec3(0.13, 0.17, 0.38);
	}
	ALBEDO = pow(col, vec3(2.2));
	if (hd_k < 0.5) { discard; }
}
"""


## Kanon: ağızdan fırlayan, mavi alev içinde koşan kara tüylü fareler (anime: kıvılcımlı kara tüy, ince kuyruk, mavi alev kılıfı)
static func nezumi_kedama(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g10.gd").nezumi(pj, c, t)


# ================================================================== 7) Tenrō: göğse basılan ateş mührü
## Kanon (anime): avuçtaki kızıl alev mühür hedefin göğsüne çakılır, gövdeye çapraz yanık mühür bantları sarılır; ayağının dibinde
## alev parmaklıkları yükselir. Hedef bağlanır ve mühür yanarken hasar alır.
static func katon_tenro(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.8)
	if tt == null:
		return
	var at = pj.gp(tt.global_position)
	var hp = pj.hand_pos(c, true)
	var hh = float(tt.get("height")) if tt.get("height") != null else 1.8
	var chest = tt.global_position + Vector3.UP * hh * 0.68
	# avuç: kızıl alev çiçeği, mühür ışığı hedefe uçar
	for k in 6:
		var dv = Vector3(randf_range(-1, 1), randf_range(-0.3, 1.0), randf_range(-1, 1)).normalized()
		KatonLib.tongue(pj, hp, 0.6, 0.3, 0.3, dv, dv, KatonLib.PAL_CRIMSON, 3)
	KatonLib.glow(pj, hp, 1.2, CRIM_L, 0.4)
	var path = PackedVector3Array()
	for i in 13:
		var u = float(i) / 12.0
		path.append(hp.lerp(chest, u) + Vector3.UP * sin(u * PI) * 0.8)
	KatonLib.ribbon(pj, path, 0.12, 0.35, KatonLib.PAL_CRIMSON, {"flow": 7.0, "tiles": 5.0, "rag": 0.3})
	# göğüste açılan kızıl alev çiçeği (anime: avuç değdiği an göğüste kızıl diller patlar)
	pj.after(0.18, func():
		if not pj.live(tt):
			return
		var cp = tt.global_position + Vector3.UP * hh * 0.68
		var face = (c.global_position - tt.global_position) if pj.live(c) else Vector3.FORWARD
		face.y = 0.0
		face = face.normalized() if face.length() > 0.01 else Vector3.FORWARD
		var sd = KatonLib.side_of(face)
		for k in 10:
			var a = k * TAU / 10.0
			var dv = (sd * cos(a) + Vector3.UP * sin(a) + face * 0.5).normalized()
			KatonLib.tongue(pj, cp + face * 0.25, randf_range(0.7, 1.1), 0.45, 0.45, dv, dv * 1.2, KatonLib.PAL_CRIMSON, 4)
		KatonLib.glow(pj, cp + face * 0.3, 2.0, CRIM_L, 0.5)
		# yanık mühür bantları: göğüste çapraz X + bel ve göğüs çevresinde kuşak (hedefe iliştirilir, hedefle büyür)
		var seal = Node3D.new()
		var rr = (float(tt.get("radius")) if tt.get("radius") != null else 0.38) * 1.15
		for sx in [-1.0, 1.0]:
			var pts = PackedVector3Array()
			for i in 17:
				var u = float(i) / 16.0
				var a = u * PI * 1.2 - PI * 0.1
				pts.append(Vector3(sin(a) * rr * sx, hh * lerpf(0.88, 0.38, u), -cos(a) * rr))
			seal.add_child(KatonLib.ribbon_mi(pts, 0.07, KatonLib.PAL_SEAL, {"flow": 0.6, "tiles": 6.0, "rag": 0.15}))
		for yy in [0.5, 0.72]:
			var ring = PackedVector3Array()
			for i in 25:
				var a = i * TAU / 24.0
				ring.append(Vector3(cos(a) * rr * 1.05, hh * yy, sin(a) * rr * 1.05))
			seal.add_child(KatonLib.ribbon_mi(ring, 0.05, KatonLib.PAL_SEAL, {"flow": 0.8, "tiles": 8.0, "rag": 0.15}))
		pj.attach(tt, seal, 3.7, Vector3.ZERO, 0)   # bantlar hedefin kendi boy / yarıçapından kuruldu: ayrıca büyütülmez
		seal.scale = Vector3.ONE * 0.05
		var tws = seal.create_tween()
		tws.tween_property(seal, "scale", Vector3.ONE, 0.2).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT))
	# zemin: hedefin çevresinde yükselen alev parmaklıkları (hapis) + kavruk halka
	var root = Node3D.new()
	KatonLib.put(pj, root, at)
	for k in 10:
		var a = k * TAU / 10.0
		var bar = Node3D.new()
		bar.position = Vector3(cos(a) * 2.0, 0.0, sin(a) * 2.0)
		for q in 2:
			var tg = KatonLib.tongue_mi(3.6 - q * 1.2, 0.5 + q * 0.2, Vector3(0, 1, 0), KatonLib.PAL_CRIMSON if q == 1 else KatonLib.PAL_FIRE, 2 + q, 0.0, 1.1)
			bar.add_child(tg)
		root.add_child(bar)
	var ringp = PackedVector3Array()
	for i in 41:
		var a = i * TAU / 40.0
		ringp.append(Vector3(cos(a) * 2.0, 0.08, sin(a) * 2.0))
	root.add_child(KatonLib.ribbon_mi(ringp, 0.22, KatonLib.PAL_CRIMSON, {"hint": Vector3.UP, "twin": false, "flow": 2.0, "tiles": 12.0}))
	root.scale = Vector3(1, 0.02, 1)
	var tw = root.create_tween()
	tw.tween_property(root, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_BACK)
	tw.tween_interval(3.5)
	tw.tween_property(root, "scale", Vector3(1, 0.02, 1), 0.3)
	tw.tween_callback(root.queue_free)
	KatonLib.scorch(pj, at, 2.6, 5.0, 0.0, KatonLib.PAL_CRIMSON)
	KatonLib.light(pj, at + Vector3.UP * 1.5, CRIM_L, 4.0, 8.0, 4.0)
	# --- oynanış
	pj.st(tt, "bind", 3.8)
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(3.8, 0.4, func(_i, _k):
		var tt_can = VFX.canli(tt_kutu)
		if pj.live(tt_can):
			tt_can.take_hit(pj.inf(c, "katon_tenro", 0.2, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 1.0}))
			KatonLib.embers(pj, tt_can.global_position + Vector3.UP * hh * 0.6, 6, 0.4, KatonLib.PAL_CRIMSON, {"vmin": 0.8, "vmax": 2.0, "life": 0.8}), Callable())
	_crack_zone(at, 3.0, 6.0)
	Sfx.play("fire", at, 0.6)


# ================================================================== 8) Karyū Endan: uzun gövdeli alev ejderi seli
## Ağızdan fışkıran alev uzun gövdeli tek bir ejdere dönüşür, yılan gibi kıvrılıp hedefe dalar; çarpınca kubbe biçimli
## dev alev patlaması, zeminde dışa koşan ışık çizgileri, geniş kavruk iz.
static func katon_karyuu(js, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g2.gd").karyuu(js, c, t)


## Kubbe patlaması: yere oturan yarım küre alev kütlesi, içinden yükselen diller, zeminde dışa koşan parlak çizgiler
static func _karyuu_dome(host: Node, pos: Vector3, ep: float) -> void:
	var s = ep
	var g = KatonLib.floor_at(pos)
	var base = g if pos.y - g.y < 3.0 else pos
	# kubbe genişliği korunur, yüksekliği sınırlı (yassı kubbe ~4 m): arkadaki kamera kubbenin içinde kalmasın;
	# kameraya yakın kısım shader'da incelir
	# Storm patlaması: parlama + yere yayılan / yükselen alev mantarı + kömür dumanı
	KatonLib.flash_ball(host, base + Vector3.UP * 1.2 * s, 3.0 * s, KatonLib.PAL_FIRE)
	KatonLib.fire_burst(host, base + Vector3.UP * 0.6 * s, 1.3 * s, 3.2 * s, 1.3, 14, KatonLib.PAL_FIRE)
	KatonLib.storm_smoke(host, base + Vector3.UP * 1.5 * s, 1.8 * s, 1.3, KatonLib.PAL_FIRE)
	for k in 16:
		var a = k * TAU / 16.0 + randf() * 0.2
		var dv = Vector3(cos(a), 0, sin(a))
		KatonLib.tongue(host, base + dv * randf_range(0.5, 2.5) * s, minf(randf_range(2.5, 4.5) * s, 4.5), 1.4 * s, 0.9, (Vector3.UP * 1.5 + dv).normalized(), Vector3.UP * 1.0, KatonLib.PAL_FIRE, 6)
	if pos.y - g.y < 3.0:
		for k in 14:
			var a = k * TAU / 14.0 + randf() * 0.15
			var dv = Vector3(cos(a), 0, sin(a))
			var pts = PackedVector3Array()
			var r0 = randf_range(2.5, 4.0) * s
			var r1 = r0 + randf_range(3.0, 6.0) * s
			for i in 6:
				var q = g + dv * lerpf(r0, r1, float(i) / 5.0)
				pts.append(KatonLib.floor_at(q) + Vector3.UP * 0.1)
			KatonLib.ribbon(host, pts, 0.07, 0.4, KatonLib.PAL_FIRE, {"hint": Vector3.UP, "twin": false, "flow": 8.0, "tiles": 2.0, "rag": 0.1, "heat": 1.6})
		KatonLib.scorch(host, g, 5.5 * s, 7.0)
	KatonLib.embers(host, pos, 60, 2.0 * s, KatonLib.PAL_FIRE, {"vmin": 4.0, "vmax": 12.0, "spread": 90.0, "life": 1.8})
	KatonLib.shimmer(host, base + Vector3.UP * 3.5 * s, 8.0 * s, 7.0 * s, 2.2)
	KatonLib.light(host, base + Vector3.UP * 2.0, FIRE_L, 12.0, 24.0 * s, 1.0)


# ================================================================== 9) Genjutsu Rinka: alevden canavar yanılsaması
## Anime (Hayalet Ateş): hedefin ardında alevden kaslı, kurt başlı dev bir canavar yükselir — omuzlarından alev dilleri,
## sivri kulaklar, sırıtan dişler; kurbanı korkudan donar, sonra canavar kor zerrelerine dağılır.
static func genjutsu_rinka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g10.gd").rinka(pj, c, t)


# ================================================================== 10) Homura Nagase: göğe atılıp yağan alev göktaşları
## Ağızdan göğe üç alev topu fırlar; birazdan hedef bölgeye kızgın kaya çekirdekli alev göktaşları yağar — arkalarında uzun
## alev kuyruğu, düştükleri yerde krater, sıçrayan kaya parçaları ve yükselen alev sütunu.
static func katon_homuranagase(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g3.gd").homuranagase(pj, c, t)


## Göktaşı (-Z düşüş yönü): önde kızgın damarlı kara kaya, arkasında kabaran alev ve geriye uzanan uzun diller
static func _meteor() -> Node3D:
	var root = Node3D.new()
	var b = MB.new()
	b.add("boulder", Vector3(0, 0, -0.35), Vector3(0.9, 0.8, 0.9), Color(0.16, 0.08, 0.05), Vector3(randf() * 90, randf() * 90, 0), randi_range(1, 6))
	b.add("sphere", Vector3(0, 0, -0.6), Vector3(0.55, 0.5, 0.4), Color(1.0, 0.55, 0.12), Vector3.ZERO, 8)
	root.add_child(_flat(b))
	var fl = KatonLib.mass_mi(0.75, KatonLib.PAL_FIRE, 1.25, 2.4)
	fl.position = Vector3(0, 0, 0.45)
	root.add_child(fl)
	for k in 4:
		var a = k * TAU / 4.0 + 0.4
		var tg = KatonLib.tongue_mi(3.2, 1.0, Vector3(cos(a) * 0.2, sin(a) * 0.2, 1.0), KatonLib.PAL_FIRE, 5, 0.1, 1.1)
		tg.position = Vector3(cos(a) * 0.3, sin(a) * 0.3, 0.4)
		root.add_child(tg)
	root.add_child(KatonLib.glow_mi(KatonLib.pal_col(KatonLib.PAL_FIRE, 2), 3.2))
	return root


## Göktaşı çukuru: yukarı fışkıran alev sütunu, açılan kütle, savrulan kızgın kaya parçaları, kavruk krater
static func _meteor_crater(pj: PathJutsu, p: Vector3) -> void:
	var g = KatonLib.floor_at(p)
	KatonLib.fireball_impact(pj, p, 1.3, KatonLib.PAL_FIRE)
	for k in 6:
		var dv = Vector3(randf_range(-0.3, 0.3), 1.0, randf_range(-0.3, 0.3)).normalized()
		KatonLib.tongue(pj, g + Vector3(randf_range(-0.6, 0.6), 0, randf_range(-0.6, 0.6)), randf_range(2.0, 3.2), 1.0, 0.6, dv, Vector3.UP * 1.5, KatonLib.PAL_FIRE, 5)
	for k in 5:
		var rb = MB.new()
		rb.add("boulder", Vector3.ZERO, Vector3.ONE * randf_range(0.15, 0.3), Color(0.2, 0.1, 0.06), Vector3.ZERO, randi_range(1, 6))
		var a = randf() * TAU
		KatonLib.toss(pj, _flat(rb), p + Vector3.UP * 0.3, Vector3(cos(a) * randf_range(3, 6), randf_range(4, 7), sin(a) * randf_range(3, 6)), 1.2, 18.0)
	KatonLib.embers(pj, p, 24, 0.8, KatonLib.PAL_FIRE, {"vmin": 3.0, "vmax": 9.0, "spread": 70.0, "life": 1.2})
	KatonLib.scorch(pj, g, 2.2, 5.0)
	KatonLib.light(pj, p + Vector3.UP, FIRE_L, 6.0, 9.0, 0.5)


# ================================================================== 11) Gōenka: yelpaze gibi açılan iri yuvarlak ateş topları
## Ağızdan art arda sekiz iri, yuvarlak, benekli ateş topu; çevrelerinde parlak hale, yavaş dönen üst dilleri.
## Çarpınca yuvarlak alev çiçeği açılır, çevresine kısa diller halka olur.
static func katon_goenka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g3.gd").goenka(pj, c, t)


## Yuvarlak alev çiçeği: top patlayıp kabarır, çevresine halka halinde kısa diller dikilir, kavruk yuvarlak iz
static func _goenka_bloom(pj: PathJutsu, p: Vector3, s: float) -> void:
	KatonLib.mass(pj, p, 0.5 * s, 1.8 * s, 0.6, Vector3.UP * 0.6, KatonLib.PAL_FIRE, 1.45, 0.9)
	KatonLib.glow(pj, p, 4.0 * s, KatonLib.pal_col(KatonLib.PAL_FIRE, 2), 0.5)
	var g = KatonLib.floor_at(p)
	var low = p.y - g.y < 2.0
	for k in 10:
		var a = k * TAU / 10.0
		var dv = Vector3(cos(a), 0, sin(a))
		var bp = KatonLib.floor_at(p + dv * 1.3 * s) if low else p + dv * 0.8 * s
		KatonLib.tongue(pj, bp, randf_range(0.9, 1.4) * s, 0.6 * s, 0.7, (Vector3.UP + dv * 0.2).normalized(), Vector3.ZERO, KatonLib.PAL_FIRE, 4)
	KatonLib.embers(pj, p, int(20 * s) + 6, 0.6 * s, KatonLib.PAL_FIRE, {"vmin": 2.0, "vmax": 6.0, "spread": 170.0, "life": 1.0})
	KatonLib.light(pj, p, FIRE_L, 5.0 * s, 9.0 * s, 0.45)
	if low:
		KatonLib.scorch(pj, g, 1.6 * s, 4.0)


# ================================================================== 12) Karyūdan: ejder başından alev mermileri
## Ağızdan çıkan ince dalgalı alev akımı (dipte mavi-beyaz) havada açık çeneli bir ejder başına dönüşür; ejder ağzından
## art arda dönerek uçan ince alev mermileri tükürür. Mermi çarpınca ileri delip saçılan dar alev demeti.
static func katon_karyudan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g2.gd").karyudan(pj, c, t)


## İnce alev mermisi (-Z ileri): uzun sivri çekirdek + çevresinde dönen iki sarmal alev şeridi + arkaya uzanan dar dil
static func _karyudan_dart() -> Node3D:
	var root = Node3D.new()
	var core = KatonLib.mass_mi(0.36, KatonLib.PAL_FIRE, 1.45, 2.6)
	core.scale = Vector3(0.24, 0.24, 0.7)
	root.add_child(core)
	for h in 2:
		var pts = PackedVector3Array()
		var wid = PackedFloat32Array()
		for i in 17:
			var u = float(i) / 16.0
			var a = u * TAU * 1.5 + h * PI
			pts.append(Vector3(cos(a) * 0.3 * (0.4 + u), sin(a) * 0.3 * (0.4 + u), -0.5 + u * 1.9))
			wid.append(1.0 - u * 0.7)
		root.add_child(KatonLib.ribbon_mi(pts, 0.09, KatonLib.PAL_FIRE, {"flow": 6.0, "tiles": 3.0, "rag": 0.4, "widths": wid}))
	var tg = KatonLib.tongue_mi(1.6, 0.45, Vector3(0, 0.1, 1.0), KatonLib.PAL_FIRE, 3, 0.0, 1.1)
	tg.position = Vector3(0, 0, 0.3)
	root.add_child(tg)
	return root


## Delici çarpma: kısa parlak çakma + ileri doğru dar huni halinde saçılan diller + kor + küçük iz
static func _karyudan_pierce(pj: PathJutsu, p: Vector3, s: float) -> void:
	KatonLib.glow(pj, p, 2.4 * s, KatonLib.pal_col(KatonLib.PAL_FIRE, 0), 0.18)
	KatonLib.mass(pj, p, 0.25, 1.1 * s, 0.35, Vector3.UP * 0.8, KatonLib.PAL_FIRE, 1.4, 2.2)
	for k in 8:
		var dv = Vector3(randf_range(-0.6, 0.6), randf_range(0.0, 0.8), randf_range(-0.6, 0.6)).normalized()
		KatonLib.tongue(pj, p, randf_range(1.0, 1.6) * s, 0.4 * s, 0.32, dv, dv * 5.0, KatonLib.PAL_FIRE, 3)
	KatonLib.embers(pj, p, 16, 0.3, KatonLib.PAL_FIRE, {"vmin": 4.0, "vmax": 10.0, "spread": 60.0, "life": 0.7})
	KatonLib.light(pj, p, FIRE_L, 4.0, 7.0, 0.3)
	var g = KatonLib.floor_at(p)
	if p.y - g.y < 1.5:
		KatonLib.scorch(pj, g, 1.2 * s, 3.5)


# ================================================================== 13) Kaen Senpū: kullanıcıyı saran alev girdabı
## Kullanıcı dönerken bedeninden fışkıran alev onu saran yükselen sarmal şeritlere ve girdaba dönüşür (anime: fırıldak sarmal);
## yaklaşanı merkeze çeker ve yakar; sonunda şeritler dışa savrulur. Zeminde sarmal yanık izi kalır.
static func katon_kaen_senpu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g5.gd").kaen_senpu(pj, c, t)


## Fırın (kafesin içinde): sütunların üstüne kubbe şeklinde gri pişmiş kil kapanır, ortasındaki yarıktan alev ışığı ve diller taşar,
## tepedeki delikten kara duman çıkar; içi kavrulur. Sonunda kubbe çatlar, tepeden alev mantarı fışkırır.
static func _suyaki_oven(pj: PathJutsu, c: Node3D, at: Vector3, r: float) -> void:
	var dur = 2.6
	var H = 3.6
	var kiln = Node3D.new()
	pj.scene_add(kiln, at)
	var clay = Color(0.42, 0.46, 0.52)
	var cm = StandardMaterial3D.new()   # pişmiş kil: gölgeli (düz boya değil), mat
	cm.vertex_color_use_as_albedo = true
	cm.roughness = 0.9
	var b = MB.new()
	b.add("sphere", Vector3.ZERO, Vector3(r * 2.1, H * 2.0, r * 2.1), clay, Vector3.ZERO, 24)
	b.add("sphere", Vector3(0, H * 0.98, 0), Vector3(1.0, 0.4, 1.0), clay.darkened(0.5), Vector3.ZERO, 10)   # tepe deliği
	var dome = MeshInstance3D.new()
	dome.mesh = b.build(cm)
	kiln.add_child(dome)
	# on altı sütunun izi: kubbe yüzünde meridyen nervürleri (kafesin sütunları kilin içinde kalır; kaynaktaki dikey ek yerleri)
	var rm = StandardMaterial3D.new()
	rm.albedo_color = clay.darkened(0.45)
	rm.roughness = 0.9
	rm.cull_mode = BaseMaterial3D.CULL_DISABLED
	for k in 16:
		var a = k * TAU / 16.0
		var pts = PackedVector3Array()
		for q in 12:
			var v = q / 11.0 * 1.42
			pts.append(Vector3(cos(a) * cos(v) * r * 1.07, sin(v) * H * 1.02, sin(a) * cos(v) * r * 1.07))
		var rb = MeshInstance3D.new()
		rb.mesh = KatonLib.strip(pts, 0.12, Vector3(cos(a), 0, sin(a)), false)
		rb.material_override = rm
		kiln.add_child(rb)
	# yarık pencereler: kubbe eğrisine oturan kızgın kavisli bant (dört pencere)
	var gm = StandardMaterial3D.new()   # içerideki ateşin ışığı: gölgesiz, parlak
	gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gm.vertex_color_use_as_albedo = true
	gm.vertex_color_use_as_albedo = false
	gm.albedo_color = Color(1.0, 0.42, 0.04)
	gm.cull_mode = BaseMaterial3D.CULL_DISABLED
	var vv = 0.62
	for w in 4:
		var a0 = w * TAU / 4.0 + 0.4
		var pts = PackedVector3Array()
		for q in 9:
			var a = a0 + (q - 4) * 0.075
			pts.append(Vector3(cos(a) * cos(vv) * r * 1.075, sin(vv) * H * 1.02, sin(a) * cos(vv) * r * 1.075))
		var smi = MeshInstance3D.new()
		smi.mesh = KatonLib.strip(pts, 0.32, Vector3(cos(a0) * cos(vv), sin(vv), sin(a0) * cos(vv)), false)
		smi.material_override = gm
		smi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kiln.add_child(smi)
	kiln.scale = Vector3(1.0, 0.02, 1.0)
	var tw = kiln.create_tween()
	tw.tween_property(kiln, "scale", Vector3.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(dur)
	tw.tween_callback(func():
		var top = at + Vector3.UP * H
		KatonLib.flash_ball(pj, top, 2.4, KatonLib.PAL_FIRE)
		KatonLib.fire_burst(pj, top, 1.2, 3.2, 1.0, 12, KatonLib.PAL_FIRE)
		KatonLib.storm_smoke(pj, top + Vector3.UP, 2.4, 1.2, KatonLib.PAL_FIRE)
		for k in 8:
			var rb = MB.new()
			rb.add("boulder", Vector3.ZERO, Vector3.ONE * randf_range(0.3, 0.6), clay, Vector3.ZERO, randi_range(1, 6))
			var a = randf() * TAU
			KatonLib.toss(pj, _flat(rb), at + Vector3(cos(a) * r * 0.7, H * 0.6, sin(a) * r * 0.7), Vector3(cos(a) * randf_range(4, 8), randf_range(5, 9), sin(a) * randf_range(4, 8)), 1.4, 18.0)
		pj.shake(0.6))
	tw.tween_property(kiln, "scale", Vector3(1.05, 0.02, 1.05), 0.3)
	tw.tween_callback(kiln.queue_free)
	KatonLib.scorch(pj, at, r * 1.2, 8.0)
	KatonLib.light(pj, at + Vector3.UP * H * 0.6, FIRE_L, 7.0, r * 4.0, dur + 0.4)
	var kiln_kutu := [kiln]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(dur, 0.1, func(i, _k):
		var kiln_can = VFX.canli(kiln_kutu)
		if not is_instance_valid(kiln_can) or kiln_can.scale.y < 0.5:
			return
		# yarıklardan taşan diller + tepe deliğinden duman
		var a = (i % 4) * TAU / 4.0 + 0.4 + randf_range(-0.2, 0.2)
		var sp = at + Vector3(cos(a) * cos(0.62) * r * 1.1, sin(0.62) * H, sin(a) * cos(0.62) * r * 1.1)
		var ov = Vector3(cos(a), 0.6, sin(a)).normalized()
		KatonLib.fire_puff(pj, sp, 0.25, 0.6, 0.45, ov * 2.5, KatonLib.PAL_FIRE, 1.15, 0.5)
		if i % 3 == 0:
			KatonLib.fire_puff(pj, at + Vector3.UP * (H + 0.3), 0.4, 1.1, 0.8, Vector3.UP * 3.0, KatonLib.PAL_FIRE, 0.45, 0.0)
		if i % 3 == 0:
			for e in pj.enemies_near(c, at, r + 0.3):
				if pj.live(e):
					if e.has_method("apply_status"):
						e.apply_status("bind", 0.6 if not (e.has_method("has_status") and e.has_status("mud")) else 2.0)
					pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c, "katon_suyaki", 0.3, {"knock": 0.0, "kind": "light", "element": "katon", "burn": 3.0})), Callable())
	Sfx.play("fire", at, 0.6)

# ================================================================== 14) Beni Jigumo: kızıl alev örümcek ağı
## Ellerden çıkan kızıl alev ipliği önde yere çakılır, oradan zemine kızıl alev ağı örülür (sekiz ışın + dört sarkık halka),
## ipler boyunca kısa kızıl diller titrer; merkezde alevden bir örümcek çömelir. Ağın içindekiler yanar ve yavaşlar.
static func katon_beni_jigumo(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g5.gd").beni_jigumo(pj, c, t)


## Alev örümceği (-Z ileri): kızıl alev kütlesinden karın + baş, kıvrık alev şeridi bacaklar, sırtta küçük diller
static func _fire_spider() -> Node3D:
	var root = Node3D.new()
	var ab = KatonLib.mass_mi(1.0, KatonLib.PAL_CRIMSON, 1.15, 0.8)
	ab.scale = Vector3(0.75, 0.6, 0.95)
	ab.position = Vector3(0, 0.75, 0.75)
	root.add_child(ab)
	var hd = KatonLib.mass_mi(0.5, KatonLib.PAL_CRIMSON, 1.25, 0.8)
	hd.position = Vector3(0, 0.6, -0.35)
	root.add_child(hd)
	for sx in [-1.0, 1.0]:
		for i in 4:
			var z = -0.55 + i * 0.32
			var pts = PackedVector3Array()
			var wid = PackedFloat32Array()
			for j in 9:
				var u = float(j) / 8.0
				var reach = 0.3 + u * 1.8
				pts.append(Vector3(sx * reach, 0.6 + sin(u * PI * 1.1) * 0.75 - u * 0.55, z + (z * 0.6) * u))
				wid.append(1.0 - u * 0.6)
			root.add_child(KatonLib.ribbon_mi(pts, 0.09, KatonLib.PAL_CRIMSON, {"flow": 3.0, "tiles": 2.0, "rag": 0.35, "widths": wid}))
	for q in 3:
		var tg = KatonLib.tongue_mi(0.9, 0.6, Vector3(0, 1, 0.3), KatonLib.PAL_CRIMSON, 4, 0.0, 1.1)
		tg.position = Vector3((q - 1) * 0.3, 1.1, 0.7)
		root.add_child(tg)
	var b = MB.new()
	for i in 4:
		var x = (i - 1.5) * 0.12
		b.add("sphere", Vector3(x, 0.78 + absf(x) * 0.2, -0.75), Vector3(0.08, 0.08, 0.05), Color(1.0, 0.95, 0.7), Vector3.ZERO, 6)
	root.add_child(_flat(b))
	return root


# ================================================================== 15) Suyaki: ayak altından tutuşan zemin
## Hedefin ayağının altında zemin önce kızgın çatlaklarla ısınır, sonra sık, kısa diller halinde tutuşur; üstünde ısı dalgası,
## yükselen kor; içindekiler yavaşlar ve yanar. Sönünce kararmış zemin soğuyarak kalır.
static func katon_suyaki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g6.gd").suyaki(pj, c, t)

