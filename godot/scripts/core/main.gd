extends Node3D
## Ana akış: yükleme -> ana menü -> karakter yaratma / kayıt yükleme -> oyun.

var world: GameWorld
var player: Player
var menu_cam: Camera3D
var _menu_resim: CanvasLayer   # ana menünün arka resmi (canlı köy çizilmez)
var menu_t = 0.0
const ShaderWarm = preload("res://scripts/combat/shader_warm.gd")   # efekt gölgelendiricilerini menüde önceden derler
const MENU_VIEW := 1.5   # ana menünün yüksek kamerasında Konoha'nın görünürlük mesafeleri bu katsayıyla uzar (pencereler görünsün)
var _menu_boost: Array[int] = []   # uzatılan düğümler (düğüm kimliği); boşsa uzatma yok
var mode = "loading"  # loading | menu | creator | game
var loading: Control
var creator_state = {}
var preview: CharacterModel
var preview_yaw = 0.0
var actors: Node3D
var test_script = ""
var void_busy := false
var shot_dir = ""


class Router extends Node:
	var m: Node
	func _unhandled_input(e: InputEvent) -> void:
		m._route(e)


## Yerdeki izler (kavruk, kor, çatlak: Decal) canlıların üstüne boyanmaz (2026-12-29 kullanıcı: "ateş / yıldırım efekti karakterin
## üstüne geliyor"). Kural tek yerde: karakter mesh'leri katman 4'te (hayvanlarla aynı; sokak fenerleri 1|4 aydınlatır), izler 4'e değmez.
const CANLI_KATMAN := 4

func _iz_katmani(n: Node) -> void:
	if n is Decal or n is MeshInstance3D:
		_iz_katmani_uygula.call_deferred(n.get_instance_id())


func _iz_katmani_uygula(id: int) -> void:
	var n = instance_from_id(id)
	if n == null:
		return
	if n is Decal:
		n.cull_mask &= ~CANLI_KATMAN
		return
	var a: Node = n.get_parent()
	while a != null:
		if a is CharacterModel:
			if n.layers != 0:   # 0: bir teknik geçici gizlemiş
				n.layers = CANLI_KATMAN
			return
		a = a.get_parent()


func _ready() -> void:
	print("AÇILIŞ ana sahne: %.1f sn" % (Time.get_ticks_msec() / 1000.0))
	var r = Router.new()
	r.m = self
	r.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(r)
	_setup_input()
	get_tree().node_added.connect(_iz_katmani)
	if preload("res://scripts/core/doku_kis.gd").gerekli():   # zayıf kart: büyük dokuların en ayrıntılı katmanı bellekten atılır
		var dk = preload("res://scripts/core/doku_kis.gd").new()
		dk.name = "DokuKis"
		dk.process_mode = Node.PROCESS_MODE_ALWAYS
		add_child(dk)
	var kol = preload("res://scripts/core/controller_native.gd").new()
	kol.name = "OyunKolu"
	kol.host = self
	add_child(kol)
	_parse_args()
	if test_script.ends_with("test_gdcheck.gd"):   # sözdizimi denetimi: dünya kurulmadan çalışır ve çıkar (tools/gdcheck.py)
		var gdc = Node.new()
		gdc.set_script(load(test_script))
		add_child(gdc)
		return
	Game.yukleme_basladi()
	Game.boot_log("betikler hazır")
	_show_loading()
	await get_tree().process_frame
	Game.boot_log("ilk kare çizildi")
	await preload("res://scripts/core/disk_isit.gd").new().calis(get_tree(), func(v: float): _loading_progress(v * 0.02, "Yavaş disk: oyun dosyaları belleğe alınıyor"))
	world = GameWorld.new()
	world.name = "World"
	add_child(world)
	await world.build(func(v, label): _loading_progress(v, label))
	# kıyafet kabuklarını yükleme ekranında hazırla (oyunda ilk NPC'de takılma olmasın)
	_loading_progress(0.98, "Ninjalar giydiriliyor")
	await get_tree().process_frame
	await _warm_characters()
	# jutsu efekt shader/parçacıklarını önceden derle (ilk yayında 50-140 ms takılma olmasın)
	_loading_progress(0.99, "Jutsu efektleri hazırlanıyor")
	await VFX.warmup()
	await LazyFx.warm_core()   # her karede çalışan sistemler (oyunda ilk çağrı donması); dünya kurulurken DEĞİL: arka planda derleme açılışı kilitliyordu
	Game.boot_log("sistemler hazır")
	print("AÇILIŞ efekt ısıtma bitti: %.1f sn" % (Time.get_ticks_msec() / 1000.0))
	actors = Node3D.new()
	actors.name = "Actors"
	add_child(actors)
	Spawner.flush(actors)
	var life = preload("res://scripts/world/village_life.gd").new()
	life.name = "VillageLife"
	actors.add_child(life)
	var squad = preload("res://scripts/core/squad.gd").new()
	squad.name = "GeninSquad"
	actors.add_child(squad)
	var pupils = preload("res://scripts/core/pupil_squad.gd").new()
	pupils.name = "PupilSquad"   # jōnin olunca kendi genin takımın
	actors.add_child(pupils)
	var teams = preload("res://scripts/world/ambient_teams.gd").new()
	teams.name = "AmbientTeams"   # çevrede gezen başka ninja takımları
	actors.add_child(teams)
	var friends = preload("res://scripts/core/friends.gd").new()
	friends.name = "Friends"
	actors.add_child(friends)
	var wpeople = preload("res://scripts/core/world_people.gd").new()
	wpeople.name = "WorldPeople"   # dünya nüfusu: kalıcı ninjalar, kendi hayatları, Bingo kaçakları onlardan
	actors.add_child(wpeople)
	var crime = preload("res://scripts/core/crime.gd").new()
	crime.name = "Crime"
	actors.add_child(crime)
	HizliTur.birak()   # açılışta arka planda istenen dosyaların başvuruları
	loading.queue_free()
	_yukleme(false)
	menu_cam = Camera3D.new()
	menu_cam.far = 5000.0
	add_child(menu_cam)
	menu_cam.current = true
	world.env.attach_post(menu_cam)
	if test_script != "":
		_run_test()
		return
	to_main_menu()
	Game.boot_log("menü açıldı")
	Game.boot_menu_reached()
	get_tree().create_timer(3.0).timeout.connect(func():
		if loading == null:   # menü gerçekten çizildi (hemen Devam'a basıldıysa o yüklemenin sonunda biter)
			Game.yukleme_bitti())
	ShaderWarm.start(self)   # jutsu efekt gölgelendiricileri menüde önceden derlenir (ilk atışta 0,1-3,7 sn donma)
	var upd = LazyFx.g("Updater").new()   # ana exe: GitHub'da yeni sürüm varsa sorar, indirip kendini günceller
	upd.name = "Updater"
	add_child(upd)
	upd.check()
	if LazyFx.g("DiscordPresence").enabled():   # Discord'da "Oynuyor: Chakra Warriors" (Ayarlar > Genel'den kapanır)
		var dc = LazyFx.g("DiscordPresence").new()
		dc.name = "DiscordPresence"
		add_child(dc)


func _parse_args() -> void:
	# beceri deneme exe'si (ShinobiYolu_SKILLTEST.exe): menüsüz deneme modu
	if OS.get_executable_path().get_file().to_upper().contains("SKILLTEST") or "--sandbox" in OS.get_cmdline_user_args():
		test_script = "res://scripts/core/sandbox.gd"
	# arena deneme exe'si (ShinobiYolu_ARENA.exe): menüsüz bire bir dövüş arenası, yeni dövüş kuralları açık
	if OS.get_executable_path().get_file().to_upper().contains("ARENA") or "--arena" in OS.get_cmdline_user_args():
		test_script = "res://scripts/core/arena.gd"
	# yeni Konoha gezme deneme exe'si (ShinobiYolu_KONOHA.exe): Blender köyü kurulur, oyuncu içinde yürür
	if OS.get_executable_path().get_file().to_upper().contains("KONOHA"):
		test_script = "res://tests/test_konoha_bl.gd"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--test="):
			test_script = a.substr(7)
			# test pencereleri ekranda görünür (kullanıcı izleyebilsin) ama odağı çalmaz
			DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)
		elif a.begins_with("--shots="):
			shot_dir = a.substr(8)


# ------------------------------------------------------------------ tuşlar
func _setup_input() -> void:
	# menüler kendi kendine aşağı kayıyordu: kaymış bir gamepad çubuğu / eksen sürekli ui_down gönderiyor.
	# Menü odak gezintisinden analog eksenleri çıkar (ok tuşları ve d-pad kalır)
	for ua in ["ui_up", "ui_down", "ui_left", "ui_right", "ui_focus_next", "ui_focus_prev"]:
		if InputMap.has_action(ua):
			for ev in InputMap.action_get_events(ua):
				if ev is InputEventJoypadMotion:
					InputMap.action_erase_event(ua, ev)
	Keys.setup()   # eylemler, oyuncunun atadığı tuşlar (Kontroller ekranı)


# ------------------------------------------------------------------ yükleme
## yükleme ekranı açıkken kareler ekran tazelemesini / FPS sınırını beklemez (game.gd _fps_tick)
func _yukleme(acik: bool) -> void:
	Game.yukleniyor = acik
	Game.apply_frame()


func _show_loading() -> void:
	loading = preload("res://scripts/ui/loading_screen.gd").new()   # sumi-e dağ manzarası, dönen ipuçları, fırça ilerleme (scripts/ui/loading_screen.gd)
	Hud.root.add_child(loading)
	_yukleme(true)


var _acilis_ad := ""
var _acilis_ms := 0
func _loading_progress(v: float, label: String, ek := "") -> void:
	if _acilis_ms == 0:
		print("AÇILIŞ motor ve betikler: %.1f sn" % (Time.get_ticks_msec() / 1000.0))
	if label != _acilis_ad:   # açılışın hangi aşaması ne kadar sürüyor: oyuncunun kaydından okunur
		var ms := Time.get_ticks_msec()
		if _acilis_ad != "" and ms - _acilis_ms > 300:
			print("AÇILIŞ %s: %.1f sn, bellek %d MB" % [_acilis_ad, (ms - _acilis_ms) / 1000.0, OS.get_static_memory_usage() >> 20])
		_acilis_ad = label
		Game.boot_log("%d%% %s" % [int(v * 100.0), label])
		_acilis_ms = ms
	if loading:
		(loading.find_child("L", true, false) as Label).text = LazyFx.g("Lang").t(label) + "..." + ek   # "..." eklenince çeviri kaydı bulunmuyordu: İngilizce oyunda aşamalar Türkçe kalıyordu
		(loading.find_child("B", true, false) as ProgressBar).value = v


# ------------------------------------------------------------------ menü
## Oyun oturumu sayacı: menüye dönünce / yeni oyun başlayınca artar. Yükleme beklerken değiştiyse o yükleme bırakılır
## (eskiden arkada sürüyordu: olmayan oyuncuya hata, menüde kalan yükleme ekranı, sonra açılan oyuna karışma)
var _session := 0


func _end_loading() -> void:
	BuildSites.boost = false
	CharacterModel.hizli = false
	ShaderWarm.fast = false
	_perde_arkasi(false)
	if loading != null and is_instance_valid(loading):
		loading.queue_free()
	loading = null
	_yukleme(false)


