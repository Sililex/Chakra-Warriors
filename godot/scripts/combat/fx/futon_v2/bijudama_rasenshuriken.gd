extends RefCounted
## Bijūdama Rasenshuriken v2 (Fūton rehberi 065, palet R + #171320 mat dolgu): koyu Bijūdama merkezi ve parlak rüzgâr kanatları.
## Oynanış eskisiyle birebir (FutonFXE.bijudama_rasenshuriken): meşguliyet 1.4, menzil 50; başın 4 m üstünde 0.8 sn toplanma; mermi hız 20,
## güdümlü (dönüş 2.0), ömür 3.0, yarıçap 1.8, vuruş 2.4 (savurma 10, ağır); çarpınca 1.6 sn boyunca 0.2 sn'de bir 11 m vuruş (0.5, kanama 2),
## sarsıntı 2.0; zemin: rüzgâr yanan zemini büyütür (18 m), yarık zemin (8.4 m, 5 sn).
## Görsel: plan/blender/futon/v2/bijudama_rasenshuriken.py → data/fx_bijudama_rasenshuriken.bin. Başın üstünde mor akımlar içe kıvrılır,
## kara küre şişer, tamamlanınca çevresine ince bıçak kökleri yerleşir; uçuşta dört ince parlak kanat koyu gövdenin önünden geçer
## (gövdenin çoğu seçilir); arkada ayrı kökte iki mor iz. Çarpmada önce kara iç küre büyür, açık renkli kesme kuşağı dışında döner;
## beyaz parlama yok (merkez kaybolmaz).

const ID := "bijudama_rasenshuriken"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const KARA := ["8C6BC0", "4A3470", "2A1F40", "171320", "171320", "120F1A"]
const MOR := ["2A1F40", "8C6BC0", "E4D8FF"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.4)
	var tt = pj.tg(c, t, 50.0)
	var over: Vector3 = c.global_position + Vector3.UP * 4.0 + c.face_dir()
	if not v.is_empty():
		_topla(v, over, c.face_dir())
	var h := {"c": c, "tt": tt}   # geç çalışan işlevler silinebilen düğümü doğrudan yakalamasın (tutucu + geçerlilik)
	pj.after(0.8, func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var hd = h["tt"] if is_instance_valid(h["tt"]) else null
		var box := {"core": _govde(v)}
		var pr = pj.shot(cc, over, pj.aim_at(cc, hd, over), 20.0, box["core"], pj.inf(cc, ID, 2.4, {"knock": 10.0, "kind": "heavy", "element": "fuuton"}), hd, false, 3.0, func(p, _h):
			var ep := 1.0
			if box.has("pr") and is_instance_valid(box["pr"]):
				ep = float(box["pr"].epic)
			if is_instance_valid(box["core"]):
				_iz_kes(box["core"])
			if not v.is_empty():
				_patla(v, p, ep)
			GroundFX.wind(p, 18.0 * ep)   # eski patlamanın zemin etkileri
			GroundFX.add(FutonLib.floor_at(p), "cracked", 14.0 * ep * 0.6, 5.0)
			pj.every(1.6, 0.2, func(_i, _k):
				if is_instance_valid(h["c"]):
					pj.hit(h["c"], p, 11.0, pj.inf(h["c"], ID, 0.5, {"knock": 0.0, "kind": "light", "element": "fuuton", "bleed": 2.0})), Callable())
			pj.shake(2.0))
		box["pr"] = pr
		pr.homing_turn = 2.0
		pr.radius = 1.8
		pr.on_tick = func(_p, dt: float) -> void:
			if is_instance_valid(box["core"]):
				_don(box["core"], dt))
	Sfx.play("roar", c.global_position, 0.8)


