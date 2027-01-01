extends Node
## Kuyruklu canavar dibine gelen oyuncudan hızla kaçmaz (düz alanda; köyde yükselti ölçümü bozuyordu)
var main: Node

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "top": Color(0.2, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.25), "hair": Color(0.3, 0.2, 0.1), "eye": Color(0.2, 0.2, 0.2), "skin": Color(0.9, 0.75, 0.6), "village": "konoha"}
	main._start_new_game()
	var p = main.player
	await get_tree().create_timer(2.0).timeout
	if Interiors.inst and Interiors.inst.has_method("exit"):
		Interiors.inst.exit()
	await get_tree().create_timer(2.0).timeout
	p.set_physics_process(false)
	p.global_position.y = Game.ground_height(p.global_position.x, p.global_position.z)
	var hepsi := true
	var isleyen := 0
	for id in ["shukaku", "matatabi", "isobu", "son_goku", "kokuo", "saiken", "chomei", "gyuki", "kurama"]:
		if not TailedBeasts.LAIRS.has(id):
			print("KACMA yok %s" % id)
			continue
		var b = TailedBeast.new()
		b.setup(id)
		get_tree().current_scene.add_child(b)
		b.set_physics_process(false)
		var bas: Vector3 = p.global_position + Vector3(0, 0, 60)
		b.global_position = Vector3(bas.x, Game.ground_height(bas.x, bas.z), bas.z)
		b.home = b.global_position
		for i in 4:
			await get_tree().physics_frame
		var alt := 1e9
		for c in rig_govde(b):
			alt = minf(alt, c.global_position.y - c.get_child(0).shape.size.y * 0.5 - p.global_position.y)
		var enaz := 1e9
		for i in 60:   # gövdeye 3-6 m kalana dek ya da oyuncunun üstüne gelene dek
			var g: float = b.body_gap(p.global_position + Vector3.UP)
			enaz = minf(enaz, g)
			if g < 6.0:
				break
			b.global_position.z -= 1.0
			b.global_position.y = Game.ground_height(b.global_position.x, b.global_position.z)
			await get_tree().physics_frame
			await get_tree().physics_frame
		var bosluk: float = b.body_gap(p.global_position + Vector3.UP)
		var pos0: Vector3 = b.global_position
		for i in 60:   # oyunun 1 saniyesi
			var to: Vector3 = p.global_position - b.global_position
			to.y = 0.0
			b._keep_out(p, to, to.length(), 1.0 / 60.0)
			await get_tree().physics_frame
		var cek: float = Vector2(b.global_position.x - pos0.x, b.global_position.z - pos0.z).length()
		if cek > 0.0:
			isleyen += 1
		if cek > 3.5:
			hepsi = false
		print("KACMA olcum %s boy=%.0f kutu=%d kutu_alti=%.1f enaz=%.1f bosluk=%.1f cekilme=%.2f" % [id, b.height, rig_govde(b).size(), alt, enaz, bosluk, cek])
		b.queue_free()
		await get_tree().physics_frame
	# kural en az bir canavarda gercekten calismis olmali, hicbiri 1 sn'de 3,5 m'den fazla cekilmemeli
	print("KACMA %s isleyen=%d" % ["GECTI" if hepsi and isleyen > 0 else "KALDI", isleyen])
	print("KACMA BITTI")
	get_tree().quit()


func rig_govde(b) -> Array:
	var o := []
	for c in b.rig.colliders:
		var g = c.get_meta("body") if c.has_meta("body") else null
		if g is Node3D and g.get_child_count() > 0:
			o.append(g)
	return o