func to_main_menu() -> void:
	if mode == "game":
		_session += 1
		_end_loading()
	if player:
		if LazyFx.g("BijuModes").tier > 0:
			LazyFx.g("BijuModes").stop()   # açık canavar modu bu karakterde kapanır (Baryon bedeli bu kayda yazılır, sonraki yuvaya değil)
		Game.save_game()
		Buffs.reset()
		LazyFx.g("Modes").reset_state()
		player.queue_free()
		player = null
		Game.player = null
	if preview:
		preview.queue_free()
		preview = null
	# oturumun düşmanlığı sonraki oyuna taşınmaz: köy alarmı, saldırılan kişiler, peşindeki düşmanlar temizlenir
	LazyFx.g("Crime").inst().clear_session()
	Orgs.clear_session()
	TailedBeasts.clear_session()
	Missions.bb_session_end()   # Bingo canlı av tablosu: düğümleri aşağıda silinir, yeni oturumda aynı kimlikle yeniden doğsun (#79)
	for f in get_tree().get_nodes_in_group("fighters"):
		if is_instance_valid(f) and f is Enemy and not f.is_dead() and (f.has_meta("village_guard") or f.has_meta("hunter_nin")):
			f.queue_free()
		elif is_instance_valid(f) and f is Enemy and not f.is_dead() and not bool(f.arch.get("respawn", true)):
			f.queue_free()   # görev / olay / baskın düşmanı: o oyuna aitti
		elif is_instance_valid(f) and f is Enemy and not f.is_dead() and f.target != null:
			f.lose_target(60.0)
			f.state = "idle"
	# sahnedeki insanlar önceki oyunun kayıtlarını taşır (sana bakışı, dostluk, kan davası): hepsi kalkar, yeni oyun
	# kendi dünyasından yeniden doldurur (2026-11-28: "Ironman öldüm, kayıt silindi ama önceki oyundaki her şey duruyor")
	for v in get_tree().get_nodes_in_group("talkers"):
		if is_instance_valid(v) and (v is Villager or v.has_meta("world_person") or v.has_meta("friend_id")):
			v.queue_free()
	for f in get_tree().get_nodes_in_group("fighters"):
		if is_instance_valid(f) and f is Enemy and (f.has_meta("world_person") or f.has_meta("friend_id") or f.has_meta("kage_of")):
			f.queue_free()
	WorldDay._stage.clear()
	WorldDay._groups.clear()
	WorldDay._seen.clear()
	WorldPeople._active.clear()
	if is_instance_valid(WorldDay.vl):
		WorldDay.vl.npcs.clear()
		WorldDay.vl.active_sites.clear()
		WorldDay.vl.queue.clear()
		WorldDay.vl._planned.clear()
		WorldDay.vl._pend.clear()
		WorldDay.vl.current = ""
	mode = "menu"
	_menu_sessiz(true)
	if _menu_resim == null:
		_menu_resim_kur()
	if Interiors.inst:
		if Interiors.inst.inside != "" or Interiors.inst.busy:
			Interiors.inst.abort()   # odadan / kapıdan geçerken çıkıldı: süren geçiş sonraki oyuna kalmasın
		Interiors.inst.hide_room()
	menu_cam.fov = 75.0
	menu_cam.h_offset = 0.0
	Game.paused = false
	get_tree().paused = false
	Hud.show_game_hud(false)
	menu_cam.current = true
	world.env.attach_post(menu_cam)
	Game.mouse(false)
	LazyFx.g("Menus").main_menu(self)
	Sfx.music("muz_menu")


## Menü kamerası dünyanın içinde duruyor: Konoha şelalesinin uğultusu menüde duyuluyordu. Dinleyici menüdeyken göğe alınır.
var _menu_kulak: AudioListener3D = null
func _menu_sessiz(on: bool) -> void:
	if on:
		if _menu_kulak == null:
			_menu_kulak = AudioListener3D.new()
			add_child(_menu_kulak)
			_menu_kulak.global_position = Vector3(0, 9000, 0)
		_menu_kulak.make_current()
	elif _menu_kulak != null:
		_menu_kulak.clear_current()


func _menu_resim_kur() -> void:
	_menu_resim = CanvasLayer.new()
	_menu_resim.layer = -1
	_menu_resim.visible = false
	var r := TextureRect.new()
	r.texture = load("res://assets/ui/menu_bg.jpg")
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_menu_resim.add_child(r)
	add_child(_menu_resim)


## Menüde uzat, oyuna girerken geri al. Köy önbelleğine girmesin diye yalnız kurulmuş köyde ve düğüme iz yazmadan;
## geri alma bölerek yapılır (menüde kalite değişirse Game.rescale_view'in verdiği oran korunur).
func _menu_view(on: bool) -> void:
	if on:
		if not _menu_boost.is_empty() or Builder.dressing > 0 or world == null:
			return
		var k: Node = world.get_node_or_null("Sites/Konoha")
		if k == null:
			return
		for g in k.find_children("*", "GeometryInstance3D", true, false):
			if g.visibility_range_end > 0.0:
				g.visibility_range_end *= MENU_VIEW
				g.visibility_range_begin *= MENU_VIEW
				_menu_boost.append(g.get_instance_id())
		preload("res://scripts/world/mm_sleep.gd").rev += 1
	else:
		for id in _menu_boost:
			var g = instance_from_id(id)
			if g != null:
				g.visibility_range_end /= MENU_VIEW
				g.visibility_range_begin /= MENU_VIEW
		_menu_boost.clear()
		preload("res://scripts/world/mm_sleep.gd").rev += 1


func back_to_menu() -> void:
	if preview:
		preview.queue_free()
		preview = null
	to_main_menu()


func start_creator(slot: int) -> void:
	mode = "creator"
	_menu_sessiz(false)
	creator_state = {"slot": slot, "name": "", "gender": "m", "clan": "none", "soy": "", "element": "katon", "village": "konoha", "hair_style": "diken",
		"hair": Color(0.3, 0.2, 0.12), "top": Color(0.15, 0.2, 0.33), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17),
		"top_style": "ceket", "pants_style": "ninja",
		"skin": Color(0.96, 0.8, 0.66), "eye": Color(0.25, 0.45, 0.8)}
	_update_preview()
	LazyFx.g("Menus").creator(self, creator_state, _update_preview, _start_new_game.bind(true))


## Hayat Modu: zarla çekilen hayat yaratıcı ekranına uğramadan başlar (görünüş de rastgele)
func start_life(h: Dictionary) -> void:
	if loading != null:
		return
	var renk := [Color(0.08, 0.07, 0.08), Color(0.3, 0.2, 0.12), Color(0.45, 0.28, 0.14), Color(0.75, 0.6, 0.3), Color(0.5, 0.1, 0.08), Color(0.7, 0.72, 0.75)]
	var ten := [Color(0.96, 0.8, 0.66), Color(0.92, 0.74, 0.58), Color(0.8, 0.6, 0.45), Color(0.6, 0.43, 0.32)]
	creator_state = {"slot": Game.Kayitlar.bos(), "name": h["name"], "gender": h["gender"], "clan": h["clan"], "soy": h["soy"], "element": h["element"], "village": h["village"],
		"hair_style": "diken", "hair": renk.pick_random(), "top": Color.from_hsv(randf(), 0.45, 0.35), "top2": Color(0.15, 0.15, 0.17), "pants": Color(0.15, 0.15, 0.17),
		"top_style": "ceket", "pants_style": "ninja", "skin": ten.pick_random(), "eye": Color.from_hsv(randf(), 0.5, 0.55), "hayat": h, "ironman": bool(h.get("ironman", false))}
	await _start_new_game(true)


func _creator_look() -> Dictionary:
	var s = creator_state
	if CharacterModel.VROID_ON:
		LazyFx.g("Menus")._vr_ensure(s)   # oyuncunun VRoid yüzü / saçı baştan belli (kayda girer)
	var eye: Color = s["eye"]
	if Data.clans.has(s["clan"]) and s["clan"] in ["uchiha", "hyuga", "aburame", "otsutsuki"]:
		var e: Array = Data.clans[s["clan"]]["eye"]
		eye = Color(e[0], e[1], e[2])
	var ss: Array = LazyFx.g("Gear").start_sets(String(s["gender"]))
	if not String(s.get("start_set", "")) in ss:   # ilk açılış / cinsiyet değişti: o cinsin ilk kıyafeti
		s["start_set"] = ss[0]
	var L = {"gender": s["gender"], "hair_style": s["hair_style"], "hair": s["hair"], "skin": s["skin"], "eye": eye, "band": null, "age": "child", "village": s.get("village", "konoha"),
		"start_set": s["start_set"]}
	LazyFx.g("Gear").preview_set_look(L, String(L["start_set"]))   # seçilen set önizlemede giyili
	L["top"] = s["top"]   # üst rengi: setin üst giysisi
	L["pants"] = s.get("pants", L.get("pants", Color(0.15, 0.15, 0.17)))   # alt rengi: pantolon
	# elle yapılmış setler rengi boyadan alır (look.top/pants'ı okumaz): seçilen üst / alt rengi önizlemede de boya olarak
	L["set_dye"] = [(s["top"] as Color).to_html(false) if s.get("dyed_top", false) else "", (s.get("pants", Color.BLACK) as Color).to_html(false) if s.get("dyed_pants", false) else ""]
	L["face_id"] = int(s.get("face_base", 0))
	L["face_cut"] = 0
	L["eye_art"] = maxi(0, CharacterModel.eye_art_names().find(String(s.get("eye_art", ""))))
	L["face_v"] = CharacterModel.face_from_parts(String(s.get("face_eye", "Sade")), String(s.get("face_brow", "Sade")), String(s.get("face_head", "Sade")),
		String(s.get("face_iris", "Normal")), String(s.get("face_mouth", "Normal")))
	for fk in ["mouth_art", "fs_eg", "fs_eh", "fs_es", "fs_nh", "fs_mh", "fs_jw", "fs_ch"]:   # yeni model yüz ayarları
		if s.has(fk):
			L[fk] = int(s[fk])
	for s2 in CharacterModel.SAC2_KEYS:   # iki renkli saç
		if s.has(s2):
			L[s2] = s[s2]
	if String(s["gender"]) == "m" and String(s.get("beard", "yok")) != "yok":   # sakal: yaşı gelince çıkar
		L["beard"] = String(s["beard"])
	L["face_paint"] = String(s.get("face_paint", CharacterModel.CLAN_FACE_PAINT.get(String(s["clan"]), "yok")))
	L["face_paint_col"] = CharacterModel.FACE_PAINT_COLORS.get(String(s.get("face_paint_col_name", "Doğal")), Color(0, 0, 0, 0))
	if CharacterModel.VROID_ON and s.get("vr") is Dictionary:
		L["vr"] = (s["vr"] as Dictionary).duplicate(true)   # VRoid yüz / göz / beden ayarları (kayda JSON olarak girer)
	return L


