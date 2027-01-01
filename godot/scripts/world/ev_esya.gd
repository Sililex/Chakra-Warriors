extends Node
## Evini döşe (2026-12-25, oyuncu önerisi "Build Your Legacy: own a house, decorate it"): masadaki defterden katalog açılır, oda
## tavandan görünür, eşya fareyle yerine konur / çevrilir / taşınır / satılır. Yerleşim kayıtta durur (profile["ev_esya"]), oda her
## kurulduğunda aynı yere gelir. Döşenmiş ev huzur verir: kendi yatağında uyuyunca dinç kalkarsın.
const YOL := "res://assets/world_bl/interiors/f/f_%s.glb"
const KAT := [
	{"id": "kaidan", "f": "konoha_tansu", "ad": "Kaidan Tansu", "not": "Basamaklı dolap", "fiyat": 1200, "huzur": 9},
	{"id": "tansu", "f": "cab", "ad": "Tansu", "not": "Kapaklı dolap", "fiyat": 700, "huzur": 5},
	{"id": "kitaplik", "f": "shelf_full", "ad": "Hondana", "not": "Dolu kitaplık", "fiyat": 900, "huzur": 7},
	{"id": "raf", "f": "shelf_low", "ad": "Tana", "not": "Sade raf", "fiyat": 450, "huzur": 4},
	{"id": "tomar", "f": "scroll", "ad": "Makimono-dana", "not": "Parşömen rafı", "fiyat": 850, "huzur": 6},
	{"id": "kavanoz", "f": "jar", "ad": "Kusuri-dana", "not": "Şifalı ot rafı", "fiyat": 800, "huzur": 6},
	{"id": "sandik", "f": "chest", "ad": "Nagamochi", "not": "Ahşap sandık", "fiyat": 400, "huzur": 3},
	{"id": "deri_sandik", "f": "trunk", "ad": "Kawa-bako", "not": "Deri sandık", "fiyat": 480, "huzur": 4},
	{"id": "askı", "f": "cloth", "ad": "Ikō", "not": "Kıyafet askısı", "fiyat": 520, "huzur": 5},
	{"id": "harita", "f": "map", "ad": "Chizu-ban", "not": "Harita panosu", "fiyat": 600, "huzur": 5},
	{"id": "byobu", "f": "screen", "ad": "Byōbu", "not": "Açık renk paravan", "fiyat": 650, "huzur": 6},
	{"id": "byobu_kahve", "f": "screen_v2", "ad": "Byōbu", "not": "Kahverengi paravan", "fiyat": 650, "huzur": 6},
	{"id": "byobu_mavi", "f": "screen_v3", "ad": "Byōbu", "not": "Mavi paravan", "fiyat": 650, "huzur": 6},
	{"id": "shoji", "f": "divider", "ad": "Shōji", "not": "Kâğıt bölme", "fiyat": 550, "huzur": 4},
	{"id": "saksi", "f": "plant", "ad": "Hachiue", "not": "Saksı bitkisi", "fiyat": 150, "huzur": 5},
	{"id": "andon", "f": "lantern", "ad": "Andon", "not": "Yer feneri (ışık verir)", "fiyat": 260, "huzur": 7, "isik": true},
	{"id": "zataku", "f": "low", "ad": "Zataku", "not": "Alçak masa", "fiyat": 300, "huzur": 3},
	{"id": "col_masa", "f": "suna_low_table", "ad": "Suna Chabudai", "not": "Çöl işi çay masası", "fiyat": 900, "huzur": 8},
	{"id": "masa", "f": "table", "ad": "Tsukue", "not": "Yüksek masa", "fiyat": 350, "huzur": 3},
	{"id": "yazi", "f": "desk", "ad": "Bundai", "not": "Yazı masası", "fiyat": 500, "huzur": 5},
	{"id": "komodin", "f": "nightstand", "ad": "Kodansu", "not": "Komodin", "fiyat": 220, "huzur": 3},
	{"id": "tabure", "f": "stool", "ad": "Koshikake", "not": "Tabure", "fiyat": 80, "huzur": 1},
	{"id": "sandalye", "f": "chair", "ad": "Isu", "not": "Sandalye", "fiyat": 150, "huzur": 2},
	{"id": "koltuk", "f": "kiri_leather_chair", "ad": "Kiri no Isu", "not": "Deri koltuk", "fiyat": 1600, "huzur": 10},
	{"id": "halter", "f": "kumo_halter", "ad": "Kumo no Omori", "not": "Halter sehpası", "fiyat": 1500, "huzur": 7},
	{"id": "kup", "f": "crock", "ad": "Mizugame", "not": "Su küpü", "fiyat": 120, "huzur": 2},
]
const EN_COK := 40
const KESIT := 2.35   # tavandan bakışta bu yüksekliğin üstü çizilmez (tavan, kiriş, asılı fener)

