extends Node
## Yılan sarması: halkanın yerden yüksekliği (düz / yokuş yukarı / yokuş aşağı / yan eğim), yandan görüntü
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _g(p: Vector3) -> Vector3:
	return Vector3(p.x, Game.jutsu_floor_at(Vector3(p.x, Game.ground_height(p.x, p.z) + 2.0, p.z)).y, p.z)
func _foe(pos: Vector3) -> Enemy:
	var e := Enemy.new()
	var a = Enemy.archetype("rogue", 1)
	a["respawn"] = false
	e.setup(a)
	main.actors.add_child(e)
	e.global_position = _g(pos); e.home = e.global_position
	e.max_hp = 1e7; e.hp = 1e7
	e.set_physics_process(false)
	return e
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "uzumaki", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.9, 0.7, 0.2), "top": Color(0.9, 0.45, 0.1), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.4, 0.9), "age": "adult"}
	main._start_new_game()
	var pl: Player = main.player
	for q0 in 80:
		if main.loading == null and Interiors.inst.inside != "" and not Interiors.inst.busy: break
		await _w(0.25)
	await _w(1.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": Interiors.inst.abort()
	await _w(1.0)
	pl.max_hp = 1e9; pl.hp = 1e9; pl.max_chakra = 1e6; pl.chakra = 1e6
	var vs = Game.village("suna")
	var base: Vector3 = Game.from_map(Vector2(vs["x"] + float(vs["r"]) + 400, vs["y"]))
	pl.respawn(base)
	await _w(3.0)
	base = pl.global_position
	# yer ara: 16 m önü istenen eğimde, halka çevresi düzgün düzlem
	var spots := {}
	var rng := RandomNumberGenerator.new(); rng.seed = 5
	for want in ["duz", "yukari", "asagi", "yan"]:
		var best := 1e9
		for q in 6000:
			var p := base + Vector3(rng.randf_range(-500, 500), 0, rng.randf_range(-500, 500))
			var yaw := rng.randf() * TAU
			var f := Vector3(-sin(yaw), 0, -cos(yaw)); var r := Vector3(cos(yaw), 0, -sin(yaw))
			var h0 := Game.ground_height(p.x, p.z)
			var c := p + f * 16.0
			var hc := Game.ground_height(c.x, c.z)
			var hr := Game.ground_height((c + r * 7).x, (c + r * 7).z); var hl := Game.ground_height((c - r * 7).x, (c - r * 7).z)
			var pit := rad_to_deg(atan2(hc - h0, 16.0)); var rol := rad_to_deg(atan2(hr - hl, 14.0))
			var t: Vector2 = {"duz": Vector2.ZERO, "yukari": Vector2(14, 0), "asagi": Vector2(-14, 0), "yan": Vector2(0, 14)}[want]
			var err := Vector2(pit, rol).distance_to(t) + absf((hr + hl) * 0.5 - hc) * 3.0
			if err < best:
				best = err; spots[want] = [p, yaw, pit, rol]
	var cam := Camera3D.new(); main.add_child(cam); cam.far = 4000.0; cam.fov = 50.0
	var tiers: Dictionary = Contracts.DEFS["yılan"]["tiers"]
	for ti in tiers:
		var md := String(tiers[ti]["model"])
		var art: String = {"snake_swarm": "suru_bag", "snake_aoda": "aoda_sarma"}.get(md, "sarma")
		for want in spots:
			var sp: Array = spots[want]
			var p0: Vector3 = _g(sp[0]); var yaw: float = sp[1]
			var fwd := Vector3(-sin(yaw), 0, -cos(yaw)); var rt := Vector3(cos(yaw), 0, -sin(yaw))
			pl.global_position = _g(p0 - fwd * 30.0)
			var s := Summon.new()
			s.contract = "yılan"; s.tier = ti; s.def = tiers[ti]; s.owner_f = pl; s.team = pl.team
			main.actors.add_child(s)
			s.global_position = p0; s.facing = yaw; s.life = 99.0
			var u: float = s.bl._u
			var far := (2.2 if md == "snake_swarm" else 16.0) * u
			var foe := _foe(p0 + fwd * far)
			for q in 60:
				if s.bl.busy == "": break
				await _w(0.05)
			s.global_position = p0; s.facing = yaw; s.tgt = foe
			s.special_cd = 99.0
			s.bl.special(10.0, art)
			var ctr := _g(p0 + fwd * far)
			var R := maxf(1.2, 9.0 * u) if md != "snake_swarm" else 1.2
			var worst := -1e9; var deep := 1e9; var sy := 0.0; var shot := false
			for q in 400:
				await get_tree().process_frame
				cam.global_position = ctr + rt * R * 3.2 - fwd * R * 0.6 + Vector3.UP * R * 0.7
				cam.look_at(ctr + Vector3.UP * R * 0.3); cam.make_current()
				if s.bl.busy == "": break
				var fr: float = s.bl.ap.current_animation_position * 30.0
				if fr < 38 or fr > 58: continue
				var sk: Skeleton3D = s.find_children("*", "Skeleton3D", true, false)[0]
				var rad := {}
				for e in s.parts.get("segs", []): rad[(e[0] as BoneAttachment3D).bone_name] = float(e[1])
				var sec := {}
				ctr = _g(s.global_position + s.face_dir() * far)
				for b in sk.get_bone_count():
					var nm := sk.get_bone_name(b)
					if not rad.is_empty() and not rad.has(nm): continue
					var w: Vector3 = sk.global_transform * sk.get_bone_global_pose(b).origin
					if Vector2(w.x - ctr.x, w.z - ctr.z).length() > R: continue
					var k := int(floor(atan2(w.z - ctr.z, w.x - ctr.x) / (PI / 4.0)))
					sec[k] = minf(sec.get(k, 1e9), w.y - float(rad.get(nm, 0.0)) - _g(w).y)
				for k in sec:
					worst = maxf(worst, sec[k]); deep = minf(deep, sec[k])
				sy = s.global_position.y - _g(s.global_position).y
				if fr > 46 and not shot:
					shot = true
					await RenderingServer.frame_post_draw
					get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/coil_%s_%s%s.png" % [md, want, OS.get_environment("TAG")])
			print("MK %s %s (on %.0f yan %.0f derece) en yuksek alt kenar=%.2f  en gomulu=%.2f  boy=%.1f  kok_yerden=%.2f" % [md, want, sp[2], sp[3], worst, deep, s.height, sy])
			s.queue_free(); foe.queue_free()
			await _w(0.2)
	print("MF BITTI")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
