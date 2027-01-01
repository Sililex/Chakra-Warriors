extends RefCounted
## Doton: Dochū Eigyo no Jutsu v2 (Doton rehberi kart 025, palet Y): balık gibi sessiz yanal süzülme.
## Oynanış eskisiyle birebir (DotonFXA.dochu_eigyo_no_jutsu + _stealth): çıkış çatlağı (2.2*0.8 → "cracked" 5 sn), gizlenme etkisi
## 8 + kademe*2 sn, 30 m içindeki düşmanlar hedefi yarı süre kaybeder, beden en çok 4 sn görünmez; iz döngüsü every(4.0, 0.15).
## Görsel: plan/blender/doton/v2/doton_dochu_eigyo_no_jutsu.py → data/fx_doton_dochu_eigyo_no_jutsu.bin.
##   dalış: eğik dalış ağzı (önü yüksek dudak, ortası koyu yarık) açılır ve kapanır; büyük taş sıçraması YOK, yalnız ayak dibinde birkaç zerre.
##   süzülme: geçilen yere ince S çizgisi (dar oluk, iki alçak dudak); her parça önce dış kenarından, en son orta çizgisinden kapanır.
##   çıkış: iz tek çizgide kapanır, iki toprak kapağı yana açılıp beden çıkar.
## Gizlilik: iz ve ağız yalnız izinli görünümde (oyuncunun kendisi ya da müttefiki); düşman kullanınca oyuncuya ipucu verilmez.

const ID := "doton_dochu_eigyo_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	var p0: Vector3 = pj.gp(c.global_position)
	var gor := _izinli(c)
	_burst_zone(c.global_position, 0.8)
	if gor and not v.is_empty():
		_dalis(v, p0, _yatay(c.face_dir()))
	Sfx.play("earth", p0, 1.7, 0.3)   # ince kum hışırtısı
	var last := {"p": p0, "y": 1.0}
	var c_kutu := [c]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	pj.every(4.0, 0.15, func(i: int, _k: float):
		var c_can: Node3D = VFX.canli(c_kutu)
		if not pj.live(c_can):
			return
		var q: Vector3 = pj.gp(c_can.global_position)
		var mv: Vector3 = q - last["p"]
		mv.y = 0.0
		if mv.length() > 0.25:
			if gor and not v.is_empty():
				_iz(v, last["p"], q, float(last["y"]))
				last["y"] = -float(last["y"])
			if i % 3 == 0:
				Sfx.play("earth", q, 1.9, 0.12)
			last["p"] = q, Callable())
	_stealth(pj, c, ID, func():
		var q: Vector3 = pj.gp(c.global_position)
		if gor and not v.is_empty():
			_cikis(v, q, _yatay(c.face_dir()))
		Sfx.play("earth", q, 1.5, 0.35))


## Oyuncu ya da müttefiki yapınca görünür; düşman gizlenirken iz bırakmaz
static func _izinli(c: Node3D) -> bool:
	var p = Game.player
	if p == null or not is_instance_valid(p) or c == p:
		return true
	return not Combat.hostile(p, c)


static func _yatay(d: Vector3) -> Vector3:
	d.y = 0.0
	return d.normalized() if d.length() > 0.01 else Vector3.FORWARD


## Eski "toprak çıkışı" patlamasının oyun tarafı (birebir: çatlak 2.2 * s; 1.5 altı yok)
static func _burst_zone(pos: Vector3, s: float) -> void:
	var size := 2.2 * s
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(6.0, 3.0, 5.0))


## Gizlenme (eski genel gizlenme mekaniği birebir)
static func _stealth(pj, c: Node3D, id: String, on_show := Callable()) -> void:
	var d: Dictionary = Data.jutsu.get(id, {})
	if d.is_empty():
		return
	var tier = int(d.get("tier", 2))
	var dur = 8.0 + tier * 2.0
	Buffs.add("stealth_" + String(d.get("id", "")), dur, {"stealth": 1.0})
	for f in pj.get_tree().get_nodes_in_group("fighters"):
		if Combat.hostile(c, f) and f.global_position.distance_to(c.global_position) < 30 and f.has_method("lose_target"):
			f.lose_target(dur * 0.5)
	if c.get("model"):
		c.model.visible = false
		var hc := {"c": c}   # gecikmeli çağrı ölmüş / silinmiş nesneyi yakalamasın
		pj.get_tree().create_timer(minf(dur, 4.0)).timeout.connect(func():
			var cc = hc["c"]
			if is_instance_valid(cc) and cc.get("model"):
				cc.model.visible = true
				if on_show.is_valid():
					on_show.call())


