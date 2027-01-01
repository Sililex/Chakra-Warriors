extends Node
## Oyun kolu desteği (DualSense / Xbox). Klavye ve fare atamaları aynen kalır.
## Bir oyuncunun gönderdiği geliştirici paketinden (v0.633.0 üzerine) uyarlandı, 2026-12-29.
var host: Node
var device := -1
var wheel := false
var wheel_toggle_down := false
var auto_lock_target: Node3D
var auto_lock_combat: Node
var auto_lock_tick := 0.0
var l1_action := ""
var wheel_cancelled := false
var wheel_page_down := false
var wheel_page_wait_neutral := false
var selection := -1
var slot_action := ""
var _son_yol: Array[int] = []
var utility := false
var utility_used := false
var utility_ms := 0
var sprint := false
var had_pad_input := false
var menu_confirm_down := false
var menu_horizontal: Dictionary = {}
var menu_triggers := {JOY_AXIS_TRIGGER_LEFT: false, JOY_AXIS_TRIGGER_RIGHT: false}
var held: Dictionary = {}
var triggers := {JOY_AXIS_TRIGGER_LEFT: false, JOY_AXIS_TRIGGER_RIGHT: false}
var wheel_view: Control
var focus_ring: Control
var keyboard_view: Control
var keyboard_edit: Control
var keyboard_row := 1
var keyboard_col := 0
var keyboard_caps := false
var keyboard_accept_ready := false
const KEYBOARD_ROWS := [["1","2","3","4","5","6","7","8","9","0"], ["q","w","e","r","t","y","u","i","o","p"], ["a","s","d","f","g","h","j","k","l"], ["z","x","c","v","b","n","m","-","_"], ["Space","Backspace","Caps","Done"]]
const DEAD := 0.20
const BASE := {JOY_BUTTON_A: "interact", JOY_BUTTON_B: "substitute", JOY_BUTTON_X: "attack", JOY_BUTTON_Y: "charge", JOY_BUTTON_RIGHT_STICK: "lock", JOY_BUTTON_DPAD_UP: "dojutsu", JOY_BUTTON_DPAD_DOWN: "gates", JOY_BUTTON_DPAD_LEFT: "tool_next", JOY_BUTTON_DPAD_RIGHT: "throw"}
const UTIL := {JOY_BUTTON_A: "summon", JOY_BUTTON_B: "lay_low", JOY_BUTTON_X: "weapon_draw", JOY_BUTTON_Y: "wstance", JOY_BUTTON_DPAD_UP: "inventory", JOY_BUTTON_DPAD_RIGHT: "skills", JOY_BUTTON_DPAD_DOWN: "map", JOY_BUTTON_DPAD_LEFT: "notify_log", JOY_BUTTON_LEFT_STICK: "pill_next", JOY_BUTTON_RIGHT_STICK: "omori", JOY_BUTTON_LEFT_SHOULDER: "summon_cmd", JOY_BUTTON_RIGHT_SHOULDER: "summon_special", JOY_BUTTON_START: "track_next"}

class Radial extends Control:
	var owner_pad: Node
	func _draw() -> void:
		var r := clampf(minf(size.x, size.y) * 0.21, 105.0, 210.0)
		var wheel_scale := 0.72
		var anchor := Vector2(maxf(size.x * 0.135, (r + 78.0) * wheel_scale + 10.0), size.y * 0.5)
		draw_set_transform(anchor, 0.0, Vector2.ONE * wheel_scale)
		var center := Vector2.ZERO
		var font := ThemeDB.fallback_font
		draw_circle(center, r + 73.0, Color(0.025, 0.04, 0.07, 0.90))
		draw_circle(center, r - 58.0, Color(0.065, 0.09, 0.13, 0.90))
		var names: Array = owner_pad.slot_names()
		var icons: Array = owner_pad.slot_icons()
		for i in 9:
			var a := float(i) * TAU / 9.0
			var pt := center + Vector2(sin(a), -cos(a)) * r
			var active: bool = i == int(owner_pad.selection)
			draw_circle(pt, 45.0, Color(0.82, 0.49, 0.12, 0.98) if active else Color(0.16, 0.23, 0.32, 0.95))
			var entry: Dictionary = icons[i]
			if not entry.is_empty():
				var tex: Texture2D = LazyFx.g("Icons").tex(entry["icon"])
				var tint: Color = entry["color"]
				var icr := Rect2(pt + Vector2(-21, -32), Vector2(42, 42))
				if tex != null:
					draw_texture_rect(tex, Rect2(icr.position + Vector2(1.5, 2.5), icr.size), false, Color(0, 0, 0, 0.5))
					draw_texture_rect(tex, icr, false, tint.lerp(Color.WHITE, 0.35))
				var cd: float = entry.get("cd", 0.0)
				if cd > 0.0:
					var fraction := clampf(cd / maxf(0.01, float(entry.get("cd_max", cd))), 0.0, 1.0)
					draw_circle(pt, 45.0, Color(0, 0, 0, 0.62))
					draw_arc(pt, 43.0, -PI * 0.5, -PI * 0.5 + TAU * fraction, 32, Color(0.9, 0.85, 0.8, 0.9), 3.0, true)
					var countdown := "%.1f" % cd
					draw_string_outline(font, pt + Vector2(-40, 6), countdown, HORIZONTAL_ALIGNMENT_CENTER, 80, 20, 4, Color.BLACK)
					draw_string(font, pt + Vector2(-40, 6), countdown, HORIZONTAL_ALIGNMENT_CENTER, 80, 20, Color.WHITE)
			draw_string(font, pt + Vector2(-38, -25), str(i+1), HORIZONTAL_ALIGNMENT_LEFT, 30, 13, Color.WHITE)
			draw_string(font, pt + Vector2(-63, 28), String(names[i]).left(18), HORIZONTAL_ALIGNMENT_CENTER, 126, 12, Color.WHITE)
		var L = LazyFx.g("Lang")
		var selected_name: String = L.t("Atmak için sağ çubuğu it") if owner_pad.selection < 0 else String(names[owner_pad.selection])
		draw_string(font, center + Vector2(-170, -8), selected_name.left(34), HORIZONTAL_ALIGNMENT_CENTER, 340, 19, Color.WHITE)
		draw_string(font, center + Vector2(-230, 19), LazyFx.g("Lang").t("RT: Bak | Sağ çubuk: At (basılı tut: büyüt) | RS: Sayfa | RB: Kapat"), HORIZONTAL_ALIGNMENT_CENTER, 460, 12, Color(0.85,0.88,0.93))
		draw_string(font, center + Vector2(-150, 43), owner_pad.wheel_page_label(), HORIZONTAL_ALIGNMENT_CENTER, 300, 15, Color(0.85,0.88,0.93))

