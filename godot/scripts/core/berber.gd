extends ScenePoser
## BERBER (kullanıcı 2026-12-25: "Hair salon, real place for hair change instead of a button in interface", "her köye lazım"):
## saç arayüzden değil, köyün berberinde koltuğa oturarak değişir. Oda: Interiors._berber + plan/blender/konoha2/ic_berber.py,
## bina: plan/berber_yeri.py. Koltukta seçilen saç gerçek karakterde anında görünür; berber makasla çalışır, kesikler yere düşer.
## Kaçak ninja sığınakta aynasız, kendi eliyle keser (kendin).

const UCRET := 60
const KOLTUK := Vector2(1.30, 5.2)     # oda yereli: x, derinlik
const OTURAK := 0.50                   # oturağın üstü (m)
const AD := {"konoha": "Sōji", "suna": "Sunao", "kiri": "Minamo", "kumo": "Haruyo", "iwa": "Gonta", "ame": "Shizuku", "kusa": "Kusabue", "taki": "Nagare",
	"oto": "Neiro", "shimo": "Fuyuki", "yu": "Yukemura", "tani": "Sawano", "nami": "Isohiko", "tetsu": "Kanetsugu", "uzushio": "Uzuha"}
const SELAM := {
	"konoha": "Hoş geldin. Dün bir genin saçında kunai unutmuş; seninki daha kolay görünüyor.",
	"suna": "Gel, otur. Önce kumu silkeleyelim, sonra saça bakarız.",
	"kiri": "Sis saçı ağırlaştırır. Otur da hafifletelim.",
	"kumo": "Bu yükseklikte kötü kesilmiş saç gözüne girer. Bana bırak.",
	"iwa": "Taş ustası babamdı, ben saçı yontuyorum. Otur.",
	"ame": "Islanmış yine. Merak etme, burada herkes ıslak gelir.",
	"kusa": "Saç da ot gibidir; doğru yerden kesersen güzel çıkar.",
	"taki": "Şelalenin sesinden seni duymadım. Otur, bir bakalım.",
	"oto": "Makasın sesini dinle. İyi kesimin ritmi vardır.",
	"shimo": "Kapıyı kapat, soğuk giriyor. Kulaklarını açıkta bırakmam, korkma.",
	"yu": "Kaplıcadan mı geliyorsun? Saç yumuşamış, tam vakti.",
	"tani": "Vadinin rüzgârı kaç düğüm atmış böyle... Otur.",
	"nami": "Tuzlu su saçı yakar. Haftada bir uğra derim.",
	"tetsu": "Burada bıçaklar kılıç, makaslar da kılıç gibi keskindir. Kıpırdama.",
	"uzushio": "Kırmızı saç görmeyeli çok oldu. Otur, sana da bir şey düşünürüz."}

static var _i: Node
var acik := false
var kendin := false
var usta: Node3D = null
var usta_yer := Transform3D()
var kam: Camera3D
var kat: CanvasLayer
var liste: VBoxContainer
var tamam: Button
var eski := {}
var bas := Vector3.ZERO            # yüzün ortası (oturunca ölçülür)
var otur := Vector3.ZERO           # modelin oturunca aldığı yerel konum
var bakis := 0
var bolum := "Saç"                  # BOLUM
var kes := 0.0                     # makas çalışıyor (sn)
var makas: Array = []
var tarak: MeshInstance3D
var kesik: Array = []              # [düğüm, hız, ömür]


const BOLUM := ["Saç", "Hazır Takımlar", "Yüz", "Göz", "Kaş", "Burun", "Ağız", "Kulak", "Beden", "Renk"]
## Berberde değişebilen her şey (cinsiyet hariç): vazgeçince bunlar geri konur
const DEGISEN := ["hair_style", "hair", "beard", "face_paint", "face_paint_col", "vr", "skin", "eye", "vr_set_FaceSet", "vr_set_EyeSet", "vr_set_EyeballSet"]


static func T(s: String) -> String:
	return LazyFx.g("Lang").t(s)


