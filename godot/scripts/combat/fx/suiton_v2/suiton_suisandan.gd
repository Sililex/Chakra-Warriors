extends RefCounted
## Suiton: Suisandan v2 (Suiton rehberi kart 061): ağız önünde tek sıkışmış su kütlesi toplanır; ayrıldığı anda beş küçük dolgun
## mermi yelpaze açar (kütle her çıkışta küçülür); her temas yüzeyinde küçük yıldız sıçraması, yerde kısa ıslak leke.
## Oynanış eskisiyle birebir (suiton_g13.suisandan): meşguliyet 0.8, menzil 22, 5 mermi 0.1 sn arayla, ağızdan yana (k-2)*0.27 kayık,
## yön (k-2)*0.08 rad yelpaze, hız 32, ömür 1.2, güdüm hedefe (dönüş 3.0), hasar 0.25, itme 2, hafif. Hepsi yapay zekâ için de aynı.
## Görsel: plan/blender/suiton/v2/suiton_suisandan.py → data/fx_suiton_suisandan.bin (mermi, iz, kütle, taç, ıslak doku).

const ID := "suiton_suisandan"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const SO := preload("res://scripts/combat/fx/suiton_v2/s6170_ortak.gd")
## atış hareketi: eski breath + kendi klibi 60 kare/sn (hazırlık 0.3, toparlanma 0.7 eskisiyle aynı)
const PANIM := {"bl": "k_suiton_suisandan", "pre": 0.3, "post": 0.7}


