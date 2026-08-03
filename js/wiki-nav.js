(function() {
  'use strict';

  if (!window.WIKI_MANIFEST || !Array.isArray(window.WIKI_MANIFEST)) return;

  var manifest = window.WIKI_MANIFEST;
  var path = location.pathname.replace(/\/$/, '').replace(/\.html$/, '') || '/index';
  if (path === '') path = '/index';

  // Normalize manifest paths
  manifest.forEach(function(p) {
    p.npath = p.path.replace(/\/$/, '').replace(/\.html$/, '') || '/index';
    if (p.npath === '') p.npath = '/index';
  });

  // Find current page
  var current = null;
  for (var i = 0; i < manifest.length; i++) {
    if (manifest[i].npath === path) { current = manifest[i]; break; }
  }

  // ── 1. BREADCRUMBS ──
  function buildBreadcrumbs() {
    var parts = path.split('/').filter(Boolean);
    if (parts[0] === 'index') parts = [];

    var bc = ['<nav class="wn-breadcrumbs" aria-label="Breadcrumb"><ol>'];
    bc.push('<li><a href="/">Home</a></li>');

    var accumulated = '';
    for (var i = 0; i < parts.length; i++) {
      accumulated += '/' + parts[i];
      var label = parts[i].replace(/-/g, ' ').replace(/\b\w/g, function(c) { return c.toUpperCase(); });
      // Common abbreviations
      label = label.replace(/\bFh6\b/gi, 'FH6').replace(/\bNgl\b/gi, 'NGL').replace(/\bAwb\b/gi, 'AWB');
      if (i === parts.length - 1 && current) {
        bc.push('<li aria-current="page">' + current.title + '</li>');
      } else {
        bc.push('<li><a href="' + accumulated + '">' + label + '</a></li>');
      }
    }
    if (parts.length === 0 && current) {
      bc.push('<li aria-current="page">' + current.title + '</li>');
    }
    bc.push('</ol></nav>');
    return bc.join('');
  }

  // ── 2. PREV / NEXT (within same category) ──
  function buildPrevNext() {
    if (!current || !current.category) return '';

    var allInCat = manifest.filter(function(p) {
      return p.category === current.category;
    });
    if (allInCat.length < 3) return '';  // need at least current + 2 others

    // Sort by subcategory then title
    var sortKey = function(p) { return (p.subcategory || '') + p.title; };
    allInCat.sort(function(a, b) { return sortKey(a).localeCompare(sortKey(b)); });

    // Find current position in sorted list
    var idx = -1;
    for (var i = 0; i < allInCat.length; i++) {
      if (allInCat[i].path === current.path) { idx = i; break; }
    }
    if (idx < 0) return '';

    var total = allInCat.length;
    var prev = idx > 0 ? allInCat[idx - 1] : null;
    var next = idx < total - 1 ? allInCat[idx + 1] : null;

    var html = '<nav class="wn-prevnext"><div class="wn-prevnext-inner">';
    if (prev) {
      html += '<a href="' + prev.path + '" class="wn-prev" title="' + prev.title + '"><span class="wn-arrow">&larr;</span><span class="wn-label">Previous</span><span class="wn-title">' + prev.title + '</span></a>';
    } else {
      html += '<span class="wn-prev wn-disabled"></span>';
    }
    html += '<span class="wn-counter">' + (idx + 1) + ' / ' + total + '</span>';
    if (next) {
      html += '<a href="' + next.path + '" class="wn-next" title="' + next.title + '"><span class="wn-label">Next</span><span class="wn-title">' + next.title + '</span><span class="wn-arrow">&rarr;</span></a>';
    } else {
      html += '<span class="wn-next wn-disabled"></span>';
    }
    html += '</div></nav>';
    return html;
  }

  // ── 3. SMART RELATED PAGES ──
  function buildRelated() {
    if (!current) return '';

    // Score candidates by: same category + same subcategory > same category > shared tag > random popular
    var candidates = [];
    var seen = {};
    seen[current.path] = true;

    manifest.forEach(function(p) {
      if (seen[p.path]) return;
      if (p.path === '/index' || p.path === '/about' || p.path === '/contact' ||
          p.path === '/privacy-policy' || p.path === '/terms-of-service' || p.path === '/404') return;

      var score = 0;
      if (p.category === current.category) score += 10;
      if (p.subcategory === current.subcategory) score += 8;
      if (current.tags && p.tags) {
        for (var t = 0; t < current.tags.length; t++) {
          if (p.tags.indexOf(current.tags[t]) !== -1) score += 4;
        }
      }
      // Slight boost for body-related (e.g. both about Bugatti)
      if (current.title && p.title) {
        var words = current.title.split(/\s+/);
        for (var w = 0; w < words.length; w++) {
          if (words[w].length > 3 && p.title.indexOf(words[w]) !== -1) score += 2;
        }
      }

      if (score > 0) {
        candidates.push({ page: p, score: score });
        seen[p.path] = true;
      }
    });

    candidates.sort(function(a, b) { return b.score - a.score; });
    candidates = candidates.slice(0, 10);

    if (candidates.length === 0) return '';

    var html = '<section class="wn-related"><h2>Related Guides</h2><div class="wn-related-grid">';
    candidates.forEach(function(c) {
      html += '<a href="' + c.page.path + '" class="wn-related-card"><h4>' + c.page.title + '</h4>';
      if (c.page.description) html += '<p>' + c.page.description + '</p>';
      html += '</a>';
    });
    html += '</div></section>';
    return html;
  }

  // ── 4. CATEGORY BROWSE LINK ──
  function buildCategoryLink() {
    if (!current || !current.category) return '';
    var catPages = manifest.filter(function(p) { return p.category === current.category; });
    if (catPages.length < 5) return '';

    var label = current.category.replace(/-/g, ' ').replace(/\b\w/g, function(c) { return c.toUpperCase(); });
    if (current.subcategory) {
      label += ' ' + current.subcategory.replace(/-/g, ' ').replace(/\b\w/g, function(c) { return c.toUpperCase(); });
    }
    return '<div class="wn-category-link"><a href="/guides/' + current.category + '">Browse all ' + label + ' (' + catPages.length + ')</a></div>';
  }

  // ── FIND CONTAINER ──
  function findContainer() {
    // Priority: main tag > first .content div after nav > article > last .content > body
    var m = document.querySelector('main');
    if (m) return { el: m, type: 'main' };

    // Check for .content divs (common pattern in non-guide pages)
    var contentDivs = document.querySelectorAll('.content');
    if (contentDivs.length === 1) return { el: contentDivs[0], type: 'div.content' };
    if (contentDivs.length > 1) {
      // Use the first .content that comes after nav
      var nav = document.querySelector('nav');
      for (var i = 0; i < contentDivs.length; i++) {
        if (nav && contentDivs[i].compareDocumentPosition(nav) & Node.DOCUMENT_POSITION_FOLLOWING) {
          return { el: contentDivs[i], type: 'div.content' };
        }
      }
      return { el: contentDivs[0], type: 'div.content[0]' };
    }

    var article = document.querySelector('article');
    if (article) return { el: article, type: 'article' };

    return { el: document.body, type: 'body' };
  }

  // ── INJECT ──
  function inject() {
    var container = findContainer();
    var main = container.el;

    // Breadcrumbs at top of container
    var bc = buildBreadcrumbs();
    var bcEl = document.createElement('div');
    bcEl.innerHTML = bc;
    var bcNode = bcEl.firstElementChild;
    if (main.firstChild) {
      main.insertBefore(bcNode, main.firstChild);
    } else {
      main.appendChild(bcNode);
    }

    // PrevNext after h1
    var pn = buildPrevNext();
    if (pn) {
      var h1 = main.querySelector('h1');
      var pnEl = document.createElement('div');
      pnEl.innerHTML = pn;
      if (h1 && h1.nextSibling) {
        h1.parentNode.insertBefore(pnEl.firstElementChild, h1.nextSibling);
      } else if (h1) {
        h1.parentNode.appendChild(pnEl.firstElementChild);
      } else if (main.firstChild) {
        main.insertBefore(pnEl.firstElementChild, main.firstChild.nextSibling || main.firstChild);
      } else {
        main.appendChild(pnEl.firstElementChild);
      }
    }

    // Replace static .related-articles with dynamic ones, or append
    var existingRelated = document.querySelector('.related-articles');
    var related = buildRelated();
    var catLink = buildCategoryLink();

    if (existingRelated) {
      var wrapper = document.createElement('div');
      wrapper.innerHTML = related + catLink;
      while (wrapper.firstChild) {
        existingRelated.parentNode.insertBefore(wrapper.firstChild, existingRelated);
      }
      existingRelated.remove();
    } else if (related) {
      var footer = document.querySelector('footer, .site-footer, [class*="footer"]');
      var insertPoint = footer ? footer.parentNode : document.body;
      var refNode = footer || null;

      var wrapper2 = document.createElement('div');
      wrapper2.innerHTML = related + catLink;
      while (wrapper2.firstChild) {
        insertPoint.insertBefore(wrapper2.firstChild, refNode);
      }
    }
  }

  // ── STYLES ──
  function injectStyles() {
    var css = [
      '.wn-breadcrumbs { padding: 8px 0 16px; font-size: 13px; color: var(--color-text-muted); }',
      '.wn-breadcrumbs ol { list-style: none; display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }',
      '.wn-breadcrumbs li { display: flex; align-items: center; }',
      '.wn-breadcrumbs li+li::before { content: "/"; margin: 0 6px; color: var(--color-text-dim); }',
      '.wn-breadcrumbs a { color: var(--color-text-muted); text-decoration: none; }',
      '.wn-breadcrumbs a:hover { color: var(--color-primary); }',
      '.wn-breadcrumbs [aria-current] { color: var(--color-text-heading); font-weight: 600; }',

      '.wn-prevnext { margin: 12px 0 24px; padding: 12px 16px; background: var(--color-surface); border: 1px solid var(--color-border); border-radius: 8px; }',
      '.wn-prevnext-inner { display: flex; align-items: center; justify-content: space-between; gap: 12px; }',
      '.wn-prevnext a { display: flex; flex-direction: column; text-decoration: none; color: var(--color-text); flex: 1; min-width: 0; }',
      '.wn-prevnext a:hover { color: var(--color-primary); }',
      '.wn-prevnext .wn-arrow { font-size: 18px; }',
      '.wn-prevnext .wn-label { font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; color: var(--color-text-muted); }',
      '.wn-prevnext .wn-title { font-size: 13px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }',
      '.wn-prevnext .wn-prev { align-items: flex-start; }',
      '.wn-prevnext .wn-next { align-items: flex-end; text-align: right; }',
      '.wn-prevnext .wn-disabled { flex: 1; }',
      '.wn-prevnext .wn-counter { font-size: 12px; color: var(--color-text-dim); white-space: nowrap; flex-shrink: 0; }',

      '.wn-related { margin-top: 48px; padding-top: 32px; border-top: 1px solid var(--color-border); }',
      '.wn-related h2 { font-size: 20px; margin-bottom: 16px; }',
      '.wn-related-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 8px; }',
      '.wn-related-card { display: block; padding: 14px 16px; background: var(--color-surface); border: 1px solid var(--color-border); border-radius: 8px; text-decoration: none; color: var(--color-text); transition: border-color 0.15s; }',
      '.wn-related-card:hover { border-color: var(--color-primary); }',
      '.wn-related-card h4 { font-size: 14px; font-weight: 600; color: var(--color-text-heading); margin-bottom: 4px; }',
      '.wn-related-card p { font-size: 12px; color: var(--color-text-muted); margin: 0; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }',

      '.wn-category-link { text-align: center; margin-top: 20px; }',
      '.wn-category-link a { display: inline-block; padding: 10px 24px; background: var(--color-primary-muted); color: var(--color-primary); border: 1px solid var(--color-primary); border-radius: 6px; text-decoration: none; font-size: 14px; font-weight: 500; transition: background 0.15s; }',
      '.wn-category-link a:hover { background: var(--color-primary); color: #fff; }',

      '@media (max-width: 600px) {',
      '  .wn-prevnext .wn-title { display: none; }',
      '  .wn-related-grid { grid-template-columns: 1fr; }',
      '}'
    ].join('\n');

    var style = document.createElement('style');
    style.textContent = css;
    document.head.appendChild(style);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function() { injectStyles(); inject(); });
  } else {
    injectStyles();
    inject();
  }
})();
