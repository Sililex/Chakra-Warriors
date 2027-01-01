extends MeshInstance3D
## Kagemane no Jutsu (Gölge Taklidi). Kaynak sırası (refs/kagemane/kaynak.txt): kullanıcının gölgesi ayak altında kalp biçimli göle
## çekilir → gölün boynundan tek dil yay çizerek uzar, ucu iğne gibi → hedefin gölgesinin BAŞINA değer → siyah oradan ayaklara dolar →
## iki gölge tek leke olur, hedef kullanıcının hareketini aynen yapar → bırakınca siyah aynı yoldan geri çekilir.
## Mekanik: dil sabit hızla uzar ve hedefi izler; hedef menzilden çıkarsa ya da havadaysa yakalanmaz. Bağ chakra yer; kullanıcı
## vurulursa dikkat dağılır, bağ kopar. Kullanan oyuncu da yapay zekâ da aynı koddan geçer.

const HIZ := 13.0          # dilin uzama hızı (m/sn)
const GOL_SN := 0.3        # gölgenin göle çekilmesi
const DOLMA_SN := 0.55     # temas noktasından ayaklara dolma
const CEKIL_SN := 0.55
const BEKLE_SN := 1.6      # hedef havadayken ucun yerde beklediği süre
const DIL := 30            # dil parçası
const BEDEL := 8.0         # bağın saniyelik chakra bedeli
const KEM := [["UpperArm", "LowerArm", 0.085, 0.07], ["LowerArm", "Hand", 0.07, 0.055], ["UpperLeg", "LowerLeg", 0.11, 0.085],
	["LowerLeg", "Foot", 0.085, 0.07], ["Foot", "Toes", 0.07, 0.06]]

static var _sh: Shader

var c                      # kullanan
var t                      # hedef
var menzil := 20.0
var asama := "gol"
var sure := 0.0            # aşamadaki süre
var uzun := 0.0            # dilin boyu (m)
var bekle := 0.0
var dolan := 0.0
var bag := 0.0
var fark := 0.0            # hedefin bakışı ile kullanıcınınki arasındaki açı (bağ kurulduğu an)
var son_yer := Vector3.ZERO
var yan := 1.0
var tutma_sinir := 1e9
var _mat: ShaderMaterial
var _golge := {}           # kapatılan gerçek gölgeler: kişi -> [ağ, eski ayar]
var _kem := {}
var _yol := PackedVector3Array()
var _st_t := 0.0


static func baslat(kim: Node3D, hedef: Node3D, uzaklik: float) -> Node3D:
	var n = (load("res://scripts/combat/fx/kagemane_golge.gd") as GDScript).new()
	n.c = kim
	n.t = hedef
	n.menzil = uzaklik
	n.yan = 1.0 if randf() < 0.5 else -1.0
	kim.get_tree().current_scene.add_child(n)
	return n


func _ready() -> void:
	if _sh == null:
		_sh = load("res://shaders/kagemane_golge.gdshader")
	top_level = true
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	mesh = BoxMesh.new()
	_mat = ShaderMaterial.new()
	_mat.shader = _sh
	_mat.render_priority = -20   # su ve efektlerden önce: zemine ait
	material_override = _mat
	_golge_kapat(c)
	Sfx.play("genjutsu", c.global_position, 0.6)
	Sfx.play("th_shadow", c.global_position, 0.7)
	_kur(0.0)


func _exit_tree() -> void:
	for k in _golge.keys():
		_golge_ac(k)
	if is_instance_valid(t) and t.has_meta("kagemane_hold"):
		t.remove_meta("kagemane_hold")


func _sag(n) -> bool:
	return n != null and is_instance_valid(n) and n.is_inside_tree() and not n.is_dead()


