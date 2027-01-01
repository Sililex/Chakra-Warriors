extends RefCounted
## Goton Dairendan no Jutsu v2 (Katon rehberi kart 22, palet P karma): beş ayrı element kolunun buluştuğu örgü.
## Etkin gönderici: PathJutsu (p_goton_dairendan_no_jutsu → katon_g9.goton). Oynanış birebir: meşguliyet 1.8, menzil 34,
## hedef (yoksa 22 m önü) + 1 m; dört görsel gölge klon (yapanın görünüşüyle CharacterModel, savaşçı DEĞİL) yanlarda
## (-2.6 / -1.3 / 1.3 / 2.6 m); 0.5 sn'de itiş: yol boyunca alan isabeti 1.0 (mesafe + 4 m, 40°, 4 m; itme 8, ağır);
## +0.45 sn'de hedefte 7.5 m isabet 3.4 (itme 26, kaldırma 7, ağır, yanma 3, sersemletme 0.8, duraklama 0.14) + yavaşlatma 2 sn,
## ekran parlaması 0.2, sarsıntı 1.5; klonlar 1.6 sn'de kaybolur. Yeni savaşçı üretilmez.
## Görsel: plan/blender/katon/v2/goton_dairendan_no_jutsu.py. Ateş (ağızdan) sivri, su köpüklü, toprak kesikli, rüzgâr açık şeritler,
## yıldırım kırıklı; kollar kaynaktan hedefe uzar ve eksenlerinde dolanarak örülür; buluşmada kısa ortak beyaz vurgu; dış çeperde
## beş artık ayrı yönlere çözülür. Her malzeme kendi paletinde (beyaza toplanmaz).

