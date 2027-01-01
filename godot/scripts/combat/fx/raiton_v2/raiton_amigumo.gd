extends RefCounted
## Raiton: Amigumo v2 (Raiton rehberi kart 052, palet G): yere döşenen şimşek ağı.
## Oynanış eskisiyle birebir (raiton_g5.amigumo): meşguliyet 0.7, atanın ayağının altında 8.4 sn ağ; her 0.3 sn'de 8 m içindeki her düşmana
## %30 olasılıkla 0.6 sn sersemletme + hasar 0.12 (knock 0, light). Atan ölürse tetik durur, ağ ömrünü doldurur.
## Görsel: plan/blender/raiton/v2/raiton_amigumo.py → data/fx_raiton_amigumo.bin. Kurulum (0.35 sn): teller merkezden dışa serilir.
## Bekleme: teller ince ve durgun, yalnız düğümler titreşir. Tetik: yerden hedefe kısa kanal + temas noktasından komşu tellere koşan
## parlaklık dalgası (ağın kendi gölgelendiricisi). Tükenme: önce ince halkalar, en son ana teller söner; sönen ağ bir daha parlamaz.
## Ağ araziye oturur (yer sorgusu ızgarası).

const ID := "raiton_amigumo"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const H := preload("res://scripts/combat/fx/raiton_v2/_r51_yardim.gd")
static var _mat: ShaderMaterial


## Ağın kendi malzemesi: Raiton kanalı + temas noktasından dışa koşan parlaklık dalgası (nb_p dünya konumu, nb_t dalganın yaşı)
static func _ag_mat() -> ShaderMaterial:
	if _mat:
		return _mat
	var src: String = O.SIMSEK_SH
	src = src.replace("varying vec4 vc;", "varying vec4 vc;\nvarying vec3 wp;\ninstance uniform vec3 nb_p = vec3(0.0);\ninstance uniform float nb_t = 9.0;")
	src = src.replace("VERTEX *= mix(1.0, 0.35 + 0.65 * guc, 1.0 - vc.g * 0.5);", "VERTEX *= mix(1.0, 0.35 + 0.65 * guc, 1.0 - vc.g * 0.5);\n\twp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;")
	src = src.replace("\tALBEDO = col;", """	float nd = length(wp.xz - nb_p.xz);
	float on = nb_t * 16.0;
	float nb = (1.0 - smoothstep(0.0, 1.6, abs(nd - on))) * (1.0 - smoothstep(0.25, 0.6, nb_t)) * step(nd, on + 1.6);
	col = mix(col, c2 * parlak * 1.3, clamp(nb * (0.4 + m), 0.0, 1.0));
	ALBEDO = col;""")
	var sh := Shader.new()
	sh.code = Game.sh(src)
	var r: Array = O.AILE["G"]
	_mat = ShaderMaterial.new()
	_mat.shader = sh
	for k in 3:
		_mat.set_shader_parameter("c%d" % k, Color(r[k]))
	_mat.set_shader_parameter("parlak", 1.6)
	return _mat


