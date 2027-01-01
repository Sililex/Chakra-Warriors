extends Node
## Kaldırım: oyuncu gerçek tuşla kenara yürür / koşar; diz boyuna kadar çıkar, yükseğe çıkmaz. Sonra yaratıcı ekranının ışığı.
var main: Node
var pl
func _w(t: float) -> void: await get_tree().create_timer(t, true, false, true).timeout
func _foto(ad: String) -> void:
	for i in 3: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("res://../_tmp/isik_%s.jpg" % ad, 0.9)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.start_creator(96)
	await _w(5.0)
	for i in 1:
		load("res://scripts/ui/menus.gd")._cisik = i
		load("res://scripts/ui/menus.gd").creator(main, main.creator_state, main._update_preview, main._start_new_game.bind(true))
		await _w(1.2)
		await _foto(str(i))
	main._start_new_game(true)
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	for i in 40:
		if Interiors.inst.inside == "" and not Interiors.inst.busy: break
		if not Interiors.inst.busy: Interiors.inst.exit()
		await _w(0.3)
	pl = main.player
	print("BS baslangic saati ", Game.world.env.time_of_day)
	var o: Vector3 = Game.TEST_BAHCE
	pl.respawn(Vector3(o.x + 15, Game.terrain_height(o.x + 15, o.z - 14) + 0.1, o.z - 14))
	for h in [0.15, 0.42, 0.6]:
		for hiz in [3.0, 6.0, 7.0, 13.0]:
			var sb := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			var bx := BoxShape3D.new()
			bx.size = Vector3(20, h, 6)
			cs.shape = bx
			sb.add_child(cs)
			main.add_child(sb)
			var ty: float = Game.terrain_height(o.x, o.z - 6.0)
			sb.global_position = Vector3(o.x, ty + h * 0.5, o.z - 6.0)
			var a := Enemy.archetype("rogue", 0)
			a["no_world"] = true
			var e := Enemy.new()
			e.setup(a)
			main.add_child(e)
			e.global_position = Vector3(o.x, Game.terrain_height(o.x, o.z) + 0.02, o.z)
			await _w(0.2)
			e.set_physics_process(false)
			e.set_process(false)
			e.state = "chase"
			e.grounded = true
			var ust := []
			for k in 300:
				await get_tree().physics_frame
				e.step_move(Vector3(0, 0, -hiz), 1.0 / Engine.physics_ticks_per_second)
				if absf(e.global_position.z - (o.z - 6.0)) < 2.5: ust.append(e.global_position.y - ty)
				if e.global_position.z < o.z - 10.0: break
			print("BS NPC yukseklik %.2f hiz %d gecti %s z %.1f ustte en az %.2f en cok %.2f" % [h, int(hiz), e.global_position.z < o.z - 9.0, e.global_position.z - o.z, ust.min() if not ust.is_empty() else -1.0, ust.max() if not ust.is_empty() else -1.0])
			e.queue_free()
			sb.queue_free()
			await _w(0.1)
	print("BS BITTI")
	get_tree().quit()
