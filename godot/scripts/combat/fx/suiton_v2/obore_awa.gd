extends RefCounted
## 082 Obore Awa v2 (Suiton rehberi): hedefi içine alıp boğan tek büyük hava zarı.
## Oynanış eskisiyle birebir (suiton_g11.obore_awa): meşguliyet 0.6, menzil 20; ağızdan 18 hızla güdümlü küçük zar (0.1, ömür 1.4);
## 0.3 sn sonra zar hedefe bağlanır (bedene göre ölçek). Sayaç yok: 0.5 sn'de bir yapan 1.5 chakra öder, su %8 yükselir, hedef 0.7 sn
## bağlı; su yarıyı geçince boğar (0.12 × doluluk). Yapan / hedef düşer, 25 m'den uzaklaşır, chakra biter ya da dıştan 5'ten çok
## hasar gelirse zar patlar ve su yere boşalır (SavasSuyu 8). Görsel: plan/blender/suiton/v2/obore_awa.py → data/fx_obore_awa.bin.
## Ayak altında halka çukurlaşır, zar dipten yukarı kapanıp başın üstünde birleşir; su seviyesi her karede yükselir, alt taban
## ağırlıkla sarkar; içteki karakter berrak ortadan görünür. Patlamada zar tepeden yarılır, kalan kısım belden aşağı çekilir.

const ID := "obore_awa"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const AW := preload("res://scripts/combat/fx/suiton_v2/s081_awa.gd")
const RX := 0.95
const RZ := 1.15


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 20.0)
	if tt == null:
		return
	var from = pj._mouth_pos(c)
	var uc := Node3D.new()
	var um := O.mi(v, "uc", AW.zar(), {"titre": 0.03})
	uc.add_child(um)
	pj.shot(c, from, pj.aim_at(c, tt, from), 18.0, uc, pj.inf(c, ID, 0.1, {"element": "suiton"}), tt, false, 1.4, func(_p, _h): pass)
	um.create_tween().tween_method(func(x: float):
		um.scale = Vector3.ONE * minf(1.0, 0.3 + x * 5.0) * Vector3(1.0 + 0.08 * sin(x * 31.0), 1.0 - 0.08 * sin(x * 31.0), 1.0), 0.0, 1.4, 1.4)
	# sonra çalışan lambdalar silinebilen düğümleri doğrudan yakalamaz (hedef / zar): tutucu sözlük + is_instance_valid
	var H := {"tt": tt}
	pj.after(0.3, func():
		var tt2 = H.tt
		if not pj.live(c) or not is_instance_valid(tt2) or not pj.live(tt2):
			return
		var kok := Node3D.new()
		tt2.add_child(kok)
		kok.position = Vector3.UP * 1.0
		ClanJutsu.fit_body(tt2, kok)
		var zar := O.mi(v, "zar", AW.zar(), {"titre": 0.03, "sonum": 1.0, "seviye": -RZ})
		kok.add_child(zar)
		var yuzey := O.mi(v, "yuzey", O.su("W", 0.6), {"dalga": 0.03, "akis": 0.8, "kopuk": 1.0})
		kok.add_child(yuzey)
		yuzey.visible = false
		var halka := O.mi(v, "halka", O.su("W", 0.6), {"dalga": 0.02, "akis": 1.2})
		kok.add_child(halka)
		halka.position = Vector3(0, -1.0, 0)
		H["kok"] = kok
		H["zar"] = zar
		H["yuzey"] = yuzey
		# oluş: halka çukurlaşır, zar dipten yukarı kapanır (0.3 sn), halka 0.6 sn'de söner (ara kökün kendi tween'i: kökle birlikte ölür)
		var tw := kok.create_tween()
		tw.tween_method(func(x: float):
			var u := clampf(x / 0.3, 0.0, 1.0)
			zar.set_instance_shader_parameter("sonum", 1.0 - u * u * (3.0 - 2.0 * u))
			halka.scale = Vector3.ONE * (0.4 + 0.8 * clampf(x / 0.2, 0.0, 1.0))
			halka.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.35, 0.0, 1.0)), 0.0, 0.65, 0.65)
		tw.tween_callback(func(): halka.visible = false)
		var dolu := {"v": 0.05, "hp": float(tt2.get("hp")), "gorsel": 0.05}
		_seviye(zar, yuzey, 0.05)
		var bit := func():
			var k = H.get("kok")
			if is_instance_valid(k):
				_yaril(pj, v, k, float(dolu.gorsel))
				SavasSuyu.bas(pj.gp(k.global_position), 8.0)
				k.queue_free()
		var tik := func(self_fn):
			var k = H.get("kok")
			if not is_instance_valid(k):
				return
			var h = H.tt
			if not is_instance_valid(h) or not pj.live(c) or not pj.live(h) or c.global_position.distance_to(h.global_position) > 25.0 or float(c.get("chakra")) < 1.0:
				bit.call()
				return
			if float(dolu.hp) - float(h.get("hp")) > 5.0:   # dıştan gelen darbe zarı yırtar
				bit.call()
				return
			c.set("chakra", float(c.get("chakra")) - 1.5)
			dolu.v = minf(1.0, float(dolu.v) + 0.08)
			# su seviyesi bir sonraki adıma kadar her karede yükselir (tween kökün; kökle birlikte ölür)
			var a0 := float(dolu.gorsel)
			var a1 := float(dolu.v)
			var zz: MeshInstance3D = H.zar
			var yy: MeshInstance3D = H.yuzey
			k.create_tween().tween_method(func(x: float):
				dolu.gorsel = lerpf(a0, a1, x)
				_seviye(zz, yy, float(dolu.gorsel)), 0.0, 1.0, 0.5)
			if h.has_method("apply_status"):
				h.apply_status("bind", 0.7)
			if float(dolu.v) > 0.5:   # su ağza ulaşınca boğar
				pj.hit(c, h.global_position + Vector3.UP, h.radius + 0.3, pj.inf(c, ID, 0.12 * float(dolu.v), {"knock": 0.0, "kind": "light", "element": "suiton"}))
				_hava(v, k)
			dolu.hp = float(h.get("hp"))
			pj.after(0.5, func(): self_fn.call(self_fn))
		tik.call(tik))
	Sfx.play("water", c.global_position, 1.3)