func _process(dt: float) -> void:
	if Game.paused:
		return
	if not is_instance_valid(c) or not is_instance_valid(t):
		queue_free()
		return
	sure += dt
	if asama != "cek" and (not _sag(c) or not _sag(t)):
		birak()
	match asama:
		"gol":
			if sure >= GOL_SN:
				_gec("uza")
		"uza":
			_uza(dt)
		"bag":
			dolan = minf(1.0, dolan + dt / DOLMA_SN)
			bag = smoothstep(0.0, 1.0, dolan)
			_tut(dt)
		"cek":
			var k := clampf(sure / CEKIL_SN, 0.0, 1.0)
			bag = minf(bag, 1.0 - k)
			dolan = minf(dolan, 1.0 - k)
			if k >= 1.0:
				queue_free()
				return
	_kur(dt)


func _gec(ad: String) -> void:
	asama = ad
	sure = 0.0


## bağı bırak: leke geldiği yoldan geri çekilir
func birak(yazi := "") -> void:
	if asama == "cek":
		return
	if is_instance_valid(t):
		_golge_ac(t)
		if t.has_meta("kagemane_hold"):
			t.remove_meta("kagemane_hold")
			if t.get("statuses") is Dictionary:
				t.statuses.erase("bind")
	if yazi != "" and is_instance_valid(c):
		Combat.popup_text(c.global_position + Vector3.UP * 2.4, yazi, Color(0.65, 0.6, 0.85))
	_gec("cek")


func _dagildi() -> bool:   # oyuncunun hâli dövüş düğümünde (action), düşmanınki kendinde (state)
	if c.has_method("is_dead") and c.is_dead():
		return true
	var d = c.combat.action if c is Player and c.combat != null else c.get("state")
	return d != null and String(d) in ["hitstun", "knockdown", "dead"]


func _uza(dt: float) -> void:
	if _dagildi():
		birak("Dikkat dağıldı, gölge çekildi")
		return
	if c.global_position.distance_to(t.global_position) > menzil + 1.5:
		birak("Gölge yetişemedi")
		return
	var tam := _yol_boyu()
	uzun = minf(uzun + HIZ * dt, tam)
	if uzun < tam - 0.05:
		return
	var yer: float = t.global_position.y - _zemin(t.global_position)
	if yer > 0.7:   # havadaki hedefin gölgesine değilir ama bedeni bağlanamaz: inmesini bekler
		bekle += dt
		if bekle > BEKLE_SN:
			birak("Gölge yetişemedi")
		return
	_bagla()


func _bagla() -> void:
	_gec("bag")
	fark = wrapf(float(t.get("facing")) - float(c.get("facing")), -PI, PI) if t.get("facing") != null and c.get("facing") != null else 0.0
	son_yer = c.global_position
	t.set_meta("kagemane_hold", true)   # ortak kilit sınırından muaf: chakra ve ışık yettikçe tutar (anime)
	t.apply_status("bind", 4.0 * Jutsu.shadow_k())
	if not c is Player:
		tutma_sinir = 4.0 * Jutsu.shadow_k()
	_golge_kapat(t)
	Sfx.play("th_bone", t.global_position, 1.7, 0.5)   # kilitte kuru tık
	Combat.popup_text(t.global_position + Vector3.UP * 3.0, "Gölge taklidi: hareketlerini kopyalıyor!", Color(0.65, 0.6, 0.85))
	if t.get("model") and t.model.has_method("play"):
		t.model.play("idle", 0.1)


