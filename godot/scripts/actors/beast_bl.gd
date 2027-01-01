extends RefCounted
## Blender'da üretilen kuyruklu canavar modelleri (iskelet + animasyonlar glb içinde).
## Görünüm ve hareket glb'den; oyunun canavar iskeleti (kalça, göğüs, baş, ağız, kollar, bacaklar, kuyruk) glb kemiklerine
## iliştirilmiş noktalardır: çarpışma, mühür noktası, teknik çıkışı ve Susanoo/kum gibi sistemler bunlarla çalışır.

## canavar -> [glb yolu, modelin kafa tepesi yüksekliği (m)]
const GLB := {"shukaku": ["res://assets/chars/bijuu/shukaku/shukaku.glb", 49.3], "matatabi": ["res://assets/chars/bijuu/matatabi/matatabi.glb", 42.0],
	"isobu": ["res://assets/chars/bijuu/isobu/isobu.glb", 34.2],
	"son_goku": ["res://assets/chars/bijuu/son_goku/son_goku.glb", 73.0],
	"saiken": ["res://assets/chars/bijuu/saiken/saiken.glb", 87.0],
	"chomei": ["res://assets/chars/bijuu/chomei/chomei.glb", 118.0],
	"kokuo": ["res://assets/chars/bijuu/kokuo/kokuo.glb", 88.0],
	"gyuki": ["res://assets/chars/bijuu/gyuki/gyuki.glb", 82.0],
	"kurama": ["res://assets/chars/bijuu/kurama/kurama.glb", 64.0],
	"jubi": ["res://assets/chars/bijuu/jubi/jubi.glb", 164.0],
	"jubi2": ["res://assets/chars/bijuu/jubi/jubi_form2.glb", 102.99],
	"jubi3": ["res://assets/chars/bijuu/jubi/jubi_form3.glb", 120.99],
	"jubi4": ["res://assets/chars/bijuu/jubi/jubi_shinju.glb", 123.0]}   # Tanrı Ağacı: On Kuyruk'un ~2.2 katı boyda (model tepe kemiği 270 m)
