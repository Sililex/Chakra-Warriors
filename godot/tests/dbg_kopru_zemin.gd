extends Node
## Bütün yol köprülerinin uçlarında oyunun gerçek zemini: _tmp/kopru/uclar.json -> uclar_oyun.json (plan/kopru_uc.py denetimi)
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	var l: Array = JSON.parse_string(FileAccess.get_file_as_string("res://../_tmp/kopru/uclar.json"))
	for k in l:
		for u in k["u"]:
			u.append(snappedf(Game.terrain_height(u[0], u[1]), 0.01))
	var f := FileAccess.open("res://../_tmp/kopru/uclar_oyun.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(l))
	f.close()
	print("KOPRU zemin yazildi ", l.size())
	get_tree().quit()
