extends RefCounted
## Shakujō Senpū v2 (Fūton rehberi 061, palet V): asa dönüşünden doğan yatay hava burgusu.
## Oynanış eskisiyle birebir (FutonFXC.shakujo_senpu): meşguliyet 1.0, asa 1.4 sn elde, burgu merkezi 4 m önde yerde;
## 1.2 sn boyunca 0.3 sn'de bir: 7 m içindeki düşman burguya %25 çekilir + vuruş 0.28 (savurma 2, kaldırma 3, hafif).
## Görsel: plan/blender/futon/v2/shakujo_senpu.py → data/fx_shakujo_senpu.bin. Asa başında dönen kırık halkalar (asanın göbeğinde döner),
## önünde ağzı geniş, ileri incelen yatay burgu: dış taşıyıcı ve iç akım ayrı hızlarda döner, ortası açık (arka plan seçilir);
## her darbede yakın toz içe yaklaşır, uzaktaki eksene sarılır; çekilen düşmandan ağza emme çizgisi; çıkışta ön ağız açılır, toz ileri savrulur.

const ID := "shakujo_senpu"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const BOY := 5.6   # burgu boyu (model)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.0)
	var d: Vector3 = pj.fwd(c, t)
	var staff = pj.jutsu_weapon(c, "shakujo", 1.4)
	var at: Vector3 = pj.gp(c.global_position + d * 4.0)
	var f := Vector3(d.x, 0.0, d.z)
	f = f.normalized() if f.length() > 0.05 else Vector3.FORWARD
	var agiz: Vector3 = c.global_position + f * 1.1 + Vector3.UP * 1.2
	var g := {}
	if not v.is_empty():
		g = _burgu(v, agiz, f, at)
		_halkalar(v, staff, 1.3)
	O.YI.ekle(at, 4.5, O.YI.RUZGAR, 1.6, -f, 1.0)   # yerde burguya doğru yatan ot (çevre tepkisi)
	var h := {"c": c}   # geç çalışan işlev silinmiş düğümü doğrudan yakalamasın (tutucu + geçerlilik)
	pj.every(1.2, 0.3, func(i, _k):
		var cc = h["c"]
		if not is_instance_valid(cc):
			return
		if not g.is_empty():
			_darbe(g, i, at)
		for e in pj.enemies_near(cc, at, 7.0):
			if pj.live(e):
				if not v.is_empty():
					_emis(v, e.global_position + Vector3.UP, agiz, f)
				e.global_position = e.global_position.lerp(at + Vector3.UP * 0.5, 0.25)
				pj.hit(cc, e.global_position + Vector3.UP, e.radius + 0.3, pj.inf(cc, ID, 0.28, {"knock": 2.0, "launch": 3.0, "kind": "light", "element": "fuuton"})), Callable())
	Sfx.play("wind", at, 0.9)
	Sfx.play("clink", agiz, 0.8, 0.5)   # asa halkaları
	Sfx.play("swing_staff", agiz, 0.9, 0.6)


## Burgu: kök ağızda, -Z ileri. Dış taşıyıcı 7 rad/sn, iç akım 13 rad/sn (aynı yön, farklı hız). 1.55 sn yaşar.
static func _burgu(v: Dictionary, agiz: Vector3, f: Vector3, at: Vector3) -> Dictionary:
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = agiz
	kok.look_at(agiz + f, Vector3.UP)
	var uzak := O.kamera_uzak(agiz)
	var V := O.akim("V")
	var dis := O.mi(v, "burgu_dis", V, {"yuru": 0.0, "akis": 3.0, "bosluk": 0.3, "salinim": 0.05})
	var ic := O.mi(v, "burgu_ic", V, {"yuru": 0.0, "akis": 5.0, "bosluk": 0.5, "salinim": 0.03})
	var ag := O.mi(v, "agiz", V, {"akis": 2.0, "bosluk": 0.15})
	var on := O.mi(v, "on_agiz", V, {"yuru": 0.0, "akis": 4.0, "bosluk": 0.2})
	for m in [dis, ic, ag, on]:
		kok.add_child(m)
	on.visible = false
	ag.scale = Vector3.ONE * 0.3
	var g := {"kok": kok, "dis": dis, "ic": ic, "ag": ag, "on": on, "nabiz": 0.0, "son_x": 0.0}
	# çevre: toz / yaprak burgunun çevresinden içe yaklaşır, eksene sarılır (uzakta azalır)
	if uzak < 45.0:
		var yaprak := FutonLib.has_leaves(at)
		var yc := FutonLib.ground_col(at)
		var renk := ["5E8A3A", "3E5F2A"] if yaprak else [yc.to_html(false), yc.darkened(0.3).to_html(false)]
		var z := O.zerre(18 if uzak < 15.0 else 8, 4.0, Vector3.UP, 40.0, 0.4, 1.2, renk, false)
		var pm := z.process_material as ParticleProcessMaterial
		pm.radial_accel_min = -16.0
		pm.radial_accel_max = -10.0
		pm.tangential_accel_min = 8.0
		pm.tangential_accel_max = 14.0
		pm.gravity = Vector3(0, 1.0, 0)
		z.lifetime = 0.7
		O.sahne().add_child(z)
		z.global_position = at + Vector3.UP * 0.5
		g["toz"] = z
	O.surec(kok, 1.55, func(x: float):
		var dt := maxf(0.0, x - float(g["son_x"]))
		g["son_x"] = x
		var ac := clampf(x / 0.15, 0.0, 1.0)
		var son := clampf((x - 1.2) / 0.35, 0.0, 1.0)
		dis.rotation.z += 7.0 * dt
		ic.rotation.z += 13.0 * dt
		ag.rotation.z += 7.0 * dt
		var nb := float(g["nabiz"])
		g["nabiz"] = maxf(0.0, nb - dt * 6.0)
		var s := 1.0 + 0.08 * sin(nb * PI)
		dis.scale = Vector3(s, s, 1.0 + 0.04 * nb)
		ic.scale = Vector3(s, s, 1.0)
		dis.set_instance_shader_parameter("yuru", ac * 2.0)
		ic.set_instance_shader_parameter("yuru", clampf((x - 0.05) / 0.15, 0.0, 1.0) * 2.0)
		dis.set_instance_shader_parameter("akis", 3.0 + 4.0 * nb)
		ag.scale = Vector3.ONE * (0.3 + 0.7 * (1.0 - pow(1.0 - ac, 3.0)))
		for m in [dis, ic, ag]:
			(m as MeshInstance3D).set_instance_shader_parameter("sonum", son)
		# çıkış: ön ağız açılır (uçta dışa kıvrılan yapraklar), toz ileri savrulur
		if x >= 1.2:
			if not on.visible:
				on.visible = true
				_cikis(g, kok.global_position + f * BOY, f, at)
			var u := clampf((x - 1.2) / 0.2, 0.0, 1.0)
			on.scale = Vector3(0.4 + 0.8 * u, 0.4 + 0.8 * u, 1.0)
			on.set_instance_shader_parameter("yuru", u * 2.0)
			on.set_instance_shader_parameter("sonum", clampf((x - 1.32) / 0.23, 0.0, 1.0))
			on.rotation.z += 9.0 * dt)
	return g


