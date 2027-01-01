extends Node
## Yalnız açılış süresi: ana menü hazır olunca süreyi yazar ve kapanır. KAYIT=<dosya>: hikâye yapılarının kalıcı kayıtlarını döker.
var main: Node


func _ready() -> void:
	await get_tree().process_frame
	print("ACILIS menü hazır: %.1f sn" % (Time.get_ticks_msec() / 1000.0))
	if OS.get_environment("KAYIT") != "":
		_dok(OS.get_environment("KAYIT"))
	get_tree().quit()


func _dok(yol: String) -> void:
	var l: Array = []
	for it in Interact.items:
		l.append("ETKI %s | %s | %s | %s | %s" % [it.get("kind", ""), it.get("room", ""), it.get("vid", ""), it.get("label", ""), (it["pos"] as Vector3).round()])
	var VL = load("res://scripts/world/village_life.gd")
	for k in VL.sites:
		for s in VL.sites[k]:
			l.append("YER %s | %s | %s" % [k, s.get("type", "?") if s is Dictionary else "?", (s["pos"] as Vector3).round() if s is Dictionary and s.get("pos") is Vector3 else "-"])
	for n in get_tree().get_nodes_in_group("kage_box"):
		l.append("LOCA %s | %s | %s | %s" % [n.get_meta("vid"), n.global_position, n.get_meta("seats"), n.get_meta("face")])
	for q in Lights.points:
		l.append("ISIK %s" % str(q))
	for d in get_tree().root.find_children("*", "CharacterBody3D", true, false):
		if d.get_script() != null and String((d.get_script() as Script).resource_path).ends_with("dummy.gd"):
			l.append("KUKLA %s" % (d as Node3D).global_position.round())
	l.append("SU %d" % Game.water_list.size())
	l.sort()
	FileAccess.open(yol, FileAccess.WRITE).store_string("\n".join(PackedStringArray(l)))
	var loca := {}
	for n in get_tree().get_nodes_in_group("kage_box"):
		var vid := String(n.get_meta("vid"))
		var ust: Node3D = n.get_parent()
		var o: Vector3 = ust.global_position
		var v: Dictionary = Game.village(vid)
		var m := Vector3(float(v["x"]), 0, -float(v["y"]))
		var st: Vector2 = LazyFx.g("BuildVillageStory")._sites(v)["stadium"]
		var tb := Vector3(st.x, Game.terrain_height(st.x, -st.y), -st.y)
		print("LOCAF %s fark=%s koltuk=%s" % [vid, n.global_position - tb, (n.get_meta("seats") as Array).map(func(q): return (q - tb) if q is Vector3 else q)])
		print("LOCA %s kök=%s köy=%s nokta=%s dönüş=%s koltuk=%s bak=%s" % [vid, o, m, n.global_position, n.global_rotation, n.get_meta("seats"), n.get_meta("face")])
	print("DUGUM ", Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