static func I() -> Node:
	if _i == null or not is_instance_valid(_i):
		_i = LazyFx.g("Berber").new()
		_i.name = "Berber"
		Game.get_tree().current_scene.add_child(_i)
	return _i


static func ad(vid: String) -> String:
	return T("Berber %s") % AD.get(vid, "Sōji")


# ------------------------------------------------------------------ kapıdaki tabela
static func tabela(kok: Node, vid: String, kapi: Vector3, yon: float) -> void:
	var y := "res://assets/world_bl/konoha2/k2_berber_tabela_%s.glb" % vid
	if not ResourceLoader.exists(y):
		return
	var n: Node3D = (load(y) as PackedScene).instantiate()
	kok.add_child(n)
	var p := kapi + Basis(Vector3.UP, yon) * Vector3(1.15, 0, -0.5)   # kapı ile yandaki tente / tezgâh arası
	n.global_transform = Transform3D(Basis(Vector3.UP, yon), Vector3(p.x, Game.terrain_height(p.x, p.z), p.z))
	for m in n.find_children("*", "GeometryInstance3D", true, false):
		m.visibility_range_end = 220.0


# ------------------------------------------------------------------ konuşma
func konus(it: Dictionary) -> void:
	if acik or MissionWork.I().busy_run:
		return
	var vid := String(it.get("vid", "konoha"))
	Hud.dialog(ad(vid), T(SELAM.get(vid, SELAM["konoha"])), [
		{"label": T("Koltuğa otur (%d Ryō)") % UCRET, "cb": func(): ac(it)}])


func ac(it: Dictionary) -> void:
	var pl = Game.player
	if acik or pl == null:
		return
	kendin = bool(it.get("kendin", false))
	if not kendin and int(Game.profile["ryo"]) < UCRET:
		Hud.dialog(ad(String(it.get("vid", "konoha"))), T("Kesim %d Ryō. Paran olunca gel, saçın bir yere kaçmaz.") % UCRET, [])
		return
	acik = true
	MissionWork.I().busy_run = true
	var lk: Dictionary = Game.profile["look"]
	LazyFx.g("Gear").ensure_vr(lk)   # eski kayıtta yüz ayrıntısı yazılı değilse şimdiki yüzü yazılır
	lk["vr_g"] = String(lk.get("gender", "m"))   # yoksa yaratıcı satırları yüzü baştan zarla kurar
	if CharacterModel.VROID_ON and not String(lk.get("hair_style", "")).begins_with("vh:") and String(lk.get("hair_style", "")) != "kel":
		CharacterModel.settle_hair(lk)
	bolum = "Saç"
	eski = lk.duplicate(true)
	usta = it.get("npc") if it.get("npc") != null and is_instance_valid(it.get("npc")) else null
	Hud.close_dialog()
	Game.ui_open = true
	pl.input_locked = 9999.0
	pl.velocity = Vector3.ZERO
	pl.set("scene_hold", true)
	var II = Interiors.inst
	if not kendin:
		await II._fade(1.0, 0.22)
		pl.set_physics_process(false)
		II._teleport(II.L(KOLTUK.x, 0.0, KOLTUK.y), -90.0)
		if usta:
			usta_yer = usta.global_transform
			usta.set_physics_process(false)
			_usta_gec(1.0)
			_pose(usta, "kes", {"anim": "idle"})
		otur = Vector3.ZERO
		_yerlestir()
		await get_tree().create_timer(0.45).timeout
		# kalça oturağın ortasına (Kage koltuğundaki yol): klip oturunca ölç, modeli o kadar kaydır
		var hp := _bone(pl, "Hips")
		var hedef: Vector3 = II.L(KOLTUK.x - 0.04, OTURAK + 0.09 * pl.model.age_scale, KOLTUK.y)
		otur = pl.global_transform.basis.inverse() * (hedef - hp)
		_yerlestir()
	else:
		_pose(pl, "kendi", {"anim": "idle"})
	await get_tree().process_frame
	bas = _bone(pl, "Head") + Vector3.UP * 0.06 * pl.model.age_scale
	_makas_kur()
	kam = Camera3D.new()
	get_tree().current_scene.add_child(kam)
	kam.fov = 34.0
	bakis = 0
	_kamera()
	kam.current = true
	Hud.show_game_hud(false)
	Game.mouse(false)
	_ui()
	if not kendin:
		await II._fade(0.0, 0.25)


