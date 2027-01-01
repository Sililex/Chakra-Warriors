extends RefCounted
## Katon: Gōenka v2 (Katon rehberi kart 38, palet F): geniş aralıklarla ilerleyen ağır ateş toplarından bir salvo.
## Oynanış eskisiyle birebir (katon_g3.goenka + KatonFXA._bolt): meşguliyet 1.0, hedef 26 m, 8 top k*0.08 sn arayla, ağızdan
## yana (k-3.5)*0.45*0.3 m ve tek sıralar 0.15 m yukarıdan; her top 0.04 sn sonra çıkar: hız 28, çarpan 0.35, savurma 8*0.9, ağır,
## donma 0.05, yanma 2.0, ömür 1.6, yarıçap 0.35 + 1.1*0.4; çarpma oyun tarafı KatonFXA._bolt_marks (sarsıntı, sallanan parçalar).
## Görsel: plan/blender/katon/v2/katon_goenka.py → data/fx_katon_goenka.bin. Bütün toplar EŞİT ağırlıkta (küçülen seri yok): yuvarlak alın,
## ağır kabuk, her topta farklı açıya yatmış tek taraflı taç, kısa kalın kuyruk. Çarpma: ayrı merkezlerde yükselen geniş basık kubbe,
## tabanda dışa yatan etek dilleri; örtüşen is bulutları tek katman (yakında yeni is doğmaz); geniş yuvarlak yanık izi.

const ID := "katon_goenka"
const BOYA := {
	"govde": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.1, 2.8), "kontrast": 1.8, "yirt": 0.55, "kontur": 0.15}],
	"alin": [Vector3(0.45, 0.035, 0.02), Vector3(2, 0.42, 0.02), Vector3(3.2, 1.6, 0.08), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.5, 2.5), "kontrast": 1.1, "yirt": 0.2, "kontur": 0.06}],
	"kubbe": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(2, 4), "kontrast": 2.1, "yirt": 0.6, "delik": 0.12, "kontur": 0.15, "soguma": 0.08}],
	"is": [Vector3(0.05, 0.038, 0.042), Vector3(0.13, 0.095, 0.09), Vector3(0.26, 0.19, 0.15), Vector3(0.42, 0.28, 0.18), {"sik": Vector2(2.4, 6), "kontrast": 1.0, "yirt": 0.7, "delik": 0.26, "kontur": 0.03}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan Gōkakyū hareketi yerine kendi 60 kare/sn klibi), 0.9 sn sonrası
const PANIM := {"base": "breath", "bl": "k_katon_goenka", "pre": 0.7, "post": 0.9, "kendi": true}
const VS := 0.95   # görsel ölçek: top ~1.4 m çaplı (vuruş yarıçapı 0.79)

static var _isler: Array = []   # [konum, zaman] — örtüşen is bulutu tek katman


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 26.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	for k in 8:
		pj.after(k * 0.08, func():
			var c_l0: Node3D = __cw.get_ref()
			var tt_l0 = __ttw.get_ref()
			if pj.live(c_l0):
				var side = c_l0.face_dir().cross(Vector3.UP) * ((k - 3.5) * 0.45)
				var from = KA.agiz(pj, c_l0) + side * 0.3 + Vector3.UP * (0.15 * (k % 2))
				_at(pj, c_l0, v, tt_l0, from, k))
	Sfx.play("fire", c.global_position, 0.7)


