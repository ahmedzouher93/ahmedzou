(() => {
  // Header border once the page scrolls (IntersectionObserver, no scroll listener)
  const header = document.querySelector('.header');
  const sentinel = document.createElement('div');
  sentinel.style.cssText = 'position:absolute;top:0;height:8px;width:1px';
  document.body.prepend(sentinel);
  new IntersectionObserver(([e]) => header.classList.toggle('scrolled', !e.isIntersecting)).observe(sentinel);

  // Mobile menu
  const menuBtn = document.getElementById('menuBtn');
  const links = document.getElementById('navLinks');
  const setMenu = open => {
    links.classList.toggle('open', open);
    menuBtn.setAttribute('aria-expanded', open);
    menuBtn.innerHTML = open ? '<i class="ph ph-x"></i>' : '<i class="ph ph-list"></i>';
  };
  menuBtn.addEventListener('click', () => setMenu(!links.classList.contains('open')));
  links.querySelectorAll('a').forEach(a => a.addEventListener('click', () => setMenu(false)));

  // Scroll reveal
  const io = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: .15, rootMargin: '0px 0px -40px 0px' });
  document.querySelectorAll('.reveal').forEach(el => io.observe(el));

  // Brand explorer tabs (click + arrow keys)
  const tabs = [...document.querySelectorAll('.brand-btn')];
  const select = tab => {
    tabs.forEach(t => {
      const on = t === tab;
      t.setAttribute('aria-selected', on);
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).classList.toggle('active', on);
    });
  };
  tabs.forEach((t, i) => {
    t.tabIndex = i === 0 ? 0 : -1;
    t.addEventListener('click', () => select(t));
    t.addEventListener('keydown', e => {
      const d = { ArrowDown: 1, ArrowLeft: 1, ArrowUp: -1, ArrowRight: -1 }[e.key];
      if (!d) return;
      e.preventDefault();
      const next = tabs[(i + d + tabs.length) % tabs.length];
      select(next); next.focus();
    });
  });

  // Forms: inline validation, loading and success states (any form with data-validate)
  document.querySelectorAll('form[data-validate]').forEach(form => {
    const btn = form.querySelector('button[type="submit"]');
    const label = btn.querySelector('span');
    const idle = label.textContent;
    const status = form.querySelector('.form-status');
    const fields = [...form.querySelectorAll('input,select,textarea')];
    const check = el => {
      const ok = el.checkValidity();
      el.closest('.field').classList.toggle('invalid', !ok);
      return ok;
    };
    fields.forEach(el => el.addEventListener('blur', () => check(el)));
    form.addEventListener('submit', e => {
      e.preventDefault();
      status.classList.remove('show');
      if (!fields.map(check).every(Boolean)) { form.querySelector('.invalid input,.invalid select,.invalid textarea').focus(); return; }
      btn.classList.add('loading');
      label.textContent = 'جاري الإرسال...';
      // Demo only: connect this to the real backend or email service
      setTimeout(() => {
        btn.classList.remove('loading');
        label.textContent = idle;
        form.reset();
        status.classList.add('show');
      }, 1100);
    });
  });

  const yr = document.getElementById('yr');
  if (yr) yr.textContent = new Date().getFullYear();
})();