static var _inst: Node = null
static var _sec := 0


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func D() -> Array:
	if not Game.profile.get(_oda) is Array:
		Game.profile[_oda] = []
	return Game.profile[_oda]


static var _oda := "ev_esya"   # döşenen yer: ev ya da oyuncunun yılan ini ("in_esya"); en son kurulan oda
const IN_ORTA := Vector2(3.0, 66.0)   # inin atölyesi (oda koordinatı)


static func bilgi(id: String) -> Dictionary:
	for k in KAT:
		if String(k["id"]) == id:
			return k
	return {}


## Evin huzuru 0-100: her çeşit eşya kendi puanını verir, aynısından ikinci ve sonrası çok az ekler
static func huzur() -> int:
	var say := {}
	var t := 0.0
	for e in D():
		var b := bilgi(String(e["id"]))
		if b.is_empty():
			continue
		var n := int(say.get(b["id"], 0))
		say[b["id"]] = n + 1
		t += float(b["huzur"]) * (1.0 if n == 0 else 0.25)
	return clampi(int(t), 0, 100)


static func huzur_yazi(h: int) -> String:
	return T("Boş ev" if h < 8 else ("Sade" if h < 25 else ("Rahat" if h < 50 else ("Sıcak yuva" if h < 75 else "Gıpta edilen ev"))))


## Kendi yatağından kalkınca (Progress._sleep, HomeLife): huzurlu evde uyuyan dinç kalkar
static func uyandi() -> String:
	var h := huzur()
	if h < 8:
		return ""
	var sn := 240.0 + h * 6.0
	Buffs.add("dinc", sn, {"speed": 1.0 + h * 0.0006, "melee": 1.0 + h * 0.0008, "jutsu": 1.0 + h * 0.0008})
	return "\n\n" + T("%s: evinde deliksiz uyudun. %d dakika dinçsin (hız ve güç biraz artar).") % [huzur_yazi(h), int(sn / 60.0)]


# ------------------------------------------------------------------ odaya kurma
## Interiors.enter: ev odası kurulduktan sonra
static func kur(I: Node, oda := "ev_esya") -> void:
	_oda = oda
	for e in D():
		_koy(I, e)


static func _koy(I: Node, e: Dictionary) -> Node3D:
	var b := bilgi(String(e["id"]))
	if b.is_empty() or not ResourceLoader.exists(YOL % b["f"]):
		return null
	var n: Node3D = (load(YOL % b["f"]) as PackedScene).instantiate()
	n.name = "EvEsya"
	n.set_meta("ev_esya", e)
	I.room.add_child(n)
	n.global_position = I.L(float(e["x"]), float(e.get("y", 0.0)), float(e["d"]))
	n.rotation.y = float(e["r"])
	load("res://scripts/world/villages_bl.gd").vcol_fix(n)
	if n.find_children("*", "CollisionShape3D", true, false).is_empty():   # çarpışması modelde olmayan küçük eşya
		var k := _kutu(n)
		var sb := StaticBody3D.new()
		sb.collision_layer = 1
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = Vector3(maxf(0.1, k.size.x * 0.85), k.size.y, maxf(0.1, k.size.z * 0.85))
		cs.shape = sh
		cs.position = k.get_center()
		sb.add_child(cs)
		n.add_child(sb)
	for ap in n.find_children("*", "AnimationPlayer", true, false):   # kumaş / yaprak / fener hafif sallanır
		var l: PackedStringArray = ap.get_animation_list()
		if not l.is_empty():
			ap.get_animation(l[0]).loop_mode = Animation.LOOP_LINEAR
			ap.play(l[0])
			ap.seek(randf() * ap.get_animation(l[0]).length)
	if b.get("isik", false):
		var o := OmniLight3D.new()
		o.light_color = Color(1.0, 0.8, 0.5)
		o.light_energy = 0.9
		o.omni_range = 4.5
		o.position = Vector3(0, 0.4, 0)
		n.add_child(o)
	return n


