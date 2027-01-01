extends RefCounted
## Senpō: Gokashin'ensen v2 (Katon rehberi kart 29): bir noktadan açılan iri dilimli ateş yelpazesi. Palet F. Bashōsen silahı yok.
## Oynanış eskisiyle birebir (katon_g9.gokashin): meşguliyet 1.2; 0.35 sn'de (yapan yaşıyorsa) hit_zone 18 m / yarım açı 75° / 4 m,
## hasar 2.4 (knock 14, launch 4, burn 5), sarsıntı 0.9. Görsel: plan/blender/katon/v2/senpo_gokashin_ensen.py → data/fx_senpo_gokashin_ensen.bin.
## Ağızdan beş dilim: orta önce uzar, dışlar onu izler (eski sıra 0, ±1, ±2); dilimler arası ince koyu oluk kalır; beşi birlikte etkin
## alanın tamamını (±75°) örter, yüksekten dilimler okunur. Uçlar ayrı ayrı yukarı kıvrılıp geniş dış yayda söner; her dilimin kavruk izi.

const ID := "senpo_gokashin_ensen"
const BOYA := {
	"yaprak": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.9, 4.5), "kontrast": 2.0, "yirt": 0.55, "delik": 0.04, "kontur": 0.18}],
	"kok": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(2, 5), "kontrast": 1.6, "yirt": 0.5, "delik": 0.1, "kontur": 0.12}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan Gōkakyū hareketi yerine kendi 60 kare/sn klibi), 0.9 sn toparlanma
const PANIM := {"base": "breath", "bl": "k_senpo_gokashin_ensen", "pre": 0.7, "post": 0.9, "kendi": true}
const ARALIK := 29.0   # dilimler arası açı (derece): ±58 + dilim yarım genişliği ~10 → etkin ±75°'yi örter


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	# --- oynanış (eski kayıttan birebir)
	pj.busy(c, 1.2)
	var d = pj.fwd(c, t)
	_hazir(pj, c)
	pj.after(0.35, func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0):
			return
		var mo = KA.agiz(pj, c_l0)
		_ac(pj, v, c_l0, mo, d)
		# --- oynanış (eski kayıttan birebir)
		Combat.hit_zone(c_l0, c_l0.global_position, d, 18.0, 75.0, 4.0, pj.inf(c_l0, ID, 2.4, {"knock": 14.0, "launch": 4.0, "kind": "heavy", "element": "katon", "burn": 5.0}))
		pj.shake(0.9))
	Sfx.play("fire", c.global_position, 0.5)


