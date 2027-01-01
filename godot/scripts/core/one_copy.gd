extends Node
## Oyun tek kopya açılır. İlk autoload olmalı: _init öteki betikler derlenmeden (~10 sn) çalışır, ikinci kopya hemen kapanır.
## 2026-12-29 kaydı: 1 sn arayla açılan ikinci kopya, yüklenen birinciyi "Vulkan'da çöktü" sanıp DirectX 12 ile üçüncüyü başlatmıştı.
## Kilit = açık tutulan dosya: Windows açık dosyayı sildirmez, oyun çökse bile dosyayı kendisi bırakır (eski kilit kalmaz).

const MARK := "Oyun zaten açık"   # kapanan kopyanın kaydındaki işaret (Game._driver_guard arar)
const BEAT_MS := 5000          # açık oyun kilit dosyasına bu aralıkla yaşam işareti yazar
const HANG_MENU := 60.0        # menüden sonra bu kadar sn işaret yoksa oyun donmuştur
const HANG_LOAD := 240.0       # yüklemede adımlar uzun sürer (yavaş bilgisayar)
const DEV_COPY := "dev_copy.txt"   # yeni klasördeki kayıtlar deneme koşusunun kopyası
static var _lock: FileAccess
static var loaded := false     # menüye varıldı (Game.boot_menu_reached)
var _next := 0
static var prev_log := ""   # açılıştaki en yeni yedek kayıt: sonradan açılan kopya günlüğü döndürüp bizim yarım kaydımızı yedek yapar


func _init() -> void:
	_move_old_dir()
	if not OS.has_feature("template") or OS.get_name() != "Windows":
		return
	# exe adına göre: test / beceri deneme exe'si ana oyunla birlikte açılabilir
	var path := "user://running_%s.lock" % OS.get_executable_path().get_file().get_basename()
	var full := ProjectSettings.globalize_path(path)
	var held := _held(path, full, 15)   # ~1,5 sn: yeni kapatılan oyun ya da dosyaya bakan virüs tarayıcı bıraksın
	if held:
		var b := _read(path)
		if _hung(b):
			OS.delay_msec(BEAT_MS + 3000)   # saat değişmiş / bilgisayar uykudan yeni kalkmış olabilir: işaret gerçekten durmuş mu
			if _read(path) == b:
				print("Donmuş oyun kapatılıyor")
				OS.kill(int(b[0]))
			held = _held(path, full, 50)
	if held:
		print(MARK + ": bu kopya kapanıyor")
		var b := _read(path)
		var born := Time.get_unix_time_from_system() - Time.get_ticks_msec() / 1000.0   # iki kopyanın başlatılma anları (yeni exe'de açılış ~10 sn gecikir)
		if b.size() < 4 or born - float(b[3]) > 10.0:   # çift tıklamanın ikinci kopyası sessiz kapanır
			OS.alert(_tr("Oyun zaten açık. Penceresi görünmüyorsa Görev Yöneticisi'nden Chakra Warriors'u kapatıp yeniden aç."), "Chakra Warriors")
		OS.kill(OS.get_process_id())   # quit() değil: çıkış kodu açık oyunun açılış işaretini silerdi
		return
	_lock = FileAccess.open(path, FileAccess.WRITE)
	prev_log = newest_log()
	process_mode = Node.PROCESS_MODE_ALWAYS
	_beat()


func _process(_dt: float) -> void:
	if _lock and Time.get_ticks_msec() >= _next:
		_beat()


## Kilit dosyası: süreç no | son işaret | menüye varıldı mı | açılış anı (sabit genişlik: üstüne yazılır)
func _beat() -> void:
	_next = Time.get_ticks_msec() + BEAT_MS
	if _lock == null:
		return
	var now := Time.get_unix_time_from_system()
	_lock.seek(0)
	_lock.store_string("%010d|%012d|%d|%012d" % [OS.get_process_id(), int(now), int(loaded), int(now - Time.get_ticks_msec() / 1000.0)])
	_lock.flush()


static func _held(path: String, full: String, tries: int) -> bool:
	for i in tries:
		if not FileAccess.file_exists(path) or DirAccess.remove_absolute(full) == OK:
			return false
		OS.delay_msec(100)
	return true


static func _read(path: String) -> PackedStringArray:
	var p := FileAccess.get_file_as_string(path).split("|")
	return p if p.size() == 4 and int(p[0]) > 0 else PackedStringArray()


