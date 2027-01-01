extends Node3D
## Geometri clipmap'i: kameranın etrafında iç içe halkalar. Yakında 2 m, en uzakta 512 m aralık (~32 km görüş).
## Yükseklik vertex shader'da makro harita + ayrıntı gürültüsünden hesaplanır (Game.terrain_height ile aynı).

const LEVELS := 9
const N := 128
const BASE := 2.0
const NEAR_TAP_LEVELS := 3   # bu kadar yakın halka yumuşak (5 noktalı) normal hesaplar; ötesi tek nokta (512 m+)

## boyalı zemin dokuları (world_bl/ground): sıra = gölgelendiricideki katman numarası
const ZEMIN := ["fire_grass", "fire_forest_floor", "fire_path", "common_shore_wet", "fire_gravel", "earth_granite", "earth_scree", "earth_alpine_grass",
	"falls_wet_moss_rock", "frost_snow", "frost_tundra", "grass_dry", "grass_tall_base", "grass_fern_floor", "wind_sand_ripple", "wind_sand_hard",
	"wind_clay_cracked", "wind_canyon_rock", "water_beach_sand", "water_black_sand", "water_moss", "water_wet_stone", "water_swamp_mud", "lightning_crag",
	"lightning_crag_moss", "lightning_glass_sand", "earth_stone_step", "earth_slag", "hot_momiji", "fire_tallgrass", "fire_moss"]
## ülke: [açık zemin, orman altı, yar, kıyı, patika]
const TAKIM := {"fire": [0, 1, 5, 3, 2], "rivers": [29, 30, 8, 4, 2], "wind": [14, 16, 17, 15, 15], "rain": [20, 22, 21, 22, 4], "grass": [12, 13, 24, 3, 2],
	"stone": [10, 6, 23, 4, 4], "earth": [7, 6, 23, 4, 2], "waterfall": [29, 1, 8, 4, 2], "sound": [12, 1, 23, 3, 2], "hotwater": [0, 28, 23, 18, 2],
	"frost": [9, 10, 5, 4, 10], "lightning": [7, 24, 23, 25, 4], "iron": [9, 27, 27, 19, 10], "north": [10, 6, 5, 4, 4], "water": [20, 22, 21, 18, 18],
	"waves": [29, 1, 24, 18, 2], "whirlpool": [0, 30, 24, 18, 15]}
static var _dizi: Texture2DArray


static func zemin_dizi() -> Texture2DArray:
	if _dizi == null:
		var l: Array[Image] = []
		for n in ZEMIN:
			l.append((load("res://assets/world_bl/ground/%s.png" % n) as Texture2D).get_image())
		_dizi = Texture2DArray.new()
		_dizi.create_from_images(l)
	return _dizi


static var _ulke_im: Image
static var _top_renk := {}


## Bulunulan ülkenin çıplak toprak rengi (zemin dokusunun ortalaması): yerden kopan taş ve toprak zeminle aynı renkte olsun
static func toprak_renk(p: Vector3) -> Color:
	if _ulke_im == null:
		_ulke_im = (load("res://data/world/ulke.png") as Texture2D).get_image()
		if _ulke_im.is_compressed():
			_ulke_im.decompress()
	var W := _ulke_im.get_width()
	var H := _ulke_im.get_height()
	var px := clampi(int((p.x - Game.x0) / (Game.hw * Game.res) * W), 0, W - 1)
	var pz := clampi(int((p.z + Game.y1) / (Game.hh * Game.res) * H), 0, H - 1)
	var i := clampi(int(_ulke_im.get_pixel(px, pz).r * 255.0 + 0.5), 0, 16)
	if not _top_renk.has(i):
		var t: Array = TAKIM.get(String(Game.world_info["countries"][i]["id"]), TAKIM["fire"])
		var son := Color(0.56, 0.43, 0.3)
		for k in [0, 4, 1, 3]:   # ot ve kar toprak değildir: ilk çıplak katman
			var im: Image = (load("res://assets/world_bl/ground/%s.png" % ZEMIN[t[k]]) as Texture2D).get_image()
			if im.is_compressed():
				im.decompress()
			im.resize(1, 1, Image.INTERPOLATE_LANCZOS)
			var c := im.get_pixel(0, 0)
			if c.g <= c.r and c.b <= c.r * 1.02:
				son = c
				break
		_top_renk[i] = son
	return _top_renk[i]


var meshes: Array[MeshInstance3D] = []
var spacings: Array[float] = []
var mats: Array[ShaderMaterial] = []
var _road_ver := -1


