#!/usr/bin/env python3
"""Build the Al Qastal site.

Outputs:
  ../index.html, products.html, about.html, export.html, contact.html  (multi-page site)
  ../dist/alqastal-full.html  (every page in one self-contained HTML file)

Run from anywhere:  python3 src/build.py
Page bodies live in src/pages/*.html. Header, footer and <head> are defined here once.
"""
import base64
import io
import json
import re
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"

LINKEDIN = "https://www.linkedin.com/company/al-qastal-for-producing-juice-&amp;-carbonated-soft-drinks"
CATALOG_PDF = "https://www.alqastalfactory.com.jo/storage/sliders/February2018/QastalCatalog.PDF"
FONTS_URL = "https://fonts.googleapis.com/css2?family=Alexandria:wght@500;600;700;800&family=IBM+Plex+Sans+Arabic:wght@400;500;600&display=swap"
PH_REGULAR = "https://unpkg.com/@phosphor-icons/web@2.1.1/src/regular/style.css"
PH_FILL = "https://unpkg.com/@phosphor-icons/web@2.1.1/src/fill/style.css"

# key, file, <title>, description, nav item that is active
PAGES = [
    ("home", "index.html", "القسطل لإنتاج العصائر والمشروبات | عمّان، الأردن",
     "شركة القسطل لإنتاج العصائر والمشروبات الغازية، عمّان منذ 2007. ماركات باني، شير، توب فريش، دوميز، قسطل أوليفر، توب ريّان، إيجا.", None),
    ("products", "products.html", "منتجاتنا | القسطل لإنتاج العصائر والمشروبات",
     "تصفّح كل منتجات القسطل حسب الماركة والحجم والنكهة.", "products"),
    ("brands", "brands.html", "ماركاتنا | القسطل لإنتاج العصائر والمشروبات",
     "تعرّف على ماركات القسطل: باني، توب فريش، شير، قسطل أوليفر، توب ريّان، إيجا، دوميز، الراية، VIP World، توب ملاك وحليب باني.", "brands"),
    ("about", "about.html", "من نحن | القسطل لإنتاج العصائر والمشروبات",
     "قصة القسطل منذ 2007، رسالتنا ورؤيتنا، ومعايير الجودة التي نلتزم بها.", "about"),
    ("export", "export.html", "التصدير والشحن | القسطل لإنتاج العصائر والمشروبات",
     "أسواق التصدير وسعات الشحن البحري والبري لمنتجات القسطل.", "export"),
    ("contact", "contact.html", "تواصل معنا | القسطل لإنتاج العصائر والمشروبات",
     "هواتف القسطل وواتساب والبريد الإلكتروني وموقع المصنع في عمّان.", "contact"),
]
FILE_TO_KEY = {f: k for k, f, *_ in PAGES}


def nav(active):
    items = [
        ("about", "about.html", "من نحن"),
        ("products", "products.html", "المنتجات"),
        ("brands", "brands.html", "ماركاتنا"),
        ("export", "export.html", "التصدير"),
    ]
    cur = ' aria-current="page"'
    lis = "\n".join(
        f'      <li><a href="{href}"{cur if key == active else ""} data-nav="{key}">{label}</a></li>'
        for key, href, label in items
    )
    return f'''<header class="header" id="top">
  <nav class="wrap nav" aria-label="القائمة الرئيسية">
    <a href="index.html" class="logo" aria-label="القسطل، الصفحة الرئيسية">
      <img src="assets/logo.webp" alt="شعار القسطل لإنتاج العصائر والمشروبات الغازية" width="698" height="198">
    </a>
    <ul class="nav-links" id="navLinks">
{lis}
      <li><a href="{LINKEDIN}" target="_blank" rel="noopener">الوظائف</a></li>
    </ul>
    <div class="nav-end">
      <button type="button" class="lang" aria-label="English"><i class="ph ph-globe-simple"></i><span>EN</span></button>
      <a class="btn btn-primary" href="contact.html">تواصل معنا</a>
      <button class="menu-btn" id="menuBtn" aria-expanded="false" aria-controls="navLinks" aria-label="فتح القائمة"><i class="ph ph-list"></i></button>
    </div>
  </nav>
</header>'''


