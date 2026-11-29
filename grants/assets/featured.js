/* Grants for Real: highlight request. Builds an email in the visitor's own mail app; nothing is sent from this page. */
(function () {
  "use strict";
  var form = document.getElementById("featform");
  if (!form) return;
  var to = form.getAttribute("data-email");
  var err = document.getElementById("featerr");
  function $(id) { return document.getElementById(id); }
  function v(id) { return $(id).value.trim(); }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var msgs = [], first = null;
    var els = form.querySelectorAll("[aria-invalid]");
    for (var i = 0; i < els.length; i++) els[i].removeAttribute("aria-invalid");
    function bad(id, m) { msgs.push(m); $(id).setAttribute("aria-invalid", "true"); if (!first) first = $(id); }

    if (v("f-name").length < 2) bad("f-name", "Add your organization's legal name.");
    var ein = v("f-ein").replace(/\D/g, "");
    if (ein.length !== 9) bad("f-ein", "Enter your nine-digit EIN.");
    if (v("f-url") && !/^https?:\/\/\S+\.\S+/.test(v("f-url"))) bad("f-url", "Start the website with https://");
    if (!v("f-cause")) bad("f-cause", "Choose your cause.");
    if (v("f-sum").length < 20) bad("f-sum", "Say what you do in at least 20 characters.");
    if (v("f-state").length < 2) bad("f-state", "Add your state.");
    if (v("f-contact").length < 2) bad("f-contact", "Add your name and role.");
    if (!/^\S+@\S+\.\S+$/.test(v("f-email"))) bad("f-email", "Add an email we can confirm with.");
    if (!$("f-ok").checked) bad("f-ok", "Confirm you're a registered 501(c)(3) and can speak for it.");

    if (msgs.length) {
      err.innerHTML = "<strong>Please fix:</strong> " + msgs.map(function (m) { return m.replace(/[&<>]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]; }); }).join(" ");
      err.hidden = false;
      first.focus();
      return;
    }
    err.hidden = true;
    var cause = $("f-cause");
    var text = "Highlight request from travisvought.com/grants\n\n" +
      "Organization: " + v("f-name") + "\n" +
      "EIN: " + ein.slice(0, 2) + "-" + ein.slice(2) + "\n" +
      "Website: " + (v("f-url") || "none given") + "\n" +
      "Cause: " + cause.options[cause.selectedIndex].text + "\n" +
      "What we do: " + v("f-sum") + "\n\n" +
      "City: " + (v("f-city") || "not given") + "\n" +
      "County: " + (v("f-county") || "whole state") + "\n" +
      "State: " + v("f-state") + "\n\n" +
      "Contact: " + v("f-contact") + "\n" +
      "Email: " + v("f-email") + "\n\n" +
      "We're a registered 501(c)(3), and I can speak for the organization on this request.\n";
    $("feattext").value = text;
    $("featdone").hidden = false;
    location.href = "mailto:" + to + "?subject=" + encodeURIComponent("Highlight request: " + v("f-name")) + "&body=" + encodeURIComponent(text);
  });

  $("featcopy").addEventListener("click", function () {
    var area = $("feattext"), out = $("featcopied");
    area.select();
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(area.value).then(function () { out.textContent = "Copied."; }, function () { out.textContent = "Select the text and copy it."; });
    } else { try { document.execCommand("copy"); out.textContent = "Copied."; } catch (x) { out.textContent = "Select the text and copy it."; } }
  });
})();
