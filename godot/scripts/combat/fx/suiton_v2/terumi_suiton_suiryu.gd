extends RefCounted
## Suiton: Suiryūdan (Terumī) v2 (Suiton rehberi kart 070): Mei'nin ağız akışından doğan ince su ejderi. Dudaktan çıkan akıntının ucu
## iki kaşa ayrılır (toplanma); boyun ağızdaki nefes hattından büyür ve başın GERÇEK uçuş yolundan geçer (kökü ağza bağlı kalır, kısa
## kuyruk değil); çene uçarken nefes gibi açılıp kapanır, yele ve bıyık salınır; hedefte çene iki yana yayılır, ortada dik taç.
## Oynanış eskisiyle birebir (suiton_g21.suiryu): meşguliyet 1.2, menzil 30, 0.5 sn'de c + 2 m yukarıdan mermi (hız 22, hasar 1.4,
## itme 14, ağır, yanık 0, takip, ömür 1.8); çarpma yerden 4 m içindeyse yerde taç + ıslak iz (7x7, 12 sn) + SavasSuyu.bas(4), değilse
## p - 1.5 m'de taç. Yapay zekâ da aynı.
## Görsel: plan/blender/suiton/v2/terumi_suiton_suiryu.py → data/fx_terumi_suiton_suiryu.bin

const ID := "terumi_suiton_suiryu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const SO := preload("res://scripts/combat/fx/suiton_v2/s6170_ortak.gd")
const OLC := 1.35   # eski baş ölçeği


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 30.0)
	var h := {"c": c, "t": tt}   # sonra çalışan lambdalar düğümü sözlükten alır
	if not v.is_empty():
		_topla(v, h, pj)
	pj.after(0.5, func():
		var cc = SO.al(h, "c")
		if cc == null or not pj.live(cc):
			return
		var t2 = SO.al(h, "t")
		var from = cc.global_position + Vector3.UP * 2.0
		var kok := Node3D.new()
		var bas: Node3D = null
		var cene: Node3D = null
		if not v.is_empty():
			bas = O.mi(v, "bas", O.su("D"), {"dalga": 0.015, "akis": 2.5, "salinim": 0.06})
			bas.scale = Vector3.ONE * OLC
			kok.add_child(bas)
			cene = O.mi(v, "cene", O.su("D"), {"dalga": 0.01, "akis": 2.5})
			cene.position = Vector3(0.0, -0.12, 0.2) * OLC   # menteşe ensede
			cene.scale = Vector3.ONE * OLC
			kok.add_child(cene)
		var hb := {"kok": kok, "cene": cene, "govde": null}
		var pr = pj.shot(cc, from, pj.aim_at(cc, t2, from), 22.0, kok, pj.inf(cc, ID, 1.4, {"knock": 14.0, "kind": "heavy", "element": "suiton", "burn": 0.0}), t2, false, 1.8, func(p, _hd):
			var g: Vector3 = pj.gp(p)
			var yerde: bool = p.y - g.y < 4.0
			var son: Vector3 = hb.get("yon", Vector3.FORWARD)
			if not v.is_empty():
				_carp(v, g if yerde else p - Vector3.UP * 1.5, son)
				_govde_coz(hb)
			if yerde:
				if not v.is_empty():
					SO.islak(v, "islak", g, 3.5, 12.0)
					O.YI.ekle(g, 3.5, O.YI.SU, 12.0)
				SavasSuyu.bas(g, 4.0)
			Sfx.play("water", p, 0.7))
		if pr and not v.is_empty():
			var gv := SO.yol_govde(v, "govde", "D", 1.0, 0.6, {"dalga": 0.02, "akis": 3.0, "salinim": 0.04})
			SO.yol_prm(gv, "kalin", OLC)
			hb["govde"] = gv
			gv.get_tree().create_timer(3.4).timeout.connect(func(): _govde_coz(hb))   # mermi çarpmadan sönerse boyun da çözülür
			var gecmis: Array = [from]   # başın gerçek yolu (dünya noktaları)
			var yas := [0.0]
			pr.on_tick = func(p, dt: float) -> void:
				yas[0] += dt
				if p.vel.length() > 0.1:
					hb["yon"] = p.vel.normalized()
				var kk = SO.al(hb, "kok")
				if kk == null:
					return
				var hp: Vector3 = kk.global_position
				if hp.distance_to(gecmis[gecmis.size() - 1]) > 0.35:
					gecmis.append(hp)
					if gecmis.size() > 80:
						gecmis.pop_front()
				var cn = SO.al(hb, "cene")
				if cn:   # nefes gibi açılıp kapanan çene
					cn.rotation.x = -(0.12 + 0.18 * (0.5 + 0.5 * sin(yas[0] * 9.0)))
				var g2 = SO.al(hb, "govde")
				var c3 = SO.al(h, "c")
				if g2 == null:
					return
				var mouth: Vector3 = (pj._mouth_pos(c3) if (c3 != null and pj.live(c3)) else gecmis[0])
				g2.set_instance_shader_parameter("sonum", 0.0)
				SO.yol_ver(g2, _boyun(hp - hb.get("yon", Vector3.FORWARD) * 0.45 * OLC, gecmis, mouth)))
	Sfx.play("water", c.global_position, 0.7)


