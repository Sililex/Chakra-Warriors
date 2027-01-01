extends RefCounted
## Katon: Karyūdan v2 (Katon rehberi kart 39, palet F): SABİT ejder ağzından atılan ayrı alev çekirdekleri.
## Oynanış eskisiyle birebir (katon_g2.karyudan + KatonFXA._bolt): meşguliyet 1.1, hedef 26 m, baş 1.1 sn ağızda durur ve nişana döner;
## 5 mermi 0.35 + k*0.16 sn'de, her biri 0.04 sn sonra ağızdan: hız 30, çarpan 0.5, savurma 8*1.1, ağır, donma 0.05, yanma 2.0, ömür 1.6,
## yarıçap 0.35 + 1.2*0.4; çarpma oyun tarafı KatonFXA._bolt_marks; kükreme sesi.
## Görsel: plan/blender/katon/v2/katon_karyudan.py → data/fx_katon_karyudan.bin. Baş yerinde kalır (mermiyle uçmaz); her atışta alt çene
## açılıp kapanır, kaşlar gerilir, damak aydınlanır; son atıştan sonra ağızdaki sıcak çizgi soğur. Mermi: iğ çekirdek + burgu diller.
## Çarpma: mermi hedefte ileri doğru üç dilime yarılır; yerdeyse atış yönünde uzun yanık izi.

const ID := "katon_karyudan"
const BOYA := {
	"bas": [Vector3(0.17, 0.008, 0.03), Vector3(1.25, 0.13, 0.018), Vector3(2.5, 0.85, 0.04), Vector3(4.8, 3.5, 0.9), {"sik": Vector2(0.9, 2.4), "kontrast": 1.7, "yirt": 0.4, "kontur": 0.15}],
	"damak": [Vector3(0.9, 0.1, 0.02), Vector3(2.4, 0.7, 0.03), Vector3(3.6, 2.3, 0.25), Vector3(6, 5, 2), {"sik": Vector2(2, 4), "kontrast": 1.0, "yirt": 0.1, "kontur": 0.05}],
	"mermi": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.4, 3.5), "kontrast": 1.6, "yirt": 0.55, "kontur": 0.12}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
const PANIM := {"base": "summon", "bl": "k_katon_karyudan", "pre": 0.45, "post": 0.9}
const BS := 0.8   # baş ölçeği (model 1.25 m)


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.1)
	var tt = pj.tg(c, t, 26.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	_bas(pj, c, v, tt)
	for k in 5:
		pj.after(0.35 + k * 0.16, func():
			var c_l0: Node3D = __cw.get_ref()
			var tt_l0 = __ttw.get_ref()
			if pj.live(c_l0):
				var mouth: Vector3 = KA.agiz(pj, c_l0)
				_at(pj, c_l0, v, tt_l0, mouth, k))
	Sfx.play("roar", KA.agiz(pj, c), 1.1)


## Ejder başı: 1.1 sn ağızda, nişana bakar; 0.12 sn'de belirir, son 0.15 sn kesik kenarla söner.
## Her atış (0.39 + k*0.16): 0.07 sn önce çene açılır, damak aydınlanır, kaşlar gerilir (baş yerinde); 0.12 sn'de kapanır.
static func _bas(pj, c: Node3D, v: Dictionary, tt) -> void:
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var F := _boya("bas")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = KA.agiz(pj, c)
	var bas := O.mi(v, "bas", F, {"dalga": 0.03, "salinim": 0.06, "akis": 2.2})
	var damak := O.mi(v, "damak", _boya("damak"), {"dalga": 0.01, "salinim": 0.0, "akis": 3.0, "isi": 0.6})
	var mente := Node3D.new()
	var cene := O.mi(v, "cene", F, {"dalga": 0.03, "salinim": 0.05, "akis": 2.2})
	mente.position = Vector3(0, -0.05, -0.12)
	cene.position = Vector3(0, 0.05, 0.12)
	mente.add_child(cene)
	for n in [bas, damak, mente]:
		kok.add_child(n)
	var l := O.isik(kok, 2.2, 5.0)
	if l:
		l.position = Vector3(0, 0, -0.9)
	var atis := []
	for k in 5:
		atis.append(0.39 + k * 0.16)
	O.surec(kok, 1.1, func(x: float):
		var c_l0: Node3D = __cw.get_ref()
		var tt_l0 = __ttw.get_ref()
		if pj.live(c_l0):
			kok.global_position = KA.agiz(pj, c_l0)
			var aim = pj.aim_at(c_l0, tt_l0, kok.global_position)
			if aim is Vector3 and aim.length() > 0.1 and absf(aim.normalized().y) < 0.98:
				kok.global_basis = Basis.looking_at(aim, Vector3.UP)
		var gir := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.95) / 0.15, 0.0, 1.0)
		# en yakın atışa göre çene açıklığı (0..1) ve damak sıcaklığı
		var ac := 0.0
		var sicak := 0.0
		for ta in atis:
			var d: float = x - float(ta)
			if d > -0.07 and d < 0.12:
				ac = maxf(ac, clampf((d + 0.07) / 0.05, 0.0, 1.0) if d < 0.0 else 1.0 - clampf((d - 0.02) / 0.1, 0.0, 1.0))
			if d > -0.04:
				sicak = maxf(sicak, 1.0 - clampf(d / 0.35, 0.0, 1.0))
		mente.rotation.x = deg_to_rad(-30.0) * ac
		var ger := 1.0 + 0.06 * ac   # kaşlar / alın gerilir: baş hafifçe kabarır, yerinden oynamaz
		kok.scale = Vector3(ger, ger, 1.0) * BS * maxf(0.05, gir)
		damak.set_instance_shader_parameter("ton_kay", 0.5 * sicak)
		damak.set_instance_shader_parameter("isi", 0.35 + 0.65 * sicak)
		for n in [bas, damak, cene]:
			(n as MeshInstance3D).set_instance_shader_parameter("sonum", son * son)
		if l:
			l.light_energy = (1.2 + 2.5 * sicak) * (1.0 - son))


