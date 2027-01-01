extends Node
## Tek saldıranlı köy saldırısı ve "yen" görevi: saldıran geçici ele geçirilince olay duraklar, savaşı kalıcı bırakınca
## (gerçek Izanami etkisi) olay hemen kapanır, kişi ölmez, köy yıkılmaz.
var main: Node
var bad := 0
var errs = load("res://tests/dbg_sb_spawn.gd").ErrCount.new()


func ok(n: String, c: bool, extra := "") -> void:
	print(("OK   " if c else "HATA "), n, " ", extra)
	if not c:
		bad += 1


func mk(team: String, off: Vector3) -> Enemy:
	var e: Enemy = Kage._ninja_of("konoha" if team == "player" else "iwa", 0, 25, team)
	get_tree().current_scene.add_child(e)
	e.global_position = Missions.open_ground(Game.player.global_position + off, 20.0)
	e.home = e.global_position
	e.max_hp = 1e6
	e.hp = 1e6
	return e


func wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _ready() -> void:
	await get_tree().process_frame
	OS.add_logger(errs)
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "s2", "hair": Color(0.1, 0.1, 0.12), "eye": Color(0.2, 0.15, 0.1), "skin": Color(0.9, 0.75, 0.62), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.2)}
	main._start_new_game()
	await wait(4.0)
	Progress.set_story(Journal.FREE)
	for _k in 40:   # soğuk açılışta eve yerleştirme gecikir: önce içeri girmesi beklenir
		if Interiors.inst and Interiors.inst.inside != "" and not Interiors.inst.busy:
			break
		await wait(0.25)
	for _k in 40:   # açılış sahnesi / kapı geçişi sürerken çıkış yok sayılır: gerçekten dışarı çıkana dek
		if not Interiors.inst or (Interiors.inst.inside == "" and not Interiors.inst.busy):
			break
		Interiors.inst.exit()
		await wait(0.5)
	ok("oyuncu dışarıda", not Interiors.inst or Interiors.inst.inside == "")
	await wait(1.0)
	Game.player.hp = 1e6
	var WA = LazyFx.g("WorldAssault")
	var vid := "konoha"
	var best: Dictionary = {}
	for q in WorldPeople.all().values():
		if WorldPeople.alive(q) and String(q["village"]) != vid and String(q.get("kage", "")) == "" and (best.is_empty() or int(q["level"]) > int(best["level"])):
			best = q
	best["level"] = 260
	var e = await scene(WA, best, vid)
	if e == null:
		get_tree().quit()
		return
	# geçici ele geçirme: kimse başına yığılmaz, yıkım büyümez, olay açık kalır; bitince saldırı sürer
	var z0: float = WA.live["zone"]["r"]
	Combat.sway(e, "player", 5.0)
	WA.live["grow_t"] = 0.5
	await wait(2.5)
	var on := 0
	for d in WA.live.get("allies", []):
		if is_instance_valid(d) and d.target == e:
			on += 1
	ok("ele geçirilen saldıranı savunan hedeflemez", on == 0, "hedefleyen=%d" % on)
	ok("ele geçirme sürerken yıkım büyümez", not WA.live.is_empty() and float(WA.live["zone"]["r"]) == z0)
	await wait(5.0)
	Game.player.hp = 1e6
	ok("süre bitince saldırı sürer", not WA.live.is_empty() and e.team == "enemy" and e.target != null)
	# gerçek Izanami etkisi (göz kontrolü tutana dek yinelenir)
	var rep0 := int(Game.profile.get("rep", {}).get(vid, 0)) if Game.profile.get("rep") is Dictionary else 0
	await izanami(e)
	ok("Izanami tuttu", not is_instance_valid(e) or e.team == "neutral")
	await wait(4.0)
	ok("savaşı bırakan saldıran olayı kapatır", WA.live.is_empty(), "%s ilk=%s plan=%s next=%s saat=%s" % [WA.live.keys(), best["id"], WA.D()["plan"], WA.D()["next"], Aging.clock()])
	ok("saldıran sahneden çekildi", not is_instance_valid(e))
	ok("kişi ölmedi", WorldPeople.alive(best))
	ok("köy ayakta", not LazyFx.g("VillageFall").down(vid))
	ok("yeniden köye yürümez", not WA.candidates().has(best))
	ok("sıradaki saldırı zamanı ileride", float(WA.D()["next"]) > Aging.clock())
	print("itibar önce=", rep0, " sonra=", Game.profile.get("rep"))
	# öldürme yolu bozulmadı
	var best2: Dictionary = {}
	for q in WorldPeople.all().values():
		if q != best and WorldPeople.alive(q) and String(q["village"]) != vid and String(q.get("kage", "")) == "":
			best2 = q
			break
	best2["level"] = 260
	# kayıt değişince eski sahnenin olayı taşınmaz, kimse ölmez
	WA.live = {"prof": {}, "who": String(best2["id"]), "vid": vid, "e": null, "on": true, "t": 0.0}
	await wait(0.5)
	ok("başka kayıttan kalan olay düşer", WA.live.is_empty() and WorldPeople.alive(best2))
	await wait(1.0)
	var e2 = await scene(WA, best2, vid)
	if e2 != null:
		e2.hp = 1.0
		e2.die({"attacker": Game.player, "dmg": 10.0})
		await wait(1.0)
		ok("öldürülen saldıran: olay biter, kişi ölür", WA.live.is_empty() and not WorldPeople.alive(best2))
	# "yen" görevi: hedef savaşı bırakınca sayılır
	Missions._spawn("rogue", Game.player.global_position + Vector3(8, 0, 0), 1, 3.0, "", false)
	var foe: Enemy = null
	for f in Missions.step_nodes:
		if is_instance_valid(f) and f is Enemy:
			foe = f
	if foe == null:
		ok("görev düşmanı doğdu", false)
	else:
		var x0: float = float(Progress.p().get("fr_kills", 0))
		var k0 := int(Progress.p()["stats"].get("kills", 0))
		foe.max_hp = 1e6
		foe.hp = 1e6
		await izanami(foe)
		await wait(4.0)
		ok("savaşı bırakan görev düşmanı bir kez yenilmiş sayılır", float(Progress.p().get("fr_kills", 0)) == x0 + 1.0, "%s->%s" % [x0, Progress.p().get("fr_kills", 0)])
		ok("öldürme sayılmaz", int(Progress.p()["stats"].get("kills", 0)) == k0)
		ok("görev düşmanı sahneden çekildi", not is_instance_valid(foe))
	OS.remove_logger(errs)
	print("HATA SAYIMI ", errs.counts)
	print("SONUC hata=", bad)
	get_tree().quit()


