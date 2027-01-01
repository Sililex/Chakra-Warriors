extends RefCounted
## 036 Raiton: Kangekiha v2 (Raiton rehberi kart 036, palet E): geniş ve alçak elektrik cephesi.
## Oynanış eskisiyle birebir (lightning_fx.kangekiha): meşguliyet 0.7, yön yapanın önü; 0.2 sn sonra 18 m yelpaze (yarım açı 30°,
## yükseklik 3) hasar 1.2 (geri itme 10, ağır, sersemletme 0.6), sarsıntı 0.4; ses atışta.
## Görsel: plan/blender/raiton/v2/raiton_kangekiha.py → data/fx_raiton_kangekiha.bin. Avuçlar arasından yana yatay damarlar;
## alçak ön çizgi yelpaze gibi 2 → 18 m ilerler (eski 8 adım × 0.04 sn yerine her kare), arkasında seyrek ince iz; temas eden
## hedefte ön çizgi varınca kısa dik çatallar yükselir; suda alttan ince yansıma (yalnız görüntü, ıslaklık üretmez).

const ID := "raiton_kangekiha"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const A := preload("res://scripts/combat/fx/raiton_v2/r3140_arac.gd")
const X := preload("res://scripts/combat/fx/stil5_fx.gd")   # görünüş
const SURE := 0.32   # ön çizginin 2 → 18 m yolu (eski 8 × 0.04 sn)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.7)
	var d: Vector3 = pj.fwd(c, t)
	var tut := {"c": c}
	if not v.is_empty():
		_el(pj, v, tut)
	pj.after(0.2, func():
		_dalga(pj, v, tut, d))
	Sfx.play("thunder", c.global_position, 1.1)


## Eller iki yana açılırken merkezden yatay damarlar (iki avucun ortası, 0.25 sn)
static func _el(pj, v: Dictionary, tut: Dictionary) -> void:
	var m := A.kanal(v, "el", "E", {"yuru": 0.0, "titre": 0.02, "sik": 22.0})
	O.sahne().add_child(m)
	O.surec(m, 0.3, func(x: float):
		var cx := A.gecerli(tut, "c")
		if cx == null:
			m.visible = false
			return
		var r: Vector3 = pj.live_hand(cx, true)
		var l: Vector3 = pj.live_hand(cx, false)
		var f: Vector3 = cx.face_dir()
		m.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP).scaled(Vector3.ONE * maxf(0.4, r.distance_to(l) * 0.8)), (r + l) * 0.5)
		m.set_instance_shader_parameter("yuru", clampf(x / 0.15, 0.0, 1.0) * 1.2)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.1, 0.0, 1.0)))


static func _dalga(pj, v: Dictionary, tut: Dictionary, d: Vector3) -> void:
	var c := A.gecerli(tut, "c")
	if c == null:
		return
	var o: Vector3 = c.global_position + Vector3.UP * 1.0 + d * 1.2
	A.isik(o + d * 6.0, 8.0, 22.0, 0.5)
	var hits: Array = Combat.hit_zone(c, c.global_position, d, 18.0, 30.0, 3.0, pj.inf(c, "raiton_kangekiha", 1.2, {"knock": 10.0, "kind": "heavy", "element": "raiton", "stun": 0.6}))
	pj.shake(0.4)
	if v.is_empty():
		return
	var c0: Vector3 = c.global_position
	var yat := Vector3(d.x, 0, d.z).normalized() if Vector2(d.x, d.z).length() > 0.01 else Vector3.FORWARD
	var b := Basis.looking_at(yat, Vector3.UP)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	X.at("raiton_kangekiha", c0, c0 + yat * 18.0, X.CIKIS + 0.80, X.CIKIS, {"temassiz": true, "ac": 1.35, "sure": SURE})
	# suda alttan ince yansıma (görüntü; su etkileşimi eskisi gibi yalnız savaş sisteminde)
	var su := A.su(c0 + yat * 8.0)
	var yans: MeshInstance3D = null
	if not is_nan(su):
		yans = A.kanal(v, "cephe", "E", {"titre": 0.07, "sik": 20.0, "guc": 0.4})
		kok.add_child(yans)
	var hal := {"catal": {}}
	O.surec(kok, 0.62, func(x: float):
		var u := clampf(x / SURE, 0.0, 1.0)
		var r := 2.0 + 16.0 * (1.0 - pow(1.0 - u, 1.6))
		var g: Vector3 = Game.jutsu_floor_at(c0 + yat * r)
		var y := maxf(g.y, c0.y - 3.0) + 0.6
		if yans:
			yans.global_transform = Transform3D(b.scaled(Vector3(r, -0.6, r)), Vector3(c0.x, su + 0.02, c0.z))
			yans.set_instance_shader_parameter("sonum", clampf((x - SURE) / 0.15, 0.0, 1.0))
		# ön çizgi temas edene varınca o noktada dik çatal
		for e in hits:
			if not is_instance_valid(e) or not (e is Node3D) or hal["catal"].has(e.get_instance_id()):
				continue
			var ep: Vector3 = (e as Node3D).global_position
			if Vector2(ep.x - c0.x, ep.z - c0.z).length() <= r:
				hal["catal"][e.get_instance_id()] = true
				_catal(v, ep)
		# yolda kısa yanık (4 nokta)
		var k := int(u * 4.0)
		if k > int(hal.get("k", -1)) and k < 4 and A.yerde(g + Vector3.UP * 0.1, 1.5):
			hal["k"] = k
			A.yanik(v, "yanik", g, 2.2 + k * 0.6, 4.0, atan2(-yat.x, -yat.z))
			O.YI.ekle(g, 1.2 + k * 0.4, O.YI.YANIK, 4.0))


static func _catal(_v: Dictionary, at: Vector3) -> void:
	X.at("catal", Game.jutsu_floor_at(at), at + Vector3.FORWARD, 0.7, 0.0)
	A.kivilcim(at + Vector3.UP * 0.5, 6, Vector3.UP, 60.0, 2.0, 5.0)
