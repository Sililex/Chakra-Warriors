extends RefCounted
## Doton: Uitenpen v2 (Doton rehberi kart 050): burularak ilerleyen arazi dalgası.
## Oynanış eskisiyle birebir (PathJutsu.p_doton_uitenpen): meşguliyet 1.0, merkez çağıranın ayağı, 4 halka 0.18 sn arayla,
## yarıçap 3 + 2.5·halka, halka başına 8 + 4·halka parça; halkanın dış şeridindekilere (uzaklık > r - 1.5, r + 1 içinde) hasar 0.45
## (savurma 6, fırlatma 5, ağır); sarsıntı 1.0, ses. Görsel çarpışmasız (eskisi gibi).
## Görsel: plan/blender/doton/v2/doton_uitenpen.py → data/fx_doton_uitenpen.bin. Her halkada çim örtülü toprak levhaları EĞİK bir
## eksende sırayla döner (tepe silueti döner; UV kayması değil), ot tutamları ve çakıllar aynı dönüşü izler; tepe sönünce levhalar
## eğik yeni düzleme oturur, kısa süre sonra çözülür. Halkadan halkaya eksen eğimi ters döner: dalga burularak ilerler.

const ID := "doton_uitenpen"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const OT := ["9DBB5E", "5F7F38", "33472A"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var at: Vector3 = pj.gp(c.global_position)
	var v := O.yukle(ID)
	var h := {"c": c}   # gecikmeli işlev serbest kalmış düğüm yakalamasın
	for ring in 4:
		pj.after(ring * 0.18, func():
			var r = 3.0 + ring * 2.5
			if not v.is_empty():
				_halka(v, at, ring, r)
			var c2 = h["c"]
			if not is_instance_valid(c2):
				return
			for e in pj.enemies_near(c2, at, r + 1.0):
				if pj.live(e) and e.global_position.distance_to(at) > r - 1.5:
					pj.hit(c2, e.global_position + Vector3.UP, e.radius + 0.4, pj.inf(c2, ID, 0.45, {"knock": 6.0, "launch": 5.0, "kind": "heavy", "element": "doton"})))
	pj.shake(1.0)
	Sfx.play("earth", at, 0.6)


static func _sm(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)


static func _halka(v: Dictionary, at: Vector3, ring: int, r: float) -> void:
	var uzak := O.kamera_uzak(at)
	var n := 8 + ring * 4
	var w := TAU * r / n * 1.08
	var olc := Vector3(w / 2.4, 1.0 + ring * 0.1, 1.0 + ring * 0.12)
	var sgn := 1.0 if ring % 2 == 0 else -1.0
	var mat := O.tas("T")
	var otm := O.tas(OT)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var lv: Array = []
	var a0 := randf() * TAU
	for k in n:
		var a := a0 + TAU * k / n
		var d := Vector3(cos(a), 0, sin(a))
		var tan := d.cross(Vector3.UP).normalized()
		var p: Vector3 = DotonLib.floor_at(at + d * r)
		var nd := Node3D.new()
		kok.add_child(nd)
		var b0 := Basis(tan, Vector3.UP, -d)
		nd.global_basis = b0
		nd.global_position = p - Vector3.UP * 0.4
		var cesit := randi() % 3
		var m := O.mi(v, "levha%d" % cesit, mat, {})
		m.scale = olc
		nd.add_child(m)
		var ot: MeshInstance3D = null
		if uzak < 45.0:
			ot = O.mi(v, "sert_ot%d" % cesit, otm, {}, false)
			ot.scale = olc
			nd.add_child(ot)
		# eğik dönüş ekseni (teğet, yukarı doğru ±25° yatık; halkadan halkaya ters) ve oturma eğimi
		var eks := (tan * cos(deg_to_rad(25.0)) + Vector3.UP * sin(deg_to_rad(25.0)) * sgn).normalized()
		lv.append({"n": nd, "m": m, "ot": ot, "b0": b0, "p": p, "eks": eks, "g": float(k) / n * 0.1 + randf_range(0.0, 0.02),
			"son": deg_to_rad(randf_range(12.0, 24.0)) * sgn * (1.0 if randf() < 0.75 else -1.0), "h": 0.9 + 0.12 * ring})
	var kw: WeakRef = weakref(kok)
	O.surec(kok, 1.95, func(x: float):
		if kw.get_ref() == null:
			return
		for e in lv:
			var nd = e["n"]
			var u: float = (x - float(e["g"])) / 0.6
			if u <= 0.0:
				continue
			# 0-0.45 iç kenar kalkar, levha tepe yapar (-78°), 0.45-1 dalga geçer, eğik oturur; yükseklik tepe ile uyumlu
			var aci: float
			if u < 0.45:
				aci = lerpf(0.0, deg_to_rad(-78.0), _sm(u / 0.45))
			else:
				aci = lerpf(deg_to_rad(-78.0), float(e["son"]), _sm((u - 0.45) / 0.55))
			var y: float = float(e["h"]) * pow(sin(PI * clampf(u, 0.0, 1.0)), 0.8)
			var yer: float = lerpf(-0.4, -0.12, _sm(u * 2.0))
			nd.global_basis = Basis(e["eks"] as Vector3, aci) * (e["b0"] as Basis)
			nd.global_position = (e["p"] as Vector3) + Vector3.UP * (y + yer)
			# oturduktan 0.55 sn sonra çözül (artık parça hızla pasifleşir)
			var so := clampf((x - float(e["g"]) - 1.15) / 0.4, 0.0, 1.0)
			if so > 0.0:
				(e["m"] as MeshInstance3D).set_instance_shader_parameter("sonum", so)
				if e["ot"]:
					(e["ot"] as MeshInstance3D).set_instance_shader_parameter("sonum", so))
	O.YI.ekle(at, r + 1.4, O.YI.RUZGAR, 0.9, Vector3.ZERO, 1.0)
	if uzak > 70.0:
		return
	# halka dibinde opak kırıntı (ayak altında) + aynı dönüşü izleyen çakıllar
	var tz := O.toz(24 if uzak < 25.0 else 10, r, Vector3.UP, 30.0, 1.2, 3.5, ["C9A57E", "7A5A45"])
	var pm := tz.process_material as ParticleProcessMaterial
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	pm.emission_ring_axis = Vector3.UP
	pm.emission_ring_radius = r + 0.5
	pm.emission_ring_inner_radius = r - 0.5
	pm.emission_ring_height = 0.2
	O.sahne().add_child(tz)
	tz.global_position = at + Vector3.UP * 0.15
	tz.get_tree().create_timer(1.3).timeout.connect(tz.queue_free)
	if uzak > 40.0:
		return
	for k in 5:
		var a := randf() * TAU
		var d := Vector3(cos(a), 0, sin(a))
		var tan := d.cross(Vector3.UP).normalized()
		var p0: Vector3 = DotonLib.floor_at(at + d * r) + Vector3.UP * 0.3
		_cakil(v, mat, p0, d * randf_range(1.5, 3.0) + Vector3.UP * randf_range(3.0, 5.0), tan * -randf_range(8.0, 14.0) * sgn)


## Çakıl: levhayla aynı eksende dönerek savrulur, yere düşünce oturup çözülür
static func _cakil(v: Dictionary, mat: Material, p0: Vector3, vel0: Vector3, spin: Vector3) -> void:
	var m := O.mi(v, "cakil%d" % (randi() % 2), mat, {}, false)
	O.sahne().add_child(m)
	m.global_position = p0
	var st := {"p": p0, "v": vel0, "t": 0.0, "otur": -1.0}
	var mw: WeakRef = weakref(m)
	O.surec(m, 1.4, func(x: float):
		var dt := clampf(x - float(st["t"]), 0.0, 0.05)
		st["t"] = x
		var mm = mw.get_ref()
		if mm == null:
			return
		if float(st["otur"]) < 0.0:
			var vel: Vector3 = st["v"] + Vector3.DOWN * 20.0 * dt
			var p: Vector3 = st["p"] + vel * dt
			mm.rotate(spin.normalized(), spin.length() * dt)
			var yer: float = DotonLib.floor_at(p).y + 0.08
			if p.y < yer and vel.y < 0.0:
				p.y = yer
				st["otur"] = x
			st["v"] = vel
			st["p"] = p
			mm.global_position = p
		else:
			mm.set_instance_shader_parameter("sonum", clampf((x - float(st["otur"]) - 0.2) / 0.4, 0.0, 1.0)))