## dört ayaklılar (ön ayaklar kol kemiklerinde, gövde yatay)
const QUAD := ["matatabi", "isobu"]
## oyundaki hareket adı -> glb'de karşılığı olmayanlar için en yakın hareket
const MAP := {"bite": "swipe_r"}
const LOOPS := ["idle", "idle_aggro", "walk", "run", "extract"]
## tekniğe özel hareketin (sk_<teknik>) etkinin çıktığı karesi: oyunun çıkış anına hizalanır
const REL := {"sk_renkudan": 13, "sk_renkudan_rensha": 10, "sk_sabaku_taiso": 22, "sk_ryusa_soso": 18, "sk_suna_tate": 8,
	"sk_suna_sasandan": 11, "sk_suna_shuriken": 12, "sk_sabaku_kyu": 24, "sk_tanuki_neiri": 40, "sk_suna_shigure": 20,
	"sk_neko_pounce": 26, "sk_aobi_dama": 14, "sk_kaen_breath": 14, "sk_aobi_rinkaku": 34, "sk_bakeneko_rengeki": 20,
	"sk_byoen_hoka": 30, "sk_daibyo_sogeki": 20, "sk_nibi_rengokuen": 38,
	"sk_sango": 24, "sk_shell_roll": 14, "sk_kiri_genjutsu": 20, "sk_sango_mori": 30, "sk_suiro_kyudan": 18,
	"sk_chodan_koro": 42, "sk_daikaisuidan": 28, "sk_kagenade": 20, "sk_daibakufu": 34, "sk_ko_bunshin": 22,
	"sk_kakogan": 14, "sk_funkatsu": 22, "sk_yoton_yoroi": 12, "sk_kazan_u": 24, "sk_yoton_funka": 20, "sk_kakazan": 30,
	"sk_enen_hoka": 18, "sk_shakugaryugan": 12, "sk_yoken_rengeki": 12, "sk_yoganryu": 22,
	"sk_fukuso": 14, "sk_slime": 16, "sk_acid_mist": 18, "sk_fukuso_arashi": 22, "sk_nenko_shinshoku": 26, "sk_hiruma": 12,
	"sk_chirokyu": 12, "sk_mizuame_nabara": 16, "sk_shabondama": 18, "sk_homatsu": 10,
	"sk_hane_flight": 14, "sk_rinpun": 16, "sk_mushi_swarm": 12, "sk_rinpun_kosen": 20, "sk_mushi_arashi": 18,
	"sk_mushikui": 16, "sk_gekito_yokaku": 24, "sk_kokun": 30, "sk_chakra_kyushu": 14, "sk_hane_arashi": 22,
	"sk_futton_boil": 22, "sk_horn_ram": 16, "sk_steam_burst": 16, "sk_futton_mojo": 36, "sk_gokaku_totsugeki": 12,
	"sk_tsunoori": 18, "sk_kairiki_muso": 30, "sk_joki_no_yoroi": 24, "sk_fungokyaku": 22, "sk_joki_ho": 18,
	"sk_sumi": 14, "sk_tako_ude": 18, "sk_tako_bunshin": 14, "sk_sumi_nami": 28, "sk_hachi_ude": 16,
	"sk_manjigatame": 16, "sk_hachimaki": 24, "sk_sumi_bunshin": 12, "sk_tsuno_tsuki": 14, "sk_hachibi_kaiten": 18,
	"sk_chakra_kaina": 18, "sk_biju_hoko": 16, "sk_bijudama_rasengan": 46, "sk_kyubi_biso": 16, "sk_bijudama_rendan": 40,
	"sk_kokuho": 12, "sk_kyubi_tatsumaki": 20, "sk_fu_kanchi": 18, "sk_kyubi_soga": 12, "sk_biju_rasenshuriken": 60,
	"sk_jubi_bijudama": 64, "sk_shinju_ne": 18, "sk_jubi_gowan": 22, "sk_tenpenchii": 24,
	"jubi:sk_bijudama_rendan": 30}   # "canavar:hareket" = o canavara özel bırakış karesi (aynı adlı tekniği paylaşanlar)


static func has(id: String) -> bool:
	return GLB.has(id) and ResourceLoader.exists(String(GLB[id][0])) and OS.get_environment(id.to_upper() + "_BL") != "0"


## Canavar boyasının iki yüzü de çizen hâli: ağız içi ve kıvrım altları tek kat yüzey, tek yüzlü boyada boş görünüyor
static var _cift: Shader = null
static func _cift_yuz() -> Shader:
	if _cift == null:
		_cift = Shader.new()
		_cift.code = Game.sh((load("res://shaders/beast.gdshader") as Shader).code.replace("cull_back", "cull_disabled"))
	return _cift


## Saiken'in ıslak sümük derisi: model yapımcısının bakışa göre gezen inci parıltısı oyunun canavar boyasına eklenir
static var _inci_sh: Shader = null
static func _inci() -> Shader:
	if _inci_sh == null:
		_inci_sh = Shader.new()
		_inci_sh.code = Game.sh(_cift_yuz().code.replace("\r\n", "\n").replace("	ALBEDO = mix(c, vec3(1.0), hit_flash);", """	vec3 pn = normalize(NORMAL);
	vec3 pr = mat3(INV_VIEW_MATRIX) * reflect(-VIEW, pn);
	float pe = 1.0 - clamp(abs(dot(pn, VIEW)), 0.0, 1.0);
	float pf = 0.195 * smoothstep(0.965, 0.985, dot(pr, normalize(vec3(-0.59, 0.75, 0.61)))) + 0.145 * smoothstep(0.98, 0.992, dot(pr, normalize(vec3(0.84, 0.37, 0.06))));
	c += vec3(0.835, 0.968, 1.0) * (pf + 0.182 * pow(pe, 3.9)) * smoothstep(0.125, 0.59, dot(c, vec3(0.2126, 0.7152, 0.0722)));
	c = mix(c, vec3(0.0095, 0.0083, 0.036), 0.63 * pow(pe, 18.0));
	ALBEDO = mix(c, vec3(1.0), hit_flash);"""))
	return _inci_sh


