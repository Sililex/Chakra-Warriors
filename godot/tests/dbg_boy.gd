extends Node
## Boy sırası: kuyruklular ve dev çağrılar yan yana, aynı uzaklıktan; önde insan boyu
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _shot(n: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/boy_%s.png" % n)
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "uzumaki", "village": "konoha", "element": "katon", "hair_style": "diken", "hair": Color(0.9, 0.7, 0.2), "top": Color(0.9, 0.45, 0.1), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.4, 0.9), "age": "adult"}
	main._start_new_game()
	var pl: Player = main.player
	for q0 in 80:
		if main.loading == null and Interiors.inst.inside != "" and not Interiors.inst.busy: break
		await _w(0.25)
	await _w(1.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": Interiors.inst.abort()
	await _w(1.0)
	var vs = Game.village("suna")
	pl.respawn(Game.from_map(Vector2(vs["x"] + float(vs["r"]) + 400, vs["y"])))
	await _w(2.0)
	Hud.visible = false
	var o: Vector3 = pl.global_position + Vector3(0, 400, 0)   # havada boş sahne: arazi kapatmasın
	var cam := Camera3D.new(); main.add_child(cam); cam.fov = 40.0; cam.far = 9000.0
	var BM = LazyFx.g("BeastModels")
	var x := 0.0
	var all: Array = []
	for id in ["shukaku", "matatabi", "isobu", "son_goku", "kokuo", "saiken", "chomei", "gyuki", "kurama"]:
		var r = BM.build(id, float(BM.INFO[id]["height"]))
		main.add_child(r)
		var h: float = r.height_m
		x += h * 0.75
		r.global_position = o + Vector3(x, 0, 0); r.rotation.y = PI
		x += h * 0.75
		all.append(r)
	await _w(1.0)
	cam.global_position = o + Vector3(x * 0.5, 70, x * 0.78); cam.look_at(o + Vector3(x * 0.5, 45, 0)); cam.make_current()
	await _w(1.0)
	cam.make_current()
	await _shot("kuyruklu")
	for r in all: r.queue_free()
	x = 0.0
	var root := Node3D.new(); main.add_child(root)
	for cn in Contracts.DEFS:
		for ti in Contracts.DEFS[cn]["tiers"]:
			var d: Dictionary = Contracts.DEFS[cn]["tiers"][ti]
			if float(d["h"]) < 2.0: continue
			var out: Dictionary = SummonModels.build(d["model"], float(d["h"]), float(d.get("len", 0.0)))
			var n: Node3D = out["root"]
			root.add_child(n)
			var w := maxf(float(d["h"]), float(d.get("len", 0.0)) * 0.6)
			x += w * 0.6
			n.global_position = o + Vector3(x, 0, 0); n.rotation.y = PI
			x += w * 0.6
			print("MK %s h=%.1f len=%.1f" % [d["name"], d["h"], d.get("len", 0.0)])
	cam.global_position = o + Vector3(x * 0.5, 35, x * 0.78); cam.look_at(o + Vector3(x * 0.5, 14, 0))
	await _w(1.5)
	cam.make_current()
	await _shot("cagri")
	print("MF BITTI")
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
