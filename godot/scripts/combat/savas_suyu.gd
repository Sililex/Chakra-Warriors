extends Node3D
class_name SavasSuyu
## SAVAŞ ALANI SUYU (CLAUDE.md 26, kullanıcı 2026-12-21: "Kisame bir su bastırıyordu 5 bölüm gitmedi, bizde 3 saniyede bitiyor"):
## Suiton'un bastırdığı su sayaçla kaybolmaz, dünyada gerçek su olarak kalır:
##  - Game.add_water ile kayıtlıdır: üstünde su yürüyüşü, içinde ıslanma, yakında su isteyen Suiton'lar tam güç (CanonRules.water_near)
##  - yokuş aşağı akar (merkez en alçak yere kayar), toprak yavaşça emer (derinlik ~0,8 m -> dakikalar)
##  - Katon buharlaştırır (Elements.scorch -> buharlastir): hacim düşer, buhar çıkar
##  - yakına yeni su gelirse aynı göle eklenir (Kisame'nin suyu üstüne Suikōdan)
## Görünüşü dünyanın göl suyuyla aynı (WaterWaves.flat_water_mat): jutsu efekti değil, dünyadaki su.

const SIZMA := 0.0022       # m/sn: toprağın emdiği su kalınlığı (0,8 m ~6 dk)
const DERIN := 0.8          # yayılmış suyun kalınlığı
const AKIS := 0.6           # m/sn: yokuş aşağı kayma
const EN_AZ := 0.4          # m3: altında kurur

const ACIK := false      # yere kalıcı savaş suyu kapalı (kullanıcı 2026-12-22)
static var hepsi: Array = []

var hacim := 0.0
var merkez := Vector3.ZERO
var r := 1.0
var _e: Array = []
var _mi: MeshInstance3D
var _akis_t := 0.0
var gorsel: Node3D = null   # tekniğin kendi anime su görüntüsü (Blender, döngülü): varsa düz göl yüzeyi yerine o durur
var _r0 := 1.0
var _bitti := false


## at noktasına hacim_m3 su bastırır; yakında savaş suyu varsa ona ekler
static func bas(at: Vector3, hacim_m3: float, g: Node3D = null) -> SavasSuyu:
	# kullanıcı 2026-12-22: jutsu yere kalıcı su (üstünde yürünen platform) bırakmaz; tekniğin kendi sel / deniz görüntüsü birkaç sn sonra dağılır
	if not ACIK:
		if g and is_instance_valid(g):
			g.set("omur", float(g.get("t")) + 6.0)
			g.set("sonme", 1.5)
		return null
	for s in hepsi:
		if is_instance_valid(s) and Vector2(s.merkez.x - at.x, s.merkez.z - at.z).length() < s.r + 4.0:
			s.hacim += hacim_m3
			if g and is_instance_valid(g):
				g.call("bitir", 0.8)   # aynı göle katıldı: kendi görüntüsü dağılır, gölünki kalır
			return s
	var s := SavasSuyu.new()
	s.hacim = hacim_m3
	s.gorsel = g
	s.merkez = Vector3(at.x, Game.terrain_height(at.x, at.z), at.z)
	var sc = Engine.get_main_loop().current_scene
	sc.add_child(s)
	hepsi.append(s)
	return s


## Katon: bu noktadaki suyu buharlaştırır (m3); buhar çıkar. Buharlaşan miktarı döndürür.
static func buharlastir(at: Vector3, yaricap: float, miktar: float) -> float:
	preload("res://scripts/combat/fx/klan_v2/alan.gd").etkile(at, yaricap, "ates_k", 0.5)   # klan buzu / kırağısı erir
	var top := 0.0
	for s in hepsi:
		if not is_instance_valid(s):
			continue
		if Vector2(s.merkez.x - at.x, s.merkez.z - at.z).length() < s.r + yaricap:
			var m = minf(s.hacim, miktar)
			s.hacim -= m
			top += m
	if top > 0.2:
		Elements.clash_fx(at + Vector3.UP * 0.5, "steam", "katon", "suiton", clampf(yaricap / 3.0, 0.6, 3.0))
	return top


