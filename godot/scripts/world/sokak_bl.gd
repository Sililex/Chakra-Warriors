extends "res://scripts/world/koy_plan_bl.gd"
## Kendi kurucusu olan köylerin (Konoha, Kumo) yaşayan sokağı: yerleştirme, ışık, satıcı ve toplu çizim diğer köylerle aynı
## (suna_yerlesim.gd _sokak); burada yalnız zemin ve binalar köyün kendi kurucusundan gelir.
## Kullanım: hazirla() -> yapi() / engel() -> yerlestir() (hemen) -> bitir() (kareler boyunca)

var zemin: Callable      # (yerel x, z) -> dünya yüksekliği; zemin yoksa NAN


func hazirla(v: String, merkez: Vector3, z: Callable) -> void:
	vid = v
	C = merkez
	zemin = z
	plan = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/sehir/%s.json" % v))


func gy(x: float, z: float) -> float:
	var y: float = zemin.call(x, z)
	return -9999.0 if is_nan(y) else y


## duvarına parça yaslanabilen bina (f: x0, x1, arka, ön)
func yapi(x: float, z: float, yaw: float, f: Array) -> void:
	_isaret(_rect(x, z, yaw, f), "bina")


## üstüne / içine parça konmayan yer
func engel(x: float, z: float, yaw: float, f: Array) -> void:
	_isaret(_rect(x, z, yaw, f), "simge")


## parçaların yeri; konanların kapladığı alanlar [Rect2]
func yerlestir() -> Array:
	var ilk := rects.size()
	_sokak()
	var out := []
	for i in range(ilk, rects.size()):
		var r: Dictionary = rects[i]
		var e: Vector2 = (r["u"] as Vector2).abs() * float(r["hx"]) + (r["v"] as Vector2).abs() * float(r["hz"])
		out.append(Rect2(r["c"] - e, e * 2.0))
	return out


static var _kuran := []      # kurulum kareler sürer: çağıran beklemezse (Konoha) kurucu bırakılıp sokak sessizce yarım kalıyordu


func bitir(ust: Node3D) -> bool:
	_kuran.append(self)
	root = Node3D.new()
	root.name = "Sokak_" + vid
	ust.add_child(root)
	root.global_position = C * Vector3(1, 0, 1)
	var oldu: bool = await _bas()
	_kuran.erase(self)
	if not oldu:
		return false
	sonlar[vid] = self
	Lights.kaydet("s:" + vid, _isik)
	for p in sokak_fener:
		Lights.add(p)
	_sokak_saticilar(false)
	print("SOKAK %s parça/asma/ip/yersiz %s fener %d" % [vid, sayim.get("sokak"), sokak_fener.size()])
	return true