func scene(WA, p: Dictionary, vid: String):
	WA.D()["plan"] = {"who": String(p["id"]), "vid": vid, "why": "Test.", "kind": "grudge", "ref": "", "at": Aging.clock() - 1.0}
	for _i in 20:
		calm()
		await wait(0.25)
		if not WA.live.is_empty():
			break
	if WA.live.is_empty():
		ok("saldırı sahnesi başladı", false)
		return null
	Game.player.global_position = (WA.live["at"] as Vector3) + (WA.live["in"] as Vector3) * 12.0 + Vector3.UP
	for _i in 40:
		await wait(0.25)
		if bool(WA.live.get("on", false)):
			break
		calm()
		if Game.player.global_position.distance_to(WA.live["at"]) > 200.0:   # açılış geçişi geri ışınladıysa
			Game.player.global_position = (WA.live["at"] as Vector3) + (WA.live["in"] as Vector3) * 12.0 + Vector3.UP
	var e = WA.live.get("e")
	if e == null:
		ok("saldıran sahneye çıktı", false, "canlı=%s sessiz=%s t=%s uzaklık=%s" % [not WA.live.is_empty(), Missions.quiet(), WA.live.get("t"), Game.player.global_position.distance_to(WA.live.get("at", Vector3.ZERO))])
		return null
	e.max_hp = 1e7
	e.hp = 1e7
	Game.player.max_hp = 1e6
	Game.player.hp = 1e6
	await wait(2.0)
	return e


## Yakındaki Bingo hedefi canlı olayı bekletir (oyun kuralı): testte sahneden alınır
func calm() -> void:
	for id in Missions._bb_spawned.keys():
		for n in Missions._bb_spawned[id]:
			if is_instance_valid(n):
				n.queue_free()
	Missions._bb_spawned.clear()
	Hud.boss_bar(null)


func izanami(t) -> void:
	for _i in 8:
		if not is_instance_valid(t) or t.team == "neutral":
			return
		Game.player.hp = 1e6
		Game.player.global_position = t.global_position + Vector3(5, 0.3, 0)
		var fd: Vector3 = Game.player.global_position - t.global_position
		t.facing = atan2(-fd.x, -fd.z)
		LazyFx.g("PathJutsu").get_pinst().p_izanami(Game.player, t)
		await wait(6.6)
