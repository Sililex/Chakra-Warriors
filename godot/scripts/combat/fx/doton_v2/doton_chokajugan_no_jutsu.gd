extends RefCounted
## Doton: Chōkajūgan no Jutsu v2 (Doton rehberi kart 024, palet A; zemin T): aşırı yük altında çöken taban.
## Oynanış eskisiyle birebir (DotonFXD.chokajugan_no_jutsu): hedef 6 m'de değilse uyarı; varsa çapraz hareket, bağ 4.0, yarık zemin
## (4.5 x destan), hedefin modeli 0.2 sn'de 0.45 m gömülür (3.6 sn sonra 0.3 sn'de kalkar), 4 sn boyunca saniyede bir (atan yaşıyorsa)
## 0.8 m içine hasar 0.3 (itme yok, hafif), sarsıntı 0.5. 10 m'deki hedefte 0.3 sn'de geniş yarık zemin (9 x destan) + sarsıntı 0.7.
## Görsel: plan/blender/doton/v2/doton_chokajugan_no_jutsu.py → data/fx_doton_chokajugan_no_jutsu.bin.
##   0.00-0.25 dokunuşla hedefin gövdesinde omuzdan ayağa koyu basınç çizgileri iner, ayakta birleşir (her ağırlık vuruşunda yeniden)
##   0.05-0.30 ayak altında taban içeri göçer (koyu), kalın dış halka taç yaprağı gibi kalkar; her vuruşta biraz daha yatar
##   kilit sonu taş çember gevşer, yatıp gömülür, toz ayak hizasına iner. Hedef ölür ya da bağdan erken kurtulursa o an gevşer
##             ve gömülen beden yerine kalkar (yüzey ve poz geri alınır). Hafif sürümden (Kajūgan) farkı: sabitlenme + krater.

const ID := "doton_chokajugan_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const D := preload("res://scripts/combat/fx/doton_v2/d1724_ortak.gd")
const HALKA := 7
const OLCEK := 0.78


static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt10 = pj.tg(c, t, 10.0)
	var tt = pj.tg(c, t, 6.0)
	if tt == null:
		Hud.msg("Chōkajūgan: hedefe dokunmalısın (6 m)", Color(0.85, 0.8, 0.7))
	else:
		pj.anim(c, "cross", 1.2)
		pj.st(tt, "bind", 4.0)
		var p = pj.gp(tt.global_position)
		_zone(p, 4.5)
		if tt.get("model"):
			var tw = tt.model.create_tween()
			tw.tween_property(tt.model, "position:y", -0.45, 0.2)
			tw.tween_property(tt.model, "position:y", 0.0, 0.3).set_delay(3.6)
		var dur := _yuk(v, tt, p)
		var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(4.0, 1.0, func(_i, _k):
			var tt_can = VFX.canli(tt_kutu)
			if pj.live(tt_can):
				pj.hit(c, tt_can.global_position + Vector3.UP, 0.8, pj.inf(c, ID, 0.3, {"knock": 0.0, "kind": "light"}))
				dur["vurus"] = dur["x"], func():
			if dur["bit"] < 0.0:
				dur["bit"] = dur["x"])
		pj.shake(0.5)
		Sfx.play("earth", p, 0.5)
	if tt10:
		pj.after(0.3, func():
			if pj.live(tt10):
				var g = pj.gp(tt10.global_position)
				_zone(g, 9.0)
				_genis(v, g)
				pj.shake(0.7))