func _tut(dt: float) -> void:
	if _dagildi():
		birak("Dikkat dağıldı, gölge çekildi")
		return
	if sure > 0.5 and not t.has_status("bind"):
		birak()   # hedef kurtuldu (Kai, Nawanuke, güç farkı)
		return
	if sure > tutma_sinir or c.global_position.distance_to(t.global_position) > menzil * 1.4:
		birak()
		return
	if c.get("chakra") != null:
		c.chakra = maxf(0.0, float(c.chakra) - BEDEL * dt)
		if c.chakra <= 0.0:
			birak("Chakra bitti — gölge çekildi")
			return
	_st_t -= dt
	if c is Player and _st_t <= 0.0:
		_st_t = 0.1
		t.apply_status("bind", 0.3)
	# aynı hareket: herkes kendi baktığı yöne göre (karşılıklı duranlar birbirine doğru yürür)
	var dp: Vector3 = c.global_position - son_yer
	son_yer = c.global_position
	dp.y = 0.0
	if dp.length() > 0.0005 and dp.length() < 3.0:
		dp = dp.rotated(Vector3.UP, fark)
		if not (t is CharacterBody3D) or not (t as CharacterBody3D).test_move(t.global_transform.translated(Vector3.UP * 0.25), dp):
			var q: Vector3 = Game.jutsu_floor_at(t.global_position + dp)
			if absf(q.y - t.global_position.y) < 1.2:
				t.global_position = q
	if t.get("facing") != null and c.get("facing") != null:
		t.facing = float(c.facing) + fark
	if c.get("model") and t.get("model") and c.model.current != "" and c.model.current != t.model.current:
		t.model.play(c.model.current, 0.1)


# ------------------------------------------------------------------ leke
func _zemin(p: Vector3) -> float:
	return Game.jutsu_floor_at(p + Vector3.UP * 0.4).y


## 1 m yükseklik yerde ne kadar kayar (güneş / ay yönü)
func _iz() -> Vector2:
	var e = Game.world.get("env") if Game.world else null
	var g = e.get("sun") if e else null
	if g == null or (Interiors.inst != null and Interiors.inst.inside != ""):
		return Vector2(0.55, 0.35)
	var L: Vector3 = -(g as Node3D).global_basis.z
	var h := Vector2(L.x, L.z)
	return h.normalized() * clampf(h.length() / maxf(-L.y, 0.05), 0.35, 1.25) if h.length() > 0.01 else Vector2(0.35, 0.0)


func _kemikler(n) -> Dictionary:
	if not _kem.has(n):
		var d := {}
		var m = n.get("model")
		var s = m.get("skel") if m else null
		if s is Skeleton3D and s.find_bone("Hips") >= 0 and s.find_bone("LeftFoot") >= 0:
			d["s"] = s
			for b in ["Hips", "Neck", "Head"]:
				d[b] = s.find_bone(b)
			for y in ["Left", "Right"]:
				for b in ["UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot", "Toes"]:
					d[y + b] = s.find_bone(y + b)
		_kem[n] = d
	return _kem[n]


func _nokta(d: Dictionary, ad: String) -> Vector3:
	var s: Skeleton3D = d["s"]
	return (s.global_transform * s.get_bone_global_pose(int(d[ad]))).origin


