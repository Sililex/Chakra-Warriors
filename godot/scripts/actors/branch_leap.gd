extends Node
## Daldan dala atlama (kanon: ninjalar ormanda yerden değil dallardan gider). Ulaşılabilen dalda yuvarlak işaret belirir; Ctrl'ye her
## basış bir atlayış. Havadayken basılan Ctrl saklanır: ayak dala değer değmez sıradaki dala itilir, zincir durmadan akar ve hızlanır.
## Dal = ağacın kendi dal kapsülü ("limb"); varınca oyuncunun dal koşusu devralır (Player._limb_try).

const ISTE := 0.12        # hedef arama aralığı (sn)
const MENZIL := 40.0
const AGIR := 34.0        # yayın yerçekimi (oyuncununki 36): süre yalnız uzaklıktan hesaplanınca alçak ve uzun atlayış havada süzülüyordu (2026-12-31)
const BEDEL := 2.0        # chakra: yalnız ayak tabanı
## Basılı tutma (kullanıcı 2026-12-24: "ctrl'ye basılı tutunca hıza göre menzil alıp daha uzaklara atlayabilelim, hız bir işe yarasın"):
## kısa basış eskisi gibi en uygun yere atlar; tutunca işaret öne doğru uzaklaşır, bırakınca oraya atlanır. En uzak nokta hız ustalığından
const TUT := 0.17         # bundan kısa basış = sıradan atlayış
const TUT_DOLUM := 0.6    # menzilin tamamına açılma süresi
const TUT_ILK := 34.0

var p: Player
var ucus := false
var kesildi := false       # atlayış havada kesildi: ayak bir yere değmeden yeni atlayış yok (Ctrl > Shift > Space ile uçuluyordu)
var hedef := {}           # {"cs", "gv", "n": inilecek nokta}
var zincir := 0
var _t := 0.0
var _T := 1.0
var _a := Vector3.ZERO
var _b := Vector3.ZERO
var _h := 1.0
var _var := {}            # varılacak dal
var _basildi := false
var _ara := 0.0
var _takla := false
var _temas := 0.0         # dala değdikten sonra geçen süre (iniş pozu)
var _isaret: Control
var _bekle := 0.0
var _ny := 0.0            # işaretin belirme payı
var tut := -1.0           # Ctrl ne zamandır basılı (-1: değil)
var _uzun := false        # süren atlayış basılı tutularak yapıldı
var _coken := false       # çömelme duruşu açık


func _ready() -> void:
	p = get_parent()
	var cl := CanvasLayer.new()
	cl.set_meta("oyun_ui", true)   # çekim tuşu bunu da gizler
	cl.layer = 1
	add_child(cl)
	_isaret = Control.new()
	_isaret.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_isaret.set_anchors_preset(Control.PRESET_FULL_RECT)
	_isaret.draw.connect(_ciz)
	cl.add_child(_isaret)


## Ayarlar > Genel (2026-12-31 oyuncu isteği): kapalıyken Ctrl yalnız süper zıplama; dal / çatı hedefi hiç aranmaz
static func acik() -> bool:
	return bool(Game.settings.get("dal_atlama", true))


## Ctrl: atlayabildiyse true
func bas() -> bool:
	if not acik() and not ucus:
		return false
	if ucus:
		_basildi = true
		return true
	if not _hazir():
		return false
	if p.limb_on and not p.in_fight():   # dalda (yerde tutuş = Player süper zıplaması): basış mı, tutuş mu bırakınca belli olur
		tut = 0.0
		return true
	return _hemen()


## hızla açılan en uzak atlayış (m): acemi ~45, usta ~125; hız veren teknikler ve yol yetenekleri de uzatır
func menzil() -> float:
	var h: float = LazyFx.g("Mastery").get_v(Game.profile, "hiz")
	return clampf((42.0 + h * 0.55) * (1.0 + LazyFx.g("Stats").skill(Game.profile, "leap")) * Buffs.mod("speed"), 34.0, 170.0)


func tutuyor() -> bool:
	return tut >= TUT


func _tut_menzil() -> float:
	return lerpf(TUT_ILK, menzil(), smoothstep(0.0, 1.0, clampf((tut - TUT) / TUT_DOLUM, 0.0, 1.0)))


func _tut_bitir() -> void:
	tut = -1.0
	_ara = 0.0
	if _coken:
		_coken = false
		p.model.overlay.set_pose("charge", 0.0)


