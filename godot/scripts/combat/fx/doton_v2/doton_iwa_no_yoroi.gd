extends RefCounted
## Iwa no Yoroi v2 (Doton rehberi kart 054): kalın, üst üste binen kaya zırhı.
## Oynanış eskisiyle birebir (DotonFXC.iwa_no_yoroi): meşguliyet 0.6, ayak altında yarık zemin alanı (2.5, destan ölçeğiyle),
## oyuncuya 12 sn "iwa_no_yoroi" (zırh 0.62 → kalkan, hız 0.75), 12 sn sonra zırh dökülür, ses aynı. Yapay zekâ: aynı görünüş
## (eskisi gibi buff yalnız oyuncuda).
## Görsel: plan/blender/doton/v2/doton_iwa_no_yoroi.py → data/fx_doton_iwa_no_yoroi.bin. Parçalar gerçek kemiklere iliştirilir
## (göğüs, kalça, iki omuz, iki önkol, iki yumruk, iki baldır): önce kalça ve göğüs taşıyıcı plakaları kapanır, sonra kollar ve
## bacaklar; plakalar birer birer belirir. Önkol / omuz kendi kemiğiyle bağımsız oynar. Yürürken ayak dibinde kırıntı (ağır adım),
## darbe yiyince yalnız dış köşeden küçük kırık kopar. Bitişte (12 sn ya da erken kapatma / ölüm) iri parçalar aşağı kayıp çözülür.

const ID := "doton_iwa_no_yoroi"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
## [kemik, parça, gecikme]
const PARCA := [["Hips", "kalca", 0.0], ["UpperChest", "gogus", 0.06], ["RightUpperArm", "omuz", 0.14], ["LeftUpperArm", "omuz", 0.15],
	["RightLowerArm", "onkol", 0.2], ["LeftLowerArm", "onkol", 0.21], ["RightHand", "yumruk", 0.25], ["LeftHand", "yumruk", 0.26],
	["RightLowerLeg", "baldir", 0.29], ["LeftLowerLeg", "baldir", 0.3]]


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	LazyFx.g("ModlarV3").iwa(pj, c)   # görünüş 2026-12-31: Blender modu; güç yapay zekâya da verilir


static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VFX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


## Kemik ekinin altına metre ölçekli kök (içe aktarılan rig 0.01 / 100 olabilir)
static func _kok(ba: Node3D) -> Node3D:
	var root := Node3D.new()
	ba.add_child(root)
	var p = ba.get_parent()
	if p is Node3D:
		var sc: Vector3 = (p as Node3D).global_basis.get_scale()
		var k := (sc.x + sc.y + sc.z) / 3.0
		if k > 0.0001:
			root.scale = Vector3.ONE / k
	return root


static func _giydir(pj, c: Node3D, v: Dictionary) -> Array:
	var out: Array = []
	var mat := O.tas("A")
	for sp in PARCA:
		var ba = pj.bone_attach(c, sp[0])
		if ba == null:
			continue
		var root := _kok(ba)
		var m := O.mi(v, sp[1], mat, {"sonum": 1.0}, true)
		root.add_child(m)
		m.scale = Vector3.ONE * 1.2
		var gec: float = 0.12 + float(sp[2])
		var mw: WeakRef = weakref(m)
		var tw := m.create_tween()
		tw.tween_interval(gec)
		tw.tween_method(func(u: float):
			var mm = mw.get_ref()
			if mm:
				mm.scale = Vector3.ONE * (1.2 - 0.2 * (1.0 - pow(1.0 - u, 3.0)))   # dışarıdan içe kapanır
				mm.set_instance_shader_parameter("sonum", 1.0 - u), 0.0, 1.0, 0.2)
		out.append({"ba": weakref(ba), "m": mw})
	return out


