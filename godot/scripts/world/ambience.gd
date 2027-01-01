extends Node3D
## Doğa atmosferi: ormanda süzülen yapraklar, gece ateş böcekleri, gökyüzünde kuş sürüleri, çölde kum savrulması.

var leaves: GPUParticles3D
var fall_pool: Array[GPUParticles3D] = []   # en yakın ağaçların taçlarından dökülen yapraklar (her biri bir ağaçta, ağacın kendi renginde)
var _fall_t := 0.0
var _fall_at := Vector3(1e9, 0, 0)
var fireflies: GPUParticles3D
var sand: GPUParticles3D        # rüzgârla akan ince kum çizgileri
var sand_grit: GPUParticles3D   # yere yakın savrulan kum taneleri
var blizzard: GPUParticles3D    # karlı bölge: yatay savrulan kar çizgileri
var blizzard_flakes: GPUParticles3D
var birds: Array[Node3D] = []
var t := 0.0


func _ready() -> void:
	leaves = _emitter(55, 7.0, Vector3(30, 12, 30), Vector3(0.6, -1.2, 0.3), 0.4, 1.0, FX.tex_leaf, false,
		[Color(0.55, 0.75, 0.3, 0), Color(0.5, 0.72, 0.28, 1), Color(0.75, 0.6, 0.25, 1), Color(0.7, 0.55, 0.2, 0)], 0.18, true)
	fireflies = _emitter(90, 5.0, Vector3(25, 3, 25), Vector3(0, 0.15, 0), 0.3, 0.8, FX.tex_soft, true,
		[Color(0.7, 1.0, 0.4, 0), Color(0.8, 1.0, 0.45, 1), Color(0.8, 1.0, 0.45, 0)], 0.35, false)
	# çöl rüzgârı: eski 3 m duman lekeleri havada asılı "hayalet yapı" gibi duruyordu (ve FPS yiyordu) ->
	# rüzgâr yönünde hızla akan ince uzun kum çizgileri + yere yakın savrulan taneler
	sand = _wind_streaks(700, 1.6, Vector3(26, 6, 26), 16.0, 24.0, 2.6, 0.05, Color(0.87, 0.68, 0.43, 0.4))   # kum renginde ince çizgi (beyaz bant gibi duruyordu)
	sand_grit = _wind_streaks(600, 1.1, Vector3(20, 0.6, 20), 9.0, 15.0, 0.7, 0.05, Color(0.84, 0.7, 0.48, 0.85))
	blizzard = _wind_streaks(1100, 1.4, Vector3(26, 8, 26), 18.0, 28.0, 3.2, 0.11, Color(0.95, 0.97, 1.0, 0.75))
	blizzard_flakes = _wind_streaks(1200, 1.8, Vector3(24, 7, 24), 12.0, 20.0, 0.18, 0.12, Color(1.0, 1.0, 1.0, 0.9))
	for i in 4:
		birds.append(_flock())
	for k in 10:
		var e = _emitter(44, 7.0, Vector3(2, 0.6, 2), Vector3(0.3, -1.0, 0.2), 0.2, 0.6, FX.tex_leaf, false,
			[Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 1), Color(1, 1, 1, 0)], 0.5, true)
		var fm: ParticleProcessMaterial = e.process_material
		fm.gravity = Vector3(0, -0.8, 0)   # süzülerek ama gerçekten düşsün (havada asılı nokta gibi durmasın)
		fm.spread = 60.0
		fm.turbulence_noise_strength = 2.0
		fm.turbulence_influence_max = 0.3
		e.preprocess = 4.0   # yeni ağaca geçince yapraklar zaten havada olsun
		fall_pool.append(e)


