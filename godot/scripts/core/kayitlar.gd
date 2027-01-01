extends RefCounted
## KAYITLAR (2026-12-25 kullanıcı: "3 taneye zorlama milleti, adam gibi bişey yap"): istediğin kadar karakter. Her karakterin kaydı
## save_<no>.json; yanında küçük özet (liste büyük kaydı okumadan açılsın), yüz portresi ve son 5 geri dönüş noktası.
## Kayıt dosyasının biçimi ve yeri değişmedi: eski kayıtlar aynen listeye gelir.
const YEDEK_SAYI := 5
const YEDEK_ARA := 600   # sn: iki geri dönüş noktası arası en az

static var portre: Image = null   # oyuncunun yüzü (Hud._refresh_portrait yazar)
static var _portre_yazilan := {}  # kayıt no -> yazılan portrenin kimliği


static func _dizin() -> String:
	return Game.save_dir()


## Klasördeki kayıt numaraları (ana dosyası ya da yedeği duran)
static func numaralar(dizin := "") -> Array:
	var d := DirAccess.open(dizin if dizin != "" else _dizin())
	if d == null:
		return []
	var out: Array = []
	for f in d.get_files():
		if not f.begins_with("save_") or not (f.ends_with(".json") or f.ends_with(".json.bak")):
			continue
		var n := f.trim_prefix("save_").trim_suffix(".bak").trim_suffix(".json")
		if n.is_valid_int() and not int(n) in out:
			out.append(int(n))
	out.sort()
	return out


## Yeni karakter için boş numara
static func bos() -> int:
	var v := numaralar()
	var n := 1
	while n in v:
		n += 1
	return n


## Listede görünenler: son oynanan en üstte. [{no, ad, klan, koy, rutbe, kacak, guc, cins, oynama, zaman (unix), bozuk}]
static func liste() -> Array:
	var out: Array = []
	for n in numaralar():
		out.append(ozet(n))
	out.sort_custom(func(a, b): return float(a["zaman"]) > float(b["zaman"]))
	return out


static func son_oynanan() -> Dictionary:
	for o in liste():
		if not o["bozuk"]:
			return o
	return {}


static func _yan(no: int, uz: String) -> String:
	return "%s/save_%d.%s" % [_dizin(), no, uz]


static func _yedek_dizin(no: int, dizin := "") -> String:
	return "%s/yedek/save_%d" % [dizin if dizin != "" else _dizin(), no]


static func _ozetle(d: Dictionary) -> Dictionary:
	var fl: Dictionary = d.get("flags", {}) if d.get("flags") is Dictionary else {}
	return {"ad": str(d.get("name", "?")), "klan": str(d.get("clan", "")), "koy": str(d.get("village", "")), "rutbe": int(d.get("rank", 0)), "kacak": bool(fl.get("rogue", false)),
		"guc": int(d.get("level", 1)), "cins": str(d.get("gender", "m")), "oynama": float(d.get("oynama_s", 0.0)), "tarih": str(d.get("saved_at", "")), "demir": bool(d.get("ironman", false)), "kopya": bool(d.get("kopya", false))}


## Kaydın özeti: yanındaki küçük dosyadan; yoksa (eski kayıt) ya da kayıt ondan sonra değiştiyse kaydın kendisinden
static func ozet(no: int) -> Dictionary:
	var p: String = Game.save_path(no)
	var asil := p if FileAccess.file_exists(p) else p + ".bak"
	var mt := FileAccess.get_modified_time(asil)
	var o: Dictionary = {}
	var y := _yan(no, "ozet")
	if FileAccess.file_exists(y):
		var j = JSON.parse_string(FileAccess.get_file_as_string(y))
		if j is Dictionary and int(j.get("mt", -1)) == mt:
			o = j
	if o.is_empty():
		var d = Game._slot_data(no)
		if d is Dictionary:
			o = _ozetle(d)
			_ozet_yaz(no, o, mt)
		else:
			o = {"ad": "?", "klan": "", "koy": "", "rutbe": 0, "kacak": false, "guc": 0, "cins": "m", "oynama": 0.0, "tarih": "", "bozuk": true}
	o["no"] = no
	o["bozuk"] = bool(o.get("bozuk", false))
	o["demir"] = bool(o.get("demir", false))
	o["zaman"] = float(Time.get_unix_time_from_datetime_string(str(o["tarih"]))) if str(o["tarih"]) != "" else yerel(mt)
	return o


