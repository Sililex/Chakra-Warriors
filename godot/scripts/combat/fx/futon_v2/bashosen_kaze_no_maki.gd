extends RefCounted
## Bashōsen: Kaze no Maki v2 (Fūton rehberi kart 004, palet V): yelpazenin kenarından yürüyen dev hortum.
## Oynanış eskisiyle birebir (futon_fx_e.bashosen_kaze_no_maki + _fan): elde Bashōsen açılır (sırttaki gizlenir 1.9 sn), oyuncunun chakrasının
## %15'i emilir, meşguliyet 1.1, savuruş hareketi; 0.35 sn sonra 4 m önde doğan hortum 3 sn'de 42 m yürür (1/30 sn adım), 6.5 m içindeki
## düşmanları tabana çekip 10 m'ye kadar kaldırır, her 6 adımda bir vuruş (çarpan 0.35, savurma 4, kaldırma 4, ağır); sarsıntı 0.6.
## Görsel: plan/blender/futon/v2/bashosen_kaze_no_maki.py → data/fx_bashosen_kaze_no_maki.bin. Yelpaze kenarından beş paralel akım öne
## gidip tabana sarılır; hortumun alt sargıları dar ve hızlı, üst sargıları geniş ve yavaş döner, ortada görüş boşluğu; taban önde, tepe
## geride kalır (yürüyüş yönüne ters eğik). Tabanda taş / yaprak parçaları önce döner, sonra dış teğetten savrulur; yol boyu çimen yatar.

