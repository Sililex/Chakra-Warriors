extends Node
## Bozuk konumlu kayıt yüklenince donma: YER = dev | sonsuz | nan | null
var main: Node

func _ready() -> void:
	await get_tree().process_frame
	print("SO json nan/inf: ", JSON.stringify({"a": NAN, "b": INF, "c": -INF}), " temiz: ", Game._json_clean(JSON.stringify({"a": NAN, "b": INF})))
	print("SO klasor ", Game.save_dir())
	if not "test_kayitlar" in Game.save_dir():
		get_tree().quit()
		return
	var ne := OS.get_environment("YER")
	var pos = {"dev": [3.1e17, 12.0, -8.0e16], "sonsuz": [INF, 0.0, INF], "nan": [NAN, NAN, NAN], "null": [null, null, null], "orta": [250000.0, 5.0, -90000.0]}[ne]
	var pr := {"slot": 95, "name": "Bozuk", "clan": "none", "village": "konoha", "rank": 1, "look": CharacterModel.default_look(), "world_ver": Game.WORLD_VERSION, "pos": pos, "learned": [], "slots": [], "elements": ["katon"], "flags": {}, "level": 1, "visited": [], "ryo": 100, "mastery": {}, "inventory": {}, "gear": [], "equip": {}}
	print("SO yazildi ", Game._write_save(Game.save_path(95), JSON.stringify(pr)))
	var son = Game._slot_data(95)
	print("SO okunan pos ", son.get("pos") if son is Dictionary else son)
	var t0 := Time.get_ticks_msec()
	main.load_slot(95)
	await get_tree().create_timer(1.0).timeout
	while main.loading != null and Time.get_ticks_msec() - t0 < 40000:
		await get_tree().create_timer(1.0).timeout
	print("SO %s yukleme bitti %s, %d sn, yer %s" % [ne, main.loading == null, (Time.get_ticks_msec() - t0) / 1000, Game.player.global_position if Game.player else null])
	if main.loading == null and Game.player:   # oyunda konum bozulursa
		await get_tree().create_timer(2.0).timeout
		var once: Vector3 = Game.player.global_position
		Game.player.global_position = Vector3(4.0e16, 0, 3.0e15)
		await get_tree().create_timer(1.0).timeout
		print("SO bozulan konum toparlandi: once %s sonra %s kayit %s" % [once, Game.player.global_position, Game._save_pos()])
		Game.player.velocity = Vector3(NAN, 0, 0)
		await get_tree().create_timer(1.0).timeout
		print("SO nan hiz sonra %s hiz %s" % [Game.player.global_position, Game.player.velocity])
	if main.loading == null and Game.player:
		var pl = Game.player
		var M = LazyFx.g("Mastery")
		for i in 6:
			if Interiors.inst.inside != "":
				await Interiors.inst.exit()
			await get_tree().create_timer(1.0).timeout
		# dayanıklılık: can barının dörtte biri kadar hasar, sonra blok
		var e0: float = M.get_v(Game.profile, "dayaniklilik")
		pl.hp = pl.max_hp
		pl.take_hit({"dmg": pl.max_hp * 0.25, "kind": "light", "dir": Vector3.FORWARD, "melee": true})
		print("SO dayaniklilik hasar %.0f/%.0f kazanc %.3f" % [pl.max_hp - pl.hp, pl.max_hp, M.get_v(Game.profile, "dayaniklilik") - e0])
		# Ctrl ayarı: ormanda dal hedefi
		var dal = pl.dal
		for q in [Vector3(436, 0, 2360), Vector3(490, 0, 2330), Vector3(380, 0, 2275), Vector3(330, 0, 2400)]:
			pl.respawn(Vector3(q.x, Game.ground_height(q.x, q.z) + 1.0, q.z))
			await get_tree().create_timer(5.0).timeout
			pl.chakra = pl.max_chakra
			Game.settings["dal_atlama"] = true
			var ac = dal._bul()
			Game.settings["dal_atlama"] = false
			var ka = dal._bul()
			print("SO ctrl acik hedef %s | kapali hedef %s bas %s" % [not ac.is_empty(), not ka.is_empty(), dal.bas()])
			Game.settings["dal_atlama"] = true
			if not ac.is_empty():
				break
	if "test_kayitlar" in Game.save_dir():
		for u in ["", ".bak"]:
			DirAccess.remove_absolute(Game.save_path(95) + u)
	get_tree().quit()
