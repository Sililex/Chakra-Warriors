extends RefCounted
## KUCHIYOSE JUTSULARI — her tekniğin yaratığı, aracı, efekti ve yerdeki izi Blender'dan (assets/fx/kuchiyose/<teknik>/*.glb),
## çağıranın hareketi de Blender'dan (data/anim/cagiran, CastAnim "bl"). Bu dosya ortak araçlar +
## girişler; kurbağa teknikleri kuchi_fx_kurbaga, asa kuchi_fx_asa, ötekiler kuchi_fx_diger.
const DIR := "res://assets/fx/kuchiyose/"
const FPS := 30.0
const BL = preload("res://scripts/actors/summon_bl.gd")
const CHARS := "res://assets/chars/kuchiyose/"
const KURBAGA := "res://scripts/combat/fx/kuchi_fx_kurbaga.gd"
const NUMAYU := "res://scripts/combat/fx/kuchi_fx_numayu.gd"
const DIGER := "res://scripts/combat/fx/kuchi_fx_diger.gd"
const ASA := "res://scripts/combat/fx/kuchi_fx_asa.gd"
const SURU := [CHARS + "pakkun/pakkun.glb", CHARS + "ninken_shiba/ninken_shiba.glb", CHARS + "ninken_bisuke/ninken_bisuke.glb", CHARS + "ninken_akino/ninken_akino.glb",
	CHARS + "ninken_urushi/ninken_urushi.glb", CHARS + "ninken_uhei/ninken_uhei.glb", CHARS + "ninken_guruko/ninken_guruko.glb"]
const CAGRI := "res://scripts/combat/fx/kuchi_fx_cagri.gd"
const SILAH := "res://scripts/combat/fx/kuchi_fx_silah.gd"
const KAPI := "res://scripts/combat/fx/kuchi_fx_kapi.gd"
const BULUT := "res://scripts/combat/fx/kuchi_fx_bulut.gd"
const BLT := [BULUT, "bulut/kutle", "bulut/bulut.gdshader"]
const MUR := "res://shaders/summon_circle.gdshader"   # bütün çağrılar oyunun eski mührünü kullanır
const PARS := "parsomen/parsomen.gdshader"
const KAPILAR := [KAPI, MUR, "kapi/carp"]
## Atıştan önce iş parçacığında istenen kaynaklar (warm): jutsu -> dosyalar (res:// ile başlamayan: DIR altındaki; uzantısız = .glb)
const KAYNAK := {
	"kuchiyose_yatai_kuzushi_no_jutsu": [MUR, "yatai/gok", CHARS + "gamabunta/gamabunta.glb"],
	"kuchiyose_gama_mise_no_jutsu": [NUMAYU, MUR, "numayu/gamaguchi", "numayu/hara"],
	"kuchiyose_gamaguchi_shibari": [KURBAGA, MUR, "gamaguchi/agiz", "gamaguchi/dil", "gamaguchi/asit"],
	"reverse_summoning_technique": [DIGER, "gyaku/serit_git", "gyaku/serit_gel"] + BLT,
	"zofuku_kuchiyose_no_jutsu": [DIGER, CAGRI, MUR] + BLT,
	"kuchiyose_kirikiri_mai": [DIGER, MUR, CHARS + "kamatari/kamatari.glb", CHARS + "kamatari/fx_kirikiri.glb"],
	"sarutobi_enma_kongonyoi": [ASA, CHARS + "enma/enma.glb"] + BLT,
	"kuchiyose_doton_tsuiga_no_jutsu": [DIGER, "parsomen/kisa", "parsomen/kisa_yazi.png", PARS, MUR, "tsuiga/kus", CHARS + "pakkun/fx_toprak.glb", CHARS + "ninken_shiba/fx_tsuiga.glb"] + SURU,
	"hatake_ninken": [DIGER, "parsomen/uzun", "parsomen/uzun_yazi.png", PARS, CHARS + "pakkun/fx_isir.glb", CHARS + "ninken_shiba/fx_isir.glb", CHARS + "bull/fx_isir.glb", CHARS + "bull/bull.glb"] + BLT + SURU,
	"kuchiyose": [CAGRI, MUR] + BLT,
	"ninken": [CAGRI, MUR] + BLT,
	"inuzuka_sototoro": [CAGRI] + BLT,
	"inuzuka_santoro": [CAGRI] + BLT,
	"chikushodo": BLT + [CHARS + "pain_kopek/pain_kopek.glb", CHARS + "pain_kus/pain_kus.glb", CHARS + "pain_gergedan/pain_gergedan.glb", CHARS + "pain_okuz/pain_okuz.glb",
		CHARS + "pain_panda/pain_panda.glb", CHARS + "pain_ciyan/pain_ciyan.glb", CHARS + "pain_kerevit/pain_kerevit.glb", CHARS + "pain_bukalemun/pain_bukalemun.glb"],   # hangi ağır hayvanın geleceği atışta seçilir: hepsi mühürler sürerken arka çekirdekte
	"kuchiyose_tetsuzan": [MUR],
	"kuchiyose_rashomon": KAPILAR + BLT,
	"kuchiyose_sanju_rashomon": KAPILAR + BLT,
	"kuchiyose_goju_rashomon": KAPILAR + BLT,
	"buki_kuchiyose": [SILAH],
	"shunrai_konbineshon": [SILAH],
}
static var _dsh: Shader
static var _res := {}    # yol -> yüklenmiş kaynak (elde tutulur: sonraki atışlarda diskten okunmaz)
static var _istek := {}


