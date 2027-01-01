extends RefCounted
## Suien: Ryokuu v2 (Suiton rehberi kart 110): yeşil yağmur ve kapsamı sınırlı görüş perdesi. Palet G.
## Oynanış eskisiyle birebir (suiton_g23.ryokuu): hedef menzili 28, nokta = hedefin ayağı ya da önde 12 m, meşguliyet 0.8, "cast" 1.0,
## R 14, süre 7; 0.033 sn'de bir: perde gücü k = 0.85 × doluş (oyuncu düşmanca atılmış alanın içindeyse; 0.05 adımla), her 15. adımda
## R alanında aşınma (hasar 0.045 × klan çarpanı, hafif) + ıslak 3 sn + NPC'ler %40 olasılıkla 0.8 sn hedef kaybı, her 30. adımda alan
## içinde rastgele noktaya SavasSuyu 1.0. Bitişte perde ve her şey kalkar (kalıntı / HUD rengi kalmaz).
## Görsel: plan/blender/suiton/v2/suien_ryokuu.py → data/fx_suien_ryokuu.bin. Yağış önce kenarda başlar, içe yoğunlaşır; dikey kesik
## çizgiler her kare düşer (3 kayan katman); altta aralıklı soluk yeşil sis öbekleri; yukarıda alçak bulut; zeminde damla / aşınma
## halkaları; görüş perdesi kenardan içe yürüyen kesik yeşil band (yumuşak sis değil).

const ID := "suien_ryokuu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s101_110_ortak.gd")
const SIS := ["4F8573", "8FC9AE", "D9F5E4"]
const BULUT := ["1E3A33", "3F6358", "7FA394"]
const HY := 10.0


static func _S():
	return LazyFx.g("SuienFX")


static func _wet(pj, hits: Array, d := 5.0) -> void:
	for e in hits:
		pj.st(e, "wet", d)


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 28.0)
	var at: Vector3 = _S()._spot(pj, c, tt, 12.0)
	pj.busy(c, 0.8)
	_S()._face(c, at)
	pj.anim(c, "cast", 1.0)
	var host: Node = _S()._host(c)
	var m: float = _S()._mult(c)
	var R := 14.0
	var DUR := 7.0
	var root := Node3D.new()
	O.sahne().add_child(root)
	root.global_position = at
	_gorsel(v, pj, root, at, R, DUR)
	Sfx.play("water", at, 0.6, 0.8)
	var veil := {"layer": null, "rect": null, "k": 0.0, "c": c, "root": root}   # düğümler sözlükte (silinmiş yakalama hatası olmasın)
	pj.every(DUR, 0.033, func(i, k):
		var cc = veil["c"]
		var fade: float = minf(1.0, k * 8.0) * (1.0 - smoothstep(0.85, 1.0, k))
		# görüş perdesi (oyuncuya düşman biri atınca)
		var pl = Game.player
		var inside: bool = is_instance_valid(cc) and pl != null and is_instance_valid(pl) and pl != cc and Combat.hostile(cc, pl) and Vector2(pl.global_position.x - at.x, pl.global_position.z - at.z).length() < R
		veil["k"] = move_toward(float(veil["k"]), (0.85 * fade) if inside else 0.0, 0.05)
		if float(veil["k"]) > 0.01 and veil["layer"] == null:
			var cl := CanvasLayer.new()
			cl.layer = 3
			host.add_child(cl)
			var rect := ColorRect.new()
			rect.set_anchors_preset(Control.PRESET_FULL_RECT)
			rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
			rect.material = S.perde_mat()
			cl.add_child(rect)
			veil["layer"] = cl
			veil["rect"] = rect
		if veil["rect"] != null and is_instance_valid(veil["rect"]):
			(veil["rect"].material as ShaderMaterial).set_shader_parameter("k", float(veil["k"]))
		if not is_instance_valid(cc):
			return
		if i % 15 == 0:
			var hits: Array = pj.hit(cc, at + Vector3.UP * 1.0, R, pj.inf(cc, ID, 0.045 * m, {"knock": 0.0, "kind": "light", "element": "suiton"}))
			_wet(pj, hits, 3.0)
			for e in hits:
				if e is Enemy and randf() < 0.4:
					e.lose_target(0.8)   # yağmur perdesinde hedefi kaybeder
				_halka(v, pj.gp(e.global_position), 1.4)   # aşınma: ayağın altında küçük ışık halkası
		if i % 30 == 0:
			SavasSuyu.bas(pj.gp(at + Vector3(randf_range(-R, R), 0, randf_range(-R, R)) * 0.6), 1.0)
		, func():
		var rt = veil["root"]
		if is_instance_valid(rt):
			rt.queue_free()
		if veil["layer"] != null and is_instance_valid(veil["layer"]):
			veil["layer"].queue_free())


