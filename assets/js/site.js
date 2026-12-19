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
      var msg = form.querySelector("textarea[name=message]");
      if (opt && msg && new URLSearchParams(location.search).get("doc")) {
        msg.value = "Please send me the commercial document for the " + opt.value + ".";
      }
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

  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // product catalogue: category pills, search and sort; ?cat=<key> preselects a category
  var cat = doc.querySelector("[data-catalog]");
  if (cat) {
    var grid = cat.querySelector(".pgrid");
    var cards = Array.prototype.slice.call(grid.children);
    var pills = Array.prototype.slice.call(cat.querySelectorAll(".cat-pills button"));
    var search = cat.querySelector(".cat-search input");
    var sort = cat.querySelector(".cat-sort select");
    var found = cat.querySelector(".cat-found b");
    var empty = cat.querySelector(".cat-empty");
    var current = "all";
    var params = new URLSearchParams(location.search);
    if (params.get("cat") && pills.some(function (b) { return b.dataset.cat === params.get("cat"); })) current = params.get("cat");

    function apply(animate) {
      var q = search.value.trim().toLowerCase();
      var order = cards.slice();
      if (sort.value === "az") order.sort(function (a, b) { return a.dataset.name.localeCompare(b.dataset.name); });
      if (sort.value === "za") order.sort(function (a, b) { return b.dataset.name.localeCompare(a.dataset.name); });
      var n = 0;
      order.forEach(function (c) {
        grid.appendChild(c);
        var show = (current === "all" || c.dataset.cat === current) && (!q || c.dataset.text.indexOf(q) > -1);
        c.classList.toggle("is-hidden", !show);
        c.classList.remove("pop");
        if (show) {
          if (animate && !reduce) { void c.offsetWidth; c.style.animationDelay = (n * 0.035) + "s"; c.classList.add("pop"); }
          n++;
        }
      });
      pills.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.cat === current)); });
      found.textContent = n;
      found.parentNode.lastChild.textContent = n === 1 ? " product found" : " products found";
      empty.hidden = n > 0;
    }
    pills.forEach(function (b) {
      b.addEventListener("click", function () {
        current = b.dataset.cat;
        var u = new URL(location.href);
        if (current === "all") u.searchParams.delete("cat"); else u.searchParams.set("cat", current);
        history.replaceState(null, "", u);
        apply(true);
      });
    });
    search.addEventListener("input", function () { apply(false); });
    sort.addEventListener("change", function () { apply(true); });
    cat.querySelector("[data-clear]").addEventListener("click", function () { search.value = ""; current = "all"; sort.value = "featured"; apply(true); });
    apply(false);
  }

  // product slider arrows (the track itself scrolls and snaps natively)
  doc.querySelectorAll("[data-slider]").forEach(function (sl) {
    var track = sl.querySelector(".track");
    var scope = sl.closest("section") || doc;
    var prev = scope.querySelector("[data-prev]"), next = scope.querySelector("[data-next]");
    function step() { var c = track.querySelector(".pcard"); return c ? c.getBoundingClientRect().width + 22 : 300; }
    function update() {
      if (prev) prev.disabled = track.scrollLeft < 8;
      if (next) next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 8;
    }
    if (prev) prev.addEventListener("click", function () { track.scrollBy({ left: -step() * 2, behavior: "smooth" }); });
    if (next) next.addEventListener("click", function () { track.scrollBy({ left: step() * 2, behavior: "smooth" }); });
    track.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();
  });

  // hero screen: starts tilted back and settles flat as the page scrolls
  var tilt = doc.querySelector("[data-tilt] .shot");
  if (tilt && !reduce) {
    var ticking = false;
    function setTilt() {
      var p = Math.min(1, Math.max(0, window.scrollY / (window.innerHeight * 0.55)));
      tilt.style.setProperty("--tilt", (14 * (1 - p)).toFixed(2) + "deg");
      tilt.style.setProperty("--sc", (0.96 + 0.04 * p).toFixed(4));
      ticking = false;
    }
    setTilt();
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(setTilt); } }, { passive: true });
  }

  // numbers count up once when they come into view
  var counters = doc.querySelectorAll("[data-count]");
  if (counters.length && "IntersectionObserver" in window && !reduce) {
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        co.unobserve(en.target);
        var el = en.target, end = +el.dataset.count, t0 = null, dur = 1600;
        function frame(t) {
          if (!t0) t0 = t;
          var k = Math.min(1, (t - t0) / dur);
          el.textContent = Math.round(end * (1 - Math.pow(1 - k, 3)));
          if (k < 1) requestAnimationFrame(frame);
        }
        el.textContent = "0";
        requestAnimationFrame(frame);
      });
    }, { threshold: 0.6 });
    counters.forEach(function (el) { co.observe(el); });
  }

  var y = doc.querySelector("[data-year]");
  if (y) y.textContent = new Date().getFullYear();
})();
