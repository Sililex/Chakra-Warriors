class_name Lang
extends Translation
## Dil: Türkçe kaynak yazı -> İngilizce (data/i18n/en.json). Godot'nun kendi çeviri sistemine bağlı: ekrandaki her
## Label / Button / RichTextLabel kendiliğinden çevrilir. Biçimli yazılar ("Konuş: %s") şablon olarak eşlenir:
## ekrandaki "Konuş: Hana" -> "Talk: Hana". Türkçe seçiliyken bu sınıf hiç sorulmaz (sıfır maliyet).

const PATH := "res://data/i18n/en.json"
const NAMES := {"tr": "Türkçe", "en": "English"}
const CODES := ["tr", "en"]
## Oyunla gelen diller (2026-12-31, bir oyuncunun hazırladığı 18 dilli paket). data/i18n/dil/<kod>.json: Türkçe kaynak yazı -> çeviri.
## Pakette olmayan (sonradan eklenen) yazı İngilizce görünür. Oyuncunun languages klasöründeki aynı kodlu dosyası bunun üstüne biner.
const DAHIL_YOL := "res://data/i18n/dil/%s.json"
const DAHIL := {"cs": "Čeština", "de": "Deutsch", "es_es": "Español (España)", "es_419": "Español (Latinoamérica)", "fa": "فارسی", "fr": "Français",
	"hu": "Magyar", "it": "Italiano", "ja": "日本語", "ko": "한국어", "pl": "Polski", "pt_br": "Português (Brasil)",
	"pt_pt": "Português (Portugal)", "ru": "Русский", "sv": "Svenska", "th": "ไทย", "uk": "Українська", "zh_cn": "简体中文", "zh_tw": "繁體中文"}

static var inst: Lang = null
static var paket_kod := ""     # seçili oyuncu çevirisi ("fr" gibi; "" = İngilizcenin kendisi)
static var _paket := {}        # İngilizce yazı -> çeviri
static var _kaynak := {}       # oyunla gelen dil: Türkçe kaynak -> çeviri
static var _paketler := {}     # kod -> {ad, yol}
static var _tarandi := false
static var hatali: Array = []  # yer tutucusu (%s, %d) uymadığı için alınmayan satırlar


## Oyuncu çevirileri (2026-12-30, oyuncu Crown'un isteği: "çevirmek isteyen kolay çevirsin"): oyunun yanındaki "languages" klasörüne
## konan her <kod>.json yeni bir dildir. İçi: {"_name": "Français", "English text": "çevirisi", ...}. Boş / eksik satır İngilizce görünür.
## "en.json" konursa oyunun İngilizcesini düzeltir. Türkçe -> İngilizce -> çeviri: bütün kalıp / parça eşleme aynı yoldan çalışır.
static func klasor() -> String:
	if OS.has_feature("editor") or OS.has_feature("android"):
		return ProjectSettings.globalize_path("user://languages")
	return OS.get_executable_path().get_base_dir().path_join("languages")


static func tara() -> void:
	_tarandi = true
	_paketler = {}
	for k in [ProjectSettings.globalize_path("user://languages"), klasor()]:
		if not DirAccess.dir_exists_absolute(k):
			continue
		for f in DirAccess.get_files_at(k):
			if f.get_extension().to_lower() != "json" or f.begins_with("_"):
				continue
			var d = JSON.parse_string(FileAccess.get_file_as_string(String(k).path_join(f)))
			if d is Dictionary:
				var kod := f.get_basename().to_lower()
				_paketler[kod] = {"ad": String(d.get("_name", kod)), "yol": String(k).path_join(f)}
			else:
				push_warning("Dil dosyası okunamadı: %s" % f)


static func kodlar() -> Array:
	if not _tarandi:
		tara()
	return CODES + DAHIL.keys() + _paketler.keys().filter(func(k): return not k in CODES and not DAHIL.has(k))


static func adi(kod: String) -> String:
	if DAHIL.has(kod):
		return String(DAHIL[kod])
	return String(NAMES[kod]) if NAMES.has(kod) else String(_paketler.get(kod, {}).get("ad", kod))


static func _tutucu(s: String) -> Array:
	var rx := RegEx.create_from_string("%(?:%|[-+ 0#]*\\d*(?:\\.\\d+)?[sdfixXc])")
	return rx.search_all(s).map(func(m): return m.get_string())


static func _paket_oku(kod: String) -> void:
	_paket = {}
	hatali = []
	paket_kod = kod
	_kaynak = {}
	if DAHIL.has(kod):
		var dk = JSON.parse_string(FileAccess.get_file_as_string(DAHIL_YOL % kod))
		if dk is Dictionary:
			_kaynak = dk
	if not _paketler.has(kod):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(String(_paketler[kod]["yol"])))
	if not d is Dictionary:
		return
	for k in d:
		if String(k).begins_with("_") or not d[k] is String or String(d[k]).strip_edges() == "":
			continue
		if "%" in String(k) and _tutucu(String(k)) != _tutucu(String(d[k])):
			hatali.append(String(k))   # yanlış yer tutucu oyunu bozar: o satır İngilizce kalır
			continue
		_paket[String(k)] = String(d[k])


