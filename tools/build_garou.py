#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Construye el manifest de Garou a partir de los frames PNG extraidos en sprites/garou.
Usa celdas uniformes con alineacion abajo-centro para evitar hojas gigantes.
"""
import os, sys, json, glob
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract

ROOT = extract.ROOT
GAROU = os.path.join(ROOT, 'sprites', 'garou')
OUT = os.path.join(ROOT, 'assets', 'chars')

CELL = 220           # tamano de celda uniforme
TARGET_IDLE = 88.0   # altura objetivo del idle en el juego

BASIC_DIRS = [
    ('stand', 'idle'),
    ('walk', 'walk'),
    ('run', 'run'),
    ('guard', 'guard'),
    ('damage', 'hit'),
]
# carpeta -> (nombre ataque, tipo, dano)
ATK_DIRS = [
    ('atacks', 'Puño de Agua que Fluye', 'normal', 9),
    ('barrage', 'Ráfaga del Cazador', 'special', 15),
    ('super atack', 'Puño Destructor de Rocas', 'super', 28),
]

def raw_frames(folder):
    p = os.path.join(GAROU, folder)
    if not os.path.isdir(p):
        return []
    out = []
    for f in sorted(glob.glob(os.path.join(p, '*.png'))):
        im = Image.open(f).convert('RGBA')
        bb = im.getbbox()
        if not bb:
            continue
        im = im.crop(bb)
        out.append((os.path.basename(f), im, im.size[0], im.size[1]))
    return out

def main():
    # determinar escala por el idle
    stand = raw_frames('stand')
    idle_h = max((fw[3] for fw in stand), default=100) if False else (max((f[3] for f in stand), default=100))
    scale = (TARGET_IDLE / idle_h) if idle_h else 1.0

    basics = {}
    jump = raw_frames('jump')
    if jump:
        mid = len(jump) // 2 or 1
        basics['jump_up'] = jump[:mid]
        basics['jump_down'] = jump[mid:]
    for folder, slot in BASIC_DIRS:
        fr = raw_frames(folder)
        if fr:
            basics[slot] = fr

    attacks = []
    for folder, name, kind, dmg in ATK_DIRS:
        fr = raw_frames(folder)
        if fr:
            attacks.append(dict(name=name, kind=kind, dmg=dmg, frames=fr))

    # recolectar sprites unicos -> celda uniforme
    used = {}
    def cell_for(rec):
        key = rec[0]
        if key in used:
            return key
        _, im, w, h = rec
        # escalar por scale, con tope de celda
        sc = scale
        if max(w, h) * sc > CELL - 2:
            sc = (CELL - 2) / max(w, h)
        nw = max(1, int(round(w * sc)))
        nh = max(1, int(round(h * sc)))
        im2 = im.resize((nw, nh), Image.NEAREST)
        cell = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
        cx = (CELL - nw) // 2
        cy = CELL - nh
        cell.paste(im2, (cx, cy), im2)
        used[key] = dict(key=key, pixels=list(cell.getdata()), w=CELL, h=CELL,
                         ax=CELL // 2, ay=CELL)
        return key

    for frames in basics.values():
        for rec in frames:
            cell_for(rec)
    for a in attacks:
        for rec in a['frames']:
            cell_for(rec)

    sheet, packed = extract.pack_sprites(list(used.values()), pad=1, max_width=1024)
    os.makedirs(OUT, exist_ok=True)
    sheet.save(os.path.join(OUT, 'garou.png'), optimize=True)

    sm = {}
    for s in packed:
        sm[s['key']] = dict(x=s['sx'], y=s['sy'], w=s['w'], h=s['h'], ax=s['ax'], ay=s['ay'])

    def fm(frames):
        return [dict(s=os.path.basename(f[0]), x=0, y=0, t=70) for f in frames if os.path.basename(f[0]) in sm]

    manifest = dict(
        slug='garou', name='Garou', scale=1.0,
        sprites=sm,
        basics={k: fm(v) for k, v in basics.items()},
        attacks=[dict(name=a['name'], kind=a['kind'], power=0, dmg=a['dmg'],
                      cmd='', frames=fm(a['frames'])) for a in attacks],
    )
    with open(os.path.join(OUT, 'garou.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False)
    print('garou sprites=%d attacks=%d basics=%s sheet=%dx%d' % (
        len(sm), len(manifest['attacks']), list(manifest['basics'].keys()), sheet.width, sheet.height))

if __name__ == '__main__':
    main()
