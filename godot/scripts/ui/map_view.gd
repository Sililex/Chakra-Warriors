extends Control
## Kaydırmalı dünya haritası (kullanıcı 2026-12-24: "haritayı kaydırmalı yap, oyuncu istediği yere kaydırabilsin"): sol tuşla tutup sürükle,
## tekerlekle imlecin olduğu yere yakınlaş / uzaklaş, WASD / oklar / çubukla kaydır. Tek harita: uzakta dünya, yakında sokaklar.
## Yakın zemin road_map.gd'den karo karo gelir (istenen her yer, yalnız oyuncunun çevresi değil).
## Kısa tıklama: işaret koyar (yerin üstündeyse o yere yol gösterir); sağ tık: işareti kaldırır.

const KANJI := {"konoha": "葉", "suna": "砂", "kiri": "霧", "kumo": "雲", "iwa": "岩", "ame": "雨", "kusa": "草", "taki": "滝", "oto": "音",
	"yu": "湯", "shimo": "霜", "tani": "谷", "nami": "波", "uzushio": "渦", "tetsu": "鉄"}
const EN_YAKIN := 0.55   # m / piksel
const KAGIT := 38.0      # bundan uzakta kâğıt dünya haritası, yakında karolar

var mer := Vector2.ZERO        # ekranın ortasındaki dünya yeri (x, z)
var olcek := 2.0               # m / piksel
var yerler: Array = []         # [{pos, name, glyph, col, important}]
var _hedef := 2.0
var _imlec := Vector2.ZERO
var _tut := false
var _surukle := false
var _bas := Vector2.ZERO
var _hiz := Vector2.ZERO
var _git := Vector2.INF
var _son := Vector3.INF
var _t := 0.0
var _uz := -1                  # imlecin üstündeki yer
var _rm: Node
var _dunya: Texture2D
var _alan := Rect2()           # dünyanın sınırı (x, z)
var _dolu: Array = []          # bu karede yazı kaplayan dörtgenler


static func _L(s: String) -> String:
	return LazyFx.g("Lang").t(s)


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	mouse_filter = Control.MOUSE_FILTER_STOP
	clip_contents = true
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_rm = Game.world.get("road_map") if Game.world else null
	_dunya = Game.world_map_tex()
	_alan = Rect2(Game.x0, -Game.y1, Game.hw * Game.res, Game.hh * Game.res)
	mouse_exited.connect(func(): _uz = -1; queue_redraw())
	set_process(true)


func _exit_tree() -> void:
	if is_instance_valid(_rm):
		_rm.karo_iste([])


## en uzak ölçek: bütün dünya sığar
func en_uzak() -> float:
	return maxf(_alan.size.x / maxf(size.x, 1.0), _alan.size.y / maxf(size.y, 1.0))


func ayarla(m: Vector2, o: float) -> void:
	mer = m
	olcek = clampf(o, EN_YAKIN, en_uzak())
	_hedef = olcek
	_sinirla()
	_iste()
	queue_redraw()


## yere süzülerek git
func git(w: Vector3, o := -1.0) -> void:
	_git = Vector2(w.x, w.z)
	_hiz = Vector2.ZERO
	_imlec = size * 0.5
	if o > 0.0:
		_hedef = clampf(o, EN_YAKIN, en_uzak())


func yakinlas(k: float, imlec := Vector2.INF) -> void:
	_imlec = size * 0.5 if imlec == Vector2.INF else imlec
	_git = Vector2.INF
	_hedef = clampf(_hedef * k, EN_YAKIN, en_uzak())


func px(w: Vector3) -> Vector2:
	return size * 0.5 + (Vector2(w.x, w.z) - mer) / olcek


func dunya(p: Vector2) -> Vector2:
	return mer + (p - size * 0.5) * olcek


func _sinirla() -> void:
	mer = mer.clamp(_alan.position, _alan.end)


