extends RefCounted
## Doton: Ganchūrō no Jutsu v2 (Doton rehberi kart 041, palet S): çubukları ayrı kaya kafesi.
## Oynanış eskisiyle birebir (path_jutsu.p_iwao_ganchuro): meşguliyet 0.8, hedef menzili 22 (hedef yoksa hiçbir şey olmaz),
## bağ 3.5 sn, hasar 0.8 (geri itme 0, ağır, doton), toprak sesi. Görsel sütunların çarpışması yoktu, yine yok.
## Görsel (plan/blender/doton/v2/iwao_ganchuro.py → data/fx_iwao_ganchuro.bin): hedefin çevresinde (yarıçap 1.6) önce noktasal
## taban kabukları + çatlak, sonra 6 ayrı kat kat kaya sütunu sırayla yükselir (k * 0.03 sn, 0.25 sn geri taşan), tepeleri içe
## 0.1 rad eğik; aralara art arda kilit takozları çakılır (aralık çıkış gibi okunmaz). Kafes hedefin GERÇEK bağ süresi kadar durur:
## bağ erken çözülür ya da hedef ölürse hemen; dipten kırılıp aşağı iner (önce kilitler düşer).

const ID := "iwao_ganchuro"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/doton_v2/yardim_d41.gd")
const R := 1.6
const SON := 3.75   # eski: 0.25 yükseliş + 3.5 bekleme