## Chōmei: model yapımcısının parıltıları (cilalı kabuk, kökten uca akan ışıklı kanat, parlayan göz) oyunun canavar boyasına eklenir
static var _kabuk_sh: Shader = null
static func _kabuk() -> Shader:
	if _kabuk_sh == null:
		_kabuk_sh = Shader.new()
		_kabuk_sh.code = Game.sh(_cift_yuz().code.replace("\r\n", "\n").replace("varying vec3 lp;", "uniform int part = 0;\nvarying vec3 lp;").replace("	ALBEDO = mix(c, vec3(1.0), hit_flash);", """	vec3 pn = normalize(NORMAL);
	float pe = 1.0 - clamp(abs(dot(pn, VIEW)), 0.0, 1.0);
	vec3 isik = vec3(0.0);
	if (part == 0) {
		vec3 pr = mat3(INV_VIEW_MATRIX) * reflect(-VIEW, pn);
		float g = 0.094 * smoothstep(0.937, 0.984, dot(pr, normalize(vec3(-0.5, 0.69, 0.61)))) + 0.065 * smoothstep(0.967, 0.996, dot(pr, normalize(vec3(0.76, 0.44, -0.09))));
		c += vec3(0.58, 0.83, 1.0) * smoothstep(0.023, 0.167, c.b) * (g + 0.096 * pow(pe, 3.7));
		c = mix(c, vec3(0.007, 0.017, 0.056), 0.54 * pow(pe, 16.0));
	} else if (part == 1) {
		float nb = pow(0.5 + 0.5 * cos(0.105 * length(lp - vec3(0.0, 37.0, -22.0)) - 3.14159 * TIME), 4.0);
		isik = vec3(0.103, 0.061, 0.016) * smoothstep(0.22, 0.75, c.r) * (nb + 0.48 * pow(pe, 2.0));
	} else {
		isik = (c * 0.6 + vec3(0.52, 0.23, 0.05) * (0.75 + 0.25 * sin(6.28318 * TIME + lp.x * 0.63))) * smoothstep(0.21, 0.92, c.r);
	}
	ALBEDO = mix(c, vec3(1.0), hit_flash);""").replace("EMISSION = vec3(hit_flash) * 0.6;", "EMISSION = vec3(hit_flash) * 0.6 + isik;"))
	return _kabuk_sh


## Gyūki ve Kurama: model yapımcısının koyu dış hattı, üst kenara vuran sıcak ışık ve nabız gibi atan göz parıltısı oyunun canavar boyasına eklenir
static var _kenar_sh: Shader = null
static func _kenar() -> Shader:
	if _kenar_sh == null:
		_kenar_sh = Shader.new()
		_kenar_sh.code = Game.sh(_cift_yuz().code.replace("\r\n", "\n").replace("varying vec3 lp;", "uniform int part = 0;\nuniform bool tilki = false;\nvarying vec3 lp;").replace("	ALBEDO = mix(c, vec3(1.0), hit_flash);", """	vec3 pn = normalize(NORMAL);
	float pe = 1.0 - clamp(abs(dot(pn, VIEW)), 0.0, 1.0);
	vec3 isik = vec3(0.0);
	if (part == 2) {
		float nb = 0.47 + 0.15 * cos(TIME * 3.141593);
		isik = tilki ? vec3(0.51, 0.038, 0.012) * nb * smoothstep(0.095, 0.48, c.r) * (1.0 - smoothstep(0.18, 0.5, c.g)) : vec3(0.64, 0.27, 0.36) * nb * smoothstep(0.34, 0.91, c.r);
	} else {
		float ust = clamp(dot(mat3(INV_VIEW_MATRIX) * pn, normalize(vec3(0.56, 0.73, 0.39))), 0.0, 1.0);
		c += (tilki ? vec3(0.58, 0.33, 0.105) : vec3(0.354, 0.141, 0.052)) * pow(ust, 2.9) * pow(pe, 1.4);
		c = tilki ? mix(c, vec3(0.026, 0.005, 0.013), 0.99 * pow(pe, 3.53)) : mix(c, vec3(0.039, 0.012, 0.028), 0.95 * pow(pe, 4.9));
	}
	ALBEDO = mix(c, vec3(1.0), hit_flash);""").replace("EMISSION = vec3(hit_flash) * 0.6;", "EMISSION = vec3(hit_flash) * 0.6 + isik;"))
	return _kenar_sh


