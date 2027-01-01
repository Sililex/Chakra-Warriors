extends RefCounted
## Suien: Eiyū no Hana v2 — Suiton rehberi kart 112: yerden açılan iri, çok sıralı su nilüferi.
## Oynanış eskisiyle birebir (suiton_g23.eiyu_no_hana): menzil 22, hedef noktası (SuienFX._spot, 10 m), meşguliyet 1.3, "seal" 0.9,
## Suien çarpanı, Kahraman Suyu (eiyu_mizu) → çarpan ×1.5 + yazı, görsel ölçek 3.7 / 2.9; 0.95 sn'de patlama: yarıçap 13 / 10,
## hasar 1.25 × çarpan, itme 22, fırlatma 10, ağır, duraklama 0.12, ıslak 6 sn, sersemletme 0.6 (büyük) / 1.2, sarsıntı 0.45,
## SavasSuyu 6 m³, sesler.
## Görsel: plan/blender/suiton/v2/suien_eiyu_no_hana.py → data/fx_suien_eiyu_no_hana.bin.
##   0-0.25 sn: zeminde geniş yaprak yastığı açılır, kapalı tomurcuk yerden çıkar; gerçek alan sınırı zeminde ince su çizgisi olarak belirir.
##   0.25-0.55 dış sıra tabandan döner, 0.5-0.8 orta sıra açılır; içteki sivri yapraklar patlamaya dek kapalı (son anda gerilir).
##   0.95 patlama: içten yarılma, yapraklar damarları boyunca çözülüp geniş damlalara ayrılır, merkezden sütun + taç, zemin dalgası tam
##   isabet yarıçapına yayılır; kalıntı birikinti ~2 sn'de çekilir. Kahraman Suyu: biçim aynı, ölçek büyür, sınır gerçek yarıçapta.

const ID := "suien_eiyu_no_hana"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
## sıra: ad, adet, açık yatma açısı (°), taban yarıçapı (m, S=2.9), açılma başı / sonu (sn)
const SIRA := [["yaprak_dis", 8, 64.0, 0.42, 0.25, 0.55], ["yaprak_orta", 8, 40.0, 0.3, 0.5, 0.8], ["yaprak_ic", 6, 5.0, 0.16, 9.0, 9.0]]


static func _S():
	return LazyFx.g("SuienFX")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = _S()._spot(pj, c, tt, 10.0)
	pj.busy(c, 1.3)
	_S()._face(c, at)
	pj.anim(c, "seal", 0.9)
	var m: float = _S()._mult(c)
	var hero: bool = (c is Player and Buffs.has("eiyu_mizu")) or (c.get("buffs") is Dictionary and c.buffs.has("eiyu_mizu"))
	var S := 3.7 if hero else 2.9
	if hero:
		m *= 1.5
		Combat.popup_text(c.global_position + Vector3.UP * 2.5, LazyFx.g("Lang").t("Kahraman Suyu"), _S().JADE_LIGHT)
	var R := 13.0 if hero else 10.0   # görünüş büyük, isabet alanı ayrı (denge)
	var g = _cicek(at, S / 2.9, R)
	Sfx.play("water", at, 0.6, 1.0)
	var h := {"c": c}   # geç çalışan işlev düğüm yakalamaz (atan silinirse hata yağmuru)
	pj.after(0.95, func():   # patlama
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			if g:
				g["soldu"] = true
			return
		var hits: Array = pj.hit(cc, at + Vector3.UP * 1.2, R, pj.inf(cc, ID, 1.25 * m, {"knock": 22.0, "launch": 10.0, "kind": "heavy", "element": "suiton", "hitstop": 0.12}))
		for e in hits:
			pj.st(e, "wet", 6.0)
		for e in hits:
			pj.st(e, "stun", 0.6 if _S()._big(e) else 1.2)
		pj.shake(0.45)
		if g:
			g["patla"] = true
			_patla(at, S / 2.9, R)
		SavasSuyu.bas(at, 6.0)
		Sfx.play("boom", at, 0.8, 0.8)
		Sfx.play("water", at, 0.7, 1.0))


