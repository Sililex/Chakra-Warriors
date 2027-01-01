extends RefCounted
## Kuchiyose: Kyōmei no Kōmori — oyunun kendi Otogakure çağrısı (tasarım: refs/summons_komori/kyomei_no_komori_tasarim.png).
## Model / hareket / efekt Blender'da (_tmp/assets/cagri/betik/komori*.py); teknikleri summon_bl.gd "oto_bat" altında.
## Çağrı mührü: bütün Kuchiyose'lerin eski mührü (KU.muhur), ses köyünün morunda parlar. Oyuncu ve yapay zekâ aynı yoldan çağırır.
const KU = preload("res://scripts/combat/fx/kuchi_fx.gd")
const DEF := {"name": "Kyōmei no Kōmori", "model": "oto_bat", "h": 3.2, "hp": 520.0, "role": "fighter", "dmg": 30.0, "speed": 16.0, "fly": true,
	"lines": ["Kulaklarım her şeyi duyar.", "Sesim mühürlerini dağıtır.", "Saklanan herkes yankıda belirir."]}


static func kuchiyose_kyomei_no_komori(pj: PathJutsu, c: Node3D, t: Node3D) -> void:
	pj.busy(c, 0.8)
	for s in c.get_tree().get_nodes_in_group("summons"):   # tek yarasa: eskisi döner
		if s.get("owner_f") == c and String(s.def.get("model", "")) == "oto_bat":
			s.dismiss()
	var fw: Vector3 = pj.fwd(c, t)
	var pos: Vector3 = pj.gp(c.global_position + fw * 4.0)
	pj.anim(c, "push", 1.4)
	KU.muhur(pj, pos, atan2(-fw.x, -fw.z), 3.0, 0.2, 1.4, Color(0.7, 0.3, 1.0))
	Sfx.play("summon", pos, 0.9)
	pj.after(0.35, func():
		if not pj.live(c):
			return
		var sm = Summon.new()
		sm.contract = ""
		sm.tier = 1
		sm.def = DEF.duplicate(true)
		sm.owner_f = c
		sm.team = c.team
		c.get_tree().current_scene.add_child(sm)
		sm.global_position = pos + Vector3.UP * 1.5
		sm.facing = c.facing if c.get("facing") != null else 0.0
		Sfx.play("poof", pos, 0.8)
		sm.say(DEF["lines"].pick_random(), 3.0)
		if pj.live(t):
			sm.tgt = t)
