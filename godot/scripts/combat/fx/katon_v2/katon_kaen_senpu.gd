extends RefCounted
## Katon: Kaen Senpū v2 (Katon rehberi kart 41, palet F): kullanıcının bel hizasında hızla süpüren alçak ateş eteği.
## Oynanış eskisiyle birebir (katon_g5.kaen_senpu): meşguliyet 1.4, R 2.8, 1.6 sn kullanıcıyla yürür; her 0.2 sn R*1.1 içindekiler
## merkeze çekilir (+3 içeri, +2 yukarı) ve 0.3 çarpanlı hafif yanık vuruşu alır (savurma 1, yanma 1); 1.5 sn'de kullanıcı canlıysa
## göğüs hizasında 4 m ağır vuruş (çarpan 0.9, savurma 14, kaldırma 5, yanma 2); ateş sesi.
## Görsel: plan/blender/katon/v2/katon_kaen_senpu.py → data/fx_katon_kaen_senpu.bin. İki yassı şerit 180° arayla birbirini kovalar:
## arkadaki uç yere iner, öndeki dış kenarı kaldırır. En yüksek nokta ~1.2 m ve iç yarıçap ~1 m: baş ve omuzlar hiçbir açıdan örtülmez.
## Temas yönüne küçük kıvılcımlar; 1.5 sn'de şeritler dışa açılır (4 m), son yay ayaklara doğru daralarak söner. Ayak çevresinde halka yanık.

const ID := "katon_kaen_senpu"
const BOYA := {
	"serit": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.8, 6), "kontrast": 1.9, "yirt": 0.62, "delik": 0.08, "kontur": 0.14}],
	"kor": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.5, 3), "kontrast": 1.2, "yirt": 0.4, "kontur": 0.08}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const PANIM := {"base": "spin", "bl": "k_katon_kaen_senpu", "pre": 0.35, "post": 0.8}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.4)
	var at = c.global_position
	var R = 2.8
	var dur = 1.6
	var gor := _gorsel(pj, c, v, pj.gp(at))
	var st0 = {"p": pj.gp(at)}
	pj.every(dur, 0.05, func(i, _k):
		var c_l0: Node3D = __cw.get_ref()
		if c_l0 and is_instance_valid(c_l0):
			st0["p"] = pj.gp(c_l0.global_position)
		var base: Vector3 = st0["p"]
		# --- oynanış (eski alev hortumu: merkeze çekme + hafif yakma)
		if i % 4 == 0:
			for e in pj.enemies_near(c_l0, base, R * 1.1):
				var to = base - e.global_position
				to.y = 0
				if "velocity" in e:
					e.velocity += to.normalized() * 3.0 + Vector3.UP * 2.0
				e.take_hit(pj.inf(c_l0, ID, 0.3, {"knock": 1.0, "kind": "light", "element": "katon", "burn": 1.0}))
				_kivilcim(v, base, e.global_position)   # yalnız görsel: temas yönüne kıvılcım
		, func():
			pass)
	pj.after(1.5, func():
		var c_l2: Node3D = __cw.get_ref()
		if pj.live(c_l2):
			gor["son"] = true
			Sfx.play("fire", c_l2.global_position, 1.1, 0.7)
			Sfx.play("whoosh", c_l2.global_position, 0.8, 0.6)
			pj.hit(c_l2, c_l2.global_position + Vector3.UP, 4.0, pj.inf(c_l2, ID, 0.9, {"knock": 14.0, "launch": 5.0, "kind": "heavy", "element": "katon", "burn": 2.0})))
	Sfx.play("fire", at, 0.6)


