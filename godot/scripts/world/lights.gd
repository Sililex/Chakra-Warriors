extends Node
## Gece ışıkları: sokak fenerleri ve yanan pencereler. Oyuncuya en yakın olanlara gerçek ışık verilir, ötesindekiler isik_havuz gölgelendiricisiyle
## yüzeye ışık toplar. Kaç gerçek ışık, ne kadar uzağa: Grafik ayarı "Gece ışıkları" (2026-12-24 oyuncu: "ışık uzaklığı daha çok olmalı", "pencere de
## aydınlatsın", "bunları seçenekli yap"). Fener / pencere yerleri modellerden ölçülür: plan/isik_nokta.py -> data/world/isik_nokta.json.

const KADEME := [   # gerçek fener, menzili (m), gerçek pencere, uzak ışığın bittiği yer (m)
	{"f": 0, "r": 0.0, "p": 0, "u": 0.0}, {"f": 14, "r": 60.0, "p": 0, "u": 0.0},
	{"f": 28, "r": 110.0, "p": 8, "u": 260.0}, {"f": 48, "r": 170.0, "p": 20, "u": 620.0}]
const HC := 48.0
const RENK := [Color(1.0, 0.68, 0.38), Color(1.0, 0.72, 0.42)]
const M32 := 0xffffffff

var points: PackedVector3Array = PackedVector3Array()   # elle eklenen fenerler (eski köy parçaları, önbellek)
var t := 0.0
var _nokta_n := 0
var _nokta_t := 0.0
var _nokta_kare := {}   # Vector2i (96 m) -> [karedeki elle eklenen fenerler, o sıradaki model ışığı sayısı]
var _nokta_sira := {}   # kurulmayı bekleyen kareler
var _hucre := {}     # Vector2i -> kayıtlar: [yer, tür 0 fener 1 pencere, sahibi binanın yeri, güç, çizim düğümü, sıra, ilk fenerin yeri, öbekteki fener sayısı]
var _sahip := {}     # kaynak adı ("v:kiri", "p:120") -> [kayıtlar, çizim düğümleri]
var _havuz := [[], []]   # tür -> [ışık, hedef parlaklık, kayıt]
var _mat: ShaderMaterial
var _kutu: Mesh
var _ayar := -1
static var _tablo := {}


## Ayar: 0 Kapalı, 1 Az, 2 Orta, 3 Çok; hiç seçilmemişse kalite ön ayarından gelir
static func kademe() -> int:
	var s: Variant = Game.settings.get("night_lights", -1)
	if int(s) >= 0:
		return clampi(int(s), 0, 3)
	return clampi(Game.quality4(), 1, 3)


func add(p: Vector3) -> void:
	points.append(p)


## Yanan oda zarı (shaders/oda_zar.gdshaderinc ile birebir aynı)
static func oda_zar(c: Vector3i, tohum: int) -> float:
	var h := (((c.x + 65536) * 73856093) ^ ((c.y + 65536) * 19349663) ^ ((c.z + 65536) * 83492791) ^ (tohum * 2654435761)) & M32
	h ^= h >> 13
	h = (h * 1274126177) & M32
	h ^= h >> 16
	return float(h & 65535) / 65535.0


## Modelin fener ve yanan pencerelerini listeye ekler (xf: dünyadaki yeri)
static func model(nm: String, xf: Transform3D, liste: Array) -> void:
	if _tablo.is_empty():
		_tablo = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/isik_nokta.json"))
	var d: Dictionary = _tablo.get(nm, {})
	for f in d.get("f", []):
		liste.append([xf * Vector3(f[0], f[1], f[2]), 0, xf.origin, float(f[4]) if f.size() > 4 else 1.0, null, 0])   # beşinci sayı: büyük meydan feneri (menzili ve ışığı artar)
	if not d.has("p"):
		return
	var tohum := (int(floorf(xf.origin.x + 0.5)) + 65536) ^ ((int(floorf(xf.origin.z + 0.5)) + 65536) << 3)
	for p in d["p"]:
		var y := Vector3(p[0], p[1], p[2])
		var guc := 0.8
		if int(p[6]) > 0:
			var tur := int(p[6])   # 1 köy atlası, 2 Suna, 3 Konoha'nın özel yapıları (pencere numarası, yanma payı modelde)
			var z := oda_zar(Vector3i((y / Vector3(2.4, 2.8, 2.4)).floor()), tohum) if tur == 1 else (oda_zar(Vector3i((xf * y / 3.1).floor()), 0) if tur == 2 else oda_zar(Vector3i(int(p[7]), 0, 0), 0))
			if z < (float(p[7]) if tur == 1 and p.size() > 7 else 0.6 if tur == 1 else 0.52 if tur == 2 else 1.0 - float(p[8])):
				continue
			guc = lerpf(0.55, 1.0, fposmod(z * 7.31, 1.0))
		liste.append([xf * y + (xf.basis * Vector3(p[3], 0, p[4])).normalized() * 0.9, 1, xf.origin, guc, null, 0])