class FocusRing extends Control:
	func _draw() -> void:
		var f := get_viewport().gui_get_focus_owner()
		if not is_instance_valid(f) or not f.is_visible_in_tree() or f.is_queued_for_deletion(): return
		var xf := get_global_transform_with_canvas().affine_inverse() * f.get_global_transform_with_canvas()
		var r := Rect2(xf * Vector2.ZERO, (xf * f.size) - (xf * Vector2.ZERO)).abs()
		if r.size.x < 1.0 or r.size.y < 1.0: return
		var p := f.get_parent()
		while p != null:
			if p is ScrollContainer:
				var sx: Transform2D = get_global_transform_with_canvas().affine_inverse() * (p as ScrollContainer).get_global_transform_with_canvas()
				var clip := Rect2(sx * Vector2.ZERO, (sx * p.size) - (sx * Vector2.ZERO)).abs()
				if not clip.encloses(r): return
			p = p.get_parent()
		draw_rect(r.grow(3.0), Color(0.02, 0.02, 0.02, 0.95), false, 7.0, true)
		draw_rect(r.grow(3.0), Color(1.0, 0.88, 0.10, 1.0), false, 4.0, true)
class PadKeyboard extends Control:
	var pad: Node
	func _draw() -> void:
		if not is_instance_valid(pad.keyboard_edit): return
		var font := ThemeDB.fallback_font
		var width := minf(size.x - 40.0, 900.0)
		var center := Vector2(size.x * 0.5, size.y * 0.54)
		var panel := Rect2(center - Vector2(width*0.5, 213), Vector2(width, 426))
		draw_rect(panel, Color(0.025, 0.035, 0.055, 0.97))
		draw_rect(panel, Color(1.0, 0.88, 0.10), false, 3.0)
		var edit = pad.keyboard_edit
		var preview := String(edit.text).right(48)
		if edit is LineEdit and edit.secret: preview = "*".repeat(mini(preview.length(),48))
		draw_string(font, panel.position+Vector2(20,28), LazyFx.g("Lang").t("EKRAN KLAVYESİ"), HORIZONTAL_ALIGNMENT_LEFT,-1,20,Color.WHITE)
		draw_string(font, panel.position+Vector2(20,58), preview if preview != "" else LazyFx.g("Lang").t("Yazı yaz"), HORIZONTAL_ALIGNMENT_LEFT,-1,22,Color(1,0.9,0.35))
		for ri in pad.KEYBOARD_ROWS.size():
			var row: Array = pad.KEYBOARD_ROWS[ri]
			var cell := minf(75.0,(width-24.0)/float(row.size()))
			var left := center.x - cell * row.size()*0.5
			for ci in row.size():
				var box := Rect2(Vector2(left+ci*cell+3,panel.position.y+76+ri*56),Vector2(cell-6,50))
				var on: bool = ri==pad.keyboard_row and ci==pad.keyboard_col
				draw_rect(box, Color(0.30,0.24,0.08) if on else Color(0.15,0.20,0.27))
				draw_rect(box, Color(1,0.88,0.10) if on else Color(0.40,0.45,0.51), false, 3.0 if on else 1.0)
				var key := String(row[ci])
				var label := key.to_upper() if pad.keyboard_caps and key.length()==1 else key
				draw_string(font,box.position+Vector2(0,30),label,HORIZONTAL_ALIGNMENT_CENTER,box.size.x,16,Color.WHITE)
		draw_string(font,panel.position+Vector2(20,398),LazyFx.g("Lang").t("Yön: Gez   A: Yaz   LB: Sil   RB: Büyük harf   B: Bitti"),HORIZONTAL_ALIGNMENT_CENTER,width-40,16,Color.WHITE)

