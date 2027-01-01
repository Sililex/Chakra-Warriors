extends RefCounted
## Susanoo: Gōkakyū v2 (Katon rehberi kart 48, palet F): Susanoo çenesinden doğan iri, çok katlı ateş topu.
## Oynanış eskisiyle birebir (KatonFXF.susanoo_gokakyu): Susanoo şart; meşguliyet 1.1, mühür pozu 1.4 sn, 0.65 sn'de Susanoo ağzından
## (insan ağzı değil) hız 20 + S, ömür 3, güdüm (dönüş 1.0), yarıçap 1.5 + 0.35 S, hasar 3.0 (itme 18, fırlatma 8, yanık 5); çarpınca patlama
## izi (2 + 0.3 S), yanan zemin (5 + 0.5 S, 5 sn), sarsıntı 1.4. Görsel: plan/blender/katon/v2/susanoo_gokakyu.py → data/fx_<id>.bin.
## Hazırlık: diş hattının önünde yatay alev bandı, önünde kabaran çekirdek. Uçuş: ağır tabanlı, tepe kıvrımları yükselen çok katlı top;
## ağızdan topa uzanan ve incelerek kopan kalın boğaz; topun arkasında kalın taç. Temas: alt yarı yere yayılır, etkin alanda bağımsız alev
## adaları yanan zemin süresince kalır; üst yarı yükselip söner; kendi yanık izi. Her ölçü Susanoo boyuna (S) göre.

const ID := "susanoo_gokakyu"
const BOYA := {
	"dis": [Vector3(0.17, 0.008, 0.03), Vector3(1.25, 0.13, 0.018), Vector3(2.5, 0.85, 0.04), Vector3(4.8, 3.5, 0.9), {"sik": Vector2(1.2, 3.2), "kontrast": 2.0, "yirt": 0.55, "delik": 0.05, "kontur": 0.16}],
	"ic": [Vector3(0.45, 0.035, 0.02), Vector3(2, 0.42, 0.02), Vector3(3.2, 1.6, 0.08), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1.6, 2.6), "kontrast": 1.2, "yirt": 0.2, "kontur": 0.06}],
	"yer": [Vector3(0.17, 0.008, 0.035), Vector3(1.2, 0.12, 0.018), Vector3(2.4, 0.75, 0.04), Vector3(4.6, 3.2, 0.7), {"sik": Vector2(1.4, 4.5), "kontrast": 1.9, "yirt": 0.62, "delik": 0.1, "kontur": 0.15}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(_pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var sn = Susanoo.of(c, ID)
	if sn == null:
		return
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var host = Jutsu.get_tree().current_scene
	var H = sn.h()
	var S = H / 1.8
	var tg = Jutsu._tg(c, t, 40.0 + H)
	var __tgw = O.zb(tg)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var aim = MsArts._aim_fn(c, tg, 22.0 + H * 0.6)
	var d = MsArts._turn(c, aim.call())
	var side = d.cross(Vector3.UP).normalized()
	MsArts._pj().busy(c, 1.1)
	MsArts._anim(c, "cast", 0.9)
	var seal = Susanoo.arm(true, -Vector3.UP * 0.7 + d * 0.45 + side * 0.2, -side * 0.75 + Vector3.UP * 0.55 + d * 0.35) + Susanoo.arm(false, -Vector3.UP * 0.7 + d * 0.45 - side * 0.2, side * 0.75 + Vector3.UP * 0.55 + d * 0.35)
	sn.pose({"arms": seal, "spine": -16.0, "neck": -14.0}, 1.4)
	var R: float = 1.6 + S * 0.5
	var F := _boya("dis")
	var uzak := O.kamera_uzak(c.global_position)
	_hazirlik(host, v, F, sn, d, R, H)
	Sfx.play("fire", c.global_position, 0.5, 0.6)
	MsArts._later(0.65, func():
		var c_l0: Node3D = __cw.get_ref()
		var tg_l0 = __tgw.get_ref()
		if not (is_instance_valid(c_l0) and is_instance_valid(sn)):
			return
		sn.pose({"arms": seal, "spine": 18.0, "neck": 12.0}, 0.8, true)
		var from = sn.mouth(d)
		var to: Vector3 = aim.call()
		var top := _top(v, F, R, uzak)
		var inf = Jutsu._inf(c_l0, ID, 3.0, {"knock": 18.0, "launch": 8.0, "kind": "heavy", "element": "katon", "burn": 5.0, "kendi_iz": true})
		var pr = MsArts._pj().shot(c_l0, from, (to - from).normalized(), 20.0 + S, top["kok"], inf, tg_l0, false, 3.0, func(p, hd):
			var c_l1: Node3D = __cw.get_ref()
			_carp(host, v, F, p, hd, R, S, pr_yaricap(S), c_l1)
			KatonFXC._blast_marks(p, 2.0 + S * 0.3)
			GroundFX.add(p, "burning", 5.0 + S * 0.5, 5.0, c_l1)
			MsArts._shake(1.4))
		pr.radius = 1.5 + S * 0.35
		pr.homing_turn = 1.0
		var yas := [0.0]
		pr.on_tick = func(_pp, dt: float) -> void:
			yas[0] += dt
			_ucus(top, float(yas[0]))
		_bogaz(host, v, F, sn, d, top["kok"], R)
		Sfx.play("fire", from, 0.4))


static func pr_yaricap(S: float) -> float:
	return 1.5 + S * 0.35


## Hazırlık (0-0.65 sn): Susanoo'nun diş hattının önünde yatay alev bandı yanar; 0.35'ten sonra önünde çekirdek kabarır
static func _hazirlik(host: Node, v: Dictionary, F: Material, sn, d: Vector3, R: float, H: float) -> void:
	var kok := Node3D.new()
	host.add_child(kok)
	var bant := O.mi(v, "dis_hatti", F, {"dalga": 0.02, "salinim": 0.04, "akis": 4.0})
	kok.add_child(bant)
	var ck := O.mi(v, "cekirdek", _boya("ic"), {"dalga": 0.04, "salinim": 0.0, "akis": 4.0, "ton_kay": 0.15})
	kok.add_child(ck)
	var gen: float = H * 0.13
	var sn_kutu := [sn]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(kok, 0.68, func(x: float):
		var sn_can = VFX.canli(sn_kutu)
		if not is_instance_valid(sn_can):
			return
		kok.global_position = sn_can.mouth(d)
		kok.global_basis = Basis.looking_at(d, Vector3.UP)
		var a := clampf(x / 0.2, 0.0, 1.0)
		bant.scale = Vector3(gen * a, gen * 0.9, gen * 0.9 * (0.4 + 0.6 * a))
		var k := clampf((x - 0.35) / 0.3, 0.0, 1.0)
		ck.position = Vector3(0, 0, -R * 0.35 * k)
		ck.scale = Vector3.ONE * maxf(0.01, R * 0.45 * k * k) * Vector3(1.15, 0.9, 1.0)
		ck.visible = k > 0.0
		bant.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.13, 0.0, 1.0)))


