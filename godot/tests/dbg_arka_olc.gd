extends Node
## Duruşta kalça eğimi ve etek dilimlerinin arka / ön açıklığı (dinlenme ile oyundaki yer arasındaki fark). KIMLER: virgüllü set listesi
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "f", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.32, 0.36, 0.42), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	main.player.respawn(Game.TEST_BAHCE + Vector3(0, 0.3, 0))
	await _w(2.0)
	Hud.close_dialog()
	main.player.input_locked = 999.0
	for sid in OS.get_environment("KIMLER").split(","):
		var lk := {"gender": "f", "hair_style": "kısa", "hair": Color.BLACK, "eye": Color.BLACK, "skin": Color(0.96, 0.8, 0.66)}
		lk.merge(CharacterModel.default_look(), false)
		Gear.preview_set_look(lk, sid)
		var m = CharacterModel.new()
		main.add_child(m)
		m.global_position = Game.TEST_BAHCE + Vector3(4, 0.0, 4)
		m.setup(lk)
		await _w(0.4)
		m.play("idle", 0.0, 1.0, true)
		await _w(1.2)
		var sk: Skeleton3D = m.skel
		var inv: Transform3D = m.global_transform.affine_inverse() * sk.global_transform
		for b in ["Hips", "Spine", "LeftUpperLeg", "RightUpperLeg"]:
			var i := sk.find_bone(b)
			var d: Basis = (sk.get_bone_global_pose(i).basis.orthonormalized() * sk.get_bone_global_rest(i).basis.orthonormalized().inverse())
			d = inv.basis.orthonormalized() * d * inv.basis.orthonormalized().inverse()
			var y := d * Vector3.UP
			print("OLC %s %s one %.1f yana %.1f derece" % [sid, b, rad_to_deg(atan2(y.z, y.y)), rad_to_deg(atan2(y.x, y.y))])
		var hb := sk.find_bone("Hips")
		var kal := sk.get_bone_global_pose(hb)
		var ilk := sk.get_bone_global_rest(hb)
		var n := 0
		for dn in m._dangles:
			for ch in dn.chains:
				if not ch.has("dis"):
					continue
				n += 1
				var np: int = ch["pts"].size()
				var bi: int = int(ch["b0"]) + np - 1
				var bek: Vector3 = kal * (ilk.affine_inverse() * (ch["pts"][np - 1] as Vector3))
				var ger: Vector3 = sk.get_bone_global_pose(bi).origin
				var dd: Vector3 = inv.basis * (ger - bek)
				var yon: Vector3 = inv.basis * (ch["dis"] as Vector3)
				var sat := ""
				for kk in np:
					var bk: Vector3 = kal * (ilk.affine_inverse() * (ch["pts"][kk] as Vector3))
					var gk: Vector3 = sk.get_bone_global_pose(int(ch["b0"]) + kk).origin
					sat += " %.3f" % (inv.basis * (gk - bk)).dot(yon.normalized())
				print("OLK %s (%.1f %.1f)%s" % [sid, yon.x, yon.z, sat])
				print("OLC %s dilim (%.1f %.1f) col %.3f uc dışa %.3f yukarı %.3f" % [sid, yon.x, yon.z, float(ch.get("col_r", 0)), dd.dot(yon.normalized()), dd.y])
		print("OLC %s dilim sayısı %d" % [sid, n])
		m.queue_free()
	print("OLC BITTI")
	get_tree().quit()
