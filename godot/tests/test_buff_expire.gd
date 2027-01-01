extends Node
## Süresi dolan dönüşüm (henge) hata vermeden kapanır; aynı karede biten diğer etkiler de biter, bedelleri bir kez çağrılır.
var main: Node


func _ready() -> void:
	await get_tree().process_frame
	if not main.get("_ts_warm"):
		main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "s2", "hair": Color(0.1, 0.1, 0.12), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.9, 0.75, 0.62), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.2)}
		main._start_new_game()
		await get_tree().create_timer(4.0).timeout
	get_tree().set_meta("ts_sicak", true)
	get_tree().paused = false
	var n := [0]
	var bad := 0
	Buffs.active.clear()
	Buffs.active["henge"] = {"t": 0.01, "mods": {}}
	Buffs.active["sonra"] = {"t": 0.01, "mods": {"_on_end": func(): n[0] += 1}}
	Buffs.active["silen"] = {"t": 0.01, "mods": {"_on_end": func(): Buffs.remove("silinen")}}
	Buffs.active["silinen"] = {"t": 50.0, "mods": {}}
	Buffs._process(0.02)
	if not Buffs.active.is_empty():
		bad += 1
		print("KALAN ", Buffs.active.keys())
	if n[0] != 1:
		bad += 1
		print("BEDEL ", n[0])
	print("BUFF_EXPIRE hata=", bad)
	get_tree().quit()