## Yerden bedene akan çakıllar (kemerden yukarı), ayak altında yarık izi
static func _akis(v: Dictionary, c: Node3D, g: Vector3) -> void:
	O.YI.ekle(g, 1.8, O.YI.YARIK, 4.0)
	if O.kamera_uzak(g) > 40.0:
		return
	var mat := O.tas("A")
	var cw: WeakRef = weakref(c)
	for i in 8:
		var a := randf() * TAU
		var p0: Vector3 = DotonLib.floor_at(g + Vector3(cos(a), 0, sin(a)) * randf_range(1.0, 1.8)) + Vector3.UP * 0.05
		var m := O.mi(v, "kirik%d" % (i % 2), mat, {}, false)
		O.sahne().add_child(m)
		m.global_position = p0
		var off := Vector3(cos(a) * 0.22, randf_range(0.5, 1.4), sin(a) * 0.22)
		var gec := i * 0.025
		var mw: WeakRef = weakref(m)
		O.surec(m, 0.26 + gec, func(x: float):
			var mm = mw.get_ref()
			var cc = cw.get_ref()
			if mm == null or cc == null:
				return
			var u := clampf((x - gec) / 0.26, 0.0, 1.0)
			mm.global_position = p0.lerp((cc as Node3D).global_position + off, u * u) + Vector3.UP * sin(u * PI) * 0.5
			mm.rotation = Vector3(u * 7.0, u * 5.0, 0)
			mm.set_instance_shader_parameter("sonum", clampf((u - 0.8) / 0.2, 0.0, 1.0)))


## Her kare: erken kapatma / ölüm → dökül; darbe → dış köşeden kırık; yürürken ağır adım kırıntısı
static func _izle(pj, c: Node3D, v: Dictionary, parts: Array, st: Dictionary) -> void:
	var nd := Node.new()
	O.sahne().add_child(nd)
	var cw: WeakRef = weakref(c)
	var oyuncu := c is Player
	var d := {"t": 0.0, "son": c.global_position, "adim": 0.0, "hp": float(c.get("hp")) if c.get("hp") != null else 0.0, "kalkan": -1.0}
	O.surec(nd, 12.0, func(x: float):
		if st["bitti"]:
			return
		var dt := clampf(x - float(d["t"]), 0.0, 0.05)
		d["t"] = x
		var cc = cw.get_ref()
		if cc == null or not is_instance_valid(cc) or (cc.has_method("is_dead") and cc.is_dead()):
			_dok(v, parts, st)
			return
		if oyuncu and x > 0.5 and not Buffs.has("iwa_no_yoroi"):
			_dok(v, parts, st)   # erken kapatma (Modlar) ya da kalkan kırıldı
			return
		# darbe: kalkan canı ya da can düştü → yalnız dış köşe yontulur
		var vur := false
		var sh: Dictionary = (cc as Node).get_meta("shields", {})
		if sh.has("iwa_no_yoroi"):
			var kh := float((sh["iwa_no_yoroi"] as Dictionary).get("hp", 0.0))
			if float(d["kalkan"]) >= 0.0 and kh < float(d["kalkan"]) - 0.01:
				vur = true
			d["kalkan"] = kh
		var hp: float = float(cc.get("hp")) if cc.get("hp") != null else 0.0
		if hp < float(d["hp"]) - 0.01:
			vur = true
		d["hp"] = hp
		if vur:
			_yont(v, parts)
		# ağır adım: yürürken ayak dibinde kırıntı
		var p: Vector3 = (cc as Node3D).global_position
		var hz := Vector2(p.x - d["son"].x, p.z - d["son"].z).length() / maxf(dt, 0.001)
		d["son"] = p
		d["adim"] += dt
		if hz > 1.2 and float(d["adim"]) > 0.34 and O.kamera_uzak(p) < 35.0:
			d["adim"] = 0.0
			var tz := O.toz(6, 0.25, Vector3.UP, 60.0, 0.6, 1.8, ["9C9AA0", "55545E"], true, 0.6)
			O.sahne().add_child(tz)
			tz.global_position = DotonLib.floor_at(p) + Vector3.UP * 0.05
			tz.get_tree().create_timer(0.8).timeout.connect(tz.queue_free))