const ID := "goton_dairendan_no_jutsu"
const BOYA := {
	"ates": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(1, 6), "kontrast": 1.8, "yirt": 0.62, "kontur": 0.12}],
	"su": [Vector3(0.004, 0.05, 0.085), Vector3(0.012, 0.24, 0.36), Vector3(0.1, 0.85, 0.95), Vector3(1.7, 2.2, 2.2), {"sik": Vector2(1.6, 3.5), "kontrast": 2.0, "yirt": 0.45, "kontur": 0.1}],
	"toprak": [Vector3(0.03, 0.015, 0.01), Vector3(0.13, 0.07, 0.038), Vector3(0.34, 0.2, 0.11), Vector3(0.62, 0.42, 0.26), {"sik": Vector2(3, 3), "kontrast": 2.2, "yirt": 0.25, "kontur": 0.16}],
	"ruzgar": [Vector3(0.2, 0.27, 0.3), Vector3(0.46, 0.58, 0.62), Vector3(0.85, 0.98, 1), Vector3(1.5, 1.6, 1.6), {"sik": Vector2(0.7, 10), "kontrast": 1.4, "yirt": 0.7, "delik": 0.3, "kontur": 0.05}],
	"simsek": [Vector3(0.015, 0.01, 0.13), Vector3(0.1, 0.3, 1.9), Vector3(0.9, 2.2, 3.6), Vector3(4.5, 5.2, 5.5), {"sik": Vector2(5, 2), "kontrast": 1.6, "yirt": 0.3, "kontur": 0.1}],
	"kul": [Vector3(0.06, 0.045, 0.05), Vector3(0.22, 0.165, 0.14), Vector3(0.55, 0.42, 0.31), Vector3(0.8, 0.62, 0.45), {"sik": Vector2(3, 6), "kontrast": 1.1, "yirt": 0.65, "delik": 0.18, "kontur": 0.06}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_16_22.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: iki avuç (Katon nefesi değil, zorlama yok) 0.5 sn hazırlık, 0.9 sn toparlanma; kendi 60 kare/sn klibi (iki itiş)
const PANIM := {"base": "two_palm", "bl": "k_goton_dairendan_no_jutsu", "pre": 0.5, "post": 0.9, "kendi": true}
const SU := ["F4FBFF", "BFEFFF", "63C6F2", "2E8FD6", "1A5FA8", "123C74"]
const TOPRAK := ["D9B98A", "B08A5A", "8A6640", "66482C", "4A331F", "2E2014"]
const RUZGAR := ["FFFFFF", "EAF6F2", "CFEBE4", "A9D9CF", "86C4B8", "6AA89C"]
const SIMSEK := ["FFFFFF", "F2F8FF", "BFE3FF", "7FC4FF", "4C8DFF", "2E55D9"]
const KUL := ["E6E2DC", "E6E2DC", "B8B0A8", "8C847E", "5E5854", "3E3A38"]
const KL := 10.0     # kol modelinin boyu (m)
const VAR := 0.45    # kolların hedefe varış süresi (eski patlama gecikmesi)


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.8)
	var tt = pj.tg(c, t, 34.0)
	var d = pj.fwd(c, tt)
	var side = d.cross(Vector3.UP).normalized()
	var at = c.global_position
	var goal = pj.gp(tt.global_position if tt else at + d * 22.0) + Vector3.UP
	var els = ["ruzgar", "su", "simsek", "toprak"]
	var offs = [-2.6, -1.3, 1.3, 2.6]
	var clones = []
	var mdl = c.get("model")
	for k in 4:   # dört gölge klon: dört öteki doğa
		var q = pj.gp(at + side * offs[k] - d * 0.4)
		_pof(v, q)
		if mdl and "look" in mdl:
			var cm = CharacterModel.new()
			pj.get_tree().current_scene.add_child(cm)
			cm.setup(mdl.look)
			cm.global_position = q
			cm.rotation.y = mdl.global_rotation.y
			cm.scale = Vector3.ONE * float(cm.age_scale)
			cm.play("cast_in", 0.05, 1.2, true)
			clones.append(cm)
		else:
			clones.append(null)
	pj.anim(c, "cast_in", 1.2)
	pj.after(0.5, func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0):
			return
		pj.anim(c_l0, "push", 1.3)
		var from = KA.agiz(pj, c_l0)
		_kol(v, "ates", _boya("ates"), from, goal, 0)
		Sfx.play("fire", from, 0.8, 0.7)
		for k in 4:
			var cm = clones[k]
			var src = (cm.global_position + Vector3.UP * 1.4 + d * 0.6) if cm and is_instance_valid(cm) else from + side * offs[k]
			if cm and is_instance_valid(cm):
				cm.play("cast_out", 0.05, 1.3, true)
			_kol(v, els[k], _pal(els[k]), src, goal, k + 1)
			Sfx.play({"ruzgar": "wind", "su": "water", "simsek": "zap", "toprak": "earth"}[els[k]], src, 1.0 + 0.08 * k, 0.55)   # beş kısa giriş
		pj.after(0.45, func():
			var c_l1: Node3D = __cw.get_ref()
			var g = pj.gp(goal)
			_bulusma(v, goal, g, d)
			# --- oynanış (eski kayıttan birebir)
			for h in pj.hit(c_l1, goal, 7.5, pj.inf(c_l1, ID, 3.4, {"knock": 26.0, "launch": 7.0, "kind": "heavy", "burn": 3.0, "stun": 0.8, "hitstop": 0.14})):
				pj.st(h, "slow", 2.0)
			if Game.world:
				Game.world.env.screen_flash(0.2)
			pj.shake(1.5))
		Combat.hit_zone(c_l0, at, d, at.distance_to(goal) + 4.0, 40.0, 4.0, pj.inf(c_l0, ID, 1.0, {"knock": 8.0, "kind": "heavy"})))
	pj.after(1.6, func():
		for cm in clones:
			if cm and is_instance_valid(cm):
				_pof(v, cm.global_position)
				cm.queue_free())
	Sfx.play("boom", c.global_position, 0.7)


