extends RefCounted
## Suiton: Abare Kurage v2 (Suiton rehberi kart 064): yapanın üstünde dört denizanası toplanır (çan yükselir, lifler sarkar), sırayla hedefe
## süzülür: çan nabız gibi kasılıp gevşer, lifler gecikmeli kıvrılır, kasılmada çeperde dar beyaz gerilim bandı; temasta çan içe çöker,
## radyal su halkasıyla tersine açılır. Şifa sürümünden sivri taraklı çeper ve ani çöküşle ayrılır.
## Oynanış eskisiyle birebir (suiton_g20.abare_kurage): meşguliyet 0.8, menzil 24, 4 mermi: k*0.15'te toplanma, 0.15+k*0.15'te atış,
## yapanın 2 m üstünden yana (k-1.5)*1.5 aralıkla; hız 12, güdüm hedefe (dönüş 3.0), ömür 2.5, hasar 0.5, itme 8, ağır, sersemletme 0.5;
## yere yakın (3.5 m) çarpınca SavasSuyu.bas(1.5) aynı. Görünüş 0.25 sn'de 0.2'den tam boya büyür (eski gibi).
## Görsel: plan/blender/suiton/v2/suiton_abare_kurage.py → data/fx_suiton_abare_kurage.bin

const ID := "suiton_abare_kurage"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const SO := preload("res://scripts/combat/fx/suiton_v2/s6170_ortak.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 24.0)
	var h := {"c": c, "t": tt}   # sonra çalışan lambdalar düğümü sözlükten alır
	for k in 4:
		var pre = c.global_position + Vector3.UP * 2.0 + c.face_dir().cross(Vector3.UP) * (k - 1.5) * 1.5
		var fd0: Vector3 = c.face_dir()
		pj.after(k * 0.15, func():
			_topla(v, pre, fd0))
		pj.after(0.15 + k * 0.15, func():
			var cc = SO.al(h, "c")
			if cc == null or not pj.live(cc):
				return
			var t2 = SO.al(h, "t")
			var from = cc.global_position + Vector3.UP * 2.0 + cc.face_dir().cross(Vector3.UP) * (k - 1.5) * 1.5
			var hk := {"kok": _govde(v)}
			var pr = pj.shot(cc, from, pj.aim_at(cc, t2, from), 12.0, hk["kok"], pj.inf(cc, ID, 0.5, {"knock": 8.0, "kind": "heavy", "element": "suiton", "stun": 0.5}), t2, false, 2.5, func(p, _hd):
				var g: Vector3 = pj.gp(p)
				var yakin: bool = p.y - g.y < 3.5
				_carp(v, g if yakin else p - Vector3.UP * 1.2, p, yakin)
				Sfx.play("water", p, 1.1)
				if yakin:
					SavasSuyu.bas(g, 1.5))
			if pr:
				pr.homing_turn = 3.0
				var yas := [0.0, randf() * 0.6]
				pr.on_tick = func(_p, dt: float) -> void:
					yas[0] += dt
					var kk = SO.al(hk, "kok")
					if kk:
						_nabiz(kk, yas[0], yas[1]))
	Sfx.play("water", c.global_position, 0.9)


## Toplanma: çan aşağıdan (göğüs hizasından) süzülüp yükselir, lifler aşağı sarkar; atışta mermi aynı yerden devralır
static func _topla(v: Dictionary, pre: Vector3, fd: Vector3) -> void:
	if v.is_empty():
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = pre
	kok.look_at(pre + Vector3.UP, fd if absf(fd.y) < 0.9 else Vector3.FORWARD)   # tepe yukarı (model -Z = tepe)
	var cn := O.mi(v, "can", O.su("D"), {"dalga": 0.02, "akis": 1.2})
	var lf := O.mi(v, "lif", O.su("D"), {"dalga": 0.01, "akis": 1.5, "salinim": 0.12})
	kok.add_child(cn)
	kok.add_child(lf)
	O.surec(kok, 0.17, func(x: float):
		var u := clampf(x / 0.15, 0.0, 1.0)
		kok.global_position = pre - Vector3.UP * 0.8 * (1.0 - u) * (1.0 - u)
		cn.scale = Vector3.ONE * (0.05 + 0.15 * u)
		lf.scale = Vector3(0.2 * u, 0.2 * u, 0.25 * u * u))
	Sfx.play("water", pre, 1.5, 0.3)


## Mermi gövdesi (-Z = çan tepesi = uçuş yönü): çan + ayrı kökte lifler
static func _govde(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var cn := O.mi(v, "can", O.su("D"), {"dalga": 0.025, "akis": 1.2})
	cn.name = "can"
	kok.add_child(cn)
	var lf := O.mi(v, "lif", O.su("D"), {"dalga": 0.01, "akis": 1.5, "salinim": 0.12})
	lf.name = "lif"
	kok.add_child(lf)
	kok.scale = Vector3.ONE * 0.2
	return kok


## Nabız (0.6 sn): 0.18 sn kasılma (çan daralır ve uzar, çeper beyazlaşır) → gevşeme; lifler 0.12 sn geriden uzayıp kıvrılır
static func _nabiz(kok: Node3D, t: float, ev: float) -> void:
	var b := 1.0 - pow(1.0 - clampf(t / 0.25, 0.0, 1.0), 3.0)   # eski büyüme 0.2 → 1 (0.25 sn)
	kok.scale = Vector3.ONE * (0.2 + 0.8 * b)
	var cn: MeshInstance3D = kok.get_node_or_null("can")
	var lf: MeshInstance3D = kok.get_node_or_null("lif")
	var f := fmod(t + ev, 0.6) / 0.6
	var kas := sin(clampf(f / 0.3, 0.0, 1.0) * PI) if f < 0.3 else 0.0
	if cn:
		cn.scale = Vector3(1.0 - 0.22 * kas, 1.0 - 0.22 * kas, 1.0 + 0.18 * kas)
		cn.set_instance_shader_parameter("kopuk", 1.0 + 0.6 * kas)
	if lf:
		var f2 := fmod(t + ev - 0.12 + 0.6, 0.6) / 0.6
		var k2 := sin(clampf(f2 / 0.3, 0.0, 1.0) * PI) if f2 < 0.3 else 0.0
		lf.scale = Vector3(1.0 - 0.3 * k2, 1.0 - 0.3 * k2, 1.0 + 0.25 * k2)
		lf.position = Vector3(0, 0, 0.12 * kas)


## Temas: çan içe çöker (0.08 sn), sonra tersine açılır (çeper dışa savrulur), radyal su halkası yayılır; yerde ıslak leke
static func _carp(v: Dictionary, nokta: Vector3, p: Vector3, yerde: bool) -> void:
	if v.is_empty():
		return
	var uzak := O.kamera_uzak(nokta)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = nokta + (Vector3.UP * 0.6 if yerde else Vector3.ZERO)
	kok.look_at(kok.global_position + Vector3.UP, Vector3.FORWARD)   # tepe yukarı
	var cn := O.mi(v, "can", O.su("D"), {"dalga": 0.03, "akis": 2.0})
	kok.add_child(cn)
	O.surec(kok, 0.6, func(x: float):
		var c1 := clampf(x / 0.08, 0.0, 1.0)
		var c2 := clampf((x - 0.08) / 0.22, 0.0, 1.0)
		c2 = 1.0 - pow(1.0 - c2, 2.0)
		var r := lerpf(1.0, 0.55, c1) + 1.0 * c2
		var ax := lerpf(1.0, 0.45, c1) - 1.15 * c2   # eksen eksiye geçer: çan tersine döner
		cn.scale = Vector3(r, r, ax if absf(ax) > 0.05 else 0.05)
		cn.set_instance_shader_parameter("kopuk", 1.0 + 1.5 * c1 * (1.0 - c2))
		cn.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.3, 0.0, 1.0)))
	var hl := O.mi(v, "halka", O.su("D"), {"dalga": 0.03, "akis": 3.0, "kopuk": 1.0})
	O.sahne().add_child(hl)
	hl.global_position = nokta + Vector3.UP * 0.05
	if not yerde:
		var n := (p - nokta)
		hl.global_basis = SO.taban(n if n.length() > 0.1 else Vector3.UP)
	hl.rotate_object_local(Vector3.UP, randf() * TAU)
	O.surec(hl, 0.75, func(x: float):
		var u := 1.0 - pow(1.0 - clampf((x - 0.05) / 0.45, 0.0, 1.0), 2.0)
		var R := 0.3 + 2.0 * u
		hl.scale = Vector3(R, 1.0 + 0.6 * sin(u * PI), R)
		hl.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.4, 0.0, 1.0)))
	if uzak < 40.0:
		var d := O.damla(12 if uzak < 15.0 else 5, 0.3, Vector3.UP, 70.0, 2.0, 4.5, ["ADF4EF", "258BAA"])
		O.sahne().add_child(d)
		d.global_position = nokta + Vector3.UP * 0.3
		d.get_tree().create_timer(1.3).timeout.connect(d.queue_free)
	var wl := WaterWaves.surface_at(nokta, 1.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(nokta.x, wl, nokta.z), 1.6)
	elif yerde:
		SO.islak(v, "islak", nokta, 1.3, 4.0)
		O.YI.ekle(nokta, 1.5, O.YI.SU, 4.0)