## Modelin kendi eksenindeki sınır kutusu
static func _kutu(n: Node3D) -> AABB:
	var out := AABB()
	var ilk := true
	var ters := n.global_transform.affine_inverse()
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		if mi.mesh == null:
			continue
		var a: AABB = ters * (mi.global_transform * mi.mesh.get_aabb())
		out = a if ilk else out.merge(a)
		ilk = false
	return out


# ------------------------------------------------------------------ düzenleme (tavandan bakış)
var I: Node
var cam: Camera3D
var panel: Control
var sinir := Rect2(-4, 0, 8, 8)   # oda: x, d (metre)
var tas: Node3D = null            # taşınan eşya
var tas_e := {}
var yeni := false                 # henüz ödenmedi
var eski := {}                    # vazgeçince döneceği yer
var uygun := false
var kat_ok: StandardMaterial3D
var kat_yok: StandardMaterial3D
var kutu := AABB()
var yz_ipucu: Label
var yz_huzur: Label
var yz_para: Label
var yz_not: Label
var bt_al: Button
var bt_sat: Button
var bitti := false
var fare := Vector2(900, 500)


static func ac() -> void:
	var In = Interiors.inst
	if In == null or not (In.inside == "home_player" or In.inside == "snake_lab" and LegendPaths.sahip()) or In.busy or is_instance_valid(_inst):
		return
	Hud.close_dialog()
	_inst = load("res://scripts/world/ev_esya.gd").new()
	_inst.I = In
	In.room.add_child(_inst)


func _ready() -> void:
	name = "EvDose"
	process_mode = Node.PROCESS_MODE_ALWAYS
	kat_ok = _katman(Color(0.35, 1.0, 0.5, 0.28))
	kat_yok = _katman(Color(1.0, 0.2, 0.15, 0.42))
	await get_tree().physics_frame
	_olc()
	cam = Camera3D.new()
	I.room.add_child(cam)
	var h := 10.8
	var or_x := sinir.position.x + sinir.size.x * 0.5
	cam.global_position = I.L(or_x + sinir.size.y * 0.16, h, sinir.position.y + sinir.size.y * 0.5)   # sağdaki pencere odayı örtmesin
	cam.global_basis = Basis(Vector3.RIGHT, Vector3.FORWARD, Vector3.UP)   # aşağı bakar; ekranın üstü odanın dibi
	cam.near = h - KESIT
	cam.far = h + 1.0
	cam.fov = rad_to_deg(2.0 * atan((sinir.size.y * 0.5 + 0.5) / h))
	cam.make_current()
	_pencere()


