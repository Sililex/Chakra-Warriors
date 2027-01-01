extends RefCounted
## Suien: Suihonryū v2 (Suiton rehberi kart 105): arkasında uzun yeşil iz bırakan ileri dalga. Palet G.
## Oynanış eskisiyle birebir (suiton_g22.suihonryu): hedef menzili 26, yön yatay, meşguliyet 0.9, "push" 1.2, başlangıç = zemin(önde 2.5 m),
## sarsıntı 0.2; 0.95 sn boyunca 0.03 sn'de bir dalga noktası = zemin(başlangıç + yön × 32 × k), orada (+2 m) 5.2 yarıçaplı isabet
## (hasar 0.9 × klan çarpanı, savurma 18, kaldırma 5, ağır, vuruş duraklaması 0.06; aynı hedef bir kez), ıslak 5 sn; bitişte SavasSuyu 6.0,
## sarsıntı 0.3. Görsel: plan/blender/suiton/v2/suien_suihonryu.py → data/fx_suien_suihonryu.bin. Ayakların önünde birleşen akıntılar kemere
## kalkar → dalga: koyu alt yamaç hızlı akar, nane tepe öne katlanır, arka kenar ipliklere ayrılır; geride daha sönük ince film (kenardan
## merkeze çekilerek söner) + ıslak leke; bitişte öne yayılan çöküş. Görsel konum her kare zamandan (60+).

const ID := "suien_suihonryu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s101_110_ortak.gd")
const IZ_RENK := ["06463F", "1C8F69", "8FD9B5"]   # geride kalan film: etkin önden daha sönük


static func _S():
	return LazyFx.g("SuienFX")


static func _wet(pj, hits: Array, d := 5.0) -> void:
	for e in hits:
		pj.st(e, "wet", d)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 26.0)
	var fw: Vector3 = pj.fwd(c, tt)
	fw.y = 0.0
	fw = fw.normalized() if fw.length() > 0.01 else Vector3.FORWARD
	pj.busy(c, 0.9)
	_S()._face(c, c.global_position + fw)
	pj.anim(c, "push", 1.2)
	var m: float = _S()._mult(c)
	var start: Vector3 = pj.gp(c.global_position + fw * 2.5)
	var wave := Node3D.new()   # oynanış noktası (eski dalga düğümü)
	O.sahne().add_child(wave)
	wave.global_position = start
	var DIST := 32.0
	var vis := _gorsel(v, pj, c, start, fw, DIST)
	Sfx.play("water", c.global_position, 0.85, 1.0)
	pj.shake(0.2)
	var done: Array = []
	var h := {"c": c, "wave": wave}   # sonra çalışan işlevler düğümleri sözlükten alır (silinmiş yakalama hatası olmasın)
	pj.every(0.95, 0.03, func(i, k):
		var wv = h["wave"]
		if not is_instance_valid(wv):
			return
		var g: Vector3 = pj.gp(start + fw * DIST * k)
		wv.global_position = g
		var cc = h["c"]
		if not is_instance_valid(cc):
			return
		var hits: Array = pj.hit(cc, g + Vector3.UP * 2.0, 5.2, pj.inf(cc, ID, 0.9 * m, {"knock": 18.0, "launch": 5.0, "kind": "heavy", "element": "suiton", "dir": fw, "hitstop": 0.06}), done)
		done.append_array(hits)
		_wet(pj, hits)
		if i % 5 == 0:
			S.islak(v, "islak", g - fw * 1.5, Vector2(10.0, 5.0), 8.0, fw), func():
		var wv = h["wave"]
		if not is_instance_valid(wv):
			return
		var g: Vector3 = wv.global_position
		wv.queue_free()
		_cok(v, vis, g, fw)
		SavasSuyu.bas(g, 6.0)
		pj.shake(0.3)
		Sfx.play("water", g, 0.6))


