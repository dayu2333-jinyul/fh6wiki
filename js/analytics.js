// FH6Wiki — shared GA4 + AdSense (single source of truth)
// Enhanced: scroll depth, time on page, tool interactions (2026-06-28)
(function() {
  'use strict';
  var GA4_ID = 'G-3FCJB1YWCD';
  var ADSENSE_ID = 'ca-pub-1316615621382189';

  // GA4
  var gs = document.createElement('script');
  gs.async = true;
  gs.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA4_ID;
  document.head.appendChild(gs);

  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', GA4_ID);

  // AdSense
  var as = document.createElement('script');
  as.async = true;
  as.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + ADSENSE_ID;
  as.crossOrigin = 'anonymous';
  document.head.appendChild(as);

  // Churnsense
  window.CHURNSENSE_CONFIG = {
    apiHost: "https://churnsense-lake.vercel.app",
    projectId: "7d06ce14-6f73-4d1b-9d12-de9db912fa85",
    userId: (function() {
      var id = localStorage.getItem("cs_uid");
      if (!id) { id = "visitor_" + Date.now() + "_" + Math.random().toString(36).substr(2,6); localStorage.setItem("cs_uid", id); }
      return id;
    })()
  };
  var cs = document.createElement('script');
  cs.async = true;
  cs.src = 'https://churnsense-lake.vercel.app/api/sdk';
  document.head.appendChild(cs);

  // ── Scroll Depth Tracking ──
  (function() {
    var tracked = {25:false,50:false,75:false,100:false};
    var timer = null;
    function calcDepth() {
      var h = document.documentElement;
      var st = h.scrollTop || document.body.scrollTop;
      var sh = h.scrollHeight || document.body.scrollHeight;
      var ch = h.clientHeight;
      if (sh <= ch) return; // no scroll needed
      var pct = Math.round((st + ch) / sh * 100);
      Object.keys(tracked).forEach(function(k) {
        if (!tracked[k] && pct >= parseInt(k)) {
          tracked[k] = true;
          gtag('event', 'scroll_depth', {event_category:'engagement',event_label:k+'%',value:parseInt(k)});
        }
      });
    }
    window.addEventListener('scroll', function() {
      if (timer) clearTimeout(timer);
      timer = setTimeout(calcDepth, 300);
    }, {passive:true});
    calcDepth(); // initial check
  })();

  // ── Time on Page Tracking ──
  (function() {
    var milestones = [30,60,120,300]; // seconds
    var fired = {};
    milestones.forEach(function(s) {
      setTimeout(function() {
        if (!fired[s]) {
          fired[s] = true;
          gtag('event', 'time_on_page', {event_category:'engagement',event_label:s+'s',value:s});
        }
      }, s * 1000);
    });
  })();

  // ── Tool Interaction Tracking ──
  // Credits calculator (tools.html)
  document.addEventListener('DOMContentLoaded', function() {
    var page = document.documentElement.getAttribute('data-page') || '';
    
    // Tuning preset dropdown
    var presetSelect = document.getElementById('presetSelect');
    if (presetSelect) {
      presetSelect.addEventListener('change', function() {
        gtag('event', 'tool_interact', {event_category:'tools',event_label:'tuning_preset',value:this.value});
      });
    }
    
    // Credits calculator
    var creditsInput = document.getElementById('creditsInput');
    if (creditsInput) {
      var calcTimer = null;
      creditsInput.addEventListener('input', function() {
        if (calcTimer) clearTimeout(calcTimer);
        calcTimer = setTimeout(function() {
          gtag('event', 'tool_interact', {event_category:'tools',event_label:'credits_calc',value:parseInt(creditsInput.value)||0});
        }, 2000);
      });
    }
    
    // Map marker clicks
    if (page === 'map') {
      document.addEventListener('click', function(e) {
        var marker = e.target.closest('.leaflet-marker-icon,.marker,.map-marker,[data-marker]');
        if (marker) {
          gtag('event', 'tool_interact', {event_category:'map',event_label:'marker_click'});
        }
      });
    }
    
    // Car comparison tool
    if (page === 'compare') {
      var compareBtn = document.querySelector('[data-action="compare"]');
      if (compareBtn) {
        compareBtn.addEventListener('click', function() {
          gtag('event', 'tool_interact', {event_category:'tools',event_label:'compare_cars'});
        });
      }
    }
    
    // Search usage
    if (page === 'search') {
      var searchInput = document.querySelector('input[type="search"],.search-box input');
      if (searchInput) {
        searchInput.addEventListener('keydown', function(e) {
          if (e.key === 'Enter') {
            gtag('event', 'tool_interact', {event_category:'search',event_label:'search_query'});
          }
        });
      }
    }
  });
})();