## Hazır İngilizce yazının seçili dildeki karşılığı (rehber kartları, jutsu anlamları)
static func paket(s: String) -> String:
	return String(_paket.get(s, s))


## Çevirmenler için dosya: oyundaki bütün İngilizce yazılar, karşısı boş. Bir oyuncu çevirisi seçiliyken onun dolu satırları da gelir,
## böylece yeni sürümde yalnız eksikler doldurulur. Dönen: yazılan dosyanın yolu ("" = yazılamadı)
static func sablon_yaz() -> String:
	var k := klasor()
	if DirAccess.make_dir_recursive_absolute(k) != OK and not DirAccess.dir_exists_absolute(k):
		k = ProjectSettings.globalize_path("user://languages")
		DirAccess.make_dir_recursive_absolute(k)
	var out := {"_name": adi(paket_kod) if paket_kod != "" else "Language name", "_author": ""}
	var ekle := func(s: String):
		if s.strip_edges() != "" and not out.has(s):
			out[s] = String(_paket.get(s, ""))
	var d = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	if d is Dictionary:
		for q in d:
			ekle.call(String(d[q]))
	for id in Data.jutsu:
		if Data.jutsu[id] is Dictionary:
			ekle.call(String(Data.jutsu[id].get("name_en", "")))
	var b = JSON.parse_string(FileAccess.get_file_as_string("res://data/howto/board_en.json"))
	if b is Array:
		for l in b:
			ekle.call(String(l["list"]))
			for c in l["cards"]:
				ekle.call(String(c["t"]))
				ekle.call(String(c["d"]))
	var yol := k.path_join("_template.json" if paket_kod == "" else "_%s_update.json" % paket_kod)
	var f := FileAccess.open(yol, FileAccess.WRITE)
	if f == null:
		return ""
	var sat: PackedStringArray = []
	for q in out:
		sat.append(JSON.stringify(String(q)) + ": " + JSON.stringify(String(out[q])))
	f.store_string("{\n" + ",\n".join(sat) + "\n}\n")
	f.close()
	var o := FileAccess.open(k.path_join("_HOW_TO_TRANSLATE.txt"), FileAccess.WRITE)
	if o:
		o.store_string(NASIL)
	return yol


const NASIL := """HOW TO TRANSLATE CHAKRA WARRIORS

1. Copy _template.json and rename it to your language code, for example fr.json, es.json, de.json.
2. Open it with a text editor (Notepad++, VS Code). Keep the encoding UTF-8.
3. On the first line write your language's own name:   "_name": "Français"
4. Every other line looks like this:   "English text": ""
   Write your translation between the empty quotes on the right. Never change the left side.
5. Lines you leave empty stay in English, so you can translate little by little.
6. Keep %s, %d, %.1f and %% exactly as they are and in the same order. The game fills in names and numbers there.
   A line with missing or extra ones is ignored. \\n is a new line. Write a quote inside the text as \\"
7. Keep the file in this "languages" folder. In the game open Settings > General > Dil / Language and pick your language.
   Edited the file while the game was open? Switch to another language and back.

NEW VERSION OF THE GAME?
Pick your language and press "Create translation file" again. You get _<code>_update.json with your finished lines
kept and the new ones empty. Fill those in and save it over your old file.

WANT TO IMPROVE THE ENGLISH?
Do the same, but name the file en.json. Only the lines you fill in are replaced.

SHARING
Just send your .json file. Others put it in their "languages" folder.
"""
var exact := {}          # kaynak -> çeviri

const DUZELT := preload("res://scripts/ui/ceviri/kayit.gd")
static var _zorla := false     # düzeltme kaydedildi: aynı dil yeniden okunur
static var _ing := {}          # Türkçe kaynak -> İngilizce (düzeltme penceresi)


## Oyun içi çeviri düzeltme penceresi (Ayarlar > Dil). Türkçe oyunun asıl yazısıdır, orada açılmaz
static func duzelt_ac(ust: Node) -> Window:
	if not is_en() or _ing.is_empty():
		return null
	return load("res://scripts/ui/ceviri/editor.gd").open_editor(ust, paket_kod if paket_kod != "" else "en", _ing, DUZELT.taban, func(k):
		_zorla = true
		apply(k))
var templates := []      # [RegEx, çeviri şablonu, kaynak şablonu]
var _cache := {}         # biçimli yazı sonuçları (her karede değişen sayılar için sınırlı)