## İki kovalayan şerit kullanıcıyla yürür; "son" gelince dışa açılıp ayaklara daralır. Döner: durum sözlüğü
static func _gorsel(pj, c: Node3D, v: Dictionary, p0: Vector3) -> Dictionary:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var F := _boya("serit")
	var uzak := O.kamera_uzak(p0)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p0
	var seritler: Array = []
	for i in 2:
		var tut := Node3D.new()
		tut.rotation.y = PI * i
		kok.add_child(tut)
		var s := O.mi(v, "serit", F, {"dalga": 0.06, "salinim": 0.12, "akis": 3.6})
		s.scale = Vector3.ONE * (1.0 - 0.1 * i)
		tut.add_child(s)
		seritler.append(tut)
	var kr: GPUParticles3D = null
	if uzak < 35.0:
		kr = O.kor(16 if uzak < 18.0 else 6, 2.2, Vector3(0, 0.6, 0), 60.0, 1.0, 3.5)
		kr.position = Vector3.UP * 0.6
		kok.add_child(kr)
	var l := O.isik(kok, 4.0, 9.0)
	if l:
		l.position = Vector3.UP * 0.9
	var st := {"son": false, "t_son": -1.0, "hiz": 0.0}
	O.surec(kok, 2.0, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		if pj.live(c_l0):
			kok.global_position = pj.gp(c_l0.global_position)
		var gir := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 3.0)
		st["hiz"] = 11.0 * gir
		var olc := gir
		var yuk := 1.0
		var son := 0.0
		if st["son"] and float(st["t_son"]) < 0.0:
			st["t_son"] = x
		if float(st["t_son"]) >= 0.0:
			var d := x - float(st["t_son"])
			var ac := 1.0 - pow(1.0 - clampf(d / 0.08, 0.0, 1.0), 3.0)   # 4 m'ye açılır (vuruş yarıçapı)
			var dar := clampf((d - 0.08) / 0.32, 0.0, 1.0)              # ayaklara daralır
			olc = lerpf(1.0, 1.45, ac) * (1.0 - 0.85 * dar * dar)
			yuk = 1.0 - 0.8 * dar
			son = dar
			st["hiz"] = 11.0 + 8.0 * ac
		elif x > 1.75:
			son = clampf((x - 1.75) / 0.25, 0.0, 1.0)   # kullanıcı düştüyse sessizce söner
		for tut in seritler:
			(tut as Node3D).rotation.y -= float(st["hiz"]) / 60.0
			(tut as Node3D).scale = Vector3(olc, olc * yuk, olc)
			var s: MeshInstance3D = (tut as Node3D).get_child(0)
			s.set_instance_shader_parameter("sonum", son)
			s.set_instance_shader_parameter("isi", 1.0 - 0.4 * son)
		if kr and son > 0.0:
			kr.emitting = false
		if l:
			l.light_energy = 4.0 * gir * (1.0 - son))
	var yer := Game.terrain_height(p0.x, p0.z)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("iz")
	dc.size = Vector3(2.8 * 2.8, 2.0, 2.8 * 2.8)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = Vector3(p0.x, yer + 0.4, p0.z)
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(1.6 + 3.0)
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)
	return st


## Temas yönünde savrulan küçük kıvılcım dilleri (merkezden hedefe)
static func _kivilcim(v: Dictionary, merkez: Vector3, hedef: Vector3) -> void:
	if O.kamera_uzak(hedef) > 30.0:
		return
	var yon := hedef - merkez
	yon.y = 0.0
	yon = yon.normalized() if yon.length() > 0.05 else Vector3.FORWARD
	var p0 := merkez + yon * 2.2 + Vector3.UP * 0.8
	for i in 3:
		var k := O.mi(v, "kivilcim", _boya("kor"), {"dalga": 0.02, "salinim": 0.05, "akis": 4.0, "ton_kay": 0.2})
		O.sahne().add_child(k)
		var d := (yon + Vector3(randf_range(-0.4, 0.4), randf_range(0.1, 0.6), randf_range(-0.4, 0.4))).normalized()
		k.global_position = p0
		k.look_at(p0 + d, Vector3.UP)
		var hiz := randf_range(4.0, 8.0)
		O.surec(k, 0.3, func(x: float):
			k.global_position = p0 + d * hiz * x + Vector3.DOWN * 3.0 * x * x
			k.set_instance_shader_parameter("sonum", x / 0.3))
