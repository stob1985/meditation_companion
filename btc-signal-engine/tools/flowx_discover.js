// FlowX felderítő: megnyitja a nyilvános oldalakat (belépés NÉLKÜL), kigyűjti a JS-ben szereplő /api/ útvonalakat,
// a ténylegesen hívott végpontokat és a menüpontokat. Kimenet: JSON a stdout-ra. Hívja: tools/flowx_discover.py
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const out = { apis: [], calls: [], nav: [] };
  const apis = new Set(), calls = new Set(), nav = new Set();
  const urls = ['https://app.flowx.trade/terminal', 'https://app.flowx.trade/terminal/market-data', 'https://app.flowx.trade/terminal/top-traders?view=map', 'https://app.flowx.trade/terminal/liquidations', 'https://legacy.flowx.trade/'];
  await Promise.all(urls.map(async url => {
    const p = await b.newPage(); const host = new URL(url).host; const bodies = [];
    p.on('request', r => { const u = r.url(); if ((u.includes('/api/') || u.includes('/trpc/')) && u.includes('flowx.trade') && !u.includes('stats.flowx')) calls.add(u.replace(/^https?:\/\//, '').split('?')[0]); });
    p.on('response', async r => { if (/\.js(\?|$)/.test(r.url())) { try { bodies.push(await r.text()); } catch (e) {} } });
    try { await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 }); await p.waitForTimeout(15000); } catch (e) { out['err_' + host] = e.message.slice(0, 100); }
    for (const t of bodies) {
      for (const m of t.matchAll(/["'`](\/api\/[A-Za-z0-9_\-\/\.]+)/g)) apis.add(m[1].replace(/\/$/, ''));
      for (const m of t.matchAll(/id:`([a-z\-]{3,40})`,slug:`/g)) nav.add(m[1]);
    }
    await p.close();
  }));
  out.apis = [...apis].sort(); out.calls = [...calls].sort(); out.nav = [...nav].sort();
  console.log(JSON.stringify(out)); await b.close();
})();
