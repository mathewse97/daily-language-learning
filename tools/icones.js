// Regera os ícones "any" do PWA (icon-192.png e icon-512.png) a partir de docs/favicon.svg.
// São só o símbolo (φ branco com a sombra longa), sem o círculo: no Android a tela de abertura
// põe esse ícone no centro, sobre `background_color`, e o fundo azul passa a ser o da própria tela.
// Os ícones "maskable" (quadro cheio com o degradê) não mudam. Uso: node tools/icones.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const DOCS = path.join(__dirname, '..', 'docs');
const svg = fs.readFileSync(path.join(DOCS, 'favicon.svg'), 'utf8');
const d = [...svg.matchAll(/<path class="(st[01])" d="([^"]+)"/g)].reduce((o, m) => (o[m[1]] = m[2], o), {});
// centro do φ no desenho (≈ 11.8, 13.0) e meia-largura da janela, em unidades do viewBox 24.1
const CX = 12.1, CY = 12.17, R = 10.6;
const marca = (px) => `<svg xmlns="http://www.w3.org/2000/svg" width="${px}" height="${px}" viewBox="${CX - R} ${CY - R} ${2 * R} ${2 * R}">
<defs>
 <linearGradient id="sombra" x1="8.4" y1="17.7" x2="22.5" y2="3.6" gradientTransform="translate(0 25) scale(1 -1)" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#000" stop-opacity=".5"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>
 <radialGradient id="fade" cx="${CX}" cy="${CY}" r="${R}" gradientUnits="userSpaceOnUse">
  <stop offset=".62" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
 <mask id="m" maskUnits="userSpaceOnUse" x="${CX - R}" y="${CY - R}" width="${2 * R}" height="${2 * R}"><rect x="${CX - R}" y="${CY - R}" width="${2 * R}" height="${2 * R}" fill="url(#fade)"/></mask>
</defs>
<path d="${d.st0}" fill="url(#sombra)" mask="url(#m)"/>
<path d="${d.st1}" fill="#fff"/>
</svg>`;
(async () => {
  const b = await chromium.launch();
  for (const px of [192, 512]) {
    const p = await b.newPage({ viewport: { width: px, height: px }, deviceScaleFactor: 1 });
    await p.setContent(`<html><body style="margin:0;background:transparent">${marca(px)}</body></html>`);
    await p.screenshot({ path: path.join(DOCS, `icon-${px}.png`), omitBackground: true });
    console.log('icon-' + px + '.png');
  }
  await b.close();
})();