## Kemer + dalga + iplik + film; dalga görseli her kare zamandan ilerler (oynanış noktasıyla aynı formül)
static func _gorsel(v: Dictionary, pj, c: Node3D, start: Vector3, fw: Vector3, dist: float) -> Dictionary:
	var out := {}
	if v.is_empty():
		return out
	var uzak := O.kamera_uzak(start)
	var mt := O.su("G", 0.6)
	# kemer: iki ayağın önünde birleşen akıntılar kalın kemere kalkar (0.35 sn), dalga onun önünde doğar
	var km := O.mi(v, "kemer", mt, {"dalga": 0.05, "akis": 3.5, "kopuk": 1.0})
	O.sahne().add_child(km)
	km.global_position = pj.gp(c.global_position)
	km.look_at(km.global_position + fw, Vector3.UP)
	O.surec(km, 0.4, func(x: float):
		var u := clampf(x / 0.18, 0.0, 1.0)
		km.scale = Vector3(1.0, 0.3 + 0.7 * u, 0.5 + 0.5 * u)
		km.set_instance_shader_parameter("sonum", clampf((x - 0.2) / 0.2, 0.0, 1.0)))
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = start
	kok.look_at(start + fw, Vector3.UP)
	var dl := O.mi(v, "dalga", mt, {"dalga": 0.12, "akis": 4.0, "salinim": 0.12, "kopuk": 1.0})
	kok.add_child(dl)
	if uzak < 60.0:
		kok.add_child(O.mi(v, "iplik", mt, {"dalga": 0.05, "akis": 5.0, "salinim": 0.2, "kopuk": 1.0}))
	S.ses(kok, "water", 0.65, 0.7, 9.0)   # geniş çağlayan
	var film := O.mi(v, "film", O.su(IZ_RENK, 0.95), {"dalga": 0.01, "akis": 0.6, "kopuk": 0.0})
	O.sahne().add_child(film)
	film.global_position = start - fw * 1.0
	film.look_at(film.global_position + fw, Vector3.UP)
	film.scale = Vector3(10.4, 1.0, 0.01)
	out["kok"] = kok
	out["film"] = film
	var tw := kok.create_tween()   # kok bitişte çöküşe devredilir (burada silinmez)
	tw.tween_method(func(x: float):
		var film2 = out.get("film")
		var k := x / 0.95
		var g: Vector3 = pj.gp(start + fw * dist * k)
		kok.global_position = g
		var u := 1.0 - pow(1.0 - clampf(x / 0.28, 0.0, 1.0), 3.0)   # eski 0.28 sn açılış
		kok.scale = Vector3.ONE * (0.2 + 0.8 * u) * (1.0 + 0.04 * sin(x * 13.0))
		if is_instance_valid(film2):
			film2.scale = Vector3(10.4 * (0.4 + 0.6 * u), 1.0, maxf(0.01, dist * k + 0.5)), 0.0, 0.95, 0.95)
	return out


## Bitiş: dalga yere çöker (0.3 sn, eski ölçek), öne yayılan çöküş tacı; film kenardan merkeze çekilip söner
static func _cok(v: Dictionary, vis: Dictionary, g: Vector3, fw: Vector3) -> void:
	if vis.is_empty():
		return
	var kok = vis["kok"]
	if is_instance_valid(kok):
		var sc0: Vector3 = kok.scale
		var col := Node3D.new()
		O.sahne().add_child(col)
		col.global_transform = kok.global_transform
		kok.reparent(col)
		var hk := {"k": kok, "d": kok.get_child(0)}
		O.surec(col, 0.32, func(x: float):
			var kk = hk["k"]
			if not is_instance_valid(kk):
				return
			var u := x / 0.32
			kk.scale = sc0.lerp(Vector3(1.3, 0.05, 1.2), u * u)
			var dl = hk["d"]
			if is_instance_valid(dl):
				dl.set_instance_shader_parameter("sonum", clampf((u - 0.5) * 2.0, 0.0, 1.0)))
	var ck := O.mi(v, "cok", O.su("G", 0.6), {"dalga": 0.06, "salinim": 0.05, "kopuk": 1.0})
	O.sahne().add_child(ck)
	ck.global_position = g
	ck.look_at(g + fw, Vector3.UP)
	O.surec(ck, 0.7, func(x: float):
		var u := 1.0 - pow(1.0 - clampf(x / 0.25, 0.0, 1.0), 3.0)
		ck.scale = Vector3(6.0 * (0.5 + 0.5 * u), 2.2 * u * (1.0 - 0.6 * clampf((x - 0.3) / 0.4, 0.0, 1.0)), 6.0 * (0.4 + 0.6 * u))
		ck.set_instance_shader_parameter("sonum", clampf((x - 0.25) / 0.45, 0.0, 1.0)))
	if O.kamera_uzak(g) < 40.0:
		var dm := O.damla(12, 3.0, Vector3.UP + fw * 0.4, 40.0, 3.0, 7.0, ["C6FFDB", "27BC8A"])
		O.sahne().add_child(dm)
		dm.global_position = g + Vector3.UP * 1.0
		dm.get_tree().create_timer(1.4).timeout.connect(dm.queue_free)
	Sfx.play("water", g, 1.5, 0.35)   # incelen dere
	var film = vis.get("film")
	if is_instance_valid(film):
		O.surec(film, 2.6, func(x: float):
			film.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 2.0, 0.0, 1.0)))
