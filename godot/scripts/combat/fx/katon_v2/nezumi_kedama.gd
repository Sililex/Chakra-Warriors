extends RefCounted
## Nezumi Kedama v2 (Katon rehberi kart 27): ince kuyruklu, fare gibi seken küçük mavi ateş taneleri. Palet M.
## Oynanış eskisiyle birebir (katon_g10.nezumi + KatonFXA._bolt): meşguliyet 0.8, hedef menzili 24, ağızdan 0 / 0.14 / 0.28 sn'de üç tane;
## her tane hız 30, ömür 1.6, yarıçap 0.35 + boy * 0.4 (boy 0.5 * sc + 0.1), hasar [0.25, 0.14, 0.08], knock 8 * 0.6 * sc, burn 1.5;
## 9 (+3 * kuşak) kare sonra yana ikiye bölünür (iki kuşak: 3 → 6 → 12 tane). Çarpma: saç / kumaş savrulması, sarsıntı, patlama sesi.
## Görsel: plan/blender/katon/v2/nezumi_kedama.py → data/fx_nezumi_kedama.bin. Her tane ayrı, kapalı gövde (birbirine yaklaşınca
## şeride birleşmez); tel inceliğinde tek kuyruk başın gerisinden gecikmeli salınır; temasta küçük mavi kıvılcımlar dışa sıçrayıp söner.