## kişinin yerdeki izi: [a, b] çiftleri (xyz + yarıçap). boy: gölgenin uzunluğu, kal: kalınlık, gol: ayak altı gölü, yon: gölün boynu
func _beden(n, iz: Vector2, boy: float, kal: float, gol: float, yon: Vector3, A: Array, B: Array) -> void:
	var o: Vector3 = n.global_position
	var y0 := _zemin(o)
	var bas := o + Vector3(iz.x, 0, iz.y) * 1.6
	var y1 := _zemin(bas) if boy > 0.05 else y0
	if absf(y1 - y0) > 1.2:
		y1 = y0
	var ek := func(p: Vector3, q: Vector3, r: float, w: float) -> void:
		var hp := maxf(p.y - o.y, 0.0)
		var hq := maxf(q.y - o.y, 0.0)
		A.append(Vector4(p.x + iz.x * hp * boy - global_position.x, lerpf(y0, y1, clampf(hp / 1.6, 0.0, 1.0) * boy) - global_position.y, p.z + iz.y * hp * boy - global_position.z, r * kal))
		B.append(Vector4(q.x + iz.x * hq * boy - global_position.x, lerpf(y0, y1, clampf(hq / 1.6, 0.0, 1.0) * boy) - global_position.y, q.z + iz.y * hq * boy - global_position.z, w * kal))
	var d := _kemikler(n)
	var olc := clampf(float(n.get("height")) / 1.8 if n.get("height") != null else 1.0, 0.5, 6.0)
	if boy > 0.02 and kal > 0.02:
		if d.is_empty():   # hayvan, çağrı: gövdesi kadar tek leke
			var r := float(n.get("radius")) if n.get("radius") != null else 0.4
			ek.call(o, o + Vector3.UP * 1.8 * olc, r, r * 0.8)
		else:
			ek.call(_nokta(d, "Hips"), _nokta(d, "Neck"), 0.17, 0.15)
			ek.call(_nokta(d, "Neck"), _nokta(d, "Head") + Vector3.UP * 0.1, 0.1, 0.125)
			for y in ["Left", "Right"]:
				for k in KEM:
					if int(d[y + k[0]]) >= 0 and int(d[y + k[1]]) >= 0:
						ek.call(_nokta(d, y + k[0]), _nokta(d, y + k[1]), k[2], k[3])
	if gol > 0.02:
		var L: Vector3 = o + n.global_basis.x * 0.14
		var R: Vector3 = o - n.global_basis.x * 0.14
		if not d.is_empty():
			L = _nokta(d, "LeftFoot")
			R = _nokta(d, "RightFoot")
		var m := (L + R) * 0.5
		var yer := Vector3(global_position.x, 0, global_position.z)
		for f: Vector3 in [L, R]:
			var p := f - yer
			var q := f.lerp(m, 0.15) - yer
			A.append(Vector4(p.x, y0 - global_position.y, p.z, 0.2 * gol))
			B.append(Vector4(q.x, y0 - global_position.y, q.z, 0.2 * gol))
		var u := m - yer
		var v := m + yon * 0.36 * gol - yer
		A.append(Vector4(u.x, y0 - global_position.y, u.z, 0.16 * gol))
		B.append(Vector4(v.x, y0 - global_position.y, v.z, 0.06 * gol))


## hedefin yerdeki gölgesinin başı: dil buraya değer
func _tepe(iz: Vector2) -> Vector3:
	var o: Vector3 = t.global_position
	var d := _kemikler(t)
	var h: Vector3 = _nokta(d, "Head") if not d.is_empty() else o + Vector3.UP * 1.5
	var b := maxf(h.y - o.y, 0.0)
	return Vector3(h.x + iz.x * b, o.y, h.z + iz.y * b)


func _yol_kur(iz: Vector2) -> void:
	var o: Vector3 = c.global_position
	var u := _tepe(iz)
	var v := u - o
	v.y = 0.0
	var L := maxf(v.length(), 0.3)
	var f := v / L
	var s := f.cross(Vector3.UP) * yan
	var k := minf(L / 6.2, 2.0)
	var p0 := o + f * 0.3
	var p1 := o + f * minf(1.75 * k, L * 0.45) + s * minf(1.3 * k, 2.2)
	var p2 := u - f * minf(1.35 * k, L * 0.4) + s * minf(0.95 * k, 1.7)
	_yol.resize(DIL + 1)
	for i in DIL + 1:
		_yol[i] = p0.bezier_interpolate(p1, p2, u, float(i) / DIL)
	# zemin yüksekliği her üç noktada bir ölçülür
	var y := 0.0
	for i in range(0, DIL + 1, 3):
		_yol[i].y = _zemin(Vector3(_yol[i].x, lerpf(o.y, u.y, float(i) / DIL), _yol[i].z))
	for i in DIL + 1:
		if i % 3 != 0:
			var a := i - i % 3
			y = lerpf(_yol[a].y, _yol[mini(a + 3, DIL)].y, (i % 3) / 3.0)
			_yol[i].y = y


func _yol_boyu() -> float:
	var l := 0.0
	for i in DIL:
		l += Vector2(_yol[i + 1].x - _yol[i].x, _yol[i + 1].z - _yol[i].z).length()
	return l


