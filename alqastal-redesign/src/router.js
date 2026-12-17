// Single-file router: #page or #page/anchor. Unknown hashes scroll inside the current page.
(() => {
  const pages = [...document.querySelectorAll('main[data-page]')];
  const keys = pages.map(p => p.dataset.page);
  const navFor = { about: 'about', products: 'products', export: 'export', brands: 'brands' };
  let current = 'home';
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const scrollToId = id => {
    const el = id && document.getElementById(id);
    if (el) {
      const y = el.getBoundingClientRect().top + window.scrollY - (el.id === 'top' ? 0 : 84);
      window.scrollTo({ top: Math.max(0, y), behavior: reduce ? 'auto' : 'smooth' });
    }
    return !!el;
  };

  function go() {
    const raw = decodeURIComponent(location.hash.slice(1));
    const [first, anchor] = raw.split('/');
    if (raw && !keys.includes(first)) { scrollToId(raw); return; }
    const key = keys.includes(first) ? first : 'home';
    if (key !== current) {
      pages.forEach(p => { p.hidden = p.dataset.page !== key; });
      current = key;
      document.title = pages.find(p => p.dataset.page === key).dataset.title;
      document.querySelectorAll('[data-nav]').forEach(a => {
        if (a.dataset.nav === navFor[key]) a.setAttribute('aria-current', 'page');
        else a.removeAttribute('aria-current');
      });
      const dlg = document.querySelector('dialog[open]');
      if (dlg) dlg.close();
      window.scrollTo(0, 0);
    }
    // products/<brand> is handled by the products script; other anchors scroll
    if (anchor) requestAnimationFrame(() => scrollToId(anchor));
  }

  window.addEventListener('hashchange', go);
  go();
})();
