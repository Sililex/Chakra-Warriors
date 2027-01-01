extends Node
## Discord etkinliği: _tmp/fake_discord.py sahte hattına bağlanır (kullanıcının gerçek Discord'una dokunmaz)
var main

func say(d: Node, tag: String, sec: float) -> void:
	await get_tree().create_timer(sec).timeout
	print("DC ", tag, " status=", d.status, " sent=", d._sent)

func _ready() -> void:
	var real = load("res://scripts/core/discord_presence.gd").new()   # gerçek Discord: geçersiz kimlik reddedilmeli, etkinlik gitmez
	real.app_id = "0"
	main.add_child(real)
	var d = load("res://scripts/core/discord_presence.gd").new()
	d.app_id = "123"
	d.pipe_base = "\\\\.\\pipe\\cw-discord-test-"
	main.add_child(d)
	await say(d, "menu", 1.5)
	print("DC gercek hat: ", real.status)
	real.queue_free()
	Game.profile = Progress.new_profile({"slot": 9, "name": "Şimşek Ren", "gender": "m", "clan": "none", "element": "katon", "village": "konoha"})
	await main._begin_game(Progress.home_spawn())
	await say(d, "oyun", 5.5)
	Game.player.fight_until = Game.now() + 20.0
	Lang.apply("en")
	await say(d, "en dovus", 5.5)
	Lang.apply("tr")
	Game.settings["discord"] = false
	await say(d, "kapali", 0.6)
	Game.settings["discord"] = true
	await say(d, "yeniden acik", 1.5)
	d.queue_free()
	await get_tree().create_timer(0.3).timeout
	get_tree().quit()