func _open_keyboard(edit: Control) -> void:
	keyboard_edit = edit
	keyboard_row = 1
	keyboard_col = 0
	keyboard_caps = false
	keyboard_accept_ready = false
	if is_instance_valid(keyboard_view):
		keyboard_view.show()
		keyboard_view.queue_redraw()

func _close_keyboard() -> void:
	var previous := keyboard_edit
	keyboard_edit = null
	if is_instance_valid(keyboard_view): keyboard_view.hide()
	if is_instance_valid(previous) and previous.is_visible_in_tree(): previous.grab_focus()

func _keyboard_key(key: String) -> void:
	if not is_instance_valid(keyboard_edit): _close_keyboard(); return
	if key == "Done": _close_keyboard(); return
	if key == "Caps": keyboard_caps = not keyboard_caps; return
	var value := " " if key == "Space" else (key.to_upper() if keyboard_caps else key)
	if keyboard_edit is LineEdit:
		var edit := keyboard_edit as LineEdit
		var text := edit.text
		var lo := edit.caret_column
		var hi := lo
		if edit.has_selection():
			lo = edit.get_selection_from_column()
			hi = edit.get_selection_to_column()
		if key == "Backspace":
			if lo==hi and lo>0: lo -= 1
			value = ""
		var next := text.substr(0,lo) + value + text.substr(hi)
		if edit.max_length > 0 and next.length() > edit.max_length: return
		if next == text: return
		edit.text = next
		edit.deselect()
		edit.caret_column = lo+value.length()
		edit.text_changed.emit(next)
	elif keyboard_edit is TextEdit:
		var edit := keyboard_edit as TextEdit
		if key == "Backspace":
			edit.backspace()
		else:
			edit.insert_text_at_caret(value)
	if is_instance_valid(keyboard_view): keyboard_view.queue_redraw()

func _keyboard_input(e: InputEvent) -> void:
	get_viewport().set_input_as_handled()
	if not e is InputEventJoypadButton: return
	if e.button_index == JOY_BUTTON_A and not e.pressed:
		keyboard_accept_ready = true
		return
	if not e.pressed: return
	match e.button_index:
		JOY_BUTTON_DPAD_UP: keyboard_row = posmod(keyboard_row-1,KEYBOARD_ROWS.size())
		JOY_BUTTON_DPAD_DOWN: keyboard_row = posmod(keyboard_row+1,KEYBOARD_ROWS.size())
		JOY_BUTTON_DPAD_LEFT: keyboard_col = posmod(keyboard_col-1,KEYBOARD_ROWS[keyboard_row].size())
		JOY_BUTTON_DPAD_RIGHT: keyboard_col = posmod(keyboard_col+1,KEYBOARD_ROWS[keyboard_row].size())
		JOY_BUTTON_A:
			if keyboard_accept_ready:
				keyboard_accept_ready = false
				_keyboard_key(String(KEYBOARD_ROWS[keyboard_row][keyboard_col]))
		JOY_BUTTON_B,JOY_BUTTON_START: _close_keyboard(); return
		JOY_BUTTON_LEFT_SHOULDER: _keyboard_key("Backspace")
		JOY_BUTTON_RIGHT_SHOULDER: _keyboard_key("Caps")
	keyboard_col = mini(keyboard_col,KEYBOARD_ROWS[keyboard_row].size()-1)
	if is_instance_valid(keyboard_view): keyboard_view.queue_redraw()
func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_physics_priority = -100
	Input.joy_connection_changed.connect(_connection)
	var layer := CanvasLayer.new()
	layer.layer = 125
	add_child(layer)
	var view := Radial.new()
	view.owner_pad = self
	layer.add_child(view)
	view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	view.hide()
	wheel_view = view
	var ring := FocusRing.new()
	layer.add_child(ring)
	ring.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ring.hide()
	focus_ring = ring
	var keyboard := PadKeyboard.new()
	keyboard.pad = self
	layer.add_child(keyboard)
	keyboard.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	keyboard.mouse_filter = Control.MOUSE_FILTER_IGNORE
	keyboard.hide()
	keyboard_view = keyboard

func _gameplay() -> bool:
	return is_instance_valid(host) and host.get("mode") == "game" and is_instance_valid(host.get("player")) and not Game.paused and not Game.ui_open and not Keys.capturing