func _tut_adim(dt: float) -> void:
	if ucus or not _hazir() or p.in_fight() or Game.ui_open or not (p.grounded or p.limb_on):
		_tut_bitir()
		return
	if Input.is_action_pressed("leap"):
		var once := tut
		tut += dt
		if tut >= TUT:
			if once < TUT:
				hedef = {}
				_ara = 0.0
			# duran oyuncu çömelip hazırlanır, koşan koşusunu kesmez
			var dur: bool = p.grounded and p.wish_dir().length() < 0.2
			if dur:
				var y: Vector3 = p.cam_forward()
				p.facing = lerp_angle(p.facing, atan2(-y.x, -y.z), minf(1.0, dt * 12.0))
				p.model.overlay.charge_k = clampf((tut - TUT) / TUT_DOLUM, 0.0, 1.0)
			if dur != _coken:
				_coken = dur
				p.model.overlay.set_pose("charge", 1.0 if dur else 0.0)
		return
	var uzun := tut >= TUT
	if uzun and (hedef.is_empty() or not hedef.get("uzun", false) or not is_instance_valid(hedef["gv"])):
		hedef = _bul()
	_tut_bitir()
	if not uzun:
		_hemen()
	elif not hedef.is_empty():
		_basla()
	else:
		_hemen()   # uzakta inilecek yer yoksa (saçak / tel altı) tuş boşa gitmez: yakındaki dala / çatıya sıradan atlayış


## Konarken Ctrl basılıysa zincir kendiliğinden sürer (oyuncu isteği: her ağaçta yeniden basmak yerine basılı tut)
func _surdur() -> bool:
	return Input.is_action_pressed("leap") and not Game.ui_open and not p.in_fight()


## Konunca tuş basılıysa sıradaki sıçrayış: dal / çatı; yoksa tutuş sürer
func _sonraki() -> bool:
	if not _hazir():
		return false
	hedef = _bul()
	if not hedef.is_empty():
		_basla()
		return true
	if _surdur():   # inilecek yer yok: dalda uzağa nişan, yerde süper zıplama için güç toplama sürer
		if p.limb_on:
			tut = 0.0
		else:
			p._leap_sur = true
	return false


func _hemen() -> bool:
	if hedef.is_empty() or not is_instance_valid(hedef["gv"]) or (not hedef.get("yer", false) and not is_instance_valid(hedef["cs"])):
		hedef = _bul()
	if hedef.is_empty():
		if p.limb_on and acik():   # dalda: basış kısa süre bekletilir (kamera dönerken), dalın ucundan boşluğa fırlatmaz
			_bekle = 0.45
			return true
		return false
	_basla()
	return true


func _hazir() -> bool:
	if kesildi and (p.grounded or p.limb_on or p.swimming or p.wall_n != Vector3.ZERO):
		kesildi = false
	return not kesildi and p.fly_src == "" and p.mantle_t < 0.0 and p.input_locked <= 0.0 and p.hp > 0.0 and p.chakra >= BEDEL and not p.swimming \
		and not p.lay_low and not (p.has_status("stun") or p.has_status("bind") or p.has_status("frozen")) \
		and not (p.combat != null and p.combat.busy())


func _basla() -> void:
	var ov = p.model.overlay
	_a = p.global_position
	if p.limb_on:
		_a = p.limb_a + p.limb_u * p.limb_t + p.wall_n * p.limb_r
	if p.wall_n != Vector3.ZERO:
		p._leave_wall()
	_var = hedef
	_b = _var["n"]
	hedef = {}
	_ara = 0.0
	_basildi = false
	_t = 0.0
	var d := _a.distance_to(_b)
	# 2026-12-23 oyuncu isteği: hız ustalıkla gelişir (akademi öğrencisi ağır ve kontrollü atlar); koşarken basınca hızlı ama isabeti az
	var us := clampf(LazyFx.g("Mastery").get_v(Game.profile, "hiz") / 60.0, 0.0, 1.0)
	var kosu := Input.is_action_pressed("dash") and Keys.held("dash") and not Game.ui_open
	_uzun = _var.get("uzun", false)
	_h = float(_var.get("h", _yuk(_a, _b)))
	if kosu and not _uzun:
		var sap := _sapma(_b, lerpf(1.7, 0.5, us))
		if _acik(_a, sap, _var["gv"], _yuk(_a, sap)):   # kayan nokta duvarın içine / arkasına düşmesin
			_b = sap
			_h = _yuk(_a, _b)
		d = _a.distance_to(_b)
	if _uzun:
		_T = maxf(clampf(d / lerpf(30.0, 56.0, us), 0.7, 2.6), 0.3 * sqrt(_h))   # yüksek yay daha uzun sürer
	else:
		_T = clampf(d / (lerpf(23.0, 38.0, us) if kosu else lerpf(16.0, 28.0, us)), 0.42, 2.2) / (1.0 + minf(zincir, 5) * 0.06)
	_T = maxf(0.36, minf(_T, sqrt(8.0 * _h / AGIR) / (1.0 if _uzun else 1.0 + minf(zincir, 5) * 0.06)))   # yay hiçbir zaman gerçek düşüşten yavaş inmez
	zincir += 1
	_takla = zincir % 4 == 3 and _T > 0.55 and not _uzun
	ucus = true
	p.chakra -= BEDEL + (maxf(0.0, d - 30.0) * 0.07 if _uzun else 0.0)   # uzağa atlamak daha çok chakra
	LazyFx.g("Mastery").gain(Game.profile, "hiz", 0.04 + (d * 0.0008 if _uzun else 0.0))
	p.grounded = false
	p.leaping = false
	p.leap_charge = -1.0
	p.flip_t = -1.0
	p.jumps = 1
	var y := _b - _a
	p.facing = atan2(-y.x, -y.z)
	_sol = not _sol   # inen ayak şimdi iten ayak
	inis_t = 0.0
	for k in ["leap", "ninja_run", "charge"]:
		ov.snap(k, 0.0)
	ov.tuck = 0.0
	if _uzun:
		p.model.play("super_ileri", 0.06, 1.0, true)   # uzun atlayışın duruşları: fırlayış, tepe, iniş (model.super_poz)
		FX.dust(_a, 0.9)
		Sfx.play("leap", null, 1.0, 1.0)
	else:
		p.model.play("leap_go_l" if _sol else "leap_go_r", 0.05, 1.0 / _T, true)   # Blender klibi 1 sn: uçuş süresine yayılır (plan/blender/anim/hareket.py dal_git)
	Sfx.play("jump", _a, 1.0, 0.8)
	Sfx.play("whoosh", _a, 1.15 + 0.05 * minf(zincir, 5), 0.7 if kosu else 0.4)
	FX.speed_lines(_a + Vector3.UP, y.normalized())


