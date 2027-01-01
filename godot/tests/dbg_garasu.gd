extends Node
## Suna-Garasu (tek kuyruklu chakra modu): görünüş, gerilme, vuruş, dikenler, ıslanma; sayılar + görüntü
const SunaGarasu = preload("res://scripts/combat/suna_garasu.gd")
var main: Node
var cc: Camera3D
func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _tus(b: bool) -> void:
	var e := InputEventAction.new()
	e.action = "attack"
	e.pressed = b
	Input.parse_input_event(e)
func _kam(pl, az: float, uz: float, y: float, by: float, ileri := 0.0) -> void:
	var f: Vector3 = pl.face_dir().rotated(Vector3.UP, deg_to_rad(az))
	var o: Vector3 = pl.global_position + pl.face_dir() * ileri
	cc.global_position = o + f * uz + Vector3.UP * y
	cc.look_at(o + Vector3.UP * by)
func _ready() -> void:
	await get_tree().process_frame
	main.shot_dir = "D:/Naruto 3D Game/_tmp/mod/oyun"
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "village": "suna", "element": "fuuton", "hair_style": "s1", "hair": Color(0.2, 0.13, 0.08), "top": Color(0.3, 0.3, 0.35), "pants": Color(0.2, 0.2, 0.22), "skin": Color(0.95, 0.8, 0.68), "eye": Color(0.3, 0.3, 0.3)}
	main._start_new_game()
	var pl = main.player
	pl.respawn(Game.TEST_BAHCE)
	await _w(2.5)
	Hud.close_dialog()
	Hud.show_game_hud(false)
	main.world.env.time_of_day = float(OS.get_environment("TOD")) if OS.get_environment("TOD") != "" else 16.5
	for n in main.world.find_children("*", "GeometryInstance3D", true, false):
		if n is MultiMeshInstance3D:
			n.visible = false
	pl.max_chakra = 500.0
	pl.chakra = 500.0
	Game.profile["jinchuriki"] = "shukaku"
	var BM = LazyFx.g("BijuModes")
	BM.start(1)
	cc = Camera3D.new()
	main.add_child(cc)
	cc.fov = 38.0
	cc.current = true
	await _w(3.0)
	var g = SunaGarasu.bul(pl)
	print("GR kuruldu=%s tier=%d melee=%.2f plaka=%s" % [g != null, BM.tier, Buffs.mod("melee"), str(SunaGarasu._plaka_onbellek.values().map(func(x): return x[1].surface_get_array_len(0) / 63 if x[1] != null else 0))])
	if g == null:
		get_tree().quit()
		return
	for q in [["on", 25.0, 4.2, 1.3, 1.0], ["yan", 80.0, 5.0, 1.2, 1.0], ["arka", 205.0, 4.6, 1.4, 1.0], ["yuz", 20.0, 1.5, 1.6, 1.5]]:
		_kam(pl, q[1], q[2], q[3], q[4])
		await _w(0.25)
		await main.shot("gr_" + q[0])
	_kam(pl, 62.0, 6.0, 1.4, 0.9, 0.6)
	var ck: float = pl.chakra
	_tus(true)
	await _w(1.5)
	await main.shot("gr_gerilme")
	print("GR gerilme evre=%d guc=%.2f eylem=%s" % [g.evre, g.guc, pl.combat.action])
	_tus(false)
	await _w(0.14)
	await main.shot("gr_inis")
	await _w(0.2)
	var carp_uc: Vector3 = pl.model.global_transform * g.uc
	carp_uc.y = Game.ground_height(carp_uc.x, carp_uc.z)
	await main.shot("gr_carpma")
	await _w(0.5)
	await main.shot("gr_diken")
	var D = SunaGarasu.Diken
	print("GR vuruş sonrası diken=%d chakra=%.1f evre=%d" % [D.hepsi.size(), ck - pl.chakra, g.evre])
	await _w(1.5)
	print("GR toplandı evre=%d eylem='%s'" % [g.evre, pl.combat.action])
	if D.hepsi.size() > 0:
		print("GR uç-diken farkı=%.2f m, ön yönle açı=%.0f derece" % [carp_uc.distance_to(D.hepsi[0].global_position), rad_to_deg(pl.face_dir().angle_to((D.hepsi[0].global_position - pl.global_position) * Vector3(1, 0, 1)))])
	var dk = D.hepsi[0] if D.hepsi.size() > 0 else null
	if dk != null:
		var hp0: float = pl.hp
		for i in 40:
			pl.global_position = dk.global_position + Vector3(sin(i * 0.4), 0, cos(i * 0.4)) * 0.5
			pl.velocity = Vector3(3, 0, 0)
			await get_tree().physics_frame
		print("GR kendi dikenine basınca can %.1f -> %.1f" % [hp0, pl.hp])
		if is_instance_valid(dk):
			WorldDamage.impact(dk.global_position, 1.0, {"dmg": 400.0, "kind": "heavy"})
		await _w(0.1)
		print("GR kırıldıktan sonra diken=%d" % D.hepsi.size())
	pl.apply_status("wet", 3.0)
	await _w(0.8)
	_kam(pl, 25.0, 4.2, 1.3, 1.0)
	await _w(0.1)
	await main.shot("gr_islak")
	print("GR ıslak catlak=%.2f melee=%.2f" % [g.catlak, Buffs.mod("melee")])
	await _w(6.0)
	print("GR kuru catlak=%.2f melee=%.2f" % [g.catlak, Buffs.mod("melee")])
	pl.max_hp = 1e6
	pl.hp = 1e6
	var ar = Enemy.archetype("jinchuriki", 0)
	var e := Enemy.new()
	e.setup(ar)
	main.actors.add_child(e)
	e.global_position = pl.global_position + pl.face_dir() * 2.2
	e.target = pl
	await _w(0.5)
	BM.npc_start(e, "shukaku")
	await _w(0.3)
	var ge = SunaGarasu.bul(e)
	var evreler := {}
	var h1: float = pl.hp
	var h_ev: float = pl.hp
	var kuy := 0.0
	var cekildi := false
	for i in 200:
		await _w(0.05)
		if not is_instance_valid(e) or ge == null or not is_instance_valid(ge):
			break
		evreler[ge.evre] = int(evreler.get(ge.evre, 0)) + 1
		if ge.evre == 3:
			kuy = maxf(kuy, h_ev - pl.hp)
		elif ge.evre != 3:
			h_ev = pl.hp
		if ge.evre == 3 and not cekildi:
			cekildi = true
			var y: Vector3 = (pl.global_position - e.global_position).normalized().cross(Vector3.UP)
			cc.global_position = e.global_position + y * 5.0 + Vector3.UP * 1.5
			cc.look_at(e.global_position + Vector3.UP * 0.9)
			await main.shot("gr_dusman")
	print("GR dusman guc=%.1f duz vurus=%.0f" % [e.power if is_instance_valid(e) else 0.0, 4.5 * e.power * e.buff_mod("melee") if is_instance_valid(e) else 0.0])
	print("GR dusman tek kuyruk vurusu en cok=%.0f" % kuy)
	print("GR dusman kuruldu=%s evreler=%s oyuncu can kaybi=%.0f diken=%d" % [ge != null, evreler, h1 - pl.hp, D.hepsi.size()])
	if is_instance_valid(e):
		e.queue_free()
	BM.stop()
	await _w(0.4)
	print("GR kapandı kalan=%s eylem='%s'" % [SunaGarasu.bul(pl) != null, pl.combat.action])
	get_tree().quit()
