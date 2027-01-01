extends Control
## Dans şeridi (köy şenliği): davul vuruşları sağdan akar, halkaya geldiği an o yöne basılır. Çizim kodda, ölçü 1080p.
const YON := ["left", "right", "forward", "back"]
const ACI := {"left": PI, "right": 0.0, "forward": -PI * 0.5, "back": PI * 0.5}
const RENK := {"left": Color(0.98, 0.62, 0.3), "right": Color(0.98, 0.62, 0.3), "forward": Color(0.95, 0.88, 0.62), "back": Color(0.62, 0.85, 0.98)}
const ARA := 150.0          # iki vuruş arası (px)
var nota: Array = []        # [yön, vuruş no, sonuç -1 / 0..1]
var simdi := 0.0            # şu anki vuruş (kesirli)
var yazi := ""
var yazi_renk := Color.WHITE
var yazi_t := 0.0
var _font: Font


static func ac() -> Control:
	var l := CanvasLayer.new()
	l.set_meta("oyun_ui", true)
	l.layer = 12
	var s: Control = load("res://scripts/ui/ritim_serit.gd").new()
	l.add_child(s)
	Game.get_tree().root.add_child(l)
	return s


func kapat() -> void:
	get_parent().queue_free()


func _ready() -> void:
	_font = LazyFx.g("UI").font(true)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	anchor_left = 0.5
	anchor_right = 0.5
	anchor_top = 1.0
	anchor_bottom = 1.0
	offset_left = -380.0
	offset_right = 380.0
	offset_top = -270.0
	offset_bottom = -140.0


func soyle(t: String, c: Color) -> void:
	yazi = LazyFx.g("Lang").t(t)
	yazi_renk = c
	yazi_t = 0.6


func _process(dt: float) -> void:
	yazi_t = maxf(0.0, yazi_t - dt)
	queue_redraw()


func _ok(p: Vector2, r: float, yon: String, c: Color) -> void:
	var a: float = ACI[yon]
	var d := Vector2(cos(a), sin(a))
	var n := d.orthogonal()
	draw_colored_polygon(PackedVector2Array([p + d * r, p - d * r * 0.35 + n * r * 0.85, p - d * r * 0.05, p - d * r * 0.35 - n * r * 0.85]), c)


func _draw() -> void:
	var w := size.x
	var y := 78.0
	var hx := 120.0
	draw_style_box(_kutu(), Rect2(0, y - 42, w, 84))
	draw_line(Vector2(20, y), Vector2(w - 20, y), Color(1, 1, 1, 0.12), 2.0)
	var vur := 1.0 - fposmod(simdi, 1.0)   # davulla atan halka
	draw_circle(Vector2(hx, y), 35.0, Color(0.96, 0.55, 0.2, 0.10 + 0.25 * vur * vur * vur))
	draw_arc(Vector2(hx, y), 33.0 + 4.0 * vur * vur * vur, 0, TAU, 48, Color(0.98, 0.74, 0.4), 3.0, true)
	for e in nota:
		var x := hx + (float(e[1]) - simdi) * ARA
		if x < 30.0 or x > w - 30.0:
			continue
		var c: Color = RENK[e[0]]
		var s := 1.0
		if float(e[2]) >= 0.0:
			c = Color(0.6, 1.0, 0.6) if float(e[2]) > 0.0 else Color(0.85, 0.35, 0.3)
			c.a = clampf(1.0 - (simdi - float(e[1])) * 1.6, 0.0, 1.0)
			s = 1.0 + (0.35 * (1.0 - c.a) if float(e[2]) > 0.0 else 0.0)
		c.a *= clampf((w - 30.0 - x) / 60.0, 0.0, 1.0)
		draw_circle(Vector2(x, y), 25.0 * s, Color(0.09, 0.08, 0.09, 0.9 * c.a))
		draw_arc(Vector2(x, y), 25.0 * s, 0, TAU, 36, c, 2.0, true)
		_ok(Vector2(x, y), 14.0 * s, String(e[0]), c)
	if yazi_t > 0.0:
		draw_string_outline(_font, Vector2(hx - 100, 22), yazi, HORIZONTAL_ALIGNMENT_CENTER, 200, 24, 8, Color(0.05, 0.04, 0.04, yazi_t / 0.6))
		draw_string(_font, Vector2(hx - 100, 22), yazi, HORIZONTAL_ALIGNMENT_CENTER, 200, 24, Color(yazi_renk, yazi_t / 0.6))


static var _kt: StyleBoxFlat
static func _kutu() -> StyleBoxFlat:
	if _kt == null:
		_kt = StyleBoxFlat.new()
		_kt.bg_color = Color(0.07, 0.06, 0.07, 0.72)
		_kt.set_corner_radius_all(42)
		_kt.border_color = Color(0.95, 0.55, 0.2, 0.45)
		_kt.set_border_width_all(2)
	return _kt
