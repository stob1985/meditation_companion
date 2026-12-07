// FlowX Money Flow panel kiolvasása (24h + 4h) headless böngészővel. Kimenet: JSON.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1860, height: 980 } });
  const out = {};
  try {
    await p.goto('https://app.beta.flowx.trade/terminal', { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
    await p.waitForTimeout(5000); await p.keyboard.press('Escape').catch(() => {});
    const click = async (loc) => { try { await loc.first().click({ timeout: 4000 }); return true; } catch { return false; } };
    await click(p.getByText('Widgets')); await p.waitForTimeout(800);
    await click(p.getByText('Money Flow', { exact: true })); await p.keyboard.press('Escape').catch(() => {});
    const read = async () => { const t = await p.evaluate(() => document.body.innerText); const j = t.indexOf('Money Flow'); return t.slice(j, j + 400).replace(/\n+/g, ' | '); };
    await p.waitForTimeout(12000); out['24h'] = await read();
    if (await click(p.getByText('24h', { exact: true }))) { await p.waitForTimeout(800); await click(p.getByText('4h', { exact: true }).last()); await p.waitForTimeout(6000); out['4h'] = await read(); }
  } catch (e) { out.error = String(e); }
  console.log(JSON.stringify(out)); await b.close();
})();
