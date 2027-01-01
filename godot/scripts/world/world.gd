class_name GameWorld
extends Node3D
## Tüm dünyayı kurar: ortam, arazi, deniz, bitki örtüsü (akışlı), köyler, yerler, vahşi doğa akışı, trafik, hayvanlar.

var env: Node3D
var terrain: Node3D
var vegetation: Node3D
var water: MeshInstance3D
var road_map: Node        # yerel yol dokusu + küçük harita (RoadMap)
var stream: Node3D        # yapılar + vahşi doğa noktaları akışı


func build(progress: Callable = Callable()) -> void:
	Game.world = self
	env = preload("res://scripts/world/environment.gd").new()
	env.name = "Env"
	add_child(env)
	_p(progress, 0.1, "Gökyüzü ve ışık")
	road_map = preload("res://scripts/world/road_map.gd").new()
	road_map.name = "RoadMap"
	add_child(road_map)
	terrain = preload("res://scripts/world/terrain.gd").new()
	terrain.name = "Terrain"
	add_child(terrain)
	_p(progress, 0.2, "Arazi")
	_make_sea()
	await get_tree().process_frame
	Game.boot_log("arazi çizildi")   # bu satır yoksa ekran kartı arazinin ilk karesinde kapanmıştır
	vegetation = preload("res://scripts/world/vegetation.gd").new()
	vegetation.name = "Vegetation"
	add_child(vegetation)
	var manzara = preload("res://scripts/world/manzara.gd").new()   # bütün tasarlanmış doğa bölgeleri
	manzara.name = "Manzara"
	add_child(manzara)
	var parsel = preload("res://scripts/world/parsel.gd").new()   # ülkelerin yol boyu kareleri
	parsel.name = "Parsel"
	add_child(parsel)
	_p(progress, 0.45, "Ormanlar")
	await get_tree().process_frame
	var sites = Node3D.new()
	sites.name = "Sites"
	add_child(sites)
	vegetation.set_process(false)   # köy kurulurken ağaç hücresi doldurulmaz: köyün bitkisiz alanları kurulum bitince belli olur
	await BuildSites.build_all(sites)
	vegetation.set_process(true)
	_p(progress, 0.8, "Akademiler")
	LazyFx.g("BuildVillageStory").build_all(sites)  # her büyük köyde hikâye binaları + Aranıyor panosu
	_p(progress, 0.81, "Sözleşme diyarları")
	LazyFx.g("ContractRealms").build_all(sites)  # gizli sözleşme diyarları (kurbağa/yılan/sümüklüböcek) + köy sözleşme ustaları
	_p(progress, 0.82, "Ustaların yerleri")
	LazyFx.g("KgPaths").build_all(sites)  # keşiş kulübesi (Hyōton), volkan krateri (Yōton), toz tapınağı (Jinton)
	LegendPaths.build_all(sites)  # Efsane Yolları: ustaların inleri (yılan ini, demirhane...)
	_p(progress, 0.85, "Köyler")
	await get_tree().process_frame
	await CharacterModel.prewarm_looks(self, func(f: float, _l: String): _p(progress, 0.85 + f * 0.05, "Ninjalar hazırlanıyor"))   # giysi önbellekleri: dövüşte ilk NPC donması olmasın
	preload("res://scripts/actors/kiyafet_isit.gd").doldur()
	await CharacterModel.SetEl.prewarm_missing(self, func(f: float, _l: String): _p(progress, 0.9 + f * 0.04, "Kıyafetler hazırlanıyor"))   # güncellemeden sonra ilk açılışta bir kez: oyunda kıyafet kurulumu donması olmasın
	stream = preload("res://scripts/world/world_stream.gd").new()
	stream.name = "WorldStream"
	add_child(stream)
	_p(progress, 0.95, "Yollar, tapınaklar, kayalıklar")
	var grass = preload("res://scripts/world/grass.gd").new()
	grass.name = "Grass"
	add_child(grass)
	var amb = preload("res://scripts/world/ambience.gd").new()
	amb.name = "Ambience"
	add_child(amb)
	var traffic = preload("res://scripts/world/road_traffic.gd").new()
	traffic.name = "RoadTraffic"
	add_child(traffic)
	var wild = preload("res://scripts/world/wildlife.gd").new()
	wild.name = "Wildlife"
	add_child(wild)
	Game.apply_graphics.call_deferred()  # kalite ayarı (gölge, çimen, NPC yoğunluğu)


