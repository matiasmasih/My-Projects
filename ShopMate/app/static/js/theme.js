/**
 * ShopMate - Theme Toggle
 * Switches between light and dark mode and saves the preference.
 * The initial theme is applied by an inline script in base.html
 * (saved preference, else the OS prefers-color-scheme setting).
 */
(function () {
  var toggle = document.getElementById('themeToggle');
  if (!toggle) return;

  function syncPressed() {
    var dark = document.documentElement.getAttribute('data-theme') === 'dark';
    toggle.setAttribute('aria-pressed', dark ? 'true' : 'false');
  }
  syncPressed();

  toggle.addEventListener('click', function () {
    var current = document.documentElement.getAttribute('data-theme') || 'light';
    var next = current === 'light' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', next);
    try {
      localStorage.setItem('theme', next);
    } catch (e) { /* storage unavailable: theme just won't persist */ }
    syncPressed();
  });
})();