## Modeli koltuğa oturt (saç her değişince model yeniden kurulur: aynı oturuş yeniden verilir)
func _yerlestir() -> void:
	var pl = Game.player
	if kendin:
		return
	pl.facing = -PI / 2.0
	pl.model.transform = Transform3D(Basis(Vector3.UP, pl.facing).scaled(Vector3.ONE * pl.model.age_scale), otur)
	pl.model.overlay.foot_ik = false
	pl.model.play("sit", 0.0)


## İkinci koltuktaki müşteri: koltuğun gövdesi onu arkaya itiyordu; oyuncudaki gibi kalçası oturağın ortasına getirilir
static func oturt(n: Node3D, koltuk: Vector3) -> void:
	await n.get_tree().create_timer(0.1).timeout
	if not is_instance_valid(n) or n.get("model") == null:
		return
	n.set_physics_process(false)
	n.global_position = koltuk
	n.model.overlay.foot_ik = false
	_oyna(n, "sit", 0.0)
	await n.get_tree().create_timer(0.45).timeout
	if not is_instance_valid(n) or n.model.skel == null:
		return
	var hp: Vector3 = n.model.skel.global_transform * n.model.skel.get_bone_global_pose(n.model.skel.find_bone("Hips")).origin
	n.model.position += n.global_transform.basis.inverse() * (koltuk + Vector3(-0.04, OTURAK + 0.09 * n.model.age_scale, 0.0) - hp)


## Berber koltuğun arka yanında durur: önden bakınca kolları yüzün önüne girmez; sağdan bakışta öteki yana geçer
var yan := 1.0
func _usta_gec(y: float) -> void:
	yan = y
	var on := _fd(Game.player)
	var sag := on.cross(Vector3.UP).normalized()
	usta.global_position = Interiors.inst.L(KOLTUK.x, 0.03, KOLTUK.y) - on * 0.46 + sag * 0.60 * y
	var d := on * 0.46 - sag * 0.60 * y
	_face(usta, atan2(-d.x, -d.z))


const BAKIS := ["Önden", "Sağdan", "Soldan", "Arkadan"]
func _kamera() -> void:
	var pl = Game.player
	var a: float = [0.22, -1.25, 1.25, PI - 0.25][bakis]
	var f: Vector3 = _fd(pl).rotated(Vector3.UP, a)
	var uz := (1.62 if bolum in ["Saç", "Hazır Takımlar", "Renk"] else 2.3 if bolum == "Beden" else 1.05) * lerpf(1.0, pl.model.age_scale, 0.5)
	kam.global_position = bas + f * uz + Vector3.UP * (0.95 if bakis == 3 else 0.12)   # arkadan: koltuğun arkalığının üstünden
	kam.look_at(bas - Vector3.UP * 0.05, Vector3.UP)
	kam.h_offset = 0.30 * uz / 1.62
	ScenePoser.kamera_kapa()
	if usta and is_instance_valid(usta) and usta.model:
		_usta_gec(-1.0 if bakis == 1 else 1.0)
		usta.model.visible = bakis != 3   # arkadan bakışta berber önü kapatmasın
	for m in makas + [tarak]:
		if is_instance_valid(m):
			m.visible = bakis != 3