func _katman(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = c
	return m


## Duvarlar: eşyaların üstünden (2.2 m) dört yöne ışın
func _olc() -> void:
	if _oda == "in_esya":   # yuvarlak atölye: sütunlar ışını keser, alan plandan
		sinir = Rect2(IN_ORTA - Vector2(7.0, 7.0), Vector2(14.0, 14.0))
		return
	var sp: PhysicsDirectSpaceState3D = I.room.get_world_3d().direct_space_state
	var o: Vector3 = I.L(0, 2.2, 3.4)
	var m := {}
	for y in [["sol", Vector3.LEFT], ["sag", Vector3.RIGHT], ["dip", Vector3.FORWARD], ["on", Vector3.BACK]]:
		var q := PhysicsRayQueryParameters3D.create(o, o + (y[1] as Vector3) * 14.0, 1)
		var r := sp.intersect_ray(q)
		m[y[0]] = o.distance_to(r["position"]) if not r.is_empty() else 4.0
	sinir = Rect2(-m["sol"], 3.4 - m["on"], m["sol"] + m["sag"], m["on"] + m["dip"])


func _pencere() -> void:
	var U = LazyFx.g("UI")
	var M = LazyFx.g("Menus")
	Game.ui_open = true
	Game.mouse(false)
	Hud.show_game_hud(false)
	panel = Control.new()
	panel.set_anchors_preset(Control.PRESET_FULL_RECT)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.theme = U.theme()
	Hud.dialog_layer.add_child(panel)
	var k: PanelContainer = U.panel()
	k.set_anchors_preset(Control.PRESET_RIGHT_WIDE)
	k.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	k.offset_left = -530
	k.offset_right = -30
	k.offset_top = 60
	k.offset_bottom = -60
	panel.add_child(k)
	var v: VBoxContainer = U.vbox(12)
	k.add_child(v)
	v.add_child(U.header(T("Evini döşe" if _oda == "ev_esya" else "İni döşe"), 26))
	yz_huzur = U.label("", 18, U.GOLD, HORIZONTAL_ALIGNMENT_LEFT, true)
	v.add_child(yz_huzur)
	yz_para = U.label("", 17, U.CREAM)
	v.add_child(yz_para)
	v.add_child(U.spacer(0, 6, false))
	_sec = clampi(_sec, 0, KAT.size() - 1)
	yz_not = U.label("", 16, U.MUTED, HORIZONTAL_ALIGNMENT_CENTER)
	v.add_child(M._arrow_row("Katalog", KAT.map(func(b): return String(b["ad"])), _sec, func(i: int):
		_sec = i
		_yaz()))
	v.add_child(yz_not)
	bt_al = U.primary("", func(): _al(), 380)
	v.add_child(bt_al)
	bt_sat = U.button("", func(): _sat(), 380)
	v.add_child(bt_sat)
	v.add_child(U.spacer())
	yz_ipucu = U.label("", 15, U.MUTED)
	yz_ipucu.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	yz_ipucu.custom_minimum_size = Vector2(380, 130)
	v.add_child(yz_ipucu)
	v.add_child(U.primary(T("Bitti"), func(): _kapat(), 380))
	_yaz()


func _yaz() -> void:
	if not is_instance_valid(yz_huzur):
		return
	var h := huzur()
	yz_huzur.text = T("Huzur: %d / 100  ·  %s") % [h, huzur_yazi(h)]
	yz_para.text = "%s Ryō" % str(int(Game.profile.get("ryo", 0)))
	var b: Dictionary = KAT[_sec]
	yz_not.text = "%s   ·   %s" % [T(String(b["not"])), T("huzur +%d") % int(b["huzur"])]
	bt_al.text = T("Satın al ve yerleştir (%d Ryō)") % int(b["fiyat"])
	bt_al.disabled = is_instance_valid(tas) or int(Game.profile.get("ryo", 0)) < int(b["fiyat"]) or D().size() >= EN_COK
	bt_sat.visible = is_instance_valid(tas) and not yeni
	if bt_sat.visible:
		bt_sat.text = T("Sat (%d Ryō)") % (int(bilgi(String(tas_e["id"]))["fiyat"]) / 2)


func _al() -> void:
	if is_instance_valid(tas):
		return
	var b: Dictionary = KAT[_sec]
	tas_e = {"id": b["id"], "x": sinir.position.x + sinir.size.x * 0.75, "d": sinir.position.y + sinir.size.y * 0.7, "r": 0.0}
	yeni = true
	tas = _koy(I, tas_e)
	if tas == null:
		return
	_tut()


func _tut() -> void:
	kutu = _kutu(tas)
	for sb in tas.find_children("*", "StaticBody3D", true, false):   # elde: çarpmaz, kendi sorgusuna girmez
		sb.set_meta("kat", sb.collision_layer)
		sb.collision_layer = 0
	_yaz()


func _birak_yere() -> void:
	for sb in tas.find_children("*", "StaticBody3D", true, false):
		sb.collision_layer = int(sb.get_meta("kat", 1))
	for mi in tas.find_children("*", "MeshInstance3D", true, false):
		mi.material_overlay = null
	tas = null
	tas_e = {}
	eski = {}
	yeni = false
	_yaz()


func _sat() -> void:
	if not is_instance_valid(tas) or yeni:
		return
	var para := int(bilgi(String(tas_e["id"]))["fiyat"]) / 2
	Progress.add_ryo(para)
	Sfx.play("coin")
	D().erase(tas_e)
	tas.queue_free()
	tas = null
	tas_e = {}
	eski = {}
	_yaz()


func _vazgec() -> void:
	if not is_instance_valid(tas):
		return
	if yeni:
		tas.queue_free()
		tas = null
		tas_e = {}
		yeni = false
		_yaz()
		return
	for k in eski:
		tas_e[k] = eski[k]
	_yerles()
	_birak_yere()


func _yerles() -> void:
	tas.global_position = I.L(float(tas_e["x"]), float(tas_e.get("y", 0.0)), float(tas_e["d"]))
	tas.rotation.y = float(tas_e["r"])


## Farenin yerdeki noktası: (x, d)
func _yer(m: Vector2) -> Vector2:
	var o := cam.project_ray_origin(m)
	var y := cam.project_ray_normal(m)
	var z: float = I.L(0, 0.05, 0).y
	if absf(y.y) < 0.01:
		return Vector2.ZERO
	var p := o + y * ((z - o.y) / y.y)
	var l: Vector3 = p - I.L(0, 0, 0)
	return Vector2(l.x, -l.z)


## İnin zemini basamaklı (ustanın sekisi): eşyanın altındaki yükseklik
func _zemin(x: float, d: float) -> float:
	var r: Dictionary = I.room.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(I.L(x, 2.0, d), I.L(x, -0.5, d), 1))
	var y: float = r["position"].y - I.L(0, 0, 0).y if not r.is_empty() else 0.0
	return snappedf(y, 0.01) if y < 0.6 else 0.0


