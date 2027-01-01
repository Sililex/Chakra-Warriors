extends RefCounted
## Doton: Kengan no Jutsu v2 (Doton rehberi kart 012, palet A): parmak eklemlerini saran taş eldiven. Yumruk sıkılırken plakalar
## bilekten boğumlara sırayla kilitlenir (bilek manşeti → el sırtı → dört boğum çıkıntısı; başparmak plakası ayrı), avuç tarafı açık
## kalır (el açılınca sıkışmaz). Oluşurken yerden ele çakıl uçar; isabet anında yumruğun önünden çakıl sıçrar; süre bitince kabuk
## plaka plaka soyulup düşer. Yeniden yapılınca eski eldiven silinir (katman çoğalmaz); elin malzemesine / ölçeğine dokunulmaz.
## Oynanış eskisiyle birebir (doton_fx_b.kengan_no_jutsu): meşguliyet 0.5, oyuncuya 12 sn "kengan" güçlendirmesi (yakın dövüş ×1.35).
## Görsel: plan/blender/doton/v2/doton_kengan_no_jutsu.py → data/fx_doton_kengan_no_jutsu.bin (bilek, sirt, bogum, bas + _L, cakil0..1).
## El çerçevesi gerçek iskeletten: parmak yönü (el → orta parmak kökü), avuç / sırt (işaret ↔ serçe kökü), boy (el uzunluğu) —
## çocuk / yetişkin / dev bedende aynı oturur.

const ID := "doton_kengan_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const PLAKA := ["bilek", "sirt", "bogum", "bas"]
const KILIT := [0.0, 0.06, 0.12, 0.17]   # bilekten boğuma kilitlenme sırası (sn)


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.5)
	# yenilemede katman çoğaltma: önceki eldiven hemen kalkar
	if c.has_meta("kengan_v2"):
		for e in c.get_meta("kengan_v2"):
			if is_instance_valid(e):
				e.queue_free()
		c.remove_meta("kengan_v2")
	var parts: Array = []
	if not v.is_empty():
		for right in [true, false]:
			var ba = pj.bone_attach(c, "RightHand" if right else "LeftHand")
			if ba == null:
				continue
			_eldiven(v, c, ba, right)
			parts.append(ba)
			_cakil_topla(pj, v, c, right)
	c.set_meta("kengan_v2", parts)
	if c is Player:
		Buffs.add("kengan", 12.0, {"melee": 1.35, "_name": "Kaya Yumruk", "_desc": "yumruklar kaya kaplı: yakın dövüş +%35"})
	# isabet anı (oyuncu): yumruk değince önünden çakıl sıçrar
	if c is Player and not parts.is_empty():
		var bek := Node.new()
		(parts[0] as Node).add_child(bek)
		var s := {"f": float(c.get("fight_until")), "t": 0.0}
		var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
		O.surec(bek, 12.0, func(x: float):
			var c_g: Node3D = VFX.canli(c_k)
			if not is_instance_valid(c_g):
				return
			var f := float(c_g.get("fight_until"))
			if f > float(s["f"]) + 0.01 and x - float(s["t"]) > 0.15:
				s["t"] = x
				_temas(v, c_g, parts)
			s["f"] = f)
	pj.after(12.0, func():
		for pp in parts:
			if is_instance_valid(pp):
				_soyul(v, pp)
		if is_instance_valid(c) and c.has_meta("kengan_v2") and c.get_meta("kengan_v2") == parts:
			c.remove_meta("kengan_v2"))
	Sfx.play("earth", c.global_position, 1.3)


