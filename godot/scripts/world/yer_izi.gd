extends Node
## Yer izi: jutsunun yerde bıraktığı etki (su / yanık / rüzgâr / yarık). Çimen gölgelendiricisi okur: suda akış yönüne yatar ve
## suyun altında kalır, yanınca kısalıp kararır, rüzgârda yatıp doğrulur, yarıkta kaybolur. Yalnız veri: kendi görüntüsü yok.
## WaterWaves ile aynı yöntem: en çok MAX iz bir float dokuda (g_iz, iki satır). Oyuncu ve yapay zekâ aynı (WorldDamage.impact).
const SU := 1
const YANIK := 2
const RUZGAR := 3
const YARIK := 4
const BICIK := 5     # biçilmiş ot: köy şenliği / müsabaka alanı (kaldırılana dek durur)
const MAX := 16
const GOR := 75.0   # çimen yarıçapı 58 m: daha uzaktaki iz gönderilmez

static var inst: Node = null
static var acik := true     # test: önce / sonra karşılaştırması
static var izler: Array = []   # [konum, yarıçap, tür, yaş, ömür, yön (Vector2), güç]

var _img: Image
var _tex: ImageTexture
var _son := -1


static func ekle(p: Vector3, r: float, tur: int, omur: float, yon := Vector3.ZERO, guc := 1.0) -> void:
	if not acik or Game.player == null or r < 0.4 or p.distance_to(Game.player.global_position) > 200.0:
		return
	if inst == null or not is_instance_valid(inst):
		var sc = VFX.scene()
		if sc == null:
			return
		izler.clear()
		inst = load("res://scripts/world/yer_izi.gd").new()
		inst.name = "YerIzi"
		sc.add_child.call_deferred(inst)
	var y := Vector2(yon.x, yon.z)
	y = y.normalized() if y.length() > 0.01 else Vector2.ZERO
	for z in izler:   # aynı yere aynı türden ikinci vuruş izi tazeler
		if z[2] == tur and (z[0] as Vector3).distance_to(p) < maxf(0.6, r * 0.35):
			z[1] = maxf(z[1], r)
			z[4] = maxf(z[4], z[3] + omur)
			z[6] = maxf(z[6], guc)
			if y != Vector2.ZERO:
				z[5] = y
			return
	izler.append([p, minf(r, 40.0), tur, 0.0, maxf(omur, 0.3), y, guc])
	if izler.size() > 64:
		izler.pop_front()


static func sil(p: Vector3, tur: int) -> void:
	izler = izler.filter(func(z): return z[2] != tur or (z[0] as Vector3).distance_to(p) > 3.0)


func _ready() -> void:
	_img = Image.create(MAX, 2, false, Image.FORMAT_RGBAF)
	_tex = ImageTexture.create_from_image(_img)
	RenderingServer.global_shader_parameter_set("g_iz", _tex)


func _exit_tree() -> void:
	RenderingServer.global_shader_parameter_set("g_iz_n", 0.0)
	if inst == self:
		inst = null
		izler.clear()


func _process(dt: float) -> void:
	var i := izler.size() - 1
	while i >= 0:
		izler[i][3] += dt
		if izler[i][3] >= izler[i][4]:
			izler.remove_at(i)
		i -= 1
	var n := 0
	if Game.player != null and not izler.is_empty():
		var p: Vector3 = Game.player.global_position
		var yakin := izler.filter(func(z): return (z[0] as Vector3).distance_to(p) < GOR + z[1])
		if yakin.size() > MAX:
			yakin.sort_custom(func(a, b): return (a[0] as Vector3).distance_to(p) < (b[0] as Vector3).distance_to(p))
			yakin = yakin.slice(0, MAX)
		n = yakin.size()
		for k in n:
			var z: Array = yakin[k]
			# hızla oturur, ömrünün son üçte birinde doğrulur
			var g: float = z[6] * smoothstep(0.0, 0.25, z[3]) * (1.0 - smoothstep(z[4] * 0.66, z[4], z[3]))
			_img.set_pixel(k, 0, Color(z[0].x, z[0].z, z[1], z[2]))
			_img.set_pixel(k, 1, Color(z[5].x, z[5].y, z[0].y, g))
		if n > 0:
			_tex.update(_img)
	if n != _son:
		RenderingServer.global_shader_parameter_set("g_iz_n", float(n))
		_son = n
