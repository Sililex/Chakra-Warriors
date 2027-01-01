extends Node
## Oyuncu çevresindeki 2 km'lik yerel yol dokusu (2 m/piksel). Yol çoklu çizgileri ortografik kamerayla
## tepeden bir SubViewport'a çizilir; arazi shader'ı (terrain.gdshader) bu dokuyu yol maskesi olarak kullanır.
## Ayrıca küçük harita için stilize yerel harita dokusu üretir (local_map / local_rect).

const SIZE := 2048.0         # yol penceresi (m)
const PIX := 1024
const RECENTER := 420.0
const MAP_SIZE := 1600.0      # küçük harita penceresi (m)
const MAP_PIX := 512

var texture: Texture2D
var rect := Vector4.ZERO      # x0, z0, boyut, -
var version := 0
var local_map: Texture2D       # küçük harita: arazi rengi + yollar + nehirler + köyler
var local_rect := Vector4.ZERO
var center := Vector2(1e9, 1e9)

var _sv: SubViewport
var _cam: Camera3D
var _mesh: MeshInstance3D
var _msv: SubViewport
var _mcam: Camera3D
var _mroads: MeshInstance3D
var _mground: MeshInstance3D
var _mmat: ShaderMaterial
var _pending := 0
## Köy içi ara sokak patikaları + ev tabanları (CityLandscape, Builder): dünya xz [a, e, yarı genişlik]. Yol dokusunun G kanalına
## çizilir: çimen (R ya da G) burada çıkmaz; arazi yalnız R'yi (gerçek yollar) okur, köy zemini toprağa boyanmaz.
static var lanes: Array = []
static var lanes_dirty := false
var _lane_mesh: MeshInstance3D
var _lane_t := 0.0


func _ready() -> void:
	_sv = _make_viewport(PIX)
	_cam = _ortho_cam(_sv, SIZE)
	_mesh = MeshInstance3D.new()
	var m = ShaderMaterial.new()
	m.shader = _ribbon_shader(false)
	_mesh.material_override = m
	_sv.add_child(_mesh)
	_lane_mesh = MeshInstance3D.new()
	var lm = ShaderMaterial.new()
	lm.shader = Shader.new()
	lm.shader.code = Game.sh("""shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never, depth_test_disabled;
void fragment() {
	float e = 1.0 - smoothstep(0.36, 0.5, abs(UV.x - 0.5));
	ALBEDO = vec3(COLOR.r * e, e, 0.0);   // R: toprak sokak (arazi boyar), G: çimen maskesi
}""")
	_lane_mesh.material_override = lm
	_sv.add_child(_lane_mesh)
	# küçük harita
	_msv = _make_viewport(MAP_PIX)
	_mcam = _ortho_cam(_msv, MAP_SIZE)
	_mground = MeshInstance3D.new()
	var q = PlaneMesh.new()
	q.size = Vector2(MAP_SIZE * 1.02, MAP_SIZE * 1.02)
	_mground.mesh = q
	_mmat = ShaderMaterial.new()
	_mmat.shader = load("res://shaders/local_map.gdshader")
	Game.setup_height_material(_mmat)
	_mmat.set_shader_parameter("albedo_map", Game.albedo_tex)
	_mground.material_override = _mmat
	_msv.add_child(_mground)
	_mroads = MeshInstance3D.new()
	var rm = ShaderMaterial.new()
	rm.shader = _ribbon_shader(true)
	_mroads.material_override = rm
	_msv.add_child(_mroads)


func _make_viewport(px: int) -> SubViewport:
	var sv = SubViewport.new()
	sv.size = Vector2i(px, px)
	sv.own_world_3d = true
	sv.transparent_bg = false
	sv.render_target_update_mode = SubViewport.UPDATE_DISABLED
	sv.msaa_3d = Game.kucuk_msaa(Viewport.MSAA_2X)
	add_child(sv)
	var we = WorldEnvironment.new()
	var env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0, 0, 0)
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	we.environment = env
	sv.add_child(we)
	return sv