## El çerçevesi: Y parmak yönü, Z el sırtı, X = Y × Z; ölçek el boyundan (model 0.09 m'lik yetişkin ele kuruldu)
static func _cerceve(c: Node3D, right: bool) -> Transform3D:
	var m = c.get("model")
	if m == null or m.skel == null:
		return Transform3D.IDENTITY
	var sk: Skeleton3D = m.skel
	var sd := "Right" if right else "Left"
	var hi := sk.find_bone(sd + "Hand")
	var mi_ := sk.find_bone(sd + "MiddleProximal")
	var ii := sk.find_bone(sd + "IndexProximal")
	var li := sk.find_bone(sd + "LittleProximal")
	if hi < 0 or mi_ < 0 or ii < 0 or li < 0:
		return Transform3D.IDENTITY
	var inv := sk.get_bone_global_pose(hi).affine_inverse()
	var ym: Vector3 = inv * sk.get_bone_global_pose(mi_).origin
	var boy := ym.length()
	if boy < 1e-4:
		return Transform3D.IDENTITY
	var y := ym / boy
	var xa: Vector3 = (inv * sk.get_bone_global_pose(ii).origin) - (inv * sk.get_bone_global_pose(li).origin)
	xa = (xa - y * xa.dot(y))
	if xa.length() < 1e-5:
		return Transform3D.IDENTITY
	xa = xa.normalized()
	var avuc := xa.cross(y)
	var z := -avuc if right else avuc
	var x := y.cross(z).normalized()
	return Transform3D(Basis(x, y, z) * Basis.from_scale(Vector3.ONE * boy / 0.09), Vector3.ZERO)


## Dört plaka grubu sırayla kilitlenir: dışarıdan kayarak gelir, yerine oturunca kısa titrer
static func _eldiven(v: Dictionary, c: Node3D, ba: Node3D, right: bool) -> Node3D:
	var g := Node3D.new()
	g.name = "KenganV2"
	ba.add_child(g)
	g.transform = _cerceve(c, right)
	var mt := O.tas("A")
	var pl: Array = []
	for i in PLAKA.size():
		var p := O.mi(v, PLAKA[i] + ("" if right else "_L"), mt, {"titre": 0.0}, true)
		p.scale = Vector3.ONE * 0.01
		g.add_child(p)
		pl.append(p)
	O.surec(_bekci(g), 0.4, func(x: float):
		for i in pl.size():
			var p: MeshInstance3D = pl[i] if is_instance_valid(pl[i]) else null
			if not is_instance_valid(p):
				continue
			var u := clampf((x - KILIT[i]) / 0.08, 0.0, 1.0)
			var e := 1.0 - (1.0 - u) * (1.0 - u)
			p.scale = Vector3.ONE * maxf(0.01, e)
			p.position = Vector3(0, -0.02, 0.035) * (1.0 - e)
			var kt := clampf((x - KILIT[i] - 0.08) / 0.1, 0.0, 1.0)
			p.set_instance_shader_parameter("titre", 0.002 * sin(kt * PI) if u >= 1.0 else 0.0))
	return g


static func _bekci(n: Node3D) -> Node3D:
	var b := Node3D.new()
	n.add_child(b)
	return b


## Oluşum: elin çevresindeki zeminden çakıllar ele uçar (eski: 5 çakıl, 0.22 + i * 0.02 sn)
static func _cakil_topla(pj, v: Dictionary, c: Node3D, right: bool) -> void:
	if O.kamera_uzak(c.global_position) > 40.0:
		return
	var mt := O.tas("T")
	for i in 5:
		var a := randf() * TAU
		var p0: Vector3 = pj.gp(c.global_position + Vector3(cos(a), 0, sin(a)) * randf_range(0.8, 1.4)) + Vector3.UP * 0.05
		var ck := O.mi(v, "cakil%d" % (i % 2), mt)
		O.sahne().add_child(ck)
		ck.global_position = p0
		ck.rotation = Vector3(randf() * TAU, randf() * TAU, 0)
		var sure := 0.22 + i * 0.02
		var c_k := [c]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
		O.surec(ck, sure, func(x: float):
			var c_g: Node3D = VFX.canli(c_k)
			var u := x / sure
			var hp: Vector3 = pj.hand_pos(c_g, right) if pj.live(c_g) else p0
			ck.global_position = p0.lerp(hp, u * u) + Vector3.UP * sin(u * PI) * 0.5
			ck.rotation += Vector3(0.2, 0.15, 0)
			ck.scale = Vector3.ONE * (1.0 - 0.6 * u))


