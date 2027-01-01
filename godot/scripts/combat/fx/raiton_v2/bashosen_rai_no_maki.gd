extends RefCounted
## Bashōsen: Rai no Maki v2 (Raiton rehberi kart 059, palet G): yelpazeden ileri açılan elektrik tarlası.
## Oynanış eskisiyle birebir (raiton_g19.bashosen_rai_no_maki): kesme hareketi (slash_a 1.2); alan merkezi 16 m önde; 0.35 sn'de
## 4.0 sn tarla; her 0.35 sn'de 22 × 22 m içinde beş nokta (ilk ikisi 13 m içindeki düşmanların üstüne), her noktanın 2.4 m içindeki
## düşmana hasar 0.35 (knock 2, light, hitstop 0.04) + 0.6 sn sersemletme; her iki darbede bir sarsıntı 0.25. Bedel görselde düşmez.
## Görsel: plan/blender/raiton/v2/bashosen_rai_no_maki.py → data/fx_bashosen_rai_no_maki.bin. 0.2 sn'de yelpaze yayında dış dişler
## sırayla yüklenir; savuruş yayı zeminde atandan ileri yelpaze gibi açılan altı damara dönüşür (ara boşluklar ince tellerle bağlı, araziye
## oturur). Her gerçek darbe noktasında düğüm yerden kalkıp parlar; çeper yerinde kalır, darbede tarla bir an parlar. 4 sn'de söner.

const ID := "bashosen_rai_no_maki"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const H := preload("res://scripts/combat/fx/raiton_v2/_r51_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var d: Vector3 = pj.fwd(c, t)
	var side: Vector3 = d.cross(Vector3.UP).normalized()
	pj.anim(c, "slash_a", 1.2)
	pj.after(0.2, func():
		if pj.live(c):
			var sv := O.mi(v, "sert_savur", O.simsek("G", 1.9), {"titre": 0.02, "sik": 26.0, "yuru": 0.0})
			O.sahne().add_child(sv)
			sv.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP), pj.hand_pos(c, true))
			H.cak(sv, 0.12, 0.08, 0.2)
			Sfx.play("swing_fan", pj.hand_pos(c, true), 1.0, 0.7))
	var center: Vector3 = pj.gp(c.global_position + d * 16.0)
	pj.after(0.35, func():
		var tr := _tarla(v, center, d)
		var tw: WeakRef = weakref(tr)
		Sfx.play("thunder", center, 0.7)
		pj.every(4.0, 0.35, func(i, _k):
			var x = tw.get_ref()
			if x != null and is_instance_valid(x):
				x.set_meta("vur", Time.get_ticks_msec() / 1000.0)
			for k in 5:
				var p: Vector3 = center + d * randf_range(-11, 11) + side * randf_range(-11, 11)
				var g: Vector3 = pj.gp(p)
				var near = pj.enemies_near(c, center, 13.0)
				if k < 2 and not near.is_empty():
					g = pj.gp(near[(i + k) % near.size()].global_position)
				_dugum(v, g)
				if k == 0:
					H.iz(v, "yanik", g, Vector2(3.2, 3.2), 6.0)
					O.YI.ekle(g, 1.5, O.YI.YANIK, 6.0)
				for e in pj.enemies_near(c, g, 2.4):
					if not pj.live(e):
						continue
					pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.5, pj.inf(c, ID, 0.35, {"element": "raiton", "knock": 2.0, "kind": "light", "hitstop": 0.04}))
					pj.st(e, "stun", 0.6)
			if i % 2 == 0:
				pj.shake(0.25)
			Sfx.play("lightning", center, 1.1 + randf() * 0.2, 0.4), Callable()))


## Tarla: 0.2 sn'de savuruş yönünde ileri açılır (R), 4.0 sn, 0.3 sn sönme; araziye oturur; darbede kısa parlama
static func _tarla(v: Dictionary, center: Vector3, d: Vector3) -> Node3D:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(Basis.looking_at(Vector3(d.x, 0, d.z).normalized() if Vector2(d.x, d.z).length() > 0.05 else Vector3.FORWARD, Vector3.UP), center)
	var m := O.mi(v, "sert_tarla", O.simsek("G", 1.6), {"titre": 0.03, "sik": 14.0, "guc": 0.6, "yuru": 0.0})
	m.mesh = H.uydur(m.mesh, kok.global_transform, 12.0, 7)
	kok.add_child(m)
	kok.set_meta("vur", -10.0)
	var l := O.isik(kok, 4.0, 18.0, Color(0.6, 0.85, 1.0))
	if l:
		l.position = Vector3.UP * 2.0
	O.surec(kok, 4.3, func(x: float):
		var kt: float = Time.get_ticks_msec() / 1000.0 - float(kok.get_meta("vur", -10.0))
		var p := 1.0 - clampf(kt / 0.2, 0.0, 1.0)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.2, 0.0, 2.0))
		m.set_instance_shader_parameter("guc", 0.55 + 0.45 * p)
		m.set_instance_shader_parameter("sonum", clampf((x - 4.0) / 0.3, 0.0, 1.0))
		if l:
			l.light_energy = (2.5 + 1.5 * p) * (1.0 - clampf((x - 3.8) / 0.4, 0.0, 1.0)))
	return kok


## Darbe noktası: kısa dikey yaylar yerden kalkar, 0.35 sn'de söner
static func _dugum(v: Dictionary, g: Vector3) -> void:
	if O.kamera_uzak(g) > 55.0:
		return
	var m := O.mi(v, "sert_dugum", O.simsek("G", 1.9), {"titre": 0.05, "sik": 28.0, "yuru": 0.0})
	O.sahne().add_child(m)
	m.global_position = g
	m.rotation.y = randf() * TAU
	H.cak(m, 0.05, 0.08, 0.22)
