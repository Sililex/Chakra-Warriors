extends RefCounted
## Katon: Endan v2 (Katon rehberi kart 01 + kullanıcı tarifi 2026-12-22): önden arkaya küçülen üç sıkı, oval alev mermisi.
## Oynanış eskisiyle birebir (katon_g1.endan + KatonFXA._bolt): 0.00 / 0.14 / 0.28 sn çıkış, size 0.90 / 0.75 / 0.60, hız 30,
## 0.1 sn gecikme, hasar 0.35, yanma 2.5, meşguliyet 0.55, menzil 26, ömür 1.6, yarıçap 0.35 + size*0.4, sarsıntı 0.25 + 0.25*s.
## Görsel: plan/blender/katon/v2/katon_endan.py → data/fx_katon_endan.bin. Her gövde: sarı alın, kızıl kesikler, geriye kıvrılan asimetrik taç;
## sonuncunun kuyruğu kısa. Her ağız kabarması 0.16 sn (dar püskürtü → önü açılır → tam boy); kabarmalar tek tüpe birleşmez.
## Her isabette ayrı küçük çanak; izler birbirine bağlanmaz.

const ID := "katon_endan"
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const X := preload("res://scripts/combat/fx/stil5_fx.gd")   # görünüş
const A := preload("res://scripts/combat/fx/akanebi_fx.gd")   # görünüş: kendi tasarımımız (kızıl kenarlı yuvarlak top)
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (Gōkakyū hareketi zorlaması yerine kendi 60 kare/sn klibi), 0.55 sn meşguliyet
const PANIM := {"base": "breath", "bl": "k_katon_endan", "pre": 0.7, "post": 0.55, "kendi": true}