## Bir top (eski _bolt oynanışı birebir; görsel ve iz kendi)
static func _at(pj, c: Node3D, v: Dictionary, tt, from: Vector3, k: int) -> void:
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	# davul darbesi: her çıkışta kalın, kısa vuruş
	Sfx.play("hit_heavy", from, 0.5 + 0.03 * (k % 3), 0.45)
	pj.after(0.04, func():
		var c_l0: Node3D = __cw.get_ref()
		var tt_l0 = __ttw.get_ref()
		if not pj.live(c_l0):
			return
		var info := {"knock": 8.0 * 0.9, "kind": "heavy", "element": "katon", "hitstop": 0.05, "burn": 2.0, "kendi_iz": true}
		var uzak := O.kamera_uzak(from)
		var kok := _govde(v, k, uzak)
		var pr = pj.shot(c_l0, from, pj.aim_at(c_l0, tt_l0, from), 28.0, kok, pj.inf(c_l0, ID, 0.35, info), null, false, 1.6)
		pr.radius = 0.35 + 1.1 * 0.4
		var ep: float = pr.epic
		var yas := [0.0]
		var don := randf_range(-0.7, 0.7)
		pr.on_tick = func(_p, dt: float) -> void:
			yas[0] += dt
			_ucus(kok, yas[0], don)
		pr.on_hit = func(at: Vector3, _h: Node3D) -> void:
			_patla(pj, v, at, ep)
			LazyFx.g("KatonFXA")._bolt_marks(pj, at, 0.9, ep))   # eski çarpmanın oyun tarafı birebir


