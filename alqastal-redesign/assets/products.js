(() => {
  const DATA = JSON.parse(document.getElementById('catalog-data').textContent);
  const asset = window.__asset || (k => k);
  const ROUTE = document.body.dataset.bundle ? 'products/' : '';
  const hashBrand = () => decodeURIComponent(location.hash.slice(1)).split('/').pop();
  const BRANDS = [
    { id: 'bani', name: 'باني', logo: 'assets/brand-1.webp' },
    { id: 'topfresh', name: 'توب فريش قسطل', logo: 'assets/brand-2.webp' },
    { id: 'share', name: 'شير', logo: 'assets/brand-3.webp' },
    { id: 'oliver', name: 'قسطل أوليفر', logo: 'assets/brand-4.webp' },
    { id: 'rayyan', name: 'توب ريّان', logo: 'assets/brand-6.webp' },
    { id: 'aejah', name: 'إيجا', logo: 'assets/brand-7.webp' },
    { id: 'dumez', name: 'دوميز', logo: 'assets/brand-5.webp' },
    { id: 'raya', name: 'الراية' },
    { id: 'vip', name: 'VIP World' },
    { id: 'malak', name: 'توب ملاك' },
    { id: 'milk', name: 'حليب باني المنكّه' },
    { id: 'private', name: 'علامات خاصة' }
  ];
  const brandName = id => BRANDS.find(b => b.id === id).name;
  const TINT = { orange:'#ffd9a8', mango:'#ffe39a', apple:'#ffd0c8', guava:'#d6efc2', mixed:'#ffd6bd', red:'#ffc9d2', pine:'#fff0a6', grape:'#e0d0f2', straw:'#ffcad3', berry:'#e6cdf0', bananastraw:'#ffe0c2', pinecoco:'#f7efc9', cola:'#ecd3c4', lemonmint:'#dff3c4', pomegranate:'#f9c6cf', orangecarrot:'#ffd2a8', cordial:'#cdeccf', choc:'#e8d3c2', banana:'#fff0a8', milk:'#efeadf', other:'#e3ecdf' };
  const SIZES = [125, 200, 250, 300];
  const ar = n => String(n);

  const state = { brand: 'all', size: 'all', q: '' };
  const $ = id => document.getElementById(id);
  const grid = $('grid'), empty = $('empty'), rail = $('rail'), seg = $('sizeSeg');

  // Hero counts
  $('cProducts').textContent = ar(DATA.length);
  $('cBrands').textContent = ar(BRANDS.length - 1);
  $('cFlavors').textContent = ar(new Set(DATA.filter(p => p.flavor !== 'other').map(p => p.flavor)).size);

  // Brand rail
  const chip = (id, label, logo, count) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'chip-btn'; b.dataset.brand = id;
    b.setAttribute('aria-pressed', id === state.brand);
    b.innerHTML = (logo ? `<img src="${asset(logo)}" alt="">` : '') + `<span>${label}</span><span class="n">${ar(count)}</span>`;
    b.addEventListener('click', () => { state.brand = id; render(); });
    rail.appendChild(b);
  };
  chip('all', 'كل الماركات', null, DATA.length);
  BRANDS.forEach(b => chip(b.id, b.name, b.logo, DATA.filter(p => p.brand === b.id).length));

  // Size segmented control
  ['all', ...SIZES].forEach(s => {
    const b = document.createElement('button');
    b.type = 'button'; b.dataset.size = s;
    b.innerHTML = s === 'all' ? 'كل الأحجام' : `${ar(s)}<small>مل</small>`;
    b.addEventListener('click', () => { state.size = s === 'all' ? 'all' : +s; render(); });
    seg.appendChild(b);
  });

  // Search: Arabic-insensitive matching (alef forms, taa marbuta, diacritics)
  const norm = t => t.toLowerCase().replace(/[\u064B-\u0652]/g, '').replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي').trim();
  let tId;
  $('q').addEventListener('input', e => { clearTimeout(tId); tId = setTimeout(() => { state.q = e.target.value; render(); }, 120); });

  const reset = () => { state.brand = 'all'; state.size = 'all'; state.q = ''; $('q').value = ''; render(); };
  $('clearBtn').addEventListener('click', reset);
  $('emptyReset').addEventListener('click', reset);

  // Cards
  const cardEl = (p, k) => {
    const c = document.createElement('button');
    c.type = 'button'; c.className = 'card enter'; c.style.setProperty('--k', Math.min(k, 16));
    c.style.setProperty('--tint', TINT[p.flavor]);
    c.setAttribute('aria-label', `${brandName(p.brand)}، ${p.name}، ${p.size} مل`);
    c.innerHTML = `<div class="pic"><span class="size-tag">${ar(p.size)} مل</span><img src="${asset(p.img)}" alt="" loading="lazy"></div>
      <div class="meta"><span class="brand">${brandName(p.brand)}</span><h3>${p.name}</h3></div>`;
    c.addEventListener('click', () => openQV(p));
    return c;
  };

  function render() {
    const nq = norm(state.q);
    const list = DATA.filter(p =>
      (state.brand === 'all' || p.brand === state.brand) &&
      (state.size === 'all' || p.size === state.size) &&
      (!nq || norm(p.name).includes(nq) || norm(brandName(p.brand)).includes(nq)));

    grid.querySelectorAll('.card,.group-h').forEach(n => n.remove());
    const frag = document.createDocumentFragment();
    const grouped = state.brand === 'all' && !nq;
    let last = null;
    list.forEach((p, k) => {
      if (grouped && p.brand !== last) {
        last = p.brand;
        const b = BRANDS.find(x => x.id === p.brand);
        const n = list.filter(x => x.brand === p.brand).length;
        const h = document.createElement('div');
        h.className = 'group-h';
        h.innerHTML = (b.logo ? `<span class="lg"><img src="${asset(b.logo)}" alt=""></span>` : '') + `<h2>${b.name}</h2><span>${ar(n)} منتج</span><button type="button" class="more" aria-label="عرض ${b.name} فقط"><span>عرض الماركة فقط</span><i class="ph ph-arrow-left"></i></button>`;
        h.querySelector('.more').addEventListener('click', () => { state.brand = b.id; render(); rail.querySelector(`[data-brand="${b.id}"]`).scrollIntoView({ inline: 'center', block: 'nearest' }); });
        frag.appendChild(h);
      }
      frag.appendChild(cardEl(p, k));
    });
    grid.insertBefore(frag, empty);
    empty.classList.toggle('show', list.length === 0);

    rail.querySelectorAll('.chip-btn').forEach(b => b.setAttribute('aria-pressed', b.dataset.brand === state.brand));
    // Sizes available for the selected brand
    const avail = new Set(DATA.filter(p => state.brand === 'all' || p.brand === state.brand).map(p => p.size));
    seg.querySelectorAll('button').forEach(b => {
      const s = b.dataset.size;
      b.setAttribute('aria-pressed', String(s === String(state.size)));
      b.hidden = s !== 'all' && !avail.has(+s);
    });
    if (state.size !== 'all' && !avail.has(state.size)) { state.size = 'all'; return render(); }

    const parts = [];
    if (state.brand !== 'all') parts.push(brandName(state.brand));
    if (state.size !== 'all') parts.push(`${ar(state.size)} مل`);
    if (state.q) parts.push(`"${state.q}"`);
    $('resultText').innerHTML = `<strong>${ar(list.length)}</strong> منتج` + (parts.length ? ` في ${parts.join('، ')}` : '');
    $('clearBtn').classList.toggle('show', parts.length > 0);

    const hash = state.brand === 'all' ? (ROUTE ? '#products' : '') : '#' + ROUTE + state.brand;
    if (location.hash !== hash && (!ROUTE || location.hash.startsWith('#products'))) history.replaceState(null, '', hash || location.pathname);
  }

  // Quick view
  const qv = $('qv');
  function openQV(p) {
    $('qvPic').style.setProperty('--tint', TINT[p.flavor]);
    $('qvImg').src = asset(p.img); $('qvImg').alt = `${brandName(p.brand)} ${p.name}`;
    $('qvBrand').textContent = brandName(p.brand);
    $('qvTitle').textContent = p.name;
    $('qvSize').textContent = `${ar(p.size)} مل`;
    $('qvPack').textContent = p.brand === 'dumez' ? 'زجاج' : 'كرتون';
    const sibs = DATA.filter(o => o.brand === p.brand && o.flavor === p.flavor && o.flavor !== 'other' && o.id !== p.id);
    $('qvAlsoWrap').hidden = !sibs.length;
    $('qvSizes').innerHTML = '';
    sibs.forEach(o => {
      const b = document.createElement('button');
      b.type = 'button'; b.textContent = `${ar(o.size)} مل`;
      b.addEventListener('click', () => openQV(o));
      $('qvSizes').appendChild(b);
    });
    const msg = `مرحباً، بدي أستفسر عن ${brandName(p.brand)} ${p.name} حجم ${p.size} مل`;
    $('qvOrder').href = 'https://wa.me/962775503636?text=' + encodeURIComponent(msg);
    if (!qv.open) qv.showModal();
  }
  $('qvClose').addEventListener('click', () => qv.close());
  qv.addEventListener('click', e => { if (e.target === qv) qv.close(); });

  // Dumez band and private label wall
  DATA.filter(p => p.brand === 'dumez').forEach(p => {
    const i = document.createElement('img'); i.src = asset(p.img); i.alt = `دوميز ${p.name}`; i.loading = 'lazy';
    $('bottles').appendChild(i);
  });
  DATA.filter(p => p.brand === 'private').slice(0, 4).forEach(p => {
    const i = document.createElement('img'); i.src = asset(p.img); i.alt = p.name; i.loading = 'lazy';
    $('plWall').appendChild(i);
  });
  document.querySelectorAll('[data-brand-jump]').forEach(b => b.addEventListener('click', () => {
    state.brand = b.dataset.brandJump; state.size = 'all'; render();
    $('catalog').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }));

  // Deep link: products.html#bani
  const fromHash = () => { const h = hashBrand(); if (BRANDS.some(b => b.id === h) && h !== state.brand) { state.brand = h; state.size = 'all'; render(); return true; } return false; };
  if (!fromHash()) render();
  window.addEventListener('hashchange', fromHash);
})();