## Dili uygula (açılışta ve Ayarlar'dan)
static func apply(code: String) -> void:
	tara()   # klasöre yeni konan / düzenlenen dil dosyası yeniden başlatmadan görünsün
	code = code if code in kodlar() else "en"
	var pk := code if _paketler.has(code) or DAHIL.has(code) else ""
	if code != "tr" and (_zorla or pk != paket_kod or _paketler.has(pk)):
		_zorla = false
		if inst != null and TranslationServer.get_loaded_locales().has("en"):
			TranslationServer.remove_translation(inst)
		inst = null
		_paket_oku(pk)
		load("res://scripts/ui/howto.gd")._board.erase("en")
	if code != "tr":
		code = "en"   # oyuncu çevirisi İngilizcenin üstüne biner; oyunun geri kalanı için "İngilizce"dir
	if inst == null:
		inst = Lang.new()
		inst.locale = "en"
		inst._load()
	# Türkçe'de çeviri sunucudan çıkarılır: yoksa Godot'nun yedek dili (en) Türkçe'de de devreye giriyor
	var has := TranslationServer.get_loaded_locales().has("en")
	if code == "en" and not has:
		TranslationServer.add_translation(inst)
	elif code != "en" and has:
		TranslationServer.remove_translation(inst)
	TranslationServer.set_locale(code)
	load("res://scripts/ui/sagdan_sola.gd").ayarla(paket_kod if code != "tr" else "")
	LazyFx.g("JutsuNames").sync(inst)
	var ml = Engine.get_main_loop()
	var data = ml.root.get_node_or_null("Data") if ml is SceneTree else null
	if data and not data.jutsu.is_empty():
		data.apply_lang()   # veri yazıları (açıklamalar, eşya adları)
		LazyFx.g("JutsuNames").refresh()
	var pg = ml.root.get_node_or_null("Progress") if ml is SceneTree else null
	var gm = ml.root.get_node_or_null("Game") if ml is SceneTree else null
	if pg and gm and not gm.profile.is_empty():
		pg.refresh_story()   # hikâye hedef yazıları
		var hud = ml.root.get_node_or_null("Hud")
		if hud and hud.has_method("objective_changed"):
			hud.objective_changed()


## Oyun kapanırken: çeviri sunucusu betikli çeviriyi kapanışta tutmasın (çökme)
static func shutdown() -> void:
	if inst != null and TranslationServer.get_loaded_locales().has("en"):
		TranslationServer.remove_translation(inst)
	inst = null


static func is_en() -> bool:
	return TranslationServer.get_locale() == "en" and inst != null


## Büyük harf: Türkçe'de i -> İ
static func upper(s: String) -> String:
	return s.to_upper() if is_en() else s.replace("i", "İ").to_upper()


## Kod içinden çeviri (Label dışı yerler: 3B yazılar, çizilen yazılar)
static func t(s: String) -> String:
	if not is_en():
		return s
	var r = inst._get_message(StringName(s), &"")
	return s if r == &"" else String(r)


var _seg_rx: RegEx
var _sen_rx: RegEx
var _blt_rx: RegEx       # "A   •   B" liste ayracı
var _pc_cache := {}
var _idx := {}           # ilk / son harfler → şablon sıraları
var _max_sen := 8        # katalogdaki en çok cümleli kayıt
var _misses := 0         # çevrilmeden kalan parça sayacı (birleşik yazının tam çevrilip çevrilmediği)
var derived := {}        # "Ad: Açıklama" → "Açıklama", "Ad (ek)" → "Ad" (ekranda bölünerek gösterilenler)
var lower := {}          # küçük harfli anahtar → çeviri (BÜYÜK / küçük yazılan başlıklar)