## Çiçek: yastık + üç sıra yaprak + tohum kesesi + sınır çizgisi. Durum sözlüğü (patla / soldu) patlama anında doldurulur.
static func _cicek(at: Vector3, k: float, R: float):
	var v := O.yukle(ID)
	if v.is_empty():
		return null
	var G := O.su("G", 0.6)
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.rotation.y = randf() * TAU
	var yas := O.mi(v, "yastik", G, {"akis": 0.4, "dalga": 0.03, "kopuk": 1.0})
	yas.scale = Vector3.ONE * 0.01
	kok.add_child(yas)
	var sn := O.mi(v, "sinir", G, {"akis": 1.0, "dalga": 0.01, "kopuk": 1.0, "sonum": 1.0})
	sn.scale = Vector3.ONE * R / 10.0
	sn.position.y = 0.03
	kok.add_child(sn)
	var bud := Node3D.new()   # tomurcuk (yerden çıkar)
	bud.scale = Vector3.ONE * k
	kok.add_child(bud)
	var sira: Array = []   # [[pivot, mi, sıra], ...]
	for si in SIRA.size():
		var sd: Array = SIRA[si]
		var n: int = sd[1]
		for i in n:
			var p := Node3D.new()
			p.rotation.y = (i + (0.5 if si == 1 else 0.0)) * TAU / n + randf_range(-0.05, 0.05)
			p.position = Basis(Vector3.UP, p.rotation.y) * Vector3(0, 0.1, float(sd[3]))
			bud.add_child(p)
			var y := O.mi(v, String(sd[0]), G, {"akis": 0.6, "dalga": 0.025, "salinim": 0.0, "kopuk": 1.0})
			y.rotation.x = deg_to_rad(4.0 - si * 1.5)
			p.add_child(y)
			sira.append([y, si, randf_range(-3.0, 3.0)])
	var goz := O.mi(v, "goz", G, {"akis": 0.5, "dalga": 0.01, "kopuk": 1.0})
	goz.position.y = 0.9
	goz.scale = Vector3.ONE * 0.8
	bud.add_child(goz)
	var d := {"patla": false, "soldu": false, "pt": -1.0}
	O.surec(kok, 3.0, func(x: float):
		if (d["patla"] or d["soldu"]) and d["pt"] < 0.0:
			d["pt"] = x
		var pt: float = d["pt"]
		var px: float = x - pt if pt >= 0.0 else -1.0
		# yastık ve tomurcuk çıkışı
		var cik := 1.0 - pow(1.0 - clampf(x / 0.25, 0.0, 1.0), 3.0)
		yas.scale = Vector3.ONE * k * maxf(0.01, cik)
		bud.position.y = lerpf(-1.4 * k, 0.0, cik)
		sn.set_instance_shader_parameter("sonum", 1.0 - clampf(x / 0.3, 0.0, 1.0) if px < 0.0 else clampf(px / 0.2, 0.0, 1.0))
		# yapraklar
		for e in sira:
			var y: MeshInstance3D = e[0]
			var si: int = e[1]
			var sd: Array = SIRA[si]
			var u := clampf((x - float(sd[4])) / (float(sd[5]) - float(sd[4])), 0.0, 1.0)
			u = u * u * (3.0 - 2.0 * u)
			var aci := lerpf(4.0 - si * 1.5, float(sd[2]) + float(e[2]), u)
			var sc := 1.0
			if si == 2 and px < 0.0:
				sc = 1.0 + 0.12 * clampf((x - 0.8) / 0.15, 0.0, 1.0)   # içteki sivri yapraklar gerilir
			if px >= 0.0:
				var pu := clampf(px / (0.12 if si == 2 else 0.3), 0.0, 1.0)
				if d["patla"]:
					aci = lerpf(aci if si < 2 else 5.0, 88.0 - si * 6.0, 1.0 - pow(1.0 - pu, 2.0))
					sc = 1.0 + 0.25 * pu
					y.set_instance_shader_parameter("sonum", clampf((px - 0.04 - si * 0.02) / 0.32, 0.0, 1.0))
				else:
					y.set_instance_shader_parameter("sonum", clampf(px / 0.6, 0.0, 1.0))   # atan düştü: çiçek solar
			y.rotation.x = deg_to_rad(aci)
			y.scale = Vector3(sc, sc * (1.0 + 0.03 * sin(x * 7.0 + float(e[2]))), sc)
		if px >= 0.0:
			goz.position.y = 0.9 + (3.0 * px if d["patla"] else 0.0)
			goz.set_instance_shader_parameter("sonum", clampf(px / 0.2, 0.0, 1.0))
			yas.set_instance_shader_parameter("sonum", clampf((px - 0.25) / 0.6, 0.0, 1.0))
		elif x > 1.6:
			for e in sira:
				(e[0] as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((x - 1.6) / 0.5, 0.0, 1.0)))
	if uzak < 40.0:
		Sfx.play("water", at, 0.9, 0.35)
	return d


