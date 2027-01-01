class_name GroundMarks
extends RefCounted
## Zemin izleri: basan ayağın yerinde, zeminin türüne göre gerçek derinlikli iz (kar, kum, çamur, yatmış çimen; pati ve toynak dahil),
## su üstünde yürürken halka dalga + damla. Ayak sesiyle aynı anda çağrılır (Player._footstep / Enemy._footsteps); kalabalık, kedi köpek
## ve öküz kendi adım aralığıyla yol() üzerinden bırakır. Görünüş: shaders/ayak_izi.gdshader + plan/iz_atlas.py. Hepsi tek çizim.
## İz sayaçla değil havayla silinir: kar yağarken dolar, kum fırtınasında savrulur, durgun havada dakikalarca kalır.

const SAND := [1, 3, 13]     # 1 sahil, 3 çöl, 13 kum köyü
const SNOW := [8, 15]        # 8 kar ülkesi, 15 karlı köy
const AZAMI := 1400          # aynı anda duran iz (dolunca en eskisi gider)
enum { KAR, KUM, CAMUR, CIMEN, PATI, TOYNAK, KAR_KOS, KUM_KOS }

static var _mm: MultiMesh
static var _mi: MultiMeshInstance3D
static var _mat: ShaderMaterial
static var _sira := 0
static var _yol := {}        # iskeletsiz yürüyen (kalabalık, hayvan) -> [son iz yeri, sol mu]
static var _isik_t := -9999


static func _foot(model: Node3D) -> Dictionary:
	var sk: Skeleton3D = model.get("skel")
	if sk == null:
		return {}
	var out = {}
	for side in ["Left", "Right"]:
		var bi = sk.find_bone(side + "Foot")
		if bi < 0:
			continue
		var p: Vector3 = sk.global_transform * sk.get_bone_global_pose(bi).origin
		if out.is_empty() or p.y < (out["pos"] as Vector3).y:
			out = {"pos": p, "side": side}
	return out


## Adım anında: zemine göre iz/halka
static func step(who: Node3D, on_water: bool, water_y := 0.0) -> void:
	if who == null or not is_instance_valid(who) or who.get("model") == null:
		return
	if Interiors.inst and Interiors.inst.inside != "":
		return
	var f = _foot(who.model)
	if f.is_empty():
		return
	var p: Vector3 = f["pos"]
	if on_water:
		ripple(Vector3(p.x, water_y + 0.03, p.z), 1.0)
		return
	var v: Vector3 = who.velocity if who is CharacterBody3D else Vector3.ZERO
	var hiz := Vector2(v.x, v.z).length()
	var yon: Vector3 = Vector3(v.x, 0, v.z) if hiz > 0.6 else who.model.global_transform.basis.z * -1.0
	var olc: float = clampf((who.model as Node3D).global_transform.basis.get_scale().y, 0.4, 6.0)
	birak(p + yon.normalized() * 0.07 * olc, atan2(-yon.x, -yon.z), f["side"] == "Left", hiz, olc)


## Bu noktanın iz türü: [tür, derinlik m, ömür sn]; iz kalmayan zeminde (taş, tahta, sert yol) boş
static func zemin(p: Vector3, hiz := 0.0) -> Array:
	var th: float = Game.terrain_height(p.x, p.z)
	if p.y > th + 0.6:
		return []   # köprü, çatı, dal
	var b: int = Game.biome_at(p.x, p.z)
	var e = Game.world.env if Game.world else null
	var hava: String = e.weather if e else ""
	var yolda: float = Game.road_at(p.x, p.z)
	if b in SNOW:
		if b == 15 and yolda > 0.3:
			return []   # süpürülmüş taş sokak
		return [KAR_KOS if hiz > 5.5 else KAR, 0.115 if yolda < 0.3 else 0.05, 75.0 if hava == "kar" else 480.0]
	if b in SAND:
		return [KUM_KOS if hiz > 5.5 else KUM, 0.05 if yolda < 0.3 else 0.03, 22.0 if hava == "kum fırtınası" else 260.0]
	if b in [5, 9, 14]:
		return []
	var islak: float = Game.step_wetness(p)
	if islak > 0.3 and (yolda > 0.3 or b == 10 or Game.wet_at(p.x, p.z) > 0.6):
		return [CAMUR, 0.032, 90.0 if hava == "yağmur" else 300.0]
	if yolda < 0.3 and b in [2, 4, 6, 7, 10, 11]:
		return [CIMEN, 0.0, 16.0]   # ot kendi doğrulur
	return []


