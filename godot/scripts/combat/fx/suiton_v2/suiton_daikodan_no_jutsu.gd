extends RefCounted
## Suiton: Daikōdan no Jutsu v2 (Suiton rehberi kart 032, palet D): küt, geniş çeneli dev tek köpekbalığı.
## Oynanış eskisiyle birebir (suiton_g2.daikodan): göğüs hizasından (1.6 m, 2 m önde) hız 20, ömür 3, güdüm hedefi 40 m, yarıçap 1.8,
## çarpan 1.8 (itme 18, kaldırma 4, ağır); yolda 3.5 m içindeki düşman mermilerini yutar: gövde %15 büyür, hasar ×1.2, +6 chakra.
## Görsel: plan/blender/suiton/v2/suiton_daikodan_no_jutsu.py → data/fx_suiton_daikodan_no_jutsu.bin.
## Hazırlıkta iki kalın su omzu ellerin önünde birbirine yaklaşır; gövde: üst / alt çene menteşeden açık, koyu boğaz, dişler,
## küçük göz oyuğu, geriye yatık sırt yüzgeci, ağır kuyruk yavaş ve geniş savrulur; ardında ayrı kökte kıvrılan iz.
## Temasta önce çeneler kapanır, üst çene çöker, iki yandan büyük su tabakası dışarı açılır, yerde taç ve ıslak leke.

const ID := "suiton_daikodan_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s3140.gd")
const KOYU := ["0A1A2A", "143C60", "1E5A78"]   # ağız içi / göz oyuğu (D paletinin gölgesi)
const UST_ACI := 13.0
const ALT_ACI := -24.0


## Mühürden sonra: ellerin önünde iki kalın su omzu birbirine yaklaşır (salınımda gövdeye dönüşür)
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var sure := minf(0.45, maxf(0.15, rt))
	var h := {"c": c}   # gecikmeli lambda düğümü doğrudan yakalamaz
	pj.after(maxf(0.0, rt - sure), func():
		var c0 = h["c"]
		if not is_instance_valid(c0) or not pj.live(c0):
			return
		var oms: Array = []
		for s in [-1.0, 1.0]:
			var m := S.mi(v, "omuz", "D", {"akis": 2.0, "dalga": 0.05, "salinim": 0.05})
			O.sahne().add_child(m)
			m.scale = Vector3(s, 1, 1) * 0.05
			oms.append([m, s])
		var p := S.parca(c0.global_position)
		p.tik = func(n: S.Parca, _dt: float) -> void:
			var cc = h["c"]
			if not is_instance_valid(cc):
				n.bitir(0.05)
				return
			var f: Vector3 = cc.face_dir()
			var yan := f.cross(Vector3.UP).normalized()
			var k := clampf(n.t / sure, 0.0, 1.0)
			for e in oms:
				var m: MeshInstance3D = e[0]
				var s: float = e[1]
				m.global_position = cc.global_position + Vector3.UP * (1.25 + 0.15 * k) + f * (0.9 + 0.5 * k) + yan * s * lerpf(1.3, 0.35, k * k)
				S.yonelt(m, (f - yan * s * 0.6).normalized())
				m.scale = Vector3(s, 1, 1) * lerpf(0.3, 1.0, S.ease_out(k * 1.6))
				m.set_instance_shader_parameter("sonum", clampf((n.t - sure) / 0.1, 0.0, 1.0))
		p.omur = sure + 0.1
		p.sonme = 0.01
		p.tree_exiting.connect(func():
			for e in oms:
				if is_instance_valid(e[0]):
					(e[0] as Node).queue_free())
		Sfx.play("water", c0.global_position, 0.55, 0.5))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var d = Jutsu._aim(c, t)
	var shark := _govde(v)
	var pr = pj.shot(c, c.global_position + Vector3.UP * 1.6 + d * 2.0, d, 20.0, shark, pj.inf(c, "suiton_daikodan_no_jutsu", 1.8, {"knock": 18.0, "launch": 4.0, "kind": "heavy"}), pj.tg(c, t, 40.0), false, 3.0, func(pos, _tg):
		_isir(v, pos, shark, d))
	pr.radius = 1.8
	var cw = weakref(c)
	var yas := [0.0, 0.0, 0.0]
	pr.on_tick = func(p, dt):
		yas[0] += dt
		_yuz(shark, yas, dt, p)
		var cc: Node3D = cw.get_ref()
		if cc == null:
			return
		for n in pj.get_tree().current_scene.get_children():
			if n is Projectile and n != p and not n.dead and Combat.hostile(cc, n.shooter) and n.global_position.distance_to(p.global_position) < 3.5:
				var np: Vector3 = n.global_position
				n.queue_free()
				shark.scale *= 1.15
				p.info["dmg"] = float(p.info["dmg"]) * 1.2
				_yut(np, yas)
				pj.chakra_gain(cc, 6.0)
	Sfx.play("water", c.global_position, 0.6)
	Sfx.play("water", c.global_position, 0.4, 0.7)   # kalın göğüs rezonansı