static func _pal(el: String) -> ShaderMaterial:
	match el:
		"su": return _boya("su")
		"toprak": return _boya("toprak")
		"ruzgar": return _boya("ruzgar")
		"simsek": return _boya("simsek")
	return _boya("ates")


## Bir element kolu: kaynaktan hedefe VAR sürede uzar, ekseninde dolanır (örgü), hedefe varınca kısa tutar ve çözülür
static func _kol(v: Dictionary, el: String, mat: ShaderMaterial, src: Vector3, goal: Vector3, k: int) -> void:
	var dv := goal - src
	var L := dv.length()
	if L < 0.5:
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = src
	kok.global_basis = Basis.looking_at(dv / L, Vector3.UP if absf(dv.y / L) < 0.95 else Vector3.RIGHT)
	var prm := {"ates": {"dalga": 0.08, "salinim": 0.12, "akis": 4.0}, "su": {"dalga": 0.1, "salinim": 0.06, "akis": 3.0},
		"toprak": {"dalga": 0.0, "salinim": 0.0, "akis": 0.4}, "ruzgar": {"dalga": 0.04, "salinim": 0.1, "akis": 6.0},
		"simsek": {"dalga": 0.0, "salinim": 0.0, "akis": 8.0}}
	var m := O.mi(v, el, mat, prm.get(el, {}))
	kok.add_child(m)
	var don := 3.0 * (1.0 if k % 2 == 0 else -1.0)   # komşu kollar ters dolanır: örgü
	var isk: OmniLight3D = null
	if el == "ates" or el == "simsek":
		isk = O.isik(kok, 3.0, 10.0, Color(1.0, 0.6, 0.25) if el == "ates" else Color(0.6, 0.8, 1.0))
	O.surec(kok, VAR + 0.45, func(x: float):
		var u := clampf(x / VAR, 0.0, 1.0)
		var uz := 1.0 - pow(1.0 - u, 2.0)
		m.scale = Vector3(1.0, 1.0, maxf(0.02, L * uz / KL))
		m.rotation.z = x * don
		var son := clampf((x - VAR - 0.12) / 0.33, 0.0, 1.0)
		m.set_instance_shader_parameter("sonum", son)
		if el == "simsek":
			m.visible = fmod(x * 30.0, 1.0) > 0.18 or son > 0.0   # kırık ışık: kare kare kesik titrer
			m.set_instance_shader_parameter("ton_kay", 0.3 * sin(x * 70.0))
		if isk:
			isk.position = Vector3(0, 0, -L * uz)
			isk.light_energy = 3.0 * (1.0 - son))


