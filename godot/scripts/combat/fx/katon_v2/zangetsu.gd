extends RefCounted
## Zangetsu v2 (Katon rehberi kart 64): yakın darbeyle rakibe yapışan ve üstünde büyüyen karanlık odak.
## Oynanış eskisiyle birebir (katon_fx_f.zangetsu): menzil 10 (hedef yoksa çıkmaz), meşguliyet 1.2, hedefe atılış (ileri 12), "cross" vuruşu;
## 0.25 sn'de 0.5 hasar (savurma 2), küre göğüs kemiğine yapışır, üç nabız (0.18 + 0.12 sn), sonra 6 m 2.0 hasar (savurma 18, kaldırma 5,
## kalkan deler), sarsıntı 0.8. Hedef ölür / silinirse küre de gider (patlama yok), eskisi gibi.
## Görünüş: vuruş kolunun tabanından ucuna gerilen tek koyu yay (gerçek kol örneklerinden); küre hedefin kemiğini izler, büyüdükçe kenarındaki
## ışık hilali karşı tarafa geçer, her atımda ince silinme kıymığı kopar; patlama anında çeper içeriyi örter, ardından soluk, kesik halka dağılır.
## Görsel: plan/blender/katon/v2/zangetsu.py → data/fx_zangetsu.bin (palet O; küre gölgelendiricisi Gudō jiù Hikari dosyasında).