## Matatabi'nin mavi alev gövdesi: model yapımcısının boyaları (akan gövde alevi, alev dilleri, siyah desen)
static func _mavi_alev(m3: MeshInstance3D) -> void:
	const AD := "res://assets/chars/bijuu/matatabi/"
	m3.extra_cull_margin = 32.0
	for si in m3.mesh.get_surface_count():
		var sm: Material = m3.mesh.surface_get_material(si)
		var n := String(sm.resource_name) if sm != null else ""
		var m := ShaderMaterial.new()
		if n == "BodyFire" or n == "FaceFire":
			m.shader = load(AD + "blue_fire.gdshader")
			m.set_shader_parameter("face", n == "FaceFire")
			m.set_shader_parameter("opacity", 0.92 if n == "FaceFire" else 0.8)
			m.render_priority = -3 if n == "FaceFire" else -4
		elif n == "Licks":
			m.shader = load(AD + "wisps.gdshader")
			m.render_priority = 2
			m3.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			m.shader = load(AD + "ink.gdshader")
		if n != "Ink" and n != "Portrait":
			m.set_shader_parameter("currents", load(AD + "currents.png"))
		m3.set_surface_override_material(si, m)
	if String(m3.name) == "Beast":   # yarı saydam gövde gölge düşürmez: aynı ağ yalnız gölge için bir kez daha
		m3.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var g := MeshInstance3D.new()
		g.name = "fire_shadow"
		g.mesh = m3.mesh
		g.skin = m3.skin
		g.material_override = StandardMaterial3D.new()
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		g.extra_cull_margin = 32.0
		m3.get_parent().add_child(g)
		g.skeleton = NodePath("..")