func _load() -> void:
	var f := FileAccess.open(PATH, FileAccess.READ)
	if f == null:
		return
	var d = JSON.parse_string(f.get_as_text())
	if not d is Dictionary:
		return
	var fmt := RegEx.new()
	fmt.compile("%(?:%|[-+ 0#]*\\d*(?:\\.\\d+)?[sdfixXc])")
	_split_rx()
	var ek := {}
	_ing = d
	var taban := {}
	var duz: Dictionary = DUZELT.new().read(paket_kod if paket_kod != "" else "en")["rows"]
	for k in d:
		var v := String(d[k])
		if v == "":
			continue
		var key := String(k)
		if _paket.has(v):
			v = String(_paket[v])
		elif _kaynak.has(key):
			var ce := String(_kaynak[key])
			if ce != "" and (not "%" in key or _tutucu(key) == _tutucu(ce)):
				ek[v] = ce   # rehber, jutsu anlamı ve çeviri dosyası İngilizceden arar
				v = ce
		taban[key] = v
		if duz.has(key):
			var dz := String(duz[key])
			if dz.strip_edges() != "" and (not "%" in key or _tutucu(key) == _tutucu(dz)):
				ek[String(d[k])] = dz
				v = dz
		exact[key] = v
		if not "%" in key:
			continue
		key = key.strip_edges()
		v = v.strip_edges()
		# "%s Lütfen yardım et!": yer tutucuya birkaç cümle gelebilir; kuyruktaki tam cümle tek başına da çevrilebilsin
		if key.begins_with("%s ") and v.begins_with("%s ") and key.right(1) in ".!?…":
			var kt := key.substr(3)
			var vt := v.substr(3)
			var kc := kt.left(1)
			var vc := vt.left(1)
			if not "%" in kt and not "%" in vt and kc != kc.to_lower() and vc != vc.to_lower() and not exact.has(kt) and not derived.has(kt):
				derived[kt] = vt
		# şablon: yer tutucular yakalayan gruba dönüşür
		var pat := "^"
		var last := 0
		var n := 0
		var pieces: Array = []   # yer tutucular arasındaki sabit parçalar (hızlı ön eleme)
		for m in fmt.search_all(key):
			pieces.append(key.substr(last, m.get_start() - last))
			pat += _esc(key.substr(last, m.get_start() - last))
			var spec := m.get_string()
			if spec == "%%":
				pat += "%"
			elif spec.ends_with("d") or spec.ends_with("i"):
				pat += "(-?\\d+)"
				n += 1
			elif spec.ends_with("f"):
				pat += "(-?[\\d.]+)"
				n += 1
			else:
				pat += "(.*?)"
				n += 1
			last = m.get_end()
		pat += _esc(key.substr(last)) + "$"
		pieces.append(key.substr(last))
		var lit := fmt.sub(key, "", true)
		if n == 0 or lit.to_lower() == lit.to_upper():
			continue   # harfi olmayan şablon ("%s: %s") her şeye uyar: alma
		var rx := RegEx.new()
		if rx.compile(pat) == OK:
			# yer tutucudan sonra yalnız cümle sonu ("Benim adım %s!", "Ben %s."): yer tutucu birden çok cümle yutamaz
			var tail := key.substr(last).strip_edges()
			# 2026-12-09 takılma: her yeni dinamik yazı binlerce kalıbın düzenli ifadesine sokuluyordu (~35 ms / satır; Kage Zirvesi
			# haberleri 130-500 ms). Ön eleme: yazı kalıbın sabit başıyla başlamalı, sonuyla bitmeli, en uzun sabit parçasını içermeli
			var head: String = String(pieces[0]).replace("%%", "%")
			var foot: String = String(pieces[pieces.size() - 1]).replace("%%", "%") if pieces.size() > 1 else ""
			var longest := ""
			for pc in pieces:
				var pcs: String = String(pc).replace("%%", "%")
				if pcs.length() > longest.length():
					longest = pcs
			templates.append([rx, v, key, tail != "" and tail.length() <= 3 and tail.lstrip(".!?…") == "", head, foot, longest])
	_paket.merge(ek, true)
	DUZELT.taban = taban
	_kaynak = {}
	for k in exact:
		var key := String(k)
		var v := String(exact[k])
		if "%" in key:
			continue
		var lo := _low(key)
		if not lower.has(lo):
			lower[lo] = v
		# kenarları soyulmuş hâli: "Ganimet: " → "Ganimet", " (chakra tükendi)" → "chakra tükendi"
		var sk := key.strip_edges()
		var sv := v.strip_edges()
		for pass_i in 3:
			if sk != key and sk.length() > 2 and not exact.has(sk) and not derived.has(sk):
				derived[sk] = sv
			if sk.ends_with(":") and sv.ends_with(":"):
				sk = sk.left(-1).strip_edges()
				sv = sv.left(-1).strip_edges()
			elif sk.begins_with("(") and sk.ends_with(")") and sv.begins_with("(") and sv.ends_with(")"):
				sk = sk.substr(1, sk.length() - 2)
				sv = sv.substr(1, sv.length() - 2)
			else:
				break
			if sk.length() > 2 and not exact.has(sk) and not derived.has(sk):
				derived[sk] = sv
		var ci := key.find(": ")
		var vi := v.find(": ")
		if ci > 0 and vi > 0:
			var tk := key.substr(ci + 2)
			if not exact.has(tk) and not derived.has(tk):
				derived[tk] = v.substr(vi + 2)
		var pi := key.find(" (")
		var pv := v.find(" (")
		if pi > 0 and pv > 0:
			var hk := key.substr(0, pi)
			if not exact.has(hk) and not derived.has(hk):
				derived[hk] = v.substr(0, pv)
	# uzun (daha özgül) şablonlar önce
	# uzunluk yer tutucusuz sayılır: "%s (1 teknik)", "%s (%d teknik)"ten özgül
	for tp in templates:
		tp.append(fmt.sub(tp[2], "", true).length())
	templates.sort_custom(func(a, b): return a[7] > b[7] or a[7] == b[7] and a[2].length() > b[2].length())
	_index(fmt)


