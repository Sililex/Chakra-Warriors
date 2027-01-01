extends RefCounted
## Lanetli mührün açılışı, vuruş izleri ve biçim seçme listesi. Parçalar juin_forms.gd'de; hepsi plan/blender/juin/juin_model.py çıkışı.

const BICIM := ["kanat", "boynuz", "kaya", "orumcek", "kemik"]
const ACILIS := {"kanat": 0, "boynuz": 1, "kaya": 2, "orumcek": 3, "kemik": 5}   # 4 birinci aşama
const TemelBM = preload("res://scripts/combat/temel_bm.gd")


## Açılış hareketini oynatır; patlama anını (sn) döndürür. n: ACILIS
static func ac(pj, c: Node3D, n: int) -> float:
	var ha: Dictionary = TemelBM.measured("tai_juin_ac_%d" % n)
	var m = c.get("model")
	var ov = m.get("overlay") if m != null and is_instance_valid(m) else null
	if ov != null:
		ov.play_keys(ha, 1.0)
		var ko := [ov]
		pj.after(float(ha["len"]) + 0.02, func():
			var o = VFX.canli(ko)
			if o != null and is_same(o.key_anim.get("ad"), ha["ad"]):   # araya vuruş girdiyse onu kesme
				o.stop_keys())
	return float(ha["hit"])


## Kara chakra patlaması: bedene dolanarak yükselen diller
static func patla(c: Node3D, boy := 1.0, sure := 0.95) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = load("res://assets/fx_bl/juin/patlama.res")
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/juin_chakra.gdshader")
	mi.material_override = sm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.extra_cull_margin = 3.0
	c.get_tree().current_scene.add_child(mi)
	mi.global_transform = Transform3D(Basis.from_scale(Vector3.ONE * boy), c.global_position)
	var kc := [c]
	var tw := mi.create_tween()
	tw.tween_method(func(t: float):
		sm.set_shader_parameter("t", t)
		var x = VFX.canli(kc)
		if x != null:
			mi.global_position = x.global_position, 0.0, 1.0, sure)
	tw.tween_callback(mi.queue_free)


static func oyuncu_bicimi() -> String:
	var f := String(Game.profile.get("juin_form", ""))
	return f if f in BICIM else "kanat"


## Oyuncu biçimini bir kez seçer, seçtiği kalır (sonradan: Tab > Modlar)
static func secildi_mi() -> bool:
	return bool(Game.profile.get("juin_secildi", false)) and String(Game.profile.get("juin_form", "")) in BICIM


static func oyuncu_sec(f: String) -> void:
	Game.profile["juin_form"] = f
	Game.profile["juin_secildi"] = true
	LazyFx.g("JuinForms").desc_sync()


# ------------------------------------------------------------------ ısırıkla verilen mühür (Orochimaru no Juinjutsu dosta)
## Kişinin taşıdığı mühür biçimi ("" = mühürsüz): bedeninde ya da dost kaydında
static func muhur_of(c) -> String:
	if c == null or not is_instance_valid(c):
		return ""
	var id := String(c.get_meta("friend_id", ""))   # dostta tek doğru kayıt: aynı kişinin sokaktaki ve takımdaki bedeni ayrı düğümler
	if id != "":
		var f := String((LazyFx.g("Friends").all().get(id, {}) as Dictionary).get("juin", ""))
		if f != "":
			return f
	if c.has_meta("juin_secili"):
		return String(c.get_meta("juin_secili"))
	return String(c.arch.get("juin", "")) if c.get("arch") is Dictionary else ""


## Mührü kalıcı yazar: beden, dost kaydı, Edo Tensei kaydı
static func muhurle(t: Node3D, form: String) -> void:
	t.set_meta("juin_secili", form)
	if t.get("arch") is Dictionary:
		t.arch["juin"] = form
	var id := String(t.get_meta("friend_id", ""))
	var fs: Dictionary = LazyFx.g("Friends").all()
	if id != "" and fs.has(id):
		fs[id]["juin"] = form
		Game.save_soon()
	if t.has_meta("edo_id"):
		LazyFx.g("EdoTensei").juin_yaz(int(t.get_meta("edo_id")), form)