func _process(dt: float) -> void:
	dt = minf(dt, 0.05)
	if absf(log(olcek / _hedef)) > 0.002:
		var w := dunya(_imlec)
		olcek = _hedef * exp(log(olcek / _hedef) * exp(-14.0 * dt))
		if _git == Vector2.INF:
			mer += w - dunya(_imlec)
	if _git != Vector2.INF:
		mer = mer.lerp(_git, 1.0 - exp(-7.0 * dt))
		if mer.distance_to(_git) < olcek:
			_git = Vector2.INF
	var y := Vector2(float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)),
		float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)) - float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)))
	var cb := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
	if cb.length() > 0.2:
		y += cb
	if y != Vector2.ZERO:
		_git = Vector2.INF
		mer += y * 900.0 * olcek * dt
	if not _tut and _hiz.length() > 4.0:   # bırakınca kısa bir süre kayar
		mer -= _hiz * olcek * dt
		_hiz *= exp(-5.0 * dt)
	_sinirla()
	_t -= dt
	var h := Vector3(mer.x, mer.y, olcek)
	if h != _son:
		_son = h
		_t = minf(_t, 0.12)
		queue_redraw()
	if _t <= 0.0:
		_t = 0.25
		_iste()
		queue_redraw()   # yeni gelen karolar


func _kademe() -> int:
	return 0 if olcek < 4.2 else (1 if olcek < 17.0 else 2)


func _karolar(kad: int) -> Array:
	var boy: float = _rm.KARO[kad]
	var a := dunya(Vector2.ZERO)
	var b := dunya(size)
	var l := []
	for x in range(floori(a.x / boy), floori(b.x / boy) + 1):
		for z in range(floori(a.y / boy), floori(b.y / boy) + 1):
			l.append(Vector3i(kad, x, z))
	return l


func _iste() -> void:
	if not is_instance_valid(_rm) or olcek > KAGIT * 1.25:
		return
	var kad := _kademe()
	var l := _karolar(kad)
	var boy: float = _rm.KARO[kad]
	l.sort_custom(func(p, q): return mer.distance_squared_to(Vector2(p.y + 0.5, p.z + 0.5) * boy) < mer.distance_squared_to(Vector2(q.y + 0.5, q.z + 0.5) * boy))
	_rm.karo_iste((_karolar(kad + 1) if kad < 2 else []) + l.slice(0, 40))   # önce kaba zemin, sonra ayrıntı


# ------------------------------------------------------------------ girdi
func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				_tut = true
				_surukle = false
				_bas = e.position
				_hiz = Vector2.ZERO
				_git = Vector2.INF
			elif _tut:
				_tut = false
				mouse_default_cursor_shape = Control.CURSOR_ARROW
				if not _surukle:
					_hiz = Vector2.ZERO
					_isaretle(e.position)
			accept_event()
		elif e.pressed and e.button_index == MOUSE_BUTTON_RIGHT:
			_isaret_kaldir()
			accept_event()
		elif e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			yakinlas(0.8 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.25, e.position)
			accept_event()
	elif e is InputEventMouseMotion:
		if _tut:
			if not _surukle and e.position.distance_to(_bas) > 6.0:
				_surukle = true
				mouse_default_cursor_shape = Control.CURSOR_DRAG
			if _surukle:
				mer -= e.relative * olcek
				_hiz = _hiz.lerp(e.velocity, 0.4)
				_sinirla()
				queue_redraw()
		else:
			var u := _yer_bul(e.position)
			if u != _uz:
				_uz = u
				mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if u >= 0 else Control.CURSOR_ARROW
				queue_redraw()
	elif e is InputEventMagnifyGesture:
		yakinlas(1.0 / maxf(0.2, e.factor), e.position)
	elif e is InputEventPanGesture:
		mer += e.delta * 24.0 * olcek
		_sinirla()


func _gorunur(l: Dictionary) -> bool:
	return olcek < 3.4 or (bool(l.get("important", false)) and olcek < 7.0)