## Boyun noktaları: baş ensesinden geriye başın izlediği yol, en sonda ağız (24 nokta; ilk = baş)
static func _boyun(ense: Vector3, gecmis: Array, mouth: Vector3) -> PackedVector3Array:
	var yol: Array = [ense]
	for i in range(gecmis.size() - 1, -1, -1):
		if (gecmis[i] as Vector3).distance_to(yol[yol.size() - 1]) > 0.2:
			yol.append(gecmis[i])
	yol.append(mouth)
	# yay boyunca eşit aralıklı 24 nokta
	var uz := 0.0
	var top: Array = [0.0]
	for i in range(1, yol.size()):
		uz += (yol[i] as Vector3).distance_to(yol[i - 1])
		top.append(uz)
	var o := PackedVector3Array()
	if uz < 0.01:
		for i in 24:
			o.append(ense.lerp(mouth, i / 23.0))
		return o
	var j := 1
	for i in 24:
		var s := uz * i / 23.0
		while j < yol.size() - 1 and float(top[j]) < s:
			j += 1
		var a: float = top[j - 1]
		var b: float = top[j]
		var f := 0.0 if b - a < 1e-4 else (s - a) / (b - a)
		o.append((yol[j - 1] as Vector3).lerp(yol[j], f))
	return o


## Çarpınca boyun ağızdan başa doğru çözülür (ağız ucu önce kopar), 0.45 sn
static func _govde_coz(hb: Dictionary) -> void:
	var g = SO.al(hb, "govde")
	if g == null:
		return
	hb["govde"] = null
	O.surec(g, 0.45, func(x: float):
		g.set_instance_shader_parameter("sonum", clampf(x / 0.45, 0.0, 1.0)))


## Toplanma: dudaktan çıkan akıntı ucu iki kaşa ayrılır (0.5 sn ağızda, yüze dönük)
static func _topla(v: Dictionary, h: Dictionary, pj) -> void:
	var tp := O.mi(v, "topla", O.su("D"), {"dalga": 0.02, "akis": 4.0, "salinim": 0.04, "sonum": 1.0})
	O.sahne().add_child(tp)
	O.surec(tp, 0.55, func(x: float):
		var cc = SO.al(h, "c")
		if cc == null:
			tp.visible = false
			return
		var fd: Vector3 = cc.face_dir()
		var m: Vector3 = pj._mouth_pos(cc)
		tp.global_position = m + fd * 0.1
		tp.look_at(m + fd * 2.0, Vector3.UP)
		var ac := clampf(x / 0.35, 0.0, 1.0)
		tp.scale = Vector3(0.6 + 0.6 * ac, 0.6 + 0.6 * ac, 0.3 + 1.0 * ac)
		tp.set_instance_shader_parameter("sonum", (1.0 - ac) if x < 0.45 else clampf((x - 0.45) / 0.1, 0.0, 1.0)))
	var c0 = SO.al(h, "c")
	if c0:
		Sfx.play("water", pj._mouth_pos(c0), 1.4, 0.5)


## Hedefte çene iki yana yayılır + ortada dik taç; damlalar
static func _carp(v: Dictionary, p: Vector3, d: Vector3) -> void:
	var cp := O.mi(v, "carp", O.su("D"), {"dalga": 0.05, "akis": 3.0, "salinim": 0.1})
	O.sahne().add_child(cp)
	cp.global_position = p
	var dd := Vector3(d.x, 0.0, d.z)
	dd = dd.normalized() if dd.length() > 0.01 else Vector3.FORWARD
	cp.look_at(p + dd, Vector3.UP)
	O.surec(cp, 0.9, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 2.0)
		cp.scale = Vector3.ONE * (0.4 + 1.4 * u)
		cp.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.55, 0.0, 1.0)))
	if O.kamera_uzak(p) < 60.0:
		var dr := O.damla(16, 1.2, Vector3.UP, 70.0, 3.0, 7.0, ["C3F4FA", "289BBF"])
		O.sahne().add_child(dr)
		dr.global_position = p + Vector3.UP * 0.6
		dr.get_tree().create_timer(1.4).timeout.connect(dr.queue_free)
