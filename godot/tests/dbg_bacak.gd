extends Node
## Bacaklar arası köprü üçgenleri: bir köşesi sol, bir köşesi sağ baldıra / ayağa bağlı olanlar + diz görüntüsü
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _kopru(mi: MeshInstance3D, m) -> int:
	if mi.skin == null or mi.mesh == null: return 0
	var yan := {}
	for b in mi.skin.get_bind_count():
		var bn: String = String(mi.skin.get_bind_name(b))
		if bn == "": bn = m.skel.get_bone_name(mi.skin.get_bind_bone(b))
		if bn.ends_with("LowerLeg") or bn.ends_with("Foot"): yan[b] = -1 if bn.contains("Left") else 1
	var c := 0
	for si in mi.mesh.get_surface_count():
		var a: Array = mi.mesh.surface_get_arrays(si)
		if a[Mesh.ARRAY_BONES] == null or a[Mesh.ARRAY_INDEX] == null: continue
		var n: int = a[Mesh.ARRAY_VERTEX].size()
		var pr: int = a[Mesh.ARRAY_BONES].size() / n
		var y := PackedInt32Array()
		for i in n:
			var en := 0
			for x in pr:
				if a[Mesh.ARRAY_WEIGHTS][i * pr + x] > a[Mesh.ARRAY_WEIGHTS][i * pr + en]: en = x
			y.append(yan.get(a[Mesh.ARRAY_BONES][i * pr + en], 0))
		var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		for t in ix.size() / 3:
			var s := [y[ix[t * 3]], y[ix[t * 3 + 1]], y[ix[t * 3 + 2]]]
			if 1 in s and -1 in s: c += 1
	return c
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "konoha", "element": "suiton", "hair_style": "s1"}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(3.0)
	Hud.close_dialog()
	Hud.visible = false
	pl.set("god", true)
	pl.max_chakra = 5000.0
	var BM = LazyFx.g("BijuModes")
	var cam := Camera3D.new()
	cam.fov = 30
	main.add_child(cam)
	var ky = JSON.parse_string(FileAccess.get_file_as_string("D:/Naruto 3D Game/_tmp/liste30/kayit_kopya.json"))
	ky = ky.get("profile", ky)
	for g in ["oyuncu"]:
		for k in ["look", "gear", "equip", "rank", "body", "age_lag"]:
			if ky.has(k): Game.profile[k] = ky[k]
		pl.rebuild_model()
		await _w(1.0)
		for b in ["kurama", "chomei", "kokuo", "gyuki", "jubi"]:
			BM.stop()
			Buffs.clear("kyubi_chakura") if Buffs.has_method("clear") else null
			await _w(0.2)
			Game.profile["jinchuriki"] = "" if b == "jubi" else b
			Game.profile["jubi_jinchuriki"] = b == "jubi"
			pl.chakra = 5000.0
			if b == "kurama":
				LazyFx.g("NinjutsuFXC").kyubi_chakura_modo(LazyFx.g("PathJutsu").get_pinst(), pl, null)
			else:
				BM.start(1)
			await _w(1.6)
			var L := []
			for mi in pl.model.find_children("*", "MeshInstance3D", true, false):
				if mi.visible:
					var c := _kopru(mi, pl.model)
					if c > 0: L.append([String(mi.name).left(24), c])
			print("SO kopru %s %s %s" % [g, b, L])
			if b in ["kurama", "chomei", "kokuo", "gyuki"]:
				var hp: Vector3 = pl.global_position + Vector3.UP * 0.6
				var y: float = pl.model.global_rotation.y + PI - 0.1
				cam.global_position = hp + Vector3(sin(y), 0.45, cos(y)) * 1.5
				cam.look_at(hp)
				cam.current = true
				await get_tree().process_frame
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_jpg("D:/Naruto 3D Game/_tmp/liste30/%s_%s_%s.jpg" % [OS.get_environment("AD"), g, b], 0.9)
	print("SO BITTI")
	get_tree().quit()
