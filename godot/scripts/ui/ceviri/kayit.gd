extends RefCounted
## Oyuncunun kendi çeviri düzeltmeleri (topluluktan gelen Translation Editor V2, 2026-12-31). user:// altında, kayıtlardan ayrı durur.
## Bizim eklememiz: yer tutucular Türkçe kaynağa YA DA oyundaki çeviriye uymalı ("[Tab > Yollar]" / "[Tab > Paths]" satırları kaydedilemiyordu).

static var taban := {}   # seçili dilin düzeltilmemiş yazıları (Lang verir)
const ROOT := "user://cw_translation_overrides"
const MAX_BYTES := 4194304
const MAX_ROWS := 30000
const MAX_TEXT := 12288
const TOKEN_PATTERN := "%(?:NEWS|AGE|G|N|R)(?![A-Z])|%(?:%|[-+ 0#]*\\d*(?:\\.\\d+)?[sdfixXc])|\\[[^\\]\\n]+\\]|\\{[^}\\n]+\\}|%"
var _rx := RegEx.create_from_string(TOKEN_PATTERN)

func valid_locale(code: String) -> bool:
	return code.length() <= 24 and RegEx.create_from_string("^[a-z]{2,3}(?:_[A-Za-z0-9]{2,8}){0,2}$").search(code) != null

func _path(code: String) -> String:
	return ROOT + "/" + code + ".json"

func tokens(value: String) -> Array[String]:
	var out: Array[String] = []
	for hit in _rx.search_all(value):
		out.append(hit.get_string())
	return out

func validate(source: String, value: String) -> Dictionary:
	if source.is_empty() or source.length() > MAX_TEXT:
		return {"ok": false, "reason": "Invalid source key."}
	if value.strip_edges().is_empty() or value.length() > MAX_TEXT:
		return {"ok": false, "reason": "Text is empty or too long."}
	for i in value.length():
		var cp := value.unicode_at(i)
		if cp < 32 and cp not in [9, 10, 13]:
			return {"ok": false, "reason": "Unsupported control character."}
	var tv := tokens(value)
	if tokens(source) != tv and not (taban.has(source) and tokens(String(taban[source])) == tv):
		return {"ok": false, "reason": "Preserve format placeholders and bracket / brace tokens in the original order."}
	return {"ok": true, "reason": ""}

func read(code: String) -> Dictionary:
	if not valid_locale(code):
		return {"ok": false, "reason": "Invalid locale.", "rows": {}}
	var target := _path(code)
	if not FileAccess.file_exists(target):
		# Recover an interrupted atomic save without guessing or overwriting source data.
		if FileAccess.file_exists(target + ".bak"):
			target += ".bak"
		else:
			return {"ok": true, "reason": "", "rows": {}}
	var f := FileAccess.open(target, FileAccess.READ)
	if f == null or f.get_length() > MAX_BYTES:
		return {"ok": false, "reason": "Correction file missing, unreadable or too large.", "rows": {}}
	var p := JSON.new()
	var err := p.parse(f.get_as_text())
	f.close()
	if err != OK or not p.data is Dictionary:
		return {"ok": false, "reason": "Correction file is malformed; it was left unchanged.", "rows": {}}
	var d: Dictionary = p.data
	if d.get("schema", 0) != 1 or d.get("locale", "") != code or not d.get("rows", null) is Dictionary:
		return {"ok": false, "reason": "Correction file schema or locale mismatch.", "rows": {}}
	var rows: Dictionary = d["rows"]
	if rows.size() > MAX_ROWS:
		return {"ok": false, "reason": "Too many corrections.", "rows": {}}
	for key in rows:
		if not key is String or not rows[key] is String or key.length() > MAX_TEXT or String(rows[key]).length() > MAX_TEXT:
			return {"ok": false, "reason": "Correction file contains malformed rows.", "rows": {}}
	return {"ok": true, "reason": "", "rows": rows}

func prepare(code: String, english_source: Dictionary, base_dictionary: Dictionary) -> Dictionary:
	# Base dictionaries are supplied by the actual current developer Lang loader.
	# Never mutate them or accept unrecognized source keys.
	var saved := read(code)
	var merged := base_dictionary.duplicate()
	var applied: Dictionary = {}
	var held: Array[String] = []
	if not saved.ok:
		return {"ok": false, "reason": saved.reason, "merged": merged, "applied": applied, "held": held}
	for key in saved.rows:
		var value: String = saved.rows[key]
		if not english_source.has(key) or not english_source[key] is String or not validate(key, value).ok:
			held.append(key)
			continue
		applied[key] = value
		merged[key] = value
	return {"ok": true, "reason": "", "merged": merged, "applied": applied, "held": held}

