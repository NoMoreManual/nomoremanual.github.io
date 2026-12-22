(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var root = document.documentElement;

  // Theme toggle (persisted per browser).
  try { var saved = localStorage.getItem("theme"); if (saved) { root.dataset.theme = saved; } } catch (e) { /* storage blocked */ }
  var themeBtn = $("#th");
  if (themeBtn) {
    themeBtn.onclick = function () {
      var dark = root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme:dark)").matches;
      root.dataset.theme = dark ? "light" : "dark";
      try { localStorage.setItem("theme", root.dataset.theme); } catch (e) { /* ignore */ }
    };
  }

  // Sidebar menu.
  var mb = $("#mb"), sb = $("#sb");
  function setMenu(open) {
    document.body.classList.toggle("menu", open);
    mb.setAttribute("aria-expanded", String(open));
    sb.setAttribute("aria-hidden", String(!open));
  }
  if (mb && sb) {
    mb.onclick = function () { setMenu(true); };
    $("#sbx").onclick = function () { setMenu(false); };
    $("#scrim").onclick = function () { setMenu(false); };
    addEventListener("keydown", function (e) { if (e.key === "Escape") { setMenu(false); } });
  }

  // Typewriter headline.
  var tw = $("#tw");
  if (tw && tw.dataset.words) {
    var words = (tw.dataset.words || "").split("|");
    var wi = 0, ci = 0, del = false;
    (function tick() {
      var w = words[wi], d = del ? 35 : 75;
      ci += del ? -1 : 1;
      tw.textContent = w.slice(0, ci);
      if (!del && ci === w.length) { del = true; d = 1600; }
      else if (del && ci === 0) { del = false; wi = (wi + 1) % words.length; d = 350; }
      setTimeout(tick, d);
    })();
  }

  // Scroll progress bar.
  var prog = $("#prog");
  addEventListener("scroll", function () {
    var h = root.scrollHeight - innerHeight;
    if (prog && h > 0) { prog.style.width = (scrollY / h * 100) + "%"; }
  }, { passive: true });

  // Reveal on scroll with animated counters.
  function count(el) {
    var n = +el.dataset.n, s = el.dataset.s || "", t0 = null;
    requestAnimationFrame(function f(ts) {
      t0 = t0 || ts;
      var p = Math.min((ts - t0) / 1400, 1);
      el.textContent = Math.round(n * (1 - Math.pow(1 - p, 3))) + s;
      if (p < 1) { requestAnimationFrame(f); }
    });
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) { return; }
      e.target.classList.add("in");
      var c = $("[data-n]", e.target);
      if (c) { count(c); }
      io.unobserve(e.target);
    });
  }, { threshold: 0.15 });
  $$(".card, .step, .it, .rv").forEach(function (el, i) {
    el.classList.add("rv");
    el.style.transitionDelay = (i % 4) * 90 + "ms";
    io.observe(el);
  });

  // Spotlight and 3D tilt on cards.
  $$(".card").forEach(function (c) {
    c.addEventListener("pointermove", function (e) {
      var r = c.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
      c.style.setProperty("--x", x + "px");
      c.style.setProperty("--y", y + "px");
      c.style.transform = "perspective(700px) rotateX(" + ((y / r.height - 0.5) * -8) + "deg) rotateY(" + ((x / r.width - 0.5) * 8) + "deg)";
    });
    c.addEventListener("pointerleave", function () { c.style.transform = ""; });
  });

  // Magnetic primary buttons.
  $$(".btn.p").forEach(function (b) {
    b.addEventListener("pointermove", function (e) {
      var r = b.getBoundingClientRect();
      b.style.transform = "translate(" + ((e.clientX - r.left - r.width / 2) * 0.15) + "px," + ((e.clientY - r.top - r.height / 2) * 0.25) + "px)";
    });
    b.addEventListener("pointerleave", function () { b.style.transform = ""; });
  });

  // Demo videos: autoplay while visible, pause when scrolled away, manual pause is respected.
  $$(".device").forEach(function (dev) {
    var v = $("video", dev), btn = $(".vplay", dev), manual = false;
    if (!v || !btn) { return; }
    var sync = function () { dev.classList.toggle("paused", v.paused); };
    v.addEventListener("play", sync);
    v.addEventListener("pause", sync);
    btn.onclick = function () {
      manual = !v.paused;
      if (v.paused) { v.play().catch(function () { /* blocked */ }); } else { v.pause(); }
    };
    if (!matchMedia("(prefers-reduced-motion:reduce)").matches) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting && !manual) { v.play().catch(function () { /* blocked */ }); }
          else if (!e.isIntersecting) { v.pause(); }
        });
      }, { threshold: 0.4 }).observe(dev);
    }
    sync();
  });

  // Showcase tabs: switch between demo videos (hidden panels pause automatically).
  $$(".sctab").forEach(function (tab) {
    tab.onclick = function () {
      $$(".sctab").forEach(function (t) {
        var on = t === tab;
        t.classList.toggle("on", on);
        t.setAttribute("aria-selected", String(on));
      });
      $$(".scp").forEach(function (p) { p.hidden = p.id !== tab.dataset.t; });
    };
  });

  // Live website preview: load the embedded page only after a click.
  var liveBtn = $("#liveload");
  if (liveBtn) {
    liveBtn.onclick = function () {
      // Push the embedded page's scrollbar out of the clipped frame (width of this browser's scrollbar).
      root.style.setProperty("--sbw", Math.max(0, innerWidth - root.clientWidth) + "px");
      var frame = $("iframe[data-src]");
      frame.src = frame.dataset.src;
      $(".device.live").classList.add("loaded");
    };
  }

  // Project filter.
  $$("#flt .pill").forEach(function (b) {
    b.onclick = function () {
      $$("#flt .pill").forEach(function (x) { x.classList.remove("on"); });
      b.classList.add("on");
      $$("#pj .card").forEach(function (c) {
        c.classList.toggle("hide", b.dataset.f !== "all" && c.dataset.c !== b.dataset.f);
      });
    };
  });

  // Contact form: sends via Web3Forms when a key is configured, otherwise opens the mail client.
  var form = $("#cf");
  if (form) {
    var fstatus = $("#fs"), fbtn = $("#cb"), fok = $("#fok");
    form.onsubmit = function (e) {
      e.preventDefault();
      var el = form.elements, topic = el.topic.value, key = window.NEURO_FORM_KEY;
      if (!key) {
        var body = "Name: " + el["name"].value + "\nE-Mail: " + el.mail.value + "\n\n" + el.msg.value;
        location.href = "mailto:" + (window.NEURO_CONTACT_EMAIL || "") + "?subject=" + encodeURIComponent("Anfrage: " + topic) + "&body=" + encodeURIComponent(body);
        fstatus.textContent = "Ihr E-Mail-Programm wurde geöffnet – bitte dort absenden.";
        return;
      }
      var payload = { access_key: key, subject: "Neue Anfrage über die Website: " + topic, name: el["name"].value, email: el.mail.value, topic: topic, message: el.msg.value };
      if (el.botcheck.checked) { payload.botcheck = true; }
      form.classList.add("busy"); fbtn.disabled = true; fstatus.textContent = "";
      fetch("https://api.web3forms.com/submit", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(payload) })
        .then(function (r) { return r.json(); })
        .then(function (j) {
          if (!j.success) { throw new Error(j.message || "error"); }
          fok.classList.add("show"); form.reset();
        })
        .catch(function () { fstatus.textContent = "Senden fehlgeschlagen. Bitte versuchen Sie es erneut oder schreiben Sie direkt per E-Mail."; })
        .then(function () { form.classList.remove("busy"); fbtn.disabled = false; });
    };
    var fclose = $("#fclose");
    if (fclose) { fclose.onclick = function () { fok.classList.remove("show"); }; }
  }

  // Google Maps: load the embed only after an explicit click (privacy).
  var mapBtn = $("#mapbtn");
  if (mapBtn) {
    mapBtn.onclick = function () {
      var f = document.createElement("iframe");
      f.src = "https://www.google.com/maps?q=" + encodeURIComponent(mapBtn.dataset.q) + "&output=embed&z=11";
      f.title = "Karte";
      f.loading = "lazy";
      f.referrerPolicy = "no-referrer-when-downgrade";
      f.style.cssText = "width:100%;height:100%;border:0";
      $("#map").replaceChildren(f);
    };
  }

  // AI assistant widget (opt-in; talks to the Cloudflare Worker).
  var cbtn = $("#cbtn"), panel = $("#cpanel");
  if (cbtn && panel) {
    var history = [], busy = false, consented = false, replies = 0;
    try { consented = sessionStorage.getItem("chat-ok") === "1"; } catch (e) { /* ignore */ }
    var msgs = $("#cmsgs"), cform = $("#cform"), cin = $("#cin"), chips = $("#cchips");
    var add = function (cls, text) {
      var d = document.createElement("div");
      d.className = "m " + cls;
      d.textContent = text;
      msgs.appendChild(d);
      msgs.scrollTop = msgs.scrollHeight;
      return d;
    };
    var ready = function () {
      $("#cgate").hidden = true; msgs.hidden = false; cform.hidden = false; chips.hidden = history.length > 0;
      if (!msgs.children.length) {
        add("bot", "Hallo! Ich bin der KI-Assistent von NoMoreManual. Beschreiben Sie kurz Ihr Anliegen, dann gebe ich Ihnen eine erste Einschätzung.");
      }
      cin.focus();
    };
    var toggle = function (open) {
      panel.hidden = !open;
      cbtn.setAttribute("aria-expanded", String(open));
      if (open && consented) { ready(); }
    };
    var send = function (text) {
      text = text.trim();
      if (!text || busy) { return; }
      busy = true; chips.hidden = true;
      add("user", text);
      history.push({ role: "user", content: text });
      var typing = add("bot typing", "");
      typing.innerHTML = "<i></i><i></i><i></i>";
      var url = window.NEURO_CHAT_URL;
      var req = url
        ? fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ messages: history.slice(-10) }) })
          .then(function (r) {
            if (r.ok) { return r.json(); }
            return r.json().catch(function () { return {}; }).then(function (j) { throw new Error(j.detail || r.status); });
          })
          .then(function (j) { return j.reply; })
        : Promise.resolve("Demo-Modus: Der Chatbot-Server ist noch nicht verbunden.");
      req.then(function (reply) {
        typing.remove(); add("bot", reply); history.push({ role: "assistant", content: reply });
        replies += 1;
        if (replies >= 3 && !msgs.querySelector(".cta")) {
          var link = document.createElement("a");
          link.className = "m cta"; link.href = "kontakt.html"; link.textContent = "Kostenloses Erstgespräch anfragen →";
          msgs.appendChild(link); msgs.scrollTop = msgs.scrollHeight;
        }
      }).catch(function (err) {
        var code = err.name === "TypeError" ? "keine Verbindung, URL oder CORS prüfen" : (/^\d+$/.test(err.message) ? "Fehler " : "") + err.message;
        typing.remove(); add("bot err", "Der Assistent ist gerade nicht erreichbar (" + code + "). Bitte nutzen Sie das Kontaktformular.");
      }).then(function () { busy = false; });
    };
    cbtn.onclick = function () { toggle(panel.hidden); };
    $("#cx").onclick = function () { toggle(false); };
    $("#cstart").onclick = function () {
      consented = true;
      try { sessionStorage.setItem("chat-ok", "1"); } catch (e) { /* ignore */ }
      ready();
    };
    cform.onsubmit = function (e) { e.preventDefault(); send(cin.value); cin.value = ""; };
    $$("#cchips button").forEach(function (b) { b.onclick = function () { send(b.textContent); }; });
    addEventListener("keydown", function (e) { if (e.key === "Escape" && !panel.hidden) { toggle(false); } });
  }

  // Interactive particle network background.
  var cv = $("#bg");
  if (!cv) { return; }
  var cx = cv.getContext("2d"), P = [], m = { x: -999, y: -999 }, W, H;
  var reduce = matchMedia("(prefers-reduced-motion:reduce)").matches;
  function resize() {
    W = cv.width = innerWidth; H = cv.height = innerHeight; P = [];
    var n = Math.min(90, Math.floor(W * H / 16000));
    for (var i = 0; i < n; i++) {
      P.push({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - 0.5) * 0.4, vy: (Math.random() - 0.5) * 0.4 });
    }
  }
  resize();
  addEventListener("resize", resize);
  addEventListener("pointermove", function (e) { m.x = e.clientX; m.y = e.clientY; });
  (function draw() {
    cx.clearRect(0, 0, W, H);
    var col = getComputedStyle(root).getPropertyValue("--a").trim() || "#6ee7ff";
    cx.fillStyle = col; cx.strokeStyle = col;
    for (var i = 0; i < P.length; i++) {
      var p = P[i];
      if (!reduce) { p.x += p.vx; p.y += p.vy; }
      if (p.x < 0 || p.x > W) { p.vx *= -1; }
      if (p.y < 0 || p.y > H) { p.vy *= -1; }
      var dx = p.x - m.x, dy = p.y - m.y, d = Math.hypot(dx, dy);
      if (d < 140 && !reduce) { p.x += dx / d * 1.2; p.y += dy / d * 1.2; }
      cx.globalAlpha = 0.7; cx.beginPath(); cx.arc(p.x, p.y, 1.6, 0, 6.3); cx.fill();
      for (var j = i + 1; j < P.length; j++) {
        var q = P[j], l = Math.hypot(p.x - q.x, p.y - q.y);
        if (l < 120) { cx.globalAlpha = (1 - l / 120) * 0.28; cx.beginPath(); cx.moveTo(p.x, p.y); cx.lineTo(q.x, q.y); cx.stroke(); }
      }
      if (d < 180) { cx.globalAlpha = (1 - d / 180) * 0.5; cx.beginPath(); cx.moveTo(p.x, p.y); cx.lineTo(m.x, m.y); cx.stroke(); }
    }
    requestAnimationFrame(draw);
  })();
})();
