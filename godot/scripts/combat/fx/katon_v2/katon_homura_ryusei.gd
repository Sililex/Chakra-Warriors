extends RefCounted
## Katon: Homura Ryūsei v2 (Katon rehberi kart 53): tek yükselişten ayrılan, uzun izli meteor sağanağı.
## Oynanış eskisiyle birebir (katon_g3.homura_ryusei): meşguliyet 1.0; hedef 30 m (yoksa 14 m ileri); gök noktası hedefin 30 m üstü, 6 m geride;
## 12 düşüş 0.35 + k*0.11 + rastgele 0.06 sn'de, 9 m içinde rastgele yere 0.5 sn'de (u*u) iner; inişte patlama izi (2.2), yarık (4.0),
## 4.2 m'ye hasar 0.55 (geri itme 10, kaldırma 4, ağır, yanma 2.0), sarsıntı 0.35; "fire" sesi.
## Görsel: plan/blender/katon/v2/katon_homura_ryusei.py → data/fx_katon_homura_ryusei.bin. Ağızdan tek alev kütlesi göğe çıkar, tepede büyükten
## küçüğe ayrışır; her meteorda koyu taş alın + uzun akkor kuyruk (hız arttıkça uzar); düşüşten önce yerde iniş lekesi ışır; eğik darbede alev
## tacı ve toz gidiş yönüne savrulur; krater izi kademeli soğur.

const ID := "katon_homura_ryusei"
const BOYA := {
	"tas": [Vector3(0.018, 0.01, 0.012), Vector3(0.085, 0.045, 0.04), Vector3(0.3, 0.13, 0.07), Vector3(2.6, 0.9, 0.1), {"sik": Vector2(2.2, 2.4), "kontrast": 2.0, "yirt": 0.15, "kontur": 0.12}],
	"kuyruk": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.6, 6), "kontrast": 1.8, "yirt": 0.65, "delik": 0.08, "kontur": 0.13}],
	"toz": [Vector3(0.075, 0.045, 0.035), Vector3(0.21, 0.135, 0.095), Vector3(0.42, 0.3, 0.21), Vector3(0.62, 0.46, 0.32), {"sik": Vector2(1.4, 5), "kontrast": 1.1, "yirt": 0.65, "delik": 0.2, "kontur": 0.04}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_k51.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (kendi 60 kare/sn klibi: avuç ve bakış birlikte yukarı), 0.6 sn bırakış
const PANIM := {"base": "breath", "bl": "k_katon_homura_ryusei", "pre": 0.7, "post": 0.6, "kendi": true}
const TAS := ["FFE458", "FF9A1C", "D83812", "5A2A1E", "2E201E", "1A1416"]


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 30.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 14.0)
	var sky = at + Vector3.UP * 30.0 - pj.fwd(c, t) * 6.0
	var a0 = KA.agiz(pj, c)
	if not v.is_empty():
		_yukselis(v, a0, sky)
	# --- oynanış (katon_g3.homura_ryusei'den birebir: 12 düşüş, 9 m yayılım, 0.5 sn iniş)
	for k in 12:
		pj.after(0.35 + k * 0.11 + randf() * 0.06, func():
			var ang = randf() * TAU
			var q = pj.gp(at + Vector3(cos(ang), 0, sin(ang)) * sqrt(randf()) * 9.0)
			var rr = randf_range(0.85, 1.2)
			var start = sky + Vector3(randf_range(-2.5, 2.5), randf_range(-1.0, 1.0), randf_range(-2.5, 2.5))
			var end = q + Vector3.UP * 0.5
			var m := _meteor(v, rr, k)
			pj.scene_add(m, start)
			var on := {"p": start}
			var tw := m.create_tween()
			var m_kutu := [m]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
			tw.tween_method(func(u: float) -> void:
				var m_can = VFX.canli(m_kutu)
				if not is_instance_valid(m_can):
					return
				var p: Vector3 = start.lerp(end, u * u)
				var dv: Vector3 = p - on["p"]
				m_can.global_position = p
				if dv.length() > 0.01:
					m_can.look_at(p + dv, Vector3.UP if absf(dv.normalized().y) < 0.98 else Vector3.RIGHT)
				on["p"] = p
				_ucus(m_can, u), 0.0, 1.0, 0.5)
			tw.tween_callback(func():
				var c_l2: Node3D = __cw.get_ref()
				if not v.is_empty():
					_carp(v, q, end - start)
				LazyFx.g("KatonFXB")._blast_marks(q + Vector3.UP * 0.6, 2.2)
				LazyFx.g("KatonFXB")._crack_zone(q, 4.0)
				pj.hit(c_l2, q + Vector3.UP, 4.2, pj.inf(c_l2, ID, 0.55, {"knock": 10.0, "launch": 4.0, "kind": "heavy", "element": "katon", "burn": 2.0}))
				pj.shake(0.35))
			tw.tween_callback(m.queue_free)
			if not v.is_empty():
				_leke(v, q, 0.5))
	Sfx.play("fire", c.global_position, 0.6)