## Isırılacak dost: oyuncuda nişangâhın gösterdiği yoldaş (kilitli ya da nişana daha yakın düşman varsa o ısırılır),
## yapay zekâda yanındaki mühürsüz yoldaşı
static func dost(c: Node3D, t: Node3D) -> Node3D:
	if c.has_meta("isirik_dost"):
		var s: Array = c.get_meta("isirik_dost")
		c.remove_meta("isirik_dost")
		if is_instance_valid(s[0]) and Game.now() < float(s[1]) and s[0].global_position.distance_to(c.global_position) < 9.0:
			return s[0]
	var hep := c.get_tree().get_nodes_in_group("fighters")
	if c is Player:
		hep.append_array(c.get_tree().get_nodes_in_group("talkers"))
		if c.combat != null and c.combat.lock_target != null and is_instance_valid(c.combat.lock_target):
			return null
	var ar: Array = c.aim_ray() if c is Player and c.cam != null else []
	var best: Node3D = null
	var bd := 0.87 if not ar.is_empty() else -INF
	if not ar.is_empty() and t != null and is_instance_valid(t) and Combat.hostile(c, t) and t.global_position.distance_to(c.global_position) < 6.0:
		bd = maxf(bd, (t.global_position + Vector3.UP - (ar[0] as Vector3)).normalized().dot(ar[1]))
	for f in hep:
		if f == c or not is_instance_valid(f) or not (f is Enemy or (f is Villager and f.has_meta("friend_id"))) or f.has_meta("clone") or not f.visible:
			continue
		var m: float = f.global_position.distance_to(c.global_position)
		if m > 6.0 or not (f.get("model") is CharacterModel):
			continue
		if f is Enemy and (f.is_dead() or Combat.hostile(c, f) or String(f.team) != String(c.team) or f.arch.has("beast") or float(f.size) >= 2.0):
			continue
		var p: float = -m
		if not ar.is_empty():
			p = (f.global_position + Vector3.UP - (ar[0] as Vector3)).normalized().dot(ar[1])
		elif muhur_of(f) != "":
			continue
		if p > bd:
			bd = p
			best = f
	return best


## Oyuncu ısırmaya başladı: nişandaki yoldaş durup boynunu açar (yürüyüp menzilden çıkmasın)
static func sabitle(c: Node3D) -> void:
	c.remove_meta("isirik_dost")
	var f := dost(c, null)
	if f == null or dost_engel(f) != "":
		return
	c.set_meta("isirik_dost", [f, Game.now() + 2.5])
	if f.has_method("apply_status"):
		f.apply_status("stun", 1.6)


## Dost mühre razı mı ("" = evet)
static func dost_engel(t: Node3D) -> String:
	var f: Dictionary = LazyFx.g("Friends").all().get(String(t.get_meta("friend_id", "")), {})
	var T = LazyFx.g("Lang")
	if f.is_empty():
		return ""
	if f.get("child", false):
		return T.t("%s daha çok küçük: bedeni mührü kaldırmaz.") % f["name"]
	if not f.get("ninja", true):
		return T.t("%s ninja değil: bedeni mührü kaldırmaz.") % f["name"]
	if muhur_of(t) == "" and int(f.get("bond", 0)) < 25:
		return T.t("%s sana boynunu açacak kadar güvenmiyor (bağ 25 gerekir).") % f["name"]
	return ""


