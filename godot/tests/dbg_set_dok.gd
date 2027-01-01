extends Node
## Bütün kıyafet kayıtlarının dökümü: ayakkabı türü, renkler, cinsiyet → _tmp/kiyafet_bl/setler_oyun.json
var main: Node


func _ready() -> void:
	var o := {}
	var ids: Array = Gear.SETS.keys() + Gear.STRIKER.SETS.keys() + load("res://scripts/core/village_wear.gd").SETS.keys()
	for sid in ids:
		var it: Dictionary = Gear.item(sid)
		var L: Dictionary = CharacterModel.default_look()
		Gear.preview_set_look(L, sid)
		var h := func(c): return Color(c).to_html(false) if c is Color else null
		o[sid] = {"ad": it.get("name"), "aciklama": it.get("desc"), "sex": it.get("sex", ""), "ayak": L.get("foot_style"), "desen": L.get("foot_pattern", 0), "sandal": h.call(L.get("sandal")), "wraps": h.call(L.get("wraps")),
			"pants_style": L.get("pants_style"), "kapali": it.get("feet", ""), "c1": h.call(it.get("c1")), "c2": h.call(it.get("c2")), "m": FileAccess.file_exists("res://data/el/t9_%s_m.res" % sid), "f": FileAccess.file_exists("res://data/el/t9_%s_f.res" % sid)}
	var f := FileAccess.open("D:/Naruto 3D Game/_tmp/kiyafet_bl/setler_oyun.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(o, " "))
	f.close()
	print("DOKUM ", o.size())
	get_tree().quit()
