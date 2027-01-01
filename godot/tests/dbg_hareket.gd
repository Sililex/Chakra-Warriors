extends "res://tests/dbg_gesya.gd"
## Görev hareketleri yeni modellerle: hepsi sonuna kadar oynar mı, elde nasıl durur
var W: Node
var p: Node
func yap(ad: String, it: Dictionary, anlar: Array, aci := 1.2) -> void:
	var t := Time.get_ticks_msec()
	W.run(it)
	var k := 0
	while W.busy_run and Time.get_ticks_msec() - t < 16000:
		await get_tree().process_frame
		if k < anlar.size() and Time.get_ticks_msec() - t > anlar[k] * 1000.0:
			await cek(p.global_position + Vector3.UP * 0.8, 3.0, "m_%s%d" % [ad, k], p.facing + PI - aci, 0.35, 640)
			k += 1
	print("SO %s %s %.1f sn" % [ad, "TAMAM" if not W.busy_run else "TAKILDI", (Time.get_ticks_msec() - t) / 1000.0])
	W.busy_run = false
func _hepsi() -> void:
	W = MissionWork.I()
	p = main.player
	var b: Vector3 = p.global_position + Vector3(30, 0, 12)
	var i := 0
	for q in [["weed", {}, [2.2]], ["herb", {}, [2.0]], ["item", {"item": "odun", "act": "back"}, [2.6]], ["item", {"item": "fener", "act": "back"}, [3.2]], ["item", {"item": "kunai", "act": "take"}, [1.6]], ["spot", {"style": "chest"}, [2.6]], ["spot", {"style": "scrollstand"}, [2.4]], ["spot", {"style": "pod"}, [3.0]], ["lamp", {}, [2.2]], ["clue", {"ck": "bag"}, [1.8]], ["crate", {}, [1.5, 2.2]]]:
		var at: Vector3 = b + Vector3((i % 4) * 5.0, 0, (i / 4) * 5.0)
		at.y = Game.ground_height(at.x, at.z)
		p.respawn(at + Vector3(0, 0.1, 2.0))
		await get_tree().create_timer(0.15).timeout
		var r: Node3D = W.make(q[0], at, 0.0, i, "x", q[1])
		await yap("%02d_%s" % [i, q[0]], r.get_meta("it"), q[2])
		i += 1
	W.blow()
	await get_tree().create_timer(1.6).timeout
	await cek(p.global_position, 6.0, "m_enkaz", 0.4, 0.5, 640)
	# boyama
	var gd: Dictionary = W.garden(b + Vector3(0, 0, 40), 4)
	W.arm_garden("x")
	for e in Interact.items.duplicate():
		if e.get("work", "") == "paint":
			p.respawn((e["pos"] as Vector3) + (e["nrm"] as Vector3) * 2.0)
			await yap("boya", e, [3.0])
			break
	# rehine
	var n: Node3D = Missions._make_npc(Missions._npc("reh", "Rehine", "merchant"), b + Vector3(30, 0, 0))
	await get_tree().create_timer(0.3).timeout
	W.bind(n)
	await get_tree().create_timer(0.5).timeout
	await cek(n.global_position + Vector3.UP * 0.7, 3.2, "m_rehine", 2.6, 0.35, 640)
	await cek(n.global_position + Vector3.UP * 0.7, 3.2, "m_rehine_b", 0.4, 0.35, 640)
	# bohça
	W.search_pack(n, "cloth")
	await get_tree().create_timer(3.6).timeout
	await cek(p.global_position + Vector3.UP * 0.4, 2.6, "m_bohca", p.facing + 1.2, 0.6, 640)
	print("SO BITTI")
	get_tree().quit()
