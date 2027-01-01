extends Node
## Köy jinchūriki'siyle konuşup tanışınca kaybolmaz (oyuncu bildirimi 2026-12-30). Tek kişi = tek beden:
## takım / etkinlik / uzakta / unutma / saldırı / kaçak oyuncu halleri de denenir.
var main: Node
var bad := 0
const BID := "gyuki"


func _ok(what: String, c: bool) -> void:
	print("JT ", "OK   " if c else "HATA ", what)
	if not c:
		bad += 1
		var fd := String(TailedBeasts.host_of(BID).get("friend", ""))
		var fr: Dictionary = Friends.all().get(fd, {})
		print("JT    pencere=", Hud.dialog_open(), " oyuncu=", main.player.global_position, " durum=", Friends.post_state(fd), " dost=", fr.get("name"), "/", Friends.host_beast(fr), " parti=", fr.get("party"), " uzakta=", float(fr.get("away", 0.0)) - Time.get_unix_time_from_system(), " duraklat=", Game.paused)
		for g in ["talkers", "fighters"]:
			for n in get_tree().get_nodes_in_group(g):
				if String(n.get_meta("friend_id", "")) == fd or String(n.get_meta("jinchuriki_of", "")) == BID or String(n.get_meta("slain_fid", "")) == fd:
					print("JT    beden ", g, " ", n, " yer=", n.global_position, " görünür=", n.visible, " siliniyor=", n.is_queued_for_deletion(), " meta=", n.get_meta_list(), " üst=", n.get_parent().name)


func _w(s: float) -> void:
	await get_tree().create_timer(s).timeout


func _npc() -> Node:
	var n = TailedBeasts.host_npcs.get(BID)
	return n if n != null and is_instance_valid(n) and not n.is_queued_for_deletion() else null


## Bu kişinin dünyadaki görünür bedenleri
func _bodies(fid: String) -> int:
	var c := 0
	var seen := []
	for g in ["talkers", "fighters"]:
		for n in get_tree().get_nodes_in_group(g):
			if n in seen or not is_instance_valid(n) or n.is_queued_for_deletion() or not n.visible:
				continue
			if String(n.get_meta("friend_id", "")) == fid or String(n.get_meta("slain_fid", "")) == fid or String(n.get_meta("act_fid", "")) == fid or String(n.get_meta("jinchuriki_of", "")) == BID or String(n.get_meta("host_beast", "")) == BID:
				seen.append(n)
				c += 1
	return c


