extends RefCounted
## Suiton grup 20: Abare Kurage, Funato Suisairin, Bashōsen Mizu no Maki, Hōzuki Mizu Muchi, Hoshigaki Gyojin. Görünen her şey
## Blender'dan (plan/blender/suiton/grup20.py; boya madde.py + shaders/suiton). Mekanik ve sayılar eski SuitonFXB / C / F ile aynı
## (kullanıcı 2026-12-22: "yalnız görüntü ve ses, ad ve mekanik aynı").

const KA = preload("res://scripts/combat/fx/katon_alev.gd")


static func _duz(v: Vector3) -> Vector3:
	v.y = 0.0
	return v.normalized() if v.length() > 0.01 else Vector3.FORWARD


## Yol gövdesi (24 nokta) dünyada: fn(k) -> PackedVector3Array, sn boyunca her kare
static func _yol(pj, id: String, ad: String, sn: float, fn: Callable) -> Node3D:
	var g = KA.kur(id, ad, 1.0, {"yol": true})
	pj.get_tree().current_scene.add_child(g)
	g.global_position = Vector3.ZERO
	var tw = g.create_tween()
	var g_kutu := [g]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(k: float):
		var g_can = VFX.canli(g_kutu)
		var o: PackedVector3Array = fn.call(k)
		if o.size() == 24 and is_instance_valid(g_can):
			g_can.yol_ver(o)
		elif is_instance_valid(g_can):
			g_can.queue_free(), 0.0, 1.0, sn)
	tw.tween_callback(g.queue_free)
	return g


# ================================================================ Abare Kurage
## Yapanın üstünde dört denizanası toplanır, sırayla hedefe süzülür (güdümlü); çarpınca üstüne kapanıp sersemletir
static func abare_kurage(pj, c: Node3D, t: Node3D) -> void:
	const ID := "suiton_abare_kurage"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 24.0)
	for k in 4:
		var pre = c.global_position + Vector3.UP * 2.0 + c.face_dir().cross(Vector3.UP) * (k - 1.5) * 1.5
		pj.after(k * 0.15, func():
			KA.koy(pj, KA.kur(ID, "topla"), pre, c.face_dir() if is_instance_valid(c) else Vector3.FORWARD))
		pj.after(0.15 + k * 0.15, func():
			if not pj.live(c):
				return
			var from = c.global_position + Vector3.UP * 2.0 + c.face_dir().cross(Vector3.UP) * (k - 1.5) * 1.5
			var jf = KA.kur(ID, "kurage")
			var pr = pj.shot(c, from, pj.aim_at(c, tt, from), 12.0, jf, pj.inf(c, ID, 0.5, {"knock": 8.0, "kind": "heavy", "element": "suiton", "stun": 0.5}), tt, false, 2.5, func(p, _h):
				KA.koy(pj, KA.kur(ID, "carp"), pj.gp(p) if p.y - pj.gp(p).y < 3.5 else p - Vector3.UP * 1.2, Vector3.FORWARD)
				Sfx.play("water", p, 1.1)
				if p.y - pj.gp(p).y < 3.5:
					SavasSuyu.bas(pj.gp(p), 1.5))
			if pr:
				pr.homing_turn = 3.0
			jf.scale = Vector3.ONE * 0.2
			var tg = jf.create_tween()
			tg.tween_property(jf, "scale", Vector3.ONE, 0.25).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK))
	Sfx.play("water", c.global_position, 0.9)