const ID := "nezumi_kedama"
const BOYA := {
	"tane": [Vector3(0.012, 0.02, 0.24), Vector3(0.03, 0.28, 1.7), Vector3(0.35, 1.6, 2.6), Vector3(2.4, 3.6, 3.6), {"sik": Vector2(2, 4), "kontrast": 1.4, "yirt": 0.4, "kontur": 0.1}],
	"tel": [Vector3(0.012, 0.02, 0.24), Vector3(0.03, 0.25, 1.5), Vector3(0.2, 1.2, 2.4), Vector3(1.4, 2.9, 3.2), {"sik": Vector2(0.6, 3), "kontrast": 1.0, "yirt": 0.55, "kontur": 0.05}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan Gōkakyū hareketi yerine kendi 60 kare/sn klibi), 0.7 sn toparlanma
const PANIM := {"base": "breath", "bl": "k_nezumi_kedama", "pre": 0.7, "post": 0.7, "kendi": true}
## M: soğuk turkuaz yarıklar, lacivert loblar; beyaz çekirdek kısık
const MAVI := ["CFFBFF", "97F6FF", "3FB6F5", "167DEB", "1F45B8", "162890"]
const ISIK := Color(0.35, 0.6, 1.0)


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


## Mühürden sonra (salınımdan önceki son 0.3 sn): ağız köşelerinde sırayla kısa soğuk parlamalar
static func form(pj, c: Node3D, rt: float) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	for i in 3:
		pj.after(maxf(0.0, rt - 0.3 + i * 0.09), func():
			var c_l0: Node3D = __cw.get_ref()
			if not pj.live(c_l0) or O.kamera_uzak(c_l0.global_position) > 30.0:
				return
			var sd: Vector3 = c_l0.face_dir().cross(Vector3.UP).normalized()
			var p := KA.agiz(pj, c_l0) + sd * (0.06 if i % 2 == 0 else -0.06)
			var f := O.mi(v, "patla", _boya("tane"), {"salinim": 0.0, "dalga": 0.01, "ton_kay": 0.2})
			O.sahne().add_child(f)
			f.global_position = p
			O.surec(f, 0.1, func(x: float):
				f.scale = Vector3.ONE * 0.14 * (1.0 - x / 0.1 * 0.5)
				f.set_instance_shader_parameter("sonum", x / 0.1))
			Sfx.play("fire", p, 2.2, 0.2))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	# --- oynanış (eski kayıttan birebir)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 24.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	for k in 3:
		pj.after(k * 0.14, func():
			var c_l0: Node3D = __cw.get_ref()
			var tt_l0 = __ttw.get_ref()
			if pj.live(c_l0):
				var from = KA.agiz(pj, c_l0)
				_fare(pj, c_l0, tt_l0, from, 0, v))
	Sfx.play("fire", c.global_position, 1.3)


static func _fare(pj, c: Node3D, tt: Node3D, from: Vector3, gen: int, v: Dictionary) -> void:
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var sc = [1.0, 0.75, 0.55][gen]
	var size: float = 0.5 * sc + 0.1
	var impact_s: float = 0.6 * sc
	var mul: float = [0.25, 0.14, 0.08][gen]
	var cnt = {"n": 0, "split": false}
	# --- oynanış (eski KatonFXA._bolt birebir: gecikme 0)
	pj.after(0.0, func():
		var c_l0: Node3D = __cw.get_ref()
		var tt_l0: Node3D = __ttw.get_ref()
		if not pj.live(c_l0):
			return
		var info = {"knock": 8.0 * impact_s, "kind": "heavy", "element": "katon", "hitstop": 0.05}
		info.merge({"burn": 1.5, "kendi_iz": true}, true)
		var pr = pj.shot(c_l0, from, pj.aim_at(c_l0, tt_l0, from), 30.0, _govde(v, sc, gen, O.kamera_uzak(from)), pj.inf(c_l0, ID, mul, info), null, false, 1.6)
		pr.radius = 0.35 + size * 0.4
		var ep = pr.epic
		pr.on_hit = func(p: Vector3, _h: Node3D) -> void:
			_patla(v, p, ep * sc)
			_carpma(pj, p, impact_s, ep)
		pr.on_tick = func(p, _dt: float) -> void:
			var c_l2: Node3D = __cw.get_ref()
			var tt_l2: Node3D = __ttw.get_ref()
			cnt["n"] += 1
			var r: Node3D = p.get_child(0) if p.get_child_count() > 0 else null
			if r and is_instance_valid(r):
				var z: float = absf(sin(cnt["n"] * 0.55))
				r.position.y = z * 0.15 * sc   # zıplayarak koşar
				r.rotation.x = (z - 0.5) * 0.5   # burun sıçrarken kalkar
			if gen < 2 and not cnt["split"] and cnt["n"] >= 9 + gen * 3:
				cnt["split"] = true
				_bolun(v, p.global_position, sc)
				for s2 in 2:
					_fare(pj, c_l2, tt_l2, p.global_position + p.vel.normalized().cross(Vector3.UP) * (s2 * 2 - 1) * 0.5, gen + 1, v))


## Eski çarpma oyun tarafı (KatonFXA._bolt_marks): saç/kumaş savrulması, yanan zemin (kapalı sistem), sarsıntılar, patlama sesi, yarık
static func _carpma(pj, at: Vector3, s: float, ep: float) -> void:
	var b := 1.1 * s * ep
	Dangle.blast(at, 40.0 * b, 6.0 * b)
	var g: Vector3 = Game.jutsu_floor_at(at)
	if at.y - g.y < 3.0 * b:
		GroundFX.add(g + Vector3.UP * 0.12, "burning", 1.2 * b + 0.8, 4.0)
	pj.shake(0.7 * b)
	Sfx.play("boom", at)
	if at.y - g.y < 2.5 and 3.0 * s * ep >= 1.5:
		GroundFX.add(g, "cracked", 3.0 * s * ep * 0.6, 5.0)
	pj.shake(0.25 + 0.25 * s)


## Tane gövdesi (-Z ileri): sivri burunlu mavi gövde + tel kuyruk; ilk kuşakta soğuk ışık
static func _govde(v: Dictionary, sc: float, gen: int, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var r := Node3D.new()
	kok.add_child(r)
	var M := _boya("tane")
	var g := O.mi(v, "govde", M, {"dalga": 0.015, "salinim": 0.02, "akis": 5.0, "ton_kay": 0.05})
	r.add_child(g)
	if uzak < 40.0:
		var ky := O.mi(v, "kuyruk", _boya("tel"), {"dalga": 0.0, "salinim": 0.16, "akis": 4.0})   # uç gecikmeli savrulur (kök sakin)
		r.add_child(ky)
	r.scale = Vector3.ONE * sc
	if gen == 0 and uzak < 30.0:
		O.isik(r, 1.6, 5.0, ISIK)
	return kok


## Bölünme anı: küçük soğuk parlama
static func _bolun(v: Dictionary, p: Vector3, sc: float) -> void:
	if O.kamera_uzak(p) > 35.0:
		return
	var f := O.mi(v, "patla", _boya("tane"), {"salinim": 0.02, "ton_kay": 0.2})
	O.sahne().add_child(f)
	f.global_position = p
	O.surec(f, 0.14, func(x: float):
		f.scale = Vector3.ONE * 0.45 * sc * (0.4 + x / 0.14)
		f.set_instance_shader_parameter("sonum", x / 0.14))
	Sfx.play("fire", p, 2.4, 0.25)   # tiz çıt


## Temas: küçük mavi patlama + dışa sıçrayıp hemen sönen kıvılcımlar + kısa ışık; yerde küçük koyu iz
static func _patla(v: Dictionary, p: Vector3, s: float) -> void:
	s = clampf(s, 0.3, 1.5)
	var uzak := O.kamera_uzak(p)
	var f := O.mi(v, "patla", _boya("tane"), {"salinim": 0.04, "dalga": 0.02, "ton_kay": 0.3})
	O.sahne().add_child(f)
	f.global_position = p
	f.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	var l := O.isik(f, 3.0, 6.0, ISIK)
	O.surec(f, 0.3, func(x: float):
		var u := x / 0.3
		f.scale = Vector3.ONE * 1.3 * s * (0.35 + 0.65 * (1.0 - pow(1.0 - minf(1.0, u * 2.5), 2.0)))
		f.set_instance_shader_parameter("ton_kay", 0.3 * (1.0 - u))
		f.set_instance_shader_parameter("sonum", clampf((u - 0.35) / 0.65, 0.0, 1.0))
		if l:
			l.light_energy = 3.0 * (1.0 - u))
	if uzak < 40.0:
		var k := O.kor(10 if uzak < 15.0 else 4, 0.1, Vector3.UP, 90.0, 3.0, 7.0, true, true)
		var pm := k.process_material as ParticleProcessMaterial
		var gr := Gradient.new()
		gr.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
		gr.colors = PackedColorArray([Color("CFFBFF"), Color("3FB6F5"), Color("162890")])
		var gt := GradientTexture1D.new()
		gt.gradient = gr
		pm.color_ramp = gt
		pm.gravity = Vector3(0, -5.0, 0)
		k.lifetime = 0.3
		O.sahne().add_child(k)
		k.global_position = p
		k.get_tree().create_timer(0.6).timeout.connect(k.queue_free)
	var g: Vector3 = Game.jutsu_floor_at(p)
	if p.y - g.y < 1.5 and not WaterWaves.ground_on_water(g, 1.0, "fire"):
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("iz")
		dc.size = Vector3(2.0 * s, 2.0, 2.0 * s)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = g + Vector3.UP * 0.3
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(2.0)
		tw.tween_property(dc, "modulate:a", 0.0, 1.0)
		tw.tween_callback(dc.queue_free)
	Sfx.play("fire", p, 1.9, 0.5)
