// Minimal GDPR cookie consent banner — ponytail: 1 self-contained file, no external deps
(function() {
  var KEY = 'fh6wiki_cookie_consent';
  if (localStorage.getItem(KEY) === 'accepted') return;

  var banner = document.createElement('div');
  banner.id = 'cookie-consent-banner';
  banner.innerHTML =
    '<div style="position:fixed;bottom:0;left:0;right:0;background:#1a1a2e;color:#ccc;padding:16px 24px;z-index:99999;display:flex;align-items:center;justify-content:center;gap:16px;flex-wrap:wrap;font-size:14px;box-shadow:0 -2px 12px rgba(0,0,0,0.3);">' +
    '<span>This site uses cookies for analytics and advertising. By continuing, you agree to our <a href="/privacy-policy" style="color:#ff6b35;text-decoration:underline;">Privacy Policy</a>.</span>' +
    '<button id="cookie-consent-accept" style="background:#ff6b35;color:#fff;border:none;padding:8px 20px;border-radius:4px;cursor:pointer;font-weight:600;white-space:nowrap;">Accept</button>' +
    '</div>';
  document.body.appendChild(banner);

  document.getElementById('cookie-consent-accept').addEventListener('click', function() {
    localStorage.setItem(KEY, 'accepted');
    banner.remove();
  });
})();