## Şablon dizini: yazının ilk / son harflerinden adaylar (binlerce kalıbı tek tek denememek için) + kalıbın kaç cümle,
## kaç ince parça, kaç satır olduğu (birleşik yazının içindeki aynı büyüklükte öbekle eşlenir)
func _index(fmt: RegEx) -> void:
	_split_rx()
	for i in templates.size():
		var tp: Array = templates[i]
		var head: String = tp[4]
		var foot: String = tp[5]
		var kx := "h" + head.left(2) if head != "" else "f" + foot.right(2)
		if not _idx.has(kx):
			_idx[kx] = PackedInt32Array()
		_idx[kx].append(i)
		# yer tutucu örnek değerle dolu hâli: sayı ince ayraçtır, ad değildir
		var full := ""
		var pos := 0
		for m in fmt.search_all(tp[2]):
			var sp := m.get_string()
			full += String(tp[2]).substr(pos, m.get_start() - pos) + ("%" if sp == "%%" else ("Ad" if sp.ends_with("s") or sp.ends_with("c") else "7"))
			pos = m.get_end()
		full += String(tp[2]).substr(pos)
		tp.append(_sen_rx.search_all(full).size())
		tp.append(_seg_rx.search_all(full).size())
		tp.append(full.count("\n"))
		var letters := 0
		for ch in fmt.sub(tp[2], "", true):
			if ch.to_lower() != ch.to_upper():
				letters += 1
		tp.append(letters)
		tp.append(_blt_rx.search_all(full).size())
		_max_sen = maxi(_max_sen, tp[8])
	for k in exact:
		if String(k).length() > 150:   # kısa kayıtta 8 cümleden çok olmaz
			_max_sen = maxi(_max_sen, _sen_rx.search_all(k).size())


## Yazıya uyabilecek şablonların sırası (uzun kalıp önce)
func _cands(s: String) -> PackedInt32Array:
	var o := PackedInt32Array()
	for kx in ["h" + s.left(2), "h" + s.left(1), "f" + s.right(2), "f" + s.right(1), "f"]:
		if _idx.has(kx):
			o.append_array(_idx[kx])
	o.sort()
	return o


static func _esc(s: String) -> String:
	var o := ""
	for ch in s:
		if ch in "\\^$.|?*+()[]{}":
			o += "\\"
		o += ch
	return o


func _get_message(src: StringName, _ctx: StringName) -> StringName:
	var s := String(src)
	if exact.has(s):
		return StringName(exact[s])
	if s.length() < 2 or _cache.has(s):
		return _cache.get(s, &"")
	var r := _translate(s)
	if _cache.size() > 4000:
		_cache.clear()
	_cache[s] = StringName(r) if r != s else &""
	return _cache[s]


func _translate(s: String) -> String:
	if exact.has(s):
		return exact[s]
	# çok satırlı birleşik yazı: satır satır
	if "\n" in s:
		var whole := _one_c(s.strip_edges())
		if whole != "":
			return s.replace(s.strip_edges(), whole)
		var dl := _deco(s.strip_edges())
		if not dl.is_empty():
			whole = _one_c(String(dl[1]))
			if whole != "":
				return String(dl[0]) + whole + String(dl[2])
		var lines := s.split("\n")
		var changed := false
		var i := 0
		while i < lines.size():
			# birkaç satıra yayılan bilinen yazı (en uzun öbek önce)
			var hit := false
			for j in range(mini(lines.size() - 1, i + 5), i, -1):
				if lines[i].strip_edges() == "" or lines[j].strip_edges() == "":
					continue   # boş satır öbeğe katılmaz (aralık kaybolmasın)
				var blk := "\n".join(lines.slice(i, j + 1)).strip_edges()
				var tb := _span(blk)
				if tb == "":
					tb = _tmpl(blk, 10, j - i)
				if tb != "":
					lines[i] = tb
					for k in range(j, i, -1):
						lines.remove_at(k)
					changed = true
					hit = true
					break
			if not hit:
				var tl := _translate(lines[i]) if lines[i].strip_edges() != "" else lines[i]
				if tl != lines[i]:
					lines[i] = tl
					changed = true
			i += 1
		return "\n".join(lines) if changed else s
	# baştaki / sondaki boşluk korunur
	var st := s.strip_edges()
	if st != s and st != "":
		var tt := _translate(st)
		return s.replace(st, tt) if tt != st else s
	# 'Takumi: "Cümle. Cümle."' : ad ve tırnak ayrı, söz ayrı (genel kalıp tırnağın içini adla birlikte yutmasın)
	var quoted := _label(s, true)
	if quoted != "":
		return quoted
	var one := _one(s)
	if one != "":
		return one
	# baştaki / sondaki işaret ("+ ", "✓ ", "★", " ▶") bilinen yazıyı tanınmaz yapmasın: işaret kalır, içi çevrilir
	var dm := _deco(s)
	if not dm.is_empty():
		return String(dm[0]) + _translate(String(dm[1])) + String(dm[2])
	# "Rütben: Genin   •   Kirigakure itibarın: 0   •   ..." : her öğe kendi başına çevrilir
	var bl := _blt_rx.search_all(s)
	if not bl.is_empty():
		var m0 := _misses
		var items := _join(s, bl, _translate, 12)
		if _misses == m0 or _sen_rx.search(s) == null:
			return items
		# "Cümle. Gün 7/5  •  Kuleye ulaş!" : liste bir cümlenin içinde; cümle cümle eksiksizse o
		var m1 := _misses
		var sens := _pieces(s)
		if _misses == m1:
			_misses = m0
			return sens
		return items
	if _sen_rx.search(s) == null:
		return _pieces(s)
	var before = _misses
	var pcs := _pieces(s)
	if _misses > before:
		# parça parça tam çevrilemedi: yer tutucusu birkaç cümle taşıyan kalıp ("... dedi ki: \"%s\" ...")
		var labeled := _label(s, false)
		if labeled != "":
			return labeled
		var loose := _tmpl(s, -1, 0, true)
		if loose != "":
			return loose
	return pcs