## İsabet: öndeki yumruğun önünden çakıllar ileri sıçrar, kısa ömür
static func _temas(v: Dictionary, c: Node3D, parts: Array) -> void:
	var ileri: Vector3 = c.face_dir() if c.has_method("face_dir") else -c.global_basis.z
	var en: Node3D = null
	var eny := -1e9
	for pp in parts:
		if is_instance_valid(pp):
			var k: float = ((pp as Node3D).global_position - c.global_position).dot(ileri)
			if k > eny:
				eny = k
				en = pp
	if en == null or O.kamera_uzak(en.global_position) > 35.0:
		return
	var mt := O.tas("A")
	for i in 4:
		var ck := O.mi(v, "cakil%d" % (i % 2), mt)
		O.sahne().add_child(ck)
		var p0: Vector3 = en.global_position + ileri * 0.12
		ck.global_position = p0
		ck.scale = Vector3.ONE * randf_range(0.6, 1.0)
		var vel := (ileri + Vector3(randf_range(-0.5, 0.5), randf_range(0.0, 0.6), randf_range(-0.5, 0.5))).normalized() * randf_range(4.0, 7.0)
		var s := {"p": p0, "v": vel, "t": 0.0}
		O.surec(ck, 0.5, func(x: float):
			var dt: float = x - float(s["t"])
			s["t"] = x
			var vv: Vector3 = s["v"]
			vv.y -= 14.0 * dt
			s["v"] = vv
			s["p"] = (s["p"] as Vector3) + vv * dt
			ck.global_position = s["p"]
			ck.rotation += Vector3(9, 7, 0) * dt
			ck.set_instance_shader_parameter("sonum", clampf((x - 0.3) / 0.2, 0.0, 1.0)))
	Sfx.play("earth", en.global_position, 1.9, 0.3)


## Süre bitti: plakalar elden kopar (boğumdan bileğe), döne döne düşer, yerde kaybolur; ek düğümü silinir
static func _soyul(v: Dictionary, ba: Node3D) -> void:
	var g: Node3D = ba.get_node_or_null("KenganV2")
	if g == null:
		ba.queue_free()
		return
	var yer: float = Game.jutsu_floor_at(ba.global_position).y
	var plk: Array = []
	for ch in g.get_children():
		if ch is MeshInstance3D:
			plk.append(ch)
	plk.reverse()
	for i in plk.size():
		var p: MeshInstance3D = plk[i]
		var tr: Transform3D = p.global_transform
		g.remove_child(p)
		O.sahne().add_child(p)
		p.global_transform = tr
		var s := {"v": Vector3(randf_range(-1.2, 1.2), randf_range(0.6, 1.8), randf_range(-1.2, 1.2)), "t": 0.0, "dur": false}
		var don := Vector3(randf_range(-7, 7), randf_range(-5, 5), randf_range(-7, 7))
		var gec := i * 0.06
		O.surec(p, 1.6 + gec, func(x: float):
			var dt: float = x - float(s["t"])
			s["t"] = x
			if x < gec or s["dur"]:
				if x > 1.1 + gec:
					p.set_instance_shader_parameter("sonum", (x - 1.1 - gec) / 0.5)
				return
			var vv: Vector3 = s["v"]
			vv.y -= 14.0 * dt
			s["v"] = vv
			p.global_position += vv * dt
			p.rotation += don * dt
			if p.global_position.y < yer + 0.03:
				p.global_position.y = yer + 0.03
				s["dur"] = true
			if x > 1.1 + gec:
				p.set_instance_shader_parameter("sonum", (x - 1.1 - gec) / 0.5))
	if O.kamera_uzak(ba.global_position) < 30.0:
		var tz := O.toz(8, 0.1, Vector3.UP, 120.0, 0.5, 2.0, ["ABB2B9", "656779"], true, 0.6)
		O.sahne().add_child(tz)
		tz.global_position = ba.global_position
		tz.get_tree().create_timer(0.9).timeout.connect(tz.queue_free)
	ba.queue_free()