## Bir kaynağın (köy, harita karesi) bütün ışıkları; aynı ad yeniden gelirse eskisinin yerine geçer
## obekli: liste _obekle'den geçmiş (köy kurucusu arka planda yapar)
func kaydet(ad: String, liste: Array, obekli := false) -> void:
	sil(ad)
	if liste.is_empty():
		return
	if not obekli:
		liste = _obekle(liste)
	var ob := {}
	for e in liste:
		var h := _hc(e[0])
		if not _hucre.has(h):
			_hucre[h] = []
		_hucre[h].append(e)
		var k := Vector2i(floori(h.x / 2.0), floori(h.y / 2.0))
		if not ob.has(k):
			ob[k] = []
		ob[k].append(e)
	var dug := []
	for k in ob:
		dug.append(_ciz(ob[k]))
	_sahip[ad] = [liste, dug]
	t = 0.0


## Sık dizili fenerler (tezgâhın iki yanı, metrede bir kâğıt fener) tek ışık öbeği olur. Öbekler oyuncudan bağımsız, baştan bellidir: eskiden en
## yakın fener komşusunu susturuyordu, yürüyünce sıra değişip sağdaki sönüyor soldaki yanıyordu (2026-12-24 oyuncu görüntüsü).
static func _obekle(l: Array) -> Array:
	var o := []
	var hz := {}
	for e in l:
		var p: Vector3 = e[0]
		var r: float = 3.2 if e[1] == 0 else 2.6
		var h := Vector3i((p / 4.0).floor())
		var bul: Variant = null
		for x in range(-1, 2):
			for y in range(-1, 2):
				for z in range(-1, 2):
					for q in hz.get(h + Vector3i(x, y, z), []):
						if bul == null and q[1] == e[1] and is_equal_approx(q[2].x, e[2].x) and is_equal_approx(q[2].z, e[2].z) and (q[6] as Vector3).distance_squared_to(p) < r * r:
							bul = q
		if bul != null:
			bul[7] += 1
			bul[0] += (p - bul[0]) / float(bul[7])   # öbeğin ışığı ortasında
			bul[3] = maxf(bul[3], e[3])
			continue
		var y := [p, e[1], e[2], e[3], null, 0, p, 1]
		o.append(y)
		if not hz.has(h):
			hz[h] = []
		hz[h].append(y)
	return o


func sil(ad: String) -> void:
	if not _sahip.has(ad):
		return
	for e in _sahip[ad][0]:
		var h := _hc(e[0])
		if _hucre.has(h):
			(_hucre[h] as Array).erase(e)
			if (_hucre[h] as Array).is_empty():
				_hucre.erase(h)
	for m in _sahip[ad][1]:
		m.queue_free()
	_sahip.erase(ad)
	t = 0.0


## Bina yıkılınca / onarılınca kendi ışıkları söner / yanar (yer: binanın dünyadaki yeri)
func bina(yer: Vector3, yanik: bool) -> void:
	var h := _hc(yer)
	for x in range(h.x - 1, h.x + 2):
		for y in range(h.y - 1, h.y + 2):
			for e in _hucre.get(Vector2i(x, y), []):
				if Vector2(e[2].x - yer.x, e[2].z - yer.z).length_squared() < 1.0:
					e[3] = absf(e[3]) * (1.0 if yanik else -1.0)   # eksi güç = sönük
					if is_instance_valid(e[4]):
						(e[4] as MultiMeshInstance3D).multimesh.set_instance_custom_data(e[5], _ozel(e))


func _hc(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x / HC), floori(p.z / HC))


func _ozel(e: Array) -> Color:
	return Color(6.5 * absf(e[3]) if e[1] == 0 else 4.6, float(e[1]), clampf(e[3], 0.0, 1.0), 0.0)


