class_name KatonFXB
extends RefCounted
const BlFx = preload("res://scripts/combat/fx/bl_fx.gd")   # Blender canlandırmalı jutsu modeli oynatıcısı
## Katon grubu B: on beş ateş tekniğinin görselleri — malzeme ve yapı taşları KatonLib'den (kendi alev / güneş / kül shader'ları),
## her tekniğin şekli / hareketi / sahnelenmesi burada ve birbirinden ayrı. Ortak efekt yardımcısı yok.
## Oynanış (hasar çağrıları, durumlar, süreler, menzil, hedefleme, mermi davranışı) ana ağaçtaki işleyicilerden satır satır taşındı.

const FIRE_L := Color(1.0, 0.6, 0.2)
const BLUE_L := Color(0.4, 0.6, 1.0)

static var _cache := {}


# ================================================================== ortak oynanış izleri (eski patlama / çatlak çağrılarının oyun etkisi)
## Eski ateş patlamasının oyun tarafı: yakın saç/kumaş savrulur, zemine yakınsa yanan zemin bölgesi, sarsıntı, patlama sesi
static func _blast_marks(pos: Vector3, s: float, snd := true) -> void:
	Dangle.blast(pos, 40.0 * s, 6.0 * s)
	var g = KatonLib.floor_at(pos)
	if pos.y - g.y < 3.0 * s:
		GroundFX.add(g + Vector3.UP * 0.12, "burning", 1.2 * s + 0.8, 4.0)
	if Game.world:
		Game.world.env.add_shake(0.7 * s)
	if snd:
		Sfx.play("boom", pos)


