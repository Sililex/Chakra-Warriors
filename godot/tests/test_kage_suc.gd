extends Node
## Kage'yi başka bir kaçak öldürünce suç oyuncuya kalmıyor mu + köyle kanlıyken hastane yerine dışarıda uyanma (2026-12-24)
var main: Node

func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout

func _dusman(ad: String, p: Vector3) -> Enemy:
	var e := Enemy.new()
	var a := Enemy.archetype("rogue", 1)
	a["name"] = ad
	e.setup(a)
	main.add_child(e)
	e.global_position = p
	e.set_physics_process(false)
	return e

func _durum() -> String:
	return "kacak=%s iliski=%s kan=%s kotu_un=%s" % [Orgs.is_rogue(), Kage.relation("konoha") if Kage.has_method("relation") else "?", Orgs.feud_on("konoha"), Game.profile.get("infamy", 0)]

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await _w(5.0)
	while main.loading != null:
		await _w(0.5)
	await _w(2.0)
	for k in 12:
		Hud.close_dialog()
		if Interiors.inst == null or Interiors.inst.inside == "":
			break
		await Interiors.inst.exit()
		await _w(1.0)
	var pl = Game.player
	var p0: Vector3 = pl.global_position
	print("KAGE basta ", _durum())
	for sira in ["baskasi", "oyuncu"]:
		var k := _dusman("Deneme Kage", p0 + Vector3(6, 0, 0))
		var r := _dusman("Deneme Kacak", p0 + Vector3(9, 0, 0))
		await _w(0.6)
		k.set_meta("kage_of", "konoha")
		k.set_meta("village_guard", "konoha")
		var vuran = r if sira == "baskasi" else pl
		if sira == "baskasi":   # oyuncu da yakında ve daha önce bir kez vurmuş: yine de son darbe ötekinin
			k.take_hit({"dmg": 5.0, "attacker": pl, "kind": "light", "dir": Vector3.RIGHT})
			await _w(0.5)
		for i in 60:
			if not is_instance_valid(k) or k.is_dead():
				break
			k.take_hit({"dmg": k.max_hp * 0.4, "attacker": vuran, "kind": "heavy", "element": "katon", "dir": Vector3.RIGHT})
			await _w(0.4)
		await _w(1.5)
		print("KAGE %s vurdu: oldu=%s %s" % [sira, not is_instance_valid(k) or k.is_dead(), _durum()])
		if is_instance_valid(r):
			r.queue_free()
		Hud.close_dialog()
	var hst: Vector3 = Progress._hospital_pos()
	var dis: Vector3 = Progress._sur_disi(Progress.home())
	var v := Game.village("konoha")
	print("KAGE dusman_koy=%s hastane=%s disari=%s merkeze=%.0f yaricap=%.0f" % [Progress._koy_dusman("konoha"), hst, dis, Game.to_map(dis).distance_to(Vector2(v["x"], v["y"])), float(v["r"])])
	pl.hp = 1.0
	pl.take_hit({"dmg": 1.0e7, "attacker": null, "kind": "heavy", "element": "katon"})
	for i in 40:
		await _w(0.5)
		if not pl.is_dead() and pl.hp > 1.0:
			break
	await _w(1.0)
	var u: Vector3 = pl.global_position
	print("KAGE uyandi oldu=%s can=%.0f yer=%s hastaneye=%.0f m disariya=%.0f m" % [pl.is_dead(), pl.hp, u, u.distance_to(hst), u.distance_to(dis)])
	print("KAGE BITTI")
	get_tree().quit()
