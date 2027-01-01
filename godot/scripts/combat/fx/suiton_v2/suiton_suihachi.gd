extends RefCounted
## Suiton: Suihachi v2 (Suiton rehberi kart 071): avuç çizgileri görünen dev su eli. Yandan yerden çıkan önkol, hedefin arkasında dik avuç;
## dört parmak (3 boğum) hedefin gövdesine yatay sarılır, başparmak dıştan karşı yönde kapanır. Boğumlar sırayla kapanır, her sıkışta
## parmak aralarından su sızar; bırakınca parmaklar açılır, uçlar liflere dağılır, el yere çöküp alçak halka bırakır.
## Oynanış eskisiyle birebir (suiton_g3.suihachi): meşguliyet 0.9, menzil 20 (hedef yoksa 9 m ileri), 0.6 sn'de 2.6 m içindeki düşmanlara
## 2 sn "bind", 2 sn boyunca 0.5 sn'de bir 0.3 hasar (yarıçap e.radius + 0.3, knock 0, light), "water" sesi.
## Görsel: plan/blender/suiton/v2/suiton_suihachi.py → data/fx_suiton_suihachi.bin. Her kare (60+ kare/sn) boğum boğum hesaplanır.

const ID := "suiton_suihachi"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")

## (yükseklik, ölçek) işaret → serçe; boğum boyları (işaret parmağı)
const PARMAK := [[1.82, 1.0], [1.37, 1.08], [0.92, 1.0], [0.5, 0.82]]
const BOY := [1.6, 1.35, 1.1]
const BBOY := [1.25, 1.0]
const RC := 1.25     # kapalı parmak ekseninin yarıçapı (hedef ekseninden)
const RT := 2.05     # başparmak dıştan
const SIK := [0.6, 1.1, 1.6, 2.1]   # eski every(2.0, 0.5) vuruş anları (0.6 sn gecikmeden sonra)
const BIRAK := 2.6


static func _b(x: float, y: float, z: float) -> Vector3:   # Blender → Godot
	return Vector3(x, z, -y)


static func _yum(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 20.0)
	var at = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var f: Vector3 = at - c.global_position
	f.y = 0.0
	f = f.normalized() if f.length() > 0.01 else Vector3.FORWARD
	var durum := {"birak": BIRAK}
	if not v.is_empty():
		var olc := 1.0
		if tt and is_instance_valid(tt):
			var rad := float(tt.get("radius")) if tt.get("radius") != null else 0.45
			var boy := float(tt.get("height")) if tt.get("height") != null else 1.8
			olc = clampf(maxf(rad / 0.5, boy / 2.0), 1.0, 4.0)   # dev hedefte el büyür, eklem aralıkları aynı oranda
		_el(v, at, f, olc, durum)
	var h := {"c": c}   # gecikmeli işlerde silinmiş düğüm yakalanmasın
	pj.after(0.6, func():
		var c2 = h["c"]
		if not is_instance_valid(c2) or not pj.live(c2):
			durum["birak"] = 0.6   # kullanan düştü: el hemen açılır
			return
		for e in pj.enemies_near(c2, at, 2.6):
			if pj.live(e) and e.has_method("apply_status"):
				e.apply_status("bind", 2.0)
		pj.every(2.0, 0.5, func(_i, _k):
			var c3 = h["c"]
			if not is_instance_valid(c3):
				return
			for e in pj.enemies_near(c3, at, 2.6):
				if pj.live(e):
					pj.hit(c3, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(c3, "suiton_suihachi", 0.3, {"knock": 0.0, "kind": "light", "element": "suiton"}))))
	Sfx.play("water", at, 0.8)


## Bir parmağın boğum zinciri (el yerelinde, Godot): kap[j] 0 açık → 1 kapalı. Dönen [[kök, yön, boy], ...]
static func _zincir(z: float, s: float, kap: Array, rc: float) -> Array:
	var ph := deg_to_rad(66.0)
	var p := _b(cos(ph) * rc, sin(ph) * rc, z)
	var acik := ph - PI / 2.0 + deg_to_rad(30.0)
	var out := []
	for j in 3:
		var L: float = BOY[j] * s
		var d := 2.0 * asin(minf(0.99, L / (2.0 * rc)))
		var kapali := ph - d / 2.0 - PI / 2.0
		var k: float = kap[j]
		var th := lerpf(acik, kapali, k)
		var yon := _b(cos(th), sin(th), (z - 1.17) * 0.18 * (1.0 - k)).normalized()
		out.append([p, yon, s])
		p += yon * L
		ph -= d * k
		acik = th - deg_to_rad(8.0)
	return out


static func _bas_zincir(kap: Array, rt: float) -> Array:
	var ph := deg_to_rad(160.0)
	var p := _b(cos(ph) * rt, sin(ph) * rt, 1.2)
	var acik := ph + PI / 2.0 - deg_to_rad(35.0)
	var out := []
	for j in 2:
		var L: float = BBOY[j]
		var d := 2.0 * asin(minf(0.99, L / (2.0 * rt)))
		var k: float = kap[j]
		var th := lerpf(acik, ph + d / 2.0 + PI / 2.0, k)
		var yon := _b(cos(th), sin(th), -0.05 + 0.25 * (1.0 - k)).normalized()
		out.append([p, yon, 1.0])
		p += yon * L
		ph += d * k
		acik = th + deg_to_rad(6.0)
	return out


