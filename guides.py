"""Buying guides for Smart Shelf Picks.

Reads guides.json (next to build.py) and builds /guides/ and /guides/<slug>/.
Each guide item names a product by a piece of its name ("match"). Products
come from the same Sheet feed as the rest of the site, so a guide only shows
picks that are live on the site, and fills in as new picks go live.
Called from build.py main(): guides.run(products, globals()).
"""
import json
import os

CSS = """<style>
.guide-list{list-style:none;padding:0;margin:1.5rem 0;display:grid;gap:1.25rem}
.guide-item{display:grid;grid-template-columns:160px 1fr;gap:1rem;align-items:start;border:1px solid #e6e6e6;border-radius:14px;padding:1rem;background:#fff}
.guide-item img{width:160px;height:160px;object-fit:contain;border-radius:10px;background:#fafafa}
.guide-item h2{font-size:1.15rem;margin:.1rem 0 .4rem}
.guide-item p{margin:.2rem 0 .7rem}
.guide-tip{background:#f6f8f6;border-radius:12px;padding:1rem 1.2rem;margin:1.5rem 0}
.guide-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:1rem;margin:1.5rem 0}
.guide-card{border:1px solid #e6e6e6;border-radius:14px;overflow:hidden;background:#fff;text-decoration:none;color:inherit}
.guide-card img{width:100%;height:180px;object-fit:contain;background:#fafafa}
.guide-card div{padding:.8rem 1rem}
.guide-card h2{font-size:1.1rem;margin:0 0 .3rem}
@media(max-width:560px){.guide-item{grid-template-columns:1fr}.guide-item img{width:100%;height:220px}}
</style>"""


def run(products, B):
    e, head, foot, write = B["e"], B["head"], B["foot"], B["write"]
    path = os.path.join(B["ROOT"], "guides.json")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        guides = json.load(f)
    names = [(p["name"].lower(), p) for p in products]

    def find(key):
        key = key.lower()
        for n, p in names:
            if n == key:
                return p
        for n, p in names:
            if key in n:
                return p
        return None

    built = []
    for g in guides:
        items, used = [], set()
        for it in g["items"]:
            p = find(it["match"])
            if p and p["slug"] not in used:
                used.add(p["slug"])
                items.append((it, p))
        if len(items) < g.get("min", 3):
            print(f"Guide '{g['slug']}' skipped: only {len(items)} picks live")
            continue
        url = f"/guides/{g['slug']}/"
        li = []
        for n, (it, p) in enumerate(items, 1):
            li.append(f"""<li class="guide-item">
<a href="/p/{p['slug']}/"><img src="{e(p['image'])}" alt="{e(p['name'])}" loading="lazy" decoding="async" referrerpolicy="no-referrer"></a>
<div><h2>{n}. <a href="/p/{p['slug']}/">{e(p['name'])}</a></h2>
<p>{e(it['why'])}</p>
<a class="btn" href="{e(p['link'])}" rel="sponsored nofollow noopener" target="_blank">See it at {e(p.get('store') or 'the store')}</a></div>
</li>""")
        ld = {"@context": "https://schema.org", "@type": "ItemList", "name": g["title"],
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": B["SITE_URL"] + f"/p/{p['slug']}/", "name": p["name"]}
                                  for i, (_, p) in enumerate(items)]}
        tip = f'<div class="guide-tip"><strong>Tip:</strong> {e(g["tip"])}</div>' if g.get("tip") else ""
        pg = head(g["title"], g["desc"], url, extra_ld=ld, og_image=items[0][1]["image"]) + CSS
        pg += f"""<main id="main" class="wrap page">
<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/guides/">Guides</a> / {e(g['short'])}</nav>
<h1>{e(g['title'])}</h1>
<p class="lead">{e(g['intro'])}</p>
<ol class="guide-list">
{''.join(li)}
</ol>
{tip}
<p class="small">Prices change often, so tap through to see today's price. We may earn a small commission when you buy through these links, at no extra cost to you.</p>
<p><a href="/guides/">More guides</a> &middot; <a href="/categories/">Browse all picks</a></p>
</main>
"""
        write(url, pg + foot())
        built.append((g, items[0][1], url))

    if built:
        cards = "".join(f"""<a class="guide-card" href="{u}"><img src="{e(p['image'])}" alt="" loading="lazy" referrerpolicy="no-referrer"><div><h2>{e(g['title'])}</h2><p>{e(g['desc'])}</p></div></a>""" for g, p, u in built)
        pg = head("Gift Guides and Buying Guides", "Hand-picked gift guides from Smart Shelf Picks: gifts under $50, gifts for coffee lovers, cozy winter home picks and more.", "/guides/") + CSS
        pg += f"""<main id="main" class="wrap page">
<h1>Guides</h1>
<p class="lead">Short, hand-picked lists to make gifting and shopping easier. New guides are added through the season.</p>
<div class="guide-cards">{cards}</div>
</main>
"""
        write("/guides/", pg + foot())
        sm = os.path.join(B["OUT"], "sitemap.xml")
        if os.path.exists(sm):
            with open(sm, encoding="utf-8") as f:
                x = f.read()
            add = "".join(f"<url><loc>{B['SITE_URL']}{u}</loc></url>" for u in ["/guides/"] + [u for _, _, u in built])
            with open(sm, "w", encoding="utf-8") as f:
                f.write(x.replace("</urlset>", add + "</urlset>"))
    print(f"Built {len(built)} guides")
    return [u for _, _, u in built]