## Oyuncunun 45 m çevresindeki yapraklı ağaçların taç noktaları -> yaprak yayıcı noktaları (renk = ağacın yaprak rengi)
func _refresh_fall(p: Vector3) -> void:
	var spots: Array = []
	var MZ = load("res://scripts/world/manzara.gd")
	var yl: Array = MZ.yapraklar
	var i := yl.size() - 1
	while i >= 0:
		var g: Array = yl[i]
		if not is_instance_valid(g[0]):
			yl.remove_at(i)   # boşaltılan kare
		elif (g[0] as Node3D).is_visible_in_tree():
			var gt: Transform3D = (g[0] as Node3D).global_transform
			if (gt * (g[5] as Vector3)).distance_to(p) < float(g[6]) + 60.0:
				for x: Transform3D in g[4]:
					var q: Vector3 = gt * x.origin
					if absf(q.x - p.x) < 45.0 and absf(q.z - p.z) < 45.0:
						var sc := x.basis.y.length()
						spots.append([q + Vector3(0, float(g[1]) * sc, 0), g[3], float(g[2]) * sc])
		i -= 1
	spots.sort_custom(func(a, b): return (a[0] as Vector3).distance_squared_to(p) < (b[0] as Vector3).distance_squared_to(p))
	# en yakın ağaçlar (aynı ağaç iki kez sayılmasın); yayıcı ağaca bağlı kalır, sadece listeden çıkan ağacınki boşa çıkar
	var want := {}
	for sp in spots:
		if want.size() >= fall_pool.size():
			break
		var q: Vector3 = sp[0]
		want["%d_%d" % [roundi(q.x), roundi(q.z)]] = sp
	var free: Array = []
	for e in fall_pool:
		var k = String(e.get_meta("tree", ""))
		if k != "" and want.has(k):
			want.erase(k)   # zaten bu ağaçta dökülüyor: dokunma
		else:
			e.emitting = false
			e.set_meta("tree", "")
			free.append(e)
	for k in want:
		if free.is_empty():
			break
		var e: GPUParticles3D = free.pop_back()
		var sp = want[k]
		var r: float = sp[2]
		var fm: ParticleProcessMaterial = e.process_material
		fm.emission_box_extents = Vector3(r * 0.9, r * 0.2, r * 0.9)
		fm.color = sp[1]
		e.global_position = (sp[0] as Vector3) - Vector3(0, r * 0.75, 0)   # tacın alt kenarı: hemen görünür
		e.set_meta("tree", k)
		e.emitting = true
		e.restart()


const WIND := Vector3(0.958, 0.04, 0.287)   # çöl rüzgârının yönü (normalize)


## Rüzgâr çizgisi: Y ekseni hıza hizalanan iki çapraz ince dörtgen (her açıdan görünür), uçları yumuşak; hep aynı rüzgâr yönü
func _wind_streaks(n: int, life: float, box: Vector3, vmin: float, vmax: float, length: float, width: float, col: Color) -> GPUParticles3D:
	var p = GPUParticles3D.new()
	p.amount = n
	p.lifetime = life
	p.preprocess = life
	p.visibility_aabb = AABB(Vector3(-60, -30, -60), Vector3(120, 60, 120))
	var pm = ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = box
	pm.direction = WIND
	pm.spread = 6.0
	pm.initial_velocity_min = vmin
	pm.initial_velocity_max = vmax
	pm.gravity = Vector3(0, -0.4, 0)
	pm.turbulence_enabled = true
	pm.turbulence_noise_strength = 0.6
	pm.turbulence_influence_min = 0.02
	pm.turbulence_influence_max = 0.08
	pm.scale_min = 0.6
	pm.scale_max = 1.3
	pm.color_ramp = FX._gradient([Color(col.r, col.g, col.b, 0.0), col, col, Color(col.r, col.g, col.b, 0.0)])
	p.process_material = pm
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# çizgi doğrudan rüzgâr yönünde modellenir (tüm parçacıklar aynı yöne akar; hız hizalaması açıları dağıtıyordu)
	var side = WIND.cross(Vector3.UP).normalized()
	for ax in [Vector3.UP, side]:
		var w = ax * width * 0.5
		var h = WIND * length * 0.5
		var q = [[-w - h, Vector2(0, 1)], [w - h, Vector2(1, 1)], [w + h, Vector2(1, 0)], [-w + h, Vector2(0, 0)]]
		for i in [0, 1, 2, 0, 2, 3]:
			st.set_uv(q[i][1])
			st.add_vertex(q[i][0])
	var mesh = st.commit()
	var m = StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = FX.tex_soft   # dairesel yumuşak doku uzunlamasına gerilir: uçları sivri, ortası dolu çizgi
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA   # kameranın dibinden geçen çizgi ekranı bant gibi kesmez
	m.distance_fade_min_distance = 2.0
	m.distance_fade_max_distance = 8.0
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.disable_receive_shadows = true
	mesh.surface_set_material(0, m)
	p.draw_pass_1 = mesh
	p.emitting = false
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(p)
	return p


func _emitter(n: int, life: float, box: Vector3, dir: Vector3, vmin: float, vmax: float, tex: Texture2D, add: bool, cols: Array, size: float, spin: bool) -> GPUParticles3D:
	var p = GPUParticles3D.new()
	p.amount = n
	p.lifetime = life
	p.preprocess = life
	p.visibility_aabb = AABB(Vector3(-60, -30, -60), Vector3(120, 60, 120))
	var pm = ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = box
	pm.direction = dir.normalized()
	pm.spread = 35.0
	pm.initial_velocity_min = vmin
	pm.initial_velocity_max = vmax
	pm.gravity = Vector3(0, -0.15, 0) if spin else Vector3.ZERO
	pm.turbulence_enabled = true
	pm.turbulence_noise_strength = 1.5
	pm.turbulence_influence_min = 0.05
	pm.turbulence_influence_max = 0.2
	if spin:
		pm.angular_velocity_min = -180
		pm.angular_velocity_max = 180
		pm.angle_max = 360
	pm.color_ramp = FX._gradient(cols)
	p.process_material = pm
	var q = QuadMesh.new()
	q.size = Vector2(size, size * (0.6 if spin else 1.0))
	q.material = FX._draw_mat(tex, add)
	p.draw_pass_1 = q
	p.emitting = false
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(p)
	return p


