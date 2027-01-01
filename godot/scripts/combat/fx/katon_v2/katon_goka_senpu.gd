extends RefCounted
## Katon: Gōka Senpū v2 (Katon rehberi kart 40, palet F): dar ayaklı, yukarı genişleyen uzun alev hortumu.
## Oynanış eskisiyle birebir (katon_g5.goka_senpu): meşguliyet 1.0, hedef 22 m, yer = hedefin ayağı (yoksa 10 m ileri), R 4.2, 3.2 sn;
## her 0.2 sn R*1.1 içindekiler merkeze çekilir (+3 içeri, +2 yukarı) ve 0.22 çarpanlı hafif yanık vuruşu alır (savurma 1, yanma 1);
## KatonFXB._crack_zone(5), sarsıntı 0.9, ateş + rüzgâr sesi.
## Görsel: plan/blender/katon/v2/katon_goka_senpu.py → data/fx_katon_goka_senpu.bin. Önce taban halkası zemine oturur, hortum aşağıdan
## yukarı açılır (altta sık sargı, üstte geniş, ortada ince boşluk); tepe dilleri merkezden kaçar. Son 0.6 sn tepe rüzgârla sökülür
## (gölgelendiricide uçtan köke erime + kopan parçalar savrulur), tabandaki dönüş en son durur. Sarmal yanık izi.

const ID := "katon_goka_senpu"
const BOYA := {
	"hortum": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.6, 4), "kontrast": 2.0, "yirt": 0.6, "delik": 0.14, "kontur": 0.15}],
	"taban": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(3, 4), "kontrast": 1.8, "yirt": 0.5, "delik": 0.08, "kontur": 0.13}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan Gōkakyū hareketi yerine kendi 60 kare/sn klibi), 1.0 sn sonrası
const PANIM := {"base": "breath", "bl": "k_katon_goka_senpu", "pre": 0.7, "post": 1.0, "kendi": true}
const OLC := 1.0   # model 14 m boy, tepe yarıçapı ~5 m (oyunda vuruş R 4.2 tabanda; huni yukarı açılır)


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 22.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	var R = 4.2
	var dur = 3.2
	_gorsel(pj, v, at, dur)
	# --- oynanış (eski kayıttan birebir: 3.2 sn, R 4.2; çekme + kaldırma + hafif yanık hasarı)
	pj.every(dur, 0.05, func(_i, _k):
		var c_l0: Node3D = __cw.get_ref()
		if _i % 4 == 0:
			for e in pj.enemies_near(c_l0, at, R * 1.1):
				if not (is_instance_valid(e) and not e.is_dead()):
					continue
				var to = at - e.global_position
				to.y = 0
				if "velocity" in e:
					e.velocity += to.normalized() * 3.0 + Vector3.UP * 2.0
				e.take_hit(pj.inf(c_l0, ID, 0.22, {"knock": 1.0, "kind": "light", "element": "katon", "burn": 1.0})), Callable())
	LazyFx.g("KatonFXB")._crack_zone(at, 5.0)
	pj.shake(0.9)
	Sfx.play("fire", at, 0.5)
	Sfx.play("wind", at, 0.6)