## Jutsu hazırlanırken çağrılır (oyuncu ve yapay zekâ): kaynaklar el mühürleri sürerken arka çekirdekte yüklenir.
## c: atan kişi; sözleşme hayvanı onun sözleşmesinden bulunur, o hayvanın modeli de önceden gelir
static func warm(jid: String, c: Node3D = null) -> void:
	for y in KAYNAK.get(jid, []):
		_iste(_yol(y))
	for y in SAHNE.get(jid, []):
		KA.hazirla(y)
	if jid in ["zofuku_kuchiyose_no_jutsu", "kuchiyose"] and c != null:
		for p in load(CAGRI).hayvan_yollari(c, jid):
			_iste(p)


## Blender sahne parçaları (assets/fx_bl/kuchiyose): mühürler sürerken yüklenir
const SAHNE := {"kuchiyose_yatai_kuzushi_no_jutsu": ["yatai"], "reverse_summoning_technique": ["serit"], "kuchiyose_kirikiri_mai": ["kirikiri"],
	"kuchiyose_doton_tsuiga_no_jutsu": ["kabarti"], "hatake_ninken": ["pati_sis"], "kuchiyose_rashomon": ["kapi_yarik", "rashomon"], "kuchiyose_sanju_rashomon": ["kapi_yarik", "rashomon"],
	"kuchiyose_goju_rashomon": ["kapi_yarik", "rashomon"], "kuchiyose_ibuse_dokukami": ["zehir"], "kuchiyose_edo_tensei": ["edo", "kapi_yarik"], "kusanagi_kuchi": ["kilic"], "tesso_kusari": ["zincir", "kabarti"], "tekkosen": ["yelpaze", "kabarti"], "kuchiyose_tetsuzan": ["sirt", "kapi_yarik"], "funato_shiomaneki": ["kiskac"], "chikushodo": ["kabarti", "kapi_yarik"], "sarutobi_enma_kongonyoi": ["cagri_sis", "kabarti"]}


static func _iste(p: String) -> void:
	if not _res.has(p) and not _istek.has(p) and ResourceLoader.load_threaded_request(p) == OK:
		_istek[p] = true


static func _yol(y: String) -> String:
	if y.begins_with("res://"):
		return y
	return DIR + y + ("" if y.contains(".") else ".glb")


## Hazırsa bekletmeden, yükleniyorsa bitmesini bekleyip verir
static func al(y: String):
	var p := _yol(y)
	if not _res.has(p):
		var t0 := Time.get_ticks_usec()
		_res[p] = ResourceLoader.load_threaded_get(p) if _istek.has(p) else load(p)
		if OS.has_environment("KOLC") and Time.get_ticks_usec() - t0 > 4000: print("KUCHI YUK ", p, " ", (Time.get_ticks_usec() - t0) / 1000, " ms istek=", _istek.has(p))
		_istek.erase(p)
	return _res[p]


static func gama_mise(pj, c: Node3D, t: Node3D) -> void:
	al(NUMAYU).at(pj, c, t)


static func gamaguchi(pj, c: Node3D, t: Node3D) -> void:
	al(KURBAGA).gamaguchi(pj, c, t)


static func gyaku(pj, c: Node3D, t: Node3D) -> void:
	al(DIGER).gyaku(pj, c, t)