## Su seviyesi (0..1): yüzey diski seviyedeki zar kesitine oturur, zarın alt kenarı suyla dolu görünür, taban ağırlıkla sarkar
static func _seviye(zar: MeshInstance3D, yuzey: MeshInstance3D, d: float) -> void:
	var y := -RZ + 2.0 * RZ * d * 0.92
	zar.set_instance_shader_parameter("seviye", y)
	zar.set_instance_shader_parameter("sark", 0.12 * d)
	var k := sqrt(maxf(0.0, 1.0 - (y / RZ) * (y / RZ))) * RX * 0.97
	yuzey.visible = d > 0.06
	yuzey.position = Vector3(0, y, 0)
	yuzey.scale = Vector3(k, 1.0, k)


## Boğulan ağızdan kaçan hava kabarcıkları: zarın tepesine yükselip söner
static func _hava(v: Dictionary, kok: Node3D) -> void:
	if O.kamera_uzak(kok.global_position) > 30.0:
		return
	var h := O.mi(v, "hava", AW.zar(), {"titre": 0.006})
	kok.add_child(h)
	var x0 := randf_range(-0.08, 0.08)
	h.position = Vector3(x0, 0.5, 0.18)
	O.surec(h, 0.45, func(x: float):
		h.position = Vector3(x0 + sin(x * 14.0) * 0.03, 0.5 + x * 1.2, 0.18 - x * 0.2)
		h.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.1, 0.0, 1.0)))


## Patlama: zar tepeden yarılır, kalan kısım belden aşağı çekilir; tepeden dil tacı, yerde alçak taç + damlalar
static func _yaril(pj, v: Dictionary, kok: Node3D, d: float) -> void:
	var p := kok.global_position
	var s := kok.global_basis.get_scale().x
	var uzak := O.kamera_uzak(p)
	var g: Vector3 = pj.gp(p)
	var z := Node3D.new()
	O.sahne().add_child(z)
	z.global_position = p
	z.scale = Vector3.ONE * s
	var zm := O.mi(v, "zar", AW.zar(), {"titre": 0.05, "seviye": -RZ + 2.0 * RZ * d * 0.92, "sark": 0.12 * d})
	z.add_child(zm)
	O.surec(z, 0.45, func(x: float):
		var u := clampf(x / 0.4, 0.0, 1.0)
		zm.set_instance_shader_parameter("sonum", 0.15 + 0.95 * u)
		zm.set_instance_shader_parameter("seviye", lerpf(-RZ + 2.0 * RZ * d * 0.92, -RZ, u))
		z.scale = Vector3(s * (1.0 + 0.15 * u), s * (1.0 - 0.55 * u * u), s * (1.0 + 0.15 * u))
		z.global_position = p - Vector3.UP * 0.6 * s * u * u)
	var tac := O.mi(v, "tac", O.su("W", 0.6), {"dalga": 0.03, "salinim": 0.05, "akis": 2.0})
	O.sahne().add_child(tac)
	tac.global_position = p + Vector3.UP * RZ * 0.8 * s
	O.surec(tac, 0.5, func(x: float):
		var b := 1.0 - pow(1.0 - clampf(x / 0.15, 0.0, 1.0), 3.0)
		tac.scale = Vector3.ONE * s * (0.3 + 0.8 * b)
		tac.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.35, 0.0, 1.0)))
	pj.after(0.18, func():
		var dk := O.mi(v, "dokul", O.su("W", 0.6), {"dalga": 0.03, "salinim": 0.04, "akis": 1.5})
		pj.scene_add(dk, g)
		O.surec(dk, 0.7, func(x: float):
			var b := 1.0 - pow(1.0 - clampf(x / 0.2, 0.0, 1.0), 2.0)
			dk.scale = Vector3(s * (0.6 + 0.9 * b), s * (0.4 + 0.6 * b), s * (0.6 + 0.9 * b))
			dk.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.45, 0.0, 1.0)))
		AW.islat(g, 1.6 * s, 6.0))
	if uzak < 35.0:
		var dr := O.damla(18 if uzak < 15.0 else 8, 0.6 * s, Vector3.UP, 70.0, 2.5, 5.5, ["C3F4FA", "289BBF"])
		O.sahne().add_child(dr)
		dr.global_position = p + Vector3.UP * RZ * 0.7 * s
		dr.get_tree().create_timer(1.2).timeout.connect(dr.queue_free)
	Sfx.play("pop", p, 0.6, 0.9)
	Sfx.play("water", p, 1.1, 0.7)
