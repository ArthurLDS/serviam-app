(function () {
  const key = 'serviam.appearance';
  const root = document.documentElement;
  const media = window.matchMedia('(prefers-color-scheme: dark)');
  const meta = document.querySelector('meta[name="theme-color"]');
  let select;
  let mode = 'system';

  function readPreference() {
    try { return localStorage.getItem(key); }
    catch (_) { return null; }
  }

  function apply(value) {
    mode = value === 'light' || value === 'dark' ? value : 'system';
    if (mode === 'system') delete root.dataset.theme;
    else root.dataset.theme = mode;
    const dark = mode === 'dark' || (mode === 'system' && media.matches);
    if (meta) meta.content = dark ? '#12181F' : '#F6F2EB';
    if (select) select.value = mode;
  }

  apply(readPreference());

  document.addEventListener('DOMContentLoaded', function () {
    select = document.getElementById('appearance');
    if (!select) return;
    select.value = mode;
    select.addEventListener('change', function () {
      apply(select.value);
      try {
        if (mode === 'system') localStorage.removeItem(key);
        else localStorage.setItem(key, mode);
      } catch (_) { /* The selection still works in this page. */ }
    });
    select.parentElement.hidden = false;
  });

  const onSystemChange = function () { if (mode === 'system') apply(mode); };
  if (media.addEventListener) media.addEventListener('change', onSystemChange);
  else if (media.addListener) media.addListener(onSystemChange);
  window.addEventListener('storage', function (event) {
    if (event.key === key || event.key === null) apply(readPreference());
  });
})();
