// FlowX Money Flow panel kiolvasása (24h + 4h) headless böngészővel. Kimenet: JSON.
// dec. 13.: a FlowX kikerült a bétából → app.flowx.trade; az idősík-választó a panel fejlécében van.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1860, height: 980 } });
  const out = {};
  try {
    await p.goto('https://app.flowx.trade/terminal', { waitUntil: 'networkidle', timeout: 60000 }).catch(() => {});
    await p.waitForTimeout(6000); await p.keyboard.press('Escape').catch(() => {});
    const click = async (loc) => { try { await loc.first().click({ timeout: 4000 }); return true; } catch { return false; } };
    if (!(await p.evaluate(() => document.body.innerText.includes('Money Flow')))) {
      await click(p.getByText('Widgets')); await p.waitForTimeout(800);
      await click(p.getByText('Money Flow', { exact: true })); await p.keyboard.press('Escape').catch(() => {});
    }
    const read = async () => { const t = await p.evaluate(() => document.body.innerText); const j = t.indexOf('Money Flow'); return t.slice(j, j + 260).replace(/\n+/g, ' | '); };
    await p.waitForTimeout(10000); out['24h'] = await read();
    // a Money Flow fejléc melletti idősík-gomb (ugyanabban a sorban)
    const hdr = await p.getByText('Money Flow', { exact: true }).first().boundingBox();
    const btn = await p.evaluate((y) => { const e = [...document.querySelectorAll('button,[role=combobox]')].find(e => /^(1h|4h|24h)$/i.test(e.innerText.trim()) && Math.abs(e.getBoundingClientRect().y - y) < 20); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; }, hdr ? hdr.y : -1);
    if (btn) {
      await p.mouse.click(btn.x, btn.y); await p.waitForTimeout(800);
      const opt = p.locator('[role=option],[role=menuitem],[role=menuitemradio],li').filter({ hasText: /^\s*4h\s*$/i });
      if (!(await click(opt))) { const any = p.getByText(/^4h$/i); const n = await any.count(); if (n) await any.nth(n - 1).click({ timeout: 4000 }).catch(() => {}); }
      await p.waitForTimeout(6000); const t4 = await read(); if (/Money Flow \| 4h/i.test(t4)) out['4h'] = t4;
    }
  } catch (e) { out.error = String(e); }
  console.log(JSON.stringify(out)); await b.close();
})();