## 0.8 sn: mor akımlar içe kıvrılır, kara küre 0.05 -> 0.85 şişer; son 0.2 sn'de ince bıçak kökleri yerleşir
static func _topla(v: Dictionary, over: Vector3, fd: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = over
	kok.look_at(over + fd, Vector3.UP)
	var tp := O.mi(v, "toplanma", O.akim(MOR), {"yuru": 0.0, "akis": -7.0, "bosluk": 0.4})
	var kr := O.mi(v, "kara", O.kutle(KARA, 1.0), {"akis": 3.0, "dalga": 0.02, "salinim": 0.0})
	var kb := O.mi(v, "kok_bicak", O.akim("R"), {"yuru": 0.0, "akis": 4.0, "bosluk": 0.1})
	kok.add_child(tp)
	kok.add_child(kr)
	kok.add_child(kb)
	kb.rotation.x = 0.5
	O.surec(kok, 0.82, func(x: float):
		var u := clampf(x / 0.8, 0.0, 1.0)
		tp.rotation.y = -u * 5.0
		tp.scale = Vector3.ONE * (1.25 - 0.45 * u)
		tp.set_instance_shader_parameter("yuru", clampf(x / 0.3, 0.0, 1.0) * 2.0)
		tp.set_instance_shader_parameter("sonum", clampf((u - 0.65) / 0.35, 0.0, 1.0))
		kr.scale = Vector3.ONE * (0.05 + 0.8 * u * u)
		kb.scale = Vector3.ONE * (0.05 + 0.8 * u * u)
		kb.rotation.y = u * 2.0
		kb.set_instance_shader_parameter("yuru", clampf((u - 0.75) / 0.2, 0.0, 1.0) * 2.0))


## Mermi görseli: eğik disk (kara küre + dört ince kanat) + ayrı kökte iki mor iz
static func _govde(v: Dictionary) -> Node3D:
	var kok := Node3D.new()
	if v.is_empty():
		return kok
	var disk := Node3D.new()
	disk.name = "disk"
	disk.rotation.x = 0.5
	kok.add_child(disk)
	var kr := O.mi(v, "kara", O.kutle(KARA, 1.0), {"akis": 3.0, "dalga": 0.02, "salinim": 0.0})
	kr.scale = Vector3.ONE * 0.85
	disk.add_child(kr)
	var don := Node3D.new()
	don.name = "don"
	disk.add_child(don)
	don.add_child(O.mi(v, "bicak", O.akim("R"), {"akis": 5.0, "bosluk": 0.1, "salinim": 0.02}))
	var iz := Node3D.new()
	iz.name = "iz"
	kok.add_child(iz)
	iz.add_child(O.mi(v, "iz", O.akim(MOR), {"akis": 7.0, "bosluk": 0.35, "salinim": 0.05}))
	return kok


## Dört kanat 9 rad/sn (kare başı ~8.6°, 90° simetride ters dönme görünmez); iz ters yönde yavaş
static func _don(kok: Node3D, dt: float) -> void:
	var d := kok.get_node_or_null("disk/don")
	if d:
		d.rotation.y += 9.0 * dt
	var iz := kok.get_node_or_null("iz")
	if iz:
		iz.rotation.z -= 3.0 * dt


static func _iz_kes(kok: Node3D) -> void:
	var iz := kok.get_node_or_null("iz")
	if iz == null:
		return
	var yeni := Node3D.new()
	O.sahne().add_child(yeni)
	yeni.global_transform = iz.global_transform
	for m in iz.get_children():
		m.reparent(yeni)
	O.surec(yeni, 0.25, func(x: float):
		for m in yeni.get_children():
			(m as MeshInstance3D).set_instance_shader_parameter("sonum", x / 0.25))


## Çarpma: 0-0.18 kara küre içe çöker gibi sıkışır, sonra 3.4'e büyür (0.36), tutar, 1.3 sn'de söner;
## dışında iki eğik kesme kuşağı ters yönlerde döner ve vuruş alanına (11 m) açılır, 1.6-2.0 sn söner
static func _patla(v: Dictionary, p: Vector3, ep: float) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p
	var kr := O.mi(v, "kara", O.kutle(KARA, 1.0), {"akis": 5.0, "dalga": 0.06, "salinim": 0.0})
	kok.add_child(kr)
	var ks := []
	for k in 2:
		var kp := Node3D.new()
		kp.rotation = Vector3(0.35 + k * 0.5, k * 1.2, -0.2 + k * 0.4)
		kok.add_child(kp)
		var m := O.mi(v, "kusak", O.akim("R"), {"akis": 6.0, "bosluk": 0.15})
		kp.add_child(m)
		ks.append(m)
	var son := [0.0]
	O.surec(kok, 2.0, func(x: float):
		var dt := maxf(0.0, x - float(son[0]))
		son[0] = x
		var s := 0.4
		if x < 0.18:
			s = 0.4 * (1.0 - 0.3 * x / 0.18)
		elif x < 0.36:
			var u := (x - 0.18) / 0.18
			s = lerpf(0.28, 3.4, 1.0 - pow(1.0 - u, 4.0))
		elif x < 0.66:
			s = 3.4
		else:
			s = lerpf(3.4, 0.05, clampf((x - 0.66) / 0.6, 0.0, 1.0))
		kr.scale = Vector3.ONE * s * ep
		kr.set_instance_shader_parameter("sonum", clampf((x - 1.1) / 0.2, 0.0, 1.0))
		for k in 2:
			var m: MeshInstance3D = ks[k]
			var ac := clampf((x - 0.2) / 1.2, 0.0, 1.0)
			m.visible = x > 0.18
			m.scale = Vector3.ONE * lerpf(3.4 * 1.3, 11.0, 1.0 - pow(1.0 - ac, 2.0)) * ep
			m.rotate_object_local(Vector3.UP, (6.0 if k == 0 else -4.5) * dt)
			m.set_instance_shader_parameter("sonum", clampf((x - 1.6) / 0.4, 0.0, 1.0)))
	var g := FutonLib.floor_at(p)
	if p.y - g.y < 11.0:
		O.YI.ekle(g, 14.0 * ep, O.YI.RUZGAR, 1.6, Vector3.ZERO, 1.4)
		var uzak := O.kamera_uzak(p)
		if uzak < 60.0:
			var yc := FutonLib.ground_col(g)
			var z := O.zerre(30 if uzak < 25.0 else 12, 3.0, Vector3.UP, 85.0, 6.0, 12.0, [yc.to_html(false), yc.darkened(0.35).to_html(false)])
			(z.process_material as ParticleProcessMaterial).radial_velocity_min = 8.0
			(z.process_material as ParticleProcessMaterial).radial_velocity_max = 14.0
			z.lifetime = 1.4
			O.sahne().add_child(z)
			z.global_position = Vector3(p.x, g.y + 0.3, p.z)
			z.get_tree().create_timer(1.8).timeout.connect(z.queue_free)
	Sfx.play("wind", p, 0.5)
	Sfx.play("rasengan", p, 0.6)
	Sfx.play("boom", p, 0.6, 0.6)   # derin bas