## uçuş: kendi yayı (yol boşluğu hedef seçilirken ışınla yoklandı)
func ilerle(dt: float) -> void:
	if p.hp <= 0.0 or p.has_status("stun") or p.has_status("bind") or p.has_status("frozen") or not is_instance_valid(_var["gv"]) or (not _var.get("yer", false) and not is_instance_valid(_var["cs"])):
		_birak()
		return
	_t += dt
	var s := clampf(_t / _T, 0.0, 1.0)
	var onc := p.global_position
	var y := _yay(_a, _b, _h, s)
	# yol hedef seçilirken yoklandı; sonradan yüklenen / araya giren duvar olursa içine girmeden önünde bırakılır
	if s > 0.05 and s < 0.94:
		var ce: KinematicCollision3D = p.move_and_collide(y - onc, true, 0.02)
		if ce != null and ce.get_collider() != _var["gv"] and ce.get_normal().dot((y - onc).normalized()) < -0.25:
			p.global_position = onc + ce.get_travel()
			_birak()
			return
	p.global_position = y
	p.velocity = (y - onc) / maxf(dt, 0.001)
	var ov = p.model.overlay
	var b := Basis(Vector3.UP, p.facing)
	var egim := 0.0   # eğim klibin kendisinde; yalnız taklada bütün beden döner
	if _takla and s > 0.2 and s < 0.8:
		egim -= TAU * smoothstep(0.2, 0.8, s)
		ov.tuck = sin(PI * (s - 0.2) / 0.6)
	else:
		ov.tuck = 0.0
	if _uzun:
		p.model.super_poz(p.velocity.y, 1.0 if (1.0 - s) * _T < 0.30 else 50.0)
	var c := Vector3(0, 0.95 * p.model.age_scale, 0)
	b = b * Basis(Vector3.RIGHT, egim)
	p.model.transform = Transform3D(b.scaled(Vector3.ONE * p.model.age_scale), c - b * c)
	if s >= 1.0:
		_kon()


static func _yay(a: Vector3, b: Vector3, h: float, s: float) -> Vector3:
	return a.lerp(b, s) + Vector3.UP * h * 4.0 * s * (1.0 - s)


## yayın yüksekliği: hedefe her zaman YUKARIDAN inilir. Yakın ve yüksek çatıda yay çatının altından yükselip saçağın / duvarın içinden
## geçiyordu (kullanıcı 2026-12-24 "ctrl bazen duvarlara giriyor")
static func _yuk(a: Vector3, b: Vector3) -> float:
	return maxf(0.8 + a.distance_to(b) * 0.085, maxf(0.0, b.y - a.y) * 0.3 + 1.0)


## Koşarak atlayışta konma noktası biraz kayar: dalda dal boyunca, çatıda / kayada basılabilir yüzeyin üstünde (boşluğa düşürmez)
func _sapma(n: Vector3, en: float) -> Vector3:
	if not _var.get("yer", false):
		var cs: CollisionShape3D = _var["cs"]
		var u := cs.global_transform.basis.y.normalized()
		var yr: float = maxf(0.0, cs.shape.height * 0.5 - cs.shape.radius - 0.3)
		var t := (n - cs.global_position).dot(u)
		return n + u * (clampf(t + randf_range(-en, en), -yr, yr) - t) if yr > 0.0 else n
	var a := randf() * TAU
	var q := n + Vector3(cos(a), 0, sin(a)) * randf() * en
	var c := p.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 1.2, q - Vector3.UP * 0.8, 1, [p.get_rid()]))
	return c["position"] if not c.is_empty() and (c["normal"] as Vector3).y > 0.6 else n


