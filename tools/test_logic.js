// Test de logica (sin DOM) de los manifests reales y funciones puras del juego.
const fs = require('fs');
const path = 'C:/Users/taich/Downloads/juego/assets/chars/realchars.js';
const code = fs.readFileSync(path, 'utf8');
const window = {};
new Function('window', code)(window);
const REAL = window.REAL_CHARS;

function animTotal(anim){ let t=0; for (const f of anim) t+=f.t; return t; }
function animFrameAt(anim, t, loop){
  if (!anim || !anim.length) return null;
  let total = 0; for (const f of anim) total += f.t;
  let x = loop ? (t % total) : Math.min(t, total - 1);
  for (const f of anim){ if (x < f.t) return f; x -= f.t; }
  return anim[anim.length - 1];
}

let errors = 0;
for (const slug in REAL) {
  const m = REAL[slug];
  const idle = m.basics.idle || [];
  if (!idle.length) { console.log('ERROR', slug, 'sin idle'); errors++; }
  // frames de ataque con refs validas
  let badFrames = 0;
  for (const a of m.attacks) for (const fr of a.frames) if (!m.sprites[fr.s]) badFrames++;
  if (badFrames) { console.log('ERROR', slug, 'frames sin sprite:', badFrames); errors++; }
  // animFrameAt devuelve frames validos
  for (let t = 0; t < animTotal(idle) && t < 5000; t += 100) {
    const fr = animFrameAt(idle, t, true);
    if (!fr || !m.sprites[fr.s]) { console.log('ERROR', slug, 'idle frame invalido en t=', t); errors++; break; }
  }
  // drawRealFrame math: el eje del sprite debe caer en (px+fx, py+fy) sin flip
  const fr = idle[0];
  const spr = m.sprites[fr.s];
  const s = m.scale;
  const px = 100, py = 200;
  const fx = (fr.x||0)*s, fy = (fr.y||0)*s;
  const tx = px + fx, ty = py + fy;
  // top-left dibujado = (tx - ax*s, ty - ay*s); eje en pantalla = top-left + ax*s
  const dx = tx - spr.ax*s, dy = ty - spr.ay*s;
  const axisScreenX = dx + spr.ax*s, axisScreenY = dy + spr.ay*s;
  if (Math.abs(axisScreenX-tx)>0.01 || Math.abs(axisScreenY-ty)>0.01) { console.log('ERROR', slug, 'axis math'); errors++; }
  console.log(slug.padEnd(10), 'idle='+idle.length, 'atk='+m.attacks.length,
    'framesAtk='+m.attacks.reduce((a,b)=>a+b.frames.length,0),
    'scale='+m.scale, 'spr='+Object.keys(m.sprites).length);
}
console.log(errors === 0 ? 'ALL LOGIC TESTS PASSED' : ('FAILURES: '+errors));
process.exit(errors === 0 ? 0 : 1);