func _yer_bul(p: Vector2) -> int:
	var en := 15.0
	var s := -1
	for i in yerler.size():
		if _gorunur(yerler[i]):
			var d := px(yerler[i]["pos"]).distance_to(p)
			if d < en:
				en = d
				s = i
	return s


func _isaretle(p: Vector2) -> void:
	var i := _yer_bul(p)
	if i >= 0:
		yol_goster(yerler[i])
		return
	var w := dunya(p)
	Game.profile["waypoint"] = [w.x, Game.ground_height(w.x, w.y), w.y, "İşaret"]
	Game.profile["track"] = "waypoint"
	if Game.player:
		Hud.msg(_L("İşaret kondu (%d m) — sağ tık: kaldır") % int(w.distance_to(Vector2(Game.player.global_position.x, Game.player.global_position.z))), Color(1, 0.85, 0.4))
	Sfx.play("click")
	queue_redraw()


func yol_goster(l: Dictionary) -> void:
	var p: Vector3 = l["pos"]
	Game.profile["waypoint"] = [p.x, p.y, p.z, l["name"]]
	Game.profile["track"] = "waypoint"
	Hud.msg(_L("Yol gösteriliyor: %s") % _L(String(l["name"])), Color(1, 0.85, 0.4))
	Sfx.play("click")
	queue_redraw()


func _isaret_kaldir() -> void:
	if Game.profile.get("waypoint") is Array:
		Game.profile.erase("waypoint")
		if String(Game.profile.get("track", "")) == "waypoint":
			Game.profile["track"] = ""
		Hud.msg("İşaret kaldırıldı", Color(0.85, 0.85, 0.9))
		queue_redraw()


# ------------------------------------------------------------------ çizim
func _yazi(m: Vector2, s: String, b: int, c: Color, zorla := false, kontur := Color(0.05, 0.05, 0.07, 0.8)) -> bool:
	var f: Font = LazyFx.g("UI").title_font()
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, b)
	var r := Rect2(m - Vector2(w.x * 0.5, w.y * 0.5), w).grow(2.0)
	if not zorla:
		for q in _dolu:
			if (q as Rect2).intersects(r):
				return false
	_dolu.append(r)
	var o := Vector2(r.position.x + 2.0, m.y + b * 0.35)
	draw_string_outline(f, o, s, HORIZONTAL_ALIGNMENT_LEFT, -1, b, 5, kontur)
	draw_string(f, o, s, HORIZONTAL_ALIGNMENT_LEFT, -1, b, c)
	return true


## alın bandı metali gibi yuvarlak köy simgesi: çelik halka, iki perçin, köyün kanjisi
func _koy_simge(p: Vector2, r: float, k: String, gidildi: bool) -> void:
	draw_circle(p + Vector2(0, 1.5), r + 2.0, Color(0, 0, 0, 0.45), true, -1.0, true)
	draw_circle(p, r + 1.0, Color(0.1, 0.14, 0.24), true, -1.0, true)
	draw_circle(p, r - 1.5, Color(0.74, 0.78, 0.84) if gidildi else Color(0.45, 0.48, 0.54), true, -1.0, true)
	draw_arc(p, r - 2.5, PI * 1.05, PI * 1.75, 16, Color(1, 1, 1, 0.75), 1.5, true)
	var f: Font = LazyFx.g("UI").seal_font()
	var b := int(r * 1.25)
	var w := f.get_string_size(k, HORIZONTAL_ALIGNMENT_LEFT, -1, b)
	draw_string(f, p + Vector2(-w.x * 0.5, b * 0.38), k, HORIZONTAL_ALIGNMENT_LEFT, -1, b, Color(0.09, 0.12, 0.2))


