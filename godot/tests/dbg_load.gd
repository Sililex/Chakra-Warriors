extends Node
## Açılış süresi: Konoha kurulum adımları (KBT satırları) ve toplam
var main: Node


func _ready() -> void:
	var t0 := Time.get_ticks_msec()
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2), "age": "adult"}
	main._start_new_game()
	while main.get("loading") != null:
		await get_tree().create_timer(0.5).timeout
	print("LT oyun açıldı ", Time.get_ticks_msec() - t0, " ms (motor açılışından ", Time.get_ticks_msec(), " ms)")
	get_tree().quit()
