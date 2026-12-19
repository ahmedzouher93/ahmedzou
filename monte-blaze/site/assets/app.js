/* Monte Blaze — shared site script: header/footer, bag, wishlist, search, size profiles, account. */
(() => {
const C = window.MB_CATALOG || {categories: [], products: []};
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const store = {
  get: (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
  set: (k, v) => localStorage.setItem(k, JSON.stringify(v)),
};
const qs = new URLSearchParams(location.search);
const money = n => Number(n).toFixed(2) + ' JOD';
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const byId = Object.fromEntries(C.products.map(p => [p.id, p]));
const img = (u, w = 800) => u.startsWith('http') ? `${u}?w=${w}&q=80&auto=format&fit=crop` : u;
const DEPTS = {men: 'Men', boys: 'Boys', women: 'Women'};
const FREE_SHIP = 50;   // JOD — placeholder threshold, confirm with the business

const LANGS = [['ar', 'العربية'], ['en', 'English'], ['tr', 'Türkçe']];
const CURRENCIES = [['JOD', 'دينار أردني · JOD'], ['USD', 'US dollar · USD'], ['AED', 'درهم إماراتي · AED'], ['SAR', 'ريال سعودي · SAR'], ['KWD', 'دينار كويتي · KWD'], ['TRY', 'Türk lirası · TRY']];
const STORES = [
  {name: 'Mecca Mall', city: 'Amman', ar: 'مكة مول، عمّان'},
  {name: 'Galleria Mall', city: 'Amman', ar: 'جاليريا مول، عمّان'},
  {name: 'Taj Lifestyle Center', city: 'Amman', ar: 'تاج لايف ستايل، عمّان'},
  {name: 'Irbid City Center', city: 'Irbid', ar: 'إربد سيتي سنتر، إربد'},
];

/* ---------------- chrome ---------------- */
const user = () => store.get('mb_user', null);
const heart = '<svg viewBox="0 0 24 24"><path d="M12 20s-7-4.5-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.5-7 10-7 10z"/></svg>';
const selects = () => `<div class="selects">
  <select aria-label="Language" data-demo>${LANGS.map(([v, t]) => `<option value="${v}" ${v === 'en' ? 'selected' : ''}>${t}</option>`).join('')}</select>
  <select aria-label="Currency" data-demo>${CURRENCIES.map(([v, t]) => `<option value="${v}">${t}</option>`).join('')}</select></div>`;

function chrome() {
  const home = document.body.classList.contains('home');
  document.body.insertAdjacentHTML('afterbegin', `
  <header class="hdr ${home ? '' : 'solid'}" id="hdr">
    <button class="burger" aria-label="Menu" data-open="menu"><span></span><span></span></button>
    <a href="index.html" class="logo" aria-label="Monte Blaze home"><img class="white" src="assets/img/mark-white.svg" alt="Monte Blaze"><img class="navy" src="assets/img/mark-navy.svg" alt="Monte Blaze"></a>
    <div class="tools">
      <button class="search" data-open="search">Search</button>
      <a class="login" href="${user() ? 'account.html' : 'login.html'}">${user() ? 'Account' : 'Log in'}</a>
      <a href="wishlist.html" aria-label="Wishlist">♡ <span class="count" id="wishN">0</span></a>
      <button data-open="bag">Bag (<span class="count" id="bagN">0</span>)</button>
    </div>
  </header>
  <div class="veil" id="veil"></div>
  <aside class="drawer left" id="menu" aria-label="Menu">
    <button class="x" data-close>✕</button>
    <div class="cats" id="cats">${Object.entries(DEPTS).map(([k, v], i) => `<button data-d="${k}" class="${i ? '' : 'on'}">${v}</button>`).join('')}</div>
    <ul class="menu" id="menuList"></ul>
    <div class="menu-foot">
      <button data-open="search" style="text-align:left">Search</button><a href="${user() ? 'account.html' : 'login.html'}">${user() ? 'My account' : 'Log in'}</a><a href="stores.html">Stores</a><a href="loyalty.html">Loyalty club</a><a href="sizes.html">My sizes</a><a href="policies.html">Help</a>
      ${selects()}
    </div>
  </aside>
  <aside class="drawer right" id="bag" aria-label="Shopping bag">
    <button class="x" data-close>✕</button>
    <h3 style="font-weight:500">Shopping bag</h3>
    <div class="ship" id="ship"></div>
    <div class="bag-items" id="bagItems"></div>
    <div class="bag-foot"><div class="meta" style="font-size:12px"><span>Total</span><span id="bagTotal"></span></div>
      <a class="btn fill" href="${user() ? 'account.html' : 'login.html?next=bag'}">Continue</a></div>
  </aside>
  <div class="searchbox" id="search" role="dialog" aria-label="Search">
    <button class="x" data-close>✕</button>
    <input id="q" placeholder="What are you looking for?" autocomplete="off">
    <div class="sug">${['Polo shirt', 'Oxford shirt', 'Chino', 'Jeans', 'Watch', 'Wool', 'Boots', 'Boys'].map(s => `<button>${s}</button>`).join('')}</div>
    <div class="grid" id="qres"></div>
  </div>
  <div class="toast" id="toast" role="status"></div>`);

  const foot = $('#footer');
  if (foot) foot.outerHTML = `
  <footer>
    <div><h4>Help</h4><ul><li><a href="policies.html#shipping">Shipping & delivery</a></li><li><a href="policies.html#exchange">Exchanges</a></li><li><a href="sizes.html">Find my size</a></li><li><a href="policies.html#privacy">Privacy</a></li><li><a href="policies.html#terms">Terms</a></li></ul></div>
    <div><h4>Shop</h4><ul><li><a href="category.html?d=men">Men</a></li><li><a href="category.html?d=boys">Boys</a></li><li><a href="category.html?d=all&c=watches">Watches</a></li><li><a href="category.html?d=all&new=1">New in</a></li></ul></div>
    <div><h4>Monte Blaze</h4><ul><li><a href="stores.html">Our stores</a></li><li><a href="loyalty.html">Loyalty club</a></li><li><a href="${user() ? 'account.html' : 'login.html'}">My account</a></li><li><a href="wishlist.html">Wishlist</a></li></ul></div>
    <div><h4>Region</h4>${selects()}<ul style="margin-top:18px"><li>Instagram · @mbpc.jo</li><li>Facebook</li></ul></div>
  </footer>
  <div class="stripe"><i></i><i></i><i></i></div>
  <div class="bigmark"><img src="assets/img/mark-navy.svg" alt="Monte Blaze"></div>
  <div class="legal"><span>© ${new Date().getFullYear()} Monte Blaze Polo Club</span><span>Mecca Mall · Galleria Mall · Taj Lifestyle · Irbid City Center</span></div>`;

  /* menu */
  const drawMenu = d => {
    const cats = C.categories.filter(c => c.count[d]);
    $('#menuList').innerHTML = `<li class="hl"><a href="category.html?d=${d}&new=1">New in</a></li><li class="hl"><a href="category.html?d=${d}">View all</a></li>` +
      cats.map(c => `<li><a href="category.html?d=${d}&c=${c.slug}">${c.en}</a></li>`).join('');
  };
  drawMenu('men');
  $('#cats').onclick = e => { const d = e.target.dataset.d; if (!d) return; $$('#cats button').forEach(b => b.classList.toggle('on', b === e.target)); drawMenu(d); };

  /* open / close */
  document.addEventListener('click', e => {
    const o = e.target.closest('[data-open]'); if (o) { open(o.dataset.open); return; }
    if (e.target.closest('[data-close]') || e.target.id === 'veil') close();
  });
  addEventListener('keydown', e => e.key === 'Escape' && close());
  document.addEventListener('change', e => {
    if (e.target.matches('select[data-demo]')) { toast('Coming soon — prices are shown in JOD'); e.target.selectedIndex = Math.max(0, [...e.target.options].findIndex(o => o.defaultSelected)); }
  });

  /* header state on home */
  if (home) {
    const onScroll = () => { const solid = scrollY > innerHeight * .85; $('#hdr').classList.toggle('solid', solid); $$('.tabs,.counter').forEach(el => el.classList.toggle('hide', solid)); };
    addEventListener('scroll', onScroll, {passive: true}); onScroll();
  }

  /* search */
  const q = $('#q'), res = $('#qres');
  const run = () => {
    const t = q.value.trim().toLowerCase();
    if (!t) { res.innerHTML = ''; return; }
    const hits = C.products.filter(p => (p.name + ' ' + p.ref + ' ' + p.cat + ' ' + p.ar + ' ' + p.dept).toLowerCase().includes(t)).slice(0, 18);
    res.innerHTML = hits.length ? hits.map(card).join('') : `<p class="empty" style="grid-column:1/-1">No results for “${esc(q.value)}”</p>`;
  };
  q.addEventListener('input', run);
  q.addEventListener('keydown', e => { if (e.key === 'Enter' && q.value.trim()) location.href = 'category.html?d=all&q=' + encodeURIComponent(q.value.trim()); });
  $('#search .sug').onclick = e => { if (e.target.tagName === 'BUTTON') { q.value = e.target.textContent; run(); } };

  drawBag(); drawWish();
  reveal();
}

function open(id) {
  $('#' + id).classList.add('on');
  if (id !== 'search') $('#veil').classList.add('on');
  if (id === 'search') setTimeout(() => $('#q').focus(), 300);
}
function close() { $$('.drawer,.veil,.searchbox,.modal,.zoom').forEach(e => e.classList.remove('on')); }
function toast(t) { const el = $('#toast'); el.textContent = t; el.classList.add('on'); clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove('on'), 2400); }

/* ---------------- product card ---------------- */
function card(p) {
  const w = store.get('mb_wish', []).includes(p.id);
  const quick = p.sizes.length ? p.sizes.map(s => `<button data-add="${p.id}" data-size="${s}">${s}</button>`).join('') : `<button data-add="${p.id}" data-size="">Add to bag</button>`;
  return `<article class="card" data-id="${p.id}">
    <a class="ph" href="product.html?id=${p.id}"><img src="${img(p.img[0], 600)}" alt="${esc(p.name)}" loading="lazy"><img src="${img(p.img[1], 600)}" alt="" loading="lazy"></a>
    <button class="heart ${w ? 'on' : ''}" data-wish="${p.id}" aria-label="Save">${heart}</button>
    <button class="add" data-pick aria-label="Quick add">+</button>
    <div class="sizes">${quick}</div>
    <div class="meta"><a href="product.html?id=${p.id}">${esc(p.name)}</a><span>${money(p.price)}</span></div>
    <div class="dots">${p.colors.slice(0, 5).map(c => `<i title="${c.n}" style="background:${c.hex}"></i>`).join('')}</div>
    <div class="tag">${p.isNew ? 'New' : p.low ? 'Few left' : ''}</div>
  </article>`;
}
document.addEventListener('click', e => {
  const pick = e.target.closest('[data-pick]'); if (pick) { pick.closest('.card').classList.toggle('pick'); return; }
  const add = e.target.closest('[data-add]'); if (add) { addToBag(add.dataset.add, add.dataset.size); add.closest('.card')?.classList.remove('pick'); return; }
  const w = e.target.closest('[data-wish]'); if (w) { toggleWish(w.dataset.wish); $$(`[data-wish="${w.dataset.wish}"]`).forEach(b => b.classList.toggle('on', store.get('mb_wish', []).includes(w.dataset.wish))); }
});

/* ---------------- bag ---------------- */
function addToBag(id, size, color = '') {
  const bag = store.get('mb_bag', []);
  const hit = bag.find(x => x.id === id && x.size === size && x.color === color);
  hit ? hit.qty++ : bag.push({id, size, color, qty: 1});
  store.set('mb_bag', bag); drawBag();
  toast(`${byId[id].name}${size ? ' · ' + size : ''} added to bag`);
}
function drawBag() {
  const bag = store.get('mb_bag', []).filter(x => byId[x.id]);
  const n = bag.reduce((a, x) => a + x.qty, 0), total = bag.reduce((a, x) => a + x.qty * byId[x.id].price, 0);
  $('#bagN').textContent = n;
  $('#bagTotal').textContent = money(total);
  const left = FREE_SHIP - total;
  $('#ship').innerHTML = n ? `${left > 0 ? `Add ${money(left)} for free delivery` : 'Free delivery unlocked'}<div class="bar"><i style="width:${Math.min(100, total / FREE_SHIP * 100)}%"></i></div>` : '';
  $('#bagItems').innerHTML = n ? bag.map((x, k) => { const p = byId[x.id]; return `<div class="bag-item"><a href="product.html?id=${p.id}"><img src="${img(p.img[0], 200)}" alt=""></a>
    <div>${esc(p.name)}<br><span class="mute">${[x.size && 'Size ' + x.size, x.color].filter(Boolean).join(' · ') || 'Ref ' + esc(p.ref)}</span>
    <div class="qty"><button data-q="${k}" data-v="-1">−</button><span>${x.qty}</span><button data-q="${k}" data-v="1">+</button></div></div>
    <div style="text-align:right">${money(p.price * x.qty)}</div></div>`; }).join('') : '<p class="mute" style="margin-top:30px">Your bag is empty</p>';
}
document.addEventListener('click', e => {
  const b = e.target.closest('[data-q]'); if (!b) return;
  const bag = store.get('mb_bag', []); const it = bag[b.dataset.q]; it.qty += +b.dataset.v;
  if (it.qty <= 0) bag.splice(b.dataset.q, 1);
  store.set('mb_bag', bag); drawBag();
});

/* ---------------- wishlist ---------------- */
function toggleWish(id) {
  const w = store.get('mb_wish', []); const i = w.indexOf(id);
  i < 0 ? (w.push(id), toast('Saved to wishlist')) : w.splice(i, 1);
  store.set('mb_wish', w); drawWish();
}
function drawWish() { const el = $('#wishN'); if (el) el.textContent = store.get('mb_wish', []).length; }

/* ---------------- size profiles + recommendation ---------------- */
const ADULT = ['S', 'M', 'L', 'XL', 'XXL'], WAIST = ['30', '32', '34', '36', '38'], KIDS = ['4Y', '6Y', '8Y', '10Y', '12Y'];
function recommend(pr, p) {
  if (!pr || !p.sizes.length) return null;
  const h = +pr.height, w = +pr.weight, fit = pr.fit === 'slim' ? -1 : pr.fit === 'relaxed' ? 1 : 0;
  const pick = (scale, i) => scale[Math.max(0, Math.min(scale.length - 1, i))];
  let size, why;
  if (p.cat === 'shoes') {
    if (!pr.shoe) return {size: null, why: `Add a shoe size to ${pr.name}'s profile to get a recommendation.`};
    size = String(pr.shoe); why = 'from the shoe size saved in the profile';
  } else if (pr.type === 'boy') {
    let i = h <= 110 ? 0 : h <= 122 ? 1 : h <= 134 ? 2 : h <= 146 ? 3 : 4;
    const bmi = w / ((h / 100) ** 2); if (bmi > 21) i++;
    size = pick(KIDS, i + fit); why = `height ${h} cm, weight ${w} kg`;
  } else if (p.sizes[0] === '30') {
    let i = w <= 62 ? 0 : w <= 72 ? 1 : w <= 83 ? 2 : w <= 95 ? 3 : 4;
    size = pick(WAIST, i + fit); why = `weight ${w} kg, ${pr.fit} fit`;
  } else {
    let i = w <= 62 ? 0 : w <= 75 ? 1 : w <= 87 ? 2 : w <= 100 ? 3 : 4;
    if (h >= 188) i++; if (h <= 165 && i > 0) i--;
    size = pick(ADULT, i + fit); why = `height ${h} cm, weight ${w} kg, ${pr.fit} fit`;
  }
  return {size: p.sizes.includes(size) ? size : null, why};
}

/* ---------------- reveal on scroll ---------------- */
const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), {threshold: .1});
function reveal() { $$('.reveal:not(.in)').forEach(el => io.observe(el)); }

window.MB = {C, $, $$, store, qs, money, esc, byId, img, card, addToBag, toggleWish, drawBag, toast, open, close, recommend, reveal, user, STORES, DEPTS};
document.addEventListener('DOMContentLoaded', () => { chrome(); document.dispatchEvent(new Event('mb:ready')); });
})();