## Görev hedefi: sarı halka, bütün simgelerin üstünde; ekranın dışındaysa kenarda yönünü gösterir
func _gorev_isareti() -> void:
	if not Missions.has_marker:
		return
	var sari := Color(1.0, 0.82, 0.12)
	var mp := px(Missions.target_marker)
	var o := size * 0.5
	if not Rect2(Vector2.ZERO, size).grow(-22.0).has_point(mp):
		var d := (mp - o).normalized()
		var k := minf((o.x - 34.0) / maxf(absf(d.x), 0.001), (o.y - 34.0) / maxf(absf(d.y), 0.001))
		mp = o + d * k
		var s := Vector2(-d.y, d.x)
		draw_colored_polygon(PackedVector2Array([mp + d * 31.0, mp + d * 19.0 + s * 9.0, mp + d * 19.0 - s * 9.0]), sari)
	draw_circle(mp, 20.0, Color(1.0, 0.82, 0.12, 0.25), true, -1.0, true)
	draw_circle(mp, 14.5, Color(0.08, 0.06, 0.02, 0.92), true, -1.0, true)
	draw_arc(mp, 14.5, 0.0, TAU, 40, sari, 3.6, true)
	draw_circle(mp, 6.0, sari, true, -1.0, true)


func _kunai(p: Vector2, yon: Vector2, b: float, c: Color) -> void:
	var s := Vector2(-yon.y, yon.x)
	var g := PackedVector2Array([p + yon * b, p + s * b * 0.42, p - yon * b * 0.38, p - s * b * 0.42])
	draw_colored_polygon(g, c)
	g.append(g[0])
	draw_polyline(g, Color(1, 1, 1, 0.95), 2.0, true)
	draw_line(p - yon * b * 0.38, p - yon * b * 0.85, Color(1, 1, 1, 0.95), 3.0, true)
	draw_arc(p - yon * b * 1.06, b * 0.2, 0.0, TAU, 14, Color(1, 1, 1, 0.95), 2.0, true)


