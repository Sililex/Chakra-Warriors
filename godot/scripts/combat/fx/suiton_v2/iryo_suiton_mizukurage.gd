extends RefCounted
## Iryō Suiton: Mizukurage v2 (Suiton rehberi kart 079): müttefikleri örten yumuşak şifa denizanası. Kullananın ve yakındaki dostların
## başı üstünde birer çan şişer; soluk turkuaz etek ağır nefes alır, ince dokungaçlar yalnız iyileşen kişinin omuzlarına uzanır.
## Her iyileşmede bir şifa tanesi liften gövdeye yürür, geri kazanılan noktada kısa bir halka açılır; bitince çan sessizce yukarı açılır.
## Düşmana bağ / patlayıcı çeper yok. Oynanış eskisiyle birebir (suiton_g14.mizukurage): meşguliyet 0.6, kullanan + 6 m içindeki en çok
## 3 dost; 0.5 sn'de bir 0.5 chakra karşılığı 3 × yoğurma can (kullanan / dost düşünce, 20 m'den uzaklaşınca, chakra < 0.5 ya da can
## dolunca o kişide biter). Sayaç yok (CLAUDE.md 26).
## Görsel: plan/blender/suiton/v2/iryo_suiton_mizukurage.py → data/fx_iryo_suiton_mizukurage.bin

const ID := "iryo_suiton_mizukurage"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")


