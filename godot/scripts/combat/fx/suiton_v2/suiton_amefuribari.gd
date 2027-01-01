extends RefCounted
## Suiton: Amefuribari v2 (Suiton rehberi kart 062): elden göğe dar bir su sütunu fışkırır, hedefin 11.5 m üstünde dalgalanan su
## tabakası açılır; ondan önce seyrek yuvarlak damlalar kopar, aynı irtifa bandında incelip iğneye döner (yağış ekseni korunur);
## yere saplanan uç bir kare parlar, arkasındaki sıvı halka halinde noktalara dağılır.
## Oynanış eskisiyle birebir (suiton_g19.amefuribari): meşguliyet 0.7, menzil 26, 50 iğne 0.3 + rastgele 1.2 sn içinde, yarısı hedefin
## hemen üstüne (yarıçap 1.2, öbürleri 4.5), 11 m'den yere (yer + 0.8 hedefli) hız 40, ömür 0.4, hasar 0.05, itme 0.3, hafif, kanama 1.
## Görsel: plan/blender/suiton/v2/suiton_amefuribari.py → data/fx_suiton_amefuribari.bin

const ID := "suiton_amefuribari"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const SO := preload("res://scripts/combat/fx/suiton_v2/s6170_ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	var tt = pj.tg(c, t, 26.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	if not v.is_empty():
		_fiskir(v, pj.hand_pos(c))
		_tabaka(v, at + Vector3.UP * 11.5)
	var h := {"c": c, "t": tt}   # sonra çalışan lambdalar düğümü sözlükten alır
	for k in 50:
		pj.after(0.3 + randf() * 1.2, func():
			var cc = SO.al(h, "c")
			if cc == null:
				return
			var t2 = SO.al(h, "t")
			var r = 1.2 if k % 2 == 0 else 4.5   # yarısı hedefin hemen üstüne yoğunlaşır
			var base = t2.global_position if (t2 != null and pj.live(t2) and k % 2 == 0) else at
			var q = Vector3(base.x, at.y, base.z) + Vector3(randf_range(-r, r), 11.0, randf_range(-r, r))
			var buyuk := 1.4 if k % 5 == 0 else 1.0
			var hk := {"kok": _govde(v, buyuk)}
			var pr = pj.shot(cc, q, (pj.gp(q) + Vector3.UP * 0.8 - q).normalized(), 40.0, hk["kok"], pj.inf(cc, ID, 0.05, {"knock": 0.3, "kind": "light", "element": "suiton", "bleed": 1.0}), null, false, 0.4, func(p, _h):
				_saplan(pj, v, pj.gp(p), k, buyuk))
			if pr:
				var yas := [0.0]
				pr.on_tick = func(_p, dt: float) -> void:
					yas[0] += dt
					var kk = SO.al(hk, "kok")
					if kk:
						_donus(kk, yas[0], buyuk))
	Sfx.play("water", at, 1.4)
	pj.after(0.55, func():
		Sfx.play("water", at + Vector3.UP * 6.0, 2.2, 0.5))   # yağmurdan tiz çiziklere geçiş


## Elden göğe dar sütun: 0.18 sn'de 3 m uzar, tepesi parmaklara ayrılıp kopar, sütun yukarı çekilerek çözülür
static func _fiskir(v: Dictionary, el: Vector3) -> void:
	var f := O.mi(v, "fiskir", O.su("J"), {"dalga": 0.03, "akis": 5.0, "salinim": 0.05})
	O.sahne().add_child(f)
	f.global_position = el
	f.rotation.y = randf() * TAU
	O.surec(f, 0.7, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.18, 0.0, 1.0), 3.0)
		var kalk := clampf((x - 0.25) / 0.45, 0.0, 1.0)
		f.scale = Vector3(1.0 - 0.4 * kalk, maxf(0.02, u) * (1.0 + 0.6 * kalk), 1.0 - 0.4 * kalk)
		f.global_position = el + Vector3.UP * kalk * kalk * 4.0
		f.set_instance_shader_parameter("sonum", kalk))
	if O.kamera_uzak(el) < 30.0:
		var d := O.damla(6, 0.1, Vector3.UP, 30.0, 1.0, 3.0, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(d)
		d.global_position = el
		d.get_tree().create_timer(1.2).timeout.connect(d.queue_free)


## Hedefin üstünde su tabakası (eski bulutun süresi: 0.3 doğuş, 1.6 ömür, 0.4 sönme): yanlardan açılır, dalgalanır, sonra büzülüp çözülür
static func _tabaka(v: Dictionary, p: Vector3) -> void:
	var tb := O.mi(v, "tabaka", O.su("J", 0.62), {"dalga": 0.12, "akis": 0.8, "salinim": 0.0})
	O.sahne().add_child(tb)
	tb.global_position = p
	tb.rotation.y = randf() * TAU
	var R := 5.5
	O.surec(tb, 2.0, func(x: float):
		var ac := 1.0 - pow(1.0 - clampf(x / 0.3, 0.0, 1.0), 3.0)
		var son := clampf((x - 1.6) / 0.4, 0.0, 1.0)
		var dal := 1.0 + 0.04 * sin(x * 7.0)
		tb.scale = Vector3(R * maxf(0.05, ac) * dal * (1.0 - 0.3 * son), R * 0.9 * (0.3 + 0.7 * ac), R * maxf(0.05, ac) / dal * (1.0 - 0.3 * son))
		tb.rotation.y += 0.15 / 60.0
		tb.set_instance_shader_parameter("sonum", son))


## Mermi gövdesi: önce yuvarlak damla, sonra iğne (-Z düşüş yönü)
static func _govde(v: Dictionary, s: float) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var d := O.mi(v, "damla", O.su("J"), {"dalga": 0.0, "akis": 2.0})
	d.name = "d"
	d.scale = Vector3.ONE * s
	kok.add_child(d)
	var i := O.mi(v, "igne", O.su("J"), {"dalga": 0.0, "akis": 6.0, "salinim": 0.02})
	i.name = "i"
	i.scale = Vector3(s, s, 0.01)
	i.visible = false
	kok.add_child(i)
	return kok


## 0-0.07 sn damla (hafif sallanır) → 0.07-0.12 incelip uzar → iğne (uç önde); bütün damlalar aynı yükseklik bandında döner
static func _donus(kok: Node3D, t: float, s: float) -> void:
	var d: Node3D = kok.get_node_or_null("d")
	var i: Node3D = kok.get_node_or_null("i")
	if d == null or i == null:
		return
	if t < 0.07:
		var w := 1.0 + 0.08 * sin(t * 70.0)
		d.scale = Vector3(w, 1.0 / w, 1.0) * s
	elif t < 0.12:
		var u := (t - 0.07) / 0.05
		d.scale = Vector3(1.0 - 0.6 * u, 1.0 - 0.6 * u, 1.0 + 2.2 * u) * s
		i.visible = u > 0.4
		i.scale = Vector3(s, s, s * maxf(0.01, (u - 0.4) / 0.6))
	else:
		d.visible = false
		i.visible = true
		i.scale = Vector3.ONE * s


## Saplanma: iğne yere girer, ucu bir kare parlar; arkadaki sıvı halka halinde noktalara yayılır; kısa ıslak iz
static func _saplan(pj, v: Dictionary, g: Vector3, k: int, s: float) -> void:
	if v.is_empty():
		return
	var uzak := O.kamera_uzak(g)
	var ig := O.mi(v, "igne", O.su("J"), {"kopuk": 3.0, "dalga": 0.0})
	O.sahne().add_child(ig)
	ig.global_position = g + Vector3.UP * 0.35 * s
	ig.look_at(g - Vector3.UP, Vector3.FORWARD)
	ig.rotate_object_local(Vector3.RIGHT, randf_range(-0.15, 0.15))
	ig.scale = Vector3.ONE * s
	var hn := {}
	if uzak < 45.0:
		var nk := O.mi(v, "nokta", O.su("J"), {"dalga": 0.0, "kopuk": 1.0})
		O.sahne().add_child(nk)
		nk.global_position = g + Vector3.UP * 0.02
		nk.rotation.y = randf() * TAU
		hn["n"] = nk
	O.surec(ig, 0.45, func(x: float):
		ig.set_instance_shader_parameter("kopuk", 3.0 if x < 1.0 / 60.0 else 0.0)   # tek kare parlama
		ig.global_position = g + Vector3.UP * (0.35 - 0.2 * clampf(x / 0.1, 0.0, 1.0)) * s
		ig.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.33, 0.0, 1.0))
		var nk = SO.al(hn, "n")
		if nk:
			var u := 1.0 - pow(1.0 - clampf((x - 0.02) / 0.2, 0.0, 1.0), 2.0)
			nk.scale = Vector3(0.12 + 0.45 * u, 1.0 - 0.6 * clampf((x - 0.2) / 0.25, 0.0, 1.0), 0.12 + 0.45 * u) * s
			nk.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.23, 0.0, 1.0))
			if x > 0.44:
				nk.queue_free())
	var wl := WaterWaves.surface_at(g, 0.6)
	if not is_nan(wl):
		WaterWaves.react(Vector3(g.x, wl, g.z), 0.35)
	elif k % 4 == 0:
		SO.islak(v, "islak", g, 0.35 * s, 2.5)
		O.YI.ekle(g, 0.5, O.YI.SU, 2.5)
