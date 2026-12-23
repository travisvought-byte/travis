/* Honey guide: the calculator, the jar pledge, the label maker and the print buttons.
   Everything runs in the browser. Nothing typed is saved or sent. */
(function (root) {
  "use strict";
  // Figures behind the defaults are sourced on the page. miles x rate is the 2026 IRS business rate.
  function chain(o) {
    var jars = Math.max(1, o.jars), shares = o.host + o.route + o.books + o.reserve;
    var bee = o.price - shares, miles = o.riding ? 0 : o.miles * o.rate;
    var r = {
      beePrice: bee, beeLb: bee - o.jarCost, total: jars * o.price,
      host: jars * o.host, hostHr: (jars * o.host - o.fixed) / Math.max(0.25, o.hostHours),
      route: jars * o.route, miles: miles, routeHr: (jars * o.route - miles) / Math.max(0.25, o.routeHours),
      books: jars * o.books, booksHr: jars * o.books / Math.max(0.25, o.bookHours),
      reserve: jars * o.reserve, bee: jars * bee
    };
    r.colonies = Math.ceil(jars * 12 / o.yield);
    return r;
  }
  function pledge(hives, lb, keep) { return Math.max(0, Math.floor(hives * lb - keep)); }
  root.honey = { chain: chain, pledge: pledge };
  if (typeof document === "undefined") return;

  var $ = function (id) { return document.getElementById(id); };
  var usd = function (n) { return (n < 0 ? "-$" : "$") + Math.abs(n).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ","); };
  var num = function (id) { var v = parseFloat($(id).value); return isFinite(v) && v >= 0 ? v : 0; };
  document.documentElement.classList.remove("no-js");

  if ($("calc")) {
    var run = function () {
      var o = { jars: num("c-jars"), price: num("c-price"), jarCost: num("c-jar"), host: num("c-host"), route: num("c-route"),
        books: num("c-books"), reserve: num("c-reserve"), miles: num("c-miles"), rate: 0.76, riding: $("c-riding").checked,
        hostHours: num("c-hosth"), routeHours: num("c-routeh"), bookHours: num("c-bookh"), fixed: 349 / 12, yield: 45 };
      var r = chain(o);
      $("o-bee").textContent = usd(r.bee); $("o-bee2").textContent = usd(r.beeLb) + " a pound after the jar and label";
      $("o-host").textContent = usd(r.host); $("o-host2").textContent = usd(r.hostHr) + " an hour after registration and insurance";
      $("o-route").textContent = usd(r.route); $("o-route2").textContent = usd(r.routeHr) + " an hour after " + usd(r.miles) + " in miles";
      $("o-books").textContent = usd(r.books); $("o-books2").textContent = usd(r.booksHr) + " an hour";
      $("o-res").textContent = usd(r.reserve); $("o-total").textContent = usd(r.total);
      var bad = [];
      if (r.beeLb < 2.6) bad.push("the beekeeper would do as well selling a pail to a packer");
      if (r.routeHr < 15) bad.push("the driver earns under $15 an hour, so add stores or give the route to someone already driving it");
      if (r.hostHr < 15) bad.push("the drop-off host earns under $15 an hour, so add jars or shorten collection day");
      if (r.booksHr < 15) bad.push("the bookkeeper earns under $15 an hour");
      $("o-verdict").textContent = bad.length ? "Not yet: " + bad.join("; ") + "." :
        "This works. Every job pays at least $15 an hour and the beekeeper beats the packer price. It takes about " + r.colonies + " hives' worth of honey a year.";
    };
    $("calc").addEventListener("input", run);
    $("c-reset").addEventListener("click", function () {
      $("calc").querySelectorAll("input").forEach(function (i) { if (i.type === "checkbox") i.checked = i.defaultChecked; else i.value = i.defaultValue; });
      run();
    });
    run();
  }

  if ($("pledge")) {
    var p = function () {
      var j = pledge(num("p-hives"), num("p-lb"), num("p-keep"));
      $("p-out").textContent = "You can promise about " + j + " one-pound jars this season, or " + Math.floor(j / 12) + " a month for a year. Promise that, not your best year.";
    };
    $("pledge").addEventListener("input", p); p();
  }

  if ($("labelmaker")) {
    var W = { "8": "NET WT 8 OZ (227 g)", "12": "NET WT 12 OZ (340 g)", "16": "NET WT 16 OZ (1 LB) 454 g", "32": "NET WT 32 OZ (2 LB) 907 g" };
    var draw = function () {
      var kind = $("l-kind").value.trim(), out = $("l-out");
      out.textContent = "";
      for (var i = 0; i < 10; i++) {
        var d = document.createElement("div"); d.className = "lab";
        if (i) d.setAttribute("aria-hidden", "true");
        [["span", $("l-name").value.trim() || "Your business name", ""], ["b", (kind ? kind + " " : "") + "Honey", ""],
         ["span", W[$("l-size").value], "wt"], ["span", $("l-addr").value.trim() || "Street, city, state, ZIP", ""],
         ["small", "Lot " + ($("l-lot").value.trim() || "________"), ""],
         ["small", "Do not feed honey to a child younger than 1 year.", ""]].forEach(function (x) {
          var e = document.createElement(x[0]); e.textContent = x[1]; if (x[2]) e.className = x[2]; d.appendChild(e);
        });
        out.appendChild(d);
      }
    };
    $("labelmaker").addEventListener("input", draw); draw();
  }

  document.querySelectorAll("[data-print]").forEach(function (b) {
    b.addEventListener("click", function () {
      var d = b.closest("details.doc");
      document.body.classList.add("one"); d.classList.add("now");
      window.print();
      document.body.classList.remove("one"); d.classList.remove("now");
    });
  });
  // A link straight to a kit document opens it.
  var open = function () { var t = location.hash && document.getElementById(location.hash.slice(1)); if (t && t.tagName === "DETAILS") { t.open = true; t.scrollIntoView(); } };
  window.addEventListener("hashchange", open); open();
})(typeof window === "undefined" ? globalThis : window);
