extends RefCounted
## Kinjutsu: Dohatsuten v2 (Doton rehberi kart 044, palet P: toprak + toplanmış doğa enerjisinin turuncu-altın özü).
## Oynanış eskisiyle birebir (doton_fx_d.tsuchigumo_kinjutsu): Tenchi Kaibyaku birikimi (dohatsuten_until) yoksa uyarı + ayak altında
## sönük yarık, başka hiçbir şey (bedel yok). Varsa birikim harcanır; meşguliyet 2.0; hedef 30 m (yoksa nişan zemini 10-20 m);
## oyuncu canının %30'u (en az 1 can kalır) bir kez düşer; 0-1.05 sn arası 8 sarsıntı (0.15 aralık, 0.15); 1.4 sn'de 16 m isabet
## (hasar 6.0, geri itme 34, kaldırma 14, ağır, hitstop 0.2), sarsıntı 3.0. Sesler: başta poof + alçak gürleme.
## Görsel (plan/blender/doton/v2/tsuchigumo_kinjutsu.py → data/fx_tsuchigumo_kinjutsu.bin): gövde çevresinde sıkışan ince enerji
## hatları; zemine serili enerji yarıkları kenardan içe ilerler (1.35 sn); 1.15 sn'de zemin kubbe gibi kabarır (dilim araları kızarır);
## 1.4 sn: merkez kısa süre aydınlanır, kubbe parçalanır, kesik kenarlı basınç cephesi 16 m'ye dek çevreyi tarar (çimen yatar),
## kayalar dikine fırlar, levhalar dışa savrulur (kameraya gelmez), geride toz katları farklı hızlarla yükselir.

const ID := "tsuchigumo_kinjutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/doton_v2/yardim_d41.gd")
const KR := 6.6

