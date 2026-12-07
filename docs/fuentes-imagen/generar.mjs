// Genera recursos/og-IDIOMA.png a partir de og.svg y textos/IDIOMA.json. Necesita Playwright global.
//   node docs/fuentes-imagen/generar.mjs
import { createRequire } from 'module'; import { execSync } from 'child_process'; import fs from 'fs'; import path from 'path';
const { chromium } = createRequire(execSync('npm root -g').toString().trim() + '/')('playwright');
const raiz = path.resolve(import.meta.dirname, '../..') + '/';
const fuente = fs.readFileSync(raiz + 'recursos/fuentes/nunito-wght-normal.woff2').toString('base64');
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1200, height: 630 } });
for (const idioma of ['es', 'ca', 'gl', 'eu', 'en']) {
  const t = JSON.parse(fs.readFileSync(raiz + `textos/${idioma}.json`, 'utf8')), es = JSON.parse(fs.readFileSync(raiz + 'textos/es.json', 'utf8'));
  let svg = fs.readFileSync(raiz + 'docs/fuentes-imagen/og.svg', 'utf8');
  for (const [a, c] of [[es.nombre, t.nombre], [es.og_lema, t.og_lema], ...es.og_capas.map((x, i) => [x, t.og_capas[i]])]) svg = svg.replace(`>${a}<`, `>${c}<`);
  await p.setContent(`<style>@font-face{font-family:Nunito;src:url(data:font/woff2;base64,${fuente});font-weight:200 1000}body{margin:0}svg{display:block}</style>` + svg);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.screenshot({ path: raiz + `recursos/og-${idioma}.png` });
}
await b.close();
