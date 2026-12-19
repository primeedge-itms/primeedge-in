/* Prime Edge — small progressive enhancements. The site works without JavaScript. */
(function () {
  "use strict";
  var doc = document;

  // header shadow once the page scrolls
  var header = doc.querySelector(".site-header");
  function onScroll() { header && header.classList.toggle("scrolled", window.scrollY > 8); }
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  // mobile drawer
  var btn = doc.querySelector(".menu-btn"), drawer = doc.getElementById("drawer");
  if (btn && drawer) {
    btn.addEventListener("click", function () {
      var open = btn.getAttribute("aria-expanded") === "true";
      btn.setAttribute("aria-expanded", String(!open));
      btn.setAttribute("aria-label", open ? "Open menu" : "Close menu");
      drawer.hidden = open;
    });
    drawer.addEventListener("click", function (e) { if (e.target.closest("a")) { drawer.hidden = true; btn.setAttribute("aria-expanded", "false"); } });
    doc.addEventListener("keydown", function (e) { if (e.key === "Escape" && !drawer.hidden) { drawer.hidden = true; btn.setAttribute("aria-expanded", "false"); btn.focus(); } });
  }

  // reveal on scroll
  var items = doc.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add("in"); });
  }

  // tabs: [data-tabs] holds buttons[role=tab] with aria-controls -> [role=tabpanel]
  doc.querySelectorAll("[data-tabs]").forEach(function (root) {
    var tabs = Array.prototype.slice.call(root.querySelectorAll('[role="tab"]'));
    function select(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
        var p = doc.getElementById(t.getAttribute("aria-controls"));
        if (p) p.hidden = !on;
      });
      if (focus) tab.focus();
    }
    tabs.forEach(function (t, i) {
      t.tabIndex = t.getAttribute("aria-selected") === "true" ? 0 : -1;
      t.addEventListener("click", function () { select(t); });
      t.addEventListener("keydown", function (e) {
        var k = e.key, n = null;
        if (k === "ArrowDown" || k === "ArrowRight") n = tabs[(i + 1) % tabs.length];
        if (k === "ArrowUp" || k === "ArrowLeft") n = tabs[(i - 1 + tabs.length) % tabs.length];
        if (n) { e.preventDefault(); select(n, true); }
      });
    });
  });

  // contact form: opens the visitor's mail app with the message filled in
  var form = doc.querySelector("form[data-mailto]");
  if (form) {
    var about = new URLSearchParams(location.search).get("about");
    var sel = form.querySelector("select[name=topic]");
    if (about && sel) {
      var opt = Array.prototype.find.call(sel.options, function (o) { return o.dataset.slug === about; });
      if (opt) sel.value = opt.value;
    }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var f = new FormData(form);
      var subject = "Website enquiry: " + (f.get("topic") || "General") + " (" + f.get("name") + ")";
      var body = [
        "Name: " + f.get("name"),
        "Company: " + (f.get("company") || "-"),
        "Email: " + f.get("email"),
        "Phone: " + (f.get("phone") || "-"),
        "Interested in: " + (f.get("topic") || "General enquiry"),
        "",
        f.get("message")
      ].join("\n");
      location.href = "mailto:" + form.dataset.mailto + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
    });
  }

  var y = doc.querySelector("[data-year]");
  if (y) y.textContent = new Date().getFullYear();
})();