## Her darbe: burgu kısa kabarır, akış hızlanır; yerde kısa süpürme izi
static func _darbe(g: Dictionary, i: int, at: Vector3) -> void:
	g["nabiz"] = 1.0
	if i % 2 == 0:
		O.YI.ekle(at, 3.0, O.YI.RUZGAR, 0.6, Vector3.ZERO, 0.8)


## Asa başında dönen iki kırık halka (asanın göbeği çevresinde; eski oynanıştaki asa düğümü)
static func _halkalar(v: Dictionary, staff, sure: float) -> void:
	if staff == null or not is_instance_valid(staff):
		return
	var pv := Node3D.new()
	staff.add_child(pv)
	pv.position = Vector3(0.0, 1.62, 0.0)
	var cm := O.mi(v, "cember", O.akim("V"), {"akis": 6.0, "bosluk": 0.25})
	pv.add_child(cm)
	var son := [0.0]
	O.surec(pv, sure, func(x: float):
		var dt := maxf(0.0, x - float(son[0]))
		son[0] = x
		pv.rotation.y += 19.0 * dt   # 60 kare/sn: kare başı ~18°, kırık yay ters dönüyor gibi görünmez
		cm.set_instance_shader_parameter("sonum", clampf((x - sure + 0.3) / 0.3, 0.0, 1.0)))


## Çekilen hedeften burgunun eksenine kavisli emme çizgisi (0.3 sn)
static func _emis(v: Dictionary, from: Vector3, agiz: Vector3, f: Vector3) -> void:
	var ek := agiz + f * clampf((from - agiz).dot(f), 0.5, BOY - 0.5)
	var dv := ek - from
	var L := dv.length()
	if L < 0.4:
		return
	var m := O.mi(v, "emis", O.akim("V"), {"yuru": 0.0, "akis": 9.0, "bosluk": 0.4})
	O.sahne().add_child(m)
	m.global_position = from
	m.look_at(ek, Vector3.UP if absf(dv.normalized().y) < 0.95 else Vector3.RIGHT)
	m.rotate_object_local(Vector3.FORWARD, randf() * TAU)
	m.scale = Vector3(1.0, 1.0, L)
	O.surec(m, 0.3, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.12, 0.0, 1.0) * 2.0)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.15, 0.0, 1.0)))


static func _cikis(g: Dictionary, uc: Vector3, f: Vector3, at: Vector3) -> void:
	if g.has("toz") and is_instance_valid(g["toz"]):
		var z0 = g["toz"]
		z0.emitting = false
		z0.get_tree().create_timer(0.8).timeout.connect(z0.queue_free)
	if O.kamera_uzak(uc) > 45.0:
		return
	var yc := FutonLib.ground_col(at)
	var z := O.zerre(16, 0.8, f + Vector3.UP * 0.2, 25.0, 5.0, 11.0, [yc.to_html(false), yc.darkened(0.3).to_html(false)])
	O.sahne().add_child(z)
	z.global_position = Vector3(uc.x, FutonLib.floor_at(uc).y + 0.4, uc.z)
	z.get_tree().create_timer(1.2).timeout.connect(z.queue_free)
	O.YI.ekle(FutonLib.floor_at(uc), 3.5, O.YI.RUZGAR, 0.8, f, 1.0)