static func zofuku(pj, c: Node3D, t: Node3D) -> void:
	al(DIGER).zofuku(pj, c, t)


static func kirikiri(pj, c: Node3D, t: Node3D) -> void:
	al(DIGER).kirikiri(pj, c, t)


static func tsuiga(pj, c: Node3D, t: Node3D) -> void:
	al(DIGER).tsuiga(pj, c, t)


static func ninken(pj, c: Node3D, t: Node3D) -> void:
	al(DIGER).ninken(pj, c, t)


static func enma(pj, c: Node3D, t: Node3D) -> void:
	al(ASA).enma(pj, c, t)


static func kuchiyose(pj, c: Node3D, t: Node3D) -> void:
	al(CAGRI).kuchiyose(pj, c, t)


static func ninken_yoldas(pj, c: Node3D, t: Node3D) -> void:
	al(CAGRI).ninken_yoldas(pj, c, t)


static func birles(pj, at: Vector3, yon: float, klon := false) -> void:
	al(CAGRI).birles(pj, at, yon, klon)


static func dagil(pj, at: Vector3, yon: float) -> void:
	al(CAGRI).dagil(pj, at, yon)


static func rashomon(pj, c: Node3D, t: Node3D) -> void:
	al(KAPI).tek(pj, c, t)


static func sanju(pj, c: Node3D, t: Node3D) -> void:
	al(KAPI).sanju(pj, c, t)


static func goju(pj, c: Node3D, t: Node3D) -> void:
	al(KAPI).goju(pj, c, t)


static func buki(pj, c: Node3D, t: Node3D) -> void:
	al(SILAH).buki(pj, c, t)


static func klon_kos(pj, c: Node3D, bas: Vector3, son: Vector3) -> void:
	al(SILAH).klon_kos(pj, c, bas, son)


## Yumuşak çağırma bulutu: ad = kütle listesi (kuchi_fx_bulut_veri)
static func bulut(pj, ad: String, pos: Vector3, yon := 0.0, olcek := 1.0, ust := Color(0.97, 0.96, 0.94), alt := Color(0.68, 0.67, 0.76), zemin := true) -> Node3D:
	return al(BULUT).kur(pj, ad, pos, yon, olcek, ust, alt, zemin)


