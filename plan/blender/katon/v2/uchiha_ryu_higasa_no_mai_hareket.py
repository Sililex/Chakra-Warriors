# uchiha_ryu_higasa_no_mai: atış hareketi 60 kare/sn (kural 27). Anahtarlar yapan.py'deki onaylı koreografiyle aynı; zamanlama (pre / post) değişmedi.
import sys
sys.path.insert(0, "D:/Naruto 3D Game/plan/blender/katon")
import yapan
yapan.FPS60["uchiha_ryu_higasa_no_mai"] = 60
sys.argv = [sys.argv[0], "--", "uchiha_ryu_higasa_no_mai"]
yapan.main()
