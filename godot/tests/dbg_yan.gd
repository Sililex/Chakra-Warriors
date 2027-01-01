extends Node
## Takla / duvar tırmanışı yarıda kesilince gövde yan kalmasın (Discord 541324). Bahçede.
var main: Node
var pl
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/gorev/ht_%s.jpg" % ad), 0.88)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().create_timer(85.0, true, false, true).timeout.connect(func(): print("DN sure doldu"); get_tree().quit())
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "kısa", "hair": Color(0.3, 0.3, 0.36), "eye": Color(0.2,0.2,0.2), "skin": Color(0.9,0.75,0.62), "top": Color(0.4, 0.4, 0.5), "pants": Color(0.2,0.2,0.25)}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null: await _w(0.3)
	Hud.close_dialog()
	if Interiors.inst and Interiors.inst.inside != "": await Interiors.inst.exit()
	pl = Game.player
	Game.profile["level"] = 90
	pl.respawn(Game.TEST_BAHCE + Vector3(0, 1, 0))
	await _w(1.5)
	for hal in ["takla+olum", "top"]:
		var d := Enemy.new()
		var da: Dictionary = Enemy.archetype("genin_rival", 0)
		da["hp"] = 99999.0
		d.setup(da)
		main.add_child(d)
		d.global_position = pl.global_position + Vector3(4, 0.5, 6)
		d.max_hp = 99999.0; d.hp = 99999.0
		await _w(1.2)
		if hal.begins_with("takla"):
			d.state = "knockdown"; d.state_t = 0.0; d.tech_t = 0.0
			await _w(0.2)
			var ara: float = d.model.basis.y.normalized().dot(Vector3.UP)
			if hal == "takla+hitstun": d.state = "hitstun"; d.state_t = 0.0; d.hitstun_len = 0.3
			elif hal == "takla+stun": d.state = "chase"; d.apply_status("stun", 1.0)
			else: d.hp = 1.0; d.take_hit({"dmg": 500.0, "attacker": pl, "dir": Vector3.FORWARD})
			print("SO  taklada dikey ", snappedf(ara, 0.01))
		elif hal == "duvar+hitstun":
			d._wn = Vector3(1, 0, 0); d._wpt = d.global_position; d._wph = 0; d.target = pl
			d.state = "wall"; d.state_t = 0.0
			await _w(0.12)
			print("SO  duvarda dikey ", snappedf(d.model.basis.y.normalized().dot(Vector3.UP), 0.01))
			d.state = "hitstun"; d.state_t = 0.0; d.hitstun_len = 0.3
		else:
			d.target = pl
			Jutsu.execute(d, "nikudan_hari_sensha", pl)
			await _w(2.6)
		await _w(1.5)
		var dk: float = d.model.basis.y.normalized().dot(Vector3.UP)
		print("SO %s %s sonra dikey %.2f durum %s olu %s gorunur %s" % ["OK  " if dk > 0.98 and d.model.visible else "KÖTÜ", hal, dk, d.state, d.dead, d.model.visible])
		d.queue_free()
		await _w(0.3)
	print("DN bitti")
	get_tree().quit()