static func _hung(b: PackedStringArray) -> bool:
	return b.size() == 4 and Time.get_unix_time_from_system() - float(b[1]) > (HANG_MENU if b[2] == "1" else HANG_LOAD)


## Çeviri sistemi henüz kurulmadı: dil ayar dosyasından, yazı doğrudan katalogdan (ilk kurulum İngilizce)
static func _tr(s: String) -> String:
	var cf := ConfigFile.new()
	if cf.load("user://settings.cfg") != OK:
		cf.load(_old_dir().path_join("ayarlar.cfg"))
	if "tr" in [cf.get_value("settings", "lang", ""), cf.get_value("ayarlar", "lang", "")]:
		return s
	var d = JSON.parse_string(FileAccess.get_file_as_string("res://data/i18n/en.json"))
	return String(d.get(s, s)) if d is Dictionary else s


## Kayıt klasörünün eski adı (2026-12-31'e kadar "Shinobi Yolu")
static func _old_dir() -> String:
	return OS.get_user_data_dir().get_base_dir().path_join("Shinobi Yolu")


## Eski klasördeki kayıt / ayar / önbellek yeni klasöre taşınır; hiçbir ayar okunmadan önce koşar.
## Geliştirme koşusu ve deneme exe'leri taşımaz, kopyalar: eski sürüm ana oyun kayıtlarını yerinde bulsun.
static func _move_old_dir() -> void:
	var old := _old_dir()
	var now := OS.get_user_data_dir()
	if OS.get_name() != "Windows" or old == now or not DirAccess.dir_exists_absolute(old):
		return
	if not _main_exe():
		if not FileAccess.file_exists(now.path_join("settings.cfg")) and not DirAccess.dir_exists_absolute(now.path_join("saves")):
			for f in ["ayarlar.cfg", "tuslar.cfg"]:
				if FileAccess.file_exists(old.path_join(f)):
					DirAccess.copy_absolute(old.path_join(f), now.path_join(_en(f)))
			DirAccess.make_dir_recursive_absolute(now.path_join("saves"))
			FileAccess.open(now.path_join(DEV_COPY), FileAccess.WRITE)
			for f in DirAccess.get_files_at(old.path_join("kayitlar")):
				DirAccess.copy_absolute(old.path_join("kayitlar").path_join(f), now.path_join("saves").path_join(_en(f)))
		return
	for f in DirAccess.get_files_at(old):   # eski sürüm açıkken taşınırsa kayıtlar ikiye bölünür
		if f.begins_with("acik_") and f.ends_with(".lock") and _held(old.path_join(f), old.path_join(f), 30):
			print(MARK + ": bu kopya kapanıyor (eski sürüm)")
			OS.alert(_tr("Oyun zaten açık. Penceresi görünmüyorsa Görev Yöneticisi'nden Chakra Warriors'u kapatıp yeniden aç."), "Chakra Warriors")
			OS.kill(OS.get_process_id())
			return
	if FileAccess.file_exists(now.path_join(DEV_COPY)):   # deneme koşularının kopyaları gerçek kayıtların önüne geçmesin
		_merge(now.path_join("saves"), now.path_join("old_copy/dev/saves"), now.path_join("old_copy/dev/2"))
		for f in ["settings.cfg", "keybinds.cfg"]:
			DirAccess.make_dir_recursive_absolute(now.path_join("old_copy/dev"))
			DirAccess.rename_absolute(now.path_join(f), now.path_join("old_copy/dev").path_join(f))
		DirAccess.remove_absolute(now.path_join(DEV_COPY))
	_merge(old.path_join("kayitlar"), now.path_join("saves"), now.path_join("old_copy/saves"))
	_merge(old, now, now.path_join("old_copy"))
	_backup_dirs(now.path_join("saves"))
	print("Kayıt klasörü taşındı: ", now, "" if not DirAccess.dir_exists_absolute(old) else " (eskide kalan var)")


static func _main_exe() -> bool:
	return OS.has_feature("template") and not OS.get_executable_path().get_file().begins_with("ShinobiYolu_")