## Havada Shift: atlayış yarıda kesilir, oyuncu serbest kalır (ardından hava atılması gelir)
func iptal() -> void:
	if ucus:
		kesildi = true
		_birak()


func _birak() -> void:
	ucus = false
	zincir = 0
	p.velocity = p.velocity.limit_length(14.0)
	p.model.overlay.tuck = 0.0
	p.model.transform = Transform3D(Basis(Vector3.UP, p.facing).scaled(Vector3.ONE * p.model.age_scale), Vector3.ZERO)


func _kon() -> void:
	ucus = false
	var yon := Vector3(_b.x - _a.x, 0, _b.z - _a.z).normalized()
	var cs: CollisionShape3D = _var["cs"]
	var gv: CollisionObject3D = _var["gv"]
	p.model.overlay.tuck = 0.0
	p.model.play("leap_in_l" if _sol else "leap_in_r", 0.05, 1.15, true)
	inis_t = 0.42
	Sfx.play("land" if _var.get("yer", false) else "step_wood", _b, 1.0, 0.8)
	if _var.get("yer", false):   # çatı / kaya / duvar üstü: ayakla iner, yürüyerek devam
		p.global_position = _b + Vector3.UP * 0.05
		var hz := Vector2(_b.x - _a.x, _b.z - _a.z).length() / maxf(_T, 0.1)
		p.velocity = yon * (clampf(hz * 0.35, 4.0, 15.0) if _surdur() or p.wish_dir().length() > 0.2 else 4.0)   # koşan / tutan hızını taşır
		p.land_t = 0.0      # kendi iniş klibi var: genel iniş hareketi üstüne binmez
		p.hamle_t = inis_t
		p.model.transform = Transform3D(Basis(Vector3.UP, p.facing).scaled(Vector3.ONE * p.model.age_scale), Vector3.ZERO)
		_temas = 0.0
		if _basildi or _surdur():
			_sonraki()
		return
	for o in gv.get_shape_owners():
		if gv.shape_owner_get_owner(o) == cs:
			if not p._limb_try(gv, gv.shape_owner_get_shape_index(o, 0), _b):
				_birak()
				return
			p.limb_fwd = p.limb_u * (1.0 if p.limb_u.dot(yon) >= 0.0 else -1.0)
			# dalın üstüne dik iner: hedef nokta dalın yanına düşünce beden o yüzeyin normaline göre yan yatıyordu
			# (2026-12-21 kullanıcı: "dala atlayınca inişte yan duruyor, düz durması lazım")
			var ust: Vector3 = Vector3.UP - p.limb_u * p.limb_u.y
			if ust.length() > 0.1:
				p.wall_n = ust.normalized()
			break
	if not p.limb_on:
		_birak()
		return
	_temas = 0.0
	p._limb_move(0.0)
	if (_basildi or _surdur()) and not _sonraki() and _hazir():
		_bekle = 0.45


func _physics_process(dt: float) -> void:
	if Game.paused or p.model == null:
		return
	var ov = p.model.overlay
	if inis_t > 0.0:
		inis_t -= dt   # iniş klibi sürüyor: dalda bekleyiş onu kesmez (player.gd _limb_move); yürünürse erken biter
		if p.wish_dir().length() > 0.2 and inis_t < 0.28:
			inis_t = 0.0
	if not ucus and _temas < 2.0:
		_temas += dt
		if _temas > 1.2:
			zincir = 0
	if tut >= 0.0:
		_tut_adim(dt)
	_ara -= dt
	if _ara <= 0.0:
		_ara = ISTE
		# duran ve aynı yöne bakan oyuncuda hedef değişmez: çevre yarım saniyede bir taranır (her taramada 100'den çok ışın)
		var yer: Vector3 = p.global_position
		var yon: Vector3 = p.cam_forward() + p.wish_dir()
		_ayni += 1
		if ucus or tutuyor() or _ayni >= 5 or yer.distance_to(_son_yer) > 0.3 or yon.distance_to(_son_yon) > 0.04 or (not hedef.is_empty() and not is_instance_valid(hedef["gv"])):
			_ayni = 0
			_son_yer = yer
			_son_yon = yon
			hedef = _bul()
	if _bekle > 0.0:
		_bekle -= dt
		if not ucus and p.limb_on and not hedef.is_empty() and _hazir():
			_bekle = 0.0
			_basla()
	var on := not hedef.is_empty() and not Game.ui_open and Hud.visible and p.leap_charge < Player.LEAP_KISA and (tutuyor() or int(Game.settings.get("leap_mark", 0)) < 2)   # tutarken nereye gidileceği hep görünür
	_ny = move_toward(_ny, 1.0 if on else 0.0, dt * 7.0)
	if _ny > 0.0 or _cizili:   # gösterilecek dal yokken her fizik adımında yeniden çizilmez
		_isaret.queue_redraw()
	_cizili = _ny > 0.0


