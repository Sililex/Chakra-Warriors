extends Node
## Akatsuki adayının sınav dövüşü gerçek konuşma düğmesiyle başlar mı + kuyruklu canavarın menzili
var main: Node
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _bas(i: int) -> void:   # penceredeki i. seçenek: önce gerçek düğme
	var ad := String(Hud.last_options[i]["label"]) if Hud.last_options.size() > i else "?"
	for b in Hud.dialog_layer.find_children("*", "Button", true, false):
		if ad in String(b.text) and not b.is_queued_for_deletion():
			print("DV dugme: ", ad)
			b.pressed.emit()
			return
	print("DV dugme dugum degil, dogrudan: ", ad)
	Hud.close_dialog()
	(Hud.last_options[i]["cb"] as Callable).call()
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "skin": Color(0.95, 0.8, 0.7), "village": "kumo", "element": "katon", "hair_style": "s1", "hair": Color(0.2, 0.13, 0.08), "top": Color(0.3, 0.3, 0.5), "bottom": Color(0.2, 0.2, 0.25), "eyes": Color(0.3, 0.2, 0.1), "eye": Color(0.3, 0.2, 0.1)}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(2.5)
	Hud.close_dialog()
	pl.max_hp = 1e6
	pl.hp = 1e6
	if OS.get_environment("KISIM") == "canavar":
		await _canavar(pl)
	else:
		await _davet(pl)
	print("DV BITTI")
	get_tree().quit()
func _davet(pl) -> void:
	var WA = WorldAkatsuki
	WA.D()["leader"] = "player"
	print("DV lider=", WA.player_leads(), " kacak=", Orgs.is_rogue())
	var AR = load("res://scripts/core/aka_recruit.gd")
	for tur in ["gizli_uzak"]:
		WA.D()["leader"] = "player"
		var cs: Array = WA.ring_candidates()
		var p: Dictionary = cs[randi() % mini(6, cs.size())]
		AR._place(p)
		var s: Dictionary = AR.D()
		var at: Vector3 = pl.global_position + pl.face_dir() * 6.0
		var mp: Vector2 = Game.to_map(at)
		s["mp"] = [mp.x, mp.y]
		s["mode"] = "self"
		for _j in 12:
			await _w(0.25)
			if AR.node != null: break
		var n = AR.node
		if n == null:
			print("DV %s dugum yok lider=%s" % [tur, WA.D()["leader"]])
			continue
		pl.global_position = n.global_position + Vector3(1.8, 0.1, 0)
		pl.set("fight_until", 0.0)
		pass
		if tur == "henge": Buffs.add("henge", 60.0, {})
		if tur == "tutuklu": LazyFx.g("Capture").phase = "transport"
		await _w(0.4)
		Hud.konus(n)
		await _w(0.5)
		_bas(0)
		await _w(0.5)
		_bas(0)
		var h0: float = pl.hp
		var iz := []
		for i in 40:
			await _w(0.25)
			if i == 3: pl.global_position += Vector3(9, 0, 0)
			if i == 5: Buffs.add("t_gizli", 60.0, {"stealth": 1.0})
			if not is_instance_valid(n):
				iz.append("YOK OLDU lider=%s sol=%.0f" % [WA.D()["leader"], AR.fight_left])
				break
			if i % 4 == 0:
				iz.append("%s/%s/%.0f" % [n.state, "hedef" if n.target == pl else "YOK", n.global_position.distance_to(pl.global_position)])
		print("DV %s konusma=%s dusman=%s hasar=%.0f can=%s %s" % [tur, Hud.in_talk(), Combat.hostile(n, pl) if is_instance_valid(n) else "-", h0 - pl.hp, "%.2f" % (n.hp / n.max_hp) if is_instance_valid(n) else "-", iz])
		Buffs.active.clear()
		if tur == "tutuklu": pass; LazyFx.g("Capture").phase = ""
		pl.max_hp = 1e6
		pl.hp = 1e6
		AR._drop()
		await _w(0.4)
func _canavar(pl) -> void:
	var BA = LazyFx.g("BijuuArts")
	var tb = TailedBeast.new()
	tb.setup("kurama") if tb.has_method("setup") else tb.set("id", "kurama")
	main.actors.add_child(tb)
	var o: Vector3 = pl.global_position
	for uz in [120.0, 300.0, 900.0, 1700.0]:
		tb.global_position = o + Vector3(uz, 0, 0)
		tb.set_physics_process(false)
		await _w(0.4)
		for key in ["chakra_kaina", "tako_ude"]:
			pl.global_position = o
			pl.velocity = Vector3.ZERO
			var h0: float = pl.hp
			BA.use(tb, "kurama", key, {"s": tb.height / 8.0, "dmg": 50.0, "from": tb.rig.mouth_pos(), "aim": o + Vector3.UP, "tgt": pl})
			var en := 0.0
			for i in 12:
				await _w(0.15)
				en = maxf(en, pl.global_position.distance_to(o))
			print("DV canavar boy=%.0f uzaklik=%.0f %s can=%.0f cekildi=%.0f m" % [tb.height, uz, key, h0 - pl.hp, en])
