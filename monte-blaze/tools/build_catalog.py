#!/usr/bin/env python3
"""Build site/assets/catalog.js from the inventory spreadsheet (الاصناف.xlsx).

Usage:  python3 tools/build_catalog.py path/to/الاصناف.xlsx

Each spreadsheet row is one stock line (item code, description, group, price, qty).
Rows are grouped into products by (group, model code); colours found in the
description become the product's colour options. Photos are placeholders until
real product photos are added (see IMAGES below).
"""
import collections, json, re, sys
from pathlib import Path
import openpyxl

SITE = Path(__file__).resolve().parent.parent / "site"
OUT = SITE / "assets" / "catalog.js"
PHOTOS = SITE / "assets" / "products"   # real photos: <MODEL CODE>[-n].jpg, e.g. PO-2401.jpg, PO-2401-2.jpg
norm = lambda t: re.sub(r"[^A-Z0-9]", "", str(t).upper())


def real_photos(model):
    """Photos in assets/products whose file name starts with the model code (PO-2401-2.jpg, po2401_black.webp ...)."""
    if not PHOTOS.is_dir(): return []
    key, hits = norm(model), []
    pat = re.compile("^" + r"[\W_]*".join(map(re.escape, key)) + r"(?![0-9])")   # PO-2401 matches PO-2401-2.jpg, not PO-24012.jpg
    for f in sorted(PHOTOS.iterdir(), key=lambda f: (len(f.stem), f.name)):
        if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") and key and pat.match(f.stem.upper()):
            hits.append("assets/products/" + f.name)
    return hits

U = "https://images.unsplash.com/"
IMAGES = {  # placeholder photos per category; replace with real product photos
    "shirts":      ["photo-1620012253295-c15cc3e65df4", "photo-1596755094514-f87e34085b2c", "photo-1598033129183-c4f50c736f10", "photo-1602810318383-e386cc2a3ccf"],
    "polos":       ["photo-1586790170083-2f9ceadc732d", "photo-1521572163474-6864f9cf17ab", "photo-1564859228273-274232fdb516"],
    "tshirts":     ["photo-1581655353564-df123a1eb820", "photo-1618354691373-d851c5c3a990", "photo-1490578474895-699cd4e2cf59"],
    "knitwear":    ["photo-1556905055-8f358a7a47b2", "photo-1516826957135-700dedea698c"],
    "sweatshirts": ["photo-1620799140408-edc6dcb6d633", "photo-1516826957135-700dedea698c"],
    "trousers":    ["photo-1473966968600-fa801b869a1a", "photo-1488161628813-04466f872be2", "photo-1544441893-675973e31985"],
    "jeans":       ["photo-1624378439575-d8705ad7ae80", "photo-1604176354204-9268737828e4"],
    "jackets":     ["photo-1591047139829-d91aecb6caea", "photo-1551028719-00167b16eac5", "photo-1614252369475-531eba835eb1", "photo-1611312449408-fcece27cdbb7", "photo-1520975954732-35dd22299614", "photo-1516257984-b1b4d707412e"],
    "shorts":      ["photo-1473966968600-fa801b869a1a", "photo-1490578474895-699cd4e2cf59"],
    "sets":        ["photo-1507679799987-c73779587ccf", "photo-1552374196-1ab2a1c593e8", "photo-1617137968427-85924c800a22"],
    "shoes":       ["photo-1614252235316-8c857d38b5f4", "photo-1544441893-675973e31985"],
    "watches":     ["photo-1524592094714-0f0654e20314", "photo-1522312346375-d1a52e2b99b3", "photo-1547996160-81dfa63595aa"],
    "bags":        ["photo-1553062407-98eeb64c6a62", "photo-1622560480605-d83c853bc5c3"],
    "accessories": ["photo-1544441893-675973e31985", "photo-1524592094714-0f0654e20314"],
    "boys":        ["photo-1519238263530-99bdd11df2ea", "photo-1503919545889-aef636e10ad4", "photo-1622290291468-a28f7a7dc6a8"],
}

CATEGORIES = [  # slug, English, Arabic, departments it appears in
    ("shirts", "Shirts", "قمصان", ["men", "boys"]),
    ("polos", "Polo shirts", "بولو", ["men", "boys"]),
    ("tshirts", "T-shirts", "تيشيرتات", ["men", "boys"]),
    ("knitwear", "Knitwear", "تريكو وصوف", ["men", "boys"]),
    ("sweatshirts", "Sweatshirts & hoodies", "سويتشيرت وهودي", ["men", "boys"]),
    ("trousers", "Trousers", "بناطيل", ["men", "boys"]),
    ("jeans", "Jeans", "جينز", ["men", "boys"]),
    ("jackets", "Jackets & coats", "جاكيتات ومعاطف", ["men", "boys"]),
    ("shorts", "Shorts & swim", "شورتات وسباحة", ["men", "boys"]),
    ("sets", "Sets & tracksuits", "أطقم وبيجامات", ["men", "boys"]),
    ("shoes", "Shoes", "أحذية", ["men", "boys"]),
    ("watches", "Watches", "ساعات", ["men", "women"]),
    ("bags", "Bags & travel", "حقائب وسفر", ["men"]),
    ("accessories", "Accessories", "إكسسوارات", ["men", "women"]),
]


