extends RefCounted
## Enton: Kagutsuchi no Tsurugi v2 (Katon rehberi kart 44, palet B): keskin yüzlü, sırtı tırtıklı kara alevli siyah kılıç.
## Oynanış eskisiyle birebir (KatonFXF.enton_kagutsuchi_no_tsurugi): Susanoo şart; meşguliyet 1.5, 0.6 sn'de yatay savuruş (11 nokta,
## yarıçap 1.2 + 0.4 S, hasar 0.7, tutuşma 6), 1.05 sn'de yere saplama (yarıçap 2.6 √S, hasar 0.6 + fırlatma 9, tutuşma 6), sarsıntılar,
## pozlar, silah gizleme, 1.6 sn'de kılıç söner. Görsel: plan/blender/katon/v2/enton_kagutsuchi_no_tsurugi.py → data/fx_<id>.bin.
## Hazırlık: kabzada kara alev sıkışır, uca doğru uzayıp kılıç olur. Savuruş: ağzın önünde ince mor çizgi, sırtta geriye kancalı kara diller;
## kesik boyunca kısa süre yanan kara iz havada kalır (kılıçla geri çekilmez). Saplama: kara alev dikenleri + yerde kalan kara korlar + kavruk iz.

const ID := "enton_kagutsuchi_no_tsurugi"
const BOYA := {
	"kara": [Vector3(0.004, 0.002, 0.007), Vector3(0.022, 0.011, 0.04), Vector3(0.2, 0.09, 0.33), Vector3(0.62, 0.4, 0.82), {"sik": Vector2(1.2, 5), "kontrast": 1.2, "yirt": 0.5, "kontur": 0.05}],
	"bicak": [Vector3(0.004, 0.002, 0.007), Vector3(0.022, 0.011, 0.04), Vector3(0.2, 0.09, 0.33), Vector3(0.62, 0.4, 0.82), {"sik": Vector2(0.35, 7), "kontrast": 1.0, "yirt": 0.05, "kontur": 0.03}],
	"kenar": [Vector3(0.1, 0.04, 0.18), Vector3(0.42, 0.2, 0.7), Vector3(1, 0.62, 1.5), Vector3(1.9, 1.5, 2.3), {"sik": Vector2(0.3, 3), "kontrast": 0.7, "yirt": 0.05, "kontur": 0.02}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
## B ailesi: mat siyah dolgu, mor yalnız ince kenarda (açık → koyu)
const PAL := ["A877C8", "83529D", "4A2D66", "2B1A3E", "130D1C", "0B0911"]
const MOR := Color(0.55, 0.32, 0.8)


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
	var tg = Jutsu._tg(c, t, 14.0 + H * 0.5)
	var aim = MsArts._aim_fn(c, tg, 6.0 + H * 0.3)
	var d = MsArts._turn(c, aim.call())
	var side = d.cross(Vector3.UP).normalized()
	MsArts._pj().busy(c, 1.5)
	MsArts._anim(c, "cast", 1.0)
	sn.hide_weapons(1.7)
	var uzak := O.kamera_uzak(c.global_position)
	var mat := _boya("kara")
	# 1) kabzada kara alev sıkışır (kol yana-arkaya kalkık: savuruşa hazırlık)
	var wind = Susanoo.arm(true, (side + Vector3.UP * 0.55 - d * 0.25).normalized(), (side * 0.6 + Vector3.UP * 0.8).normalized())
	sn.pose({"arms": wind, "spine": -10.0}, 0.6)
	var orb := Node3D.new()
	var __orbw = O.zb(orb)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	host.add_child(orb)
	var om := O.mi(v, "kure", mat, {"dalga": 0.08, "salinim": 0.05, "akis": 3.5})
	orb.add_child(om)
	sn.follow_fx(orb, 0.4, func(): return sn.hand(true))
	O.surec(orb, 0.36, func(x: float):
		# önce kabarır, sonra kabza ekseninde sıkışıp uca doğru uzar
		var u := clampf(x / 0.2, 0.0, 1.0)
		var k := clampf((x - 0.2) / 0.16, 0.0, 1.0)
		om.scale = Vector3(1.0 - 0.55 * k, 1.0 - 0.55 * k, 1.0 + 1.2 * k) * S * 0.22 * (0.3 + 0.7 * u)
		om.set_instance_shader_parameter("ton_kay", 0.15 * k))
	# 2) kılıç: bıçak (mat siyah) + ağızda ince mor çizgi + sırtta kancalı kara diller; -Z boyunca L
	var L = S * 2.4
	var blade := Node3D.new()
	var __bladew = O.zb(blade)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	host.add_child(blade)
	blade.visible = false
	var g := Node3D.new()
	g.scale = Vector3.ONE * L
	blade.add_child(g)
	g.add_child(O.mi(v, "bicak", _boya("bicak"), {"dalga": 0.002, "salinim": 0.0, "akis": 1.5}))
	g.add_child(O.mi(v, "kenar", _boya("kenar"), {"dalga": 0.0, "salinim": 0.0, "akis": 0.5, "ton_kay": 0.35}))
	if uzak < 60.0:
		g.add_child(O.mi(v, "sirt", mat, {"dalga": 0.006, "salinim": 0.012, "akis": 3.0}))
	# sırttan sürekli kopup yükselen küçük kara diller (Amaterasu'nun kendi alevi)
	var dil_say := 2 if uzak < 25.0 else (1 if uzak < 50.0 else 0)
	if dil_say > 0:
		var dtw = Game.safe_loops(blade.create_tween(), 200)
		dtw.tween_interval(0.05)
		dtw.tween_callback(func():
			var blade_l2 = __bladew.get_ref()
			if not (is_instance_valid(blade_l2) and blade_l2.visible and blade_l2.is_inside_tree()):
				return
			for q in dil_say:
				_kopan(host, v, mat, g.global_transform * Vector3(randf_range(0.01, 0.05), randf_range(-0.01, 0.01), -randf_range(0.05, 0.9)), S))
	var bdir = func() -> Vector3:
		var fa = sn.hand(true) - sn.bone_at("RightLowerArm")
		return fa.normalized() if fa.length() > 0.01 else d
	MsArts._later(0.35, func():
		var blade_l4 = __bladew.get_ref()
		var orb_l4 = __orbw.get_ref()
		if is_instance_valid(orb_l4):
			orb_l4.queue_free()
		if not is_instance_valid(blade_l4):
			return
		blade_l4.visible = true
		blade_l4.scale = Vector3(1, 1, 0.05)
		blade_l4.create_tween().tween_property(blade_l4, "scale", Vector3.ONE, 0.18).set_trans(Tween.TRANS_BACK)
		sn.follow_fx(blade_l4, 1.25, func(): return sn.hand(true), bdir))
	Sfx.play("genjutsu", c.global_position, 0.7)
	var inf = Jutsu._inf(c, ID, 0.7, {"knock": 10.0, "kind": "heavy", "hitstop": 0.08, "element": "katon"})
	var up_inf = Jutsu._inf(c, ID, 0.6, {"knock": 4.0, "launch": 9.0, "kind": "heavy", "hitstop": 0.06, "element": "katon"})
	var hitl = []
	# 3) yatay savuruş: kol sağdan sola; kesik boyunca kara iz havada kalır, isabet edenler tutuşur
	MsArts._later(0.6, func():
		var c_l6: Node3D = __cw.get_ref()
		if not (is_instance_valid(c_l6) and is_instance_valid(sn)):
			return
		sn.pose({"arms": Susanoo.arm(true, (-side * 0.55 + d * 0.8).normalized(), (-side * 0.9 + d * 0.35).normalized()), "spine": 12.0}, 0.45, true)
		var o = c_l6.global_position + Vector3.UP * H * 0.35
		var R = L * 0.9 + 1.0
		var pts: Array = []
		for k in 11:
			var u = (k / 10.0) * 2.0 - 1.0
			var ax = (d * cos(u * 1.2) - side * sin(u * 1.2)).normalized()
			var p = o + ax * R
			pts.append(p)
			for h in Combat.hit_sphere(c_l6, p, 1.2 + S * 0.4, inf, hitl):
				hitl.append(h)
				Jutsu._ignite(h, 6.0)
		_kesik(host, v, mat, pts, S, uzak)
		MsArts._shake(0.6)
		Sfx.play("whoosh", o, 0.55, 0.7))
	# 4) yere saplama: hedefin altından kara alev dikenleri fışkırır, havaya atar
	MsArts._later(1.05, func():
		var c_l7: Node3D = __cw.get_ref()
		if not (is_instance_valid(c_l7) and is_instance_valid(sn)):
			return
		sn.pose({"arms": Susanoo.arm(true, (d * 0.7 + Vector3.UP * 0.2).normalized(), (d * 0.3 - Vector3.UP * 0.95).normalized()), "spine": 22.0}, 0.5, true)
		var at: Vector3 = aim.call()
		var gz: Vector3 = Game.jutsu_floor_at(at)
		_saplama(host, v, mat, gz, S, O.kamera_uzak(gz))
		for h in Combat.hit_sphere(c_l7, gz + Vector3.UP, 2.6 * sqrt(S), up_inf, []):
			Jutsu._ignite(h, 6.0)
		MsArts._shake(1.0)
		Sfx.play("fire", gz, 0.5))
	MsArts._later(1.6, func():
		var blade_l8 = __bladew.get_ref()
		if is_instance_valid(blade_l8):
			var tw = blade_l8.create_tween()
			tw.tween_property(blade_l8, "scale", Vector3(0.2, 0.2, 0.05), 0.2)
			tw.tween_callback(blade_l8.queue_free))


## sırttan kopan küçük kara dil: yükselir, kesik kenarla erir
static func _kopan(host: Node, v: Dictionary, mat: Material, p: Vector3, S: float) -> void:
	var pc := O.mi(v, "parca", mat, {"salinim": 0.04, "dalga": 0.02, "akis": 3.0})
	host.add_child(pc)
	pc.global_position = p
	pc.rotation = Vector3(0, randf() * TAU, randf_range(-0.3, 0.3))
	pc.scale = Vector3.ONE * S * randf_range(1.1, 1.8)
	var hiz := Vector3.UP * 1.2 * sqrt(S)
	O.surec(pc, 0.38, func(x: float):
		pc.global_position += hiz / 60.0
		pc.set_instance_shader_parameter("sonum", x / 0.38))


## kesik izi: savuruş yayı boyunca sağdan sola sırayla açılan dik kara alev şeritleri; kısa yanar, kesik kenarla söner
static func _kesik(host: Node, v: Dictionary, mat: Material, pts: Array, S: float, uzak: float) -> void:
	var kok := Node3D.new()
	host.add_child(kok)
	var parca: Array = []
	for k in pts.size() - 1:
		if uzak > 50.0 and k % 2 == 1:
			continue
		var a: Vector3 = pts[k]
		var b: Vector3 = pts[k + 1]
		var m := O.mi(v, "kesik", mat, {"dalga": 0.03, "salinim": 0.05, "akis": 3.2})
		kok.add_child(m)
		var yon := (b - a).normalized()
		m.global_basis = Basis.looking_at(yon, Vector3.UP).scaled(Vector3(2.0 * S, 3.5 * S, a.distance_to(b) * (2.1 if uzak > 50.0 else 1.05)))
		m.global_position = a - Vector3.UP * 0.3 * S
		m.visible = false
		parca.append([m, k * 0.014, m.scale])
	var isik := O.isik(kok, 1.2, 5.0 * S, MOR)   # pozitif mor ışık küçük, yalnız temas penceresinde
	if isik:
		isik.global_position = pts[5]
	O.surec(kok, 1.15, func(x: float):
		for e in parca:
			var m: MeshInstance3D = e[0]
			var u := x - float(e[1])
			m.visible = u > 0.0
			var sc: Vector3 = e[2]
			m.scale = Vector3(sc.x, sc.y * clampf(u / 0.06, 0.08, 1.0), sc.z)
			m.set_instance_shader_parameter("kivir", 0.06 * clampf(u / 0.5, 0.0, 1.0))
			m.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0))
		if isik:
			isik.light_energy = 1.2 * (1.0 - clampf(x / 0.2, 0.0, 1.0)))


