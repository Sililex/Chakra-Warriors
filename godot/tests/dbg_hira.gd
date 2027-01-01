extends Node
## Hiraishin tekniklerinin hasarı: modsuz / modlu, aynı rütbeden tekniklerle yan yana
var main: Node
class Rec extends TrainingDummy:
	var top := 0.0
	var n := 0
	var ek := {}
	var st := {}
	func take_hit(info: Dictionary) -> void:
		top += float(info.get("dmg", 0.0))
		n += 1
		for k in info:
			if k in ["crit", "back", "behind", "bleed", "burn"]: ek[k] = info[k]
	func has_status(_s: String) -> bool:
		return true
	func _process(_d: float) -> void:
		hp = 1e9
func w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "nara", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await w(2.0)
	while main.loading != null: await w(0.2)
	var p = Game.player
	p.respawn(Game.TEST_BAHCE)
	await w(1.0)
	Hud.close_dialog()
	Game.profile["level"] = 100
	print("SO guc ", JutsuEngine.power(p, Data.jutsu["hiraishingiri"]), " can (Guc 100 dusman) ", LazyFx.g("Stats").npc_hp(100) if LazyFx.g("Stats").has_method("npc_hp") else "-")
	var L := ["hiraishingiri", "hiraishin_ni_no_dan", "hiraishin_ranbu", "hiraishin_rasengan", "hiraishin_dorai", "hiraishin_ren_no_dan", "senko_enbu_ten_no_dan", "kiiroi_senko", "jikukan_rasenrengan"]
	L = L.filter(func(x): return Data.jutsu.has(x))
	Engine.time_scale = 2.0
	for mod in ["yok", "kuyruk"]:
		if mod == "kuyruk":
			Game.profile["jinchuriki"] = "son_goku"
			LazyFx.g("BijuModes").start(2)
			await w(3.0)
		elif mod == "kapi":
			LazyFx.g("BijuModes").stop()
			Game.profile["jinchuriki"] = ""
			await w(0.5)
			var gm = p.combat.modes
			if gm.has_method("open_gate"):
				for i in 6: gm.open_gate()
			await w(1.5)
		for id in L:
			p.global_position = Game.TEST_BAHCE + Vector3(0, 0.3, 0)
			p.velocity = Vector3.ZERO
			p.chakra = p.max_chakra
			p.hp = p.max_hp
			var d := Rec.new()
			main.actors.add_child(d)
			d.global_position = p.global_position + Vector3(0, 0, -5)
			d.set_meta("hiraishin_by", p.get_instance_id())
			p.combat.face_to(d)
			await w(0.2)
			d.top = 0.0; d.n = 0
			Jutsu.execute(p, id, d)
			await w(3.6)
			print("SO %s %s tier %d hasar %.0f vurus %d %s" % [mod, id, int(Data.jutsu[id].get("tier", 0)), d.top, d.n, d.ek])
			d.queue_free()
	print("SO bitti")
	get_tree().quit()
