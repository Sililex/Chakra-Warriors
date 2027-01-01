class_name Updater
extends Node
## Yeni sürüm denetimi: ana exe açılışta GitHub'daki son sürüme bakar, yenisi varsa sorar. Oyun dosya indirmez / değiştirmez:
## kabul edilince yanındaki launcher açılır ve oyun kapanır (indirme, kurma, yeniden açma launcher'ın işi); launcher yoksa
## indirme sayfası açılır. Yalnız gerçek ana exe'de çalışır (test / skilltest / editörde değil).

const REPO := "Sokucushindo/Chakra-Warriors"
const API := "https://api.github.com/repos/%s/releases/latest"
const PAGE := "https://github.com/%s/releases/latest"
const GAME_EXE := "ChakraWarriors.exe"
const LAUNCHER := "ChakraWarriorsLauncher.exe"

var http: HTTPRequest
var leaving := false   # launcher açıldı, oyun kapanıyor


static func enabled() -> bool:
	if not OS.has_feature("template") or Game.build_tag != "main":
		return false
	return OS.get_executable_path().get_file().to_upper() == GAME_EXE.to_upper()


## Sürüm karşılaştırma: "0.275.0" > "0.274.0"
static func newer(remote: String, local: String) -> bool:
	var a = remote.trim_prefix("v").split(".")
	var b = local.trim_prefix("v").split(".")
	for i in maxi(a.size(), b.size()):
		var x = int(a[i]) if i < a.size() else 0
		var y = int(b[i]) if i < b.size() else 0
		if x != y:
			return x > y
	return false


func check() -> void:
	if not enabled():
		return
	http = HTTPRequest.new()
	http.timeout = 15.0
	add_child(http)
	http.request_completed.connect(_on_info)
	var err = http.request(API % REPO, ["User-Agent: ChakraWarriors", "Accept: application/vnd.github+json"])
	if err != OK:
		http.queue_free()


func _on_info(result: int, code: int, _h: PackedStringArray, body: PackedByteArray) -> void:
	http.queue_free()
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		return   # internet yok / repo yok: sessizce oyuna devam
	var d = JSON.parse_string(body.get_string_from_utf8())
	if not d is Dictionary:
		return
	var tag = String(d.get("tag_name", ""))
	if not newer(tag, Game.version) or get_parent().mode != "menu":
		return   # yanıt gelene dek oyuna / karakter yaratmaya girildiyse araya girme, sonraki açılışta sorulur
	var hazir := false   # paket yüklenmiş mi
	for a in d.get("assets", []):
		var n = String(a.get("name", ""))
		if n.begins_with("ChakraWarriors_") and n.ends_with(".zip"):
			hazir = true
	if not hazir:
		return
	var notes = String(d.get("body", "")).replace("**", "").replace("### ", "").replace("## ", "").strip_edges()   # markdown işaretleri pencerede çıplak görünmesin
	if notes.length() > 600:
		notes = notes.left(600) + "..."
	Hud.dialog("Yeni Sürüm: %s" % tag, LazyFx.g("Lang").t("Şu an v%s oynuyorsun. Yeni sürüm hazır; yalnız değişen dosyalar iner.") % Game.version + "\n\n" + notes, [
		{"label": "İndir ve güncelle", "cb": _open_launcher},
		{"label": "Sonra", "cb": func(): pass}])
	# pencere ana menünün yerini alır: hangi yolla kapanırsa kapansın (Sonra / Kapat / Esc) menü geri gelir
	var n: int = Hud.dialog_layer.get_child_count()
	if n > 0:
		Hud.dialog_layer.get_child(n - 1).tree_exited.connect(_menu_back, CONNECT_DEFERRED)


func _menu_back() -> void:
	if not leaving and is_inside_tree() and get_parent().mode == "menu" and not Hud.dialog_open():
		Menus.main_menu(get_parent())


func _open_launcher() -> void:
	var p = OS.get_executable_path().get_base_dir().path_join(LAUNCHER)
	if FileAccess.file_exists(p) and OS.create_process(p, []) > 0:
		leaving = true
		get_tree().quit()   # launcher oyunun kapanmasını bekler, sonra günceller
		return
	OS.shell_open(PAGE % REPO)