## Top (-Z ileri): alın + kabuk + taç (k'ya göre farklı yatış) + kuyruk; uzakta taç / kuyruk / köz düşer
static func _govde(v: Dictionary, k: int, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	var F := _boya("govde")
	var orta := uzak > 18.0
	var cok := uzak > 45.0
	g.add_child(O.mi(v, "govde", F, {"dalga": 0.05, "salinim": 0.04, "akis": 2.4}))
	g.add_child(O.mi(v, "alin", _boya("alin"), {"dalga": 0.03, "salinim": 0.0, "akis": 3.0, "ton_kay": 0.1}))
	if not cok:
		var tp := Node3D.new()
		tp.name = "tp"
		tp.rotation.z = deg_to_rad(fmod(k * 137.5, 360.0) - 180.0) * 0.55   # her topun tacı farklı açıya yatık
		tp.add_child(O.mi(v, "tac", F, {"dalga": 0.04, "salinim": 0.12, "akis": 2.8}))
		g.add_child(tp)
		if not orta:
			if k % 2 == 0:   # 8 top 6.000 üçgeni paylaşır: kuyruk çift sıradakilerde
				g.add_child(O.mi(v, "kuyruk", F, {"dalga": 0.05, "salinim": 0.2, "akis": 3.4}))
			var kr := O.kor(8, 0.5, Vector3(0, 0.3, 1), 35.0, 1.5, 4.0)
			kr.position = Vector3(0, 0.2, 0.8)
			kok.add_child(kr)
	if k == 0 and not orta:
		var isi := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(2.6, 2.4)
		isi.mesh = q
		isi.material_override = O.isi_mat()
		isi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		isi.position = Vector3(0, 0.4, 1.2)
		kok.add_child(isi)
	if k % 2 == 0 and not cok:
		var l := O.isik(kok, 2.4, 7.0)
		if l:
			l.position = Vector3(0, 0.3, 0.2)
	g.scale = Vector3(0.35, 0.35, 1.6) * VS
	return kok


## Ağızdan çıkış 0.1 sn: dar → tam yuvarlak; sonra taç kendi yatışında yavaş döner, alın hafifçe nefes alır
static func _ucus(kok: Node3D, t: float, don: float) -> void:
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var sc := Vector3.ONE
	if t < 0.1:
		var u := t / 0.1
		u = u * u * (3.0 - 2.0 * u)
		sc = Vector3(0.35, 0.35, 1.6).lerp(Vector3.ONE, u)
	g.scale = sc * VS * (1.0 + 0.04 * sin(t * 17.0))
	var tp: Node3D = g.get_node_or_null("tp")
	if tp:
		tp.rotation.z += don / 60.0


## Çarpma: geniş basık kubbe yükselir (0-0.14 sn), etek dilleri dışa yatar, 0.3-1.0 sn kesik kenarla söner; tek katman is; yanık izi
static func _patla(pj, v: Dictionary, at: Vector3, ep: float) -> void:
	var s := clampf(0.85 * ep, 0.4, 2.2)
	var F := _boya("govde")
	var yer := Game.terrain_height(at.x, at.z)
	var yerde := at.y - yer < 2.6
	var uzak := O.kamera_uzak(at)
	var p0 := Vector3(at.x, yer, at.z) if yerde else at - Vector3.UP * 0.8
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p0
	kok.rotation.y = randf() * TAU
	var kb := O.mi(v, "kubbe", _boya("kubbe"), {"dalga": 0.07, "salinim": 0.05, "akis": 1.8, "ton_kay": 0.35})
	kok.add_child(kb)
	var et: MeshInstance3D = null
	if uzak < 45.0:
		et = O.mi(v, "etek", _boya("kubbe"), {"dalga": 0.05, "salinim": 0.08, "akis": 2.2})
		kok.add_child(et)
	var l := O.isik(kok, 6.0 * s, 15.0 * s)
	if l:
		l.position = Vector3.UP * 1.0
	O.surec(kok, 1.1, func(x: float):
		var buyu := 1.0 - pow(1.0 - clampf(x / 0.14, 0.0, 1.0), 3.0)
		var yuksel := clampf((x - 0.05) / 0.5, 0.0, 1.0)
		var son := clampf((x - 0.3) / 0.75, 0.0, 1.0)
		# önce yere yayılır, sonra tepe yükselir (geniş ve basık kalır)
		kb.scale = Vector3(1.0 + 0.15 * yuksel, 0.35 + 0.65 * yuksel, 1.0 + 0.15 * yuksel) * maxf(0.05, buyu) * s
		kb.position.y = 0.4 * yuksel * s
		kb.set_instance_shader_parameter("ton_kay", 0.35 * (1.0 - clampf(x / 0.2, 0.0, 1.0)))
		kb.set_instance_shader_parameter("isi", 1.0 - 0.5 * yuksel - 0.3 * son)
		kb.set_instance_shader_parameter("sonum", son * son)
		if et:
			et.scale = Vector3(1.45, 1.0, 1.45) * maxf(0.05, buyu) * s
			et.set_instance_shader_parameter("kivir", 0.3 * yuksel)
			et.set_instance_shader_parameter("sonum", clampf(son * 1.3, 0.0, 1.0))
		if l:
			l.light_energy = 6.0 * s * (1.0 - clampf(x / 0.6, 0.0, 1.0)))
	if uzak < 40.0:
		var kk := O.kor(18 if uzak < 18.0 else 7, 0.6 * s, Vector3.UP, 70.0, 3.0, 9.0, true, true)
		(kk.process_material as ParticleProcessMaterial).gravity = Vector3(0, -3.0, 0)
		O.sahne().add_child(kk)
		kk.global_position = at
		kk.get_tree().create_timer(1.2).timeout.connect(kk.queue_free)
	# is: yakında (3.5 m, 1.2 sn) zaten bir is varsa yenisi doğmaz → örtüşen bulut tek katman
	var simdi := Time.get_ticks_msec() / 1000.0
	_isler = _isler.filter(func(e): return simdi - float(e[1]) < 1.2)
	var bos := true
	for e in _isler:
		if (e[0] as Vector3).distance_to(p0) < 3.5:
			bos = false
			break
	if bos and uzak < 50.0:
		_isler.append([p0, simdi])
		var d := O.mi(v, "is", _boya("is"), {"dalga": 0.04, "salinim": 0.0, "akis": 1.0})
		O.sahne().add_child(d)
		var dp := p0 + Vector3.UP * 1.4 * s
		d.global_position = dp
		d.scale = Vector3.ONE * 0.01
		O.surec(d, 1.4, func(x: float):
			var u := clampf((x - 0.25) / 1.15, 0.0, 1.0)
			d.scale = Vector3.ONE * (0.01 if x < 0.25 else s * 1.1 * (0.6 + 0.6 * u))
			d.global_position = dp + Vector3.UP * (u * 2.0 * s)
			d.set_instance_shader_parameter("sonum", u * u))
	if yerde:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
		dc.size = Vector3(6.6 * s, 2.5, 6.6 * s)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = Vector3(at.x, yer + 0.5, at.z)
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(randf_range(5.0, 7.0))
		tw.tween_property(dc, "modulate:a", 0.0, 2.0)
		tw.tween_callback(dc.queue_free)
	Sfx.play("fire", at, 0.8, 0.5)