func _ortho_cam(sv: SubViewport, size: float) -> Camera3D:
	var c = Camera3D.new()
	c.projection = Camera3D.PROJECTION_ORTHOGONAL
	c.size = size
	c.near = 1.0
	c.far = 2000.0
	c.rotation_degrees = Vector3(-90, 0, 0)
	c.current = true
	sv.add_child(c)
	return c


func _ribbon_shader(colored: bool) -> Shader:
	var s = Shader.new()
	if colored:
		s.code = Game.sh("""shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, depth_test_disabled;
void fragment() {
	float e = 1.0 - smoothstep(0.3, 0.5, abs(UV.x - 0.5));
	ALBEDO = COLOR.rgb;
	ALPHA = e * COLOR.a;
}""")
	else:
		s.code = Game.sh("""shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never, depth_test_disabled;
void fragment() {
	float e = 1.0 - smoothstep(0.32, 0.5, abs(UV.x - 0.5));
	ALBEDO = vec3(1.0);
	ALPHA = e;
}""")
	return s


## dirt: köy ara sokağı / patika -> arazide TOPRAK yol olarak boyanır (R + G); değilse yalnız çimen maskesi (G: ev tabanı, meydan)
static func add_lane(a: Vector2, e: Vector2, half := 2.4, dirt := false) -> void:
	lanes.append([a, e, half, dirt])
	lanes_dirty = true


## Bu yerin yol / çimen dokusu çizilmiş mi (değilse arazi hâlâ önceki yerin yollarını gösterir)
func hazir(p: Vector3) -> bool:
	return _pending == 0 and texture != null and Vector2(p.x, p.z).distance_to(center) < RECENTER + 100.0


func _process(dt: float) -> void:
	if _pending > 0:
		return
	var cam = get_viewport().get_camera_3d()
	if cam == null:
		return
	var p = cam.global_position
	var c = Vector2(p.x, p.z)
	_lane_t += dt
	if lanes_dirty and _lane_t > 1.5 and center.x < 1e8:   # köy kurulurken yeni patikalar: en fazla 1.5 sn'de bir yeniden çiz
		lanes_dirty = false
		_lane_t = 0.0
		_rebuild()
		return
	if c.distance_to(center) < RECENTER:
		return
	center = Vector2(snappedf(c.x, 64.0), snappedf(c.y, 64.0))
	_rebuild()


var _job := []   # arka planda kurulan ağlar: [yol, patika, küçük harita yolları]


## Şerit ağları arka planda kurulur (ana iş parçacığında 240 ms donduruyordu: hızlı koşarken ve köy kurulurken her yenilemede takılma)
func _build_job(ls: Array) -> void:
	var m = Vector2(center.x, -center.y)
	var a = _ribbons(Game.road_segments_near(m, SIZE * 0.75), 1.0, false)
	var b = _lane_ribbons(ls)
	var c = _ribbons(Game.road_segments_near(m, MAP_SIZE * 0.75), 2.6, true)
	_job = [a, b, c]


func _rebuild() -> void:
	_pending = 1
	var ls = lanes.duplicate()
	var tid = WorkerThreadPool.add_task(_build_job.bind(ls))
	while not WorkerThreadPool.is_task_completed(tid):
		await get_tree().process_frame
	WorkerThreadPool.wait_for_task_completion(tid)
	_mesh.mesh = _job[0]
	_lane_mesh.mesh = _job[1]
	_mroads.mesh = _job[2]
	_job = []
	for cam in [_cam, _mcam]:
		cam.position = Vector3(center.x, 1000.0, center.y)
	_mground.position = Vector3(center.x, 0, center.y)
	_mmat.set_shader_parameter("center", center)
	rect = Vector4(center.x - SIZE * 0.5, center.y - SIZE * 0.5, SIZE, 0)
	local_rect = Vector4(center.x - MAP_SIZE * 0.5, center.y - MAP_SIZE * 0.5, MAP_SIZE, 0)
	_sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_msv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	# çizim bitince görüntü kapısı dokusunu kalıcı dokuya kopyala (başka materyallerde güvenle örneklenir)
	for i in 3:
		await RenderingServer.frame_post_draw
	var img: Image = _sv.get_texture().get_image()
	img.convert(Image.FORMAT_RG8)   # R: yollar (arazi + çimen), G: patika/ev tabanı (yalnız çimen)
	texture = ImageTexture.create_from_image(img)
	local_map = ImageTexture.create_from_image(_msv.get_texture().get_image())
	_sv.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_msv.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_pending = 0
	version += 1


