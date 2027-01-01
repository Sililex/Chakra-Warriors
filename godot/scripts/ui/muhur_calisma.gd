extends Control
## Mühür çalışma penceresi: dünya akar, ninjan mühürleri gerçekten yapar. Önce sıra, sonra chakra dengesi.
## Doğanın huyu dengeyi değiştirir: ateş yükselir, su salınır, şimşek sıçrar, rüzgâr savurur, toprak ağırdır.
const C := preload("res://scripts/core/jutsu_calisma.gd")
const KAGIT := Color(0.93, 0.87, 0.73)
const MUREKKEP := Color(0.17, 0.13, 0.11)
const KIZIL := Color(0.78, 0.22, 0.16)
const YESIL := Color(0.36, 0.62, 0.34)

var jid := ""
var j: Dictionary
var sira: Array = []
var faz := "hazir"        # hazir / muhur / denge / son
var idx := 0
var sure := 1.0           # bu mühre kalan (0..1)
var kusur := false
var hata := 0            # bu denemede yapılan mühür hatası
var bakti := false        # gizli sıraya bakıldı: tekrar sayılmaz
var ibre := 0.5
var hiz := 0.0
var dolu := 0.0
var disari := 0.0
var bant := 0.5
var zt := 0.0
var yazi := ""
var yazi_renk := MUREKKEP
var tus_sec := -1
var _can := 0.0
var oto := 0.0            # kusursuzdan sonra sıradaki deneme kendiliğinden başlar (sn)
var _hud := true
var _font: Font


static func ac(id: String) -> Control:
	var l := CanvasLayer.new()
	l.set_meta("oyun_ui", true)
	l.layer = 13
	var s: Control = load("res://scripts/ui/muhur_calisma.gd").new()
	s.jid = id
	l.add_child(s)
	Game.get_tree().root.add_child(l)
	return s


func _ready() -> void:
	add_to_group("muhur_calisma")
	j = Data.jutsu[jid]
	sira = (j.get("seals", []) as Array).duplicate()
	_font = LazyFx.g("UI").font(true)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)   # yalnız çapa verilince boyut 0 kalıyordu: pencere görünmüyordu
	mouse_filter = Control.MOUSE_FILTER_STOP
	Game.ui_open = true
	_hud = Hud.root.visible
	Hud.root.visible = false   # yalnız ninja, kâğıt ve tuşlar
	Game.mouse(false)
	_can = Game.player.hp
	Game.player.model.play("idle", 0.2)
	_soyle("Enter tuşuyla başla", MUREKKEP)


func kapat() -> void:
	_poz("")
	Hud.root.visible = _hud
	Game.ui_open = false
	Game.mouse(true)
	get_parent().queue_free()


func _soyle(t: String, c: Color) -> void:
	yazi = LazyFx.g("Lang").t(t)
	yazi_renk = c


func _poz(ad: String) -> void:
	var pl = Game.player
	if pl == null or pl.model == null or pl.model.overlay == null:
		return
	if ad == "":
		pl.model.overlay.set_pose("cast", 0.0)
		return
	pl.model.overlay.cast_pose = CastAnim.muhur_poz(ad)
	pl.model.overlay.set_pose("cast", 1.0)


## Sıra ezberlendikçe gizlenir: işin üçte biri bitince sıradaki mühür yazmaz
func _gizli() -> bool:
	return C.yapilan(jid) * 3 >= C.gerekli(jid) * 2 and C.gerekli(jid) > 1 and not bakti


func _basla() -> void:
	oto = 0.0
	var en := C.engel(jid)
	if en != "":
		_soyle(en, KIZIL)
		return
	var b := C.bedel(jid)
	if Game.player.chakra < b:
		_soyle("Chakran yetmiyor: çık ve dinlen", KIZIL)
		return
	Game.player.chakra -= b
	idx = 0
	sure = 1.0
	kusur = false
	hata = 0
	bakti = false
	_soyle("", MUREKKEP)
	if sira.is_empty():
		_denge()
	else:
		faz = "muhur"


func _muhur_suresi() -> float:   # alıştıkça ritim hızlanır
	return lerpf(4.0, 2.5, clampf(float(C.yapilan(jid)) / C.gerekli(jid), 0.0, 1.0))