func _update_preview() -> void:
	if preview:
		preview.queue_free()
	preview = CharacterModel.new()
	add_child(preview)
	var cl = _creator_look()
	cl["own_hair"] = true
	cl["sakal_onizle"] = true
	preview.setup(cl)
	# arka plan: seçilen köyün renklerinde shinobi evi (gökte kurulan oda)
	var base: Vector3
	if Interiors.inst:
		base = Interiors.inst.show_room(String(creator_state.get("village", "konoha")))
	else:
		var v = Game.village("konoha")
		base = Game.from_map(Vector2(v["x"] - 120, v["y"] + 175 - 32))
	preview.global_position = base
	preview.rotation.y = PI + preview_yaw   # kameraya (kapı yönüne) bakar
	preview.play("idle")
	_frame_creator_cam(LazyFx.g("Menus")._cfocus == "")   # bir ayar değişince kamera o bölgeye kayarak yaklaşır


## Yaratıcıda değiştirilen ayar -> kameranın yaklaşacağı bölge
const CREATOR_FOCUS := {"eye_art": "eye", "face_eye": "eye", "face_iris": "eye", "eye": "eye", "face_brow": "brow", "face_mouth": "mouth",
	"face_base": "face", "face_head": "face", "mouth_art": "mouth", "fs_mh": "mouth", "fs_nh": "face", "fs_eg": "eye", "fs_eh": "eye", "fs_es": "eye", "fs_jw": "face", "fs_ch": "face", "face_paint": "face", "face_paint_col_name": "face", "skin": "face",
	"hair_style": "hair", "hair": "hair", "sac2": "hair", "sac2_c": "hair", "sac2_n": "hair", "sac2_k": "hair", "beard": "mouth", "top": "top", "pants": "pants",
	"vr_Hazır Takımlar": "face", "vr_Saç": "hair", "vr_Yüz": "face", "vr_Göz": "eye", "vr_Kaş": "brow", "vr_Burun": "face", "vr_Ağız": "mouth", "vr_Kulak": "face",
	"vr_Beden": "body", "vr_Renk": "face"}


## Odak noktası ve uzaklık: baş / boyun / kalça kemiklerinden (çocuk-yetişkin ölçeği kendiliğinden doğru); [hedef, uzaklık]
func _creator_focus() -> Array:
	var base: Vector3 = preview.global_position
	var region = CREATOR_FOCUS.get(LazyFx.g("Menus")._cfocus, "")
	if region == "":
		var close = LazyFx.g("Menus")._ctab == "gorunum"
		return [base + Vector3(0, 1.12 if close else 0.78, 0), 2.3 if close else 3.7]
	var sk: Skeleton3D = preview.skel
	var bone = func(n: String, fb: Vector3) -> Vector3:
		if sk == null or not is_instance_valid(sk):
			return fb
		var i = sk.find_bone(n)
		return sk.global_transform * sk.get_bone_global_pose(i).origin if i >= 0 else fb   # o anki duruş (bekleme animasyonunda baş eğik)
	var head: Vector3 = bone.call("Head", base + Vector3(0, 1.2, 0))
	var neck: Vector3 = bone.call("Neck", head - Vector3(0, 0.08, 0))
	var hips: Vector3 = bone.call("Hips", base + Vector3(0, 0.7, 0))
	var u := maxf(head.y - neck.y, 0.04)   # baş ölçeği: boyun -> baş kemiği
	var c := Vector3(head.x, 0, head.z)
	match region:
		"eye":
			return [c + Vector3(0, head.y + u * 0.35, 0), 0.62]
		"brow":
			return [c + Vector3(0, head.y + u * 0.8, 0), 0.62]
		"mouth":
			return [c + Vector3(0, head.y - u * 0.5, 0), 0.66]
		"face":
			return [c + Vector3(0, head.y + u * 0.2, 0), 0.95]
		"hair":
			return [c + Vector3(0, head.y + u * 1.5, 0), 1.3]
		"top":
			return [c + Vector3(0, lerpf(hips.y, neck.y, 0.55), 0), 1.75]
		"pants":
			return [Vector3(base.x, lerpf(base.y, hips.y, 0.6), base.z), 2.0]
		"body":
			return [base + Vector3(0, 0.78, 0), 3.4]
	return [base + Vector3(0, 1.12, 0), 2.3]


## Yaratıcı kamerası: karakter sol paneli değil ekranın sağ boş alanını ortalar; Görünüm sekmesinde yüze yaklaşır,
## bir ayar değişince o bölgeye (göz, kaş, ağız, saç, gövde, bacak) yaklaşır
func _frame_creator_cam(snap := false) -> void:
	if preview == null:
		return
	# yaratıcıda kamera hep menü kamerası (oyundan menüye dönünce başka kamera etkin kalıp karakter görünmüyordu)
	if not menu_cam.current:
		menu_cam.current = true
		if world and world.env:
			world.env.attach_post(menu_cam)
	if not snap and LazyFx.g("Menus")._cfocus != "":
		# yeni önizleme modeli ilk karede dinlenme duruşunda: bekleme animasyonu başı yerine oturtunca ölç
		await get_tree().process_frame
		await get_tree().process_frame
		if preview == null or not is_instance_valid(preview):
			return
	var f = _creator_focus()
	var target: Vector3 = f[0]
	var dist: float = f[1]
	menu_cam.fov = 38.0
	var vp = get_viewport().get_visible_rect().size
	var aspect = vp.x / maxf(vp.y, 1.0)
	# panelin sağındaki alanın ortası ~ekranın %66'sı: kamerayı yana kaydır (h_offset), karakter sağa geçer
	var half_w = dist * tan(deg_to_rad(menu_cam.fov * 0.5)) * aspect
	var to = Transform3D(Basis.IDENTITY, target + Vector3(0, 0.08 * dist / 3.7, dist)).looking_at(target, Vector3.UP)
	var hoff = -half_w * 0.36
	if snap:
		menu_cam.global_transform = to
		menu_cam.h_offset = hoff
		return
	var tw = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(menu_cam, "global_transform", to, 0.45)
	tw.tween_property(menu_cam, "h_offset", hoff, 0.45)


## from_creator: yalnız karakter yaratıcısından başlayan yeni oyun (arena / deneme alanı / soy devri değil)
func _start_new_game(from_creator := false) -> void:
	var s = creator_state
	if String(s["name"]).strip_edges() == "":
		s["name"] = ["Kaito", "Hiro", "Ren", "Sora", "Aki", "Yuki"].pick_random()
	Hud.portre_sifirla()
	LazyFx.g("OrgSefer").sifirla()
	LazyFx.g("OrgHayat").sifirla()
	Game.profile = Progress.new_profile({"slot": s["slot"], "name": s["name"], "gender": s["gender"], "clan": s["clan"], "soy": s.get("soy", "") if s["clan"] == "none" else "", "sand_line": String(s.get("sand_line", "suna")),
		"element": s["element"], "look": _creator_look(), "village": s.get("village", "konoha")})
	Game.profile["pos"] = null
	if from_creator:
		world.env.time_of_day = 0.35   # yaratıcıda seçilen ışık oyuna taşınmaz: yeni oyun sabah başlar
	if bool(s.get("ironman", false)):
		Game.profile["ironman"] = true
	LazyFx.g("AtaDefteri").basla(int(s["slot"]), String(s.get("ata", "")), String(s.get("ata_bag", "")))   # eski karakterlerin hatırlanır
	Game.profile["yil_dk"] = int(s.get("yil_dk", 80))   # yaşlanma hızı (yaratma ekranı)
	var hayat: Dictionary = s.get("hayat", {})
	if not hayat.is_empty():
		preload("res://scripts/core/hayat.gd").uygula(hayat)
	Buffs.reset()
	if String(s.get("origin", "")) == "orphan" and String(s.get("village", "")) == "ame":
		Progress.orphan_setup()   # Ame savaş yetimi: Rinnegan, ailesiz, yetim takımı
	Progress.refresh_story()
	if not await _begin_game(Progress.home_spawn()):
		return
	# 2026-12-04 (kullanıcı: "oyuna evde başlayalım, rastgele sokak yerine"): kendi evinin içinde uyanırsın (ailen evde);
	# yetim kökeninin evi yok, o kendi başlangıcında kalır
	if not Game.profile.get("orphan_start", false):
		var hd: Vector3 = HomeLife.door_pos()
		if hd != Vector3.INF:
			for it in Interact.items:
				if String(it.get("room", "")) == "home_player" and not it.get("interior", false) and String(it.get("home_of", Progress.home())) == Progress.home():
					Game.player.global_position = it.get("out", it["pos"]) + Vector3(0, 0.5, 0)
					var ses := _session
					await Interiors.inst.enter(it)
					if ses != _session:
						return
					break
	var vname = String(Game.village(Progress.home()).get("name", "Konoha"))
	if Game.profile.get("orphan_start", false):
		Hud.banner(vname.to_upper(), "Savaş yetimi %s'nin hikâyesi başlıyor" % s["name"], LazyFx.g("UI").ACCENT)
	else:
		Hud.banner(vname.to_upper(), "Akademi öğrencisi %s'nin hikâyesi başlıyor" % s["name"], LazyFx.g("UI").ACCENT)
	if from_creator and not Game.profile.get("orphan_start", false):
		get_tree().create_timer(6.5).timeout.connect(func():
			var ft: String = LazyFx.g("Kin").fate_text()
			if ft != "":
				Hud.msg(ft, Color(0.95, 0.88, 0.72), 11.0))
	# %1 doğuştan jinchūriki (serbest bir canavar bebekken içine mühürlenmiş); afiş köy afişinden sonra
	var jb = ""
	if not hayat.is_empty():   # hayat modunda zar pencerede atıldı: ne yazıyorsa o
		if String(hayat["jin"]) != "":
			# roll_birth_jinchuriki değil: o, canavar dünyada gezer görünüyorsa sessizce BAŞKASINI seçiyordu (pencerede Shukaku, içte Kurama)
			jb = String(hayat["jin"])
			var gezen = TailedBeasts.spawned.get(jb)
			if gezen != null and is_instance_valid(gezen):
				gezen.queue_free()
			TailedBeasts.spawned.erase(jb)
			TailedBeasts.make_jinchuriki(jb, true)
			Game.profile["jin_birth"] = jb
	elif from_creator:
		jb = TailedBeasts.roll_birth_jinchuriki()
	if jb != "":
		get_tree().create_timer(4.0).timeout.connect(TailedBeasts.birth_banner.bind(jb))


func load_slot(slot: int) -> void:
	if loading != null:
		return   # yükleme sürüyor: ikinci tıklama yeni bir oyun başlatmasın
	_show_loading()   # önce yükleme ekranı çizilir: kaydın okunması menüde donma gibi görünüyordu
	_loading_progress(0.02, "Kayıt okunuyor")
	for i in 2:
		await get_tree().process_frame
	if not Game.load_game(slot):
		loading.queue_free()
		loading = null
		_yukleme(false)
		Hud.msg(Lang.t("Kayıt açılamadı. Karakterler listesinden bir geri dönüş noktası seçebilirsin."), Color(1, 0.5, 0.4), 6.0)
		return
	LazyFx.g("Journal").migrate(Game.profile)   # eski kayıtlardaki Naruto hikâye adımları -> serbest oyun
	var pos = Game.profile.get("pos")
	var p: Vector3
	if Game.yer_saglam(pos) and float(pos[1]) < 3000.0:   # eski kayıt zihin dünyasında (y 7000) kalmışsa evde başla
		p = Vector3(pos[0], pos[1], pos[2])
	else:
		p = Progress.home_spawn()
	world.env.time_of_day = float(Game.profile.get("time", 0.35))
	await _begin_game(p)


