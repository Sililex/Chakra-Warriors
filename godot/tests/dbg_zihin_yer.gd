extends Node
## Kurama ile zihin dövüşü: nefret yenilince arenaya geçiş; kaçınma, Uçan Yıldırım kombosu, hızlı adım ve gerçek dövüş oyuncuyu aşağıdaki dünyaya düşürmez
var main: Node
var pl
var alt := 1e9
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _process(_d: float) -> void:
	if pl != null and TailedBeasts.mind != null and TailedBeasts.mind.has_meta("arrived"):
		alt = minf(alt, pl.global_position.y)
func bak(ad: String, mb) -> void:
	await _w(0.4)
	print("ZIH %s %s: en alcak y %.0f, asama %d, canavar %s, zihin %s" % ["OK" if alt > 6990.0 and TailedBeasts.mind != null and is_instance_valid(mb) and is_instance_valid(mb.beast) else "HATA", ad, alt, mb.stage if is_instance_valid(mb) else -1, is_instance_valid(mb) and is_instance_valid(mb.beast), TailedBeasts.mind != null])
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	await main._start_new_game()
	await _w(1.0)
	Hud.close_dialog()
	for i in 40:
		if Interiors.inst.inside == "" and not Interiors.inst.busy:
			break
		if not Interiors.inst.busy:
			Interiors.inst.exit()
		await _w(0.3)
	pl = main.player
	var pr = Game.profile
	pr["mastery"] = {"chakra": 100.0, "dayaniklilik": 100.0, "hiz": 100.0, "ninjutsu": 100.0, "taijutsu": 100.0, "genjutsu": 50.0}
	Mastery.refresh_level(pr)
	TailedBeasts.make_jinchuriki("kurama", true)
	await _w(0.5)
	TailedBeasts.enter_mindscape()
	await _w(2.0)
	var mb = load("res://scripts/world/mind_battle.gd").new()
	TailedBeasts.mind.add_child(mb)
	mb.start("kurama", TailedBeasts.mind)
	pl.max_hp = 9000.0
	pl.hp = 9000.0
	await _w(1.5)
	alt = 1e9
	mb.dark.hp = mb.dark.max_hp * 0.03
	await _w(1.0)
	await bak("gecis", mb)
	await _w(4.0)
	await bak("4 sn bekleme", mb)
	var K = load("res://scripts/combat/keyed_combos.gd")
	var b = mb.beast
	K._hira_hop(pl, pl.global_position + Vector3(6, 0, 0), b)
	await bak("Ucan Yildirim kombosu", mb)
	pl.set_meta("mikiri_n", 3)
	pl.set_meta("mikiri_until", Game.now() + 30.0)
	LazyFx.g("NamikazeV2").sicra(PathJutsu.get_pinst(), pl, pl.global_position + Vector3(-6, 0, 0), b)
	await bak("isaret sicramasi", mb)
	for j in ["hiraishin_kunai", "hiraishin_no_jutsu", "raiko", "jikukan_shinsoku", "kiiroi_senko"]:
		if Data.jutsu.has(j):
			Jutsu.execute(pl, j, b)
			await _w(1.6)
			await bak(j, mb)
	pr["learned"].append("hiraishin_kunai")
	Gear.grant(pr, "hiraishin_kunai")
	for i in 14:
		Input.action_press("attack")
		await _w(0.06)
		Input.action_release("attack")
		await _w(0.24)
	Input.action_press("leap")
	await _w(0.1)
	Input.action_release("leap")
	await _w(1.6)
	await bak("yumruk + Ctrl", mb)
	get_viewport().get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://").path_join("../_tmp/zihin.jpg"), 0.9)
	# yerde davranış aynı mı
	print("ZIH %s yerde ayak yeri arazi ile ayni" % ["OK" if is_equal_approx(Game.ayak_yeri(Vector3(-300, Game.ground_height(-300, 200) + 3, 200)), Game.ground_height(-300, 200)) else "HATA"])
	print("ZIH BITTI")
	get_tree().quit()
