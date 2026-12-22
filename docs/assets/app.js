/* Fatumon — сайт. Без сборки, без зависимостей. Английский — основной язык (решение Ивана 15.12.2026). */
(function () {
  'use strict';

  var ROOT = new URL('..', document.currentScript.src);
  var html = document.documentElement;
  var REDUCED = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var DICT = {};
  var CONFIG = {};   // config.json: числа, которые правятся руками (например, game.languages)
  var LANG = 'en';

  /* ---------- юридические документы (FTM-056, 22.12.2026) ----------
     Условия и Политика лежат по языкам: /terms/ (английский), /terms/<lang>/ (переводы). Интерфейс сайта есть только
     на EN и RU. Правила: ссылки «Условия» и «Политика» в подвале ведут на документ на языке страницы; на странице
     документа шапка показывает язык документа, а переключатель EN | RU открывает этот же документ на выбранном языке. */
  var DOC_KINDS = ['terms', 'privacy'];
  var DOC_LANGS = ['en', 'ru', 'he', 'es', 'pt-BR', 'tr', 'id', 'vi', 'hi', 'fa', 'ar'];
  var DOC = null, DOC_LANG = null;     // на странице документа: 'terms' | 'privacy' и язык текста
  (function () {
    var page = document.body && document.body.getAttribute('data-page');
    if (DOC_KINDS.indexOf(page) < 0) return;
    var art = document.querySelector('article.legal-card[lang]');
    var l = art && art.getAttribute('lang');
    if (DOC_LANGS.indexOf(l) < 0) return;
    DOC = page; DOC_LANG = l;
  })();

  function docUrl(kind, lang) {
    var l = DOC_LANGS.indexOf(lang) >= 0 ? lang : 'en';
    return new URL(kind + '/' + (l === 'en' ? '' : l + '/'), ROOT).href;
  }

  // язык, который «нажат» в шапке: на странице документа — язык документа
  function shownLang() { return DOC_LANG || LANG; }

  // Переключатель и ссылки подвала на Условия/Политику. Вызывается сразу при старте (до загрузки словаря, чтобы
  // ранний клик не увёл на английский документ) и после каждой смены языка.
  function syncLangLinks() {
    document.querySelectorAll('[data-lang]').forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-lang') === shownLang() ? 'true' : 'false');
    });
    var docLang = DOC_LANG || LANG;
    document.querySelectorAll('a[data-i18n="common.footer.terms"], a[data-i18n="common.footer.privacy"]').forEach(function (a) {
      var kind = a.getAttribute('data-i18n') === 'common.footer.terms' ? 'terms' : 'privacy';
      a.setAttribute('href', docUrl(kind, docLang));
      if (docLang !== 'en') a.setAttribute('hreflang', docLang); else a.removeAttribute('hreflang');
    });
  }

  /* ---------- i18n ---------- */
  function detectLang() {
    // страница документа: интерфейс на языке документа (EN или RU), для других языков — английский (основной)
    if (DOC_LANG) return DOC_LANG === 'ru' ? 'ru' : 'en';
    var q = new URLSearchParams(location.search).get('lang');
    if (q === 'ru' || q === 'en') {
      try { localStorage.setItem('lang', q); } catch (e) {}
      return q;
    }
    try {
      var s = localStorage.getItem('lang');
      if (s === 'ru' || s === 'en') return s;
    } catch (e) {}
    var n = (navigator.language || '').toLowerCase();
    return n.indexOf('ru') === 0 ? 'ru' : 'en';
  }

  function cfg(path) {
    return path.split('.').reduce(function (o, k) { return o != null ? o[k] : null; }, CONFIG);
  }

  // «{game.languages}» → число из config.json; «{game.languages|язык|языка|языков}» → форма слова по числу
  var PLURAL_INDEX = { one: 0, few: 1, many: 2 };
  function fill(s) {
    return s.replace(/\{([\w.]+)((?:\|[^|}]*)*)\}/g, function (m, path, forms) {
      var n = cfg(path);
      if (typeof n !== 'number') return m;
      if (!forms) return String(n);
      var list = forms.slice(1).split('|');
      var cat = 'other';
      try { cat = new Intl.PluralRules(LANG).select(n); } catch (e) {}
      var i = PLURAL_INDEX[cat];
      return list[i != null && i < list.length ? i : list.length - 1];
    });
  }

  function t(key) {
    if (!Object.prototype.hasOwnProperty.call(DICT, key)) return null;
    var v = DICT[key];
    if (typeof v === 'string' && v.indexOf('{') >= 0) {
      v = fill(v);
      if (/\{[\w.]+(\|[^}]*)?\}/.test(v)) return null;   // числа нет — остаётся текст из HTML
    }
    return v;
  }

  function applyDict() {
    html.setAttribute('lang', LANG);
    // строка интерфейса внутри блока на языке документа (шапка Условий/Политики): свой lang = язык интерфейса (FTM-062)
    document.querySelectorAll('[data-ui-lang]').forEach(function (el) { el.setAttribute('lang', LANG); });
    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      var v = t(el.getAttribute('data-i18n'));
      if (v != null) el.textContent = v;
    });
    document.querySelectorAll('[data-i18n-html]').forEach(function (el) {
      var v = t(el.getAttribute('data-i18n-html'));
      if (v != null) el.innerHTML = v;
    });
    document.querySelectorAll('[data-i18n-attr]').forEach(function (el) {
      el.getAttribute('data-i18n-attr').split(';').forEach(function (pair) {
        var i = pair.indexOf(':');
        if (i < 0) return;
        var attr = pair.slice(0, i).trim();
        var v = t(pair.slice(i + 1).trim());
        if (v != null) el.setAttribute(attr, v);
      });
    });
    syncLangLinks();
    // длинные тексты (условия, конфиденциальность) лежат в HTML блоками по языку
    document.querySelectorAll('[data-lang-block]').forEach(function (b) {
      b.hidden = b.getAttribute('data-lang-block') !== LANG;
    });
    // якорь (например, /terms/#game) есть в обоих языковых блоках: id получает только видимый
    document.querySelectorAll('[data-anchor]').forEach(function (el) {
      var name = el.getAttribute('data-anchor');
      var blk = el.closest('[data-lang-block]');
      if (!blk || !blk.hidden) el.id = name;
      else if (el.id === name) el.removeAttribute('id');
    });
    document.dispatchEvent(new CustomEvent('fatumon:lang'));
  }

  var configReady = fetch(new URL('config.json', ROOT).href, { cache: 'no-cache' })
    .then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
    .then(function (c) { CONFIG = c || {}; })
    .catch(function () { CONFIG = {}; });

  function loadLang(lang) {
    LANG = lang;
    syncLangLinks();
    var url = new URL('i18n/' + lang + '.json', ROOT);
    var dict = fetch(url.href, { cache: 'no-cache' })
      .then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
      .then(function (d) { DICT = d; })
      .catch(function () { DICT = {}; });
    return Promise.all([dict, configReady])
      .then(function () {
        applyDict();
        html.classList.remove('i18n-loading');
        scrollToHash();
      });
  }

  // после первой подстановки текстов вёрстка меняется (язык, блоки) — довести до якоря ещё раз
  var hashDone = false;
  function scrollToHash() {
    if (hashDone) return;
    hashDone = true;
    if (!location.hash || location.hash.length < 2) return;
    var el = null;
    try { el = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (e) {}
    if (el) el.scrollIntoView({ block: 'start', behavior: 'auto' });
  }

  // на документе не на EN/RU (иврит, испанский…) — в переключателе третья, нажатая кнопка с языком документа
  function addDocLangButton() {
    if (!DOC_LANG || DOC_LANG === 'en' || DOC_LANG === 'ru') return;
    var group = document.querySelector('.head-tools .lang');
    if (!group || group.querySelector('[data-lang="' + DOC_LANG + '"]')) return;
    var sep = document.createElement('span');
    sep.setAttribute('aria-hidden', 'true');
    sep.textContent = '|';
    var b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('data-lang', DOC_LANG);
    b.setAttribute('lang', DOC_LANG);
    b.setAttribute('aria-pressed', 'true');
    b.textContent = DOC_LANG.split('-')[0].toUpperCase();
    group.appendChild(sep);
    group.appendChild(b);
  }

  function initLang() {
    addDocLangButton();
    loadLang(detectLang());
    // в любом случае показать текст не позже чем через 300 мс
    setTimeout(function () { html.classList.remove('i18n-loading'); }, 300);

    document.querySelectorAll('[data-lang]').forEach(function (b) {
      b.addEventListener('click', function () {
        var lang = b.getAttribute('data-lang');
        if (DOC) {
          // страница документа: открыть этот же документ на выбранном языке (якорь сохраняется)
          if (lang === DOC_LANG) return;
          if (lang === 'ru' || lang === 'en') { try { localStorage.setItem('lang', lang); } catch (e) {} }
          location.href = docUrl(DOC, lang) + location.hash;
          return;
        }
        if (lang !== 'ru' && lang !== 'en') return;
        try { localStorage.setItem('lang', lang); } catch (e) {}
        // убрать ?lang из адреса, чтобы выбор не перебивался при перезагрузке
        if (new URLSearchParams(location.search).has('lang')) {
          var u = new URL(location.href);
          u.searchParams.delete('lang');
          history.replaceState(null, '', u.pathname + (u.search || '') + u.hash);
        }
        loadLang(lang);
      });
    });
  }

  /* ---------- навигация ---------- */
  function initNav() {
    var page = document.body.getAttribute('data-page');
    document.querySelectorAll('[data-nav]').forEach(function (a) {
      if (a.getAttribute('data-nav') === page) a.setAttribute('aria-current', 'page');
    });

    var burger = document.querySelector('.burger');
    var nav = document.getElementById('nav');
    if (!burger || !nav) return;

    function setOpen(open) {
      nav.classList.toggle('open', open);
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    }
    burger.addEventListener('click', function () {
      setOpen(!nav.classList.contains('open'));
    });
    document.addEventListener('click', function (e) {
      if (!nav.classList.contains('open')) return;
      if (nav.contains(e.target) || burger.contains(e.target)) return;
      setOpen(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') setOpen(false);
    });
    window.matchMedia('(min-width: 961px)').addEventListener('change', function (m) {
      if (m.matches) setOpen(false);
    });
  }

  /* ---------- звёзды ---------- */
  function initStars() {
    var canvas = document.getElementById('stars');
    if (!canvas) return;
    var ctx = canvas.getContext('2d');
    var N = 70;
    var W, H, CX, CY, R;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var stars = [];
    var raf = 0;
    var pausedAt = 0;

    // Не рисовать звёзды поверх заголовков и текста шапки (замечание 16.12): прямоугольники текста в координатах окна
    var KEEP = 'h1, h2, .tag, .lead, .page-head p, .hero p, .hero-lines li';
    var PAD = 12, boxes = [], boxesDirty = true;
    function measure() {
      boxes = [];
      document.querySelectorAll(KEEP).forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.bottom < -PAD || r.top > H + PAD || !r.width) return;
        boxes.push([r.left - PAD, r.top - PAD, r.right + PAD, r.bottom + PAD]);
      });
      boxesDirty = false;
    }
    function hidden(x, y) {
      for (var k = 0; k < boxes.length; k++) {
        var q = boxes[k];
        if (x > q[0] && x < q[2] && y > q[1] && y < q[3]) return true;
      }
      return false;
    }
    window.addEventListener('scroll', function () { boxesDirty = true; }, { passive: true });

    function resize() {
      boxesDirty = true;
      W = window.innerWidth; H = window.innerHeight;
      canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      CX = W / 2; CY = H / 2;
      R = Math.hypot(CX, CY) + 24;
    }

    function spawn(s, now, initial) {
      s.a = Math.random() * Math.PI * 2;
      s.d = 2500 + Math.random() * 4500;           // полёт 2.5–7 с
      s.t0 = now - (initial ? Math.random() * s.d : 0);
      s.sz = 2 + Math.random();                      // 2–3 px
    }

    function drawStatic() {
      measure();
      ctx.clearRect(0, 0, W, H);
      ctx.fillStyle = '#DCE7FF';
      for (var i = 0; i < N; i++) {
        var a = Math.random() * Math.PI * 2;
        var r = Math.sqrt(Math.random()) * R * 0.95;
        var sx = CX + Math.cos(a) * r, sy = CY + Math.sin(a) * r;
        if (hidden(sx, sy)) continue;
        ctx.globalAlpha = 0.35 + Math.random() * 0.55;
        ctx.beginPath();
        ctx.arc(sx, sy, (2 + Math.random()) / 2, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1;
    }

    function frame(now) {
      if (boxesDirty) measure();
      ctx.clearRect(0, 0, W, H);
      ctx.fillStyle = '#DCE7FF';
      for (var i = 0; i < N; i++) {
        var s = stars[i];
        var p = (now - s.t0) / s.d;
        if (p >= 1) { spawn(s, now, false); p = 0; }
        var e = 0.03 + p * p * 0.97;                 // ускорение к краю
        var x = CX + Math.cos(s.a) * e * R;
        var y = CY + Math.sin(s.a) * e * R;
        if (hidden(x, y)) continue;                  // за текстом шапки звезду не рисуем
        var scale = 0.6 + p * 1.0;                   // .6 → 1.6
        ctx.globalAlpha = Math.min(1, p / 0.18);     // появление из прозрачности
        ctx.beginPath();
        ctx.arc(x, y, s.sz * scale / 2, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1;
      raf = requestAnimationFrame(frame);
    }

    resize();
    window.addEventListener('resize', function () {
      resize();
      if (REDUCED) drawStatic();
    });

    if (REDUCED) { drawStatic(); return; }

    var now0 = performance.now();
    for (var i = 0; i < N; i++) { var s = {}; spawn(s, now0, true); stars.push(s); }
    raf = requestAnimationFrame(frame);

    document.addEventListener('visibilitychange', function () {
      if (document.hidden) {
        cancelAnimationFrame(raf); raf = 0;
        pausedAt = performance.now();
      } else if (!raf) {
        var shift = performance.now() - pausedAt;
        stars.forEach(function (s) { s.t0 += shift; });
        raf = requestAnimationFrame(frame);
      }
    });
  }

  /* ---------- маскот ---------- */
  function initMascot() {
    var svg = document.getElementById('mascot');
    if (!svg) return;
    var pupils = svg.querySelectorAll('.pupil');
    if (!pupils.length) return;
    var EYE_R = 10;
    var MAX = EYE_R * 0.45;
    var touch = window.matchMedia('(hover: none)').matches;
    var cur = { x: 0, y: 0 }, target = { x: 0, y: 0 };
    var raf = 0;

    function setPupils(x, y) {
      var tr = 'translate(' + x.toFixed(2) + ' ' + y.toFixed(2) + ')';
      pupils.forEach(function (p) { p.setAttribute('transform', tr); });
    }

    function tick() {
      cur.x += (target.x - cur.x) * 0.18;
      cur.y += (target.y - cur.y) * 0.18;
      setPupils(cur.x, cur.y);
      if (Math.abs(target.x - cur.x) > 0.02 || Math.abs(target.y - cur.y) > 0.02) {
        raf = requestAnimationFrame(tick);
      } else { raf = 0; }
    }
    function schedule() { if (!raf) raf = requestAnimationFrame(tick); }

    if (REDUCED) return;

    if (!touch) {
      window.addEventListener('pointermove', function (e) {
        var r = svg.getBoundingClientRect();
        var cx = r.left + r.width / 2, cy = r.top + r.height * 0.47;
        var dx = e.clientX - cx, dy = e.clientY - cy;
        var dist = Math.hypot(dx, dy) || 1;
        var f = Math.min(1, dist / 260);
        target.x = dx / dist * MAX * f;
        target.y = dy / dist * MAX * f;
        schedule();
      }, { passive: true });
    } else {
      // «оглядывается»: раз в 1.6–3 с смотрит в случайную сторону
      (function look() {
        var a = Math.random() * Math.PI * 2;
        var m = (0.4 + Math.random() * 0.6) * MAX;
        target.x = Math.cos(a) * m; target.y = Math.sin(a) * m * 0.8;
        schedule();
        setTimeout(look, 1600 + Math.random() * 1400);
      })();
    }

    // моргание каждые ~4 с
    var wrap = svg.closest('.mascot') || svg;
    (function blink() {
      setTimeout(function () {
        wrap.classList.add('blink');
        setTimeout(function () { wrap.classList.remove('blink'); }, 130);
        blink();
      }, 3400 + Math.random() * 1200);
    })();
  }

  /* ---------- старт ---------- */
  function init() {
    initNav();
    initLang();
    initStars();
    initMascot();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
