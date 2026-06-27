// FH6Wiki — shared GA4 + AdSense (single source of truth)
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
})();
