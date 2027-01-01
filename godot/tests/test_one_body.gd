extends Node
## 2026-12-30 Discord (fix5): "seninle gezen hoca, göreve gidince iki tane oluyor". Kural: bir tanıdığın aynı anda tek bedeni olur.
## Takımındaki hoca + arkadaş, görev buluşması, görev ortasında değişen takım, köylü / ziyaretçi kopyası, etkinlik, görev sonu, öğrenciler.
var main: Node
var bad := 0


func bodies(id: String) -> int:
	var seen := {}
	for g in ["talkers", "fighters"]:
		for n in get_tree().get_nodes_in_group(g):
			if is_instance_valid(n) and not n.is_queued_for_deletion() and n.visible and (String(n.get_meta("friend_id", "")) == id or String(n.get_meta("act_fid", "")) == id):
				seen[n] = true
	return seen.size()


## sec boyunca örnekle: en çok beden sayısı ve sondaki sayı
func watch(tag: String, want: Dictionary, sec := 2.5) -> void:
	var mx := {}
	var t := 0.0
	while t < sec:
		await get_tree().create_timer(0.1).timeout
		t += 0.1
		for id in want:
			mx[id] = maxi(int(mx.get(id, 0)), bodies(id))
	for id in want:
		if bodies(id) > 1:
			for g in ["talkers", "fighters"]:
				for n in get_tree().get_nodes_in_group(g):
					if String(n.get_meta("friend_id", "")) == id or String(n.get_meta("act_fid", "")) == id:
						print("   beden: ", n, " ", g, " ", n.get_parent().name, " ziyaretçi=", n == Friends.inst().visitor, " işte=", n in Friends.inst().present.values(), " ", n.get_meta_list())
		var last := bodies(id)
		var ok: bool = last == int(want[id]) and int(mx[id]) <= 1
		if not ok:
			bad += 1
		print("DUP %s %-28s %s en çok=%d son=%d beklenen=%d" % ["OK  " if ok else "HATA", tag, id, mx[id], last, want[id]])
	Hud.close_dialog()
	var gs = Friends.inst().get_parent().get_node("GeninSquad")
	print("   durum: içeride='%s' sınav='%s' chunin=%d görev=%s takım_görevde=%s follow=%s gs_aktif=%s dost_aktif=%s üye=%s yer=%s duraklat=%s" % [Interiors.inst.inside, Exams.cur, int(ChuninExam.stage), Missions.active().get("title", "-"), GeninSquad.data().get("on_mission"), GeninSquad.data().get("follow"), gs._active(), Friends.inst()._active(), gs.members.map(func(m): return [m["key"], m["down"], is_instance_valid(m["node"])]), main.player.global_position, Game.paused])


func check(tag: String, ok: bool) -> void:
	if not ok:
		bad += 1
	print("DUP %s %s" % ["OK  " if ok else "HATA", tag])


