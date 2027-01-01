extends Node
## 2027-01-01 listesi: çeviri, kaçak rütbesi, bağışlama oranı, rehine çoğalması, Hayat Modu Ironman, talim sahası çimeni
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s, true).timeout
func ok(b: bool, a: String) -> void:
	print("L01 %s %s" % ["GECTI" if b else "KALDI", a])
func _cek(ad: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://../_tmp/cimen/%s.png" % ad)
func _koylu(at: Vector3) -> Villager:
	var v := Villager.new()
	v.role = "walker"
	v.look_extra = {"village": "konoha", "band": Color(0.15, 0.25, 0.5), "band_style": "head", "whole": true}
	get_tree().current_scene.add_child(v)
	v.global_position = at
	v.home = at
	return v

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1), "ironman": true}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	ok(Game.profile.get("ironman", false), "ironman kayda gecti")
	Hud.close_dialog()
	for i in 10:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(1.5)
	# kacak rutbesi
	var f: Dictionary = Orgs.flags()
	f["rogue"] = true
	f["rogue_from"] = "konoha"
	f["infamy"] = 0
	# koyun disinda
	var pl = main.player
	var at: Vector3 = Game.konoha_bl.O + Vector3(650.0, 0.0, 1500.0)
	at.y = Game.terrain_height(at.x, at.z) + 0.5
	pl.global_position = at
	await _w(4.0)
	var C = LazyFx.g("Crime").inst()
	ok(C._village_at(at) == "", "nokta koy disinda")
	f["rogue"] = false   # devriye kurali deneme koylusunu once kapmasin
	var donen := 0
	var kacan := 0
	for i in 40:
		var v := _koylu(at + Vector3(4, 0, 4))
		await get_tree().process_frame
		if i == 0:
			print("L01 ninja mi ", Friends.is_ninja(v), " bakis ", v.look.get("village", "?"))
		C.attack(v, true)
		var e: Enemy = null
		for x in get_tree().get_nodes_in_group("fighters"):
			if x is Enemy and x.has_meta("koy_ninja") and not x.is_queued_for_deletion():
				e = x
		if e == null:
			ok(false, "attack bos")
			break
		e.set_physics_process(false)
		if i == 0:
			pl.hp = pl.max_hp
			e.hp = e.max_hp * 0.1
			print("L01 taraf ", e.get_meta("faction", ""), " koy ", e.get_meta("koy_ninja", "YOK"), " pes eder ", RogueBonds.spareable(e, {"attacker": pl}))
		RogueBonds.spare(e)
		var k: Dictionary = Friends.all()["f%d" % int(Game.profile["friend_seq"])]
		if k.get("rogue", false):
			kacan += 1
		else:
			donen += 1
		if i == 0 or (kacan == 1 and k.get("rogue", false)):
			print("L01 kayit ", k["title"], " | ", k["village"], " | kacak ", k.get("rogue", false))
		await get_tree().process_frame
	print("L01 BAGIS donen %d kacan %d (ihtimal %.2f)" % [donen, kacan, RogueBonds.kacar_sans()])
	f["rogue"] = true
	# rehine cogalmasi
	var K = LazyFx.g("Kidnap")
	K.D()["carry"] = {"name": "Shimura Nobetci", "look": {"village": "konoha", "band": Color(0.15, 0.25, 0.5), "band_style": "head"}, "vid": "konoha", "ninja": true, "wp": "", "rank": 2, "beast": "", "gizli": true}
	K._spawn(at + Vector3(0, 0, 3))
	await _w(1.0)
	K.node.remove_meta("captive")
	print("L01 eski kural saldirgan sayar miydi ", Orgs._hunter(K.node))
	K.node.set_meta("captive", true)
	print("L01 rehine ninja mi ", Friends.is_ninja(K.node), " saldirgan sayilir mi ", Orgs._hunter(K.node))
	var ilk = K.node
	await _w(10.0)
	var n := 0
	for x in get_tree().get_nodes_in_group("fighters"):
		if x is Enemy and "rehine" in String(x.display_name):
			n += 1
	ok(n == 0 and is_instance_valid(ilk) and K.node == ilk, "rehine cogalmadi (dusman kopya %d)" % n)
	ok(C.attack(K.node) == null and K.node == ilk, "rehineye vurunca dusmana donmez")
	K.D()["carry"] = {}
	K.node.queue_free()
	f["rogue"] = false
	# cimen
	Hud.visible = false
	Game.world.env.time_of_day = 0.42
	pl.set_physics_process(false)
	pl.visible = false
	var cam := Camera3D.new()
	cam.far = 6000.0
	cam.fov = 65.0
	get_tree().current_scene.add_child(cam)
	for q in [["sonra1", Vector3(650, 1.7, 770), Vector3(650, 1.0, 820)], ["sonra2", Vector3(615, 1.6, 790), Vector3(660, 0.6, 815)], ["sonra3", Vector3(560, 14, 720), Vector3(640, 0, 800)]]:
		var a: Vector3 = Game.konoha_bl.O + q[1]
		var b: Vector3 = Game.konoha_bl.O + q[2]
		a.y = Game.terrain_height(a.x, a.z) + q[1].y
		b.y = Game.terrain_height(b.x, b.z) + q[2].y
		pl.global_position = Vector3(a.x, a.y + 1.0, a.z)
		cam.global_position = a
		cam.look_at(b)
		cam.make_current()
		await _w(6.0)
		await _cek(q[0])
	print("L01 bitti")
	get_tree().quit()