## Top düğümü (-Z ileri, birim yarıçap × R): çekirdek, ağır tabanlı orta kat, yükselen dış diller, arkada kalın taç; köz, ışık, ısı
static func _top(v: Dictionary, F: Material, R: float, uzak: float) -> Dictionary:
	var kok := Node3D.new()
	var g := Node3D.new()
	kok.add_child(g)
	g.scale = Vector3.ONE * R * 0.2
	var ck := O.mi(v, "cekirdek", _boya("ic"), {"dalga": 0.04, "salinim": 0.0, "akis": 4.0, "ton_kay": 0.08})
	g.add_child(ck)
	g.add_child(O.mi(v, "katman", F, {"dalga": 0.05, "salinim": 0.03, "akis": 3.2}))
	if uzak < 90.0:
		g.add_child(O.mi(v, "dis", F, {"dalga": 0.04, "salinim": 0.12, "akis": 3.0, "kivir": 0.06}))
		g.add_child(O.mi(v, "tac", F, {"dalga": 0.04, "salinim": 0.1, "akis": 3.4}))
	if uzak < 60.0:
		var kr := O.kor(30 if uzak < 30.0 else 12, R * 0.7, Vector3(0, 0.3, 1), 40.0, 2.0, 7.0)
		(kr.process_material as ParticleProcessMaterial).scale_min = 1.0
		(kr.process_material as ParticleProcessMaterial).scale_max = 2.2
		kr.position = Vector3(0, 0, R * 0.6)
		kok.add_child(kr)
	if uzak < 35.0:
		var isi := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(2.6, 2.4) * R
		isi.mesh = q
		isi.material_override = O.isi_mat()
		isi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		isi.position = Vector3(0, R * 0.4, R * 0.9)
		kok.add_child(isi)
	var l := O.isik(kok, 6.0, 8.0 + R * 4.0)
	if l:
		l.position = Vector3(0, R * 0.3, 0)
	var a := AudioStreamPlayer3D.new()
	a.stream = Sfx._pick("fire")
	a.unit_size = 4.0 + R
	a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.8))
	a.pitch_scale = 0.6
	a.autoplay = true
	kok.add_child(a)
	return {"kok": kok, "g": g, "ck": ck, "R": R}