var _lbl_rx: RegEx
## "Ad: söz" / 'Ad: "söz"' / '"söz"': parçalar eksiksiz çevrilebiliyorsa birleşimi, yoksa ""
func _label(s: String, need_quote: bool) -> String:
	if need_quote and not s.right(1) in "\"»”" or _span(s) != "" or _lead_deco(s):
		return ""
	if _lbl_rx == null:
		_lbl_rx = RegEx.create_from_string("^((?:[^:.!?…\"«“]{1,70}: )?)([\"«“]?)(.+?)([\"»”]?)$")
	var m := _lbl_rx.search(s)
	if m == null:
		return ""
	var quote := m.get_string(2) != "" and m.get_string(4) != ""
	if (m.get_string(2) != "") != (m.get_string(4) != "") or need_quote and not quote or not quote and m.get_string(1) == "":
		return ""
	var before := _misses
	var body := _translate(m.get_string(3))
	var lbl := m.get_string(1)
	if lbl != "" and _misses == before:
		lbl = _translate(lbl.left(-2)) + ": "
		if lbl == m.get_string(1) and _tmpl(s, -1, 0, false, 3) != "":
			return ""   # "Aranan: «%s»": etiket ad değil, kalıbın kendisi
	if _misses > before:
		return ""
	return lbl + m.get_string(2) + body + m.get_string(4)


var _deco_rx: RegEx
var _deco2_rx: RegEx
## Baştaki, o yoksa sondaki TEK süs işareti: [baş, iç, son]; yoksa []. Teker teker, çünkü katalogda kendi işaretiyle duran
## kayıtlar var ("İltifat et ♡", "•  Kaçak — sana borçlu").
func _deco(s: String) -> Array:
	if _deco_rx == null:
		var sym := "[^\\p{L}\\p{N}\\s\"'«»“”‘’()\\[\\]%.,:;!?…+\\-]+"
		_deco_rx = RegEx.create_from_string("(?s)^(" + sym + "\\s*|[+\\-]\\s+)(.+)$")
		_deco2_rx = RegEx.create_from_string("(?s)^(.+?)(\\s+" + sym + ")$")
	var m := _deco_rx.search(s)
	if m != null:
		return [m.get_string(1), m.get_string(2), ""]
	m = _deco2_rx.search(s)
	return ["", m.get_string(1), m.get_string(2)] if m != null else []


## Tek parça: tam eşleşme → türetilmiş (":" sonrası / "(" öncesi) → harf büyüklüğü farkı → şablon. Bulamazsa "".
func _one(s: String) -> String:
	if exact.has(s):
		return exact[s]
	if derived.has(s):
		return derived[s]
	var lo := _low(s)
	if lower.has(lo):
		var v := String(lower[lo])
		if s == s.to_upper() and s != lo:
			return v.to_upper()
		if s == s.to_lower():
			return v.to_lower() if v.length() > 1 and v.substr(1) == v.substr(1).to_lower() else v
		return v
	var r := _tmpl(s)
	if r != "":
		return r
	# sona eklenen noktalama: "Kabuk Kalkanı!" → "Shell Shield!" (bağırış, soru, üç nokta)
	var core := s.rstrip("!?.…")
	if core != s and core.length() >= 3 and not core.ends_with(" ") and _sen_rx.search(core) == null:
		var tc := _one(core)
		if tc != "":
			return tc + s.substr(core.length())
	return ""


## Parça sonuçları saklanır (her yeni birleşik yazıda bütün şablonlar yeniden denenmesin)
func _one_c(s: String) -> String:
	if _pc_cache.has(s):
		return _pc_cache[s]
	var r := _one(s)
	if _pc_cache.size() > 6000:
		_pc_cache.clear()
	_pc_cache[s] = r
	return r


## Küçük harfe indirger; Türkçe i / ı / İ / I ayrımı kalkar ("SICAK SU ÜLKESI" ile "Sıcak Su Ülkesi" eşleşsin)
static func _low(s: String) -> String:
	return s.to_lower().replace("ı", "i").replace("i̇", "i")


var _sfx_rx: RegEx
## Yer tutucuya giren addaki Türkçe hâl eki ('yı, 'nin, 'den, 'e...) İngilizcede atılır
func _drop_sfx(a: String) -> String:
	if _sfx_rx == null:
		_sfx_rx = RegEx.create_from_string("^(.+?)'(y?[ıiuü]|n?[ıiuü]n|y?[ae]|[dt][ae]n?|n?[ıiuü]n[ıiuü]?|[ıiuü]n[ıiuü])$")
	var m := _sfx_rx.search(a)
	return m.get_string(1) if m else a