func _connection(id: int, connected: bool) -> void:
	if id == device and not connected:
		_reset()
		device = -1

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_WINDOW_FOCUS_OUT:
		_reset()

func _emit_action(action: String, pressed: bool) -> void:
	# Native InputEventAction keeps the normal game action router and gameplay action checks.
	if not InputMap.has_action(action):
		return
	if not pressed and Keys.keyboard_held(action):
		return # do not release a physically held keyboard action
	var ev := InputEventAction.new()
	ev.action = StringName(action)
	ev.pressed = pressed
	ev.strength = 1.0 if pressed else 0.0
	Input.parse_input_event(ev)

func _set_action(action: String, pressed: bool) -> void:
	if bool(held.get(action, false)) == pressed:
		return
	if pressed:
		held[action] = true
		Keys.pad_held[action] = true
	else:
		held.erase(action)
		Keys.pad_held.erase(action)
	_emit_action.call_deferred(action, pressed)

func _pulse(action: String) -> void:
	_emit_action.call_deferred(action, true)
	_pulse_end.call_deferred(action)

func _pulse_end(action: String) -> void:
	await get_tree().process_frame
	_emit_action(action, false)

func _release_all() -> void:
	for action in held.keys():
		_set_action(String(action), false)
	sprint = false
	l1_action = ""

func _reset() -> void:
	wheel_toggle_down = false
	menu_confirm_down = false
	menu_horizontal.clear()
	for a in menu_triggers: menu_triggers[a] = false
	_release_all()
	Keys.pad_move = Vector2.ZERO
	utility = false
	utility_used = false
	_close_wheel(false)
	for a in triggers: triggers[a] = false

func _start_wheel() -> void:
	# Preserve held gameplay actions and sprint when showing the HUD overlay.
	_set_action("lock", false)
	wheel = true
	wheel_page_down = device >= 0 and Input.is_joy_button_pressed(device, JOY_BUTTON_RIGHT_STICK)
	wheel_page_wait_neutral = device >= 0 and _axis(Vector2(Input.get_joy_axis(device, JOY_AXIS_RIGHT_X), Input.get_joy_axis(device, JOY_AXIS_RIGHT_Y))).length() > 0.25
	wheel_cancelled = false
	selection = -1
	if is_instance_valid(wheel_view):
		wheel_view.show()
		wheel_view.queue_redraw()

func _close_wheel(_cast: bool) -> void:
	_clear_auto_lock()
	_yuva_birak()
	# Close only the overlay; a flick already dispatched the action.
	wheel = false
	wheel_page_down = false
	wheel_page_wait_neutral = false
	selection = -1
	if is_instance_valid(wheel_view): wheel_view.hide()
	wheel_cancelled = false

func wheel_page_label() -> String:
	return LazyFx.g("Lang").t("Sayfa %d / %d") % [clampi(int(Game.profile.get("build_i", 0)), 0, preload("res://scripts/core/builds.gd").N - 1)+1, preload("res://scripts/core/builds.gd").N]

func _wheel_page_input(down: bool) -> void:
	if down == wheel_page_down: return
	wheel_page_down = down
	if not down or wheel_cancelled: return
	selection = -1
	wheel_page_wait_neutral = true
	_pulse("build_next")

func _wheel_select_axis(right: Vector2) -> void:
	if not wheel or wheel_cancelled or utility or bool(triggers[JOY_AXIS_TRIGGER_RIGHT]): return
	if wheel_page_wait_neutral:
		if right.length() <= 0.25:
			wheel_page_wait_neutral = false
			_yuva_birak()
		return
	if right.length() >= 0.55:
		var a := atan2(right.x, -right.y)
		selection = posmod(floori((a + PI / 9.0) / (TAU / 9.0)), 9)
		# One native slot action per intentional flick, including empty slots.
		wheel_page_wait_neutral = true
		var slots: Array = Game.profile.get("slots", [])
		if selection < slots.size() and slots[selection] != null and String(slots[selection]) != "":
			slot_action = "slot%d" % (selection + 1)
			_set_action(slot_action, true)

func _yuva_birak() -> void:
	if slot_action != "":
		_set_action(slot_action, false)
		slot_action = ""

func slot_names() -> Array:
	var names: Array = []
	var slots: Array = Game.profile.get("slots", [])
	for i in 9:
		var jid := String(slots[i]) if i < slots.size() and slots[i] != null else ""
		if jid == "":
			names.append(LazyFx.g("Lang").t("Boş"))
		else:
			var data = Data.jutsu.get(jid, {})
			names.append(LazyFx.g("Lang").t(String(data.get("name", jid)).split(" (")[0]))
	return names

