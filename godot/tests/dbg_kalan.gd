extends Node
## 2026-12-29 akşam oyuncu listesi: yılan ini çıkışı, dağılmış kargo, Kumo sızması, cesetten kalp, yakınların yeri, genin takımı, jutsu penceresi. Çıktı "L29 ..."
var main: Node
var pl

func _w(t: float) -> void:
	await get_tree().create_timer(t, true, false, true).timeout

func _bak(ok: bool, ne: String) -> void:
	print("L29 %s %s" % ["TAMAM" if ok else "HATA ", ne])

func _process(_d: float) -> void:
	if pl != null and is_instance_valid(pl) and pl.hp > 0.0: pl.hp = pl.max_hp

func _foto(ad: String) -> void:
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(1600, int(1600.0 * im.get_height() / im.get_width()))
	im.save_jpg("D:/Naruto 3D Game/_tmp/liste_1229b/t_%s.jpg" % ad, 0.88)

func _bekle(f: Callable, sn: float) -> bool:
	var t := 0.0
	while t < sn:
		if f.call(): return true
		await _w(0.2); t += 0.2
	return f.call()

func _git(p: Vector3) -> void:
	pl.respawn(Vector3(p.x, Game.ground_height(p.x, p.z) + 0.3, p.z))
	await _w(2.0)