## Ara sokak patikaları (pencere içindekiler): yarı genişlik 2.4 m (patika 1.5 m + kenar; 2 m/piksel dokuda kaybolmasın)
func _lane_ribbons(ls: Array) -> ArrayMesh:
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n = 0
	for ln in ls:
		var a: Vector2 = ln[0]
		var e: Vector2 = ln[1]
		var half: float = ln[2]
		var dirt_c := Color(1, 0, 0) if ln.size() > 3 and bool(ln[3]) else Color(0, 0, 0)
		if a.distance_to(center) > SIZE * 0.75:
			continue
		var A = Vector3(a.x, 0, a.y)
		var B = Vector3(e.x, 0, e.y)
		var dir = B - A
		if dir.length() < 0.01:
			continue
		dir = dir.normalized()
		var side = Vector3(-dir.z, 0, dir.x) * half
		A -= dir * half * 0.5
		B += dir * half * 0.5
		for q in [[A - side, 0.0], [A + side, 1.0], [B + side, 1.0], [A - side, 0.0], [B + side, 1.0], [B - side, 0.0]]:
			st.set_uv(Vector2(q[1], 0))
			st.set_color(dirt_c)
			st.add_vertex(q[0])
		n += 1
	if n == 0:
		return null
	return st.commit()


## Yol parçalarından şerit ağı (UV.x yol kesiti, köşelerde yuvarlak kapak için ek dörtgen)
func _ribbons(segs: Array, width_mul: float, colored: bool, mer := Vector2.INF, boy := MAP_SIZE, kad := 0) -> ArrayMesh:
	if mer == Vector2.INF:
		mer = center
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var road_col = Color(0.62, 0.42, 0.24, 1.0)
	var street_col = Color(0.55, 0.5, 0.45, 1.0)
	for e in segs:
		var rl: Dictionary = Game.roads[e.x]
		if rl.has("nopaint") and rl["nopaint"].has(e.y):
			continue   # Hokage Kayası merdiveni: uçurum yüzüne toprak yol boyanmaz
		if kad > 0 and rl["kind"] != "road" and (kad > 1 or rl["kind"] == "path"):
			continue   # uzak karo: yalnız ana yollar
		var pts: PackedVector2Array = rl["pts"]
		var a: Vector2 = pts[e.y]
		var b: Vector2 = pts[e.y + 1]
		var half = {"road": 8.0, "street": 9.0, "path": 2.6, "lane": 4.6}.get(rl["kind"], 8.0) * (width_mul if kad == 0 or rl["kind"] == "road" else 1.6)
		var A = Vector3(a.x, 0, -a.y)
		var B = Vector3(b.x, 0, -b.y)
		var dir = (B - A)
		if dir.length() < 0.01:
			continue
		dir = dir.normalized()
		var side = Vector3(-dir.z, 0, dir.x) * half
		A -= dir * half * 0.6
		B += dir * half * 0.6
		var col = road_col if rl["kind"] != "street" else street_col
		var quad = [[A - side, 0.0], [A + side, 1.0], [B + side, 1.0], [A - side, 0.0], [B + side, 1.0], [B - side, 0.0]]
		for q in quad:
			st.set_uv(Vector2(q[1], 0))
			st.set_color(col)
			st.add_vertex(q[0])
	if colored:
		# Konoha'nın içinden geçen nehir (köyün kendi yatağı)
		var KB = Game.konoha_bl
		if KB != null and mer.distance_to(Vector2(KB.O.x, KB.O.z)) < boy + 1400.0:
			for i in 58:
				var za := -660.0 + i * 32.0
				var A := Vector3(KB.O.x + KB.river_x(za), 0, KB.O.z + za)
				var B := Vector3(KB.O.x + KB.river_x(za + 32.0), 0, KB.O.z + za + 32.0)
				var dir := (B - A).normalized()
				var side := Vector3(-dir.z, 0, dir.x) * 24.0
				for q in [[A - side, 0.0], [A + side, 1.0], [B + side, 1.0], [A - side, 0.0], [B + side, 1.0], [B - side, 0.0]]:
					st.set_uv(Vector2(q[1], 0))
					st.set_color(Color(0.3, 0.55, 0.85, 1.0))
					st.add_vertex(q[0])
		if Game.kumo_bl != null and mer.distance_to(Vector2(Game.kumo_bl.O.x, Game.kumo_bl.O.z)) < boy + 1400.0:
			_kumo_ciz(st, Game.kumo_bl.O, kad)
		# nehirler (mavi, geniş)
		for rv in Game.rivers:
			for i in range(rv.size() - 1):
				var A = Vector3(rv[i][0], 0, -float(rv[i][1]))
				var B = Vector3(rv[i + 1][0], 0, -float(rv[i + 1][1]))
				if Vector2(A.x, A.z).distance_to(mer) > boy * 3 and Vector2(B.x, B.z).distance_to(mer) > boy * 3:
					continue
				var dir = (B - A).normalized()
				var side = Vector3(-dir.z, 0, dir.x) * 60.0
				for q in [[A - side, 0.0], [A + side, 1.0], [B + side, 1.0], [A - side, 0.0], [B + side, 1.0], [B - side, 0.0]]:
					st.set_uv(Vector2(q[1], 0))
					st.set_color(Color(0.3, 0.55, 0.85, 1.0))
					st.add_vertex(q[0])
	var mesh = st.commit()
	return mesh