def classify(g):
    """Arabic group description -> (category slug, English product name) or None."""
    has = lambda *ws: any(w in g for w in ws)
    if has("العينات", "مودا سكوير", "وصف المجموعة"): return None
    if has("ساعات"): return "watches", "Polo watch"
    if has("نظارات"): return "accessories", "Sunglasses"
    if has("عطور"): return "accessories", "Eau de parfum"
    if has("محفظة"): return "accessories", "Leather wallet"
    if has("حزام"): return "accessories", "Leather belt"
    if has("اساور"): return "accessories", "Bracelet"
    if has("جوارب"): return "accessories", "Socks"
    if has("مناشف"): return "accessories", "Towel"
    if has("بوكسرات"): return "accessories", "Boxers, 3-pack"
    if has("حقيبة سفر"): return "bags", "Travel trolley"
    if has("حقيبة"): return "bags", "Backpack"
    if has("شتوي"): return "shoes", "Winter boot"
    if has("سليبر"): return "shoes", "Slides"
    if has("همر"): return "shoes", "Casual sneaker"
    if has("حذاء", "احذية"): return "shoes", "Casual shoe"
    if has("سباح"): return "shorts", "Swim shorts"
    if has("شورت"): return "shorts", "Shorts"
    if has("بيجامة"): return "sets", "Pyjama set" if "ولادي" in g else "Tracksuit"
    if has("طقم"): return "sets", "Casual set"
    if has("معطف"): return "jackets", "Coat"
    if has("فيزت"): return "jackets", "Gilet"
    if has("قميص"):
        for k, n in [("مقلم", "Striped shirt"), ("اكسفورد", "Oxford shirt"), ("لينن", "Linen shirt"), ("كتان", "Cotton-linen shirt"),
                     ("كروهات", "Check shirt"), ("كوردروي", "Corduroy shirt"), ("جينز", "Denim shirt")]:
            if k in g: return "shirts", n
        return "shirts", "Plain shirt"
    if has("جاكيت"):
        if has("جلد"): return "jackets", "Leather jacket"
        if has("ووتيربروف"): return "jackets", "Waterproof jacket"
        if has("جينز"): return "jackets", "Denim jacket"
        return "jackets", "Cotton jacket"
    if has("تيشيرت", "تيشيزت"):
        if has("ازرار"): return "polos", "Knit button polo"
        if has("بولو"): return "polos", "Polo shirt"
        if has("بيسك"): return "tshirts", "Basic T-shirt"
        return "tshirts", "Crew neck T-shirt" if "ولادي" in g else "Knit crew neck T-shirt"
    if has("سويتر"):
        if has("صوف"):
            for k, n in [("سحاب كامل", "Full-zip wool cardigan"), ("نصف سحاب", "Half-zip wool sweater"), ("نص سحاب", "Half-zip wool sweater"),
                         ("نصف قبة", "Mock neck wool sweater"), ("نص قبة", "Mock neck wool sweater"), ("قبة بولو", "Polo neck knit"),
                         ("V", "V-neck knit"), ("عالية", "Turtleneck knit")]:
                if k in g: return "knitwear", n
            return "knitwear", "Crew neck wool sweater"
        for k, n in [("سحاب", "Zip sweatshirt"), ("طاقية", "Hoodie"), ("أزرار", "Button-neck sweatshirt"), ("نصف قبة", "Half-neck sweatshirt"),
                     ("اوفر", "Overshirt"), ("ناعم", "Soft sweatshirt")]:
            if k in g: return "sweatshirts", n
        return "sweatshirts", "Crew neck sweatshirt"
    if has("بنطال", "بنطلون"):
        for k, n in [("كارغو", "Cargo trousers"), ("لينن", "Linen trousers"), ("كتان", "Chino trousers")]:
            if k in g: return "trousers", n
        return "trousers", "Cotton trousers"
    if has("جينز"):
        for k, n in [("ستريت", "Straight jeans"), ("بوي", "Relaxed jeans"), ("سليم", "Slim jeans"), ("كومفورت", "Comfort jeans"),
                     ("كروبد", "Cropped jeans"), ("بوت", "Bootcut jeans")]:
            if k in g: return "jeans", n
        return "jeans", "Regular jeans"
    return None


