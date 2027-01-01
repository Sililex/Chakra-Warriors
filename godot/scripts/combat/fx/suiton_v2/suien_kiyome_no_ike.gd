extends RefCounted
## Suien: Kiyome no Ike v2 (Suiton rehberi kart 106): dostları besleyen sakin, eşmerkezli kutsal havuz. Palet G.
## Oynanış eskisiyle birebir (suiton_g22.kiyome_no_ike): meşguliyet 0.6, "seal" 1.1, zemin(ayak) noktası, R 5.5, süre 7.0; 0.25 sn'de bir
## (yalnız çift adımlar): R + 0.4 içindeki kendisi / düşman olmayanlardan yavaşlık, zehir, yanık, donma, çamur silinir; can %2.5 (Rinne
## bedeli yoksa), chakra %3; her 4. adımda "Arınma" yazısı. Görsel: plan/blender/suiton/v2/suien_kiyome_no_ike.py → data/fx_suien_kiyome_no_ike.bin.
## Ayak altında ince halka açılır ve zemin eğimine yatar → sakin havuz (ortası temiz, kıyısı kesik köpük), içten dışa sakin halkalar;
## şifa alan dostların bileğine küçük ışık taneleri; arınmada kirli renk bir kez dışarı atılır; bitişte su kıyıdan içeri çekilir.
## Yoğunluk tek parametre (etkin): açılış / etkin / çekilme. Her atış kendi kökü.

const ID := "suien_kiyome_no_ike"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s101_110_ortak.gd")
const KIR := ["3A3326", "5E5440", "8C8466"]


static func _S():
	return LazyFx.g("SuienFX")


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.6)
	pj.anim(c, "seal", 1.1)
	var at: Vector3 = pj.gp(c.global_position)
	var R := 5.5
	var DUR := 7.0
	var pool := Node3D.new()   # eski havuz düğümü (süre boyunca geçerli)
	O.sahne().add_child(pool)
	pool.global_position = at
	pool.global_basis = S.egim(pj, at, R * 0.7)
	_gorsel(v, pool, R, DUR)
	pj.get_tree().create_timer(DUR).timeout.connect(pool.queue_free)
	Sfx.play("water", at, 1.2, 0.6)
	var h := {"c": c, "pool": pool}   # sonra çalışan işlevler düğümleri sözlükten alır (silinmiş yakalama hatası olmasın)
	pj.every(DUR, 0.25, func(i, _k):
		var pl = h["pool"]
		var cc = h["c"]
		if not is_instance_valid(pl) or i % 2 != 0 or not is_instance_valid(cc):
			return
		for f in cc.get_tree().get_nodes_in_group("fighters"):
			if not pj.live(f) or (f != cc and Combat.hostile(cc, f)) or f.global_position.distance_to(at) > R + 0.4:
				continue
			var kirli := false
			for s in ["slow", "poison", "burn", "chilled", "mud"]:
				if f.get("statuses") is Dictionary:
					if f.statuses.has(s):
						kirli = true
					f.statuses.erase(s)
			if not ((f is Player and Buffs.has("rinne_bedel")) or f.has_meta("rinne_bedel")):
				f.hp = minf(f.max_hp, f.hp + f.max_hp * 0.025)
			if f.get("chakra") != null and f.get("max_chakra") != null:
				f.chakra = minf(f.max_chakra, f.chakra + f.max_chakra * 0.03)
			if i % 4 == 0:
				Combat.popup_text(f.global_position + Vector3.UP * 2.3, LazyFx.g("Lang").t("Arınma"), _S().JADE_LIGHT)
			_nokta(v, f)
			if kirli:
				_kir(v, f)
		if i % 4 == 0:
			Sfx.play("step_water", at, randf_range(1.8, 2.3), 0.25), Callable())   # aralıklı berrak damla


