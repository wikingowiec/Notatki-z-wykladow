/* SlideScribe – pobieranie z GitHuba, przełącznik systemu, wysyłanie linku, motyw. Bez zależności. */
(function () {
  "use strict";
  var d = document, root = d.documentElement, cfg = d.getElementById("cfg");
  var all = function (s) { return Array.prototype.slice.call(d.querySelectorAll(s)); };

  /* ---------- motyw ---------- */
  var mq = window.matchMedia("(prefers-color-scheme: dark)");
  function isDark() { return root.dataset.theme ? root.dataset.theme === "dark" : mq.matches; }
  function paint() {
    var dark = isDark(), forced = root.dataset.theme;
    all("source[data-dark]").forEach(function (s) {          /* zrzuty idą za ręcznie wybranym motywem */
      if (!s.dataset.media) s.dataset.media = s.media;
      s.media = !forced ? s.dataset.media : s.dataset.media.replace("(prefers-color-scheme: dark)", dark ? "(min-width: 0px)" : "(max-width: 0px)");
    });
    all("meta[name=theme-color]").forEach(function (m) {
      if (!m.dataset.c) m.dataset.c = m.content;
      m.content = !forced ? m.dataset.c : (dark ? "#141816" : "#F4F1EA");
    });
    all("[data-theme-btn]").forEach(function (b) { b.setAttribute("aria-label", b.dataset[dark ? "light" : "dark"]); b.title = b.dataset[dark ? "light" : "dark"]; });
  }
  all("[data-theme-btn]").forEach(function (b) {
    b.addEventListener("click", function () {
      root.dataset.theme = isDark() ? "light" : "dark";
      try { localStorage.setItem("theme", root.dataset.theme); } catch (e) {}
      paint();
    });
  });
  if (mq.addEventListener) mq.addEventListener("change", paint);
  paint();

  if (!cfg) return;                                          /* podstrony bez bloku pobierania */
  /* ---------- pobieranie ---------- */
  cfg = JSON.parse(cfg.textContent);
  var T = cfg.t, REPO = "https://github.com/" + cfg.repo, LATEST = REPO + "/releases/latest";
  var KEY = "release", files = {}, release = null;           /* release: null = brak danych, false = nie ma wydań, obiekt = wydanie */
  var fill = function (s, o) { return s.replace(/\{(\w+)\}/g, function (_, k) { return o[k]; }); };
  function mb(bytes) { var m = bytes / 1e6; return m < 10 ? Math.max(1, Math.round(m)) : Math.round(m / 10) * 10; }

  function info(f) {
    return { v: release.tag.replace(/^v/i, ""), mb: mb(f.size),
      d: new Date(release.date).toLocaleDateString(root.lang === "pl" ? "pl-PL" : "en-GB", { day: "numeric", month: "long", year: "numeric" }) };
  }
  function render() {
    var win = files.win, mac = files.mac, soon = release !== null && !mac;
    all("[data-zip]").forEach(function (a) { a.href = win ? win.url : release === false ? REPO + "/archive/refs/heads/main.zip" : LATEST; });
    all("[data-zipinfo]").forEach(function (s) { s.textContent = win ? " (" + fill(T.ver, info(win)) + ")" : ""; });
    all("[data-zipmeta]").forEach(function (p) { if (win) p.textContent = fill(T.meta, info(win)) + T.win; });
    all("[data-dmg]").forEach(function (a) {
      if (soon) { a.removeAttribute("href"); a.setAttribute("aria-disabled", "true"); } else { a.href = mac ? mac.url : LATEST; }
    });
    all("[data-dmgtext]").forEach(function (s) { if (soon) s.textContent = T.soon; });
    all("[data-dmgmeta]").forEach(function (p) { if (soon) p.textContent = T.soonMeta; else if (mac) p.textContent = fill(T.meta, info(mac)) + T.mac; });
  }
  function use(rel) {
    release = rel;
    if (rel) rel.files.forEach(function (f) {
      var n = f.name.toLowerCase();
      if (/-windows\.zip$/.test(n)) files.win = f; else if (/-mac\.dmg$/.test(n)) files.mac = f;
    });
    render();
  }
  function load() {
    var saved = null;
    try { saved = JSON.parse(sessionStorage.getItem(KEY)); } catch (e) {}
    if (saved) return use(saved);
    fetch("https://api.github.com/repos/" + cfg.repo + "/releases/latest", { headers: { Accept: "application/vnd.github+json" } })
      .then(function (r) {
        if (r.status === 404) return null;                   /* jeszcze nie ma wydań */
        if (!r.ok) throw new Error(r.status);
        return r.json();
      })
      .then(function (r) {
        if (!r) return use(false);
        var rel = { tag: r.tag_name, date: r.published_at, files: (r.assets || []).map(function (a) { return { name: a.name, url: a.browser_download_url, size: a.size }; }) };
        try { sessionStorage.setItem(KEY, JSON.stringify(rel)); } catch (e) {}
        use(rel);
      })
      .catch(function () {});                                /* bez API zostają linki z HTML: strona wydań */
  }

  all("[data-set]").forEach(function (a) {
    a.addEventListener("click", function (e) {
      e.preventDefault();
      root.dataset.show = a.dataset.set;
      var box = a.closest(".hero,section"), btn = box && box.querySelector("[data-dl] [data-for=" + a.dataset.set + "] .btn");
      if (btn) btn.focus();                                  /* kliknięty link znika, fokus idzie na nowy przycisk */
    });
  });

  all("[data-share]").forEach(function (b) {
    b.addEventListener("click", function () {
      var url = location.href.split("#")[0], out = b.parentNode.querySelector("[data-sharemeta]");
      if (navigator.share) return void navigator.share({ title: d.title, url: url }).catch(function () {});
      var no = function () { out.textContent = T.copy + url; };
      if (!navigator.clipboard) return no();
      navigator.clipboard.writeText(url).then(function () { out.textContent = T.copied; }, no);
    });
  });
  load();
})();