# ------------------------------------------------------------------ makas, tarak, düşen kesikler
func _makas_kur() -> void:
	makas.clear()
	for s in [-1.0, 1.0]:
		var b := MB.new()
		b.add("box", Vector3(0.004 * s, 0, 0.065), Vector3(0.007, 0.003, 0.13), Color(0.78, 0.81, 0.85))
		b.add("box", Vector3(-0.012 * s, 0, -0.03), Vector3(0.007, 0.004, 0.07), Color(0.62, 0.65, 0.7), Vector3(0, 16.0 * s, 0))
		for q in 8:
			var a := q * TAU / 8.0
			b.add("box", Vector3(-0.026 * s + cos(a) * 0.017, 0, -0.075 + sin(a) * 0.02), Vector3(0.007, 0.005, 0.015), Color(0.16, 0.14, 0.14), Vector3(0, -rad_to_deg(a), 0))
		makas.append(_mesh(b))
	var t := MB.new()
	t.add("box", Vector3(0, 0.012, 0), Vector3(0.006, 0.012, 0.16), Color(0.55, 0.36, 0.18))
	for q in 14:
		t.add("box", Vector3(0, -0.006, -0.072 + q * 0.0111), Vector3(0.004, 0.026, 0.004), Color(0.62, 0.42, 0.22))
	tarak = _mesh(t)


func _make(n: Node3D, s: Dictionary) -> Dictionary:
	var t: float = float(s["t"])
	if String(s["k"]) == "kes":   # berber: sol elde tarak saçı kaldırır, sağ elde makas uçta çalışır
		var on: Vector3 = _fd(Game.player)
		var sag: Vector3 = on.cross(Vector3.UP).normalized()
		var gez: float = sin(t * 0.8) * 0.05
		var is_: float = 1.0 if kes > 0.0 else 0.35
		var b0: Vector3 = bas if bas != Vector3.ZERO else n.global_position + _fd(n) * 0.7 + Vector3.UP * 1.15
		var y1: Vector3 = b0 + sag * yan * 0.20 + on * (0.01 + gez * 0.5) + Vector3.UP * (0.05 + gez + sin(t * 9.0) * 0.008 * is_)          # başın yanı
		var y2: Vector3 = b0 + sag * yan * 0.07 - on * 0.19 + Vector3.UP * (0.12 + 0.05 * absf(sin(t * 1.7)) * is_)      # başın arkası
		s["r"] = y1 if yan > 0.0 else y2
		s["l"] = y2 if yan > 0.0 else y1
		var kol := _ik(n, "Right", s["r"], 10.0)
		kol.append_array(_ik(n, "Left", s["l"], 10.0))
		return {"arms": kol, "fL": GRIP, "fR": GRIP, "spine": 10.0, "neck": 20.0}
	if String(s["k"]) == "kendi":   # kendi saçını keser: sağ el şakakta
		var sg: Vector3 = _fd(n).cross(Vector3.UP).normalized()
		var b1: Vector3 = _bone(n, "Head") + Vector3.UP * 0.05
		s["r"] = b1 + sg * 0.19 + _fd(n) * 0.05 + Vector3.UP * 0.02 * sin(t * 2.0)
		s["l"] = b1 - sg * 0.17 + _fd(n) * 0.06 + Vector3.UP * 0.05
		var k2 := _ik(n, "Right", s["r"], 0.0)
		k2.append_array(_ik(n, "Left", s["l"], 0.0))
		return {"arms": k2, "fL": GRIP, "fR": GRIP, "spine": 2.0, "neck": 4.0}
	return super(n, s)