static func build(r: BeastRig, root: Node3D, id: String) -> void:
	var inst: Node3D = (load(String(GLB[id][0])) as PackedScene).instantiate()
	inst.name = "BL_" + id
	root.add_child(inst)
	# kök düğüm boy/D ile ölçeklenir; model kendi metresinde: dünya boyu = height_m olsun
	var s: float = BeastRig.D / float(GLB[id][1])
	inst.scale = Vector3.ONE * s
	var sks := inst.find_children("*", "Skeleton3D", true, false)
	var aps := inst.find_children("*", "AnimationPlayer", true, false)
	if sks.is_empty() or aps.is_empty():
		push_warning("BeastBL: %s iskelet/animasyon yok" % id)
		return
	# oyunun canavar boyası (cel gölge, fırça izi, darbe parlaması): modelin kendi dokusuyla
	var sh_tint: Color = BeastModels.SHADOW.get(id, Color(0.32, 0.26, 0.42))
	for mi in inst.find_children("*", "MeshInstance3D", true, false):
		var m3 := mi as MeshInstance3D
		if String(m3.name).contains("lava_armor"):
			m3.visible = false   # Yōton no Yoroi zırhı: teknikte açılır (biçim anahtarı armor_on)
			continue
		if id == "matatabi":
			_mavi_alev(m3)
			continue
		if id == "shukaku" and String(m3.name) in ["Mask", "Maw"]:
			m3.set_meta("beast_head", true)
		for si in m3.mesh.get_surface_count():
			var sm = m3.mesh.surface_get_material(si)
			if not (sm is BaseMaterial3D) or (sm as BaseMaterial3D).transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
				continue   # saydam katman (alev, ışık) kendi malzemesiyle kalır
			var bm := ShaderMaterial.new()
			bm.shader = _inci() if id == "saiken" else _kabuk() if id == "chomei" else _kenar() if id in ["gyuki", "kurama", "jubi"] else _cift_yuz() if id in ["shukaku", "isobu", "son_goku", "kokuo", "saiken", "chomei", "gyuki", "kurama"] else load("res://shaders/beast.gdshader")
			# Blender modelinin sümük parıltısı kendi dokusunda: oyunun "parlak sümük" yüzeyi (eski model içindi) plastik gösteriyordu
			bm.set_shader_parameter("surface", 1 if id == "saiken" else BeastModels.SURFACE.get(id, 1))
			bm.set_shader_parameter("clean", true)   # Blender'daki temiz hâliyle (çağrılarla aynı): üstüne leke / kenar çizgisi / üçüncü gölge bandı yok
			bm.set_shader_parameter("sat_fix", {"kurama": 1.0, "son_goku": 1.0, "kokuo": 1.0, "saiken": 1.0, "matatabi": 1.0, "chomei": 1.0, "isobu": 1.0, "shukaku": 0.95, "gyuki": 1.0, "jubi": 1.0}.get(id, 0.85))   # canlı renkliler solmasın
			bm.set_shader_parameter("shadow_tint", Color(0.8, 0.6, 0.52) if id in ["kurama", "son_goku"] else Color(0.72, 0.76, 0.86) if id == "chomei" else sh_tint.lerp(Color(0.8, 0.77, 0.85), 0.8))
			if id == "chomei":
				bm.set_shader_parameter("part", {"Sunwings": 1, "Streamer": 1, "Lantern": 2}.get(String(m3.name), 0))
			elif id in ["gyuki", "kurama", "jubi"]:
				bm.set_shader_parameter("tilki", id != "gyuki")
				bm.set_shader_parameter("part", 2 if String(m3.name) in ["Eyes", "Eye"] else 0)
			bm.set_shader_parameter("stroke", 0.2)
			bm.set_shader_parameter("use_tint", true)
			bm.set_shader_parameter("tint", (sm as BaseMaterial3D).albedo_color)
			if (sm as BaseMaterial3D).albedo_texture != null:
				bm.set_shader_parameter("use_tex", true)
				bm.set_shader_parameter("tex", (sm as BaseMaterial3D).albedo_texture)
			if id in ["shukaku", "isobu", "son_goku", "kokuo", "saiken", "chomei", "gyuki", "kurama", "jubi"]:
				bm.set_shader_parameter("vcol", true)   # gölge / leke boyası köşe renginde
			m3.set_surface_override_material(si, bm)
	var sk: Skeleton3D = sks[0]
	load("res://scripts/actors/ayak_zemin.gd").tak(sk)   # ayaklar eğimde zemine basar
	var ap: AnimationPlayer = aps[0]
	for a in LOOPS:
		if ap.has_animation(a):
			ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL   # rig kendi karesinde ilerletir (kök kayması düzeltmesi aynı karede)
	ap.play("idle")
	r.bl_ap = ap
	r.bl_sk = sk
	var quad := QUAD.has(id)
	r.quadruped = quad
	r.upright = not quad
	# alev katmanı titremesi (biçim anahtarları flicker_a / flicker_b): rig karesinde sürülür
	for mi in inst.find_children("*", "MeshInstance3D", true, false):
		if (mi as MeshInstance3D).find_blend_shape_by_name("flicker_a") >= 0:
			r.set_meta("bl_flick", mi)
	var att := func(bn: String) -> Node3D:
		var b := BoneAttachment3D.new()
		b.bone_name = bn
		b.name = "k_" + bn
		sk.add_child(b)
		return b
	r.hips = att.call("hips")
	r.chest = att.call("chest")
	r.head = att.call("head")
	r.jaw = att.call("jaw")
	r.mouth = att.call("mouth")
	r.set_meta("head_top", att.call("head_top"))
	for sd in [["R", 1.0], ["L", -1.0]]:
		r.arms.append({"sh": att.call("upper_arm." + sd[0]), "el": att.call("forearm." + sd[0]), "hand": att.call("hand." + sd[0]), "side": sd[1]})
		r.legs.append({"hip": att.call("thigh." + sd[0]), "kn": att.call("shin." + sd[0]), "foot": att.call("foot." + sd[0]), "side": sd[1], "front": false, "slide": 1.0})
	# kuyruklar: tek kuyruk tail_01.. ; çok kuyruk tail_a_01.., tail_b_01.. (her kuyrukta en çok 12 halka, iliştirme 3'te bir)
	for pre in ["tail_", "tail_a_", "tail_b_", "tail_c_", "tail_d_", "tail_e_", "tail_f_", "tail_g_", "tail_h_", "tail_i_", "tail_j_"]:
		var segs := []
		for i in range(1, 13):
			var bn: String = pre + "%02d" % i
			if sk.find_bone(bn) >= 0 and (i % 3 == 1 or i == 12 or pre == "tail_"):
				segs.append(att.call(bn))
		if not segs.is_empty():
			r.tails.append(segs)
			r.tail_cfg.append({"yaw": 0.0, "pitch": 0.0, "amp": 0.0, "phase": 0.0, "style": "sand", "root": segs[0], "s_amp": 0.0, "s_yaw": 0.0})
	if true:
		# kutular kemiğin kendi noktasında (eksen bağımsız küp), gövde boyunca omurga kemikleri
		for bn in ["hips", "spine", "spine_01", "spine_02", "chest"]:
			if sk.find_bone(bn) >= 0:
				var nd: Node3D = r.hips if bn == "hips" else (r.chest if bn == "chest" else att.call(bn))
				r._collider(nd, Vector3.ZERO, Vector3.ONE * (70.0 if id == "jubi" else 32.0 if id in ["isobu", "shukaku", "son_goku", "kokuo", "saiken", "chomei"] else 20.0) * s)   # Isobu: top gibi iri gövde
		r._collider(r.head, Vector3.ZERO, Vector3(15.0, 15.0, 15.0) * s * (3.0 if id == "jubi" else 1.0))
		for a in r.arms:
			r._collider(a["el"], Vector3.ZERO, Vector3(7.0, 12.0, 7.0) * s * (2.3 if id == "jubi" else 1.0))
		for l in r.legs:
			r._collider(l["kn"], Vector3.ZERO, Vector3(7.0, 12.0, 7.0) * s * (2.3 if id == "jubi" else 1.0))
		for wp in [[r.head, Vector3(0, 4.0, 0)], [r.chest, Vector3(0, 8.0, 0)], [r.hips, Vector3(0, 8.0, 0)]]:
			r._weak(wp[0], wp[1])
			r.weak_points.back().scale = Vector3.ONE / s
		return
	# çarpışma: kutu konumu kemik uzayında (model metresi), boyu tasarım biriminde (= model metresi * s)
	r._collider(r.hips, Vector3(0, 6.0, 0), Vector3(26.0, 16.0, 22.0) * s)
	r._collider(r.chest, Vector3(0, 4.0, 0), Vector3(24.0, 12.0, 18.0) * s)
	r._collider(r.head, Vector3(0, 5.0, -1.0), Vector3(17.0, 13.0, 15.0) * s)
	for a in r.arms:
		r._collider(a["el"], Vector3(0, 5.0, 0), Vector3(6.0, 11.0, 6.0) * s)
	for l in r.legs:
		r._collider(l["kn"], Vector3(0, 3.0, 0), Vector3(7.0, 8.0, 7.0) * s)
	# mühür noktaları (yalnız canavar boyun eğince görünür); halkanın boyu eski modeldeki gibi kalsın
	for wp in [[r.head, Vector3(0, 9.0, -2.0)], [r.chest, Vector3(0, 6.0, -8.0)], [r.hips, Vector3(0, 2.0, 9.0)]]:
		r._weak(wp[0], wp[1])
		r.weak_points.back().scale = Vector3.ONE / s