## Patlama: merkez sütunu + taç, zemin dalgası gerçek yarıçapa, geniş damlalar, kalıntı birikinti
static func _patla(at: Vector3, k: float, R: float) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var G := O.su("G", 0.6)
	var uzak := O.kamera_uzak(at)
	var gz := O.mi(v, "gayzer", G, {"akis": 4.0, "dalga": 0.06, "salinim": 0.15, "kopuk": 1.0})
	O.sahne().add_child(gz)
	gz.global_position = at
	gz.rotation.y = randf() * TAU
	gz.scale = Vector3(k, 0.02, k)
	O.surec(gz, 1.0, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.14, 0.0, 1.0), 3.0)
		gz.scale = Vector3(k * (1.0 + 0.15 * u), k * maxf(0.02, u) * (1.0 - 0.25 * clampf((x - 0.4) / 0.6, 0.0, 1.0)), k * (1.0 + 0.15 * u))
		gz.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.6, 0.0, 1.0)))
	var hl := O.mi(v, "halka", G, {"akis": 2.0, "dalga": 0.08, "salinim": 0.1, "kopuk": 1.0})
	O.sahne().add_child(hl)
	hl.global_position = at + Vector3.UP * 0.02
	hl.rotation.y = randf() * TAU
	hl.scale = Vector3.ONE * 0.01
	O.surec(hl, 0.85, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.38, 0.0, 1.0), 2.5)
		var r := R / 10.0 * lerpf(0.12, 1.0, u)
		hl.scale = Vector3(r, lerpf(1.6, 0.6, u) * k, r)
		hl.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.5, 0.0, 1.0)))
	var gl := O.mi(v, "gol", G, {"akis": 0.3, "dalga": 0.015, "kopuk": 0.7})
	O.sahne().add_child(gl)
	gl.global_position = at + Vector3.UP * 0.03
	gl.rotation.y = randf() * TAU
	O.surec(gl, 2.2, func(x: float):
		gl.scale = Vector3.ONE * R * 0.055 * (0.4 + 0.6 * clampf(x / 0.3, 0.0, 1.0))
		gl.set_instance_shader_parameter("sonum", clampf((x - 0.8) / 1.4, 0.0, 1.0)))
	if uzak < 60.0:
		var dm := O.damla(36 if uzak < 25.0 else 14, 1.6 * k, Vector3.UP, 60.0, 6.0, 13.0, ["C6FFDB", "27BC8A"], true)
		var pm := dm.process_material as ParticleProcessMaterial
		pm.scale_min = 2.5
		pm.scale_max = 5.0
		dm.lifetime = 1.3
		O.sahne().add_child(dm)
		dm.global_position = at + Vector3.UP * 1.5 * k
		dm.get_tree().create_timer(1.8).timeout.connect(dm.queue_free)
	O.YI.ekle(at, R * 0.7, O.YI.SU, 8.0)
	O.YI.ekle(at, R, O.YI.RUZGAR, 0.8, Vector3.ZERO, 1.0)
