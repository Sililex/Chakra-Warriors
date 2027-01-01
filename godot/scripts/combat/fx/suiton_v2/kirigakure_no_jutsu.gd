extends RefCounted
## Kirigakure no Jutsu v2 (Suiton rehberi kart 017): yere çöken, görüş hattını katman katman örten yoğun sis.
## Oynanış eskisiyle birebir (SuitonFXA.kirigakure_no_jutsu → SavasSisi): alan 20 × √yoğurma, sis kümeleri aynı ızgarada merkezden
## dışa 0.9 sn'de taşar; rüzgârla sürüklenir, dakikalar içinde seyrelir, Fūton dağıtır, içindekiler hedef kaybeder (aynı savaş sisi
## düğümü: görüş, rüzgâr ve seyrelme kuralları SavasSisi'nin kendisi). Yalnız görünüş bu dosyada: küme = Sis._ekle'nin kendi modeli.
## Görsel: plan/blender/suiton/v2/kirigakure_no_jutsu.py → data/fx_kirigakure_no_jutsu.bin. Önce yapandan yere alçak pus yayılır;
## her küme alçak koyu banka + daha açık orta kat + seyrek üst kat; katlar yavaş ve yatay kayar; seyrelince kenarlar parçalı açılır.

const ID := "kirigakure_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const ALT := ["2E4558", "6E8FA0", "B4CDD3"]   # alçak koyu banka (K paletinin koyu kayması)


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var pos = c.global_position
	var r = 20.0 * sqrt(Combat.yogurma(c))
	Sfx.play("water", pos, 0.5)
	Sfx.play("wind", pos, 0.45, 0.4)   # ağır hava
	_kur(c, pj.gp(pos), r)


## SavasSisi.kur ile aynı yerleşim (ızgara, rastgele kayma, merkezden dışa gecikme); küme görüntüsü Sis._ekle'de
static func _kur(c: Node3D, at: Vector3, r: float) -> SavasSisi:
	var v := O.yukle(ID)
	var s := Sis.new()
	s.v = v
	s.name = "SavasSisi"
	s.yapan = weakref(c)
	c.get_tree().current_scene.add_child(s)
	s.global_position = at
	var a0 := randf() * TAU
	s._ry = Vector3(cos(a0), 0, sin(a0)) * SavasSisi.RUZGAR
	var ad := SavasSisi.KUME_R * 1.45
	var n := int(ceil(r / ad))
	var sw: WeakRef = weakref(s)
	for i in range(-n, n + 1):
		for j in range(-n, n + 1):
			var p := Vector3((i + (0.5 if j % 2 else 0.0)) * ad, 0, j * ad * 0.87) + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)) * 0.9
			if p.length() > r:
				continue
			var gec := p.length() / maxf(r, 1.0) * 0.9   # merkezden dışa taşar
			s.get_tree().create_timer(gec).timeout.connect(func():
				var ss = sw.get_ref()
				if ss != null and is_instance_valid(ss):
					ss._ekle(at + p))
	_pus(v, at, r)
	return s


## Nefesle yere yayılan alçak pus: yapandan alan kıyısına dek açılır, sonra kıyıdan parçalanır
static func _pus(v: Dictionary, at: Vector3, r: float) -> void:
	var m := O.mi(v, "pus", O.su(ALT, 0.9), {"akis": 0.4, "dalga": 0.05, "kopuk": 0.0, "sonum": 0.0})
	O.sahne().add_child(m)
	m.global_position = at
	O.surec(m, 1.6, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 1.0, 0.0, 1.0), 2.0)
		m.scale = Vector3(0.8 + r * u, 1.0 + 1.5 * u, 0.8 + r * u)
		m.rotation.y += 0.15 / 60.0
		m.set_instance_shader_parameter("sonum", clampf((x - 0.9) / 0.7, 0.0, 1.0)))


## Savaş sisi: kural ve görüş SavasSisi'den aynen; yalnız küme görüntüsü bu tekniğin modeli
class Sis extends SavasSisi:
	var v: Dictionary

	func _ekle(p: Vector3) -> void:
		if not is_inside_tree():
			return
		var o := randf_range(1.05, 1.35)
		var d := Kume.new()
		d.kur(v, o)
		add_child(d)
		p.y = Game.terrain_height(p.x, p.z)
		d.global_position = p
		d.rotation.y = randf() * TAU
		kumeler.append({"d": d, "p": p, "y": 1.0, "v": Vector3.ZERO, "o": o})


## Bir küme: üç kat ayrı yavaşlıkta yatay kayar; doğuşta tabandan kabarır; bitir(sn) kıyıdan parçalı açılıp siler
class Kume extends Node3D:
	var katlar: Array = []
	var yas := 0.0
	var bit := -1.0
	var bit_sn := 1.2

	func kur(v: Dictionary, o: float) -> void:
		var K := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
		var ic := Node3D.new()
		ic.scale = Vector3(o, o * 1.25, o)
		add_child(ic)
		var hz := {"alt": 0.03, "orta": -0.05, "ust": 0.08}
		for ad in ["alt", "orta", "ust"]:
			var mat: Material = K.su(["2E4558", "6E8FA0", "B4CDD3"], 0.9) if ad == "alt" else K.su("K", 0.9)
			var m := K.mi(v, ad, mat, {"akis": 0.25, "dalga": 0.12, "kopuk": 0.0, "sonum": 1.0})
			ic.add_child(m)
			katlar.append([m, float(hz[ad]), randf() * TAU])

	func bitir(sn := 0.3) -> void:
		if bit < 0.0:
			bit = 0.0
			bit_sn = maxf(0.1, sn)

	func _process(dt: float) -> void:
		yas += dt
		var dog := clampf(yas / 0.6, 0.0, 1.0)
		var son := 0.0
		if bit >= 0.0:
			bit += dt
			son = clampf(bit / bit_sn, 0.0, 1.0)
		for k in katlar.size():
			var e: Array = katlar[k]
			var m: MeshInstance3D = e[0]
			m.rotation.y += float(e[1]) * dt
			m.position = Vector3(sin(yas * 0.21 + float(e[2])) * 0.35, 0.0, cos(yas * 0.17 + float(e[2])) * 0.35) * float(k)
			# doğuş: alt kat önce, üst katlar sırayla; bitiş: üst önce, kıyıdan
			var dk := clampf(dog * 1.6 - float(k) * 0.3, 0.0, 1.0)
			m.set_instance_shader_parameter("sonum", maxf(1.0 - dk, clampf(son * 1.3 - float(2 - k) * 0.15, 0.0, 1.0)))
		if son >= 1.0:
			queue_free()