# ------------------------------------------------------------------ canavarın kendi teknik efektleri (Blender, glb)
## Her teknik kendi glb'sinde (biçim anahtarı dizisi + kendi dokusu). Model metresinde üretildi: oyundaki ölçek s (insan = 1,
## dev canavar = boy/10) ile s * D / model boyu çarpılır; mul tekniğin oyundaki vuruş alanına uydurmak içindir.
const FX := {"shukaku": "res://assets/chars/bijuu/shukaku/fx/shukaku_%s.glb", "matatabi": "res://assets/chars/bijuu/matatabi/fx/matatabi_%s.glb",
	"isobu": "res://assets/chars/bijuu/isobu/fx/isobu_%s.glb",
	"son_goku": "res://assets/chars/bijuu/son_goku/fx/son_goku_%s.glb",
	"saiken": "res://assets/chars/bijuu/saiken/fx/saiken_%s.glb",
	"chomei": "res://assets/chars/bijuu/chomei/fx/chomei_%s.glb",
	"kokuo": "res://assets/chars/bijuu/kokuo/fx/kokuo_%s.glb",
	"gyuki": "res://assets/chars/bijuu/gyuki/fx/gyuki_%s.glb",
	"kurama": "res://assets/chars/bijuu/kurama/fx/kurama_%s.glb",
	"jubi": "res://assets/chars/bijuu/jubi/fx/jubi_%s.glb"}