func _kur(_dt: float) -> void:
	var iz := _iz()
	global_position = (c.global_position + t.global_position) * 0.5
	_yol_kur(iz)
	if asama == "uza" or asama == "cek":   # ararken dalgalanır, koparken uç zikzakla çekilir
		for i in range(2, DIL):
			var u0 := float(i) / DIL
			var yd: Vector3 = (_yol[i + 1] - _yol[i - 1]).cross(Vector3.UP).normalized()
			if asama == "uza":
				_yol[i] += yd * sin(u0 * 13.0 - sure * 9.0) * 0.10 * sin(u0 * PI)
			else:
				_yol[i] += yd * (0.17 if i % 4 < 2 else -0.17) * smoothstep(0.3, 1.0, u0) * smoothstep(0.0, 0.2, sure / CEKIL_SN)
	var top := smoothstep(0.0, 1.0, clampf(sure / GOL_SN, 0.0, 1.0)) if asama == "gol" else (1.0 - smoothstep(0.55, 1.0, sure / CEKIL_SN) if asama == "cek" else 1.0)
	var A := []
	var B := []
	var yon: Vector3 = _yol[1] - c.global_position
	yon.y = 0.0
	yon = yon.normalized()
	# kendi gölgesi: göl oluşurken ayak altına çekilir, bağ kurulunca pozunu izleyen kollarla yeniden açılır
	var boy := 1.0 - top if asama == "gol" else bag
	_beden(c, iz, boy, 1.0 if asama == "gol" else lerpf(0.6, 1.3, bag), top, yon, A, B)
	var n1 := A.size()
	# dil
	var tam := _yol_boyu()
	if asama in ["bag"]:
		uzun = tam
	var son := uzun if asama != "cek" else uzun * (1.0 - smoothstep(0.1, 0.9, sure / CEKIL_SN))
	if son > 0.05:
		var s := 0.0
		var catal := minf(1.3, son * 0.45)
		for i in DIL:
			var p := _yol[i]
			var q := _yol[i + 1]
			var l := Vector2(q.x - p.x, q.z - p.z).length()
			var e := s + l
			if asama == "uza" and e > son - catal:   # uçta iki arayıcıya ayrılır
				_catal(s, son, A, B)
				break
			if e > son:
				q = p.lerp(q, (son - s) / maxf(l, 0.001))
				e = son
			A.append(Vector4(p.x - global_position.x, p.y - global_position.y, p.z - global_position.z, _en(s, son)))
			B.append(Vector4(q.x - global_position.x, q.y - global_position.y, q.z - global_position.z, _en(e, son)))
			s = e
			if s >= son - 0.001:
				break
	var n2 := A.size() - n1
	if dolan > 0.005:
		_beden(t, iz, 1.0, 1.0 + 0.3 * bag, smoothstep(0.7, 1.0, dolan), (_yol[DIL] - _yol[DIL - 1]).normalized() * -1.0, A, B)
	var n3 := A.size() - n1 - n2
	while A.size() < 72:
		A.append(Vector4.ZERO)
		B.append(Vector4.ZERO)
	_mat.set_shader_parameter("a", A)
	_mat.set_shader_parameter("b", B)
	_mat.set_shader_parameter("say", Vector3i(n1, n2, n3))
	_mat.set_shader_parameter("orta", global_position)
	_mat.set_shader_parameter("firca", (1.0 if asama == "uza" else (smoothstep(0.0, 0.3, sure / CEKIL_SN) * (1.0 - sure / CEKIL_SN) if asama == "cek" else 0.0)) * 0.13 if asama != "bag" else 0.13 * (1.0 - smoothstep(0.0, 0.10, sure)))
	var saat: float = Game.world.env.time_of_day if Game.world != null else 0.5
	_mat.set_shader_parameter("gece", clampf(1.0 - smoothstep(0.24, 0.32, saat) + smoothstep(0.7, 0.78, saat), 0.0, 1.0))
	var u := _yol[DIL] - global_position
	_mat.set_shader_parameter("dolma", Vector4(u.x, u.z, 3.1 * dolan - 0.25, smoothstep(0.88, 1.0, dolan)))
	var ba := []
	var bb := []
	for n in [c, t]:
		var d := _kemikler(n)
		if d.is_empty():
			continue
		for y in ["Left", "Right"]:
			var f := _nokta(d, y + "Foot") - global_position
			var g := _nokta(d, y + "LowerLeg") - global_position
			var h := _nokta(d, y + "Toes") - global_position if int(d[y + "Toes"]) >= 0 else f
			ba.append(Vector4(g.x, g.y, g.z, 0.17))
			bb.append(Vector4(f.x, f.y, f.z, 0.0))
			ba.append(Vector4(f.x, f.y, f.z, 0.13))
			bb.append(Vector4(h.x, h.y, h.z, 0.0))
	var bs := ba.size()
	while ba.size() < 8:
		ba.append(Vector4.ZERO)
		bb.append(Vector4.ZERO)
	_mat.set_shader_parameter("bacak_a", ba)
	_mat.set_shader_parameter("bacak_b", bb)
	_mat.set_shader_parameter("bacak", bs)
	# kapsayıcı kutu
	var lo := Vector3(-1, -1, -1)
	var hi := Vector3(1, 1, 1)
	for i in n1 + n2 + n3:
		for q: Vector4 in [A[i], B[i]]:
			lo = lo.min(Vector3(q.x - 0.5, q.y - 0.7, q.z - 0.5))
			hi = hi.max(Vector3(q.x + 0.5, q.y + 0.5, q.z + 0.5))
	var m := hi.abs().max(lo.abs())
	(mesh as BoxMesh).size = m * 2.0