## hedefteki yük: basınç çizgileri (hedefe bağlı), göçen taban, kalkan kalın halka; durum sözlüğü döner (x, vurus, bit)
static func _yuk(v: Dictionary, tt: Node3D, p: Vector3) -> Dictionary:
	var dur := {"x": 0.0, "vurus": 0.0, "bit": -1.0, "bagli": false, "son_toz": false}
	var uzak := O.kamera_uzak(p)
	var hgt := float(tt.get("height")) if tt.get("height") != null else 1.8
	# basınç çizgileri: hedefin kendisine bağlı (ölüm / silinmede onunla gider)
	var bz := O.mi(v, "baski", O.tas("A"), {}, false)
	tt.add_child(bz)
	bz.scale = Vector3(1.0, hgt * 0.95, 1.0)
	bz.set_instance_shader_parameter("sonum", 1.0)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	kok.rotation.y = randf() * TAU
	var ck := D.yer_mi(v, "cukur", D.yer_mat("T", p, 2.0), 2.5)
	kok.add_child(ck)
	var tas := O.tas("T")
	var hal := []
	for i in HALKA:
		var a := TAU * i / HALKA + randf_range(-0.12, 0.12)
		var h := Node3D.new()
		kok.add_child(h)
		var yer := kok.global_transform * Vector3(cos(a) * 0.95, 0.0, -sin(a) * 0.95)
		h.position = Vector3(cos(a) * 0.95, Game.jutsu_floor_at(yer + Vector3.UP).y - p.y, -sin(a) * 0.95)
		h.scale = Vector3.ONE * OLCEK
		var m := O.mi(v, "tas_halka_%d" % (i % 3), tas)
		h.add_child(m)
		hal.append({"h": h, "m": m, "a": a, "eg": deg_to_rad(randf_range(26.0, 38.0)), "ek": 0.0, "son": 0.0, "pos": h.position})
	var tt_k := [tt]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	var bz_kutu := [bz]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(kok, 6.0, func(x: float):
		var bz_can = VFX.canli(bz_kutu)
		var tt_g: Node3D = VFX.canli(tt_k)
		dur["x"] = x
		# erken kurtulma / ölüm: yük o an kalkar
		if dur["bit"] < 0.0 and x > 0.12:
			var bag: bool = is_instance_valid(tt_g) and tt_g.has_method("has_status") and tt_g.has_status("bind")
			if bag:
				dur["bagli"] = true
			var canli: bool = is_instance_valid(tt_g) and not tt_g.is_dead()
			if not canli or (dur["bagli"] and not bag):
				dur["bit"] = x
				if canli and tt_g.get("model"):
					tt_g.model.create_tween().tween_property(tt_g.model, "position:y", 0.0, 0.25)
		var bit: float = dur["bit"]
		var gev := D.ss(bit, bit + 0.6, x) if bit >= 0.0 else 0.0
		# basınç çizgileri: ilk dokunuşta ve her vuruşta yukarıdan aşağı iner
		if is_instance_valid(bz_can):
			var vx: float = x - float(dur["vurus"])
			var in_ := D.ss(0.0, 0.25, x) if x < 0.9 else D.ss(0.0, 0.16, vx)
			bz_can.set_instance_shader_parameter("sonum", maxf(1.0 - in_, gev))
			bz_can.set_instance_shader_parameter("titre", 0.006)
		# göçen taban
		var ac := D.geri(0.05, 0.25, x, 1.2)
		ck.scale = Vector3(maxf(0.05, ac), 1.0, maxf(0.05, ac))
		ck.set_instance_shader_parameter("sonum", D.ss(bit + 0.4, bit + 0.9, x) if bit >= 0.0 else 0.0)
		for e in hal:
			var h = e["h"]
			var vx2: float = x - float(dur["vurus"])
			if dur["vurus"] != e["son"]:
				e["son"] = dur["vurus"]
				e["ek"] = float(e["ek"]) + 0.08                       # her ağırlık vuruşunda biraz daha yatar
			var kalk := D.geri(0.08, 0.28, x, 1.3)
			var aci: float = (e["eg"] * kalk + e["ek"]) * (1.0 - gev)
			h.basis = (Basis(Vector3.UP, e["a"]) * Basis(Vector3(0, 0, 1), aci)).scaled(Vector3.ONE * OLCEK)
			h.position = (e["pos"] as Vector3) + Vector3.DOWN * 0.45 * D.ss(bit + 0.3, bit + 0.8, x) * float(bit >= 0.0) + Vector3.DOWN * 0.3 * (1.0 - D.ss(0.05, 0.2, x))
			var m = e["m"]
			m.set_instance_shader_parameter("sonum", D.ss(bit + 0.5, bit + 0.85, x) if bit >= 0.0 else 0.0)
			m.set_instance_shader_parameter("titre", 0.02 * (1.0 - D.ss(0.0, 0.12, maxf(vx2, 0.0))) * float(x > 0.9))
		if bit >= 0.0 and not dur["son_toz"]:
			dur["son_toz"] = true
			Sfx.play("land", p, 0.5, 0.6)
			# toz ayak hizasına iner
			D.toz(p + Vector3.UP * 0.9, 16, 0.6, Vector3.DOWN, 40.0, 0.5, 1.5, "T", 1.0, uzak, -3.0)
		if (bit >= 0.0 and x > bit + 0.95) or x > 5.95:
			if is_instance_valid(bz_can):
				bz_can.queue_free()
			kok.queue_free())
	D.toz(p + Vector3.UP * 0.1, 12, 0.7, Vector3.UP, 70.0, 1.0, 2.5, "T", 0.6, uzak)
	Sfx.play("hit_heavy", p, 0.45, 0.7)
	return dur


## 10 m'deki geniş çöküş: halka çatlak + ışınsal kırıklar (zemine yatırılmış), 3.4 sn sonra silinir
static func _genis(v: Dictionary, g: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = g
	kok.rotation.y = randf() * TAU
	var m := D.yer_mi(v, "genis", D.yer_mat("T", g, 5.2), 6.0)
	m.set_instance_shader_parameter("sonum", 1.0)
	kok.add_child(m)
	O.surec(kok, 3.9, func(x: float):
		m.set_instance_shader_parameter("sonum", 1.0 - D.ss(0.0, 0.2, x) + D.ss(3.3, 3.9, x)))
	var uzak := O.kamera_uzak(g)
	for k in 4:
		var a := TAU * k / 4.0 + 0.4
		D.toz(g + Vector3(cos(a), 0.1, sin(a)) * 4.2, 8, 0.8, Vector3.UP, 15.0, 3.0, 6.0, "T", 0.8, uzak)
