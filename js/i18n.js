// FH6Wiki i18n — multi-language engine
(function() {
  'use strict';

  var SUPPORTED = ['en','zh','ja','ko','de','es','fr','pt'];
  var DEFAULT = 'en';
  var loaded = {};
  var current = DEFAULT;

  function loadLang(lang, callback) {
    if (loaded[lang]) return callback(null, loaded[lang]);
    // Use preloaded keys (inlined in HTML) to skip XHR for default language
    if (lang === DEFAULT && window.__i18nPreload) {
      loaded[lang] = window.__i18nPreload;
      return callback(null, loaded[lang]);
    }
    var xhr = new XMLHttpRequest();
    xhr.open('GET', '/lang/' + lang + '.json', true);
    xhr.onload = function() {
      if (xhr.status >= 200 && xhr.status < 300) {
        try {
          loaded[lang] = JSON.parse(xhr.responseText);
          callback(null, loaded[lang]);
        } catch(e) { callback(e); }
      } else {
        callback(new Error('Failed to load /lang/' + lang + '.json'));
      }
    };
    xhr.onerror = function() { callback(new Error('Network error')); };
    xhr.send();
  }

  function apply(pack) {
    var els = document.querySelectorAll('[data-i18n]');
    for (var i = 0; i < els.length; i++) {
      var key = els[i].getAttribute('data-i18n');
      if (pack[key] !== undefined && els[i].children.length === 0) {
        els[i].textContent = pack[key];
      }
    }

    els = document.querySelectorAll('[data-i18n-placeholder]');
    for (var j = 0; j < els.length; j++) {
      var k = els[j].getAttribute('data-i18n-placeholder');
      if (pack[k] !== undefined) els[j].placeholder = pack[k];
    }

    els = document.querySelectorAll('[data-i18n-title]');
    for (var j2 = 0; j2 < els.length; j2++) {
      var k2 = els[j2].getAttribute('data-i18n-title');
      if (pack[k2] !== undefined) els[j2].title = pack[k2];
    }

    els = document.querySelectorAll('[data-i18n-aria]');
    for (var j3 = 0; j3 < els.length; j3++) {
      var k3 = els[j3].getAttribute('data-i18n-aria');
      if (pack[k3] !== undefined) els[j3].setAttribute('aria-label', pack[k3]);
    }

    els = document.querySelectorAll('[data-i18n-html]');
    for (var j4 = 0; j4 < els.length; j4++) {
      var k4 = els[j4].getAttribute('data-i18n-html');
      if (pack[k4] !== undefined) els[j4].innerHTML = pack[k4];
    }

    document.documentElement.lang = current;
  }

  window.fh6SetLang = function(lang) {
    if (SUPPORTED.indexOf(lang) === -1) lang = DEFAULT;
    console.log('[i18n] fh6SetLang called:', lang);

    loadLang(lang, function(err, pack) {
      if (err) { console.warn('i18n:', err.message); return; }
      console.log('[i18n] lang pack loaded, applying:', lang, Object.keys(pack).length + ' keys');
      current = lang;
      window.fh6Lang = lang;
      window.fh6LangPack = pack;
      apply(pack);
      var listeners = window._fh6LangListeners;
      if (listeners) {
        console.log('[i18n] firing', listeners.length, 'listeners');
        for (var i = 0; i < listeners.length; i++) listeners[i](lang, pack);
        apply(pack);
      }
    });
  };

  // Preload default lang pack for cache; don't overwrite if user lang already set
  loadLang(DEFAULT, function(err, pack) {
    if (!err && !window.fh6LangPack) { window.fh6LangPack = pack; }
  });

  window.fh6OnLangChange = function(cb) {
    if (!window._fh6LangListeners) window._fh6LangListeners = [];
    window._fh6LangListeners.push(cb);
  };

  // Restore IIFE below handles saved lang; init() kept for any future needs

  // ── Lang switcher UI (shared across all pages) ──
  window.fh6SwitchLang = function(el) {
    var lang = el.getAttribute('data-lang');
    var flag = el.getAttribute('data-flag');
    var label = el.getAttribute('data-label');
    var flagEl = document.getElementById('langFlag');
    var labelEl = document.getElementById('langLabel');
    if (flagEl) flagEl.textContent = flag;
    if (labelEl) labelEl.textContent = label;
    var opts = document.querySelectorAll('#langDropdown .lang-option');
    for (var i = 0; i < opts.length; i++) opts[i].classList.remove('active');
    el.classList.add('active');
    saveLangPref(lang, flag, label);
    updateURL(lang);
    window.fh6SetLang(lang);
    var dd = document.getElementById('langDropdown');
    if (dd) dd.classList.remove('open');
  };

  // Read lang from URL param (?lang=xx), fallback to localStorage, fallback to DEFAULT
  function getLangFromURL() {
    var m = window.location.search.match(/[?&]lang=([a-z]{2})/);
    return m && SUPPORTED.indexOf(m[1]) !== -1 ? m[1] : null;
  }

  function saveLangPref(lang, flag, label) {
    try { localStorage.setItem('fh6wiki-lang', JSON.stringify({lang:lang, flag:flag, label:label})); } catch(e) {}
  }

  function updateURL(lang) {
    var url = new URL(window.location);
    url.searchParams.set('lang', lang);
    window.history.replaceState(null, '', url.toString());
  }

  // Restore lang on load: URL param > localStorage > DEFAULT
  (function() {
    var urlLang = getLangFromURL();
    var lang = urlLang;
    var flag, label;
    try {
      var saved = localStorage.getItem('fh6wiki-lang');
      if (!lang && saved) {
        var data;
        try { data = JSON.parse(saved); } catch(e) { data = { lang: saved }; }
        lang = typeof data === 'string' ? data : data.lang;
        flag = data.flag;
        label = data.label;
      }
    } catch(e) {}
    if (!lang) lang = DEFAULT;

    // Resolve flag/label from DOM if not from localStorage
    if (!flag) {
      var opt = document.querySelector('.lang-option[data-lang="' + lang + '"]');
      if (opt) { flag = opt.getAttribute('data-flag'); label = opt.getAttribute('data-label'); }
    }
    if (flag) {
      var flagEl = document.getElementById('langFlag');
      var labelEl = document.getElementById('langLabel');
      if (flagEl) flagEl.textContent = flag;
      if (labelEl) labelEl.textContent = label;
    }

    saveLangPref(lang, flag, label);
    // Sync URL to match current lang so hreflang URLs resolve correctly
    updateURL(lang);
    window.fh6SetLang(lang);
    var opts = document.querySelectorAll('#langDropdown .lang-option');
    for (var i = 0; i < opts.length; i++) {
      opts[i].classList.toggle('active', opts[i].getAttribute('data-lang') === lang);
    }
  })();

  // Close dropdown on outside click
  document.addEventListener('click', function(e) {
    if (!e.target.closest('.lang-switcher')) {
      var dd = document.getElementById('langDropdown');
      if (dd) dd.classList.remove('open');
    }
  });
})();