static func _yum(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


static func _ch(c: Node3D) -> float:
	return float(c.get("chakra")) if c.get("chakra") != null else 0.0


static func _ode(c: Node3D, m: float) -> void:
	c.set("chakra", maxf(0.0, _ch(c) - m))


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	var hedefler: Array = [c]
	for f in c.get_tree().get_nodes_in_group("fighters"):
		if hedefler.size() >= 4:
			break
		if f != c and not f.is_dead() and not Combat.hostile(c, f) and f.global_position.distance_to(c.global_position) < 6.0:
			hedefler.append(f)
	Sfx.play("water", c.global_position, 0.9)
	for h in hedefler:
		# gecikmeli işlerde silinmiş düğüm yakalanmasın: hepsi tutucu sözlükte
		var tut := {"c": c, "h": h, "bit": false, "son": Time.get_ticks_msec(), "tik": -1}
		if not v.is_empty():
			_can(v, h, tut)
		var tik := func(self_fn):
			var cc = tut["c"]
			var hh = tut["h"]
			if bool(tut["bit"]):
				return
			if not is_instance_valid(cc) or not is_instance_valid(hh) or not pj.live(cc) or not pj.live(hh) \
					or hh.global_position.distance_to(cc.global_position) > 20.0 or _ch(cc) < 0.5 or float(hh.hp) >= float(hh.max_hp):
				tut["bit"] = true
				return
			_ode(cc, 0.5)
			pj.heal(hh, 3.0 * VFX.yog)
			tut["son"] = Time.get_ticks_msec()
			tut["tik"] = int(tut["tik"]) + 1
			pj.after(0.5, func(): self_fn.call(self_fn))
		pj.after(0.5, func(): tik.call(tik))


## Bir kişinin çanı (kişinin çocuğu). Kendi kendini izler: bitiş işareti ya da 1.2 sn iyileşme gelmezse yukarı açılıp söner.
static func _can(v: Dictionary, h: Node3D, tut: Dictionary) -> void:
	var D := O.su("D")
	var boy := float(h.get("height")) if h.get("height") != null else 1.8
	var s := clampf(boy / 1.8, 0.7, 3.0)
	var kok := Node3D.new()
	h.add_child(kok)
	kok.position = Vector3(0, boy * 1.1 + 0.32 * s, 0)
	var g := Node3D.new()
	kok.add_child(g)
	var can := O.mi(v, "can", D, {"dalga": 0.015, "akis": 0.6, "salinim": 0.025, "kopuk": 1.0})
	var et := O.mi(v, "etek", D, {"dalga": 0.01, "akis": 1.2, "salinim": 0.06, "kopuk": 0.0})
	g.add_child(can)
	g.add_child(et)
	# dokungaçlar: çan kenarından iki omuza
	var lifler := []
	for sg in [-1.0, 1.0]:
		var l := O.mi(v, "lif", D, {"dalga": 0.0, "akis": 2.0, "salinim": 0.02, "kopuk": 0.0, "sonum": 1.0})
		kok.add_child(l)
		var a := Vector3(0.3 * sg, -0.03, 0.05) * s
		var b := Vector3(0.2 * sg, -(0.32 * s + boy * 0.3), 0.0)
		lifler.append([l, a, b])
	var drm := {"kapan": -1.0, "tik": -1, "isik": []}
	O.surec(kok, 600.0, func(x: float):
		# açılış 0-0.5: çan şişer
		var ac := _yum(x / 0.5)
		var nef := sin(x * TAU / 1.4)
		var kap: float = drm["kapan"]
		if kap < 0.0 and (bool(tut["bit"]) or (x > 1.4 and Time.get_ticks_msec() - int(tut["son"]) > 1200)):
			drm["kapan"] = x
			kap = x
		var son := 0.0 if kap < 0.0 else clampf((x - kap) / 0.7, 0.0, 1.0)
		g.scale = Vector3(s * (0.3 + 0.7 * ac) * (1.0 + 0.07 * nef) * (1.0 + 0.4 * son), s * (0.3 + 0.7 * ac) * (1.0 - 0.1 * nef) * (1.0 - 0.5 * son), s * (0.3 + 0.7 * ac) * (1.0 + 0.07 * nef) * (1.0 + 0.4 * son))
		g.position = Vector3(0, 0.6 * s * son + 0.04 * s * nef, 0)
		can.set_instance_shader_parameter("sonum", son)
		et.set_instance_shader_parameter("sonum", clampf(son * 1.5, 0.0, 1.0))
		# dokungaçlar 0.4-0.7 uzanır, kapanışta toplanır
		var uz := _yum((x - 0.4) / 0.3) * (1.0 - _yum(son * 2.0))
		for e in lifler:
			var l: MeshInstance3D = e[0]
			var a: Vector3 = e[1]
			var b: Vector3 = e[2]
			var y := b - a
			var ln := y.length()
			l.visible = uz > 0.01
			if l.visible:
				l.transform = Transform3D(Basis.looking_at(y / ln, Vector3.FORWARD) * Basis.from_scale(Vector3(s, s, ln * uz)), a)
			l.set_instance_shader_parameter("sonum", 1.0 - uz)
		# iyileşme vuruşu: çan kasılır, tane liften gövdeye yürür, gövdede halka
		if int(tut["tik"]) > int(drm["tik"]):
			drm["tik"] = int(tut["tik"])
			for e in lifler:
				var m := O.mi(v, "isik", D, {"dalga": 0.0, "akis": 1.0})
				kok.add_child(m)
				m.scale = Vector3.ONE * s
				(drm["isik"] as Array).append([m, x, e[1], e[2]])
		var kalan := []
		for q in drm["isik"]:
			var m: MeshInstance3D = q[0]
			var u: float = (x - float(q[1])) / 0.3
			if u >= 1.0:
				_halka(v, kok, q[3], s)
				m.queue_free()
				continue
			m.position = (q[2] as Vector3).lerp(q[3], _yum(u))
			kalan.append(q)
		drm["isik"] = kalan
		if son >= 1.0:
			kok.queue_free())


## Geri kazanılan noktada kısa genişleme (dik halka, kameraya değil kişinin önüne)
static func _halka(v: Dictionary, kok: Node3D, p: Vector3, s: float) -> void:
	var m := O.mi(v, "halka", O.su("D"), {"dalga": 0.0, "akis": 1.0})
	kok.add_child(m)
	m.position = p
	O.surec(m, 0.3, func(x: float):
		m.scale = Vector3.ONE * s * (0.4 + 1.2 * _yum(x / 0.3))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.2, 0.0, 1.0)))