## Tek yükseliş: ağızdan göğe 0.33 sn; tepede ayrışma (büyükten küçüğe kopan parçalar)
static func _yukselis(v: Dictionary, a0: Vector3, sky: Vector3) -> void:
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = a0
	var m := O.mi(v, "yukselis", _boya("kuyruk"), {"dalga": 0.05, "salinim": 0.1, "akis": 4.0, "ton_kay": 0.15})
	var __mw = O.zb(m)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	n.add_child(m)
	m.scale = Vector3.ONE * 0.9
	var l := O.isik(n, 3.0, 8.0)
	Sfx.play("whoosh", a0, 0.7, 0.8)
	Sfx.play("wind", a0, 1.4, 0.6)   # yükselen ses
	var on := {"p": a0}
	O.surec(n, 0.33, func(x: float):
		var m_l0 = __mw.get_ref()
		var u := clampf(x / 0.33, 0.0, 1.0)
		var p: Vector3 = a0.lerp(sky, 1.0 - (1.0 - u) * (1.0 - u))
		var dv: Vector3 = p - on["p"]
		n.global_position = p
		if dv.length() > 0.01:
			n.look_at(p + dv, Vector3.UP if absf(dv.normalized().y) < 0.98 else Vector3.RIGHT)
		on["p"] = p
		m_l0.scale = Vector3.ONE * (0.6 + 0.9 * u)
		if l:
			l.light_energy = 3.0 + 4.0 * u)
	n.get_tree().create_timer(0.33).timeout.connect(func():
		var g := Node3D.new()
		O.sahne().add_child(g)
		g.global_position = sky
		var am := O.mi(v, "ayrisma", _boya("kuyruk"), {"dalga": 0.06, "salinim": 0.12, "akis": 3.0, "ton_kay": 0.5})
		g.add_child(am)
		var gl := O.isik(g, 9.0, 40.0)
		if gl:
			gl.position = Vector3.DOWN * 3.0
		if O.kamera_uzak(sky) < 80.0:
			var k := O.kor(30, 0.8, Vector3.DOWN, 80.0, 4.0, 12.0, true, true)
			(k.process_material as ParticleProcessMaterial).gravity = Vector3(0, -9.0, 0)
			O.sahne().add_child(k)
			k.global_position = sky
			k.get_tree().create_timer(1.2).timeout.connect(k.queue_free)
		O.surec(g, 1.0, func(x: float):
			var e := 1.0 - pow(1.0 - clampf(x / 0.15, 0.0, 1.0), 3.0)
			var son := clampf((x - 0.35) / 0.65, 0.0, 1.0)
			am.scale = Vector3.ONE * 2.6 * (0.25 + 0.75 * e) * (1.0 + 0.3 * son)
			am.set_instance_shader_parameter("ton_kay", 0.5 * (1.0 - clampf(x / 0.2, 0.0, 1.0)))
			am.set_instance_shader_parameter("isi", 1.0 - 0.5 * son)
			am.set_instance_shader_parameter("sonum", son * son)
			if gl:
				gl.light_energy = 9.0 * (1.0 - clampf(x / 0.6, 0.0, 1.0))))


## Meteor: koyu taş alın (gidiş yönü -Z) + uzun akkor kuyruk; her üçüncüsünde ışık (eski gibi)
static func _meteor(v: Dictionary, rr: float, k: int) -> Node3D:
	var m := Node3D.new()
	if v.is_empty():
		return m
	var tas := O.mi(v, "meteor_bas", _boya("tas"), {"dalga": 0.0, "salinim": 0.0, "akis": 0.6})
	tas.name = "tas"
	tas.scale = Vector3.ONE * 1.15 * rr
	tas.rotation.z = randf() * TAU
	m.add_child(tas)
	var ky := O.mi(v, "meteor_kuyruk", _boya("kuyruk"), {"dalga": 0.05, "salinim": 0.12, "akis": 5.0, "ton_kay": 0.1})
	ky.name = "ky"
	ky.position = Vector3(0, 0, 0.35 * rr)
	m.add_child(ky)
	if k % 3 == 0:
		var l := O.isik(m, 3.0, 12.0)
		if l:
			l.position = Vector3(0, 0, 0.8)
	if k % 2 == 0:
		var kr := O.kor(10, 0.3, Vector3(0, 0.2, 1), 30.0, 1.0, 4.0)
		kr.position = Vector3(0, 0, 1.0)
		m.add_child(kr)
	m.set_meta("rr", rr)
	return m