func _ciz(l: Array) -> MultiMeshInstance3D:
	if _mat == null:
		_mat = ShaderMaterial.new()
		_mat.shader = load("res://shaders/isik_havuz.gdshader")
		_mat.render_priority = -1
		var s := SphereMesh.new()
		s.radius = 1.0
		s.height = 2.0
		s.radial_segments = 10
		s.rings = 5
		_kutu = s
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = _kutu
	mm.instance_count = l.size()
	var m := MultiMeshInstance3D.new()
	var o: Vector3 = l[0][0]
	var kb := AABB(Vector3.ZERO, Vector3.ZERO)
	for i in l.size():
		var e: Array = l[i]
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, e[0] - o))
		# gerçek ışığın rengi motorda doğrusala çevrilir, çizimin rengi çevrilmez: uzaktaki lamba turuncu yerine soluk sarı çıkıyordu (2026-12-25)
		var c: Color = RENK[e[1]].srgb_to_linear() * (0.75 + 0.12 * minf(e[7], 5.0) if e[1] == 0 else 0.5)
		mm.set_instance_color(i, c)
		mm.set_instance_custom_data(i, _ozel(e))
		e[4] = m
		e[5] = i
		kb = kb.expand(e[0] - o)
	m.multimesh = mm
	m.material_override = _mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = kb.grow(11.0)
	m.visible = false
	add_child(m)
	m.global_position = o
	return m


func _kur(k: int) -> void:
	_ayar = k
	for tur in 2:
		for e in _havuz[tur]:
			e[0].queue_free()
		_havuz[tur] = []
		for i in int(KADEME[k]["f" if tur == 0 else "p"]):
			var l := OmniLight3D.new()
			l.light_color = RENK[tur]
			l.light_energy = 0.0
			l.omni_range = 12.0 if tur == 0 else 6.5
			l.omni_attenuation = 1.6 if tur == 0 else 1.3   # yumuşak, küçük sıcak ışık havuzu
			l.shadow_enabled = false
			# toon.gdshader'daki taban gölge payı nokta ışıklarda küme hücrelerini kare kare boyar; ışıklar yalnız katman 1'i (arazi, çimen,
			# karakter, Blender yapıları) aydınlatır, eski kod yapımı yapılar katman 2'de.
			l.light_cull_mask = 1 | 4
			l.visible = false
			add_child(l)
			_havuz[tur].append([l, 0.0, null])
	t = 0.0


func _gece() -> float:
	var tod: float = Game.world.env.time_of_day
	return clampf(1.0 - smoothstep(0.24, 0.32, tod) + smoothstep(0.7, 0.78, tod), 0.0, 1.0)


func _process(dt: float) -> void:
	if Game.player == null or Game.world == null:
		return
	for tur in 2:
		for e in _havuz[tur]:
			var l: OmniLight3D = e[0]
			if l.visible or e[1] > 0.0:
				l.light_energy = move_toward(l.light_energy, e[1], dt * 6.0)
				l.visible = l.light_energy > 0.01   # enerjisi 0 olan ışık da kümeye giriyordu
	if _mat:
		_mat.set_shader_parameter("oyuncu", Game.player.global_position)
	if not _nokta_sira.is_empty():
		_nokta_isle(2500)
	t -= dt
	if t > 0.0:
		return
	t = 0.4
	if kademe() != _ayar:
		_kur(kademe())
	if points.size() != _nokta_n:   # elle eklenenler: köy kurulumu bitince (1 sn durunca) tek seferde
		_nokta_t += 0.4
		if _nokta_t > 1.0:
			_nokta_kur()
	var gece := _gece()
	var ay: Dictionary = KADEME[_ayar]
	var gor := clampf(float(Game.settings.get("view", 1.0)), 0.4, 1.6)
	var uzak := float(ay["u"]) * gor
	var acik := gece > 0.05 and uzak > 1.0
	for ad in _sahip:
		for m in _sahip[ad][1]:
			m.visible = acik
	var kes := [0.0, 0.0]
	for tur in 2:
		kes[tur] = _sec(tur, (float(ay["r"]) if tur == 0 else 45.0) * maxf(gor, 0.6), gece if gece > 0.05 else 0.0)
	if _mat:
		_mat.set_shader_parameter("kes", Vector2(kes[0], kes[1]))
		_mat.set_shader_parameter("uzak", uzak)
		_mat.set_shader_parameter("gece", gece)
		var ce: Environment = Game.world.env.env
		var oc := ce.ambient_light_color.srgb_to_linear() * ce.ambient_light_energy
		_mat.set_shader_parameter("ortam", Vector3(oc.r, oc.g, oc.b))