func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair_style": "kısa", "hair": Color(0.12, 0.1, 0.1), "top": Color(0.3, 0.3, 0.35), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	await _w(3.0)
	while main.loading != null: await _w(0.3)
	pl = Game.player
	Game.profile["rank"] = 5
	var II = Interiors.inst
	await _bekle(func(): return not II.busy, 20.0)
	await _w(1.5)
	Hud.close_dialog()
	if II.inside != "":
		II.exit()
		await _bekle(func(): return II.inside == "" and not II.busy, 15.0)
	_bak(II.inside == "", "evden çıkıldı")
	await _w(1.0)
	var fr = LazyFx.g("Friends")
	# --- 1: iyileştirme beklemesi
	var hj := []
	for k in Data.jutsu.keys().filter(func(q): return Data.jutsu[q] is Dictionary):
		if String(Data.jutsu[k].get("shape", "")) == "heal": hj.append(k)
	Game.profile["slots"] = [hj[0], hj[1]]
	var HC = load("res://scripts/combat/heal_channel.gd")
	pl.max_chakra = 900.0
	pl.chakra = 900.0
	pl.hp = pl.max_hp * 0.4
	HC.start(pl, hj[0], Data.jutsu[hj[0]])
	HC.start(pl, hj[1], Data.jutsu[hj[1]])
	await _w(1.5)
	var c0 := float(pl.combat.cooldowns.get(hj[0], 0.0))
	var c1 := float(pl.combat.cooldowns.get(hj[1], 0.0))
	_bak(c0 < 200.0 and c1 < 200.0, "iyileştirme beklemesi %.0f / %.0f sn" % [c0, c1])
	# --- 2: havada art arda süper sıçrama
	await _git(Missions.open_ground(pl.global_position + Vector3(0, 0, 30), 8.0))
	await _w(1.0)
	var D = pl.dal
	if D == null:
		_bak(false, "dal atlama düğümü yok")
	else:
		pl.input_locked = 0.0
		pl.chakra = 900.0
		_bak(D._hazir(), "yerdeyken atlayış hazır")
		D.ucus = true
		D.iptal()
		pl.global_position.y += 14.0
		pl.grounded = false
		pl.velocity = Vector3(0, 2, 0)
		await get_tree().physics_frame
		await get_tree().physics_frame
		_bak(not pl.grounded and not D._hazir(), "havada kesilen atlayıştan sonra yenisi yok")
		await _bekle(func(): return pl.grounded, 6.0)
		await _w(0.6)
		pl.input_locked = 0.0
		_bak(D._hazir(), "yere değince yine hazır")
	# --- 3: bilge sanatları
	var sag := []
	for k in Data.jutsu.keys().filter(func(q): return Data.jutsu[q] is Dictionary):
		if String(Data.jutsu[k].get("learn", "")) == "sage:any": sag.append(k)
	var CT = LazyFx.g("Contracts")
	Game.profile["contracts"] = {"kurbağa": {"sage": true}}
	Game.profile.erase("sage_free")
	var acik: Array = sag.filter(func(k): return CT.sage_art_ok(k))
	var yab: Array = acik.filter(func(k): return not CT._sage_art_for(k) in ["", "kurbağa"])
	_bak(acik.size() > 0 and acik.size() < sag.size() and yab.is_empty(), "kurbağa sennini %d / %d bilge sanatı görüyor, başkasının %d" % [acik.size(), sag.size(), yab.size()])
	Game.profile["contracts"] = {}
	# --- 4: rakip adı
	var LG = LazyFx.g("Lang")
	_bak(not "Rakip" in LG.t("«Rakip» "), "rakip etiketi İngilizcede '%s'" % LG.t("«Rakip» "))
	# --- 5: kehribar gözler
	var LP = get_tree().root.find_children("*", "", true, false).filter(func(n): return n.has_method("_gozcu_tick"))
	if LP.is_empty(): _bak(false, "gözcü düğümü bulunamadı")
	else:
		var lp = LP[0]
		await _git(Game.from_map(Vector2(float(Game.village("konoha")["x"]), float(Game.village("konoha")["y"]))) + Vector3(30, 0, 60))
		var kez := 0
		var once_v := false
		for i in 40:
			lp._gozcu_tick(999)
			var var_ := is_instance_valid(lp._gozcu)
			if var_ and not once_v: kez += 1
			once_v = var_
			lp._gozcu_sil()
			once_v = false
		_bak(kez <= 1, "40 denemede kehribar göz %d kez belirdi (yazı %d)" % [kez, lp._gozcu_yazi])
	# --- 6: takım arkadaşı araya girmiyor
	await _git(Missions.open_ground(pl.global_position + Vector3(0, 0, 25), 8.0))
	var kam: Camera3D = get_viewport().get_camera_3d()
	var fw: Vector3 = -kam.global_basis.z * Vector3(1, 0, 1)
	fw = fw.normalized()
	var aid := String(fr.all().keys()[0])
	fr.all()[aid]["party"] = true
	var ark: Node3D = fr.inst()._spawn_npc(aid, pl.global_position, false)
	var hed: Node3D = fr.inst()._spawn_npc(String(fr.all().keys()[1]), pl.global_position, false)
	await _w(0.4)
	for n in [ark, hed]: n.set_physics_process(false)
	hed.global_position = pl.global_position + fw * 2.6
	ark.global_position = pl.global_position + fw.rotated(Vector3.UP, 0.6) * 0.9
	var sec: Node = Hud._near_talker(pl)
	_bak(sec == hed, "önündeki kişi seçildi (yandaki takım arkadaşı değil): %s" % ("hedef" if sec == hed else ("arkadaş" if sec == ark else str(sec))))
	ark.global_position = pl.global_position + fw * 1.4
	hed.global_position = pl.global_position - fw * 2.6
	_bak(Hud._near_talker(pl) == ark, "arkadaşa doğrudan bakınca o seçiliyor")
	for n in [ark, hed]: n.queue_free()
	fr.all()[aid]["party"] = false
	# --- 7: yılan sargısı, atan silinince
	var atan := Enemy.new()
	var ar = Enemy.archetype("rogue", 0)
	atan.setup(ar) if atan.has_method("setup") else atan.set("arch", ar)
	main.world.add_child(atan)
	atan.global_position = pl.global_position + Vector3(7, 0.2, 0)
	await _w(1.0)
	atan.set_physics_process(false)
	var PJ: PathJutsu = null
	for n in get_tree().root.find_children("*", "", true, false):
		if n is PathJutsu: PJ = n
	var yl := func() -> int: return get_tree().current_scene.get_children().filter(func(n): return n is SleeveSnake).size()
	if PJ == null: _bak(false, "yol jutsusu düğümü yok")
	else:
		for sil in [false, true]:
			for k in 4:
				var sn = PJ.sleeve_snake(atan, true, pl, k, 4, Vector3(16, 0, 0))
				sn.extend(0.32)
			await _w(1.2)
			if not sil: await _foto("yilan")
			var once_n: int = yl.call()
			if sil: atan.queue_free()   # çekme emri hiç gelmez: atan sahnedeyken de, silinince de kendileri kalkmalı
			await _w(5.0)
			_bak(once_n >= 4 and yl.call() == 0, "yılan sargısı (%s): %d -> %d" % ["atan silindi" if sil else "atan duruyor", once_n, yl.call()])
	# --- 8: eskort
	var ms: Dictionary = Missions._q_escort("konoha", "C")
	var es: Dictionary = ms["steps"][1]
	var yol: float = Vector2(es["from"][0], es["from"][1]).distance_to(Vector2(es["to"][0], es["to"][1]))
	es["ambush"] = []
	ms["steps"] = [es]
	ms.merge({"rank": "C", "id": "deneme", "ryo": 0, "village": "konoha"})
	Missions.accept(ms)
	await _w(1.5)
	var np = Missions.npcs.get("eskort")
	_bak(np != null, "eskort başladı, hedef %.0f m" % yol)
	if np != null:
		var t0 := Time.get_ticks_msec()
		var top := 0.0
		var son: Vector3 = np.global_position
		while Time.get_ticks_msec() - t0 < 15000 and is_instance_valid(np):
			pl.global_position = np.global_position + Vector3(3, 0.3, 0)
			await _w(0.5)
			top += (np.global_position - son).length()
			son = np.global_position
		_bak(top / 15.0 > 4.0, "eskort hızı %.1f m/sn, tahmini yol %.0f sn (eski hızla %.0f sn)" % [top / 15.0, yol / maxf(0.1, top / 15.0), yol / 3.0])
		Missions.abandon() if Missions.has_method("abandon") else null
	# --- 9: miras
	Game.profile["stats"] = {"kills": 300}
	Game.profile["goals"] = ["x"]
	Game.profile["epithet"] = {"key": "test", "arg": "", "score": 99.0, "pending": false, "t": 0.0}
	var cid := String(fr.all().keys()[0])
	fr.all()[cid].merge({"child": true, "rank": 1}, true)
	LazyFx.g("Legacy").inherit(cid)
	await _w(1.0)
	_bak(int(Game.profile["stats"].get("kills", -1)) == 0 and (Game.profile["goals"] as Array).is_empty() and String(Game.profile["epithet"].get("key", "")) != "test", "miras: öldürme %s, hedef %d, lakap '%s'" % [str(Game.profile["stats"]), Game.profile["goals"].size(), Game.profile["epithet"].get("key", "")])
	print("L29 BITTI")
	get_tree().quit()


## Durağan görüntüde ardışık kareler arasındaki ortalama fark [ortalama, en büyük]
func _titre() -> Array:
	var on: Image = null
	var L := []
	for i in 40:
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image()
		im.resize(96, 54, Image.INTERPOLATE_BILINEAR)
		im.convert(Image.FORMAT_RGB8)
		if on != null:
			var d := 0.0
			var A := on.get_data()
			var B := im.get_data()
			for k in range(0, A.size(), 3): d += absf(A[k] - B[k])
			L.append(d / (A.size() / 3.0) / 255.0)
		on = im
	var t := 0.0
	for x in L: t += x
	return [t / L.size(), L.max()]
