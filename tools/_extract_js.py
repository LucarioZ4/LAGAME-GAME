import re
html = open(r'C:\Users\taich\Downloads\juego\parte\Banda Multiverso.html', encoding='utf-8').read()
scripts = re.findall(r'<script>(.*?)</script>', html, re.S)
print('inline scripts found:', len(scripts))
big = max(scripts, key=len)
open(r'C:\Users\taich\Downloads\juego\assets\_check.js', 'w', encoding='utf-8').write(big)
print('extracted', len(big), 'chars')
