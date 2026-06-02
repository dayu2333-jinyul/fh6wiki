// FH6Wiki shared UI — nav, reveal, skeleton, toast, cmd palette, ToC, particles
(function() {
  'use strict';

  // ═══════════════════════════════════════════════════════════
  // 1. Nav active indicator
  // ═══════════════════════════════════════════════════════════
  var page = document.documentElement.getAttribute('data-page') || '';
  if (page) {
    var links = document.querySelectorAll('.nav-menu a');
    for (var i = 0; i < links.length; i++) {
      if (links[i].getAttribute('data-nav') === page) {
        links[i].classList.add('active');
      }
    }
  }

  // ═══════════════════════════════════════════════════════════
  // 2. Mobile menu toggle
  // ═══════════════════════════════════════════════════════════
  var toggle = document.getElementById('navToggle');
  var menu = document.getElementById('navMenu');
  if (toggle && menu) {
    toggle.addEventListener('click', function() {
      var open = menu.classList.toggle('open');
      toggle.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open);
    });
    menu.querySelectorAll('a').forEach(function(a) {
      a.addEventListener('click', function() {
        menu.classList.remove('open');
        toggle.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
      });
    });
  }

  // ═══════════════════════════════════════════════════════════
  // 3. Back to Top
  // ═══════════════════════════════════════════════════════════
  var btn = document.getElementById('backToTop');
  if (btn) {
    var ticking = false;
    window.addEventListener('scroll', function() {
      if (!ticking) {
        requestAnimationFrame(function() {
          if (window.scrollY > 400) {
            btn.classList.add('visible');
          } else {
            btn.classList.remove('visible');
          }
          ticking = false;
        });
        ticking = true;
      }
    });
    btn.addEventListener('click', function() {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  // ═══════════════════════════════════════════════════════════
  // 4. Scroll-Reveal (IntersectionObserver)
  // ═══════════════════════════════════════════════════════════
  var revealObserver = new IntersectionObserver(function(entries) {
    entries.forEach(function(entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        revealObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -30px 0px' });

  document.querySelectorAll('.reveal').forEach(function(el) {
    revealObserver.observe(el);
  });

  // Fallback: if IntersectionObserver never fires, force-reveal after 1.2s
  setTimeout(function() {
    document.querySelectorAll('.reveal:not(.visible)').forEach(function(el) {
      el.classList.add('visible');
    });
  }, 1200);

  // ═══════════════════════════════════════════════════════════
  // 5. Skeleton loader removal on DOM ready
  // ═══════════════════════════════════════════════════════════
  document.addEventListener('DOMContentLoaded', function() {
    var skeletons = document.querySelectorAll('.skeleton');
    if (skeletons.length) {
      setTimeout(function() {
        skeletons.forEach(function(s, idx) {
          setTimeout(function() {
            s.style.opacity = '0';
            s.style.transition = 'opacity 0.3s';
            setTimeout(function() { s.remove(); }, 300);
          }, idx * 50);
        });
      }, 200);
    }
  });

  // ═══════════════════════════════════════════════════════════
  // 6. Animated Progress Bars (IntersectionObserver)
  // ═══════════════════════════════════════════════════════════
  var barObserver = new IntersectionObserver(function(entries) {
    entries.forEach(function(entry) {
      if (entry.isIntersecting) {
        entry.target.classList.add('animated');
        barObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.3 });

  document.querySelectorAll('.bar-animated, .perf-bar-fill').forEach(function(el) {
    barObserver.observe(el);
  });

  // ═══════════════════════════════════════════════════════════
  // 7. 3D Card Tilt
  // ═══════════════════════════════════════════════════════════
  document.querySelectorAll('.tilt-card').forEach(function(card) {
    card.addEventListener('mousemove', function(e) {
      var rect = card.getBoundingClientRect();
      var x = e.clientX - rect.left;
      var y = e.clientY - rect.top;
      var centerX = rect.width / 2;
      var centerY = rect.height / 2;
      var rotateX = ((y - centerY) / centerY) * -8;
      var rotateY = ((x - centerX) / centerX) * 8;
      card.style.transform = 'perspective(800px) rotateX(' + rotateX + 'deg) rotateY(' + rotateY + 'deg) scale3d(1.02,1.02,1.02)';
    });
    card.addEventListener('mouseleave', function() {
      card.style.transform = 'perspective(800px) rotateX(0) rotateY(0) scale3d(1,1,1)';
    });
  });

  // ═══════════════════════════════════════════════════════════
  // 8. Toast Notification System
  // ═══════════════════════════════════════════════════════════
  var toastContainer = document.createElement('div');
  toastContainer.className = 'toast-container';
  toastContainer.id = 'toastContainer';
  document.body.appendChild(toastContainer);

  window.fh6Toast = function(msg) {
    var t = document.createElement('div');
    t.className = 'toast';
    t.textContent = msg;
    toastContainer.appendChild(t);
    setTimeout(function() { t.remove(); }, 3100);
  };

  // ═══════════════════════════════════════════════════════════
  // 9. Command Palette (Ctrl+K / Cmd+K)
  // ═══════════════════════════════════════════════════════════
  var cmdItems = [
    { icon: '🏠', title: 'Home', desc: 'FH6 Wiki homepage', url: '/' },
    { icon: '🏎️', title: 'Car List', desc: 'Full vehicle database — 60 cars', url: '/cars' },
    { icon: '🗺️', title: 'Map', desc: 'Interactive map with all locations', url: '/map' },
    { icon: '📖', title: 'Beginner Guide', desc: 'New player walkthrough', url: '/beginner-guide' },
    { icon: '📚', title: 'Guides', desc: 'Complete guides & walkthroughs', url: '/guides' },
    { icon: '⚖️', title: 'Compare Cars', desc: 'Side-by-side car comparison', url: '/compare-cars' },
    { icon: '⬇️', title: 'Download', desc: 'Get FH6 on all platforms', url: '/download' },
    { icon: '💻', title: 'Requirements', desc: 'System requirements', url: '/requirements' },
    { icon: '🛠️', title: 'Tools', desc: 'Calculators & planners', url: '/tools' },
    { icon: '❓', title: 'FAQ', desc: 'Frequently asked questions', url: '/faq' },
    { icon: '📧', title: 'Contact', desc: 'Get in touch', url: '/contact' },
    { icon: '📰', title: 'News', desc: 'Latest FH6 updates', url: '/news' },
    { icon: '👥', title: 'Community', desc: 'Join the FH6 community', url: '/community' }
  ];

  var cmdOverlay = document.createElement('div');
  cmdOverlay.className = 'cmd-overlay';
  cmdOverlay.innerHTML =
    '<div class="cmd-palette">' +
    '<div class="cmd-input-wrap">' +
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>' +
    '<input class="cmd-input" type="text" placeholder="Search pages..." autocomplete="off">' +
    '<span class="cmd-kbd">ESC</span>' +
    '</div>' +
    '<div class="cmd-results"></div>' +
    '</div>';
  document.body.appendChild(cmdOverlay);

  var cmdInput = cmdOverlay.querySelector('.cmd-input');
  var cmdResults = cmdOverlay.querySelector('.cmd-results');
  var activeIdx = -1;

  function renderResults(query) {
    var q = query.toLowerCase().trim();
    var filtered = cmdItems.filter(function(item) {
      return !q || item.title.toLowerCase().indexOf(q) !== -1 || item.desc.toLowerCase().indexOf(q) !== -1 || item.url.toLowerCase().indexOf(q) !== -1;
    });
    if (!filtered.length) {
      cmdResults.innerHTML = '<div class="cmd-empty">No results found</div>';
      activeIdx = -1;
      return;
    }
    cmdResults.innerHTML = filtered.map(function(item, idx) {
      return '<div class="cmd-result' + (idx === 0 ? ' active' : '') + ' data-url="' + item.url + '">' +
        '<span class="cmd-icon">' + item.icon + '</span>' +
        '<div><div class="cmd-title">' + item.title + '</div><div class="cmd-desc">' + item.desc + '</div></div>' +
        '</div>';
    }).join('');
    activeIdx = 0;
    bindResultEvents();
  }

  function bindResultEvents() {
    var results = cmdResults.querySelectorAll('.cmd-result');
    results.forEach(function(r, i) {
      r.addEventListener('click', function() {
        var url = r.getAttribute('data-url');
        if (url) window.location.href = url;
      });
      r.addEventListener('mouseenter', function() {
        setActive(i);
      });
    });
  }

  function setActive(idx) {
    var results = cmdResults.querySelectorAll('.cmd-result');
    results.forEach(function(r) { r.classList.remove('active'); });
    if (results[idx]) {
      results[idx].classList.add('active');
      results[idx].scrollIntoView({ block: 'nearest' });
    }
    activeIdx = idx;
  }

  function openCmd() {
    cmdOverlay.classList.add('open');
    cmdInput.value = '';
    renderResults('');
    setTimeout(function() { cmdInput.focus(); }, 100);
  }

  function closeCmd() {
    cmdOverlay.classList.remove('open');
    activeIdx = -1;
  }

  cmdOverlay.addEventListener('click', function(e) {
    if (e.target === cmdOverlay) closeCmd();
  });

  cmdInput.addEventListener('input', function() {
    renderResults(cmdInput.value);
  });

  cmdInput.addEventListener('keydown', function(e) {
    var results = cmdResults.querySelectorAll('.cmd-result');
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setActive(Math.min(activeIdx + 1, results.length - 1));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setActive(Math.max(activeIdx - 1, 0));
    } else if (e.key === 'Enter') {
      e.preventDefault();
      if (results[activeIdx]) results[activeIdx].click();
    } else if (e.key === 'Escape') {
      closeCmd();
    }
  });

  document.addEventListener('keydown', function(e) {
    if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
      e.preventDefault();
      if (cmdOverlay.classList.contains('open')) { closeCmd(); }
      else { openCmd(); }
    }
    if (e.key === 'Escape' && cmdOverlay.classList.contains('open')) {
      closeCmd();
    }
  });

  // Mobile FAB triggers palette
  var fab = document.querySelector('.fab-search');
  if (fab) {
    fab.addEventListener('click', openCmd);
  }

  // ═══════════════════════════════════════════════════════════
  // 10. ToC Scroll Spy
  // ═══════════════════════════════════════════════════════════
  var tocLinks = document.querySelectorAll('.toc-sidebar a');
  var tocHeadings = [];
  tocLinks.forEach(function(link) {
    var href = link.getAttribute('href');
    if (href && href.indexOf('#') === 0) {
      var target = document.getElementById(href.slice(1));
      if (target) tocHeadings.push({ link: link, target: target });
    }
  });

  if (tocHeadings.length) {
    var tocSpyTicking = false;
    window.addEventListener('scroll', function() {
      if (!tocSpyTicking) {
        requestAnimationFrame(function() {
          var scrollPos = window.scrollY + 120;
          var activeLink = null;
          tocHeadings.forEach(function(h) {
            if (h.target.offsetTop <= scrollPos) activeLink = h.link;
          });
          tocLinks.forEach(function(l) { l.classList.remove('active'); });
          if (activeLink) activeLink.classList.add('active');
          tocSpyTicking = false;
        });
        tocSpyTicking = true;
      }
    });
  }

  // ═══════════════════════════════════════════════════════════
  // 11. Mobile Bottom Nav
  // ═══════════════════════════════════════════════════════════
  if (window.innerWidth <= 768) {
    var mobileNav = document.createElement('nav');
    mobileNav.className = 'mobile-nav';
    var navItems = [
      { icon: '🏠', label: 'Home', href: '/', nav: 'home' },
      { icon: '🏎️', label: 'Cars', href: '/cars', nav: 'cars' },
      { icon: '🗺️', label: 'Map', href: '/map', nav: 'map' },
      { icon: '⚖️', label: 'Compare', href: '/compare-cars', nav: 'compare' },
      { icon: '📚', label: 'More', href: '/guides', nav: 'guides' }
    ];
    mobileNav.innerHTML = navItems.map(function(item) {
      var cls = (page === item.nav) ? ' active' : '';
      return '<a href="' + item.href + '"' + cls + '><span class="mb-icon">' + item.icon + '</span>' + item.label + '</a>';
    }).join('');
    document.body.appendChild(mobileNav);
  }

  // ═══════════════════════════════════════════════════════════
  // 12. Hero Particle Canvas
  // ═══════════════════════════════════════════════════════════
  var hero = document.querySelector('.hero');
  if (hero) {
    var canvas = document.createElement('canvas');
    canvas.id = 'heroParticles';
    hero.style.position = 'relative';
    hero.style.overflow = 'hidden';
    hero.insertBefore(canvas, hero.firstChild);

    var ctx = canvas.getContext('2d');
    var particles = [];
    var PARTICLE_COUNT = 50;
    var w, h;

    function resize() {
      w = canvas.width = hero.offsetWidth;
      h = canvas.height = hero.offsetHeight;
    }
    resize();
    window.addEventListener('resize', function() { resize(); });

    for (var p = 0; p < PARTICLE_COUNT; p++) {
      particles.push({
        x: Math.random() * w,
        y: Math.random() * h,
        r: Math.random() * 1.5 + 0.5,
        vx: (Math.random() - 0.5) * 0.4,
        vy: (Math.random() - 0.5) * 0.3,
        alpha: Math.random() * 0.5 + 0.2
      });
    }

    function animate() {
      if (!hero.contains(canvas)) return;
      ctx.clearRect(0, 0, w, h);

      for (var i = 0; i < particles.length; i++) {
        var pt = particles[i];
        pt.x += pt.vx;
        pt.y += pt.vy;

        if (pt.x < 0) pt.x = w;
        if (pt.x > w) pt.x = 0;
        if (pt.y < 0) pt.y = h;
        if (pt.y > h) pt.y = 0;

        ctx.beginPath();
        ctx.arc(pt.x, pt.y, pt.r, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(255,107,53,' + pt.alpha + ')';
        ctx.fill();

        // Trails
        ctx.beginPath();
        ctx.arc(pt.x - pt.vx * 4, pt.y - pt.vy * 4, pt.r * 0.6, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(255,140,90,' + (pt.alpha * 0.4) + ')';
        ctx.fill();
      }

      // Connect nearby particles
      for (var i = 0; i < particles.length; i++) {
        for (var j = i + 1; j < particles.length; j++) {
          var dx = particles[i].x - particles[j].x;
          var dy = particles[i].y - particles[j].y;
          var dist = Math.sqrt(dx * dx + dy * dy);
          if (dist < 100) {
            ctx.beginPath();
            ctx.moveTo(particles[i].x, particles[i].y);
            ctx.lineTo(particles[j].x, particles[j].y);
            ctx.strokeStyle = 'rgba(255,107,53,' + (0.06 * (1 - dist / 100)) + ')';
            ctx.lineWidth = 0.5;
            ctx.stroke();
          }
        }
      }

      requestAnimationFrame(animate);
    }
    animate();
  }

})();
