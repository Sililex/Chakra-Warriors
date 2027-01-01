extends Window
## Settings-owned in-game editor. No scripts or external services interpreted.
const Store = preload("kayit.gd")
const PAGE_SIZE := 150
var store := Store.new()
var code := ""
var source: Dictionary
var base: Dictionary
var _refresh: Callable
var _keys: Array[String] = []
var _hits: Array[String] = []
var _shown: Array[String] = []
var _selected := ""
var _page := 0
var _dirty := false
var _loading := false
var _pending_select := ""
var _query: LineEdit
var _list: ItemList
var _count: Label
var _source: TextEdit
var _base: TextEdit
var _entry: TextEdit
var _preview: Label
var _status: Label
var _save: Button
var _reset: Button
var _reset_all: Button
var _confirm: ConfirmationDialog
var _debounce: Timer
var _pending_action: Callable

static func open_editor(parent: Node, selected_locale: String, english_source: Dictionary, unmodified_base: Dictionary, refresh: Callable) -> Window:
	var editor := new()
	editor.code = selected_locale
	editor.source = english_source
	editor.base = unmodified_base
	editor._refresh = refresh
	parent.add_child(editor)
	editor.popup_centered_clamped(Vector2i(1100, 760), 0.92)
	return editor

func _ready() -> void:
	auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED   # listedeki yazı yeniden çevrilmesin
	title = "Translation corrections — " + code
	transient = true
	exclusive = true
	min_size = Vector2i(520, 380)
	process_mode = Node.PROCESS_MODE_ALWAYS
	close_requested.connect(_ask_close)
	for key in source:
		if key is String and source[key] is String:
			_keys.append(key)
	_keys.sort()
	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for edge in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		margin.add_theme_constant_override(edge, 12)
	add_child(margin)
	var stack := VBoxContainer.new()
	margin.add_child(stack)
	var heading := Label.new()
	heading.text = "Personal corrections • " + code
	stack.add_child(heading)
	_query = LineEdit.new()
	_query.placeholder_text = "Search a word you saw in the game"
	_query.text_changed.connect(_queue_search)
	stack.add_child(_query)
	_count = Label.new()
	stack.add_child(_count)
	var split := HSplitContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	stack.add_child(split)
	_list = ItemList.new()
	_list.custom_minimum_size.x = 220
	_list.allow_reselect = true
	_list.item_selected.connect(_choose)
	split.add_child(_list)
	var detail := VBoxContainer.new()
	detail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	split.add_child(detail)
	_source = _text_area(detail, "English text", false, "en")
	_base = _text_area(detail, "Base translation (not editable)", false, code)
	_entry = _text_area(detail, "Your correction", true, code)
	_entry.text_changed.connect(_changed)
	var preview_title := Label.new()
	preview_title.text = "Preview • native text shaping (placeholders remain visible)"
	detail.add_child(preview_title)
	_preview = Label.new()
	_preview.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_preview.custom_minimum_size.y = 38
	_preview.language = code
	_preview.text_direction = Control.TEXT_DIRECTION_AUTO
	_preview.layout_direction = Control.LAYOUT_DIRECTION_RTL if _rtl() else Control.LAYOUT_DIRECTION_LTR
	detail.add_child(_preview)
	var nav := HBoxContainer.new()
	stack.add_child(nav)
	_button(nav, "Previous", _previous)
	_button(nav, "Next", _next)
	_save = _button(nav, "Save correction", _save_current)
	_reset = _button(nav, "Reset line", _ask_reset)
	_reset_all = _button(nav, "Reset locale", _ask_reset_all)
	_button(nav, "Export", _ask_export)
	_button(nav, "Import", _ask_import)
	_button(nav, "Close", _ask_close)
	_status = Label.new()
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_status.custom_minimum_size.y = 30
	stack.add_child(_status)
	_confirm = ConfirmationDialog.new()
	_confirm.exclusive = true
	_confirm.confirmed.connect(_perform_pending)
	_confirm.canceled.connect(func(): _pending_action = Callable())
	add_child(_confirm)
	_debounce = Timer.new()
	_debounce.one_shot = true
	_debounce.wait_time = 0.18
	_debounce.timeout.connect(_search)
	add_child(_debounce)
	_search()
	_set_enabled()
	var saved := store.read(code)
	if not saved.ok:
		_status.text = saved.reason
	_query.grab_focus()

func _rtl() -> bool:
	return code.get_slice("_", 0) in ["fa", "ar", "he", "ur", "ps", "dv", "yi", "ckb"]

func _text_area(parent: Node, caption: String, editing: bool, locale_code: String) -> TextEdit:
	var label := Label.new()
	label.text = caption
	parent.add_child(label)
	var field := TextEdit.new()
	field.editable = editing
	field.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	field.size_flags_vertical = Control.SIZE_EXPAND_FILL
	field.custom_minimum_size.y = 62
	field.language = locale_code
	field.text_direction = Control.TEXT_DIRECTION_AUTO
	field.layout_direction = Control.LAYOUT_DIRECTION_RTL if locale_code.get_slice("_", 0) in ["fa", "ar", "he", "ur", "ps", "dv", "yi", "ckb"] else Control.LAYOUT_DIRECTION_LTR
	parent.add_child(field)
	return field