FOOTER = f'''<footer class="footer">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a href="index.html" class="logo" aria-label="القسطل"><img src="assets/logo.webp" alt="شعار القسطل" width="698" height="198"></a>
        <p>شركة القسطل لإنتاج العصائر والمشروبات الغازية. عمّان، الأردن منذ 2007.</p>
        <div class="socials">
          <a href="https://www.facebook.com/juicesfactory" target="_blank" rel="noopener" aria-label="فيسبوك"><i class="ph ph-facebook-logo"></i></a>
          <a href="https://www.instagram.com/juicesfactory" target="_blank" rel="noopener" aria-label="إنستغرام"><i class="ph ph-instagram-logo"></i></a>
          <a href="https://wa.me/962775503636" target="_blank" rel="noopener" aria-label="واتساب"><i class="ph ph-whatsapp-logo"></i></a>
        </div>
      </div>
      <div><h4>الشركة</h4><ul><li><a href="about.html">من نحن</a></li><li><a href="about.html#standards">الجودة</a></li><li><a href="{LINKEDIN}" target="_blank" rel="noopener">الوظائف</a></li></ul></div>
      <div><h4>المنتجات</h4><ul><li><a href="products.html">كل المنتجات</a></li><li><a href="brands.html">ماركاتنا</a></li><li><a href="products.html#private-label">العلامات الخاصة</a></li><li><a href="{CATALOG_PDF}" target="_blank" rel="noopener">الكتالوج</a></li></ul></div>
      <div><h4>الشراكات</h4><ul><li><a href="export.html">التصدير</a></li><li><a href="export.html#shipping">سعات الشحن</a></li><li><a href="contact.html">تواصل معنا</a></li></ul></div>
    </div>
    <div class="foot-bottom"><span>© <span id="yr">2026</span> القسطل للعصائر. جميع الحقوق محفوظة.</span><a href="#top">العودة للأعلى <i class="ph ph-arrow-up"></i></a></div>
  </div>
</footer>

<a class="wa" href="https://wa.me/962775503636" target="_blank" rel="noopener" aria-label="راسلنا على واتساب"><i class="ph-fill ph-whatsapp-logo"></i></a>'''


def head(title, desc, extra_css="", font_links=True, inline_css=None):
    links = ""
    if font_links:
        links = f'''<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{FONTS_URL}" rel="stylesheet">
<link rel="stylesheet" href="{PH_REGULAR}">
<link rel="stylesheet" href="{PH_FILL}">
'''
    css = f"<style>\n{inline_css}\n</style>" if inline_css is not None else '<link rel="stylesheet" href="assets/site.css">' + extra_css
    return f'''<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0e3a28">
{links}{css}
</head>'''


BRANDS = [
    # id, name, logo, campaign image, one-line description
    ("bani", "باني", "brand-1", "campaign-10", "عصائر الفواكه للعيلة كلها، بثلاثة أحجام كرتون."),
    ("topfresh", "توب فريش قسطل", "brand-2", "campaign-17", "كوكتيلات فواكه منعشة، من الليمون والنعنع حتى الكولا."),
    ("share", "شير", "brand-3", "campaign-14", "عبوة بحجم الشنطة، رفيقة المدرسة والطلعات."),
    ("oliver", "قسطل أوليفر", "brand-4", "campaign-15", "نكتار بطعم البستان، بستّ نكهات."),
    ("rayyan", "توب ريّان", "brand-6", "campaign-16", "حمضيات وفواكه بطعم قوي، بحجمين."),
    ("dumez", "دوميز", "brand-5", "campaign-12", "منتقى من أجود الفواكه، بقناني زجاجية."),
    ("aejah", "إيجا", "brand-7", None, "نكهات الفواكه الحمراء والفراولة والتفاح."),
    ("malak", "توب ملاك", None, "campaign-3", "نكتار البرتقال والمانجا والجوافة."),
    ("raya", "الراية", None, None, "تشكيلة نكهات فواكه بعبوة 200 مل."),
    ("vip", "VIP World", None, None, "مشروبات فواكه منكّهة بألوان مرحة."),
    ("milk", "حليب باني المنكّه", None, None, "حليب بالشوكولاتة والفراولة والموز، وحليب للشاي."),
    ("private", "علامات خاصة", None, None, "ماركات ننتجها لشركائنا بأسمائهم."),
]
TINTS = ["#ffe3c2", "#dff0cf", "#ffd9df", "#e6dcf5", "#fff0b8"]


