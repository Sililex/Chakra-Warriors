extends Node
## Kan sistemi çekimi (test bahçesi): darbe, kesik, duvar, göl
var main: Node
const D := "../_tmp/kan/"
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(D + ad + ".png")
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.35), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	get_tree().create_timer(95.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.42
	var at: Vector3 = Game.TEST_BAHCE
	at.y = Game.ground_height(at.x, at.z) + 0.1
	pl.respawn(at)
	await _w(2.0)
	Hud.close_dialog()
	Hud.visible = false
	pl.set_physics_process(false)
	pl.global_position = at
	pl.rotation.y = 0.0
	Game.profile["age"] = 24
	pl.rebuild_model()
	var cam := Camera3D.new()
	cam.fov = 42.0
	main.add_child(cam)
	cam.make_current()
	var Y = LazyFx.g("Yara")
	var b0: Vector3 = at
	pl.set_physics_process(true)
	var K = LazyFx.g("Kidnap")
	for k in 20:
		if WorldPeople.data().get("init", false): break
		await _w(0.5)
	# 1) dünya kişisi (köy ninjası): konuşarak kaçır -> dövüş -> yere düşer -> bağlanır
	var p: Dictionary = {}
	for q in WorldPeople.all().values():
		if WorldDay._free(q) and int(q["rank"]) >= 1 and String(q["village"]) == "konoha":
			p = q
			break
	var wid := String(p["id"])
	var v := Villager.new()
	v.role = "walker"
	v.display_override = String(p["name"])
	v.look_extra = WorldPeople.look_of(p)
	main.add_child(v)
	v.global_position = at + Vector3(0, 0, -4)
	WorldDay.on_stage(p, v, "gezi")
	await _w(0.5)
	print("KAN kisi ", p["name"], " once secilebilir ", WorldDay._free(p), " ninja ", Friends.is_ninja(v))
	LazyFx.g("Friends")._meet(v, String(p["name"]), true)
	var fid := String(v.get_meta("friend_id", ""))
	K.start(v)
	await _w(1.0)
	var e = null
	for x in get_tree().get_nodes_in_group("fighters"):
		if x.has_meta("kidnap"): e = x
	print("KAN dovuscu ", e != null, " tanidik ", fid)
	if e != null:
		e.hp = 0.0
		e.die({"attacker": pl, "dmg": 1.0})
	await _w(1.0)
	print("KAN rehine ", K.D()["carry"].get("name"), " dugum ", is_instance_valid(K.node), " anahtar ", K.kimler())
	print("KAN koyde secilebilir mi ", WorldDay._free(p), " tanidik sahnede sayilir ", LazyFx.g("Friends")._on_stage(fid))
	# 2) ziyaretçi gibi zorla ikinci beden: temizlenmeli
	var v2 := Villager.new()
	v2.role = "walker"
	v2.look_extra = WorldPeople.look_of(p)
	v2.set_meta("world_person", wid)
	main.add_child(v2)
	v2.global_position = at + Vector3(4, 0, -4)
	var ilk = K.node
	var ust := 0
	for k in 14:
		await _w(0.5)
		if k == 7: pl.global_position += Vector3(60, 0, 0)   # ışınlanma
		if is_instance_valid(K.node): K.start(K.node); LazyFx.g("Crime").inst().attack(K.node)
		var n := 0
		for g in ["talkers", "fighters"]:
			for x in get_tree().get_nodes_in_group(g):
				if is_instance_valid(x) and not x.is_queued_for_deletion() and (x == K.node or String(x.get_meta("world_person", "")) == wid or String(x.get_meta("friend_id", "")) == fid and fid != ""):
					n += 1
		ust = maxi(ust, n) if k > 10 else ust
	print("KAN 7 sn sonra beden sayisi ", ust, " (1 olmali; rehine iki grupta olabilir) ayni dugum ", ilk == K.node, " ikinci beden ", is_instance_valid(v2))
	# 3) kaydet / yükle sonrası: düğüm gidince tek beden döner
	K.node.queue_free()
	await _w(1.5)
	var m := 0
	for x in get_tree().get_nodes_in_group("talkers"):
		if x.has_meta("captive"): m += 1
	print("KAN yeniden kurulunca rehine bedeni ", m)
	# 4) klan üyesi
	var CF = LazyFx.g("ClanFolk")
	var uy: Array = CF.ninjas("konoha", "uchiha")
	if not uy.is_empty():
		K.D()["held"].append({"name": "x", "vid": "konoha", "ninja": true, "cf": ["konoha", "uchiha", String(uy[0]["id"])]})
		await _w(0.1)
		var c := 0
		for k in 300:
			if String(CF.stage_pick("konoha", "uchiha").get("id", "")) == String(uy[0]["id"]): c += 1
		print("KAN klan uyesi 300 secimde ", c, " nufus ", CF.members("konoha", "uchiha").size())
		K.D()["held"].clear()
	# 5) bırakınca köyüne dönebilir
	K.D()["carry"] = {}
	await _w(0.1)
	print("KAN birakinca secilebilir ", WorldDay._free(p))
	get_tree().quit()