static func _ozet_yaz(no: int, o: Dictionary, mt: int) -> void:
	var f := FileAccess.open(_yan(no, "ozet"), FileAccess.WRITE)
	if f == null:
		return
	var k := o.duplicate()
	k["mt"] = mt
	f.store_string(JSON.stringify(k))
	f.close()


static func portre_dokusu(no: int) -> Texture2D:
	var p := _yan(no, "png")
	if not FileAccess.file_exists(p):
		return null
	var im := Image.load_from_file(p)
	return ImageTexture.create_from_image(im) if im != null and not im.is_empty() else null


## Kaydın içindeki görünüş (portresi yazılmamış eski kayıtlar listede bununla çizilir)
static func gorunus(no: int) -> Dictionary:
	var d = Game._slot_data(no)
	if not d is Dictionary or not d.get("look") is Dictionary:
		return {}
	var lk: Dictionary = d["look"]
	for k in lk.keys():
		if lk[k] is String and String(lk[k]).begins_with("("):
			lk[k] = str_to_var("Color" + lk[k])
	lk["village"] = str(d.get("village", "konoha"))
	var onceki: Dictionary = Game.profile
	var gs: Dictionary = Aging._shown
	Game.profile = d
	LazyFx.g("Gear").ensure(d)
	LazyFx.g("Gear").apply_look(d)
	var out: Dictionary = Player.profil_gorunusu()
	Game.profile = onceki
	Aging._shown = gs
	return out


static func portre_kaydet(no: int, im: Image) -> void:
	im.save_png(_yan(no, "png"))


## Kayıt başarıyla yazılınca (arka plan iş parçacığında da çağrılır): özet, portre, geri dönüş noktası
static func yazildi(path: String, d: Dictionary, yuz: Image) -> void:
	var no := int(d.get("slot", 1))
	_ozet_yaz(no, _ozetle(d), FileAccess.get_modified_time(path))
	if yuz != null and _portre_yazilan.get(no, 0) != yuz.get_instance_id():
		_portre_yazilan[no] = yuz.get_instance_id()
		yuz.save_png(_yan(no, "png"))
	if bool(d.get("ironman", false)):
		return   # Ironman: ölüm kalıcı; geri dönüş noktası da kopya da yok
	var y := yedekler(no)
	if y.is_empty() or Time.get_unix_time_from_system() - float(y[0]["mt"]) >= YEDEK_ARA:
		yedek_al(no)


## Geri dönüş noktaları, yeniden eskiye: [{yol, mt}]
static func yedekler(no: int) -> Array:
	var dz := _yedek_dizin(no)
	var d := DirAccess.open(dz)
	if d == null:
		return []
	var out: Array = []
	for f in d.get_files():
		if f.ends_with(".json"):
			out.append({"yol": dz.path_join(f), "mt": int(f.trim_suffix(".json"))})
	out.sort_custom(func(a, b): return int(a["mt"]) > int(b["mt"]))
	return out


static func yedek_al(no: int) -> bool:
	var p: String = Game.save_path(no)
	if not Game._file_valid(p):
		return false
	var dz := _yedek_dizin(no)
	DirAccess.make_dir_recursive_absolute(dz)
	var t := int(Time.get_unix_time_from_system())
	var onceki := yedekler(no)
	if not onceki.is_empty():
		t = maxi(t, int(onceki[0]["mt"]) + 1)   # yeni nokta hep en yenisi: peş peşe alınınca eskiymiş gibi silinmesin
	if DirAccess.copy_absolute(p, dz.path_join("%d.json" % t)) != OK:
		return false
	var y := yedekler(no)
	for i in range(YEDEK_SAYI, y.size()):   # yalnız kendi eski geri dönüş noktaları
		DirAccess.remove_absolute(y[i]["yol"])
	return true