## Havuz: açılış (halka 0.4 sn) → etkin (her 0.75 sn içten dışa sakin halka) → son 0.6 sn kıyıdan içeri çekilme; her kare
static func _gorsel(v: Dictionary, pool: Node3D, R: float, dur: float) -> void:
	if v.is_empty():
		return
	var mt := O.su("G", 0.62)
	var hv := O.mi(v, "havuz", mt, {"dalga": 0.015, "akis": 0.4, "kopuk": 1.0, "sonum": 1.0})
	hv.position.y = 0.02
	pool.add_child(hv)
	var hl := O.mi(v, "halka", mt, {"dalga": 0.0, "kopuk": 1.0})
	pool.add_child(hl)
	var yakin := O.kamera_uzak(pool.global_position) < 50.0
	var dalgalar: Array = []
	if yakin:
		for k in 3:
			var d := O.mi(v, "dalga", mt, {"dalga": 0.0, "kopuk": 0.0})
			d.visible = false
			pool.add_child(d)
			dalgalar.append(d)
	var tw := pool.create_tween()
	tw.tween_method(func(x: float):
		# tek durum parametresi: etkin (0 -> 1 açılış, 1 etkin, 1 -> 0 çekilme)
		var acil := clampf(x / 0.4, 0.0, 1.0)
		var cekil := clampf((x - (dur - 0.6)) / 0.6, 0.0, 1.0)
		var etkin := acil * (1.0 - cekil)
		var ra := R * (0.12 + 0.88 * (1.0 - pow(1.0 - acil, 3.0)))
		hl.scale = Vector3(ra, 1.0, ra)
		hl.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.4, 0.0, 1.0))
		hv.scale = Vector3(ra, 1.0, ra)
		hv.set_instance_shader_parameter("sonum", (1.0 - etkin) * 0.95 if x > 0.4 else (1.0 - acil) * 0.6)
		for k in dalgalar.size():
			var d: MeshInstance3D = dalgalar[k]
			var f := fposmod(x * 0.45 - k / 3.0, 1.0)   # içten dışa, ~2.2 sn'de kıyıya
			d.visible = etkin > 0.5
			var r := R * maxf(0.05, f) * 0.95
			d.scale = Vector3(r, 1.0, r)
			d.set_instance_shader_parameter("sonum", clampf((f - 0.6) / 0.4, 0.0, 1.0)), 0.0, dur, dur)


## Şifa alan dostun ayak bileğine çıkan üç küçük ışık tanesi (0.6 sn)
static func _nokta(v: Dictionary, f: Node3D) -> void:
	if v.is_empty() or O.kamera_uzak(f.global_position) > 35.0:
		return
	var mt := O.su("G", 0.5)
	for j in 3:
		var n := O.mi(v, "nokta", mt, {"dalga": 0.0, "kopuk": 1.0})
		var hp := Node3D.new()
		f.add_child(hp)
		var a := randf() * TAU
		hp.position = Vector3(cos(a) * 0.3, 0.05, sin(a) * 0.3)
		hp.add_child(n)
		var gec := j * 0.12
		n.scale = Vector3.ONE * 0.01
		O.surec(hp, 0.6 + gec, func(x: float):
			var u := clampf((x - gec) / 0.6, 0.0, 1.0)
			n.position = Vector3(0, u * 0.45, 0)
			n.scale = Vector3.ONE * (0.01 + sin(u * PI) * 1.3)
			n.set_instance_shader_parameter("sonum", clampf((u - 0.6) / 0.4, 0.0, 1.0)))


## Arınma onayı: kirli renk bir kez dışarı atılır (0.45 sn)
static func _kir(v: Dictionary, f: Node3D) -> void:
	if v.is_empty():
		return
	var k := O.mi(v, "kir", O.su(KIR, 0.9), {"dalga": 0.02, "kopuk": 0.0})
	var hp := Node3D.new()
	f.add_child(hp)
	hp.position = Vector3(0, 0.6, 0)
	hp.add_child(k)
	O.surec(hp, 0.45, func(x: float):
		var u := x / 0.45
		k.scale = Vector3(1.0 + 1.6 * u, 1.0 + 0.5 * u, 1.0 + 1.6 * u)
		k.position.y = 0.5 * u
		k.set_instance_shader_parameter("sonum", clampf((u - 0.3) / 0.7, 0.0, 1.0)))