def brands_page():
    cat = json.loads(catalog_json())
    used_flavor = lambda p: p["flavor"] != "other"
    cards = []
    for i, (bid, name, logo, photo, line) in enumerate(BRANDS):
        items = [p for p in cat if p["brand"] == bid]
        sizes = sorted({p["size"] for p in items})
        flavors = []
        for p in items:
            if used_flavor(p) and p["name"] not in flavors:
                flavors.append(p["name"])
        shown = []
        for p in items:
            if p["name"] not in [q["name"] for q in shown]:
                shown.append(p)
        if photo:
            media = f'<img class="photo" src="assets/{photo}.webp" alt="حملة {name}" loading="lazy">'
        else:
            imgs = "".join(f'<img src="{p["img"]}" alt="" loading="lazy">' for p in shown[:5])
            media = f'<div class="bstage" style="--tint:{TINTS[i % len(TINTS)]}">{imgs}</div>'
        mark = (f'<span class="mark"><img src="assets/{logo}.webp" alt="{name}"></span>' if logo
                else f'<span class="mark text">{name}</span>')
        thumbs = "".join(f'<img src="{p["img"]}" alt="{name} {p["name"]}" loading="lazy">' for p in shown[:4]) if photo else ""
        flav = "، ".join(flavors[:6]) + (" وغيرها" if len(flavors) > 6 else "")
        href = "products.html#private-label" if bid == "private" else f"products.html#{bid}"
        wide = " wide" if i < 2 else (" full" if bid == "private" else "")
        cards.append(f'''        <article class="bcard reveal{wide}" id="brand-{bid}" style="--i:{i % 3}">
          <div class="bmedia">{media}{mark}</div>
          <div class="bbody">
            <h2>{name}</h2>
            <p>{line}</p>
            <ul class="bmeta">
              <li><i class="ph ph-package"></i>{len(items)} منتج</li>
              <li><i class="ph ph-ruler"></i>{"، ".join(str(x) for x in sizes)} مل</li>
            </ul>
            {f'<p class="flav">{flav}</p>' if flav else ''}
            <div class="bfoot">
              {f'<div class="thumbs">{thumbs}</div>' if thumbs else '<span></span>'}
              <a class="more" href="{href}">كل المنتجات<i class="ph ph-arrow-left"></i></a>
            </div>
          </div>
        </article>''')
    logos = "".join(f'<a href="#brand-{b[0]}"><img src="assets/{b[2]}.webp" alt="{b[1]}"></a>' for b in BRANDS if b[2])
    return f'''<main>
  <section class="split-hero brands-hero">
    <div class="wrap grid2">
      <div>
        <nav class="crumbs reveal" aria-label="مسار الصفحة"><a href="index.html">الرئيسية</a><i class="ph ph-caret-left"></i><span aria-current="page">ماركاتنا</span></nav>
        <h1 class="reveal" style="--i:1">ماركاتنا</h1>
        <p class="lead reveal" style="--i:2">{len(BRANDS) - 1} ماركة عصير وحليب، وكل وحدة إلها طعمها وشخصيتها.</p>
        <div class="actions reveal" style="--i:3"><a class="btn btn-primary" href="products.html">تصفّح المنتجات<i class="ph ph-arrow-left"></i></a></div>
      </div>
      <div class="logo-wall reveal" style="--i:2">{logos}</div>
    </div>
  </section>

  <section class="wrap" aria-label="كل الماركات">
    <div class="bgrid">
{chr(10).join(cards)}
    </div>
  </section>

  <section class="sec">
    <div class="wrap">
      <div class="cta-band reveal">
        <div>
          <h2>بدك ماركتك الخاصة؟</h2>
          <p>بنصنّع عصير يحمل اسمك، من الوصفة للعبوة.</p>
        </div>
        <div class="cta-actions">
          <a class="btn btn-primary" href="contact.html">تواصل معنا<i class="ph ph-arrow-left"></i></a>
        </div>
      </div>
    </div>
  </section>
</main>'''


def page_body(key):
    if key == "brands":
        return brands_page()
    return (SRC / "pages" / f"{key}.html").read_text(encoding="utf-8").strip()


def catalog_json():
    return (SRC / "catalog.json").read_text(encoding="utf-8").strip()


# ---------------------------------------------------------------- multi-page
def build_pages():
    for key, fname, title, desc, active in PAGES:
        extra = '\n<link rel="stylesheet" href="assets/products.css">' if key == "products" else ""
        scripts = '<script src="assets/site.js"></script>'
        if key == "products":
            scripts = (f'<script id="catalog-data" type="application/json">{catalog_json()}</script>\n'
                       + scripts + '\n<script src="assets/products.js"></script>')
        html = f'''{head(title, desc, extra)}
<body>

{nav(active)}

{page_body(key)}

{FOOTER}

{scripts}
</body>
</html>
'''
        (ROOT / fname).write_text(html, encoding="utf-8")
        print("wrote", fname)


