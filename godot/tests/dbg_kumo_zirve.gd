extends Node
## Kage zirvesi salonuna giriş / çıkış + Kage ve oyuncu evi kapısının binasına uzaklığı. KOYLER=kumo,suna FOTO=1
var main: Node
func _w(t: float) -> void: await get_tree().create_timer(t, true, false, true).timeout
func _cik() -> void:
	for i in 30:
		if Interiors.inst.inside == "" and not Interiors.inst.busy: return
		if not Interiors.inst.busy: Interiors.inst.exit()
		await _w(0.25)
func _bekle() -> bool:
	for i in 40:
		await _w(0.2)
		if not Interiors.inst.busy: return true
	return false
func _foto(ad: String, d: Vector3, bina: Vector3) -> void:
	var cam := Camera3D.new()
	main.add_child(cam)
	var y := bina - d
	y.y = 0
	y = y.normalized() if y.length() > 0.5 else Vector3.FORWARD
	cam.fov = 70
	cam.far = 3000
	cam.global_position = d - y * 26.0 + y.cross(Vector3.UP) * 14.0 + Vector3.UP * 13.0
	cam.look_at(d + y * 6.0 + Vector3.UP * 3.0)
	cam.current = true
	var isa := MeshInstance3D.new()
	var bm := BoxMesh.new(); bm.size = Vector3(0.6, 14, 0.6)
	var mt := StandardMaterial3D.new(); mt.albedo_color = Color.RED; mt.shading_mode = 0; bm.material = mt
	isa.mesh = bm
	main.add_child(isa)
	isa.global_position = d + Vector3.UP * 7.0
	await _w(1.2)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("../_tmp/kz_%s.png" % ad)
	isa.queue_free()
	cam.queue_free()
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	var kl := OS.get_environment("KOYLER").split(",", false)
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": kl[0], "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17), "top_style": "ceket", "pants_style": "ninja", "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	await _cik()
	var KS = LazyFx.g("KageSummit")
	Game.profile["rank"] = 6
	for v in kl:
		if v != kl[0]:
			var V: Dictionary = Game.village(v)
			main.player.respawn(Game.from_map(Vector2(V["x"], V["y"])) + Vector3(0, 60, 0))
			for i in 60:
				await _w(0.5)
				if Interact.items.any(func(it): return String(it.get("vid", "")) == v and String(it.get("room", "")).ends_with("kage")): break
			var vs = Game.find_named(Game.world, "VillageStream")
			for i in 80:   # köy tam kurulmadan kapılar eski yerinde
				if vs != null and vs.built.has(v) and bool(vs.built[v].get("done", false)): break
				await _w(0.5)
			await _w(3.0)
		for it in Interact.items:
			var r := String(it.get("room", ""))
			if String(it.get("vid", it.get("home_of", ""))) == v and not it.get("interior", false) and (r.ends_with("kage") or r in ["home_player", "academy", "hospital"]):
				var p: Vector3 = it["pos"]
				var bb: Vector3 = it.get("bina", Vector3.INF)
				var sp := get_viewport().world_3d.direct_space_state
				var hit := sp.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 40, p - Vector3.UP * 4, 1))
				var yak := INF; var yon := Vector3.ZERO
				for a in 24:
					var d := Vector3(cos(TAU * a / 24.0), 0, sin(TAU * a / 24.0))
					var h := sp.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 1.6, p + Vector3.UP * 1.6 + d * 40.0, 1))
					if not h.is_empty() and p.distance_to(h["position"]) < yak: yak = p.distance_to(h["position"]); yon = d
				print("KZ %s %s yer %s zemin farki %.1f ustte %.1f duvara %.1f m bina %s" % [v, r, p, p.y - Game.ground_height(p.x, p.z), (hit["position"].y - p.y) if not hit.is_empty() else -99.0, yak, (p.distance_to(bb) if bb != Vector3.INF else -1.0)])
				if r.ends_with("kage") or r == "home_player":
					var on := p - bb if bb != Vector3.INF else -yon
					if v == "kumo" and r.ends_with("kage"): on = Game.kumo_bl._kage_out - p
					var ek := 0.0
					var SB = load("res://scripts/world/suna_bl.gd")
					if v != "kumo" and it.has("on_yer"):   # merdivenin önündeki zemin noktası: kapıdan oraya doğru
						on = (it["on_yer"] as Vector3) - p
						on.y = 0
						ek = on.length() + 2.0
					on.y = 0
					on = on.normalized()
					var dip := p + on * (ek if ek > 0.0 else float(OS.get_environment("DIP")) if OS.get_environment("DIP") != "" and r.ends_with("kage") else 6.0)
					main.player.respawn(Vector3(dip.x, Game.ground_height(dip.x, dip.z) + 0.3, dip.z))
					await _w(1.5)
					var bas: Vector3 = main.player.global_position
					var tt := 0.0
					while tt < 20.0:   # kapıya yürüyerek
						var pp: Vector3 = main.player.global_position
						if Vector2(pp.x - p.x, pp.z - p.z).length() < 0.7: break
						main.player.yaw = rad_to_deg(atan2(-(p.x - pp.x), -(p.z - pp.z)))
						Input.action_press("forward")
						await get_tree().physics_frame
						tt += get_physics_process_delta_time()
						if OS.get_environment("IZ") != "" and int(tt / 0.1) != int((tt - get_physics_process_delta_time()) / 0.1) and tt < 2.5:
							var q: Vector3 = main.player.global_position
							var cr = get_viewport().world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 0.3, q + Vector3.UP * 0.3 - on * 1.5, 1))
							print("KZ IZ %.1f kapiya %.1f m yuk %.2f tirman=%s onunde=%s %s" % [tt, Vector2(q.x - p.x, q.z - p.z).length(), q.y - p.y, main.player.get("climbing"), cr.get("collider"), (cr["position"].distance_to(q) if not cr.is_empty() else -1.0)])
					Input.action_release("forward")
					await _w(0.3)
					var pp2: Vector3 = main.player.global_position
					var nn: Dictionary = Interact.nearest(pp2)
					print("KZ YURU %s %s dipten %s -> %s hedef %s %.1f sn yakin=%s" % [v, r, bas, pp2, p, tt, nn.get("room", nn.get("kind"))])
					if OS.get_environment("FOTO") != "": await _foto(v + "_" + r, p, p - on * 10.0)
					Interiors.inst.enter(it)
					await _bekle()
					await _w(0.3)
					var ic := String(Interiors.inst.inside)
					await _cik()
					await _w(0.5)
					print("KZ CIKIS %s %s icerde=%s cikinca %s kapidan %.1f m" % [v, r, ic, main.player.global_position, main.player.global_position.distance_to(p)])
		if OS.get_environment("ZIRVE") == "": continue
		KS.D()["cur"] = {}
		KS._topla(v, KS.agenda(v))
		KS.cur()["arr"] = {}
		await _w(1.0)
		Hud.close_dialog()
		var dr: Dictionary = KS.host_door(v)
		print("KZ ", v, " kapi ", dr.get("room", "YOK"), " ", dr.get("pos"))
		main.player.respawn(dr["pos"])
		await _w(0.5)
		Interiors.inst.enter(dr)
		await _bekle()
		var sd := {}
		for it in Interact.items:
			if String(it.get("kind", "")) == "summit_door": sd = it
		print("KZ makam ", Interiors.inst.inside, " zirve kapisi ", not sd.is_empty())
		if not sd.is_empty():
			main.player.global_position = sd["pos"] + Vector3(0, 0.2, 0)
			await _w(0.8)
			var n: Dictionary = Interact.nearest(main.player.global_position)
			print("KZ en yakin etkilesim: ", n.get("kind"), " ", n.get("label"))
			Progress.interact(n if not n.is_empty() else sd)
		var ok: bool = await _bekle()
		await _w(1.0)
		print("KZ zirve odasi: ", Interiors.inst.inside, " takildi=", not ok, " nokta ", Interact.items.filter(func(it): return it.get("interior", false)).map(func(it): return it["kind"]))
		await _cik()
		print("KZ ciktiktan sonra: icerde='", Interiors.inst.inside, "' busy=", Interiors.inst.busy)
	print("KZ BITTI")
	get_tree().quit()