## Same element icon and tint as Hud._draw_slot; never cache a stale slot assignment.
func slot_icons() -> Array:
	var result: Array = []
	var slots: Array = Game.profile.get("slots", [])
	var ui = LazyFx.g("UI")
	var pl = host.get("player") if is_instance_valid(host) else null
	var comb = pl.get("combat") if is_instance_valid(pl) else null
	for i in 9:
		var jid := String(slots[i]) if i < slots.size() and slots[i] != null else ""
		if jid == "":
			result.append({})
			continue
		var j: Dictionary = Data.jutsu.get(jid, {})
		var el := String(j.get("element", ""))
		var cd: float = 0.0
		if is_instance_valid(pl):
			cd = LazyFx.g("SpecialSlots").cooldown(pl, jid) if j.has("virtual") else (float(comb.cooldowns.get(jid, 0.0)) if is_instance_valid(comb) else 0.0)
		var mx: float = maxf(cd, float(comb.cd_max.get(jid, 0.0)) if is_instance_valid(comb) and not j.has("virtual") else 0.0)
		if cd > 0.0: mx = maxf(mx, Combat.jutsu_cd(j))
		result.append({"icon": ui.jutsu_icon(j), "color": ui.ELEMENT_COLORS.get(el, ui.ELEMENT_COLORS[""]), "cd": maxf(0.0, cd), "cd_max": mx})
	return result

func _axis(v: Vector2) -> Vector2:
	var mag := v.length()
	if mag <= DEAD: return Vector2.ZERO
	return v.normalized() * clampf((mag-DEAD)/(1.0-DEAD), 0.0, 1.0)

func _rotate_creator_preview(horizontal: float, dt: float) -> void:
	if not is_instance_valid(host) or host.get("mode") != "creator" or is_instance_valid(keyboard_edit): return
	var model = host.get("preview")
	if not is_instance_valid(model): return
	host.preview_yaw += horizontal*2.2*dt
	model.rotation.y = PI + host.preview_yaw
func _clear_auto_lock() -> void:
	if is_instance_valid(auto_lock_combat) and is_instance_valid(auto_lock_target) and auto_lock_combat.get("lock_target") == auto_lock_target:
		auto_lock_combat.set("lock_target", null)
	auto_lock_target = null
	auto_lock_combat = null
	auto_lock_tick = 0.0

func _live_lock_target(pl: Node3D, target: Node3D) -> bool:
	return is_instance_valid(target) and not target.is_queued_for_deletion() and target.has_method("is_dead") and not bool(target.call("is_dead")) and pl.global_position.distance_squared_to(target.global_position) <= 1600.0 and Combat.hostile(pl, target)

func _update_auto_lock(pl: Node3D, dt: float) -> void:
	if not wheel:
		if is_instance_valid(auto_lock_combat): _clear_auto_lock()
		return
	auto_lock_tick -= dt
	if auto_lock_tick > 0.0: return
	auto_lock_tick = 0.25
	var comb = pl.get("combat")
	if not is_instance_valid(comb) or not pl.has_method("in_fight") or not bool(pl.call("in_fight")):
		_clear_auto_lock()
		auto_lock_tick = 0.25
		return
	if auto_lock_combat != comb:
		_clear_auto_lock()
		auto_lock_tick = 0.25
	var current: Node3D = comb.get("lock_target")
	if _live_lock_target(pl, current): return
	var nearest: Node3D = Combat.nearest_enemy(pl, 35.0)
	comb.set("lock_target", nearest)
	auto_lock_combat = comb
	auto_lock_target = nearest

func _target_in_camera(pl: Node3D, camera: Camera3D, target: Node3D) -> bool:
	if not is_instance_valid(camera) or not is_instance_valid(target): return false
	var delta: Vector3 = target.global_position - pl.global_position
	var flat := Vector3(delta.x, 0.0, delta.z)
	# An enemy behind the player's view cannot force a turn, even if between player and camera.
	if flat.length_squared() > 0.01 and (Basis(Vector3.UP, deg_to_rad(float(pl.get("yaw")))) * Vector3.FORWARD).dot(flat.normalized()) < 0.0: return false
	var point := target.global_position + Vector3.UP * 1.15
	return not camera.is_position_behind(point) and camera.is_position_in_frustum(point)

func _follow_lock_camera(pl: Node3D, dt: float, manual: bool) -> void:
	if manual or utility or not Game.mouse_cap: return
	var comb = pl.get("combat")
	if not is_instance_valid(comb): return
	var target: Node3D = comb.get("lock_target")
	if not is_instance_valid(target) or not target.has_method("is_dead") or bool(target.call("is_dead")): return
	var camera: Camera3D = pl.get("cam")
	if not _target_in_camera(pl, camera, target): return
	var delta := target.global_position - pl.global_position
	if Vector2(delta.x, delta.z).length_squared() < 0.01: return
	var desired := atan2(-delta.x, -delta.z)
	var current := deg_to_rad(float(pl.get("yaw")))
	var diff := angle_difference(current, desired)
	# A bounded turn rate and exponential smoothing, no camera snaps.
	var turn := clampf(diff * minf(1.0, dt * 7.0), -deg_to_rad(110.0) * dt, deg_to_rad(110.0) * dt)
	pl.set("yaw", rad_to_deg(current + turn))

