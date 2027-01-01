extends Node
## Ağır tarz dayanması (düşman + oyuncu) ve oyuncunun düşüp kalkması: sayılar + pafta (_tmp/aile/oyuncu_dusme.jpg)
var main: Node
var pl
func _w(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout

func _mk(off: Vector3) -> Enemy:
	var a: Dictionary = Enemy.archetype("rogue", 0)
	a.merge({"hp": 99999.0, "level": 20, "guard": 0.0, "sub": 0.0, "jutsu": [], "tools": false, "respawn": false}, true)
	var e := Enemy.new()
	e.setup(a)
	get_tree().current_scene.add_child(e)
	e.global_position = pl.global_position + off
	e.set_physics_process(false)
	return e

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.2, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.2), "eye": Color(0.3, 0.2, 0.1), "skin": Color(0.9, 0.75, 0.62)}
	main._start_new_game()
	pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	while main.loading != null:
		await _w(0.5)
	await _w(1.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	Combat.quiet = true
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	print("AGIR arena kurallari ", Combat.storm)
	var hafif := {"dmg": 1.0, "kind": "light", "knock": 1.0, "melee": true}
	for st in ["style_akimichi", "style_sarutobi"]:
		var e := _mk(pl.face_dir() * 1.4)
		await _w(0.3)
		var o: Array = []
		for i in 4:
			e.key_step = {"id": st, "i": 0, "len": 0.5, "hit": 0.2}
			e.e_branch = ""
			e.state = "attack"
			e.stun_meter = 0.0
			var d: Dictionary = hafif.duplicate()
			d["attacker"] = pl
			d["dir"] = pl.face_dir()
			e.take_hit(d)
			o.append(e.state)
			await _w(0.15)
		e.state = "attack"
		e.remove_meta("agir_n") if e.has_meta("agir_n") else null
		e.take_hit({"dmg": 1.0, "kind": "heavy", "knock": 8.0, "launch": 9.0, "melee": true, "attacker": pl, "dir": pl.face_dir()})
		print("AGIR dusman ", st, " hafif x4 -> ", o, " | firlatan -> ", e.state)
		e.queue_free()
	var e2 := _mk(pl.face_dir() * 1.4)
	for st in ["style_akimichi", "style_sarutobi"]:
		var o2: Array = []
		if pl.has_meta("agir_n"):
			pl.remove_meta("agir_n")
		for i in 4:
			pl.hp = pl.max_hp
			pl.combat.invuln = 0.0
			pl.combat.stun_meter = 0.0
			pl.combat.action = "attack"
			pl.combat.branch = ""
			pl.combat.air_attack = false
			pl.combat.style_id = st
			var d2: Dictionary = hafif.duplicate()
			d2["attacker"] = e2
			d2["dir"] = -pl.face_dir()
			pl.combat.take_hit(d2)
			o2.append(pl.combat.action)
		print("AGIR oyuncu ", st, " hafif x4 -> ", o2)
	# oyuncunun düşüşü
	pl.combat.action = ""
	await _w(1.2)
	var cam := Camera3D.new()
	cam.fov = 46.0
	get_tree().current_scene.add_child(cam)
	var pafta := Image.create(6 * 420, 3 * 420, false, Image.FORMAT_RGB8)
	var satir := 0
	for v in [["havaya", {"knock": 6.0, "launch": 9.0}], ["geri", {"knock": 16.0, "launch": 3.0}], ["yere", {"knock": 3.0, "launch": 3.5, "force_down": true, "hard_down": true}]]:
		pl.hp = pl.max_hp
		pl.combat.invuln = 0.0
		pl.combat.stun_meter = 0.0
		pl.combat.action = ""
		e2.global_position = pl.global_position + pl.face_dir() * 1.3
		var d3: Dictionary = {"dmg": 3.0, "kind": "heavy", "melee": true, "attacker": e2, "dir": -pl.face_dir()}
		d3.merge(v[1], true)
		var y0: float = pl.global_position.y
		var p0: Vector3 = pl.global_position
		pl.combat.take_hit(d3)
		var t0 := Time.get_ticks_msec()
		var en := 0.0
		var klip := {}
		var k := 0
		var bitti := -1.0
		while Time.get_ticks_msec() - t0 < 3600:
			await get_tree().process_frame
			var t := (Time.get_ticks_msec() - t0) / 1000.0
			en = maxf(en, pl.global_position.y - y0)
			klip[String(pl.model.current)] = true
			if bitti < 0.0 and pl.combat.action != "knockdown":
				bitti = t
			cam.make_current()
			cam.global_position = pl.global_position + pl.face_dir().cross(Vector3.UP) * 4.6 + Vector3.UP * (1.2 + y0 - pl.global_position.y)
			cam.look_at(pl.global_position * Vector3(1, 0, 1) + Vector3.UP * (y0 + 0.8))
			if k < 6 and t > [0.12, 0.4, 0.8, 1.4, 2.0, 2.7][k]:
				await RenderingServer.frame_post_draw
				var im := get_viewport().get_texture().get_image()
				im.convert(Image.FORMAT_RGB8)
				var kn := im.get_height()
				im = im.get_region(Rect2i((im.get_width() - kn) / 2, 0, kn, kn))
				im.resize(420, 420)
				pafta.blit_rect(im, Rect2i(0, 0, 420, 420), Vector2i(k * 420, satir * 420))
				k += 1
		print("DUSME oyuncu ", v[0], " yukseklik %.2f m savrulma %.1f m ayakta %.2f sn klipler %s son %s" % [en, (pl.global_position - p0).length(), bitti, str(klip.keys()), pl.combat.action])
		satir += 1
	pafta.save_jpg("res://../_tmp/aile/oyuncu_dusme.jpg", 0.9)
	print("AGIR BITTI")
	get_tree().quit()