## Elle eklenen fenerler 96 m'lik karelere ayrılır, yalnız değişen kareler sıraya girer. Eskiden her köy bitişinde bütün dünyanın fenerleri tek
## karede baştan kuruluyordu: 230-360 ms donma (2026-12-31)
func _nokta_kur() -> void:
	_nokta_n = points.size()
	_nokta_t = 0.0
	var yeni := {}
	for p in points:
		var k := Vector2i(floori(p.x / (HC * 2.0)), floori(p.z / (HC * 2.0)))
		if not yeni.has(k):
			yeni[k] = []
		yeni[k].append(p)
	for k in _nokta_kare:
		if not yeni.has(k):
			_nokta_sira[k] = []
	for k in yeni:
		if not _nokta_kare.has(k) or _nokta_kare[k][0] != yeni[k] or _nokta_kare[k][1] != _model_say(k):
			_nokta_sira[k] = yeni[k]
		else:
			_nokta_sira.erase(k)


## Karedeki, modelden ölçülen (elle eklenmemiş) ışık sayısı
func _model_say(k: Vector2i) -> int:
	var n := 0
	for x in 2:
		for y in 2:
			n += (_hucre.get(k * 2 + Vector2i(x, y), []) as Array).size()
	var ad := "nokta:%d,%d" % [k.x, k.y]
	return n - ((_sahip[ad][0] as Array).size() if _sahip.has(ad) else 0)


## Sıradaki fener karelerini kur (us: bu karede en çok bu kadar)
func _nokta_isle(us: int) -> void:
	var son := Time.get_ticks_usec() + us
	while not _nokta_sira.is_empty() and Time.get_ticks_usec() < son:
		var k: Vector2i = _nokta_sira.keys()[0]
		var pl: Array = _nokta_sira[k]
		_nokta_sira.erase(k)
		var ad := "nokta:%d,%d" % [k.x, k.y]
		sil(ad)
		if pl.is_empty():
			_nokta_kare.erase(k)
			continue
		_nokta_kare[k] = [pl, _model_say(k)]
		var l := []
		for p in pl:
			var var_mi := false
			for e in _hucre.get(_hc(p), []):   # modelden ölçülen fener zaten burada
				if e[1] == 0 and (e[0] as Vector3).distance_squared_to(p) < 9.0:
					var_mi = true
					break
			if not var_mi:
				l.append([p, 0, p, 1.0, null, 0])
		kaydet(ad, l)


## En yakın ışıkları havuza dağıtır; döner: gerçek ışığın bittiği uzaklık (uzak ışık oradan başlar). Aynı fener aynı ışıkta kalır, sınıra yaklaşan
## yavaşça söner: eskiden yürüdükçe ışıklar yer değiştirip birden yanıp sönüyordu.
func _sec(tur: int, r: float, gece: float) -> float:
	var hv: Array = _havuz[tur]
	if hv.is_empty() or gece <= 0.0:
		for e in hv:
			e[1] = 0.0
		return 0.0
	var p := Game.player.global_position
	var yakin := []
	var hr := ceili(r / HC)
	var h0 := _hc(p)
	for x in range(h0.x - hr, h0.x + hr + 1):
		for y in range(h0.y - hr, h0.y + hr + 1):
			for e in _hucre.get(Vector2i(x, y), []):
				if e[1] == tur and e[3] > 0.0:
					var d := (e[0] as Vector3).distance_squared_to(p)
					if d < r * r:
						yakin.append([d, e])
	yakin.sort_custom(func(a, b): return a[0] < b[0])
	var sec := []   # [uzaklık, kayıt]
	var kes := r
	for y in yakin:
		if sec.size() >= hv.size():
			kes = sqrt(y[0])
			break
		sec.append([sqrt(y[0]), y[1]])
	var bos := []
	var tut := {}
	for i in hv.size():
		var bulundu := false
		if hv[i][2] != null:
			for j in sec.size():
				if not tut.has(j) and is_same(sec[j][1], hv[i][2]):
					tut[j] = i
					bulundu = true
					break
		if not bulundu:
			bos.append(i)
	for j in sec.size():
		var i: int = tut[j] if tut.has(j) else bos.pop_back()
		var l: OmniLight3D = hv[i][0]
		if not is_same(hv[i][2], sec[j][1]):
			hv[i][2] = sec[j][1]
			l.global_position = sec[j][1][0]
			if tur == 0:
				l.omni_range = 12.0 * absf(float(sec[j][1][3]))
			l.light_energy = 0.0
		var g: float = (2.6 + 0.35 * minf(float(sec[j][1][7]) - 1.0, 4.0)) if tur == 0 else 1.5 * float(sec[j][1][3])
		hv[i][1] = g * gece * (1.0 - smoothstep(kes * 0.7, kes, sec[j][0]))
	for i in bos:
		hv[i][1] = 0.0
		hv[i][2] = null
	return kes