func _process(dt: float) -> void:
	if is_instance_valid(focus_ring):
		focus_ring.visible = had_pad_input and not _gameplay() and not is_instance_valid(keyboard_edit)
		if focus_ring.visible: focus_ring.queue_redraw()
	if not _gameplay() or device < 0:
		if device >= 0 and is_instance_valid(host) and host.get("mode")=="creator":
			_rotate_creator_preview(_axis(Vector2(Input.get_joy_axis(device,JOY_AXIS_RIGHT_X),0)).x,dt)
		if not held.is_empty() or wheel or utility: _reset()
		Keys.pad_move = Vector2.ZERO
		if had_pad_input and device >= 0: _focus_first()
		return
	var left := _axis(Vector2(Input.get_joy_axis(device, JOY_AXIS_LEFT_X), -Input.get_joy_axis(device, JOY_AXIS_LEFT_Y)))
	Keys.pad_move = left
	var right := _axis(Vector2(Input.get_joy_axis(device, JOY_AXIS_RIGHT_X), Input.get_joy_axis(device, JOY_AXIS_RIGHT_Y)))
	var lock_player: Node3D = host.get("player")
	_update_auto_lock(lock_player, dt)
	var manual_look: bool = utility or (wheel and bool(triggers[JOY_AXIS_TRIGGER_RIGHT])) or (not wheel and right.length() > 0.0)
	if had_pad_input: _follow_lock_camera(lock_player, dt, manual_look)
	if wheel and is_instance_valid(wheel_view): wheel_view.queue_redraw()
	if wheel and not utility and not bool(triggers[JOY_AXIS_TRIGGER_RIGHT]):
		_wheel_select_axis(right)
	elif not utility and Game.mouse_cap and right.length() > 0.0:
		var pl = host.get("player")
		var turn := right * right.length()
		pl.yaw -= turn.x * 200.0 * dt
		pl.pitch = clampf(float(pl.pitch) - turn.y * 140.0 * dt * (-1.0 if Game.settings.get("invert_y", false) else 1.0), -70.0, 60.0)

func _oklar(n: Node, mod: int) -> void:
	if n is BaseButton and n.has_meta("cw_carousel_arrow"):
		n.focus_mode = mod
		if mod == Control.FOCUS_NONE and n.has_focus():
			n.release_focus()
	for c in n.get_children():
		_oklar(c, mod)

func _focus_first() -> void:
	if not is_instance_valid(Hud.dialog_layer): return
	_oklar(Hud.dialog_layer, Control.FOCUS_ALL)
	var f := get_viewport().gui_get_focus_owner()
	var root := _menu_root()
	if is_instance_valid(f) and f.is_visible_in_tree() and not f.is_queued_for_deletion():
		if root != null and root.is_ancestor_of(f):   # seçimin yeri: pencere yeniden çizilince oraya dönülür
			_son_yol.clear()
			var n: Node = f
			while n != root:
				_son_yol.push_front(n.get_index())
				n = n.get_parent()
		return
	if root != null and not _son_yol.is_empty():
		var n2: Node = root
		for i in _son_yol:
			if i >= n2.get_child_count():
				n2 = null
				break
			n2 = n2.get_child(i)
		if n2 is Control and n2.focus_mode != Control.FOCUS_NONE and n2.is_visible_in_tree() and (not n2 is BaseButton or not n2.disabled):
			n2.grab_focus()
			return
	var children = Hud.dialog_layer.get_children()
	for i in range(children.size()-1, -1, -1):
		var first = _first_focus(children[i])
		if first != null:
			first.grab_focus()
			return

func _first_focus(n: Node) -> Control:
	if n.is_queued_for_deletion() or (n is Control and not n.is_visible_in_tree()): return null
	if n is Control and n.focus_mode != Control.FOCUS_NONE and (not n is BaseButton or not n.disabled): return n
	for c in n.get_children():
		var got := _first_focus(c)
		if got != null: return got
	return null

func _find_back(n: Node) -> BaseButton:
	if n.is_queued_for_deletion() or (n is Control and not n.is_visible_in_tree()): return null
	if n is Button and not n.disabled and (n.is_in_group("cw_controller_back") or n.text.strip_edges().to_lower() in ["back", "geri", "vazgeç"] or n.tooltip_text.to_lower() in ["close [esc]", "kapat [esc]"]): return n
	for c in n.get_children():
		var got := _find_back(c)
		if got != null: return got
	return null

func _activate_menu_button(b: BaseButton) -> void:
	if not is_instance_valid(b) or b.disabled or not b.is_visible_in_tree(): return
	if b is OptionButton:
		b.show_popup()
		return
	if b is MenuButton:
		b.show_popup()
		return
	if b.toggle_mode:
		if not (b.button_group != null and b.button_pressed and not b.button_group.allow_unpress):
			b.button_pressed = not b.button_pressed
	b.pressed.emit()