static func _kur(v: Dictionary, ad: String, at: Vector3, ileri: Vector3) -> MeshInstance3D:
	var m := O.mi(v, ad, O.tas("Y"), {}, false)
	O.sahne().add_child(m)
	m.global_position = at
	m.global_basis = Basis.looking_at(ileri, Vector3.UP)
	return m


## Eğik dalış ağzı: 0.12 sn'de açılır (dudak kalkar), 0.5 sn durur, 0.5 sn'de kenardan içe kapanır
static func _dalis(v: Dictionary, p: Vector3, ileri: Vector3) -> void:
	var m := _kur(v, "dalis", p + Vector3.UP * 0.02, ileri)
	var b0 := m.global_basis
	O.surec(m, 1.15, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		u = 1.0 - pow(1.0 - u, 3.0)
		m.global_basis = b0 * Basis.from_scale(Vector3(0.6 + 0.4 * u, 0.15 + 0.85 * u, 0.7 + 0.3 * u))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.62) / 0.5, 0.0, 1.0)))
	if O.kamera_uzak(p) < 30.0:
		var z := O.toz(8, 0.25, Vector3(0, 1, 0) + ileri * 0.4, 35.0, 1.0, 2.2, ["AE9574", "68503F"], true, 0.6)
		O.sahne().add_child(z)
		z.global_position = p + Vector3.UP * 0.05
		z.get_tree().create_timer(0.9).timeout.connect(z.queue_free)


## Dar iz parçası a → b: yanlara sırayla ±8° bükülerek ince S çizgisi; 0.1 sn'de kabarır, 1.0 sn durur, 0.55 sn'de kapanır
static func _iz(v: Dictionary, a: Vector3, b: Vector3, yan: float) -> void:
	var d := b - a
	var L := Vector2(d.x, d.z).length()
	var yon := _yatay(d).rotated(Vector3.UP, deg_to_rad(8.0) * yan)
	var orta := (a + b) * 0.5
	orta.y = Game.jutsu_floor_at(orta).y
	var m := _kur(v, "iz", orta + Vector3.UP * 0.01, yon)
	var b0 := m.global_basis
	var boy := maxf(0.6, L * 1.35 / 1.2)
	O.surec(m, 1.65, func(x: float):
		var u := clampf(x / 0.1, 0.0, 1.0)
		m.global_basis = b0 * Basis.from_scale(Vector3(0.85 + 0.15 * u, maxf(0.05, u), boy))
		m.set_instance_shader_parameter("sonum", clampf((x - 1.1) / 0.55, 0.0, 1.0)))


## Çıkış: önce toprak kabarır, iki kapak menteşesinden yana açılır (0.18 sn), durur, sonra kendi ağırlığıyla kapanıp gömülür
static func _cikis(v: Dictionary, p: Vector3, ileri: Vector3) -> void:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = p + Vector3.UP * 0.01
	kok.global_basis = Basis.looking_at(ileri, Vector3.UP)
	var kap: Array = []
	for s in [1.0, -1.0]:
		var piv := Node3D.new()
		kok.add_child(piv)
		piv.position = Vector3(0.12 * s, 0, 0)
		piv.rotation.y = 0.0 if s > 0 else PI
		var k := O.mi(v, "kanat", O.tas("Y"), {}, false)
		piv.add_child(k)
		kap.append(k)
	var orta := O.mi(v, "iz", O.tas("Y"), {}, false)
	kok.add_child(orta)
	orta.scale = Vector3(1.0, 1.0, 1.1)
	O.surec(kok, 1.3, func(x: float):
		var ac := 1.0 - pow(1.0 - clampf(x / 0.18, 0.0, 1.0), 3.0)
		var kapan := clampf((x - 0.55) / 0.45, 0.0, 1.0)
		for k in kap:
			(k as Node3D).rotation.z = lerpf(1.2, -0.5, ac) - 0.8 * kapan * kapan
			(k as Node3D).position.y = -0.3 * kapan
			(k as GeometryInstance3D).set_instance_shader_parameter("sonum", clampf((x - 0.85) / 0.45, 0.0, 1.0))
		orta.set_instance_shader_parameter("sonum", clampf((x - 0.4) / 0.6, 0.0, 1.0)))
	if O.kamera_uzak(p) < 30.0:
		for s in [1.0, -1.0]:
			var yan: Vector3 = ileri.cross(Vector3.UP) * s
			var z := O.toz(6, 0.2, yan + Vector3.UP * 1.2, 25.0, 1.2, 2.4, ["AE9574", "68503F"], true, 0.6)
			O.sahne().add_child(z)
			z.global_position = p + yan * 0.3 + Vector3.UP * 0.1
			z.get_tree().create_timer(0.9).timeout.connect(z.queue_free)