func _process(dt: float) -> void:
	if not acik:
		return
	_apply_poses(dt)
	kes = maxf(0.0, kes - dt)
	var el = usta if not kendin else Game.player
	if el != null and is_instance_valid(el) and st.has(el) and st[el].has("r") and makas.size() == 2:
		var r: Vector3 = st[el]["r"]   # elin gittiği nokta (kemik burada okununca kol hâlâ aşağıda görünüyor: makas belde kalıyordu)
		var l: Vector3 = st[el]["l"]
		var ic: Vector3 = (bas + Vector3.UP * 0.05 - r).normalized()
		var ac_: float = (0.10 + 0.22 * absf(sin(Time.get_ticks_msec() * 0.022))) if kes > 0.0 else 0.12
		for i in 2:
			_aim(makas[i], r + ic * 0.07, r + ic * 0.3)
			makas[i].rotate_object_local(Vector3.UP, ac_ * (1.0 if i == 0 else -1.0))
		_aim(tarak, l + (bas - l).normalized() * 0.06, l + (bas - l).normalized() * 0.06 + _fd(el) * 0.3)
	for k in kesik.duplicate():
		var n: Node3D = k[0]
		k[1] += Vector3(0, -5.2 * dt, 0)
		k[1] *= 1.0 - 1.6 * dt
		k[2] -= dt
		n.global_position += k[1] * dt
		n.rotate_x(dt * 5.0)
		if k[2] <= 0.0:
			kesik.erase(k)
			n.queue_free()


func _kesik_dok(renk: Color) -> void:
	for i in 12:
		var b := MB.new()
		b.add("box", Vector3.ZERO, Vector3(0.007, 0.004, randf_range(0.03, 0.07)), renk.darkened(randf_range(0.0, 0.25)))
		var n := _mesh(b)
		var a := randf() * TAU
		n.global_position = bas + Vector3(cos(a) * 0.13, randf_range(-0.02, 0.12), sin(a) * 0.13)
		n.rotation = Vector3(randf() * 3.0, a, 0)
		kesik.append([n, Vector3(cos(a) * 0.35, randf_range(0.1, 0.5), sin(a) * 0.35), randf_range(0.7, 1.1)])


## Seçim değişti: berber makası çalıştırır, model yeni saçla yeniden kurulur
func _degis() -> void:
	if bolum != "Saç":   # yüz / beden: makas çalışmaz, saç dökülmez
		Sfx.play("cloth", bas, 0.3, 1.2)
		_kur()
		if bolum == "Beden" or bolum == "Hazır Takımlar":
			_yuz_olc()
		_tamam_yaz()
		return
	_kesik_dok(Color(eski.get("hair", Color(0.2, 0.15, 0.1))))
	kes = 0.8
	Sfx.play("blade", bas, 0.28, 1.9)
	get_tree().create_timer(0.17).timeout.connect(func(): Sfx.play("blade", bas, 0.24, 2.15))
	_kur()
	_liste_kur.call_deferred()


func _kur() -> void:
	var pl = Game.player
	LazyFx.g("Gear").apply_look(Game.profile)
	var poz: Dictionary = st.get(pl, {})
	st.erase(pl)
	pl.rebuild_model()
	_yerlestir()
	if kendin and not poz.is_empty():
		st[pl] = {"k": "kendi", "t": 0.5, "anim": "idle"}


## Beden boyu değişince baş başka yere gelir: kamera ve makas yeni yüzü bulsun
func _yuz_olc() -> void:
	await get_tree().create_timer(0.12).timeout
	if not acik or not is_instance_valid(kat):
		return
	bas = _bone(Game.player, "Head") + Vector3.UP * 0.06 * Game.player.model.age_scale
	_kamera()


func _degisti() -> bool:
	var l: Dictionary = Game.profile["look"]
	for k in DEGISEN + CharacterModel.SAC2_KEYS:
		if str(l.get(k, "")) != str(eski.get(k, "")):
			return true
	return false


# ------------------------------------------------------------------ pencere
func _ui() -> void:
	var U = LazyFx.g("UI")
	kat = CanvasLayer.new()
	kat.layer = 20
	add_child(kat)
	var k := PanelContainer.new()
	k.add_theme_stylebox_override("panel", U.glass(16, 22, 0.8))
	k.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	k.position = Vector2(-620, -400)
	k.custom_minimum_size = Vector2(560, 800)
	kat.add_child(k)
	var v: VBoxContainer = U.vbox(12)
	k.add_child(v)
	v.add_child(U.header(T("BERBER") if not kendin else T("AYNA"), 24))
	var sc := ScrollContainer.new()
	sc.custom_minimum_size = Vector2(516, 610)
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(sc)
	liste = U.vbox(10)
	liste.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(liste)
	var h = U.hbox(12)
	v.add_child(h)
	tamam = U.button("", func(): bitir(true), 250)
	h.add_child(tamam)
	h.add_child(U.button(T("Vazgeç [Esc]"), func(): bitir(false), 240))
	_liste_kur()


