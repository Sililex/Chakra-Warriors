extends Node
var main
## Uzumaki teknikleri hangi dala gidiyor + yarım çeviri
func _ready() -> void:
	await get_tree().process_frame
	var M = LazyFx.g("Mastery")
	for id in Data.jutsu:
		if not Data.jutsu[id] is Dictionary: continue
		var j: Dictionary = Data.jutsu[id]
		if String(j.get("clan", "")) == "uzumaki":
			print("KAN ", j["name"], " | ", j.get("category"), " -> ", M.branch_of(j))
	Lang.apply("en")
	for id in LazyFx.g("Modes").NAMES:
		print("KAN2 ", Lang.t("%s kapandı." % LazyFx.g("Modes").name_of(id)))
	get_tree().quit()