## Yere yazılan mürekkep mühür: doku araziye serili bir ağın üstünde, merkezden dışa yazılır, sonunda toprağa çekilir. Gölge düşürmez
static func muhur(pj, pos: Vector3, yon: float, r: float, yaz := 0.45, kal := 1.6, isik := Color(1.0, 0.55, 0.15)) -> Node3D:
	var N := clampi(int(r * 3.0), 13, 25)
	var b := Basis(Vector3.UP, yon)
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var nr := PackedVector3Array()
	var ix := PackedInt32Array()
	for j in N:
		for i in N:
			var u := Vector2(float(i) / (N - 1), float(j) / (N - 1))
			var l := Vector3((u.x - 0.5) * 2.0 * r, 0, (u.y - 0.5) * 2.0 * r)
			l.y = clampf(pj.gp(pos + b * l + Vector3.UP * 0.5).y - pos.y, -r, r) + 0.05
			v.append(l)
			uv.append(u)
			nr.append(Vector3.UP)
			if i < N - 1 and j < N - 1:
				var q := j * N + i
				ix.append_array([q, q + 1, q + N + 1, q, q + N + 1, q + N])
	var ar := []
	ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = v
	ar[Mesh.ARRAY_NORMAL] = nr
	ar[Mesh.ARRAY_TEX_UV] = uv
	ar[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	var sm := ShaderMaterial.new()
	sm.shader = al(MUR)
	sm.set_shader_parameter("col", Color(0.05, 0.04, 0.06))
	sm.set_shader_parameter("glow", isik)
	sm.set_shader_parameter("seed", randf() * 100.0)
	sm.set_shader_parameter("grow", 0.0)
	var n := MeshInstance3D.new()
	n.mesh = m
	n.material_override = sm
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pj.get_tree().current_scene.add_child(n)
	n.global_transform = Transform3D(b, pos)
	var tw := n.create_tween()
	tw.tween_method(func(q: float): sm.set_shader_parameter("grow", q), 0.0, 1.0, yaz).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	tw.tween_interval(kal)
	tw.tween_method(func(q: float): sm.set_shader_parameter("fade", q), 0.0, 1.0, 0.8)
	tw.tween_callback(n.queue_free)
	return n


## Yer eğimine oturan duruş: -Z = yon; r m uzaklıktaki dört noktadan ölçülür (en çok ~40 derece)
static func egim(pj, pos: Vector3, yon: float, r: float) -> Basis:
	var f := Vector3(-sin(yon), 0, -cos(yon))
	var s := f.cross(Vector3.UP)
	var y := func(p: Vector3) -> float: return clampf(pj.gp(p + Vector3.UP * 0.5).y - pos.y, -r * 0.85, r * 0.85)
	var bf: Vector3 = (f * 2.0 * r + Vector3.UP * (float(y.call(pos + f * r)) - float(y.call(pos - f * r)))).normalized()
	var bs: Vector3 = (s * 2.0 * r + Vector3.UP * (float(y.call(pos + s * r)) - float(y.call(pos - s * r)))).normalized()
	var up := bs.cross(bf).normalized()
	return Basis(bf.cross(up).normalized(), up, -bf)


static func ap_of(n: Node) -> AnimationPlayer:
	return n.find_children("*", "AnimationPlayer", true, false)[0]


static func kenar(t: Node3D) -> float:   # gövde yarıçapı
	return float(t.radius) if t != null and "radius" in t else 0.4


static func boy(t: Node3D) -> float:
	return float(t.height) if t != null and "height" in t and t.height != null else 1.8


## Yerden kopan toprak bastığı zeminin rengindedir (kumda kum, karda gri): Blender dokusu tek kahve boyalı, rengi burada zemine taşınır.
## Zemin rengi Doton tekniklerinin kullandığı ölçüden gelir.
const TOPRAK := ["zemin", "toprak", "oyuk", "cakil", "camur", "yarik"]
static var _toprak := {}
static func zemin(n: Node3D) -> void:
	var g: Color = preload("res://scripts/combat/fx/lib/doton_lib.gd").pal(n.global_position)["body"]
	var k := Color(g.r / 0.45, g.g / 0.375, g.b / 0.33)          # dokuların ortalama rengi + açık kenar payı (beyaza kaçmasın)
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var m: Material = mi.mesh.surface_get_material(i)
			if not m is BaseMaterial3D or not TOPRAK.any(func(a): return m.resource_name.contains(a)):
				continue
			var key := "%d_%s" % [m.get_instance_id(), k.to_html()] + str(k)
			if not _toprak.has(key):
				var d: BaseMaterial3D = m.duplicate()
				d.albedo_color = Color(k.r, k.g, k.b, m.albedo_color.a)
				_toprak[key] = d
			mi.set_surface_override_material(i, _toprak[key])


## Katı yüzeyler (dükkân, ağız, dil, toprak) hayvanlarla aynı gölgelendiriciye geçer; saydam / parlayan / çift yüzlü olanlar kalır
static func kati(n: Node3D) -> void:
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var m = mi.get_active_material(i)
			if not m is BaseMaterial3D or m.emission_enabled or m.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED or m.cull_mode != BaseMaterial3D.CULL_BACK:
				continue
			var sm := ShaderMaterial.new()
			sm.shader = load("res://shaders/beast.gdshader")
			sm.set_shader_parameter("clean", true)
			sm.set_shader_parameter("sat_fix", 0.72)
			sm.set_shader_parameter("shadow_tint", Color(0.8, 0.77, 0.85))
			sm.set_shader_parameter("use_tint", true)
			sm.set_shader_parameter("tint", m.albedo_color)
			if m.albedo_texture != null:
				sm.set_shader_parameter("use_tex", true)
				sm.set_shader_parameter("tex", m.albedo_texture)
			mi.set_surface_override_material(i, sm)


## Blender efektini oynatır. Adı "duman" / "kum" olan malzeme bulut gölgelendiricisine geçer; erit: [başlangıç, bitiş] karesi
static func oynat(pj, yol: String, pos: Vector3, yon := 0.0, olcek := 1.0, erit := [], golge := Color(0.72, 0.69, 0.82)) -> Node3D:
	return oynat_t(pj, yol, Transform3D(Basis(Vector3.UP, yon).scaled(Vector3.ONE * olcek), pos), erit, golge)


## Aynısı, hazır duruşla (eğime yatmış ya da boyuna uzatılmış)
static func oynat_t(pj, yol: String, xf: Transform3D, erit := [], golge := Color(0.72, 0.69, 0.82)) -> Node3D:
	var n: Node3D = (al(yol) as PackedScene).instantiate()
	pj.get_tree().current_scene.add_child(n)
	n.global_transform = xf
	zemin(n)
	var olcek := maxf(xf.basis.x.length(), xf.basis.z.length())
	var ap := ap_of(n)
	for mi in n.find_children("*", "MeshInstance3D", true, false):
		(mi as MeshInstance3D).extra_cull_margin = 30.0 * olcek
		var m0: Material = mi.mesh.surface_get_material(0)
		if mi.mesh.get_surface_count() == 1 and m0 is BaseMaterial3D and m0.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:   # mürekkep / rüzgâr gölge düşürmez
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in mi.mesh.get_surface_count():
			var m: Material = mi.mesh.surface_get_material(i)
			if erit.is_empty() or not m is BaseMaterial3D:
				continue
			if _dsh == null:
				_dsh = load("res://shaders/kj_duman.gdshader")
			var sm := ShaderMaterial.new()
			sm.shader = _dsh
			sm.set_shader_parameter("tex", m.albedo_texture)
			sm.set_shader_parameter("golge", golge)
			sm.set_shader_parameter("erime", 0.0)
			mi.set_surface_override_material(i, sm)
			var tw := n.create_tween()
			tw.tween_interval(float(erit[0]) / FPS)
			tw.tween_method(func(q: float): sm.set_shader_parameter("erime", q), 0.001, 1.0, float(erit[1] - erit[0]) / FPS)
	ap.play(ap.get_animation_list()[0])
	ap.animation_finished.connect(func(_a): n.queue_free())
	return n


## Çağrı hayvanının modeli (yapay zekâsız): [kök, AnimationPlayer]
static func yaratik(pj, model: String, h: float, pos: Vector3, yon: float) -> Array:
	var out := {"root": Node3D.new()}
	BL.build(out, model, h)
	pj.get_tree().current_scene.add_child(out["root"])
	out["root"].global_position = pos
	out["root"].rotation.y = yon
	return [out["root"], out["bl_ap"], out]


static func avuc(pj, c: Node3D) -> Vector3:
	return pj.gp(c.global_position + c.face_dir() * 0.42) + Vector3.UP * 0.02


## Yatai Kuzushi (Food_Cart.png): avuçtan yazılan formül; hedefin tepesinde beyaz bulut patlar, Gamabunta içinden düşer, hedefin
## üstüne oturur: kum dalgası, kalkan zemin. Altında kalan yere çivilenir. 1.7 sn sonra kurbağa kendi bulutuyla gider.
static func yatai(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 1.0)
	var tt = pj.tg(c, t, 26.0)
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 12.0)
	const H := 14.0
	var k := H / 17.0
	var d: Vector3 = at - c.global_position
	var yon := atan2(-d.x, -d.z)
	muhur(pj, avuc(pj, c), yon, 2.4)
	Sfx.play("poof", c.global_position, 0.8)
	var gok := at + Vector3.UP * 34.0
	oynat(pj, "yatai/gok", gok, yon, 1.15, [20, 46])
	Sfx.play("poof", gok, 0.5)
	var y := yaratik(pj, "toad_boss", H, gok, yon)
	var toad: Node3D = y[0]
	var ap: AnimationPlayer = y[1]
	toad.visible = false
	ap.play("summon")
	ap.seek(11.0 / FPS, true)   # havada: bacaklar toplanmış
	ap.pause()
	var tw := toad.create_tween()
	tw.tween_interval(0.16)
	tw.tween_callback(func(): toad.visible = true)
	tw.tween_property(toad, "global_position", at, 0.36).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func(): ap.play("summon"))   # düşüşün son metreleri klibin kendisinde: 15. karede yere değer
	tw.tween_interval(4.0 / FPS)
	tw.tween_callback(func():
		var fy := Vector3(-sin(yon), 0.0, -cos(yon))
		for i in 12:                                       # dev gövde oturunca çevreye yatan yumuşak toz
			var o := fy.rotated(Vector3.UP, TAU * i / 12.0)
			preload("res://scripts/combat/fx/yang_v2.gd")._toz(pj, pj.gp(at + o * 5.0) + Vector3.UP * 1.0, 4.6, 1.3, o * 6.0 + Vector3.UP * 0.8, preload("res://scripts/combat/fx/yang_v2.gd").YER, 0.7)
		topak(pj, "yatai", 14, at, fy, Vector2(4.0, 8.0), Vector2(5.0, 10.0), 1.3)
		yer_izi(pj, "yatai", at, Vector2(15.0, 15.0), 9.0, fy)
		Sfx.play("boom", at, 0.6)
		if pj.live(c):
			pj.hit(c, at + Vector3.UP, 8.5, pj.inf(c, "kuchiyose_yatai_kuzushi_no_jutsu", 2.6, {"knock": 3.0, "kind": "heavy", "hitstop": 0.12}))
			for e in pj.enemies_near(c, at, 8.5):   # kanon: hedef kurbağanın ağırlığı altında kıpırdayamaz
				pj.st(e, "bind", 1.7)
		WorldDamage.impact(at, 9.0, {"dmg": 260.0, "kind": "heavy", "attacker": c})
		pj.shake(1.5))
	tw.tween_interval(1.65)
	tw.tween_callback(func():
		oynat(pj, "yatai/gok", at + Vector3.UP * H * 0.45, yon + 2.0, 1.15, [16, 46])
		Sfx.play("poof", at, 0.5))
	tw.tween_interval(0.17)
	tw.tween_callback(toad.queue_free)