## Kumogakure'nin zemini vadide değil iğne tepelerinde: tepeler, üstlerindeki sokaklar, köprüler ve merdivenler köyün kendi planından
## çizilir (2026-12-27 Discord: "Kumogakure haritada yok"; yol verisi yalnız vadi yollarını biliyordu)
static var _kumo := {}
static func _kumo_ciz(st: SurfaceTool, O: Vector3, kad: int) -> void:
	if _kumo.is_empty():
		_kumo = {"p": JSON.parse_string(FileAccess.get_file_as_string("res://data/world/kumo_plan.json")), "g": JSON.parse_string(FileAccess.get_file_as_string("res://data/world/kumo_geo.json")),
			"y": JSON.parse_string(FileAccess.get_file_as_string("res://data/world/sehir/kumo_yaya.json"))["yol"]}
	var nk: Array = _kumo["p"]["needles"].duplicate()
	nk.sort_custom(func(a, b): return float(a["h"]) < float(b["h"]))   # yüksek tepe üstte
	for n in nk:
		var c := Vector3(O.x + float(n["x"]), 0, O.z + float(n["z"]))
		var sh: Array = n["sh"]
		var k := clampf((float(n["h"]) - 140.0) / 160.0, 0.0, 1.0)   # yükseldikçe açılır
		var ic := Color(0.66, 0.62, 0.54).lerp(Color(0.86, 0.83, 0.76), k)
		var kenar := PackedVector3Array()
		for i in sh.size():
			var a := TAU * i / sh.size()
			kenar.append(c + Vector3(cos(a), 0, sin(a)) * float(n["r"]) * float(sh[i]))
		for i in kenar.size():
			for q in [c, kenar[i], kenar[(i + 1) % kenar.size()]]:
				st.set_uv(Vector2(0.5, 0))
				st.set_color(ic)
				st.add_vertex(q)
		for i in kenar.size():
			_serit(st, kenar[i], kenar[(i + 1) % kenar.size()], 4.0 if kad == 0 else 7.0, Color(0.36, 0.31, 0.27))
	if kad > 1:
		return
	for yl in _kumo["y"]:
		var pts: Array = yl["pts"]
		for i in pts.size() - 1:
			_serit(st, O + Vector3(pts[i][0], 0, pts[i][1]), O + Vector3(pts[i + 1][0], 0, pts[i + 1][1]), 5.0 if kad == 0 else 8.0, Color(0.55, 0.5, 0.45))
	for w in _kumo["g"]["ws"]:
		_serit(st, O + Vector3(w["land"][0], 0, w["land"][2]), O + Vector3(w["top"][0], 0, w["top"][2]), 5.0, Color(0.5, 0.44, 0.38))
	for lk in _kumo["g"]["links"]:
		_serit(st, O + Vector3(lk["p0"][0], 0, lk["p0"][2]), O + Vector3(lk["p1"][0], 0, lk["p1"][2]), 5.5 if kad == 0 else 9.0,
			Color(0.75, 0.24, 0.18) if String(lk["k"]) == "red" else Color(0.45, 0.3, 0.18))