## Mühürden sonra: ağız kenarından küçük kıvılcımlar + derin nefes / basınç sesi (salınımdan önceki son 0.25 sn)
static func form(pj, c: Node3D, rt: float) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.yukle(ID)
	pj.after(maxf(0.0, rt - 0.25), func():
		var c_l0: Node3D = __cw.get_ref()
		if not pj.live(c_l0):
			return
		Sfx.play("wind", c_l0.global_position, 0.55, 0.45)
		Sfx.play("charge", c_l0.global_position, 1.3, 0.3)
		var k := O.kor(6, 0.04, Vector3(0, 0.3, -1), 50.0, 0.4, 1.2, false, false)
		(k.process_material as ParticleProcessMaterial).scale_min = 0.3
		(k.process_material as ParticleProcessMaterial).scale_max = 0.5
		O.sahne().add_child(k)
		k.global_position = KA.agiz(pj, c_l0)
		var k_kutu := [k]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
		pj.every(0.25, 0.03, func(_i, _k):
			var k_can = VFX.canli(k_kutu)
			var c_l1: Node3D = __cw.get_ref()
			if is_instance_valid(k_can) and pj.live(c_l1):
				k_can.global_position = KA.agiz(pj, c_l1), func():
			var k_can = VFX.canli(k_kutu)
			if is_instance_valid(k_can):
				k_can.emitting = false
				k_can.get_tree().create_timer(0.7).timeout.connect(k_can.queue_free)))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.55)
	var tt = pj.tg(c, t, 26.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	for k in 3:
		pj.after(k * 0.14, func():
			var c_l0: Node3D = __cw.get_ref()
			var tt_l0 = __ttw.get_ref()
			if pj.live(c_l0):
				var from: Vector3 = KA.agiz(pj, c_l0) + c_l0.face_dir() * 0.5
				_at(pj, c_l0, v, tt_l0, from, 0.9 - k * 0.15, 1.0 - k * 0.2, k))


## Bir mermi (eski _bolt oynanışı birebir, ortak iz / çatlak yerine kendi izi)
static func _at(pj, c: Node3D, v: Dictionary, tt: Node3D, from: Vector3, size: float, impact_s: float, k: int) -> void:
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var __kw = O.zb(k)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var uzak := O.kamera_uzak(from)
	var vs := size * 0.6   # görsel ölçek (model 1.2 m çaplı tasarlandı)
	# ağız: sarı-beyaz parlama + yüze turuncu ışık; üç giderek incelen basınç sesi
	var par := O.mi(v, "cekirdek", O.alev("F"), {"ton_kay": 0.6, "dalga": 0.02})
	O.sahne().add_child(par)
	par.global_position = from - c.face_dir() * 0.35
	par.scale = Vector3.ONE * 0.16 * vs / 0.54
	O.surec(par, 0.1, func(x: float):
		par.set_instance_shader_parameter("sonum", x / 0.1))
	if k == 0:
		var yl := O.isik(par, 2.5, 3.5)
		if yl:
			yl.position = Vector3(0, 0, 0.3)
	Sfx.play("fire", from, 1.2 + 0.15 * k, 1.0 - 0.15 * k)
	Sfx.play("whoosh", from, 0.85 + 0.12 * k, 0.6)
	pj.after(0.1, func():
		var c_l1: Node3D = __cw.get_ref()
		var k_l1 = __kw.get_ref()
		var tt_l1: Node3D = __ttw.get_ref()
		if not pj.live(c_l1):
			return
		var info := {"knock": 8.0 * impact_s, "kind": "heavy", "element": "katon", "hitstop": 0.05, "burn": 2.5, "kendi_iz": true}
		var kok := _govde(v, vs, k_l1, uzak)
		var pr = pj.shot(c_l1, from, pj.aim_at(c_l1, tt_l1, from), 30.0, kok, pj.inf(c_l1, ID, 0.35, info), null, false, 1.6)
		pr.radius = 0.35 + size * 0.4
		var ep: float = pr.epic
		var yas := [0.0, 0.0, 0.0]
		pr.on_tick = func(p, dt: float) -> void:
			yas[0] += dt
			_ucus(p, kok, v, vs, yas, dt)
		pr.on_hit = func(at: Vector3, hedef: Node3D) -> void:
			var ileri: Vector3 = pr.vel.normalized() if pr.vel.length() > 0.1 else -pr.global_basis.z
			_patla(pj, v, at, hedef, vs * ep, ileri)
			pj.shake(0.25 + 0.25 * impact_s))   # eski çarpma sarsıntısı (tek)


## Gövde (-Z ileri): yuvarlak top + arkaya akan diller; ilkinde uğultu
static func _govde(_v: Dictionary, vs: float, k: int, _uzak: float) -> Node3D:
	var kok := Node3D.new()
	var top := A.top_kur(vs)
	top.topla = 0.03
	kok.add_child(top)
	if k == 0:
		var a := AudioStreamPlayer3D.new()
		a.stream = Sfx._pick("fire")
		a.unit_size = 5.0
		a.volume_db = linear_to_db(maxf(0.01, float(Game.settings.get("sfx", 1.0)) * 0.7))
		a.pitch_scale = 0.8
		a.autoplay = true
		kok.add_child(a)
	return kok


## Uçarken altındaki çimi yatırır, suya yakınsa buhar kaldırır (gövde kendi kendine açılır)
static func _ucus(p, kok: Node3D, _v: Dictionary, _vs: float, yas: Array, dt: float) -> void:
	var t: float = yas[0]
	if t < 0.05 or not is_instance_valid(kok):
		return
	var pos: Vector3 = p.global_position
	var geri: Vector3 = p.global_basis.z
	# yere yakın: çim dışa yatar + ince toz; suya yakın: buhar + halka (çevre sistemleri)
	yas[2] += dt
	if yas[2] > 0.07:
		yas[2] = 0.0
		var wl := WaterWaves.surface_at(pos, 1.8)
		if not is_nan(wl):
			WaterWaves.react(Vector3(pos.x, wl, pos.z), 0.6, "fire")
		else:
			var yer := Game.terrain_height(pos.x, pos.z)
			if pos.y - yer < 1.6:
				O.YI.ekle(Vector3(pos.x, yer, pos.z), 1.1, O.YI.RUZGAR, 0.6, -geri, 0.8)
				var toz := O.kor(4, 0.3, Vector3(0, 0.4, 0) - geri * 0.3, 70.0, 1.0, 2.5, true, false)
				var pm := toz.process_material as ParticleProcessMaterial
				var gr := Gradient.new()
				gr.colors = PackedColorArray([Color(0.55, 0.45, 0.33), Color(0.4, 0.33, 0.25)])
				var gt := GradientTexture1D.new()
				gt.gradient = gr
				pm.color_ramp = gt
				pm.gravity = Vector3(0, -3.0, 0)
				O.sahne().add_child(toz)
				toz.global_position = Vector3(pos.x, yer + 0.1, pos.z)
				toz.get_tree().create_timer(0.9).timeout.connect(toz.queue_free)


## Çarpma: yerde yukarı açılan alev taçı, havada yüzeye dik; yerde yanık izi
static func _patla(_pj, _v: Dictionary, at: Vector3, _hedef: Node3D, s: float, ileri: Vector3) -> void:
	s = clampf(s, 0.25, 2.0)
	var yer := Game.terrain_height(at.x, at.z)
	var yerde := at.y - yer < 2.5
	X.at("nar", at, at + ileri, 0.7, 0.0, {"boy": s * 1.57, "don": randf_range(-0.6, 0.6)})   # biri uzun ikisi kısa yaprak, her isabet ayrı
	if yerde:
		O.YI.ekle(Vector3(at.x, yer, at.z), s * 2.3, O.YI.RUZGAR, 0.7, Vector3.ZERO, 1.2)
		O.YI.ekle(Vector3(at.x, yer, at.z), s * 1.4, O.YI.YANIK, 10.0)
	Sfx.play("boom", at, 1.3, 0.55)
	Sfx.play("fire", at, 1.5, 0.5)