extends RefCounted
## Santōka v2 (Suiton rehberi kart 077): temas yüzeyinde köpüren aşındırıcı su. Ağızda soluk sarı-yeşil basınç çekirdeği belirir; güdümlü
## asit jeti alt hattı düz ilerler, çevresinden küçük buhar parçaları kopar. Değdiği hedefte mat bir leke ve kenarında küçük köpükler
## doğar, yanma süresince tüter ve süre bitince temizlenir (kalıcı zırh hasarı / model bozulması yok). Yere değerse küçük aşınma lekesi.
## Oynanış eskisiyle birebir (suiton_g9.santoka): meşguliyet 0.6, menzil 22, 0.2 sn sonra ağızdan güdümlü atış (hız 28, ömür 1.2,
## yarıçap 0.5, dönüş 2.5), 1.0 hasar (knock 2, heavy), canlı hedefe 4 sn "burn"; "water" sesi.
## Görsel: plan/blender/suiton/v2/santoka.py → data/fx_santoka.bin

const ID := "santoka"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const ASIT := ["24586A", "5CA69C", "C5D77A"]   # Y paleti + asit vurgusu
const BUHAR := ["425F73", "8BAFBF", "D9ECEE"]


## Ağız: baş kemiğinden (eski atış noktasıyla aynı hesap), kemik yoksa / güncellenmemişse oyunun ağız noktası
static func _agiz_konum(pj, c: Node3D) -> Vector3:
	var m = c.get("model")
	var s = m.get("skel") if m is Node else null
	if s is Skeleton3D:
		var i: int = (s as Skeleton3D).find_bone("Head")
		if i >= 0 and (s as Skeleton3D).is_visible_in_tree():
			var b: Transform3D = (s as Skeleton3D).global_transform * (s as Skeleton3D).get_bone_global_pose(i)
			var p := b.origin
			if p.distance_to(c.global_position) <= 4.0 and p.y >= c.global_position.y + 0.3:
				return p + b.basis.y.normalized() * 0.06 + c.face_dir() * 0.2
	return pj._mouth_pos(c)


static func _yum(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	var tt = pj.tg(c, t, 22.0)
	var h := {"c": c, "tt": tt}   # gecikmeli işlerde silinmiş düğüm yakalanmasın
	if not v.is_empty():
		_agiz(pj, v, h)
	pj.after(0.2, func():
		var cc = h["c"]
		if not is_instance_valid(cc) or not pj.live(cc):
			return
		var hd = h["tt"]
		if hd != null and not is_instance_valid(hd):
			hd = null
		var from: Vector3 = _agiz_konum(pj, cc)
		var holder: Node3D = null
		var yas := {"t": 0.0, "b": 0.0}
		if not v.is_empty():
			holder = Node3D.new()
			var j := O.mi(v, "jet", O.su(ASIT), {"dalga": 0.03, "akis": 4.0, "salinim": 0.04, "kopuk": 1.0})
			var ck := O.mi(v, "cekirdek", O.su(ASIT), {"dalga": 0.02, "akis": 2.0})
			holder.add_child(j)
			holder.add_child(ck)
			holder.scale = Vector3(0.6, 0.6, 0.3)
		var pr = pj.shot(cc, from, pj.aim_at(cc, hd, from), 28.0, holder, pj.inf(cc, "santoka", 1.0, {"knock": 2.0, "kind": "heavy", "element": "suiton"}), hd, false, 1.2, func(p, hh):
			if not v.is_empty():
				_temas(v, p, hh)
			if hh and pj.live(hh) and hh.has_method("apply_status"):
				hh.apply_status("burn", 4.0))
		pr.radius = 0.5
		pr.homing_turn = 2.5
		if holder:
			var uzak := O.kamera_uzak(from)
			var holder_kutu := [holder]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
			pr.on_tick = func(p, dt: float) -> void:
				var holder_can = VFX.canli(holder_kutu)
				yas["t"] += dt
				yas["b"] += dt
				if is_instance_valid(holder_can):
					var u := _yum(float(yas["t"]) / 0.12)
					holder_can.scale = Vector3(0.6 + 0.4 * u, 0.6 + 0.4 * u, 0.3 + 0.7 * u)
				if uzak < 40.0 and float(yas["b"]) > 0.06:
					yas["b"] = 0.0
					_buhar(v, p.global_position + p.global_basis.z * randf_range(0.4, 0.9) + Vector3(randf_range(-0.15, 0.15), randf_range(0.0, 0.2), randf_range(-0.15, 0.15)), 0.6))
	Sfx.play("water", c.global_position, 1.4)


## Ağızda basınç çekirdeği (0-0.2 sn, ağzı izler)
static func _agiz(pj, v: Dictionary, h: Dictionary) -> void:
	var m := O.mi(v, "cekirdek", O.su(ASIT), {"dalga": 0.02, "akis": 3.0})
	O.sahne().add_child(m)
	O.surec(m, 0.24, func(x: float):
		var cc = h["c"]
		if not is_instance_valid(cc):
			m.visible = false
			return
		var a: Vector3 = _agiz_konum(pj, cc)
		m.global_position = a
		m.look_at(a + cc.face_dir(), Vector3.UP)
		m.scale = Vector3.ONE * (0.3 + 0.7 * _yum(x / 0.16)) * (1.0 + 0.08 * sin(x * 60.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.19) / 0.05, 0.0, 1.0)))


