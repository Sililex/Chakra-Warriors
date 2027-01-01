import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, traceback
bpy.ops.wm.read_factory_settings(use_empty=True)
import gorev as N, mekan, gesya
N.S.malzemeler(); T = 0; k = 0
src = open(gesya.__file__, encoding='utf8').read()
for ad in N.MODEL:
    if ad not in gesya.BU: continue
    try: o = N.kur(ad); T += o['ucgen']; k += 1; o['ucgen'] > 6000 and print('CIKTI COK', ad, o['ucgen'])
    except Exception as e: q = traceback.extract_tb(e.__traceback__); print('CIKTI HATA', ad, repr(e)[:120], [(f.name, f.lineno) for f in q][-3:])
print('CIKTI toplam', k, T)