## saplama: içten dışa fışkıran kara alev dikenleri, yerde kalan kara korlar, kara-mor közler, kavruk iz
static func _saplama(host: Node, v: Dictionary, mat: Material, gz: Vector3, S: float, uzak: float) -> void:
	var kS := sqrt(S)
	var kok := Node3D.new()
	host.add_child(kok)
	kok.global_position = gz
	var dk: Array = []
	var n := 16 if uzak < 40.0 else 8
	for k in n:
		var a = randf() * TAU
		var rr = randf_range(0.0, 2.2) * kS
		var ax = Vector3(cos(a) * rr * 0.15, 1.0, sin(a) * rr * 0.15).normalized()
		var m := O.mi(v, "diken%d" % (k % 2), mat, {"dalga": 0.02, "salinim": 0.04, "akis": 3.5})
		kok.add_child(m)
		var p: Vector3 = Game.jutsu_floor_at(gz + Vector3(cos(a), 0, sin(a)) * rr)
		m.global_position = p - Vector3.UP * 0.1
		var yan := ax.cross(Vector3.RIGHT if absf(ax.x) < 0.9 else Vector3.FORWARD).normalized()
		m.global_basis = Basis(yan, ax, yan.cross(ax)).rotated(ax, randf() * TAU)
		var boy = randf_range(2.2, 3.6) * kS
		dk.append([m, rr / (2.2 * kS) * 0.1, Vector3(2.0 * kS, boy, 2.0 * kS)])
	var isik := O.isik(kok, 1.5, 6.0 * kS, MOR)
	if isik:
		isik.position = Vector3.UP * 1.5 * kS
	O.surec(kok, 1.0, func(x: float):
		for e in dk:
			var m: MeshInstance3D = e[0]
			var u := x - float(e[1])
			var sc: Vector3 = e[2]
			var y := 1.0 - pow(1.0 - clampf(u / 0.07, 0.0, 1.0), 3.0)
			m.scale = Vector3(sc.x, maxf(0.02, sc.y * y), sc.z)
			m.set_instance_shader_parameter("sonum", clampf((u - 0.3) / 0.6, 0.0, 1.0))
		if isik:
			isik.light_energy = 1.5 * (1.0 - clampf(x / 0.6, 0.0, 1.0)))
	# yerde kalan kara korlar (3-5 sn, son 0.6 sn'de kesik kenarla söner)
	if uzak < 60.0:
		for k in (8 if uzak < 30.0 else 4):
			var a = randf() * TAU
			var kr := O.mi(v, "kor", mat, {"dalga": 0.03, "salinim": 0.05, "akis": 2.5})
			host.add_child(kr)
			kr.global_position = Game.jutsu_floor_at(gz + Vector3(cos(a), 0, sin(a)) * randf_range(0.3, 2.6))
			kr.rotation.y = randf() * TAU
			var b0 := Vector3.ONE * randf_range(1.0, 1.8)
			var omur := randf_range(3.0, 5.0)
			O.surec(kr, omur, func(x: float):
				kr.scale = b0 * clampf(x / 0.15, 0.05, 1.0)
				kr.set_instance_shader_parameter("sonum", clampf((x - omur + 0.6) / 0.6, 0.0, 1.0)))
	# kara-mor közler (kendi rengi)
	if uzak < 50.0:
		var kz := O.kor(20 if uzak < 25.0 else 8, 1.0 * kS, Vector3.UP, 35.0, 3.0, 8.0, true, true)
		var gr := Gradient.new()
		gr.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
		gr.colors = PackedColorArray([Color("A877C8"), Color("2B1A3E"), Color("0B0911")])
		var gt := GradientTexture1D.new()
		gt.gradient = gr
		(kz.process_material as ParticleProcessMaterial).color_ramp = gt
		host.add_child(kz)
		kz.global_position = gz + Vector3.UP * 0.3
		kz.get_tree().create_timer(1.0).timeout.connect(kz.queue_free)
	# kavruk iz (kendi dokusu): 16 sn, sonra 2 sn'de silinir
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = (v.get("t", {}) as Dictionary).get("yanik")
	dc.size = Vector3(6.8 * kS, 3.0, 6.8 * kS)
	host.add_child(dc)
	dc.global_position = gz + Vector3.UP * 0.5
	dc.rotation.y = randf() * TAU
	var tw := dc.create_tween()
	tw.tween_interval(16.0)
	tw.tween_property(dc, "modulate:a", 0.0, 2.0)
	tw.tween_callback(dc.queue_free)
