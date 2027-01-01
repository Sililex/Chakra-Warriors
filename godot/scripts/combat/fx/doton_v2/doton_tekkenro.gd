extends RefCounted
## Doton: Tekkenrō v2 (Doton rehberi kart 066): zeminden çıkan DEV EKLEMLİ TAŞ EL hedefi kavrar ve sıkar.
## Oynanış eskisiyle birebir (doton_fx_d.tekkenro): meşguliyet 1.0, hedef 22 m (yoksa önde 9 m); 0.4 sn'de çatlak zemin
## (GroundFX "cracked", boy 3.5 × destan), 2.4 m içindeki düşmanlara "bind" 2.4 sn, 2.4 sn boyunca her 0.6 sn'de 2.4 m içindekilere
## hasar 0.45 (ağır, savurma 0). Çarpışma gövdesi yok (eskisinde de yoktu).
## Görsel: plan/blender/doton/v2/doton_tekkenro.py → data/fx_doton_tekkenro.bin. Bilek + avuç tablası önce yükselir, parmaklar açık
## yelpazede belirir; dört parmak ayrı boğumlardan sırayla kıvrılır, başparmak karşılar (hedef boyuna göre ölçek: parmaklar hedefi
## delmez); her sıkışta boğumlar biraz daha kapanır, aralardan taş tozu dökülür; bırakışta eklemler ters sırayla (uçtan köke) açılır,
## el toprağa geri çekilir. Hedef erken kurtulur ya da ölürse el erken açılır.

const ID := "doton_tekkenro"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const VX = preload("res://scripts/combat/vfx.gd")   # yalnız destan ölçeği sayısı (epic) okunur

## Blender betiğiyle aynı ölçüler (Godot ekseni: x, y yukarı, -z avuç içi)
const PX := [-1.0, -0.33, 0.33, 1.0]
const PC := [1.0, 1.08, 1.0, 0.86]
const PL := [1.1, 0.85, 0.7]
const BL := [0.9, 0.75, 0.6]
const KAPALI := [-0.96, -1.08, -1.25]     # parmak boğum kıvrılması (rad)
const ACIK_YELPAZE := [0.26, 0.09, -0.09, -0.26]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 22.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 9.0)
	var durum := {"sik": -10.0, "son_sik": -10.0, "birak": -1.0, "zaman": 0.0}
	if not v.is_empty():
		_el(pj, c, v, at, tt, durum)
	var tut := {"c": c}   # gecikmeli lambda düğüm yakalamaz
	pj.after(0.4, func():
		var ca = tut["c"]
		if not is_instance_valid(ca):
			return
		var s: float = 3.5 * VX.epic   # eski _zone(at, 3.5)
		if s >= 1.5:
			GroundFX.add(at, "cracked", s * 0.6, clampf(6.0, 3.0, 5.0))
		for e in pj.enemies_near(ca, at, 2.4):
			if pj.live(e) and e.has_method("apply_status"):
				e.apply_status("bind", 2.4)
		var tik := func(_i, _k):
			var cb = tut["c"]
			if not is_instance_valid(cb):
				return
			var var_mi := false
			for e in pj.enemies_near(cb, at, 2.4):
				if pj.live(e):
					var_mi = true
					pj.hit(cb, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(cb, "doton_tekkenro", 0.45, {"knock": 0.0, "kind": "heavy", "element": "doton"}))
			durum["sik"] = durum["zaman"]
			if not var_mi and durum["birak"] < 0.0 and durum["zaman"] > 0.9:
				durum["birak"] = durum["zaman"]   # hedef kurtuldu / öldü: el erken açılır (görsel)
		var bitti := func():
			if durum["birak"] < 0.0:
				durum["birak"] = durum["zaman"]
		pj.every(2.4, 0.6, tik, bitti))
	Sfx.play("earth", at, 0.7)


static func _parca(v: Dictionary, ad: String, mat: Material, ust: Node3D) -> MeshInstance3D:
	var m := O.mi(v, ad, mat, {})
	ust.add_child(m)
	return m


