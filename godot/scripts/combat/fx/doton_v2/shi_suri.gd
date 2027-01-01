extends RefCounted
## Shī Surī (C3) v2 (Doton rehberi kart 078, palet K): ağır ve dev kil figür yüksekten hedefe iner, kasaba yıkan patlama.
## Oynanış eskisiyle birebir (bakuton_fx_a.shi_suri): meşguliyet 1.2, hedef 34 m (yoksa 16 m önde zemin); figür ağızdan + 0.6 m önden
## çıkar, 0.4 sn'de ölçek 0.1 → 2.2, sonra 1.0 sn'de tepe 8 m yukarıdaki yayla hedefin 1 m üstüne iner (toplam 1.4 sn); figür inişte
## (1.05 sn) içten kızarır. Patlama: hedef + 1 m'de 15 m küre hasar 3.6, savurma 30, kaldırma 10, ağır, vuruş duraksaması 0.15, sarsıntı
## 2.0; eski patlama oyun tarafı (2 m yukarıda s 5.85: yarık 26 m 8→5 sn, sarsıntı 3.5, "boom") + hedefte yarık 24 m. Atışta "boom".
## Görsel: figür plan/blender/deidara/kil_c3.py (kendi tasarımımız: top gövde, üç topuzlu küçük baş, yarık göz, geniş sırıtış, sarkan kollar;
## avuç boyu atılır, yayın tepesinde ~9 m deve şişer); patlama plan/blender/doton/v2/shi_suri.py → data/fx_shi_suri.bin;
## düşüş boyunca yerdeki koyu leke genişleyip koyulaşır, figür silüeti son ana dek korunur. Patlama GENİŞLİKLE okunur: alçak kubbe,
## gerçek etki alanının (15 m) sınırına giden ince basınç çizgisi, onun ardından yükselen kil tozu duvarı, uçuşan kaya, geniş kurum.

const ID := "shi_suri"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const KO := preload("res://scripts/combat/fx/doton_v2/kil_ortak.gd")
const GOZ := ["2A2626", "1A1717", "0E0C0C"]
const ALAN := 15.0
const C2 = preload("res://scripts/combat/fx/kil/c2_ejder.gd")                                 # kil yaratık oynatıcısı (kil boyası, içten kızarma)
const C3_YOL := "res://assets/chars/kil/kil_c3/kil_c3.glb"
const DEV := 3.4                                                                              # 2.6 m bebek x3.4 = ~9 m dev C3


static func _crack_zone(g: Vector3, size: float, dur := 6.0) -> void:
	if size >= 1.5:
		GroundFX.add(g, "cracked", size * 0.6, clampf(dur, 3.0, 5.0))