static func cast(pj, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	var tt = pj.tg(c, t, 22.0)
	if tt == null:
		return
	var at: Vector3 = pj.gp(tt.global_position)
	var v := O.yukle(ID)
	if not v.is_empty():
		_kafes(pj, v, tt, at)
	pj.st(tt, "bind", 3.5)
	tt.take_hit(pj.inf(c, ID, 0.8, {"knock": 0.0, "kind": "heavy", "element": "doton"}))
	Sfx.play("earth", at, 0.8)


static func _kafes(pj, v: Dictionary, tt: Node3D, at: Vector3) -> void:
	var mat := O.tas("S")
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at
	var sut: Array = []   # [mesh, taban, basis, kırılma basis]
	for k in 6:
		var a := k * TAU / 6.0 + randf_range(-0.06, 0.06)
		var dis := Vector3(cos(a), 0, sin(a))
		var q := at + dis * R
		var tb := Vector3(q.x, Y.taban(q, 0.45), q.z)
		# noktasal taban: zemin kabuğu + çatlak hemen belirir (hazırlıksız teknik: gecikme yok)
		var kb := O.mi(v, "tas_taban", mat)
		kok.add_child(kb)
		kb.global_position = tb - Vector3.UP * 0.12
		kb.rotation.y = randf() * TAU
		Y.iz(v, "catlak", tb, Vector2(1.7, 1.7), randf() * TAU, SON, 0.5)
		var s := O.mi(v, "tas_sutun%d" % (k % 3), mat)
		kok.add_child(s)
		var eks := Vector3.UP.cross(-dis).normalized()
		var b := Basis(eks, 0.1) * Basis(Vector3.UP, randf() * TAU)
		var kir := Basis(eks.rotated(Vector3.UP, randf_range(-0.6, 0.6)), randf_range(-0.12, -0.05)) * b   # kırılınca dışa yatar
		s.global_basis = b
		s.global_position = tb - Vector3.UP * 4.8
		sut.append([s, tb, b, kir, kb])
	# kilit takozları: komşu sütun tepeleri arası (3.3 m), art arda çakılır
	var kil: Array = []
	for k in 6:
		var s0: Array = sut[k]
		var s1: Array = sut[(k + 1) % 6]
		var p0: Vector3 = s0[1] + (s0[2] as Basis) * Vector3(0, 3.3, 0)
		var p1: Vector3 = s1[1] + (s1[2] as Basis) * Vector3(0, 3.3, 0)
		var x := (p1 - p0).normalized()
		var z := x.cross(Vector3.UP).normalized()
		var kl := O.mi(v, "tas_kilit", mat)
		kl.visible = false
		kok.add_child(kl)
		kl.global_basis = Basis(x, z.cross(x), z) * Basis.from_scale(Vector3((p1 - p0).length() / 1.15, 1, 1))
		var orta := (p0 + p1) * 0.5
		var disa := Vector3(orta.x - at.x, 0, orta.z - at.z).normalized()
		kl.global_position = orta + disa * 0.9
		kil.append([kl, orta, disa, Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized(), kl.global_basis])
	var th := Y.tut(tt)   # hedef silinebilir: kutudan alınır
	var d := {"kir": -1.0, "ses": -1}
	O.surec(kok, SON + 1.2, func(tm: float):
		# bağ çözüldü / öldü / süre bitti → kırılma (sütunlar art arda)
		if float(d["kir"]) < 0.0 and tm > 0.45 and (tm >= SON or not Y.bagli(pj, Y.al(th))):
			d["kir"] = tm
			Sfx.play("earth", at, 1.25, 0.6)
			Sfx.play("land", at, 0.6, 0.5)
		var kr: float = d["kir"]
		var bitti := true
		for k in 6:
			var e: Array = sut[k]
			var s: MeshInstance3D = e[0]
			var tb: Vector3 = e[1]
			var u := (tm - k * 0.03) / 0.25
			if kr < 0.0 or tm < kr + k * 0.04:
				bitti = false
				s.global_position = tb + Vector3.UP * (-4.8 * (1.0 - Y.geri(u)))
				s.set_instance_shader_parameter("titre", 0.025 if u > 0.0 and u < 1.0 else 0.0)
				if u > 0.0 and u < 0.2 and not e.has("toz"):
					e.append("toz")
					if uzak < 45.0:
						Y.toz(tb + Vector3.UP * 0.15, 5, 0.35, Vector3.UP, 55.0, 2.0, 4.5, ["C2A07A", "6E5443"], 0.7)
			else:
				var w := tm - kr - k * 0.04
				if w < 0.6:
					bitti = false
				if not e.has("kirik"):
					e.append("kirik")
					if uzak < 35.0:
						for i in 2:
							var yon := (tb - at).normalized() * randf_range(1.5, 3.0) + Vector3.UP * randf_range(2.5, 4.5)
							Y.savur(v, "tas_parca%d" % i, mat, tb + Vector3.UP * randf_range(0.2, 0.8), yon, randf_range(0.8, 1.3), 0.9, tb.y)
						Y.toz(tb + Vector3.UP * 0.1, 6, 0.4, Vector3.UP, 70.0, 1.5, 3.5, ["B39470", "5E4838"], 0.8)
				# 0-0.08 sn: dipten kırılır (kısa düşüş + dışa yatma), sonra ağır iner ve dipten çözülür
				var sn := clampf(w / 0.08, 0.0, 1.0)
				s.global_basis = (e[2] as Basis).slerp(e[3] as Basis, sn)
				var in_ := clampf((w - 0.08) / 0.42, 0.0, 1.0)
				s.global_position = tb + Vector3.UP * (-0.25 * sn - 4.6 * in_ * in_)
				s.set_instance_shader_parameter("titre", 0.03 if w < 0.1 else 0.0)
				s.set_instance_shader_parameter("sonum", clampf((w - 0.15) / 0.45, 0.0, 1.0))
				(e[4] as MeshInstance3D).set_instance_shader_parameter("sonum", clampf((w - 0.1) / 0.4, 0.0, 1.0))
		for k in 6:
			var e: Array = kil[k]
			var kl: MeshInstance3D = e[0]
			var t0 := 0.3 + k * 0.06
			if tm < t0:
				continue
			if not kl.visible:
				kl.visible = true
				Sfx.play("block", e[1], 0.55 + k * 0.05, 0.45)
			if kr < 0.0 or tm < kr:
				var u := clampf((tm - t0) / 0.07, 0.0, 1.0)
				kl.global_position = (e[1] as Vector3) + (e[2] as Vector3) * 0.9 * (1.0 - u * u)
				kl.set_instance_shader_parameter("titre", 0.02 if u >= 1.0 and tm < t0 + 0.12 else 0.0)
			else:
				# kilitler önce düşer
				var w := tm - kr
				kl.global_position = (e[1] as Vector3) + (e[2] as Vector3) * w * 1.5 + Vector3.UP * (-9.0 * w * w)
				kl.global_basis = Basis(e[3] as Vector3, w * 3.0) * (e[4] as Basis)
				kl.set_instance_shader_parameter("sonum", clampf((w - 0.15) / 0.3, 0.0, 1.0))
		if bitti and kr >= 0.0:
			kok.queue_free())