## Mühürden sonra: ağız önünde kütle toplanır (salınımdan önceki son 0.3 sn), salınımla beş parçaya bölünürken küçülür
static func form(pj, c: Node3D, rt: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var t0 := maxf(0.0, rt - 0.3)
	var h := {"c": c}
	pj.after(t0, func():
		var cc = SO.al(h, "c")
		if cc == null or not pj.live(cc):
			return
		var k := O.mi(v, "kutle", O.su("J"), {"dalga": 0.025, "akis": 2.5, "kopuk": 1.0})
		O.sahne().add_child(k)
		k.scale = Vector3.ONE * 0.05
		Sfx.play("water", pj._mouth_pos(cc), 1.6, 0.35)
		var sure := (rt - t0) + 0.5
		O.surec(k, sure, func(x: float):
			var c2 = SO.al(h, "c")
			if c2 == null:
				k.visible = false
				return
			var fd: Vector3 = c2.face_dir()
			k.global_position = pj._mouth_pos(c2) + fd * 0.32
			k.look_at(k.global_position + fd, Vector3.UP)
			var b := clampf(x / maxf(rt - t0, 0.01), 0.0, 1.0)
			var s := 0.05 + 0.95 * (1.0 - pow(1.0 - b, 3.0))
			var ayr := clampf((x - (rt - t0)) / 0.45, 0.0, 1.0)   # beş çıkışta kademeli küçülür
			var kad := floorf(ayr * 5.0) / 5.0
			s *= 1.0 - 0.8 * kad
			var titre := 1.0 + 0.07 * sin(x * 60.0) * (1.0 - ayr)   # sıkışan basınç
			k.scale = Vector3(s * titre, s / titre, s * (1.0 + 0.25 * b))
			k.set_instance_shader_parameter("sonum", clampf((ayr - 0.8) / 0.2, 0.0, 1.0))))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	var h := {"c": c, "t": tt}   # sonra çalışan lambdalar düğümü sözlükten alır
	for k in 5:
		pj.after(k * 0.1, func():
			var cc = SO.al(h, "c")
			if cc == null or not pj.live(cc):
				return
			var t2 = SO.al(h, "t")
			var from: Vector3 = pj._mouth_pos(cc) + cc.face_dir().cross(Vector3.UP) * ((k - 2) * 0.27)
			var dir: Vector3 = pj.aim_at(cc, t2, from).rotated(Vector3.UP, (k - 2) * 0.08)
			var hk := {"kok": _govde(v, O.kamera_uzak(from))}
			var son := [dir]
			var pr = pj.shot(cc, from, dir, 32.0, hk["kok"], pj.inf(cc, ID, 0.25, {"knock": 2.0, "kind": "light", "element": "suiton"}), t2, false, 1.2, func(p, hd):
				_carp(v, p, hd, son[0]))
			if pr:
				var yas := [0.0, 0.0]
				pr.on_tick = func(p, dt: float) -> void:
					yas[0] += dt
					if p.vel.length() > 0.1:
						son[0] = p.vel.normalized()
					var kk = SO.al(hk, "kok")
					if kk:
						_ucus(p, kk, v, yas, dt))
	Sfx.play("water", c.global_position, 1.3)   # tek toplu püskürtü


## Gövde (-Z ileri): mermi + ayrı kökte iz
static func _govde(v: Dictionary, uzak: float) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var g := O.mi(v, "mermi", O.su("J"), {"dalga": 0.02, "akis": 3.0, "salinim": 0.03})
	g.name = "g"
	kok.add_child(g)
	if uzak < 45.0:
		var iz := O.mi(v, "iz", O.su("J"), {"dalga": 0.01, "akis": 4.0, "salinim": 0.05})
		iz.name = "iz"
		kok.add_child(iz)
	g.scale = Vector3(0.45, 0.45, 2.2)   # ağızdan çıkış boynu: ilk karelerde ince uzun
	return kok


## İlk 0.07 sn ağızdan kopan ince boyun → dolgun mermi; hızlanırken önü basık, arkası uzar; seyrek damla geride kalır
static func _ucus(p, kok: Node3D, v: Dictionary, yas: Array, dt: float) -> void:
	var t: float = yas[0]
	var g: Node3D = kok.get_node_or_null("g")
	if g == null:
		return
	var u := clampf(t / 0.07, 0.0, 1.0)
	u = u * u * (3.0 - 2.0 * u)
	var nefes := 1.0 + 0.05 * sin(t * 31.0)
	g.scale = Vector3(0.45, 0.45, 2.2).lerp(Vector3(1.0 * nefes, 0.94 / nefes, 1.12), u)
	var iz: Node3D = kok.get_node_or_null("iz")
	if iz:
		iz.scale = Vector3(1, 1, clampf(t / 0.12, 0.05, 1.0))
	yas[1] += dt
	if yas[1] > 0.12 and t > 0.08 and O.kamera_uzak(p.global_position) < 25.0:
		yas[1] = 0.0
		var d := O.damla(2, 0.05, p.global_basis.z + Vector3(0, -0.4, 0), 25.0, 0.5, 1.5, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(d)
		d.global_position = p.global_position + p.global_basis.z * 0.5
		d.get_tree().create_timer(1.0).timeout.connect(d.queue_free)
	var wl := WaterWaves.surface_at(p.global_position, 0.6)
	if not is_nan(wl) and yas[1] < dt * 1.5:
		WaterWaves.react(Vector3(p.global_position.x, wl, p.global_position.z), 0.4)


## Temas: ön yüz ezilir (+0-0.06), yedi kollu yıldız taç açılır (+0.06-0.22), kollar damlaya dönüp söner; yerde kısa ıslak leke
static func _carp(v: Dictionary, at: Vector3, hedef: Node3D, ileri: Vector3) -> void:
	if v.is_empty():
		return
	var uzak := O.kamera_uzak(at)
	var yerde: bool = hedef == null and SO.yerde(at, 0.6)
	var n := Vector3.UP if yerde else -ileri
	var wl := WaterWaves.surface_at(at, 0.8)
	if not is_nan(wl):
		WaterWaves.react(Vector3(at.x, wl, at.z), 0.7)
	# ezilen gövde
	var ez := O.mi(v, "mermi", O.su("J"), {"dalga": 0.02})
	O.sahne().add_child(ez)
	ez.global_position = at - ileri * 0.15
	ez.look_at(ez.global_position + ileri, Vector3.UP if absf(ileri.y) < 0.95 else Vector3.RIGHT)
	O.surec(ez, 0.12, func(x: float):
		var u := clampf(x / 0.06, 0.0, 1.0)
		ez.scale = Vector3(1.0 + 0.7 * u, 1.0 + 0.7 * u, 1.0 - 0.75 * u)
		ez.set_instance_shader_parameter("sonum", clampf((x - 0.04) / 0.08, 0.0, 1.0)))
	# yıldız taç
	var tc := O.mi(v, "tac", O.su("J"), {"dalga": 0.02, "salinim": 0.02, "kopuk": 1.0})
	O.sahne().add_child(tc)
	tc.global_transform = Transform3D(SO.taban(n).rotated(n.normalized(), randf() * TAU), at + n * 0.03)
	var s := randf_range(0.85, 1.15)
	O.surec(tc, 0.6, func(x: float):
		var ac := 1.0 - pow(1.0 - clampf((x - 0.03) / 0.16, 0.0, 1.0), 3.0)
		var cok := clampf((x - 0.22) / 0.38, 0.0, 1.0)
		tc.scale = Vector3(s * (0.15 + 0.95 * ac), s * (0.3 + 0.9 * ac - 0.6 * cok), s * (0.15 + 0.95 * ac))
		tc.set_instance_shader_parameter("sonum", cok * cok))
	if uzak < 40.0:
		var d := O.damla(8 if uzak < 15.0 else 4, 0.08, n + Vector3(0, 0.5, 0), 55.0, 1.5, 3.5, ["E1FFFF", "40C5DE"])
		O.sahne().add_child(d)
		d.global_position = at + n * 0.1
		d.get_tree().create_timer(1.2).timeout.connect(d.queue_free)
	if yerde:
		SO.islak(v, "islak", Vector3(at.x, Game.terrain_height(at.x, at.z), at.z), 0.55, 3.0)
		O.YI.ekle(at, 0.6, O.YI.SU, 3.0)
	Sfx.play("water", at, 1.5, 0.35)