static func _koy(m: Node3D, e: Array) -> void:
	var yon: Vector3 = e[1]
	m.transform = Transform3D(Basis.looking_at(yon, Vector3.UP).scaled(Vector3.ONE * float(e[2])), e[0])


static func _el(v: Dictionary, at: Vector3, f: Vector3, olc: float, durum: Dictionary) -> void:
	var D := O.su("D")
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	kok.look_at(at + f, Vector3.UP)   # -Z: kullanandan hedefe (avuç hedefin ötesinde)
	kok.scale = Vector3.ONE * olc
	var el := Node3D.new()
	kok.add_child(el)
	var govde := O.mi(v, "el", D, {"dalga": 0.035, "akis": 1.1, "kopuk": 1.0})
	el.add_child(govde)
	var parmak := []   # [[mesh1, mesh2, mesh3], ...]
	for i in 4:
		var sira := []
		for j in 3:
			var m := O.mi(v, "p%d" % (j + 1), D, {"dalga": 0.03, "akis": 1.6, "kopuk": 1.0})
			el.add_child(m)
			sira.append(m)
		parmak.append(sira)
	var bas := []
	for j in 2:
		var m := O.mi(v, "b%d" % (j + 1), D, {"dalga": 0.03, "akis": 1.6})
		el.add_child(m)
		bas.append(m)
	# önkolun yerden çıktığı yer: kırık taç (yer sabit, el yükselirken suyu delip çıkar)
	var etek := O.mi(v, "etek", D, {"dalga": 0.05, "akis": 2.0, "salinim": 0.04})
	kok.add_child(etek)
	etek.position = _b(-3.35, 1.3, 0.0)
	etek.scale = Vector3.ONE * 0.2
	var yerel := {"sizdi": -1, "lif": false}
	O.surec(kok, 4.2, func(x: float):
		var br: float = durum["birak"]
		# yükseliş 0-0.5 sn (önce bilek, sonra avuç; hafif yan yatış düzelir)
		var e := 1.0 - pow(1.0 - clampf(x / 0.5, 0.0, 1.0), 3.0)
		var cok := _yum((x - br - 0.2) / 0.6)
		el.position = Vector3(0, -3.6 * (1.0 - e) - 2.4 * cok, 0)
		el.rotation = Vector3(0, 0, 0.3 * (1.0 - e))
		# sıkış nabzı (her vuruşta 0.18 sn)
		var nab := 0.0
		for tk in SIK:
			if tk < br:
				var u: float = (x - float(tk)) / 0.18
				if u > 0.0 and u < 1.0:
					nab = maxf(nab, sin(u * PI))
		el.scale = Vector3(1.0 + 0.035 * nab, 1.0 - 0.03 * nab, 1.0 + 0.035 * nab)
		var ac := _yum((x - br) / 0.3)   # bırakış: açılma
		var rc := RC * (1.0 - 0.07 * nab)
		for i in 4:
			var kap := []
			for j in 3:
				kap.append(_yum((x - 0.42 - 0.07 * j - 0.02 * i) / 0.2) * (1.0 - 0.75 * ac))
			var z: Vector2 = Vector2(PARMAK[i][0], PARMAK[i][1])
			var ch := _zincir(z.x, z.y, kap, rc)
			for j in 3:
				_koy(parmak[i][j], ch[j])
				(parmak[i][j] as GeometryInstance3D).set_instance_shader_parameter("sonum", clampf((x - br - 0.08) / 0.5, 0.0, 1.0))
		var bk := []
		for j in 2:
			bk.append(_yum((x - 0.5 - 0.08 * j) / 0.2) * (1.0 - 0.8 * ac))
		var bz := _bas_zincir(bk, RT * (1.0 - 0.04 * nab))
		for j in 2:
			_koy(bas[j], bz[j])
			(bas[j] as GeometryInstance3D).set_instance_shader_parameter("sonum", clampf((x - br - 0.05) / 0.5, 0.0, 1.0))
		govde.set_instance_shader_parameter("sonum", clampf((x - br - 0.3) / 0.6, 0.0, 1.0))
		govde.set_instance_shader_parameter("kopuk", 1.0 + 0.6 * nab)
		# etek: 0-0.18 sn taç kalkar, sonra yaka olarak durur; çöküşte söner
		var te := _yum(x / 0.18)
		etek.scale = Vector3(0.3 + 0.7 * te, 0.2 + 1.0 * te - 0.35 * _yum((x - 0.3) / 0.5), 0.3 + 0.7 * te)
		etek.set_instance_shader_parameter("sonum", clampf((x - br - 0.3) / 0.6, 0.0, 1.0))
		# sızıntı: her sıkışta parmak aralarından
		for k in SIK.size():
			if float(SIK[k]) < br and x >= float(SIK[k]) and int(yerel["sizdi"]) < k:
				yerel["sizdi"] = k
				if uzak < 45.0:
					_siz(v, D, kok, el, rc, uzak)
				Sfx.play("water", at, 0.55 + 0.05 * k, 0.45)
		if x >= br and not yerel["lif"]:
			yerel["lif"] = true
			_birak(v, D, kok, parmak, at, olc, uzak))
	# ilk kalkış: yer suyu delinir
	if uzak < 50.0:
		var dm := O.damla(18 if uzak < 20.0 else 8, 0.6 * olc, Vector3.UP, 35.0, 3.0, 7.0, ["ADF4EF", "258BAA"])
		O.sahne().add_child(dm)
		dm.global_position = etek.global_position + Vector3.UP * 0.3
		dm.get_tree().create_timer(1.5).timeout.connect(dm.queue_free)