func _menu_root() -> Control:
	if not is_instance_valid(Hud.dialog_layer): return null
	var children := Hud.dialog_layer.get_children()
	for i in range(children.size()-1, -1, -1):
		var c = children[i]
		if c is Control and not c.is_queued_for_deletion() and c.is_visible_in_tree(): return c
	return null

func _tagged(n: Node, key: String, value: Variant) -> Control:
	if n.is_queued_for_deletion() or (n is Control and not n.is_visible_in_tree()): return null
	if n is Control and n.has_meta(key) and n.get_meta(key) == value: return n
	for c in n.get_children():
		var found := _tagged(c, key, value)
		if found != null: return found
	return null

func _focus_items(n: Node, items: Array[Control]) -> void:
	if n.is_queued_for_deletion() or (n is Control and not n.is_visible_in_tree()): return
	if n is Control and n.focus_mode != Control.FOCUS_NONE and (not n is BaseButton or not n.disabled): items.append(n)
	for c in n.get_children(): _focus_items(c, items)

func _menu_shoulder(dir: int, trigger: bool) -> void:
	var root := _menu_root()
	if root == null: return
	if root.has_meta("creator") and root.has_meta("cw_creator_tab"):
		if not trigger:
			var tab := posmod(int(root.get_meta("cw_creator_tab")) + dir, int(root.get_meta("cw_creator_tab_count", 3)))
			var b := _tagged(root, "cw_creator_tab_button", tab)
			if b is BaseButton:
				_activate_menu_button(b)
			return
		var target := _tagged(root, "cw_controller_section", "start" if dir > 0 else "body")
		if target != null:
			var f := target if target.focus_mode != Control.FOCUS_NONE else _first_focus(target)
			if f != null:
				if dir>0 and f==get_viewport().gui_get_focus_owner() and f is BaseButton and not f.disabled:
					_activate_menu_button(f)
				else:
					f.grab_focus()
		return
	var items: Array[Control] = []
	_focus_items(root, items)
	if items.is_empty(): return
	var focused := get_viewport().gui_get_focus_owner()
	var idx := items.find(focused)
	var next := (items.size()-1 if dir > 0 else 0) if trigger else posmod(idx+dir if idx >= 0 else (0 if dir > 0 else items.size()-1), items.size())
	items[next].grab_focus()
func _carousel_side(dir: int) -> bool:
	var focused := get_viewport().gui_get_focus_owner()
	if not is_instance_valid(focused) or not focused.has_meta("cw_carousel_arrow"): return false
	var pair: Array[Control] = []
	for child in focused.get_parent().get_children():
		if child is BaseButton and child.has_meta("cw_carousel_arrow") and not child.disabled and child.is_visible_in_tree():
			pair.append(child)
	if pair.size() != 2: return false
	var target := pair[0] if dir < 0 else pair[1]
	target.grab_focus()
	_activate_menu_button.call_deferred(target)
	return true
func _menu_back() -> void:
	if Game.paused or Game.ui_open or Menus.settings_open() or Keys.capturing:
		_pulse("pause")
		return
	if is_instance_valid(Hud.dialog_layer):
		var ch = Hud.dialog_layer.get_children()
		for i in range(ch.size()-1, -1, -1):
			var b := _find_back(ch[i])
			if b != null:
				b.pressed.emit()
				return
	if is_instance_valid(host) and host.get("mode") == "creator" and host.has_method("back_to_menu"):
		host.call("back_to_menu")