func _ready() -> void:
	_r0 = clampf(sqrt(hacim / (PI * DERIN)), 1.0, 40.0)
	if gorsel and is_instance_valid(gorsel):
		_guncelle()
		Game.add_water(self, Vector2(merkez.x, merkez.z), Vector2(r, r) * 2.0, 0.0, _yuz(), true)
		_e = Game.water_list[Game.water_list.size() - 1]
		return
	var cm := CylinderMesh.new()
	cm.top_radius = 0.5
	cm.bottom_radius = 0.5
	cm.height = 0.3
	cm.radial_segments = 48
	cm.rings = 1
	cm.material = WaterWaves.flat_water_mat(Color(0.1, 0.22, 0.27, 0.92))
	_mi = MeshInstance3D.new()
	_mi.mesh = cm
	_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_mi)
	_guncelle()
	Game.add_water(self, Vector2(merkez.x, merkez.z), Vector2(r, r) * 2.0, 0.0, _yuz(), true)
	_e = Game.water_list[Game.water_list.size() - 1]


## suyun yüzü: altındaki arazinin en alçak yerinden DERIN kadar yukarıda (kenarlar yamaca gömülür)
func _yuz() -> float:
	var lo := Game.terrain_height(merkez.x, merkez.z)
	for k in 8:
		var q = merkez + Vector3(cos(k * TAU / 8.0), 0, sin(k * TAU / 8.0)) * r * 0.5
		lo = minf(lo, Game.terrain_height(q.x, q.z))
	if gorsel and is_instance_valid(gorsel):
		return Game.terrain_height(merkez.x, merkez.z) + 0.35   # anime deniz görüntüsünün yüzü
	return lo + minf(DERIN, hacim / maxf(1.0, PI * r * r) + 0.1)


func _guncelle() -> void:
	r = clampf(sqrt(hacim / (PI * DERIN)), 1.0, 40.0)
	var y := _yuz()
	global_position = Vector3(merkez.x, 0.0, merkez.z)
	if gorsel and is_instance_valid(gorsel):
		var k := r / _r0
		gorsel.global_position = Vector3(merkez.x, Game.terrain_height(merkez.x, merkez.z) + 0.05, merkez.z)
		gorsel.scale = Vector3(k, clampf(k, 0.4, 1.0), k)
	elif _mi:
		_mi.position = Vector3(0, y - 0.15, 0)
		_mi.scale = Vector3(r * 2.0, 1.0, r * 2.0)
	if not _e.is_empty():
		_e[1] = Vector2(merkez.x, merkez.z)
		_e[2] = Vector2(r, r)
		_e[4] = y


func _process(dt: float) -> void:
	hacim -= SIZMA * PI * r * r * dt
	if hacim < EN_AZ:
		hepsi.erase(self)
		if gorsel and is_instance_valid(gorsel):
			gorsel.call("bitir", 1.5)   # kurudu: kendi görüntüsü yırtılıp biter
		queue_free()
		return
	# suyun üstünden geçen Katon mermisi buharlaştırır (mermi de söner: büyük ateş suyu kurutur, küçük ateş söner)
	for pr in get_tree().get_nodes_in_group("projectiles"):
		if not is_instance_valid(pr) or String(pr.info.get("element", "")) != "katon":
			continue
		var pp: Vector3 = pr.global_position
		if Vector2(pp.x - merkez.x, pp.z - merkez.z).length() < r and pp.y < _e[4] + pr.radius + 1.0:
			var al: float = pr.radius * pr.radius * 3.0 * dt
			hacim -= al
			if randf() < dt * 4.0:
				Elements.clash_fx(Vector3(pp.x, _e[4] + 0.3, pp.z), "steam", "katon", "suiton", clampf(pr.radius / 2.0, 0.5, 2.5))
	# yokuş aşağı akış: merkez en alçak komşu yöne kayar (çukura dolar, orada durur)
	_akis_t -= dt
	if _akis_t <= 0.0:
		_akis_t = 0.5
		var h0 := Game.terrain_height(merkez.x, merkez.z)
		var best := Vector3.ZERO
		var dh := 0.05
		for k in 8:
			var d := Vector3(cos(k * TAU / 8.0), 0, sin(k * TAU / 8.0))
			var q := merkez + d * maxf(2.0, r * 0.4)
			var h := Game.terrain_height(q.x, q.z)
			if h0 - h > dh:
				dh = h0 - h
				best = d
		if best != Vector3.ZERO:
			merkez += best * AKIS * 0.5
	_guncelle()