func _denge() -> void:
	faz = "denge"
	ibre = 0.5
	hiz = 0.0
	dolu = 0.0
	disari = 0.0
	zt = randf() * 10.0
	bant = _bant_yeri()
	ibre = bant   # yeşilin içinde başlar
	_poz(String(sira[-1]) if not sira.is_empty() else "Tora")


## Az mühürlü teknik daha uzun denge ister (tek mühürlü klon tekniği neredeyse bütünüyle kontroldür)
func _denge_suresi() -> float:
	# 2026-12-30 oyuncu: "her deneme 10 saniye alıyor" (tek mühürde yalnız denge 4.4 sn idi), kullanıcı: "3 falan yeter"; alıştıkça kısalır
	return clampf(1.6 - sira.size() * 0.1, 1.0, 1.6) * lerpf(1.0, 0.75, clampf(float(C.yapilan(jid)) / C.gerekli(jid), 0.0, 1.0))


func _bant() -> float:
	return clampf(0.20 - int(j.get("tier", 2)) * 0.018, 0.10, 0.17)


func _bant_yeri() -> float:
	return 0.5 + sin(zt * 0.7) * 0.12


func _bozul(sebep: String) -> void:
	faz = "son"
	_poz("")
	var pl = Game.player
	pl.chakra = maxf(0.0, pl.chakra - C.bedel(jid))
	if int(j.get("tier", 2)) >= 4:   # ağır teknik geri teper
		pl.hp = maxf(1.0, pl.hp - pl.max_hp * 0.06)
		_can = pl.hp
	Sfx.play("poof", pl.global_position, 0.8, 0.6)
	C.sonuc(jid, false, false)
	_soyle(sebep, KIZIL)


func _tamam() -> void:
	faz = "son"
	_poz("")
	var kusursuz := not kusur and not bakti
	var oldu := C.sonuc(jid, kusursuz, true)
	Sfx.play("chakra", Game.player.global_position, 1.2, 0.6)
	var disarida: bool = LazyFx.g("Kamp").engel(Game.player.global_position) == ""
	if kusursuz and disarida and not LazyFx.g("Modes").is_mode_jutsu(jid):
		Jutsu.execute(Game.player, jid, null)   # açık arazide teknik gerçekten çıkar
	if oldu:
		kapat()
	elif kusursuz:
		_soyle("Kusursuz! Sıradaki başlıyor", YESIL)
		oto = 0.45
	else:
		_soyle("Oldu ama kusursuz değil. Enter: bir daha", MUREKKEP)


func _input(e: InputEvent) -> void:
	if not (e is InputEventKey):
		return
	get_viewport().set_input_as_handled()
	if not e.pressed or e.echo:
		return
	var kod: int = e.physical_keycode
	if tus_sec >= 0:
		if kod != KEY_ESCAPE and not kod in [KEY_SPACE, KEY_H, KEY_ENTER, KEY_KP_ENTER]:
			C.tus_ata(tus_sec, kod)
		tus_sec = -1
		return
	if kod == KEY_ESCAPE:
		kapat()
	elif kod == KEY_H and faz == "muhur":
		bakti = true
	elif kod in [KEY_ENTER, KEY_KP_ENTER] and faz in ["hazir", "son"]:   # Boşluk dengenin tuşu: basılı kalınca yeni deneme açıyordu
		_basla()
	elif faz == "muhur":
		var i := C.tuslar().find(kod)
		if i >= 0:
			_bas(C.MUHURLER[i])


## İlk hata denemeyi bozmaz: aynı mührü baştan yaparsın (A ve S rütbede hak yok)
func _affet() -> bool:
	if hata >= C.hata_hakki(jid):
		return false
	hata += 1
	sure = 1.0
	Sfx.play("poof", Game.player.global_position, 0.5, 1.2)
	_soyle("Olmadı, bir hakkın daha var: aynı mührü yap", KIZIL)
	return true


func _bas(ad: String) -> void:
	if ad != String(sira[idx]):
		if not _affet():
			_bozul("Yanlış mühür: chakran dağıldı")
		return
	yazi = ""
	Sfx.play("hand_seal", Game.player.global_position, 1.0 + (idx % 3) * 0.03, 0.85)
	_poz(ad)
	idx += 1
	sure = 1.0
	if idx >= sira.size():
		_denge()


func _gui_input(e: InputEvent) -> void:   # mühre tıkla: tuşunu değiştir
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT and faz in ["hazir", "son"]:
		tus_sec = -1
		for i in 12:
			if _kutu(i).has_point(e.position):
				tus_sec = i
				oto = 0.0