## Yeri tutan bir şey var mı; "" = konabilir, yoksa sebebi
func _engel() -> String:
	var t := tas.global_transform
	for kx in [kutu.position.x, kutu.end.x]:
		for kz in [kutu.position.z, kutu.end.z]:
			var l: Vector3 = t * Vector3(kx, 0, kz) - I.L(0, 0, 0)
			if l.x < sinir.position.x - 0.02 or l.x > sinir.end.x + 0.02 or -l.z < sinir.position.y - 0.02 or -l.z > sinir.end.y + 0.02:
				return "Duvara giriyor"
	var or_l: Vector3 = t * kutu.get_center() - I.L(0, 0, 0)
	var mer := Vector2(or_l.x, -or_l.z)
	var yar := Vector2(kutu.size.x, kutu.size.z).rotated(-tas.rotation.y).abs() * 0.5   # kaba yarı boy
	yar = yar.max(Vector2.ONE * 0.2)
	var alan := Rect2(mer - yar, yar * 2.0)
	if _oda == "in_esya":
		var ag: Array = LazyFx.g("YilanIni").agiz("atolye", "kavsak2")
		var kp := Vector2(ag[0].x, ag[0].y - 4.0)
		if mer.distance_to(kp) < 2.2 + maxf(yar.x, yar.y):
			return "Kapının önü boş kalmalı"
		if mer.distance_to(IN_ORTA) > 9.6 - maxf(yar.x, yar.y):
			return "Duvara giriyor"
	elif alan.intersects(Rect2(-0.95, -0.5, 1.9, 3.0)):
		return "Kapının önü boş kalmalı"
	var sf: float = I.L(0, 0, 0).z
	for it in I.items:   # yatak, sofra, masa, beşik: başına geçilebilsin
		var ip: Vector3 = it["pos"]
		if String(it.get("kind", "")) != "exit" and Vector2(ip.x - I.L(0, 0, 0).x, sf - ip.z).distance_to(mer) < 0.75 + minf(yar.x, yar.y):
			return "Buradaki eşyanın önünü kapatıyor"
	var hl = HomeLife.cur
	var tb := Vector2(0.0, sinir.end.y * 0.5 + 0.5)
	if is_instance_valid(hl):
		tb = hl._table()
	if _oda == "ev_esya" and alan.intersects(Rect2(tb.x - 1.55, tb.y - 1.25, 3.1, 2.5)):
		return "Sofranın yeri: aile burada oturuyor"
	var sh := BoxShape3D.new()
	sh.size = (kutu.size - Vector3(0.06, 0.14, 0.06)).max(Vector3.ONE * 0.05)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = sh
	q.transform = t * Transform3D(Basis.IDENTITY, kutu.get_center() + Vector3(0, 0.07, 0))
	q.collision_mask = 1
	if not I.room.get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty():
		return "Başka bir eşyaya değiyor"
	return ""