## ---- Blender sahne efektleri (plan/blender/kuchiyose/kgrup*.py, assets/fx_bl/kuchiyose): kare dizisi + katı parça + yer izi.
## Toprak olanlar bastığı zeminin rengini alır (kumda kum, çimende kahve), ölçüsü Doton'un zemin rengi.
const KA = preload("res://scripts/combat/fx/katon_alev.gd")
static var _zmat := {}


static func _zk(pos: Vector3) -> Color:
	var g: Color = preload("res://scripts/combat/fx/lib/doton_lib.gd").pal(pos)["body"]
	return Color(clampf(g.r / 0.45, 0.4, 1.6), clampf(g.g / 0.375, 0.4, 1.6), clampf(g.b / 0.33, 0.4, 1.6))


static func sahne(pj, id: String, ad: String, pos: Vector3, yon: Vector3, olcek := 1.0, toprak := false, o := {}) -> Node3D:
	var d = KA.kur(id, ad, olcek, o)
	if toprak:
		var k := _zk(pos)
		var key := "%s/%s/%s" % [id, ad, k.to_html()]
		if not _zmat.has(key):
			var sm: ShaderMaterial = (d.hepsi[0] as MeshInstance3D).material_override.duplicate()
			for a in ["c_beyaz", "c_sari", "c_turuncu", "c_kizil", "c_kor"]:
				var v = sm.get_shader_parameter(a)
				if v is Vector3:
					sm.set_shader_parameter(a, v * Vector3(k.r, k.g, k.b))
			_zmat[key] = sm
		for m in d.hepsi:
			(m as MeshInstance3D).material_override = _zmat[key]
	KA.koy(pj, d, pos, yon)
	return d