func _process(dt: float) -> void:
	queue_redraw()
	var pl = Game.player
	if pl == null or pl.is_dead():
		kapat()
		return
	if pl.hp < _can - 0.5:   # savunmasızsın: darbe alınca biter
		Hud.msg("Darbe aldın, çalışma bozuldu!", Color(1, 0.6, 0.45))
		kapat()
		return
	_can = pl.hp
	if faz == "son" and oto > 0.0:
		oto -= dt
		if oto <= 0.0:
			_basla()
	elif faz == "muhur":
		sure -= dt / _muhur_suresi()
		if sure <= 0.0 and not _affet():
			_bozul("Geç kaldın: mühür çözüldü")
	elif faz == "denge":
		zt += dt
		var el := String(j.get("element", ""))
		var it := -0.55
		match el:
			"katon": it = 0.35
			# akıntı hep Boşluk'un TERSİNE iter, yalnız gücü değişir: sağa da itince onu geri getirecek tuş kalmıyor, ibre sağa yapışıyordu
			# (2026-12-30 oyuncu: "space'e basılı tutuyormuşum gibi sağa yapışıyor", Ukojizai no Jutsu)
			"suiton": it = -0.55 + sin(zt * 2.2) * 0.35
			"raiton": it = -0.4 + (sin(zt * 9.1) + sin(zt * 14.7 + 1.3)) * 0.19   # sıçrama zamana bağlı: kare hızı düşünce büyümez
			"futon": it = -0.4 - (0.7 if fmod(zt, 1.7) < 0.35 else 0.0)
			"doton": it = -0.9
		var guc := -1.1 if el == "katon" else 1.5   # ateş kendiliğinden yükselir, boşluk onu bastırır
		if Input.is_physical_key_pressed(KEY_SPACE):
			it += guc
		# küçük eşit adımlar + sönüm: tuş bırakılınca hız hemen kesilir, düşük FPS'te tek basış uzağa atmaz
		var kalan := minf(dt, 0.1)
		while kalan > 0.0001:
			var ad := minf(kalan, 1.0 / 120.0)
			kalan -= ad
			hiz += (it * 1.7 - hiz * 4.5) * ad
			ibre += hiz * ad
		if ibre <= 0.0 or ibre >= 1.0:
			ibre = clampf(ibre, 0.0, 1.0)
			hiz = 0.0
		bant = _bant_yeri()
		if absf(ibre - bant) < _bant():
			dolu += dt / _denge_suresi()
		else:
			disari += dt
			if disari > 1.4:
				kusur = true
			if disari > 5.0:
				_bozul("Chakranın dengesi bozuldu")
		if dolu >= 1.0:
			_tamam()


func _kutu(i: int) -> Rect2:
	var g := 92.0
	var o := Vector2(size.x * 0.5 - g * 6.0, size.y - 140.0)
	return Rect2(o + Vector2(i * g + 4.0, 0), Vector2(g - 8.0, 84.0))


func _yaz(p: Vector2, t: String, b: int, c: Color, w := 0.0) -> void:
	if w > 0.0:
		draw_string(_font, Vector2(p.x - w * 0.5, p.y), t, HORIZONTAL_ALIGNMENT_CENTER, w, b, c)
	else:
		draw_string(_font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, b, c)