## Darbede dış köşe yontulur: rastgele bir plakadan küçük kırık dışa kopar, parça kısa titrer
static func _yont(v: Dictionary, parts: Array) -> void:
	var adaylar: Array = []
	for p in parts:
		var m = p["m"].get_ref()
		if m != null and is_instance_valid(m) and (m as Node3D).is_inside_tree():
			adaylar.append(m)
	if adaylar.is_empty():
		return
	var m: MeshInstance3D = adaylar[randi() % adaylar.size()]
	m.set_instance_shader_parameter("titre", 0.006)
	var mw: WeakRef = weakref(m)
	m.get_tree().create_timer(0.12).timeout.connect(func():
		var x = mw.get_ref()
		if x:
			x.set_instance_shader_parameter("titre", 0.0))
	var dis: Vector3 = m.global_basis.x.normalized() * (1.0 if randf() < 0.5 else -1.0)
	var p0: Vector3 = m.global_position + dis * 0.18 + Vector3.UP * randf_range(-0.05, 0.1)
	var k := O.mi(v, "kirik%d" % (randi() % 2), O.tas("A"), {}, false)
	O.sahne().add_child(k)
	k.global_position = p0
	_dus(k, dis * randf_range(1.5, 3.0) + Vector3.UP * randf_range(1.0, 2.5), Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9)), 1.1)


## Bitiş: her parça kemikten ayrılır, aşağı kayıp düşer, yerde oturur, çözülür
static func _dok(v: Dictionary, parts: Array, st: Dictionary) -> void:
	if st["bitti"]:
		return
	st["bitti"] = true
	for p in parts:
		var m = p["m"].get_ref()
		var ba = p["ba"].get_ref()
		if m != null and is_instance_valid(m) and (m as Node3D).is_inside_tree() and not v.is_empty():
			var tr: Transform3D = (m as Node3D).global_transform
			var y := MeshInstance3D.new()
			y.mesh = (m as MeshInstance3D).mesh
			y.material_override = (m as MeshInstance3D).material_override
			y.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			O.sahne().add_child(y)
			y.global_transform = tr
			var dis := Vector3(tr.basis.z.x, 0, tr.basis.z.z).normalized() * randf_range(0.3, 0.9)
			_dus(y, dis + Vector3.UP * randf_range(-0.2, 0.4), Vector3(randf_range(-2, 2), randf_range(-1, 1), randf_range(-2, 2)), 1.4)
		if ba != null and is_instance_valid(ba):
			ba.queue_free()


## Yerçekimiyle düşen taş: yere değince kısa kayar, oturur, çözülür
static func _dus(m: MeshInstance3D, vel0: Vector3, sp: Vector3, omur: float) -> void:
	var st := {"p": m.global_position, "v": vel0, "t": 0.0, "otur": -1.0}
	var yer: float = DotonLib.floor_at(m.global_position).y + 0.06
	var mw: WeakRef = weakref(m)
	O.surec(m, omur + 0.6, func(x: float):
		var dt := clampf(x - float(st["t"]), 0.0, 0.05)
		st["t"] = x
		var mm = mw.get_ref()
		if mm == null:
			return
		if float(st["otur"]) < 0.0:
			var vel: Vector3 = st["v"] + Vector3.DOWN * 18.0 * dt
			var q: Vector3 = st["p"] + vel * dt
			mm.rotation += sp * dt
			if q.y < yer and vel.y < 0.0:
				q.y = yer
				st["otur"] = x
			st["v"] = vel
			st["p"] = q
			mm.global_position = q
		else:
			var u := clampf((x - float(st["otur"])) / 0.25, 0.0, 1.0)
			var vel: Vector3 = st["v"]
			mm.global_position = (st["p"] as Vector3) + Vector3(vel.x, 0, vel.z) * 0.05 * (1.0 - pow(1.0 - u, 2.0))
			mm.set_instance_shader_parameter("sonum", clampf((x - float(st["otur"]) - 0.35) / 0.45, 0.0, 1.0)))