func _ready() -> void:
	var shader: Shader = load("res://shaders/terrain.gdshader")
	var vill := []
	for v in Game.world_info["villages"]:
		vill.append(Vector4(v["x"], -float(v["y"]), v["r"], 16 if String(v["id"]) == "kusa" else v.get("ground", 11)))   # Kusa: toprak avlu + ot öbekleri (çimen gölgelendiricisiyle aynı kod)
	for k in LEVELS:
		var s := BASE * pow(2.0, k)
		var mat := ShaderMaterial.new()
		mat.shader = shader
		Game.setup_height_material(mat)
		mat.set_shader_parameter("albedo_map", Game.albedo_tex)
		mat.set_shader_parameter("villages", vill)
		mat.set_shader_parameter("village_count", vill.size())
		for v in Game.world_info["villages"]:
			var hr: Dictionary = v.get("hokage_rock", {})
			if not hr.is_empty():
				mat.set_shader_parameter("hokage_rock", Vector4(float(hr["x0"]), float(hr["x1"]), -float(hr["y"]), float(hr["top"])))
		mat.set_shader_parameter("level_eps", k * 0.12)
		if Game.dx11:
			mat.set_shader_parameter("tex_pack0", _ground_pack(0))
			mat.set_shader_parameter("tex_pack1", _ground_pack(1))
		else:
			for tn in GROUND_TEX:
				mat.set_shader_parameter("tex_" + tn, load("res://assets/tex/%s.png" % tn))
		mat.set_shader_parameter("zem", zemin_dizi())
		mat.set_shader_parameter("ulke_map", load("res://data/world/ulke.png"))
		var zt := []
		var zy := []
		for c in Game.world_info["countries"]:
			var t: Array = TAKIM.get(String(c["id"]), TAKIM["fire"])
			zt.append(Vector4(t[0], t[1], t[2], t[3]))
			zy.append(float(t[4]))
		mat.set_shader_parameter("zem_t", zt)
		mat.set_shader_parameter("zem_y", PackedFloat32Array(zy))
		mat.set_shader_parameter("bl_on", 0.0 if OS.get_environment("OLD_TERRAIN") != "" else 1.0)
		mat.set_shader_parameter("texel", s)
		mat.set_shader_parameter("normal_taps", 5 if k < NEAR_TAP_LEVELS else 1)
		mat.set_shader_parameter("road_rect", Vector4.ZERO)
		var mi := MeshInstance3D.new()
		mi.mesh = _ring_mesh(s, k > 0)
		mi.material_override = mat
		mi.custom_aabb = AABB(Vector3(-1e6, -500, -1e6), Vector3(2e6, 2500, 2e6))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if k < 3 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		meshes.append(mi)
		spacings.append(s)
		mats.append(mat)


const GROUND_TEX := ["cobble", "stone", "rock", "sand", "forest", "dirt", "grass", "snow"]
static var _packs := {}
## DirectX 11: gölgelendirici başına 16 doku yuvası var; dört gri zemin dokusu tek dokunun R / G / B / A kanallarına konur
## (terrain.gdshader tex_pack0 / tex_pack1, sıra GROUND_TEX).
static func _ground_pack(i: int) -> ImageTexture:
	if not _packs.has(i):
		var src: Array[PackedByteArray] = []
		var sz := Vector2i.ZERO
		for k in 4:
			var im: Image = (load("res://assets/tex/%s.png" % GROUND_TEX[i * 4 + k]) as Texture2D).get_image()
			if im.is_compressed():
				im.decompress()
			im.clear_mipmaps()
			im.convert(Image.FORMAT_R8)
			if k == 0:
				sz = im.get_size()
			elif im.get_size() != sz:
				im.resize(sz.x, sz.y, Image.INTERPOLATE_LANCZOS)
			src.append(im.get_data())
		var out := PackedByteArray()
		out.resize(sz.x * sz.y * 4)
		for k in 4:
			var s := src[k]
			var o := k
			for b in s:
				out[o] = b
				o += 4
		_packs[i] = ImageTexture.create_from_image(Image.create_from_data(sz.x, sz.y, false, Image.FORMAT_RGBA8, out))
	return _packs[i]


func _ring_mesh(s: float, hole: bool) -> ArrayMesh:
	var verts := PackedVector3Array()
	var idx := PackedInt32Array()
	var half := N / 2
	for z in N + 1:
		for x in N + 1:
			verts.append(Vector3((x - half) * s, 0.0, (z - half) * s))
	var h0 := N / 4 + 2
	var h1 := 3 * N / 4 - 2
	for z in N:
		for x in N:
			if hole and x >= h0 and x < h1 and z >= h0 and z < h1:
				continue
			var a := z * (N + 1) + x
			var b := a + 1
			var c := a + N + 1
			var d := c + 1
			idx.append_array([a, b, c, b, d, c])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_INDEX] = idx
	var normals := PackedVector3Array()
	normals.resize(verts.size())
	normals.fill(Vector3.UP)
	arr[Mesh.ARRAY_NORMAL] = normals
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


func _process(_dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var c := cam.global_position
	for k in LEVELS:
		var snap := spacings[k] * 2.0
		meshes[k].global_position = Vector3(floor(c.x / snap) * snap, 0.0, floor(c.z / snap) * snap)
	# yerel yol dokusu yenilenince materyallere ver
	var rm = Game.world.get("road_map") if Game.world else null
	if rm and rm.version != _road_ver:
		_road_ver = rm.version
		for m in mats:
			m.set_shader_parameter("road_tex", rm.texture)
			m.set_shader_parameter("road_rect", rm.rect)