var _cizili := true
var _ayni := 0
var _son_yer := Vector3.INF
var _son_yon := Vector3.INF
var _sol := false     # bu atlayışta inen ayak sol mu
var inis_t := 0.0     # iniş klibinin kalan süresi


## dallı gövdeler 32 m'lik hücrelerde: bütün dünyanın gövdeleri saniyede 8 kez tek tek ölçülüyordu
const GHUCRE := 32.0
static var _govde_h := {}
static var _govde_say := -1
func _yakin_govde(at: Vector3, uz := MENZIL) -> Array:
	var say := get_tree().get_node_count_in_group("dal_govde")
	if say != _govde_say:
		_govde_say = say
		_govde_h.clear()
		for gv in get_tree().get_nodes_in_group("dal_govde"):
			var k := Vector2i(floori((gv as Node3D).global_position.x / GHUCRE), floori((gv as Node3D).global_position.z / GHUCRE))
			if not _govde_h.has(k):
				_govde_h[k] = []
			_govde_h[k].append(gv)
	var out := []
	var r := ceili((uz + 9.0) / GHUCRE)
	var c := Vector2i(floori(at.x / GHUCRE), floori(at.z / GHUCRE))
	for x in range(-r, r + 1):
		for z in range(-r, r + 1):
			out.append_array(_govde_h.get(c + Vector2i(x, z), []))
	return out


## sıradan ağaç gövdeleri aynı hücre dizininde: tarama yalnız yakın hücrelere bakar
static var _agac_h := {}
static var _agac_say := -1
func _yakin_agac(at: Vector3) -> Array:
	var say := get_tree().get_node_count_in_group("agac_govde")
	if say != _agac_say:
		_agac_say = say
		_agac_h.clear()
		for gv in get_tree().get_nodes_in_group("agac_govde"):
			var k := Vector2i(floori((gv as Node3D).global_position.x / GHUCRE), floori((gv as Node3D).global_position.z / GHUCRE))
			if not _agac_h.has(k):
				_agac_h[k] = []
			_agac_h[k].append(gv)
	var out := []
	var c := Vector2i(floori(at.x / GHUCRE), floori(at.z / GHUCRE))
	for x in range(-6, 7):
		for z in range(-6, 7):
			out.append_array(_agac_h.get(c + Vector2i(x, z), []))
	return out


func _bul() -> Dictionary:
	if not acik():
		return {}
	var bas_n: Vector3 = _b if ucus else p.global_position
	if not ucus and p.limb_on:
		bas_n = p.limb_a + p.limb_u * p.limb_t + p.wall_n * p.limb_r
	if not ucus and (not _hazir() or p.in_fight()):
		return {}
	if Interiors.inst != null and Interiors.inst.inside != "":
		return {}
	var simdi = _var.get("gv") if ucus or p.limb_on else null
	var ileri: Vector3 = p.wish_dir()
	ileri = p.cam_forward() if ileri.length() < 0.2 else (ileri.normalized() + p.cam_forward() * 0.6).normalized()
	if tutuyor() and not ucus:
		return _uzak_bul(bas_n, _tut_menzil(), simdi)
	var ad := []
	for gv in _yakin_govde(bas_n):
		if not is_instance_valid(gv) or gv == simdi:
			continue
		var go: Vector3 = gv.global_position
		if Vector2(go.x - bas_n.x, go.z - bas_n.z).length() > MENZIL + 9.0:
			continue
		for cs in gv.get_children():
			if not (cs is CollisionShape3D) or not cs.has_meta("limb") or cs.disabled or not (cs.shape is CapsuleShape3D):
				continue
			var gx: Transform3D = cs.global_transform
			var u := gx.basis.y.normalized()
			if absf(u.y) > 0.55 or cs.shape.radius < 0.14:
				continue
			var yr: float = maxf(0.05, cs.shape.height * 0.5 - cs.shape.radius)
			if (gx.origin + u * yr - go).length() < (gx.origin - u * yr - go).length():
				u = -u
			var n: Vector3 = gx.origin + u * yr * 0.1 + Vector3.UP * float(cs.shape.radius)   # dalın ortası: gövdeye de uca da sıkışmaz
			var f := n - bas_n
			var yatay := Vector2(f.x, f.z).length()
			if yatay < 5.0 or yatay > MENZIL or f.y > 15.0 or f.y < -14.0 or n.y - Game.ground_height(n.x, n.z) < 2.5:
				continue
			var ac := ileri.dot(Vector3(f.x, 0, f.z).normalized())
			if ac < 0.25:
				continue
			# tam önde, orta uzaklıkta ve aynı yükseklikteki dal öne geçer
			ad.append([(1.0 - ac) * 60.0 + absf(yatay - 22.0) * 0.5 + absf(f.y - 1.0) * (0.9 if p.limb_on or ucus else 0.4), n, cs, gv])
	ad.sort_custom(func(x, y): return x[0] < y[0])
	for i in mini(ad.size(), 14):
		if _acik(bas_n, ad[i][1], ad[i][3]):
			return {"n": ad[i][1], "cs": ad[i][2], "gv": ad[i][3]}
	return _yer_bul(bas_n, ileri)


