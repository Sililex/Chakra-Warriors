extends Node
## Bacak ağırlığı (ayrı alet) + soy ağacı (yol çocuğa geçince). Bahçede.
var main: Node
var cam: Camera3D
const YOL := "res://../_tmp/agirlik/omori_"

func w(t: float) -> void:
	await get_tree().create_timer(t).timeout

func foto(ad: String) -> void:
	await w(0.35)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(YOL + ad + ".png")

func hiz(pl) -> float:
	return Buffs.mul("speed") if Buffs.has_method("mul") else -1.0

func giy(pr, id: String) -> void:
	var G = LazyFx.g("Gear")
	G.grant(pr, id, "set")
	G.apply_look(pr)

func yaz_soy(ad: String) -> void:
	for m in FamilyTab.members():
		print("SO   %s: %s = %s (satir %s)" % [ad, FamilyTab._name(m), m["rel"], m["gen"]])

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 97, "name": "Uchiha Hiroko", "gender": "f", "clan": "uchiha", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await w(3.0)
	while main.loading != null or Game.player == null:
		await w(0.5)
	var pl = Game.player
	var pr = Game.profile
	var OM = load("res://scripts/combat/omori.gd")
	Hud.close_dialog()
	pr["omori_ayri"] = true
	pr["ryo"] = 5000
	# --- kıyafet artık yavaşlatmıyor
	giy(pr, "set_goken")
	pl.rebuild_model()
	await w(0.6)
	print("SO goken giyili, agirlik yok: takili %s bufflar %s" % [OM.takili(pr), Buffs.active.keys() if "active" in Buffs else "?"])
	OM.toggle(pl)
	# --- satın al
	Hud._buy("omori", "Silah Dükkânı", ["kunai", "omori", "makibishi"])
	print("SO alindi: envanter %s ryo %s" % [pr["inventory"].get("omori"), pr["ryo"]])
	await foto("dukkan")
	Hud._buy("omori", "Silah Dükkânı", ["kunai", "omori", "makibishi"])
	print("SO ikinci kez: envanter %s ryo %s" % [pr["inventory"].get("omori"), pr["ryo"]])
	main.resume() if main.has_method("resume") else null
	Hud.close_dialog()
	OM.kusan(true)
	Menus._inv_sel = "omori"
	Menus.ninja_menu(main, "inv")
	await foto("envanter")
	main.resume()
	await w(0.5)
	cam = Camera3D.new(); cam.fov = 40.0; main.add_child(cam)
	var hud_ = Hud
	hud_.visible = false
	for id in ["set_goken", "set_jonin", "set_samurai", "set_akatsuki", "set_heimin_f"]:
		giy(pr, id)
		pl.rebuild_model()
		await w(0.9)
		var f: Vector3 = pl.face_dir()
		var h: Vector3 = pl.global_position + Vector3.UP * 0.42
		for q in [["on", f], ["yan", f.rotated(Vector3.UP, PI * 0.5)], ["arka", -f.rotated(Vector3.UP, 0.4)]]:
			cam.global_position = h + (q[1] as Vector3) * 1.9 + Vector3.UP * 0.25
			cam.look_at(h)
			cam.make_current()
			await foto("%s_%s" % [id, q[0]])
		print("SO kiyafet ", pr["look"].get("set_id"))
	hud_.visible = true
	print("SO takiliyken bufflar %s" % [Buffs.active.keys() if "active" in Buffs else "?"])
	# --- idman
	if not pr.has("mastery"):
		pr["mastery"] = {}
	var d0 := float(pr["mastery"].get("dayaniklilik", 0.0))
	pl.combat.set_process(true)
	for i in 60:
		pl.global_position += pl.face_dir() * 1.0
		Progress._weights_tick()
		await get_tree().process_frame
	print("SO 60 m kosu dayaniklilik +%.3f yerde %s" % [float(pr["mastery"].get("dayaniklilik", 0.0)) - d0, pl.grounded])
	# --- P
	OM.toggle(pl)
	await w(1.2)
	cam.global_position = pl.global_position + pl.face_dir() * 1.8 + Vector3.UP * 1.3
	cam.look_at(pl.global_position + Vector3.UP * 0.1)
	await foto("yerde")
	print("SO P: yerde %s gorunen %s buff %s" % [OM.is_off(pl), pl.model.get_meta("omori_n").map(func(n): return n.visible), Buffs.active.keys() if "active" in Buffs else "?"])
	pl.rebuild_model()
	await w(0.5)
	print("SO yerdeyken model yenilendi: gorunen %s" % [pl.model.get_meta("omori_n").map(func(n): return n.visible)])
	OM.toggle(pl)
	await w(1.2)
	print("SO P tekrar: yerde %s gorunen %s" % [OM.is_off(pl), pl.model.get_meta("omori_n").map(func(n): return n.visible)])
	# --- eski kayıt
	for q in [["set_goken", "set_goken"], ["set_goken", "set_jonin"], ["set_jonin", "set_jonin"]]:
		var e := {"gear": [{"uid": 1, "id": q[0]}, {"uid": 2, "id": q[1]}], "equip": {"set": 2}, "inventory": {}}
		OM.eski_kayit(e)
		print("SO eski kayit sahip %s giyen %s: omori %s takili %s" % [q[0], q[1], e["inventory"].get("omori", 0), e.get("omori_takili", false)])
	# --- soy ağacı: eş + 3 çocuk (biri evde), yol birine geçer
	cam.queue_free()
	var F = LazyFx.g("Friends")
	var lk: Dictionary = pr["look"].duplicate()
	var es: String = F._make_friend("Kurama Midori", "", lk, 90, "Eşin")
	pr["spouse"] = es
	pr["children"] = []
	var simdi := Time.get_unix_time_from_system()
	for q in [["Uchiha Kayoko", "f", 1.0], ["Uchiha Reina", "f", 1.0], ["Uchiha Shin", "m", 0.6]]:
		pr["children"].append({"name": q[0], "gender": q[1], "clans": ["uchiha"], "born": simdi - F.CHILD_GROW * float(q[2])})
		LazyFx.g("KidLife").kid_id(pr["children"][-1])
		LazyFx.g("KidLife").ensure(pr["children"][-1])
	main.find_child("Friends", true, false).graduation()
	await w(1.0)
	Hud.close_dialog()
	yaz_soy("once")
	Menus.ninja_menu(main, "family")
	await w(2.5)
	await foto("soy_once")
	main.resume()
	var vr := ""
	for id in F.all():
		if String(F.all()[id]["name"]) == "Uchiha Reina":
			vr = id
	LazyFx.g("Legacy").inherit(vr)
	yaz_soy("miras")
	Menus.ninja_menu(main, "family")
	await w(2.5)
	await foto("soy_miras")
	print("SO bitti")
	get_tree().quit()
