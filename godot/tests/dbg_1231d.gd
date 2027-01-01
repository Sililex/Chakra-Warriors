extends Node
## 2026-12-31: kanatlı mühür uçuşu, birlikte açılan modlar, Ironman hayat dökümü (BOLUM=kanat|mod|npc|son)
var main: Node
var MD
func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout
func _shot(n: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("../_tmp/liste30/d31_%s.jpg" % n, 0.88)
func _bas(act: String, s := 0.06) -> void:
	for pr in [true, false]:
		var ev := InputEventAction.new()
		ev.action = act
		ev.pressed = pr
		Input.parse_input_event(ev)
		if pr: await _w(s)
func _kam(pl, uz := 4.2) -> void:
	pl.set("pitch", -0.1)
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var B := OS.get_environment("BOLUM")
	await get_tree().process_frame
	MD = LazyFx.g("Modes")
	main.creator_state = {"slot": 96, "name": "Test Uchiha", "gender": "m", "clan": "none", "element": "raiton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.1, 0.1), "ironman": true}
	main._start_new_game()
	await _w(2.0)
	while main.loading != null or main.player == null or Game.profile.is_empty(): await _w(0.3)
	await _w(1.0)
	Hud.close_dialog()
	if Interiors.inst.inside != "": await Interiors.inst.exit()
	await _w(0.8)
	var pl = main.player
	if not Game.profile.has("mastery"): Game.profile["mastery"] = {}
	for k in Mastery.KEYS: Game.profile["mastery"][k] = 260.0
	Mastery.refresh_level(Game.profile)
	pl.apply_profile_stats()
	pl.chakra = pl.max_chakra
	for q in B.split(","):
		await call("_b_" + q, pl)
		if q != "son":
			pl.hp = pl.max_hp
			await _w(0.5)
	print("SO BITTI")
	Game.profile = {}
	Game.delete_slot(96)
	get_tree().quit()
func _yuk(pl) -> float: return pl.global_position.y - Game.ground_height(pl.global_position.x, pl.global_position.z)
func _b_kanat(pl) -> void:
	Game.profile["learned"].append("juin_ni_no_dankai")
	LazyFx.g("JuinGorunum").oyuncu_sec("kanat")
	var pj = LazyFx.g("PathJutsu").get_pinst()
	pj.p_juin_ni_no_dankai(pl, null) if pj.has_method("p_juin_ni_no_dankai") else LazyFx.g("YilanYoluV2B").juin_ni_no_dankai(pj, pl, null)
	await _w(4.0)
	print("SO acilinca ucuyor=%s yukseklik=%.2f juin2=%s yerde=%s" % [pl.is_flying(), _yuk(pl), Buffs.has("juin2"), pl.grounded])
	await _shot("kanat_yerde")
	await _bas("jump", 0.05)
	await _w(0.25)
	print("SO tek space ucuyor=%s yuk=%.2f" % [pl.is_flying(), _yuk(pl)])
	await _bas("jump", 1.0)
	print("SO havada space ucuyor=%s yuk=%.2f" % [pl.is_flying(), _yuk(pl)])
	await _shot("kanat_ucus")
	await _bas("leap", 2.5)
	await _w(0.8)
	print("SO ctrl sonrasi ucuyor=%s yuk=%.2f yerde=%s klip=%s" % [pl.is_flying(), _yuk(pl), pl.grounded, pl.model.current])
	await _shot("kanat_inis")
	await _bas("jump", 0.05)
	await _w(0.25)
	await _bas("jump", 0.5)
	print("SO yeniden ucuyor=%s" % pl.is_flying())
	Buffs.remove("juin2")
	await _w(2.5)
	print("SO bitince ucuyor=%s yerde=%s" % [pl.is_flying(), pl.grounded])
func _ac(pl, id: String) -> void:
	pl.chakra = pl.max_chakra
	if MD._close_others(id):
		Jutsu.execute(pl, id, null)
	await _w(2.4)
	print("SO %-22s acik=%s  gorunus=%s tarz=%s" % [id, MD.acik(), LazyFx.g("ModGorunum").hepsi(pl).map(func(n): return n.tur + ("-" if n._bitti else "")), MD.player_style()])
func _b_mod(pl) -> void:
	for a in MD.SIRA:   # tablo iki yönlü mü
		for b in MD.SIRA:
			if MD.uyar(a, b) != MD.uyar(b, a): print("SO TEK YONLU ", a, " ", b)
	for id in ["raiton_armor", "rikudo_sennin_modo", "yoton_chakura_modo", "raiton_chakura_modo", "tenseigan_chakura_modo", "sennin_modo", "cho_modo", "doton_iwa_no_yoroi"]:
		await _ac(pl, id)
		if id in ["rikudo_sennin_modo", "yoton_chakura_modo", "sennin_modo", "cho_modo"]: await _shot("mod_" + id)
	pl.chakra = pl.max_chakra * 0.6
	var c0: float = pl.chakra
	await _w(1.0)
	print("SO hile=%s"%Cheats.on("nomodecost"))
	print("SO 1 sn chakra bedeli %.1f (azami %.0f) mod=%d" % [c0 - pl.chakra, pl.max_chakra, pl.combat.modes.active_modes()])
	pl.chakra = 1.0
	await _w(1.5)
	print("SO chakra bitti acik=%s gorunus=%d giysi gorunur=%d" % [MD.acik(), LazyFx.g("ModGorunum").hepsi(pl).size(), pl.model.skel.get_children().filter(func(n): return n is MeshInstance3D and n.visible).size()])
	await _w(1.0)
	await _shot("mod_kapali")
func _b_npc(pl) -> void:
	var a = Enemy.archetype("rogue", 0)
	a["respawn"] = false
	var e = Enemy.new()
	e.setup(a)
	get_tree().current_scene.add_child(e)
	e.global_position = pl.global_position + Vector3(9, 0.5, 0)
	e.max_chakra = 500.0; e.chakra = 500.0
	await _w(0.6)
	Jutsu.execute(e, "raiton_armor", pl)
	await _w(1.5)
	print("SO npc acik=%s sennin=%s tenseigan=%s sanmai=%s" % [MD.npc_acik(e), MD.npc_uyar(e, "sennin_modo"), MD.npc_uyar(e, "tenseigan_chakura_modo"), MD.npc_uyar(e, "sanmai_no_shinka")])
	Jutsu.execute(e, "sennin_modo", pl)
	await _w(1.5)
	var c0: float = e.chakra
	await _w(1.0)
	print("SO npc acik=%s bedel=%.1f katman=%d" % [MD.npc_acik(e), c0 - e.chakra, LazyFx.g("ModGorunum").hepsi(e).size()])
	MD.npc_kapat(e, "biju")
	await _w(1.2)
	print("SO npc tam donusum sonrasi acik=%s katman=%d" % [MD.npc_acik(e), LazyFx.g("ModGorunum").hepsi(e).size()])
func _b_son(pl) -> void:
	Game.profile["oynama_s"] = 45296.0
	Game.profile["stats"] = {"kills": 412, "bingo_caught": 7}
	Game.profile["missions_done"] = {"D": 14, "C": 22, "B": 17, "A": 9, "S": 3}
	Game.profile["jcast"] = {"gokakyu": 214, "chidori": 131, "raiton_armor": 56}
	Game.profile["ist"] = {"verdi": 1284530.0, "yedi": 239110.0, "en_sert": 4210.0, "rakip_ad": "Deidara", "rakip_guc": 214, "akatsuki": 3.0, "kage": 1.0, "yol": 184230.0, "kazanc": 98450.0, "harcama": 71200.0, "gorev_kotu": 4.0, "koyler": {"konoha": true, "suna": true, "kiri": true}}
	for t in ["Chūnin oldum.", "Mangekyō Sharingan'ım uyandı."]: LazyFx.g("Journal").add(t, "milestone")
	var a = Enemy.archetype("rogue", 0)
	a["respawn"] = false
	var e = Enemy.new()
	e.setup(a)
	get_tree().current_scene.add_child(e)
	e.global_position = pl.global_position + Vector3(2, 0.3, 0)
	await _w(0.5)
	pl.take_hit({"dmg": 1e5, "attacker": e, "melee": true, "kind": "heavy", "sure": true})
	if pl.hp > 0.0:
		pl.take_hit({"dmg": 1e6, "attacker": e, "melee": true, "kind": "heavy", "sure": true, "true": true})
	print("SO can ", pl.hp)
	if pl.hp > 0.0:
		pl.hp = 0.0
		Progress.on_player_died()
	for i in 40:
		await _w(0.5)
		if main.player == null: break
	await _w(3.5)
	var s = get_tree().root.get_children().filter(func(n): return n is CanvasLayer and n.get("_o") != null)
	print("SO menude=%s ekran=%d kayit var=%s" % [main.player == null, s.size(), FileAccess.file_exists(Game.save_dir().path_join("kayit_96.json"))])
	await _shot("son_" + (OS.get_environment("DIL") if OS.get_environment("DIL") != "" else "tr"))
	Lang.apply("en")
	LazyFx.g("SonEkran").ac(s[0]._o if not s.is_empty() else {})
	await _w(1.5)
	await _shot("son_en_etiket")
	Lang.apply("tr")
	get_tree().root.get_children().filter(func(n): return n is CanvasLayer and n.get("_o") != null).back().queue_free()
	await _w(0.2)
	var ev := InputEventKey.new()
	ev.keycode = KEY_ESCAPE
	ev.pressed = true
	Input.parse_input_event(ev)
	await _w(0.5)
	print("SO kapandi=%s" % [get_tree().root.get_children().filter(func(n): return n is CanvasLayer and n.get("_o") != null).is_empty()])