## Basılı tutarken: kameranın baktığı yönde, açılan menzilin ucuna en yakın inilecek yer (dal, çatı, kaya; yoksa düz zemin)
func _uzak_bul(bas_n: Vector3, uz: float, simdi) -> Dictionary:
	var sp := p.get_world_3d().direct_space_state
	var fy: Vector3 = p.cam_forward()
	fy = Vector3(fy.x, 0, fy.z).normalized()
	var pay := 15.0 + maxf(0.0, uz - 40.0) * 0.25
	var ad := []   # [puan, nokta, kapsül, gövde]
	for gv in _yakin_govde(bas_n, uz):
		if not is_instance_valid(gv) or gv == simdi:
			continue
		var go: Vector3 = gv.global_position - bas_n
		var gy := Vector2(go.x, go.z).length()
		if gy > uz + 9.0 or gy < uz * 0.5 or fy.dot(Vector3(go.x, 0, go.z) / maxf(gy, 0.1)) < 0.93:
			continue
		for cs in gv.get_children():
			if not (cs is CollisionShape3D) or not cs.has_meta("limb") or cs.disabled or not (cs.shape is CapsuleShape3D):
				continue
			var u: Vector3 = cs.global_transform.basis.y.normalized()
			if absf(u.y) > 0.55 or cs.shape.radius < 0.14:
				continue
			var n: Vector3 = cs.global_position + Vector3.UP * float(cs.shape.radius)
			var f := n - bas_n
			var yt := Vector2(f.x, f.z).length()
			var ac := fy.dot(Vector3(f.x, 0, f.z) / maxf(yt, 0.1))
			if yt > uz or ac < 0.95 or absf(f.y) > pay or n.y - Game.ground_height(n.x, n.z) < 2.5:
				continue
			ad.append([(uz - yt) + (1.0 - ac) * 300.0 - 8.0, n, cs, gv])
	for oran: float in [1.0, 0.92, 0.84, 0.75, 0.65, 0.54, 0.42, 0.32]:
		for aci: float in [0.0, -5.0, 5.0, -10.0, 10.0]:
			var q := bas_n + fy.rotated(Vector3.UP, deg_to_rad(aci)) * uz * oran
			var c := sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, bas_n.y + pay + 2.0, q.z), Vector3(q.x, bas_n.y - pay * 1.6 - 6.0, q.z), 1, [p.get_rid()]))
			var ze: float = Game.ground_height(q.x, q.z)
			var su: float = Game.water_level(q.x, q.z)
			var n := Vector3(q.x, maxf(ze, su), q.z)
			var gv: Node = p   # arazinin / suyun yüzü: tutunulacak bir gövde yok
			var duz := true
			if not c.is_empty() and (c["position"] as Vector3).y > n.y + 0.4:
				if (c["normal"] as Vector3).y < 0.78 or not _genis(sp, c["position"]):
					continue
				n = c["position"]
				gv = c["collider"]
				duz = n.y - ze < 1.6
			elif su <= ze and absf(Game.ground_height(q.x + fy.x * 1.5, q.z + fy.z * 1.5) - Game.ground_height(q.x - fy.x * 1.5, q.z - fy.z * 1.5)) > 2.4:
				continue   # dik yamaç
			if absf(n.y - bas_n.y) > pay * 1.6 + 6.0 or oran < 0.5 and duz:   # yakındaki düz yere uzun atlanmaz; yakındaki çatı son çare
				continue
			if not sp.intersect_ray(PhysicsRayQueryParameters3D.create(n + Vector3.UP * 0.2, n + Vector3.UP * 2.1, 1, [p.get_rid()])).is_empty():
				continue
			ad.append([uz * (1.0 - oran) + absf(aci) * 1.2 + (6.0 if duz else 0.0), n + Vector3.UP * 0.05, null, gv])
	ad.sort_custom(func(x, y): return x[0] < y[0])
	for i in mini(ad.size(), 14):
		var h := _yuk(bas_n, ad[i][1])
		for kat: float in [1.0, 1.9, 3.2, 5.0]:   # önünde ev / ağaç varsa daha yüksek yayla üstünden (köy evleri 10-12 m: sokakta hiç hedef çıkmıyordu)
			var hk := minf(h * kat, 32.0)
			if _acik(bas_n, ad[i][1], ad[i][3], hk):
				return {"n": ad[i][1], "cs": ad[i][2], "gv": ad[i][3], "yer": ad[i][2] == null, "uzun": true, "h": hk}
	return {}


