extends RefCounted
## Rikudō: Chōōdama Rasenshuriken v2 (Fūton rehberi 069, palet R + Rikudō altını): dev ana disk ve bağımsız küçük diskler.
## Oynanış eskisiyle birebir (FutonFXE.rikudo_chooodama_rasenshuriken, s 2.4, çarpan 2.6, patlama 22): meşguliyet 1.4, menzil 50;
## 0.8 sn'de başın 5.4 m üstünden ana mermi (hız 20, güdümlü 2.0, ömür 3.0, yarıçap 2.88; savurma 8, ağır); çarpınca 1.8 sn boyunca
## 0.2 sn'de bir 13.2 m vuruş (0.78, kanama 2), sarsıntı 1.8, zemin: rüzgâr (yanan zemini büyütür) + yarık zemin.
## 0.9 / 1.05 / 1.2 sn'de üç küçük mermi (yelpaze, hız 24, güdümlü 3.0, ömür 2.6; vuruş 0.6, savurma 6, ağır; çarpınca 6 m rüzgâr).
## Görsel: plan/blender/futon/v2/rikudo_chooodama_rasenshuriken.py → data/fx_rikudo_chooodama_rasenshuriken.bin. El üstünde üç eğik altın
## akım daralarak toplanır; ana disk: dört geniş kanat, her biri dört paralel lif ve aralarında koyu boşluk, altın göbek; küçük diskler
## ayrı biçimde (üç kanat), yörüngeleri uçuş yönüne yatık; çarpmada iç içe kafes + açılan eğik basınç halkaları (dış kuşak).
## Uydu sayısı oynanıştaki küçük mermi sayısıdır (dekoratif halka sayısından değil).

const ID := "rikudo_chooodama_rasenshuriken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const S := 2.4
const MUL := 2.6
const BLAST := 22.0
const ALTIN := ["FFF8E2", "FFEBB0", "F8DA87", "D9B45E", "A9873F", "7A5F2A"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.4)
	var tt = pj.tg(c, t, 50.0)
	var over: Vector3 = c.global_position + Vector3.UP * (3.0 + S) + c.face_dir() * 0.6
	if not v.is_empty():
		_topla(v, over)
	var h := {"c": c, "tt": tt, "t": t}   # geç çalışan işlevler silinebilen düğümü doğrudan yakalamasın (tutucu + geçerlilik)
	pj.after(0.8, func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var hd = h["tt"] if is_instance_valid(h["tt"]) else null
		var box := {"core": _govde(v)}
		var pr = pj.shot(cc, over, pj.aim_at(cc, hd, over), 20.0, box["core"], pj.inf(cc, ID, MUL, {"knock": 8.0, "kind": "heavy", "element": "fuuton"}), hd, false, 3.0, func(p, _h):
			var ep := 1.0
			if box.has("pr") and is_instance_valid(box["pr"]):
				ep = float(box["pr"].epic)
			var rad := BLAST * 0.6 * ep
			if not v.is_empty():
				_patla(v, p, rad, 1.0)
			# eski patlamanın zemin etkileri
			var gpos := FutonLib.floor_at(p) + Vector3.UP * 0.5
			GroundFX.wind(gpos, rad * 1.8 * ep)
			if rad * 1.3 * ep >= 1.5:
				GroundFX.add(FutonLib.floor_at(gpos), "cracked", rad * 1.3 * ep * 0.6, 5.0)
			pj.every(1.8, 0.2, func(_i, _k):
				if is_instance_valid(h["c"]):
					pj.hit(h["c"], p, BLAST * 0.6, pj.inf(h["c"], ID, MUL * 0.3, {"knock": 0.0, "kind": "light", "element": "fuuton", "bleed": 2.0})), Callable())
			pj.shake(1.8))
		box["pr"] = pr
		pr.homing_turn = 2.0
		pr.radius = S * 1.2
		pr.on_tick = func(_p, dt: float) -> void:
			if is_instance_valid(box["core"]):
				_don(box["core"], dt, 7.0))
	Sfx.play("rasengan", c.global_position, 0.9)
	Sfx.play("roar", c.global_position, 0.5, 0.3)   # kalın temel ses
	# Altı Yol: ardından üç küçük Rasenshuriken (bağımsız mermiler)
	for k in 3:
		pj.after(0.9 + k * 0.15, func():
			var cc = h["c"]
			if not is_instance_valid(cc) or not pj.live(cc):
				return
			var tt2 = pj.tg(cc, h["t"] if is_instance_valid(h["t"]) else null, 50.0)
			var from: Vector3 = cc.global_position + Vector3.UP * 3.0 + cc.face_dir().rotated(Vector3.UP, (k - 1) * 0.8) * 2.0
			var box2 := {"core": _uydu(v)}
			var pr2 = pj.shot(cc, from, pj.aim_at(cc, tt2, from), 24.0, box2["core"], pj.inf(cc, ID, 0.6, {"knock": 6.0, "kind": "heavy", "element": "fuuton"}), tt2, false, 2.6, func(p, _h):
				var e2 := 1.0
				if box2.has("pr") and is_instance_valid(box2["pr"]):
					e2 = float(box2["pr"].epic)
				if not v.is_empty():
					_patla(v, p, 3.0 * e2, 0.0)
				GroundFX.wind(p, 6.0 * e2))
			box2["pr"] = pr2
			pr2.homing_turn = 3.0
			pr2.on_tick = func(_p, dt: float) -> void:
				if is_instance_valid(box2["core"]):
					_don(box2["core"], dt, 12.0)
			Sfx.play("whoosh", from, 1.5, 0.5))


