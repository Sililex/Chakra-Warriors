extends RefCounted
## Doton Kekkai: Dorō Dōmu v2 (Doton rehberi kart 006): içe bakan damarları olan emiş kubbesi.
## Oynanış eskisiyle birebir (DotonFXB.kekkai_doro_domu): 18 m hedef, meşguliyet 0.9; hedef yoksa çıkış; yarık zemin (2.2 x 2.0) başta
## ve 5.35 sn'de; hedefe 5 sn bağ; 5 sn boyunca 0.5 sn'de bir: hedef canlıysa hasar 0.1 (itme 0, hafif), atana 4 chakra; sarsıntı 0.6.
## Çarpışma yok (eskisinde de yoktu). Görsel: plan/blender/doton/v2/doton_kekkai_doro_domu.py -> data/fx_doton_kekkai_doro_domu.bin.
## Çember boyunca sekiz iri eğik dilim dışa yatık kalkar, taş kaburgalar tepede kilitlenir (kilit taşı); iç yüzde her emişte soluk
## damarlarda chakra akışı yürür. Bağ bitince ya da hedef ölünce damarlar solar, üst dilimler sırayla dışa devrilip toprağa gömülür.

const ID := "doton_kekkai_doro_domu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const VX := preload("res://scripts/combat/vfx.gd")   # yalnız destan ölçeği sayısı (epic)
const R := 2.5
const BITIS := 5.35

const DAMAR_SH := """
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
uniform vec3 c0 : source_color = vec3(0.91, 1.0, 0.97);
uniform vec3 c1 : source_color = vec3(0.62, 0.86, 0.82);
uniform vec3 c2 : source_color = vec3(0.36, 0.55, 0.55);
instance uniform float sonum = 0.0;
instance uniform float akim = -1.0;   // akış dalgasının konumu (0 taban -> 1 tepe)
instance uniform float guc = 0.0;     // 0 sönük (koyu ton), 1 tam soluk ışık
varying vec4 vc;
void vertex() { vc = COLOR; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float d = vc.a - sonum * 1.02;
	if (sonum > 0.0) {
		float aw = max(fwidth(d), 1e-4);
		{ hd_k *= (hd_ken((d) - (-aw))); }
	}
	float u = UV.x;
	float b = abs(u - akim);
	float w = max(fwidth(u), 1e-4);
	float dalga = 1.0 - smoothstep(0.07 - w, 0.07 + w, b);
	vec3 col = mix(c2, c1, ke_ad(0.5, guc));
	ALBEDO = mix(col, c0, dalga * guc);
	if (hd_k < 0.5) { discard; }
}
"""
static var _dm: ShaderMaterial


static func _damar_mat() -> ShaderMaterial:
	if _dm == null:
		var sh := Shader.new()
		sh.code = Game.sh(DAMAR_SH)
		_dm = ShaderMaterial.new()
		_dm.shader = sh
	return _dm


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 18.0)
	pj.busy(c, 0.9)
	if tt == null:
		return
	var at = pj.gp(tt.global_position)
	var dome: Node3D = null
	if not v.is_empty():
		dome = _kubbe(pj, v, at, tt)
	_zone(at, 2.2 * 2.0)
	pj.after(0.38, func():
		if O.kamera_uzak(at) < 45.0:
			var tz := O.toz(16, R + 1.0, Vector3.UP, 40.0, 1.0, 2.5, ["BA9268", "5A4636"], true, 1.1)
			O.sahne().add_child(tz)
			tz.global_position = at + Vector3.UP * 0.2
			tz.get_tree().create_timer(1.4).timeout.connect(tz.queue_free))
	pj.st(tt, "bind", 5.0)
	var W := {"tt": weakref(tt), "c": weakref(c), "dome": weakref(dome) if dome != null else null}   # gecikmeli adım silinen düğümü doğrudan yakalamasın
	pj.every(5.0, 0.5, func(_i, _k):
		var tt2 = W["tt"].get_ref()
		var c2 = W["c"].get_ref()
		if pj.live(tt2) and is_instance_valid(c2):
			tt2.take_hit(pj.inf(c2, "doton_kekkai_doro_domu", 0.1, {"knock": 0.0, "kind": "light"}))
			pj.chakra_gain(c2, 4.0)
			var dome2 = W["dome"].get_ref() if W["dome"] != null else null
			if is_instance_valid(dome2):
				dome2.set_meta("akis", Time.get_ticks_msec() / 1000.0), Callable())
	pj.get_tree().create_timer(BITIS).timeout.connect(func():
		_zone(at, 2.2 * 2.0))
	pj.shake(0.6)
	Sfx.play("earth", at, 0.7)


## Eski yarık zemin bölgesi (oyun tarafı birebir)
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


