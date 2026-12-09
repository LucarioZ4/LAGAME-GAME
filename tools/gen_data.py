#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera un archivo JS con los manifests inline y las rutas relativas a los PNG.
"""
import os, json, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARS_DIR = os.path.join(ROOT, 'assets', 'chars')

def main():
    out = []
    out.append('/* Generado automaticamente por tools/gen_data.py - manifests MUGEN reales */')
    out.append('window.REAL_CHARS = {')
    for f in sorted(os.listdir(CHARS_DIR)):
        if not f.endswith('.json'):
            continue
        slug = f[:-5]
        with open(os.path.join(CHARS_DIR, f), encoding='utf-8') as fh:
            manifest = json.load(fh)
        manifest['sheet'] = '../assets/chars/' + slug + '.png'
        js = json.dumps(manifest, ensure_ascii=False, separators=(',', ':'))
        out.append('"%s": %s,' % (slug, js))
    out.append('};')
    dst = os.path.join(CHARS_DIR, 'realchars.js')
    with open(dst, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(out) + '\n')
    print('Generado', dst, os.path.getsize(dst), 'bytes')

if __name__ == '__main__':
    main()
