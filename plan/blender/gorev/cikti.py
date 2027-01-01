"""blender -b --python cikti.py -> godot/assets/world_bl/gorev/gv_*.glb (malzeme basina tek parca + <ad>-colonly)"""
import sys, os, re; U = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, U)
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import gorev as N, mekan, gesya; S = N.S
src = open('D:/Naruto 3D Game/plan/blender/yilan_ini/cikti.py', encoding='utf8').read(); src = src[src.index('KOK ='):src.rindex('\nyaz(')].replace('yilan_ini', 'gorev').replace("'siginak/'", "'gorev/'"); S.malzemeler(); exec(src)
YOK = {'gv_cekic', 'gv_tomruk', 'gv_tahta', 'gv_atis_cizgi', 'gv_zula_kapak', 'gv_kafes_kapi', 'gv_kilit', 'gv_kacak_paket', 'gv_pirinc_cuval', 'gv_yapi_0', 'gv_yapi_1', 'gv_yapi_2', 'gv_yapi_3', 'gv_bariyer_kol', 'gv_ates_tasi', 'gv_yapi_temel'}   # katisiz
secili = os.environ.get('GV', '').split()
for ad in N.MODEL:
    if ad == 'gv_calilik': continue   # oyunda dunyanin kendi calisi kullaniliyor
    if not secili or ad in secili or (secili == ["ESYA"] and ad in gesya.BU): yaz(ad, [(N.kur(ad), 'govde')] + ([(N.kur(ad, True), 'kaba-colonly')] if ad not in YOK and (ad not in gesya.BU or ad in gesya.KATILI) else []))
print('CIKTI_OK')
