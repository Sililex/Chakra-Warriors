extends RefCounted
## Raiton: Rengō Raibakudan v2 (Raiton rehberi kart 089, palet E): beş yörünge küresinden birleşik yıldırım bombası.
## Oynanış eskisiyle birebir (raiton_g12.rengo_raibakudan): meşguliyet 1.2, hedef 30 m (merkez hedef + 1.2 m; yoksa önde 12 m + 1.2);
## beş kürecik yapanın çevresinde (2 m, 2.2 m yukarı) belirir, 0.3 sn bekler, 0.5 sn'de hedef merkezine iner (görsel; hasar kaynağı DEĞİL);
## +0.85 sn TEK patlama: 7 m vuruş (2.4, itme 14, kaldırma 6, sersem 1.2; yapan yaşıyorsa), sarsıntı 1.2; yere 4 m'den yakınsa krater.
## Görsel: plan/blender/raiton/v2/raiton_rengo_raibakudan.py → data/fx_raiton_rengo_raibakudan.bin. Beş ayrı, sayılabilir düğüm; farklı
## yönlerden hedefe giren ince izler; birleşimde tek ortak gövde genişler, çevresinden kırık halkalar kopar; beş ayrı alan patlaması yok.

const ID := "raiton_rengo_raibakudan"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r81_90_ortak.gd")
const TAS := ["A39C92", "6B655F", "36322F"]


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 30.0)
	var at: Vector3 = (tt.global_position + Vector3.UP * 1.2) if tt else c.global_position + pj.fwd(c, t) * 12.0 + Vector3.UP * 1.2
	if not v.is_empty():
		for k in 5:   # beş kürecik yapanın çevresinde belirir, sonra hedefte birleşir
			var a := TAU * k / 5.0
			var p0: Vector3 = c.global_position + Vector3(cos(a) * 2.0, 2.2, sin(a) * 2.0)
			_dugum(v, p0, at, k)
	var h := {"c": c}   # tutucu: sonradan çalışan işlev silinmiş düğümü doğrudan yakalamaz
	pj.after(0.85, func(): _bomba(pj, v, h, at))
	Sfx.play("thunder", c.global_position, 1.0)


## Bir düğüm: 0.15 sn'de belirir, 0.3 sn yörüngede bekler, 0.5 sn'de hızlanarak hedefe iner; arkasında kökü sabit ince iz
static func _dugum(v: Dictionary, p0: Vector3, at: Vector3, k: int) -> void:
	var d := R.kanal(v, "dugum", "E", {"titre": 0.01, "sik": 24.0}, 1.9)
	O.sahne().add_child(d)
	d.global_position = p0
	var iz := R.kanal(v, "iz", "E", {"titre": 0.03, "sik": 22.0, "guc": 0.6})
	O.sahne().add_child(iz)
	iz.visible = false
	var izw: WeakRef = weakref(iz)
	O.surec(d, 0.85, func(x: float):
		d.scale = Vector3.ONE * clampf(x / 0.15, 0.05, 1.0)
		d.rotation += Vector3(0.06, 0.09, 0.0)
		var p := p0
		if x > 0.3:
			var u := clampf((x - 0.3) / 0.5, 0.0, 1.0)
			p = p0.lerp(at, u * u)   # ease-in quad (eskisi gibi)
		d.global_position = p
		var izx = izw.get_ref()
		if izx != null and is_instance_valid(izx):
			if x > 0.32 and p.distance_to(p0) > 0.1:
				izx.visible = true
				var kuyruk := p0.lerp(p, clampf((x - 0.45) / 0.35, 0.0, 0.9))
				R.ger(izx, kuyruk, p, 1.0)
			if x > 0.8:
				izx.queue_free())
	O.surec(iz, 0.9, func(_x: float): pass)
	pj_ses(p0, k)


static func pj_ses(p0: Vector3, k: int) -> void:
	Sfx.play("rai_eda_topla", p0, 1.0 + k * 0.12, 0.35)   # beş yaklaşma tonu


## Tek ortak gövde: 0.12 sn'de genişler, kırık halkalar dışa kopar; yere yakınsa krater + taş
static func _bomba(pj, v: Dictionary, h: Dictionary, at: Vector3) -> void:
	var yon := randf() * TAU
	if not v.is_empty():
		var uzak := O.kamera_uzak(at)
		var b := R.kanal(v, "bomba", "E", {"titre": 0.06, "sik": 28.0}, 2.0)
		O.sahne().add_child(b)
		b.global_position = at
		b.rotation.y = yon
		O.surec(b, 0.6, func(x: float):
			var u := 1.0 - pow(1.0 - clampf(x / 0.12, 0.0, 1.0), 3.0)
			b.scale = Vector3.ONE * (0.6 + 4.4 * u)
			b.rotation.y += 0.03
			b.set_instance_shader_parameter("sonum", clampf((x - 0.15) / 0.45, 0.0, 1.0)))
		for i in 3:
			var hl := R.kanal(v, "halka", "E", {"titre": 0.04, "sik": 24.0})
			O.sahne().add_child(hl)
			hl.global_position = at
			hl.rotation = Vector3(randf_range(-0.8, 0.8), randf() * TAU, randf_range(-0.8, 0.8))
			var gec := 0.05 + i * 0.04
			O.surec(hl, 0.7, func(x: float):
				var u := clampf((x - gec) / 0.35, 0.0, 1.0)
				hl.scale = Vector3.ONE * (1.0 + 6.0 * (1.0 - pow(1.0 - u, 2.0)))
				hl.visible = x >= gec
				hl.set_instance_shader_parameter("sonum", clampf((x - gec - 0.15) / 0.4, 0.0, 1.0)))
		R.isik(at, 14.0, 24.0, 0.4)
		R.kivilcim(at, 20, Vector3.UP)
		var g: Vector3 = Game.jutsu_floor_at(at)
		if at.y - g.y < 4.0:
			R.iz(v, "krater", g, 8.0, 12.0, yon)
			R.taslar(v, ["tas0", "tas1", "tas2"], g, 9 if uzak < 20.0 else 4, 7.0, TAS, 1.4)
			R.toz(g, 16, 2.5, 6.0)
	var c: Node3D = h["c"] if is_instance_valid(h["c"]) else null
	if pj.live(c):
		pj.hit(c, at, 7.0, pj.inf(c, ID, 2.4, {"knock": 14.0, "launch": 6.0, "kind": "heavy", "element": "raiton", "stun": 1.2}))
	Sfx.play("thunder", at, 0.6)
	pj.shake(1.2)