static func _kubbe(pj, v: Dictionary, at: Vector3, tt: Node3D) -> Node3D:
	var S := O.tas("S")
	var DM := _damar_mat()
	var dome := Node3D.new()
	O.sahne().add_child(dome)
	dome.global_position = at
	dome.rotation.y = randf() * TAU
	dome.set_meta("akis", -1.0)
	var dilim: Array = []
	var sira := [0, 4, 2, 6, 1, 5, 3, 7]   # karşılıklı kalkar
	for i in 8:
		var phi := TAU * i / 8.0
		var pv := Node3D.new()
		dome.add_child(pv)
		pv.rotation.y = phi
		var hinge := Node3D.new()
		pv.add_child(hinge)
		hinge.position = Vector3(R, 0, 0)
		var m := O.mi(v, "tas_dilim%d" % (i % 2), S)
		hinge.add_child(m)
		m.position = Vector3(-R, 0, 0)
		var dm := O.mi(v, "damar%d" % (i % 2), DM, {"guc": 0.0}, false)
		m.add_child(dm)
		dilim.append([hinge, m, dm, sira.find(i) * 0.035, sira.find(i)])
	var kilit := O.mi(v, "tas_kilit", S)
	dome.add_child(kilit)
	var parca: Array = []
	var uzak := O.kamera_uzak(at)
	var son := [-1.0]
	var omur := 6.5
	var tt_k := [tt]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	O.surec(dome, omur, func(x: float):
		var tt_g: Node3D = VFX.canli(tt_k)
		# erken kurtulma / ölüm: bağlantı kalkar, çöküş o anda başlar
		if son[0] < 0.0 and (x >= BITIS or (x > 0.5 and not pj.live(tt_g))):
			son[0] = x
			Sfx.play("earth", at, 0.85, 0.8)
			if uzak < 35.0:
				for k in 6:
					var p := O.mi(v, "tas_parca%d" % (k % 3), S)
					O.sahne().add_child(p)
					var a := randf() * TAU
					var p0 := at + Vector3(cos(a) * R * 0.8, randf_range(1.0, 2.2), sin(a) * R * 0.8)
					parca.append([p, p0, Vector3(cos(a) * randf_range(1.0, 2.5), randf_range(1.0, 3.0), sin(a) * randf_range(1.0, 2.5)), Game.jutsu_floor_at(p0).y, x, Vector3(randf(), randf(), randf()) * 8.0])
		var bt: float = x - son[0] if son[0] >= 0.0 else -1.0
		for e in dilim:
			var hinge: Node3D = e[0]
			var m: MeshInstance3D = e[1]
			var dm: MeshInstance3D = e[2]
			var gec: float = e[3]
			# kalkış: dışa 70° yatık ve 1.2 m gömülü -> dik (0.28 sn, hafif aşma)
			var u := clampf((x - gec) / 0.28, 0.0, 1.0)
			var c1 := 1.2
			var bk := 1.0 + (c1 + 1.0) * pow(u - 1.0, 3.0) + c1 * pow(u - 1.0, 2.0)
			var aci := deg_to_rad(70.0) * (1.0 - bk)
			var dy := -1.2 * (1.0 - u)
			# çöküş: üst dilimler sırayla (kalkış sırasıyla) dışa devrilir ve gömülür
			if bt >= 0.0:
				var w := clampf((bt - float(e[4]) * 0.06) / 0.45, 0.0, 1.0)
				aci += deg_to_rad(85.0) * w * w
				dy -= 1.6 * w * w
				m.set_instance_shader_parameter("sonum", clampf((bt - 0.5 - float(e[4]) * 0.06) / 0.5, 0.0, 1.0))
			hinge.rotation.z = -aci
			hinge.position.y = dy
			m.set_instance_shader_parameter("titre", 0.02 if (u > 0.0 and u < 1.0) else 0.0)
			# damar: kilitten sonra yanar; emişte tabandan tepeye dalga; bağ kesilince solar
			var yan := clampf((x - 0.45) / 0.2, 0.0, 1.0)
			dm.set_instance_shader_parameter("guc", yan * (1.0 - clampf(bt / 0.25, 0.0, 1.0)) if bt >= 0.0 else yan)
			dm.set_instance_shader_parameter("sonum", clampf(bt / 0.3, 0.0, 1.0) if bt >= 0.0 else 0.0)
		# kilit taşı: 0.3 sn'de yukarıdan düşüp oturur; çöküşte içeri düşer
		var ku := clampf((x - 0.3) / 0.2, 0.0, 1.0)
		kilit.position.y = 3.0 * (1.0 - ku * ku) - (2.8 * clampf(bt / 0.4, 0.0, 1.0) if bt >= 0.0 else 0.0)
		kilit.set_instance_shader_parameter("sonum", clampf((bt - 0.4) / 0.4, 0.0, 1.0) if bt >= 0.0 else 0.0)
		if ku >= 1.0 and not dome.has_meta("kilitli"):
			dome.set_meta("kilitli", true)
			Sfx.play("hit_heavy", at, 0.7, 0.55)   # iç yankı
		# emiş dalgası: her vuruşta (0.5 sn) 0.45 sn'de tabandan tepeye
		var a_t: float = dome.get_meta("akis")
		var a0: float = Time.get_ticks_msec() / 1000.0 - a_t if a_t > 0.0 else -1.0
		for e in dilim:
			(e[2] as MeshInstance3D).set_instance_shader_parameter("akim", a0 / 0.45 if a0 >= 0.0 else -1.0)
		for e in parca:
			var p: MeshInstance3D = e[0] if is_instance_valid(e[0]) else null
			if not is_instance_valid(p):
				continue
			var tx: float = x - float(e[4])
			var p0: Vector3 = e[1]
			var vel: Vector3 = e[2]
			var y := p0.y + vel.y * tx - 9.0 * tx * tx
			p.global_position = Vector3(p0.x + vel.x * minf(tx, 0.6), maxf(y, float(e[3])), p0.z + vel.z * minf(tx, 0.6))
			p.rotation = (e[5] as Vector3) * minf(tx, 0.6)
			p.set_instance_shader_parameter("sonum", clampf((tx - 0.7) / 0.4, 0.0, 1.0)))
	dome.tree_exiting.connect(func():
		for e in parca:
			if is_instance_valid(e[0]):
				e[0].queue_free())
	Sfx.play("heartbeat", at, 0.6, 0.25)   # düşük nabız
	return dome