var perf_panel: Control


## Oyuncunun kendi görünüşü (saç, kıyafet) açılışta bir kez gizlice kurulur: klon / kılık teknikleri ilk atışta gövdeyi sıfırdan hesaplamaz
func _prewarm_player_look() -> void:
	if player == null or player.model == null:
		return
	var m = CharacterModel.new()
	m.visible = false
	add_child(m)
	m.setup(player.model.look.duplicate())
	await get_tree().create_timer(1.0).timeout
	if is_instance_valid(m):
		m.queue_free()


var _cekim: Node = null


func _make_perf_panel() -> void:
	var cl = CanvasLayer.new()
	cl.set_meta("oyun_ui", true)
	cl.layer = 120
	add_child(cl)
	perf_panel = preload("res://scripts/ui/perf_panel.gd").new()
	cl.add_child(perf_panel)


## false: yükleme bitmeden menüye dönüldü / başka oyun açıldı (çağıran devam etmez)
func _begin_game(pos: Vector3) -> bool:
	_session += 1
	var ses := _session
	get_tree().create_timer(2.5).timeout.connect(_prewarm_player_look)
	get_tree().create_timer(4.0).timeout.connect(func(): LazyFx.g("Contracts").prewarm())
	if perf_panel == null:
		_make_perf_panel()   # gizliyken de toplar: oturum grafiği baştan dolar
	if preview:
		preview.queue_free()
		preview = null
	if Interiors.inst:
		Interiors.inst.hide_room()
	LazyFx.g("Menus").clear()
	# doğuştan gelenler (kan soyu / klan doğası, klan teknikleri) ilk andan uyanık; kanının dövüş tarzı da kendiliğinden seçili gelir
	Progress.clan_unlocks(false)
	if not Game.profile.has("fight_style"):
		var fs: Array = LazyFx.g("FightingStyles").available(Game.profile)
		Game.profile["fight_style"] = String(fs[1]) if fs.size() > 1 else ""
	# JSON'dan gelen renkleri Color'a çevir
	var look: Dictionary = Game.profile["look"]
	for k in look.keys():
		if look[k] is String and String(look[k]).begins_with("("):
			look[k] = str_to_var("Color" + look[k])
	# eski kayıtlar: yüz boyası alanı yoksa klanın kanon boyası (Inuzuka dişleri vb.)
	if not look.has("face_paint"):
		look["face_paint"] = CharacterModel.CLAN_FACE_PAINT.get(String(Game.profile.get("clan", "none")), "yok")
	# eski kayıtlar: köy/itibar alanları yoksa Konoha
	if not Game.profile.has("village"):
		Game.profile["village"] = "konoha"
	if not Game.profile.has("rep"):
		Game.profile["rep"] = {}
	# kaldırılan klanlar (Bakuha -> Patlayıcı Kil Yolu; uydurma Ikazuchi/Kakō -> klansız kan soyu, Hōki -> Kök: Mürekkep Yolu,
	# Iwao/Kazahana/Kaminarimon -> köy eğitmeni): eski kayıt klansız devam eder, öğrenilmiş teknikler kalır
	var old_clan = String(Game.profile.get("clan", "none"))
	if not Data.clans.has(old_clan):
		Game.profile["clan"] = "none"
		var to_soy = {"ikazuchi": "ranton", "kako": "yoton"}
		if to_soy.has(old_clan) and String(Game.profile.get("soy", "")) == "":
			Game.profile["soy"] = to_soy[old_clan]
	look["village"] = Game.profile["village"]
	Progress.refresh_story()
	Missions._story_cache.clear()
	# eski kayıtlar 4 slotluydu: 6'ya tamamla
	var sl: Array = Game.profile.get("slots", [])
	while sl.size() < 9:
		sl.append("")
	Game.profile["slots"] = sl
	LazyFx.g("Gear").ensure(Game.profile)
	LazyFx.g("Stats").normalize_unlimited(Game.profile)   # eski kayıt: aletler sayılı oldu
	LazyFx.g("BeastTransfer").sweep()   # canavarı çıkmış ama yaşayan dost taşıyıcı (eski kayıt)
	LazyFx.g("ClanMech").ensure(Game.profile)
	Progress.ensure_rank_outfit()   # terfi edip rütbe kıyafeti almamış eski kayıtlar
	Progress.clan_starter_kit(Game.profile)   # eski Shiranui kayıtlarına bir kez senbon
	LazyFx.g("Gear").apply_look(Game.profile)
	player = Player.new()
	add_child(player)
	player.global_position = pos
	var pc = PlayerCombat.new()
	player.add_child(pc)
	player.apply_profile_stats()
	player.hp = player.max_hp
	player.chakra = player.max_chakra
	world.env.attach_post(player.cam)
	_menu_view(false)
	mode = "game"
	_menu_sessiz(false)
	Hud.show_game_hud(true)
	Hud.objective_changed()
	if Game.profile.has("_legacy_sold"):   # eski kayıt: tek parça kıyafetler (pantolon, ayakkabı...) satıldı
		var ls: Array = Game.profile["_legacy_sold"]
		Game.profile.erase("_legacy_sold")
		get_tree().create_timer(2.0).timeout.connect(func(): Hud.msg("Eski tek parça kıyafetlerin (%d adet) artık giyilmiyor: %d Ryō'ya satıldı. Kıyafetler yalnız set olarak giyilir." % [int(ls[0]), int(ls[1])], Color(1, 0.85, 0.4)))
	if Game.profile.has("_removed_sold"):   # kaldırılan plaj / mayo setleri satıldı
		var rs: Array = Game.profile["_removed_sold"]
		Game.profile.erase("_removed_sold")
		get_tree().create_timer(2.5).timeout.connect(func(): Hud.msg("Plaj kıyafetleri oyundan kaldırıldı: çantandaki %d set %d Ryō'ya satıldı." % [int(rs[0]), int(rs[1])], Color(1, 0.85, 0.4)))
	Game.mouse(true)
	Sfx.music("muz_koy")
	if not Game.profile.get("active_mission", {}).is_empty():
		var m: Dictionary = Game.profile["active_mission"]
		if m.get("type", "") != "story":
			Missions._setup(m)
	await _settle_world()
	if ses != _session:
		return false
	free_from_rock()   # eski sürümde kaya dağının içinde kaydedilmiş oyun: dışarı al
	player.global_position = player.floor_lift(player.global_position)   # köy kurulunca doğma noktasının üstüne kaide / sahne gelmiş olabilir
	return true


## Kayıt yüklenince / yeni oyunda çevredeki dünya bölgeleri (yerleşimler, tarlalar, peyzaj) yükleme ekranında, tam hızla kurulur.
## Eskiden oyun başlayınca kuruluyordu: ilk 1-2 dakika FPS 7 ("menüye dönüp girince yine kasıyor").
## en_cok: köylüler dahil en uzun bekleme (ms); hızlı yolculukta kısa
func _cevre_mesgul(gecen: int, en_cok: int) -> bool:
	var ws = world.stream
	if ws.busy() or Builder.dressing > 0 or Builder.resting > 0:
		return true
	if gecen > en_cok:
		return false
	var mz = world.get_node_or_null("Manzara")
	var pr = world.get_node_or_null("Parsel")
	var vl = actors.get_node_or_null("VillageLife") if actors else null
	return (mz != null and mz.suren > 0) or (pr != null and not pr.hazir(900.0)) or ClanWorld.kuruluyor() or (vl != null and vl.kuruluyor())


## Yükleme ekranı bütün görüntüyü örterken arkadaki dünya boşuna çizilmesin: kurulum kare kare ilerlediği için (karede bir kişi)
## her kare ne kadar kısaysa giriş o kadar hızlı.
func _perde_arkasi(acik: bool) -> void:
	get_viewport().disable_3d = acik


## giriş süresi dökümü: her karenin süresi o an süren işlere yazılır (kayda düşer, yavaş açılış şikâyetinde nedeni gösterir)
var _mesgul := {}
func _mesgul_say(son: int) -> void:
	var d := Time.get_ticks_msec() - son
	var mz = world.get_node_or_null("Manzara")
	var pr = world.get_node_or_null("Parsel")
	var vl = actors.get_node_or_null("VillageLife") if actors else null
	for e in [["bölge", world.stream.busy()], ["yapı", Builder.dressing > 0 or Builder.resting > 0], ["vadi", mz != null and mz.suren > 0],
		["kare", pr != null and not pr.hazir(900.0)], ["klan", ClanWorld.kuruluyor()], ["köylü", vl != null and vl.kuruluyor()], ["efekt", ShaderWarm.busy()]]:
		if e[1]:
			_mesgul[e[0]] = int(_mesgul.get(e[0], 0)) + d


## İlk kullanım takılmaları (2026-12-24 oyuncu: "tab ilk basışta ve güneş ilk açışta takılıyor"): menünün kurulumu (betik, simge, yazı)
## ve güneş huzmesinin ekran kartı hazırlığı yükleme ekranının arkasında bir kez yapılır.
static var _ilk_hazir := false
func _ilk_kullanim() -> void:
	if _ilk_hazir or Game.hafif_acilis or loading == null:
		return
	_ilk_hazir = true
	var t0 := Time.get_ticks_msec()
	var M = LazyFx.g("Menus")
	if "huzme_isit" in world.env:
		world.env.huzme_isit = 10
	if Hud.dialog_layer.get_child_count() == 0:   # açık bir pencere varsa dokunma
		var son: String = M.last_tab()
		for tab in ["jutsu" if son != "jutsu" else "inv", son]:   # sonuncusu oyuncunun kaldığı sekme
			M.ninja_menu(self, tab)
			for i in 3:
				await get_tree().process_frame
		M.clear()
		await get_tree().process_frame
	print("AÇILIŞ ilk kullanım hazırlığı %d ms" % (Time.get_ticks_msec() - t0))


## Işınlanmada ekran yalnız yakın çevreyi bekler: zemin, yapılar, ağaçlar. Köylüler, klan üyeleri ve uzak bölgeler ekran kapanınca yerleşir
const YOL_YAKIN := 350.0
func _yol_mesgul(gecen: int, en_cok: int) -> bool:
	if world.stream.yakin_mesgul(YOL_YAKIN) or Builder.dressing > 0 or Builder.resting > 0:
		return true
	if gecen > en_cok:
		return false
	var rm = world.get("road_map")   # hızlı bilgisayarda ekran yol dokusundan önce kalkıyor, köyün yolu bir an çimen görünüyordu (2026-12-31)
	if rm != null and not rm.hazir(player.global_position):
		return true
	var pr = world.get_node_or_null("Parsel")
	return pr != null and not pr.hazir(YOL_YAKIN)


