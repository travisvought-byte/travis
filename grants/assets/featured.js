/* Grants for Real: highlight request. Saves the request to the shared intake (assets/site-forms.js).
   If that fails, it builds the same email in the visitor's own mail app instead. */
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
    var say = $("featstatus"), btn = form.querySelector("[type=submit]");
    var byEmail = function () {
      $("featdone").hidden = false;
      location.href = "mailto:" + to + "?subject=" + encodeURIComponent("Highlight request: " + v("f-name")) + "&body=" + encodeURIComponent(text);
    };
    if (!window.SiteForms) { byEmail(); return; }
    btn.disabled = true;
    say.textContent = "Sending...";
    var place = [v("f-city"), v("f-county") ? v("f-county") + " County" : "", v("f-state")].filter(Boolean).join(", ");
    window.SiteForms.send({
      type: "Grants for Real: highlight request",
      name: v("f-contact"), email: v("f-email"), organization: v("f-name"),
      place: place, website: v("f-url"), details: v("f-sum"),
      fields: [["Organization", v("f-name")], ["EIN", ein.slice(0, 2) + "-" + ein.slice(2)], ["Website", v("f-url") || "none given"],
        ["Cause", cause.options[cause.selectedIndex].text], ["What we do", v("f-sum")], ["City", v("f-city") || "not given"],
        ["County", v("f-county") || "whole state"], ["State", v("f-state")], ["Contact", v("f-contact")], ["Email", v("f-email")],
        ["501(c)(3) and can speak for it", "Yes"]]
    }).then(function () {
      form.reset();
      $("featdone").hidden = true;
      say.textContent = "Thank you. Your request is in. Travis will check your 501(c)(3) status and email you to confirm before anything goes live.";
    }, function () {
      say.textContent = "That did not go through, so your email app is opening with your request filled in. Press send there.";
      byEmail();
    }).then(function () { btn.disabled = false; });
  });

  $("featcopy").addEventListener("click", function () {
    var area = $("feattext"), out = $("featcopied");
    area.select();
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(area.value).then(function () { out.textContent = "Copied."; }, function () { out.textContent = "Select the text and copy it."; });
    } else { try { document.execCommand("copy"); out.textContent = "Copied."; } catch (x) { out.textContent = "Select the text and copy it."; } }
  });
})();