func _flock() -> Node3D:
	## Basit kuş sürüsü: kanat çırpan V şekilleri, oyuncunun üstünde geniş daireler çizer
	var root = Node3D.new()
	add_child(root)
	var b = MB.new()
	b.add("box", Vector3(-0.35, 0, 0), Vector3(0.7, 0.03, 0.22), Color(0.15, 0.15, 0.18), Vector3(0, 0, 15))
	b.add("box", Vector3(0.35, 0, 0), Vector3(0.7, 0.03, 0.22), Color(0.15, 0.15, 0.18), Vector3(0, 0, -15))
	b.add("box", Vector3(0, 0, 0.05), Vector3(0.12, 0.08, 0.4), Color(0.2, 0.2, 0.22))
	var mesh = b.build(LazyFx.g("Props").toon())
	for i in randi_range(5, 9):
		var mi = MeshInstance3D.new()
		mi.mesh = mesh
		mi.position = Vector3(randf_range(-4, 4), randf_range(-1.5, 1.5), randf_range(-4, 4))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(mi)
	root.set_meta("phase", randf() * TAU)
	root.set_meta("r", randf_range(60, 140))
	root.set_meta("h", randf_range(45, 80))
	root.set_meta("spd", randf_range(0.08, 0.14))
	return root


## orman sesi (kuş / cırcır) ve en yakın suyun akışı: yumuşakça açılıp kısılır
const ORTAM := 0.6   # ortam seslerinin genel kısıklığı (2026-12-24 oyuncu: "atmosferik sesler çok açık, bi tık kıs")
var _ses := {}
var _ses_t := 0.0
var _su_at := Vector3.ZERO
var _su_var := false
var _koy := ""
## kendi ortam sesi olan köyler (tools/ses/koy_ortam.py üretir): içindeyken orman sesi yerine çalar
const KOY_SES := ["kiri", "kumo", "suna", "iwa", "ame", "konoha", "kusa", "nami", "oto", "shimo", "taki", "tani", "tetsu", "uzushio", "yu"]
## köyün içinde orman sesinin (kuş / cırcır) ne kadarı kalır: ormanlık köylerde kısık kalır, öbürlerinde hiç (Kiri'de kuş olmaz)
const KOY_ORMAN := {"konoha": 0.6, "kusa": 0.5, "taki": 0.35, "tani": 0.45, "yu": 0.3}


func _sesler(dt: float, p: Vector3, night: bool, ic: bool) -> void:
	if _ses.is_empty():
		for k in ["orman_gunduz", "orman_gece", "dere_akis"] + KOY_SES.map(func(v): return "koy_" + v):
			var s: AudioStreamWAV = load("res://assets/sfx/%s.wav" % k).duplicate()
			s.loop_mode = AudioStreamWAV.LOOP_FORWARD
			s.loop_end = s.data.size() / 2
			var a: Node = AudioStreamPlayer3D.new() if k == "dere_akis" else AudioStreamPlayer.new()
			a.stream = s
			a.volume_db = -60.0
			if a is AudioStreamPlayer3D:
				a.max_distance = 60.0
				a.unit_size = 9.0
			add_child(a)
			a.play()
			_ses[k] = a
	_ses_t -= dt
	if _ses_t <= 0.0:
		_ses_t = 0.6
		var en := 1e9
		for r in [0.0, 7.0, 15.0, 26.0]:
			for j in (1 if r == 0.0 else 8):
				var q := p + Vector3(cos(j * PI / 4.0) * r, 0, sin(j * PI / 4.0) * r)
				var th := Game.terrain_height(q.x, q.z)
				var wl: float = Game.water_level(q.x, q.z, th)
				if wl > th + 0.05 and wl > 0.2 and r < en:
					en = r
					_su_at = Vector3(q.x, wl, q.z)
			if en < 1e8:
				break
		_su_var = en < 1e8
		_koy = WorldDay.village_of(p)
	var ok: float = Game.world.env.orman_k if Game.world else 0.0
	var koy_var: bool = _koy in KOY_SES and not ic
	if koy_var:
		ok *= float(KOY_ORMAN.get(_koy, 0.0))   # köyün kendi havası çalar: Kiri'de kuş, Suna'da cırcır olmaz
	var hd := {"orman_gunduz": 0.0 if night or ic else ok, "orman_gece": ok if night and not ic else 0.0, "dere_akis": 1.0 if _su_var and not ic else 0.0}
	for v in KOY_SES:
		hd["koy_" + v] = (1.0 if v == _koy and koy_var else 0.0)
	var kis := ORTAM * float(Game.settings.get("sfx", 1.0))   # ayarlardaki efekt sesine de bağlı (eskiden hep tam açıktı)
	if Game.player == null:
		for k in hd:
			hd[k] = 0.0   # ana menüde durağan resim var: arkadaki dünyanın rüzgârı / suyu duyulmaz
	for k in _ses:
		var v := db_to_linear(_ses[k].volume_db)
		_ses[k].volume_db = linear_to_db(maxf(move_toward(v, float(hd[k]) * kis * (0.5 if k == "dere_akis" else (0.42 if k.begins_with("koy_") else 0.32)), dt * 0.25), 0.001))
	_ses["dere_akis"].global_position = (_ses["dere_akis"].global_position as Vector3).lerp(_su_at, minf(1.0, dt * 2.0))