static func _el(pj, c: Node3D, v: Dictionary, at: Vector3, tt, durum: Dictionary) -> void:
	var mat := O.tas("D")
	var boy := 1.8
	var yr := 0.45
	if is_instance_valid(tt):
		boy = float(tt.get("height")) if tt.get("height") != null else 1.8
		yr = float(tt.get("radius")) if tt.get("radius") != null else 0.45
	var s := clampf(boy / 1.8, 0.9, 1.8)
	var geri: Vector3 = at - c.global_position
	geri.y = 0.0
	geri = geri.normalized() if geri.length() > 0.1 else c.face_dir()
	# el hedefin arkasında: avuç içi atana bakar, parmaklar hedefin üstünden atana doğru kapanır
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var taban: Vector3 = at + geri * (yr + 0.95 * s)
	var zy: Vector3 = Game.jutsu_floor_at(taban)
	kok.global_position = Vector3(taban.x, minf(zy.y, at.y + 0.3), taban.z)
	kok.global_basis = Basis(Vector3.UP, atan2(geri.x, geri.z)).scaled(Vector3.ONE * s)
	var el := Node3D.new()
	kok.add_child(el)
	el.position.y = -6.2
	_parca(v, "tas_avuc", mat, el)
	# parmak zincirleri
	var parmak: Array = []
	for f in 4:
		var p0 := Node3D.new()
		p0.position = Vector3(PX[f], 3.0, -0.05)
		el.add_child(p0)
		var zin: Array = []
		var ust: Node3D = p0
		for k in 3:
			var ek := Node3D.new()
			if k > 0:
				ek.position = Vector3(0, PL[k - 1] * PC[f], 0)
			ust.add_child(ek)
			_parca(v, "tas_p%d_%d" % [f, k], mat, ek)
			zin.append(ek)
			ust = ek
		parmak.append([p0, zin])
	var b0 := Node3D.new()
	b0.position = Vector3(1.3, 1.15, -0.15)
	el.add_child(b0)
	var bzin: Array = []
	var bu: Node3D = b0
	for k in 3:
		var ek := Node3D.new()
		if k > 0:
			ek.position = Vector3(0, BL[k - 1], 0)
		bu.add_child(ek)
		_parca(v, "tas_b_%d" % k, mat, ek)
		bzin.append(ek)
		bu = ek
	var bq_ac := _taban(Vector3(0.8, 0.55, -0.15))
	var bq_kap := _taban(Vector3(-0.25, 0.08, -1.0))
	# zemin kabuğu: bileğin çevresinde kırık plakalar dışa kalkar
	var kabuk: Array = []
	var uzak := O.kamera_uzak(at)
	var nk := 6 if uzak < 40.0 else 3
	for i in nk:
		var a := TAU * (i + randf_range(-0.2, 0.2)) / nk
		var d := Vector3(cos(a), 0, sin(a))
		var kb := O.mi(v, "tas_kabuk%d" % (i % 3), mat, {})
		O.sahne().add_child(kb)
		var kp: Vector3 = kok.global_position + d * randf_range(1.5, 1.9) * s
		kp = Game.jutsu_floor_at(kp)
		kb.global_position = kp - Vector3.UP * 0.5
		kb.global_basis = Basis(Vector3.UP, a).rotated(d.cross(Vector3.UP).normalized(), -randf_range(0.35, 0.6)).scaled(Vector3.ONE * s * randf_range(0.8, 1.1))
		kabuk.append([kb, kp])
	var ilk_toz := [false, false, false]
	var tiklar := [0, 0, 0]
	O.surec(kok, 4.2, func(x: float):
		durum["zaman"] = x
		# 0-0.35 bilek + avuç yükselir (yumuşak oturuş), sonda 3.2-4.2 toprağa çekilir
		var yuk := clampf(x / 0.35, 0.0, 1.0)
		yuk = 1.0 - pow(1.0 - yuk, 3.0)
		var bt: float = durum["birak"] if durum["birak"] > 0.0 else 99.0
		var in_ := clampf((x - bt - 0.4) / 0.9, 0.0, 1.0)
		el.position.y = -6.2 * (1.0 - yuk) - 6.2 * in_ * in_
		# yelpaze açılır (0.15-0.4), kıvrılma (0.4-0.65, işaretten serçeye), bırakış uçtan köke
		var ac := clampf((x - 0.12) / 0.25, 0.0, 1.0)
		var sik_g := x - float(durum["sik"])
		var sik := 0.0
		if sik_g >= 0.0 and sik_g < 0.3:
			sik = 0.09 * (1.0 - absf(sik_g - 0.07) / 0.23) if sik_g > 0.07 else 0.09 * sik_g / 0.07
		for f in 4:
			var p0: Node3D = parmak[f][0]
			var zin: Array = parmak[f][1]
			var kv := _yumusak(clampf((x - 0.4 - f * 0.035) / 0.2, 0.0, 1.0))
			p0.rotation.z = lerpf(0.0, ACIK_YELPAZE[f], ac) * (1.0 - kv * 0.85)
			for k in 3:
				var acil := _yumusak(clampf((x - bt - (2 - k) * 0.08) / 0.16, 0.0, 1.0))   # uç önce açılır
				var ger := 0.32 * ac if k == 0 else 0.08 * ac
				var hedef: float = KAPALI[k] - sik * (1.0 + 0.3 * k)
				(zin[k] as Node3D).rotation.x = lerpf(ger, hedef, kv) * (1.0 - acil) + ger * acil
		# başparmak: yana açık → hedefin önüne kapanır
		var bk := _yumusak(clampf((x - 0.47) / 0.2, 0.0, 1.0)) * (1.0 - _yumusak(clampf((x - bt) / 0.25, 0.0, 1.0)))
		b0.quaternion = bq_ac.slerp(bq_kap, bk)
		(bzin[1] as Node3D).rotation.x = -(0.55 + sik) * bk
		(bzin[2] as Node3D).rotation.x = -(0.7 + sik) * bk
		# eklem klikleri: kapanışta üç ardışık, açılışta bir
		for i in 3:
			if tiklar[i] == 0 and x > 0.42 + i * 0.07:
				tiklar[i] = 1
				Sfx.play("click", at + Vector3.UP * 3.0 * s, 0.45 - i * 0.04, 0.9)
		if not ilk_toz[0] and x > 0.02:
			ilk_toz[0] = true
			_toz(kok.global_position + Vector3.UP * 0.2, 22 if uzak < 30.0 else 8, Vector3.UP, 55.0, 3.0, 7.0, 1.4 * s)
		if not ilk_toz[1] and x > 0.62:
			ilk_toz[1] = true
			Sfx.play("earth", at, 1.3, 0.6)
		if durum["sik"] != durum["son_sik"] and uzak < 45.0:
			durum["son_sik"] = durum["sik"]   # aynı sıkışta tek toz
			# sıkışma: parmak aralarından taş tozu ve kırıntı aşağı dökülür
			_toz(at + Vector3.UP * 2.6 * s - geri * 0.3, 10, Vector3.DOWN, 35.0, 0.5, 2.0, 0.9 * s)
			Sfx.play("earth", at, 0.55, 0.55)
		if not ilk_toz[2] and x > bt and bt < 90.0:
			ilk_toz[2] = true
			Sfx.play("click", at + Vector3.UP * 3.0 * s, 0.35, 0.8)
			_toz(kok.global_position + Vector3.UP * 0.3, 14 if uzak < 30.0 else 5, Vector3.UP, 60.0, 2.0, 5.0, 1.3 * s)
		# kabuk plakaları: 0-0.25 kalkar, bırakışta çöker
		for e in kabuk:
			var kb: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
			if is_instance_valid(kb):
				var kp: Vector3 = e[1]
				var u := _yumusak(clampf(x / 0.25, 0.0, 1.0))
				kb.global_position = kp - Vector3.UP * (0.5 * (1.0 - u) + 0.6 * in_)
				kb.set_instance_shader_parameter("sonum", clampf((x - bt - 0.8) / 0.5, 0.0, 1.0)))
	pj.get_tree().create_timer(4.25).timeout.connect(func():
		for e in kabuk:
			if is_instance_valid(e[0]):
				(e[0] as Node).queue_free())


static func _yumusak(u: float) -> float:
	return u * u * (3.0 - 2.0 * u)


## başparmak kök tabanı: yerel Y = d, kıvrılma (yerel X etrafında, -Z yönüne) hedefin önünden avuca doğru
static func _taban(d: Vector3) -> Quaternion:
	var y := d.normalized()
	var z := y.cross(Vector3.UP).normalized()
	var x := y.cross(z).normalized()
	return Basis(x, y, z).orthonormalized().get_rotation_quaternion()


static func _toz(p: Vector3, adet: int, yon: Vector3, ac: float, v0: float, v1: float, r: float) -> void:
	var tz := O.toz(adet, r, yon, ac, v0, v1, ["C19668", "846349"])
	O.sahne().add_child(tz)
	tz.global_position = p
	tz.emitting = true
	tz.get_tree().create_timer(1.4).timeout.connect(tz.queue_free)