func _process(_dt: float) -> void:
	if bitti:
		return
	if not is_instance_valid(panel) or not is_instance_valid(I) or not I.inside in ["home_player", "snake_lab"]:   # Esc ile kapandı / evden çıkıldı
		_kapat()
		return
	if Game.player:
		Game.player.input_locked = maxf(Game.player.input_locked, 0.3)
	if not is_instance_valid(tas):
		yz_ipucu.text = T("Eşyaya tıkla: yerini değiştir.\nKatalogdan ◀ ▶ ile seç, satın al ve yerine koy.")
		return
	var p := _yer(fare)
	tas_e["x"] = snappedf(clampf(p.x, sinir.position.x, sinir.end.x), 0.05)
	tas_e["d"] = snappedf(clampf(p.y, sinir.position.y, sinir.end.y), 0.05)
	if _oda == "in_esya":
		tas_e["y"] = _zemin(float(tas_e["x"]), float(tas_e["d"]))
	_yerles()
	var e := _engel()
	uygun = e == ""
	for mi in tas.find_children("*", "MeshInstance3D", true, false):
		mi.material_overlay = kat_ok if uygun else kat_yok
	yz_ipucu.text = (T(e) + "\n\n" if e != "" else "") + T("Sol tık: yerine koy\nTekerlek: çevir\nSağ tık: vazgeç")


func _input(ev: InputEvent) -> void:
	if ev is InputEventMouse:
		fare = ev.position


func _unhandled_input(ev: InputEvent) -> void:
	if bitti or not ev is InputEventMouseButton or not ev.pressed:
		return
	get_viewport().set_input_as_handled()
	match ev.button_index:
		MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN:
			if is_instance_valid(tas):
				tas_e["r"] = wrapf(float(tas_e["r"]) + deg_to_rad(15.0 if ev.button_index == MOUSE_BUTTON_WHEEL_UP else -15.0), -PI, PI)
		MOUSE_BUTTON_RIGHT:
			_vazgec()
		MOUSE_BUTTON_LEFT:
			if is_instance_valid(tas):
				koy_tasinan()
			else:
				_sec_tikla(ev.position)


## Eldeki eşyayı bulunduğu yere koy (uygunsa); yeni alınan burada ödenir
func koy_tasinan() -> bool:
	if not is_instance_valid(tas) or not uygun:
		Sfx.play("step")
		return false
	if yeni:
		Progress.add_ryo(-int(bilgi(String(tas_e["id"]))["fiyat"]))
		D().append(tas_e)
		Sfx.play("coin")
	else:
		Sfx.play("step")
	_birak_yere()
	return true


func _sec_tikla(m: Vector2) -> void:
	var p := _yer(m)
	var en: Node3D = null
	var en_u := 1e9
	for c in I.room.get_children():
		if not c.has_meta("ev_esya"):
			continue
		var k := _kutu(c).grow(0.05)
		var l: Vector3 = (c as Node3D).global_transform.affine_inverse() * I.L(p.x, 0.05, p.y)
		if l.x >= k.position.x and l.x <= k.end.x and l.z >= k.position.z and l.z <= k.end.z:
			var u := Vector2(l.x, l.z).length()
			if u < en_u:
				en_u = u
				en = c
	if en == null:
		return
	tas = en
	tas_e = en.get_meta("ev_esya")
	eski = {"x": tas_e["x"], "d": tas_e["d"], "r": tas_e["r"]}
	yeni = false
	Sfx.play("step")
	_tut()


func _kapat() -> void:
	if bitti:
		return
	if is_instance_valid(tas):
		_vazgec()
	bitti = true
	if is_instance_valid(panel):
		Hud.close_dialog()
	Game.ui_open = false
	Hud.show_game_hud(true)
	if Game.player:
		Game.player.input_locked = 0.0
		if Game.player.get("cam"):
			Game.player.cam.make_current()
		Game.mouse(true)
	if is_instance_valid(cam):
		cam.queue_free()
	Game.save_soon()
	_inst = null
	queue_free()
