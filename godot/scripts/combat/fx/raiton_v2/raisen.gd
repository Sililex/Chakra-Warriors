extends RefCounted
## Raisen v2 (Raiton rehberi kart 027, palet J): dönen metal üzerinde elektrik dişleri. Metal gövde uçuşta hep görünür; her uç dönüş yönünün
## tersine kısa tel bırakır, merkez deliği açık; temasta metal sesiyle kısa elektrik yıldızı; ardışık iki saplanma arasında akım köprüsü.
## Oynanış eskisiyle birebir (raiton_g1.raisen): meşguliyet 0.6, hedef 26 m, 0.3 sn sonra elden 4 şuriken (0.05 sn arayla, ±0.075 rad yelpaze),
## hız 40, ömür 1.2, takipli, x0.3 (knock 2, stun 0.3), temasta ıslaklık şoku 0.6. Yön mermi hızından (mermi kendini hıza çevirir);
## görsel takip için ikinci hareket kodu yok, yalnız gövde kendi ekseninde döner.
## Görsel: plan/blender/raiton/v2/raisen.py → data/fx_raisen.bin. Sonraki işler yapanı / hedefi yalnız sözlük tutucuyla görür.

const ID := "raisen"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const METAL := ["B5C6D2", "56697A", "1E2A33"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 26.0)
	var h := {"c": c, "tt": tt}
	var sap := []   # saplanma yerleri: ardışık ikisi arasında akım köprüsü
	pj.after(0.3, func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var from: Vector3 = pj.hand_pos(cc, true)
		for k in 4:
			pj.after(k * 0.05, func():
				var c2 = h["c"]
				if not is_instance_valid(c2):
					return
				var t2 = h["tt"]
				var tv = t2 if (t2 != null and is_instance_valid(t2)) else null
				var dir: Vector3 = pj.aim_at(c2, tv, from).rotated(Vector3.UP, (k - 1.5) * 0.05)
				var n := _govde(v, k)
				var pr = pj.shot(c2, from, dir, 40.0, n, pj.inf(c2, ID, 0.3, {"knock": 2.0, "kind": "light", "element": "raiton", "stun": 0.3}), tv, false, 1.2, func(p, hh):
					_temas(v, p, sap, hh)
					RaitonLib.wet_shock(p, 0.6)
					sap.append(p))
				var don: Node3D = n.get_child(0).get_child(0)   # d, e'nin altında
				var yon := 1.0 if k % 2 == 0 else -1.0
				var don_kutu := [don]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
				pr.on_tick = func(_p, dt: float) -> void:
					var don_can = VFX.canli(don_kutu)
					if is_instance_valid(don_can):
						don_can.rotate_object_local(Vector3.UP, yon * 26.0 * dt)))   # yalnız kendi ekseninde dönüş
	Sfx.play("chidori", c.global_position, 1.6, 0.5)


## Mermi gövdesi: eğik düzlemde (±0.7 rad) dönen metal + uç dişleri / teller (gövdeyle döner)
static func _govde(v: Dictionary, k: int) -> Node3D:
	var n := Node3D.new()
	var e := Node3D.new()
	e.rotation.z = 0.7 if k % 2 == 0 else -0.7
	n.add_child(e)
	var d := Node3D.new()
	d.name = "d"
	e.add_child(d)
	d.scale = Vector3.ONE * 1.1
	d.add_child(O.mi(v, "sert_suriken", O.govde(METAL)))
	d.add_child(O.mi(v, "sert_dis", O.simsek("J", 1.5), {"titre": 0.006, "sik": 26.0}))
	return n


static func _temas(v: Dictionary, p: Vector3, sap: Array, hh) -> void:
	var m := O.mi(v, "sert_yildiz", O.simsek("J", 1.8), {"yuru": 0.0, "titre": 0.01, "sik": 26.0})
	O.sahne().add_child(m)
	m.global_position = p
	m.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
	var l := O.isik(m, 2.0, 5.0)
	O.surec(m, 0.25, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.03, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.05) / 0.18, 0.0, 1.0))
		if l:
			l.light_energy = 2.0 * (1.0 - x / 0.25))
	Sfx.play("clink", p, 1.3, 0.6)
	if not sap.is_empty():
		var a: Vector3 = sap[-1]
		var L := a.distance_to(p)
		if L > 0.15 and L < 3.0:   # akım köprüsü
			var b := O.mi(v, "sert_bag", O.simsek("J", 1.6), {"yuru": 0.0, "titre": 0.03, "sik": 22.0})
			O.sahne().add_child(b)
			b.global_position = a
			var dd := (p - a).normalized()
			b.global_basis = Basis.looking_at(dd, Vector3.UP if absf(dd.y) < 0.98 else Vector3.RIGHT)
			b.scale = Vector3(1.6, 1.6, L)
			O.surec(b, 0.5, func(x: float):
				b.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 2.0))
				b.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.2, 0.0, 1.0)))
	else:
		var g: Vector3 = Game.jutsu_floor_at(p)
		if p.y - g.y < 2.5:
			var tx = (v.get("t", {}) as Dictionary).get("yanik")
			if tx != null:
				var dc := Decal.new()
				dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
				dc.texture_albedo = tx
				dc.size = Vector3(2.0, 2.0, 2.0) * Vector3(VFX.yog, 1.0, VFX.yog)
				dc.cull_mask = 0xFFFFF
				O.sahne().add_child(dc)
				dc.global_position = g + Vector3.UP * 0.4
				dc.rotation.y = randf() * TAU
				var tw := dc.create_tween()
				tw.tween_interval(4.0)
				tw.tween_property(dc, "modulate:a", 0.0, 1.0)
				tw.tween_callback(dc.queue_free)