## Parmak aralığından dökülen ince akış (hedefin önünde, parmakların bitişik kenarından aşağı)
static func _siz(v: Dictionary, D: Material, kok: Node3D, el: Node3D, rc: float, uzak: float) -> void:
	for i in 3:
		var z: float = (PARMAK[i][0] + PARMAK[i + 1][0]) * 0.5
		var ph := deg_to_rad(randf_range(-100.0, -20.0))
		var m := O.mi(v, "sizinti", D, {"dalga": 0.02, "akis": 3.0})
		el.add_child(m)
		m.position = _b(cos(ph) * (rc + 0.25), sin(ph) * (rc + 0.25), z)
		m.rotation.y = randf() * TAU
		var b0 := randf_range(0.6, 1.0)
		var sk := m
		var tw := sk.create_tween()
		tw.tween_method(func(u: float):
			sk.scale = Vector3(1.0, maxf(0.05, b0 * minf(1.0, u * 2.5)), 1.0)
			sk.set_instance_shader_parameter("sonum", clampf((u - 0.45) / 0.55, 0.0, 1.0)), 0.0, 1.0, 0.55)
		tw.tween_callback(sk.queue_free)
	if uzak < 25.0:
		var dm := O.damla(10, 0.9, Vector3.DOWN, 50.0, 0.5, 2.0, ["ADF4EF", "258BAA"])
		O.sahne().add_child(dm)
		dm.global_position = kok.to_global(_b(0.4, -1.0, 1.2))
		dm.get_tree().create_timer(1.2).timeout.connect(dm.queue_free)


## Bırakış: parmak uçları liflere dağılır, yere alçak halka + ıslak leke
static func _birak(v: Dictionary, D: Material, kok: Node3D, parmak: Array, at: Vector3, olc: float, uzak: float) -> void:
	if uzak < 40.0:
		for i in 4:
			var uc: Node3D = parmak[i][2]
			var lf := O.mi(v, "lif", D, {"dalga": 0.02, "akis": 2.5, "salinim": 0.08})
			O.sahne().add_child(lf)
			lf.global_transform = uc.global_transform
			lf.global_position = uc.to_global(Vector3(0, 0, -1.1))
			var g0 := lf.global_position
			O.surec(lf, 0.7, func(x: float):
				lf.scale = Vector3.ONE * olc * (0.3 + 1.1 * _yum(x / 0.35))
				lf.global_position = g0 + Vector3.DOWN * 2.2 * x * x
				lf.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.5, 0.0, 1.0)))
	var hl := O.mi(v, "halka", D, {"dalga": 0.04, "akis": 1.5, "salinim": 0.05})
	O.sahne().add_child(hl)
	hl.global_position = at + Vector3.UP * 0.02
	O.surec(hl, 1.0, func(x: float):
		var u := 1.0 - pow(1.0 - clampf((x - 0.25) / 0.75, 0.0, 1.0), 2.0)
		hl.scale = Vector3(1.0, 1.0 - 0.6 * u, 1.0) * olc * (1.4 + 2.8 * u) if x > 0.25 else Vector3.ONE * 0.01
		hl.set_instance_shader_parameter("sonum", clampf((x - 0.55) / 0.45, 0.0, 1.0)))
	var tx = (v.get("t", {}) as Dictionary).get("islak")
	if tx:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tx
		dc.size = Vector3(7.0, 2.0, 7.0) * olc
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = at + Vector3.UP * 0.4
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(4.5)
		tw.tween_property(dc, "modulate:a", 0.0, 1.5)
		tw.tween_callback(dc.queue_free)
	if uzak < 40.0:
		var dm := O.damla(24 if uzak < 20.0 else 10, 1.6 * olc, Vector3.UP, 70.0, 2.0, 5.0, ["ADF4EF", "258BAA"])
		O.sahne().add_child(dm)
		dm.global_position = at + Vector3.UP * 1.5 * olc
		dm.get_tree().create_timer(1.5).timeout.connect(dm.queue_free)
	Sfx.play("water", at, 0.7, 0.8)