## Gövde: kök (-Z ileri) altında menteşe pivotları, kuyruk pivotu, ayrı iz kökü
static func _govde(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	var g := Node3D.new()
	g.name = "g"
	kok.add_child(g)
	g.add_child(S.mi(v, "govde", "D", {"akis": 1.6, "dalga": 0.04, "salinim": 0.04}))
	var ic := O.mi(v, "ic", O.su(KOYU), {"akis": 0.5, "dalga": 0.0, "kopuk": 0.0})
	g.add_child(ic)
	for ad in ["ust", "alt"]:
		var pv := Node3D.new()
		pv.name = ad
		g.add_child(pv)
		pv.add_child(S.mi(v, ad, "D", {"akis": 1.4, "dalga": 0.03, "salinim": 0.0}))
		pv.add_child(S.mi(v, "sert_dis_" + ad, "J", {"akis": 0.0, "dalga": 0.0, "kopuk": 1.0}, 0.3))
		if ad == "ust":
			pv.add_child(O.mi(v, "goz", O.su(KOYU), {"dalga": 0.0, "kopuk": 0.0}))
	var kp := Node3D.new()
	kp.name = "kuyruk"
	kp.position = Vector3(0, 0.08, 4.3)
	g.add_child(kp)
	kp.add_child(S.mi(v, "kuyruk", "D", {"akis": 2.0, "dalga": 0.04, "salinim": 0.06}))
	var iz := Node3D.new()   # ayrı kök: kuyrukla dönmez, gövdenin ardında kalır
	iz.name = "iz"
	iz.position = Vector3(0, 0.1, 5.4)
	kok.add_child(iz)
	iz.add_child(S.mi(v, "iz", "D", {"akis": 4.0, "dalga": 0.06, "salinim": 0.25, "kopuk": 1.0}))
	g.scale = Vector3.ONE * 0.12
	return kok


## Yüzüş: 0.15 sn'de büyür, ağır kuyruk yavaş ve geniş savrulur, gövde karşı yöne hafif kıvrılır, çene nefes alır
static func _yuz(kok: Node3D, yas: Array, dt: float, p) -> void:
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var t: float = yas[0]
	g.scale = Vector3.ONE * lerpf(0.12, 1.0, S.ease_out(t / 0.15))
	var kp: Node3D = g.get_node("kuyruk")
	kp.rotation.y = sin(t * 3.6) * 0.42
	g.rotation.y = -sin(t * 3.6 - 0.6) * 0.06
	var u: Node3D = g.get_node("ust")
	var a: Node3D = g.get_node("alt")
	var nef := sin(t * 2.2)
	var kap: float = yas[1]
	yas[1] = maxf(0.0, kap - dt * 5.0)
	u.rotation.x = deg_to_rad(2.5 * nef - UST_ACI * 0.9 * kap)
	a.rotation.x = deg_to_rad(-3.5 * nef - ALT_ACI * 0.9 * kap)
	var iz: Node3D = kok.get_node_or_null("iz")
	if iz:
		iz.scale = Vector3.ONE * clampf(t / 0.3, 0.05, 1.0) * g.scale.x
		iz.position.x = -sin(t * 3.6 - 1.2) * 0.4
	# alçakta uçarken altındaki su / çimen tepki verir
	yas[2] += dt
	if float(yas[2]) > 0.12:
		yas[2] = 0.0
		var pos: Vector3 = p.global_position
		var wl := WaterWaves.surface_at(pos, 2.5)
		if not is_nan(wl):
			WaterWaves.react(Vector3(pos.x, wl, pos.z), 1.4, "water")
		else:
			var yer := Game.terrain_height(pos.x, pos.z)
			if pos.y - yer < 2.6:
				O.YI.ekle(Vector3(pos.x, yer, pos.z), 1.6, O.YI.SU, 2.0, -p.global_basis.z, 0.6)


## Mermi yutma: çene anlık kapanıp açılır (_yuz içinde kapanma değeri söner), yutulan yerde damla
static func _yut(np: Vector3, yas: Array) -> void:
	yas[1] = 1.0
	S.damla(np, 12, 0.3, Vector3.UP, 70.0, 2.0, 5.0, "D")
	Sfx.play("water", np, 1.3, 0.5)


## Isırık: çeneler kapanır (0.08) → üst çene çöker, iki yana büyük su tabakası açılır, yerde taç + ıslak leke
static func _isir(v: Dictionary, pos: Vector3, kok: Node3D, d: Vector3) -> void:
	var ileri := S.duz(d)
	var ol: float = clampf(kok.scale.x, 1.0, 2.0) if is_instance_valid(kok) else 1.0
	var yerY: float = Game.jutsu_floor_at(pos).y
	var yerde := pos.y - yerY < 4.0
	var uzak := O.kamera_uzak(pos)
	# çeneler (kopya): kapanır ve üst çene çöker
	var p := S.parca(pos - ileri * 0.4, ileri)
	p.scale = Vector3.ONE * ol
	var cu := Node3D.new()
	var ca := Node3D.new()
	p.add_child(cu)
	p.add_child(ca)
	var um := S.mi(v, "ust", "D", {"akis": 2.0, "dalga": 0.05})
	var am := S.mi(v, "alt", "D", {"akis": 2.0, "dalga": 0.05})
	var ud := S.mi(v, "sert_dis_ust", "J", {"kopuk": 1.0}, 0.3)
	var ad := S.mi(v, "sert_dis_alt", "J", {"kopuk": 1.0}, 0.3)
	cu.add_child(um); cu.add_child(ud)
	ca.add_child(am); ca.add_child(ad)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var k := clampf(n.t / 0.08, 0.0, 1.0)
		cu.rotation.x = deg_to_rad(-UST_ACI * k)
		ca.rotation.x = deg_to_rad(-ALT_ACI * k)
		var co := clampf((n.t - 0.08) / 0.3, 0.0, 1.0)   # üst çene çöker
		cu.scale = Vector3(1.0 + 0.3 * co, 1.0 - 0.8 * co, 1.0 + 0.15 * co)
		cu.position.y = -0.5 * co
		for m in [um, ud]:
			(m as MeshInstance3D).set_instance_shader_parameter("sonum", co * co)
		var sa := clampf((n.t - 0.14) / 0.3, 0.0, 1.0)
		for m in [am, ad]:
			(m as MeshInstance3D).set_instance_shader_parameter("sonum", sa)
	p.omur = 0.5
	p.sonme = 0.01
	# iki yana açılan büyük su tabakası
	var kn := S.parca(Vector3(pos.x, (yerY if yerde else pos.y - 1.0), pos.z), ileri)
	kn.scale = Vector3.ONE * ol
	var ks: Array = []
	for s in [-1.0, 1.0]:
		var m := S.mi(v, "kanat", "D", {"akis": 3.0, "dalga": 0.08, "salinim": 0.12, "kopuk": 1.0})
		kn.add_child(m)
		m.scale = Vector3(s * 0.1, 0.1, 0.3)
		ks.append([m, s])
	kn.tik = func(n: S.Parca, _dt: float) -> void:
		var a := S.ease_out((n.t - 0.06) / 0.3)
		var son := clampf((n.t - 0.45) / 0.45, 0.0, 1.0)
		for e in ks:
			var m: MeshInstance3D = e[0]
			m.scale = Vector3(float(e[1]) * maxf(0.05, a) * (1.0 + 0.2 * son), maxf(0.05, a) * (1.0 - 0.4 * son), 0.4 + 0.6 * a)
			m.set_instance_shader_parameter("sonum", son)
	kn.omur = 0.92
	kn.sonme = 0.01
	if yerde:
		var tc := S.parca(Vector3(pos.x, yerY, pos.z), ileri)
		var tm := S.mi(v, "tac", "D", {"akis": 2.5, "dalga": 0.06, "salinim": 0.08, "kopuk": 1.0})
		tc.add_child(tm)
		tc.tik = func(n: S.Parca, _dt: float) -> void:
			var a := S.ease_out((n.t - 0.1) / 0.25)
			var son := clampf((n.t - 0.4) / 0.5, 0.0, 1.0)
			tm.scale = Vector3(ol * (0.4 + 0.8 * a + 0.3 * son), maxf(0.03, ol * a * (1.0 - 0.6 * son)), ol * (0.4 + 0.8 * a + 0.3 * son))
			tm.set_instance_shader_parameter("sonum", son)
		tc.omur = 0.92
		tc.sonme = 0.01
		S.islak(v, "islak", pos, Vector2.ONE * 12.0, 6.0, d)
	S.damla(pos + Vector3.UP * 0.5, 60 if uzak < 25.0 else 24, 1.6, Vector3.UP, 100.0, 5.0, 11.0, "D")
	Sfx.play("water", pos, 0.5, 1.0)
	Sfx.play("boom", pos, 0.55, 0.35)