## 2026-12-21 kullanıcı: "atlanabilecek yerleri tara, ctrl ile seri seri atlayalım": dal yoksa öndeki yüksek, üstü açık, basılabilir
## yüzey (çatı, kaya, duvar üstü, platform). Yukarıdan aşağı ışınla bulunur; yerden en az 1,6 m yüksekte ya da bulunduğun yerden yukarıda
func _yer_bul(bas_n: Vector3, ileri: Vector3) -> Dictionary:
	var sp := p.get_world_3d().direct_space_state
	var ad := []
	var fy := Vector3(ileri.x, 0, ileri.z).normalized()
	if fy.length() < 0.5:
		return {}
	for uz: float in [7.0, 10.0, 13.0, 17.0, 21.0, 26.0, 31.0]:
		for aci: float in [-36.0, -18.0, 0.0, 18.0, 36.0]:
			var d := fy.rotated(Vector3.UP, deg_to_rad(aci))
			var q := bas_n + d * uz
			var r := PhysicsRayQueryParameters3D.create(Vector3(q.x, bas_n.y + 16.0, q.z), Vector3(q.x, bas_n.y - 12.0, q.z), 1, [p.get_rid()])
			var c := sp.intersect_ray(r)
			if c.is_empty() or (c["normal"] as Vector3).y < 0.78:
				continue
			var n: Vector3 = c["position"]
			var yuk: float = n.y - Game.ground_height(n.x, n.z)
			if yuk < 1.6 and n.y < bas_n.y + 1.2:
				continue   # düz yer: oraya yürünür, atlanmaz
			if n.y - bas_n.y > 15.0:
				continue
			# üstünde ayakta durulacak boşluk
			var r2 := PhysicsRayQueryParameters3D.create(n + Vector3.UP * 0.15, n + Vector3.UP * 2.0, 1, [p.get_rid()])
			if not sp.intersect_ray(r2).is_empty():
				continue
			if not _genis(sp, n):
				continue
			ad.append([absf(aci) * 0.6 + absf(uz - 16.0) * 0.5 + absf(n.y - bas_n.y - 2.0) * 0.3, n + Vector3.UP * 0.05, c["collider"]])
	# normal ağaçlar: dal kapsülü yok, gövde tepesi (dalların ayrıldığı çatal) iniş noktası
	for gv in _yakin_agac(bas_n):
		if not is_instance_valid(gv):
			continue
		for cs in gv.get_children():
			if not (cs is CollisionShape3D) or (cs as CollisionShape3D).disabled or not ((cs as CollisionShape3D).shape is CylinderShape3D):
				continue
			var cy: CylinderShape3D = (cs as CollisionShape3D).shape
			var n2: Vector3 = (cs as Node3D).global_position + Vector3.UP * (cy.height * 0.5 + 0.02)
			var f2 := n2 - bas_n
			var yt := Vector2(f2.x, f2.z).length()
			if yt < 5.0 or yt > 32.0 or f2.y > 14.0 or f2.y < -12.0 or n2.y - Game.ground_height(n2.x, n2.z) < 2.5:
				continue
			var ac2 := fy.dot(Vector3(f2.x, 0, f2.z).normalized())
			if ac2 < 0.6:
				continue
			ad.append([(1.0 - ac2) * 40.0 + absf(yt - 14.0) * 0.5 + absf(f2.y - 1.0) * 0.3 - 3.0, n2, gv])
	ad.sort_custom(func(x, y): return x[0] < y[0])
	for i in mini(ad.size(), 10):
		if _acik(bas_n, ad[i][1], ad[i][2]):
			return {"n": ad[i][1], "cs": null, "gv": ad[i][2], "yer": true}
	return {}


## Ayak basılacak genişlik: tel, korkuluk, direk ucu, saçak kenarı hedef olmaz (oyuncu 2026-12-23: halka elektrik teline ve
## surun korkuluğuna kilitleniyordu). Dört yanın en az üçünde aynı yüzey sürmeli
func _genis(sp: PhysicsDirectSpaceState3D, n: Vector3) -> bool:
	var say := 0
	for d: Vector3 in [Vector3(0.55, 0, 0), Vector3(-0.55, 0, 0), Vector3(0, 0, 0.55), Vector3(0, 0, -0.55)]:
		var r := PhysicsRayQueryParameters3D.create(n + d + Vector3.UP * 0.7, n + d - Vector3.UP * 0.6, 1, [p.get_rid()])
		if not sp.intersect_ray(r).is_empty():
			say += 1
	return say >= 3