func _button(parent: Node, caption: String, action: Callable) -> Button:
	var b := Button.new()
	b.text = caption
	b.pressed.connect(action)
	parent.add_child(b)
	return b

func _queue_search(_value: String) -> void:
	_debounce.start()

func _search() -> void:
	var needle := _query.text.strip_edges().to_lower()
	_hits.clear()
	var current := store.prepare(code, source, base)
	for key in _keys:
		if needle.is_empty() or key.to_lower().contains(needle) or String(source[key]).to_lower().contains(needle) or String(current.merged.get(key, key)).to_lower().contains(needle):
			_hits.append(key)
	_page = 0
	_render_page()

func _render_page() -> void:
	_list.clear()
	_shown.clear()
	var start := _page * PAGE_SIZE
	for i in range(start, mini(start + PAGE_SIZE, _hits.size())):
		var key := _hits[i]
		_shown.append(key)
		var shown := String(base.get(key, key)).replace("\n", " ")
		_list.add_item(shown.left(112))
		_list.set_item_tooltip(_shown.size() - 1, key)
		if key == _selected:
			_list.select(_shown.size() - 1)
	_count.text = "%d matches • %d–%d • locale %s" % [_hits.size(), start + 1 if not _hits.is_empty() else 0, mini(start + PAGE_SIZE, _hits.size()), code]

func _previous() -> void:
	_page = maxi(0, _page - 1)
	_render_page()

func _next() -> void:
	if (_page + 1) * PAGE_SIZE < _hits.size():
		_page += 1
		_render_page()

func _choose(index: int) -> void:
	if index < 0 or index >= _shown.size():
		return
	var key := _shown[index]
	if key == _selected:
		return
	if _dirty:
		_pending_select = key
		_confirm_action("Discard unsaved correction?", func(): _load_selected(_pending_select))
		_render_page()
		return
	_load_selected(key)

func _load_selected(key: String) -> void:
	_selected = key
	_loading = true
	var saved := store.prepare(code, source, base)
	_source.text = String(source.get(key, key))
	_base.text = String(base.get(key, key))
	_entry.text = String(saved.merged.get(key, key))
	_preview.text = _entry.text
	_loading = false
	_dirty = false
	_status.text = "Existing personal correction." if saved.applied.has(key) else "Edit the line, then save."
	if not saved.ok:
		_status.text = saved.reason
	_set_enabled()
	_render_page()

func _changed() -> void:
	if _loading or _selected.is_empty():
		return
	_dirty = true
	_preview.text = _entry.text
	var check := store.validate(_selected, _entry.text)
	_status.text = "Ready to save." if check.ok else check.reason
	_set_enabled()

func _set_enabled() -> void:
	var have := not _selected.is_empty()
	_entry.editable = have
	_save.disabled = not have or not _dirty or not store.validate(_selected, _entry.text).ok
	_reset.disabled = not have

func _apply_result(result: Dictionary, message: String) -> void:
	if not result.ok:
		_status.text = result.reason
		return
	if not _selected.is_empty():
		_load_selected(_selected)
	_status.text = message
	if _refresh.is_valid():
		_refresh.call(code)

func _save_current() -> void:
	if _selected.is_empty() or not _dirty:
		return
	_apply_result(store.save_line(code, source, _selected, _entry.text), "Correction saved. Current locale refresh requested.")

func _confirm_action(message: String, action: Callable) -> void:
	_pending_action = action
	_confirm.dialog_text = message
	_confirm.popup_centered()

func _perform_pending() -> void:
	var action := _pending_action
	_pending_action = Callable()
	if action.is_valid():
		action.call()

func _ask_reset() -> void:
	if _selected.is_empty():
		return
	var key := _selected
	_confirm_action("Remove this personal correction? Base translation stays unchanged.", func():
		_apply_result(store.reset_line(code, key), "Base translation restored."))

func _ask_reset_all() -> void:
	_confirm_action("Remove ALL personal corrections for " + code + "? Other languages and game saves are unchanged.", func():
		_apply_result(store.reset_all(code), "Personal corrections for this locale reset."))

func _ask_close() -> void:
	if _dirty:
		_confirm_action("Discard unsaved correction and close?", queue_free)
	else:
		queue_free()

func _ask_export() -> void:
	_confirm_action("Export corrections for this language? This replaces the previous local export, not your game data.", func():
		var result := store.export_pack(code, source, base)
		_status.text = "Exported %d personal corrections: %s" % [result.count, result.path] if result.ok else result.reason)

func _ask_import() -> void:
	var folder := ProjectSettings.globalize_path(Store.ROOT + "/incoming")
	if DirAccess.make_dir_recursive_absolute(folder) != OK and not DirAccess.dir_exists_absolute(folder):
		_status.text = "Cannot create incoming folder."
		return
	_confirm_action("Import " + code + ".json from " + folder + "? Existing corrections for matching keys will be replaced. Other locales and game saves stay unchanged.", func():
		_apply_result(store.import_pack(code, source), "Correction pack imported; current locale refresh requested."))
