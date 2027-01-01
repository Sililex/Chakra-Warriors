extends Node
## Zayıf ekran kartı (tümleşik / Patates kademesi): 1024 px ve üstü dokuların en ayrıntılı katmanı ekran kartı belleğinden atılır.
## 2026-12-30 oyuncu kaydı: Intel UHD'de bellek 2,8 GB'a çıkıp "device lost" ile çöküyordu; yarısı bu dokular. Görünüş aynı kalır,
## yalnız çok yakında biraz yumuşar (bu kademede çizim zaten yarı çözünürlükte). Doku nesnesi yerinde durur, içeriği küçülür.
const KOKLER := ["res://assets/world_bl", "res://assets/chars", "res://assets/vroid_face", "res://assets/vrm", "res://assets/weapons_bl", "res://assets/fx", "res://assets/fx_bl"]
const EN_AZ := 1024

var _yollar := PackedStringArray()
var _dizin := KOKLER.duplicate()   # gezilecek klasörler (karelere yayılır)
var _bitti := {}                   # yol -> küçültülen dokunun kimliği (silinip yeniden yüklenirse yine küçültülür)
var _i := 0
var kazanc := 0.0                  # MB


static func gerekli() -> bool:
	return OS.has_environment("DOKU_KIS") or not OS.has_feature("mobile") and DisplayServer.get_name() != "headless" and (Game.gpu_tier() == 0 or Game.quality4() == 0)


func _process(_dt: float) -> void:
	var t0 := Time.get_ticks_usec()
	while not _dizin.is_empty() and Time.get_ticks_usec() - t0 < 2000:
		var d: String = _dizin.pop_back()
		for f in ResourceLoader.list_directory(d):
			if f.ends_with("/"):
				_dizin.append(d.path_join(f.trim_suffix("/")))
			elif f.get_extension() in ["png", "jpg", "webp"]:
				_yollar.append(d.path_join(f))
	# oyun oynanırken seyrek (ekran kartından okuma o kareyi uzatır); yükleme ekranında her karede
	if _yollar.is_empty() or (Game.player != null and get_parent().get("loading") == null and Engine.get_process_frames() % 12 != 0):
		return
	for k in 60:   # yüklü mü sorusu ucuz: karede 60 yol
		if Time.get_ticks_usec() - t0 > 2000:
			return
		_i = (_i + 1) % _yollar.size()
		var y := _yollar[_i]
		if not ResourceLoader.has_cached(y):
			continue
		var t := ResourceLoader.get_cached_ref(y) as CompressedTexture2D
		if t == null or _bitti.get(y, 0) == t.get_instance_id():
			continue
		_bitti[y] = t.get_instance_id()
		if maxi(t.get_width(), t.get_height()) >= EN_AZ:
			_kis(t)
			return   # karede en çok bir doku


func _kis(t: CompressedTexture2D) -> void:
	var im := t.get_image()
	if im == null or not im.has_mipmaps() or im.get_mipmap_count() < 2:
		return
	var w := im.get_width() >> 1
	var h := im.get_height() >> 1
	var at := im.get_mipmap_offset(1)
	var veri := im.get_data()
	var kucuk := Image.create_from_data(w, h, true, im.get_format(), veri.slice(at))
	if kucuk == null or kucuk.is_empty():
		return
	RenderingServer.texture_replace(t.get_rid(), RenderingServer.texture_2d_create(kucuk))
	kazanc += float(at) / 1048576.0
