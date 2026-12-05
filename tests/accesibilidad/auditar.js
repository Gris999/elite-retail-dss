// Auditoría WCAG 2.1 A/AA con axe-core sobre todas las vistas de la app (login + cada pestaña de cada rol).
const fs = require('fs'), puppeteer = require('puppeteer-core'), axe = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const env = Object.fromEntries(fs.readFileSync(process.argv[2], 'utf8').split('\n').filter(l => l.includes('=')).map(l => [l.slice(0, l.indexOf('=')), l.slice(l.indexOf('=') + 1).trim()]));
const URL = 'http://localhost:8800/', todas = {};
const vistas = []; async function revisar(p, vista) { vistas.push(vista);
  await p.evaluate(axe);
  const r = await p.evaluate(() => axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] }));
  for (const v of r.violations) { const k = v.id; todas[k] ??= { impacto: v.impact, ayuda: v.help, vistas: new Set(), nodos: 0, ejemplo: v.nodes[0].html.slice(0, 140) }; todas[k].vistas.add(vista); todas[k].nodos += v.nodes.length; }
}
(async () => {
  const b = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true });
  for (const rol of ['', 'vendedor', 'encargado', 'compras', 'gerente', 'admin']) {
    const ctx = await b.createBrowserContext(), p = await ctx.newPage(); await p.setBypassCSP(true); await p.setViewport({ width: 1280, height: 900 });
    await p.goto(URL, { waitUntil: 'networkidle0' });
    if (!rol) { await revisar(p, 'login'); await ctx.close(); continue; }
    await p.type('#lu', rol); await p.type('#lp', env['APP_CLAVE_' + rol.toUpperCase()]);
    await Promise.all([p.waitForResponse(r => r.url().endsWith('/api/login')), p.click('#fl button[type=submit], #fl .btn-primary')]);
    await new Promise(r => setTimeout(r, 1500));
    const n = await p.$$eval('#nav button', x => x.length);
    for (let i = 0; i < n; i++) { const nombre = await p.$$eval('#nav button', (x, i) => { x[i].click(); return x[i].textContent; }, i); await new Promise(r => setTimeout(r, 1500)); await revisar(p, rol + '/' + nombre); }
    await ctx.close();
  }
  await b.close();
  const filas = Object.entries(todas).map(([id, v]) => ({ id, impacto: v.impacto, nodos: v.nodos, vistas: [...v.vistas].length, ayuda: v.ayuda, ejemplo: v.ejemplo }));
  console.log(JSON.stringify(filas, null, 1)); console.log('Vistas auditadas:', vistas.length, vistas.join(', ')); console.log('TOTAL reglas incumplidas:', filas.length);
})();
