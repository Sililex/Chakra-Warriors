extends Node
## Bantsız / bantlı saç karşılaştırması: SAC=virgüllü stil listesi (boş: hepsi), PARCA=a:b, TAKIS=takılış. Pafta -> _tmp/bant/<ETK>_NN.jpg
## Hücre sırası: bantsız ön-çapraz, bantlı ön-çapraz, bantsız arka-yan, bantlı arka-yan
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s, true, false, true).timeout


func _look(id: String, age: String) -> Dictionary:
	var pr = {"rank": 3, "gear": [], "equip": {}, "look": {"gender": "m", "age": age, "hair_style": "kısa", "hair": Color(0.2, 0.15, 0.1), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8), "village": "konoha"}}
	for g in ["uzun_gomlek", "ninja_pant", "sandalet"]:
		Gear.grant(pr, g, Gear.item(g)["slot"])
	var it = Gear.item(id)
	var slot: String = it["slot"]
	if slot == "el":
		slot = "sag"
	Gear.grant(pr, id, slot)
	if String(it.get("weapon", {}).get("style", "")) == "dual" or id == "kiba":
		Gear.grant(pr, id, "sol")
	Gear.apply_look(pr)
	return pr["look"]


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.3)}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	while main.loading != null:
		await _w(0.5)
	await _w(1.0)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	Cheats.weather = "açık"
	Game.world.env.time_of_day = 0.42
	pl.set_physics_process(false)
	pl.visible = false
	for st in ["s1", "s2", "s12", "f2"]:
		var lk: Dictionary = _look("kunai", "adult").duplicate(true)
		lk["gender"] = String(CharacterModel.HAIR_GENDER.get(st, "m"))
		lk["hair_style"] = st
		lk["own_hair"] = true
		lk["head_style"] = null
		lk["band"] = null
		lk["band_style"] = "none"
		var m = CharacterModel.new()
		main.add_child(m)
		m.setup(lk)
		m.global_position = pl.global_position + Vector3(0, 0, 14)
		await _w(0.8)
		print("SAC == %s look=%s donor=%s" % [st, m.look.get("hair_style"), str(m.get("donor_name"))])
		for mi in m.find_children("*", "MeshInstance3D", true, false):
			if not mi.is_visible_in_tree() or mi.mesh == null:
				continue
			var ab: AABB = mi.global_transform * mi.mesh.get_aabb()
			if ab.position.y + ab.size.y < m.global_position.y + 1.5:
				continue
			var ma = mi.material_override if mi.material_override != null else mi.mesh.surface_get_material(0)
			print("SAC   %s | ata %s | proto %s | ust %.3f boy %.3f en %.3f | kose %d | %s | sahne %s" % [mi.name, mi.get_parent().name, mi.has_meta("proto"), ab.end.y - m.global_position.y, ab.size.y, ab.size.x, (mi.mesh.surface_get_arrays(0)[0] as PackedVector3Array).size() if mi.mesh is ArrayMesh else -1, ma.shader.resource_path if ma is ShaderMaterial else str(ma), mi.mesh.resource_path])
		m.queue_free()
		await get_tree().process_frame
	print("SAC BITTI")
	get_tree().quit()