## iki arayıcı uç: gövdenin ucundan ayrılıp hedefin iki ayağını yoklar
func _catal(s0: float, son: float, A: Array, B: Array) -> void:
	for sg: float in [-1.0, 1.0]:
		var once := _yerde(s0)
		var L := (son - s0) * (1.0 if sg > 0.0 else 0.82)
		for i in range(1, 5):
			var u := i / 4.0
			var p := _yerde(minf(s0 + L * u, son))
			var q := _yerde(minf(s0 + L * u + 0.1, son + 0.1))
			var yd := (q - p).cross(Vector3.UP).normalized()
			p += yd * sg * (0.24 * sin(u * 1.9) + 0.05 * sin(sure * 14.0 + u * 5.0 + sg))
			A.append(Vector4(once.x - global_position.x, once.y - global_position.y, once.z - global_position.z, 0.062 * (1.0 - (u - 0.25)) + 0.004))
			B.append(Vector4(p.x - global_position.x, p.y - global_position.y, p.z - global_position.z, 0.062 * (1.0 - u) + 0.003))
			once = p


func _yerde(s: float) -> Vector3:   # yolun s metresindeki nokta
	var l := 0.0
	for i in DIL:
		var k := Vector2(_yol[i + 1].x - _yol[i].x, _yol[i + 1].z - _yol[i].z).length()
		if l + k >= s:
			return _yol[i].lerp(_yol[i + 1], (s - l) / maxf(k, 0.001))
		l += k
	return _yol[DIL]


## dilin eni: ucu iğne, dibi göle kaynar; bağ kurulunca kalın şerit
func _en(s: float, son: float) -> float:
	return (0.1 * pow(maxf(0.0, 1.0 - s / son), 0.8) + 0.035 * exp(-s / 0.25)) * (1.0 - bag) + 0.115 * bag + 0.002


## kişinin gerçek gölgesi leke varken düşmez (iki gölgesi olmasın)
func _golge_kapat(n) -> void:
	if _golge.has(n) or n.get("model") == null or not is_instance_valid(n.model):
		return
	var l := []
	for g in n.model.find_children("*", "GeometryInstance3D", true, false):
		if g.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			l.append([g, g.cast_shadow])
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_golge[n] = l


func _golge_ac(n) -> void:
	for q in _golge.get(n, []):
		if is_instance_valid(q[0]):
			q[0].cast_shadow = q[1]
	_golge.erase(n)