## Bir iz bırak. yaw: ilerleme yönü (0 = -Z), olc: ayak boyu katı, tur: -1 insan ayağı, PATI / TOYNAK hayvan
static func birak(at: Vector3, yaw: float, sol: bool, hiz := 0.0, olc := 1.0, tur := -1) -> void:
	var z := zemin(at, hiz)
	if z.is_empty() or (tur >= 0 and int(z[0]) == CIMEN):
		return
	if not _kur():
		return
	var h := func(dx: float, dz: float) -> float:
		return Game.terrain_height(at.x + dx, at.z + dz)
	var r := 0.3 * olc
	var ey: float = (h.call(-r, -r) + h.call(r, -r) + h.call(-r, r) + h.call(r, r)) * 0.25
	var ust := Vector3(h.call(-r, 0.0) - h.call(r, 0.0), 2.0 * r, h.call(0.0, -r) - h.call(0.0, r)).normalized()
	if ust.y < 0.6:
		return   # dik yamaç / kaya yüzü
	var ileri := Vector3(-sin(yaw), 0.0, -cos(yaw))
	ileri = (ileri - ust * ileri.dot(ust)).normalized()
	var bs := Basis(ileri.cross(ust), ust, -ileri)
	var k: int = int(z[0]) if tur < 0 else tur
	var c: Vector3 = Vector3(at.x, maxf(ey, h.call(0.0, 0.0)) + 0.012, at.z)
	_mm.set_instance_transform(_sira, Transform3D(bs.scaled(Vector3.ONE * olc), c))
	_mm.set_instance_custom_data(_sira, Color(k + (0 if sol else 8) + (16 if int(z[0]) in [KAR, KAR_KOS] else 0), float(z[1]) * minf(olc, 3.0) * (1.0 if tur < 0 else 0.8), fmod(Time.get_ticks_msec() * 0.001, 1024.0), float(z[2])))
	_sira = (_sira + 1) % AZAMI
	if k in [KAR_KOS, KUM_KOS] and tur < 0 and Game.player and at.distance_to(Game.player.global_position) < 22.0:
		_sicrat(c, ileri, k == KAR_KOS, hiz, olc)


## Koşarken topuktan arkaya savrulan birkaç katı parça (duman yok): kar topağı / kum tanesi
static func _sicrat(at: Vector3, ileri: Vector3, kar: bool, hiz: float, olc: float) -> void:
	FX.burst(at + Vector3.UP * 0.04, {"amount": 7 if kar else 6, "life": 0.5, "tex": FX.tex_soft, "size": (0.075 if kar else 0.045) * olc, "radius": 0.07 * olc,
		"vmin": 1.0 + hiz * 0.08, "vmax": 2.4 + hiz * 0.14, "dir": (-ileri + Vector3.UP * 1.1).normalized(), "spread": 22.0, "gravity": Vector3(0, -9.8, 0),
		"colors": [Color(0.93, 0.96, 1.0, 1.0), Color(0.9, 0.95, 1.0, 0.9)] if kar else [Color(0.78, 0.62, 0.40, 1.0), Color(0.74, 0.58, 0.38, 0.9)]})


