#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera sprite sheets empaquetados + manifest JSON a partir de los MUGEN reales.
"""
import os, sys, json, glob
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract

ROOT = extract.ROOT
SPR = os.path.join(ROOT, 'sprites')
ASSETS = os.path.join(ROOT, 'assets', 'chars')

MAX_SIDE = 256      # lado maximo para sprites de personaje/efecto
SCREEN_SIDE = 256   # sprites gigantes (fondos) se reescalan a esto
MAX_ATTACKS = 14    # maximo de ataques por personaje
MAX_NATURAL = 280   # excluir sprites mas grandes (fondos/efectos fullscreen)
SHEET_WIDTH = 1024  # ancho de la hoja empaquetada

# Animaciones basicas estandar de MUGEN (numero de accion en el .air)
BASIC = {
    'idle': [0],
    'walk': [20],
    'run': [100],
    'jump_up': [41, 40],
    'jump_down': [45, 50],
    'guard': [120, 130],
    'hit': [5000, 5010],
}

# Personajes reales: slug -> config
CHAR_DEFS = {
    'goku_psk': dict(
        name='Goku PSK',
        sff=os.path.join(SPR, 'GokuPSK', '-', 'Goku.sff'),
        air=os.path.join(SPR, 'GokuPSK', '-', 'Goku.air'),
        cmd=os.path.join(SPR, 'GokuPSK', '-', 'Goku.cmd'),
        cns=glob.glob(os.path.join(SPR, 'GokuPSK', '-', '*.cns')),
    ),
    'goku_ui': dict(
        name='Goku UI',
        sff=os.path.join(SPR, 'GokuUI', '=', 'spr.sff'),
        air=os.path.join(SPR, 'GokuUI', '=', 'anim.air'),
        cmd=os.path.join(SPR, 'GokuUI', '=', 'cmd.cmd'),
        cns=[os.path.join(SPR, 'GokuUI', '=', 'main.cns')],
    ),
    'deadpool': dict(
        name='Deadpool',
        sff=os.path.join(SPR, 'Deadpool', 'MikelTemplate.sff'),
        air=os.path.join(SPR, 'Deadpool', 'MikelTemplate.air'),
        cmd=os.path.join(SPR, 'Deadpool', 'MikelTemplate.cmd'),
        cns=glob.glob(os.path.join(SPR, 'Deadpool', '*.cns')),
    ),
    'tatsumaki': dict(
        name='Tatsumaki',
        sff=os.path.join(SPR, 'Tatsumaki', '=', 'spr.sff'),
        air=os.path.join(SPR, 'Tatsumaki', '=', 'anim.air'),
        cmd=os.path.join(SPR, 'Tatsumaki', '=', 'cmd.cmd'),
        cns=[os.path.join(SPR, 'Tatsumaki', '=', 'main.cns')],
        max_side=150, sheet_width=2048,
    ),
    'yuji': dict(
        name='Yuji Itadori',
        sff=os.path.join(SPR, 'Yuji Itadori S1', 'Itadori.sff'),
        air=os.path.join(SPR, 'Yuji Itadori S1', 'Itadori.air'),
        cmd=os.path.join(SPR, 'Yuji Itadori S1', 'Itadori.cmd'),
        cns=[os.path.join(SPR, 'Yuji Itadori S1', 'Itadori.cns'),
             os.path.join(SPR, 'Yuji Itadori S1', 'Especiales.cns')],
    ),
    'sukuna': dict(
        name='Sukuna',
        sff=os.path.join(SPR, 'Yuji Itadori S1', 'Itadori.sff'),
        air=os.path.join(SPR, 'Yuji Itadori S1', 'Itadori.air'),
        cmd=os.path.join(SPR, 'Yuji Itadori S1', 'Itadori.cmd'),
        cns=[os.path.join(SPR, 'Yuji Itadori S1', 'Sukuna.cns')],
    ),
}

# Estados de utilidad/movimiento a excluir de los ataques
SKIP_NAMES = ('run', 'super jump', 'power charge', 'recovery', 'jump')
SKIP_STATES = {0, 20, 40, 41, 45, 50, 60, 61, 65, 70, 71, 72, 80, 100, 101,
               102, 120, 130, 131, 132, 140, 500, 730, 740, 5000, 5010, 5020}

def load_sff(path):
    data = open(path, 'rb').read()
    if data[:12] != b'ElecbyteSpr\x00':
        raise ValueError('no es SFF: %s' % path)
    if data[15] == 2:
        return extract.read_sff_v2(path), 'v2'
    return extract.read_sff_v1(path), 'v1'

def sprite_pixels(sff, ver, group, image):
    """Devuelve (pixels, w, h, ax, ay) para un sprite (group, image)."""
    for s in sff['sprites']:
        if s['group'] == group and s['item'] == image:
            # Resolver dimensiones (sprites enlazados tienen w/h = 0 en v1)
            target = s
            seen = set()
            while (target['w'] == 0 or target['h'] == 0) and target['index'] not in seen:
                seen.add(target['index'])
                nxt = target.get('prev', 0) if ver == 'v1' else target.get('linked', 0)
                if nxt == target['index'] or nxt >= len(sff['sprites']):
                    break
                target = sff['sprites'][nxt]
            w = target['w']; h = target['h']
            ax = s['ax']; ay = s['ay']
            if ver == 'v2':
                px = extract.decode_v2_sprite(sff, s)
            else:
                px = sff['_decode'](s['index'])
            if px is None:
                return None
            if w == 0 or h == 0:
                return None
            return px, w, h, ax, ay
    return None

def merge_cns_states(cns_files):
    merged = {}
    for f in cns_files:
        try:
            merged.update(extract.read_cns_states(f))
        except Exception:
            pass
    return merged

def clean_cmd_map(cmd_attacks):
    """Devuelve {state: dict(name, power, cmd)} y lista de nombres sobrantes."""
    mapping = {}
    for a in cmd_attacks:
        name = (a['name'] or '').strip()
        st = a['value']
        low = name.lower()
        if not name:
            continue
        if any(k in low for k in SKIP_NAMES):
            continue
        if st in SKIP_STATES:
            continue
        if st not in mapping:
            mapping[st] = dict(name=name, power=a.get('power', 0), cmd=a.get('cmd', ''))
    return mapping

def kind_of(state, power, damage):
    # El coste de poder del CMD manda si existe
    if power >= 2000:
        return 'super'
    if power > 0:
        return 'special'
    # Si no, usar el dano real del HitDef
    d = damage or 0
    if d >= 45:
        return 'super'
    if d >= 18:
        return 'special'
    return 'normal'

def build_char(slug, cfg, outdir):
    sff, ver = load_sff(cfg['sff'])
    air = extract.read_air(cfg['air'])
    cns = merge_cns_states(cfg['cns'])
    cmd_map = clean_cmd_map(extract.read_cmd(cfg['cmd']))

    # Resolver animaciones basicas
    basics = {}
    for slot, candidates in BASIC.items():
        for an in candidates:
            if an in air and air[an]:
                basics[slot] = air[an]
                break

    # Resolver ataques desde CNS (movetype=A) + nombres del CMD
    attacks = []
    for st in sorted(cns.keys()):
        info = cns[st]
        if info.get('movetype') != 'A':
            continue
        anim = info.get('anim')
        if anim is None or anim not in air or not air[anim]:
            continue
        frames = air[anim]
        cmd = cmd_map.get(st, {})
        name = cmd.get('name') or ('Ataque %d' % st)
        power = cmd.get('power', 0)
        cmdstr = cmd.get('cmd', '')
        kind = kind_of(st, power, info.get('damage'))
        attacks.append(dict(name=name, state=st, kind=kind, power=power,
                            cmd=cmdstr, damage=info.get('damage'), frames=frames))

    # Dedeuplicar nombres repetidos (variantes aereas/suelo)
    seen_names = set()
    deduped = []
    for a in attacks:
        if a['name'] in seen_names:
            continue
        seen_names.add(a['name'])
        deduped.append(a)
    attacks = deduped

    # Curar: priorizar ataques con mas frames reales (animacion rica)
    attacks.sort(key=lambda a: (len(a['frames']) == 0, -len(a['frames'])))
    attacks = attacks[:MAX_ATTACKS]

    # Garantizar variedad de tipos: redistribuir por rango de dano
    ranked = sorted(range(len(attacks)), key=lambda i: -(attacks[i].get('damage') or 0))
    n = len(attacks)
    for rank, idx in enumerate(ranked):
        frac = rank / max(1, n - 1)
        attacks[idx]['kind'] = 'super' if frac < 0.28 else ('special' if frac < 0.62 else 'normal')

    # Recolectar sprites unicos
    used = {}   # key "g,i" -> sprite info
    def use_frame(fr):
        key = '%d,%d' % (fr['g'], fr['i'])
        if key not in used:
            used[key] = dict(g=fr['g'], i=fr['i'])
    for slot, frames in basics.items():
        for fr in frames:
            use_frame(fr)
    for a in attacks:
        for fr in a['frames']:
            use_frame(fr)

    # Decodificar pixels y dimensiones (excluir fondos/efectos fullscreen)
    sprite_data = {}   # key -> dict(pixels,w,h,ax,ay)
    for key, info in used.items():
        g, i = info['g'], info['i']
        res = sprite_pixels(sff, ver, g, i)
        if res is None:
            continue
        px, w, h, ax, ay = res
        if w > MAX_NATURAL or h > MAX_NATURAL:
            continue
        sprite_data[key] = dict(pixels=px, w=w, h=h, ax=ax, ay=ay)

    # Determinar escala del personaje a partir del idle
    scale = 1.0
    if 'idle' in basics:
        for fr in basics['idle']:
            key = '%d,%d' % (fr['g'], fr['i'])
            if key in sprite_data:
                h = sprite_data[key]['h']
                if h > 0:
                    scale = 88.0 / h
                break

    # Re-empaquetar con reescalado y guardar
    max_side = cfg.get('max_side', MAX_SIDE)
    sheet_width = cfg.get('sheet_width', SHEET_WIDTH)
    pack = []
    for key, sd in sprite_data.items():
        w, h = sd['w'], sd['h']
        if w == 0 or h == 0:
            continue
        sc = 1.0
        if max(w, h) > max_side:
            # sprite grande: reescalar
            sc = max_side / max(w, h)
        px = sd['pixels']
        if sc != 1.0:
            im = extract.rgba_to_image(px, w, h)
            nw = max(1, int(w*sc)); nh = max(1, int(h*sc))
            im = im.resize((nw, nh), Image.NEAREST)
            px = list(im.getdata())
            w, h = nw, nh
        pack.append(dict(key=key, pixels=px, w=w, h=h, ax=int(sd['ax']*sc), ay=int(sd['ay']*sc)))

    sheet, packed = extract.pack_sprites(pack, pad=1, max_width=sheet_width)

    # Guardar sheet
    os.makedirs(outdir, exist_ok=True)
    sheet_path = os.path.join(outdir, slug + '.png')
    sheet.save(sheet_path, optimize=True)

    # Manifest
    sprites_manifest = {}
    for s in packed:
        sprites_manifest[s['key']] = dict(x=s['sx'], y=s['sy'], w=s['w'], h=s['h'],
                                          ax=s['ax'], ay=s['ay'])

    def frames_manifest(frames):
        out = []
        for fr in frames:
            key = '%d,%d' % (fr['g'], fr['i'])
            if key in sprites_manifest:
                out.append(dict(s=key, x=fr['x'], y=fr['y'], t=int(round(fr['t']*1000/60.0))))
        return out

    manifest = dict(
        slug=slug, name=cfg['name'], scale=round(scale, 4),
        sprites=sprites_manifest,
        basics={k: frames_manifest(v) for k, v in basics.items()},
        attacks=[dict(name=a['name'], kind=a['kind'], power=a['power'],
                      dmg=a.get('damage') or 0,
                      cmd=a['cmd'], frames=frames_manifest(a['frames']))
                 for a in attacks],
    )
    json_path = os.path.join(outdir, slug + '.json')
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False)

    print('%-10s sprites=%d attacks=%d basics=%s scale=%.3f sheet=%dx%d' % (
        slug, len(sprites_manifest), len(manifest['attacks']),
        list(manifest['basics'].keys()), scale, sheet.width, sheet.height))
    return manifest

if __name__ == '__main__':
    only = sys.argv[1:] if len(sys.argv) > 1 else list(CHAR_DEFS.keys())
    outdir = os.path.join(ASSETS)
    for slug in only:
        cfg = CHAR_DEFS.get(slug)
        if not cfg:
            print('desconocido:', slug)
            continue
        try:
            build_char(slug, cfg, outdir)
        except Exception as e:
            import traceback
            print('ERROR en %s: %s' % (slug, e))
            traceback.print_exc()