## Çıkıştan önce (0.35 sn): ağızda sıcak parlama, ayak çevresinden ağza tırmanan doğa enerjisi közleri
static func _hazir(pj, c: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var uzak := O.kamera_uzak(c.global_position)
	if uzak > 40.0:
		return
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = KA.agiz(pj, c)
	var l := O.isik(n, 3.0, 6.0)
	var k := O.kor(12 if uzak < 15.0 else 5, 0.6, Vector3.UP, 20.0, 2.5, 4.0)
	(k.process_material as ParticleProcessMaterial).gravity = Vector3(0, 2.0, 0)
	n.add_child(k)
	O.surec(n, 0.45, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		if pj.live(c_l0):
			n.global_position = KA.agiz(pj, c_l0)
			k.global_position = c_l0.global_position + Vector3.UP * 0.2
		if x > 0.33:
			k.emitting = false
		if l:
			l.light_energy = 3.0 * (0.4 + 0.6 * x / 0.45))


## Beş dilim: orta 0, sonra ±1, ±2 (eski sıra ve gecikme 0.03 * |k|); her biri 0.22 sn'de uzar, ~0.5 sn yanar, ucu kıvrılıp söner
static func _ac(pj, v: Dictionary, c: Node3D, mo: Vector3, d: Vector3) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var uzak := O.kamera_uzak(mo + d * 9.0)
	var F := _boya("yaprak")
	for k in [0, -1, 1, -2, 2]:
		var dk: Vector3 = d.rotated(Vector3.UP, deg_to_rad(k * ARALIK))
		var gec := 0.03 * absf(k) + 0.001
		pj.after(gec, func():
			var c_l0: Node3D = __cw.get_ref()
			var kok := Node3D.new()
			O.sahne().add_child(kok)
			kok.global_position = mo
			kok.look_at(mo + dk, Vector3.UP)
			var y := O.mi(v, "yaprak0" if absi(k) < 2 else "yaprak1", F, {"dalga": 0.1, "salinim": 0.18 if uzak < 40.0 else 0.0, "akis": 3.6, "ton_kay": 0.1})
			kok.add_child(y)
			y.scale = Vector3(0.3, 0.6, 0.02)
			var kivir0 := randf_range(0.5, 1.1)
			var t_son := randf_range(0.5, 0.68)   # her uç ayrı zamanda kıvrılır
			O.surec(kok, 1.4, func(x: float):
				var u := clampf(x / (0.22 + 0.04 * absf(k)), 0.0, 1.0)
				var e := 1.0 - pow(1.0 - u, 3.0)
				y.scale = Vector3(0.3 + 0.7 * e, 0.6 + 0.4 * e, maxf(0.02, e))
				var son := clampf((x - t_son) / (1.4 - t_son), 0.0, 1.0)
				y.set_instance_shader_parameter("ton_kay", 0.3 * (1.0 - u) + 0.05)
				y.set_instance_shader_parameter("kivir", kivir0 * son)
				y.set_instance_shader_parameter("isi", 1.0 - 0.65 * son)
				y.set_instance_shader_parameter("sonum", son * son))
			_iz(v, pj, c_l0, mo, dk)
			Sfx.play("fire", mo + dk * 6.0, 0.55 + 0.05 * absf(k), 0.55))   # art arda açılan kalın alev sesleri
	# ağızdaki açılış düğümü
	var kd := O.mi(v, "kok", _boya("kok"), {"dalga": 0.04, "salinim": 0.05, "ton_kay": 0.4})
	O.sahne().add_child(kd)
	kd.global_position = mo
	kd.look_at(mo + d, Vector3.UP)
	O.surec(kd, 0.5, func(x: float):
		kd.scale = Vector3.ONE * (0.6 + 1.0 * clampf(x / 0.1, 0.0, 1.0))
		kd.set_instance_shader_parameter("ton_kay", 0.4 * (1.0 - x / 0.5))
		kd.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.3, 0.0, 1.0)))
	# ışık, ısı, közler (dış yay boyunca)
	var orta := Node3D.new()
	O.sahne().add_child(orta)
	orta.global_position = c.global_position + d * 10.0 + Vector3.UP * 5.0
	var l := O.isik(orta, 9.0, 34.0)
	var isi: MeshInstance3D = null
	if uzak < 25.0:
		isi = MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(1, 1)
		isi.mesh = q
		isi.material_override = O.isi_mat()
		orta.add_child(isi)
		isi.position = Vector3(0, -3.0, 0)
	if uzak < 45.0:
		var kr := O.kor(40 if uzak < 15.0 else 16, 6.0, Vector3.UP, 35.0, 3.0, 9.0)
		(kr.process_material as ParticleProcessMaterial).emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		(kr.process_material as ParticleProcessMaterial).emission_box_extents = Vector3(6, 2, 6)
		orta.add_child(kr)
		kr.position = Vector3(0, -1.0, 0) + d * 4.0
	O.surec(orta, 1.6, func(x: float):
		if l:
			l.light_energy = 9.0 * (1.0 - clampf(x / 1.4, 0.0, 1.0))
		if isi:
			isi.scale = Vector3.ONE * 14.0
			isi.set_instance_shader_parameter("guc", 1.3 * (1.0 - clampf(x / 0.9, 0.0, 1.0)))
		if x > 0.6:
			for ch in orta.get_children():
				if ch is GPUParticles3D:
					ch.emitting = false)


## Dilimin altında uzun, dilim biçimli kavruk iz (eski 4.5 x 13 m, 5 sn) + çim yatar
static func _iz(v: Dictionary, pj, c: Node3D, mo: Vector3, dk: Vector3) -> void:
	var base_y: float = c.global_position.y if is_instance_valid(c) else mo.y - 1.5
	var g: Vector3 = pj.gp(Vector3(mo.x, base_y, mo.z) + dk * 9.5)
	if WaterWaves.ground_on_water(g, 6.0, "fire"):
		var wl := WaterWaves.surface_at(g, 6.0)
		if not is_nan(wl):
			WaterWaves.react(Vector3(g.x, wl, g.z), 3.0, "fire")
		return
	O.YI.ekle(g, 5.0, O.YI.RUZGAR, 0.9, dk, 1.0)
	O.YI.ekle(g, 3.5, O.YI.YANIK, 8.0)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("iz")
	dc.size = Vector3(4.5, 3.0, 15.0)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = g + Vector3.UP * 0.6
	dc.rotation.y = atan2(-dk.x, -dk.z) + PI
	var tw := dc.create_tween()
	tw.tween_interval(3.5)
	tw.tween_property(dc, "modulate:a", 0.0, 1.5)
	tw.tween_callback(dc.queue_free)