## Dişler boyna geçti: mühürsüz dost acıyla yığılır, mühür yerleşir ve uyanır; zaten mühürlüyse ikinci aşama o an uyanır
static func dosta_ver(pj, c: Node3D, t: Node3D) -> void:
	var kt := [t]
	if muhur_of(t) != "":
		if t is Enemy:
			ikinci(pj, t)
		return
	if t.has_method("apply_status"):
		t.apply_status("stun", 3.5)
	if t is Enemy:
		t.hp = minf(t.hp, maxf(1.0, t.max_hp * 0.35))   # kanon: mühür bedeni ölümün kıyısına getirir
	muhurle(t, npc_bicimi(t))
	pj.after(3.6, func():
		var x = VFX.canli(kt)
		if x != null and x is Enemy and not x.is_dead():
			birinci(pj, x))
	if c is Player:
		var ad := String((LazyFx.g("Friends").all().get(String(t.get_meta("friend_id", "")), {}) as Dictionary).get("name", t.get("display_name") if t is Enemy else ""))
		pj.after(1.0, func():
			sec(func(f: String):
				var x = VFX.canli(kt)
				if x != null:
					muhurle(x, f), ad)
			Hud.msg(LazyFx.g("Lang").t("%s artık lanetli mührü taşıyor: dövüşte sıkışınca kendisi açar.") % ad, Color(0.8, 0.55, 0.95), 5.0))


static func _bastirilmis(e: Node3D) -> bool:
	return e.has_meta("fuja_until") and Time.get_ticks_msec() < int(e.get_meta("fuja_until"))


static func _acik(e: Node3D, m: String) -> bool:
	return e.has_meta(m) and Game.now() < float(e.get_meta(m))


static func birinci(pj, e: Node3D) -> void:
	if not _acik(e, "juin2_until"):
		pj.p_ten_no_juin(e, null)


static func ikinci(pj, e: Node3D) -> void:
	pj.p_juin_ni_no_dankai(e, null)


## Isırıkla mühürlenen kişi dövüşte: güçlü rakipte / yaralanınca birinci aşama, sıkışınca ikinci. Bedeli oyuncuyla aynı (chakra, can, bitkinlik)
static func ai(e: Node3D) -> void:
	if muhur_of(e) == "" or e.has_status("stun") or not e.state in ["chase", "recover", "idle"]:
		return
	if _bastirilmis(e) or _acik(e, "juin2_until") or Game.now() < float(e.get_meta("juin_ara", 0.0)):
		return
	var can: float = e.hp / maxf(1.0, e.max_hp)
	var fark: float = float(e.target.get("level") if e.target.get("level") != null else 1) - float(e.level)
	var pj = LazyFx.g("PathJutsu").get_pinst()
	if can < 0.5 or fark >= 15.0:
		var b: float = e.jutsu_cost("juin_ni_no_dankai")
		if e.chakra >= b:
			Combat.chakra_ode(e, b)
			e.set_meta("juin_ara", Game.now() + LazyFx.g("Modes").mode_s("juin2") + 90.0)
			ikinci(pj, e)
			return
	if not _acik(e, "juin1_until") and (can < 0.8 or fark >= 0.0):
		var b1: float = e.jutsu_cost("ten_no_juin")
		if e.chakra >= b1:
			Combat.chakra_ode(e, b1)
			birinci(pj, e)


## Kişinin biçimi: Kaguya klanından olanda kemik uyanır (Kimimaro), ötekilerde kişiye göre değişir
static func npc_bicimi(c) -> String:
	var ms := muhur_of(c)
	if ms in BICIM:
		return ms
	if c.get("clan") is String and String(c.clan) == "kaguya" or c.get("arch") is Dictionary and String(c.arch.get("clan", "")) == "kaguya":
		return "kemik"
	return BICIM[absi(c.get_instance_id()) % 4]


static func tarz(c) -> String:
	return "style_juin_" + String(c.get_meta("juin_bicim")) if c != null and c.has_meta("juin_bicim") else ""


