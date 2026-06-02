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
})();