func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 95, "name": "Test", "gender": "m", "clan": "nara", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.2, 0.3), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.2, 0.2)}
	main._start_new_game()
	while main.loading != null:
		await get_tree().process_frame
	await _w(2.0)
	if Interiors.inst != null and Interiors.inst.inside != "":
		Interiors.inst.exit()
	Hud.close_dialog()
	var pl = main.player
	pl.max_hp = 1e9
	pl.hp = 1e9
	TailedBeasts.host_t = 1e9
	TailedBeasts.beasts()[BID] = {"state": "host", "host": {"name": "Raiga Kumo", "village": "konoha", "rogue": false, "level": 120, "gender": "m"}}
	var spot: Vector3 = Exams.find_point(["training"], "konoha")
	pl.global_position = spot + Vector3(0, 2, 0)
	await _w(3.0)
	var vg = _npc()
	_ok("tanışmadan önce köyde duruyor", vg != null)
	if vg == null:
		get_tree().quit()
		return
	pl.global_position = vg.global_position + Vector3(1.8, 1, 0)
	await _w(0.5)
	vg.talk()
	var opt = Friends.options_for(vg).filter(func(o): return String(o["label"]).begins_with("Kendini tanıt"))
	_ok("'Kendini tanıt' seçeneği var", opt.size() == 1)
	opt[0]["cb"].call()
	var fid := String(vg.get_meta("friend_id", ""))
	var f: Dictionary = Friends.all().get(fid, {})
	f["job"] = "görev"   # en kötü hal: zar "görevde, köy dışında" gelmiş
	f["job_until"] = 9e12
	await _w(3.0)
	_ok("tanışınca KAYBOLMUYOR (aynı beden)", is_instance_valid(vg) and _npc() == vg and vg.is_inside_tree())
	_ok("tek beden", _bodies(fid) == 1)
	if _npc() == null:
		print("JT SONUC hata=%d (yeniden üretildi)" % bad)
		get_tree().quit()
		return
	Hud.close_dialog()
	_ok("harita işareti durduğu yerde", Friends.where(fid) != Vector3.INF and Friends.where(fid).distance_to(vg.global_position) < 5.0)
	print("JT yer yazısı: ", Friends.where_text(fid))
	for i in 3:   # üst üste konuşma
		vg.talk()
		await _w(0.8)
	_ok("tekrar konuşunca da duruyor", _npc() == vg)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://../_tmp/jin_stay.png")
	# konuşurken "uzakta" zamanı gelirse yanından silinmez; sen uzaklaşınca gider, süre bitince döner
	f["away"] = Time.get_unix_time_from_system() + 60.0
	await _w(1.5)
	_ok("konuşurken göreve çıkma zamanı: önünde silinmiyor", _npc() == vg)
	Hud.close_dialog()
	pl.global_position = spot + Vector3(80, 3, 0)
	await _w(2.0)
	_ok("sen uzaklaşınca göreve gitti", _npc() == null and _bodies(fid) == 0)
	f["away"] = 0.0
	await _w(1.5)
	vg = _npc()
	_ok("dönünce yine aynı dost", vg != null and String(vg.get_meta("friend_id", "")) == fid)
	# köyden çıkıp dönme
	pl.global_position = Game.from_map(Vector2(Game.village("konoha")["x"], Game.village("konoha")["y"]) + Vector2(2100, 0)) + Vector3(0, 80, 0)
	await _w(1.5)
	print("JT köy r=", Game.village("konoha")["r"], " uzaklık=", Game.to_map(pl.global_position).distance_to(Vector2(Game.village("konoha")["x"], Game.village("konoha")["y"])))
	_ok("köyden çıkınca beden kalktı", _npc() == null)
	pl.global_position = spot + Vector3(5, 3, 0)
	await _w(3.0)
	vg = _npc()
	_ok("köye dönünce aynı dost, tek beden", vg != null and String(vg.get_meta("friend_id", "")) == fid and _bodies(fid) == 1)
	# takım
	f["bond"] = 60
	f["party"] = true
	await _w(3.0)
	_ok("takımdayken tek beden (yanındaki)", _npc() == null and _bodies(fid) == 1)
	f["party"] = false
	await _w(3.0)
	_ok("takımdan ayrılınca yerine döndü, tek beden", _npc() != null and _bodies(fid) == 1)
	# birlikte etkinlik
	Friends.begin_activity(fid, "train")
	await _w(2.0)
	_ok("etkinlikte tek görünür beden", not Friends.inst().act.is_empty() and _bodies(fid) == 1)
	Friends.inst()._act_end("")
	await _w(2.0)
	_ok("etkinlik bitince yerinde, tek beden", _npc() != null and _bodies(fid) == 1)
	# ziyaret adayı değil / kaçak oyuncu: taşıyıcı köyünde kalır
	Friends.inst().visit_t = -1.0
	await _w(2.0)
	_ok("ziyaret ikinci beden açmıyor", _bodies(fid) == 1)
	# unutma: köyün sıradan jinchūriki'si olarak kalır, yeniden tanışılır
	Friends.forget(fid)
	await _w(1.5)
	_ok("unutulunca da köyde, bağ temiz", _npc() != null and not TailedBeasts.host_of(BID).has("friend"))
	Friends._meet(_npc())
	await _w(1.5)
	fid = String(_npc().get_meta("friend_id", "")) if _npc() else ""
	_ok("yeniden tanışınca duruyor", fid != "" and _bodies(fid) == 1)
	Hud.close_dialog()
	# sonradan mühürlenen dost (köyde tanışılan değil): bedenini dost hayatı yürütür, alanda ikinci kopya durmaz
	Friends.all()[fid].erase("jin_name")
	await _w(1.5)
	_ok("mühürlenen dost: antrenman alanında taşıyıcı kopyası yok", _npc() == null and _bodies(fid) <= 1)
	Friends.all()[fid]["jin_name"] = "Raiga Kumo"
	await _w(3.0)
	_ok("tek beden", _npc() != null and _bodies(fid) == 1)
	# kaçak oyuncu: arkadaşların seninle görüşmese de köyün taşıyıcısı yerinde durur
	Orgs.flags()["rogue"] = true
	await _w(2.0)
	print("JT kaçak: köylü=", _npc(), " dövüşüyor=", TailedBeasts.host_fighting(BID), " beden=", _bodies(fid), " durum=", Friends.post_state(fid), " bağ=", Friends.all()[fid]["bond"], " dost=", Friends.host_beast(Friends.all()[fid]))
	_ok("kaçakken kaybolmuyor (yerinde ya da köyü savunuyor), tek beden", (_npc() != null) != TailedBeasts.host_fighting(BID) and _bodies(fid) == 1)
	_ok("alarm dövüşü dostluğu bozmuyor", int(Friends.all()[fid]["bond"]) > -100)
	Orgs.flags()["rogue"] = false
	Orgs.clear_session()
	LazyFx.g("Crime").inst().clear_session()
	for q in get_tree().get_nodes_in_group("fighters"):
		if q is Enemy:
			q.queue_free()
	await _w(2.0)
	_ok("dövüş kapanınca köye aynı dost olarak döndü", _npc() != null and String(_npc().get_meta("friend_id", "")) == fid and _bodies(fid) == 1)
	# saldırı: tek düşman, dost kaydı kapanır
	Friends.all()[fid]["bond"] = 40
	var e = TailedBeasts.attack_host(_npc())
	await _w(3.0)
	_ok("saldırınca tek beden (düşman)", is_instance_valid(e) and _bodies(fid) == 1 and _npc() == null)
	_ok("saldırı dostluğu bozdu", int(Friends.all()[fid]["bond"]) == -100)
	e.hp = 1.0
	e.die({"dmg": 10.0, "attacker": pl, "kind": "heavy"})   # güçlü rakibe tek darbe kırpılır; ölüm yolunun kendisi denenir
	await _w(4.0)
	print("JT düşman öldü=", e.is_dead() if is_instance_valid(e) else "silindi", " can=", e.hp if is_instance_valid(e) else 0, " durum=", Friends.all()[fid]["status"], " canavar=", TailedBeasts.beast_state(BID))
	_ok("yenilince kayıt öldü, canavar serbest", String(Friends.all()[fid]["status"]) == "öldü" and TailedBeasts.beast_state(BID) != "host")
	print("JT SONUC hata=%d" % bad)
	get_tree().quit()
