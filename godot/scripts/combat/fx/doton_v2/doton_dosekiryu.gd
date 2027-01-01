extends RefCounted
## Doton: Dosekiryū v2 (Doton rehberi kart 036, palet M; kayalar T): kaya yüklü geniş çamur cephesi.
## Oynanış eskisiyle birebir (DotonFXA.dosekiryu): meşguliyet 0.9, "crouch" 1.4; on adım (her 0.06 sn) atanın 1.5 + k*1.6 m önünde
## yarık bölgesi (1.6) + 2.2 m vuruş (hasar 0.15, itme 7, hafif, akış yönünde) + 3 sn yavaşlatma; sarsıntı 0.4.
## Görsel (plan/blender/doton/v2/doton_dosekiryu.py): ön sırt 0.62 sn'de 18.5 m ilerler (önü yüksek, arkası alçak), tepesinde iri kayalar
## birbirine çarparak yuvarlanır, aralarından çamur dilleri öne fışkırır; arkasında çamur dili dilim dilim zemine oturarak uzar (her dilim
## yolun eğimine ve yan eğimine göre döner: taban zemini izler). Sonda kayalar yanlara ayrılır, arkadan gelen çamur üstlerini kaplar;
## sel 2.4 sn durur, 1.3 sn'de çözülüp toprağa çekilir. Yanlara ağır topaklar savrulur; çimen akış yönünde yatar (yer izi).

const ID := "doton_dosekiryu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const L := 18.5


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	pj.anim(c, "crouch", 1.4)
	var d: Vector3 = pj.fwd(c, t)
	var p0: Vector3 = c.global_position
	var sd := d.cross(Vector3.UP)
	sd = sd.normalized() if sd.length() > 0.01 else Vector3.RIGHT
	if not v.is_empty():
		_sel(pj, v, p0, d, sd)
	var H := {"c": c}   # sonradan çalışan işler düğümü sözlükten alır (silinmiş yakalama hatası olmasın)
	for k in 10:
		pj.after(k * 0.06, func():
			var cc = H["c"]
			if not is_instance_valid(cc):
				return
			var q: Vector3 = pj.gp(cc.global_position + d * (1.5 + k * 1.6))
			if not v.is_empty():
				_topak(v, q, d, sd)
			O.YI.ekle(q, 2.2, O.YI.SU, 6.0, d, 0.8)
			_crack_zone(q, 1.6, 6.0)
			for e in pj.hit(cc, q + Vector3.UP * 0.5, 2.2, pj.inf(cc, "doton_dosekiryu", 0.15, {"knock": 7.0, "kind": "light", "element": "doton", "dir": d})):
				pj.st(e, "slow", 3.0))
	pj.shake(0.4)
	Sfx.play("earth", c.global_position, 0.8)
	Sfx.play("water", c.global_position, 0.55, 0.7)