## yolculuk: ışınlanma. Çevre zaten kuruluysa ekran hiç açılmaz; jutsu efektleri beklenmez, en az bekleme süresi yok
## (oyuncu 2026-12-31: "why are the loadings here now, tping to konoha was instant")
func _settle_world(en_cok := 25000, yolculuk := false) -> void:
	var ws = world.stream if world and "stream" in world else null
	if ws == null:
		return
	if yolculuk and loading == null:
		ws._t = 0.0   # yeni yerin eksik bölgeleri hemen sıraya girsin: hazır mı sorusu yarım saniyelik taramayı beklemesin
		for i in 2:
			await get_tree().process_frame
		if not _yol_mesgul(0, en_cok):
			return
	if loading == null:
		_show_loading()
	player.set_physics_process(false)
	BuildSites.boost = true
	CharacterModel.hizli = true
	ShaderWarm.fast = not yolculuk   # menüde bitmediyse efekt gölgelendiricileri burada tam hızla biter (oyunda derlenmez)
	# oyuncunun içinde bulunduğu köy de beklenir: beklenmeyince ev kapısı henüz yokken oyun başlıyor, yeni oyuncu evinde değil
	# yarım kurulmuş köyün sokağında uyanıyordu (Konoha dışındaki bütün köyler)
	var vrec := {}
	var vs = world.find_child("VillageStream", true, false)
	var pm := Game.to_map(player.global_position)
	for v in Game.world_info["villages"]:
		if vs != null and String(v["id"]) != "konoha" and pm.distance_to(Vector2(v["x"], v["y"])) < float(v["r"]):
			vrec = vs.request(String(v["id"]))
	var ses := _session
	load("res://scripts/combat/fx/katon_alev.gd").cubuk_boya(Game.profile.get("slots", []))   # çubuktaki su / ateş tekniklerinin boyası burada derlensin (oyunda ilk yüklemede 50-80 ms kare)
	var t0 := Time.get_ticks_msec()
	var quiet := 0
	var alive := {}
	var son := t0
	var isin_t0 := 0
	_mesgul.clear()
	Game.yukleme_suruyor()
	while Time.get_ticks_msec() - t0 < 120000 or (not vrec.get("done", true) and _village_alive(vrec, alive)):
		await get_tree().process_frame
		if ses != _session:
			return   # yükleme sürerken menüye dönüldü: ekranı to_main_menu kaldırdı
		var gecen := Time.get_ticks_msec() - t0
		var busy: bool = (_yol_mesgul(gecen, en_cok) if yolculuk else _cevre_mesgul(gecen, en_cok)) or not bool(vrec.get("done", true))
		quiet = 0 if busy else quiet + 1
		_mesgul_say(son)
		son = Time.get_ticks_msec()
		_perde_arkasi(busy)   # iş bitince son kareler yeniden çizilir: ilk görüntünün gölgelendiricileri perde arkasında hazırlanır
		if yolculuk and quiet > 4:
			break
		if quiet > 20 and Time.get_ticks_msec() - t0 > 1500 and not ShaderWarm.busy():
			break
		if yolculuk or busy or not ShaderWarm.busy():
			_loading_progress(clampf((Time.get_ticks_msec() - t0) / 20000.0, 0.05, 0.97), "Çevre hazırlanıyor")
		else:
			if isin_t0 == 0:
				isin_t0 = Time.get_ticks_msec()
			elif Time.get_ticks_msec() - isin_t0 > 45000:
				break   # yavaş bilgisayar: gerisi bir sonraki açılışta kaldığı yerden sürer
			_loading_progress(clampf(ShaderWarm.progress(), 0.05, 0.97), "Jutsu efektleri hazırlanıyor", "  %d / %d" % [ShaderWarm.inst._n, ShaderWarm.inst._total])
	_perde_arkasi(false)
	await _ilk_kullanim()
	if ses != _session:
		return
	BuildSites.boost = false
	CharacterModel.hizli = false
	ShaderWarm.fast = false
	print("AÇILIŞ çevre kurulumu: %.1f sn, meşgul (ms): %s" % [(Time.get_ticks_msec() - t0) / 1000.0, _mesgul])
	player.set_physics_process(true)
	_end_loading()
	Game.yukleme_bitti()


# ------------------------------------------------------------------ oyun içi
func _route(e: InputEvent) -> void:
	if mode == "creator" and e is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		preview_yaw += e.relative.x * 0.01
		if preview:
			preview.rotation.y = PI + preview_yaw   # kurulumla aynı (klan/saç değişince model ters dönüyordu)
	if e.is_pressed() and (e.is_action("ui_down") or e.is_action("ui_up")) and LazyFx.g("Menus").controls_focus_first():   # Kontroller: ilk ok ilk tuşu seçer
		get_viewport().set_input_as_handled()
		return
	if e.is_action_pressed("pause") and LazyFx.g("Menus").controls_escape():   # Kontroller: Esc geri (ana menüde de, ayarlardan gelince de)
		return
	if e.is_action_pressed("pause") and LazyFx.g("Menus").settings_open():   # ayarlarda Esc: kaydetmeden geri (ana menüde de, oyunda da)
		LazyFx.g("Menus").settings_cancel()
		return
	if LazyFx.g("Menus").settings_open() and e.is_pressed() and not e.is_echo():
		# Q / E ya da kol omuz tuşları: sekme değiştir; ilk yukarı / aşağı: ilk satırı seç
		var tab_d := 0
		if e is InputEventKey:
			tab_d = -1 if e.physical_keycode == KEY_Q else (1 if e.physical_keycode == KEY_E else 0)
		elif e is InputEventJoypadButton:
			tab_d = -1 if e.button_index == JOY_BUTTON_LEFT_SHOULDER else (1 if e.button_index == JOY_BUTTON_RIGHT_SHOULDER else 0)
		if tab_d != 0:
			LazyFx.g("Menus").settings_tab(tab_d)
			get_viewport().set_input_as_handled()
			return
		if (e.is_action("ui_down") or e.is_action("ui_up")) and LazyFx.g("Menus").settings_focus_first():
			get_viewport().set_input_as_handled()
			return
	if mode != "game":
		return
	if e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_F3, KEY_F4, KEY_F5]:   # performans paneli
		if perf_panel == null:
			_make_perf_panel()
		match e.keycode:
			KEY_F3: perf_panel.toggle()
			KEY_F4: perf_panel.next_test()
			KEY_F5: perf_panel.toggle_vsync()
		return
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F8 and player != null and not void_busy:   # siyah leke teşhisi (oyuncu raporu)
		void_busy = true
		await preload("res://scripts/core/void_check.gd").run(self)
		void_busy = false
		return
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F10 and player != null and OS.get_executable_path().get_file().to_upper().contains("TEST"):
		# test sürümü: kendi kurduğumuz deneme gövdesi (kapalı -> kadın -> erkek), oyunun tüm animasyonlarıyla
		var PB = preload("res://scripts/actors/proto_body.gd")
		PB.mode = 0 if PB.mode != 0 else -1   # yeni model varsayılan; F10 eski bedenle karşılaştırma
		player.rebuild_model()
		Hud.banner("Model", "Eski beden" if PB.mode == 0 else "Yeni model", Color(0.7, 0.85, 1.0))
		return
	if e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_F9 and player != null:   # görünmez yapı teşhisi (oyuncu raporu)
		preload("res://scripts/core/inv_check.gd").run(get_tree(), player.global_position)
		return
	if e.is_action_pressed("pause"):
		if Hud.dialog_open() and not Game.paused:
			Hud.close_dialog()
		elif Game.paused:
			resume()
		else:
			_pause()
			LazyFx.g("Menus").pause(self)
		return
	if e.is_action_pressed("hide_ui") and not e.is_echo() and player != null:   # çekim: arayüz kapanır / açılır
		if _cekim == null:
			_cekim = preload("res://scripts/ui/cekim.gd").new()
			add_child(_cekim)
		_cekim.degistir()
		return
	if Game.ui_open and not Game.paused:
		return
	if e.is_action_pressed("mm_zoom") and not e.is_echo() and player != null and not Game.paused:
		Hud.mm_yakinlastir()
		return
	if e.is_action_pressed("menu"):   # son açık bırakılan sekmeden devam
		_toggle_panel(func(): LazyFx.g("Menus").ninja_menu(self, LazyFx.g("Menus").last_tab()))
	elif e.is_action_pressed("inventory"):
		_toggle_panel(func(): LazyFx.g("Menus").ninja_menu(self, LazyFx.g("Menus").last_tab()))
	elif e.is_action_pressed("skills"):
		_toggle_panel(func(): LazyFx.g("Menus").ninja_menu(self, "jutsu"))
	elif e.is_action_pressed("map"):
		_toggle_panel(func(): LazyFx.g("Menus").region_map(self))
	elif e.is_action_pressed("notify_log") and not Game.paused:
		LazyFx.g("NotifyLog").toggle()   # bildirim kutusu: büyüt (fare açılır, kaydır, ◀ ▶ süz)
	elif e.is_action_pressed("track_next") and not Game.paused:
		Missions.cycle_track()   # harita işaretçisi: görev / dost / aranan / hedef arasında geç
	elif Game.paused:
		return
	elif e.is_action_pressed("interact") and TailedBeasts.ride_toggle(player):
		pass   # Mangekyō ile çağrılmış canavara bin / in
	elif e.is_action_pressed("interact") and LazyFx.g("GedoWalker").ride_toggle(player):
		pass   # çağırdığın Gedō Mazō'nun kafasına bin / in
	elif e.is_action_pressed("interact"):
		var sec: Dictionary = Hud.f_hedef(player)   # ekrandaki yazıyla aynı seçim: baktığın şey
		# önce yerdeki dōjutsu sahibinin gözleri (yakındaki etkileşimler F'yi yutuyordu)
		var ey = player.combat.modes.eyes if player.combat and player.combat.modes else null
		var tdk = LazyFx.g("Awareness").td_target
		if tdk != null and is_instance_valid(tdk) and not tdk.is_dead():
			LazyFx.g("Awareness").takedown(player, tdk)   # fark etmemiş düşmanın arkasında: sessiz suikast
		elif ey and ey.steal_target != null and is_instance_valid(ey.steal_target):
			ey._steal(ey.steal_target)
		elif ey and ey.cell_target != null and is_instance_valid(ey.cell_target):
			ey._take_cells(ey.cell_target)
		elif sec["tur"] == "al":
			sec["n"].catch()
		elif LazyFx.g("IniLab").hedef() != null:
			LazyFx.g("IniLab").al(LazyFx.g("IniLab").hedef())   # yılan ininin sahibi: bedeni tabakhaneye gönder
		elif LazyFx.g("SixPaths").corpse_target != null and is_instance_valid(LazyFx.g("SixPaths").corpse_target):
			LazyFx.g("SixPaths").take(LazyFx.g("SixPaths").corpse_target)   # Rinnegan: cesede kara alıcı sapla (Pein bedeni)
		elif sec["tur"] == "konus":
			Hud.konus(sec["n"])
		elif sec["tur"] == "is":
			var it: Dictionary = sec["it"]
			# hizmet bir kişiye bağlıysa: o kişi sana döner ve konuşur (masayla konuşmak yok)
			var who = it.get("npc")
			if who != null and is_instance_valid(who):
				Hud.konusan_yap(who)
				Hud.forced_speaker = who   # konuşma kamerası bu kişiye (yakındaki başka birine/oyuncuya değil)
				var to: Vector3 = player.global_position - who.global_position
				who.facing = atan2(-to.x, -to.z)
				who.wait = 4.0
				if who.model:
					who.model.rotation.y = who.facing
					who.model.play("talk", 0.2)
				var back: Vector3 = who.global_position - player.global_position
				player.facing = atan2(-back.x, -back.z)
			Progress.interact(it)
	elif e.is_action_pressed("tool_next"):
		PlayerCombat.next_tool()   # liste eşya verisinden (Bijūgan dahil her "throw" türü)
	elif e.is_action_pressed("salve"):
		use_item("salve")
	elif e.is_action_pressed("pill"):
		use_item("pill")
	elif e.is_action_pressed("pill_next"):
		LazyFx.g("ClanMech").next_pill()
	elif e.is_action_pressed("build_next"):
		preload("res://scripts/core/builds.gd").next()   # sonraki kurulum (jutsu çubuğu); savaşta da
	elif e.is_action_pressed("build_prev") and not (Game.player != null and Game.player.combat != null and Game.player.combat.modes != null and Game.player.combat.modes.seal_mode):
		preload("res://scripts/core/builds.gd").prev()   # önceki kurulum (1'in solundaki " tuşu)