## Küçük buhar parçası: yükselip kesik kenarla dağılır
static func _buhar(v: Dictionary, p: Vector3, s: float) -> void:
	var m := O.mi(v, "buhar%d" % randi_range(0, 1), O.su(BUHAR), {"dalga": 0.01, "akis": 0.5, "kopuk": 0.0})
	O.sahne().add_child(m)
	m.global_position = p
	m.rotation = Vector3(0, randf() * TAU, 0)
	var b := s * randf_range(0.8, 1.2)
	O.surec(m, 0.5, func(x: float):
		m.global_position = p + Vector3.UP * 0.9 * x
		m.scale = Vector3.ONE * b * (0.5 + 0.8 * x)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.4, 0.0, 1.0)))


## Temas: hedefte mat leke (yanma süresince), yerde küçük aşınma; kenarda köpük kabarcıkları nabız atar, buhar tüter
static func _temas(v: Dictionary, p: Vector3, hh: Node3D) -> void:
	var A := O.su(ASIT)
	Sfx.play("water", p, 1.7, 0.6)
	var dm := O.damla(10, 0.2, Vector3.UP, 70.0, 1.5, 3.5, ["C5D77A", "5CA69C"])
	O.sahne().add_child(dm)
	dm.global_position = p
	dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)
	var kok := Node3D.new()
	var sure := 4.0
	var olc := 1.0
	if hh != null and is_instance_valid(hh):
		hh.add_child(kok)
		var lp := hh.to_local(p)
		var yat := Vector3(lp.x, 0.0, lp.z)
		yat = yat.normalized() if yat.length() > 0.05 else Vector3.BACK
		var rad := float(hh.get("radius")) if hh.get("radius") != null else 0.45
		var boy := float(hh.get("height")) if hh.get("height") != null else 1.8
		kok.position = yat * rad * 0.95 + Vector3(0, clampf(lp.y, boy * 0.3, boy * 0.85), 0)
		kok.basis = Basis.looking_at(yat, Vector3.UP)   # -Z dışa: kabarcıklar dışarıda
	else:
		var g := Game.jutsu_floor_at(p)
		if p.y - g.y >= 2.5:
			kok.free()
			return
		O.sahne().add_child(kok)
		kok.global_position = g + Vector3.UP * 0.03
		kok.global_basis = Basis.looking_at(Vector3.UP, Vector3.FORWARD)
		sure = 3.2
		olc = 2.6
	var lk := O.mi(v, "leke", A, {"dalga": 0.004, "akis": 0.3, "kopuk": 1.0})
	kok.add_child(lk)
	var zaman := {"b": 0.0}
	var uzak := O.kamera_uzak(p)
	O.surec(kok, sure + 0.5, func(x: float):
		var u := _yum(x / 0.15)
		var nb := 1.0 + 0.06 * sin(x * 11.0) * (1.0 - clampf((x - sure) / 0.5, 0.0, 1.0))
		lk.scale = Vector3(olc * (0.4 + 0.6 * u) * nb, olc * (0.4 + 0.6 * u) * nb, maxf(0.2, olc * 0.5) * nb)
		lk.set_instance_shader_parameter("sonum", clampf((x - sure) / 0.5, 0.0, 1.0))
		if uzak < 35.0 and x < sure and x - float(zaman["b"]) > (0.45 if olc < 2.0 else 0.3):
			zaman["b"] = x
			_buhar(v, kok.global_position + kok.global_basis.z * -0.1 + Vector3(randf_range(-0.15, 0.15), 0.05, randf_range(-0.15, 0.15)) * olc, 0.35 * olc))