const ENERJI_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 c0 : source_color = vec3(1.0, 0.945, 0.72);
uniform vec3 c1 : source_color = vec3(1.0, 0.54, 0.15);
instance uniform float buyu = 1.0;    // B <= buyu görünür (yarıklarda kenardan içe ilerleme)
instance uniform float sonum = 0.0;   // şerit kenardan özüne incelir, sonra kaybolur
instance uniform float parla = 1.0;
instance uniform float evre = 0.0;
varying vec4 vc;
void vertex() { vc = COLOR; }
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
float hd_sm(float hd_a, float hd_b, float hd_x) { float hd_h = (hd_b - hd_a) * 0.5; return smoothstep(-1.0, 1.0, (hd_x - (hd_a + hd_b) * 0.5) * sign(hd_h) / max(abs(hd_h), fwidth(hd_x) * 0.7)); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float aw = max(fwidth(vc.b), 1e-4);
	float d = buyu - vc.b;
	{ hd_k *= (hd_ken((d) - (-aw))); }
	float e = vc.g - sonum * 1.02;
	float ew = max(fwidth(vc.g), 1e-4);
	{ hd_k *= (hd_ken((e) - (-ew))); }
	float w = clamp(fwidth(vc.g) * 0.75, 1e-4, 0.1);
	float oz = smoothstep(0.55 - w, 0.55 + w, vc.g);
	float uc = 1.0 - hd_sm(0.0, 0.06, d);   // ilerleyen uç daha açık
	ALBEDO = mix(c1, c0, max(oz, uc * 0.8)) * parla;
	ALPHA = clamp(min(d / aw, e / ew) * 0.5 + 0.5, 0.0, 1.0);
	

	hd_k *= hd_ken(ALPHA - 0.5);
	if (hd_k < 0.5) { discard; }
	ALPHA = 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
"""
static var _emat: ShaderMaterial = null


static func _enerji() -> ShaderMaterial:
	if _emat == null:
		var sh := Shader.new()
		sh.code = Game.sh(ENERJI_SH)
		_emat = ShaderMaterial.new()
		_emat.shader = sh
	return _emat


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if not c.has_meta("dohatsuten_until") or float(c.get_meta("dohatsuten_until")) < Time.get_ticks_msec() / 1000.0:
		if c is Player:
			Hud.msg("Dohatsuten için önce Tenchi Kaibyaku ile doğa enerjisi toplamalısın.", Color(1, 0.75, 0.45), 5.0)
		# şart yok: ayak altında kısa, sönük yarık titreyip söner (oynanış yok)
		if not v.is_empty():
			var fz := _serili(v, pj.gp(c.global_position), 1.6)
			fz.set_instance_shader_parameter("parla", 0.55)
			O.surec(fz, 0.7, func(tm: float):
				fz.set_instance_shader_parameter("buyu", 0.45 * clampf(tm / 0.3, 0.0, 1.0))
				fz.set_instance_shader_parameter("sonum", clampf((tm - 0.3) / 0.4, 0.0, 1.0)))
		return
	c.remove_meta("dohatsuten_until")
	pj.busy(c, 2.0)
	var tt = pj.tg(c, t, 30.0)
	var at: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(Jutsu._aim_ground(c, t, 10.0, 20.0))
	Sfx.play("poof", at, 0.8)
	if c is Player:
		c.hp = maxf(1.0, c.hp - c.max_hp * 0.3)
	if not v.is_empty():
		_hazirlik(pj, v, c, at)
	for k in 8:
		pj.after(k * 0.15, func():
			if not v.is_empty():
				var q = at + Vector3(randf_range(-6, 6), 0, randf_range(-6, 6))
				var g: Vector3 = pj.gp(q)
				Y.iz(v, "catlak", g, Vector2(5.2, 5.2), randf() * TAU, 1.6, 0.4)
				Y.toz(g + Vector3.UP * 0.1, 8, 0.8, Vector3.UP, 30.0, 1.5, 3.5, ["E0B27A", "7A5A45"], 0.5)
			pj.shake(0.15))
	pj.after(1.15, func():
		if not v.is_empty():
			_kubbe(v, at))
	pj.after(1.4, func():
		if not v.is_empty():
			_patla(pj, v, at)
		pj.hit(c, at + Vector3.UP, 16.0, pj.inf(c, ID, 6.0, {"knock": 34.0, "launch": 14.0, "kind": "heavy", "element": "doton", "hitstop": 0.2}))
		pj.shake(3.0))
	Sfx.play("boom", at, 0.3)


## Zemine serili enerji yarığı: modelin köşeleri arazi yüksekliğine indirilir (köprü / bina üstünde düz kalır)
static func _serili(v: Dictionary, merkez: Vector3, olcek: float) -> MeshInstance3D:
	var src: ArrayMesh = (v["m"] as Dictionary).get("yarik_enerji")
	var arr := src.surface_get_arrays(0)
	var pv: PackedVector3Array = (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).duplicate()
	var duz := absf(Game.terrain_height(merkez.x, merkez.z) - merkez.y) > 0.4
	var b := Basis(Vector3.UP, randf() * TAU)
	for i in pv.size():
		var w: Vector3 = b * (pv[i] * olcek)
		var yy := 0.05
		if not duz:
			yy = Game.terrain_height(merkez.x + w.x, merkez.z + w.z) - merkez.y + 0.05
		pv[i] = Vector3(w.x, yy, w.z)
	arr[Mesh.ARRAY_VERTEX] = pv
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var m := MeshInstance3D.new()
	m.mesh = am
	m.material_override = _enerji()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.set_instance_shader_parameter("buyu", 0.0)
	O.sahne().add_child(m)
	m.global_position = merkez
	return m


## 0-1.4 sn: gövdeyi saran hatlar daralır, yarıklar kenardan içe ilerler, yarıklardan sıcak kıvılcım kırıntısı, ışık artar
static func _hazirlik(pj, v: Dictionary, c: Node3D, at: Vector3) -> void:
	var yr := _serili(v, at, KR)
	O.surec(yr, 1.75, func(tm: float):
		var u := clampf(tm / 1.35, 0.0, 1.0)
		yr.set_instance_shader_parameter("buyu", u * u * 1.02)
		yr.set_instance_shader_parameter("parla", 1.0 + 0.6 * clampf((tm - 1.3) / 0.1, 0.0, 1.0))
		yr.set_instance_shader_parameter("sonum", clampf((tm - 1.42) / 0.3, 0.0, 1.0)))
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at + Vector3.UP * 0.8
	var l := O.isik(kok, 0.0, 10.0, Color(1.0, 0.6, 0.25))
	O.surec(kok, 1.4, func(tm: float):
		if l:
			l.light_energy = 2.5 * tm / 1.35)
	if pj.live(c):
		var h := O.mi(v, "hat", _enerji(), {}, false)
		c.add_child(h)
		h.position = Vector3.ZERO
		O.surec(h, 1.4, func(tm: float):
			var u := clampf(tm / 1.35, 0.0, 1.0)
			var r := lerpf(1.5, 0.45, u * u)
			h.scale = Vector3(r, 1.0 - 0.15 * u, r)
			h.rotation.y = tm * (2.0 + 6.0 * u)
			h.set_instance_shader_parameter("buyu", clampf(tm / 0.4, 0.0, 1.0))
			h.set_instance_shader_parameter("parla", 1.0 + u)
			h.set_instance_shader_parameter("sonum", clampf((tm - 1.3) / 0.1, 0.0, 1.0)))
	Sfx.play("charge", c.global_position, 0.5, 0.5)


## 1.15 sn: zemin kubbe gibi kabarır, dilim aralarındaki sırtlar kızarır
static func _kubbe(v: Dictionary, at: Vector3) -> void:
	var m := O.mi(v, "tas_kubbe", O.tas("T"))
	O.sahne().add_child(m)
	m.rotation.y = randf() * TAU
	var y0 := Y.taban(at, 6.0)
	O.surec(m, 0.45, func(tm: float):
		var u := clampf(tm / 0.22, 0.0, 1.0)
		m.global_position = Vector3(at.x, y0 - 2.5 + 2.2 * u * u, at.z)
		m.set_instance_shader_parameter("kizar", clampf(tm / 0.25, 0.0, 1.0))
		m.set_instance_shader_parameter("titre", 0.04 * u)
		if tm > 0.25:   # 1.4 sn patlama: kubbe dağılır
			var w := (tm - 0.25) / 0.2
			m.scale = Vector3.ONE * (1.0 + 0.25 * w)
			m.set_instance_shader_parameter("sonum", clampf(w, 0.0, 1.0)))


## 1.4 sn: parlama, basınç cephesi, fırlayan kayalar, savrulan levhalar, yükselen toz katları, çöküntü + yarık
static func _patla(pj, v: Dictionary, at: Vector3) -> void:
	var uzak := O.kamera_uzak(at)
	var T := O.tas("T")
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_position = at + Vector3.UP * 3.0
	var l := O.isik(kok, 9.0, 30.0, Color(1.0, 0.7, 0.35))
	O.surec(kok, 0.9, func(tm: float):
		if l:
			l.light_energy = 9.0 * (1.0 - tm / 0.9))
	Sfx.play("boom", at, 0.45, 1.0)
	Sfx.play("earth", at, 0.5, 0.9)
	O.YI.ekle(at, 9.0, O.YI.YARIK, 10.0)
	O.YI.ekle(at, 16.0, O.YI.RUZGAR, 1.6, Vector3.ZERO, 1.0)
	var wl := WaterWaves.surface_at(at, 2.0)
	if not is_nan(wl):
		WaterWaves.react(Vector3(at.x, wl, at.z), 8.0, "quiet")
	else:
		Y.iz(v, "cukur", at, Vector2(18.0, 18.0), randf() * TAU, 8.0, 2.0)
		Y.iz(v, "catlak", at, Vector2(32.0, 32.0), randf() * TAU, 8.0, 2.0)
	# basınç cephesi: 0.55 sn'de 16 m'ye açılır, alçalır, üstten çözülür
	var ce := O.mi(v, "cephe", O.camur("T", 0.0), {"dalga": 0.08, "akis": 2.5})
	O.sahne().add_child(ce)
	ce.global_position = at - Vector3.UP * 0.3
	O.surec(ce, 0.9, func(tm: float):
		var u := clampf(tm / 0.55, 0.0, 1.0)
		var r := lerpf(2.0, 16.0, 1.0 - pow(1.0 - u, 2.2))
		ce.scale = Vector3(r, lerpf(3.2, 1.2, u), r)
		ce.set_instance_shader_parameter("sonum", clampf((tm - 0.35) / 0.55, 0.0, 1.0)))
	# geride kalan toz katları farklı hızlarla yükselir (iki kat: hızlı hava, ağır toz)
	for i in (3 if uzak < 50.0 else 1):
		var tk := O.mi(v, "toz_kat%d" % (i % 2), O.camur("T", 0.0), {"dalga": 0.1, "akis": 0.8})
		O.sahne().add_child(tk)
		var hz: float = [3.0, 1.6, 0.8][i]
		var s0: float = [3.5, 5.0, 6.5][i]
		tk.rotation.y = randf() * TAU
		var p0 := at + Vector3.UP * (0.3 + i * 0.4)
		O.surec(tk, 2.4, func(tm: float):
			var u := clampf(tm / 2.4, 0.0, 1.0)
			tk.global_position = p0 + Vector3.UP * hz * tm * (1.0 - 0.35 * u)
			tk.scale = Vector3(1.0, 0.8, 1.0) * s0 * (0.4 + 0.6 * (1.0 - pow(1.0 - clampf(tm / 0.5, 0.0, 1.0), 2.0)) + 0.25 * u)
			tk.set_instance_shader_parameter("sonum", clampf((tm - 0.6 - i * 0.3) / 1.2, 0.0, 1.0)))
	# dikine fırlayan kayalar + dışa savrulan levhalar (kameraya doğru gitmez)
	var cam = pj.get_viewport().get_camera_3d()
	var toc := Vector3.ZERO
	if cam:
		toc = Vector3(cam.global_position.x - at.x, 0, cam.global_position.z - at.z).normalized()
	var n1 := 16 if uzak < 30.0 else (8 if uzak < 60.0 else 3)
	for i in n1:
		var a := randf() * TAU
		var rr := randf_range(0.0, 3.0)
		Y.savur(v, "tas_parca%d" % (i % 3), T, at + Vector3(cos(a) * rr, 0.8, sin(a) * rr),
			Vector3(cos(a) * randf_range(1.0, 4.0), randf_range(14.0, 22.0), sin(a) * randf_range(1.0, 4.0)), randf_range(0.5, 1.1), 2.6, at.y)
	var n2 := 14 if uzak < 30.0 else (7 if uzak < 60.0 else 2)
	for i in n2:
		var a := TAU * (i + randf_range(-0.3, 0.3)) / float(n2)
		var dv := Vector3(cos(a), 0, sin(a))
		if dv.dot(toc) > 0.4:
			dv = (dv - toc * 1.1).normalized()
		Y.savur(v, "tas_levha%d" % (i % 2), T, at + dv * randf_range(3.0, 5.0) + Vector3.UP * 0.5,
			dv * randf_range(9.0, 16.0) + Vector3.UP * randf_range(6.0, 11.0), randf_range(1.2, 2.0), 1.8, at.y)
	Y.toz(at + Vector3.UP * 1.0, 24, 3.0, Vector3.UP, 70.0, 8.0, 20.0, ["F2C07E", "8A6448"], 1.2)
