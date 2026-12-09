#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extractor de sprites y animaciones MUGEN (.sff / .air / .cmd / .cns).
Genera sprite sheets empaquetados + manifest JSON para el juego.
"""
import os, sys, json, struct, io, re
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ---------------------------------------------------------------------------
# Helpers de lectura little-endian
# ---------------------------------------------------------------------------
class R:
    def __init__(self, data):
        self.d = data; self.p = 0
    def u8(self):
        v = self.d[self.p]; self.p += 1; return v
    def s8(self):
        v = self.u8(); return v - 256 if v >= 128 else v
    def u16(self):
        v = struct.unpack_from('<H', self.d, self.p)[0]; self.p += 2; return v
    def s16(self):
        v = struct.unpack_from('<h', self.d, self.p)[0]; self.p += 2; return v
    def u32(self):
        v = struct.unpack_from('<I', self.d, self.p)[0]; self.p += 4; return v
    def s32(self):
        v = struct.unpack_from('<i', self.d, self.p)[0]; self.p += 4; return v
    def bytes(self, n):
        v = self.d[self.p:self.p+n]; self.p += n; return v
    def seek(self, n):
        self.p = n

# ---------------------------------------------------------------------------
# Decodificadores de compresion SFFv2
# ---------------------------------------------------------------------------
def decode_raw(data, w, h, coldepth):
    if coldepth == 1:
        return list(data[:w*h]), (w*h) <= len(data)
    n = {3: 3, 4: 4, 5: 2}.get(coldepth, 4)
    px = []
    for i in range(w*h):
        px.append(tuple(data[i*n:i*n+n]) if i*n+n <= len(data) else (0,0,0,255))
    return px, True

def decode_rle8(data, w, h):
    out = []
    p = 0; n = len(data)
    total = w*h
    while p < n and len(out) < total:
        b = data[p]; p += 1
        if (b & 0xC0) == 0x40:
            c = data[p]; p += 1
            run = b & 0x3F
            out.extend([c]*run)
        else:
            out.append(b)
    return out[:total], True

def decode_rle5(data, w, h):
    out = []
    p = 0; n = len(data)
    total = w*h
    while p < n and len(out) < total:
        packet = struct.unpack_from('<H', data, p)[0]; p += 2
        run = packet & 0xFF
        color = 0
        if packet & 0x8000:
            color = data[p]; p += 1
        out.extend([color]*run)
        dlen = (packet >> 8) & 0x7F
        for _ in range(dlen):
            if p >= n or len(out) >= total:
                break
            b = data[p]; p += 1
            color = b & 0x1F
            run = b >> 5
            out.extend([color]*run)
    return out[:total], True

def decode_lz5(data, w, h):
    """Port del algoritmo LZ5 de paintown/MUGEN."""
    total = w*h
    out = bytearray()
    n = len(data); i = 0
    recycled = 0
    lz5_short_count = 0
    while i < n and len(out) < total:
        control = data[i]; i += 1
        for bit in range(8):
            if i >= n or len(out) >= total:
                break
            if (control & (1 << bit)) == 0:
                # RLE
                b = data[i]
                if (b >> 5) == 0:
                    color = b & 31; i += 1
                    times = data[i] + 8; i += 1
                else:
                    color = b & 31
                    times = b >> 5
                    i += 1
                out.extend(bytes([color])*times)
            else:
                # LZ5
                if (data[i] & 63) != 0:
                    b1 = data[i]
                    recycled = ((recycled << 2) | (b1 >> 6)) & 0xFF
                    if lz5_short_count == 3:
                        lz5_short_count = 0
                        b2 = recycled
                        recycled = 0
                        i += 1
                    else:
                        b2 = data[i+1] if i+1 < n else 0
                        lz5_short_count += 1
                        i += 2
                    length = (b1 & 63) + 1
                    offset = b2 + 1
                else:
                    offset = (data[i] << 2) & 0xFF; i += 1
                    if i < n:
                        offset |= data[i]; i += 1
                    offset += 1
                    if i < n:
                        length = data[i] + 3; i += 1
                    else:
                        length = 0
                src = len(out) - offset
                for _ in range(length):
                    if src < 0 or len(out) >= total:
                        break
                    out.append(out[src]); src += 1
    return list(out[:total]), True

def decode_png(data):
    im = Image.open(io.BytesIO(data))
    if im.mode == 'P':
        # PNG8 indexado: el indice transparente (por defecto 0) no se dibuja
        indices = list(im.getdata())
        pal = im.getpalette() or []
        t = im.info.get('transparency')
        trans = t if isinstance(t, int) else 0
        rgba = []
        for i in range(256):
            r = pal[i*3] if i*3 < len(pal) else 0
            g = pal[i*3+1] if i*3+1 < len(pal) else 0
            b = pal[i*3+2] if i*3+2 < len(pal) else 0
            rgba.append((r, g, b, 0 if i == trans else 255))
        return [rgba[i] if i < 256 else (0, 0, 0, 0) for i in indices], True
    im = im.convert('RGBA')
    return list(im.getdata()), True

# ---------------------------------------------------------------------------
# Lectura de paleta (SFFv2)
# ---------------------------------------------------------------------------
def read_palette_v2(buf, palnode, ldata_offset):
    """Devuelve lista de colores RGBA."""
    off = ldata_offset + palnode['offset']
    ln = palnode['length']
    if ln == 0:
        return None  # linked, se resuelve externamente
    data = buf[off:off+ln]
    colors = palnode['colors']
    out = []
    for c in range(colors):
        r = data[c*4] if c*4 < len(data) else 0
        g = data[c*4+1] if c*4+1 < len(data) else 0
        b = data[c*4+2] if c*4+2 < len(data) else 0
        # En MUGEN el indice 0 de la paleta es SIEMPRE el color transparente
        out.append((r, g, b, 0 if c == 0 else 255))
    return out

# ---------------------------------------------------------------------------
# SFF v2.00 / v2.01
# ---------------------------------------------------------------------------
def read_sff_v2(path):
    data = open(path, 'rb').read()
    r = R(data)
    sig = r.bytes(12)
    if sig != b'ElecbyteSpr\x00':
        raise ValueError('Signature invalida: %r' % sig)
    verlo3 = r.u8(); verlo2 = r.u8(); verlo1 = r.u8(); verhi = r.u8()
    version = (verhi, verlo1, verlo2, verlo3)
    r.u32(); r.u32()  # reserved
    r.bytes(4)        # compat version
    r.u32(); r.u32()  # reserved
    suboffset = r.u32()      # sprite list offset
    total_images = r.u32()
    subpalette = r.u32()     # palette list offset
    total_palettes = r.u32()
    ldata_offset = r.u32()
    ldata_length = r.u32()
    tdata_offset = r.u32()
    tdata_length = r.u32()

    # Sprites
    sprites = []
    r.seek(suboffset)
    for idx in range(total_images):
        group = r.u16(); item = r.u16()
        w = r.u16(); h = r.u16()
        ax = r.s16(); ay = r.s16()
        linked = r.u16()
        fmt = r.u8(); coldepth = r.u8()
        data_offset = r.u32()
        data_length = r.u32()
        pal_index = r.u16()
        flags = r.u16()
        sprites.append(dict(group=group, item=item, w=w, h=h, ax=ax, ay=ay,
                            linked=linked, fmt=fmt, coldepth=coldepth,
                            data_offset=data_offset, data_length=data_length,
                            pal_index=pal_index, flags=flags, index=idx))

    # Paletas
    palettes = []
    r.seek(subpalette)
    for idx in range(total_palettes):
        g = r.u16(); it = r.u16()
        colors = r.u16(); linked = r.u16()
        offset = r.u32(); length = r.u32()
        palettes.append(dict(group=g, item=it, colors=colors, linked=linked,
                             offset=offset, length=length, index=idx))

    def resolve_palette(pi, seen=None):
        if seen is None:
            seen = set()
        if pi in seen or pi >= len(palettes):
            return None
        seen.add(pi)
        p = palettes[pi]
        if p['length'] == 0:
            return resolve_palette(p['linked'], seen)
        return read_palette_v2(data, p, ldata_offset)

    result = dict(version=version, sprites=sprites, palettes=palettes,
                  ldata_offset=ldata_offset, tdata_offset=tdata_offset,
                  _buf=data, _resolve=resolve_palette)
    return result

def _v2_indices(sff, spr, _seen=None):
    """Devuelve (indices, w, h) siguiendo la cadena de sprites enlazados,
    o ('rgb', pixels, w, h) si el sprite ya es color verdadero (24/32-bit)."""
    if _seen is None:
        _seen = set()
    if spr['index'] in _seen:
        return None
    _seen.add(spr['index'])
    if spr['data_length'] == 0 or spr['fmt'] == 1:
        if spr['linked'] != spr['index'] and spr['linked'] < len(sff['sprites']):
            return _v2_indices(sff, sff['sprites'][spr['linked']], _seen)
        return None
    fmt = spr['fmt']; w = spr['w']; h = spr['h']
    base = sff['tdata_offset'] if (spr['flags'] & 1) else sff['ldata_offset']
    off = base + spr['data_offset']
    ln = spr['data_length']
    raw = sff['_buf'][off+4: off+ln]
    if fmt == 0:
        px, ok = decode_raw(raw, w, h, spr['coldepth'])
        if spr['coldepth'] in (3, 4, 5):
            return ('rgb', list_to_rgba(px, spr['coldepth']), w, h)
        return (px, w, h)
    elif fmt == 2:
        px, _ = decode_rle8(raw, w, h)
        return (px, w, h)
    elif fmt == 3:
        px, _ = decode_rle5(raw, w, h)
        return (px, w, h)
    elif fmt == 4:
        px, _ = decode_lz5(raw, w, h)
        return (px, w, h)
    elif fmt == 10:
        # PNG8: extraer solo los indices; los colores estan en la paleta SFF
        im = Image.open(io.BytesIO(raw))
        px = list(im.getdata()) if im.mode == 'P' else list(im.convert('P').getdata())
        return (px, w, h)
    elif fmt in (11, 12):
        px, _ = decode_png(raw)
        return ('rgb', px, w, h)
    return None

def decode_v2_sprite(sff, spr, _seen=None):
    res = _v2_indices(sff, spr)
    if res is None:
        return None
    if res[0] == 'rgb':
        px, w, h = res[1], res[2], res[3]
        return px[:w*h]
    indices, w, h = res
    # OJO: usar la paleta del sprite ORIGINAL (spr), no la del padre enlazado
    pal = sff['_resolve'](spr['pal_index'])
    if pal is None:
        return None
    return [pal[i % len(pal)] if i < len(pal) else (0, 0, 0, 0) for i in indices][:w*h]

def list_to_rgba(px, coldepth):
    out = []
    if coldepth == 3:
        for c in px:
            if isinstance(c, tuple) and len(c) >= 3:
                out.append((c[0], c[1], c[2], 255))
            else:
                out.append((0,0,0,255))
    elif coldepth == 4:
        for c in px:
            if isinstance(c, tuple) and len(c) >= 4:
                out.append((c[0], c[1], c[2], c[3]))
            else:
                out.append((0,0,0,255))
    else:
        out = [(0,0,0,255)] * len(px)
    return out

# ---------------------------------------------------------------------------
# SFF v1.01 (PCX)
# ---------------------------------------------------------------------------
def decode_pcx_pixels(data, w, h, bpl):
    """Decodifica los pixels RLE de un PCX 8-bit."""
    out = []
    p = 128
    n = len(data)
    total = bpl * h
    while p < n and len(out) < total:
        b = data[p]; p += 1
        if (b & 0xC0) == 0xC0:
            cnt = b & 0x3F
            if p < n:
                val = data[p]; p += 1
                out.extend([val]*cnt)
            else:
                break
        else:
            out.append(b)
    return out[:total]

def read_sff_v1(path):
    data = open(path, 'rb').read()
    r = R(data)
    sig = r.bytes(12)
    if sig != b'ElecbyteSpr\x00':
        raise ValueError('Signature invalida: %r' % sig)
    verhi = r.u8(); verlo = r.u8(); verlo2 = r.u8(); verlo3 = r.u8()
    nb_groups = r.u32()
    nb_imgs = r.u32()
    sub_offset = r.u32()
    sub_size = r.u32()
    palette_type = r.u8()

    sprites = []
    pos = sub_offset
    for idx in range(nb_imgs):
        r.seek(pos)
        next_offset = r.u32()
        length = r.u32()
        xcoord = r.s16(); ycoord = r.s16()
        group = r.u16(); img = r.u16()
        prev = r.u16()
        same_pal = r.u8()
        pcx_start = pos + sub_size
        # parsear dimensiones del PCX (header 128 bytes)
        w = h = 0
        if length >= 128 and pcx_start + 128 <= len(data):
            hdr = data[pcx_start:pcx_start+128]
            xmin = struct.unpack_from('<H', hdr, 4)[0]
            ymin = struct.unpack_from('<H', hdr, 6)[0]
            xmax = struct.unpack_from('<H', hdr, 8)[0]
            ymax = struct.unpack_from('<H', hdr, 10)[0]
            w = xmax - xmin + 1
            h = ymax - ymin + 1
        sprites.append(dict(group=group, item=img, ax=xcoord, ay=ycoord,
                            same_pal=same_pal, prev=prev, length=length,
                            pcx_start=pcx_start, index=idx, w=w, h=h))
        pos = next_offset
        if pos == 0:
            break

    # Cache de paletas por indice de sprite (para same_pal / linked)
    palette_cache = {}

    def get_palette(idx, seen=None):
        if seen is None:
            seen = set()
        if idx in palette_cache:
            return palette_cache[idx]
        if idx in seen or idx >= len(sprites):
            return None
        seen.add(idx)
        spr = sprites[idx]
        if spr['length'] == 0:
            return get_palette(spr['prev'], seen)
        pcx = data[spr['pcx_start']: spr['pcx_start'] + spr['length']]
        if len(pcx) < 128:
            return None
        # La paleta (si existe) son los ultimos 769 bytes: [0x0C] + 768 RGB
        palette = None
        if len(pcx) >= 769 and pcx[-769] == 0x0C:
            paldata = pcx[-768:]
            palette = []
            for c in range(256):
                r_ = paldata[c*3]; g_ = paldata[c*3+1]; b_ = paldata[c*3+2]
                # En MUGEN el indice 0 es el color transparente
                palette.append((r_, g_, b_, 0 if c == 0 else 255))
        if palette is None and spr['same_pal'] != 0:
            # usar paleta del sprite previo en el archivo
            palette = get_palette(idx - 1, seen) if idx > 0 else None
        if palette is not None:
            palette_cache[idx] = palette
        return palette

    def decode(idx, seen=None):
        if seen is None:
            seen = set()
        if idx in seen or idx >= len(sprites):
            return None
        seen.add(idx)
        spr = sprites[idx]
        if spr['length'] == 0:
            return decode(spr['prev'], seen)
        pcx = data[spr['pcx_start']: spr['pcx_start'] + spr['length']]
        if len(pcx) < 128:
            return None
        xmin = struct.unpack_from('<H', pcx, 4)[0]
        ymin = struct.unpack_from('<H', pcx, 6)[0]
        xmax = struct.unpack_from('<H', pcx, 8)[0]
        ymax = struct.unpack_from('<H', pcx, 10)[0]
        bpl = struct.unpack_from('<H', pcx, 66)[0]
        w = xmax - xmin + 1
        h = ymax - ymin + 1
        if w <= 0 or h <= 0 or w > 4096 or h > 4096:
            return None
        pixels = decode_pcx_pixels(pcx, w, h, bpl)
        palette = get_palette(idx, set())
        if palette is None:
            return None
        out = []
        for y in range(h):
            row = pixels[y*bpl: y*bpl + w]
            for i in row:
                out.append(palette[i % len(palette)] if i < len(palette) else (0,0,0,0))
        return out

    return dict(version=(verhi, verlo, verlo2, verlo3), sprites=sprites, _buf=data, _decode=decode)

# ---------------------------------------------------------------------------
# AIR (texto)
# ---------------------------------------------------------------------------
def read_air(path):
    txt = open(path, 'rb').read().decode('latin-1', errors='replace')
    lines = txt.splitlines()
    anims = {}
    cur = None
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith(';') or line.startswith('#'):
            continue
        low = line.lower()
        if line.startswith('['):
            # [Begin Action N]
            body = line.strip('[]')
            if body.lower().startswith('begin action'):
                try:
                    cur = int(body.lower().split('action')[1].strip())
                except Exception:
                    cur = None
                anims.setdefault(cur, [])
            continue
        if low.startswith('clsn') or low.startswith('loopstart') or low.startswith('looptime') or low.startswith('loop'):
            continue
        if cur is None:
            continue
        parts = [x.strip() for x in line.split(',')]
        # frame: group, image, x, y, time[, flip...]
        if len(parts) >= 5:
            try:
                g = int(parts[0]); im = int(parts[1])
                x = int(parts[2]); y = int(parts[3]); t = int(parts[4])
                anims[cur].append(dict(g=g, i=im, x=x, y=y, t=max(1, t)))
            except ValueError:
                pass
    return anims

# ---------------------------------------------------------------------------
# CMD (lista de ataques)
# ---------------------------------------------------------------------------
def read_cmd(path):
    txt = open(path, 'rb').read().decode('latin-1', errors='replace')
    lines = txt.splitlines()
    attacks = []
    cur_name = None
    cur_value = None
    cur_power = 0
    cur_trigger = ''
    def flush():
        nonlocal cur_name, cur_value, cur_power, cur_trigger
        if cur_name and cur_value is not None:
            attacks.append(dict(name=cur_name, value=cur_value, power=cur_power,
                                cmd=cur_trigger))
        cur_name = None; cur_value = None; cur_power = 0; cur_trigger = ''
    for raw in lines:
        line = raw.strip()
        if line.startswith('[State') or line.startswith('[state'):
            flush()
            # [State -1, Name]
            m = line.split(',', 1)
            if len(m) > 1:
                cur_name = m[1].rstrip(']').strip()
            else:
                cur_name = ''
            continue
        low = line.lower()
        if 'type' in low and 'changestate' in low:
            continue
        if low.startswith('value'):
            try:
                cur_value = int(low.split('=')[1].strip().split()[0])
            except Exception:
                pass
        elif low.startswith('triggerall') or low.startswith('trigger1') or low.startswith('trigger2'):
            if 'power' in low:
                m = low.split('power')
                if '>=' in m[-1]:
                    try:
                        cur_power = int(m[-1].split('>=')[1].strip().split()[0])
                    except Exception:
                        pass
            if 'command' in low:
                try:
                    cur_trigger = low.split('command')[1].split('=')[1].strip().strip('"')
                except Exception:
                    pass
    flush()
    return attacks

# ---------------------------------------------------------------------------
# CNS (stateno -> anim)
# ---------------------------------------------------------------------------
def read_cns_states(path):
    """Devuelve {stateno: dict(movetype, anim, damage)} para cada Statedef."""
    txt = open(path, 'rb').read().decode('latin-1', errors='replace')
    blocks = re.split(r'(?i)\[\s*statedef\s*', txt)
    result = {}
    for b in blocks[1:]:
        m = re.match(r'\s*(-?\d+)\s*\]', b)
        if not m:
            continue
        st = int(m.group(1))
        body = b
        # movetype
        mt = None
        mm = re.search(r'(?im)^\s*movetype\s*=\s*([AIH])\s*$', body)
        if mm:
            mt = mm.group(1).upper()
        # anim (en el header del statedef, antes del primer [state)
        anim = None
        header = re.split(r'(?i)^\s*\[state\s', body, maxsplit=1)[0]
        am = re.search(r'(?im)^\s*anim\s*=\s*(-?\d+)', header)
        if am:
            anim = int(am.group(1))
        elif re.search(r'(?im)^\s*anim\s*=\s*stateno\s*$', header):
            anim = st
        # damage del primer HitDef
        damage = None
        dm = re.search(r'(?im)^\s*damage\s*=\s*(-?\d+)\s*,', body)
        if dm:
            damage = int(dm.group(1))
        result[st] = dict(movetype=mt, anim=anim, damage=damage)
    return result

# ---------------------------------------------------------------------------
# Utilidad de imagen
# ---------------------------------------------------------------------------
def rgba_to_image(pixels, w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    im.putdata(pixels)
    return im

def bbox_of(pixels, w, h):
    """Bounding box de pixels no transparentes."""
    minx, miny, maxx, maxy = w, h, -1, -1
    for y in range(h):
        for x in range(w):
            p = pixels[y*w + x]
            if p[3] > 0:
                if x < minx: minx = x
                if x > maxx: maxx = x
                if y < miny: miny = y
                if y > maxy: maxy = y
    if maxx < minx:
        return (0, 0, w, h)
    return (minx, miny, maxx+1, maxy+1)

def pack_sprites(sprite_pngs, pad=1, max_width=512):
    """Empaqueta sprites (dict con 'pixels','w','h') en una hoja por filas."""
    items = sorted(sprite_pngs, key=lambda s: s['h'], reverse=True)
    rows = []  # cada fila: {y, x, h}
    sheet_w = 0
    for s in items:
        placed = False
        for row in rows:
            if row['x'] + s['w'] + pad <= max_width and row['h'] >= s['h']:
                s['sx'] = row['x']; s['sy'] = row['y']
                row['x'] += s['w'] + pad
                placed = True
                break
        if not placed:
            y = sum(r['h'] + pad for r in rows)
            s['sx'] = 0; s['sy'] = y
            rows.append(dict(x=s['w'] + pad, y=y, h=s['h']))
        sheet_w = max(sheet_w, s['sx'] + s['w'])
    sheet_h = sum(r['h'] + pad for r in rows)
    sheet = Image.new('RGBA', (max(sheet_w, 1), max(sheet_h, 1)), (0, 0, 0, 0))
    for s in items:
        im = rgba_to_image(s['pixels'], s['w'], s['h'])
        sheet.paste(im, (s['sx'], s['sy']), im)
    return sheet, items


# ---------------------------------------------------------------------------
# MAIN de prueba
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--sff', help='archivo .sff')
    ap.add_argument('--air', help='archivo .air')
    ap.add_argument('--cmd', help='archivo .cmd')
    ap.add_argument('--out', default=os.path.join(ROOT, 'assets', 'test'), help='salida')
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    if args.sff:
        data = open(args.sff, 'rb').read()
        if data[:12] == b'ElecbyteSpr\x00':
            ver = data[15]
            if ver == 2:
                sff = read_sff_v2(args.sff)
                print('SFFv2', sff['version'], 'sprites=%d palettes=%d' % (len(sff['sprites']), len(sff['palettes'])))
                # distribucion de formatos
                from collections import Counter
                fmts = Counter(s['fmt'] for s in sff['sprites'])
                print('Formatos:', dict(fmts))
                # decodificar algunos y guardar
                saved = 0
                for s in sff['sprites'][:20]:
                    px = decode_v2_sprite(sff, s)
                    if px:
                        im = rgba_to_image(px, s['w'], s['h'])
                        im.save(os.path.join(args.out, 's%05d_g%d_i%d.png' % (s['index'], s['group'], s['item'])))
                        saved += 1
                print('Guardados', saved, 'sprites de muestra')
            else:
                sff = read_sff_v1(args.sff)
                print('SFFv1', sff['version'], 'sprites=%d' % len(sff['sprites']))
                saved = 0
                for s in sff['sprites'][:20]:
                    px = sff['_decode'](s['index'])
                    if px:
                        im = rgba_to_image(px, s['w'], s['h']) if hasattr(s, 'w') else None
                        # v1 no guarda w/h en sprite; se deduce del PCX
                print('v1 ok (ver detalle)')
    if args.air:
        anims = read_air(args.air)
        print('AIR acciones:', len(anims))
        ks = sorted(anims.keys())[:10]
        for k in ks:
            print('  accion', k, '->', len(anims[k]), 'frames')
    if args.cmd:
        atks = read_cmd(args.cmd)
        print('CMD ataques:', len(atks))
        for a in atks:
            print('  ', a['name'], '-> state', a['value'], 'power', a['power'], 'cmd', a['cmd'])