## yay boyunca gövde / duvar / arazi var mı
func _acik(a: Vector3, b: Vector3, gv: Node, h := -1.0) -> bool:
	var sp := p.get_world_3d().direct_space_state
	if h < 0.0:
		h = _yuk(a, b)
	var on := a + Vector3.UP * 1.0
	var adim := clampi(int(a.distance_to(b) / 5.0), 7, 26)
	var dal_mi := gv != null and gv.is_in_group("dal_govde")
	for i in range(1, adim + 1):
		var s := i / float(adim)
		var q := _yay(a, b, h, s) + Vector3.UP * 1.0
		var r := PhysicsRayQueryParameters3D.create(on, q, 1, [p.get_rid()])
		var c := sp.intersect_ray(r)
		if not c.is_empty() and not (c["collider"] == gv and (c["position"] as Vector3).distance_to(b) < (2.2 if dal_mi else 1.1)):
			return false
		on = q
	# çizgi temizse bir de gövde kalınlığıyla: çizgi geçiyor ama omuz duvara / saçağa giriyordu
	if _govde_s == null:
		_govde_s = PhysicsShapeQueryParameters3D.new()
		var kap := CapsuleShape3D.new()
		kap.radius = 0.34
		kap.height = 1.4
		_govde_s.shape = kap
		_govde_s.collision_mask = 1
	_govde_s.exclude = [p.get_rid()] + ([gv.get_rid()] if dal_mi else [])
	on = _yay(a, b, h, 0.04) + Vector3.UP * 1.15
	for i in range(1, adim + 1):
		var q := _yay(a, b, h, lerpf(0.04, 0.97, i / float(adim))) + Vector3.UP * 1.15
		_govde_s.transform = Transform3D(Basis.IDENTITY, on)
		_govde_s.motion = q - on
		if sp.cast_motion(_govde_s)[0] < 1.0:
			return false
		on = q
	return true


var _govde_s: PhysicsShapeQueryParameters3D


func _ciz() -> void:
	# yer hedefinde (çatı, kaya, duvar üstü, gövde tepesi) dal kapsülü yok: işaret yine çizilir (eskiden yalnız dalda çıkıyordu)
	if _ny <= 0.01 or hedef.is_empty() or not is_instance_valid(hedef["gv"]) or (not hedef.get("yer", false) and not is_instance_valid(hedef["cs"])):
		return
	var c := get_viewport().get_camera_3d()
	var n: Vector3 = hedef["n"]
	if c == null or c.is_position_behind(n):
		return
	var e := c.unproject_position(n)
	var k := _isaret.size.y / 1080.0
	var r := clampf(620.0 / maxf(c.global_position.distance_to(n), 6.0), 17.0, 46.0) * k
	var t := Time.get_ticks_msec() / 1000.0
	var ren := Color(1.0, 0.72, 0.22) if _basildi and ucus else Color(0.55, 0.9, 1.0)
	_isaret.draw_circle(e, r, Color(0.02, 0.08, 0.12, 0.28 * _ny))
	_isaret.draw_arc(e, r, 0, TAU, 40, Color(0, 0, 0, 0.5 * _ny), 6.0 * k, true)
	_isaret.draw_arc(e, r, 0, TAU, 40, Color(ren, 0.95 * _ny), 3.4 * k, true)
	# dıştan kapanan halka: yerdeyken yavaş nefes alır, uçarken tam konma anında halkaya oturur
	var dis := r * (1.0 + (0.9 * (1.0 - clampf(_t / _T, 0.0, 1.0)) if ucus else 0.22 + 0.1 * sin(t * 4.0)))
	_isaret.draw_arc(e, dis, 0, TAU, 40, Color(ren, 0.55 * _ny), 2.0 * k, true)
	_isaret.draw_circle(e, 3.6 * k, Color(1, 1, 1, 0.9 * _ny))
	var tt := tutuyor() and not ucus
	if tt:   # açılan menzil: halkanın çevresinde dolan yay
		_isaret.draw_arc(e, r + 7.0 * k, -PI * 0.5, -PI * 0.5 + TAU * clampf((tut - TUT) / TUT_DOLUM, 0.02, 1.0), 40, Color(1.0, 0.72, 0.22, 0.95 * _ny), 4.0 * k, true)
	if int(Game.settings.get("leap_mark", 0)) >= 1 and not tt:   # ayar: yalnız halka
		return
	var f := ThemeDB.fallback_font
	var yz: String = "%d m" % int(p.global_position.distance_to(n)) if tt else String(LazyFx.g("Lang").t(Keys.name("leap")))
	var bo := int(19 * k)
	var g := f.get_string_size(yz, HORIZONTAL_ALIGNMENT_LEFT, -1, bo).x
	var yp := e + Vector2(-g * 0.5, dis + 22.0 * k)
	_isaret.draw_string_outline(f, yp, yz, HORIZONTAL_ALIGNMENT_LEFT, -1, bo, int(6 * k), Color(0, 0, 0, 0.8 * _ny))
	_isaret.draw_string(f, yp, yz, HORIZONTAL_ALIGNMENT_LEFT, -1, bo, Color(1, 1, 1, _ny))
