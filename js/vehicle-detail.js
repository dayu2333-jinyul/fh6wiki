// FH6Wiki vehicle detail renderer — i18n-aware, JSON-driven
(function() {
  'use strict';

  var vehicleData = null;
  var currentLang = window.fh6Lang || 'en';

  function t(node, fallback) {
    if (node === null || node === undefined) return fallback || '';
    if (typeof node === 'string') return node;
    if (node[currentLang] !== undefined) return node[currentLang];
    if (node.en !== undefined) return node.en;
    return fallback || '';
  }

  function renderBreadcrumb() {
    var d = vehicleData;
    return '<a href="../index" data-i18n="breadcrumb_home">Home</a> &rsaquo; ' +
      '<a href="../cars" data-i18n="cars_breadcrumb">Car List</a> &rsaquo; ' +
      d.brand + ' &rsaquo; ' + t(d.name);
  }

  function renderHero() {
    var d = vehicleData;
    return '<div class="vehicle-hero-img">' +
      '<picture><source srcset="../images/vehicles/' + d.image.replace('.jpg','.webp').replace('.png','.webp') + '" type="image/webp">' +
	      '<img src="../images/vehicles/' + d.image + '" alt="' + t(d.name) + '" loading="lazy" decoding="async" width="1280" height="720"></picture>' +
      '</div>' +
      '<div class="vehicle-hero-info">' +
      '<h1>' + t(d.name) + '</h1>' +
      '<p class="subtitle">' + t(d.description) + '</p>' +
      '<div class="vehicle-stat-grid">' +
        '<div class="vehicle-stat"><div class="stat-val">' + d.class + '</div><div class="stat-label" data-i18n="cars_table_th_class">Class</div></div>' +
        '<div class="vehicle-stat"><div class="stat-val">' + d.drivetrain + '</div><div class="stat-label" data-i18n="cars_th_drive">Drivetrain</div></div>' +
        '<div class="vehicle-stat"><div class="stat-val">' + d.power + '</div><div class="stat-label" data-i18n="cars_th_power">Power</div></div>' +
        '<div class="vehicle-stat"><div class="stat-val">' + d.year + '</div><div class="stat-label" data-i18n="vehicle_stat_year">Model Year</div></div>' +
        '<div class="vehicle-stat"><div class="stat-val">' + d.weight + '</div><div class="stat-label" data-i18n="cars_th_weight">Weight</div></div>' +
        '<div class="vehicle-stat"><div class="stat-val">' + t(d.engine) + '</div><div class="stat-label" data-i18n="vehicle_stat_engine">Engine</div></div>' +
      '</div></div>';
  }

  function renderSpecs() {
    var rows = '';
    var specs = vehicleData.specs;
    for (var i = 0; i < specs.length; i++) {
      rows += '<tr><td>' + t(specs[i].spec) + '</td><td>' + specs[i].value + '</td><td>' + t(specs[i].notes) + '</td></tr>';
    }
    return '<table>' +
      '<tr><th data-i18n="vehicle_th_spec">Spec</th><th data-i18n="vehicle_th_value">Value</th><th data-i18n="vehicle_th_notes">Notes</th></tr>' +
      rows + '</table>';
  }

  function renderProsCons() {
    var pros = '', cons = '';
    var dp = vehicleData.pros, dc = vehicleData.cons;
    for (var i = 0; i < dp.length; i++) pros += '<li>' + t(dp[i]) + '</li>';
    for (var j = 0; j < dc.length; j++) cons += '<li>' + t(dc[j]) + '</li>';
    return '<div class="pro-con-grid">' +
      '<div class="pro-con pros"><h3 data-i18n="vehicle_label_pros">Pros</h3><ul>' + pros + '</ul></div>' +
      '<div class="pro-con cons"><h3 data-i18n="vehicle_label_cons">Cons</h3><ul>' + cons + '</ul></div>' +
      '</div>';
  }

  function renderTuning() {
    var cards = '';
    var tuning = vehicleData.tuning;
    for (var i = 0; i < tuning.length; i++) {
      var card = tuning[i];
      var rows = '';
      for (var j = 0; j < card.rows.length; j++) {
        var row = card.rows[j];
        rows += '<div class="kv-row"><span>' + t(row.key) + '</span>' + row.value + '</div>';
      }
      cards += '<div class="tuning-card"><h3>' + t(card.title) + '</h3>' + rows + '</div>';
    }
    return '<div class="tuning-grid">' + cards + '</div>';
  }

  function renderAcquisition() {
    var cards = '';
    var acq = vehicleData.acquisition;
    for (var i = 0; i < acq.length; i++) {
      cards += '<div class="info-card">' +
        '<div class="info-card-head">' + t(acq[i].title) + '</div>' +
        '<div class="info-card-body"><p>' + t(acq[i].body) + '</p></div>' +
        '</div>';
    }
    return '<div class="info-card-grid">' + cards + '</div>';
  }

  function renderEvents() {
    var rows = '';
    var events = vehicleData.events;
    for (var i = 0; i < events.length; i++) {
      rows += '<tr><td>' + t(events[i].type) + '</td><td class="hl">' + t(events[i].rating) + '</td><td>' + t(events[i].notes) + '</td></tr>';
    }
    return '<table>' +
      '<tr><th data-i18n="vehicle_th_event">Event Type</th><th data-i18n="vehicle_th_rating">Rating</th><th data-i18n="vehicle_th_notes">Notes</th></tr>' +
      rows + '</table>';
  }

  function renderRelatedGuides() {
    var cards = '';
    var guides = vehicleData.relatedGuides;
    for (var i = 0; i < guides.length; i++) {
      cards += '<a href="' + guides[i].url + '" class="related-card"><h4>' + t(guides[i].title) + '</h4><p>' + t(guides[i].description) + '</p></a>';
    }
    return '<div class="related-grid">' + cards + '</div>';
  }

  function renderMapLocations() {
    var cards = '';
    var locs = vehicleData.mapLocations;
    for (var i = 0; i < locs.length; i++) {
      cards += '<a href="' + locs[i].url + '" class="related-card"><h4>' + t(locs[i].title) + '</h4><p>' + t(locs[i].description) + '</p></a>';
    }
    return '<div class="related-grid">' + cards + '</div>';
  }

  function renderParas(list) {
    var s = '';
    for (var i = 0; i < list.length; i++) s += '<p>' + t(list[i]) + '</p>';
    return s;
  }

  function renderSimilar() {
    var cards = '';
    var similar = vehicleData.similarCars;
    for (var i = 0; i < similar.length; i++) {
      var c = similar[i];
      cards += '<a href="' + c.slug + '" class="related-card"><h4>' + c.name + '</h4><p>' + c.meta + '</p></a>';
    }
    return '<div class="related-grid">' + cards + '</div>';
  }

  function applyI18nLabels() {
    var pack = window.fh6LangPack;
    if (!pack) return;
    var els = document.querySelectorAll('[data-i18n]');
    for (var i = 0; i < els.length; i++) {
      var key = els[i].getAttribute('data-i18n');
      if (pack[key] !== undefined && els[i].children.length === 0) {
        els[i].textContent = pack[key];
      }
    }
  }

  function renderAll() {
    if (!vehicleData) return;
    currentLang = window.fh6Lang || currentLang;

    var bc = document.getElementById('breadcrumb');
    if (bc) bc.innerHTML = renderBreadcrumb();

    var hero = document.getElementById('vehicle-hero');
    if (hero) hero.innerHTML = renderHero();

    var el;
    el = document.getElementById('content-specs'); if (el) el.innerHTML = renderSpecs();
    el = document.getElementById('content-pros-cons'); if (el) el.innerHTML = renderProsCons();
    el = document.getElementById('content-tuning'); if (el) el.innerHTML = renderTuning();
    el = document.getElementById('content-acquisition'); if (el) el.innerHTML = renderAcquisition();
    el = document.getElementById('content-events'); if (el) el.innerHTML = renderEvents();

    el = document.getElementById('content-related');
    if (el) {
      el.innerHTML = renderRelatedGuides();
      var show = vehicleData.relatedGuides.length > 0;
      el.style.display = show ? '' : 'none';
      var prev = el.previousElementSibling;
      if (prev && prev.tagName === 'H2') prev.style.display = show ? '' : 'none';
    }

    el = document.getElementById('content-map');
    if (el) {
      el.innerHTML = renderMapLocations();
      var s2 = vehicleData.mapLocations.length > 0;
      el.style.display = s2 ? '' : 'none';
      var p2 = el.previousElementSibling;
      if (p2 && p2.tagName === 'H2') p2.style.display = s2 ? '' : 'none';
    }

    el = document.getElementById('content-history'); if (el) el.innerHTML = renderParas(vehicleData.history);
    el = document.getElementById('content-driving'); if (el) el.innerHTML = renderParas(vehicleData.drivingImpressions);
    el = document.getElementById('content-upgrade'); if (el) el.innerHTML = renderParas(vehicleData.upgradeGuide);
    el = document.getElementById('content-tips'); if (el) el.innerHTML = renderParas(vehicleData.drivingTips);
    el = document.getElementById('content-similar'); if (el) el.innerHTML = renderSimilar();

    // Update <title> and meta
    var name = t(vehicleData.name);
    document.title = name + ' FH6 Guide — Specs, Tuning & Review | FH6 Wiki';
    var metaDesc = document.querySelector('meta[name="description"]');
    if (metaDesc) {
      metaDesc.setAttribute('content',
        'Forza Horizon 6 ' + name + ' — ' + vehicleData.power + ', ' +
        t(vehicleData.engine) + ', ' + vehicleData.drivetrain +
        ' — complete guide with specs, tuning setup, best events, and in-game review.');
    }

    applyI18nLabels();
  }

  function init() {
    var path = window.location.pathname;
    var slug = 'bugatti-bolide';
    var m = path.match(/\/vehicles?\/([a-z0-9-]+)/i);
    if (m) slug = m[1];

    var xhr = new XMLHttpRequest();
    xhr.open('GET', '../data/' + slug + '.json', true);
    xhr.onload = function() {
      if (xhr.status >= 200 && xhr.status < 300) {
        try {
          vehicleData = JSON.parse(xhr.responseText);
          currentLang = window.fh6Lang || 'en';
          renderAll();
        } catch(e) { console.warn('Vehicle JSON parse error:', e); }
      }
    };
    xhr.onerror = function() { console.warn('Failed to load vehicle data'); };
    xhr.send();

    if (window.fh6OnLangChange) {
      window.fh6OnLangChange(function(lang) {
        currentLang = lang;
        renderAll();
      });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
