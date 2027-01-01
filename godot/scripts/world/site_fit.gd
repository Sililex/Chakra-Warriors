extends RefCounted
## Dünyaya sonradan konan yapılar (görev mezrası, kamp, kale, sığınak, barınak, cephe kampı, pano) için ortak yer denetimi.
## Eskiden yalnız TEK nokta denetleniyordu (Missions.open_ground) ve uzaktaki kaya / bina henüz yüklenmediği için her yer boş
## sanılıyordu: yapı kayanın, evin ya da başka bir yerin içine kuruluyordu. Burada yapının TÜM ayak izi denetlenir ve kaya
## sütunları, mezralar, yol kenarı yapıları dünya VERİSİNDEN okunur: bölge yüklenmemişken de sonuç doğrudur.
## Arama sabit sıralıdır (rastgele yok): aynı girdi hep aynı yeri verir.

const POI_PAD := {"hamlet": 34.0, "camp": 26.0, "checkpoint": 20.0, "inn": 20.0, "ruin": 22.0, "onsen": 18.0, "dock": 22.0}

## Görev mekânlarının ayak izleri (Missions._build_site)
const SITE_RECT := {"hamlet": Rect2(-16, -11, 32, 29), "shrine": Rect2(-3, -5, 6, 9), "inn": Rect2(-5, -8, 10, 11), "onsen": Rect2(-5, -5, 10, 10)}


## Dünya verisi hazır mı (değilse yer kesinleştirilmez, sonra yeniden denenir)
static func ready() -> bool:
	return Game.world != null and is_instance_valid(Game.world) and Game.world.is_inside_tree() and Game.world.stream != null and not Game.world.stream.feat_by_region.is_empty()


## Dev ağaçlı özel ormanlar: yapı kurulmaz ("avoid" biçiminde)
static func forests() -> Array:
	var out := []
	for l in Game.world_info.get("landmarks", []):
		if String(l.get("id", "")) in ["forest_death", "nara_forest"]:
			out.append([Vector2(float(l["x"]), float(l["y"])), float(l.get("r", 300)) + 40.0])
	return out


## rect: yapının yerel ayak izi (x, z), yaw: y ekseni dönüşü (radyan). o: {"dh": izinli yükseklik farkı, "road": yol kenarından
## en az uzaklık, "village": köy içi serbest, "avoid": [[harita noktası, yarıçap]]}
static func fits(at: Vector3, rect: Rect2, yaw := 0.0, o := {}) -> bool:
	return slope(at, rect, yaw, o, blockers(Game.to_map(at), 60.0, o), o.get("dh", 1.5)) < INF


## Çevredeki kapalı daireler [harita noktası, yarıçap]: arama başında bir kez toplanır (her aday için 346 yer + tüm kayalar taranınca
## tek arama 1.4 sn sürüyordu)
static func blockers(m: Vector2, reach: float, o := {}) -> Array:
	var out: Array = []
	for a in o.get("avoid", []):
		if m.distance_to(a[0]) < reach + float(a[1]):
			out.append(a)
	if not o.get("village", false):
		for v in Game.world_info["villages"]:
			var c := Vector2(float(v["x"]), float(v["y"]))
			if m.distance_to(c) < reach + float(v["r"]) * 1.02:
				out.append([c, float(v["r"]) * 1.02])
	for p in Game.pois:
		var c := Vector2(float(p["x"]), float(p["y"]))
		if m.distance_to(c) < reach + 34.0:
			out.append([c, float(POI_PAD.get(p["t"], 16.0))])
	for k in _regions(m, reach):
		for s in Roadside.slots_by_region.get(k, []):
			out.append([Vector2(float(s["x"]), float(s["y"])), float(Roadside.CLEAR_R.get(s["t"], 10.0)) * 0.8])
		if ready():
			for f in Game.world.stream.feat_by_region.get(k, []):
				out.append([Vector2(float(f["x"]), float(f["y"])), maxf(float(f.get("r", 0.0)) * 1.2, 3.0)])
	return out.filter(func(e): return m.distance_to(e[0]) < reach + float(e[1]))


