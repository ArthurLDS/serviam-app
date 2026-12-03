(function () {
  // Only the entry page loads this script. Explicit locale URLs never redirect.
  const url = new URL(location.href);
  if (url.searchParams.get('lang') === 'en') return;
  const preferences = navigator.languages && navigator.languages.length
    ? navigator.languages : [navigator.language];
  for (const preference of preferences) {
    const tag = String(preference || '').trim().toLowerCase();
    const base = tag.split('-')[0];
    let path;
    switch (base) {
      case 'en': return;
      case 'pt': path = /^pt-pt(?:-|$)/.test(tag) ? 'pt-pt/' : 'pt-br/'; break;
      case 'es': path = 'es/'; break;
      case 'it': path = 'it/'; break;
      case 'la': path = 'la/'; break;
      case 'sv': path = 'sv/'; break;
      default: continue;
    }
    const target = new URL(path, url);
    target.search = url.search;
    target.hash = url.hash;
    location.replace(target.href);
    return;
  }
  // English is already rendered, including when JavaScript is unavailable.
})();
