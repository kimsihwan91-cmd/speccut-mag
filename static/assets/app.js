/* SPECCUT — 테마 전환 · 브랜드/큐레이션 필터 · 읽기 진행 바 (의존성 0) */
(function () {
  'use strict';

  var root = document.documentElement;
  var STORAGE_KEY = 'speccut-theme';

  // ---------------- theme ----------------
  function effectiveTheme() {
    var attr = root.getAttribute('data-theme');
    if (attr === 'light' || attr === 'dark') return attr;
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  function syncThemeButton() {
    var btn = document.querySelector('[data-theme-toggle]');
    if (!btn) return;
    var next = effectiveTheme() === 'dark' ? '라이트' : '다크';
    btn.setAttribute('aria-label', next + ' 모드로 전환');
    btn.setAttribute('title', next + ' 모드로 전환');
  }

  var themeBtn = document.querySelector('[data-theme-toggle]');
  if (themeBtn) {
    syncThemeButton();
    themeBtn.addEventListener('click', function () {
      var next = effectiveTheme() === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem(STORAGE_KEY, next); } catch (e) {}
      syncThemeButton();
    });
    if (window.matchMedia) {
      var mq = window.matchMedia('(prefers-color-scheme: dark)');
      var onChange = function () { if (!root.getAttribute('data-theme')) syncThemeButton(); };
      if (mq.addEventListener) mq.addEventListener('change', onChange);
      else if (mq.addListener) mq.addListener(onChange);
    }
  }

  // ---------------- filter ----------------
  var grid = document.getElementById('articleGrid');
  if (grid) {
    var cards = Array.prototype.slice.call(grid.querySelectorAll('.article-card'));
    var pills = Array.prototype.slice.call(document.querySelectorAll('.pill[data-filter]'));
    var countEl = document.getElementById('filterCount');
    var emptyEl = document.getElementById('emptyState');
    var jumpTiles = Array.prototype.slice.call(document.querySelectorAll('[data-filter-jump]'));
    var resetBtns = Array.prototype.slice.call(document.querySelectorAll('[data-filter-reset]'));
    var current = 'all';

    function labelOf(key) {
      var p = pills.filter(function (x) { return x.getAttribute('data-filter') === key; })[0];
      if (!p) return key;
      return p.textContent.replace(/\s*\d+\s*$/, '').trim();
    }

    function matches(card, key) {
      if (key === 'all') return true;
      var list = (card.getAttribute('data-filters') || '').split(/\s+/);
      return list.indexOf(key) !== -1;
    }

    function applyFilter(key, opts) {
      opts = opts || {};
      current = key;
      var shown = 0;
      cards.forEach(function (card) {
        var ok = matches(card, key);
        if (ok) { card.removeAttribute('hidden'); shown += 1; }
        else { card.setAttribute('hidden', ''); }
      });
      pills.forEach(function (p) {
        p.setAttribute('aria-pressed', p.getAttribute('data-filter') === key ? 'true' : 'false');
      });
      if (countEl) countEl.textContent = (key === 'all' ? '전체 ' : labelOf(key) + ' ') + shown + '편';
      if (emptyEl) {
        if (shown === 0) emptyEl.removeAttribute('hidden');
        else emptyEl.setAttribute('hidden', '');
      }
      if (opts.scroll) {
        var target = document.getElementById('articles');
        if (target) target.scrollIntoView({ behavior: opts.instant ? 'auto' : 'smooth', block: 'start' });
      }
    }

    pills.forEach(function (p) {
      p.addEventListener('click', function () { applyFilter(p.getAttribute('data-filter')); });
    });
    resetBtns.forEach(function (b) {
      b.addEventListener('click', function () { applyFilter('all'); });
    });
    jumpTiles.forEach(function (t) {
      t.addEventListener('click', function () { applyFilter(t.getAttribute('data-filter-jump'), { scroll: true }); });
    });

    window.SPECCUT = {
      applyFilter: applyFilter,
      getState: function () {
        return {
          filter: current,
          visible: cards.filter(function (c) { return !c.hasAttribute('hidden'); }).map(function (c) { return c.getAttribute('data-article'); }),
          total: cards.length,
          countText: countEl ? countEl.textContent : '',
          emptyShown: emptyEl ? !emptyEl.hasAttribute('hidden') : false
        };
      }
    };
  }

  // ---------------- reading progress ----------------
  var bar = document.getElementById('progress');
  if (bar) {
    var tick = function () {
      var doc = document.documentElement;
      var max = doc.scrollHeight - window.innerHeight;
      var pct = max > 0 ? Math.min(100, Math.max(0, (window.scrollY / max) * 100)) : 0;
      bar.style.width = pct.toFixed(1) + '%';
    };
    window.addEventListener('scroll', tick, { passive: true });
    window.addEventListener('resize', tick);
    tick();
  }
})();