## Eski Türkçe dosya / klasör adının yenisi
static func _en(n: String) -> String:
	if n.begins_with("kayit_"):
		return "save_" + n.trim_prefix("kayit_")
	return {"ayarlar.cfg": "settings.cfg", "tuslar.cfg": "keybinds.cfg", "kayitlar": "saves", "el_kiyafet": "outfits", "el_prebake": "outfits_prebake",
		"gorunmez_rapor.txt": "collision_report.txt", "teshis": "diagnostics"}.get(n, n)


## Kayıtlarını başka yerde tutan oyuncu: "ChakraWarriors_Kayitlar" klasörü ve içindeki adlar yenilenir. Dönen: kullanılacak yol
static func move_custom_saves(dir: String) -> String:
	if dir == "" or not _main_exe():
		return dir
	const OLD := "ChakraWarriors_Kayitlar"
	const NEW := "ChakraWarriors_Saves"
	var old := dir.get_base_dir().path_join(OLD)
	var now := dir.get_base_dir().path_join(NEW)
	if dir.get_file() in [OLD, NEW]:
		if DirAccess.dir_exists_absolute(old):
			_merge(old, now, now.path_join("old_copy"))
		_backup_dirs(now)
		return now if DirAccess.dir_exists_absolute(now) else dir
	_merge(dir, dir, dir.path_join("old_copy"))
	_backup_dirs(dir)
	return dir


## Karakterlerin geri dönüş noktaları (saves/yedek/kayit_<no>): klasör adları kayıt dosyalarıyla birlikte yenilenir
static func _backup_dirs(saves: String) -> void:
	var root := saves.path_join("yedek")
	if not DirAccess.dir_exists_absolute(root):
		return
	for s in DirAccess.get_directories_at(root):
		if _en(s) != s:
			_merge(root.path_join(s), root.path_join(_en(s)), saves.path_join("old_copy/yedek").path_join(_en(s)))


## src içindekileri dst'ye taşır. Aynı adda dosya varsa yenisi kalır, öteki spare'e konur; taşınamayan yerinde kalır (sonraki açılışta denenir)
static func _merge(src: String, dst: String, spare: String) -> void:
	if not DirAccess.dir_exists_absolute(src):
		return
	var saves := src.get_file() in ["kayitlar", "ChakraWarriors_Kayitlar"]   # içindeki adlar da değişir: tek tek taşınır
	if not saves and not DirAccess.dir_exists_absolute(dst) and DirAccess.rename_absolute(src, dst) == OK:
		return
	DirAccess.make_dir_recursive_absolute(dst)
	var d := DirAccess.open(src)
	if d == null:
		return
	d.include_hidden = true
	for s in (d.get_directories() if src != dst else PackedStringArray()):
		_merge(src.path_join(s), dst.path_join(_en(s)), spare.path_join(_en(s)))
	for f in d.get_files():
		var a := src.path_join(f)
		var b := dst.path_join(_en(f))
		if a == b:
			continue
		if FileAccess.file_exists(b):
			if a.contains("/shader_cache/") or a.contains("/vulkan/"):   # kendiliğinden yeniden oluşur
				DirAccess.remove_absolute(a)
				continue
			DirAccess.make_dir_recursive_absolute(spare)
			if FileAccess.get_modified_time(a) <= FileAccess.get_modified_time(b):
				b = _free_name(spare.path_join(_en(f)))
			elif DirAccess.rename_absolute(b, _free_name(spare.path_join(_en(f)))) != OK:
				continue
		if DirAccess.rename_absolute(a, b) != OK and DirAccess.copy_absolute(a, b) == OK:
			DirAccess.remove_absolute(a)
	d = null   # açık tutulan klasör silinmez
	if src != dst:
		DirAccess.remove_absolute(src)   # yalnız boşsa silinir


static func _free_name(p: String) -> String:
	var r := p
	var i := 2
	while FileAccess.file_exists(r):
		r = "%s_%d.%s" % [p.get_basename(), i, p.get_extension()]
		i += 1
	return r


func _exit_tree() -> void:
	release()   # kapanışın kalanı uzarsa yeni açılışı engellemesin


static func newest_log() -> String:
	var best := ""
	for f in DirAccess.get_files_at("user://logs"):
		if f.begins_with("godot") and f.ends_with(".log") and f != "godot.log" and f > best:
			best = f
	return best


## Oyun kendini yeniden başlatmadan önce: yeni kopya bunu "zaten açık" sanmasın
static func release() -> void:
	if _lock:
		_lock.close()
		_lock = null