func _draw() -> void:
	_dolu = []
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.31, 0.46, 0.6))
	var ka := smoothstep(KAGIT * 0.75, KAGIT * 1.2, olcek)   # 1: kâğıt dünya haritası
	draw_texture_rect(_dunya, Rect2(size * 0.5 + (_alan.position - mer) / olcek, _alan.size / olcek), false)
	if ka < 1.0 and is_instance_valid(_rm):
		for kad in range(2, _kademe() - 1, -1):
			var boy: float = _rm.KARO[kad]
			for k in _karolar(kad):
				var t: Texture2D = _rm.karo(k)
				if t:
					draw_texture_rect(t, Rect2(size * 0.5 + (Vector2(k.y, k.z) * boy - mer) / olcek, Vector2.ONE * (boy / olcek + 0.6)), false, Color(1, 1, 1, 1.0 - ka))
	var g := Rect2(Vector2.ZERO, size).grow(60.0)
	var pl := Game.player
	# görev hedefi ve oyuncunun işareti yazılardan önce yer kapar
	if Missions.has_marker:
		var mp := px(Missions.target_marker)
		if g.has_point(mp):
			_dolu.append(Rect2(mp - Vector2(20, 20), Vector2(40, 40)))   # kendisi en son, bütün simgelerin üstüne çizilir (_gorev_isareti)
	# köyler
	var gez: Array = Game.profile.get("visited", [])
	var koyad := []
	for v in Game.world_info["villages"]:
		var p := px(Vector3(float(v["x"]), 0.0, -float(v["y"])))
		if not g.has_point(p):
			continue
		var gi: bool = v["id"] in gez
		var r := clampf(15.0 + 60.0 / maxf(olcek, 4.0), 15.0, 26.0)
		if olcek > 3.4:
			_koy_simge(p, r, String(KANJI.get(v["id"], "里")), gi)
			_dolu.append(Rect2(p - Vector2(r, r), Vector2(r, r) * 2.0))
			koyad.append([p, r, _L(String(v["name"])), gi])
		elif _uz < 0:
			_yazi(p, _L(String(v["name"])).to_upper(), 30, Color(1, 1, 1, 0.3), true, Color(0, 0, 0, 0.18))
	for q in koyad:   # ad simgenin altına; doluysa üstüne, sağına, soluna
		var b := 17 if olcek > 20.0 else 20
		var gn: float = (LazyFx.g("UI").title_font() as Font).get_string_size(q[2], HORIZONTAL_ALIGNMENT_LEFT, -1, b).x * 0.5 + q[1] + 8.0
		for k in [Vector2(0, q[1] + 12.0), Vector2(0, -q[1] - 12.0), Vector2(gn, 0), Vector2(-gn, 0), Vector2(0, q[1] + 30.0)]:
			if _yazi(q[0] + k, q[2], b, Color.WHITE if q[3] else Color(0.8, 0.82, 0.86)):
				break
	# ülkeler
	if olcek > 12.0:
		for c in Game.world_info["countries"]:
			var p := px(Vector3(float(c["x"]), 0.0, -float(c["y"])))
			if g.has_point(p):
				_yazi(p, _L(String(c["name"])).to_upper(), 18, Color(1.0, 0.86, 0.66, 0.95))
	# bilinen yerler
	if olcek > 2.0:
		for l in Game.world_info["landmarks"]:
			var p := px(Vector3(float(l["x"]), 0.0, -float(l["y"])))
			if g.has_point(p) and olcek < 60.0:
				draw_colored_polygon(PackedVector2Array([p + Vector2(0, -7), p + Vector2(6, 0), p + Vector2(0, 7), p + Vector2(-6, 0)]), Color(0.96, 0.52, 0.14))
				draw_polyline(PackedVector2Array([p + Vector2(0, -7), p + Vector2(6, 0), p + Vector2(0, 7), p + Vector2(-6, 0), p + Vector2(0, -7)]), Color(0.08, 0.06, 0.05, 0.9), 1.5, true)
				if olcek < 32.0:
					_yazi(p + Vector2(0, 17), _L(String(l["name"])), 15, Color(1, 0.93, 0.82))
	# dükkânlar, önemli yerler
	var f: Font = LazyFx.g("UI").title_font()
	for i in yerler.size():
		var l: Dictionary = yerler[i]
		if not _gorunur(l) or i == _uz:
			continue
		var p := px(l["pos"])
		if g.has_point(p):
			_yer_simge(p, l, 11.0, f)
	for i in yerler.size():
		var l: Dictionary = yerler[i]
		if i != _uz and _gorunur(l) and (olcek < 1.0 or (bool(l.get("important", false)) and olcek < 2.6)):
			var p := px(l["pos"])
			if g.has_point(p):
				_yazi(p + Vector2(0, 21), _L(String(l["name"])), 14, (l["col"] as Color).lerp(Color.WHITE, 0.55))
	# saplı Hiraishin kunaileri (baktığın kunai parlak)
	if pl:
		var bk := PathJutsu.hira_bakilan(pl)
		for m in PathJutsu.hira_isaretler(pl):
			var p := px(m["pos"])
			if g.has_point(p):
				_kunai(p, Vector2(0, 1), 14.0, Color(1.0, 0.86, 0.25) if m == bk else Color(0.8, 0.6, 0.16))
				_yazi(p + Vector2(0, 21), "%d m" % int((m["pos"] as Vector3).distance_to(pl.global_position)), 14, Color(1, 0.93, 0.6))
	# oyuncunun işareti
	var wp = Game.profile.get("waypoint")
	if wp is Array and wp.size() >= 4:
		var p := px(Vector3(float(wp[0]), 0.0, float(wp[2])))
		if g.has_point(p):
			draw_colored_polygon(PackedVector2Array([p, p + Vector2(-9, -18), p + Vector2(9, -18)]), Color(0.93, 0.3, 0.16))
			draw_circle(p + Vector2(0, -23), 11.0, Color(0.93, 0.3, 0.16), true, -1.0, true)
			draw_circle(p + Vector2(0, -23), 4.5, Color.WHITE, true, -1.0, true)
	_gorev_isareti()
	for tk in Friends.takim_yerleri():
		var p := px(tk[0])
		if g.has_point(p):
			draw_circle(p, 8.5, Color(0.04, 0.08, 0.06, 0.95), true, -1.0, true)
			draw_circle(p, 6.0, Color(0.5, 0.5, 0.5) if tk[2] else Color(0.35, 0.95, 0.5), true, -1.0, true)
			_yazi(p + Vector2(0, 22), String(tk[1]), 14, Color(0.7, 1.0, 0.78))
	if pl:
		var p := px(pl.global_position)
		if g.has_point(p):
			var fw: Vector3 = pl.face_dir()   # karakterin baktığı yön (küçük haritadaki okla aynı)
			var yn := Vector2(fw.x, fw.z).normalized()
			draw_circle(p, 22.0, Color(0.2, 0.55, 1.0, 0.22), true, -1.0, true)
			_kunai(p, yn, 17.0, Color(0.16, 0.5, 0.98))
		else:   # oyuncu ekranın dışında: kenardan yönünü göster
			var o := size * 0.5
			var d := (p - o).normalized()
			var k := minf((o.x - 26.0) / maxf(absf(d.x), 0.001), (o.y - 26.0) / maxf(absf(d.y), 0.001))
			_kunai(o + d * k, d, 15.0, Color(0.16, 0.5, 0.98))
	if _uz >= 0 and _uz < yerler.size():
		var l: Dictionary = yerler[_uz]
		var p := px(l["pos"])
		_yer_simge(p, l, 15.0, f)
		var s := "%s  ·  %d m" % [_L(String(l["name"])), int((l["pos"] as Vector3).distance_to(pl.global_position)) if pl else 0]
		var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 17)
		var r := Rect2(p + Vector2(-w.x * 0.5 - 12.0, -52.0), Vector2(w.x + 24.0, 30.0))
		r.position.x = clampf(r.position.x, 6.0, size.x - r.size.x - 6.0)
		if r.position.y < 6.0:
			r.position.y = p.y + 22.0
		draw_style_box(LazyFx.g("UI")._box(Color(0.05, 0.07, 0.11, 0.95), l["col"], 1, 6, 0), r)
		draw_string(f, r.position + Vector2(12, 21), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Color.WHITE)
	_cetvel(f)