# ================================================================ Funato Suisairin
## Shiomaneki kıskacı açılıp 18 pul gibi keskin su bıçağını seri fırlatır (kıskaç çağrılmamışsa olmaz)
static func suisairin(pj, c: Node3D, t: Node3D) -> void:
	const ID := "funato_suisairin"
	var cs = pj._crab_of(c)
	if cs.is_empty():
		if c is Player:
			Hud.msg("Önce Kuchiyose: Shiomaneki ile kıskacı çağır.", Color(1, 0.75, 0.45))
		return
	var tt = pj.tg(c, t, 26.0)
	pj.busy(c, 0.8)
	pj._crab_snap(cs, 40.0, 0.12, 0.6)
	for k in 18:
		pj.after(0.12 + k * 0.025, func():
			if not pj.live(c):
				return
			var root: Node3D = cs.get("root")
			var from = root.global_position + root.global_transform.basis.z * 0.8 if is_instance_valid(root) else pj.hand_pos(c, true)
			var dir = pj.aim_at(c, tt, from).rotated(Vector3.UP, randf_range(-0.28, 0.28)) + Vector3(0, randf_range(-0.05, 0.08), 0)
			var holder = Node3D.new()
			var blade = KA.kur(ID, "pul", randf_range(0.8, 1.15))
			holder.add_child(blade)
			blade.rotation.z = randf_range(-0.8, 0.8)
			pj.shot(c, from, dir.normalized(), 38.0, holder, pj.inf(c, ID, 0.18, {"knock": 1.0, "kind": "light", "element": "suiton", "bleed": 0.5}), null, false, 1.0, func(p, h):
				KA.koy(pj, KA.kur(ID, "kesik"), p, dir.normalized())
				if h and pj.live(h):
					pj.st(h, "wet", 3.0))
			if k % 3 == 0:
				KA.koy(pj, KA.kur(ID, "agiz"), from, dir.normalized()))
	Sfx.play("water", c.global_position, 1.3)