const ID := "zangetsu"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const GJ := preload("res://scripts/combat/fx/katon_v2/gudo_jiu_hikari.gd")
const KOLLAR := [["RightUpperArm", "RightHand"], ["LeftUpperArm", "LeftHand"]]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var tt = pj.tg(c, t, 10.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	pj.busy(c, 1.2)
	if tt == null:
		return
	pj._jump_at(c, tt, 0.0, 12.0)
	pj.anim(c, "cross", 1.3)
	var v := O.yukle(ID)
	var orn := _ornekle(c) if not v.is_empty() else {}
	pj.after(0.25, func():
		var c_l0: Node3D = __cw.get_ref()
		var tt_l0 = __ttw.get_ref()
		if not pj.live(c_l0) or not pj.live(tt_l0):
			return
		tt_l0.take_hit(pj.inf(c_l0, ID, 0.5, {"knock": 2.0, "kind": "heavy"}))
		Sfx.play("punch", tt_l0.global_position, 0.6, 0.7)   # kuru temas
		if not orn.is_empty():
			_serit(v, orn)
		var ball := Node3D.new()
		var tm: MeshInstance3D = null
		if not v.is_empty():
			tm = O.mi(v, "top", GJ.kure_mat(), {"hilal": 1.0, "hilal_a": 0.0, "nabiz": 0.6})
			tm.scale = Vector3.ONE * 0.18
			ball.add_child(tm)
		var ba = pj.bone_attach(tt_l0, "Chest")
		if ba:
			ba.add_child(ball)
			ball.position = Vector3(0, 0, 0.25)
		else:
			tt_l0.add_child(ball)
			ball.position = Vector3(0, 1.2, 0.3)
		Combat.popup_text(tt_l0.global_position + Vector3.UP * 2.4, "Arayış topu yerleşti!", Color(0.85, 0.85, 0.95))
		# nabız: büyü-küçül-büyü (her atımda ufak kıymık kopar); ışık hilali karşı tarafa geçer
		var tw = ball.create_tween()
		for k in 3:
			var big = 0.6 + k * 0.6
			tw.tween_property(ball, "scale", Vector3.ONE * big * 1.25, 0.18).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			tw.tween_callback(func():
				Sfx.play("chakra", ball.global_position, 0.7 - k * 0.12, 0.35)   # gittikçe ağırlaşan ton
				if not v.is_empty():
					_kiymik(v, ball.global_position, 0.3 + k * 0.15))
			tw.tween_property(ball, "scale", Vector3.ONE * big, 0.12)
		if tm:
			var tw2 := tm.create_tween()
			tw2.tween_method(func(x: float):
				tm.set_instance_shader_parameter("hilal_a", x / 0.9 * PI)
				tm.set_instance_shader_parameter("nabiz", 0.6 + x), 0.0, 0.9, 0.9)
		tw.tween_property(ball, "scale", Vector3.ONE * 2.6, 0.0)
		tw.tween_callback(func():
			var c_l3: Node3D = __cw.get_ref()
			var p = ball.global_position
			ball.queue_free()
			if ba:
				ba.queue_free()
			if not v.is_empty():
				_patla(v, p)
			pj.hit(c_l3, p, 6.0, pj.inf(c_l3, ID, 2.0, {"knock": 18.0, "launch": 5.0, "kind": "heavy", "pierce_guard": true, "hitstop": 0.1}))
			pj.shake(0.8)
			Sfx.play("boom", p, 0.8)))


## Vuruş kolu örnekleri (0-0.25 sn): her kolun taban (omuz) ve uç (el) konumları; tek kare her örnek
static func _ornekle(c: Node3D) -> Dictionary:
	var orn := {"k": [[], []]}
	var m = c.get("model")
	if m == null or not is_instance_valid(m) or m.get("skel") == null:
		return {}
	var sk: Skeleton3D = m.skel
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var sk_kutu := [sk]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(kok, 0.25, func(_x: float):
		var sk_can = VFX.canli(sk_kutu)
		if not is_instance_valid(sk_can):
			return
		for i in 2:
			var b = sk_can.find_bone(KOLLAR[i][0])
			var u = sk_can.find_bone(KOLLAR[i][1])
			if b < 0 or u < 0:
				continue
			(orn["k"][i] as Array).append([sk_can.global_transform * sk_can.get_bone_global_pose(b).origin, sk_can.global_transform * sk_can.get_bone_global_pose(u).origin]))
	return orn


## Tek şerit: en çok yol alan elin taban-uç örneklerine gerilen yay (koyu iç, solgun dış kenar); 0.2 sn'de kesik kenarla söner
static func _serit(v: Dictionary, orn: Dictionary) -> void:
	var en := -1
	var yol := 0.0
	for i in 2:
		var a: Array = orn["k"][i]
		if a.size() < 3:
			continue
		var s: float = (a[-1][1] - a[0][1]).length()
		if s > yol:
			yol = s
			en = i
	if en < 0 or yol < 0.15:
		return
	var a: Array = orn["k"][en]
	var piv: Vector3 = a[a.size() / 2][0]
	var t0: Vector3 = a[0][1] - piv
	var t1: Vector3 = a[-1][1] - piv
	var n := t0.cross(t1)
	if n.length() < 0.0001:
		return
	n = n.normalized()
	var orta: Vector3 = (t0.normalized() + t1.normalized()).normalized()
	if orta.length() < 0.1:
		orta = t1.normalized()
	var r := (t0.length() + t1.length()) * 0.5
	var aci := t0.angle_to(t1)
	var m := O.mi(v, "hilal", O.alev("O", 1.0), {"dalga": 0.0, "salinim": 0.0, "akis": 3.0})
	O.sahne().add_child(m)
	m.global_position = piv
	var z := orta.cross(n).normalized()
	m.global_basis = Basis(orta, n, z) * Basis.from_scale(Vector3(r, 1.0, r * clampf(aci / deg_to_rad(110.0), 0.4, 1.6)))
	O.surec(m, 0.2, func(x: float):
		m.set_instance_shader_parameter("sonum", x / 0.2))


static func _kiymik(v: Dictionary, p: Vector3, s: float) -> void:
	var pl := O.mi(v, "pul", O.duz_mat(Color(0.6, 0.6, 0.66)), {})
	O.sahne().add_child(pl)
	var d := Vector3(randf_range(-1, 1), randf_range(0.2, 1), randf_range(-1, 1)).normalized()
	pl.global_position = p
	pl.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	O.surec(pl, 0.5, func(x: float):
		pl.global_position = p + d * x * 2.5
		pl.scale = Vector3.ONE * (1.0 - x / 0.5) * (1.0 + s * 3.0))


## Patlama: çeper 0.1 sn'de içeriyi örter (koyu kabuk, dar kenar ışığı), aklaşıp söner; soluk kesik halka dışa dağılır
static func _patla(v: Dictionary, p: Vector3) -> void:
	var kb := O.mi(v, "top", GJ.kure_mat(), {"kenar": 1.0})
	O.sahne().add_child(kb)
	kb.global_position = p
	var hl := O.mi(v, "halka", O.alev("O", 1.0), {"dalga": 0.0, "salinim": 0.0, "ton_kay": 0.25})
	O.sahne().add_child(hl)
	hl.global_position = p
	hl.visible = false
	var l := O.isik(kb, 6.0, 16.0, Color(0.92, 0.93, 1.0))
	O.surec(kb, 0.4, func(x: float):
		var u := clampf(x / 0.1, 0.0, 1.0)
		kb.scale = Vector3.ONE * lerpf(0.47, 3.2, 1.0 - pow(1.0 - u, 3.0))
		kb.set_instance_shader_parameter("beyaz", clampf((x - 0.08) / 0.1, 0.0, 1.0) * (1.0 - clampf((x - 0.2) / 0.2, 0.0, 1.0)))
		kb.set_instance_shader_parameter("sonum", clampf((x - 0.16) / 0.24, 0.0, 1.0))
		if l:
			l.light_energy = 6.0 * (1.0 - clampf(x / 0.35, 0.0, 1.0)))
	O.surec(hl, 0.75, func(x: float):
		var u := clampf((x - 0.12) / 0.6, 0.0, 1.0)
		hl.visible = x >= 0.12
		hl.scale = Vector3.ONE * lerpf(2.0, 6.5, 1.0 - pow(1.0 - u, 2.0))
		hl.rotation.y = u * 0.6
		hl.set_instance_shader_parameter("sonum", u))