func _persist(code: String, rows: Dictionary) -> Dictionary:
	if not valid_locale(code) or rows.size() > MAX_ROWS:
		return {"ok": false, "reason": "Invalid locale or correction limit."}
	var encoded := JSON.stringify({"schema": 1, "locale": code, "rows": rows}, "\t", true)
	if encoded.to_utf8_buffer().size() > MAX_BYTES:
		return {"ok": false, "reason": "Correction file size limit reached."}
	var dir := ProjectSettings.globalize_path(ROOT)
	if DirAccess.make_dir_recursive_absolute(dir) != OK and not DirAccess.dir_exists_absolute(dir):
		return {"ok": false, "reason": "Could not create correction directory."}
	var target := ProjectSettings.globalize_path(_path(code))
	var tmp := target + ".tmp"
	var backup := target + ".bak"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return {"ok": false, "reason": "Could not write correction file."}
	f.store_string(encoded)
	f.flush()
	var err := f.get_error()
	f.close()
	if err != OK:
		return {"ok": false, "reason": "Could not finish writing correction file."}
	# Preserve last good file; only our fixed locale-specific filenames are touched.
	if FileAccess.file_exists(target):
		if FileAccess.file_exists(backup) and DirAccess.remove_absolute(backup) != OK:
			return {"ok": false, "reason": "Could not rotate backup."}
		if DirAccess.rename_absolute(target, backup) != OK:
			return {"ok": false, "reason": "Could not preserve previous corrections."}
	if DirAccess.rename_absolute(tmp, target) != OK:
		if not FileAccess.file_exists(target) and FileAccess.file_exists(backup):
			DirAccess.rename_absolute(backup, target)
		return {"ok": false, "reason": "Could not commit corrections; previous file preserved or recoverable."}
	return {"ok": true, "reason": ""}

func save_line(code: String, english_source: Dictionary, key: String, value: String) -> Dictionary:
	if not english_source.has(key) or not english_source[key] is String:
		return {"ok": false, "reason": "Unknown native source key."}
	var check := validate(key, value)
	if not check.ok:
		return check
	var saved := read(code)
	if not saved.ok:
		return saved
	var rows: Dictionary = saved.rows.duplicate()
	rows[key] = value
	return _persist(code, rows)

func reset_line(code: String, key: String) -> Dictionary:
	var saved := read(code)
	if not saved.ok:
		return saved
	var rows: Dictionary = saved.rows.duplicate()
	rows.erase(key)
	return _persist(code, rows)

func reset_all(code: String) -> Dictionary:
	var saved := read(code)
	if not saved.ok:
		return saved
	return _persist(code, {})

# Export/import are intentionally fixed paths per locale. No game save, arbitrary
# filesystem path, network service, or executable payload is accessed.
func _share_path(code: String, category: String) -> String:
	return ROOT + "/" + category + "/" + code + ".json"

func export_pack(code: String, english_source: Dictionary, base_dictionary: Dictionary) -> Dictionary:
	if not valid_locale(code):
		return {"ok": false, "reason": "Invalid language."}
	var effective := prepare(code, english_source, base_dictionary)
	if not effective.ok:
		return effective
	var folder := ProjectSettings.globalize_path(ROOT + "/exports")
	if DirAccess.make_dir_recursive_absolute(folder) != OK and not DirAccess.dir_exists_absolute(folder):
		return {"ok": false, "reason": "Cannot create exports folder."}
	var target := _share_path(code, "exports")
	var f := FileAccess.open(target, FileAccess.WRITE)
	if f == null:
		return {"ok": false, "reason": "Cannot open export."}
	f.store_string(JSON.stringify({"schema": 1, "locale": code, "rows": effective.applied}, "\t", true))
	f.flush()
	var err := f.get_error()
	f.close()
	if err != OK:
		return {"ok": false, "reason": "Could not finish export."}
	return {"ok": true, "reason": "", "path": ProjectSettings.globalize_path(target), "count": effective.applied.size()}

func import_pack(code: String, english_source: Dictionary) -> Dictionary:
	if not valid_locale(code):
		return {"ok": false, "reason": "Invalid language."}
	var target := _share_path(code, "incoming")
	var f := FileAccess.open(target, FileAccess.READ)
	if f == null or f.get_length() > MAX_BYTES:
		return {"ok": false, "reason": "Place a correction pack in the incoming folder first (same locale filename)."}
	var p := JSON.new()
	var err := p.parse(f.get_as_text())
	f.close()
	if err != OK or not p.data is Dictionary:
		return {"ok": false, "reason": "Invalid input pack."}
	var d: Dictionary = p.data
	if d.get("schema", 0) != 1 or d.get("locale", "") != code or not d.get("rows", null) is Dictionary:
		return {"ok": false, "reason": "Import locale/schema mismatch."}
	var incoming: Dictionary = d.rows
	if incoming.is_empty() or incoming.size() > MAX_ROWS:
		return {"ok": false, "reason": "Input pack empty or exceeds limit."}
	# Reject the whole import rather than partially accepting an ambiguous file.
	for key in incoming:
		if not key is String or not incoming[key] is String or not english_source.has(key) or not english_source[key] is String or not validate(key, incoming[key]).ok:
			return {"ok": false, "reason": "Input pack has unknown keys or changed format tokens."}
	var saved := read(code)
	if not saved.ok:
		return saved
	var rows: Dictionary = saved.rows.duplicate()
	for key in incoming:
		rows[key] = incoming[key]
	return _persist(code, rows)