# ================================================================ Bashōsen Mizu no Maki
## Bashōsen elde açılır (chakranın %15'ini emer), savuruşla 24 m genişliğinde dalga duvarı kalkar ve 2.6 sn'de 38 m ileri koşar:
## yolundakini sürükler, ıslatır; sonunda kırılıp çöker
static func _yelpaze(pj, c: Node3D) -> void:
	var root = Node3D.new()
	var mi = MeshInstance3D.new()
	mi.mesh = CharacterModel.weapon_mesh("bashosen")
	mi.rotation_degrees = Vector3(-90, 0, 0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(mi)
	pj.after(0.2, func():
		if is_instance_valid(root) and is_instance_valid(c):
			KA.koy(pj, KA.kur("bashosen_mizu_no_maki", "savur"), root.global_position + Vector3.UP * 0.8, c.face_dir()))
	var md = c.get("model")
	var hidden = []
	if md and "weapons" in md:
		for w in md.weapons:
			if String(w.get("id", "")) == "bashosen" and is_instance_valid(w["node"]) and w["node"].visible:
				w["node"].visible = false
				hidden.append(w["node"])
	pj.after(1.9, func():
		for n in hidden:
			if is_instance_valid(n):
				n.visible = true)
	var ba = pj.bone_attach(c, "RightHand")
	if ba:
		ba.add_child(root)
		root.rotation_degrees = Vector3(-90, 0, 0)
	else:
		pj.scene_add(root, pj.hand_pos(c, true))
	root.scale = Vector3.ONE * 0.05
	var tw = root.create_tween()
	tw.tween_property(root, "scale", Vector3.ONE * 1.25, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	tw.tween_interval(1.4)
	tw.tween_property(root, "scale", Vector3.ONE * 0.05, 0.25)
	tw.tween_callback(func():
		if is_instance_valid(ba):
			ba.queue_free()
		elif is_instance_valid(root):
			root.queue_free())
	if c is Player:
		c.chakra = maxf(0.0, c.chakra - c.max_chakra * 0.15)
		Combat.popup_text(c.global_position + Vector3.UP * 2.4, "Bashōsen chakranı emiyor!", Color(0.95, 0.85, 0.5))
	pj.busy(c, 1.1)
	pj.anim(c, "slash_a", 1.0)


static func bashosen(pj, c: Node3D, t: Node3D) -> void:
	const ID := "bashosen_mizu_no_maki"
	var d = _duz(pj.fwd(c, t))
	var side = d.cross(Vector3.UP).normalized()
	_yelpaze(pj, c)
	pj.after(0.35, func():
		var start = pj.gp(c.global_position + d * 3.0)
		var wave = KA.kur(ID, "dalga")
		KA.koy(pj, wave, start, d)
		wave.scale = Vector3(1.0, 0.1, 1.0)
		Sfx.play("water", start, 0.6)
		pj.shake(0.6)
		var wave_kutu := [wave]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(2.6, 1.0 / 30.0, func(i, k):
			var wave_can = VFX.canli(wave_kutu)
			if not is_instance_valid(wave_can):
				return
			var p = pj.gp(start + d * (k * 38.0))
			wave_can.global_position = p + Vector3.UP * (sin(k * PI) * 0.3)
			wave_can.scale = Vector3(1.0, minf(1.0, 0.1 + k * 6.0) * (0.85 + sin(k * PI) * 0.3), 1.0)
			if i % 9 == 0:
				KA.koy(pj, KA.kur(ID, "tac", randf_range(0.8, 1.2)), p - d * 1.2 + side * randf_range(-9, 9), d)
			if i % 12 == 0:
				KA.iz(pj, ID, p, Vector2(22.0, 5.0), 6.0, d)
			for e in pj.enemies_near(c, p, 12.0):
				var rel = e.global_position - p
				if absf(rel.dot(d)) < 3.5 and pj.live(e):
					e.global_position = pj.gp(e.global_position + d * 0.9)
					if i % 5 == 0:
						pj.hit(c, e.global_position + Vector3.UP, e.radius + 0.6, pj.inf(c, ID, 0.4, {"element": "suiton", "knock": 3.0, "kind": "heavy"}))
						pj.st(e, "wet", 8.0), func():
			var wave_can = VFX.canli(wave_kutu)
			if is_instance_valid(wave_can):
				var g = wave_can.global_position
				wave_can.queue_free()
				KA.koy(pj, KA.kur(ID, "kir"), pj.gp(g), d)
				KA.iz(pj, ID, pj.gp(g), Vector2(22.0, 9.0), 20.0, d)
				SavasSuyu.bas(pj.gp(g), 8.0)
				Sfx.play("water", g, 0.5)))


# ================================================================ Hōzuki Mizu Muchi
## Elden su kırbacı uzanır: hedef varsa bedenine dolanıp 2.2 sn bağlar ve ıslatır (Raiton bilen yapanda kırbaçtan şimşek akar,
## sersemletir); hedef yoksa önde yatay yay çizerek savrulur
static func mizu_muchi(pj, c: Node3D, t: Node3D) -> void:
	const ID := "hozuki_mizu_muchi"
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 12.0)
	var d = pj.fwd(c, tt if tt else t)
	var rai = ("raiton" in Game.profile.get("elements", [])) if c is Player else String(c.get("element") if c.get("element") != null else "") == "raiton"
	pj.after(0.2, func():
		if not pj.live(c):
			return
		if tt == null or not pj.live(tt):
			var side = d.cross(Vector3.UP).normalized()
			_yol(pj, ID, "kirbac", 0.35, func(k: float) -> PackedVector3Array:   # önde yatay yay çizerek savrulur, ucu geriden gelir
				var o := PackedVector3Array()
				if not is_instance_valid(c):
					return o
				var a: Vector3 = pj.hand_pos(c, true)
				var ang = lerpf(-0.9, 0.9, smoothstep(0.0, 1.0, k))
				var reach = clampf(k * 2.0, 0.1, 1.0)
				for i in 24:
					var u = i / 23.0
					var dd = d.rotated(Vector3.UP, ang - u * u * 0.6)
					o.append(a + dd * 9.0 * u * reach + Vector3.UP * (sin(u * PI) * 0.6 - u * 1.0) + side * sin(u * 8.0 - k * 14.0) * 0.12 * u)
				return o)
			pj.after(0.3, func():
				if is_instance_valid(c):
					KA.koy(pj, KA.kur(ID, "sak"), pj.gp(c.global_position + d.rotated(Vector3.UP, 0.6) * 8.5), d))
			Combat.hit_zone(c, c.global_position, d, 9.0, 14.0, 2.5, pj.inf(c, ID, 0.6, {"knock": 8.0, "kind": "heavy", "element": "suiton"}))
			return
		# kırbaç elden hedefe uzanır, bedenine dolanır (sarmal bağ), bağlar
		var sgn = 1.0 if randf() < 0.5 else -1.0
		var bag := func(k: float) -> PackedVector3Array:
			var o := PackedVector3Array()
			if not (is_instance_valid(c) and is_instance_valid(tt)):
				return o
			var tm = k * 2.2
			var a: Vector3 = pj.hand_pos(c, true)
			var b: Vector3 = tt.global_position + Vector3.UP * 1.0
			var reach = clampf(tm / 0.22, 0.05, 1.0)
			var span = b - a
			var sd = span.cross(Vector3.UP)
			sd = (sd.normalized() if sd.length() > 0.01 else Vector3.RIGHT) * sgn
			var slack = (1.0 - reach) * 1.4 + 0.25
			for i in 24:
				var u = i / 23.0 * reach
				var wv = sin(u * TAU * 1.5 - tm * 9.0) * 0.12 * (1.0 - u) * (1.0 + (1.0 - reach) * 3.0)
				o.append(a + span * u + Vector3.UP * sin(u * PI) * slack * 0.8 + sd * (sin(u * PI) * slack + wv))
			return o
		_yol(pj, ID, "kirbac", 2.2, bag)
		var coil = Node3D.new()
		coil.add_child(KA.kur(ID, "dolan"))
		pj.attach(tt, coil, 2.2, Vector3.ZERO)
		var tcl = coil.create_tween()
		tcl.tween_property(coil, "scale", Vector3.ONE, 0.2).from(Vector3(1.5, 1.0, 1.5)).set_ease(Tween.EASE_OUT)
		pj.st(tt, "bind", 2.2)
		pj.st(tt, "wet", 6.0)
		tt.take_hit(pj.inf(c, ID, 0.5, {"knock": 0.0, "kind": "light", "element": "suiton"}))
		if rai:
			pj.after(0.5, func():
				if not pj.live(tt):
					return
				_yol(pj, ID, "simsek", 0.6, func(_k: float) -> PackedVector3Array:
					var o := PackedVector3Array()
					if not (is_instance_valid(c) and is_instance_valid(tt)):
						return o
					var a: Vector3 = pj.hand_pos(c, true)
					var b: Vector3 = tt.global_position + Vector3.UP * 1.0
					for i in 24:
						var u = i / 23.0
						o.append(a.lerp(b, u) + Vector3.UP * sin(u * PI) * 0.25)
					return o)
				Combat.popup_text(tt.global_position + Vector3.UP * 2.4, "Kırbaçtan şimşek!", Color(0.8, 0.9, 1.0))
				Sfx.play("zap", tt.global_position, 1.0)
				tt.take_hit(pj.inf(c, ID, 0.9, {"knock": 0.0, "kind": "heavy", "element": "raiton", "stun": 1.0}))))
	Sfx.play("water", c.global_position, 1.3)


# ================================================================ Hoshigaki Gyojin
## Samehada ile kaynaşma: su sarmalı içinde köpekbalığı-insana dönüşür (gri-mavi ten, köpekbalığı derisi, iri kollar, baş/yüzgeç/kuyruk);
## mod süresince güçlü ısırık can ve chakra çalar, suda köpekbalığı hızı
static func _tak(pj, c: Node3D, bone: String, ad: String, tf: Transform3D) -> Node3D:
	var h := Node3D.new()
	var d = KA.kur("hoshigaki_gyojin", ad)
	h.add_child(d)
	d.rotation.y = PI   # eklemde yerel +Z ileri; Blender +Y = Godot -Z
	return pj._bone_world_attach(c, bone, h, tf)


static func gyojin(pj, c: Node3D, _t: Node3D) -> void:
	const ID := "hoshigaki_gyojin"
	pj.busy(c, 0.9)
	KA.koy(pj, KA.kur(ID, "sarmal"), pj.gp(c.global_position), c.face_dir())
	SavasSuyu.bas(pj.gp(c.global_position), 1.5)
	var m = c.get("model")
	if m == null or not is_instance_valid(m) or m.skel == null:
		return
	var SKIN = Color(0.55, 0.62, 0.72)
	var ratio: Color = m._skin_ratio()   # ten: gri-mavi (lanet mührü II'deki ten değişimiyle aynı yol)
	var skin_mats = []
	for sm in m.materials:
		if sm is ShaderMaterial and sm.get_shader_parameter("tint") == ratio:
			skin_mats.append(sm)
			CharacterModel.ten_yaz(sm, "tint", SKIN)
	var FXF = LazyFx.g("SuitonFXF")
	var shark_skin = FXF._smat("sharkskin", FXF.SHARKSKIN_SHADER)   # tekniğin kendi köpekbalığı derisi
	var skinned = []
	for mi in m.find_children("*", "MeshInstance3D", true, false):
		if String(mi.name) in ["Cloth", "Body"]:
			(mi as MeshInstance3D).material_overlay = shark_skin
			skinned.append(mi)
	m.overlay.bulk["LeftUpperArm"] = 1.45   # iri kollar (kemik)
	m.overlay.bulk["RightUpperArm"] = 1.45
	var fd: Vector3 = c.face_dir()
	var sd: Vector3 = fd.cross(Vector3.UP)
	var fwd_basis = Basis.looking_at(-fd, Vector3.UP)   # yerel +Z = ileri
	var bp = func(b: String) -> Vector3:
		return m.skel.global_transform * m.skel.get_bone_global_pose(m.skel.find_bone(b)).origin
	var parts = []
	for p in [_tak(pj, c, "Head", "bas", Transform3D(fwd_basis, bp.call("Head") + Vector3.UP * 0.06 + fd * 0.02)),
			_tak(pj, c, "UpperChest", "sirt", Transform3D(fwd_basis, bp.call("UpperChest") - fd * 0.18 + Vector3.UP * 0.05)),
			_tak(pj, c, "Hips", "kuyruk", Transform3D(fwd_basis, bp.call("Hips") - fd * 0.12))]:
		if p:
			parts.append(p)
	for side in ["LeftLowerArm", "RightLowerArm"]:
		if m.skel.find_bone(side) < 0:
			continue
		var outward = sd * (1.0 if side.begins_with("Right") else -1.0)
		var ap2 = _tak(pj, c, side, "kol", Transform3D(Basis.looking_at(outward, Vector3.UP), bp.call(side) + outward * 0.06))   # ön kolun dışından yukarı-dışa kalkar
		if ap2:
			parts.append(ap2)
	if c is Player:
		Buffs.add("gyojin", LazyFx.g("Modes").mode_s("gyojin"), {"melee": 1.4, "speed": 1.18, "armor": 0.7, "lifesteal": 0.15, "_name": "Samehada Yūgō", "_desc": "köpekbalığı-insan: ısırık can ve chakra çalar, suda çok hızlı"})
	elif c.has_method("add_buff"):
		c.add_buff("gyojin", LazyFx.g("Modes").mode_s("gyojin"), {"melee": 1.4, "speed": 1.18, "armor": 0.7})
	c.set_meta("gyojin", true)   # Combat.hit_sphere: Samehada ısırığı chakra emer (oyuncu + NPC)
	LazyFx.g("Modes").watch(c, "gyojin", LazyFx.g("Modes").mode_s("gyojin"), 0.5, func(_i):
		# kanon: suda köpekbalığı hızı (Kisame, Suirō Same Odori içinde)
		if is_instance_valid(c) and (c.get("swimming") == true or Game.terrain_height(c.global_position.x, c.global_position.z) < -0.3):
			if c is Player:
				Buffs.add("gyojin_su", 0.7, {"speed": 1.6, "melee": 1.2, "_name": "Köpekbalığı hızı", "_desc": "suda çok hızlı"})
			elif c.has_method("add_buff"):
				c.add_buff("gyojin_su", 0.7, {"speed": 1.6, "melee": 1.2}), func():
		if is_instance_valid(c):
			c.remove_meta("gyojin")
		for pp in parts:
			if is_instance_valid(pp):
				pp.queue_free()
		if is_instance_valid(m):
			m.overlay.bulk.erase("LeftUpperArm")
			m.overlay.bulk.erase("RightUpperArm")
			for sm in skin_mats:
				CharacterModel.ten_yaz(sm, "tint", m._skin_ratio())
			for mi in skinned:
				if is_instance_valid(mi) and (mi as MeshInstance3D).material_overlay == shark_skin:
					(mi as MeshInstance3D).material_overlay = null
		if is_instance_valid(c):
			var g: Vector3 = pj.gp(c.global_position)
			(func(): KA.koy(pj, KA.kur(ID, "cik"), g, Vector3.FORWARD)).call_deferred())
	Sfx.play("roar", c.global_position, 1.2)