func _liste_kur() -> void:
	if not is_instance_valid(liste):
		return
	for c in liste.get_children():
		c.queue_free()
	var M = LazyFx.g("Menus")
	liste.add_child(M._arrow_row("Bakış", BAKIS.map(func(b): return T(b)), bakis, func(i):
		bakis = i
		_kamera()
		_liste_kur.call_deferred()))
	liste.add_child(M._arrow_row("Bölüm", BOLUM.map(func(b): return T(b)), maxi(0, BOLUM.find(bolum)), func(i):
		bolum = BOLUM[i]
		_kamera()
		_liste_kur.call_deferred()))
	if bolum == "Saç" or not CharacterModel.VROID_ON or Game.profile["look"].get("no_vr", false):
		M._hair_panel(liste, Game.profile["look"], _degis)
	else:
		M.berber_bolum(liste, Game.profile["look"], bolum, _degis, func(): _liste_kur.call_deferred())
	_tamam_yaz()


func _tamam_yaz() -> void:
	tamam.text = (T("Böyle güzel") if kendin else T("Böyle güzel (%d Ryō)") % UCRET) if _degisti() else T("Kalk")


func _input(e: InputEvent) -> void:
	if acik and is_instance_valid(kat) and e is InputEventKey and e.pressed and not e.echo and e.keycode == KEY_ESCAPE:
		get_viewport().set_input_as_handled()
		bitir(false)


func bitir(kabul: bool) -> void:
	if not acik or not is_instance_valid(kat):
		return
	kat.queue_free()
	kat = null
	var pl = Game.player
	var II = Interiors.inst
	var oldu := _degisti()
	if not kabul and oldu:
		var l: Dictionary = Game.profile["look"]
		for k in DEGISEN + CharacterModel.SAC2_KEYS:
			if eski.has(k):
				l[k] = eski[k]
			else:
				l.erase(k)
		_kur()
	if kabul and oldu and not kendin:
		Progress.add_ryo(-UCRET)
		Sfx.play("coin", bas, 0.7, 1.0)
	if not kendin and II != null:
		await II._fade(1.0, 0.22)
	for m in makas + [tarak]:
		if is_instance_valid(m):
			m.queue_free()
	makas.clear()
	for k in kesik:
		k[0].queue_free()
	kesik.clear()
	st.erase(pl)
	pl.model.overlay.set_pose("cast", 0.0)
	pl.model.overlay.cast_pose = {}
	pl.model.overlay.foot_ik = true
	pl.model.position = Vector3.ZERO
	if not kendin and II != null and II.inside != "":
		II._teleport(II.L(0.15, 0.05, KOLTUK.y - 0.6), 0.0)
		pl.set_physics_process(true)
	if usta and is_instance_valid(usta):
		_clear_pose(usta)
		usta.model.visible = true
		usta.global_transform = usta_yer
		usta.set_physics_process(true)
	if is_instance_valid(kam):
		kam.queue_free()
	pl.cam.current = true
	pl.model.play("idle", 0.0)
	pl.set("scene_hold", false)
	pl.input_locked = 0.2
	Game.ui_open = false
	Game.mouse(true)
	Hud.show_game_hud(true)
	bas = Vector3.ZERO
	acik = false
	MissionWork.I().busy_run = false
	if not kendin and II != null:
		await II._fade(0.0, 0.25)
	if kabul and oldu:
		Game.save_soon()
		if usta and is_instance_valid(usta) and usta.has_method("say"):
			usta.call("say", T(["İşte bu! Aynaya bir daha bak.", "Yakıştı. Bir ay sonra yine gel.", "Şimdi bir ninjaya benzedin."].pick_random()))
	usta = null
