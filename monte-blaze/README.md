# Monte Blaze Polo Club — website

Static storefront, built on design option A (editorial, monochrome in the logo's navy).
Open `site/index.html` in a browser; no build step or server needed.

## Pages (`site/`)
| Page | What it does |
|---|---|
| `index.html` | Home: full-screen hero slides, new-in edit, categories, stores, newsletter |
| `category.html?d=men&c=shirts` | Listing with sub-categories, filters (type, colour, size, price), sort, 2/4/6 column grid |
| `product.html?id=…` | Gallery with zoom, colour & size, **size recommendation from My sizes**, size guide, bag, wishlist |
| `login.html` → `otp.html` | Sign-in with mobile number + 4-digit code (**demo: no SMS is sent, any code works**) |
| `account.html` | Overview, personal details |
| `sizes.html` | Height/weight/fit/shoe size for several people (me, son…); drives the recommendation on product pages |
| `loyalty.html` | Silver / Gold / Platinum levels, progress bar, history (**demo figures**) |
| `wishlist.html`, `stores.html`, `policies.html` | Saved items, the 4 branches, Arabic policies (exchange, terms, privacy, shipping) |

Language (العربية / English / Türkçe) and currency (JOD, USD, AED, SAR, KWD, TRY) selectors are
shown in the menu and footer but are **not active yet**: all prices stay in JOD.

Bag, wishlist, account and size profiles are saved in the browser (localStorage) until a real backend exists.

## Products
`site/assets/catalog.js` is generated from the inventory sheet (الاصناف.xlsx):

```bash
python3 tools/build_catalog.py path/to/الاصناف.xlsx
```

Rows are grouped by category and model code (877 products from 1,138 stock lines). Names come from the
Arabic group description, colours from the item description. **Photos are placeholders** (Unsplash) until
real product photos are supplied.

## Logo
`site/assets/img/`: `mark-white.svg` (over photos), `mark-navy.svg` (on white), `badge.svg` (favicon),
cut from `monte-blaze-logo.pdf`.

## `options/`
The two original design proposals (A and B) for reference.
