extends Node
## Jutsu çalışma: C rütbede bir hata affedilir ve 4 kusursuz tekrarda öğrenilir; A rütbede ilk hata bozar; eski kayıt (9/15) kaybolmaz
var main: Node
func _w(t: float) -> void:
	await get_tree().create_timer(t).timeout
func _coz(s) -> void:   # denge: ibreyi yeşilde tut
	for i in 4000:
		if not is_instance_valid(s) or s.faz != "denge": return
		s.ibre = s.bant
		await get_tree().process_frame
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "village": "konoha", "element": "katon", "hair": Color(0.15, 0.13, 0.15), "top": Color(0.2, 0.2, 0.3), "bottom": Color(0.1, 0.15, 0.3), "hair_style": "diken", "age": "adult", "skin": Color(0.95, 0.8, 0.7), "eye": Color(0.2, 0.2, 0.25)}
	main._start_new_game()
	main.player.respawn(Game.TEST_BAHCE)
	await _w(8.0)
	Hud.close_dialog()
	var C = LazyFx.g("JutsuCalisma")
	var pl = main.player
	Game.profile["level"] = 200
	for k in Game.profile.get("mastery", {}): Game.profile["mastery"][k] = 100.0
	var sec := {}
	for rk in ["C", "A"]:
		for id in Data.jutsu:
			var j: Dictionary = Data.jutsu[id]
			if String(j.get("canon_rank", "")) == rk and String(j.get("element", "")) == "katon" and (j.get("seals", []) as Array).size() >= 3 and not C.biliyor(id) and C.engel(id) == "":
				sec[rk] = id
				break
	print("SO secilen=%s" % sec)
	sec.erase("A")
	for rk in sec:
		var id: String = sec[rk]
		C.kayit()[id] = {"ok": 9 if rk == "C" else 0, "hoca": true}
		print("SO %s gerekli=%d eski9_gorunen=%d hak=%d" % [rk, C.gerekli(id), C.yapilan(id), C.hata_hakki(id)])
		if rk == "C": C.kayit()[id]["ok"] = 0
		var s = load("res://scripts/ui/muhur_calisma.gd").ac(id)
		await _w(0.5)
		pl.chakra = pl.max_chakra
		s._basla()
		var yanlis: String = "Ne" if String(s.sira[0]) != "Ne" else "Ushi"
		s._bas(yanlis)
		await _w(0.3)
		get_viewport().get_texture().get_image().save_png("D:/Naruto 3D Game/_tmp/liste30/calisma_%s.png" % rk)
		print("SO %s ilk hata sonrasi faz=%s yazi=%s sure_muhur=%.1f" % [rk, s.faz, s.yazi, s._muhur_suresi()])
		if rk == "C":
			s._bas(yanlis)
			print("SO C ikinci hata faz=%s" % s.faz)
			for t in 6:
				if C.biliyor(id): break
				pl.chakra = pl.max_chakra
				s.oto = 0.0
				for w in 60:
					pl.chakra = pl.max_chakra
					Game.profile["level"] = 200
					if s.faz == "muhur": break
					s._basla()
					if s.faz == "muhur": break
					if w == 0: print("SO bekliyor: %s" % s.yazi)
					await _w(0.1)
				if s.faz != "muhur":
					print("SO BASLAMADI %s" % s.yazi)
					break
				if t == 0: s._bas(yanlis)
				for m in s.sira: s._bas(String(m))
				await _coz(s)
				print("SO C tekrar %d -> %d/%d biliyor=%s" % [t + 1, int(C.kayit().get(id, {}).get("ok", -1)), C.gerekli(id), C.biliyor(id)])
		if is_instance_valid(s): s.kapat()
		await _w(0.5)
	Game.delete_slot(96); Game.profile = {}
	get_tree().quit()