## 0.8 sn: üç eğik altın akım daralarak göbekte toplanır, göbek şişer
static func _topla(v: Dictionary, over: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = over
	var ak := O.mi(v, "akim", O.akim("RIKUDO"), {"yuru": 0.0, "akis": -5.0, "bosluk": 0.25})
	var ck := O.mi(v, "cekirdek", O.kutle(ALTIN, 1.25), {"akis": 6.0, "dalga": 0.03, "salinim": 0.0})
	kok.add_child(ak)
	kok.add_child(ck)
	O.surec(kok, 0.82, func(x: float):
		var u := clampf(x / 0.8, 0.0, 1.0)
		ak.scale = Vector3.ONE * lerpf(7.0, S * 1.2, u * u)
		ak.rotation.y = u * 3.0
		ak.set_instance_shader_parameter("yuru", clampf(x / 0.25, 0.0, 1.0) * 2.0)
		ak.set_instance_shader_parameter("sonum", clampf((u - 0.75) / 0.25, 0.0, 1.0))
		ck.scale = Vector3.ONE * S * (0.1 + 0.9 * u * u))


static func _govde(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var disk := Node3D.new()
	disk.name = "disk"
	disk.rotation.x = 0.5
	disk.scale = Vector3.ONE * S
	kok.add_child(disk)
	var don := Node3D.new()
	don.name = "don"
	disk.add_child(don)
	don.add_child(O.mi(v, "disk", O.akim("RIKUDO"), {"akis": 5.0, "bosluk": 0.1, "salinim": 0.02}))
	disk.add_child(O.mi(v, "cekirdek", O.kutle(ALTIN, 1.25), {"akis": 7.0, "dalga": 0.03, "salinim": 0.0}))
	return kok


## Küçük disk: üç kanat, yörünge düzlemi uçuş yönüne yatık (-Z ileri: öne 55° eğik)
static func _uydu(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var disk := Node3D.new()
	disk.name = "disk"
	disk.rotation.x = 0.95
	disk.scale = Vector3.ONE * 0.8
	kok.add_child(disk)
	var don := Node3D.new()
	don.name = "don"
	disk.add_child(don)
	don.add_child(O.mi(v, "uydu", O.akim("RIKUDO"), {"akis": 6.0, "bosluk": 0.1}))
	return kok


## Ana disk 7 rad/sn (dört kanat: kare başı ~6.7°), küçük disk 12 rad/sn (üç kanat: kare başı ~11.5°, 120° simetride ters dönme görünmez)
static func _don(kok: Node3D, dt: float, hiz: float) -> void:
	var d := kok.get_node_or_null("disk/don")
	if d:
		d.rotation.y += hiz * dt


## Çarpma: iç içe kafesler (altın iç, açık dış) açılır; ana çarpmada üç eğik basınç halkası dış kuşağa doğru genişler.
## buyuk = 1 ana patlama (1.8 sn vuruş boyunca durur), 0 küçük disk (0.4 sn)
static func _patla(v: Dictionary, p: Vector3, rad: float, buyuk: float) -> void:
	var sure := 2.3 if buyuk > 0.5 else 0.55
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var kab := []
	var n := 2 if buyuk > 0.5 else 1
	for k in n:
		var m := O.mi(v, "kabuk", O.akim("RIKUDO") if k == 0 else O.akim("R"), {"akis": 5.0, "bosluk": 0.3})
		m.rotation = Vector3(0.3 * k, 0.7 * k, 0.0)
		kok.add_child(m)
		kab.append(m)
	var hl := []
	for k in (3 if buyuk > 0.5 else 1):
		var hp := Node3D.new()
		hp.rotation = Vector3(0.5 + k * 0.35, k * 2.1, 0.0)
		kok.add_child(hp)
		var m := O.mi(v, "halka", O.akim("RIKUDO"), {"akis": 4.0, "bosluk": 0.1})
		hp.add_child(m)
		hl.append(m)
	var ck: MeshInstance3D = null
	if buyuk > 0.5:
		ck = O.mi(v, "cekirdek", O.kutle(ALTIN, 1.3), {"akis": 8.0, "dalga": 0.05, "salinim": 0.0})
		kok.add_child(ck)
	var son := [0.0]
	O.surec(kok, sure, func(x: float):
		var dt := maxf(0.0, x - float(son[0]))
		son[0] = x
		var u := x / sure
		var ac := 1.0 - pow(1.0 - clampf(x / (0.3 if buyuk > 0.5 else 0.15), 0.0, 1.0), 4.0)
		var sn := clampf((u - 0.78) / 0.22, 0.0, 1.0)
		for k in kab.size():
			var m: MeshInstance3D = kab[k]
			m.scale = Vector3.ONE * rad * maxf(0.05, ac) * (0.55 + 0.45 * k)
			m.rotate_object_local(Vector3.UP, (1.5 if k == 0 else -1.1) * dt)
			m.set_instance_shader_parameter("sonum", sn)
		for k in hl.size():
			var m: MeshInstance3D = hl[k]
			var hu := clampf((x - k * 0.1) / (0.7 if buyuk > 0.5 else 0.3), 0.0, 1.0)
			m.scale = Vector3.ONE * rad * (0.2 + 1.3 * (1.0 - pow(1.0 - hu, 2.0)))
			m.rotate_object_local(Vector3.UP, 2.0 * dt)
			m.set_instance_shader_parameter("sonum", clampf((hu - 0.6) / 0.4, 0.0, 1.0))
		if ck:
			ck.scale = Vector3.ONE * clampf(rad * 0.16, 0.8, 3.0) * (0.5 + 0.7 * ac) * (1.0 - sn)
			ck.set_instance_shader_parameter("sonum", clampf((u - 0.65) / 0.2, 0.0, 1.0)))
	if buyuk > 0.5:
		var g := FutonLib.floor_at(p)
		if p.y - g.y < rad:
			O.YI.ekle(g, rad * 1.3, O.YI.RUZGAR, 1.6, Vector3.ZERO, 1.4)
			var uzak := O.kamera_uzak(p)
			if uzak < 60.0:
				var yc := FutonLib.ground_col(g)
				var z := O.zerre(30 if uzak < 25.0 else 12, rad * 0.3, Vector3.UP, 85.0, rad * 0.5, rad, [yc.to_html(false), yc.darkened(0.3).to_html(false)])
				(z.process_material as ParticleProcessMaterial).radial_velocity_min = rad * 0.7
				(z.process_material as ParticleProcessMaterial).radial_velocity_max = rad * 1.2
				z.lifetime = 1.4
				O.sahne().add_child(z)
				z.global_position = Vector3(p.x, g.y + 0.3, p.z)
				z.get_tree().create_timer(1.8).timeout.connect(z.queue_free)
		Sfx.play("wind", p, 0.6)
		Sfx.play("rasengan", p, 0.7)
	else:
		Sfx.play("wind", p, 1.3, 0.6)