func _process(dt: float) -> void:
	t += dt
	var pl = Game.player
	var cam = get_viewport().get_camera_3d()
	if cam == null:
		return
	var p = cam.global_position if pl == null else pl.global_position
	var biome = Game.biome_at(p.x, p.z)
	if Interiors.inst != null and Interiors.inst.inside != "":
		biome = -1   # iç mekân: kar / kum / yaprak savrulması odaya girmez
	var tod: float = Game.world.env.time_of_day if Game.world else 0.4
	var night = tod < 0.23 or tod > 0.79
	_sesler(dt, p, night, biome == -1)
	load("res://scripts/world/orman_isik.gd").guncelle(Game.world.env if Game.world else null)
	# 2 orman, 4 yağmur, 7 çimen, 10 bataklık, 11 köy
	# süzülen yapraklar yalnızca ormanda (köyde/çayırda havada asılı nokta gibi duruyordu)
	# rüzgârla uçuşan yapraklar: yeşil her bölgede (köy dahil) genel, ormanda yoğun
	var leafy = biome in [2, 4, 6, 7, 10, 11]
	leaves.emitting = leafy and not night
	leaves.amount_ratio = 1.0 if biome == 2 else 0.4
	fireflies.emitting = night and biome in [2, 4, 6, 7, 10]
	sand.emitting = biome == 3 or biome == 13
	sand_grit.emitting = sand.emitting or (_koy == "iwa" and biome != -1)   # Iwa: kaya yarıklarında yerden savrulan ince toz
	var snowy = biome in [8, 15]
	blizzard.emitting = snowy
	blizzard_flakes.emitting = snowy
	var bstorm = Game.world != null and Game.world.env.weather == "kar"
	blizzard.amount_ratio = 1.0 if bstorm else 0.25
	blizzard_flakes.amount_ratio = 1.0 if bstorm else 0.35
	# gerçek kum fırtınası havasında yoğun, normalde hafif esinti
	var storm = Game.world != null and Game.world.env.weather == "kum fırtınası"
	sand.amount_ratio = 1.0 if storm else 0.15
	sand_grit.amount_ratio = 1.0 if storm else 0.3
	_fall_t -= dt
	if _fall_t <= 0.0 or p.distance_to(_fall_at) > 18.0:
		_fall_t = 2.0
		_fall_at = p
		_refresh_fall(p)
	if night:
		for e in fall_pool:
			e.emitting = false
	for e in [leaves, fireflies, sand, sand_grit, blizzard, blizzard_flakes]:
		var windy = e in [sand, sand_grit, blizzard, blizzard_flakes]
		e.global_position = p + Vector3(0, 6 if e == leaves else (0.3 if e == sand_grit else (3.0 if e in [blizzard, blizzard_flakes] else 1.5)), 0) - (Vector3(14, 0, 4) if windy else Vector3.ZERO)   # rüzgârın geldiği yandan doğsun
	for f in birds:
		var ph: float = f.get_meta("phase") + t * float(f.get_meta("spd"))
		var r: float = f.get_meta("r")
		var center = Vector3(round(p.x / 200.0) * 200.0, 0, round(p.z / 200.0) * 200.0)
		var pos = center + Vector3(cos(ph) * r, Game.ground_height(center.x, center.z) + float(f.get_meta("h")), sin(ph) * r)
		f.look_at_from_position(pos, pos + Vector3(-sin(ph), 0, cos(ph)), Vector3.UP)
		f.visible = not night
		for i in f.get_child_count():
			var w = f.get_child(i)
			w.rotation.z = sin(t * 9.0 + i) * 0.5