## Eski yarık bölgesi (DotonFXA._crack_zone birebir)
static func _crack_zone(pos: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(pos, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


static func _gen(z: float) -> float:
	var kz := clampf(z / L, 0.0, 1.0)
	return lerpf(2.0, 4.8, clampf(kz * 4.0, 0.0, 1.0)) + 0.4 * kz


static func _boy(z: float) -> float:
	var kz := clampf(z / L, 0.0, 1.0)
	return lerpf(0.4, 1.0, clampf(kz * 3.0, 0.0, 1.0))


## Zemine oturan taban: ileri ekseni eğimden, yan ekseni iki kenarın zemin farkından (yan eğimde etek uzar, havada kalmaz)
static func _taban(pj, p: Vector3, d: Vector3, sd: Vector3, uz: float, gen: float) -> Transform3D:
	var f1: Vector3 = pj.gp(p - d * uz)
	var f2: Vector3 = pj.gp(p + d * uz)
	var l: Vector3 = pj.gp(p - sd * gen * 0.5)
	var r: Vector3 = pj.gp(p + sd * gen * 0.5)
	var on := (f2 - f1)
	on = on.normalized() if on.length() > 0.01 else d
	var yan := (r - l)
	yan = (yan - on * yan.dot(on)).normalized() if yan.length() > 0.01 else sd
	var z := -on
	var y := z.cross(yan).normalized()
	var mrk: Vector3 = pj.gp(p)
	return Transform3D(Basis(yan, y, z), mrk)


static func _sel(pj, v: Dictionary, p0: Vector3, d: Vector3, sd: Vector3) -> void:
	var uzak := O.kamera_uzak(p0 + d * 8.0)
	var M := O.camur("M", 1.0)
	var T := O.tas("T")
	# arkadaki gövde dilimleri: her biri arka ucundan öne doğru uzar (baş geçerken), dilimler üst üste biner
	var son := Node3D.new()   # süreç taşıyıcı; bütün geçici parçalar onun çocuğu, onunla birlikte silinir
	O.sahne().add_child(son)
	var dil := []
	var n := 9
	for i in n:
		var zb := 0.6 + i * 2.0          # dilimin arka ucu
		var zc := zb + 1.1
		var gen := _gen(zc)
		var tf := _taban(pj, p0 + d * zc, d, sd, 1.1, gen)
		var kok := Node3D.new()
		son.add_child(kok)
		kok.global_transform = Transform3D(tf.basis, tf.origin - tf.basis.z * -1.1)   # kök arka uçta
		var m := O.mi(v, "camur_kuyruk" if i == 0 else "camur_govde%d" % (i % 2), M, {"akis": 2.5, "dalga": 0.06}, uzak < 50.0)
		m.position = Vector3(0, 0, -1.1)
		kok.add_child(m)
		kok.scale = Vector3(gen, _boy(zc) * randf_range(0.9, 1.05), 0.02)
		kok.visible = false
		dil.append([kok, m, zb])
	# ön sırt + kayalar
	var on := Node3D.new()
	son.add_child(on)
	var cp := O.mi(v, "camur_cephe", M, {"akis": 3.0, "dalga": 0.07}, uzak < 50.0)
	on.add_child(cp)
	var kayalar := []
	for i in 4:
		var kk := O.mi(v, "kaya%d" % i, T)
		on.add_child(kk)
		var x := -1.7 + i * 1.15 + randf_range(-0.2, 0.2)
		kk.position = Vector3(x / 4.6, 1.25 + randf_range(-0.1, 0.15), -0.35 + randf_range(-0.2, 0.2))   # x: genişlik payı, y: model boyu
		kk.rotation = Vector3(randf() * TAU, randf() * TAU, randf() * TAU)
		kk.scale = Vector3.ONE * randf_range(1.0, 1.35)
		kayalar.append([kk, kk.position, randf_range(7.0, 11.0), randf() * TAU])
	var ortu := []
	var st := {"ayrildi": false, "ses": false, "px": 0.0}
	var on_kutu := [on]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(son, 4.35, func(x: float):
		var on_can = VFX.canli(on_kutu)
		var dt: float = x - st["px"]
		st["px"] = x
		var h := lerpf(0.3, L + 0.4, clampf(x / 0.62, 0.0, 1.0))   # eski baş ilerleyişi
		var akis := clampf(1.0 - (x - 0.62) / 0.8, 0.0, 1.0)
		var bitis := clampf((x - 3.02) / 1.3, 0.0, 1.0)
		# dilimler
		for e in dil:
			var kok: Node3D = e[0]
			var m: MeshInstance3D = e[1]
			var zb: float = e[2]
			var u := clampf((h - 0.35 - zb) / 2.2, 0.0, 1.0)
			kok.visible = u > 0.0
			kok.scale.z = maxf(0.02, u)
			m.set_instance_shader_parameter("akis", 0.6 + 2.2 * akis)
			m.set_instance_shader_parameter("dalga", 0.03 + 0.04 * akis)
			m.set_instance_shader_parameter("sonum", bitis)
		# ön sırt
		if is_instance_valid(on_can):
			var hp := clampf(h - 0.35, 0.0, L)
			var gen := _gen(hp)
			var tf := _taban(pj, p0 + d * (0.6 + hp), d, sd, 0.8, gen)
			var cok := clampf((x - 0.62) / 0.7, 0.0, 1.0)
			on_can.global_transform = tf
			var bb := clampf(x / 0.15, 0.2, 1.0)   # ilk 0.15 sn kabararak doğar
			var boyk := _boy(hp) * 1.15 * bb
			cp.scale = Vector3(gen * 1.05 * (1.0 + 0.3 * cok), boyk * (1.0 - 0.82 * cok), 1.0 + 0.4 * cok)   # yalnız çamur esner, kayalar değil
			cp.set_instance_shader_parameter("akis", 0.8 + 2.4 * akis)
			cp.set_instance_shader_parameter("sonum", maxf(clampf((x - 1.0) / 0.4, 0.0, 1.0), bitis))
			# kayalar sırtın tepesinde yuvarlanır ve birbirine çarpar (her kare); sonda yanlara ayrılır
			if x < 0.62:
				for kr in kayalar:
					var kk: MeshInstance3D = kr[0]
					kk.rotation.x -= float(kr[2]) * dt * 2.0
					var vur := sin(x * 40.0 + float(kr[3]))
					var b0: Vector3 = kr[1]
					kk.position = Vector3(b0.x * gen * 1.05, b0.y * boyk, b0.z) + Vector3(0.06 * vur, 0.08 * absf(vur), 0)
					kk.set_instance_shader_parameter("titre", 0.01 if vur > 0.85 else 0.0)
				if x > 0.25 and not st["ses"]:
					st["ses"] = true
					Sfx.play("hit_heavy", on_can.global_position, 0.6, 0.5)   # balçık içinde tok kaya sesi
			elif not st["ayrildi"]:
				st["ayrildi"] = true
				for kr in kayalar:
					var kk: MeshInstance3D = kr[0]
					var gp := kk.global_transform
					on_can.remove_child(kk)
					son.add_child(kk)
					kk.global_transform = gp
					var x0: float = (kr[1] as Vector3).x * 4.6
					var hedef: Vector3 = pj.gp(gp.origin + sd * signf(x0 if absf(x0) > 0.1 else 1.0) * randf_range(1.2, 2.4) + d * randf_range(0.2, 1.2))
					ortu.append([kk, gp.origin, hedef + Vector3.UP * 0.25, null])
			if cok >= 1.0 and is_instance_valid(on_can) and on_can.visible:
				on_can.visible = false
		# yana ayrılan kayalar: 0.62-0.95 kavisle düşer; 0.8'den sonra çamur üstlerini kaplar; bitişte çözülür
		for o in ortu:
			var kk: MeshInstance3D = o[0]
			var u := clampf((x - 0.62) / 0.33, 0.0, 1.0)
			kk.global_position = (o[1] as Vector3).lerp(o[2], u) + Vector3.UP * sin(u * PI) * 0.7
			kk.rotation.z += (1.0 - u) * 7.0 * dt
			kk.set_instance_shader_parameter("sonum", bitis)
			if x > 0.8 and o[3] == null and uzak < 60.0:
				var ob := O.mi(v, "camur_ortu", M, {"akis": 0.8, "dalga": 0.03})
				son.add_child(ob)
				ob.global_position = (o[2] as Vector3) - Vector3.UP * 0.25 - d * 0.2
				ob.rotation.y = randf() * TAU
				o[3] = ob
			if o[3] != null:
				var ob: MeshInstance3D = o[3]
				var g := clampf((x - 0.8) / 0.5, 0.0, 1.0)
				ob.scale = Vector3(1.0 + 0.3 * g, 0.2 + 1.1 * g * (1.0 - 0.3 * bitis), 1.0 + 0.3 * g) * 1.1
				ob.set_instance_shader_parameter("sonum", bitis)
		pass)


## Yanlara savrulan ağır çamur topakları (her adımda iki yana), zemine yassılaşıp çözülür
static func _topak(v: Dictionary, q: Vector3, d: Vector3, sd: Vector3) -> void:
	var uzak := O.kamera_uzak(q)
	if uzak > 45.0:
		return
	var M := O.camur("M", 1.0)
	for s in [-1.0, 1.0]:
		var b := O.mi(v, "camur_topak%d" % randi_range(0, 1), M, {"akis": 2.0, "dalga": 0.02}, false)
		O.sahne().add_child(b)
		var p0: Vector3 = q + sd * s * 2.0 + Vector3.UP * 0.3
		b.global_position = p0
		b.scale = Vector3.ONE * randf_range(1.0, 1.6)
		var hz: Vector3 = (sd * s * 0.6 + d * 0.5 + Vector3.UP).normalized() * randf_range(4.0, 6.5)
		var st := {"v": hz, "x": 0.0, "yer": false}
		var s0 := b.scale
		O.surec(b, 1.3, func(x: float):
			var dt: float = x - st["x"]
			st["x"] = x
			if not st["yer"]:
				st["v"] += Vector3(0, -20.0, 0) * dt
				var np: Vector3 = b.global_position + st["v"] * dt
				var yer := Game.terrain_height(np.x, np.z)
				if np.y < yer + 0.04:
					np.y = yer + 0.04
					st["yer"] = true
					b.scale = Vector3(s0.x * 1.6, s0.y * 0.3, s0.z * 1.6)   # yapışıp yassılaşır
				b.global_position = np
			b.set_instance_shader_parameter("sonum", clampf((x - 0.8) / 0.5, 0.0, 1.0)))