## uçuş: 0.25 sn'de tam boy (aşmalı), çekirdek ağır nefes alır; taban ağırlığı için hafif aşağı basık
static func _ucus(top: Dictionary, t: float) -> void:
	var g = top["g"]
	if not is_instance_valid(g):
		return
	var R: float = top["R"]
	var u := clampf(t / 0.25, 0.0, 1.0)
	var asma := 1.0 + 0.12 * sin(u * PI)
	g.scale = Vector3(1.0, 0.94, 1.04) * R * lerpf(0.2, 1.0, u) * asma
	(top["ck"] as Node3D).scale = Vector3.ONE * (1.0 + 0.06 * sin(t * 13.0) * sin(t * 5.0 + 1.0))


## Boğaz: Susanoo ağzından topun arkasına uzanan kalın alev; 0.45 sn'de incelip kopar
static func _bogaz(host: Node, v: Dictionary, F: Material, sn, d: Vector3, top: Node3D, R: float) -> void:
	var b := O.mi(v, "bogaz", F, {"dalga": 0.04, "salinim": 0.03, "akis": 5.0, "ton_kay": 0.1})
	host.add_child(b)
	var sn_kutu := [sn]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var top_kutu := [top]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(b, 0.45, func(x: float):
		var sn_can = VFX.canli(sn_kutu)
		var top_can = VFX.canli(top_kutu)
		if not (is_instance_valid(sn_can) and is_instance_valid(top_can) and top_can.is_inside_tree()):
			b.visible = false
			return
		var m: Vector3 = sn_can.mouth(d)
		var arka: Vector3 = top_can.global_position + top_can.global_basis.z * R * 0.55
		var yon := arka - m
		var L := yon.length()
		if L < 0.2:
			return
		b.global_position = m
		var ince := 1.0 - 0.6 * x / 0.45
		b.global_basis = Basis.looking_at(yon / L, Vector3.UP if absf(yon.y / L) < 0.95 else Vector3.RIGHT).scaled(Vector3(R * ince, R * ince, L))
		b.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.25, 0.0, 1.0)))


