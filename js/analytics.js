// FH6Wiki — shared GA4 + AdSense + Cookie Consent (GDPR + Google CMP)
// Enhanced: scroll depth, time on page, tool interactions (2026-08-10)
(function() {
  'use strict';
  var GA4_ID = 'G-3FCJB1YWCD';
  var ADSENSE_ID = 'ca-pub-1316615621382189';
  var CONSENT_KEY = 'fh6wiki_cookie_consent';

  // Google-certified CMP (required for personalized ads with EU/UK traffic)
  window.googlefc = window.googlefc || [];
  window.googlefc.push({__Consent_Management_Platform__: true});
  var fc = document.createElement('script');
  fc.async = true;
  fc.src = 'https://fundingchoicesmessages.google.com/i/' + ADSENSE_ID + '?ers=1';
  document.head.appendChild(fc);

  function loadGA4() {
    var gs = document.createElement('script');
    gs.async = true;
    gs.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA4_ID;
    document.head.appendChild(gs);
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', GA4_ID);
    return gtag;
  }

  function loadAdSense() {
    var as = document.createElement('script');
    as.async = true;
    as.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + ADSENSE_ID;
    as.crossOrigin = 'anonymous';
    document.head.appendChild(as);
  }

  // Cookie consent check
  var consent = localStorage.getItem(CONSENT_KEY);
  if (consent === 'accepted') {
    var gtag = loadGA4();
    loadAdSense();
  } else if (consent === 'rejected') {
    // No tracking, no ads
    var gtag = function(){};
  } else {
    // No decision yet — show banner, defer tracking
    var gtag = function(){};
    showConsentBanner();
  }

  function showConsentBanner() {
    var css = document.createElement('style');
    css.textContent = '#cookie-banner{position:fixed;bottom:0;left:0;right:0;background:#1a1a2e;color:#e0e0e0;padding:16px 24px;z-index:99999;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;font-size:14px;line-height:1.5;box-shadow:0 -4px 20px rgba(0,0,0,0.3);border-top:2px solid #ff6b35;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}#cookie-banner a{color:#ff6b35;text-decoration:underline}#cookie-banner .cb-buttons{display:flex;gap:10px;flex-shrink:0}#cookie-banner button{padding:10px 20px;border:none;border-radius:6px;cursor:pointer;font-size:14px;font-weight:600;transition:opacity 0.2s}#cookie-banner button:hover{opacity:0.85}#cookie-banner .cb-accept{background:#ff6b35;color:#fff}#cookie-banner .cb-reject{background:transparent;color:#999;border:1px solid #555}@media(max-width:600px){#cookie-banner{flex-direction:column;text-align:center;padding:14px 16px}#cookie-banner .cb-buttons{width:100%;justify-content:center}}';
    document.head.appendChild(css);

    var banner = document.createElement('div');
    banner.id = 'cookie-banner';
    banner.innerHTML = '<span>This site uses cookies for analytics and ads. By clicking accept you consent to Google Analytics and AdSense cookies. <a href="/privacy-policy">Privacy Policy</a></span><span class="cb-buttons"><button class="cb-accept" id="cb-accept">Accept All</button><button class="cb-reject" id="cb-reject">Reject</button></span>';
    document.body.appendChild(banner);

    document.getElementById('cb-accept').onclick = function() {
      localStorage.setItem(CONSENT_KEY, 'accepted');
      banner.remove();
      css.remove();
      loadGA4();
      loadAdSense();
      setTimeout(initScrollTracking, 500);
      setTimeout(initTimeTracking, 500);
    };
    document.getElementById('cb-reject').onclick = function() {
      localStorage.setItem(CONSENT_KEY, 'rejected');
      banner.remove();
      css.remove();
    };
  }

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
  function initScrollTracking() {
    var tracked = {25:false,50:false,75:false,100:false};
    var timer = null;
    function calcDepth() {
      var h = document.documentElement;
      var st = h.scrollTop || document.body.scrollTop;
      var sh = h.scrollHeight || document.body.scrollHeight;
      var ch = h.clientHeight;
      if (sh <= ch) return;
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
    calcDepth();
  }

  // ── Time on Page Tracking ──
  function initTimeTracking() {
    var milestones = [30,60,120,300];
    var fired = {};
    milestones.forEach(function(s) {
      setTimeout(function() {
        if (!fired[s]) {
          fired[s] = true;
          gtag('event', 'time_on_page', {event_category:'engagement',event_label:s+'s',value:s});
        }
      }, s * 1000);
    });
  }

  // Start tracking if consent already given
  if (consent === 'accepted') {
    initScrollTracking();
    initTimeTracking();
  }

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