func _p(cb: Callable, v: float, label: String) -> void:
	if cb.is_valid():
		cb.call(v, label)


func _make_sea() -> void:
	water = MeshInstance3D.new()
	var pm = PlaneMesh.new()
	pm.size = Vector2(60000, 60000)
	pm.subdivide_width = 32   # 240 idi: ~250 m hücre zaten küçük dalgayı çözemiyordu (~116k -> ~2.2k üçgen)
	pm.subdivide_depth = 32
	water.mesh = pm
	var m = ShaderMaterial.new()
	if OS.get_environment("OLD_WATER") == "":
		# yeni dünya: Blender su dokuları (dalga normali, parıltı, köpük) ile boyalı deniz
		m.shader = load("res://shaders/water_bl.gdshader")
		m.render_priority = -3   # önce su, sonra alçak sis, sonra saydam efektler
		var W := "res://assets/world_bl/water/"
		m.set_shader_parameter("wave_n", load(W + "water_wave_n.png"))
		m.set_shader_parameter("glint_tex", load(W + "water_glint.png"))
		m.set_shader_parameter("foam_tex", load(W + "water_foam.png"))
		m.set_shader_parameter("flow_tex", load(W + "water_flow.png"))
	else:
		m.shader = load("res://shaders/water.gdshader")
		m.render_priority = -3   # önce su, sonra alçak sis, sonra saydam efektler
	m.set_shader_parameter("surface_displacement", 0.0)   # deniz düz; dalga normalle (göl / dere / jutsu suyu varsayılan 1)
	water.material_override = m
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	water.custom_aabb = AABB(Vector3(-60000, -20, -60000), Vector3(120000, 40, 120000))
	add_child(water)


func _process(_dt: float) -> void:
	# deniz düzlemi kamerayla gelir (77 km dünya); dalga desenleri dünya koordinatında kayar, 250 m adımla kenetlenir
	var cam = get_viewport().get_camera_3d()
	if cam == null:
		return
	var c = cam.global_position
	water.global_position = Vector3(snappedf(c.x, 250.0), 0.0, snappedf(c.z, 250.0))
	# kara içinde (yakında deniz seviyesine inen zemin yoksa) deniz düzlemi kapalı: Suna gibi yüksek çöl
	# zemininin üstüne turkuaz desen olarak biniyordu. Kıyıda / gölde yakın alçak zemin olduğundan görünür kalır.
	if Engine.get_process_frames() % 20 == 0:
		var low = Game.terrain_height(c.x, c.z) < 6.0
		if not low:
			for k in 8:
				var a = TAU * k / 8.0
				if Game.terrain_height(c.x + cos(a) * 700.0, c.z + sin(a) * 700.0) < 6.0:
					low = true
					break
		water.visible = low
	# ufuk: dev dünya için uzak kırpma düzlemi
	# zihin dünyası dünyanın 7000 m üstünde: kapalı koridordayken aşağıdaki bütün dünya da çiziliyordu (takılma)
	var far := 5000.0 if TailedBeasts.mind != null and c.y > 6000.0 else 32000.0
	# odalar da köyün 1500 m üstünde: içerideyken aşağıdaki köy boşuna çiziliyordu (2026-12-27 oyuncu: "bina içinde FPS düşüyor")
	if Interiors.inst != null and Interiors.inst.inside != "" and c.y > Game.terrain_height(c.x, c.z) + 1200.0:
		far = 900.0
	if cam.far < far or (far < 32000.0 and cam.far > far):
		cam.far = far


func get_time_of_day() -> float:
	return env.time_of_day
