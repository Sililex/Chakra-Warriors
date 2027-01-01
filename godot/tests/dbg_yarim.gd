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
	get_tree().create_timer(70.0).timeout.connect(func(): get_tree().quit())
	await _w(2.0)
	Hud.close_dialog()
	var pl = main.player
	if Interiors.inst.inside != "":
		await Interiors.inst.exit()
	WorldDay.auto = false
	Game.world.env.time_of_day = 0.45
	Game.profile["age"] = 24
	Game.profile["level"] = 200
	pl.max_hp = 9000.0
	pl.hp = 9000.0
	Lang.apply("en")
	var C = LazyFx.g("Capture")
	var Z = LazyFx.g("KageZincir")
	pl.respawn(LazyFx.g("VillageFall").flag_pos("konoha") + Vector3(0, 1, 25))
	await _w(3.0)
	var P = LazyFx.g("ClanPolitics")
	for yara in [1.0, 0.03]:
		P._live_start("konoha", "uchiha")
		await _w(1.0)
		if P.live.is_empty():
			print("KAN darbe baslamadi")
			break
		var hp: Array = P.live["hepsi"]
		for e in P.live["nodes"]:
			if is_instance_valid(e): e.hp = e.max_hp * yara
		print("KAN darbe yara ", yara, " taraflar ", P.sides("konoha", "uchiha"), " darbeci ", P.live["nodes"].size(), " klan alir ", P._yarim("konoha", "uchiha"))
		for e in hp:
			if is_instance_valid(e): e.queue_free()
		P.live = {}
		await _w(0.3)
	var KS = LazyFx.g("KageSummit")
	OS.set_environment("SUMMIT_RAID", "1")
	var k2 := 0.0
	for v in KS.members(): k2 += pow(Z.kage_gucu(v), 2.0)
	var bk: Dictionary = KS._raider()
	print("KAN zirve baskinci ", bk.get("name"), " ", bk.get("level"), " kageler ", int(sqrt(k2)))
	var oda := Node3D.new()
	add_child(oda)
	Interiors.inst.inside = "zirve"
	var once: int = LazyFx.g("WorldRelations").rel("konoha", "suna")
	var sonuc := []
	(func(): sonuc.append(await KS._raid(oda, "konoha"))).call()
	await _w(1.5)
	Interiors.inst.inside = ""
	await _w(2.0)
	print("KAN zirve sonuc ", sonuc, " iliski ", once, " > ", LazyFx.g("WorldRelations").rel("konoha", "suna"), " kayit ", Kage.st().get("log", []).slice(-1))
	get_tree().quit()