COLORS = [  # longest first
    ("LIGHT BLUE", "Light blue", "#a9c3dc"), ("DARK BLUE", "Dark blue", "#1f2f52"), ("DARK GREY", "Dark grey", "#4a4a4a"),
    ("NAVY", "Navy", "#182844"), ("BLACK", "Black", "#111111"), ("WHITE", "White", "#f5f5f2"), ("BEIGE", "Beige", "#d9c8ad"),
    ("CAMEL", "Camel", "#b08350"), ("KHAKI", "Khaki", "#a89a6e"), ("BROWN", "Brown", "#6b4a33"), ("OLIVE", "Olive", "#6b6b3a"),
    ("GREEN", "Green", "#2f5d46"), ("BURGUNDY", "Burgundy", "#5c1f2a"), ("RED", "Red", "#9b2226"), ("BLUE", "Blue", "#3f6aa8"),
    ("GREY", "Grey", "#9a9a9a"), ("GRAY", "Grey", "#9a9a9a"), ("ECRU", "Ecru", "#ece4d3"), ("PINK", "Pink", "#e6b8c0"),
]
SIZES = {"shoes": ["40", "41", "42", "43", "44"], "watches": [], "bags": [], "accessories": [],
         "boys": ["4Y", "6Y", "8Y", "10Y", "12Y"], "default": ["S", "M", "L", "XL", "XXL"], "jeans": ["30", "32", "34", "36", "38"]}
CODE = re.compile(r"\b([A-Z]{0,6}[-.]?\d{2,}[A-Z0-9]*(?:[-.]\d+)*)")


def main(xlsx):
    ws = openpyxl.load_workbook(xlsx, data_only=True).active
    groups = collections.OrderedDict()
    for row in list(ws.iter_rows(values_only=True))[1:]:
        code, desc, _unit, grp, price, qty = (list(row) + [None] * 6)[:6]
        if not grp or not desc or code == "Grand Total": continue
        if not isinstance(price, (int, float)) or price <= 5: continue
        grp = " ".join(str(grp).split())
        c = classify(grp)
        if not c: continue
        cat, name = c
        desc = " ".join(str(desc).replace("\u200f", "").upper().split())
        m = CODE.search(desc)
        model = m.group(1) if m else str(code)
        dept = "boys" if ("ولادي" in grp) else "women" if ("نسائي" in grp or "عطور" in grp) else "men"
        key = (dept, cat, name, model)
        p = groups.setdefault(key, {"prices": [], "qty": 0, "colors": collections.OrderedDict(), "group_ar": grp})
        p["prices"].append(price)
        p["qty"] += qty if isinstance(qty, (int, float)) else 0
        for word, label, hexv in COLORS:
            if re.search(r"\b" + word + r"\b", desc):
                p["colors"].setdefault(label, hexv)
                break

    products, counter = [], collections.Counter()
    for (dept, cat, name, model), p in groups.items():
        pool = IMAGES["boys"] if dept == "boys" and cat not in ("shoes",) else IMAGES[cat]
        i = counter[(dept, cat)]; counter[(dept, cat)] += 1
        price = collections.Counter(p["prices"]).most_common(1)[0][0]
        sizes = SIZES.get(cat) if cat in SIZES else (SIZES["boys"] if dept == "boys" else SIZES["default"])
        if cat == "jeans" and dept == "boys": sizes = SIZES["boys"]
        photos = real_photos(model)
        pid = re.sub(r"[^a-z0-9]+", "-", f"{dept}-{name}-{model}".lower()).strip("-")
        products.append({
            "id": pid, "name": name, "ref": model, "dept": dept, "cat": cat, "ar": p["group_ar"],
            "price": round(float(price), 2),
            "colors": [{"n": k, "hex": v} for k, v in p["colors"].items()],
            "sizes": sizes, "low": 0 < p["qty"] <= 2, "out": p["qty"] <= 0,
            "isNew": cat != "watches" and len(model) > 4 and "26" in model[:8],
            "img": photos if len(photos) > 1 else (photos * 2 if photos else [U + pool[i % len(pool)], U + pool[(i + 1) % len(pool)]]),
            "real": bool(photos),
        })
    cats = [{"slug": s, "en": en, "ar": ar, "depts": d,
             "count": {dp: sum(1 for x in products if x["cat"] == s and x["dept"] == dp) for dp in ("men", "boys", "women")}}
            for s, en, ar, d in CATEGORIES]
    data = {"categories": cats, "products": products}
    OUT.write_text("/* Generated by tools/build_catalog.py — do not edit by hand */\nwindow.MB_CATALOG = "
                   + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    by = collections.Counter((x["dept"], x["cat"]) for x in products)
    print(f"{len(products)} products ({sum(p['real'] for p in products)} with real photos) ->", OUT)
    for k, v in sorted(by.items()): print(" ", k, v)


if __name__ == "__main__":
    main(sys.argv[1])
