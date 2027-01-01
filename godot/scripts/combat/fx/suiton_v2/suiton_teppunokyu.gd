extends RefCounted
## Suiton: Teppunokyū v2 (Suiton rehberi kart 012): hedefler arasında keskin dönen tek akıntı.
## Oynanış eskisiyle birebir (suiton_g16.teppunokyu): meşguliyet 0.9, menzil 24, "push" 1.4, en yakın dört rakip (hedef önce),
## 1.4 sn × 0.03 sn adım, hız 26, dönüş lerp 0.55, 1.8 m temas: 1.6 hasar, savurma 10 / 3, sersemletme 0.6, ıslak 6; sonda savaş suyu 2.
## Görsel: plan/blender/suiton/v2/suiton_teppunokyu.py → data/fx_suiton_teppunokyu.bin. Gövde (burgulu baş), iz (gerçek yol boyunca dizilen
## kollar: arka kıvrım eski yönü korur, virajda dış duvar kabarır) ve temas tacı ayrı köklerde. Baş görüntüsü 0.03 sn adımlar arasında her kare izler.

const ID := "suiton_teppunokyu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const IZ_N := 9
const IZ_ARA := 0.75


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 24.0)
	var d = pj._face(c, tt)
	pj.anim(c, "push", 1.4)
	var cw = weakref(c)
	var list = pj.enemies_near(c, c.global_position, 24.0)
	list.sort_custom(func(a, b): return a.global_position.distance_to(c.global_position) < b.global_position.distance_to(c.global_position))
	if tt and tt in list:
		list.erase(tt)
		list.push_front(tt)
	var stops = []
	for e in list.slice(0, 4):
		stops.append(weakref(e))
	var s = {"p": pj.hand_pos(c) + d * 0.6, "v": d, "idx": 0, "hit": {}}
	Sfx.play("water", c.global_position, 0.8)
	var gv := _gorsel(v, s)
	var run = func(i, _k):
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var goal: Vector3 = s["p"] + s["v"] * 3.0
		while s["idx"] < stops.size():
			var e = stops[s["idx"]].get_ref()
			if e != null and pj.live(e) and not s["hit"].has(e.get_instance_id()):
				goal = e.global_position + Vector3.UP * 1.0
				break
			s["idx"] += 1
		var to: Vector3 = goal - s["p"]
		var nv: Vector3 = to.normalized() if to.length() > 0.1 else s["v"]
		var eski: Vector3 = s["v"]
		s["v"] = s["v"].lerp(nv, 0.55).normalized()   # keskin, kestirilemez dönüşler
		s["p"] = s["p"] + s["v"] * 26.0 * 0.03 + Vector3(0, sin(i * 0.7) * 0.12, 0)
		gv["don"] = maxf(float(gv["don"]), clampf(eski.angle_to(s["v"]) / 0.9, 0.0, 1.0))
		if i % 4 == 0:
			Sfx.play("wind", s["p"], 1.3 + 0.4 * float(gv["don"]), 0.2)   # yön değiştiren süzülme
		var b: Vector3 = s["p"]
		for e in pj.enemies_near(cc, b, 1.8):
			var key = e.get_instance_id()
			if s["hit"].has(key):
				continue
			s["hit"][key] = true
			_tac(v, pj, e, b, s["v"])
			Sfx.play("water", b, 1.0)
			e.take_hit(pj.inf(cc, ID, 1.6, {"knock": 10.0, "launch": 3.0, "kind": "heavy", "element": "suiton", "hitstop": 0.05, "stun": 0.6, "dir": s["v"]}))
			pj.st(e, "wet", 6.0)
	pj.every(1.4, 0.03, run, func():
		var son = gv["bas"]
		if is_instance_valid(son):
			_patla(v, son.global_position, s["v"])
			SavasSuyu.bas(pj.gp(son.global_position), 2.0)
		gv["bitti"] = true)


