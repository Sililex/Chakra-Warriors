class_name VitalsUI
extends Control
## Sol üst oyuncu paneli (2026-12-24 kullanıcı: "çok büyük, ekranı kaplıyor, güzel bir arayüz yap"): küçük portre, tek satır ad + rütbe, ince
## can / chakra / stamina çubukları, altta Ryō ve kawarimi hakları. Çerçeve, kâğıt, fırça yok. Hud her karede set_state çağırır; yalnız görünür
## değer değişince yeniden çizilir.

const W := 372.0
const H := 88.0
const C := Vector2(38, 40)      # portre merkezi
const PR := 29.0
const BX := 78.0                # çubukların sol kenarı
const BW := 214.0
const HP_R := Rect2(BX, 27, BW, 10)
const CK_R := Rect2(BX, 41, BW, 7)
const ST_R := Rect2(BX, 52, BW, 4)
const XP_R := Rect2(BX, 60, BW, 2)
const KR_R := Rect2(BX, 66, BW, 4)
const ST_COL := Color(1.0, 0.66, 0.22)
const FILL_SHADER := """shader_type canvas_item;
uniform vec4 col : source_color = vec4(0.3, 0.9, 0.4, 1.0);
uniform vec4 trail_col : source_color = vec4(1.0, 0.92, 0.75, 1.0);
uniform float frac = 1.0;
uniform float trail = 0.0;
uniform vec2 sz = vec2(214.0, 10.0);

float kutu(vec2 p, vec2 b, float r) {
	vec2 q = abs(p - b * 0.5) - b * 0.5 + r;
	return length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0) - r;
}

void fragment() {
	vec2 p = UV * sz;
	float r = sz.y * 0.5;
	float aa = max(fwidth(p.y), 0.001);
	vec4 o = vec4(0.02, 0.025, 0.04, 0.62);
	if (trail > frac + 0.002) {
		o = mix(o, vec4(trail_col.rgb, 0.9), smoothstep(aa, 0.0, kutu(p, vec2(max(sz.x * trail, sz.y), sz.y), r)));
	}
	if (frac > 0.003) {
		vec3 c = col.rgb * mix(1.16, 0.84, smoothstep(0.2, 0.9, UV.y));
		o = mix(o, vec4(c, 1.0), smoothstep(aa, 0.0, kutu(p, vec2(max(sz.x * frac, sz.y), sz.y), r)));
	}
	o.a *= smoothstep(aa * 0.5, -aa * 0.5, kutu(p, sz, r));
	COLOR = o;
}
"""

var st: Dictionary = {}
var _hash := 0       # hareketli katman (çubuk dolgusu, sayılar)
var _hash_s := 0     # sabit katman (portre, ad): nadiren yeniden çizilir
var dyn: Control
var _fills := {}     # hp / ck / st / xp / kr -> ColorRect
static var _fill_shader: Shader
var portrait_tex: Texture2D = null
var el_col: Color = LazyFx.g("UI").GOLD


func _init() -> void:
	custom_minimum_size = Vector2(W, H)
	size = Vector2(W, H)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	if _fill_shader == null:
		_fill_shader = Shader.new()
		_fill_shader.code = Game.sh(FILL_SHADER)
	for kv in [["hp", HP_R], ["ck", CK_R], ["st", ST_R], ["xp", XP_R], ["kr", KR_R]]:
		var cr := ColorRect.new()
		var rr: Rect2 = kv[1]
		cr.position = rr.position
		cr.size = rr.size
		cr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var sm := ShaderMaterial.new()
		sm.shader = _fill_shader
		sm.set_shader_parameter("sz", rr.size)
		cr.material = sm
		add_child(cr)
		_fills[kv[0]] = cr
	dyn = Control.new()
	dyn.size = Vector2(W, H)
	dyn.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dyn.draw.connect(_draw_dyn)
	add_child(dyn)


## d: name, rank_txt, hp, hp_max, hp_col, trail, ck, ck_max, sta, sta_max, xp (0..1), ryo, subs, rk, clan (Dictionary: label, v, max, col; boş = yok)
func set_state(d: Dictionary) -> void:
	var q := {
		"name": d["name"], "rank_txt": d["rank_txt"],
		"hp": int(d["hp"]), "hp_max": int(d["hp_max"]), "hpf": int(clampf(d["hp"] / maxf(1.0, d["hp_max"]), 0.0, 1.0) * 400.0),
		"hp_col": d["hp_col"], "trail": int(clampf(d["trail"] / maxf(1.0, d["hp_max"]), 0.0, 1.0) * 400.0),
		"ck": int(d["ck"]), "ck_max": int(d["ck_max"]), "ckf": int(clampf(d["ck"] / maxf(1.0, d["ck_max"]), 0.0, 1.0) * 400.0),
		"staf": int(clampf(d["sta"] / maxf(1.0, d["sta_max"]), 0.0, 1.0) * 400.0),
		"xp": int(clampf(d["xp"], 0.0, 1.0) * 300.0), "ryo": int(d["ryo"]), "subs": int(d["subs"]), "rk": int(d["rk"]),
		"clan": {} if d["clan"].is_empty() else {"l": d["clan"]["label"], "v": int(d["clan"]["v"]), "m": int(d["clan"]["max"]),
			"f": int(clampf(d["clan"]["v"] / maxf(0.001, d["clan"]["max"]), 0.0, 1.0) * 300.0), "c": d["clan"]["col"]},
	}
	var cl: Dictionary = q["clan"]
	var hs := [q["name"], q["rank_txt"], q["rk"], cl.is_empty(), cl.get("c", Color.BLACK), el_col].hash()
	var h := q.hash()
	if h == _hash and hs == _hash_s:
		return
	st = q
	if hs != _hash_s:
		_hash_s = hs
		queue_redraw()
	if h != _hash:
		_hash = h
		dyn.queue_redraw()
		_fill("hp", q["hpf"] / 400.0, q["hp_col"], q["trail"] / 400.0)
		_fill("ck", q["ckf"] / 400.0, Color(0.27, 0.62, 1.0))
		_fill("st", q["staf"] / 400.0, ST_COL)
		_fill("xp", q["xp"] / 300.0, Color(0.95, 0.86, 0.62))
		_fills["kr"].visible = not cl.is_empty()
		if not cl.is_empty():
			_fill("kr", cl["f"] / 300.0, cl["c"])