var _send: RegEx
## Sayıyla biten cümle ("Güç 7. Sonra...") cümle sonudur; sıra sayısı ("3. Raikage", "2. aşama", "8. Kapı") değildir
const _NUM_END := "(?<=\\d[.])\\s+(?=[\\p{Lu}\"«(])(?!(?i:\\p{L}*kage|kap[ıi]|konsey|kuşak|aşama|kural|soru|yıl|nesil|alan|takım|seviye|kademe|kuyruk|kat|gün|bölük|sınıf|tur|adım|ders|büyük|dünya|KUŞAK|AŞAMA|KAPI|YIL|SINIF|ADIM|GÜN|BÖLÜK|BÜYÜK|DÜNYA)\\b)"


func _send_rx() -> RegEx:
	if _send == null:
		_send = RegEx.create_from_string("(?<!\\d)[.!?…]\\s|\\d[!?…]\\s|" + _NUM_END)
	return _send


func _lead_deco(a: String) -> bool:
	var m := _deco(a)
	return not m.is_empty() and m[0] != ""


## field ≥ 0: yalnız o büyüklükteki kalıplar (8 cümle, 9 ince parça, 10 satır sayısı = count): birleşik yazının içindeki öbek.
## loose: yer tutucu birkaç cümle taşıyabilir (son çare).
func _tmpl(s: String, field := -1, count := 0, loose := false, min_head := 0) -> String:
	var multi := not loose and _send_rx().search(s) != null
	var deco := _lead_deco(s)
	for ti in _cands(s):
		var tp: Array = templates[ti]
		if deco and tp[4] == "":
			continue   # "+ ..." : işaret yer tutucuya girmesin (önce işaret ayrılır)
		if field >= 0 and tp[field] != count or String(tp[4]).length() < min_head:
			continue
		if multi and tp[11] < 6:
			continue   # "%s-sama! %s." gibi neredeyse boş kalıp birkaç cümlelik yazıyı kapmasın (cümle cümle çevrilir)
		if not s.begins_with(tp[4]) or not s.ends_with(tp[5]) or (tp[6] != "" and s.find(tp[6]) < 0):
			continue
		var m: RegExMatch = tp[0].search(s)
		if m == null:
			continue
		# Yer tutucu komşu cümleyi yutmasın ("Benim adım %s!", "%s klanına söz verildi."): yutarsa cümle sırası bozulur ya da
		# yarım çeviri kalır. Yazı cümlelere bölünür, kalıp yalnız kendi cümlelerine uygulanır.
		var gc: int = m.get_group_count()
		var eats := false
		for g in range(1, gc + 1):
			if (not loose or g == 1 and tp[4] == "" or g == gc and (tp[3] or tp[5] == "")) and _send_rx().search(m.get_string(g) if loose else s.substr(m.get_start(g), m.get_end(g) - m.get_start(g) + 1)) != null:
				eats = true
				break
			if not loose and "•" in m.get_string(g):
				eats = true   # liste öğelerinin arasına taşmasın
				break
		if eats:
			continue
		var before := _misses
		var out: String = tp[1]
		var res := ""
		var gi := 1
		var fmt_i := 0
		while fmt_i < out.length():
			var c := out[fmt_i]
			if c == "%" and fmt_i + 1 < out.length():
				if out[fmt_i + 1] == "%":
					res += "%"
					fmt_i += 2
					continue
				# yer tutucunun sonuna kadar atla
				var j := fmt_i + 1
				while j < out.length() and not out[j] in "sdfixXc":
					j += 1
				var arg := m.get_string(gi) if gi <= m.get_group_count() else ""
				arg = _drop_sfx(arg)   # "Reika'yı" -> "Reika": Türkçe hâl eki İngilizcede kalmasın
				var at := _translate(arg) if arg != "" else arg
				var nx := s.substr(m.get_end(gi), 1) if gi <= m.get_group_count() else ""
				if at == arg and arg != "" and nx != "" and nx in ".!?…":
					# "%s ile iki laf ediyoruz. %s." : noktası kalıpta kalan tam cümle, noktasıyla aranır
					var full := _translate(arg + nx)
					if full != arg + nx:
						at = full.left(-1) if full.right(1) in ".!?…" else full
				res += at
				gi += 1
				fmt_i = j + 1
				continue
			res += c
			fmt_i += 1
		if multi and _misses > before:
			_misses = before   # yer tutucusu çevrilemeyen kalıp yarım yazı üretir: daha uygunu ya da cümle cümle çeviri denenir
			continue
		return res
	return ""


