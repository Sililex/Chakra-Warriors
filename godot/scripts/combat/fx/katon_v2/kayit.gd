extends RefCounted
## Katon v2 kaydı: res://scripts/combat/fx/katon_v2/<id>.gd varsa teknik oradan çalışır (oyuncu ve yapay zekâ aynı; Jutsu._execute_impl).
## Teknik dosyası:
##   const PANIM := {...}           (isteğe bağlı) atış hareketi: "base" (stil), "bl" (Blender klibi k_<id>), "pre", "post", "kendi": true
##                                  ("kendi": breath Katonlarına zorlanan Gōkakyū hareketini almaz; pre/post eski etkin değerlerle aynı kalmalı)
##   static func form(pj, c, rt)    (isteğe bağlı) mühürden sonra, salınımdan önce (rt = salınım anı, sn)
##   static func cast(pj, c, t)     tekniğin tamamı: ESKİ oynanış satırları birebir (hasar, süre, menzil, zamanlama) + yeni görsel
## Element rehberi dizinleri (aynı kural): katon_v2, doton_v2 ... İlk bulunan geçerli.
const DIZINLER := ["res://scripts/combat/fx/katon_v2/", "res://scripts/combat/fx/doton_v2/", "res://scripts/combat/fx/raiton_v2/",
	"res://scripts/combat/fx/suiton_v2/", "res://scripts/combat/fx/futon_v2/"]
static var _c := {}


static func betik(id: String) -> Script:
	if not _c.has(id):
		_c[id] = null
		for d in DIZINLER:
			var p: String = d + id + ".gd"
			if id != "ortak" and ResourceLoader.exists(p):
				_c[id] = load(p)
				break
	return _c[id]


## Arka planda hazırla (oyuncunun çubuğu, dövüşe giren düşmanın teknikleri, mühür başlarken): tekniğin betiği iş parçacığında derlenir,
## şekil verisi sonraki adımda okunur. 2026-12-27 oyuncu: "dövüşte FPS düşüyor" - ilk atışta betik ana akışta derleniyordu (22-100 ms).
static var _sira: Array = []
static var _su_an := ""
static var _bitti := {}


static func _yol(id: String) -> String:
	for d in DIZINLER:
		if id != "ortak" and ResourceLoader.exists(d + id + ".gd"):
			return d + id + ".gd"
	return ""


static func hazirla(id: String, once := false) -> void:
	if id == "" or _bitti.has(id) or id == _su_an:
		return
	if once:
		_sira.erase(id)
		_sira.push_front(id)
	elif not id in _sira:
		_sira.append(id)


## Kısa aralıkla çağrılır: biteni alır, sıradakini başlatır (her çağrıda ana akışta en çok bir veri okuması)
static func ilerlet() -> void:
	if _su_an != "":
		var p := _yol(_su_an)
		if ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			return
		if not _c.has(_su_an):
			_c[_su_an] = ResourceLoader.load_threaded_get(p)
		if FileAccess.file_exists("res://data/fx_%s.bin" % _su_an):
			load("res://scripts/combat/fx/katon_v2/ortak.gd").yukle(_su_an)
		_bitti[_su_an] = true
		_su_an = ""
		return
	while not _sira.is_empty():
		var id: String = _sira.pop_front()
		var p := _yol(id) if not _bitti.has(id) else ""
		if p == "":
			_bitti[id] = true
			continue
		if ResourceLoader.load_threaded_request(p) == OK:
			_su_an = id
		else:
			_bitti[id] = true
		return


static func var_mi(id: String) -> bool:
	return betik(id) != null


## yoğurmayı kendi okuyan teknikler (iki kat büyümesin). Liste sabit: yayınlanan oyunda betiklerin kaynağı yok, dosyadan bakılamaz.
## Yeni teknik kendi ölçeğini okuyorsa buraya eklenir; geliştirmede eksik / fazla olan konsola yazılır.
const KENDI := [
	"katon_goukakyuu", "chidori_eiso", "chidori_nagashi", "cho_biburato_raitonto", "kaminarimon_kuro_ikazuchi",
	"kaminarimon_tenrai", "kieru_rasengan", "kirin", "kuroi_kaminari", "raiden", "raiga_bomu", "raigyaku_suihei_choppu",
	"raiju_hashiri_so", "raikiri", "raikiri_issen", "raikiri_soraishin", "raikiri_sosenko", "raikyu", "raisen",
	"raiso_ikazuchi_no_utage", "raiton_chidori", "raiton_hebi_ikazuchi", "raiton_hiraishin", "raiton_jibashi",
	"raiton_kage_bunshin_no_jutsu", "raiton_kuropansa", "raiton_nagashi", "raiton_raiga", "raiton_raigen_raikochu",
	"raiton_raiju_tsuiga", "raiton_rariatto", "raiton_shiden", "thunderbolt", "uchiha_ryu_shurikenjutsu_ikazuchi_sanren",
	"vishnu_senpo_raiton", "iryo_suiton_mizukurage", "joki_boi", "kirigakure_no_jutsu", "sekken_awa", "suien_wakimizu_hashira",
	"suiton_bakusui_shoha", "suiton_daibakufu_no_jutsu", "suiton_gosuiwan_no_jutsu", "suiton_suikoudan", "suiton_suiryuudan",
	"suiton_taihodan", "suiton_teppodama", "futon_atsugai", "fuuton_daitoppa"
]
static var _bakildi := {}
static func kendi_olcer(id: String) -> bool:
	var v := id in KENDI
	if not _bakildi.has(id):
		_bakildi[id] = true
		var k := betik(id).source_code
		if k != "" and v != (k.contains("VFX.yog") or k.contains("Combat.yogurma") or k.contains("pr.yog")):
			print("YOĞURMA listesi güncel değil: ", id)
	return v


static func cast(c: Node3D, id: String, t: Node3D) -> void:
	var eg := VFX.yog_g
	VFX.yog_g = 1.0 if kendi_olcer(id) else sqrt(maxf(1.0, VFX.yog))
	var pj = LazyFx.g("PathJutsu").get_pinst()
	LazyFx.g("ClanJutsu")._caster = c
	betik(id).cast(pj, c, t)
	LazyFx.g("ClanJutsu")._caster = null
	VFX.yog_g = eg


static func panim(id: String) -> Dictionary:
	var s := betik(id)
	return s.get_script_constant_map().get("PANIM", {}) if s else {}


static func form(id: String, c: Node3D, rt: float) -> bool:
	var s := betik(id)
	if s == null or not s.get_script_method_list().any(func(m): return m["name"] == "form"):
		return false
	s.form(LazyFx.g("PathJutsu").get_pinst(), c, rt)
	return true