## Kendi adım sesi olmayan yürüyen (kalabalık, kedi, köpek, öküz): son izinden bir adım boyu uzaklaşınca bırakır
static func yol(kim, p: Vector3, adim := 0.68, ara := 0.1, olc := 1.0, tur := -1) -> void:
	var s = _yol.get(kim)
	if s == null:
		if _yol.size() > 400:
			_yol.clear()
		_yol[kim] = [p, true]
		return
	var d: Vector3 = p - s[0]
	d.y = 0.0
	var l := d.length()
	if l < adim:
		return
	s[0] = p
	s[1] = not s[1]
	if l > adim * 4.0:
		return   # ışınlandı / yeniden kondu
	d /= l
	birak(p + Vector3(-d.z, 0.0, d.x) * (-ara if s[1] else ara), atan2(-d.x, -d.z), s[1], 1.0, olc, tur)


static func _kur() -> bool:
	if Game.world == null:
		return false
	if _mi == null or not is_instance_valid(_mi):
		var q := PlaneMesh.new()
		q.size = Vector2(0.42, 0.84)
		_mat = ShaderMaterial.new()
		_mat.shader = load("res://shaders/ayak_izi.gdshader")
		_mat.set_shader_parameter("harita", load("res://assets/fx/iz/iz_atlas.png"))
		_mat.render_priority = -20   # önce izler, sonra öteki saydamlar
		_mm = MultiMesh.new()
		_mm.transform_format = MultiMesh.TRANSFORM_3D
		_mm.use_custom_data = true
		_mm.mesh = q
		_mm.instance_count = AZAMI
		for i in AZAMI:
			_mm.set_instance_transform(i, Transform3D(Basis(), Vector3.ZERO))
			_mm.set_instance_custom_data(i, Color(0, 0, 0, 0))
		_mm.custom_aabb = AABB(Vector3(-40000, -500, -45000), Vector3(80000, 3000, 90000))
		_mi = MultiMeshInstance3D.new()
		_mi.name = "AyakIzleri"
		_mi.multimesh = _mm
		_mi.material_override = _mat
		_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		Game.world.add_child(_mi)
		_mi.global_transform = Transform3D()
		_sira = 0
		_isik_t = -9999
		Game.get_tree().process_frame.connect(_kare)
	return true


## Her kare yalnız saat; güneş yönü 0.5 sn'de bir
static func _kare() -> void:
	if _mi == null or not is_instance_valid(_mi):
		if Game.get_tree().process_frame.is_connected(_kare):
			Game.get_tree().process_frame.disconnect(_kare)
		return
	var t := Time.get_ticks_msec()
	if t - _isik_t < 500:
		return
	_isik_t = t
	_mat.set_shader_parameter("simdi", fmod(t * 0.001, 1024.0))
	var e = Game.world.env if Game.world else null
	if e and e.sun:
		var d: Vector3 = e.sun.global_transform.basis.z
		_mat.set_shader_parameter("gunes", d if d.y > 0.12 else Vector3(d.x, 0.12, d.z).normalized())
		_mat.set_shader_parameter("ortam", clampf(0.86 - 0.32 * minf(e.sun.light_energy, 1.5) + 0.3 * float(e.overcast), 0.38, 0.9))


## Su halkası: ince açık mavi-beyaz halka genişleyip söner + birkaç küçük damla
static func ripple(at: Vector3, s := 1.0) -> void:
	WaterWaves.add(at, 0.22 * s)   # yüzeyin kendisi de halkalanır (su gölgelendiricisi)
	FX.ring(at, Color(0.85, 0.95, 1.0, 0.55), 1.3 * s, 0.7)
	FX.burst(at, {"amount": 5, "life": 0.35, "tex": FX.tex_soft, "size": 0.08 * s, "radius": 0.15, "vmin": 1.0, "vmax": 2.2,
		"dir": Vector3.UP, "spread": 35.0, "gravity": Vector3(0, -9.0, 0), "colors": [Color(0.9, 0.97, 1.0, 0.85), Color(0.8, 0.92, 1.0, 0.0)]})
