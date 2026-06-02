// FH6Wiki car list — filter, sort, i18n-aware rendering
(function() {
  'use strict';

  // ── State ──
  var ALL_CARS = [];
  var activeClass = new Set(['S2','S1','A','B','C']);
  var activeDrive = new Set(['AWD','RWD','FWD']);
  var currentSort = { key: 'pi', dir: 'desc' };
  var currentView = 'table';
  var CLASS_ORDER = { 'C':1, 'B':2, 'A':3, 'S1':4, 'S2':5 };
  var _langPack = window.fh6LangPack || null;

  // ── i18n helper ──
  function t(key, fallback) {
    return (_langPack && _langPack[key] !== undefined) ? _langPack[key] : fallback;
  }

  // ── Build headers & sort dropdown (rebuilt on lang change) ──
  var HEADER_KEYS = [
    { key: 'name', label: 'cars_table_th_model', fb: 'Model' },
    { key: 'brand', label: 'cars_th_brand', fb: 'Brand' },
    { key: 'year', label: 'cars_table_th_year', fb: 'Year' },
    { key: 'class', label: 'cars_table_th_class', fb: 'Class' },
    { key: 'drivetrain', label: 'cars_th_drive', fb: 'Drive' },
    { key: 'power', label: 'cars_th_power', fb: 'Power' },
    { key: 'weight', label: 'cars_th_weight', fb: 'Weight' },
    { key: 'speed', label: 'cars_th_speed', fb: 'Speed' },
    { key: 'handling', label: 'cars_th_handling', fb: 'Handling' },
    { key: 'acceleration', label: 'cars_th_accel', fb: 'Accel' },
    { key: 'pi', label: 'cars_th_pi', fb: 'PI' }
  ];

  var SORT_OPTIONS = [
    { val: 'pi-desc', label: 'cars_sort_pi_desc', fb: 'PI (High→Low)' },
    { val: 'pi-asc', label: 'cars_sort_pi_asc', fb: 'PI (Low→High)' },
    { val: 'speed-desc', label: 'cars_sort_speed_desc', fb: 'Speed (High→Low)' },
    { val: 'handling-desc', label: 'cars_sort_handling_desc', fb: 'Handling (High→Low)' },
    { val: 'acceleration-desc', label: 'cars_sort_accel_desc', fb: 'Accel (High→Low)' },
    { val: 'name-asc', label: 'cars_sort_name_asc', fb: 'Name (A→Z)' },
    { val: 'name-desc', label: 'cars_sort_name_desc', fb: 'Name (Z→A)' },
    { val: 'class-desc', label: 'cars_sort_class_desc', fb: 'Class (High→Low)' },
    { val: 'class-asc', label: 'cars_sort_class_asc', fb: 'Class (Low→High)' },
    { val: 'power-desc', label: 'cars_sort_power_desc', fb: 'Power (High→Low)' }
  ];

  function buildHeaders() {
    var tr = document.querySelector('.car-table thead tr');
    if (!tr) return;
    var h = '';
    for (var i = 0; i < HEADER_KEYS.length; i++) {
      var hk = HEADER_KEYS[i];
      h += '<th data-sort="' + hk.key + '" data-i18n="' + hk.label + '" onclick="window._carsSetSort(\'' + hk.key + '\')">' + t(hk.label, hk.fb) + '</th>';
    }
    tr.innerHTML = h;
    updateSortHeaders();
  }

  function buildSortDropdown() {
    var sel = document.getElementById('sortSelect');
    if (!sel) return;
    var h = '';
    for (var i = 0; i < SORT_OPTIONS.length; i++) {
      var o = SORT_OPTIONS[i];
      h += '<option value="' + o.val + '">' + t(o.label, o.fb) + '</option>';
    }
    sel.innerHTML = h;
    sel.value = currentSort.key + '-' + currentSort.dir;
  }

  function updateSortHeaders() {
    var ths = document.querySelectorAll('.car-table th');
    for (var i = 0; i < ths.length; i++) {
      ths[i].classList.remove('sorted');
      var arrow = ths[i].querySelector('.sort-arrow');
      if (arrow) arrow.remove();
      if (ths[i].getAttribute('data-sort') === currentSort.key) {
        ths[i].classList.add('sorted');
        ths[i].innerHTML += ' <span class="sort-arrow">' + (currentSort.dir === 'desc' ? '▼' : '▲') + '</span>';
      }
    }
  }

  function refreshUI(pack) {
    if (pack) _langPack = pack;
    buildHeaders();
    buildSortDropdown();
    buildChips();
    applyFilters();
  }

  // ── Chips ──
  function buildChips() {
    var classes = ['S2','S1','A','B','C'];
    var cg = document.getElementById('classChipGroup');
    if (cg) {
      var h = '<span class="chip-label">' + t('cars_filter_class','Class') + '</span>';
      var allOn = classes.every(function(c){ return activeClass.has(c); });
      h += '<span class="chip chip-all' + (allOn ? ' on' : '') + '" onclick="window._carsToggleAllChips(\'class\')">' + t('cars_filter_all','All') + '</span>';
      for (var i = 0; i < classes.length; i++) {
        h += '<span class="chip' + (activeClass.has(classes[i]) ? ' on' : '') + '" data-val="' + classes[i] + '" onclick="window._carsToggleChip(\'class\',\'' + classes[i] + '\',this)">' + classes[i] + '</span>';
      }
      cg.innerHTML = h;
    }

    var drives = ['AWD','RWD','FWD'];
    var dg = document.getElementById('driveChipGroup');
    if (dg) {
      var dh = '<span class="chip-label">' + t('cars_filter_drivetrain','Drivetrain') + '</span>';
      var allOnD = drives.every(function(d){ return activeDrive.has(d); });
      dh += '<span class="chip chip-all' + (allOnD ? ' on' : '') + '" onclick="window._carsToggleAllChips(\'drive\')">' + t('cars_filter_all','All') + '</span>';
      for (var j = 0; j < drives.length; j++) {
        dh += '<span class="chip' + (activeDrive.has(drives[j]) ? ' on' : '') + '" data-val="' + drives[j] + '" onclick="window._carsToggleChip(\'drive\',\'' + drives[j] + '\',this)">' + drives[j] + '</span>';
      }
      dg.innerHTML = dh;
    }
  }

  window._carsToggleChip = function(group, val, el) {
    var set = group === 'class' ? activeClass : activeDrive;
    if (set.has(val)) { set.delete(val); el.classList.remove('on'); }
    else { set.add(val); el.classList.add('on'); }
    updateAllChip(group);
    applyFilters();
  };

  window._carsToggleAllChips = function(group) {
    var set = group === 'class' ? activeClass : activeDrive;
    var allVals = group === 'class' ? ['S2','S1','A','B','C'] : ['AWD','RWD','FWD'];
    var allOn = allVals.every(function(v){ return set.has(v); });
    set.clear();
    if (!allOn) { for (var i = 0; i < allVals.length; i++) set.add(allVals[i]); }
    buildChips();
    applyFilters();
  };

  function updateAllChip(group) {
    var set = group === 'class' ? activeClass : activeDrive;
    var allVals = group === 'class' ? ['S2','S1','A','B','C'] : ['AWD','RWD','FWD'];
    var allOn = allVals.every(function(v){ return set.has(v); });
    var groupEl = group === 'class' ? document.getElementById('classChipGroup') : document.getElementById('driveChipGroup');
    if (!groupEl) return;
    var allChip = groupEl.querySelector('.chip-all');
    if (allChip) { allChip.classList.toggle('on', allOn); }
  }

  // ── Sorting ──
  window._carsSetSort = function(key) {
    if (currentSort.key === key) {
      currentSort.dir = currentSort.dir === 'asc' ? 'desc' : 'asc';
    } else {
      currentSort.key = key;
      currentSort.dir = (key === 'name' || key === 'brand') ? 'asc' : 'desc';
    }
    document.getElementById('sortSelect').value = key + '-' + currentSort.dir;
    updateSortHeaders();
    applyFilters();
  };

  function parseNum(raw) {
    var m = raw.match(/([\d,]+)/);
    return m ? parseInt(m[1].replace(/,/g,'')) : 0;
  }

  function sortCars(cars) {
    var k = currentSort.key;
    var d = currentSort.dir === 'desc' ? -1 : 1;
    return cars.sort(function(a, b) {
      var va, vb;
      if (k === 'name') { va = a.name.toLowerCase(); vb = b.name.toLowerCase(); return va < vb ? -d : va > vb ? d : 0; }
      if (k === 'brand') { va = a.brand.toLowerCase(); vb = b.brand.toLowerCase(); return va < vb ? -d : va > vb ? d : 0; }
      if (k === 'class') { va = CLASS_ORDER[a.class] || 0; vb = CLASS_ORDER[b.class] || 0; return (va - vb) * d; }
      if (k === 'drivetrain') { va = a.drivetrain; vb = b.drivetrain; return va < vb ? -d : va > vb ? d : 0; }
      if (k === 'power') return (parseNum(a.power) - parseNum(b.power)) * d;
      if (k === 'weight') return (parseNum(a.weight) - parseNum(b.weight)) * d;
      if (k === 'year') return (parseInt(a.year) - parseInt(b.year)) * d;
      return (parseFloat(a[k]) - parseFloat(b[k])) * d;
    });
  }

  // ── Filtering ──
  function applyFilters() {
    var searchEl = document.getElementById('searchInput');
    var query = searchEl ? searchEl.value.toLowerCase().trim() : '';
    var sel = document.getElementById('sortSelect');
    if (sel) {
      var sortVal = sel.value;
      var parts = sortVal.split('-');
      currentSort.key = parts[0];
      currentSort.dir = parts[1] || 'desc';
    }
    updateSortHeaders();

    var filtered = [];
    for (var i = 0; i < ALL_CARS.length; i++) {
      var c = ALL_CARS[i];
      if (query && c.name.toLowerCase().indexOf(query) === -1 && c.brand.toLowerCase().indexOf(query) === -1) continue;
      if (!activeClass.has(c.class)) continue;
      if (!activeDrive.has(c.drivetrain)) continue;
      filtered.push(c);
    }

    sortCars(filtered);
    renderView(filtered);

    var badge = document.getElementById('resultBadge');
    if (badge) badge.innerHTML = '<strong>' + filtered.length + '</strong> / ' + ALL_CARS.length;
    var emptyEl = document.getElementById('emptyState');
    if (emptyEl) emptyEl.style.display = filtered.length ? 'none' : 'block';
  }

  // ── Rendering ──
  function classBadge(cls) {
    return '<span class="badge badge-' + cls.toLowerCase() + '">' + cls + '</span>';
  }

  function perfBar(val) {
    var n = parseFloat(val) || 0;
    var c = n >= 9 ? 'bar-fill-s' : n >= 7.5 ? 'bar-fill-a' : n >= 6 ? 'bar-fill-b' : 'bar-fill-c';
    return '<span class="bar-mini"><span class="bar-mini-fill bar-animated ' + c + '" style="--bar-width:' + ((n/10)*100) + '%"></span></span>' + val;
  }

  function renderTable(cars) {
    var rows = '';
    for (var i = 0; i < cars.length; i++) {
      var c = cars[i];
      rows += '<tr>' +
        '<td><a href="vehicles/' + c.slug + '">' + c.name + '</a></td>' +
        '<td>' + c.brand + '</td>' +
        '<td>' + c.year + '</td>' +
        '<td>' + classBadge(c.class) + '</td>' +
        '<td>' + c.drivetrain + '</td>' +
        '<td>' + c.power + '</td>' +
        '<td>' + c.weight + '</td>' +
        '<td>' + perfBar(c.speed) + '</td>' +
        '<td>' + perfBar(c.handling) + '</td>' +
        '<td>' + perfBar(c.acceleration) + '</td>' +
        '<td><span class="pi-val">' + c.pi + '</span></td>' +
        '</tr>';
    }
    var tbody = document.getElementById('carTableBody');
    if (tbody) tbody.innerHTML = rows;
  }

  function renderCards(cars) {
    var h = '';
    for (var i = 0; i < cars.length; i++) {
      var c = cars[i];
      h += '<a href="vehicles/' + c.slug + '" class="car-card tilt-card reveal" style="text-decoration:none;color:inherit;">' +
        '<div class="cc-top"><div><p class="cc-name">' + c.name + '</p><div class="cc-brand">' + c.brand + ' &middot; ' + c.year + '</div></div>' + classBadge(c.class) + '</div>' +
        '<div class="cc-specs"><div><span>' + t('cars_th_drive','Drive') + '</span> ' + c.drivetrain + '</div><div><span>' + t('cars_th_power','Power') + '</span> ' + c.power + '</div><div><span>' + t('cars_th_weight','Weight') + '</span> ' + c.weight + '</div><div><span>' + t('cars_th_pi','PI') + '</span> <strong style="color:#ff6b35">' + c.pi + '</strong></div></div>' +
        '<div class="cc-ratings">' +
          '<div class="ccr"><div class="ccr-val" style="color:' + (c.speed>=9?'#2ecc71':c.speed>=7.5?'#f1c40f':'#e74c3c') + '">' + c.speed + '</div><div class="ccr-label">' + t('cars_th_speed','Speed') + '</div></div>' +
          '<div class="ccr"><div class="ccr-val" style="color:' + (c.handling>=9?'#2ecc71':c.handling>=7.5?'#f1c40f':'#e74c3c') + '">' + c.handling + '</div><div class="ccr-label">' + t('cars_th_handling','Handling') + '</div></div>' +
          '<div class="ccr"><div class="ccr-val" style="color:' + (c.acceleration>=9?'#2ecc71':c.acceleration>=7.5?'#f1c40f':'#e74c3c') + '">' + c.acceleration + '</div><div class="ccr-label">' + t('cars_th_accel','Accel') + '</div></div>' +
        '</div></a>';
    }
    var cv = document.getElementById('cardView');
    if (cv) cv.innerHTML = h;
  }

  function renderView(cars) {
    var tv = document.getElementById('tableView');
    var cv = document.getElementById('cardView');
    if (currentView === 'table') {
      if (tv) tv.style.display = 'block';
      if (cv) cv.style.display = 'none';
      renderTable(cars);
    } else {
      if (tv) tv.style.display = 'none';
      if (cv) cv.style.display = 'grid';
      renderCards(cars);
    }
  }

  window._carsSetView = function(view, el) {
    currentView = view;
    var btns = document.querySelectorAll('.view-btn');
    for (var i = 0; i < btns.length; i++) btns[i].classList.remove('active');
    if (el) el.classList.add('active');
    applyFilters();
  };

  window._carsApplyFilters = function() { applyFilters(); };

  // ── Init ──
  function init() {
    // Register listener BEFORE fetch, so language switches during load are captured
    if (window.fh6OnLangChange) {
      window.fh6OnLangChange(function(lang, pack) {
        console.log('[cars] lang change listener fired:', lang);
        _langPack = pack;
        refreshUI(pack);
        console.log('[cars] refreshUI complete');
      });
      console.log('[cars] lang change listener registered');
    }

    fetch('js/car-data.json')
      .then(function(r) { return r.json(); })
      .then(function(data) {
        ALL_CARS = data;
        _langPack = window.fh6LangPack || _langPack;
        refreshUI();
        document.getElementById('app').style.display = 'block';
      })
      .catch(function(err) {
        console.warn('Failed to load car data:', err);
      });
  }

  // DOM elements already parsed — init immediately
  init();
})();