## Bir mermi (eski _bolt oynanışı birebir; görsel ve iz kendi)
static func _at(pj, c: Node3D, v: Dictionary, tt, mouth: Vector3, k: int) -> void:
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	Sfx.play("bite", mouth, 1.3, 0.35)   # çene vuruşu
	pj.after(0.04, func():
		var c_l0: Node3D = __cw.get_ref()
		var tt_l0 = __ttw.get_ref()
		if not pj.live(c_l0):
			return
		Sfx.play("fire", mouth, 1.4, 0.55)   # kısa top sesi
		var info := {"knock": 8.0 * 1.1, "kind": "heavy", "element": "katon", "hitstop": 0.05, "burn": 2.0, "kendi_iz": true}
		var uzak := O.kamera_uzak(mouth)
		var kok := _mermi(v, k, uzak)
		var pr = pj.shot(c_l0, mouth, pj.aim_at(c_l0, tt_l0, mouth), 30.0, kok, pj.inf(c_l0, ID, 0.5, info), null, false, 1.6)
		pr.radius = 0.35 + 1.2 * 0.4
		var ep: float = pr.epic
		var yas := [0.0]
		pr.on_tick = func(_p, dt: float) -> void:
			yas[0] += dt
			var g: Node3D = kok.get_node_or_null("g")
			if g:
				# kuyruk ağızdan uzar (kişinin arkasına taşmaz), çekirdek döner
				g.scale = Vector3(1, 1, clampf(yas[0] * 30.0 / 2.0, 0.1, 1.0)) * 0.7
				g.rotation.z += 9.0 / 60.0
		pr.on_hit = func(at: Vector3, _h: Node3D) -> void:
			var ileri: Vector3 = pr.vel.normalized() if pr.vel.length() > 0.1 else -pr.global_basis.z
			_yaril(v, at, ileri, ep)
			LazyFx.g("KatonFXA")._bolt_marks(pj, at, 1.1, ep))   # eski çarpmanın oyun tarafı birebir


static func _mermi(v: Dictionary, k: int, uzak: float) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	g.add_child(O.mi(v, "mermi", _boya("mermi"), {"dalga": 0.02, "salinim": 0.06, "akis": 4.0, "ton_kay": 0.1}))
	g.scale = Vector3(1, 1, 0.1) * 0.7
	if uzak < 30.0:
		var kr := O.kor(6, 0.15, Vector3(0, 0.2, 1), 25.0, 1.0, 3.5)
		kr.position = Vector3(0, 0, 0.5)
		kok.add_child(kr)
	if k % 2 == 0 and uzak < 45.0:
		var l := O.isik(kok, 1.6, 5.0)
		if l:
			l.position = Vector3(0, 0.1, 0.2)
	return kok


## Yarılma: üç dilim temas noktasından ileri ve dışa açılır (0-0.08), 0.15-0.45 sn kesik kenarla söner; kor, ışık, uzun yanık izi
static func _yaril(v: Dictionary, at: Vector3, ileri: Vector3, ep: float) -> void:
	var s := clampf(0.95 * ep, 0.4, 2.0)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at - ileri * 0.4
	kok.look_at(kok.global_position + ileri, Vector3.UP if absf(ileri.y) < 0.95 else Vector3.RIGHT)
	var y := O.mi(v, "yarik", _boya("mermi"), {"dalga": 0.03, "salinim": 0.08, "akis": 3.0, "ton_kay": 0.4})
	kok.add_child(y)
	var uzak := O.kamera_uzak(at)
	var l := O.isik(kok, 4.5 * s, 9.0)
	O.surec(kok, 0.5, func(x: float):
		var ac := 1.0 - pow(1.0 - clampf(x / 0.08, 0.0, 1.0), 3.0)
		y.scale = Vector3(0.4 + 0.6 * ac, 0.4 + 0.6 * ac, 0.3 + 0.9 * ac) * s
		y.set_instance_shader_parameter("ton_kay", 0.4 * (1.0 - clampf(x / 0.12, 0.0, 1.0)))
		y.set_instance_shader_parameter("isi", 1.0 - clampf(x / 0.4, 0.0, 1.0) * 0.6)
		y.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.3, 0.0, 1.0))
		if l:
			l.light_energy = 4.5 * s * (1.0 - clampf(x / 0.4, 0.0, 1.0)))
	if uzak < 40.0:
		var kk := O.kor(14 if uzak < 18.0 else 6, 0.2, ileri, 30.0, 6.0, 14.0, true, true)
		(kk.process_material as ParticleProcessMaterial).gravity = Vector3(0, -6.0, 0)
		O.sahne().add_child(kk)
		kk.global_position = at
		kk.get_tree().create_timer(0.9).timeout.connect(kk.queue_free)
	var yer := Game.terrain_height(at.x, at.z)
	if at.y - yer < 2.5:
		var dz := Vector3(ileri.x, 0, ileri.z)
		dz = dz.normalized() if dz.length() > 0.1 else Vector3.FORWARD
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = (v["t"] as Dictionary).get("yanik")
		dc.size = Vector3(2.2 * s, 2.0, 4.6 * s)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = Vector3(at.x, yer + 0.4, at.z) + dz * 1.0
		dc.rotation.y = atan2(dz.x, dz.z)
		var tw := dc.create_tween()
		tw.tween_interval(4.0)
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
