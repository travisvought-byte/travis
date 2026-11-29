/* Grants for Real: funding road guide planner. Runs only in the browser; nothing is sent anywhere. */
(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("plandata").textContent);
  var form = document.getElementById("planner");
  var road = document.getElementById("road");
  var err = document.getElementById("planerr");
  var REQ = [["t", "what kind of organization you are"], ["m", "what you do"], ["g", "what you're trying to accomplish"],
             ["s", "where you are now"], ["p", "who does the work"], ["w", "where you raise money"]];

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function ico(n) {
    return '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><use href="assets/icons.svg#' + n + '"/></svg>';
  }
  function find(list, k) {
    for (var i = 0; i < list.length; i++) if (list[i].k === k) return list[i];
    return null;
  }

  /* ---- build the questions ---- */
  function optHtml(q, type, k, label) {
    var id = "q-" + q + "-" + k;
    return '<label class="opt" for="' + id + '"><input type="' + type + '" id="' + id + '" name="' + q + '" value="' + esc(k) + '"><span>' + esc(label) + "</span></label>";
  }
  var boxes = form.querySelectorAll(".opts");
  for (var b = 0; b < boxes.length; b++) {
    var q = boxes[b].getAttribute("data-q"), h = "";
    if (q === "t") {
      for (var tk in D.types) if (Object.prototype.hasOwnProperty.call(D.types, tk)) h += optHtml("t", "radio", tk, D.types[tk].name);
    } else {
      var list = D.q[q];
      for (var i = 0; i < list.length; i++) h += optHtml(q, q === "x" ? "checkbox" : "radio", list[i].k, list[i].label);
    }
    boxes[b].innerHTML = h;
  }

  /* ---- answers <-> page address ---- */
  function read() {
    var a = {};
    for (var i = 0; i < REQ.length; i++) {
      var el = form.querySelector('input[name="' + REQ[i][0] + '"]:checked');
      a[REQ[i][0]] = el ? el.value : "";
    }
    a.x = [];
    var xs = form.querySelectorAll('input[name="x"]:checked');
    for (var j = 0; j < xs.length; j++) a.x.push(xs[j].value);
    return a;
  }
  function fill(a) {
    for (var k in a) {
      if (!Object.prototype.hasOwnProperty.call(a, k)) continue;
      var vals = k === "x" ? a.x : [a[k]];
      for (var i = 0; i < vals.length; i++) {
        var el = form.querySelector('input[name="' + k + '"][value="' + (window.CSS && CSS.escape ? CSS.escape(vals[i]) : vals[i]) + '"]');
        if (el) el.checked = true;
      }
    }
  }
  function fromHash() {
    var a = {}, p;
    try { p = new URLSearchParams(location.hash.slice(1)); } catch (e) { return null; }
    for (var i = 0; i < REQ.length; i++) a[REQ[i][0]] = p.get(REQ[i][0]) || "";
    a.x = (p.get("x") || "").split(",").filter(Boolean);
    return a;
  }
  function toHash(a) {
    var p = new URLSearchParams();
    for (var i = 0; i < REQ.length; i++) p.set(REQ[i][0], a[REQ[i][0]]);
    if (a.x.length) p.set("x", a.x.join(","));
    return p.toString();
  }
  function valid(a) {
    if (!D.types[a.t]) return false;
    for (var i = 1; i < REQ.length; i++) if (!find(D.q[REQ[i][0]], a[REQ[i][0]])) return false;
    return true;
  }

  /* ---- the plan ---- */
  function srcLine(list) {
    if (!list || !list.length) return "";
    return ' <span class="rsrc">Source: ' + list.map(function (s) { return '<a href="' + esc(s[1]) + '">' + esc(s[0]) + "</a>"; }).join("; ") + ".</span>";
  }
  function note(o) {
    var t = esc(o.note);
    if (o.fp) t += ' <span class="unsourced">Field practice</span>';
    if (o.link) t += ' <a href="' + esc(o.link[0]) + '">' + esc(o.link[1]) + "</a>.";
    return "<li>" + t + srcLine(o.src) + "</li>";
  }

  function render(a) {
    var T = D.types[a.t];
    var picks = { m: find(D.q.m, a.m), g: find(D.q.g, a.g), s: find(D.q.s, a.s), p: find(D.q.p, a.p), w: find(D.q.w, a.w) };
    var n = T.streams.length;
    var scored = T.streams.map(function (k, idx) {
      var sc = n - idx;
      ["m", "g", "s", "p", "w"].forEach(function (q) { if (picks[q].boost.indexOf(k) > -1) sc += 3; });
      if (k === "gaming") {
        if (a.w !== "oh") sc -= 3;
        if (a.x.indexOf("bingo") > -1) sc += 5;
      }
      if (a.s === "idea" && (k === "contracts" || k === "grants" || k === "endowment")) sc -= 4;
      return { k: k, sc: sc, idx: idx };
    });
    scored.sort(function (x, y) { return y.sc - x.sc || x.idx - y.idx; });
    var order = scored.map(function (o) { return o.k; });
    var lead = order.slice(0, 3), next = order.slice(3, 6), more = order.slice(6);
    var S = D.streams;

    var h = '<div class="roadhead">' + ico("compass") + '<div><h2 id="road-h">Your funding road guide</h2>' +
      '<p class="roadfor">' + esc(T.name) + " · " + esc(picks.m.label) + " · Goal: " + esc(picks.g.label) + " · " + esc(picks.s.label) + " · " + esc(picks.w.label) + "</p>" +
      '<p class="roaddate">Made ' + esc(new Date().toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" })) + " at travisvought.com/grants/plan.html</p></div></div>";

    h += '<p class="roadstance"><strong>Run it like a business.</strong> Plan fair pay and real overhead from the first budget. Your mission and structure set what you may raise money for; the streams below fit both.</p>';

    h += '<div class="roadcols"><section class="rsec"><h3>' + ico("flag") + "Lead with</h3><ol class=\"rlead\">";
    lead.forEach(function (k) {
      h += '<li>' + ico(S[k].icon) + '<div><b><a href="funding.html#' + k + '">' + esc(S[k].name) + "</a></b><span>" + esc(S[k].line) + '</span><span class="rrule">' + esc(S[k].rule) + "</span></div></li>";
    });
    h += "</ol></section>";

    h += '<section class="rsec"><h3>' + ico("growth") + "Build next</h3><ul class=\"rlist\">";
    next.forEach(function (k) { h += '<li><b><a href="funding.html#' + k + '">' + esc(S[k].name) + "</a>:</b> " + esc(S[k].rule) + "</li>"; });
    h += "</ul>";
    if (more.length) h += '<p class="rmore"><b>Also open to you:</b> ' + more.map(function (k) { return '<a href="funding.html#' + k + '">' + esc(S[k].name) + "</a>"; }).join(", ") + ".</p>";
    if (T.no.length) {
      h += '<h3 class="rh-no">' + ico("no") + "Not open, or not a fit</h3><ul class=\"rlist\">";
      T.no.forEach(function (r) { h += "<li><b>" + esc(S[r[0]].name) + ":</b> " + esc(r[1]) + "</li>"; });
      h += "</ul>" + (T.nosrc.length ? '<p class="rmore">' + srcLine(T.nosrc) + "</p>" : "");
    }
    h += "</section></div>";

    h += '<section class="rsec"><h3>' + ico("scale") + "Rules for your structure</h3><ul class=\"rlist\">" +
      "<li><b>Tax-deductible gifts:</b> " + esc(T.deduct) + ".</li>" +
      "<li><b>Lobbying and politics:</b> " + esc(T.politics) + "</li>" +
      "<li><b>" + (a.w === "oh" ? "Ohio raffles and bingo:" : "Raffles and bingo:") + "</b> " + (a.w === "oh" ? esc(T.gaming) + "." : "Your state's law decides. In Ohio, for comparison: " + esc(T.gaming) + ".") + "</li>" +
      "</ul>" + '<p class="rmore"><a href="funding.html#structure">Full table, with sources</a>.</p></section>';

    h += '<section class="rsec"><h3>' + ico("wage") + "Paying people</h3><ul class=\"rlist\">" + note(picks.p) + "</ul></section>";

    var notes = "";
    ["g", "m", "s", "w"].forEach(function (q) {
      var o = picks[q];
      if (!o.note) return;
      if (q === "s" && (a.s === "small" || a.s === "mid") && (a.t === "llc" || a.t === "group" || a.t === "church")) return;
      if (q === "s" && a.s === "idea" && a.t === "fs") return;
      notes += note(o);
    });
    if (notes) h += '<section class="rsec"><h3>' + ico("plan") + "Plan for this</h3><ul class=\"rlist\">" + notes + "</ul></section>";

    var steps = [];
    if (a.t !== "llc" && a.t !== "group" && a.t !== "church" && a.s !== "idea")
      steps.push('Confirm your organization shows up correctly on <a href="' + esc(D.teos[1]) + '">IRS Tax Exempt Organization Search</a>.');
    if (a.t !== "llc") steps.push(a.w === "oh" ? "Register with the Ohio Attorney General before you ask Ohioans for money." : "Register with each state's charity office before you ask its residents for money.");
    steps.push('Look up three organizations like yours on <a href="' + esc(D.peers[1]) + '">ProPublica Nonprofit Explorer</a>. Compare their revenue (Form 990, Part VIII) and pay (Part VII) with your plan.');
    steps.push("Write a 12-month budget with fair pay and real overhead, then set a dollar goal for each lead stream.");
    steps.push("Pick one owner and one first action for each lead stream this month.");
    h += '<section class="rsec"><h3>' + ico("review") + "Next steps</h3><ol class=\"rsteps\">" + steps.map(function (s) { return "<li>" + s + "</li>"; }).join("") + "</ol></section>";

    if (a.x.length) {
      h += '<section class="rsec"><h3>' + ico("directory") + "More guides for you</h3><ul class=\"rlist\">";
      a.x.forEach(function (k) {
        var o = find(D.q.x, k);
        if (o) h += '<li><a href="' + esc(o.link[0]) + '">' + esc(o.link[1]) + "</a> · " + esc(o.label) + "</li>";
      });
      h += "</ul></section>";
    }

    if (a.t === "pc" || a.t === "church")
      h += '<section class="rsec"><h3>' + ico("share") + 'Get your name out</h3><p class="rmore">Registered 501(c)(3)s doing community good can <a href="' + esc(D.featured) + '">ask to be highlighted</a> on the county or state page of the guide that fits their cause. Nothing goes up until you confirm it.</p></section>';

    h += '<div class="roadhelp">' + ico("chat") + '<p><strong>Need help? Ask us for a tailored road guide.</strong> Tell Travis about your organization at <a href="' + esc(D.contact) + '">travisvought.com/contact</a>.</p></div>';
    h += '<p class="rfine">A planning guide built from IRS, U.S. Department of Labor and Ohio Attorney General rules. Not legal or tax advice. <span class="unsourced">Field practice</span> marks practitioners\' judgment.</p>';
    h += '<div class="cta noprint"><button class="btn" type="button" id="rprint">' + ico("print") + 'Print my road guide</button> <button class="btn ghost" type="button" id="rcopy">' + ico("share") + 'Copy the link</button> <button class="btn ghost" type="button" id="redit">' + ico("pencil") + 'Change my answers</button></div><p class="noprint" id="rcopied" role="status"></p>';

    road.innerHTML = h;
    road.hidden = false;
    document.getElementById("rprint").addEventListener("click", function () { window.print(); });
    document.getElementById("redit").addEventListener("click", function () {
      var first = form.querySelector("input:checked") || form.querySelector("input");
      form.scrollIntoView();
      if (first) first.focus();
    });
    document.getElementById("rcopy").addEventListener("click", function () {
      var msg = document.getElementById("rcopied");
      var url = location.href;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(function () { msg.textContent = "Link copied. Anyone who opens it sees this road guide."; },
          function () { msg.textContent = "Copy this link: " + url; });
      } else { msg.textContent = "Copy this link: " + url; }
    });
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var a = read(), missing = [];
    for (var i = 0; i < REQ.length; i++) if (!a[REQ[i][0]]) missing.push(REQ[i]);
    var fs = form.querySelectorAll("fieldset");
    for (var f = 0; f < fs.length; f++) fs[f].classList.remove("missing");
    if (missing.length) {
      err.textContent = "Pick an answer for " + missing.map(function (m) { return m[1]; }).join(", ") + ".";
      err.hidden = false;
      var box = form.querySelector('.opts[data-q="' + missing[0][0] + '"]');
      for (var j = 0; j < missing.length; j++) form.querySelector('.opts[data-q="' + missing[j][0] + '"]').parentNode.classList.add("missing");
      box.querySelector("input").focus();
      return;
    }
    err.hidden = true;
    try { history.replaceState(null, "", "#" + toHash(a)); } catch (x) { location.hash = toHash(a); }
    render(a);
    road.focus();
  });

  var start = fromHash();
  if (start && valid(start)) { fill(start); render(start); }
  else if (start) fill(start);
})();