static func _blast_side(pj, pos: Vector3, s: float) -> void:
	var g: Vector3 = pj.gp(pos)
	if pos.y - g.y < 3.5 * s:
		_crack_zone(g, 4.5 * s, 8.0)
	pj.shake(0.6 * s)
	Sfx.play("boom", pos)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 1.2)
	var tt = pj.tg(c, t, 34.0)
	var goal: Vector3 = pj.gp(tt.global_position if tt else c.global_position + pj.fwd(c, t) * 16.0)
	var fig: Node3D = C2.yap_yol(C3_YOL, 1.0)                                                  # Blender C3 bebeği (kil/kil_c3.glb)
	O.sahne().add_child(fig)
	var start: Vector3 = pj._mouth_pos(c) + c.face_dir() * 0.6
	fig.global_position = start
	fig.scale = Vector3.ONE * 0.12                                                            # avuç boyu bebek
	var mid := start.lerp(goal, 0.5) + Vector3.UP * 8.0
	var yon := Vector3(goal.x - start.x, 0, goal.z - start.z)
	yon = yon.normalized() if yon.length() > 0.1 else c.face_dir()
	fig.look_at(fig.global_position + yon, Vector3.UP)
	# yerdeki gölge: düşüşle genişler ve koyulaşır
	var gl := O.mi(v, "sert_golge", O.tas(GOZ), {"sonum": 0.9}, false)
	O.sahne().add_child(gl)
	gl.global_position = goal + Vector3.UP * 0.06
	gl.scale = Vector3.ONE * 0.8
	var tw := fig.create_tween()
	tw.tween_property(fig, "scale", Vector3.ONE * 0.4, 0.4)                                  # elden çıkar, yayın tepesinde dev boyuna şişer
	tw.tween_callback(func():
		if is_instance_valid(fig):
			fig.create_tween().tween_property(fig, "scale", Vector3.ONE * DEV, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
			Sfx.play("whoosh", fig.global_position, 0.4, 0.5))
	var fig_kutu := [fig]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	tw.tween_method(func(u: float):
		var fig_can = VFX.canli(fig_kutu)
		if is_instance_valid(fig_can):
			var p := start.lerp(mid, u).lerp(mid.lerp(goal + Vector3.UP, u), u)
			fig_can.global_position = p
			# silüet korunur: gövde eksen etrafında yavaş döner, iniş sonunda hafif öne eğilir
			fig_can.rotation.y += 0.012
			fig_can.rotation.x = -0.35 * u * u
			gl.scale = Vector3.ONE * (0.8 + 4.2 * u * u)
			gl.set_instance_shader_parameter("sonum", 0.9 - 0.75 * u)
			if u > 0.65:
				fig_can.call("kizar", (u - 0.65) / 0.35), 0.0, 1.0, 1.0)
	tw.tween_callback(func():
		fig.queue_free()
		gl.queue_free()
		if not pj.live(c):
			return
		_patla(pj, v, goal)
		pj.hit(c, goal + Vector3.UP, 15.0, pj.inf(c, ID, 3.6, {"knock": 30.0, "launch": 10.0, "kind": "heavy", "element": "bakuton", "hitstop": 0.15}))
		pj.shake(2.0))
	Sfx.play("whoosh", start, 0.5, 0.6)
	Sfx.play("boom", c.global_position, 1.2)


## Patlama: alçak kubbe + etki sınırına giden basınç çizgisi + kil tozu duvarı + kaya + kurum (oyun tarafı eski _c3_blast ile aynı)
static func _patla(pj, v: Dictionary, goal: Vector3) -> void:
	var o := goal + Vector3.UP * 2.0
	_blast_side(pj, o, 5.85)
	_crack_zone(goal, 24.0)
	var uzak := O.kamera_uzak(goal)
	# alçak geniş kubbe (yarıçap 9.5)
	var kb := O.mi(v, "kubbe", KO.patlama(), {"dalga": 0.06, "isi": 1.0}, false)
	O.sahne().add_child(kb)
	kb.global_position = goal
	kb.rotation.y = randf() * TAU
	var l := O.isik(kb, 14.0, 45.0, Color(1.0, 0.9, 0.62))
	if l:
		l.position = Vector3(0, 4.0, 0)
	O.surec(kb, 2.4, func(x: float):
		var buyu := 1.0 - pow(1.0 - clampf(x / 0.28, 0.0, 1.0), 3.0)
		kb.scale = Vector3(9.5, 7.0, 9.5) * (0.12 + 0.88 * buyu) * (1.0 + 0.06 * x)
		kb.set_instance_shader_parameter("isi", 1.0 - clampf((x - 0.2) / 1.1, 0.0, 1.0))
		kb.set_instance_shader_parameter("sonum", clampf((x - 1.3) / 1.1, 0.0, 1.0))
		if l:
			l.light_energy = 14.0 * (1.0 - clampf(x / 1.0, 0.0, 1.0)))
	# basınç çizgisi: gerçek etki yarıçapına (15 m) 0.45 sn'de varır, orada söner
	var bs := O.mi(v, "sert_basinc", KO.patlama(), {"dalga": 0.0, "isi": 0.85}, false)
	O.sahne().add_child(bs)
	bs.global_position = goal + Vector3.UP * 0.35
	O.surec(bs, 0.75, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.45, 0.0, 1.0), 2.0)
		var r := 1.5 + (ALAN - 1.5) * u
		bs.scale = Vector3(r, 9.0 + 14.0 * u, r)
		bs.set_instance_shader_parameter("isi", 0.85 - 0.6 * u)
		bs.set_instance_shader_parameter("sonum", clampf((x - 0.45) / 0.3, 0.0, 1.0)))
	# kil tozu duvarı: basınç çizgisinin ardından yükselir (yarıçap 5 → 13), kesik kenarla erir
	var tz := O.mi(v, "toz", KO.kil(), {}, true)
	O.sahne().add_child(tz)
	tz.global_position = goal
	tz.rotation.y = randf() * TAU
	tz.visible = false
	O.surec(tz, 3.4, func(x: float):
		var u := clampf((x - 0.08) / 0.9, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 2.0)
		tz.visible = x > 0.08
		tz.scale = Vector3(5.0 + 8.0 * e, 4.0 + 10.0 * e, 5.0 + 8.0 * e)
		tz.set_instance_shader_parameter("sonum", clampf((x - 1.4) / 2.0, 0.0, 1.0)))
	# uçuşan kaya
	var n := 10 if uzak < 40.0 else (4 if uzak < 80.0 else 0)
	for i in n:
		var m := O.mi(v, "tas_kaya%d" % (i % 2), O.tas("T"))
		O.sahne().add_child(m)
		var a := randf() * TAU
		m.global_position = goal + Vector3(cos(a), 0.5, sin(a)) * randf_range(1.0, 3.0)
		m.scale = Vector3.ONE * randf_range(0.8, 2.0)
		var hiz := [Vector3(cos(a) * randf_range(6.0, 14.0), randf_range(10.0, 18.0), sin(a) * randf_range(6.0, 14.0))]
		var don := Vector3(randf_range(-4, 4), randf_range(-4, 4), randf_range(-4, 4))
		var on := [0.0]
		var yer := goal.y
		O.surec(m, 2.6, func(x: float):
			var dt: float = x - float(on[0])
			on[0] = x
			hiz[0].y -= 18.0 * dt
			var q: Vector3 = m.global_position + hiz[0] * dt
			if q.y < yer + 0.2:
				q.y = yer + 0.2
				hiz[0] = Vector3(hiz[0].x * 0.3, absf(hiz[0].y) * 0.15, hiz[0].z * 0.3)
			m.global_position = q
			m.rotation += don * dt
			m.set_instance_shader_parameter("sonum", clampf((x - 2.1) / 0.5, 0.0, 1.0)))
	if uzak < 90.0:
		var kz := O.toz(24, 4.0, Vector3.UP, 70.0, 6.0, 16.0, ["E8DCC0", "9C8A6C"], true, 1.6)
		O.sahne().add_child(kz)
		kz.global_position = goal + Vector3.UP * 0.5
		kz.emitting = true
		(kz.process_material as ParticleProcessMaterial).scale_min = 2.0
		(kz.process_material as ParticleProcessMaterial).scale_max = 4.0
		kz.get_tree().create_timer(2.0).timeout.connect(kz.queue_free)
	O.YI.ekle(goal, 9.0, O.YI.YANIK, 14.0)
	O.YI.ekle(goal, ALAN, O.YI.RUZGAR, 1.2, Vector3.ZERO, 1.5)
	var tex: Variant = (v.get("t", {}) as Dictionary).get("kurum")
	if tex:
		var dc := Decal.new()
		dc.normal_fade = 0.6   # iz yalniz yere: kisiyi ve otu boyamasin
		dc.texture_albedo = tex
		dc.size = Vector3(20.0, 8.0, 20.0)
		dc.cull_mask = 0xFFFFF
		O.sahne().add_child(dc)
		dc.global_position = goal + Vector3.UP * 1.5
		dc.rotation.y = randf() * TAU
		var tw := dc.create_tween()
		tw.tween_interval(12.0)
		tw.tween_property(dc, "modulate:a", 0.0, 3.0)
		tw.tween_callback(dc.queue_free)
