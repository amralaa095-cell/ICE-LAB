// Runs a lab-manual simulation headless with a given configuration and prints the instrument readings.
// Usage (from the repository folder):
//   node lab/tools/simrun.js <device id> '<steps JSON>'
// Steps are run in order. Each step is one of:
//   {"set": {"name": value, ...}}      set controls by their label (uses the control's own set()), or a raw state key
//   {"press": "Button label"}          press a button control
//   {"run": seconds}                   advance machine time
//   {"read": "label"}                  record all readings under this label
//   {"record": true}                   add a row to the current experiment's results table
//   {"exp": n}                         switch to experiment n (0-based)
// Example:
//   node lab/tools/simrun.js h52 '[{"press":"Pump 1 only"},{"set":{"Pump 1":true,"V5 · delivery (flow control) valve":100}},{"run":20},{"read":"full flow"}]'
// Needs Playwright (require('playwright')). Prints JSON: readings, warnings, table rows, step checks.
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const [id, stepsArg] = process.argv.slice(2);
  if (!id) { console.error('device id needed'); process.exit(2); }
  const steps = JSON.parse(stepsArg || '[]');
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto('file://' + path.resolve(__dirname, '..', '..', 'bench.html'));
  await page.waitForFunction(() => window.LAB && Object.keys(window.LAB.defs).length > 0, null, { timeout: 30000 });
  const out = await page.evaluate(({ id, steps }) => {
    const LAB = window.LAB, cfg = LAB.defs[id];
    if (!cfg) return { error: 'unknown device ' + id, devices: Object.keys(LAB.defs) };
    try { localStorage.removeItem('icelab.lab.' + id); } catch (e) {}
    LAB.open(cfg); LAB.speed = 0; // freeze the animation loop, we step the physics ourselves
    const s = LAB.s, res = { device: id, title: cfg.title, manual: cfg.manual, reads: [], warnings: [], messages: [] };
    const msg0 = LAB.msg; LAB.msg = m => { res.messages.push(String(m)); try { msg0(m); } catch (e) {} };
    const warn = () => (cfg.warnings || []).forEach(w => { try { if (w.when(s) && !res.warnings.includes(w.msg)) res.warnings.push(w.msg); } catch (e) {} });
    const readAll = () => { const v = LAB.readAll(); const o = {}; for (const k in v) o[k] = v[k]; return o; };
    for (const st of steps) {
      if (st.exp != null) LAB.exp = st.exp;
      if (st.set) for (const k in st.set) { const c = (cfg.controls || []).find(c => c.label === k && c.set); if (c) c.set(s, st.set[k]); else s[k] = st.set[k]; }
      if (st.press) { const b = (cfg.controls || []).find(c => c.type === 'button' && c.label === st.press); if (!b) return { error: 'no button ' + st.press }; b.act(s); }
      if (st.run) { let left = st.run; while (left > 1e-9) { const h = Math.min(left, 0.05); cfg.step(s, h); s._t += h; left -= h; warn(); } }
      if (st.read) res.reads.push({ label: st.read, t: +s._t.toFixed(2), values: readAll() });
      if (st.record) LAB.record();
    }
    const e = cfg.experiments && cfg.experiments[LAB.exp];
    res.experiment = e ? e.title : null;
    res.rows = e ? (LAB.rows[e.id] || []) : null;
    res.controls = (cfg.controls || []).map(c => ({ label: c.label, type: c.type, min: c.min, max: c.max, unit: c.unit }));
    return res;
  }, { id, steps });
  out.page_errors = errors;
  console.log(JSON.stringify(out, null, 1));
  await browser.close();
})();