func _toggle_panel(open: Callable) -> void:
	if Game.paused:
		resume()
	else:
		_pause()
		open.call()


func _pause() -> void:
	Game.paused = true
	get_tree().paused = true
	Game.mouse(false)


func resume() -> void:
	LazyFx.g("Menus").clear()
	Game.paused = false
	Game.ui_open = false
	get_tree().paused = false
	Game.mouse(true)


const PILL_CD := 60.0   # asker hapı bekleme süresi (sn)


## Asker hapının kalan bekleme süresi (0 = hazır)
func pill_cooldown() -> float:
	return cd_left("pill_ready_c", PILL_CD)


## Hap / merhem bekleme süreleri kayıtlı oyun saatiyle (Aging.clock: kayıtla birlikte saklanır, yeniden açılışta sıfırlanmaz).
## Eski kayıtlardaki süreç-başı saniye damgaları (pill_ready_at / salve_ready_at) tutarsızdı: okunurken silinir (= hazır).
static func cd_left(key: String, cd: float) -> float:
	var pr: Dictionary = Game.profile
	pr.erase(key.trim_suffix("_c") + "_at")
	var left = float(pr.get(key, 0.0)) - Aging.clock()
	if left > cd + 1.0:   # saat geri gitti (yeni karakter / çocuğa geçiş): eski damga geçersiz
		pr.erase(key)
		return 0.0
	return maxf(0.0, left)


static func cd_start(key: String, cd: float) -> void:
	Game.profile[key] = Aging.clock() + cd


const SALVE_CD := 60.0   # sayılı olmadan önce 5 dk idi (2026-12-27)
func salve_cooldown() -> float:
	return cd_left("salve_ready_c", SALVE_CD)


func use_item(id: String) -> void:
	if id == "salve":
		# sahiplik kuralı arayüzle aynı (Stats.unlimited: bir kez alınır = envanterde 1); sahip değilsen H çalışmaz
		if int(Game.profile.get("inventory", {}).get("salve", 0)) <= 0:
			Hud.msg("Hiç %s yok." % Data.items.get("salve", {"name": "Merhem"})["name"], Color(1, 0.6, 0.5))
			return
		var sl = salve_cooldown()
		if sl > 0.0:
			Hud.msg("Merhem için %d sn bekle." % ceili(sl), Color(0.6, 1.0, 0.65))
			return
		cd_start("salve_ready_c", SALVE_CD)
		LazyFx.g("Stats").harca("salve")
		player.hp = minf(player.max_hp, player.hp + maxf(50.0, player.max_hp * 0.35) * (1.0 + LazyFx.g("Stats").skill(Game.profile, "heal")))
		FX.aura(player, Color(0.5, 1, 0.6), 0.8)
		Sfx.play("heal", player.global_position)
		return
	if id == "zoketsugan":
		LazyFx.g("ClanMech").use_extra_pill(id)
		return
	if id == "kamp_takimi":   # kalıcı eşya: yabanda kamp kurar
		if int(Game.profile["inventory"].get(id, 0)) > 0:
			LazyFx.g("Kamp").cantadan()
		return
	if id == "izgara":
		LazyFx.g("Kamp").izgara_ye()
		return
	if id == "pill" and LazyFx.g("ClanMech").use_aki_pill():   # Akimichi: sıradaki renkli hap
		return
	var inv: Dictionary = Game.profile["inventory"]
	if id == "pill":
		if int(inv.get("pill", 0)) <= 0:
			Hud.msg("Hiç %s yok." % Data.items.get("pill", {"name": "Asker Hapı"})["name"], Color(1, 0.6, 0.5))
			return
		var left = pill_cooldown()
		if left > 0.0:
			Hud.msg("Asker hapı için %d sn bekle." % ceili(left), Color(1, 0.75, 0.45))
			return
		cd_start("pill_ready_c", PILL_CD)
		LazyFx.g("Stats").harca("pill")
		player.chakra = minf(player.max_chakra, player.chakra + maxf(60.0, player.max_chakra * 0.35))
		Buffs.add("pill", 20.0, {"melee": 1.15})
		if String(Game.profile.get("clan", "")) == "akimichi":
			# asker hapı (Hyōrōgan) sıkıştırılmış besin: Akimichi kalorisinin yarısını doldurur
			Game.profile["kalori"] = minf(LazyFx.g("ClanMech").KALORI_MAX, float(Game.profile.get("kalori", LazyFx.g("ClanMech").KALORI_MAX)) + LazyFx.g("ClanMech").KALORI_MAX * 0.5)
			Hud.msg("Asker hapı: kalori doldu (+%%%d)." % 50, Color(1.0, 0.65, 0.25))
		FX.aura(player, Color(1, 0.7, 0.3), 0.8)
		Sfx.play("heal", player.global_position, 0.8)
		return
	if int(inv.get(id, 0)) <= 0:
		Hud.msg("Hiç %s yok." % Data.items.get(id, {"name": id})["name"], Color(1, 0.6, 0.5))
		return
	inv[id] = int(inv[id]) - 1
	match id:
		"salve":
			# sabit +50 yüksek seviyede canın %10'u bile değildi: azami canın %35'i (en az 50)
			player.hp = minf(player.max_hp, player.hp + maxf(50.0, player.max_hp * 0.35) * (1.0 + LazyFx.g("Stats").skill(Game.profile, "heal")))
			FX.aura(player, Color(0.5, 1, 0.6), 0.8)
			Sfx.play("heal", player.global_position)
		"pill":
			player.chakra = minf(player.max_chakra, player.chakra + maxf(60.0, player.max_chakra * 0.35))
			Buffs.add("pill", 20.0, {"melee": 1.15})
			FX.aura(player, Color(1, 0.7, 0.3), 0.8)
			Sfx.play("heal", player.global_position, 0.8)


## Haritadaki bir bölgeye / yere ışınlanma (ülke merkezi, önemli yer): açık zemine iner
func travel_to_map(mx: float, my: float, name: String) -> void:
	# hedef bir köyün içindeyse (Demir Ülkesi merkezi = Demir Kalesi) köy yüklenmeden inilirse yapılar oyuncunun
	# üstüne kurulup onu gömüyordu: köy ışınlanması gibi yüklemeyi bekle, köyün kenarına in
	for v in Game.world_info.get("villages", []):
		if String(v["id"]) != "konoha" and Vector2(mx, my).distance_to(Vector2(float(v["x"]), float(v["y"]))) < float(v["r"]):
			fast_travel(String(v["id"]), "Işınlanma", name)
			return
	resume()
	_leave_interior()
	FX.smoke_puff(player.global_position + Vector3.UP, 1.0, 14)
	if not await wait_villages(Vector2(mx, my)):
		return
	var q = Missions.open_ground(Game.from_map(Vector2(mx, my)), 80.0)
	var HZ = preload("res://scripts/world/hozuki_castle.gd")
	if Vector2(mx, my).distance_to(HZ.MAP) < HZ.LAKE_R + 60.0:
		q = HZ.shore_pos()   # Hōzuki-jō girdaplı gölün ortasındaki adada: göl yatağına inip çukurda kalıyordun (Discord 2026-12-06); köprünün kara ayağına in
	q = _dry_land(q)
	q.y = Game.ground_height(q.x, q.z)
	player.respawn(q + Vector3.UP * 0.5)
	Hud.banner(name, "Işınlanma", Color(0.8, 0.95, 1.0))


## Işınlanma noktası suyun içindeyse (göl yatağı, nehir, kıyı) en yakın kuru zemine: halkalarla dışa doğru ara
func _dry_land(q: Vector3) -> Vector3:
	var wet := func(p: Vector3) -> bool:
		var t := Game.terrain_height(p.x, p.z)
		return Game.water_level(p.x, p.z, t) > t + 0.2
	if not wet.call(q):
		return q
	for ring in range(1, 31):
		var r := ring * 12.0
		for i in 16:
			var c: Vector3 = q + Vector3(cos(TAU * i / 16.0), 0, sin(TAU * i / 16.0)) * r
			if not wet.call(c):
				return Missions.open_ground(c, 10.0) if not wet.call(Missions.open_ground(c, 10.0)) else c
	return q


## Köyün kurulumu sürüyor mu: düğüm sayısı 90 sn hiç değişmediyse kurulum ölmüştür (bekleyen bırakır). w: çağıranın sayacı
var village_stall_ms := 90000
func _village_alive(rec: Dictionary, w: Dictionary) -> bool:
	var now := Time.get_ticks_msec()
	if now >= int(w.get("next", 0)):
		w["next"] = now + 1000
		var n: int = Builder.dressing + Builder.resting
		var todo: Array = [rec["node"]] if is_instance_valid(rec.get("node")) else []
		while not todo.is_empty():
			var kids: Array = todo.pop_back().get_children()
			n += kids.size()
			todo.append_array(kids)
		if n != int(w.get("n", -1)):
			w["n"] = n
			w["t"] = now
	return now - int(w["t"]) < village_stall_ms


## Oyuncu (ve sınav takımı) kaya dağının içinde kaldıysa en yakın açık yere al. Köy sonradan kurulunca da çağrılır (VillageStream)
func free_from_rock() -> void:
	if mode != "game" or player == null or not is_instance_valid(player):
		return
	if Missions.sealed_in_rock(player.global_position):
		var from := player.global_position
		player.global_position = Missions.open_ground(from, 120.0) + Vector3.UP * 0.5
		player.velocity = Vector3.ZERO
		print("Kaya içinden çıkarıldı: ", from.round(), " -> ", player.global_position.round())
	for e in ChuninExam.team:
		if is_instance_valid(e) and Missions.sealed_in_rock(e.global_position):
			e.global_position = Exams._mate_spot(player.global_position, Vector3(randf_range(-4, 4), 0, randf_range(-4, 4)))