## Düz vuruş anı: kanat pençe izi + kanat savuruşu, ek kollar birlikte yumruklar, iri gövde yeri çatlatır (hasarı vuruşun kendisi verir)
static func vur(kim: Node3D, tarz_id: String, i: int) -> void:
	var f := tarz_id.substr(11)
	var son: bool = i >= preload("res://scripts/combat/tai_styles.gd").son(tarz_id)
	for w in kim.get_meta("juin_par", []):
		if is_instance_valid(w):
			w.vur(son)
	var yon: Vector3 = kim.face_dir() if kim.has_method("face_dir") else -kim.global_basis.z
	yon.y = 0.0
	yon = yon.normalized()
	if f == "kanat" and i in [0, 1, 3, 5]:
		var mi := MeshInstance3D.new()
		mi.mesh = _pence()
		var sm := ShaderMaterial.new()
		sm.shader = load("res://shaders/juin_pence.gdshader")
		mi.material_override = sm
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		kim.get_tree().current_scene.add_child(mi)
		var b := Basis(Vector3.UP.cross(yon), Vector3.UP, yon) * Basis(Vector3(0, 0, 1), [-0.9, 2.5, 0.0, 0.1, 0.0, -1.35][i])
		mi.global_transform = Transform3D(b.scaled(Vector3.ONE * (1.5 if son else 1.0)), kim.global_position + Vector3.UP * (1.0 if son else 1.2) + yon * 0.75)
		var tw := mi.create_tween()
		tw.tween_method(func(t: float): sm.set_shader_parameter("t", t), 0.0, 1.0, 0.34 if son else 0.24)
		tw.tween_callback(mi.queue_free)
	elif f == "kaya" and i >= 3:
		var pj = LazyFx.g("PathJutsu").get_pinst()
		var p: Vector3 = pj.gp(kim.global_position + yon * 0.9)
		preload("res://scripts/combat/fx/jugo_v2.gd").catlak(pj, p + Vector3.UP * 0.05, 2.4 if son else 1.4, 5.0, 0.0)
	elif f == "kemik" and i == 4:   # sırt kemikleriyle toslama yeri yarar
		var pj = LazyFx.g("PathJutsu").get_pinst()
		preload("res://scripts/combat/fx/jugo_v2.gd").catlak(pj, pj.gp(kim.global_position + yon * 0.8) + Vector3.UP * 0.05, 1.3, 5.0, 0.0)
	if son and f != "kanat":
		patla(kim, 0.62, 0.55)


static var _pm: ArrayMesh = null
## Üç kesik: önünde yay çizen ince şeritler (UV.x boyunca, UV.y enine)
static func _pence() -> ArrayMesh:
	if _pm != null:
		return _pm
	var t := SurfaceTool.new()
	t.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 0
	for q in 3:
		var y0 := (q - 1) * 0.13
		var r := 0.62 - absf(q - 1) * 0.05
		for i in 21:
			var s := i / 20.0
			var a := lerpf(-1.15, 1.15, s)
			for e in 2:
				t.set_uv(Vector2(s, float(e)))
				t.add_vertex(Vector3(sin(a) * r, y0 + (e - 0.5) * 0.085 + 0.05 * cos(a), cos(a) * r - 0.35))
			if i < 20:
				for x in [0, 1, 2, 1, 3, 2]:
					t.add_index(n + i * 2 + x)
		n += 42
	_pm = t.commit()
	return _pm


## Biçim listesi: oyun durur, oyuncu seçer; Esc vazgeçer (bedel ödenmez). Kendisi için bir kez sorulur, seçtiği kalır.
## kim: ısırılan dostun adı (seçim ona yazılır, secildi(biçim) çağrılır)
static func sec(secildi: Callable, kim := "") -> void:
	if Game.has_meta("juin_secim_acik") and is_instance_valid(Game.get_meta("juin_secim_acik")):
		return
	var s := Secim.new()
	s.secildi = secildi
	s.kim = kim
	s.add_to_group("juin_secim")
	Game.set_meta("juin_secim_acik", s)
	Game.get_tree().current_scene.add_child(s)


