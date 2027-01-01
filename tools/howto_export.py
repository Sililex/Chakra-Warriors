"""Trello panosunu oyunun 'Nasıl Yapılır' sekmesine alır (YALNIZ OKUR, panoya yazmaz).
Liste ve kartlar sırasıyla data/howto/board_en.json'a; hem ana ağaca hem hotfix ağacına (D:/cw_hotfix) yazılır.
Türkçesi: data/howto/board_tr.json (elle çevrilir; yoksa oyun İngilizcesini gösterir).
python tools/howto_export.py"""
import json, os, urllib.parse, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
env = dict(l.strip().split('=', 1) for l in open(os.path.join(ROOT, '_tmp', 'trello.env'), encoding='utf-8') if '=' in l)
q = urllib.parse.urlencode(dict(key=env['TRELLO_KEY'], token=env['TRELLO_TOKEN'], cards='open', card_fields='name,desc,pos', fields='name,pos', filter='open'))
with urllib.request.urlopen('https://api.trello.com/1/boards/UQ6NxrhU/lists?' + q, timeout=60) as r:
    L = json.loads(r.read().decode())
board = [{'list': l['name'], 'cards': [{'t': c['name'], 'd': c['desc']} for c in sorted(l.get('cards', []), key=lambda c: c['pos'])]}
         for l in sorted(L, key=lambda x: x['pos'])]
for tree in (os.path.join(ROOT, 'godot'), 'D:/cw_hotfix/godot'):
    if os.path.isdir(tree):
        os.makedirs(os.path.join(tree, 'data', 'howto'), exist_ok=True)
        json.dump(board, open(os.path.join(tree, 'data', 'howto', 'board_en.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(board), 'liste', sum(len(b['cards']) for b in board), 'kart')
