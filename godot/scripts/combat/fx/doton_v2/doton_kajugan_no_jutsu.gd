extends RefCounted
## Doton: Kajūgan no Jutsu v2 (Doton rehberi kart 007): temasla aşağı basan ağırlık.
## Oynanış eskisiyle birebir (DotonFXB.kajugan_no_jutsu): 5 m içinde dokunulacak hedef yoksa uyarı yazısı; varsa "cross" hareketi,
## hedefe 8 sn yavaşlama; 8 m içindeki hedefin altında 0.3 sn sonra yarık zemin bölgesi 3.5.
## Görsel: plan/blender/doton/v2/doton_kajugan_no_jutsu.py -> data/fx_doton_kajugan_no_jutsu.bin. Hayalî kaya / kabuk yok:
## dokunuşta hedefin bedeninde koyu bant omuzdan bele iner (kendi kaplama malzemesi, bitince kaldırılır); 8 sn boyunca yukarıdan
## yere inen ince koyu ağırlık çizgileri; 0.3 sn'de ayak altında basık halka açılır; ağır adımlarda kısa basık iz kalır.

const ID := "doton_kajugan_no_jutsu"
const O := preload("res://scripts/combat/fx/doton_v2/ortak.gd")
const VX := preload("res://scripts/combat/vfx.gd")   # yalnız destan ölçeği sayısı (epic)

const BANT_SH := """
shader_type spatial;
render_mode cull_back, specular_disabled;
uniform vec3 c1 : source_color = vec3(0.396, 0.404, 0.475);
uniform vec3 c2 : source_color = vec3(0.188, 0.188, 0.224);
uniform float ust = 100.0;   // bandın üst kenarı (dünya y)
uniform float alt = 100.0;   // alt kenarı
varying float wy;
void vertex() {
	wy = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
	VERTEX += NORMAL * 0.006;
}
float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	float w = max(fwidth(wy), 1e-4);
	float ic = smoothstep(alt - w, alt + w, wy) * (1.0 - smoothstep(ust - w, ust + w, wy));
	{ hd_k *= (hd_ken((ic) - (0.5))); }
	ALBEDO = c2;
	ROUGHNESS = 1.0;
	if (hd_k < 0.5) { discard; }
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float w = clamp(fwidth(nl) * 0.75, 1e-3, 0.08);
	vec3 b = mix(c2, c1, smoothstep(0.3 - w, 0.3 + w, nl));
	DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * b / max(c2, vec3(0.02)) * 0.5;
}
"""
static var _sh: Shader


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt8 = pj.tg(c, t, 8.0)
	var tt = pj.tg(c, t, 5.0)
	if tt == null:
		Hud.msg("Kajūgan: hedefe dokunmalısın (5 m)", Color(0.85, 0.8, 0.7))
	else:
		pj.anim(c, "cross", 1.4)
		pj.st(tt, "slow", 8.0)
		if not v.is_empty():
			_agirlik(pj, v, tt, 8.0)
		Sfx.play("earth", tt.global_position, 1.4)
	if tt8:
		pj.after(0.3, func():
			if pj.live(tt8):
				var g = pj.gp(tt8.global_position)
				_zone(g, 3.5)
				if not v.is_empty():
					_halka(v, g))


## Eski yarık zemin bölgesi (oyun tarafı birebir)
static func _zone(pos: Vector3, size: float, dur := 6.0) -> void:
	var s = size * VX.epic
	if s >= 1.5:
		GroundFX.add(pos, "cracked", s * 0.6, clampf(dur, 3.0, 5.0))


