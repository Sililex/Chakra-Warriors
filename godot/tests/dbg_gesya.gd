extends Node
## Görev eşyaları ve kırsal görev yerleri: kur, çek (2026-12-31)
var main: Node
var c: Camera3D
func cek(o: Vector3, uz: float, ad: String, aci := 0.5, yuk := 0.6, en := 960) -> void:
	c.global_position = o + Vector3(sin(aci) * uz, uz * yuk, cos(aci) * uz)
	c.global_position.y = maxf(c.global_position.y, Game.ground_height(c.global_position.x, c.global_position.z) + 0.6)
	c.look_at(o)
	c.make_current()
	await get_tree().create_timer(0.15).timeout
	await RenderingServer.frame_post_draw
	var im := get_viewport().get_texture().get_image()
	im.resize(en, en * 9 / 16)
	im.save_jpg("../_tmp/gorev/es_%s.jpg" % ad, 0.92)
func _ready() -> void:
	await get_tree().create_timer(2.0).timeout
	main = get_tree().current_scene
	main.creator_state = {"slot": 96, "name": "Test", "gender": "m", "clan": "none", "element": "raiton", "village": "konoha", "hair_style": "diken", "hair": Color(0.1, 0.1, 0.12), "top": Color(0.2, 0.25, 0.4), "pants": Color(0.1, 0.1, 0.12), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.1, 0.1, 0.1)}
	main._start_new_game()
	while main.loading != null or main.player == null:
		await get_tree().create_timer(0.5).timeout
	await get_tree().create_timer(1.5).timeout
	if Hud.dialog_open():
		Hud.close_dialog()
	Hud.visible = false
	c = Camera3D.new()
	add_child(c)
	c.fov = 45
	Missions.active()["id"] = "dbg"
	await _hepsi()
func _hepsi() -> void:
	var W = MissionWork.I()
	var p = main.player
	var b: Vector3 = p.global_position + Vector3(20, 0, 0)
	b.y = Game.ground_height(b.x, b.z)
	# 1) toplanan eşyalar
	var ad := ["mantar", "pete", "nehir taşı", "yumurta", "yuva", "oyuncak", "alın bandı", "kunai", "kristal", "kahraman suyu", "şişe", "parşömen", "harita", "mühür kâğıdı", "mektup", "kil", "kukla", "turna", "kurbağa", "pul", "cevher", "sandık", "odun", "balık ağı", "fener", "pirinç", "tavuk", "şifalı ot"]
	for i in ad.size():
		var r: Node3D = W.make("item", b + Vector3((i % 7) * 1.3 - 3.9, 0, (i / 7) * 1.3), 0.0, i, "x", {"item": ad[i]})
		if r.get_node_or_null("top") == null:
			print("SO USTSUZ ", ad[i])
	await cek(b + Vector3(0, 0.1, 2.0), 7.5, "a_esya", 0.0, 0.8, 1600)
	# 2) izler
	var e := b + Vector3(0, 0, 14)
	var iz: Array = W.IZ_MODEL.keys()
	for i in iz.size():
		W.make("clue", e + Vector3((i % 5) * 2.6 - 5.2, 0, (i / 5) * 2.8), 0.0, i, "x", {"ck": iz[i]})
	await cek(e + Vector3(0, 0, 2.6), 11.0, "b_iz", 0.0, 0.8, 1600)
	# 3) noktalar, masa, çuval, sandık yığını, fener
	var f := b + Vector3(0, 0, 30)
	var no := [["spot", {"style": "chest"}], ["spot", {"style": "scrollstand"}], ["spot", {"style": "pod"}], ["spot", {"style": "peak"}], ["spot", {"style": "stone"}], ["lamp", {}], ["book", {}], ["book", {"look": "harita"}], ["book", {"look": "mektup"}], ["sack", {}], ["crate", {}], ["scroll", {}]]
	for i in no.size():
		W.make(no[i][0], f + Vector3((i % 6) * 2.6 - 6.5, 0, (i / 6) * 3.5), 0.0, i, "x", no[i][1])
	await cek(f + Vector3(0, 0.6, 1.8), 12.0, "c_nokta", 0.0, 0.5, 1600)
	# 4) tarla, bahçe, barikat, yangın
	var fd: Dictionary = W.field(b + Vector3(40, 0, 0))
	await cek(fd["root"].global_position, 13.0, "d_tarla", 0.5, 0.45)
	print("SO tarla cizim ", fd["root"].find_children("*", "GeometryInstance3D", true, false).size())
	var gd: Dictionary = W.garden(b + Vector3(40, 0, 25), 6)
	await cek(gd["root"].global_position, 10.0, "e_bahce", 0.5, 0.5)
	var bd: Dictionary = W.barricade(b + Vector3(70, 0, 0))
	await cek(bd["root"].global_position, 14.0, "f_barikat", 2.4, 0.4)
	var yd: Dictionary = W.fire_site(b + Vector3(70, 0, 30), "x")
	await cek(yd["root"].global_position + Vector3.UP, 12.0, "g_yangin", 0.4, 0.35)
	# 5) elde / hareketli parçalar
	var g := b + Vector3(-20, 1.0, 0)
	var L := []
	for k in ["herb_basket", "book", "scroll", "letter", "band", "pouch", "dango", "x"]:
		L.append(W._item(k))
	for k in 3:
		L.append(W._snack(k)["root"])
	for k in ["kunai", "brush", "hoe"]:
		L.append(W._wprop({}, k))
	L.append(W._fish_mesh(0.5, "gv_balik_0")); W.add_child(L[-1]); L[-1].top_level = true
	L.append(W._bucket()); W.add_child(L[-1]); L[-1].top_level = true
	for i in L.size():
		L[i].global_position = g + Vector3((i % 6) * 0.45 - 1.1, 0.9 - (i / 6) * 0.45, 0)
	await cek(g + Vector3(0, 0.45, 0), 3.0, "h_elde", 0.0, 0.25, 1600)
	print("SO BITTI")
	get_tree().quit()