## Kuyruk hızla uzar (u*u düşüşte hız 2u), taş döner
static func _ucus(m: Node3D, u: float) -> void:
	var ky: Node3D = m.get_node_or_null("ky")
	var tas: Node3D = m.get_node_or_null("tas")
	var rr: float = m.get_meta("rr", 1.0)
	if ky:
		var boy := (2.5 + 6.5 * u) * rr
		ky.scale = Vector3(1.6 * rr, 1.6 * rr, boy)   # mesh kökü 0, ucu +Z (arkaya): ölçek z = boy
	if tas:
		tas.rotation.x += 0.12


## İniş lekesi: düşüş süresince yerde ışıyan kızgın leke büyür (kamera göğe bakmasa da iniş yeri okunur)
static func _leke(v: Dictionary, q: Vector3, sure: float) -> void:
	var tx: Dictionary = v.get("t", {})
	if not tx.has("krater_kor") or O.kamera_uzak(q) > 90.0:
		return
	var dc := Decal.new()
	dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
	dc.texture_albedo = tx["krater_kor"]
	dc.texture_emission = tx["krater_kor"]
	dc.emission_energy = 0.0
	dc.modulate = Color(1, 1, 1, 0.0)
	dc.size = Vector3(1.0, 3.0, 1.0)
	dc.cull_mask = 0xFFFFF
	O.sahne().add_child(dc)
	dc.global_position = q + Vector3.UP * 0.5
	O.surec(dc, sure, func(x: float):
		var u := clampf(x / sure, 0.0, 1.0)
		dc.size = Vector3(1.5 + 2.5 * u, 3.0, 1.5 + 2.5 * u)
		dc.emission_energy = 1.6 * u
		dc.modulate = Color(1, 1, 1, 0.35 + 0.5 * u))


## Çarpma: gidiş yönüne savrulan alev tacı + toz, kor, ışık; krater izi kademeli soğur
static func _carp(v: Dictionary, q: Vector3, gidis: Vector3) -> void:
	var uzak := O.kamera_uzak(q)
	var d := Vector3(gidis.x, 0, gidis.z)
	var egik := d.length() / maxf(0.01, gidis.length())   # 0 dik, 1 yatay
	d = d.normalized() if d.length() > 0.05 else Vector3.FORWARD.rotated(Vector3.UP, randf() * TAU)
	var n := Node3D.new()
	O.sahne().add_child(n)
	n.global_position = q + Vector3.UP * 0.05
	n.look_at(n.global_position + d, Vector3.UP)
	var tac := O.mi(v, "carpma", _boya("kuyruk"), {"dalga": 0.05, "salinim": 0.08, "akis": 4.0, "ton_kay": 0.5})
	n.add_child(tac)
	var toz: MeshInstance3D = null
	if uzak < 60.0:
		toz = O.mi(v, "toz", _boya("toz"), {"dalga": 0.05, "salinim": 0.04, "akis": 1.0})
		n.add_child(toz)
	var l := O.isik(n, 6.0, 12.0)
	if l:
		l.position = Vector3.UP
	var ileri := 0.6 + 1.2 * egik
	O.surec(n, 1.1, func(x: float):
		var e := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.25) / 0.6, 0.0, 1.0)
		tac.scale = Vector3(2.0, 1.6 * (1.0 - 0.5 * son), 2.0 * (0.8 + 0.4 * egik)) * (0.3 + 0.7 * e)
		tac.set_instance_shader_parameter("ton_kay", 0.5 * (1.0 - clampf(x / 0.12, 0.0, 1.0)))
		tac.set_instance_shader_parameter("isi", 1.0 - 0.6 * son)
		tac.set_instance_shader_parameter("sonum", son)
		if toz:
			var tu := clampf(x / 1.1, 0.0, 1.0)
			toz.scale = Vector3.ONE * 1.8 * (0.4 + 0.8 * sqrt(tu))
			toz.position = Vector3(0, 0.6 * tu, -ileri * tu * 2.0)
			toz.set_instance_shader_parameter("sonum", clampf((tu - 0.35) / 0.65, 0.0, 1.0))
		if l:
			l.light_energy = 6.0 * (1.0 - clampf(x / 0.4, 0.0, 1.0)))
	if uzak < 50.0:
		var k := O.kor(16 if uzak < 20.0 else 7, 0.4, (Vector3.UP + d * egik).normalized(), 55.0, 5.0, 12.0, true, true)
		(k.process_material as ParticleProcessMaterial).gravity = Vector3(0, -12.0, 0)
		O.sahne().add_child(k)
		k.global_position = q + Vector3.UP * 0.4
		k.get_tree().create_timer(1.1).timeout.connect(k.queue_free)
	Y.iz(v, "krater", q, 6.0, 8.0, "krater_kor", 4.0)   # bas darbe sesi eski patlama izinden (tek)
