extends Node
## Açılış hızlandırıcı, İLK otomatik yüklenen betik (project.godot sırası önemli; 2026-12-23).
## Motor bir betikte "Game", "Combat", "FX"... adı her geçtiğinde o dosyanın türünü bütün okuyuculara sırayla soruyor; ilk ikisi cevap
## vermek için her seferinde dosyayı diskten açıyor (on binlerce kez, betik derlemesinin %64'ü). Buradaki okuyucu sıranın başında durur ve
## ".gd" için cevabı dosya açmadan verir. Hiçbir şey yüklemez: yükleme işini motorun kendi okuyucuları yapar.


class Okuyucu extends ResourceFormatLoader:
	func _get_resource_type(path: String) -> String:
		return "GDScript" if path.ends_with(".gd") else ""

	func _recognize_path(_path: String, _type: StringName) -> bool:
		return false

	func _get_recognized_extensions() -> PackedStringArray:
		return PackedStringArray()

	func _handles_type(_type: StringName) -> bool:
		return false

	func _exists(_path: String) -> bool:
		return false


## Menüye kadar nasılsa yüklenecek model ve dokular (liste: tools/acilis_listesi.py) ilk saniyeden arka planda istenir: ana iş parçacığı
## betikleri derleyip araziyi kurarken öteki çekirdekler dosyaları okur; kod sonra load() deyince hazır olanı alır.
static var _istenen := PackedStringArray()


func _init() -> void:
	ResourceLoader.add_resource_format_loader(Okuyucu.new(), true)
	if OS.get_environment("ON_YUKLE_YOK") != "" or "--test=res://tests/test_gdcheck.gd" in OS.get_cmdline_user_args():
		return
	var j = JSON.parse_string(FileAccess.get_file_as_string("res://data/world/acilis_yukle.json"))
	if not j is Dictionary:
		return
	for p in j.get("liste", []):
		# yalnız resimler: model / malzeme de istenince ilk açılışta (gölgelendirici önbelleği boş) motor kilitleniyordu, oyun
		# logoda kalıyordu (2026-12-23, 4 temiz açılışın 4'ü; yalnız resimle 3'te 0). Denetim: _tmp/discord23/logo_olc.py boş klasörle
		if not String(p).get_extension() in ["png", "jpg"]:
			continue
		if ResourceLoader.exists(p) and ResourceLoader.load_threaded_request(p) == OK:
			_istenen.append(p)


## menü hazır olunca: isteğin tuttuğu başvurular bırakılır (kullanılmayan bellekte kalmasın)
static func birak() -> void:
	for p in _istenen:
		ResourceLoader.load_threaded_get(p)
	_istenen.clear()