static func cast(pj, c: Node3D, _t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	pj.busy(c, 0.7)
	var at: Vector3 = pj.gp(c.global_position)
	var uzak := O.kamera_uzak(at)
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var fd: Vector3 = c.face_dir()
	kok.global_transform = Transform3D(Basis.looking_at(Vector3(fd.x, 0.0, fd.z).normalized() if Vector2(fd.x, fd.z).length() > 0.05 else Vector3.FORWARD, Vector3.UP), at)
	var ag := O.mi(v, "sert_ag", _ag_mat(), {"titre": 0.0, "sik": 4.0, "guc": 1.0, "yuru": 0.0})
	ag.mesh = H.uydur(ag.mesh, kok.global_transform, 8.4, 7)
	kok.add_child(ag)
	var dg: MeshInstance3D = null
	if uzak < 60.0:
		dg = O.mi(v, "sert_dugum", O.simsek("G", 1.8), {"titre": 0.05, "sik": 24.0, "guc": 0.0, "yuru": 0.0})
		dg.mesh = H.uydur(dg.mesh, kok.global_transform, 8.4, 7)
		kok.add_child(dg)
	var il := O.isik(kok, 4.0, 10.0, Color(0.55, 0.75, 1.0))
	if il:
		il.position = Vector3.UP * 0.3
	var dl := {"t0": -100.0}   # son tetik dalgasının başlangıcı
	# kurulum 0.35 sn: içten dışa serilir, kalın ve parlak; sonra beklemede ince ve sakin; 8.4'te 0.5 sn'de söner (önce ince lifler)
	O.surec(kok, 8.9, func(x: float):
		var kur := clampf(x / 0.35, 0.0, 1.0)
		ag.set_instance_shader_parameter("yuru", kur * 1.05 if x < 0.4 else 2.0)
		ag.set_instance_shader_parameter("guc", lerpf(1.0, 0.45, clampf((x - 0.35) / 0.4, 0.0, 1.0)))
		ag.set_instance_shader_parameter("titre", 0.03 * (1.0 - clampf((x - 0.3) / 0.3, 0.0, 1.0)))
		ag.set_instance_shader_parameter("sonum", clampf((x - 8.4) / 0.5, 0.0, 1.0))
		var nt: float = Time.get_ticks_msec() / 1000.0 - float(dl["t0"])
		ag.set_instance_shader_parameter("nb_t", nt if nt < 1.0 and x < 8.4 else 9.0)
		if dg:
			dg.set_instance_shader_parameter("yuru", kur * 1.05 if x < 0.4 else 2.0)
			dg.set_instance_shader_parameter("guc", 0.55 + 0.35 * sin(x * 7.0) * sin(x * 3.1))
			dg.set_instance_shader_parameter("sonum", clampf((x - 8.3) / 0.4, 0.0, 1.0))
		if il:
			il.light_energy = 4.0 * (1.0 - clampf(x / 0.25, 0.0, 1.0)))
	var cw: WeakRef = weakref(c)
	var kw: WeakRef = weakref(ag)
	pj.every(8.4, 0.3, func(_i, _k):
		var cx = cw.get_ref()
		if cx == null:
			return
		for e in pj.enemies_near(cx, at, 8.0):
			if randf() < 0.3:
				pj.st(e, "stun", 0.6)
				_tetik(v, kw.get_ref(), dl, pj.gp(e.global_position) + Vector3.UP * 0.05, e)
				e.take_hit(pj.inf(cx, ID, 0.12, {"knock": 0.0, "kind": "light", "element": "raiton"})), Callable())
	Sfx.play("thunder", at, 1.2)
	Sfx.play("chain", at, 1.6, 0.35)   # tel gerginliği


## Tetik: temas noktasından komşu tellere dalga + yerden hedefe kısa kanal + hedefte kısa yaylar (0.6 sn)
static func _tetik(v: Dictionary, ag, dl: Dictionary, g: Vector3, e: Node3D) -> void:
	if ag != null and is_instance_valid(ag):
		ag.set_instance_shader_parameter("nb_p", g)
		dl["t0"] = Time.get_ticks_msec() / 1000.0
	Sfx.play("rai_eda_yer", g, 1.3, 0.45)   # tuzak tıkı
	if O.kamera_uzak(g) > 50.0:
		return
	var ck := O.mi(v, "sert_cak", O.simsek("G", 2.0), {"titre": 0.04, "sik": 30.0})
	O.sahne().add_child(ck)
	H.kopru(ck, g, e.global_position + Vector3.UP * 1.6, 1.4)
	H.cak(ck, 0.04, 0.08, 0.14)
	var b = e.get("height")
	var hb := float(b) if b != null else 1.75
	var m := O.mi(v, "sert_isabet", O.simsek("G", 1.6), {"titre": 0.03, "sik": 22.0, "guc": 0.8})
	e.add_child(m)
	m.position = Vector3(0, 0.15, 0)
	m.scale = Vector3.ONE * hb / 1.75
	O.surec(m, 0.6, func(x: float):
		m.rotation.y = x * 4.0
		m.set_instance_shader_parameter("sonum", clampf((x - 0.35) / 0.25, 0.0, 1.0)))