func _draw() -> void:
	var L = LazyFx.g("Lang")
	var mx := size.x * 0.5
	# açılmış kâğıt şerit: iki ucu rulo
	var r := Rect2(mx - 560.0, 34.0, 1120.0, 262.0)
	draw_rect(Rect2(r.position + Vector2(6, 8), r.size), Color(0, 0, 0, 0.35))
	draw_rect(r, KAGIT)
	for k in 9:
		draw_line(r.position + Vector2(0, 24.0 + k * 27.0), r.position + Vector2(r.size.x, 24.0 + k * 27.0), Color(0.6, 0.48, 0.3, 0.10), 1.0)
	for x in [r.position.x, r.end.x]:
		draw_rect(Rect2(x - 13.0, r.position.y - 14.0, 26.0, r.size.y + 28.0), Color(0.42, 0.25, 0.16))
		draw_rect(Rect2(x - 7.0, r.position.y - 14.0, 5.0, r.size.y + 28.0), Color(0.62, 0.41, 0.26))
	var y := r.position.y
	_yaz(Vector2(mx, y + 40.0), String(j["name"]), 28, MUREKKEP, 700.0)
	_yaz(Vector2(r.end.x - 130.0, y + 40.0), "%d / %d" % [C.yapilan(jid), C.gerekli(jid)], 24, KIZIL, 160.0)
	draw_rect(Rect2(r.position.x + 40.0, y + 54.0, r.size.x - 80.0, 5.0), Color(0, 0, 0, 0.12))
	draw_rect(Rect2(r.position.x + 40.0, y + 54.0, (r.size.x - 80.0) * clampf(float(C.yapilan(jid)) / C.gerekli(jid), 0.0, 1.0), 5.0), KIZIL)
	if faz == "denge":
		var bx := mx - 380.0
		draw_rect(Rect2(bx, y + 118.0, 760.0, 34.0), Color(0, 0, 0, 0.14))
		draw_rect(Rect2(bx + (bant - _bant()) * 760.0, y + 118.0, _bant() * 1520.0, 34.0), Color(YESIL, 0.75))
		draw_circle(Vector2(bx + ibre * 760.0, y + 135.0), 15.0, MUREKKEP)
		draw_circle(Vector2(bx + ibre * 760.0, y + 135.0), 9.0, Color(0.45, 0.78, 1.0))
		draw_rect(Rect2(bx, y + 162.0, 760.0 * clampf(dolu, 0.0, 1.0), 7.0), Color(0.25, 0.5, 0.8))
		_yaz(Vector2(mx, y + 204.0), L.t("Boşluk: chakrayı bastır, yeşilde tut") if String(j.get("element", "")) == "katon" else L.t("Boşluk: chakrayı yükselt, yeşilde tut"), 19, MUREKKEP, 900.0)
	else:
		var n := sira.size()
		var ara := minf(150.0, 1000.0 / maxf(1.0, n))
		for i in n:
			var p := Vector2(mx + (i - (n - 1) * 0.5) * ara, y + 132.0)
			var gecti: bool = i < idx and faz == "muhur"
			var simdi: bool = i == idx and faz == "muhur"
			draw_circle(p, 34.0, YESIL if gecti else (Color(KIZIL, 0.16) if simdi else Color(0, 0, 0, 0.07)))
			if simdi:
				draw_arc(p, 38.0, -PI * 0.5, -PI * 0.5 + TAU * maxf(sure, 0.0), 48, KIZIL, 5.0, true)
			var sak: bool = _gizli() and not gecti
			_yaz(p + Vector2(0, 7), "?" if sak else String(sira[i]), 19, KAGIT if gecti else MUREKKEP, ara)
			if not sak:
				_yaz(p + Vector2(0, 58), L.t(String(CastAnim.SEALS.get(sira[i], {}).get("tr", ""))), 15, Color(MUREKKEP, 0.7), ara)
		if n == 0:
			_yaz(Vector2(mx, y + 138.0), L.t("Bu tekniğin mührü yok: yalnız chakra dengesi"), 20, MUREKKEP, 900.0)
	_yaz(Vector2(mx, r.end.y - 18.0), yazi if faz != "muhur" or yazi != "" else (L.t("H: sıraya bak (tekrar sayılmaz)") if _gizli() else ""), 20, yazi_renk if faz != "muhur" or yazi != "" else Color(MUREKKEP, 0.6), 1000.0)
	for i in 12:
		var k := _kutu(i)
		draw_rect(k, Color(0.1, 0.09, 0.09, 0.86))
		draw_rect(k, KIZIL if tus_sec == i else Color(KAGIT, 0.35), false, 2.0)
		_yaz(Vector2(k.get_center().x, k.position.y + 32.0), "..." if tus_sec == i else C.tus_adi(i), 24, Color(1, 0.86, 0.55), k.size.x)
		_yaz(Vector2(k.get_center().x, k.position.y + 54.0), C.MUHURLER[i], 15, KAGIT, k.size.x)
		_yaz(Vector2(k.get_center().x, k.position.y + 73.0), L.t(String(CastAnim.SEALS[C.MUHURLER[i]]["tr"])), 13, Color(KAGIT, 0.65), k.size.x)
	_yaz(Vector2(mx, size.y - 24.0), L.t("Esc: bırak   ·   Mühre tıkla: tuşunu değiştir"), 16, Color(1, 1, 1, 0.75), 900.0)
