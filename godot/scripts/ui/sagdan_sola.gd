extends RefCounted
## Sağdan sola yazılan diller (Farsça, 2026-12-31): ekran düzeni aynı kalır; yalnız yazının kendi yönü ilk harfinden bulunur
## (karışık Farsça / Latin satırda noktalama ve sayılar doğru yerde) ve paragraflar sağa yaslanır.
const DILLER := ["fa", "ar", "he", "ur"]
static var acik := false


static func ayarla(kod: String) -> void:
	var on := kod in DILLER
	var ag := Engine.get_main_loop() as SceneTree
	if ag == null or on == acik:
		return
	acik = on
	if on:
		ag.node_added.connect(_yeni)
	else:
		ag.node_added.disconnect(_yeni)
	_gez(ag.root)


static func _gez(n: Node) -> void:
	_bak(n)
	for c in n.get_children(true):
		_gez(c)


static func _yeni(n: Node) -> void:
	if n is Control:
		_bak.call_deferred(n)   # yazı ve hizası eklendikten sonra verilebiliyor


static func _bak(n) -> void:
	if not is_instance_valid(n) or not (n is Label or n is Button or n is RichTextLabel or n is LineEdit or n is TextEdit):
		return
	if acik:
		if n.text_direction != Control.TEXT_DIRECTION_INHERITED:
			return
		n.text_direction = Control.TEXT_DIRECTION_AUTO
		n.set_meta("_sagdan", 1)
		if (n is RichTextLabel or (n is Label and n.autowrap_mode != TextServer.AUTOWRAP_OFF)) and n.horizontal_alignment == HORIZONTAL_ALIGNMENT_LEFT:
			n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			n.set_meta("_sagdan", 2)
	elif n.has_meta("_sagdan"):
		n.text_direction = Control.TEXT_DIRECTION_INHERITED
		if int(n.get_meta("_sagdan")) == 2:
			n.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		n.remove_meta("_sagdan")