func ask() -> Vector3:
	GeninSquad.request_mission()
	await get_tree().process_frame
	for o in Hud.last_options:
		if String(o["label"]).begins_with("Geliyorum"):
			o["cb"].call()
	Hud.close_dialog()
	var sq = GeninSquad.data()
	check("buluşma verildi", sq.has("meet"))
	return Vector3(float(sq["meet"][0]), float(sq["meet"][1]), float(sq["meet"][2])) if sq.has("meet") else main.player.global_position


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 3, "name": "Test", "gender": "m", "clan": "none", "element": "katon", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.1), "top": Color(0.15, 0.2, 0.33), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	var pl = main.player
	await get_tree().create_timer(2.0).timeout
	Hud.close_dialog()
	for i in 60:   # soğuk açılışta oyuncu evin içine birkaç saniye geç girer
		if Interiors.inst and Interiors.inst.inside != "":
			break
		await get_tree().create_timer(0.3).timeout
	while Interiors.inst and (Interiors.inst.inside != "" or Interiors.inst.busy):   # yeni oyun evde başlar
		Interiors.inst.exit()
		await get_tree().create_timer(0.3).timeout
	var pr = Game.profile
	pr["rank"] = 1
	pr["story"] = Journal.FREE
	GeninSquad.ensure_formed()
	GeninSquad.register_friends()
	var fi = Friends.inst()
	var se := GeninSquad.fid("sensei")
	var m0 := GeninSquad.fid("m0")
	var m1 := GeninSquad.fid("m1")
	for id in [se, m0, m1]:
		Friends.all()[id]["bond"] = 80
	var tp: Vector3 = Exams.find_point(["training"])
	pl.respawn(tp + Vector3(60, 1, 0))
	check("takıma katıldı", Friends.set_party(se, true) and Friends.set_party(m0, true))
	await get_tree().create_timer(1.0).timeout
	await watch("gezide", {se: 1, m0: 1})
	# 1) hata bildirimi: hoca yanındayken görev iste, buluşmaya git
	var at = await ask()
	pl.respawn(at + Vector3(0, 1, 0))
	await watch("görev buluşması", {se: 1, m0: 1, m1: 1}, 4.0)
	check("görev başladı", not Missions.active().is_empty())
	# 2) görev ortasında takım değişir
	Friends.set_party(m0, false)
	Friends.set_party(m1, true)
	await watch("görevde takım değişti", {se: 1, m0: 1, m1: 1})
	var labs := Friends._friend_opts(se, null).map(func(o): return String(o["label"]))
	check("görevde katıl / ayrıl seçeneği yok", not "Takımıma katıl" in labs and not "Takımdan ayrıl (köyde bekle)" in labs)
	# 3) köylü ve ziyaretçi kopyası
	fi.present[m0] = fi._spawn_npc(m0, pl.global_position + Vector3(6, 0, 0), false)
	fi.visitor = fi._spawn_npc(se, pl.global_position + Vector3(9, 0, 0), true)
	await get_tree().create_timer(1.0).timeout
	await watch("görevde köylü kopyası", {se: 1, m0: 1, m1: 1})
	# 4) görev biter: takımdakiler yanında kalır, öteki gider
	Missions.complete()
	await get_tree().create_timer(1.2).timeout
	await watch("görev bitti", {se: 1, m1: 1})
	# 5) hocayla antrenman alanına yürürken görev başlar
	pl.respawn(tp + Vector3(40, 1, 0))
	await get_tree().create_timer(1.0).timeout
	at = await ask()
	Friends.begin_activity(se, "train")
	await watch("etkinlikte", {se: 1}, 1.5)
	pl.respawn(at + Vector3(0, 1, 11))
	await get_tree().create_timer(1.2).timeout
	await watch("etkinlikten göreve", {se: 1, m0: 1, m1: 1}, 3.0)
	# 6) görevdeyken "köyde bekleyin"
	fi.get_parent().get_node("GeninSquad")._talk("sensei")
	await get_tree().process_frame
	for o in Hud.last_options:
		if String(o["label"]).begins_with("Takım: köyde bekleyin"):
			o["cb"].call()
	Hud.close_dialog()
	await get_tree().create_timer(1.0).timeout
	var left := 0
	for n in get_tree().get_nodes_in_group("fighters"):
		if String(n.get_meta("friend_id", "")) in [se, m0, m1] and not n.is_queued_for_deletion():
			left += 1
	check("köyde bekleyin: yanında kimse kalmadı (%d)" % left, left == 0)
	Missions.complete()
	await get_tree().create_timer(1.0).timeout
	Hud.close_dialog()
	# 7) kendi öğrencilerin (jōnin): takıma da alınmışsa tek beden
	pr["rank"] = 3
	PupilSquad.form(false)
	await get_tree().create_timer(1.0).timeout
	Hud.close_dialog()
	var pid := String(PupilSquad.ids()[0])
	if Friends.all().has(pid):
		Friends.all()[pid]["party"] = true
		var m: Dictionary = Missions._from_spec(Progress.home(), LazyFx.g("MissionGen").specs(Progress.home(), ["D"], 1)[0])
		Missions.accept(m)
		await get_tree().create_timer(1.0).timeout
		await watch("öğrenciyle görev", {pid: 1})
	else:
		check("öğrenci kaydı var", false)
	print("DUP SONUÇ: %d hata" % bad)
	get_tree().quit()