## Geri dönüş noktasının içindekiler (kart yazısı)
static func yedek_ozeti(yol: String) -> Dictionary:
	var d = Game._read_save(yol)
	return _ozetle(d) if Game.valid_save(d) else {}


## Karakteri seçilen ana geri al. Şimdiki hâli de geri dönüş noktası olarak saklanır (fikir değişirse dönülür)
static func geri_don(no: int, yol: String) -> bool:
	Game._flush_saves()
	var txt := FileAccess.get_file_as_string(yol)
	if not Game.valid_save(JSON.parse_string(txt)):
		return false
	yedek_al(no)
	return Game._write_save(Game.save_path(no), txt)


## Geri dönüş noktasının yerel saati (tarih_yazi için)
static func yerel(mt: int) -> float:
	return float(mt + int(Time.get_time_zone_from_system()["bias"]) * 60)


## Karakterin aynısı yeni bir kayıt olarak; geri dönüş noktaları kopyalanmaz
static func kopyala(no: int) -> int:
	Game._flush_saves()
	var d = Game._slot_data(no)
	if d == null or bool(d.get("ironman", false)):
		return 0
	var y := bos()
	d["slot"] = y
	d["kopya"] = true   # listede asılından ayırt edilsin
	if not Game._write_save(Game.save_path(y), JSON.stringify(d)):
		return 0
	if FileAccess.file_exists(_yan(no, "png")):
		DirAccess.copy_absolute(_yan(no, "png"), _yan(y, "png"))
	return y


## Kaydın yanındaki dosyalar (Game.delete_slot: silme ve kalıcı ölüm)
static func yan_sil(no: int) -> void:
	_portre_yazilan.erase(no)
	for u in ["ozet", "png", "json.bozuk"]:
		if FileAccess.file_exists(_yan(no, u)):
			DirAccess.remove_absolute(_yan(no, u))
	for y in yedekler(no):
		DirAccess.remove_absolute(y["yol"])
	if DirAccess.dir_exists_absolute(_yedek_dizin(no)):
		DirAccess.remove_absolute(_yedek_dizin(no))


## Kayıt yeri değişince yan dosyalar da gider (eskiler yerinde kalır)
static func yan_tasi(no: int, eski: String, yeni: String) -> void:
	for u in ["ozet", "png"]:
		var fn := "save_%d.%s" % [no, u]
		if FileAccess.file_exists(eski.path_join(fn)):
			DirAccess.copy_absolute(eski.path_join(fn), yeni.path_join(fn))
	var a := _yedek_dizin(no, eski)
	var d := DirAccess.open(a)
	if d != null:
		var b := _yedek_dizin(no, yeni)
		DirAccess.make_dir_recursive_absolute(b)
		for f in d.get_files():
			DirAccess.copy_absolute(a.path_join(f), b.path_join(f))


static func sure_yazi(sn: float) -> String:
	var dk := int(sn / 60.0)
	if dk < 1:
		return ""
	return Lang.t("%d dk oynandı") % dk if dk < 60 else Lang.t("%d sa %d dk oynandı") % [dk / 60, dk % 60]


static func tarih_yazi(unix: float) -> String:
	var simdi := float(Time.get_unix_time_from_datetime_string(Time.get_datetime_string_from_system()))
	var fark := simdi - unix
	if fark < 90.0:
		return Lang.t("az önce")
	if fark < 3600.0:
		return Lang.t("%d dk önce") % int(fark / 60.0)
	if fark < 86400.0:
		return Lang.t("%d saat önce") % int(fark / 3600.0)
	if fark < 7.0 * 86400.0:
		return Lang.t("%d gün önce") % int(fark / 86400.0)
	var t := Time.get_datetime_dict_from_unix_time(int(unix))
	return "%02d.%02d.%d" % [t["day"], t["month"], t["year"]]