## Yağış (3 kayan katman, kenardan içe açılır), sis öbekleri, bulut, damla halkaları; her kare
static func _gorsel(v: Dictionary, pj, root: Node3D, at: Vector3, R: float, dur: float) -> void:
	if v.is_empty():
		return
	var uzak := O.kamera_uzak(at)
	var mt := O.su("G", 0.6)
	var katman: Array = []
	for k in 3:
		var y := O.mi(v, "sert_yagmur", mt, {"dalga": 0.0, "akis": 0.0, "kopuk": 1.0, "sonum": 1.0})
		root.add_child(y)
		katman.append(y)
	var sis := O.mi(v, "sis", O.su(SIS, 0.95), {"dalga": 0.08, "akis": 0.3, "kopuk": 0.0, "sonum": 1.0})
	root.add_child(sis)
	var bl := O.mi(v, "bulut", O.su(BULUT, 0.95), {"dalga": 0.15, "akis": 0.2, "kopuk": 0.0, "sonum": 1.0})
	root.add_child(bl)
	bl.position.y = 19.0
	var ses := S.ses(root, "water", 1.35, 0.35, 12.0)   # yumuşak yağış
	var ug := S.ses(root, "wind", 0.5, 0.2, 12.0)       # ince uğultu
	var son := [0.0]
	var tw := root.create_tween()
	tw.tween_method(func(x: float):
		var ac := clampf(x / 0.9, 0.0, 1.0)
		var kap := clampf((x - (dur - 0.6)) / 0.6, 0.0, 1.0)
		var s := (1.0 - ac) * 0.9 + kap
		for j in katman.size():
			var y: MeshInstance3D = katman[j]
			y.position.y = fposmod(j * HY - x * 13.0 + HY, HY * 3.0) - HY
			y.set_instance_shader_parameter("sonum", s)
		sis.rotation.y = x * 0.05
		sis.set_instance_shader_parameter("sonum", 0.35 + 0.55 * (1.0 - clampf((x - 0.4) / 1.2, 0.0, 1.0)) + kap * 0.6)
		bl.set_instance_shader_parameter("sonum", (1.0 - clampf(x / 0.6, 0.0, 1.0)) * 0.9 + kap)
		ses.volume_db = linear_to_db(maxf(0.01, 0.35 * ac * (1.0 - kap)))
		ug.volume_db = linear_to_db(maxf(0.01, 0.2 * ac * (1.0 - kap)))
		# damla halkaları (yakında; ~25 / sn)
		son[0] += 1.0 / 60.0
		if uzak < 50.0 and x > 0.5 and kap < 0.5 and son[0] > 0.04:
			son[0] = 0.0
			var a := randf() * TAU
			var r := R * sqrt(randf())
			_halka(v, pj.gp(at + Vector3(cos(a) * r, 0, sin(a) * r)), randf_range(0.35, 0.6)), 0.0, dur, dur)


## Zeminde küçük ışık halkası (0.35 sn): açılır ve söner
static func _halka(v: Dictionary, p: Vector3, r: float) -> void:
	if v.is_empty():
		return
	var h := O.mi(v, "halka", O.su("G", 0.5), {"dalga": 0.0, "kopuk": 1.0})
	O.sahne().add_child(h)
	h.global_position = p + Vector3.UP * 0.02
	O.surec(h, 0.35, func(x: float):
		var u := x / 0.35
		h.scale = Vector3(r * (0.3 + 0.7 * u), 1.0, r * (0.3 + 0.7 * u))
		h.set_instance_shader_parameter("sonum", clampf((u - 0.4) / 0.6, 0.0, 1.0)))