## Kopan toprak topakları: kendi Blender gövdeleri, zemin renginde; balistik uçar, yere düşünce iner ve kaybolur
static func topak(pj, id: String, n: int, pos: Vector3, yon: Vector3, hiz := Vector2(4.0, 9.0), yuk := Vector2(3.0, 7.0), boy := 1.0, yay := PI) -> void:
	var kl: Array = KA.kareler(id, "topak")
	var k: Color = preload("res://scripts/combat/fx/lib/doton_lib.gd").pal(pos)["body"]   # topağın köşe rengi beyaza yakın gölge: zeminin kendi rengiyle çarpılır (oran değil; oranla bej çıkıyordu)
	var key := "topak/" + k.to_html()
	if not _zmat.has(key):
		var m := StandardMaterial3D.new()
		m.vertex_color_use_as_albedo = true
		m.albedo_color = Color(k.r, k.g, k.b)
		m.roughness = 1.0
		m.metallic_specular = 0.0
		m.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		_zmat[key] = m
	var f := Vector3(yon.x, 0.0, yon.z).normalized() if Vector3(yon.x, 0.0, yon.z).length() > 0.1 else Vector3.FORWARD
	for i in n:
		var mi := MeshInstance3D.new()
		mi.mesh = kl[i % kl.size()]
		mi.material_override = _zmat[key]
		pj.get_tree().current_scene.add_child(mi)
		var a := randf_range(-yay, yay)
		var v := f.rotated(Vector3.UP, a) * randf_range(hiz.x, hiz.y) + Vector3.UP * randf_range(yuk.x, yuk.y)
		var p0 := pos + f.rotated(Vector3.UP, a) * randf_range(0.3, 1.2) * boy + Vector3.UP * 0.2
		var don := Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9))
		var b := boy * randf_range(0.6, 1.3)
		var zf: float = Game.jutsu_floor_at(p0 + Vector3(v.x, 0, v.z) * (2.0 * v.y / 9.8)).y
		var sure := (v.y + sqrt(maxf(0.0, v.y * v.y + 2.0 * 9.8 * (p0.y - zf)))) / 9.8
		mi.global_position = p0
		mi.scale = Vector3.ONE * b
		var tw := mi.create_tween()
		tw.tween_method(func(t: float):
			mi.global_position = p0 + v * t + Vector3.DOWN * 4.9 * t * t
			mi.rotation = don * t, 0.0, sure, sure)
		tw.tween_interval(randf_range(0.6, 1.4))
		tw.tween_property(mi, "global_position:y", zf - 0.4 * b, 0.6)
		tw.tween_callback(mi.queue_free)