const ID := "bashosen_kaze_no_maki"
const O := preload("res://scripts/combat/fx/futon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/futon_v2/f0110_yardim.gd")
const FL := preload("res://scripts/combat/fx/lib/futon_lib.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var d = pj.fwd(c, t)
	_fan(pj, c)
	var hc := Y.zayif(c)
	pj.after(0.35, func():
		var cc = Y.al(hc)
		var tor = Node3D.new()   # hortumun görünmez merkezi (oynanış)
		var cp: Vector3 = cc.global_position if cc != null else Vector3.ZERO
		var start = pj.gp(cp + d * 4.0)
		pj.scene_add(tor, start + Vector3.UP * 13.0)
		var ht := Y.zayif(tor)
		if cc != null:
			_gorsel(pj, cp, start, d)
		Sfx.play("wind", start, 0.6)
		pj.shake(0.6)
		var hits = {}
		pj.every(3.0, 1.0 / 30.0, func(i, k):
			var to = Y.al(ht)
			if to == null:
				return
			var p = pj.gp(start + d * (k * 42.0)) + Vector3.UP * 13.0
			to.global_position = p
			to.rotate_y(0.6)
			var base = p - Vector3.UP * 12.0
			var c2 = Y.al(hc)
			if c2 == null:
				return
			for e in pj.enemies_near(c2, base, 6.5):
				if pj.live(e):
					e.global_position = e.global_position.lerp(base + Vector3.UP * minf(10.0, 2.0 + hits.get(e, 0) * 0.4), 0.15)
					hits[e] = hits.get(e, 0) + 1
					if hits[e] % 6 == 1:
						pj.hit(c2, e.global_position + Vector3.UP, e.radius + 0.6, pj.inf(c2, "bashosen_kaze_no_maki", 0.35, {"element": "fuuton", "knock": 4.0, "launch": 4.0, "kind": "heavy"})), func():
			var to = Y.al(ht)
			if to != null:
				pj.fade_free(to, 0.0, 0.4)))


## Bashōsen (kuşanılan silah modeli) elde açılır; sırttaki gizlenir, chakra emilir (eski oynanış birebir)
static func _fan(pj, c: Node3D) -> Node3D:
	var root = Node3D.new()
	var mi = MeshInstance3D.new()
	mi.mesh = CharacterModel.weapon_mesh("bashosen")
	mi.rotation_degrees = Vector3(-90, 0, 0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mi)
	var md = c.get("model")
	var gizli := []
	if md and "weapons" in md:
		for w in md.weapons:
			if String(w.get("id", "")) == "bashosen" and is_instance_valid(w["node"]) and w["node"].visible:
				w["node"].visible = false
				gizli.append(weakref(w["node"]))
	pj.after(1.9, func():
		for wr in gizli:
			var n = (wr as WeakRef).get_ref()
			if n != null and is_instance_valid(n):
				n.visible = true)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(root)
		root.rotation_degrees = Vector3(-90, 0, 0)
	else:
		pj.scene_add(root, pj.hand_pos(c, true))
	root.scale = Vector3.ONE * 0.05
	var hb := Y.zayif(ba)
	var hr := Y.zayif(root)
	var tw = root.create_tween()
	tw.tween_property(root, "scale", Vector3.ONE * 1.25, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(1.4)
	tw.tween_property(root, "scale", Vector3.ONE * 0.05, 0.25)
	tw.tween_callback(func():
		var b = Y.al(hb)
		var r = Y.al(hr)
		if b != null:
			b.queue_free()
		elif r != null:
			r.queue_free())
	if c is Player:
		c.chakra = maxf(0.0, c.chakra - c.max_chakra * 0.15)
		Combat.popup_text(c.global_position + Vector3.UP * 2.4, "Bashōsen chakranı emiyor!", Color(0.95, 0.85, 0.5))
	pj.busy(c, 1.1)
	pj.anim(c, "slash_a", 1.0)
	return root


static func _gorsel(pj, cp: Vector3, start: Vector3, d: Vector3) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var V := O.akim("V")
	var yd := Vector3(d.x, 0, d.z)
	yd = yd.normalized() if yd.length() > 0.05 else Vector3.FORWARD
	# yelpaze kenarından çıkan paralel akımlar: kök atanda (zemin), tabana sarılır
	var ak := Node3D.new()
	Y.koy(ak, pj.gp(cp), yd)
	var am := O.mi(v, "yelpaze_akim", V, {"bosluk": 0.25, "akis": 7.0, "yuru": 0.0})
	ak.add_child(am)
	O.surec(ak, 0.9, func(x: float):
		am.set_instance_shader_parameter("yuru", minf(2.0, x / 0.35))
		am.set_instance_shader_parameter("sonum", clampf((x - 0.5) / 0.4, 0.0, 1.0)))
	# hortum
	var kok := Node3D.new()
	Y.koy(kok, start, yd)
	var egim := Node3D.new()
	kok.add_child(egim)
	egim.rotation.x = deg_to_rad(12.0)   # tepe yürüyüşün gerisinde (taban önde)
	var uz := O.kamera_uzak(start)
	var par := {}
	for n in ["alt", "ust", "ic", "orta"]:
		if n == "orta" and uz > 60.0:
			continue
		var m := O.mi(v, n, V, {"bosluk": 0.45 if n == "ic" else 0.3, "akis": 4.0, "yuru": 0.0})
		var don := Node3D.new()
		don.add_child(m)
		egim.add_child(don)
		par[n] = [don, m]
	var hiz := {"alt": 3.2, "ust": 1.6, "ic": 6.0, "orta": 2.4}
	# taban parçaları (opak; taş zeminin rengi, ormanda yaprak)
	var parcalar := []
	if uz < 50.0:
		var gc := FL.ground_col(start)
		var tm := StandardMaterial3D.new()
		tm.albedo_color = gc.darkened(0.25)
		tm.roughness = 0.9
		var ym := StandardMaterial3D.new()
		ym.albedo_color = Color("6E9A3A")
		ym.cull_mode = BaseMaterial3D.CULL_DISABLED
		var yaprakli := FL.has_leaves(start)
		for i in 10:
			var nm: String = ("yaprak" if yaprakli and i % 2 == 0 else "kaya%d" % (i % 2))
			var pm := MeshInstance3D.new()
			pm.mesh = (v["m"] as Dictionary).get(nm)
			pm.material_override = ym if nm == "yaprak" else tm
			pm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			O.sahne().add_child(pm)
			parcalar.append({"m": pm, "a": randf() * TAU, "r": randf_range(1.6, 3.2), "h": randf_range(0.2, 1.0), "w": randf_range(3.0, 5.0),
				"kac": randf_range(1.2, 2.8), "v": Vector3.ZERO, "p": Vector3.ZERO, "don": Vector3(randf(), randf(), randf()) * 8.0})
	var st := {"iz": 0.0, "son": 0.0}
	var pj_kutu := [pj]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(kok, 3.45, func(x: float):
		var pj_can = VFX.canli(pj_kutu)
		var k := clampf(x / 3.0, 0.0, 1.0)
		var p: Vector3 = pj_can.gp(start + d * (k * 42.0)) if is_instance_valid(pj_can) else start + d * (k * 42.0)
		kok.global_position = p
		var ac := clampf(x / 0.3, 0.0, 1.0) * 2.0
		var son := clampf((x - 3.0) / 0.4, 0.0, 1.0)
		for n in par:
			var dn: Node3D = par[n][0]
			var m: MeshInstance3D = par[n][1]
			dn.rotation.y = x * hiz[n]
			m.set_instance_shader_parameter("yuru", ac)
			m.set_instance_shader_parameter("sonum", son)
		var dt: float = x - float(st["son"])
		st["son"] = x
		for e in parcalar:
			var pm = e["m"]
			if not is_instance_valid(pm):
				continue
			if x < e["kac"]:   # önce tabanda döner ve yükselir
				e["a"] += e["w"] * dt
				e["h"] += 1.6 * dt
				var q: Vector3 = p + Vector3(cos(e["a"]) * e["r"], e["h"], sin(e["a"]) * e["r"])
				e["v"] = (q - e["p"]) / maxf(dt, 0.001) if e["p"] != Vector3.ZERO else Vector3.ZERO
				e["p"] = q
				pm.global_position = q
			else:   # dış teğetten savrulur, düşer
				if e["v"].length() < 0.1:
					e["v"] = Vector3(-sin(e["a"]), 0.5, cos(e["a"])) * 8.0
				e["v"] += Vector3(0, -9.0, 0) * dt
				e["p"] += e["v"] * dt
				pm.global_position = e["p"]
				if x > e["kac"] + 1.2:
					pm.queue_free()
					continue
			pm.rotation += e["don"] * dt
		# yol boyu: çimen yatar, toz (zeminin rengi), suda halka
		if x < 3.0 and x - st["iz"] >= 0.15:
			st["iz"] = x
			Y.zemin(p, 4.0, d, 5, 1.0, true)
		if x >= 3.44:
			for e in parcalar:
				if is_instance_valid(e["m"]):
					e["m"].queue_free())