## Dokunuş: koyu bant + 8 sn ağırlık çizgileri + adım izleri (hedefi izler)
static func _agirlik(pj, v: Dictionary, tt: Node3D, dur: float) -> void:
	var hgt := float(tt.get("height")) if tt.get("height") != null else 1.8
	var y0: float = tt.global_position.y
	# koyu bant: omuzdan bele 0.3 sn'de iner, sonra 0.4 sn'de ayağa doğru incelip kaybolur
	if _sh == null:
		_sh = Shader.new()
		_sh.code = Game.sh(BANT_SH)
	var ov := ShaderMaterial.new()
	ov.shader = _sh
	var model = tt.get("model") if tt.get("model") else tt
	var meshes: Array = (model as Node).find_children("*", "MeshInstance3D", true, false) if model is Node else []
	for mi in meshes:
		if mi.material_overlay == null:
			mi.material_overlay = ov
	var bt := tt.create_tween()
	var tt_k := [tt]   # kutu: kişi ölüp silinirse motor her karede hata basmasın
	bt.tween_method(func(u: float):
		var tt_g: Node3D = VFX.canli(tt_k)
		var yb: float = tt_g.global_position.y if is_instance_valid(tt_g) else y0
		var e := 1.0 - (1.0 - minf(u, 1.0)) * (1.0 - minf(u, 1.0))
		var ust := lerpf(hgt * 0.86, hgt * 0.55, e)
		var kal := 0.22 * (1.0 - clampf(u - 1.0, 0.0, 1.0) * 1.0)
		ov.set_shader_parameter("ust", yb + ust - (hgt * 0.5) * clampf(u - 1.0, 0.0, 1.0))
		ov.set_shader_parameter("alt", yb + ust - kal - (hgt * 0.5) * clampf(u - 1.0, 0.0, 1.0)), 0.0, 2.0, 0.7)
	bt.tween_callback(func():
		for mi in meshes:
			if is_instance_valid(mi) and mi.material_overlay == ov:
				mi.material_overlay = null)
	# ağırlık çizgileri (0.22 sn'de iki) + ağır adım izleri
	var A := O.tas("A")
	var T := O.tas("T")
	var son_iz := [pj.gp(tt.global_position)]
	var tt_kutu := [tt]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	var adim := func(_i, _k):
		var tt_can: Node3D = VFX.canli(tt_kutu)
		if not pj.live(tt_can):
			return
		var p = pj.gp(tt_can.global_position)
		var uzak := O.kamera_uzak(p)
		if uzak < 40.0:
			for j in 2:
				var a := randf() * TAU
				var rr := randf_range(0.45, 0.75)
				var cz := O.mi(v, "tas_cizgi%d" % randi_range(0, 2), A, {}, false)
				O.sahne().add_child(cz)
				var top: Vector3 = p + Vector3(cos(a) * rr, hgt + 0.9, sin(a) * rr)
				cz.global_position = top
				var dus := hgt * 0.8
				O.surec(cz, 0.24, func(x: float):
					var u := clampf(x / 0.2, 0.0, 1.0)
					cz.global_position = top - Vector3.UP * dus * u * u
					cz.scale = Vector3(1, 1.0 - 0.75 * clampf((x - 0.12) / 0.12, 0.0, 1.0), 1)
					cz.set_instance_shader_parameter("sonum", clampf((x - 0.16) / 0.08, 0.0, 1.0)))
		if (p - (son_iz[0] as Vector3)).length() > 0.55 and uzak < 35.0:
			var dv: Vector3 = p - son_iz[0]
			son_iz[0] = p
			var iz := O.mi(v, "tas_iz", T, {}, false)
			O.sahne().add_child(iz)
			iz.global_position = p + Vector3.UP * 0.01
			iz.rotation.y = atan2(dv.x, dv.z)
			O.surec(iz, 1.6, func(x: float):
				iz.scale = Vector3.ONE * (0.6 + 0.4 * clampf(x / 0.08, 0.0, 1.0))
				iz.set_instance_shader_parameter("sonum", clampf((x - 1.1) / 0.5, 0.0, 1.0)))
			Sfx.play("hit_heavy", p, 0.5, 0.2)   # ağır ayak
	pj.every(dur, 0.22, adim, Callable())


## İniş: ayak altında basık halka dışa açılır (0.12 sn), kırıntı sıçrar; 6 sn sonra çözülür
static func _halka(v: Dictionary, g: Vector3) -> void:
	var uzak := O.kamera_uzak(g)
	var T := O.tas("T")
	var h := O.mi(v, "tas_halka", T)
	O.sahne().add_child(h)
	h.global_position = g + Vector3.UP * 0.01
	h.rotation.y = randf() * TAU
	O.surec(h, 6.0, func(x: float):
		var u := clampf(x / 0.12, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - u, 3.0)
		h.scale = Vector3(0.4 + 0.6 * e, 0.3 + 0.7 * e, 0.4 + 0.6 * e)
		h.set_instance_shader_parameter("titre", 0.015 if x < 0.15 else 0.0)
		h.set_instance_shader_parameter("sonum", clampf((x - 5.2) / 0.8, 0.0, 1.0)))
	O.YI.ekle(g, 1.6, O.YI.YARIK, 6.0)
	if uzak < 40.0:
		var tz := O.toz(12 if uzak < 20.0 else 5, 0.7, Vector3.UP, 70.0, 1.2, 3.0, ["B89A76", "5A4636"], true, 0.6)
		O.sahne().add_child(tz)
		tz.global_position = g + Vector3.UP * 0.1
		tz.get_tree().create_timer(0.9).timeout.connect(tz.queue_free)
		for k in 5:
			var kr := O.mi(v, "tas_kirinti%d" % (k % 2), T)
			O.sahne().add_child(kr)
			var a := randf() * TAU
			var vel := Vector3(cos(a) * randf_range(1.0, 2.2), randf_range(2.0, 3.5), sin(a) * randf_range(1.0, 2.2))
			var p0 := g + Vector3(cos(a), 0.1, sin(a)) * 0.6
			O.surec(kr, 1.0, func(x: float):
				var y := p0.y + vel.y * x - 9.0 * x * x
				kr.global_position = Vector3(p0.x + vel.x * minf(x, 0.5), maxf(y, g.y), p0.z + vel.z * minf(x, 0.5))
				kr.rotation = Vector3(8, 5, 3) * minf(x, 0.5)
				kr.set_instance_shader_parameter("sonum", clampf((x - 0.6) / 0.4, 0.0, 1.0)))
	Sfx.play("hit_heavy", g, 0.6, 0.6)   # tok iniş