## Eski zemin çatlağının oyun tarafı: büyük yarık zemin üstünden geçeni yavaşlatır
static func _crack_zone(pos: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


## Eski ortak ateş isabetinin oyun tarafı (s ölçeğinde): sarsıntı + patlama izi + zemine yakınsa yarık
static func _impact_marks(pj: PathJutsu, at: Vector3, s: float) -> void:
	var g = KatonLib.floor_at(at)
	pj.shake(0.2 + 0.2 * s)
	_blast_marks(at, 1.1 * s)
	if at.y - g.y < 2.5:
		_crack_zone(g, 3.0 * s, 6.0)


static func _flat(b: MB) -> MeshInstance3D:
	var mi = MeshInstance3D.new()
	mi.mesh = b.build(KatonLib.flat_mat())
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


static func _rock(s: float, hot := true) -> MeshInstance3D:
	var b = MB.new()
	b.add("boulder", Vector3.ZERO, Vector3.ONE * s, Color(0.2, 0.13, 0.09), Vector3(randf() * 90, randf() * 90, 0), randi_range(1, 8))
	if hot:
		b.add("sphere", Vector3(0, -0.18, 0.1) * s, Vector3(0.5, 0.35, 0.5) * s, Color(1.0, 0.5, 0.12), Vector3.ZERO, 6)
	return _flat(b)


## Yere yatık daire / yay nokta dizisi (yerel, merkez orijin): r yarıçap, a0..a1 açı
static func _arc_pts(r: float, a0: float, a1: float, n: int, y := 0.0) -> PackedVector3Array:
	var pts = PackedVector3Array()
	for i in n:
		var a = lerpf(a0, a1, float(i) / maxf(1.0, n - 1))
		pts.append(Vector3(cos(a) * r, y, sin(a) * r))
	return pts


# ================================================================== 1) Enryūheki: ejderin çizdiği alev duvarı
## Anime: kullanıcının önünde alevden ejder ileri geri kıvrılır; geçtiği yerde yükselen alev perdesi kullanıcıyı hilal gibi sarar.
## Gelen mermiler perdeye değince alev ağzında yutulur (ısırılıp söner).
static func katon_enryuheki(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g4.gd").enryuheki(pj, c, t)


## Yutulan mermi: perdeden dışa doğru kapanan iki alev çenesi (yay şerit) + kısa parlama
static func _enryuheki_bite(pj: PathJutsu, p: Vector3, d: Vector3) -> void:
	KatonLib.glow(pj, p, 2.4, KatonLib.pal_col(KatonLib.PAL_FIRE, 1), 0.3)
	KatonLib.mass(pj, p, 0.3, 1.2, 0.35, d * 1.5, KatonLib.PAL_FIRE, 1.4, 2.0)
	var sd = KatonLib.side_of(d)
	for sy in [-1.0, 1.0]:
		var pts = PackedVector3Array()
		for i in 7:
			var a = lerpf(-1.2, 1.2, i / 6.0)
			pts.append(p + sd * sin(a) * 1.1 + Vector3.UP * sy * cos(a) * 0.7 + d * 0.4)
		KatonLib.ribbon(pj, pts, 0.18, 0.35, KatonLib.PAL_FIRE, {"flow": 6.0, "tiles": 2.0})
	KatonLib.embers(pj, p, 10, 0.3, KatonLib.PAL_FIRE, {"vmin": 2.0, "vmax": 6.0, "spread": 160.0, "life": 0.6})


# ================================================================== 2) Enarare: alev dolusu
## Anime: kullanıcı göğe alev püskürtür; alan üstüne çengel uçlu, kuyruklu küçük alev okları eğik yağmur gibi iner,
## değdiği yerde kısa yassı sıçrama + kavruk benek bırakır.
static func katon_enarare(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g8.gd").enarare(pj, c, t)


## Çengel uçlu alev oku: kızgın çekirdek + geriye uzun kuyruk dili + iki yana açılan kanca dilleri; eğik düşer
static func _hail_dart(pj: PathJutsu, land: Vector3, slant: Vector3, dly: float) -> void:
	var dirv = (Vector3.DOWN + slant).normalized()
	var start = land - dirv * 11.0
	var dart = Node3D.new()
	dart.add_child(KatonLib.lump_mi(0.2, KatonLib.PAL_FIRE, 1.15))
	dart.add_child(KatonLib.tongue_mi(1.7, 0.42, Vector3(0, 0, 1), KatonLib.PAL_FIRE, 2, 0.12, 1.15))
	for sx in [-1.0, 1.0]:
		var hk = KatonLib.tongue_mi(0.55, 0.22, Vector3(sx * 0.9, 0.2, 0.6), KatonLib.PAL_FIRE, 1, -sx * 0.4, 1.2)
		hk.position = Vector3(0, 0, -0.05)
		dart.add_child(hk)
	dart.scale = Vector3.ONE * 1.9
	KatonLib.put(pj, dart, start)
	KatonLib.look(dart, dirv)
	dart.visible = false
	var tw = dart.create_tween()
	tw.tween_interval(dly)
	tw.tween_callback(dart.show)
	tw.tween_property(dart, "global_position", land + Vector3.UP * 0.1, 0.24).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		var dd = Vector3(dirv.x, 0, dirv.z)
		for k in 3:
			var a = k * TAU / 3.0 + randf()
			var dv = (Vector3(cos(a), 0.35, sin(a)) + dd).normalized()
			KatonLib.tongue(pj, land, randf_range(0.5, 0.8), 0.35, 0.3, dv, dv * 1.5, KatonLib.PAL_FIRE, 2)
		if randf() < 0.5:
			KatonLib.tongue(pj, land, randf_range(0.5, 0.9), 0.4, 0.8, Vector3.UP, Vector3.ZERO, KatonLib.PAL_FIRE, 3, 1.0)
		KatonLib.embers(pj, land + Vector3.UP * 0.1, 3, 0.1, KatonLib.PAL_FIRE, {"vmin": 1.5, "vmax": 3.5, "spread": 70.0, "life": 0.5})
		dart.queue_free())


# ================================================================== 3) Hiuchi Yagura: çakmak taşı kulesi
## Anime: hedefin çevresinde çakmak taşı kıvılcımları yere çakar, oradan gökyüzüne uzanan dik, kalın ateş sütunu fışkırır
## (kule = yagura: dört köşe direğinde yukarı akan alev çizgileri). Sütun içindekini kıstırır; sonunda çöküp yere halka gibi yayılır.
static func katon_hiuchi_yagura(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g6.gd").hiuchi_yagura(pj, c, t)


## Hikakure (kanon): kullanıcı bedenini saran alev girdabının içine karışıp kaybolur; yanan zeminde çok daha uzun gizli kalır.
## Görünüş: ayaktan yükselen dönen alev topakları bedeni yutar, girdap söner, kişi yok; süre bitince küçük bir alev kabarmasından çıkar.
static func katon_hikakure(pj: PathJutsu, c: Node3D, _t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g7.gd").hikakure(pj, c, _t)


## Hobaku-en: hedefin çevresinde yerden on alev direği fışkırır, ateşten bir kafes olur; içindeki 2 sn bağlanır ve yanar.
## Direkler dik alev dilleri + direk boyunca yükselen alev topakları; sonunda içe çöküp söner.
static func katon_hobaku_en(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g5.gd").hobaku_en(pj, c, t)


## Çöküş: tepeden aşağı düşen alev kütleleri + tabandan dışa yayılan alçak alev halkası + kor yağmuru
static func _yagura_collapse(pj: PathJutsu, at: Vector3, R: float, H: float) -> void:
	for k in 5:
		var p = at + Vector3(randf_range(-1, 1), H * (0.4 + k * 0.12), randf_range(-1, 1))
		KatonLib.fire_puff(pj, p, 1.0, 1.8, 0.5, Vector3.DOWN * (H * 0.4 + k * 2.0), KatonLib.PAL_FIRE, 1.15, 0.5)
	KatonLib.fire_burst(pj, at + Vector3.UP * 1.2, 1.2, 3.2, 1.0, 12, KatonLib.PAL_FIRE)
	KatonLib.storm_smoke(pj, at + Vector3.UP * 2.0, 2.2, 1.1, KatonLib.PAL_FIRE)
	var ring = Node3D.new()
	KatonLib.put(pj, ring, at + Vector3.UP * 0.15)
	var rib = KatonLib.ribbon_mi(_arc_pts(1.0, 0.0, TAU, 33), 0.12, KatonLib.PAL_FIRE, {"hint": Vector3.UP, "twin": false, "flow": 5.0, "tiles": 10.0, "rag": 0.5, "heat": 1.4})
	ring.add_child(rib)
	ring.scale = Vector3.ONE * R
	var tw = ring.create_tween().set_parallel()
	tw.tween_property(ring, "scale", Vector3(R * 4.0, 1.0, R * 4.0), 0.6).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_method(KatonLib.pf(rib, "heat"), 1.4, 0.0, 0.7).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.chain().tween_callback(ring.queue_free)
	for k in 14:
		var a = k * TAU / 14.0 + randf() * 0.2
		var dv = Vector3(cos(a), 0, sin(a))
		KatonLib.tongue(pj, KatonLib.floor_at(at + dv * R), randf_range(1.6, 2.6), 1.1, 0.6, (dv * 0.8 + Vector3.UP).normalized(), dv * 7.0, KatonLib.PAL_FIRE, 4)
	KatonLib.embers(pj, at + Vector3.UP * H * 0.5, 40, R, KatonLib.PAL_FIRE, {"dir": Vector3.DOWN, "vmin": 1.0, "vmax": 4.0, "spread": 120.0, "g": Vector3(0, -4, 0), "life": 1.4})
	KatonLib.scorch(pj, at, R * 3.5, 6.0)
	KatonLib.light(pj, at + Vector3.UP * 2.0, FIRE_L, 9.0, 18.0, 0.6)


# ================================================================== 4) Kibaku Enjin: patlayan etiket çemberi
## Anime: koldaki sargıdan yüzlerce patlayıcı etiket savrulur, hedefin çevresine çember çizip yere yapışır; etiketler sırayla cızırdar,
## aralarında kıvılcım fitili koşar, çember boyunca alev bariyeri yükselir — içeri çöker ve dik bir patlama sütunuyla tek seferde patlar.
static func katon_kibaku_enjin(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g8.gd").kibaku_enjin(pj, c, t)


## Patlayıcı etiket: beyaz kâğıt, kırmızı mühür yazısı (dikey çizgi + yatay vuruşlar), üstte koyu bağ şeridi
static func _paper_tag() -> MeshInstance3D:
	var b = MB.new()
	b.add("box", Vector3.ZERO, Vector3(0.16, 0.012, 0.42), Color(0.97, 0.95, 0.88))
	var red = Color(0.72, 0.07, 0.05)
	b.add("box", Vector3(0, 0.008, 0.02), Vector3(0.03, 0.004, 0.3), red)
	for i in 4:
		var z = -0.1 + i * 0.07
		b.add("box", Vector3(0.0, 0.009, z), Vector3(0.1 - (i % 2) * 0.03, 0.004, 0.018), red)
	b.add("box", Vector3(0, 0.008, -0.17), Vector3(0.12, 0.004, 0.03), Color(0.2, 0.17, 0.15))
	return _flat(b)


## Dik patlama sütunu: içe çöken parlama → gökyüzüne fırlayan üst üste alev kütleleri, yerde düzleşen alev diski,
## savrulan yanık etiket parçaları, geniş kavruk iz
static func _kibaku_column(pj: PathJutsu, at: Vector3) -> void:
	KatonLib.glow(pj, at + Vector3.UP * 2.0, 12.0, KatonLib.pal_col(KatonLib.PAL_FIRE, 0), 0.35)
	for k in 6:
		var h = 1.0 + k * 2.1
		KatonLib.mass(pj, at + Vector3.UP * h, 1.0, 3.6 - k * 0.3, 0.75 + k * 0.05, Vector3.UP * (4.0 + k * 1.5), KatonLib.PAL_FIRE, 1.45, 1.5)
	KatonLib.mass(pj, at + Vector3.UP * 13.0, 1.5, 5.0, 1.0, Vector3.UP * 3.0, KatonLib.PAL_FIRE, 1.2, 1.0)
	# yere yassı yayılan alev diski
	var disc = Node3D.new()
	KatonLib.put(pj, disc, at + Vector3.UP * 0.4)
	for r in [0.6, 0.85, 1.0]:
		var rib = KatonLib.ribbon_mi(_arc_pts(r, 0.0, TAU, 36), 0.22, KatonLib.PAL_FIRE, {"hint": Vector3.UP, "twin": false, "flow": 4.0, "tiles": 12.0, "rag": 0.6, "heat": 1.4})
		disc.add_child(rib)
	disc.scale = Vector3(1.5, 1.0, 1.5)
	var tw = disc.create_tween().set_parallel()
	tw.tween_property(disc, "scale", Vector3(8.0, 1.0, 8.0), 0.55).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	for rib in disc.get_children():
		tw.tween_method(KatonLib.pf(rib, "heat"), 1.4, 0.0, 0.65).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.chain().tween_callback(disc.queue_free)
	for k in 18:
		var a = k * TAU / 18.0 + randf() * 0.2
		var dv = Vector3(cos(a), 0, sin(a))
		KatonLib.tongue(pj, KatonLib.floor_at(at + dv * randf_range(1.0, 3.0)), randf_range(2.5, 4.0), 1.3, 0.7, (Vector3.UP * 1.4 + dv).normalized(), dv * 8.0 + Vector3.UP * 3.0, KatonLib.PAL_FIRE, 5)
	# yanık etiket parçaları
	for k in 10:
		var a = randf() * TAU
		var v = Vector3(cos(a) * randf_range(4.0, 9.0), randf_range(6.0, 11.0), sin(a) * randf_range(4.0, 9.0))
		var bit = Node3D.new()
		var b = MB.new()
		b.add("box", Vector3.ZERO, Vector3(0.12, 0.01, 0.16), Color(0.3, 0.24, 0.2))
		b.add("box", Vector3(0, 0.006, 0.07), Vector3(0.12, 0.006, 0.03), Color(1.0, 0.55, 0.15))
		bit.add_child(_flat(b))
		bit.add_child(KatonLib.tongue_mi(0.4, 0.2, Vector3.UP, KatonLib.PAL_FIRE, 2, 0.0, 1.1))
		KatonLib.toss(pj, bit, at + Vector3.UP * 1.5, v, 1.4, 9.0)
	KatonLib.embers(pj, at + Vector3.UP * 3.0, 90, 2.5, KatonLib.PAL_FIRE, {"vmin": 5.0, "vmax": 14.0, "spread": 100.0, "life": 1.8})
	KatonLib.shimmer(pj, at + Vector3.UP * 6.0, 9.0, 12.0, 2.4)
	KatonLib.light(pj, at + Vector3.UP * 4.0, FIRE_L, 14.0, 30.0, 1.1)
	KatonLib.scorch(pj, at, 7.5, 9.0)


# ================================================================== 5) Gōka Messhitsu: ufku kaplayan alev dalgası
## Anime (Madara): ağızdan çıkan alev bir anda yelpaze gibi açılıp ufku kaplayan, ilerledikçe yükselen dev alev duvarına döner;
## önde yuvarlanan kabarık alev cephesi, arkasında yanan halı, kenarında kara kurum bulutları.
static func katon_goka_messhitsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g4.gd").messhitsu(pj, c, t)


# ================================================================== 6) Ryūen Hōka: dişli ejder başlı alev mermileri
## Anime: ağızdan beş ateş fırlar; her biri sivri dişli, çekik gözlü, arkası alev yeleli ejder kafası — önce yelpaze gibi göğe
## sıçrar, sonra kıvrılıp hedefin üstüne dalar; çarpınca çeneler kapanır gibi alev ısırığı.
static func katon_ryuen_hoka_no_jutsu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g2.gd").ryuen(pj, c, t)


## Dişli ejder başı (-Z ileri): uzun alev kütlesi kafa, yarık ağızda alt-üst sivri diş sıraları, çekik parlak gözler,
## geriye savrulan alev yelesi (ref: ateş topu değil, sırıtan ejder suratı)
static func _fang_head() -> Node3D:
	var root = Node3D.new()
	var piv = Node3D.new()
	root.add_child(piv)
	var sk = KatonLib.mass_mi(1.0, KatonLib.PAL_FIRE, 1.25, 1.8)
	sk.scale = Vector3(0.7, 0.55, 0.8)
	piv.add_child(sk)
	# yüz parçaları kütlenin kabaran yüzeyinin önünde (yoksa alev kütlesi örter)
	var b = MB.new()
	var dark = Color(0.45, 0.1, 0.03)
	var tooth = Color(1.0, 0.93, 0.62)
	b.add("box", Vector3(0, -0.12, -1.02), Vector3(0.9, 0.08, 0.3), dark, Vector3(0, 0, 0))
	for i in 5:
		var x = -0.36 + i * 0.18
		b.add("cone", Vector3(x, -0.02, -1.12 + absf(x) * 0.4), Vector3(0.08, 0.24, 0.08), tooth, Vector3(180, 0, 0), 4)
		b.add("cone", Vector3(x + 0.09, -0.22, -1.1 + absf(x) * 0.4), Vector3(0.07, 0.2, 0.07), tooth, Vector3.ZERO, 4)
	for sx in [-1.0, 1.0]:
		b.add("sphere", Vector3(sx * 0.3, 0.25, -1.0), Vector3(0.24, 0.09, 0.08), tooth, Vector3(0, 0, sx * 20.0), 8)
		b.add("sphere", Vector3(sx * 0.32, 0.26, -1.04), Vector3(0.07, 0.07, 0.04), dark, Vector3.ZERO, 6)
	piv.add_child(_flat(b))
	for k in 5:
		var a = lerpf(-0.9, 0.9, k / 4.0)
		var mn = KatonLib.tongue_mi(randf_range(1.8, 2.6), 0.95, Vector3(sin(a) * 0.6, 0.55, 1.0), KatonLib.PAL_FIRE, 4, 0.1, 1.15)
		mn.position = Vector3(sin(a) * 0.4, 0.25, 0.3)
		piv.add_child(mn)
	piv.add_child(KatonLib.tongue_mi(2.6, 1.1, Vector3(0, 0.1, 1.0), KatonLib.PAL_FIRE, 5, 0.0, 1.1))
	piv.scale = Vector3.ONE * 1.1
	return root


## Alev ısırığı: üst ve alt çene yayları birbirine kapanır, arasından kabaran kütle ve yukarı fışkıran diller
static func _ryuen_bite(pj: PathJutsu, p: Vector3) -> void:
	for sy in [-1.0, 1.0]:
		var pts = PackedVector3Array()
		for i in 9:
			var a = lerpf(-1.3, 1.3, i / 8.0)
			pts.append(p + Vector3(sin(a) * 1.8, sy * (0.5 + cos(a) * 1.0), 0.0))
		var rib = KatonLib.ribbon(pj, pts, 0.3, 0.4, KatonLib.PAL_FIRE, {"flow": 5.0, "tiles": 3.0, "rag": 0.5})
		var tw = rib.create_tween()
		tw.tween_property(rib, "position", Vector3(0, -sy * 0.6, 0), 0.15).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	KatonLib.mass(pj, p, 0.4, 2.2, 0.55, Vector3.UP * 1.5, KatonLib.PAL_FIRE, 1.4, 1.8)
	for k in 7:
		var dv = Vector3(randf_range(-0.6, 0.6), 1.0, randf_range(-0.6, 0.6)).normalized()
		KatonLib.tongue(pj, p, randf_range(1.6, 2.6), 0.9, 0.5, dv, dv * 4.0, KatonLib.PAL_FIRE, 4)
	KatonLib.embers(pj, p, 20, 0.6, KatonLib.PAL_FIRE, {"vmin": 3.0, "vmax": 8.0, "spread": 140.0})
	KatonLib.light(pj, p, FIRE_L, 6.0, 10.0, 0.45)
	var g = KatonLib.floor_at(p)
	if p.y - g.y < 2.5:
		KatonLib.scorch(pj, g, 2.4, 5.0)


# ================================================================== 7) Gōka Senpū: büyük ateş hortumu
## Anime: rüzgârla beslenen ateş, hedefin üstünde yukarı açılan dev bir huni olur; sarmal alev kolları döner, beyaz rüzgâr
## şeritleri gövdeyi sarar, yerden sökülen taş parçaları hortumda dönerek yükselir; içindekiler çekilir, kaldırılır, yanar.
static func katon_goka_senpu(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g5.gd").goka_senpu(pj, c, t)


## Rüzgâr şeridi malzemesi (yalnız bu hortumda): soluk mavi-beyaz, uca doğru incelen, akan kesikli çizgi
static func _wind_mat() -> ShaderMaterial:
	if _cache.has("wind"):
		return _cache["wind"]
	var sh = Shader.new()
	sh.code = Game.sh("""
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float u = UV.x;
	float v = abs(UV.y * 2.0 - 1.0);
	float dash = step(0.35, fract(u * 6.0 - TIME * 2.5));
	float a = (1.0 - smoothstep(0.4, 1.0, v)) * dash * hd_sm(0.0, 0.1, u) * (1.0 - smoothstep(0.85, 1.0, u));
	if (a < 0.05) {
		discard;
	}
	ALBEDO = vec3(0.78, 0.9, 1.0);
	ALPHA = a * 0.85;
}
""")
	var m = ShaderMaterial.new()
	m.shader = sh
	_cache["wind"] = m
	return m


# ================================================================== 8) Karura: ateş kuşu
## Kanon adı Garuda kuşu: üflenen alev kanat çırpan dev bir ateş kuşuna dönüşür — gagalı baş, alev tüylü geniş kanatlar,
## uzun kuyruk telekleri; çarpınca kanatlarını açıp patlar, gökten alev tüyleri yağar.
static func katon_karura(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g7.gd").karura(pj, c, t)


## Ateş kuşu (-Z ileri): gövde kütlesi, gagalı küçük baş, parlak göz, geri savrulan tepelik; kanat kökünden çırpan
## kanat pivotları (her kanat dört geniş tüy dili), arkada üç uzun kuyruk teleği
static func _garuda_bird() -> Node3D:
	# 2026-11-24 (kullanıcı: "kuş çok tipsiz"): ateş topu malzemesinden kabaran gövde ve baş, geniş açılan kanatlar
	# (kökte alev topakları, uçta katman katman uzun tüy dilleri), çatal kuyruk; her şey opak alev
	var root = Node3D.new()
	var S = 1.5
	for k in 4:   # gövde: önden arkaya incelen topak zinciri
		var lb = KatonLib.lump_mi(lerpf(1.1, 0.6, k / 3.0) * S, KatonLib.PAL_FIRE, 1.15)
		lb.scale.z *= 1.25
		lb.position = Vector3(0, 0, lerpf(-0.6, 1.6, k / 3.0) * S)
		root.add_child(lb)
	var head = KatonLib.lump_mi(0.6 * S, KatonLib.PAL_FIRE, 1.15)
	head.position = Vector3(0, 0.55 * S, -1.6 * S)
	root.add_child(head)
	var b = MB.new()
	b.add("cone", Vector3(0, 0.5 * S, -2.45 * S), Vector3(0.24, 0.7, 0.24) * S, Color(1.0, 0.85, 0.45), Vector3(-90, 0, 0), 5)
	for sx in [-1.0, 1.0]:
		b.add("sphere", Vector3(sx * 0.28, 0.72, -2.05) * S, Vector3(0.18, 0.09, 0.06) * S, Color(1.0, 0.98, 0.85), Vector3(0, 0, sx * 15.0), 6)
		b.add("sphere", Vector3(sx * 0.29, 0.72, -2.09) * S, Vector3(0.06, 0.06, 0.03) * S, Color(0.45, 0.08, 0.03), Vector3.ZERO, 6)
	root.add_child(_flat(b))
	for q in 3:   # tepelik: geri savrulan üç alev dili
		var crest = KatonLib.tongue_mi((1.6 - q * 0.3) * S, 0.5 * S, Vector3((q - 1) * 0.3, 0.8, 1.0), KatonLib.PAL_FIRE, 3, 0.0, 1.15)
		crest.position = Vector3((q - 1) * 0.15, 0.95, -1.5) * S
		root.add_child(crest)
	for sx in [-1.0, 1.0]:
		var piv = Node3D.new()
		piv.position = Vector3(sx * 0.7, 0.25, -0.3) * S
		root.add_child(piv)
		for k in 3:   # kanat kökü: kabaran alev topakları
			var lw = KatonLib.lump_mi((0.75 - k * 0.15) * S, KatonLib.PAL_FIRE, 1.15)
			lw.position = Vector3(sx * (0.5 + k * 0.9), 0.05 * k, 0.1 * k) * S
			piv.add_child(lw)
		for f in 7:   # birincil tüyler: dışa ve geriye uzanan katmanlı alev telekleri
			var u = f / 6.0
			var fe = KatonLib.tongue_mi(lerpf(3.0, 4.6, u) * S, 1.0 * S, Vector3(sx * 1.0, 0.1 - u * 0.15, lerpf(-0.2, 0.9, u)), KatonLib.PAL_FIRE, 4, sx * 0.1, 1.15)
			fe.position = Vector3(sx * (0.6 + u * 1.6), 0.0, lerpf(-0.3, 0.7, u)) * S
			piv.add_child(fe)
		var tw = Game.safe_loops(piv.create_tween())
		tw.tween_property(piv, "rotation:z", deg_to_rad(sx * 32.0), 0.28).set_trans(Tween.TRANS_SINE)
		tw.tween_property(piv, "rotation:z", deg_to_rad(-sx * 26.0), 0.28).set_trans(Tween.TRANS_SINE)
	for k in 5:   # çatal kuyruk
		var tl = KatonLib.tongue_mi((4.6 - absf(k - 2) * 0.7) * S, 0.8 * S, Vector3((k - 2) * 0.28, 0.12, 1.0), KatonLib.PAL_FIRE, 4, 0.0, 1.1)
		tl.position = Vector3((k - 2) * 0.22, 0.1, 2.0) * S
		root.add_child(tl)
	root.add_child(KatonLib.glow_mi(KatonLib.pal_col(KatonLib.PAL_FIRE, 2) * 0.4, 7.0))
	return root


## Kuş patlaması: açılan kanatlar gibi iki yana yayılan dev yelpaze dilleri, yükselen mantar kütlesi,
## gökten süzülerek düşen alev tüyleri, geniş kavruk iz
static func _karura_burst(pj: PathJutsu, p: Vector3) -> void:
	var g = KatonLib.floor_at(p)
	var base = g if p.y - g.y < 3.0 else p
	KatonLib.glow(pj, p, 6.0, KatonLib.pal_col(KatonLib.PAL_FIRE, 1), 0.3)
	# dev Storm patlaması (kuş bütün kütlesiyle yere çakılır) + üstte ikinci kabaran alev mantarı
	KatonLib.fireball_impact(pj, base + Vector3.UP * 1.5, 3.6, KatonLib.PAL_FIRE)
	KatonLib.fire_burst(pj, base + Vector3.UP * 4.5, 1.6, 4.2, 1.4, 14, KatonLib.PAL_FIRE)
	for sx in [-1.0, 1.0]:
		for k in 6:
			var a = lerpf(0.1, 1.4, k / 5.0)
			var dv = Vector3(sx * cos(a), sin(a), randf_range(-0.3, 0.3)).normalized()
			KatonLib.tongue(pj, base + Vector3.UP * 1.0, randf_range(2.8, 4.0), 1.4, 0.7, dv, dv * 4.0, KatonLib.PAL_FIRE, 6, 1.0)
	for k in 16:
		var a = randf() * TAU
		var v = Vector3(cos(a) * randf_range(3.0, 7.0), randf_range(5.0, 9.0), sin(a) * randf_range(3.0, 7.0))
		var fe = Node3D.new()
		fe.add_child(KatonLib.tongue_mi(0.7, 0.35, Vector3.UP, KatonLib.PAL_FIRE, 2, 0.3, 1.2))
		KatonLib.toss(pj, fe, base + Vector3.UP * 2.0, v, 1.6, 6.0)
	KatonLib.embers(pj, p, 70, 2.0, KatonLib.PAL_FIRE, {"vmin": 4.0, "vmax": 12.0, "spread": 100.0, "life": 1.8})
	KatonLib.light(pj, base + Vector3.UP * 2.0, FIRE_L, 14.0, 28.0, 1.1)
	if p.y - g.y < 3.0:
		KatonLib.scorch(pj, g, 6.5, 8.0)
		for k in 5:
			KatonLib.burn_patch(pj, g + Vector3(randf_range(-4, 4), 0, randf_range(-4, 4)), 1.4, 3.0, KatonLib.PAL_FIRE, 0.2, 1.2)


# ================================================================== 9) Homura Ryūsei: alev yıldız kayması
## Kullanıcı göğe tek bir alev küresi tükürür; küre bölgenin tepesinde patlayıp yıldız gibi parlar, oradan beyaz-sıcak çekirdekli,
## uzun kuyruklu kayan yıldızlar geniş alana yelpaze gibi iner; her biri yerde yassı alev halkası ve kavruk benek bırakır (kaya yok).
static func katon_homura_ryusei(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g3.gd").homura_ryusei(pj, c, t)


## Yıldız düşüşü: yere yassı yayılan alev halkası + kısa dik alev sivrisi + kor + kavruk benek
static func _star_splash(pj: PathJutsu, q: Vector3) -> void:
	KatonLib.fireball_impact(pj, q + Vector3.UP * 0.4, 1.1, KatonLib.PAL_FIRE)
	for k in 3:
		var dv = Vector3(randf_range(-0.2, 0.2), 1, randf_range(-0.2, 0.2)).normalized()
		KatonLib.tongue(pj, q + Vector3(randf_range(-0.8, 0.8), 0, randf_range(-0.8, 0.8)), randf_range(1.6, 2.6), 0.9, 1.2, dv, Vector3.ZERO, KatonLib.PAL_FIRE, 3, 1.2)
	KatonLib.scorch(pj, q, 2.6, 6.0)


# ================================================================== 10) Sanmai no Shinka: üç ateş halkası
## Samādhi gerçek ateşi: ayaktan başlayan tutuşma bedene tırmanır; bel, göğüs ve baş hizasında üç ateş halkası zıt yönlerde döner,
## ellerde ve omuzlarda sürekli yalayan diller, başın üstünde beyaz-altın tepe alevi; 12 sn sonra aşağıdan söner.
static func sanmai_no_shinka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g10.gd").sanmai(pj, c, t)


# ================================================================== 11) Enshin Bakuha: alev çekirdeği patlaması
## Hedefin altında toprak kızarır: kızgın damarlar merkeze akar, küçük taşlar zıplar, ısı dalgası titrer; ardından yerden dik bir
## alev gayzeri fışkırır, kızgın kaya parçaları savrulur, çevrede yanan zemin kalır.
static func katon_enshin_bakuha(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g6.gd").enshin_bakuha(pj, c, t)


## Gayzer: dar tabandan yukarı fışkıran uzun dil demeti, tepede açılan kütle, savrulan kızgın kayalar, yanan zemin
static func _geyser(pj: PathJutsu, at: Vector3) -> void:
	# yerden fışkıran alev sütunu: dar tabandan hızla yükselen, tepede açılan opak alev topakları (dev dik alev kartları
	# düz 2D görüntü veriyordu, kullanıcı 2026-11-24), tabanda Storm patlaması, savrulan kızgın kayalar
	KatonLib.fireball_impact(pj, at + Vector3.UP * 0.8, 2.2, KatonLib.PAL_FIRE)
	pj.every(0.7, 0.03, func(i, _k):
		var hmax = minf(11.0, (i + 1) * 0.03 * 40.0)
		for q in 5:
			var u = randf()
			var sz = lerpf(0.9, 2.2, u)
			var p = at + Vector3(randf_range(-0.6, 0.6) * sz, u * hmax, randf_range(-0.6, 0.6) * sz)
			KatonLib.fire_puff(pj, p, sz * 0.45, sz, 0.45, Vector3.UP * 14.0, KatonLib.PAL_FIRE, 1.15, 0.6), func():
		KatonLib.fire_burst(pj, at + Vector3.UP * 11.0, 1.8, 4.2, 1.2, 12, KatonLib.PAL_FIRE)
		KatonLib.storm_smoke(pj, at + Vector3.UP * 12.5, 2.6, 1.4, KatonLib.PAL_FIRE))
	for k in 14:
		var a = randf() * TAU
		var v = Vector3(cos(a) * randf_range(2.0, 6.0), randf_range(8.0, 14.0), sin(a) * randf_range(2.0, 6.0))
		KatonLib.toss(pj, _rock(randf_range(0.3, 0.6)), at + Vector3.UP * 0.5, v, 1.8, 16.0)
	KatonLib.embers(pj, at + Vector3.UP * 2.0, 50, 1.0, KatonLib.PAL_FIRE, {"dir": Vector3.UP, "vmin": 6.0, "vmax": 14.0, "spread": 35.0, "life": 1.5})
	KatonLib.burn_patch(pj, at, 4.5, 5.0, KatonLib.PAL_FIRE, 0.14, 1.6)
	KatonLib.scorch(pj, at, 6.0, 18.0, 1.0)
	KatonLib.light(pj, at + Vector3.UP * 3.0, FIRE_L, 12.0, 22.0, 0.8)


# ================================================================== 12) Gōkakyū: büyük ateş topu
## Görünüş: KatonGokakyu (Blender'dan kare kare akan alev gövdesi + iç içe alev katmanları). Ağızdan ince kama çıkar, önünde
## sarı çekirdekli dev top şişer, arkasında alev kuyruğu bırakarak uçar, altındaki yeri tutuşturur; çarpınca yerden yelpaze
## gibi açılan alev dilleri yükselir, lif lif yırtılıp söner, yerde küçük alevler ve kavruk iz kalır.
static func katon_goukakyuu(js, c: Node3D, t: Node3D) -> void:
	var m = js._mult(c) * js._elem_bonus(c, "katon")
	var dir = js._aim(c, t)
	var start = js._mouth(c) + dir * 0.9
	var sc = js.get_tree().current_scene
	Sfx.play("fire", start, 0.8, 1.4)
	# --- oynanış (Jutsu.j_katon_goukakyuu'dan birebir)
	var pr = Projectile.new()
	pr.shooter = c
	pr.vel = dir * 1.5
	pr.radius = 1.7
	pr.life = 3.6
	pr.info = {"dmg": 26.0 * m, "element": "katon", "knock": 14.0, "launch": 6.0, "kind": "heavy", "hitstop": 0.09, "burn": 3.0}
	var g: float = pr.epic
	var R = 1.6 * g   # topun görünen yarıçapı (≈ zemin üstü yüksekliği)
	pr.yog = 1.0
	pr.radius = maxf(1.7, R * 0.95)   # vuruş alanı görünen topla büyür (yoğrulan dev top kuklanın üstünden geçiyordu)
	var top = KatonGokakyu.top_kur(R)
	pr.add_child(top)
	pr.add_child(KatonGokakyu.isik_kur(5.0, 18.0 * g))
	# nefes: ağza bağlı kalır, topu besler, sonunda kopup topa koşar
	var nefes = KatonGokakyu.nefes_kur(R)
	sc.add_child(nefes)
	nefes.global_position = js._mouth(c)
	nefes.look_at(nefes.global_position + dir, Vector3.UP if absf(dir.y) < 0.95 else Vector3.RIGHT)
	var st = {"age": 0.0, "scar": 0.0, "n": 0, "yol": 0.0}
	pr.on_tick = func(p: Projectile, dt: float) -> void:
		st["age"] += dt
		if st["age"] < 0.22:   # kısa şişme (eskiden 0.7 sn ağızda bekliyordu)
			p.vel = dir * 3.0
		else:
			p.vel = p.vel.move_toward(dir * 30.0, dt * 80.0)
		# top yerin üstünde aksın (merkez görsel yarıçap kadar yukarıda)
		var gy = Game.jutsu_floor_at(p.global_position).y
		p.global_position.y = lerpf(p.global_position.y, gy + 1.6 * g, minf(1.0, dt * 3.0))
		if p.global_position.y - gy > R * 1.6:
			return   # yüksekten uçuyor: yere değmez
		var gp0 = Vector3(p.global_position.x, gy, p.global_position.z)
		st["scar"] -= dt
		if st["scar"] <= 0.0 and st["age"] > 0.3:
			st["scar"] = 0.12
			_crack_zone(gp0, 2.6 * g, 6.0)
		st["yol"] += p.vel.length() * dt
		if st["yol"] > R * 0.55 and st["age"] > 0.15:   # altındaki yer tutuşur: kısa ömürlü alevler + her ikincide kavruk iz
			st["yol"] = 0.0
			st["n"] = int(st["n"]) + 1
			var yan = KatonLib.side_of(p.vel) * randf_range(-0.45, 0.45) * R
			var k = KatonGokakyu.kalan_kur(randf_range(0.22, 0.38) * R, randf_range(0.5, 1.0))
			sc.add_child(k)
			k.global_position = Game.jutsu_floor_at(gp0 + yan + Vector3.UP * 0.5)
			if int(st["n"]) % 2 == 0:
				var y = KatonGokakyu.yanik_kur(R * 0.62, 5.0, 0.7)
				sc.add_child(y)
				y.global_position = gp0
	pr.on_hit = func(pos: Vector3, _tg: Node3D) -> void:
		var ge = pr.epic
		var hl: Array = pr.hit_list
		# değdiği an patlar (kullanıcı: geç patlıyordu)
		var eng = KatonGokakyu.patlama_kur(R)
		sc.add_child(eng)
		var gp = Game.jutsu_floor_at(pos)
		var yerde: bool = pos.y - gp.y < R * 1.7
		eng.global_position = Vector3(pos.x, gp.y + R, pos.z) if yerde else pos   # model tabanı yere otursun
		var fd = Vector3(dir.x, 0.0, dir.z)
		if fd.length() > 0.01:
			eng.look_at(eng.global_position + fd.normalized(), Vector3.UP)
		var isik = KatonGokakyu.isik_kur(11.0, 24.0 * ge, 1.5)
		sc.add_child(isik)
		isik.global_position = eng.global_position + Vector3.UP * R * 0.5
		if yerde:
			var iz = KatonGokakyu.yanik_kur(R * 1.7, 14.0)
			sc.add_child(iz)
			iz.global_position = gp
			for i in 8:   # çarpma yerinde birkaç saniye yanmaya devam eden alevler
				var a = i * 2.39996 + randf() * 0.5
				var k = KatonGokakyu.kalan_kur(randf_range(0.20, 0.46) * R, randf_range(1.8, 4.0))
				sc.add_child(k)
				k.global_position = Game.jutsu_floor_at(gp + Vector3(cos(a), 0, sin(a)) * R * randf_range(0.35, 1.5) + Vector3.UP * 0.6)
		var et = eng.create_tween()
		et.tween_interval(0.05)
		et.tween_callback(func():
			_blast_marks(pos, 1.3 * ge)
			_crack_zone(gp, 3.0 * ge * ge)
			if Game.world:
				Game.world.env.add_shake(1.2)
				Game.world.env.screen_flash(0.15)
			Combat.hit_sphere(c, pos, 4.0, {"dmg": 8.0 * m, "element": "katon", "knock": 16.0, "launch": 7.0, "kind": "heavy", "burn": 3.0}, hl))
		var ew = weakref(eng)
		Sfx.play("fire", pos, 0.9, 1.0)
		# içinde yanarken: iki yanma vuruşu (aynı toplam hasar, yayılmış)
		js._ticks(2, 0.35, func(_k):
			if ew.get_ref() != null and is_instance_valid(c):
				Combat.hit_sphere(c, pos, 3.2 * ge, {"dmg": 2.0 * m, "element": "katon", "knock": 0.0, "kind": "light", "burn": 2.0}, []))
	sc.add_child(pr)
	pr.global_position = js._mouth(c) + dir * (R * 1.35 + 1.0)   # top yapanın ÖNÜNDE doğar: yarıçapı yapana değmez (kullanıcı 2026-12-21: büyüyünce oyuncuyu içine alıyordu)


## Dev alev topu (uçan top da, hedefi yutan top da aynı yapı). Gerçek ateş gibi: güneş ışını gibi her yöne dışa fışkıran
## düz alev kartları YOK (kullanıcı 2026-11-24: "güneş gibi pngler var üstünde, modern oyuna uygun değil"). Yerine:
##  · gövde: iç içe kaynayan, kendi içinde dönen 5 alev topağı (karnabahar siluet, tek pürüzsüz balon değil)
##  · yalamalar: yalnız topun üst-arka yüzünden, yukarı ve hareketin tersine akan kısa, gövdeye yapışık diller
const GK_BL_R := 1.75   # modeldeki topun yarıçapı (3.5 m çap)


static func _gk_ball(R: float, dir := Vector3.FORWARD) -> Node3D:
	var ball = Node3D.new()
	var roller = Node3D.new()
	ball.add_child(roller)
	# gövde (Storm 4): sarmal dönen alev çizgili, ışık saçan çekirdekli opak top + siluete kabartı veren birkaç topak +
	# siluetin her yerinden yukarı yalayan alev tacı. Gövde ve taç dönmez (girdap kameraya bakar); topaklar yuvarlanır.
	ball.add_child(KatonLib.fireball_mi(R * 0.88, KatonLib.PAL_FIRE, 1.0, 1.0))
	var cor = KatonLib.corona_mi(R * 0.88, 1.32, KatonLib.PAL_FIRE, 1.0)
	cor.name = "Corona"
	ball.add_child(cor)
	for k in 0:   # siluet tacın kendisinden; ayrı topaklar önde soluk lekeler bırakıyordu
		var off = Vector3(randf_range(-1, 1), randf_range(-0.5, 1), randf_range(-1, 1)).normalized() * R * randf_range(0.42, 0.5)
		roller.add_child(_at(KatonLib.mass_opq(R * randf_range(0.4, 0.5), KatonLib.PAL_FIRE, randf_range(0.8, 0.95), randf_range(1.2, 2.0)), off))
	var back = -dir.normalized() if dir.length() > 0.01 else Vector3.BACK
	back.y = 0.0
	back = back.normalized() if back.length() > 0.01 else Vector3.BACK
	var side = back.cross(Vector3.UP).normalized()
	# yalamalar: az, düzensiz (boy / en / açı / yer farklı) — paralel tüp dizisi (tarak dişi) olmasın
	var n = 0   # ayrı yalama yok: siluet topaklardan (kulak gibi okunuyordu)
	for k in n:
		var u = (float(k) / (n - 1) - 0.5) * 1.6 + randf_range(-0.25, 0.25)
		var pos = (side * u * 0.7 + Vector3.UP * randf_range(0.35, 0.95) + back * randf_range(0.15, 0.8)).normalized() * R * randf_range(0.7, 0.85)
		var tilt = randf_range(-0.45, 0.45)
		var ax = (Vector3.UP * randf_range(0.8, 1.2) + back * randf_range(0.4, 1.1) + side * (u * 0.35 + tilt)).normalized()
		# çubuk kart değil: gövdenin devamı gibi uzamış opak alev topağı
		var lk = KatonLib.mass_opq(1.0, KatonLib.PAL_FIRE, randf_range(0.8, 1.0), randf_range(2.0, 3.0))
		var lh = R * randf_range(0.28, 0.45)
		lk.basis = KatonLib.axis_basis(ax) * Basis.from_scale(Vector3(R * randf_range(0.16, 0.24), lh, R * randf_range(0.16, 0.24)))
		lk.position = pos * 0.92 + ax * lh * 0.3
		ball.add_child(lk)
	ball.add_child(KatonLib.glow_mi(KatonLib.pal_col(KatonLib.PAL_FIRE, 2) * 0.35, R * 1.6))   # hafif hale (opak gövdeyi beyaza boğmasın)
	return ball


static func _at(n: Node3D, p: Vector3) -> Node3D:
	n.position = p
	return n


## Top çarpması: her yöne kabaran dev alev kütlesi, yükselen ikinci kütle, ardından kara kurum; toprak parçaları savrulur
static func _goukakyuu_impact(host: Node, pos: Vector3, ge: float) -> void:
	# Storm 4 sırası (kaynak: _tmp/vs/stfbd, stfbe): ışık patlaması → alev mantarı (yere yayılan + yükselen topaklar) →
	# kurum lekeleri → kömür dumanı; yerden toz halkası, kaya ve kıvılcım, çarpma yerinde yanmaya devam eden küçük alevler
	ge *= 1.3   # kullanıcı 2026-11-24: patlama küçük kalıyordu
	var g = KatonLib.floor_at(pos)
	KatonLib.flash_ball(host, pos, 3.4 * ge, KatonLib.PAL_FIRE)
	KatonLib.glow(host, pos, 6.0 * ge, KatonLib.pal_col(KatonLib.PAL_FIRE, 1), 0.18)
	KatonLib.fire_burst(host, pos, 1.3 * ge, 3.4 * ge, 1.5, 14, KatonLib.PAL_FIRE)
	KatonLib.storm_smoke(host, pos + Vector3.UP * 1.4 * ge, 2.1 * ge, 1.5, KatonLib.PAL_FIRE)
	if pos.y - g.y < 3.0 * ge:
		pass   # toz halkası kaya gibi okunuyordu; doğru malzeme bulunana kadar kapalı (KatonLib.dust_ring)
		for k in 5:   # çarpma yerinde birkaç saniye yanmaya devam eden ateş
			var a = randf() * TAU
			KatonLib.burn_patch(host, g + Vector3(cos(a), 0, sin(a)) * randf_range(0.5, 2.4) * ge, 0.9 * ge, 5.0, KatonLib.PAL_FIRE, 0.12, 1.4)
		KatonLib.scorch(host, g, 4.6 * ge, 20.0)   # geniş kavruk iz, uzun kalır
		KatonLib.scorch(host, g, 2.4 * ge, 14.0, 1.0)   # ortada çatlak kızgın damarlı krater
	for k in 18:
		var a = randf() * TAU
		var v = Vector3(cos(a) * randf_range(3.0, 7.0), randf_range(5.0, 10.0), sin(a) * randf_range(3.0, 7.0)) * sqrt(ge)
		KatonLib.toss(host, _rock(randf_range(0.15, 0.35), randf() < 0.3), g + Vector3.UP * 0.4, v, 1.4)
	KatonLib.embers(host, pos, 80, 1.5 * ge, KatonLib.PAL_FIRE, {"vmin": 5.0, "vmax": 14.0, "spread": 130.0, "life": 1.8, "size": 0.14})
	KatonLib.light(host, pos, FIRE_L, 14.0, 26.0 * ge, 0.8)


# ================================================================== 13) Haisekishō: yanan kül bulutu
## Anime (Sarutobi): ağızdan gri, topak topak kül bulutu üflenir; içindekiler görüşünü kaybeder, kül içinde gizli kor benekleri
## parıldar. Kullanıcı dişlerini çakınca kıvılcım bir alev fitili gibi bulutun içinden koşar — her topak sırayla tutuşup patlar.
static func sarutobi_haisekisho(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g6.gd").haisekisho(pj, c, t)


## Kül topağı tutuşması: topak gürültü eşiğiyle ateşe döner ve şişer, içinden alev kütlesi patlar, diller ve kor saçılır
static func _ash_ignite(pj: PathJutsu, p: Vector3, cl: Array) -> void:
	for mi in cl:
		if is_instance_valid(mi):
			var tw = mi.create_tween().set_parallel()
			tw.tween_method(KatonLib.pf(mi, "ignite"), 0.0, 1.0, 0.18)
			tw.tween_property(mi, "scale", mi.scale * 1.5, 0.25).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			tw.chain().tween_method(KatonLib.pf(mi, "fade"), 1.0, 0.0, 0.3)
			tw.chain().tween_callback(mi.queue_free)
	KatonLib.mass(pj, p, 0.5, 2.3, 0.5, Vector3.UP * 1.2, KatonLib.PAL_FIRE, 1.45, 2.0)
	for k in 6:
		var dv = Vector3(randf_range(-1, 1), randf_range(-0.2, 1.0), randf_range(-1, 1)).normalized()
		KatonLib.tongue(pj, p, randf_range(1.4, 2.2), 0.9, 0.4, dv, dv * 4.0, KatonLib.PAL_FIRE, 4)
	KatonLib.embers(pj, p, 16, 0.8, KatonLib.PAL_FIRE, {"vmin": 2.0, "vmax": 7.0, "spread": 150.0, "life": 0.9})
	KatonLib.light(pj, p, FIRE_L, 5.0, 9.0, 0.35)
	KatonLib.ash_puff(pj, p + Vector3.UP * 1.0, 0.6, 1.6, 1.4, Vector3.UP * 1.5, 0.8)
	var g = KatonLib.floor_at(p)
	if p.y - g.y < 3.0:
		KatonLib.scorch(pj, g, 1.6, 5.0)


# ================================================================== 14) Byōen Hōka: kedi alevi kükremesi
## Anime (Nibi gücü): kullanıcının üstünde mavi alevden dev kedi başı belirir — sivri kulaklar, kara çizgiler, iki renk göz,
## sivri dişli açık ağız; ağzından art arda turuncu ateş topları kükreyerek fırlar. İsabette turuncu çekirdek, mavi alev saçağı.
static func byoen_hoka(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	# kanon: Yugito, Matatabi'ye tam dönüşmüşken canavarın ağzından dev ateş topu → İki Kuyruk'un dev hâl saldırısı (BijuuArts)
	var md = c.combat.modes if "combat" in c and c.combat and c.combat.modes else null
	var cl = md.cloak if md else null
	if cl == null or cl.level < 6 or not is_instance_valid(cl.rig):
		return   # yalnız tam dönüşümde (begin_cast zaten engeller)
	var tt = pj.tg(c, t, 60.0)
	var from: Vector3 = cl.rig.mouth_pos()
	var aim = tt.global_position + Vector3.UP * 1.0 if tt else from + c.face_dir() * 40.0
	BijuuArts.use(c, "matatabi", "byoen_hoka", {"s": cl._scale(), "dmg": (30.0 + cl.level * 8.0) * Stats.jutsu_mult(Game.profile) * 1.3, "from": from, "aim": aim})


# ================================================================== 15) Dai Endan: kurbağa yağıyla büyük alev
## Anime (bilge kurbağalar): omuzlardaki kurbağalar kalın sarı-kahve yağ kusar; yağ kavis çizip yere döker, parlak yağ gölü oluşur.
## Kullanıcı alevi üfleyince alev yağ akıntısı boyunca geriye ve ileriye koşar, kalın, ağır, isli yağlı alev seline döner;
## yağ gölü uzun süre yanar, tepesinden kara is yükselir.
static func katon_dai_endan(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	preload("res://scripts/combat/fx/katon_g1.gd").dai_endan(pj, c, t)


## Yağ malzemesi (yalnız bu teknik): koyu kehribar gövde, akan parlak sarı damarlar, kalın koyu kenar
static func _oil_mat() -> ShaderMaterial:
	if _cache.has("oil"):
		return _cache["oil"]
	var sh = Shader.new()
	sh.code = Game.sh("""
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque, shadows_disabled;

instance uniform float fade = 1.0;

float oh(vec2 p) { uvec2 krm_q = floatBitsToUint(p); uint krm_h = (krm_q.x * 1597334677u) ^ ((krm_q.y ^ (krm_q.y >> 15u)) * 3812015801u); krm_h = (krm_h ^ (krm_h >> 15u)) * 2246822519u; krm_h = (krm_h ^ (krm_h >> 13u)) * 3266489917u; krm_h ^= krm_h >> 16u; return float(krm_h >> 8u) / 16777216.0; }

float on(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(oh(i), oh(i + vec2(1.0, 0.0)), f.x), mix(oh(i + vec2(0.0, 1.0)), oh(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	float fv = abs(dot(NORMAL, VIEW));
	float n = on(UV * vec2(8.0, 3.0) + vec2(-TIME * 1.6, 0.0));
	vec3 col = vec3(0.5, 0.34, 0.08);
	if (n > 0.55) {
		col = vec3(0.78, 0.6, 0.2);
	}
	if (n > 0.8) {
		col = vec3(0.98, 0.86, 0.45);
	}
	if (fv < 0.3) {
		col = vec3(0.22, 0.14, 0.04);
	}
	ALBEDO = pow(col, vec3(2.2));
	ALPHA = fade;
}
""")
	var m = ShaderMaterial.new()
	m.shader = sh
	_cache["oil"] = m
	return m


## Omuzdan dökülen kalın yağ kavisi: baştan ileri akan tüp şerit + uçuşan yağ damlaları
static func _oil_stream(pj: PathJutsu, pts: PackedVector3Array) -> void:
	var wid = PackedFloat32Array()
	for i in pts.size():
		wid.append(1.0 - float(i) / pts.size() * 0.3)
	var mi = MeshInstance3D.new()
	mi.mesh = KatonLib.strip(pts, 0.16, Vector3.ZERO, true, wid)
	mi.material_override = _oil_mat()
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	KatonLib.put(pj, mi, Vector3.ZERO)
	mi.set_instance_shader_parameter("fade", 1.0)
	var tw = mi.create_tween()
	tw.tween_interval(0.85)
	tw.tween_method(KatonLib.pf(mi, "fade"), 1.0, 0.0, 0.3)
	tw.tween_callback(mi.queue_free)
	for k in 6:
		var i = randi_range(2, pts.size() - 2)
		var drop = MeshInstance3D.new()
		var sm = SphereMesh.new()
		sm.radius = 0.5
		sm.height = 1.0
		sm.radial_segments = 8
		sm.rings = 4
		drop.mesh = sm
		drop.material_override = _oil_mat()
		drop.scale = Vector3.ONE * randf_range(0.1, 0.18)
		drop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var tv = (pts[i + 1] - pts[i - 1]).normalized()
		KatonLib.toss(pj, drop, pts[i], tv * randf_range(3.0, 6.0) + Vector3(randf_range(-1, 1), randf_range(0.5, 2.0), randf_range(-1, 1)), 0.8, 12.0)


## Parlak yağ gölü: yere yayılan yassı diskler, dur sonra solar
static func _oil_pool(pj: PathJutsu, at: Vector3, r: float, dur: float) -> void:
	var root = Node3D.new()
	KatonLib.put(pj, root, at + Vector3.UP * 0.04)
	for k in 4:
		var cy = MeshInstance3D.new()
		var cm = CylinderMesh.new()
		cm.top_radius = 1.0
		cm.bottom_radius = 1.0
		cm.height = 0.02
		cm.radial_segments = 20
		cy.mesh = cm
		cy.material_override = _oil_mat()
		cy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		cy.position = Vector3(randf_range(-1, 1) * r * 0.35, k * 0.005, randf_range(-1, 1) * r * 0.35)
		var rr = r * randf_range(0.45, 0.65)
		cy.scale = Vector3(0.1, 1.0, 0.1)
		root.add_child(cy)
		cy.set_instance_shader_parameter("fade", 1.0)
		var tw = cy.create_tween()
		tw.tween_property(cy, "scale", Vector3(rr, 1.0, rr * randf_range(0.7, 1.0)), 0.4).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		tw.tween_interval(dur)
		tw.tween_method(KatonLib.pf(cy, "fade"), 1.0, 0.0, 0.6)
	KatonLib.kill(pj, dur + 1.2, root)