func _input(e: InputEvent) -> void:
	if e is InputEventKey or e is InputEventMouseButton or e is InputEventMouseMotion:
		if had_pad_input and is_instance_valid(Hud.dialog_layer): _oklar(Hud.dialog_layer, Control.FOCUS_NONE)
		had_pad_input = false
		return
	if not (e is InputEventJoypadButton or e is InputEventJoypadMotion): return
	var kasitli: bool = (e is InputEventJoypadButton and e.pressed) or (e is InputEventJoypadMotion and absf(e.axis_value) > 0.6)
	if device < 0 or (e.device != device and kasitli):
		if not kasitli: return
		if device >= 0: _reset()
		device = e.device
	if e.device != device: return
	if kasitli: had_pad_input = true
	if is_instance_valid(keyboard_edit):
		_keyboard_input(e)
		return
	# Gambling table owns its separate CanvasLayer and native controller actions.
	if Game.ui_open and is_instance_valid(Interiors.inst) and Interiors.inst.inside == "gamble" and not Hud.dialog_open():
		var gambling = LazyFx.g("Gamble").cur
		if is_instance_valid(gambling) and gambling.has_method("cw_controller_input"):
			gambling.cw_controller_input(e)
			get_viewport().set_input_as_handled()
			return
	if not _gameplay():
		if e is InputEventJoypadMotion and e.axis in menu_triggers:
			var down: bool = e.axis_value > (0.4 if menu_triggers[e.axis] else 0.55)
			if down != bool(menu_triggers[e.axis]):
				menu_triggers[e.axis] = down
				if down: _menu_shoulder.call_deferred(-1 if e.axis == JOY_AXIS_TRIGGER_LEFT else 1, true)
			get_viewport().set_input_as_handled()
			return
		if e is InputEventJoypadButton:
			if e.button_index == JOY_BUTTON_RIGHT_SHOULDER and not e.pressed:
				wheel_toggle_down = false
			if e.button_index in [JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER] and not Menus.settings_open():
				get_viewport().set_input_as_handled()
				if e.pressed: _menu_shoulder.call_deferred(-1 if e.button_index == JOY_BUTTON_LEFT_SHOULDER else 1, false)
				return
			if e.button_index in [JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_RIGHT]:
				if not e.pressed and menu_horizontal.has(e.button_index):
					menu_horizontal.erase(e.button_index)
					get_viewport().set_input_as_handled()
					return
				if e.pressed:
					if menu_horizontal.has(e.button_index):
						get_viewport().set_input_as_handled()
						return
					if _carousel_side(-1 if e.button_index == JOY_BUTTON_DPAD_LEFT else 1):
						menu_horizontal[e.button_index] = true
						get_viewport().set_input_as_handled()
						return
			if e.button_index == JOY_BUTTON_A:
				if e.pressed:
					_focus_first()
					var focused := get_viewport().gui_get_focus_owner()
					if (focused is LineEdit and focused.editable) or (focused is TextEdit and focused.editable):
						get_viewport().set_input_as_handled()
						_open_keyboard(focused)
						return
					if focused is BaseButton and not focused.disabled and focused.is_visible_in_tree():
						get_viewport().set_input_as_handled()
						if not menu_confirm_down:
							menu_confirm_down = true
							_activate_menu_button.call_deferred(focused)
						return
				elif menu_confirm_down:
					menu_confirm_down = false
					get_viewport().set_input_as_handled()
					return
			if e.pressed and e.button_index in [JOY_BUTTON_B, JOY_BUTTON_START]:
				get_viewport().set_input_as_handled()
				_menu_back.call_deferred()
			elif e.pressed:
				_focus_first()
		return # standard D-pad/Cross/shoulder menu handling remains native
	if e is InputEventJoypadMotion:
		if e.axis not in triggers: return
		var pressed: bool = e.axis_value > (0.4 if triggers[e.axis] else 0.55)
		if pressed == bool(triggers[e.axis]): return
		triggers[e.axis] = pressed
		get_viewport().set_input_as_handled()
		if utility:
			if pressed: utility_used = true; _pulse("salve" if e.axis == JOY_AXIS_TRIGGER_LEFT else "pill")
			return
		if e.axis == JOY_AXIS_TRIGGER_RIGHT:
			# Attack lives on Square; R2 is temporary camera look with the wheel open.
			if wheel: wheel_page_wait_neutral = true
			return
		_set_action("guard", pressed)
		return
	var b: int = e.button_index
	var down: bool = e.pressed
	get_viewport().set_input_as_handled()
	if b in [JOY_BUTTON_TOUCHPAD, JOY_BUTTON_BACK]:
		if down and not utility:
			_release_all(); utility = true; utility_used = false; utility_ms = Time.get_ticks_msec()
			if wheel: wheel_page_wait_neutral = true
		elif not down and utility:
			utility = false
			if wheel: wheel_page_wait_neutral = true
			if not utility_used and Time.get_ticks_msec() - utility_ms < 350: _pulse("map")
		return
	if utility:
		if down and b in UTIL: utility_used = true; _pulse(String(UTIL[b]))
		return
	if b == JOY_BUTTON_RIGHT_SHOULDER:
		if down != wheel_toggle_down:
			wheel_toggle_down = down
			if down:
				if wheel: _close_wheel(false)
				else: _start_wheel()
		return
	if wheel and b == JOY_BUTTON_RIGHT_STICK:
		# R3 alone pages the wheel; all other buttons retain gameplay actions.
		_wheel_page_input(down)
		return
	if b == JOY_BUTTON_START and down: _pulse("pause"); return
	if b == JOY_BUTTON_LEFT_STICK:
		if down: sprint = not sprint; _set_action("dash", sprint)
		return
	if b == JOY_BUTTON_LEFT_SHOULDER:
		if down and l1_action == "":
			var pl = host.get("player") if is_instance_valid(host) else null
			l1_action = "jump" if is_instance_valid(pl) and pl.has_method("in_fight") and bool(pl.call("in_fight")) else "leap"
			_set_action(l1_action, true)
		elif not down and l1_action != "":
			_set_action(l1_action, false)
			l1_action = ""
		return
	if b in BASE: _set_action(String(BASE[b]), down)