## Köy kurulana dek yükleme ekranında bekle. false = beklerken menüye dönüldü (çağıran bırakır). Köy zaten kuruluysa hemen döner.
func _wait_village(vid: String) -> bool:
	var vs = world.find_child("VillageStream", true, false) if world else null
	var rec: Dictionary = vs.request(vid) if vs and vid != "konoha" else {"done": true}
	BuildSites.yol_koyu = vid
	BuildSites.yol_son = Time.get_ticks_msec() + 9000   # varıştaki çevre beklemesi en çok 8 sn
	if vs:
		vs.hold_until = Time.get_ticks_msec() + 30000   # oyuncu inene dek köy silinmesin (yer seçimi dağları görmeli)
	if rec.get("done", true):
		return true
	var ses := _session
	_show_loading()
	get_tree().paused = false
	player.set_physics_process(false)
	BuildSites.budget_ms = 120.0
	var was_boost := BuildSites.boost
	BuildSites.boost = true   # peyzaj da tam hızla: yoksa kare başına 2,5 ms ile yavaş bilgisayarda dakikalar sürüyordu
	var t0 = Time.get_ticks_msec()
	var alive := {}
	# süre sınırı yok: kurulum ilerledikçe beklenir (90 sn'de bırakınca oyuncu kurulmamış köye iniyor, dağ üstüne kuruluyordu)
	while not rec.get("done", false) and _village_alive(rec, alive):
		_loading_progress(clampf((Time.get_ticks_msec() - t0) / 15000.0, 0.05, 0.95), LazyFx.g("Lang").t("%s kuruluyor") % Game.village(vid)["name"])
		vs.hold_until = Time.get_ticks_msec() + 30000
		BuildSites.yol_son = Time.get_ticks_msec() + 9000
		await get_tree().process_frame
		if ses != _session:
			BuildSites.budget_ms = 8.0
			return false
	for i in 2:   # yeni çarpışmalar zemin aramasına görünsün
		await get_tree().physics_frame
	BuildSites.budget_ms = 8.0
	if ses != _session:
		return false
	BuildSites.boost = was_boost
	player.set_physics_process(true)
	if loading != null and is_instance_valid(loading):
		loading.queue_free()
	loading = null
	_yukleme(false)
	return true


## Haritadaki noktanın çevresindeki köyleri bekle: köylerin kaya dağları surun 1 km kadar dışına taşar, yüklenmeden
## seçilen iniş noktası kayanın içinde kalabiliyordu
func wait_villages(m: Vector2) -> bool:
	for v in Game.world_info.get("villages", []):
		if String(v["id"]) != "konoha" and m.distance_to(Vector2(float(v["x"]), float(v["y"]))) < float(v["r"]) + 1200.0:
			if not await _wait_village(String(v["id"])):
				return false
	return true


## Uzaktaki Hiraishin işaretine: yakınındaki köy ve arazi kurulur, oyuncu kunainin yanına iner (can / chakra dolmaz)
func hira_git(p: Vector3) -> void:
	_leave_interior()
	var m := Game.to_map(p)
	for v in Game.world_info.get("villages", []):
		if m.distance_to(Vector2(float(v["x"]), float(v["y"]))) < float(v["r"]) + 300.0:
			if not await _wait_village(String(v["id"])):
				return
			break
	player.velocity = Vector3.ZERO
	player.global_position = p
	player.reset_physics_interpolation()
	await _settle_world(8000, true)
	BuildSites.yol_son = 0


## Bilinen bir noktaya (sığınak, gizli yer) ışınlanma: içinde olunan oda önce kapanır
func isinlan(p: Vector3, r := 8.0) -> void:
	resume()
	_leave_interior()
	if not await wait_villages(Game.to_map(p)):   # hedefin köyü kurulmadan inilirse zemin boş çıkıyordu
		return
	BuildSites.yol_son = 0
	player.respawn(Missions.open_ground(p, r))


func fast_travel(vid: String, sub := "Hızlı seyahat", title := "") -> void:
	var v = Game.village(vid)
	resume()
	_leave_interior()
	FX.smoke_puff(player.global_position + Vector3.UP, 1.0, 14)
	if not await _wait_village(vid):
		return
	var dest: Vector3 = Missions.open_ground(Game.from_map(Vector2(v["x"], v["y"] - float(v["r"]) * 0.5)), 60.0)
	if vid == "kumo" and Game.kumo_bl != null:
		dest = Game.kumo_bl.arrival()   # yeni Kumo: köy kaya iğnelerinin tepesinde, varış pazar caddesi (güney yarı çapı vadi tabanı)
	player.respawn(dest + Vector3.UP * 0.5)   # binaların arasına sıkışmasın
	await _settle_world(8000, true)   # yakın arazi, yapı ve ağaçlar yükleme ekranında kurulur
	BuildSites.yol_son = 0
	Hud.banner(title if title != "" else v["name"], sub, Color(0.8, 0.95, 1.0))


## Binanın içinden ışınlanma: oda kapanmazsa oda koruması oyuncuyu son güvenli noktaya (aynı binaya) geri çekiyordu
## (2026-12-03 kullanıcı: "binanın içinde fast travel aynı binaya geri ışınlıyor")
func _leave_interior() -> void:
	if Interiors.inst and Interiors.inst.inside != "":
		Interiors.inst.abort()


var _vram_t := -100.0


## Loga dakikada bir ekran belleği satırı (çöküş loglarında "kart doldu mu, ne zaman" görülsün)
var _fps_n := 0
var _fps_t := 0.0
var _fps_worst := 0.0
var _fps_us := 0
var _census_k := 0


var _census := {}
var _census_p := {}
var _census_stack: Array = []
var _census_line := ""


func _census_step() -> void:
	var budget = 1500
	while budget > 0 and not _census_stack.is_empty():
		var nd = _census_stack.pop_back()
		if not is_instance_valid(nd):
			continue
		budget -= 1
		var key = nd.get_class()
		if nd.get_script() != null:
			key = String(nd.get_script().resource_path).get_file()
		_census[key] = int(_census.get(key, 0)) + 1
		if nd is GPUParticles3D:
			# parçacık kimde birikiyor: sahibi (üst düğüm / betiği) + türü
			var par = nd.get_parent()
			var pn := ""
			if par != null:
				for ch in String(par.name):
					if not ch.is_valid_int() and ch != "@":
						pn += ch
				if par.get_script() != null:
					pn += "<" + String(par.get_script().resource_path).get_file() + ">"
			var pk = "%s %s n%d ömür %.1f" % [pn, "tek" if nd.one_shot else "sürekli", nd.amount, nd.lifetime]
			_census_p[pk] = int(_census_p.get(pk, 0)) + 1
		if not (nd is StaticBody3D):   # çarpışma gövdelerinin içi sayılmaz (sabit, çok kalabalık)
			_census_stack.append_array(nd.get_children(true))
	if _census_stack.is_empty():
		var top := []
		for key in _census:
			if not (key in ["CollisionShape3D", "MultiMeshInstance3D", "StaticBody3D"]):
				top.append([_census[key], key])
		top.sort_custom(func(x, y): return x[0] > y[0])
		for e in top.slice(0, 28):
			_census_line += " | %s %d" % [e[1], e[0]]
		print(_census_line)
		_census = {}
		var ptop := []
		for pk in _census_p:
			ptop.append([_census_p[pk], pk])
		ptop.sort_custom(func(x, y): return x[0] > y[0])
		if not ptop.is_empty() and int(ptop[0][0]) > 20:
			print("PARCACIK " + " | ".join(ptop.slice(0, 6).map(func(e): return "%s ×%d" % [e[1], e[0]])))
		_census_p = {}


func _notification(what: int) -> void:
	if what == NOTIFICATION_UNPAUSED:
		_fps_us = 0   # durdurma menüsünde geçen süre günlükte "30 sn'lik kare" görünüyordu


func _vram_log(dt: float) -> void:
	if not _census_stack.is_empty():
		_census_step()
	# gerçek saat: motor uzun karede dt'yi kırpar (8 fizik adımı = 133-150 ms), 1 sn'lik donma günlükte 147 ms görünüyordu
	var us := Time.get_ticks_usec()
	var gdt := (us - _fps_us) / 1000000.0 if _fps_us > 0 else dt
	_fps_us = us
	if gdt > 2.0:   # oyuncunun günlüğünden donmanın yeri okunsun
		print("DONMA %.1f sn | %s" % [gdt, _acilis_ad if loading else mode])
	if Game._focused:   # oyun arka plandayken hız bilerek düşürülür: ortalamaya karışınca "FPS düştü" gibi görünüyordu
		_fps_n += 1
		_fps_t += gdt
		_fps_worst = maxf(_fps_worst, gdt)
	_vram_t -= dt
	if _vram_t > 0.0:
		return
	if _fps_t > 5.0 and mode == "game" and player:
		# kare hızı + nerede (köy / biyom) + ayar: "nerede kasıyor" loglardan okunsun
		var pp = player.global_position
		var vid = WorldDay.village_of(pp)
		var where = vid if vid != "" else ("biyom %d" % int(Game.biome_at(pp.x, pp.z)))
		if Interiors.inst and Interiors.inst.inside != "":
			where = "iç mekân " + String(Interiors.inst.inside)
		var ws = get_window().size
		print("FPS %d dk: ort %.0f, en uzun kare %.0f ms | %s | kalite %d, görüş %.2f | %dx%d" % [int(Time.get_ticks_msec() / 60000.0), _fps_n / _fps_t, _fps_worst * 1000.0, where,
			int(Game.settings.get("quality", 2)), float(Game.settings.get("view", 1.0)), ws.x, ws.y])
		# sızıntı izi: sahnedeki düğüm sayısı her dakika; 5 dakikada bir en kalabalık türler (uzun oturumda neyin biriktiği loglardan okunsun)
		var line = "SAYIM dugum %d | nesne %d | kaynak %d | yetim %d | bellek %d MB" % [int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)), int(Performance.get_monitor(Performance.OBJECT_COUNT)),
			int(Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT)), int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)), int(Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0)]
		_census_k += 1
		if _census_k % 5 == 1 and _census_stack.is_empty():
			_census_line = line
			_census = {}
			_census_stack = [get_tree().root]   # sayım _census_step ile karelere yayılır (tek karede 190 bin düğüm gezmek takılma yapıyordu)
		else:
			print(line)
	_fps_n = 0
	_fps_t = 0.0
	_fps_worst = 0.0
	var first = _vram_t < -50.0
	_vram_t = 60.0 if not first else 20.0
	var mb = 1048576.0
	if first:
		print("Sürüm %s (%s) | %s" % [Game.version, Game.build_tag, RenderingServer.get_video_adapter_name()])
	print("VRAM %d dk: toplam %.0f MB, doku %.0f, tampon %.0f" % [int(Time.get_ticks_msec() / 60000.0),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / mb,
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / mb,
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / mb])