## Buluşma: kısa ortak beyaz vurgu (0.12 sn) → beş artık ayrı yönlere dışa çözülür; tok ortak vuruş
static func _bulusma(v: Dictionary, goal: Vector3, g: Vector3, d: Vector3) -> void:
	Sfx.play("boom", goal, 0.55, 1.0)
	Sfx.play("thunder", goal, 1.2, 0.35)
	var uzak := O.kamera_uzak(goal)
	var vg := O.mi(v, "vurgu", _boya("ates"), {"dalga": 0.1, "salinim": 0.05, "akis": 3.0, "ton_kay": 0.6})
	O.sahne().add_child(vg)
	vg.global_position = goal
	O.surec(vg, 0.2, func(x: float):
		vg.scale = Vector3.ONE * (1.2 + 3.0 * minf(1.0, x / 0.08))
		vg.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.1, 0.0, 1.0)))
	var isk := O.isik(vg, 11.0, 26.0)
	if isk:
		isk.position = Vector3(0, 2.0, 0)
	var yerde := goal.y - g.y < 3.0
	var adlar := ["art_ates", "art_su", "art_toprak", "art_ruzgar", "art_simsek"]
	var mats := [_boya("ates"), _boya("su"), _boya("toprak"), _boya("ruzgar"), _boya("simsek")]
	var a0 := atan2(-d.x, -d.z)
	for i in 5:
		if uzak > 70.0 and i % 2 == 1:
			continue
		var a := a0 + float(i) * TAU / 5.0 + randf_range(-0.2, 0.2)
		var ad: String = adlar[i]
		var ar := O.mi(v, ad, mats[i], {"dalga": 0.05 if i != 2 else 0.0, "salinim": 0.1 if i in [0, 1, 3] else 0.0, "akis": 3.0})
		O.sahne().add_child(ar)
		var p0 := (Vector3(goal.x, g.y + 0.1, goal.z) if yerde else goal)
		ar.global_position = p0
		ar.rotation.y = a + PI   # model +Y (Godot -Z) dışa
		var dis := Vector3(-sin(a + PI), 0, -cos(a + PI))
		O.surec(ar, 0.9, func(x: float):
			var u := x / 0.9
			var ac := 1.0 - pow(1.0 - minf(1.0, u * 2.5), 2.0)
			match i:
				0:   # ateş: dışa yatıp yukarı kıvrılır
					ar.scale = Vector3.ONE * 1.6 * ac
					ar.set_instance_shader_parameter("kivir", 0.6 * u)
				1:   # su: sıçrar, yer çekimiyle iner
					ar.scale = Vector3.ONE * 1.5 * ac
					ar.global_position = p0 + dis * 2.5 * u + Vector3.UP * (3.0 * u - 4.0 * u * u)
				2:   # toprak: kıymıklar dışa savrulur, düşer
					ar.scale = Vector3.ONE * 1.6
					ar.global_position = p0 + dis * 4.0 * u + Vector3.UP * (2.5 * u - 3.5 * u * u)
					ar.rotation.x = u * 2.0
				3:   # rüzgâr: halka dönerek genişler
					ar.scale = Vector3.ONE * (1.0 + 1.8 * u)
					ar.rotation.y = a + PI + u * 3.0
				4:   # yıldırım: kırık parçalar titreyerek uzanır
					ar.scale = Vector3.ONE * 1.8 * ac
					ar.visible = fmod(x * 24.0, 1.0) > 0.25
			ar.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0)))
	if uzak < 45.0:
		Y.zerre_at(goal, 40 if uzak < 20.0 else 16, 1.2, Vector3.UP, 80.0, 5.0, 14.0, ["FFE458", "FF7214", "B91E0B"], -10.0)
		Y.zerre_at(goal, 20 if uzak < 20.0 else 8, 1.0, Vector3.UP, 90.0, 4.0, 10.0, ["FFFFFF", "BFE3FF", "4C8DFF"], -6.0)
	if yerde:
		var wl := Y.su(g, 4.0)
		if not is_nan(wl):
			WaterWaves.react(Vector3(g.x, wl, g.z), 5.0, "fire")
		else:
			Y.iz((v["t"] as Dictionary).get("yanik"), g, 12.0, 12.0, 8.0)
			O.YI.ekle(g, 7.5, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.4)
			O.YI.ekle(g, 5.0, O.YI.YANIK, 8.0)


## Klon belirme / kaybolma öbeği (gri, kesik kenarlı, 0.45 sn)
static func _pof(v: Dictionary, q: Vector3) -> void:
	Sfx.play("poof", q, 1.1, 0.4)
	if O.kamera_uzak(q) > 50.0:
		return
	var p := O.mi(v, "pof", _boya("kul"), {"dalga": 0.08, "salinim": 0.05, "akis": 1.0})
	O.sahne().add_child(p)
	p.global_position = q
	p.rotation.y = randf() * TAU
	O.surec(p, 0.45, func(x: float):
		var u := x / 0.45
		p.scale = Vector3.ONE * (0.6 + 1.0 * sqrt(u))
		p.global_position = q + Vector3.UP * 0.4 * u
		p.set_instance_shader_parameter("sonum", clampf((u - 0.25) / 0.75, 0.0, 1.0)))