static func _serit(st: SurfaceTool, a: Vector3, b: Vector3, yari: float, col: Color) -> void:
	a.y = 0.0
	b.y = 0.0
	var dir := b - a
	if dir.length() < 0.01:
		return
	dir = dir.normalized()
	var side := Vector3(-dir.z, 0, dir.x) * yari
	a -= dir * yari * 0.4
	b += dir * yari * 0.4
	for q in [[a - side, 0.0], [a + side, 1.0], [b + side, 1.0], [a - side, 0.0], [b + side, 1.0], [b - side, 0.0]]:
		st.set_uv(Vector2(q[1], 0))
		st.set_color(col)
		st.add_vertex(q[0])


# ------------------------------------------------------------------ kaydırmalı harita (ui/map_view.gd): dünyanın her yeri karo karo
const KARO := [1600.0, 6400.0, 25600.0]   # kademe -> karonun kenarı (m); 512 piksel
const KARO_PIX := 512
const KARO_EN := 72                        # bellekte tutulan en çok karo
static var _karo := {}                     # Vector3i(kademe, x, z) -> ImageTexture (en eski başta)
var _kbek: Array = []
var _kis := false
var _ksv: SubViewport
var _kcam: Camera3D
var _kyer: MeshInstance3D
var _kyol: MeshInstance3D
var _kmat: ShaderMaterial
var _kag: ArrayMesh


func karo(k: Vector3i) -> Texture2D:
	return _karo.get(k)


## İstenen karolar (en önemlisi başta); boş dizi: harita kapandı, dur
func karo_iste(l: Array) -> void:
	_kbek = l.filter(func(k): return not _karo.has(k))
	if not _kis and not _kbek.is_empty():
		_karo_dongu()


func _karo_ag(m: Vector2, boy: float, kad: int) -> void:
	_kag = _ribbons(Game.road_segments_near(Vector2(m.x, -m.y), boy * 0.75), [2.0, 3.4, 6.0][kad], true, m, boy, kad)


func _karo_dongu() -> void:
	_kis = true
	if _ksv == null:
		_ksv = _make_viewport(KARO_PIX)
		_kcam = _ortho_cam(_ksv, KARO[0])
		_kyer = MeshInstance3D.new()
		var q := PlaneMesh.new()
		q.size = Vector2.ONE
		_kyer.mesh = q
		_kmat = _mmat.duplicate()
		_kyer.material_override = _kmat
		_ksv.add_child(_kyer)
		_kyol = MeshInstance3D.new()
		_kyol.material_override = _mroads.material_override
		_ksv.add_child(_kyol)
	while not _kbek.is_empty():
		var k: Vector3i = _kbek.pop_front()
		if _karo.has(k):
			continue
		var boy: float = KARO[k.x]
		var m := Vector2((k.y + 0.5) * boy, (k.z + 0.5) * boy)
		var tid := WorkerThreadPool.add_task(_karo_ag.bind(m, boy, k.x))
		while not WorkerThreadPool.is_task_completed(tid):
			await get_tree().process_frame
		WorkerThreadPool.wait_for_task_completion(tid)
		_kyol.mesh = _kag
		_kcam.size = boy
		_kcam.position = Vector3(m.x, 1000.0, m.y)
		_kyer.position = Vector3(m.x, 0.0, m.y)
		_kyer.scale = Vector3(boy * 1.02, 1.0, boy * 1.02)
		_kmat.set_shader_parameter("center", m)
		_kmat.set_shader_parameter("adim", maxf(6.0, boy / KARO_PIX * 0.7))
		_ksv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		for i in 3:   # iki karede bir önceki karonun görüntüsü geliyordu
			await RenderingServer.frame_post_draw
		var im := _ksv.get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		_karo[k] = ImageTexture.create_from_image(im)
		if _karo.size() > KARO_EN:
			_karo.erase(_karo.keys()[0])
	_ksv.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_kis = false
