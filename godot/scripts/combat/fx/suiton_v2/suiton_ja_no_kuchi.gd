extends RefCounted
## Suiton: Ja no Kuchi v2 (Suiton rehberi kart 058): yassı başlı, uzun kesintisiz su yılanı.
## Oynanış eskisiyle birebir (suiton_g5.ja_no_kuchi): hedef 18 m, meşguliyet 0.9; hedef yoksa olmaz; hedef 3.5 sn bağlanır, 3.5 sn boyunca
## 0.5 sn'de bir hasar 0.2 (itme yok, hafif, suiton); su yılanı hedefin yerinde, 3.2. sn'de yıkılır.
## Görsel: plan/blender/suiton/v2/suiton_ja_no_kuchi.py → data/fx_suiton_ja_no_kuchi.bin. Yılan hedefin kullanıcı tarafında yerden çıkar,
## geniş S kıvrımla yükselir (gövde kökten başa açılır), yassı baş çenesi açık yükselir, 0.55-0.75 sn'de hedefin üstüne iner ve alt çene
## yukarı kapanır; tutuş boyunca gövde dalgalanır; 3.2. sn'de baş iki yana dökülür, gövde baştan köke çözülür, yer ıslanır.
## Dev hedefte bütün yılan hedef boyuna göre büyür (ClanJutsu.body_scale).

const ID := "suiton_ja_no_kuchi"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const N := Vector3(0, 3.2, 1.6)   # boyun / çene eklemi (yerel)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.9)
	if tt == null:
		return
	var at = pj.gp(tt.global_position)
	var f := _duz(at - c.global_position)
	_yilan(v, at, f, ClanJutsu.body_scale(tt))
	pj.st(tt, "bind", 3.5)
	var h := {"c": c, "tt": tt}   # sonra çalışan lambda düğüm yakalamasın
	pj.every(3.5, 0.5, func(_i, _k):
		var hedef = h["tt"]
		var cc = h["c"]
		if is_instance_valid(hedef) and pj.live(hedef) and is_instance_valid(cc):
			hedef.take_hit(pj.inf(cc, "suiton_ja_no_kuchi", 0.2, {"knock": 0.0, "kind": "light", "element": "suiton"})), Callable())
	Sfx.play("water", at, 0.6)


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


static func _yilan(v: Dictionary, at: Vector3, f: Vector3, bs: float) -> void:
	var uzak := O.kamera_uzak(at)
	if uzak > 120.0:
		return
	var D := O.su("D")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.look_at(at + f, Vector3.UP)
	kok.scale = Vector3.ONE * bs
	var gv := O.mi(v, "govde", D, {"dalga": 0.05, "akis": 2.5, "salinim": 0.06, "sonum": 0.9})
	kok.add_child(gv)
	var ek := Node3D.new()
	ek.position = N
	kok.add_child(ek)
	var bas := O.mi(v, "bas", D, {"dalga": 0.03, "akis": 1.5, "sonum": 1.0})
	var cene := O.mi(v, "cene", D, {"dalga": 0.03, "akis": 1.5, "sonum": 1.0})
	var bp := Node3D.new()
	var cp := Node3D.new()
	ek.add_child(bp)
	ek.add_child(cp)
	bp.add_child(bas)
	cp.add_child(cene)
	# yerden çıkış: kökte sıçrayan damlalar
	if uzak < 60.0:
		var dm := O.damla(18, 0.6, Vector3.UP, 40.0, 3.0, 7.0, ["ADF4EF", "258BAA"])
		O.sahne().add_child(dm)
		dm.global_position = kok.global_transform * Vector3(0.2, 0.0, 5.2)
		dm.get_tree().create_timer(1.2).timeout.connect(dm.queue_free)
	Sfx.play("wind", at, 0.5, 0.3)   # kayarak yaklaşan tıslama
	O.surec(kok, 3.85, func(x: float):
		var ac := clampf(x / 0.6, 0.0, 1.0)
		var vur := clampf((x - 0.55) / 0.2, 0.0, 1.0)
		vur = vur * vur * (3.0 - 2.0 * vur)
		var yik := clampf((x - 3.2) / 0.6, 0.0, 1.0)
		gv.set_instance_shader_parameter("sonum", maxf(0.9 * (1.0 - ac), yik))
		gv.set_instance_shader_parameter("salinim", 0.06 + 0.1 * (1.0 - vur))
		var bg := clampf((x - 0.35) / 0.25, 0.0, 1.0)
		var th := lerpf(deg_to_rad(-10.0), deg_to_rad(53.0), vur) + 0.06 * sin(x * 5.0) * (1.0 - vur)
		var cn := lerpf(deg_to_rad(45.0), deg_to_rad(6.0), vur)
		if yik > 0.0:
			cn = lerpf(cn, 0.0, clampf(yik * 3.0, 0.0, 1.0))
		bp.rotation = Vector3(-(th - cn * 0.3), 0, 0)
		cp.rotation = Vector3(-(th + cn * 0.7), 0, 0)
		var nef := 1.0 + 0.04 * sin(x * 6.0) * vur
		ek.scale = Vector3(nef * (1.0 + 0.7 * yik), nef * (1.0 - 0.5 * yik), nef)
		bas.set_instance_shader_parameter("sonum", maxf(1.0 - bg, yik))
		cene.set_instance_shader_parameter("sonum", maxf(1.0 - bg, yik)))
	var hk := {"kok": kok}
	kok.get_tree().create_timer(3.2).timeout.connect(func():
		var k = hk["kok"]
		if k == null or not is_instance_valid(k):
			return
		var hp: Vector3 = k.global_transform * Vector3(0, 1.6, 0.2)
		Sfx.play("water", hp, 0.8, 0.7)
		if O.kamera_uzak(hp) < 60.0:
			var dm2 := O.damla(28, 1.0, Vector3.UP, 110.0, 3.0, 7.0, ["ADF4EF", "258BAA"])
			O.sahne().add_child(dm2)
			dm2.global_position = hp
			dm2.get_tree().create_timer(1.4).timeout.connect(dm2.queue_free)
		if not WaterWaves.ground_on_water(at, 4.0, "decal"):
			O.YI.ekle(at, 4.0, O.YI.SU, 5.0))