## Temas: ezilme + parlama; alt yarı yere yayılır, üst yarı yükselip söner; yanan zemin alanında bağımsız alev adaları (5 sn); iz
static func _carp(host: Node, v: Dictionary, F: Material, p: Vector3, hedef, R: float, S: float, pr_r: float, _c: Node3D) -> void:
	var uzak := O.kamera_uzak(p)
	var gz: Vector3 = Game.jutsu_floor_at(p)
	var yerde := p.y - gz.y < R * 2.0
	# ezilme + en parlak vurgu (0-0.12), üst yarı yükselip söner (0.1-0.7)
	var ez := Node3D.new()
	host.add_child(ez)
	ez.global_position = p
	var eg := O.mi(v, "katman", F, {"dalga": 0.05})
	var ec := O.mi(v, "cekirdek", _boya("ic"), {"ton_kay": 0.45})
	var ed := O.mi(v, "dis", F, {"salinim": 0.15, "dalga": 0.05})
	ez.add_child(eg)
	ez.add_child(ec)
	ez.add_child(ed)
	O.surec(ez, 0.75, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		ez.scale = Vector3(1.0 + 0.45 * u, 1.0 - 0.35 * u, 1.0 + 0.45 * u) * R
		ez.global_position = p + Vector3.UP * R * 0.8 * clampf((x - 0.1) / 0.6, 0.0, 1.0)
		ec.set_instance_shader_parameter("ton_kay", 0.45 + 0.35 * u)
		ed.set_instance_shader_parameter("kivir", 0.5 * clampf((x - 0.1) / 0.4, 0.0, 1.0))
		eg.set_instance_shader_parameter("sonum", clampf((x - 0.08) / 0.3, 0.0, 1.0))
		ec.set_instance_shader_parameter("sonum", clampf((x - 0.06) / 0.25, 0.0, 1.0))
		ed.set_instance_shader_parameter("isi", 1.0 - clampf((x - 0.15) / 0.4, 0.0, 1.0))
		ed.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.45, 0.0, 1.0)))
	var fl := Node3D.new()
	host.add_child(fl)
	fl.global_position = p
	var l := O.isik(fl, 8.0, 24.0)
	O.surec(fl, 0.5, func(x: float):
		if l:
			l.light_energy = 8.0 * (1.0 - x / 0.5))
	if uzak < 70.0:
		var kz := O.kor(45 if uzak < 30.0 else 16, R * 0.5, Vector3.UP, 85.0, 6.0, 18.0, true, true)
		(kz.process_material as ParticleProcessMaterial).gravity = Vector3(0, -6.0, 0)
		(kz.process_material as ParticleProcessMaterial).scale_max = 2.0
		host.add_child(kz)
		kz.global_position = p
		kz.get_tree().create_timer(1.2).timeout.connect(kz.queue_free)
	if not yerde:
		return
	# alt yarı yere yayılır
	var ya := O.mi(v, "yayilma", _boya("yer"), {"dalga": 0.03, "salinim": 0.04, "akis": 2.5})
	host.add_child(ya)
	ya.global_position = gz + Vector3.UP * 0.05
	ya.rotation.y = randf() * TAU
	var RY := (5.0 + S * 0.5) * 0.85
	O.surec(ya, 1.5, func(x: float):
		var b := 1.0 - pow(1.0 - clampf(x / 0.25, 0.0, 1.0), 3.0)
		ya.scale = Vector3(RY * (0.3 + 0.7 * b), R * 0.7 * (1.0 - 0.5 * clampf(x / 1.0, 0.0, 1.0)), RY * (0.3 + 0.7 * b))
		ya.set_instance_shader_parameter("isi", 1.0 - 0.6 * clampf((x - 0.3) / 0.8, 0.0, 1.0))
		ya.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.9, 0.0, 1.0)))
	# bağımsız alev adaları: yanan zemin süresince (5 sn)
	var n := 7 if uzak < 35.0 else (4 if uzak < 70.0 else 2)
	for i in n:
		var a := randf() * TAU
		var rr := sqrt(randf()) * RY
		var adp: Vector3 = Game.jutsu_floor_at(gz + Vector3(cos(a), 1.0, sin(a)) * Vector3(rr, 1.0, rr))
		var ad := O.mi(v, "ada%d" % (i % 2), _boya("yer"), {"dalga": 0.04, "salinim": 0.06, "akis": 2.8})
		host.add_child(ad)
		ad.global_position = adp
		ad.rotation.y = randf() * TAU
		var b0 := randf_range(0.9, 1.6) * sqrt(S)
		var gec := randf_range(0.1, 0.35)
		O.surec(ad, 5.0, func(x: float):
			var u := clampf((x - gec) / 0.2, 0.0, 1.0)
			ad.visible = u > 0.0
			ad.scale = Vector3.ONE * b0 * maxf(0.02, u) * (1.0 + 0.08 * sin(x * 7.0 + gec * 20.0))
			ad.set_instance_shader_parameter("isi", 1.0 - 0.5 * clampf((x - 3.5) / 1.0, 0.0, 1.0))
			ad.set_instance_shader_parameter("sonum", clampf((x - 4.4) / 0.6, 0.0, 1.0)))
	O.YI.ekle(gz, RY * 1.2, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.3)
	# kendi yanık izi (eski ortak iz yerine; suya düştüyse buharlaştırır, iz yok)
	if hedef == null and p.y - Game.terrain_height(p.x, p.z) < 2.0:
		var r := clampf(pr_r * 1.8, 1.2, 5.0)
		if not SavasSuyu.hepsi.is_empty() and SavasSuyu.buharlastir(p, r, r * r * 1.5) > 0.2:
			return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("yanik")
	dc.size = Vector3((4.0 + S * 0.5) * 2.0, 3.0, (4.0 + S * 0.5) * 2.0)
	host.add_child(dc)
	dc.global_position = gz + Vector3.UP * 0.5
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(6.0)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
