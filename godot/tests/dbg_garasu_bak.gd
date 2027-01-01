extends Node
## Suna-Garasu görünüşü: cinsiyet G, kademe K; duruş, yakın yüz, koşu
const SunaGarasu = preload("res://scripts/combat/suna_garasu.gd")
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/oyun"
	var G := OS.get_environment("G")
	main.creator_state = {"slot": 3, "name": "Test", "gender": G, "clan": "none", "village": "suna", "element": "fuuton", "hair_style": "s1" if G == "m" else "uzun", "hair": Color(0.2, 0.13, 0.08), "top": Color(0.3, 0.3, 0.35), "pants": Color(0.2, 0.2, 0.22), "skin": Color(0.95, 0.8, 0.68), "eye": Color(0.3, 0.3, 0.3)}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(2.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = 17.6
	for n in main.world.find_children("*", "MultiMeshInstance3D", true, false):
		n.visible = false
	var L = pl.look if pl.get("look") is Dictionary else Game.profile["look"]
	if OS.get_environment("SET") != "":
		Game.profile["look"]["set_id"] = OS.get_environment("SET")
		pl.rebuild_model()
		await _w(0.5)
	pl.chakra = 9999.0
	Game.profile["jinchuriki"] = "shukaku"
	LazyFx.g("BijuModes").start(int(OS.get_environment("K")))
	await _w(1.0)
	for n in pl.model.find_children("*", "MeshInstance3D", true, false):
		if n.is_visible_in_tree() and n.mesh != null:
			var mt = n.get_active_material(0) if n.mesh.get_surface_count() > 0 else null
			var sh := ""
			if mt is ShaderMaterial and mt.shader != null:
				sh = mt.shader.resource_path.get_file() + (" ALPHA" if mt.shader.code.contains("ALPHA =") else "") + (" VERTEX+" if mt.shader.code.contains("VERTEX +=") else "")
			print("GP %s | ust=%s | skin=%s | yuzey=%d | ov=%s | once=%s | %s" % [n.name, n.get_parent().name, n.skin != null, n.mesh.get_surface_count(), n.material_overlay != null, mt.render_priority if mt else 0, sh])
	var cc := Camera3D.new()
	main.add_child(cc)
	cc.fov = 34.0
	cc.current = true
	await _w(2.4)
	var hy: float = pl.model.to_global(pl.model._head_center()).y - pl.global_position.y
	for q in [["on", 28.0, 3.9, 1.15, 0.95], ["arka", 210.0, 4.1, 1.3, 0.95], ["yuz", 22.0, 1.05, hy, hy - 0.04]]:
		var o: Vector3 = pl.global_position
		cc.global_position = o + pl.face_dir().rotated(Vector3.UP, deg_to_rad(q[1])) * q[2] + Vector3.UP * q[3]
		cc.look_at(o + Vector3.UP * q[4])
		await _w(0.15)
		await main.shot("gb_%s_%s" % [G, q[0]])
	pl.forced_wish = pl.face_dir()
	pl.input_locked = 3.0
	await _w(0.8)
	var oo: Vector3 = pl.global_position
	cc.global_position = oo + pl.face_dir().rotated(Vector3.UP, deg_to_rad(75.0)) * 4.6 + Vector3.UP * 1.2
	cc.look_at(oo + Vector3.UP * 0.95)
	await main.shot("gb_%s_kos" % G)
	print("GB %s hiz=%.1f fps=%.0f" % [G, pl.velocity.length(), Engine.get_frames_per_second()])
	pl.forced_wish = Vector3.ZERO
	pl.input_locked = 6.0
	await _w(0.9)
	var g = SunaGarasu.bul(pl)
	for v in 3:
		pl.chakra = 9999.0
		pl.input_locked = 6.0
		Input.action_press("attack")
		await _w(0.35)
		if g.evre == 0:
			g.ger()
		await _w(1.1)
		var yan: Vector3 = pl.face_dir().cross(Vector3.UP).normalized()
		cc.global_position = pl.global_position + pl.face_dir() * 1.0 + yan * 5.2 + Vector3.UP * 1.9
		cc.look_at(pl.global_position + pl.face_dir() * 0.9 + Vector3.UP * 0.7)
		await _w(0.2)
		var once_n: int = SunaGarasu.Carpma.izler.size()
		print("GB vurustan once evre=%d guc=%.2f" % [g.evre, g.guc])
		Input.action_release("attack")
		if g.evre == 1:
			await get_tree().process_frame
			if g.evre == 1:
				g.vur(30.0)
		var kare := []
		var son := Time.get_ticks_usec()
		var cek := [0.10, 0.34, 0.60]
		for i in 90:
			await get_tree().process_frame
			var simdi := Time.get_ticks_usec()
			kare.append(int((simdi - son) / 1000.0))
			son = simdi
			if v == 2 and not cek.is_empty() and SunaGarasu.Carpma.izler.size() > once_n:
				var ca = SunaGarasu.Carpma.izler.back()
				if ca.t >= cek[0]:
					cek.pop_front()
					get_tree().paused = true
					ca.process_mode = Node.PROCESS_MODE_DISABLED
					await main.shot("gb_%s_v%d" % [G, 2 - cek.size()])
					print("GB cekim t=%.2f" % ca.t)
					ca.process_mode = Node.PROCESS_MODE_INHERIT
					get_tree().paused = false
					son = Time.get_ticks_usec()
		print("GB vurus %d en uzun kare=%d ms, 25 ms ustu: %s" % [v, kare.max(), str(kare.filter(func(x): return x > 25))])
		await _w(1.0)
	get_tree().quit()