## Birleşik yazı: önce cümle cümle ("Cümle. Cümle."), eşleşmeyen cümle ince ayraçlarla ("Hız +15%, Menzil +10%", "Kunai ×3"),
## o da olmazsa baştaki / sondaki bilinen söz öbeğiyle ("Kaçak Sunagakure"). Eşleşen parçalar çevrilir, kalan olduğu gibi kalır.
func _split_rx() -> void:
	if _sen_rx == null:
		_blt_rx = RegEx.create_from_string("\\s+•\\s+")
		_sen_rx = RegEx.create_from_string("(?<=[!?…])\\s+|(?<=[.])(?<!\\d[.])\\s+|" + _NUM_END)
		_seg_rx = RegEx.create_from_string("\\s*(?:  +|•|—|:|,|;|\\(|\\)|\\[|\\]|\\||×|/|«|»|\"|→)\\s*|\\s*[-+]?\\d+[\\d.,]*%?\\s*")


func _pieces(s: String) -> String:
	var ms := _sen_rx.search_all(s)
	if ms.is_empty():
		return _fine(s)
	return _join(s, ms, _sent, 8)


func _sent(s: String) -> String:
	if s.length() < 2:
		return s
	var r := _one_c(s)
	if r != "":
		return r
	var dm := _deco(s)
	return _translate(s) if not dm.is_empty() else _fine(s)


func _fine(s: String) -> String:
	var ms := _seg_rx.search_all(s)
	if ms.is_empty():
		return _words(s)
	return _join(s, ms, _part, 9)


## Ayraçlarla bölünmüş yazı: her konumda, ayraçlarıyla birlikte en uzun bilinen öbek çevrilir ("Süre doldu. Tek başına koştunuz."
## iki cümlelik tek kayıt; "Hoş geldin %s. Büyükler seni soruyordu." iki cümlelik kalıp; "Bir yem/klon ile ..." içinde ayraç geçen kayıt); eşleşmeyen tek parça yaprak işleve gider.
func _join(s: String, ms: Array, leaf: Callable, field: int) -> String:
	var a: Array = []   # parça başlangıcı
	var e: Array = []   # parça sonu
	var pos := 0
	for m in ms:
		a.append(pos)
		e.append(m.get_start())
		pos = m.get_end()
	a.append(pos)
	e.append(s.length())
	var out := ""
	var i := 0
	var n := a.size()
	while i < n:
		var hit := false
		for j in range(mini(n - 1, i + (_max_sen if field == 8 else 12)), i, -1):
			# kenar boşluğu öbeğe girmez: "Kirigakure itibarın: 0   •   ..." (sayı ayracı sonraki boşluğu da alır)
			var raw := s.substr(a[i], e[j] - a[i])
			var blk := raw.strip_edges()
			var r := _span(blk)
			if r == "" and blk.length() >= 3:
				r = _tmpl(blk, field, j - i)
			if r != "":
				out += raw.replace(blk, r)
				i = j
				hit = true
				break
		if not hit:
			out += leaf.call(s.substr(a[i], e[i] - a[i]))
		if i < n - 1:
			out += s.substr(e[i], a[i + 1] - e[i])
		i += 1
	return out


## Öbek için ucuz arama (şablon denemez): tam / türetilmiş / harf büyüklüğü farkı
func _span(s: String) -> String:
	if s.length() < 3:
		return ""
	if exact.has(s):
		return exact[s]
	if derived.has(s):
		return derived[s]
	var lo := _low(s)
	if lower.has(lo):
		var v := String(lower[lo])
		return v.to_upper() if s == s.to_upper() and s != lo else v
	return ""


func _part(s: String) -> String:
	if s.length() < 2:
		return s
	var r := _one_c(s)
	return r if r != "" else _words(s)


## Kısa söz öbeği: baştaki ya da sondaki en uzun bilinen parça çevrilir ("Kaçak Sunagakure", "Hokage Kulesi")
func _words(s: String) -> String:
	var w := s.split(" ")
	if w.size() < 2 or w.size() > 6:
		if not _is_name(s):
			_misses += 1
		return s
	for n in range(w.size() - 1, 0, -1):
		var head := " ".join(w.slice(0, n))
		var rest := " ".join(w.slice(n))
		var th := _plain(head)
		if th != "":
			var tr2 := _plain(rest)
			if tr2 == "" and not _is_name(rest):
				continue   # kalan Türkçe söz: yarım çeviri ("Single başına") yerine dokunma
			return th + " " + (tr2 if tr2 != "" else rest)
	for n in range(1, w.size()):
		var tail := " ".join(w.slice(n))
		var tt := _plain(tail)
		if tt != "" and _is_name(" ".join(w.slice(0, n))):
			return " ".join(w.slice(0, n)) + " " + tt
	if not _is_name(s):
		_misses += 1
	return s


## Çevrilmeden kalabilecek parça: özel ad / romaji (her sözcük büyük harfle ya da harf dışıyla başlar)
func _is_name(s: String) -> bool:
	for x in s.split(" ", false):
		var ch := x.substr(0, 1)
		if ch != ch.to_upper() or ch == ch.to_lower() and not ch.is_valid_int() and x.length() > 2:
			return false
	return true


func _plain(s: String) -> String:
	if s.length() < 3:
		return ""
	if exact.has(s):
		return exact[s]
	if derived.has(s):
		return derived[s]
	return ""
