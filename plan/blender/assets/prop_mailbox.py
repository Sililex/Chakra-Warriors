"""Silindir posta kutusu (Japon "maru posuto" tarzı, kırmızı): beton kaide üstünde dökme gövde, önde ağızlıklı mektup
yarığı (iç kapaklı), yanında kilitli toplama kapısı (menteşe + kilit), şapka (kenarlı kubbe), saat levhası.
Konoha sokak ayrıntısı: köy postası (görev / mektup sahneleri). Orijin = kaide altı. Çarpışma: gövde (-col).
Mantık: mektup yarıktan girer -> gövde içine düşer -> postacı yandaki kilitli kapıdan alır; kutu kaideye cıvatalı.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import asset_kit as K
import _prop_anim as A

NAME = "mailbox"
K.reset()
root = K.root(NAME)
m_red = K.mat("M_paint_red", (0.80, 0.12, 0.10), rough=0.35)
m_dark = K.mat("M_metal_dark", (0.22, 0.22, 0.24), rough=0.5, metal=0.6)
m_conc = K.mat("M_concrete", (0.70, 0.68, 0.63))
m_white = K.mat("M_enamel_white", (0.92, 0.92, 0.88), rough=0.35)
m_brass = K.mat("M_brass", (0.75, 0.62, 0.30), rough=0.3, metal=0.9)

K.box(root, "plinth", (0, 0, 0.1), (0.5, 0.5, 0.2), m_conc, col=True)
for sx in (-1, 1):
    for sy in (-1, 1):
        K.cyl(root, "bolt%d%d" % (sx, sy), (sx * 0.19, sy * 0.19, 0.205), 0.015, 0.02, m_dark, segs=6)
A.lathe(root, "foot", [(0.24, 0.2), (0.24, 0.26), (0.2, 0.3), (0.0, 0.3)], m_red, segs=20)
K.cyl(root, "body", (0, 0, 0.82), 0.19, 1.04, m_red, segs=22, col=True)
A.lathe(root, "hat", [(0.24, 1.34), (0.25, 1.37), (0.2, 1.42), (0.1, 1.47), (0.0, 1.48)], m_red, segs=22)
A.lathe(root, "band", [(0.195, 1.12), (0.195, 1.16)], m_dark, segs=22, cap=False)
# mektup yarığı (önde -Y): ağız çerçevesi + koyu iç + üstte yağmur siperi
K.box(root, "slot_frame", (0, -0.19, 1.2), (0.2, 0.03, 0.08), m_red)
K.box(root, "slot", (0, -0.205, 1.2), (0.16, 0.012, 0.025), m_dark)
K.box(root, "slot_hood", (0, -0.215, 1.25), (0.22, 0.05, 0.015), m_red, rot=(0.25, 0, 0))
K.box(root, "label", (0, -0.192, 1.05), (0.14, 0.006, 0.08), m_white)       # toplama saatleri levhası
# toplama kapısı (yanda +X): kapı paneli + menteşeler + kilit
K.box(root, "door", (0.185, 0, 0.62), (0.02, 0.2, 0.36), m_red)
for z in (0.5, 0.74):
    K.cyl(root, "hinge%d" % int(z * 100), (0.19, -0.105, z), 0.012, 0.06, m_dark, segs=6)
K.cyl(root, "lock", (0.2, 0.07, 0.62), 0.02, 0.02, m_brass, segs=8, axis='X')
K.bevel_all(0.005)
K.finish(root, NAME)