## Katı Blender parçası (pençe, bakla, yelpaze kanadı, sandık...): köşe renkli iki tonlu mat boya
static var _pmat: StandardMaterial3D
static func parca(id: String, ad: String, i := 0) -> MeshInstance3D:
	if _pmat == null:
		_pmat = StandardMaterial3D.new()
		_pmat.vertex_color_use_as_albedo = true
		_pmat.roughness = 1.0
		_pmat.metallic_specular = 0.0
		_pmat.diffuse_mode = BaseMaterial3D.DIFFUSE_TOON
		_pmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var m := MeshInstance3D.new()
	m.mesh = KA.kareler(id, ad)[i]
	m.material_override = _pmat
	return m


## Edo Tensei kül-kâğıt pulları (Blender edo/pul, yassı): yerden sarmal çizerek bedenin çevresine sarılır, yapışır, sonra kırılıp dökülür
static func pullar(pj, ayak: Vector3, h: float, n := 46, kal := 0.5) -> void:
	for i in n:
		var mi := parca("edo", "pul", i % 6)
		pj.get_tree().current_scene.add_child(mi)
		var a0 := randf() * TAU
		var y := h * (float(i) / n) * 0.95 + 0.1
		var r0 := randf_range(1.3, 2.0)
		var r1 := randf_range(0.26, 0.4) * clampf(h / 1.8, 0.7, 2.0)
		var don := randf_range(2.5, 4.5)
		var b := randf_range(1.2, 2.0)
		mi.scale = Vector3.ONE * b
		var gec := randf_range(0.0, 0.35)
		var ag := randf_range(-1, 1)
		var tw := mi.create_tween()
		tw.tween_interval(gec)
		tw.tween_method(func(u: float):
			var q := 1.0 - pow(1.0 - u, 2.0)
			var a := a0 + don * q
			mi.global_position = ayak + Vector3(cos(a) * lerpf(r0, r1, q), y * q, sin(a) * lerpf(r0, r1, q))
			mi.rotation = Vector3(ag * (1.0 - q) * 6.0, -a + PI * 0.5, ag * (1.0 - q) * 4.0), 0.0, 1.0, 0.75)
		tw.tween_interval(kal + randf_range(0.0, 0.3))
		var p1 := Vector3.ZERO
		tw.tween_callback(func(): p1 = mi.global_position)
		var v := Vector3(randf_range(-1.5, 1.5), randf_range(0.5, 2.0), randf_range(-1.5, 1.5))
		tw.tween_method(func(u: float):                    # kırılır: kopup savrulur, döner, küçülür
			mi.global_position = p1 + v * u + Vector3.DOWN * 3.0 * u * u
			mi.rotation += Vector3(0.2, 0.15, 0.1)
			mi.scale = Vector3.ONE * b * (1.0 - u), 0.0, 1.0, 0.7)
		tw.tween_callback(mi.queue_free)


## Yer izi: tekniğin kendi deseni (parlamasız); yon = resmin yukarısı
static func yer_izi(pj, id: String, pos: Vector3, boy: Vector2, sn: float, yon := Vector3.ZERO) -> void:
	KA.iz(pj, id, pos, boy, sn, yon, 0.0)
