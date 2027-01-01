extends RefCounted
## Kuchiyose: Doton: Tsuiga no Jutsu v2 (Doton rehberi kart 028, palet D): topraktan hedefe ulaşan ninja köpekleri.
## Oynanış eskisiyle birebir (KuchiFX.tsuiga → kuchi_fx_diger.tsuiga): hedef 20 m, meşguliyet 0.9, kısa parşömen + eski çağrı mührü,
## altı köpeklik yer altı sürüsü (Pakkun + 5 ninken; çağrı sisteminin kendi sürü düğümü aynen): 0.75 sn'de yüzeye çıkıp ısırır,
## 3 sn bağlar, ilk ısırık hasarı 1.0 (heavy, kanama 3, doton); hedef 4-6 m içinde kaçarsa kokuyu izler. Algı / sayı Hatake'ye taşınmadı.
## Değişen yalnız TOPRAK görseli (plan/blender/doton/v2/kuchiyose_doton_tsuiga_no_jutsu.py → data/fx_kuchiyose_doton_tsuiga_no_jutsu.bin):
##   çağrı yönünde her köpeğin önünde küçük toprak kabartısı koşar (önü dik ve yarık, arkasında kapanan alçak iz);
##   kabartılar hedefin çevresindeki çıkış yerlerine ayrılır, orada kırık dudaklı ağız açılır, iri kesekler yana düşer;
##   köpekler (oyunun kendi modelleri ve klipleri) burun ve ön patiyle çıkar. Ağızlar köpekler toprağa dönünce kapanır.

const ID := "kuchiyose_doton_tsuiga_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const KD := preload("res://scripts/combat/fx/kuchi_fx_diger.gd")
const FPS := 30.0
const KIM := ["dog_small", "dog_pack", "dog_pack", "dog_pack", "dog_pack", "dog_pack"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 20.0)
	pj.busy(c, 0.9)
	KD._parsomen(pj, c, "kisa", 1.0 / FPS, 13.0 / FPS)
	var f: Vector3 = c.face_dir()
	var at: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 10.0)
	# kabartı parşömenin ucundan başlar (dibindeki hedefte aradaki yerden): kâğıdı örtmez
	var uzak := Vector2(at.x - c.global_position.x, at.z - c.global_position.z).length()
	var p: Vector3 = pj.gp(c.global_position + f * minf(1.7, uzak * 0.6))
	pj.after(6.0 / FPS, func(): KD.K.muhur(pj, pj.gp(c.global_position + f * 1.2), c.facing, 2.4))   # mürekkep kâğıttan taşıp toprağa yürür
	var r: float = KD.K.kenar(tt) if tt else 0.2
	if not v.is_empty():
		pj.after(8.0 / FPS, func():
			_kabartilar(v, p, at, r)
			Sfx.play("earth", p, 1.1))
	var n = KD.Suru.new()
	n.pj = pj
	n.c = c
	n.at = at
	n.hedef = tt.get_instance_id() if tt else 0
	n.jid = ID
	n.yeralti = true
	n.kim = KIM.duplicate()
	pj.get_tree().current_scene.add_child(n)


## Köpeğin çıkış yeri (sürü düğümünün yerleşimiyle aynı açı; ağız gövde kenarına)
static func _cikis(at: Vector3, i: int, r: float) -> Vector3:
	var a := i * TAU / KIM.size() + 0.4
	var ag := 0.25 if KIM[i] == "dog_small" else 0.5
	return Game.jutsu_floor_at(at + Vector3(sin(a), 0, cos(a)) * (ag + r * 0.9))