class Secim extends CanvasLayer:
	var secildi: Callable
	var kim := ""
	var dugme := []

	func _ready() -> void:
		layer = 60
		process_mode = Node.PROCESS_MODE_ALWAYS
		var T = LazyFx.g("Lang")
		var U = LazyFx.g("UI")
		Game.ui_open = true
		Game.paused = true
		get_tree().paused = true
		Game.mouse(false)
		var perde := ColorRect.new()
		perde.color = Color(0.02, 0.0, 0.04, 0.45)
		perde.set_anchors_preset(Control.PRESET_FULL_RECT)
		add_child(perde)
		var orta := CenterContainer.new()
		orta.set_anchors_preset(Control.PRESET_FULL_RECT)
		add_child(orta)
		var kutu := PanelContainer.new()
		kutu.add_theme_stylebox_override("panel", U.ink_panel(0.94, 26))
		orta.add_child(kutu)
		var v: VBoxContainer = U.vbox(10)
		kutu.add_child(v)
		v.add_child(U.label(T.t("Lanetli Mühür: hangi biçim?") if kim == "" else T.t("%s: mührü hangi biçimde uyansın?") % kim, 26, U.CREAM))
		var F: Dictionary = LazyFx.g("PathJutsu").JUIN_FORMS
		var eski: String = LazyFx.g("JuinGorunum").oyuncu_bicimi()
		for i in BICIM.size():
			var f: Dictionary = F[BICIM[i]]
			var b: Button = Hud._pill("%d   %s" % [i + 1, T.t(String(f["name"]))], _bitir.bind(BICIM[i]), 720)
			v.add_child(b)
			dugme.append(b)
			var a: Label = U.label("%s   (%s)" % [T.t(String(f["desc"])), _guc(f["mods"])], 15, U.MUTED)
			a.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			a.custom_minimum_size = Vector2(700, 0)
			v.add_child(a)
		v.add_child(Hud._pill(T.t("Vazgeç [Esc]"), _bitir.bind(""), 720, true))
		(dugme[BICIM.find(eski)] as Button).grab_focus()

	func _guc(m: Dictionary) -> String:
		var T = LazyFx.g("Lang")
		var o := PackedStringArray()
		for q in [["melee", "yakın dövüş"], ["jutsu", "jutsu"], ["speed", "hız"], ["reach", "erim"]]:
			if m.has(q[0]):
				o.append("%s +%d%%" % [T.t(q[1]), roundi((float(m[q[0]]) - 1.0) * 100.0)])
		if m.has("armor"):
			o.append("%s -%d%%" % [T.t("alınan hasar"), roundi((1.0 - float(m["armor"])) * 100.0)])
		return ", ".join(o)

	func _input(e: InputEvent) -> void:
		if not (e is InputEventKey) or not e.pressed or e.echo:
			return
		var k: int = (e as InputEventKey).physical_keycode
		if k == KEY_ESCAPE:
			get_viewport().set_input_as_handled()
			_bitir("")
		elif k >= KEY_1 and k < KEY_1 + BICIM.size():
			get_viewport().set_input_as_handled()
			_bitir(BICIM[k - KEY_1])
		elif not k in [KEY_UP, KEY_DOWN, KEY_ENTER, KEY_KP_ENTER, KEY_SPACE, KEY_TAB]:
			get_viewport().set_input_as_handled()   # oyunun kendi tuşları liste açıkken çalışmasın

	func _bitir(f: String) -> void:
		if is_queued_for_deletion():
			return
		Game.paused = false
		Game.ui_open = false
		get_tree().paused = false
		Game.mouse(true)
		queue_free()
		if f == "":
			return
		if kim != "":
			secildi.call(f)
			return
		LazyFx.g("JuinGorunum").oyuncu_sec(f)
		secildi.call()