func _process(dt: float) -> void:
	_vram_log(dt)
	if Game.surucu_notu != "" and mode == "game" and player and loading == null:
		Hud.msg(Game.surucu_notu, Color(1.0, 0.8, 0.45), 12.0)
		Game.surucu_notu = ""
	if Game.auto_q_note >= 0 and mode == "game" and player and loading == null:   # ilk açılışta ekran kartına göre kademe düşürüldüyse haber ver
		Hud.banner(Lang.t("Grafik ayarı ekran kartına göre: %s") % Lang.t(Game.QUALITY4_NAMES[Game.auto_q_note]), "Ayarlar > Görüntü'den değiştirebilirsin", Color(1.0, 0.75, 0.3))
		Game.auto_q_note = -1
	# ana menü: köyün üstünde dönen kamera yerine tek resim; arkadaki dünya hiç çizilmez (ekran kartını boşuna yoruyordu)
	if _menu_resim:
		var perde: bool = mode == "menu" and loading == null
		if _menu_resim.visible != perde:
			_menu_resim.visible = perde
			if perde or loading == null:
				get_viewport().disable_3d = perde
	if mode == "creator" and loading == null and is_instance_valid(preview) and world and world.env:   # yaratıcıda saat akmaz: seçilen ışık durur (oyun kendi saatiyle başlar)
		world.env.time_of_day = float(LazyFx.g("Menus").ISIK[LazyFx.g("Menus")._cisik][1])
	if mode == "game" and player and Engine.get_process_frames() % 30 == 0:
		Sfx.music(_music_state())
	# otomatik kayıt tek yoldan: Game._process (ayardaki aralık, kapalıysa hiç; dövüşte bekler). Burada kare sayısına bağlı ikinci
	# yol vardı: "Kapalı" seçilse de 3600 karede bir yazıyordu (ChatGPT incelemesi #4)


var _fight_t := 0.0
## Müzik durumu (2026-11-30 kullanıcı kararları): dövüş / boss herkese normal; Akatsuki tema şarkısı YALNIZ Akatsuki mağarasının
## içinde; kaçak ve Akatsuki üyesi dövüş dışında her yerde kaçak müzikleri (köy atmosferi veren parçalar çalmaz).
func _music_state() -> String:
	if Hud.boss and is_instance_valid(Hud.boss):
		return "boss"
	var now = Time.get_ticks_msec() / 1000.0
	# savaş müziği yalnız GERÇEK çatışmada (2026-12-02 kullanıcı: "vurmadan combat müziği çalmasın"): oyuncu canlıya
	# isabet ettirince ya da darbe alınca açılan savaş hâli (player.fight_until: Combat.landed + darbe alma). Yakında düşman olması yetmez.
	if player != null and Game.now() < float(player.fight_until):
		_fight_t = now
	if now - _fight_t < 6.0 and _fight_t > 0.0:
		return "savas"
	var it = Interiors.inst
	if it and it.inside == "akatsuki_cave" and (Sfx.music_groups.has("akatsuki") or not Sfx._music_loaded):
		return "akatsuki"
	if (Orgs.is_rogue() or WorldAkatsuki.player_in()) and (Sfx.music_groups.has("kacak") or not Sfx._music_loaded):
		return "kacak"
	if it and it.inside != "":
		if it.inside in ["rogue_hideout", "akatsuki_cave", "lair_cave", "lair_yuva", "lair_lab", "snake_lab", "kok_lab"]:
			return "magara"
		# dükkân müziği (Konohamaru / Fooling Mode / Afternoon of Konoha) YALNIZ dükkânlarda (2026-11-28 kullanıcı: "dükkanlar
		# dışında çalmasın"): ev, akademi, Kage odası, hastane, salon gibi yerlerde köyün sakin müziği
		if it.inside in ["ramen", "weapon_shop", "pharmacy", "tailor", "scrolls", "bbq", "teahouse", "inn", "shop", "dango", "bookstore"]:
			return "dukkan"
		return "koy"
	var p = player.global_position
	var vid := ""
	var vg := 0
	var m := Vector2(p.x, -p.z)
	for v in Game.world_info["villages"]:
		if m.distance_squared_to(Vector2(v["x"], v["y"])) < pow(float(v["r"]) * 1.1, 2.0):
			vid = String(v.get("id", ""))
			vg = int(v.get("ground", 11))
			break
	var night: bool = world.env.time_of_day < 0.22 or world.env.time_of_day > 0.8
	if night and Sfx.music_groups.has("gece"):
		return "gece"
	if vid != "":
		if vid in ["konoha", "suna", "kiri", "kumo", "iwa"]:
			return vid if Sfx.music_groups.has(vid) else "koy"   # köye özel parça yoksa köyde gezme müziği
		if vg in [8, 15]:
			return "kar"
		if vg in [1, 3, 13]:
			return "suna"
		return "koy"
	var b = Game.biome_at(p.x, p.z)
	if b in [1, 3, 13]:
		return "suna"
	if b in [8, 15]:
		return "kar"
	return "doga"


# ------------------------------------------------------------------ otomatik test (geliştirici)
func _run_test() -> void:
	if test_script == "server":
		_ts_start()
		return
	var script: GDScript = load(test_script) if test_script.begins_with("res://") else null
	if script == null:
		var f = FileAccess.open(test_script, FileAccess.READ)
		script = GDScript.new()
		script.source_code = f.get_as_text()
		script.reload()
	var t: Node = script.new()
	t.set("main", self)
	add_child(t)


# ------------------------------------------------------------------ test sunucusu (geliştirici, --test=server)
# Dünya bir kez kurulur; testler _tmp/ts/req.txt kuyruğundan sırayla koşar (_tmp/ts.py). Testteki get_tree().quit()
# sunucuyu kapatmasın diye _ts_done'a çevrilir; test bitince menüye dönülür (kayıt yazılmadan). Boşta kare hızı düşer,
# uzun süre istek gelmezse kendini kapatır.
var _ts_dir := ""
var _ts_node: Node = null
var _ts_id := ""
var _ts_idle := 0.0
var _ts_warm := false   # test "ts_sicak" işaretini koydu: oyun açık ve duraklatılmış bekler, sonraki aynı tür test baştan başlatmaz
var _ts_fast := false   # sabit kare adımı (--fixed-fps): kare sınırı işlemez, boşta bekleme elle verilir
const TS_IDLE_QUIT := 1800.0


func _ts_start() -> void:
	_ts_dir = ProjectSettings.globalize_path("res://").path_join("../_tmp/ts").simplify_path()
	DirAccess.make_dir_recursive_absolute(_ts_dir)
	Engine.max_fps = 5
	var tm := Timer.new()
	_ts_fast = "--ts-hizli" in OS.get_cmdline_user_args()
	tm.wait_time = 0.01 if _ts_fast else 0.25   # hızlı saatte her karede bakılır
	tm.process_mode = Node.PROCESS_MODE_ALWAYS
	tm.timeout.connect(_ts_poll.bind(tm))
	add_child(tm)
	tm.start()
	print("TS_READY")


func _ts_poll(tm: Timer) -> void:
	if _ts_node != null:
		var ab := _ts_dir.path_join("abort")
		if FileAccess.file_exists(ab):
			DirAccess.remove_absolute(ab)
			print("TS_ABORT " + _ts_id)
			_ts_done()
		return
	var req := _ts_dir.path_join("req.txt")
	if not FileAccess.file_exists(req):
		if _ts_fast:
			OS.delay_msec(60)
		_ts_idle += 0.06 if _ts_fast else tm.wait_time
		if _ts_idle > TS_IDLE_QUIT:
			print("TS_IDLE_QUIT")
			get_tree().quit()
		return
	_ts_idle = 0.0
	var lines := FileAccess.get_file_as_string(req).split("
", false)
	DirAccess.remove_absolute(req)
	if lines.size() < 2:
		if lines.size() == 1 and lines[0].strip_edges() == "quit":
			get_tree().quit()
		return
	_ts_id = lines[0].strip_edges()
	var path := lines[1].strip_edges()
	var src := FileAccess.get_file_as_string(path)
	if src == "" or not src.contains("var main") or src.contains("extends \"") or src.contains("extends SceneTree"):
		print("TS_END %s NOTSUP" % _ts_id)   # başka test betiğinden türeyen / ana düğümsüz test: istemci ayrı koşar
		return
	if _ts_warm and not src.contains("ts_sicak"):
		_ts_warm = false
		Game.profile = {}
		to_main_menu()
		for _k in 3:
			await get_tree().process_frame
	var sc := GDScript.new()
	sc.source_code = src.replace("get_tree().quit()", "main._ts_done()")
	if sc.reload() != OK:
		print("TS_END %s DERLENEMEDI" % _ts_id)
		return
	Engine.max_fps = 0
	Engine.time_scale = 1.0
	get_tree().paused = false
	print("TS_BEGIN " + _ts_id)
	_ts_node = sc.new()
	_ts_node.set("main", self)
	add_child(_ts_node)


func _ts_done() -> void:
	if _ts_node == null:
		return
	var n := _ts_node
	_ts_node = null
	print("TS_END " + _ts_id)
	_ts_reset.call_deferred(n)


func _ts_reset(n: Node) -> void:
	if is_instance_valid(n):
		n.queue_free()
	Engine.time_scale = 1.0
	if get_tree().has_meta("ts_sicak"):
		get_tree().remove_meta("ts_sicak")
		_ts_warm = true
		get_tree().paused = true
		Engine.max_fps = 5
		return
	_ts_warm = false
	get_tree().paused = false
	Game.profile = {}   # menüye dönüş kaydetmesin
	to_main_menu()
	Engine.max_fps = 5


func shot(name: String) -> void:
	if shot_dir == "":
		return
	await RenderingServer.frame_post_draw
	var img = get_viewport().get_texture().get_image()
	img.save_png(shot_dir.path_join(name + ".png"))


## Karakter shader/malzeme ısıtması: çeşitli görünümler (saç maskesi, alın koruyucu, başlık, yüz kabuğu, sallanan
## parçalar, etekli giysi) gizli bir alt görüş alanında birkaç kare ÇİZİLİR -> oyunda ilk görüldüklerinde derleme takılması olmaz
func _warm_characters() -> void:
	var W = Vector3(0, 2400, 0)
	var sv = SubViewport.new()
	sv.size = Vector2i(320, 180)
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	sv.world_3d = get_viewport().world_3d
	add_child(sv)
	var cam = Camera3D.new()
	sv.add_child(cam)
	cam.global_position = W + Vector3(0, 1.4, 9)
	cam.look_at(W + Vector3(0, 1.2, 0))
	cam.current = true
	var looks = [
		{"gender": "m", "vest": Color(0.38, 0.48, 0.28), "band": Color(0.15, 0.2, 0.45), "band_style": "head", "hair_style": "uzun", "outer_style": "pelerin", "outer": Color(0.5, 0.4, 0.3)},
		{"gender": "f", "hair_style": "atkuyruğu", "band": Color(0.15, 0.2, 0.45), "band_style": "neck", "face_style": "cloth", "facegear": Color(0.2, 0.2, 0.24)},
		{"gender": "m", "hair_style": "diken", "head_style": "kapuson", "headgear": Color(0.3, 0.3, 0.3), "face_style": "mempo", "facegear": Color(0.2, 0.2, 0.2), "outer_style": "palto", "outer": Color(0.4, 0.4, 0.5)},
		{"gender": "f", "hair_style": "yele", "head_style": "kabuto", "headgear": Color(0.3, 0.3, 0.3), "hakama": true},
		{"gender": "m", "hair_style": "kase", "head_style": "bandana", "headgear": Color(0.2, 0.25, 0.5), "face_style": "spiral_maske"},
	]
	var ms = []
	for i in looks.size():
		var cm = CharacterModel.new()
		add_child(cm)
		cm.setup(looks[i])
		cm.global_position = W + Vector3((i - 2) * 1.3, 0, 0)
		cm.play("idle")
		ms.append(cm)
	for f in 4:
		await get_tree().process_frame
	for cm in ms:
		cm.queue_free()
	sv.queue_free()