## Yapı burada sığıyorsa zeminin yükseklik farkı, sığmıyorsa (ya da fark lim'i aşıyorsa) INF
static func slope(at: Vector3, rect: Rect2, yaw: float, o: Dictionary, bl: Array, lim: float) -> float:
	var ca := cos(yaw)
	var sa := sin(yaw)
	var mid := rect.get_center()
	var m := Vector2(at.x + mid.x * ca + mid.y * sa, -(at.z - mid.x * sa + mid.y * ca))
	var rad := rect.size.length() * 0.5
	for e in bl:
		if m.distance_squared_to(e[0]) < (rad + e[1]) * (rad + e[1]):
			return INF
	var lo := INF
	var hi := -INF
	# önce kaba (köşeler + orta), sonra sık ızgara: dik yerler 9 noktada elenir
	for n in [Vector2i(2, 2), Vector2i(maxi(3, ceili(rect.size.x / 3.0)), maxi(3, ceili(rect.size.y / 3.0)))]:
		for i in n.x + 1:
			for j in n.y + 1:
				var p := _pt(at, rect, ca, sa, float(i) / n.x, float(j) / n.y)
				var h: float = Game.terrain_height(p.x, p.z)
				lo = minf(lo, h)
				hi = maxf(hi, h)
				if hi - lo > lim or Game.water_level(p.x, p.z, h) > h - 0.05:
					return INF
	var road: float = o.get("road", 1.5)
	var nx := maxi(2, ceili(rect.size.x / 3.0))
	var nz := maxi(2, ceili(rect.size.y / 3.0))
	for i in nx + 1:
		for j in nz + 1:
			var p := _pt(at, rect, ca, sa, float(i) / nx, float(j) / nz)
			if Game.road_edge_dist(p.x, p.z) < road:
				return INF
	var space = Game.world.get_world_3d().direct_space_state if Game.world and Game.world.is_inside_tree() else null
	for i in nx + 1:
		for j in nz + 1:
			if not Missions._og_ok(_pt(at, rect, ca, sa, float(i) / nx, float(j) / nz), space):   # sur, ağaç gövdesi, yüklüyse bina / kaya
				return INF
	return hi - lo


static func _pt(at: Vector3, rect: Rect2, ca: float, sa: float, u: float, w: float) -> Vector3:
	var lx := rect.position.x + rect.size.x * u
	var lz := rect.position.y + rect.size.y * w
	return Vector3(at.x + lx * ca + lz * sa, 0, at.z - lx * sa + lz * ca)


## parts: [[merkezden kayma Vector3, Rect2, yaw]] — birden çok parçalı yerleşke (cephenin iki kampı) birlikte sığmalı.
## En yakın DÜZ yer; yoksa eğimi 2, o da yoksa 3.5 kat gevşek en yakın yer (tek taramada). Hiç yer yoksa eski tek nokta araması + uyarı
static func place_parts(base: Vector3, parts: Array, max_r := 240.0, o := {}) -> Vector3:
	var dh: float = o.get("dh", 1.5)
	var step: float = o.get("step", 4.0)
	var ext := 0.0
	for p in parts:
		ext = maxf(ext, (p[0] as Vector3).length() + (p[1] as Rect2).get_center().length() + (p[1] as Rect2).size.length() * 0.5)
	var bl := blockers(Game.to_map(base), max_r + ext, o)
	var far := max_r * 3.0   # yakında hiç yer yoksa (dik yamaç, kapı yolu) daha uzağa bakılır
	var loose := [Vector3.INF, Vector3.INF]   # 2 kat, 3.5 kat
	var r := 0.0
	while r <= far:
		if r > max_r and far > max_r:
			if loose[0] != Vector3.INF or loose[1] != Vector3.INF:
				break
			max_r = far
			bl = blockers(Game.to_map(base), far + ext, o)
		var n := 1 if r == 0.0 else clampi(int(TAU * r / (step * 2.0)), 8, 48)
		for i in n:
			var a := TAU * i / n
			var q := base + Vector3(cos(a) * r, 0, sin(a) * r)
			# gevşek yer zaten bulunduysa yalnız daha düzü aranır
			var lim: float = dh * (1.0 if loose[0] != Vector3.INF else (2.0 if loose[1] != Vector3.INF else 3.5))
			var worst := 0.0
			for p in parts:
				worst = maxf(worst, slope(q + (p[0] as Vector3), p[1], p[2], o, bl, lim))
				if worst == INF:
					break
			if worst == INF:
				continue
			q.y = Game.ground_height(q.x, q.z)
			if worst <= dh:
				return q
			loose[0 if worst <= dh * 2.0 else 1] = q
		r += step if r < 40.0 else (step * 2.0 if r < 240.0 else step * 4.0)
	for q in loose:
		if q != Vector3.INF:
			return q
	push_warning("Yapı için boş yer bulunamadı: %s" % str(base))
	return Missions.open_ground(base, 60.0)


static func place(base: Vector3, rect: Rect2, yaw := 0.0, max_r := 240.0, o := {}) -> Vector3:
	return place_parts(base, [[Vector3.ZERO, rect, yaw]], max_r, o)


## Yalnız kaya sütunu / masa dağı / kemer: KESİN çakışma. Kayıttaki eski yerler ancak bununla taşınır (oyuncunun bildiği yer durduk yere değişmez)
static func rock_hit(m: Vector2, rad: float) -> bool:
	if not ready():
		return false
	for k in _regions(m, rad):
		for f in Game.world.stream.feat_by_region.get(k, []):
			var fr := float(f.get("r", 0.0))
			if fr <= 0.0 or String(f["t"]) in ["bridge", "paddy"]:
				continue
			if m.distance_to(Vector2(float(f["x"]), float(f["y"]))) < rad + fr * 1.2:
				return true
	return false


static func _regions(m: Vector2, rad: float) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for kx in range(floori((m.x - rad - 120.0) / 1024.0), floori((m.x + rad + 120.0) / 1024.0) + 1):
		for ky in range(floori((m.y - rad - 120.0) / 1024.0), floori((m.y + rad + 120.0) / 1024.0) + 1):
			out.append(Vector2i(kx, ky))
	return out