## Gövde + iz: baş her kare gerçek mermi noktasına yumuşak yaklaşır; iz gerçek geçilen noktalardan (IZ_ARA aralıkla) dizilir
static func _gorsel(v: Dictionary, s: Dictionary) -> Dictionary:
	var W := O.su("W")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = Vector3.ZERO
	var bas := Node3D.new()
	kok.add_child(bas)
	var bm := O.mi(v, "bas", W, {"akis": 5.0, "dalga": 0.04, "salinim": 0.0})
	bas.add_child(bm)
	bas.global_position = s["p"]
	var iz_k := Node3D.new()   # iz ayrı kök
	kok.add_child(iz_k)
	var segler := []
	for k in IZ_N:
		var m := O.mi(v, "seg", W, {"akis": 4.0, "dalga": 0.05, "salinim": 0.04})
		m.visible = false
		iz_k.add_child(m)
		segler.append(m)
	var gecmis: Array = [s["p"]]
	var gv := {"bas": bas, "don": 0.0, "bitti": false}
	var ses := AudioStreamPlayer3D.new()
	ses.stream = Sfx._pick("water")
	ses.unit_size = 4.0
	ses.pitch_scale = 1.3
	ses.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.5))
	ses.autoplay = true
	bas.add_child(ses)
	var son := [0.0]
	O.surec(kok, 2.4, func(x: float):
		var dt := 1.0 / 60.0
		gv["don"] = maxf(0.0, float(gv["don"]) - dt * 2.5)
		if bool(gv["bitti"]):
			son[0] += dt
			bm.set_instance_shader_parameter("sonum", 1.0)
			bas.visible = false
		else:
			var hd: Vector3 = s["p"]
			bas.global_position = bas.global_position.lerp(hd, 0.45)
			var y: Vector3 = s["v"]
			bas.global_basis = bas.global_basis.orthonormalized().slerp(Basis.looking_at(y, Vector3.UP if absf(y.y) < 0.98 else Vector3.RIGHT), 0.4).orthonormalized()
			bas.scale = Vector3.ONE * minf(1.0, 0.5 + x * 1.5) * (1.0 + 0.25 * float(gv["don"]))
			bm.rotation.z += 9.0 * dt   # burgu
			if bas.global_position.distance_to(gecmis[0]) > IZ_ARA:
				gecmis.push_front(bas.global_position)
				if gecmis.size() > IZ_N + 1:
					gecmis.pop_back()
		# iz kolları: gerçek yol üzerinde; uca doğru incelir, sonda kuyruktan başa çözülür
		for k in IZ_N:
			var m: MeshInstance3D = segler[k]
			if k + 1 >= gecmis.size():
				m.visible = false
				continue
			var a: Vector3 = bas.global_position if k == 0 else gecmis[k]
			var b: Vector3 = gecmis[k + 1]
			var ab := a - b
			if ab.length() < 0.05:
				m.visible = false
				continue
			m.visible = true
			m.global_position = (a + b) * 0.5
			m.global_basis = Basis.looking_at(-ab.normalized(), Vector3.UP if absf(ab.normalized().y) < 0.98 else Vector3.RIGHT)
			var kal := 1.0 - float(k) / IZ_N * 0.55
			m.scale = Vector3(kal * (1.0 + 0.35 * float(gv["don"]) * (1.0 - float(k) / IZ_N)), kal, ab.length() / 1.2 * 1.15)
			m.rotation.z += float(k) * 0.4
			var sn := clampf((float(k) / IZ_N - 0.6) * 2.0, 0.0, 1.0) + maxf(0.0, son[0] * 3.0 - (1.0 - float(k) / IZ_N))
			m.set_instance_shader_parameter("sonum", clampf(sn, 0.0, 1.0)))
	return gv


## Gerçek geçiş: hedef çevresinde bir kez dönen sargı + küçük köpük halkası (ikinci girdap yok)
static func _tac(v: Dictionary, pj, e: Node3D, at: Vector3, yon: Vector3) -> void:
	var W := O.su("W")
	var tc := O.mi(v, "tac", W, {"akis": 2.0, "dalga": 0.03})
	O.sahne().add_child(tc)
	tc.global_position = at
	tc.global_basis = Basis.looking_at(yon, Vector3.UP if absf(yon.y) < 0.98 else Vector3.RIGHT)
	O.surec(tc, 0.35, func(x: float):
		tc.scale = Vector3.ONE * (0.7 + 1.4 * x / 0.35)
		tc.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.23, 0.0, 1.0)))
	var sar := Node3D.new()
	var sm := O.mi(v, "sar", W, {"akis": 4.0, "dalga": 0.04, "sonum": 1.0})
	sar.add_child(sm)
	pj.attach(e, sar, 0.6, Vector3.ZERO, 1)
	O.surec(sar, 0.6, func(x: float):
		sm.rotation.y += 12.0 / 60.0
		sm.set_instance_shader_parameter("sonum", 1.0 - clampf(x / 0.12, 0.0, 1.0) if x < 0.3 else clampf((x - 0.3) / 0.3, 0.0, 1.0)))
	Sfx.play("water", at, 1.6, 0.4)   # kısa yutma


## Son hedefte tam çözülme: kıvrılan dudaklar dışa açılır, orta kütle çöker; ağır damlalar önce düşer
static func _patla(v: Dictionary, at: Vector3, yon: Vector3) -> void:
	var m := O.mi(v, "patla", O.su("W"), {"akis": 2.5, "dalga": 0.05, "salinim": 0.05})
	O.sahne().add_child(m)
	m.global_position = at
	var n := -yon
	var yan := n.cross(Vector3.UP if absf(n.y) < 0.9 else Vector3.RIGHT).normalized()
	m.global_basis = Basis(yan, n, yan.cross(n))
	O.surec(m, 0.7, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.25, 0.0, 1.0), 2.0)
		m.scale = Vector3(0.4 + 0.9 * u, 0.5 + 0.7 * u, 0.4 + 0.9 * u)
		m.set_instance_shader_parameter("sonum", clampf((x - 0.22) / 0.48, 0.0, 1.0)))
	if O.kamera_uzak(at) < 45.0:
		var dm := O.damla(14, 0.4, (yon + Vector3.UP * 0.5).normalized(), 50.0, 3.0, 7.0)
		O.sahne().add_child(dm)
		dm.global_position = at
		dm.get_tree().create_timer(1.0).timeout.connect(dm.queue_free)
	Sfx.play("water", at, 0.8, 0.8)
	var wl := WaterWaves.surface_at(at, 1.5)
	if not is_nan(wl):
		WaterWaves.react(Vector3(at.x, wl, at.z), 1.5, "water")
