// Free policy and procedure builder (travisvought.com/compliance/builder/).
// Everything happens in this browser: nothing typed here is sent or saved.
// Course data is built by tools/build_compliance.py into /compliance/data/<course>.json.
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var form = $('cb-form');
  if (!form) return;
  var polBox = $('cb-policies'), out = $('cb-out'), status = $('cb-status'), tools = $('cb-tools');
  var cache = {}, touched = {};
  var BLANK = '__________';
  var REQ = {required: ['req', 'Required', 3], expected: ['exp', 'Expected', 2], 'good-practice': ['good', 'Good practice', 1]};
  var SIZE_NAME = {solo: 'One-person business', small: 'Team of 2 to 10', mid: '11 to 100 people', large: 'More than 100 people'};
  var ORDER = ['solo', 'small', 'mid', 'large'];
  // Core program documents ticked by default at each size (the rest stay one click away).
  var CORE = {
    solo: ['risk-assessment', 'record-retention', 'incident-response', 'training-plan'],
    small: ['risk-assessment', 'record-retention', 'incident-response', 'training-plan', 'complaint-handling', 'speak-up', 'regulator-inspection'],
    mid: ['compliance-charter', 'risk-assessment', 'policy-management', 'record-retention', 'incident-response', 'training-plan', 'complaint-handling',
      'speak-up', 'conflict-of-interest', 'vendor-oversight', 'monitoring-testing', 'regulator-inspection'],
    large: null // every core document
  };
  var esc = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]; });
  };

  function get(id) {
    if (cache[id]) return Promise.resolve(cache[id]);
    return fetch('/compliance/data/' + encodeURIComponent(id) + '.json').then(function (r) {
      if (!r.ok) throw new Error('Could not load ' + id);
      return r.json();
    }).then(function (d) { cache[id] = d; return d; });
  }
  function picked() {
    var a = [];
    form.querySelectorAll('input[name=course]:checked').forEach(function (b) { a.push(b.value); });
    return a;
  }
  function size() { var r = form.querySelector('input[name=size]:checked'); return r ? r.value : 'small'; }

  // Every program entry (from the picked courses and basics) that names a template.
  function programsFor(tid, ids) {
    var list = [];
    ids.concat(['basics']).forEach(function (id) {
      var d = cache[id];
      if (!d) return;
      d.programs.forEach(function (p) { if (p.template === tid) list.push({p: p, d: d}); });
    });
    return list;
  }
  function strongest(progs) {
    var best = null;
    progs.forEach(function (x) { if (!best || REQ[x.p.required][2] > REQ[best.p.required][2]) best = x; });
    return best;
  }

  // Template summaries name the business with placeholders; read them generically in the picker.
  function plain(s) {
    return esc(s).replace(/\{business\}/g, 'your business').replace(/\{regulator\}/g, 'your regulator')
      .replace(/\{state_name\}/g, 'your state').replace(/\{(owner|owner_title|compliance_lead)\}/g, 'the person in charge').replace(/\{\w+\}/g, '');
  }
  function row(t, ids, on) {
    var progs = programsFor(t.id, ids), best = strongest(progs);
    var tag = best ? '<span class="tag ' + REQ[best.p.required][0] + '">' + REQ[best.p.required][1] + '</span>' : '';
    var key = 'pol-' + t.id;
    var checked = touched.hasOwnProperty(t.id) ? touched[t.id] : on;
    return '<label for="' + key + '"><input type="checkbox" id="' + key + '" name="pol" value="' + esc(t.id) + '"' + (checked ? ' checked' : '') + '>' +
      '<span><strong>' + esc(t.name) + '</strong>' + tag + '<br><span class="muted">' + plain(t.summary) + '</span></span></label>';
  }

  function draw() {
    var ids = picked(), sz = size();
    var q = new URLSearchParams(location.search), want = (q.get('pick') || '').split(',');
    return Promise.all(ids.concat(['basics']).map(get)).then(function () {
      var html = '', seen = {};
      ids.forEach(function (id) {
        var d = cache[id];
        html += '<h3>' + esc(d.short) + '</h3>';
        d.templates.forEach(function (t) {
          seen[t.id] = 1;
          var progs = programsFor(t.id, ids), best = strongest(progs);
          var on = (best && best.p.required !== 'good-practice') || want.indexOf(t.id) >= 0 || !best;
          html += row(t, ids, on);
        });
      });
      var core = CORE[sz];
      html += '<h3>Core program documents for any business</h3>';
      cache.basics.templates.forEach(function (t) {
        var progs = programsFor(t.id, ids).filter(function (x) { return x.d.id !== 'basics'; });
        var on = !core || core.indexOf(t.id) >= 0 || progs.length > 0 || want.indexOf(t.id) >= 0;
        html += row(t, ids, on);
      });
      polBox.innerHTML = html;
      polBox.querySelectorAll('input[name=pol]').forEach(function (b) {
        b.addEventListener('change', function () { touched[b.value] = b.checked; });
      });
    }).catch(function (e) {
      polBox.innerHTML = '<p>Sorry, the templates did not load. Check your connection and reload the page.</p>';
    });
  }

  function values() {
    var v = {};
    form.querySelectorAll('[data-fill]').forEach(function (el) { v[el.getAttribute('data-fill')] = esc(el.value.trim()); });
    ['effective', 'review_date'].forEach(function (k) {
      if (v[k]) { var d = new Date(v[k] + 'T12:00:00'); if (!isNaN(d)) v[k] = esc(d.toLocaleDateString(undefined, {year: 'numeric', month: 'long', day: 'numeric'})); }
    });
    if (!v.compliance_lead && v.owner) v.compliance_lead = v.owner;
    // Template text reads "{regulator}" as one agency, so a blank stays generic; the cover lists the agencies.
    var regs = [];
    picked().forEach(function (id) { (cache[id].regulators || []).slice(0, 2).forEach(function (r) { if (regs.indexOf(r) < 0) regs.push(r); }); });
    v._agencies = v.regulator || (regs.length ? esc(regs.slice(0, 4).join('; ')) : 'your regulators');
    if (!v.regulator) v.regulator = 'your regulator';
    if (!v.state_name) v.state_name = 'your state';
    Object.keys(v).forEach(function (k) { if (!v[k]) v[k] = BLANK; });
    return v;
  }
  function fill(s, v) { return esc(s).replace(/\{(\w+)\}/g, function (m, k) { return v[k] !== undefined ? v[k] : m; }); }
  function blocks(list, v) {
    return list.map(function (b) {
      if (b.p) return '<p>' + fill(b.p, v) + '</p>';
      if (b.ul || b.ol) {
        var tag = b.ul ? 'ul' : 'ol';
        return '<' + tag + '>' + (b.ul || b.ol).map(function (i) { return '<li>' + fill(i, v) + '</li>'; }).join('') + '</' + tag + '>';
      }
      if (b.table && b.table.length) {
        return '<table><thead><tr>' + b.table[0].map(function (c) { return '<th scope="col">' + fill(c, v) + '</th>'; }).join('') + '</tr></thead><tbody>' +
          b.table.slice(1).map(function (r) { return '<tr>' + r.map(function (c) { return '<td>' + (fill(c, v) || '&nbsp;') + '</td>'; }).join('') + '</tr>'; }).join('') +
          '</tbody></table>';
      }
      return '';
    }).join('');
  }
  function srcLinks(ids, d) {
    var l = (ids || []).map(function (i) { return d.sources[i]; }).filter(Boolean);
    return l.length ? '<p><small>Sources: ' + l.map(function (s) { return '<a href="' + esc(s.u) + '">' + esc(s.t) + '</a>'; }).join('; ') + '</small></p>' : '';
  }
  function ruleBox(t, ids) {
    var progs = programsFor(t.id, ids);
    if (!progs.length) return '<div class="req"><strong>Why this policy:</strong> no rule we reviewed names this document for your business, but regulators and auditors look for it as a sign of a working program. Keep it short and real.</div>';
    return progs.map(function (x) {
      var p = x.p;
      return '<div class="req"><strong>' + REQ[p.required][1] + ' (' + esc(x.d.short) + '):</strong> ' + esc(p.who || '') +
        (p.citation ? ' <em>' + esc(p.citation) + '</em>' : '') +
        (p.must_include && p.must_include.length ? '<br>What it must cover:<ul>' + p.must_include.map(function (m) { return '<li>' + esc(m) + '</li>'; }).join('') + '</ul>' : '') +
        srcLinks(p.source_ids, x.d) + '</div>';
    }).join('');
  }
  function findTemplate(id) {
    for (var k in cache) {
      var t = cache[k].templates.filter(function (x) { return x.id === id; })[0];
      if (t) return {t: t, d: cache[k]};
    }
    return null;
  }
  function blankRows(cols, n) {
    var r = '';
    for (var i = 0; i < n; i++) r += '<tr>' + cols.map(function () { return '<td>&nbsp;</td>'; }).join('') + '</tr>';
    return r;
  }
  function table(head, n) {
    return '<table><thead><tr>' + head.map(function (h) { return '<th scope="col">' + h + '</th>'; }).join('') + '</tr></thead><tbody>' + blankRows(head, n) + '</tbody></table>';
  }

  function build() {
    var ids = picked(), sz = size();
    status.textContent = '';
    var chosen = [];
    polBox.querySelectorAll('input[name=pol]:checked').forEach(function (b) { chosen.push(b.value); });
    if (!chosen.length) { status.textContent = 'Tick at least one policy.'; polBox.focus(); return; }
    var v = values(), big = ORDER.indexOf(sz) >= 2, today = new Date().toLocaleDateString(undefined, {year: 'numeric', month: 'long', day: 'numeric'});
    var items = chosen.map(findTemplate).filter(Boolean);
    var acts = ids.map(function (id) { return esc(cache[id].short); }).join(' · ') || 'General compliance program';
    var h = '<h1>' + (v.business === BLANK ? 'Your business' : v.business) + '</h1><p><strong>Policies and procedures manual</strong><br>' + acts + '<br>' + SIZE_NAME[sz] + ' · ' + v.state_name +
      '<br>Licenses and registrations: ' + v.license + '<br>' + v.address + '<br>Effective ' + v.effective + ' · Next review ' + v.review_date +
      '<br>Compliance lead: ' + v.compliance_lead + ' · ' + v.phone + ' · ' + v.email + '</p>' +
      '<p><em>Built ' + esc(today) + ' with the free builder at travisvought.com/compliance/builder/. These are starting points to tailor to your business, not legal advice. ' +
      'Check the current rules of ' + v._agencies + ', and follow the stricter rule wherever this manual and the law differ.</em></p>';
    if (big) {
      h += '<h3>Document control</h3>' + table(['Version', 'Date', 'Approved by', 'What changed'], 3) +
        '<h3>Policy owners</h3><table><thead><tr><th scope="col">Policy</th><th scope="col">Owner</th><th scope="col">Approver</th><th scope="col">Next review</th></tr></thead><tbody>' +
        items.map(function (x) { return '<tr><td>' + esc(x.t.name) + '</td><td>&nbsp;</td><td>&nbsp;</td><td>' + v.review_date + '</td></tr>'; }).join('') + '</tbody></table>';
    }
    h += '<h2 class="first">Contents</h2><ol>' + items.map(function (x) { return '<li>' + esc(x.t.name) + '</li>'; }).join('') + '<li>Staff acknowledgment</li></ol>';
    items.forEach(function (x, i) {
      var t = x.t;
      h += '<h2>' + (i + 1) + '. ' + esc(t.name) + '</h2><p><strong>' + fill(t.summary, v) + '</strong></p>' +
        (t.risk ? '<div class="why"><p><strong>Why this policy exists:</strong> ' + fill(t.risk, v) + '</p>' + (t.tested ? '<p><strong>How it gets checked:</strong> ' + fill(t.tested, v) + '</p>' : '') + '</div>' : '') + ruleBox(t, ids);
      (t.sections || []).forEach(function (s) { h += '<h3>' + fill(s.h, v) + '</h3>' + blocks(s.blocks || [], v); });
      var note = t.by_size && t.by_size[sz];
      if (note) h += '<div class="sz"><strong>For a business your size (' + SIZE_NAME[sz].toLowerCase() + '):</strong> ' + fill(note, v) + '</div>';
      if (sz === 'large' && t.by_size && t.by_size.mid) h += '<div class="sz"><strong>Also from the 11-to-100 tier:</strong> ' + fill(t.by_size.mid, v) + '</div>';
      if (t.records && t.records.length) h += '<h3>Records this policy creates</h3><ul>' + t.records.map(function (r) { return '<li>' + fill(r, v) + '</li>'; }).join('') + '</ul>';
      if (t.citations && t.citations.length) h += '<p><small>Rules behind this policy: ' + t.citations.map(esc).join('; ') + '</small></p>';
      h += srcLinks(t.source_ids, x.d);
      if (big) h += '<h3>Approval</h3>' + table(['Policy owner', 'Approved by', 'Date approved', 'Next review'], 1);
    });
    h += '<h2>' + (items.length + 1) + '. Staff acknowledgment</h2><p>I have read the policies in this manual that apply to my job, I know where to find them, and I know who to ask.</p>' +
      table(['Name', 'Role', 'Date', 'Signature'], sz === 'solo' ? 2 : 8);
    out.innerHTML = h;
    out.querySelectorAll('h1,h2,h3,p,li,td,th').forEach(function (el) { el.setAttribute('contenteditable', 'true'); });
    out.hidden = false; tools.hidden = false;
    status.textContent = 'Your manual is ready below: ' + items.length + ' policies. Click any text to edit it.';
    out.focus();
    if (window.goatcounter && window.goatcounter.count) window.goatcounter.count({path: 'compliance-school-built-' + (ids.join('+') || 'core'), title: 'Built a policy manual', event: true});
  }

  function clean() {
    var c = out.cloneNode(true);
    c.querySelectorAll('[contenteditable]').forEach(function (el) { el.removeAttribute('contenteditable'); });
    return c.innerHTML;
  }
  function docHtml() {
    return '<!doctype html><html><head><meta charset="utf-8"><title>Policies and procedures</title><style>body{font:11pt Calibri,Arial,sans-serif;color:#111;max-width:48rem;margin:auto}' +
      'table{border-collapse:collapse;width:100%}th,td{border:1px solid #999;padding:4px;text-align:left;vertical-align:top}.req{background:#fff4dc;padding:6px;border-left:4px solid #c79a2b}' +
      '.sz{background:#e6f0e9;padding:6px;border-left:4px solid #143229}.why{background:#f2f6f3;padding:6px 12px;border-left:4px solid #143229}h2{page-break-before:always}h2.first{page-break-before:auto}</style></head><body>' + clean() + '</body></html>';
  }
  function download(name, type, text) {
    var a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([text], {type: type}));
    a.download = name; document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }
  function fileBase() {
    var n = ($('f-business').value || 'business').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
    return (n || 'business') + '-policies';
  }

  form.querySelectorAll('input[name=course]').forEach(function (b) { b.addEventListener('change', draw); });
  form.querySelectorAll('input[name=size]').forEach(function (b) { b.addEventListener('change', draw); });
  $('cb-make').addEventListener('click', build);
  $('cb-print').addEventListener('click', function () { window.print(); });
  $('cb-word').addEventListener('click', function () { download(fileBase() + '.doc', 'application/msword', docHtml()); });
  $('cb-html').addEventListener('click', function () { download(fileBase() + '.html', 'text/html', docHtml()); });

  var q = new URLSearchParams(location.search);
  (q.get('courses') || '').split(',').forEach(function (id) {
    var b = form.querySelector('input[name=course][value="' + id.replace(/[^a-z-]/g, '') + '"]');
    if (b) b.checked = true;
  });
  if (q.get('size')) { var s = form.querySelector('input[name=size][value="' + q.get('size').replace(/[^a-z]/g, '') + '"]'); if (s) s.checked = true; }
  draw();
})();