func _yer_simge(p: Vector2, l: Dictionary, r: float, f: Font) -> void:
	var c: Color = l["col"]
	draw_circle(p + Vector2(0, 1), r + 1.5, Color(0, 0, 0, 0.4), true, -1.0, true)
	draw_circle(p, r, Color(0.07, 0.09, 0.14, 0.96), true, -1.0, true)
	draw_arc(p, r - 0.5, 0.0, TAU, 28, c, 2.0, true)
	var s := String(l["glyph"])
	var b := int(r * 1.25)
	var w := f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, b)
	draw_string(f, p + Vector2(-w.x * 0.5, b * 0.36), s, HORIZONTAL_ALIGNMENT_LEFT, -1, b, c.lerp(Color.WHITE, 0.35))


## ölçek çubuğu: yuvarlak sayıda metre
func _cetvel(f: Font) -> void:
	var m := olcek * 170.0
	var b := pow(10.0, floorf(log(m) / log(10.0)))
	var k := b * (5.0 if m / b >= 5.0 else (2.0 if m / b >= 2.0 else 1.0))
	var w := k / olcek
	var o := Vector2(18, size.y - 18)
	var s := "%d m" % int(k) if k < 1000.0 else "%d km" % int(k / 1000.0)
	draw_line(o, o + Vector2(w, 0), Color(0, 0, 0, 0.6), 6.0)
	draw_line(o, o + Vector2(w, 0), Color.WHITE, 3.0)
	for x in [0.0, w]:
		draw_line(o + Vector2(x, -6), o + Vector2(x, 2), Color.WHITE, 3.0)
	draw_string_outline(f, o + Vector2(0, -12), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, 4, Color(0, 0, 0, 0.7))
	draw_string(f, o + Vector2(0, -12), s, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color.WHITE)
