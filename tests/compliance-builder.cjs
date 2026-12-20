// Smoke test for the Free Compliance School builder. Run: NODE_PATH=<dir with jsdom> node tests/compliance-builder.cjs
const fs = require('fs'), path = require('path');
const {JSDOM} = require('jsdom');
const root = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'compliance/builder/index.html'), 'utf8');
const js = fs.readFileSync(path.join(root, 'compliance/assets/builder.js'), 'utf8');
const dom = new JSDOM(html, {url: 'https://travisvought.com/compliance/builder/?courses=aml,food&size=large', runScripts: 'outside-only', pretendToBeVisual: true});
const w = dom.window;
w.fetch = (u) => {
  const p = path.join(root, new URL(u, w.location.href).pathname);
  return Promise.resolve({ok: fs.existsSync(p), json: () => Promise.resolve(JSON.parse(fs.readFileSync(p, 'utf8')))});
};
w.eval(js);
const fail = (m) => { console.error('FAIL:', m); process.exit(1); };
setTimeout(() => {
  const d = w.document;
  const boxes = d.querySelectorAll('input[name=pol]');
  if (boxes.length < 20) fail('expected policies for aml+food+basics, got ' + boxes.length);
  const checked = d.querySelectorAll('input[name=pol]:checked').length;
  if (checked < 12) fail('large size should tick most policies, got ' + checked);
  d.getElementById('f-business').value = 'Acme <Cash> & Food';
  d.getElementById('cb-make').click();
  const out = d.getElementById('cb-out');
  if (out.hidden) fail('manual not shown');
  const t = out.innerHTML;
  if (!t.includes('Acme &lt;Cash&gt; &amp; Food')) fail('business name not escaped and filled');
  if (/\{(business|owner|regulator|state_name)\}/.test(t)) fail('placeholder left unfilled');
  if (!t.includes('Document control') || !t.includes('Policy owners')) fail('enterprise tables missing');
  if (!t.includes('Staff acknowledgment')) fail('acknowledgment missing');
  if (!t.includes('Why this policy exists') || !t.includes('How it gets checked')) fail('why and how-checked missing');
  const h2 = out.querySelectorAll('h2').length;
  console.log('ok: ' + boxes.length + ' policies listed, ' + checked + ' ticked, manual has ' + h2 + ' sections');
  // solo with nothing picked: core docs only
  d.querySelectorAll('input[name=course]').forEach(b => { b.checked = false; });
  const solo = d.querySelector('input[name=size][value=solo]'); solo.checked = true; solo.dispatchEvent(new w.Event('change'));
  setTimeout(() => {
    const n = d.querySelectorAll('input[name=pol]:checked').length;
    if (n < 3 || n > 6) fail('solo core docs ticked: ' + n);
    d.getElementById('cb-make').click();
    if (out.innerHTML.includes('Document control')) fail('solo should not get enterprise tables');
    console.log('ok: solo core manual with ' + n + ' policies');
  }, 300);
}, 500);