static func fx_has(id: String, n: String) -> bool:
	return FX.has(id) and ResourceLoader.exists(String(FX[id]) % n) and OS.get_environment(id.to_upper() + "_BL") != "0"


## efektlerin üretildiği model boyu (model sonradan değişse de efekt kendi ölçüsünde kalır)
const FXH := {"kurama": 38.46, "gyuki": 47.47, "isobu": 33.0, "shukaku": 47.3, "matatabi": 40.14, "son_goku": 51.7, "kokuo": 42.4, "saiken": 43.6, "chomei": 44.44, "jubi": 70.0}


static func fx_k(id: String, s: float) -> float:
	return s * BeastRig.D / float(FXH.get(id, GLB.get(id, ["", 47.3])[1]))


## Efekti oynatır: at (dünya), fwd (tekniğin yönü; glb önü -Z), parent verilirse ona bağlı (mermi, ağız). Döngüsüzse sonunda silinir.
## hold > 0: o karede durur, hold_for sn sonra kalanını oynatır (kalkan gibi süreli teknikler).
static func fx(id: String, n: String, at: Vector3, fwd: Vector3, s: float, mul := 1.0, parent: Node3D = null, loop := false, speed := 1.0, hold := -1, hold_for := 0.0) -> Node3D:
	if not fx_has(id, n):
		return null
	var inst: Node3D = (load(String(FX[id]) % n) as PackedScene).instantiate()
	inst.name = "fx_" + n
	var tree := Engine.get_main_loop() as SceneTree
	if parent != null and is_instance_valid(parent):
		parent.add_child(inst)
	else:
		tree.current_scene.add_child(inst)
		inst.global_position = at
	var f := fwd.normalized() if fwd.length() > 0.001 else Vector3.FORWARD
	var up := Vector3.UP if absf(f.y) < 0.97 else Vector3.BACK
	var k := fx_k(id, s) * mul
	var pj: Node3D = parent if parent is Projectile else (parent.get_parent() if parent != null and parent.get_parent() is Projectile and parent.transform.basis.is_equal_approx(Basis.IDENTITY) else null)
	if pj != null:
		# mermi her karede kendini uçuş yönüne çevirir (önü -Z): efekt ona yerel olarak düz takılır. Eskiden dünya yönü ayrıca
		# verilip mermi de dönünce yön iki kez uygulanıyor, top izi / alevi yana sapıyordu (2026-12-18 kullanıcı: "yan yan gidiyor")
		if pj.is_inside_tree():   # mermiye ara düğümle (taşıyıcı kök) takılan efekt de aynı: yön yalnız mermiden
			pj.look_at(pj.global_position + f, up)
		inst.transform = Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * k), Vector3.ZERO)
	else:
		inst.global_basis = Basis.looking_at(f, up).scaled(Vector3.ONE * k)
	for mi in inst.find_children("*", "GeometryInstance3D", true, false):
		(mi as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if (n.begins_with("bijudama_") and n != "bijudama_blast") or n.begins_with("biju_rasenshuriken"):
		_ball_core(inst)
	var aps := inst.find_children("*", "AnimationPlayer", true, false)
	var life := 3.0
	var wi: WeakRef = weakref(inst)   # zamanlayıcılar düğümü değil zayıf başvuruyu tutar (mermiyle birlikte silinince hata yazmasın)
	if not aps.is_empty():
		var ap: AnimationPlayer = aps[0]
		var wa: WeakRef = weakref(ap)
		var names := ap.get_animation_list()
		if not names.is_empty():
			var an := ap.get_animation(names[0])
			an.loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
			ap.play(names[0])
			ap.speed_scale = speed
			life = an.length / maxf(0.05, speed) + 0.1
			if hold >= 0:
				var th := float(hold) / 30.0
				tree.create_timer(th / maxf(0.05, speed)).timeout.connect(func():
					var a1 = wa.get_ref()
					if a1:
						a1.pause())
				tree.create_timer(th / maxf(0.05, speed) + hold_for).timeout.connect(func():
					var a2 = wa.get_ref()
					if a2:
						a2.play())
				life += hold_for
	if not loop:
		tree.create_timer(life).timeout.connect(func():
			var i2 = wi.get_ref()
			if i2:
				i2.queue_free())
	return inst


## Bijūdama topunun çekirdeği: koyu mor-siyah girdaplı top, kenarında pembe-mor ışık (anime; glb dışa aktarımı kenar ışığını taşımıyor)
static var _core_sh: Shader = null
static func _ball_core(inst: Node3D) -> void:
	if _core_sh == null:
		_core_sh = Shader.new()
		_core_sh.code = Game.sh("""shader_type spatial;
render_mode unshaded, cull_back;
uniform sampler2D tex : source_color, hint_default_black;
uniform vec4 core : source_color = vec4(0.06, 0.015, 0.11, 1.0);
uniform vec4 rim : source_color = vec4(0.95, 0.35, 0.95, 1.0);
void fragment() {
	vec3 t = texture(tex, UV).rgb;
	vec3 gn = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	float f = pow(1.0 - abs(dot(gn, VIEW)), 3.0);
	vec3 swirl = core.rgb + t * vec3(0.16, 0.07, 0.22);
	ALBEDO = mix(swirl, rim.rgb * 1.5, f);
}""")
	for mi in inst.find_children("*", "MeshInstance3D", true, false):
		var m3 := mi as MeshInstance3D
		for si in m3.mesh.get_surface_count():
			var sm = m3.mesh.surface_get_material(si)
			if sm is BaseMaterial3D and String(sm.resource_name).ends_with("_core"):
				var cm := ShaderMaterial.new()
				cm.shader = _core_sh
				var tx: Texture2D = (sm as BaseMaterial3D).emission_texture if (sm as BaseMaterial3D).emission_texture else (sm as BaseMaterial3D).albedo_texture
				if tx:
					cm.set_shader_parameter("tex", tx)
				m3.set_surface_override_material(si, cm)
