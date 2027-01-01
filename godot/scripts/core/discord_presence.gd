class_name DiscordPresence
extends Node
## Discord etkinliği ("Oynuyor: Chakra Warriors"): karakter, rütbe, bulunduğu yer, geçen süre. Discord'un yerel hattına
## (\\.\pipe\discord-ipc-N) C++ eklentisindeki CwPipe ile yazar (FileAccess bu hatları açamıyor); hat hiç bekletmez.
## Discord kapalıysa sessizce bekler, sonradan açılırsa bağlanır. Hat kapanınca Discord etkinliği kendisi kaldırır.

## Discord Developer Portal > Applications > Application ID. Boşsa özellik kapalı.
const APP_ID := "1587556281139462237"
const PAGE := "https://github.com/Sokucushindo/Chakra-Warriors/releases/latest"
## Uygulama ikonunun adresi (portalda ayrıca görsel yüklemek gerekmez). İkon değişirse buradaki kod da değişir.
const LOGO := "https://cdn.discordapp.com/app-icons/1587556281139462237/b713ee978826462c44edc85fbb5ff1a6.png?size=512"
const SEND_EVERY := 5.0       # Discord sınırı: 20 sn'de 5 güncelleme
const RETRY := 20.0           # Discord kapalıyken yeniden deneme aralığı (sn)
const REPLY_MAX := 10.0       # el sıkışma bu sürede bitmezse sonraki hatta geç

var app_id := APP_ID
var pipe_base := "\\\\.\\pipe\\discord-ipc-"
var started := int(Time.get_unix_time_from_system())
var status := "off"           # off | wait (el sıkışma) | ready | "error: ..."

var _pipe: RefCounted = null  # CwPipe
var _buf := PackedByteArray()
var _idx := 0                 # denenen hat (0-9)
var _t := 0.0                 # sıradaki deneme / gönderime kalan
var _wait := 0.0
var _sent := ""
var _nonce := 0


static func enabled() -> bool:
	return APP_ID != "" and ClassDB.class_exists("CwPipe")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var tm := Timer.new()
	tm.wait_time = 0.25
	tm.timeout.connect(_tick.bind(0.25))
	add_child(tm)
	tm.start()


func _exit_tree() -> void:
	_drop("off", 0.0)


func _tick(dt: float) -> void:
	_t -= dt
	if not bool(Game.settings.get("discord", true)):
		if _pipe != null:
			_drop("off", 0.0)
		return
	if _pipe == null:
		if _t <= 0.0:
			_connect_next()
		return
	_buf.append_array(_pipe.read())
	_parse()
	if _pipe == null:
		return
	if not _pipe.is_open():   # Discord kapandı
		_drop("off", RETRY)
		return
	if status == "wait":
		_wait += dt
		if _wait > REPLY_MAX:
			_idx += 1
			_drop("off", 0.0)
	elif status == "ready" and _t <= 0.0:
		var a := JSON.stringify(activity())
		if a != _sent:
			_nonce += 1
			_send(1, '{"cmd":"SET_ACTIVITY","args":{"pid":%d,"activity":%s},"nonce":"%d"}' % [OS.get_process_id(), a, _nonce])
			_sent = a
			_t = SEND_EVERY


func activity() -> Dictionary:
	var L = LazyFx.g("Lang")
	var m = get_parent()
	var mode := String(m.get("mode")) if m != null and m.get("mode") != null else "menu"
	var details: String = L.t("Ana menüde")
	var state := ""
	if mode == "creator":
		details = L.t("Karakter oluşturuyor")
	elif mode == "game" and is_instance_valid(Game.player) and not Game.profile.is_empty():
		var pr: Dictionary = Game.profile
		var rank: String = Orgs.rogue_rank_name() if Orgs.is_rogue() else Data.RANKS[clampi(int(pr.get("rank", 0)), 0, Data.RANKS.size() - 1)]
		details = "%s • %s • %s" % [String(pr.get("name", "")), L.t(rank), L.t("Güç %d") % int(pr.get("level", 1))]
		state = L.t(Game.region_name(Game.player.global_position))
		if Game.now() < float(Game.player.fight_until):
			state = "%s • %s" % [L.t("Dövüşte"), state]
	var a := {"details": _fit(details), "timestamps": {"start": started},
		"assets": {"large_image": LOGO, "large_text": "Chakra Warriors v" + Game.version},
		"buttons": [{"label": L.t("Oyunu indir"), "url": PAGE}]}
	if state != "":
		a["state"] = _fit(state)
	return a


## Discord metin alanları 2-128 karakter
static func _fit(s: String) -> String:
	s = s.strip_edges()
	return s.left(125) + "..." if s.length() > 128 else s.rpad(2)


# ------------------------------------------------------------------ hat
## Discord birden çok açıksa (PTB, Canary) hatlar 0'dan numaralanır: ilk açılan kullanılır
func _connect_next() -> void:
	while _idx < 10:
		var p: RefCounted = ClassDB.instantiate("CwPipe")
		if p.open(pipe_base + str(_idx)):
			_pipe = p
			_buf.clear()
			_sent = ""
			_wait = 0.0
			status = "wait"
			_send(0, JSON.stringify({"v": 1, "client_id": app_id}))
			return
		_idx += 1
	_idx = 0
	_t = RETRY


func _drop(why: String, retry: float) -> void:
	if _pipe != null:
		_pipe.close()
	_pipe = null
	_buf.clear()
	status = why
	_t = retry


## Çerçeve: işlem kodu (u32), uzunluk (u32), JSON
func _send(op: int, json: String) -> void:
	var body := json.to_utf8_buffer()
	var b := PackedByteArray()
	b.resize(8)
	b.encode_u32(0, op)
	b.encode_u32(4, body.size())
	b.append_array(body)
	_pipe.write(b)


func _parse() -> void:
	while _pipe != null and _buf.size() >= 8:
		var op := _buf.decode_u32(0)
		var n := _buf.decode_u32(4)
		if n > 1 << 20:
			_drop("error: bozuk çerçeve", RETRY)
			return
		if _buf.size() < 8 + n:
			return   # kalanı sonraki okumada
		var txt := _buf.slice(8, 8 + n).get_string_from_utf8()
		_buf = _buf.slice(8 + n)
		if op == 3:   # yoklama: aynısını geri gönder
			_send(4, txt)
			continue
		var d = JSON.parse_string(txt)
		if op == 2:   # Discord kapattı (ör. geçersiz kimlik)
			_drop("error: " + txt, RETRY)
		elif d is Dictionary and d.get("evt") == "READY":
			status = "ready"
			_t = 0.0
		elif d is Dictionary and d.get("evt") == "ERROR":
			push_warning("Discord etkinliği: " + str(d.get("data")))