# ---------------------------------------------------------------- single file
def fetch(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return data if binary else data.decode("utf-8")


def data_uri(mime, data):
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def inline_fonts():
    """Google Fonts (Arabic + Latin subsets only) and Phosphor icons, embedded as data URIs."""
    out = []
    css = fetch(FONTS_URL)
    for block in re.findall(r"/\*\s*([\w-]+)\s*\*/\s*(@font-face\s*{.*?})", css, re.S):
        subset, rule = block
        if subset not in ("arabic", "latin"):
            continue
        url = re.search(r"url\((https://[^)]+)\)", rule).group(1)
        rule = rule.replace(url, data_uri("font/woff2", fetch(url, True)))
        out.append(rule)
    used = set()
    for f in list((SRC / "pages").glob("*.html")) + [ROOT / "assets/products.js", ROOT / "assets/site.js", Path(__file__)]:
        used |= set(re.findall(r"ph-[a-z0-9-]+", f.read_text(encoding="utf-8")))
    for sheet in (PH_REGULAR, PH_FILL):
        css = fetch(sheet)
        base = sheet.rsplit("/", 1)[0] + "/"
        woff2 = re.search(r'url\(["\']?([^)"\']+\.woff2)', css).group(1)
        family = re.search(r'font-family:\s*"([^"]+)"', css).group(1)
        face = (f'@font-face{{font-family:"{family}";src:url({data_uri("font/woff2", fetch(base + woff2, True))}) format("woff2");'
                'font-weight:normal;font-style:normal;font-display:block}')
        css = re.sub(r"@font-face\s*{.*?}", "", css, count=1, flags=re.S)
        # keep the base class rule and only the icons used on the site
        def keep(m):
            names = set(re.findall(r"ph-[a-z0-9-]+", m.group(1)))
            icon = [n for n in names if n not in ("ph-fill",)]
            return m.group(0) if not icon or any(n in used for n in icon) else ""
        css = re.sub(r"([^{}]+){[^{}]*}", keep, css)
        out.append(face + "\n" + css)
    return "\n".join(out)


def bundle_image(path):
    im = Image.open(path)
    if path.parent.name == "assets" and path.name.startswith("campaign-"):
        im = im.convert("RGB")
        im.thumbnail((1200, 1200))
        buf = io.BytesIO(); im.save(buf, "WEBP", quality=70)
        return buf.getvalue()
    return path.read_bytes()


def build_bundle():
    # 1. collect bodies, rewrite links to in-file routes
    def rewrite(html, key):
        def href(m):
            h = m.group(1)
            if h.startswith(("http", "mailto:", "tel:", "data:")) or h in ("#", "#top"):
                return m.group(0)
            if h.startswith("#"):
                return f'href="#{key}/{h[1:]}"'
            f, _, anchor = h.partition("#")
            if f in FILE_TO_KEY:
                k = FILE_TO_KEY[f]
                return f'href="#{k}/{anchor}"' if anchor else f'href="#{k}"'
            return m.group(0)
        return re.sub(r'href="([^"]*)"', href, html)

    mains = []
    for key, fname, title, desc, active in PAGES:
        body = rewrite(page_body(key), key)
        body = body.replace("<main>", f'<main data-page="{key}" data-title="{title}"{" hidden" if key != "home" else ""}>', 1)
        mains.append(body)
    shell = rewrite(nav(None), "home") + "\n\n" + "\n\n".join(mains) + "\n\n" + rewrite(FOOTER, "home")

    # 2. duplicate id check
    ids = re.findall(r'\sid="([^"$]+)"', shell)
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise SystemExit(f"duplicate ids across pages: {dupes}")

    # 3. assets -> one JS map, images reference keys via data-asset
    used = set(re.findall(r'(assets/[\w./-]+\.webp)', shell + catalog_json() + (ROOT / "assets/products.js").read_text(encoding="utf-8")))
    amap = {k: data_uri("image/webp", bundle_image(ROOT / k)) for k in sorted(used)}
    shell = re.sub(r'src="(assets/[^"]+)"', r'data-asset="\1"', shell)

    try:
        fonts = inline_fonts()
        font_links = False
    except Exception as e:  # offline: fall back to CDN links
        print("fonts not embedded:", e)
        fonts, font_links = "", True

    css = (ROOT / "assets/site.css").read_text(encoding="utf-8") + "\n" + (ROOT / "assets/products.css").read_text(encoding="utf-8")
    router = (SRC / "router.js").read_text(encoding="utf-8")
    top = head(PAGES[0][2], PAGES[0][3], font_links=font_links, inline_css=fonts + "\n" + css)
    html = f'''{top}
<body data-bundle="1">

{shell}

<script>window.__A = {json.dumps(amap)};
window.__asset = k => window.__A[k] || k;
document.querySelectorAll('[data-asset]').forEach(i => {{ i.src = window.__asset(i.dataset.asset); }});</script>
<script id="catalog-data" type="application/json">{catalog_json()}</script>
<script>
{(ROOT / "assets/site.js").read_text(encoding="utf-8")}
</script>
<script>
{(ROOT / "assets/products.js").read_text(encoding="utf-8")}
</script>
<script>
{router}
</script>
</body>
</html>
'''
    (ROOT / "dist").mkdir(exist_ok=True)
    out = ROOT / "dist/alqastal-full.html"
    out.write_text(html, encoding="utf-8")
    print(f"wrote dist/alqastal-full.html ({out.stat().st_size / 1e6:.1f} MB, {len(amap)} images)")


if __name__ == "__main__":
    build_pages()
    build_bundle()
