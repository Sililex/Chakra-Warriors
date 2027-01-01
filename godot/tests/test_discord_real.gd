extends Node
## Gerçek Discord: etkinlik kabul ediliyor mu (yanıt yazdırılır) + Ayarlar > Genel satırının görüntüsü
var main
func _ready() -> void:
	var d = load("res://scripts/core/discord_presence.gd").new()
	main.add_child(d)
	for i in 24:
		await get_tree().create_timer(0.5).timeout
		if d._sent != "":
			break
	print("DC gercek: ", d.status, " hat=", d._idx, " sent=", d._sent)
	d.set_process_mode(Node.PROCESS_MODE_DISABLED)   # yanıtı burada elle oku
	await get_tree().create_timer(2.0).timeout
	print("DC yanit: ", d._pipe.read().get_string_from_utf8().right(-8) if d._pipe else "hat kapali")
	Menus.settings(func(): pass)
	await get_tree().create_timer(1.0).timeout
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://../_tmp/dc_ayar.png"))
	d.queue_free()
	get_tree().quit()
