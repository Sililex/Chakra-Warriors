extends Node
## Yeni Kumo (kumo_bl.gd) denemesi: hızlı seyahat -> köy kurulumu, oyuncu nerede / düşüyor mu, oyun noktaları iğne tepesinde mi,
## köylü sayısı, birkaç açıdan görüntü (anime karesi açısı dahil).
var main: Node


func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	while main.get("loading") != null:
		await _w(0.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	Cheats.set_on("god", true)
	var K = Game.kumo_bl
	print("KT kumo_bl ", K != null)
	print("KT önce ", main.player.global_position)
	await main.fast_travel("kumo")
	print("KT sonra ", main.player.global_position, " varış ", K.arrival())
	var t := 0.0
	while K != null and not K.built and t < 120.0:
		await _w(1.0)
		t += 1.0
	print("KT kuruldu ", K.built if K else false, " ", t, " sn")
	await _w(4.0)
	Game.world.env.time_of_day = 0.45
	var pl = main.player
	var O: Vector3 = K.O
	var lp: Vector3 = pl.global_position - O
	print("KT oyuncu yerel ", lp, " yer ", K.height_local(lp.x, lp.z))
	# oyun noktaları: tepede mi
	var on := 0
	var off := 0
	var bad: Array = []
	for it in Interact.items:
		var p: Vector3 = it["pos"]
		if Vector2(p.x - O.x, p.z - O.z).length() > 1300.0:
			continue
		var h = K.height_local(p.x - O.x, p.z - O.z)
		if is_nan(h) or absf(O.y + h - p.y) > 2.0:
			off += 1
			if bad.size() < 8:
				bad.append("%s:%s %s" % [it.get("kind", ""), String(it.get("label", "")).substr(0, 20), p - O])
		else:
			on += 1
	print("KT nokta tepede %d, dışında %d %s" % [on, off, bad])
	# oyuncuyu merkez meydana koy, düşüyor mu
	var cn: Dictionary = K.byid["center"]
	pl.global_position = O + Vector3(float(cn["x"]) + 10.0, float(cn["h"]) + 1.0, float(cn["z"]) + 30.0)
	pl.velocity = Vector3.ZERO
	await _w(3.0)
	print("KT meydan y fark ", pl.global_position.y - (O.y + float(cn["h"])))
	await _w(15.0)
	var life = Game.find_named(get_tree().current_scene, "VillageLife")
	print("KT sokak noktası ", (life.street_cache.get("kumo", []) as Array).size() if life else -1)
	var ppl := 0
	var fell := 0
	for n in get_tree().get_nodes_in_group("villagers"):
		var q: Vector3 = (n as Node3D).global_position
		if Vector2(q.x - O.x, q.z - O.z).length() < 700.0 and q.y < O.y + 120.0:
			fell += 1
	print("KT vadiye düşen köylü ", fell)
	for n in get_tree().get_nodes_in_group("villagers"):
		if (n as Node3D).global_position.distance_to(pl.global_position) < 300.0:
			ppl += 1
	print("KT köylü ", ppl)
	var cam = Camera3D.new()
	main.add_child(cam)
	cam.fov = 55
	cam.far = 6000
	cam.current = true
	var rk: Dictionary = K.byid["raikage"]
	var mk: Dictionary = K.byid["market"]
	var shots := [
		["anime", Vector3(30, 205, 330), Vector3(float(rk["x"]), 250, float(rk["z"]))],
		["kus", Vector3(620, 560, 820), Vector3(0, 150, 60)],
		["pazar", Vector3(float(mk["x"]) + 6, float(mk["h"]) + 1.8, float(mk["z"]) + 70), Vector3(float(cn["x"]), float(cn["h"]) + 20, float(cn["z"]))],
		["meydan", Vector3(float(cn["x"]) + 20, float(cn["h"]) + 1.8, float(cn["z"]) + 60), Vector3(float(rk["x"]), float(rk["h"]), float(rk["z"]))],
		["bati", Vector3(-560, 240, 260), Vector3(-200, 190, 60)],
		["dogu", Vector3(520, 230, 180), Vector3(200, 190, 60)],
		["kapi", Vector3(60, 60, 900), Vector3(26, 140, 474)],
	]
	for s in shots:
		cam.global_position = O + (s[1] as Vector3)
		cam.look_at(O + (s[2] as Vector3))
		await _w(1.5)
		await main.shot("kumo_new_%s" % s[0])
	get_tree().quit()