## Her köpek için koşan kabartı: 8/30 sn → yüzeye çıkış (~0.55 sn) arası; arkada 0.06 sn'de bir alçak iz parçası
static func _kabartilar(v: Dictionary, p: Vector3, at: Vector3, r: float) -> void:
	var sure := maxf(0.15, 0.75 - 6.0 / FPS - 8.0 / FPS)
	var uzak := O.kamera_uzak(p.lerp(at, 0.5))
	var mat := O.tas("D")
	for i in KIM.size():
		var son := _cikis(at, i, r)
		var yan := (son - p).cross(Vector3.UP).normalized() * randf_range(-0.9, 0.9)
		var olc := 0.75 if KIM[i] == "dog_small" else 1.0
		var kb := O.mi(v, "kabarti", mat, {}, uzak < 30.0)
		O.sahne().add_child(kb)
		kb.global_position = p
		kb.scale = Vector3.ONE * 0.01
		var izt := {"t": 0.0}
		var gec := i * 0.035
		O.surec(kb, sure + gec + 0.25, func(x: float):
			var u := clampf((x - gec) / sure, 0.0, 1.0)
			var q := p.lerp(son, u) + yan * sin(u * PI)
			q = Game.jutsu_floor_at(q)
			var ileri := (p.lerp(son, minf(1.0, u + 0.05)) + yan * sin(minf(1.0, u + 0.05) * PI)) - (p.lerp(son, u) + yan * sin(u * PI))
			ileri.y = 0.0
			if ileri.length() < 0.001:
				ileri = son - p
				ileri.y = 0.0
			kb.global_position = q
			if ileri.length() > 0.001:
				kb.global_basis = Basis.looking_at(ileri.normalized(), Vector3.UP) * Basis.from_scale(Vector3.ONE * olc * (0.01 if x < gec else 1.0))
			kb.set_instance_shader_parameter("sonum", clampf((x - gec - sure) / 0.25, 0.0, 1.0))
			if x >= gec and x - float(izt["t"]) > 0.06 and u < 1.0 and uzak < 45.0:
				izt["t"] = x
				_iz(v, q, ileri, olc))
		var ag := son
		var ii := i
		kb.get_tree().create_timer(sure + gec).timeout.connect(func(): _agiz(v, ag, ii, olc, uzak))


static func _iz(v: Dictionary, q: Vector3, ileri: Vector3, olc: float) -> void:
	var m := O.mi(v, "kabarti", O.tas("D"), {}, false)
	O.sahne().add_child(m)
	m.global_position = q - Vector3.UP * 0.03
	m.global_basis = Basis.looking_at(ileri.normalized(), Vector3.UP) * Basis.from_scale(Vector3(olc * 0.8, olc * 0.3, olc * 0.9))
	O.surec(m, 1.0, func(x: float):
		m.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.65, 0.0, 1.0)))


## Çıkış ağzı: kırık dudak 0.1 sn'de açılır, iki kesek yana düşer; köpekler toprağa dönünce (≈3.6 sn) kapanır
static func _agiz(v: Dictionary, q: Vector3, i: int, olc: float, uzak: float) -> void:
	var m := O.mi(v, "agiz", O.tas("D"), {}, uzak < 30.0)
	O.sahne().add_child(m)
	m.global_position = q + Vector3.UP * 0.02
	m.rotation.y = randf() * TAU
	O.surec(m, 4.2, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.1, 0.0, 1.0), 3.0)
		m.scale = Vector3(olc * (0.5 + 0.5 * u), olc * maxf(0.02, u), olc * (0.5 + 0.5 * u))
		m.set_instance_shader_parameter("sonum", clampf((x - 3.6) / 0.6, 0.0, 1.0)))
	O.YI.ekle(q, 0.9 * olc, O.YI.YARIK, 6.0)
	if uzak > 40.0:
		return
	for k in 2:
		var tp := O.mi(v, "tas_topak%d" % ((i + k) % 3), O.tas("D"), {}, false)
		O.sahne().add_child(tp)
		var p0 := q + Vector3.UP * 0.15
		var a := randf() * TAU
		var hiz := Vector3(cos(a), 0, sin(a)) * randf_range(1.0, 2.0) + Vector3.UP * randf_range(2.0, 3.2)
		var don := Vector3(randf_range(-8, 8), randf_range(-4, 4), randf_range(-8, 8))
		var yer := q.y + 0.04
		tp.scale = Vector3.ONE * olc
		O.surec(tp, 2.2, func(x: float):
			var pp := p0 + hiz * x + Vector3(0, -7.5 * x * x, 0)
			if pp.y < yer:
				pp.y = yer
			else:
				tp.rotation = don * x
			tp.global_position = pp
			tp.set_instance_shader_parameter("sonum", clampf((x - 1.6) / 0.6, 0.0, 1.0)))
	var z := O.toz(6, 0.25, Vector3.UP, 50.0, 1.2, 2.6, ["C19668", "846349"], true, 0.6)
	O.sahne().add_child(z)
	z.global_position = q + Vector3.UP * 0.1
	z.get_tree().create_timer(0.9).timeout.connect(z.queue_free)