static func _gorsel(pj, v: Dictionary, at: Vector3, dur: float) -> void:
	var F := _boya("hortum")
	var uzak := O.kamera_uzak(at + Vector3.UP * 6.0)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var gov := Node3D.new()   # hortum + tepe: birlikte döner
	kok.add_child(gov)
	var hortum := O.mi(v, "hortum", F, {"dalga": 0.12, "salinim": 0.35, "akis": 2.0})
	gov.add_child(hortum)
	var ust := O.mi(v, "ust", F, {"dalga": 0.08, "salinim": 0.5, "akis": 2.4})
	gov.add_child(ust)
	var tab := O.mi(v, "taban", _boya("taban"), {"dalga": 0.05, "salinim": 0.1, "akis": 3.0, "ton_kay": 0.1})
	kok.add_child(tab)
	var kr: GPUParticles3D = null
	if uzak < 50.0:
		kr = O.kor(40 if uzak < 25.0 else 16, 2.0, Vector3.UP, 25.0, 5.0, 12.0)
		(kr.process_material as ParticleProcessMaterial).gravity = Vector3(0, 4.0, 0)
		kr.lifetime = 1.4
		kr.position = Vector3.UP * 1.0
		kok.add_child(kr)
	var l := O.isik(kok, 7.0, 22.0)
	if l:
		l.position = Vector3.UP * 5.0
	if uzak < 25.0:
		var isi := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(9.0, 15.0)
		isi.mesh = q
		isi.material_override = O.isi_mat()
		isi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		isi.position = Vector3.UP * 7.0
		kok.add_child(isi)
	var st := {"kop": false, "tab_don": 0.0}
	var son0 := dur - 0.6
	O.surec(kok, dur + 0.5, func(x: float):
		# 0-0.2 taban oturur; 0.1-0.55 hortum aşağıdan yukarı açılır (boy önce, genişlik sonra)
		var taban := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 3.0)
		var boy := clampf((x - 0.1) / 0.45, 0.0, 1.0)
		boy = boy * boy * (3.0 - 2.0 * boy)
		var gen := clampf((x - 0.2) / 0.4, 0.0, 1.0)
		gov.scale = Vector3(0.25 + 0.75 * gen, maxf(0.02, boy), 0.25 + 0.75 * gen) * OLC
		gov.rotation.y -= 7.0 / 60.0
		# tepe rüzgârla sökülür (uçtan köke erime), sonra taban yavaşlar ve en son söner
		var sok := clampf((x - son0) / 0.6, 0.0, 1.0)
		hortum.set_instance_shader_parameter("sonum", sok * 0.95)
		ust.set_instance_shader_parameter("sonum", clampf(sok * 1.6, 0.0, 1.0))
		ust.set_instance_shader_parameter("kivir", -1.5 * sok)
		gov.position.x = sok * sok * 1.5   # rüzgâr tepeyi yana iter
		hortum.set_instance_shader_parameter("isi", 1.0 - 0.4 * sok)
		var tson := clampf((x - dur) / 0.45, 0.0, 1.0)
		st["tab_don"] = lerpf(9.0, 0.0, tson)
		tab.rotation.y -= float(st["tab_don"]) / 60.0
		tab.scale = Vector3(taban, taban, taban) * 1.4 * OLC
		tab.set_instance_shader_parameter("sonum", tson)
		if l:
			l.light_energy = 7.0 * taban * (1.0 - 0.7 * sok) * (1.0 - tson)
		if kr and x > son0:
			kr.emitting = false
		if x > son0 and not st["kop"]:
			st["kop"] = true
			if uzak < 45.0:
				_kopan(v, kok.global_position, 7 if uzak < 25.0 else 3))
	# sarmal yanık izi (eski iz 12.6 m, 7 sn)
	var yer := Game.terrain_height(at.x, at.z)
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v["t"] as Dictionary).get("iz")
	dc.size = Vector3(12.6, 3.0, 12.6)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = Vector3(at.x, yer + 0.6, at.z)
	dc.rotation.y = randf() * TAU
	dc.modulate.a = 0.0
	var tw := dc.create_tween()
	tw.tween_property(dc, "modulate:a", 1.0, 1.5)
	tw.tween_interval(5.5)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)


## Tepeden kopan kıvrık parçalar: rüzgâr yönüne savrulur, döner, kesik kenarla erir
static func _kopan(v: Dictionary, at: Vector3, adet: int) -> void:
	var F := _boya("hortum")
	var ruz := Vector3(1, 0, randf_range(-0.3, 0.3)).normalized()
	for i in adet:
		var p := O.mi(v, "parca", F, {"dalga": 0.04, "salinim": 0.15, "akis": 3.0})
		O.sahne().add_child(p)
		var a := randf() * TAU
		var p0 := at + Vector3(cos(a) * 4.0, randf_range(10.0, 13.5), sin(a) * 4.0)
		var hiz := (Vector3(cos(a), 0.2, sin(a)) * 3.0 + ruz * 6.0) * randf_range(0.8, 1.2)
		var don := Vector3(randf_range(-4, 4), randf_range(-4, 4), 0)
		p.global_position = p0
		p.scale = Vector3.ONE * randf_range(1.0, 1.6)
		p.look_at(p0 + hiz, Vector3.UP)
		O.surec(p, 0.8, func(x: float):
			p.global_position = p0 + hiz * x + Vector3.UP * 1.5 * x
			p.rotation += don / 60.0
			p.set_instance_shader_parameter("isi", 1.0 - x)
			p.set_instance_shader_parameter("sonum", clampf(x / 0.8, 0.0, 1.0)))
