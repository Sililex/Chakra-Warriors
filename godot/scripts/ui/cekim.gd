extends Node
## Çekim tuşu (2026-12-31 kullanıcı: "tüm UI'ı kapatacak bir çekim tuşu, basalım kapansın basalım açılsın; esc ve tab hariç"):
## açıkken bütün arayüz ve dünyadaki işaretler (isimlik, balon, görev ışığı) gizli; Esc / Tab / konuşma ekranı açılınca o ekran görünür.
var acik := false
var _uc := []   # dünyadaki işaretler: [düğüm, eski katman]
var _kat := []  # öteki arayüz katmanları


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = 1000
	set_process(false)


func degistir() -> void:
	acik = not acik
	set_process(acik)
	if acik:
		_topla(get_tree().root)
		get_tree().node_added.connect(_yeni)
	else:
		get_tree().node_added.disconnect(_yeni)
		for e in _uc:
			if is_instance_valid(e[0]):
				e[0].layers = e[1]
		for k in _kat:
			if is_instance_valid(k):
				k.visible = true
		_uc.clear()
		_kat.clear()
		Hud.visible = true


func _process(_dt: float) -> void:
	var ekran: bool = Game.paused or Game.ui_open or Hud.dialog_open()
	Hud.visible = ekran
	for k in _kat:
		if is_instance_valid(k):
			k.visible = false


func _yeni(n: Node) -> void:
	if n is Label3D or n is MeshInstance3D or n is CanvasLayer:
		(func():
			if acik and is_instance_valid(n) and n.is_inside_tree():
				_bak(n)).call_deferred()


func _topla(n: Node) -> void:
	_bak(n)
	for c in n.get_children():
		_topla(c)


func _bak(n: Node) -> void:
	if (n is Label3D and n.billboard != BaseMaterial3D.BILLBOARD_DISABLED) or (n is GeometryInstance3D and n.has_meta("ui_mark")):
		if n.layers != 0:
			_uc.append([n, n.layers])
			n.layers = 0
	elif n is CanvasLayer and n != Hud and n.has_meta("oyun_ui"):   # oynanış sırasında ekranda duran öteki işaretler
		if n.visible:
			_kat.append(n)