func _fill(key: String, frac: float, col: Color, trail := 0.0) -> void:
	var m := (_fills[key] as ColorRect).material as ShaderMaterial
	m.set_shader_parameter("frac", frac)
	m.set_shader_parameter("trail", trail)
	m.set_shader_parameter("col", col)


func _t(c: Control, f: Font, p: Vector2, s: String, fs: int, col: Color) -> void:
	c.draw_string_outline(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 4, Color(0.01, 0.015, 0.03, 0.6))
	c.draw_string(f, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)


static func _num(n: int) -> String:
	var s := str(absi(n))
	var out := ""
	for i in s.length():
		if i > 0 and (s.length() - i) % 3 == 0:
			out += "."
		out += s[i]
	return ("-" if n < 0 else "") + out


## Sabit katman: portre, ad, rütbe
func _draw() -> void:
	if st.is_empty():
		return
	var ui = LazyFx.g("UI")
	draw_circle(C, PR + 3.0, Color(0.02, 0.025, 0.04, 0.6), true, -1.0, true)
	draw_circle(C, PR, el_col.darkened(0.7), true, -1.0, true)
	if portrait_tex:
		draw_texture_rect(portrait_tex, Rect2(C - Vector2.ONE * PR, Vector2.ONE * PR * 2.0), false)
	else:
		var b := String(st["name"]).substr(0, 1).to_upper()
		var bw: float = ui.font(true).get_string_size(b, HORIZONTAL_ALIGNMENT_LEFT, -1, 28).x
		draw_string(ui.font(true), C + Vector2(-bw * 0.5, 10), b, HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Color.WHITE)
	draw_arc(C, PR - 0.5, 0.0, TAU, 72, el_col, 2.0, true)
	var hr := (PR + 1.5) * 128.0 / 116.0   # çelik halka (alın bandı metali)
	draw_texture_rect(ui._t("halka"), Rect2(C - Vector2.ONE * hr, Vector2.ONE * hr * 2.0), false)
	var rf: Font = ui.font(false)
	var rt := String(st["rank_txt"])
	var rw := rf.get_string_size(rt, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
	var nm := String(st["name"])
	var fs := 18
	while fs > 13 and ui.font(true).get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > maxf(BW - rw - 10.0, BW * 0.5):
		fs -= 1
	_t(self, ui.font(true), Vector2(BX + 1, 20), nm, fs, Color.WHITE)
	# uzun rütbe (kaçak, ANBU...) adın üstüne binmez: sığmazsa adın sağından başlar, çubukların ötesine uzar
	var nw: float = ui.font(true).get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	_t(self, rf, Vector2(maxf(BX + BW - rw, BX + 1.0 + nw + 10.0), 20), rt, 12, Color(0.8, 0.84, 0.92))


## Hareketli katman: değerler, klan kaynağı, Ryō, kawarimi hakları
func _draw_dyn() -> void:
	if st.is_empty():
		return
	var ui = LazyFx.g("UI")
	var x := BX + BW + 8.0
	_t(dyn, ui.font(true), Vector2(x, 36), "%s" % _num(st["hp"]), 14, (st["hp_col"] as Color).lerp(Color.WHITE, 0.65))
	_t(dyn, ui.font(true), Vector2(x, 49), "%s" % _num(st["ck"]), 12, Color(0.72, 0.86, 1.0))
	var cl: Dictionary = st["clan"]
	var y := 80.0
	if not cl.is_empty():
		var lt := String(cl["l"])
		if cl["m"] > 1:
			lt += " %d/%d" % [cl["v"], cl["m"]]
		_t(dyn, ui.font(false), Vector2(x, 72), lt, 11, (cl["c"] as Color).lerp(Color.WHITE, 0.5))
		y = 85.0
	dyn.draw_circle(Vector2(BX + 6, y - 4), 5.0, Color(0.98, 0.78, 0.34), true, -1.0, true)   # sikke
	dyn.draw_rect(Rect2(BX + 4.4, y - 5.6, 3.2, 3.2), Color(0.3, 0.2, 0.05))
	_t(dyn, ui.font(false), Vector2(BX + 16, y), "%s Ryō" % _num(st["ryo"]), 12, Color(1.0, 0.9, 0.66))
	for i in 4:   # kawarimi hakları
		dyn.draw_texture_rect(ui._t("kutuk"), Rect2(BX + BW - 82 + i * 21.0, y - 10, 20, 8.75), false, Color.WHITE if i < st["subs"] else Color(0.35, 0.38, 0.45, 0.45))
