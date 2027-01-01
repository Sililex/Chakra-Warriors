extends Node
## Kayıt silme: gerçek yuvalara dokunmaz (boş bir numara geçici dosyayla denenir); arayüz yalnız görüntülenir. Kayıt listesinin tam denemesi: dbg_kayit.gd
var main: Node


func _ready() -> void:
	await get_tree().process_frame
	var no: int = Game.Kayitlar.bos()   # hiçbir karakterin kullanmadığı numara
	var p = Game.save_path(no)
	var f = FileAccess.open(p, FileAccess.WRITE)
	f.store_string("{\"name\": \"Deneme\"}")
	f = null
	print("SLOTDEL once=", FileAccess.file_exists(p))
	Game.delete_slot(no)
	print("SLOTDEL sonra=", FileAccess.file_exists(p))
	main.to_main_menu()
	await get_tree().create_timer(1.0).timeout
	Menus.slot_select(main, false)
	await get_tree().create_timer(0.8).timeout
	await main.shot("k_yuvalar")
	Menus.settings(func(): Menus.main_menu(main))
	await get_tree().create_timer(0.8).timeout
	await main.shot("k_ayarlar")
	get_tree().quit()
