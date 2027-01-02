#!/usr/bin/env python3
import os, json, html, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import CATEGORIES, A as _A, SOURCES
from articles_20270101 import NEW_A as _NEW1, RICH as _RICH1
from articles_20270102_part1 import NEW_A2 as _NEW2A, RICH2 as _RICH2A
from articles_20270102_part2 import NEW_A2 as _NEW2B, RICH2 as _RICH2B
NEW_A = _NEW1 + _NEW2A + _NEW2B
RICH = {**_RICH1, **_RICH2A, **_RICH2B}
A = _A + NEW_A
ROOT=os.path.dirname(os.path.abspath(__file__))
BASE=os.environ.get("SITE_BASE","https://water-damage-knowledge-hub.vercel.app").rstrip("/")
BRAND="Water Damage Knowledge Hub"
DATE="2027-01-01"
TODAY="2027-01-02"
def esc(s): return html.escape(str(s),quote=True)
def write(rel,content):
    p=os.path.join(ROOT,rel); os.makedirs(os.path.dirname(p),exist_ok=True)
    with open(p,"w",encoding="utf-8") as f: f.write(content)
    return rel
pages=[]  # (path, title, desc, type)
def cat_url(c): return f"/{c[0]}/"
def art_url(a): return f"/{CATEGORIES[a[1]][0]}/{a[0]}/"
LOGO='''<svg viewBox="0 0 64 64" role="img" aria-label="Water Damage Knowledge Hub logo"><path d="M32 4C32 4 12 26 12 40a20 20 0 0 0 40 0C52 26 32 4 32 4Z" fill="#087EAA"/><path d="M22 42 32 32l10 10v10H36v-7h-8v7h-6Z" fill="#fff"/><path d="M18 52c5-3 9 3 14 0s9 3 14 0" stroke="#39B9D5" stroke-width="3" fill="none" stroke-linecap="round"/></svg>'''
def hero_svg(title,color,seed):
    waves="".join(f'<path d="M0 {300+i*28} Q 200 {260+i*28} 400 {300+i*28} T 800 {300+i*28} V450 H0Z" fill="{color}" opacity="{0.14+i*0.13}"/>' for i in range(4))
    drops="".join(f'<circle cx="{80+((seed*97+i*173)%640)}" cy="{60+((seed*53+i*71)%170)}" r="{7+(seed+i)%14}" fill="#39B9D5" opacity="0.55"/>' for i in range(6))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 450" role="img" aria-label="{esc(title)} illustration"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#103B5C"/><stop offset="1" stop-color="{color}"/></linearGradient></defs><rect width="800" height="450" fill="url(#g)"/>{drops}<path d="M400 70C400 70 300 190 300 262a100 100 0 0 0 200 0C500 190 400 70 400 70Z" fill="#EAF5F9" opacity="0.94"/><path d="M348 272 400 220l52 52v52h-34v-34h-36v34h-34Z" fill="#103B5C"/>{waves}</svg>'''

# Real photos from Pexels (free to use, https://www.pexels.com/license/). Remote URLs only:
# snapshot push supports UTF-8 text, so no binary files in repo. All IDs verified HTTP 200 image.
def px(pid,w=1200): return f"https://images.pexels.com/photos/{pid}/pexels-photo-{pid}.jpeg?auto=compress&cs=tinysrgb&w={w}"
HERO_PHOTO=28447776
CAT_PHOTOS={"water-damage-fundamentals":6346148,"causes-and-types":17180355,"flood-damage":28447764,"basement-water-damage":35493895,"mold-and-moisture":94927,"prevention-and-maintenance":462358,"insurance-education":7734574,"repair-and-restoration-education":4389919,"water-damage-costs":6963017,"tools-and-research":7969726}
ART_PHOTOS={"what-is-water-damage":31724660,"categories-of-water-clean-gray-black":4118547,"how-water-moves-through-a-home":1146568,"water-damage-timeline-hours-to-weeks":4305939,"burst-pipe-causes-and-first-steps":14845870,"hidden-leaks-signs-and-detection":36787115,"roof-leaks-and-ceiling-stains":5479840,"appliance-leaks-washers-water-heaters":10344208,"flash-flood-safety-and-damage":28447757,"river-and-coastal-flooding-basics":19262890,"storm-damage-rain-wind-and-water-intrusion":1123445,"flood-prevention-home-level-measures":41678591,"why-basements-flood":10847199,"sump-pumps-how-they-work":35539079,"foundation-cracks-and-seepage":13023755,"mold-basics-what-it-needs-to-grow":989941,"indoor-humidity-ideal-ranges":37637713,"moisture-meters-how-to-read-them":17621449,"condensation-causes-and-fixes":20533217,"seasonal-home-water-checklist":12365878,"leak-prevention-under-sinks-and-baths":5710334,"pipe-protection-freezing-weather":35915028,"gutters-downspouts-and-grading":13307118,"homeowners-insurance-water-damage-us":7734569,"flood-insurance-basics-us":28447770,"documenting-a-water-damage-claim":8441817,"water-damage-deductibles-and-limits":7680696,"water-extraction-education":6196567,"structural-drying-science":37564032,"drying-drywall-wood-and-floors":8082310,"when-materials-must-be-removed":3964604,"what-drives-water-damage-repair-cost":8068819,"reading-a-restoration-estimate":6282115,"cost-estimator-assumptions-guide":9572391,"how-to-use-a-hygrometer":6626988,"reading-research-and-standards":8278870,"water-damage-documentation-checklist-guide":6282114}
TOOL_PHOTOS={"cost":12955837,"humidity":9547840,"drying":7513188,"checklist":29568695}
def art_photo(a,w=1200):
    if a[0] in RICH: return f"/images/{a[0]}.svg"
    return px(ART_PHOTOS.get(a[0],HERO_PHOTO),w)
def cat_photo(c,w=1200): return px(CAT_PHOTOS.get(c[0],HERO_PHOTO),w)
NAV=[("Home","/"),("Water Damage","/water-damage-fundamentals/"),("Flooding","/flood-damage/"),("Mold","/mold-and-moisture/"),("Insurance","/insurance-education/"),("Guides","/causes-and-types/"),("Tools","/tools/"),("Resources","/roadmap/")]
def drop_items():
    def ci(i): c=CATEGORIES[i]; return (c[1],cat_url(c),c[2][:80]+"...",CAT_PHOTOS[c[0]])
    def ai(slug):
        a=[x for x in A if x[0]==slug][0]; return (a[2],art_url(a),a[3][:80]+"...",ART_PHOTOS[slug])
    return [
     ("Water Damage","/water-damage-fundamentals/",[ci(0),ci(1),ci(3),ci(7)]),
     ("Flooding","/flood-damage/",[ci(2),ai("flash-flood-safety-and-damage"),ai("flood-prevention-home-level-measures"),ai("flood-insurance-basics-us")]),
     ("Mold & Moisture","/mold-and-moisture/",[ci(4),ai("indoor-humidity-ideal-ranges"),ai("moisture-meters-how-to-read-them"),ai("condensation-causes-and-fixes"),ci(5)]),
     ("Insurance & Costs","/insurance-education/",[ci(6),ci(8),ai("homeowners-insurance-water-damage-us"),ai("what-drives-water-damage-repair-cost"),("Cost Educational Estimator","/tools/cost-estimator/","Complexity index tool with stated assumptions.",TOOL_PHOTOS["cost"])]),
     ("Guides","/causes-and-types/",[ci(i) for i in range(10)]),
     ("Tools & Resources","/tools/",[("All Educational Tools","/tools/","Four original tools, no data collected.",CAT_PHOTOS["tools-and-research"]),("Drying Time Calculator","/tools/drying-time-calculator/","Factor based drying range.",TOOL_PHOTOS["drying"]),("Humidity Guide","/tools/humidity-guide/","Relative humidity and dew point.",TOOL_PHOTOS["humidity"]),("Documentation Checklist","/tools/documentation-checklist/","Checkable, printable damage record.",TOOL_PHOTOS["checklist"]),("200 Topic Roadmap","/roadmap/","Transparent publishing plan.",7969726),("Sources & References","/sources-and-references/","EPA, Ready.gov, FloodSmart, IICRC.",8278870)]),
    ]
def header(active=""):
    drops=drop_items()
    nav=f'<a href="/"{" class=\"active\"" if active=="Home" else ""}>Home</a>'
    for label,url,items in drops:
        mega="mega " if len(items)>6 else ""
        links="".join(f'<a class="drop-item" href="{u}"><img src="{px(pid,240)}" alt="{esc(t)}" width="72" height="54" loading="lazy"><span><strong>{esc(t)}</strong><small>{esc(d)}</small></span></a>' for t,u,d,pid in items)
        nav+=f'<div class="has-drop"><button class="navbtn" aria-haspopup="true" aria-expanded="false">{esc(label)} <span class="chev" aria-hidden="true">&#9662;</span></button><div class="drop {mega}" role="menu"><a class="drop-head" href="{url}">{esc(label)} overview</a>{links}</div></div>'
    drawer=f'<a href="/">Home</a>'
    for label,url,items in drops:
        links="".join(f'<a href="{u}">{esc(t)}</a>' for t,u,d,pid in items)
        drawer+=f'<div class="acc"><button class="acc-btn" aria-expanded="false">{esc(label)} <span class="chev" aria-hidden="true">&#9662;</span></button><div class="acc-panel"><a href="{url}"><strong>{esc(label)} overview</strong></a>{links}</div></div>'
    return f'''<div class="announce">100% informational and educational. No services, no lead generation, no booking.</div>
<header class="site-header"><div class="wrap header-in">
<a class="brand" href="/" aria-label="{BRAND} home"><span class="logo">{LOGO}</span><span><strong>Water Damage</strong><small>KNOWLEDGE HUB</small></span></a>
<nav class="main-nav" aria-label="Main navigation">{nav}</nav>
<div class="header-actions"><button class="iconbtn" id="searchToggle" aria-label="Open search" aria-expanded="false">&#128269;</button><button class="iconbtn burger" id="menuToggle" aria-label="Open menu" aria-expanded="false">&#9776;</button></div>
</div><div class="searchbar" id="searchbar" hidden><div class="wrap"><form action="/search/" method="get" role="search"><label class="sr" for="q">Search guides</label><input id="q" name="q" type="search" placeholder="Search water damage topics..." autocomplete="off"><button type="submit">Search</button></form><div id="suggestions" class="suggestions" aria-live="polite"></div></div></div>
<nav class="drawer" id="drawer" aria-label="Mobile navigation" hidden>{drawer}<a href="/about/">About</a><a href="/contact/">Contact</a></nav></header>
<div class="progress" id="progress" aria-hidden="true"></div>'''
def footer():
    cats="".join(f'<li><a href="{cat_url(c)}">{esc(c[1])}</a></li>' for c in CATEGORIES[:5])
    cats2="".join(f'<li><a href="{cat_url(c)}">{esc(c[1])}</a></li>' for c in CATEGORIES[5:])
    return f'''<footer class="site-footer"><div class="wrap foot-grid">
<div><a class="brand light" href="/"><span class="logo">{LOGO}</span><span><strong>Water Damage</strong><small>KNOWLEDGE HUB</small></span></a><p>Educational resource helping readers understand water damage, moisture, flooding and property protection. Information only: we do not sell services or collect leads.</p></div>
<div><h3>Explore</h3><ul>{cats}</ul></div><div><h3>More topics</h3><ul>{cats2}</ul></div>
<div><h3>Information</h3><ul><li><a href="/about/">About Us</a></li><li><a href="/editorial-policy/">Editorial Policy</a></li><li><a href="/authors/">Authors</a></li><li><a href="/sources-and-references/">Sources and References</a></li><li><a href="/contact/">Contact</a></li></ul></div>
<div><h3>Resources and legal</h3><ul><li><a href="/tools/">Calculators and Tools</a></li><li><a href="/roadmap/">200 Topic Roadmap</a></li><li><a href="/sitemap/">Sitemap</a></li><li><a href="/privacy-policy/">Privacy Policy</a></li><li><a href="/terms/">Terms</a></li><li><a href="/cookie-policy/">Cookie Policy</a></li><li><a href="/disclaimer/">Disclaimer</a></li></ul></div>
</div><div class="wrap foot-bottom"><p>&copy; 2027 {BRAND}. All rights reserved. Educational content only, not professional, medical, legal or insurance advice. Photography via <a href="https://www.pexels.com" rel="noopener" target="_blank">Pexels</a>.</p></div></footer>'''
def page(path,title,desc,body,active="",schema=None,noindex=False,og_image=None):
    url=BASE+path
    robots='<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow">'
    org={"@context":"https://schema.org","@type":"Organization","name":BRAND,"url":BASE+"/","logo":BASE+"/images/logo.svg"}
    web={"@context":"https://schema.org","@type":"WebSite","name":BRAND,"url":BASE+"/","potentialAction":{"@type":"SearchAction","target":BASE+"/search/?q={query}","query-input":"required name=query"}}
    schemas=[org,web]+(schema or [])
    sj="".join(f'<script type="application/ld+json">{json.dumps(s)}</script>' for s in schemas)
    doc=f'''<!DOCTYPE html><html lang="en-US"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{og_image if og_image and og_image.startswith('http') else BASE+(og_image or px(HERO_PHOTO,1200))}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/images/logo.svg"><link rel="manifest" href="/manifest.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css">{sj}</head><body>
<a class="skip" href="#main">Skip to content</a>{header(active)}<main id="main">{body}</main>{footer()}
<button id="toTop" class="to-top" aria-label="Back to top">&#8593;</button><script src="/assets/app.js" defer></script></body></html>'''
    rel=path.strip("/")
    write((rel+"/index.html") if rel else "index.html",doc)
    if not noindex: pages.append((path,title,desc))
    return doc
def crumbs(items):
    lis="".join(f'<li>{f"<a href={chr(34)}{u}{chr(34)}>{esc(t)}</a>" if u else esc(t)}</li>' for t,u in items)
    schema={"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":t,"item":BASE+(u or "/")} for i,(t,u) in enumerate(items)]}
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{lis}</ol></nav>',schema
def card(a):
    c=CATEGORIES[a[1]]
    return f'''<article class="card"><a href="{art_url(a)}"><img src="{art_photo(a,800)}" alt="{esc(RICH[a[0]]['alt']) if a[0] in RICH else 'Photo illustrating '+esc(a[2])}" width="800" height="450" loading="lazy"></a><div class="card-body"><span class="tag">{esc(c[1])}</span><h3><a href="{art_url(a)}">{esc(a[2])}</a></h3><p>{esc(a[3][:150])}...</p><span class="meta">Updated {RICH[a[0]].get('date',DATE) if a[0] in RICH else DATE} &middot; {reading(a)} min read</span></div></article>'''
def reading(a):
    if a[0] in RICH:
        r=RICH[a[0]]; txt=re.sub("<[^>]+>"," "," ".join(x[2] for x in r["sections"])+r["quick"])
        return max(4,round(len(txt.split())/180))
    words=len(" ".join([a[3],a[4]]+a[5]+a[6]+a[7]).split())+420
    return max(4,round(words/180))
CSS=r'''
:root{--navy:#103B5C;--ocean:#087EAA;--aqua:#39B9D5;--ice:#EAF5F9;--off:#F7F9FC;--slate:#253447;--mut:#5b6b7d;--line:#d9e6ee;--radius:16px}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--slate);background:var(--off);line-height:1.65;overflow-x:hidden}
h1,h2,h3,h4{font-family:Manrope,"Plus Jakarta Sans",Inter,system-ui,sans-serif;color:var(--navy);line-height:1.18;margin:.2em 0 .5em}
h1{font-size:clamp(2rem,5vw,3.4rem)}h2{font-size:clamp(1.5rem,3vw,2.2rem)}h3{font-size:1.15rem}
a{color:var(--ocean);text-decoration:none}a:hover{text-decoration:underline}img{max-width:100%;height:auto;display:block}
.wrap{width:min(1200px,100% - 32px);margin-inline:auto}.sr{position:absolute;left:-9999px}.skip{position:absolute;left:8px;top:-60px;background:#fff;padding:8px;z-index:99}.skip:focus{top:8px}
.announce{background:var(--navy);color:#dff3fa;text-align:center;padding:8px 16px;font-size:.88rem}
.site-header{position:sticky;top:0;z-index:50;background:rgba(255,255,255,.96);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.header-in{display:flex;align-items:center;gap:24px;padding:12px 0}.brand{display:flex;align-items:center;gap:10px;color:var(--navy)}.brand:hover{text-decoration:none}
.brand .logo{width:46px;height:46px;flex:0 0 46px}.brand svg{width:100%;height:100%}.brand strong{display:block;font-family:Manrope,sans-serif;font-size:1.12rem;line-height:1}.brand small{letter-spacing:.22em;font-size:.62rem;color:var(--ocean);font-weight:700}
.brand.light{color:#fff}
.main-nav{display:flex;gap:4px;margin-left:auto;align-items:center}.main-nav a,.navbtn{color:var(--slate);font-weight:600;font-size:.95rem;padding:10px 11px;border:0;background:none;cursor:pointer;font-family:inherit;border-radius:10px}
.main-nav a.active,.main-nav a:hover,.navbtn:hover{color:var(--ocean);background:var(--ice);text-decoration:none}
.has-mega{position:relative}.mega{display:none;position:absolute;right:0;top:calc(100% + 10px);width:min(680px,90vw);background:#fff;border:1px solid var(--line);border-radius:var(--radius);box-shadow:0 24px 60px rgba(16,59,92,.18);padding:14px;grid-template-columns:1fr 1fr;gap:4px}
.has-mega:hover .mega,.has-mega:focus-within .mega,.has-mega.open .mega{display:grid}
.mega a{display:block;padding:10px;border-radius:10px}.mega a:hover{background:var(--ice);text-decoration:none}.mega strong{display:block;color:var(--navy)}.mega span{font-size:.82rem;color:var(--mut);font-weight:400}
.header-actions{display:flex;gap:6px;margin-left:auto}.main-nav+.header-actions{margin-left:0}
.iconbtn{width:42px;height:42px;border-radius:12px;border:1px solid var(--line);background:#fff;cursor:pointer;font-size:1.05rem}.burger{display:none}
.searchbar{border-top:1px solid var(--line);background:#fff;padding:16px 0}.searchbar form{display:flex;gap:8px}.searchbar input{flex:1;padding:13px 16px;border:1px solid var(--line);border-radius:12px;font-size:1rem;min-width:0}
button.primary,.searchbar button,.btn{background:var(--ocean);color:#fff;border:0;border-radius:12px;padding:12px 20px;font-weight:700;cursor:pointer;display:inline-block}.btn.ghost{background:#fff;color:var(--ocean);border:1px solid var(--ocean)}
.suggestions a{display:block;padding:10px 12px;border-bottom:1px solid var(--ice)}
.drawer{background:#fff;border-top:1px solid var(--line);padding:10px 16px 18px}.drawer a,.drawer .navbtn{display:block;padding:12px 6px;color:var(--slate);font-weight:600;width:100%;text-align:left}.drawer .mega{position:static;width:auto;box-shadow:none;border:0}
.progress{position:fixed;top:0;left:0;height:3px;background:var(--aqua);width:0;z-index:80}
.hero{background:linear-gradient(135deg,var(--navy),var(--ocean) 60%,#0aa2c0);color:#fff;padding:64px 0 56px}
.hero h1{color:#fff;max-width:760px}.hero p{max-width:680px;font-size:1.13rem;color:#dff3fa}
.hero-grid{display:grid;grid-template-columns:1.15fr .85fr;gap:36px;align-items:center}.hero img{border-radius:20px;box-shadow:0 24px 60px rgba(0,0,0,.25)}
.pills{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}.pill{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.35);color:#fff;padding:6px 12px;border-radius:999px;font-size:.85rem;font-weight:600}
.hero-search{display:flex;gap:8px;max-width:620px;margin-top:22px}.hero-search input{flex:1;min-width:0;padding:14px 16px;border-radius:12px;border:0;font-size:1rem}
.section{padding:52px 0}.section.alt{background:#fff}.section.ice{background:var(--ice)}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:20px}.grid2{display:grid;grid-template-columns:repeat(2,1fr);gap:20px}
.card{background:#fff;border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;transition:transform .2s,box-shadow .2s}.card:hover{transform:translateY(-3px);box-shadow:0 16px 36px rgba(16,59,92,.13)}
.card img{aspect-ratio:16/9;object-fit:cover;width:100%}.card-body{padding:18px}.card h3 a{color:var(--navy)}
.tag{display:inline-block;background:var(--ice);color:var(--ocean);font-size:.75rem;font-weight:700;padding:4px 10px;border-radius:999px;margin-bottom:8px}
.meta{font-size:.85rem;color:var(--mut)}.lead{font-size:1.12rem;color:#3c4d61;max-width:820px}
.cat-tile{background:#fff;border:1px solid var(--line);border-top:5px solid var(--ocean);border-radius:var(--radius);padding:22px}.cat-tile:hover{box-shadow:0 14px 32px rgba(16,59,92,.12)}
.split{display:grid;grid-template-columns:1fr 1fr;gap:36px;align-items:center}.split img{border-radius:20px}
.crumbs{padding:18px 0 4px;font-size:.9rem;color:var(--mut)}.crumbs ol{display:flex;flex-wrap:wrap;gap:6px;list-style:none;margin:0;padding:0}.crumbs li+li:before{content:"/";margin-right:6px;color:#9db4c4}
.article-layout{display:grid;grid-template-columns:280px minmax(0,1fr);gap:36px;padding:10px 0 56px}
.toc{position:sticky;top:110px;align-self:start;background:#fff;border:1px solid var(--line);border-radius:var(--radius);padding:18px}.toc a{display:block;padding:6px 0;color:var(--slate);font-size:.93rem}.toc a.active{color:var(--ocean);font-weight:700}
.prose{background:#fff;border:1px solid var(--line);border-radius:20px;padding:clamp(20px,4vw,44px)}.prose h2{margin-top:1.4em}.prose img{border-radius:16px;margin:18px 0}
.callout{background:var(--ice);border-left:5px solid var(--aqua);border-radius:12px;padding:18px 20px;margin:22px 0}
.ad-slot{border:1px dashed #b9cfdd;border-radius:12px;padding:18px;text-align:center;color:var(--mut);font-size:.82rem;margin:26px 0;background:#fbfdff}
details.faq{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin:10px 0}details.faq summary{cursor:pointer;font-weight:700;color:var(--navy)}
.tool{background:#fff;border:1px solid var(--line);border-radius:20px;padding:clamp(20px,4vw,36px);max-width:860px}
.tool label{display:block;font-weight:600;margin:16px 0 6px}.tool input,.tool select{width:100%;padding:12px 14px;border:1px solid var(--line);border-radius:10px;font-size:1rem;background:#fff}
.result{background:var(--ice);border-radius:14px;padding:20px;margin-top:22px}.result strong.big{font-size:2rem;color:var(--navy);display:block}
.check-item{display:flex;gap:10px;align-items:flex-start;background:#fff;border:1px solid var(--line);border-radius:12px;padding:13px 16px;margin:9px 0}.check-item input{width:20px;height:20px;margin-top:3px;flex:0 0 20px}
table{width:100%;border-collapse:collapse;background:#fff}th,td{border:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}th{background:var(--ice);color:var(--navy)}
.table-wrap{overflow-x:auto;border-radius:14px}
.site-footer{background:var(--navy);color:#cfe6f2;padding:54px 0 0;margin-top:0}.site-footer h3{color:#fff}.site-footer a{color:#cfe6f2}.site-footer ul{list-style:none;padding:0;margin:0}.site-footer li{margin:7px 0}
.foot-grid{display:grid;grid-template-columns:1.5fr 1fr 1fr 1fr 1fr;gap:28px}.foot-bottom{border-top:1px solid rgba(255,255,255,.18);margin-top:36px;padding:18px 0;font-size:.88rem}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}.stat{background:#fff;border:1px solid var(--line);border-radius:var(--radius);padding:20px;text-align:center}.stat strong{font-size:2rem;color:var(--ocean);display:block;font-family:Manrope,sans-serif}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}.filters button{border:1px solid var(--line);background:#fff;border-radius:999px;padding:8px 14px;cursor:pointer;font-weight:600}.filters button.on{background:var(--ocean);color:#fff}
.reveal{animation:rise .6s ease both}@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
:focus-visible{outline:3px solid var(--aqua);outline-offset:2px}
@media(max-width:1023px){.main-nav{display:none}.burger{display:block}.header-actions{margin-left:auto}.hero-grid,.split{grid-template-columns:1fr}.grid{grid-template-columns:repeat(2,1fr)}.foot-grid{grid-template-columns:1fr 1fr}.article-layout{grid-template-columns:1fr}.toc{position:static}}
@media(max-width:640px){.grid,.grid2,.stats{grid-template-columns:1fr}.hero{padding:40px 0}.hero-search,.searchbar form{flex-direction:column}.foot-grid{grid-template-columns:1fr}.brand strong{font-size:1rem}.section{padding:38px 0}}

.quick-answer{background:var(--ice);border-left:5px solid var(--ocean);border-radius:12px;padding:18px 20px;margin:20px 0}.quick-answer h2{margin-top:0;font-size:1.25rem}
.glance{margin:20px 0}.glance th{width:34%}
details.toc-drop{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin:18px 0}details.toc-drop summary{cursor:pointer;font-weight:700;color:var(--navy);list-style:none;display:flex;justify-content:space-between;gap:12px}details.toc-drop summary:after{content:"\25BE";color:var(--ocean);transition:transform .25s}details.toc-drop[open] summary:after{transform:rotate(180deg)}details.toc-drop a{display:block;padding:6px 0;color:var(--slate)}
.prose h2[id]{scroll-margin-top:120px}.checked-line{font-size:.88rem;color:var(--mut);border-top:1px solid var(--line);padding-top:12px;margin-top:26px}
/* Perfection upgrade: dropdowns, photos, animation */
.main-nav{gap:2px}.navbtn .chev{display:inline-block;transition:transform .25s;font-size:.75em}
.has-drop{position:relative}
.drop{position:absolute;left:50%;top:calc(100% + 12px);transform:translate(-50%,10px);width:380px;max-width:92vw;background:#fff;border:1px solid var(--line);border-radius:18px;box-shadow:0 28px 70px rgba(16,59,92,.22);padding:10px;opacity:0;visibility:hidden;pointer-events:none;transition:opacity .25s ease,transform .25s ease,visibility .25s;z-index:60}
.drop.mega{width:680px;display:grid;grid-template-columns:1fr 1fr;gap:2px}
.has-drop:hover .drop,.has-drop:focus-within .drop,.has-drop.open .drop{opacity:1;visibility:visible;pointer-events:auto;transform:translate(-50%,0)}
.has-drop:hover .chev,.has-drop.open .chev{transform:rotate(180deg)}
.drop-head{grid-column:1/-1;font-weight:800;color:var(--navy)!important;background:var(--ice);border-radius:12px;padding:10px 12px;margin-bottom:6px}
.drop-item{display:flex!important;gap:12px;align-items:center;padding:8px!important;border-radius:12px}
.drop-item img{width:72px;height:54px;object-fit:cover;border-radius:10px;flex:0 0 72px}
.drop-item strong{display:block;color:var(--navy);font-size:.92rem;line-height:1.3}
.drop-item small{display:block;color:var(--mut);font-weight:400;font-size:.8rem;line-height:1.35}
.drawer .acc{border-bottom:1px solid var(--ice)}
.acc-btn{display:flex;justify-content:space-between;align-items:center;width:100%;padding:14px 6px;background:none;border:0;font:inherit;font-weight:700;color:var(--navy);cursor:pointer;text-align:left}
.acc-btn .chev{transition:transform .3s}.acc.open .acc-btn .chev{transform:rotate(180deg)}
.acc-panel{max-height:0;overflow:hidden;transition:max-height .35s ease}
.acc.open .acc-panel{max-height:640px}
.acc-panel a{display:block;padding:10px 14px;color:var(--slate);font-weight:500}
.hero{position:relative;overflow:hidden;background:linear-gradient(120deg,var(--navy),var(--ocean) 55%,#0aa2c0,var(--navy));background-size:220% 220%;animation:heroFlow 14s ease infinite}
@keyframes heroFlow{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
.hero:after{content:"";position:absolute;left:-10%;right:-10%;bottom:-70px;height:120px;background:radial-gradient(ellipse at 30% 0,rgba(57,185,213,.5),transparent 60%),radial-gradient(ellipse at 75% 0,rgba(255,255,255,.28),transparent 55%);border-radius:50%;animation:waveMove 7s ease-in-out infinite alternate;pointer-events:none}
@keyframes waveMove{from{transform:translateX(-2%) translateY(0)}to{transform:translateX(2%) translateY(-10px)}}
.hero-grid{position:relative;z-index:1}
.hero-photo{aspect-ratio:16/9;object-fit:cover;width:100%;animation:floatIn 1s ease both}
@keyframes floatIn{from{opacity:0;transform:translateY(18px) scale(.98)}to{opacity:1;transform:none}}
.hero h1,.hero p,.hero .pills,.hero-search{animation:rise .7s ease both}.hero p{animation-delay:.08s}.hero-search{animation-delay:.16s}
.card{overflow:hidden}.card img,.cat-tile img{transition:transform .45s ease}
.card:hover img,.cat-tile:hover img{transform:scale(1.06)}
.card:hover{transform:translateY(-5px)}
.cat-tile{overflow:hidden;padding:0 0 22px}.cat-tile img{width:100%;aspect-ratio:16/9;object-fit:cover;margin-bottom:16px}
.cat-tile h3,.cat-tile p,.cat-tile .tag,.cat-tile>a{margin-left:22px;margin-right:22px}
.cat-tile .tag{margin-bottom:8px}
.tool-photo{width:100%;height:240px;object-fit:cover;border-radius:14px;margin-bottom:20px}
.btn,button.primary,.searchbar button{transition:transform .2s,box-shadow .2s,background .2s}
.btn:hover,button.primary:hover{transform:translateY(-2px);box-shadow:0 10px 24px rgba(8,126,170,.35);text-decoration:none}
.rv{opacity:0;transform:translateY(22px);transition:opacity .6s ease,transform .6s ease}
.rv.in{opacity:1;transform:none}
details.faq summary{list-style:none;display:flex;justify-content:space-between;gap:12px}
details.faq summary:after{content:"+";color:var(--ocean);font-size:1.2rem;transition:transform .25s}
details.faq[open] summary:after{transform:rotate(45deg)}
.to-top{position:fixed;right:18px;bottom:18px;width:48px;height:48px;border-radius:50%;border:0;background:var(--ocean);color:#fff;font-size:1.2rem;cursor:pointer;box-shadow:0 12px 30px rgba(16,59,92,.3);opacity:0;visibility:hidden;transform:translateY(12px);transition:.3s;z-index:70}
.to-top.show{opacity:1;visibility:visible;transform:none}
@media(max-width:1200px){.main-nav a,.navbtn{padding:10px 7px;font-size:.9rem}}
@media(max-width:1023px){.drop{display:none}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important;scroll-behavior:auto!important}.rv{opacity:1!important;transform:none!important}}
.sharebar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:16px 0;font-size:.9rem}.sharebar a,.sharebar button{padding:6px 12px;border:1px solid var(--line);border-radius:999px;text-decoration:none;background:transparent;cursor:pointer;font:inherit}
@media print{.site-header,.site-footer,.announce,.progress{display:none}body{background:#fff}}
'''
JS=r'''
(function(){
var mt=document.getElementById('menuToggle'),dr=document.getElementById('drawer');
if(mt&&dr){mt.addEventListener('click',function(){var open=dr.hidden;dr.hidden=!open;mt.setAttribute('aria-expanded',open);});}
var st=document.getElementById('searchToggle'),sb=document.getElementById('searchbar'),q=document.getElementById('q'),sug=document.getElementById('suggestions'),idx=null;
function loadIdx(){if(idx)return Promise.resolve(idx);return fetch('/assets/search-index.json').then(function(r){return r.json()}).then(function(d){idx=d;return d}).catch(function(){return[]});}
if(st&&sb){st.addEventListener('click',function(){var open=sb.hidden;sb.hidden=!open;st.setAttribute('aria-expanded',open);if(open&&q)q.focus();loadIdx();});}
if(q&&sug){q.addEventListener('input',function(){var v=q.value.trim().toLowerCase();if(v.length<2){sug.innerHTML='';return;}loadIdx().then(function(d){var m=d.filter(function(x){return (x.title+' '+x.category+' '+x.desc).toLowerCase().indexOf(v)>-1}).slice(0,6);sug.innerHTML=m.length?m.map(function(x){return '<a href="'+x.url+'"><strong>'+x.title+'</strong><br><small>'+x.category+'</small></a>'}).join(''):'<p>No matches yet. Try: mold, basement, flood, insurance.</p>';});});}

// Dropdowns: click toggle, Escape, outside click
document.querySelectorAll('.has-drop .navbtn').forEach(function(b){b.addEventListener('click',function(e){e.stopPropagation();var p=b.parentElement,was=p.classList.contains('open');document.querySelectorAll('.has-drop.open').forEach(function(x){x.classList.remove('open');x.querySelector('.navbtn').setAttribute('aria-expanded','false')});if(!was){p.classList.add('open');b.setAttribute('aria-expanded','true');}});});
document.addEventListener('click',function(){document.querySelectorAll('.has-drop.open').forEach(function(x){x.classList.remove('open');x.querySelector('.navbtn').setAttribute('aria-expanded','false')});});
document.addEventListener('keydown',function(e){if(e.key==='Escape'){document.querySelectorAll('.has-drop.open').forEach(function(x){x.classList.remove('open');x.querySelector('.navbtn').setAttribute('aria-expanded','false')});}});
// Mobile accordions
document.querySelectorAll('.acc-btn').forEach(function(b){b.addEventListener('click',function(){var p=b.parentElement,o=p.classList.toggle('open');b.setAttribute('aria-expanded',o);});});
// Scroll reveal
var rvEls=document.querySelectorAll('.section h2,.card,.cat-tile,.stat,.split img,.tool');
rvEls.forEach(function(el){el.classList.add('rv')});
if('IntersectionObserver' in window){var ro=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');ro.unobserve(e.target);}});},{threshold:.12});rvEls.forEach(function(el){ro.observe(el)});}else{rvEls.forEach(function(el){el.classList.add('in')});}
// Animated counters (real counts only)
document.querySelectorAll('[data-count]').forEach(function(el){var target=+el.dataset.count;if(!('IntersectionObserver' in window)){el.textContent=target;return;}
var co=new IntersectionObserver(function(es){if(!es[0].isIntersecting)return;co.disconnect();var start=null;function step(ts){if(!start)start=ts;var p=Math.min(1,(ts-start)/1200);el.textContent=Math.round(target*p);if(p<1)requestAnimationFrame(step);}requestAnimationFrame(step);},{threshold:.4});co.observe(el);});
// Back to top
var tt=document.getElementById('toTop');
if(tt){window.addEventListener('scroll',function(){tt.classList.toggle('show',window.scrollY>600)},{passive:true});tt.addEventListener('click',function(){window.scrollTo({top:0,behavior:'smooth'})});}

document.querySelectorAll('.has-mega .navbtn').forEach(function(b){b.addEventListener('click',function(){var p=b.parentElement,o=p.classList.toggle('open');b.setAttribute('aria-expanded',o);});});
var bar=document.getElementById('progress');
window.addEventListener('scroll',function(){var h=document.documentElement;var p=h.scrollTop/(h.scrollHeight-h.clientHeight||1);if(bar)bar.style.width=(p*100)+'%';},{passive:true});
var tocLinks=document.querySelectorAll('.toc a');
if(tocLinks.length&&'IntersectionObserver' in window){var obs=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){tocLinks.forEach(function(a){a.classList.toggle('active',a.getAttribute('href')==='#'+e.target.id)});}});},{rootMargin:'-20% 0px -70% 0px'});document.querySelectorAll('.prose h2[id]').forEach(function(h){obs.observe(h)});}
// Group D share bar: Facebook, LinkedIn, WhatsApp, X, copy link (real URLs only)
(function(){var h=document.querySelector('main h1')||document.querySelector('h1');if(!h||document.querySelector('.sharebar'))return;
var seg=location.pathname.split('/').filter(Boolean);if(seg.length<2)return;
var u=encodeURIComponent(location.href),t=encodeURIComponent(document.title);
var bar=document.createElement('nav');bar.className='sharebar';bar.setAttribute('aria-label','Share this page');
bar.innerHTML='<span>Share:</span> <a target="_blank" rel="noopener noreferrer" href="https://www.facebook.com/sharer/sharer.php?u='+u+'">Facebook</a> <a target="_blank" rel="noopener noreferrer" href="https://www.linkedin.com/sharing/share-offsite/?url='+u+'">LinkedIn</a> <a target="_blank" rel="noopener noreferrer" href="https://wa.me/?text='+t+'%20'+u+'">WhatsApp</a> <a target="_blank" rel="noopener noreferrer" href="https://twitter.com/intent/tweet?text='+t+'&url='+u+'">X</a> <button type="button" class="share-copy">Copy link</button> <span class="share-msg" role="status"></span>';
h.insertAdjacentElement('afterend',bar);
bar.querySelector('.share-copy').addEventListener('click',function(){var m=bar.querySelector('.share-msg');
if(navigator.clipboard){navigator.clipboard.writeText(location.href).then(function(){m.textContent='Link copied'}).catch(function(){m.textContent=location.href})}else{m.textContent=location.href}});})();
// Recently visited (this browser only, no tracking sent anywhere)
(function(){try{var k='recently-visited',list=JSON.parse(localStorage.getItem(k)||'[]');
var seg=location.pathname.split('/').filter(Boolean);
if(seg.length>=2){list=list.filter(function(x){return x.u!==location.pathname});
list.unshift({u:location.pathname,t:document.title.split('|')[0].trim()});list=list.slice(0,6);
localStorage.setItem(k,JSON.stringify(list));}
var others=list.filter(function(x){return x.u!==location.pathname}).slice(0,4);
var anchor=document.querySelector('.sharebar');
if(others.length&&anchor){var nav=document.createElement('nav');nav.className='sharebar';nav.setAttribute('aria-label','Recently visited');
nav.innerHTML='<span>Recently visited:</span> '+others.map(function(x){var a=document.createElement('a');a.href=x.u;a.textContent=x.t;return a.outerHTML}).join(' ');
anchor.insertAdjacentElement('afterend',nav);}}catch(e){}})();
// Ctrl/Cmd+K command search + save for later (local only)
(function(){document.addEventListener('keydown',function(e){
if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();
var b=document.querySelector('[data-search-open],#searchToggle,.icon-btn[href="/search/"]');
if(b){b.click();return;} location.href='/search/';}});
var bar=document.querySelector('.sharebar');if(!bar)return;
var btn=document.createElement('button');btn.type='button';
function saved(){try{return JSON.parse(localStorage.getItem('saved-pages')||'[]')}catch(e){return[]}}
function label(){btn.textContent=saved().some(function(x){return x.u===location.pathname})?'Saved':'Save for later'}
label();btn.addEventListener('click',function(){var l=saved();
if(l.some(function(x){return x.u===location.pathname})){l=l.filter(function(x){return x.u!==location.pathname})}
else{l.unshift({u:location.pathname,t:document.title.split('|')[0].trim()});l=l.slice(0,30)}
try{localStorage.setItem('saved-pages',JSON.stringify(l))}catch(e){} label();});
bar.appendChild(btn);})();
})();
'''
def articles_in(ci): return [a for a in A if a[1]==ci]
def build_home():
    featured=A[:3]; latest=list(reversed(A[-6:])); popular=[A[12],A[15],A[24],A[29],A[4],A[20]]
    cats="".join(f'<article class="cat-tile"><img src="{cat_photo(c,800)}" alt="Photo for {esc(c[1])}" width="800" height="450" loading="lazy"><span class="tag">{len(articles_in(i))} guides</span><h3><a href="{cat_url(c)}">{esc(c[1])}</a></h3><p>{esc(c[2])}</p><a href="{cat_url(c)}">Explore category</a></article>' for i,c in enumerate(CATEGORIES))
    body=f'''
<section class="hero"><div class="wrap hero-grid"><div class="reveal"><div class="pills"><span class="pill">Informational Only</span><span class="pill">SEO First</span><span class="pill">AdSense Ready</span><span class="pill">Mobile First</span></div>
<h1>Understand Water Damage. Protect Your Property.</h1><p>Clear, research based guides to water damage, flooding, mold, moisture, insurance education and home protection. No services for sale, no lead forms, no fake local pages.</p>
<form class="hero-search" action="/search/" method="get" role="search"><label class="sr" for="hq">Search guides</label><input id="hq" name="q" type="search" placeholder="Search water damage topics..."><button class="primary" type="submit">Search guides</button></form>
<p><a class="btn ghost" href="/water-damage-fundamentals/">Explore guides</a> <a class="btn" href="/tools/">Try educational tools</a></p></div>
<img class="hero-photo" src="{px(HERO_PHOTO,1400)}" alt="Flood water surrounding a home" width="1200" height="675" fetchpriority="high"></div></section>
<section class="section"><div class="wrap"><h2>Popular topics</h2><p class="lead">Start with the questions homeowners ask first: what happened, how serious is it, and what should be documented?</p>
<div class="grid">{"".join(card(a) for a in popular[:3])}</div></div></section>
<section class="section alt"><div class="wrap"><h2>Explore our knowledge library</h2><p class="lead">Ten interconnected categories build topical authority from fundamentals to costs, tools and research.</p><div class="grid">{cats}</div></div></section>
<section class="section"><div class="wrap split"><img src="{cat_photo(CATEGORIES[2],1000)}" alt="Flood water around homes" width="1000" height="563" loading="lazy"><div><span class="tag">Flooding and prevention</span><h2>Flood water is a safety issue first</h2><p>Floodwater can hide hazards and carry contaminants. Our flood guides put official safety guidance first, then explain documentation, drying and prevention at home level.</p><p><a class="btn" href="/flood-damage/">Read flood guides</a></p></div></div></section>
<section class="section ice"><div class="wrap"><h2>Featured educational guides</h2><div class="grid">{"".join(card(a) for a in featured)}</div></div></section>
<section class="section"><div class="wrap split"><div><span class="tag">Mold and moisture</span><h2>Moisture is the factor you can control</h2><p>Mold needs moisture. Learn humidity ranges, condensation patterns and moisture meter reading so you can fix causes instead of chasing stains.</p><p><a class="btn" href="/mold-and-moisture/">Mold and moisture guides</a></p></div><img src="{cat_photo(CATEGORIES[4],1000)}" alt="Mold growth on a damp interior wall" width="1000" height="563" loading="lazy"></div></section>
<section class="section alt"><div class="wrap"><h2>Interactive educational tools</h2><p class="lead">Original tools with stated assumptions. They explain complexity and drying factors; they do not quote prices or replace professional assessment.</p>
<div class="grid">
<article class="cat-tile"><img src="{px(TOOL_PHOTOS['cost'],800)}" alt="Photo for this educational tool" width="800" height="450" loading="lazy"><h3><a href="/tools/cost-estimator/">Cost Educational Estimator</a></h3><p>Rank repair complexity by area, contamination, materials and access.</p></article>
<article class="cat-tile"><img src="{px(TOOL_PHOTOS['drying'],800)}" alt="Photo for this educational tool" width="800" height="450" loading="lazy"><h3><a href="/tools/drying-time-calculator/">Drying Time Calculator</a></h3><p>See how material, depth, humidity and airflow affect drying.</p></article>
<article class="cat-tile"><img src="{px(TOOL_PHOTOS['humidity'],800)}" alt="Photo for this educational tool" width="800" height="450" loading="lazy"><h3><a href="/tools/humidity-guide/">Humidity and Moisture Guide</a></h3><p>Interpret relative humidity and condensation risk interactively.</p></article>
<article class="cat-tile"><img src="{px(TOOL_PHOTOS['checklist'],800)}" alt="Photo for this educational tool" width="800" height="450" loading="lazy"><h3><a href="/tools/documentation-checklist/">Documentation Checklist</a></h3><p>Checkable, printable record for damage, photos and receipts.</p></article>
</div></div></section>
<section class="section"><div class="wrap"><h2>Latest educational articles</h2><div class="grid">{"".join(card(a) for a in latest)}</div></div></section>
<section class="section ice"><div class="wrap"><h2>Editorial standards</h2><div class="stats">
<div class="stat"><strong data-count="{len(A)}">0</strong>Launch guides</div><div class="stat"><strong data-count="10">0</strong>Topic categories</div><div class="stat"><strong data-count="200">0</strong>Topic roadmap</div><div class="stat"><strong>0</strong>Services sold</div></div>
<p class="lead" style="margin-top:22px">Every guide names its sources in sentence, labels jurisdiction where insurance or flood rules are discussed, and avoids fabricated experts, statistics and prices. Read our <a href="/editorial-policy/">editorial policy</a>.</p>
<div class="callout"><h3>Newsletter</h3><p>Reader updates are planned. We do not collect email addresses yet, so there is no signup form and no fake subscription. This section will only launch with a real, consent based system.</p></div>
</div></section>'''
    page("/",f"{BRAND} | Water Damage, Flooding, Mold and Moisture Guides","Educational guides to water damage, flooding, mold, moisture, insurance and prevention. Information only, with original tools and a 200 topic roadmap.",body,"Home")
def build_categories():
    for ci,c in enumerate(CATEGORIES):
        arts=articles_in(ci); cr,sch=crumbs([("Home","/"),(c[1],None)])
        subtopics="".join(f'<li><a href="{art_url(a)}">{esc(a[2])}</a></li>' for a in arts)
        faqs=[(f"What does {c[1]} cover?",c[2]),("Is this advice for my specific home?","No. These guides are educational and general. For safety, structural, health or insurance decisions, consult qualified professionals and official local guidance."),("Which country do these guides focus on?","The United States is the primary market. Insurance and flood program details are labelled by jurisdiction and should not be mixed with other countries.")]
        faq_html="".join(f'<details class="faq"><summary>{esc(q)}</summary><p>{esc(ans)}</p></details>' for q,ans in faqs)
        related=[x for x in A if x[1]!=ci][:3]
        body=f'''<div class="wrap">{cr}</div>
<section class="hero" style="padding:44px 0"><div class="wrap hero-grid"><div><span class="pill">Category guide</span><h1>{esc(c[1])}</h1><p>{esc(c[2])}</p><p>{len(arts)} launch guides in this category, part of a 200 topic editorial roadmap.</p></div>
<img class="hero-photo" src="{cat_photo(c,1200)}" alt="Photo for {esc(c[1])}" width="1200" height="675" fetchpriority="high"></div></section>
<section class="section"><div class="wrap"><h2>Start here: featured guide</h2><div class="grid">{card(arts[0]) if arts else ""}</div>
<h2 style="margin-top:40px">Topics in {esc(c[1])}</h2><div class="split"><div><ul>{subtopics}</ul></div><div class="callout"><h3>How to use this category</h3><p>Read the featured guide first, then follow related links. Each article states sources, key takeaways and common mistakes, and links to tools where measurement or documentation helps.</p><p><a href="/tools/">Open educational tools</a> or <a href="/search/?q={esc(c[1])}">search this topic</a>.</p></div></div>
<h2 style="margin-top:40px">Latest and popular guides</h2><div class="grid">{"".join(card(a) for a in arts)}</div>
<h2 style="margin-top:40px">Frequently asked questions</h2>{faq_html}
<h2 style="margin-top:40px">Related resources</h2><div class="grid">{"".join(card(a) for a in related)}</div>
</div></section>'''
        page(cat_url(c),f"{c[1]} Guides | {BRAND}",c[2],body,"Guides",[sch],og_image=cat_photo(c,1200))

def topic_art(slug,title,color):
    scenes={
 "hydrostatic-pressure-foundation-walls-explained":'<rect x="430" y="90" width="70" height="280" fill="#d9e6ee"/><rect x="430" y="370" width="300" height="34" fill="#d9e6ee"/><path d="M120 150h250M120 230h250M120 310h250" stroke="#39B9D5" stroke-width="16" stroke-linecap="round"/><path d="M370 150l34 0-16-14M370 230l34 0-16-14M370 310l34 0-16-14" stroke="#fff" stroke-width="8" fill="none"/><path d="M560 400V300M640 400V300" stroke="#39B9D5" stroke-width="14" stroke-linecap="round"/>',
 "sewer-backup-home-causes-safety-cleanup":'<ellipse cx="400" cy="330" rx="190" ry="46" fill="#0b6e99"/><ellipse cx="400" cy="330" rx="120" ry="28" fill="#103B5C"/><path d="M330 330c0-90 140-90 140 0" fill="none" stroke="#39B9D5" stroke-width="20" stroke-linecap="round"/><circle cx="360" cy="210" r="16" fill="#EAF5F9"/><circle cx="430" cy="180" r="12" fill="#EAF5F9"/><circle cx="400" cy="140" r="9" fill="#EAF5F9"/><path d="M250 330h300M280 316v28M340 308v44M400 304v52M460 308v44M520 316v28" stroke="#9db4c4" stroke-width="7"/>',
 "fema-flood-zones-and-flood-maps-us":'<path d="M0 300C160 240 240 360 400 300S640 240 800 310V450H0Z" fill="#0b6e99"/><path d="M0 350C180 300 300 400 470 350S680 300 800 360V450H0Z" fill="#39B9D5" opacity=".75"/><rect x="90" y="90" width="150" height="110" rx="10" fill="#e4572e" opacity=".9"/><rect x="260" y="90" width="150" height="110" rx="10" fill="#f2a541" opacity=".95"/><rect x="430" y="90" width="150" height="110" rx="10" fill="#7fb069"/><path d="M520 250l26 44h-52Z" fill="#fff"/><circle cx="520" cy="238" r="14" fill="#fff"/>',
 "efflorescence-basement-walls-white-powder":'<rect x="180" y="60" width="440" height="340" fill="#8fa6b5"/><path d="M180 145h440M180 230h440M180 315h440M330 60v85M480 60v85M255 145v85M405 145v85M555 145v85M330 230v85M480 230v85M255 315v85M405 315v85M555 315v85" stroke="#6d8595" stroke-width="6"/><path d="M240 380c30-120 90-70 120-170 60 40 40 110 110 130 50 14 90-30 110 40Z" fill="#fff" opacity=".92"/><circle cx="300" cy="330" r="10" fill="#fff"/><circle cx="470" cy="290" r="8" fill="#fff"/>',
 "mold-testing-limits-epa-guidance":'<circle cx="360" cy="240" r="150" fill="#EAF5F9"/><circle cx="360" cy="240" r="150" fill="none" stroke="#39B9D5" stroke-width="10"/><circle cx="300" cy="200" r="34" fill="#2e6f5e"/><circle cx="420" cy="270" r="44" fill="#1a7f7a"/><circle cx="350" cy="310" r="22" fill="#103B5C"/><circle cx="450" cy="180" r="18" fill="#7fb069"/><circle cx="620" cy="180" r="72" fill="none" stroke="#fff" stroke-width="16"/><path d="M672 232l70 84" stroke="#fff" stroke-width="20" stroke-linecap="round"/>',
 "automatic-water-shutoff-valves-leak-sensors":'<path d="M80 240h640" stroke="#9db4c4" stroke-width="44" stroke-linecap="round"/><rect x="350" y="170" width="110" height="140" rx="16" fill="#087EAA"/><circle cx="405" cy="140" r="52" fill="none" stroke="#EAF5F9" stroke-width="14"/><path d="M405 88v104M353 140h104" stroke="#EAF5F9" stroke-width="10"/><ellipse cx="620" cy="360" rx="86" ry="26" fill="#103B5C"/><circle cx="620" cy="350" r="12" fill="#39B9D5"/><path d="M620 320c-18-26 18-26 0-52" fill="none" stroke="#39B9D5" stroke-width="9" stroke-linecap="round"/>',
 "sewer-backup-coverage-endorsement-us":'<rect x="250" y="60" width="300" height="340" rx="14" fill="#fff"/><path d="M300 130h200M300 180h200M300 230h140" stroke="#9db4c4" stroke-width="14" stroke-linecap="round"/><path d="M400 270l70 26v54c0 44-30 70-70 86-40-16-70-42-70-86v-54Z" fill="#087EAA"/><path d="M368 352l24 24 44-48" stroke="#fff" stroke-width="14" fill="none" stroke-linecap="round"/><ellipse cx="640" cy="380" rx="90" ry="22" fill="#0b6e99"/>',
 "carpet-and-pad-after-water-damage":'<path d="M110 170h580l-40 60H150Z" fill="#7fb069"/><path d="M150 240h500l-34 54H184Z" fill="#f2a541"/><path d="M184 304h432l-30 52H214Z" fill="#8a5a3b"/><path d="M240 150c14 26-14 26 0 52M400 140c14 26-14 26 0 52M560 150c14 26-14 26 0 52" fill="none" stroke="#39B9D5" stroke-width="11" stroke-linecap="round"/>',
 "mold-remediation-cost-factors-scope":'<rect x="170" y="80" width="460" height="300" fill="#EAF5F9" opacity=".92"/><path d="M170 80l460 300M630 80L170 380" stroke="#39B9D5" stroke-width="5" opacity=".6"/><rect x="230" y="300" width="70" height="80" fill="#087EAA"/><rect x="330" y="250" width="70" height="130" fill="#0b6e99"/><rect x="430" y="190" width="70" height="190" fill="#103B5C"/><circle cx="560" cy="150" r="34" fill="#2e6f5e"/><circle cx="600" cy="190" r="24" fill="#1a7f7a"/>',
 "thermal-cameras-finding-moisture-limits":'<rect x="430" y="70" width="300" height="320" fill="#103B5C"/><ellipse cx="580" cy="230" rx="95" ry="120" fill="#e4572e"/><ellipse cx="580" cy="230" rx="62" ry="84" fill="#f2a541"/><ellipse cx="580" cy="230" rx="32" ry="48" fill="#39B9D5"/><rect x="120" y="170" width="190" height="130" rx="20" fill="#253447"/><circle cx="215" cy="235" r="42" fill="#0b6e99"/><circle cx="215" cy="235" r="20" fill="#EAF5F9"/><path d="M310 205l120-40M310 265l120 40" stroke="#39B9D5" stroke-width="7" stroke-dasharray="14 12"/>',

 "water-damage-classes-1-to-4-explained":'<rect x="110" y="300" width="110" height="80" fill="#39B9D5"/><rect x="250" y="240" width="110" height="140" fill="#087EAA"/><rect x="390" y="170" width="110" height="210" fill="#f2a541"/><rect x="530" y="110" width="110" height="270" fill="#e4572e"/><path d="M90 380h620" stroke="#fff" stroke-width="8"/>',
 "ice-dams-roof-causes-prevention":'<path d="M90 300L400 130l310 170" fill="none" stroke="#d9e6ee" stroke-width="34"/><path d="M120 268L400 116l280 152" fill="none" stroke="#fff" stroke-width="18"/><rect x="560" y="286" width="150" height="44" rx="20" fill="#39B9D5"/><path d="M610 330v56M660 330v40" stroke="#39B9D5" stroke-width="12" stroke-linecap="round"/><path d="M250 330h300v90H250Z" fill="#103B5C"/>',
 "returning-home-after-a-flood-safety":'<path d="M240 380V240l160-110 160 110v140Z" fill="#EAF5F9"/><path d="M215 245L400 115l185 130" fill="none" stroke="#f2a541" stroke-width="22"/><rect x="365" y="290" width="70" height="90" fill="#103B5C"/><path d="M0 395q100-26 200 0t200 0 200 0 200 0V450H0Z" fill="#0b6e99" opacity=".85"/>',
 "interior-vs-exterior-french-drain-basement":'<rect x="360" y="80" width="80" height="300" fill="#d9e6ee"/><path d="M180 360h440" stroke="#d9e6ee" stroke-width="26"/><circle cx="250" cy="330" r="34" fill="none" stroke="#39B9D5" stroke-width="16"/><circle cx="550" cy="330" r="34" fill="none" stroke="#f2a541" stroke-width="16"/><path d="M120 160h180M120 230h180M500 160h180M500 230h180" stroke="#39B9D5" stroke-width="14" stroke-linecap="round"/>',
 "black-mold-stachybotrys-facts-cdc":'<rect x="190" y="70" width="420" height="310" fill="#EAF5F9"/><circle cx="320" cy="190" r="58" fill="#253447"/><circle cx="430" cy="260" r="74" fill="#1a3a34"/><circle cx="520" cy="160" r="40" fill="#2e6f5e"/><circle cx="280" cy="300" r="30" fill="#103B5C"/><circle cx="560" cy="300" r="22" fill="#253447"/>',
 "main-water-shutoff-valve-find-and-test":'<path d="M70 250h660" stroke="#9db4c4" stroke-width="46" stroke-linecap="round"/><circle cx="400" cy="250" r="66" fill="#087EAA"/><path d="M400 250V120" stroke="#e4572e" stroke-width="26" stroke-linecap="round"/><circle cx="400" cy="112" r="26" fill="#e4572e"/><path d="M180 160c16 28-16 28 0 56M620 160c16 28-16 28 0 56" fill="none" stroke="#39B9D5" stroke-width="12"/>',
 "actual-cash-value-vs-replacement-cost-us":'<rect x="150" y="130" width="200" height="240" rx="14" fill="#fff"/><rect x="450" y="130" width="200" height="240" rx="14" fill="#EAF5F9"/><path d="M185 200h130M185 250h130M185 300h80M485 200h130M485 250h130M485 300h130" stroke="#9db4c4" stroke-width="14" stroke-linecap="round"/><path d="M400 180v140M360 250h80" stroke="#f2a541" stroke-width="16" stroke-linecap="round"/>',
 "lgr-vs-conventional-dehumidifier-drying":'<rect x="140" y="140" width="220" height="240" rx="18" fill="#253447"/><rect x="440" y="140" width="220" height="240" rx="18" fill="#087EAA"/><circle cx="250" cy="240" r="58" fill="none" stroke="#9db4c4" stroke-width="14"/><circle cx="550" cy="240" r="58" fill="none" stroke="#fff" stroke-width="14"/><path d="M210 340h80M510 340h80" stroke="#39B9D5" stroke-width="12" stroke-linecap="round"/>',
 "basement-waterproofing-cost-factors-scope":'<rect x="170" y="110" width="460" height="270" fill="none" stroke="#EAF5F9" stroke-width="16"/><path d="M170 245h460M400 110v270" stroke="#39B9D5" stroke-width="10"/><rect x="500" y="270" width="90" height="70" fill="#f2a541"/><circle cx="250" cy="180" r="34" fill="#39B9D5"/>',
 "borescope-inspection-cameras-wall-cavities":'<rect x="430" y="60" width="260" height="330" fill="#d9e6ee"/><path d="M520 60v330M610 60v330" stroke="#8fa6b5" stroke-width="10"/><path d="M150 360C260 300 300 240 455 225" fill="none" stroke="#253447" stroke-width="22" stroke-linecap="round"/><circle cx="468" cy="224" r="30" fill="#f2a541"/><circle cx="468" cy="224" r="13" fill="#103B5C"/><rect x="90" y="330" width="120" height="74" rx="14" fill="#087EAA"/>',
    }
    scene=scenes.get(slug,"")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 450" role="img" aria-label="{esc(title)} illustration"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#103B5C"/><stop offset="1" stop-color="{color}"/></linearGradient></defs><rect width="800" height="450" fill="url(#g)"/>{scene}</svg>'''

def build_rich_article(a,idx):
    c=CATEGORIES[a[1]]; r=RICH[a[0]]
    cr,sch=crumbs([("Home","/"),(c[1],cat_url(c)),(a[2],None)])
    related=[x for x in articles_in(a[1]) if x[0]!=a[0]][:3]+[A[(idx+7)%len(A)]]
    secs=r["sections"]
    toc="".join(f'<a href="#{sid}">{esc(t)}</a>' for sid,t,_ in secs)+'<a href="#key-takeaways">Key takeaways</a><a href="#faq">Frequently asked questions</a>'
    glance="".join(f"<tr><th scope=\"row\">{esc(k)}</th><td>{esc(v)}</td></tr>" for k,v in r["glance"])
    sec_html="".join(f'<h2 id="{sid}">{esc(t)}</h2>{content}' for sid,t,content in secs)
    faq_html="".join(f'<details class="faq"><summary>{esc(q)}</summary><p>{esc(ans)}</p></details>' for q,ans in a[8])
    faq_schema={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":ans}} for q,ans in a[8]]}
    art_schema={"@context":"https://schema.org","@type":"Article","headline":a[2],"description":r["meta"],"datePublished":r.get("date",DATE),"dateModified":r.get("date",DATE),"author":{"@type":"Organization","name":BRAND+" Editorial Team"},"publisher":{"@type":"Organization","name":BRAND},"image":BASE+art_photo(a,1200),"mainEntityOfPage":BASE+art_url(a)}
    src_links="; ".join(f'<a href="{u}" rel="noopener" target="_blank">{esc(n)}</a>' for n,u in r["sources"])
    body=f'''<div class="wrap">{cr}
<article class="prose" style="margin:18px 0 40px"><span class="tag">{esc(c[1])}</span><h1>{esc(a[2])}</h1><p class="lead">{esc(a[3])}</p>
<p class="meta">By <a href="/authors/">{BRAND} Editorial Team</a> &middot; Published {r.get("date",DATE)} &middot; Updated {r.get("date",DATE)} &middot; {reading(a)} min read &middot; United States focus</p>
<img src="{art_photo(a,1200)}" alt="{esc(r["alt"])}" width="1200" height="675" fetchpriority="high">
<div class="quick-answer"><h2>Quick answer</h2><p>{esc(r["quick"])}</p></div>
<h2>At a glance</h2><div class="table-wrap glance"><table><tbody>{glance}</tbody></table></div>
<details class="toc-drop"><summary>Table of Contents</summary><nav aria-label="Table of contents">{toc}</nav></details>
{sec_html}
<div class="ad-slot" aria-hidden="true">Advertisement space reserved. No ads are shown at launch.</div>
<h2 id="key-takeaways">Key takeaways</h2><div class="callout"><ul>{"".join(f"<li>{esc(t)}</li>" for t in r["takeaways"])}</ul></div>
<h2 id="faq">Frequently asked questions</h2>{faq_html}
<p class="checked-line">Checked against {src_links} on {r.get("date",DATE)}. Educational information only, not professional, medical, legal or insurance advice. See our <a href="/editorial-policy/">editorial policy</a> and <a href="/sources-and-references/">all sources</a>.</p>
</article>
<section><h2>Related articles</h2><div class="grid">{"".join(card(x) for x in related)}</div></section>
</div>'''
    page(art_url(a),r["meta_title"],r["meta"],body,"Guides",[sch,art_schema,faq_schema],og_image=BASE+art_photo(a,1200))

def build_articles():
    for idx,a in enumerate(A):
        if a[0] in RICH:
            build_rich_article(a,idx); continue
        c=CATEGORIES[a[1]]; src_name,src_url=SOURCES[a[9]]
        cr,sch=crumbs([("Home","/"),(c[1],cat_url(c)),(a[2],None)])
        related=[x for x in articles_in(a[1]) if x[0]!=a[0]][:3]+[A[(idx+7)%len(A)]]
        secs=[("why-it-happens","Why it happens",f"<p>{esc(a[4])}</p><p>For authoritative background, see <a href=\"{src_url}\" rel=\"noopener\" target=\"_blank\">{esc(src_name)}</a>. Guidance there is general and jurisdiction specific where programs are discussed, so check your own policy and local rules before acting.</p>"),
        ("signs-to-check","Signs to check","<ul>"+"".join(f"<li>{esc(s)}</li>" for s in a[5])+"</ul><p>Record what you see with dated photos. Patterns over time, such as growth after rain or after appliance use, are often more informative than a single observation.</p>"),
        ("what-to-do-first","What to do first","<ol>"+"".join(f"<li>{esc(s)}</li>" for s in a[6])+"</ol><p>Safety comes before property. If water is near electricity, sewage is present, or a ceiling is sagging, keep people away and seek qualified help.</p>"),
        ("common-mistakes","Common mistakes to avoid","<ul>"+"".join(f"<li>{esc(s)}</li>" for s in a[7])+"</ul>"),
        ("when-to-get-help","When to get qualified help","<p>Consider qualified professional assessment when contamination is suspected, structural elements are affected, drying readings stay high, or insurance documentation is complex. This site explains concepts; it does not diagnose your building, health or claim.</p><p>Use our <a href=\"/tools/documentation-checklist/\">documentation checklist</a> to organise photos, readings and receipts before any consultation.</p>")]
        toc="".join(f'<a href="#{sid}">{esc(t)}</a>' for sid,t,_ in secs)+'<a href="#key-takeaways">Key takeaways</a><a href="#faq">FAQs</a>'
        sec_html="".join(f'<h2 id="{sid}">{esc(t)}</h2>{content}' for sid,t,content in secs)
        faq_html="".join(f'<details class="faq"><summary>{esc(q)}</summary><p>{esc(ans)}</p></details>' for q,ans in a[8])
        faq_schema={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":ans}} for q,ans in a[8]]}
        art_schema={"@context":"https://schema.org","@type":"Article","headline":a[2],"description":a[3],"datePublished":DATE,"dateModified":DATE,"author":{"@type":"Organization","name":BRAND+" Editorial Team"},"publisher":{"@type":"Organization","name":BRAND},"image":art_photo(a,1200),"mainEntityOfPage":BASE+art_url(a)}
        body=f'''<div class="wrap">{cr}
<div class="article-layout"><aside class="toc" aria-label="Table of contents"><h3>On this page</h3>{toc}<hr><p class="meta">Category<br><a href="{cat_url(c)}">{esc(c[1])}</a></p></aside>
<article class="prose"><span class="tag">{esc(c[1])}</span><h1>{esc(a[2])}</h1><p class="lead">{esc(a[3])}</p>
<p class="meta">By <a href="/authors/">{BRAND} Editorial Team</a> &middot; Published {DATE} &middot; Updated {DATE} &middot; {reading(a)} min read</p>
<img src="{art_photo(a,1200)}" alt="Photo illustrating {esc(a[2])}" width="1200" height="675" fetchpriority="high">
{sec_html}
<!-- Reserved future advertising slot: keep content and ads visually distinct. -->
<div class="ad-slot" aria-hidden="true">Advertisement space reserved. No ads are shown at launch.</div>
<h2 id="key-takeaways">Key takeaways</h2><div class="callout"><ul><li>{esc(a[5][0])} is a key sign to record early.</li><li>{esc(a[6][0])}.</li><li>Avoid this mistake: {esc(a[7][0].lower())}.</li><li>Document source, scope and mitigation with dated photos.</li></ul></div>
<h2 id="faq">Frequently asked questions</h2>{faq_html}
<h2>Sources and editorial note</h2><p>Background source cited in this guide: <a href="{src_url}" rel="noopener" target="_blank">{esc(src_name)}</a>. See <a href="/sources-and-references/">all sources</a> and our <a href="/editorial-policy/">editorial policy</a>. No fabricated experts, statistics or prices are used.</p>
</article></div>
<section><h2>Related articles</h2><div class="grid">{"".join(card(x) for x in related)}</div></section>
</div>'''
        page(art_url(a),f"{a[2]} | {BRAND}",a[3][:155],body,"Guides",[sch,art_schema,faq_schema],og_image=art_photo(a,1200))
def simple(path,title,desc,body_html,active="Resources"):
    cr,sch=crumbs([("Home","/"),(title.split("|")[0].strip(),None)])
    body=f'<div class="wrap">{cr}<article class="prose" style="margin:18px 0 56px"><h1>{esc(title.split("|")[0].strip())}</h1>{body_html}</article></div>'
    page(path,f"{title} | {BRAND}" if "|" not in title else title,desc,body,active,[sch])
def build_tools():
    cr,sch=crumbs([("Home","/"),("Tools",None)])
    body=f'''<div class="wrap">{cr}<section class="section"><h1>Educational Tools and Calculators</h1><p class="lead">Four original client side tools. Each states assumptions and limitations. None quotes a price, books a service or collects your data.</p>
<div class="grid">
<article class="cat-tile"><img src="{px(TOOL_PHOTOS['cost'],800)}" alt="Photo for this educational tool" width="800" height="450" loading="lazy"><h3><a href="/tools/cost-estimator/">Water Damage Cost Educational Estimator</a></h3><p>Complexity index from area, contamination, materials and access.</p></article>
<article class="cat-tile"><img src="{px(TOOL_PHOTOS['humidity'],800)}" alt="Photo for this educational tool" width="800" height="450" loading="lazy"><h3><a href="/tools/humidity-guide/">Humidity and Moisture Guide</a></h3><p>Interpret relative humidity, temperature and condensation risk.</p></article>
<article class="cat-tile"><img src="{px(TOOL_PHOTOS['drying'],800)}" alt="Photo for this educational tool" width="800" height="450" loading="lazy"><h3><a href="/tools/drying-time-calculator/">Drying Time Educational Calculator</a></h3><p>Factor based drying range, not an exact prediction.</p></article>
<article class="cat-tile"><img src="{px(TOOL_PHOTOS['checklist'],800)}" alt="Photo for this educational tool" width="800" height="450" loading="lazy"><h3><a href="/tools/documentation-checklist/">Documentation Checklist</a></h3><p>Checkable, printable and copyable damage record.</p></article>
</div></section></div>'''
    page("/tools/",f"Educational Tools | {BRAND}","Cost complexity estimator, humidity guide, drying time calculator and documentation checklist with stated assumptions.",body,"Tools",[sch])
    # cost
    body='''<div class="wrap"><nav class="crumbs"><ol><li><a href="/">Home</a></li><li><a href="/tools/">Tools</a></li><li>Cost Estimator</li></ol></nav>
<section class="section"><div class="tool"><img class="tool-photo" src="https://images.pexels.com/photos/12955837/pexels-photo-12955837.jpeg?auto=compress&cs=tinysrgb&w=1200" alt="Home documents and keys on a desk" width="1200" height="500" fetchpriority="high"><h1>Water Damage Cost Educational Estimator</h1>
<p class="lead">This tool ranks repair complexity on a 0 to 100 index. It deliberately does not invent dollar averages: local labor, materials and scope decide real prices.</p>
<label for="area">Affected area (square feet)</label><input id="area" type="number" min="1" value="200">
<label for="cont">Water category</label><select id="cont"><option value="0">Clean supply water</option><option value="18">Gray water (appliance)</option><option value="38">Black water (sewage or flood)</option></select>
<label for="mat">Main material affected</label><select id="mat"><option value="0">Painted drywall, accessible</option><option value="10">Wood flooring or framing</option><option value="18">Layered flooring, cabinets or tile assemblies</option></select>
<label for="access">Access difficulty</label><select id="access"><option value="0">Open and accessible</option><option value="10">Behind fixtures or inside cavities</option><option value="18">Multiple rooms or levels</option></select>
<label for="days">Days wet before drying started</label><input id="days" type="number" min="0" value="1">
<p style="margin-top:20px"><button class="primary" id="calcCost" type="button">Calculate complexity index</button></p>
<div class="result" id="costResult" aria-live="polite">Enter your scope and calculate. Assumptions: measured area, honest category, single property, no structural engineering scope.</div>
<p class="meta">Limitations: educational index only, not a quote, estimate or insurance valuation. Get itemized site based scopes for decisions. See <a href="/water-damage-costs/what-drives-water-damage-repair-cost/">what drives repair cost</a>.</p>
</div></section></div>
<script>
document.getElementById('calcCost').addEventListener('click',function(){
var area=Math.max(1,+document.getElementById('area').value||1);
var score=Math.min(100,Math.round(Math.min(34,Math.log10(area+1)*13)+(+document.getElementById('cont').value)+(+document.getElementById('mat').value)+(+document.getElementById('access').value)+Math.min(14,(+document.getElementById('days').value||0)*2)));
var band=score<30?'Lower complexity':score<55?'Moderate complexity':score<78?'High complexity':'Very high complexity';
document.getElementById('costResult').innerHTML='<strong class="big">'+score+' / 100</strong><strong>'+band+'</strong><p>Main drivers in your inputs are shown by the selections above. Next step: document scope with photos and request itemized estimates that separate mitigation from reconstruction.</p>';});
</script>'''
    page("/tools/cost-estimator/",f"Cost Educational Estimator | {BRAND}","Educational water damage cost complexity index with stated assumptions and no invented dollar averages.",body,"Tools")
    body='''<div class="wrap"><nav class="crumbs"><ol><li><a href="/">Home</a></li><li><a href="/tools/">Tools</a></li><li>Humidity Guide</li></ol></nav>
<section class="section"><div class="tool"><img class="tool-photo" src="https://images.pexels.com/photos/9547840/pexels-photo-9547840.jpeg?auto=compress&cs=tinysrgb&w=1200" alt="Measuring indoor humidity and moisture" width="1200" height="500" fetchpriority="high"><h1>Humidity and Moisture Guide</h1>
<p class="lead">Enter indoor relative humidity and temperature to interpret comfort, condensation and mold risk. Educational guidance only.</p>
<label for="rh">Relative humidity (%)</label><input id="rh" type="range" min="10" max="90" value="45"><p><strong id="rhVal">45%</strong></p>
<label for="temp">Indoor temperature (Fahrenheit)</label><input id="temp" type="number" value="70">
<div class="result" id="humResult" aria-live="polite"></div>
<p class="meta">Assumptions: one room reading, typical residential use. Cold surfaces condense earlier than room air suggests. Background: <a href="https://www.epa.gov/mold" rel="noopener" target="_blank">EPA mold and moisture guidance</a>.</p>
</div></section></div>
<script>
function hum(){var rh=+document.getElementById('rh').value,t=+document.getElementById('temp').value||70;document.getElementById('rhVal').textContent=rh+'%';
var tc=(t-32)*5/9,a=17.27,b=237.7,alpha=(a*tc)/(b+tc)+Math.log(rh/100),dewC=b*alpha/(a-alpha),dewF=dewC*9/5+32;
var msg=rh<30?'Dry air: comfort and wood shrinkage issues are more likely than mold.':rh<=50?'Generally comfortable range for many homes. Keep monitoring bathrooms, basements and cold corners.':rh<=60?'Elevated: condensation and mold risk rise, especially on cold surfaces. Improve ventilation and source control.':'High: sustained readings support mold risk. Find moisture sources, ventilate and dehumidify where needed.';
document.getElementById('humResult').innerHTML='<strong class="big">'+rh+'% RH</strong><p>'+msg+'</p><p>Approximate dew point: <strong>'+dewF.toFixed(0)+' F</strong>. Surfaces at or below this temperature can condense moisture.</p>';}
document.getElementById('rh').addEventListener('input',hum);document.getElementById('temp').addEventListener('input',hum);hum();
</script>'''
    page("/tools/humidity-guide/",f"Humidity and Moisture Guide | {BRAND}","Interactive relative humidity and dew point guide with condensation and mold risk interpretation.",body,"Tools")
    body='''<div class="wrap"><nav class="crumbs"><ol><li><a href="/">Home</a></li><li><a href="/tools/">Tools</a></li><li>Drying Time Calculator</li></ol></nav>
<section class="section"><div class="tool"><img class="tool-photo" src="https://images.pexels.com/photos/7513188/pexels-photo-7513188.jpeg?auto=compress&cs=tinysrgb&w=1200" alt="Cleaning and drying a wet floor" width="1200" height="500" fetchpriority="high"><h1>Drying Time Educational Calculator</h1>
<p class="lead">A factor based range, not an exact prediction. Real drying is verified by moisture readings against a dry reference.</p>
<label for="dmat">Material</label><select id="dmat"><option value="2">Drywall and insulation, opened cavity</option><option value="4">Wood framing or hardwood</option><option value="5">Layered flooring or cabinets</option><option value="1">Concrete surface moisture</option></select>
<label for="depth">Wet depth</label><select id="depth"><option value="0">Surface damp</option><option value="2">Saturated</option><option value="4">Standing water for many hours</option></select>
<label for="dhum">Indoor relative humidity during drying (%)</label><input id="dhum" type="number" min="10" max="90" value="40">
<label for="air">Airflow and dehumidification</label><select id="air"><option value="-1">Fans plus dehumidifier, monitored</option><option value="0">Fans only</option><option value="3">Little airflow, no dehumidifier</option></select>
<p style="margin-top:20px"><button class="primary" id="calcDry" type="button">Estimate drying range</button></p>
<div class="result" id="dryResult" aria-live="polite">Assumptions: source stopped, standing water extracted, clean water. Contaminated or hidden assemblies need assessment.</div>
</div></section></div>
<script>
document.getElementById('calcDry').addEventListener('click',function(){
var base=+document.getElementById('dmat').value+ +document.getElementById('depth').value+ +document.getElementById('air').value;
var hum=+document.getElementById('dhum').value||40; if(hum>55)base+=2; if(hum>70)base+=2; if(hum<35)base-=1;
var lo=Math.max(1,base),hi=lo+3;
document.getElementById('dryResult').innerHTML='<strong class="big">'+lo+' to '+hi+' days</strong><p>Educational range only. Verify with moisture meter trends against a known dry area before closing walls or replacing finishes. See <a href="/repair-and-restoration-education/structural-drying-science/">structural drying science</a>.</p>';});
</script>'''
    page("/tools/drying-time-calculator/",f"Drying Time Educational Calculator | {BRAND}","Factor based educational drying time range for drywall, wood and flooring with stated limitations.",body,"Tools")
    items=["Photograph the water source and shutoff position","Photograph each affected room, wide and close views","Record date and time first noticed, and likely cause","List damaged items with approximate age and condition","Record moisture readings with locations and dates","Save receipts for emergency materials and services","Keep insurer, landlord and contractor communications","Photograph high water marks before cleaning","Note mitigation steps taken and when","Store copies outside the damaged area"]
    checks="".join(f'<label class="check-item"><input type="checkbox" class="chk"><span>{esc(i)}</span></label>' for i in items)
    body=f'''<div class="wrap"><nav class="crumbs"><ol><li><a href="/">Home</a></li><li><a href="/tools/">Tools</a></li><li>Documentation Checklist</li></ol></nav>
<section class="section"><div class="tool"><img class="tool-photo" src="https://images.pexels.com/photos/29568695/pexels-photo-29568695.jpeg?auto=compress&cs=tinysrgb&w=1200" alt="Home paperwork ready for documentation" width="1200" height="500" fetchpriority="high"><h1>Water Damage Documentation Checklist</h1>
<p class="lead">Check items off, then print or copy your record. Nothing is uploaded or stored by this site.</p>{checks}
<p style="margin-top:20px"><button class="primary" id="copyBtn" type="button">Copy checklist</button> <button class="btn ghost" onclick="window.print()" type="button">Print checklist</button></p>
<div class="result" id="copyResult" aria-live="polite">Progress: 0 of {len(items)} complete.</div>
<p class="meta">Educational checklist only. Follow insurer or landlord instructions for your specific case.</p>
</div></section></div>
<script>
function upd(){{var c=document.querySelectorAll('.chk:checked').length;document.getElementById('copyResult').textContent='Progress: '+c+' of {len(items)} complete.';}}
document.querySelectorAll('.chk').forEach(function(x){{x.addEventListener('change',upd)}});
document.getElementById('copyBtn').addEventListener('click',function(){{var lines=['Water Damage Documentation Checklist'];document.querySelectorAll('.check-item').forEach(function(l){{lines.push((l.querySelector('input').checked?'[x] ':'[ ] ')+l.querySelector('span').textContent)}});
if(navigator.clipboard){{navigator.clipboard.writeText(lines.join('\\n')).then(function(){{document.getElementById('copyResult').textContent='Checklist copied.';}});}}}});
</script>'''
    page("/tools/documentation-checklist/",f"Documentation Checklist | {BRAND}","Checkable, printable and copyable water damage documentation checklist. No data is uploaded.",body,"Tools")
def build_simple_pages():
    simple("/about/","About Us","About the Water Damage Knowledge Hub, an informational and educational publishing platform.","<p>Water Damage Knowledge Hub is an informational and educational publishing platform covering water damage, flooding, mold, moisture, insurance education, costs and prevention.</p><h2>What we do</h2><p>We publish original guides, original educational tools and a transparent 200 topic roadmap. The United States is our primary market, with jurisdiction labels where rules differ.</p><h2>What we do not do</h2><ul><li>No pay per call.</li><li>No lead generation.</li><li>No contractor marketplace.</li><li>No service booking or quotation forms.</li><li>No fake local business pages.</li></ul><p>Final brand name and domain may be selected separately; this working brand is used consistently until then.</p>")
    simple("/editorial-policy/","Editorial Policy","Editorial policy: original content, named sources, no fabricated experts, statistics or prices.","<h2>Principles</h2><ul><li>Original, comprehensive educational content.</li><li>Trustworthy sources cited in sentence with links.</li><li>No fabricated experts, credentials, statistics, testimonials or prices.</li><li>Insurance and flood rules labelled by jurisdiction, never mixed between countries.</li><li>Cost content explains factors; estimators use an index, not invented averages.</li><li>Corrections are made when errors are identified, with updated dates.</li></ul><h2>Review</h2><p>Guides are prepared by the Editorial Team and checked for source accuracy, internal consistency and clear limitations before publication. We do not claim professional licensure.</p>")
    simple("/authors/","Authors","Author information for the Water Damage Knowledge Hub Editorial Team.","<p>Articles are published under the <strong>Water Damage Knowledge Hub Editorial Team</strong> byline. We do not invent individual experts or credentials.</p><p>Editorial work follows our <a href=\"/editorial-policy/\">editorial policy</a>: named public sources, jurisdiction labels, and clear limits on educational content.</p>")
    simple("/sources-and-references/","Sources and References","Primary public sources used across the site, including EPA, Ready.gov, FloodSmart and IICRC.","<p>Core public sources cited in sentence across guides:</p><ul><li><a href=\"https://www.epa.gov/mold\" rel=\"noopener\" target=\"_blank\">U.S. Environmental Protection Agency: Mold</a></li><li><a href=\"https://www.epa.gov/indoor-air-quality-iaq\" rel=\"noopener\" target=\"_blank\">EPA Indoor Air Quality</a></li><li><a href=\"https://www.ready.gov/floods\" rel=\"noopener\" target=\"_blank\">Ready.gov: Floods</a></li><li><a href=\"https://www.floodsmart.gov/\" rel=\"noopener\" target=\"_blank\">FloodSmart: National Flood Insurance Program</a></li><li><a href=\"https://iicrc.org/\" rel=\"noopener\" target=\"_blank\">IICRC</a></li></ul><p>Always check the source page for current guidance and jurisdiction.</p>")
    simple("/contact/","Contact","Contact information and honest note on forms.","<p>We are an educational publisher, not a restoration company. We cannot book services, provide quotations or assess your property.</p><div class=\"callout\"><h2>Contact form status</h2><p>No contact form is active at launch, and we do not publish a fake email address. A real, monitored contact route will be added with the final brand and domain. Until then, please use the guides, tools and sources on this site.</p></div><p>For emergencies, contact local emergency services. For flood warnings in the United States, follow official National Weather Service and local authority guidance.</p>")
    simple("/privacy-policy/","Privacy Policy","Privacy policy for an informational site with no accounts and no lead collection.","<p>This site is informational. At launch we do not offer accounts, sell services or collect leads.</p><h2>Data</h2><p>Hosting and analytics providers, if enabled by the site owner, may process standard technical data such as IP address, device and pages visited. Educational tools run in your browser; checklist and calculator inputs are not uploaded by this site.</p><h2>Advertising</h2><p>If Google AdSense or similar advertising is enabled in future, this policy and cookie consent handling will be updated before ads serve, in line with applicable requirements.</p><h2>Your choices</h2><p>You can control cookies in your browser. Contact routes will be published with the final brand setup.</p>")
    simple("/terms/","Terms and Conditions","Terms for using educational content on this site.","<p>Content on this site is educational and general. It is not professional, medical, legal, structural or insurance advice for your specific situation.</p><ul><li>Verify safety, health and insurance decisions with qualified professionals and official sources.</li><li>Do not rely on calculators as quotes or predictions.</li><li>External links are provided for reference; we do not control those sites.</li></ul>")
    simple("/cookie-policy/","Cookie Policy","Cookie policy and future advertising consent readiness.","<p>At launch this static site sets no advertising cookies of its own. Hosting or analytics, if enabled, may set technical cookies.</p><p>If advertising or analytics requiring consent is added, a consent mechanism and updated policy will be implemented where required, and content and advertisements will remain visually distinguishable.</p>")
    simple("/disclaimer/","Disclaimer","Disclaimer: educational information only, no services, no professional advice.","<p>Water Damage Knowledge Hub provides general educational information only.</p><ul><li>We do not sell restoration services, generate leads or book contractors.</li><li>We do not diagnose health, structural or insurance matters.</li><li>Cost and drying tools are educational, with stated assumptions and limitations.</li><li>Insurance and flood program information is jurisdiction labelled and policy wording controls.</li></ul><p>In an emergency, contact local emergency services and follow official guidance.</p>")
ROADMAP_COUNTS=[25,25,20,15,25,20,20,20,15,15]
ROADMAP_SUBJECTS=[
["water damage categories","clean water damage","gray water","black water","water intrusion","capillary action","hydrostatic pressure","moisture migration","building materials and water","drywall water damage","wood rot basics","insulation and water","flooring water damage","ceiling water damage","wall cavity moisture","water damage odors","secondary damage","drying verification","moisture mapping","thermal imaging basics","water damage documentation","emergency shutoff valves","water damage safety","contamination levels","restoration terminology"],
["burst pipes","frozen pipes","pinhole leaks","roof leaks","flashing failures","gutter overflow","appliance hoses","water heater leaks","toilet leaks","shower pan leaks","sewer backup","drain clogs","condensation leaks","ice dams","foundation seepage","window leaks","door threshold leaks","plumbing corrosion","water pressure damage","supply line failures","hvac condensate leaks","aquarium and tank leaks","sprinkler leaks","hidden slab leaks","attic moisture"],
["flash floods","river flooding","coastal flooding","storm surge","urban flooding","floodwater contamination","flood cleanup safety","flood damage documentation","flood zones","flood maps","flood warnings","sandbag limits","flood barriers","elevated utilities","flood vents","post flood drying","flood damaged flooring","flood and mold","flood insurance timing","community flood risk"],
["basement seepage","sump pump failure","window well flooding","foundation cracks","efflorescence","basement humidity","crawl space moisture","drain tile systems","sewer backup in basements","basement flooring choices","finished basement risks","basement mold prevention","hydrostatic pressure","basement waterproofing education","radon and moisture"],
["mold growth conditions","black mold claims","mold on drywall","mold in bathrooms","mold in attics","mold in basements","humidity control","dew point","condensation on windows","moisture meters","hygrometers","dehumidifier sizing","ventilation and moisture","mold cleaning guidance","mold testing limits","musty odors","dust mites and humidity","cold surface mold","insulation and condensation","vapor barriers","air sealing and moisture","bathroom exhaust fans","kitchen moisture","laundry room humidity","crawl space humidity"],
["seasonal maintenance","gutter cleaning","downspout extensions","grading and drainage","hose replacement","leak sensors","automatic shutoff valves","pipe insulation","caulk and sealant","roof inspections","attic ventilation","appliance maintenance","water heater maintenance","sump pump testing","window maintenance","door weatherproofing","landscape drainage","tree roots and drains","vacation home water safety","rental property checks"],
["homeowners water coverage","flood insurance basics","sewer backup endorsements","mold sublimits","deductibles explained","claim documentation","mitigation duties","sudden versus gradual damage","policy exclusions","contents coverage","additional living expense","nfip versus private flood","flood zone insurance","claim timelines","adjuster visits","repair estimates and claims","denied claim education","renters insurance water","condo water coverage","landlord insurance water"],
["water extraction","structural drying","dehumidification","air movers","drying drywall","drying hardwood","drying concrete","cavity drying","containment basics","cleaning after water damage","odor control","carpet and pad decisions","cabinet drying","tile and grout drying","insulation removal","antimicrobial education","drying verification","reconstruction sequencing","painting after water damage","flooring replacement"],
["cost factors","mitigation versus reconstruction","drying equipment costs","demolition scope","disposal costs","material replacement","labor scope","estimate line items","change orders","insurance estimate gaps","emergency versus planned repair","basement repair scope","mold remediation scope","flood repair scope","budget planning"],
["moisture measurement","hygrometer use","thermal cameras","data logging","drying calculators","cost estimators","documentation checklists","reading standards","reading research","source evaluation","home moisture audits","leak detection tools","smart water monitors","weather data for homeowners","glossary of terms"],
]
def roadmap_rows():
    rows=[]
    for ci,c in enumerate(CATEGORIES):
        subs=ROADMAP_SUBJECTS[ci]; assert len(subs)==ROADMAP_COUNTS[ci],(c,len(subs))
        for j,s in enumerate(subs):
            title=s[0].upper()+s[1:]+": Educational Guide"
            intent=["Informational","How to","Comparison","Checklist"][j%4]
            rows.append((ci,title,intent,cat_url(c)))
    assert len(rows)==200
    return rows
def build_roadmap():
    rows=roadmap_rows()
    md=["# 200 Topic Editorial Roadmap","","Counts per PRD: 25/25/20/15/25/20/20/20/15/15 = 200. Launch guides are published first; remaining topics are planned, not published thin.",""]
    for ci,c in enumerate(CATEGORIES):
        md.append(f"## {c[1]} ({ROADMAP_COUNTS[ci]})"); md.append("")
        md.append("| # | Topic | Search intent | Category | Internal link target | Primary keyword |")
        md.append("|---|---|---|---|---|---|")
        for n,(rci,title,intent,target) in enumerate([r for r in rows if r[0]==ci],1):
            kw=title.replace(": Educational Guide","").lower()
            md.append(f"| {n} | {title} | {intent} | {c[1]} | {target} | {kw} |")
        md.append("")
    write("docs/content-roadmap-200.md","\n".join(md))
    sections=""
    for ci,c in enumerate(CATEGORIES):
        items="".join(f"<li>{esc(t)} <span class='meta'>({esc(i)} intent, links to <a href='{target}'>{esc(c[1])}</a>)</span></li>" for rci,t,i,target in rows if rci==ci)
        sections+=f"<h2>{esc(c[1])} ({ROADMAP_COUNTS[ci]} topics)</h2><ol>{items}</ol>"
    cr,sch=crumbs([("Home","/"),("200 Topic Roadmap",None)])
    body=f'<div class="wrap">{cr}<article class="prose" style="margin:18px 0 56px"><h1>200 Topic Editorial Roadmap</h1><p class="lead">Our transparent publishing plan: 200 mapped topics across 10 categories. We launch with {len(A)} researched guides and publish the rest in phases, never as thin mass content.</p>{sections}</article></div>'
    page("/roadmap/",f"200 Topic Roadmap | {BRAND}","Transparent 200 topic editorial roadmap across 10 water damage categories with intent and internal linking targets.",body,"Resources",[sch])
def build_search_sitemap_404():
    cats_opts="".join(f'<button type="button" data-cat="{esc(c[1])}">{esc(c[1])}</button>' for c in CATEGORIES)
    body=f'''<div class="wrap"><section class="section"><h1>Search Guides</h1>
<form action="/search/" method="get" role="search" class="hero-search" style="max-width:720px"><label class="sr" for="sq">Search</label><input id="sq" name="q" type="search" placeholder="Search water damage topics..."><button class="primary" type="submit">Search</button></form>
<div class="filters" id="catFilters"><button type="button" data-cat="" class="on">All categories</button>{cats_opts}</div>
<div id="results" class="grid" aria-live="polite"></div>
<p class="meta">No results? Try broader terms: mold, basement, flood, insurance, drying, leak.</p></section></div>
<script>
var params=new URLSearchParams(location.search),q=(params.get('q')||'').toLowerCase(),cat='';
document.getElementById('sq').value=params.get('q')||'';
function render(data){{var m=data.filter(function(x){{return (!cat||x.category===cat)&&(!q||(x.title+' '+x.category+' '+x.desc).toLowerCase().indexOf(q)>-1)}});
document.getElementById('results').innerHTML=m.length?m.map(function(x){{return '<article class="card">'+(x.img?'<a href="'+x.url+'"><img src="'+x.img+'" alt="'+x.title.replace(/"/g,'')+'" width="800" height="450" loading="lazy"></a>':'')+'<div class="card-body"><span class="tag">'+x.category+'</span><h3><a href="'+x.url+'">'+x.title+'</a></h3><p>'+x.desc+'</p></div></article>'}}).join(''):'<p>No guides match. Try: mold, basement, flood, insurance.</p>';}}
fetch('/assets/search-index.json').then(function(r){{return r.json()}}).then(function(data){{window._idx=data;render(data);
document.querySelectorAll('#catFilters button').forEach(function(b){{b.addEventListener('click',function(){{document.querySelectorAll('#catFilters button').forEach(function(x){{x.classList.remove('on')}});b.classList.add('on');cat=b.dataset.cat;render(data);}})}});}});
</script>'''
    page("/search/",f"Search | {BRAND}","Search water damage guides by topic and category.",body,"",noindex=True)
    # sitemap page built after all pages known in main
    body='''<div class="wrap"><section class="section" style="text-align:center"><h1>Page Not Found</h1><p class="lead" style="margin-inline:auto">The page you requested does not exist or has moved.</p><p><a class="btn" href="/">Go to homepage</a> <a class="btn ghost" href="/search/">Search guides</a></p></section></div>'''
    # write 404 directly using page then move
    page("/404/",f"Page Not Found | {BRAND}","Page not found.",body,"",noindex=True)
    import shutil; shutil.move(os.path.join(ROOT,"404/index.html"),os.path.join(ROOT,"404.html")); os.rmdir(os.path.join(ROOT,"404"))
def build_assets():
    write("assets/style.css",CSS); write("assets/app.js",JS)
    write("images/logo.svg",f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">{LOGO.split(">",1)[1]}')
    write("favicon.svg",f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">{LOGO.split(">",1)[1]}')
    write("images/home-hero.svg",hero_svg("Water Damage Knowledge Hub","#087EAA",3))
    for i,c in enumerate(CATEGORIES): write(f"images/{c[0]}.svg",hero_svg(c[1],c[4],i+5))
    for i,a in enumerate(A): write(f"images/{a[0]}.svg",topic_art(a[0],a[2],CATEGORIES[a[1]][4]) if a[0] in RICH else hero_svg(a[2],CATEGORIES[a[1]][4],i+11))
    idx=[{"title":a[2],"category":CATEGORIES[a[1]][1],"desc":a[3],"url":art_url(a),"img":art_photo(a,800)} for a in A]
    idx+=[{"title":c[1],"category":"Category","desc":c[2],"url":cat_url(c),"img":cat_photo(c,800)} for c in CATEGORIES]
    idx+=[{"title":"Cost Educational Estimator","category":"Tools","desc":"Complexity index tool","url":"/tools/cost-estimator/"},{"title":"Humidity and Moisture Guide","category":"Tools","desc":"Relative humidity and dew point tool","url":"/tools/humidity-guide/"},{"title":"Drying Time Calculator","category":"Tools","desc":"Educational drying range tool","url":"/tools/drying-time-calculator/"},{"title":"Documentation Checklist","category":"Tools","desc":"Checkable damage record","url":"/tools/documentation-checklist/"}]
    write("assets/search-index.json",json.dumps(idx,indent=1))
    write("manifest.webmanifest",json.dumps({"name":BRAND,"short_name":"Water Damage Hub","start_url":"/","display":"standalone","background_color":"#F7F9FC","theme_color":"#103B5C","icons":[{"src":"/images/logo.svg","sizes":"any","type":"image/svg+xml"}]},indent=1))
    write("robots.txt",f"User-agent: *\nAllow: /\nDisallow: /search/\nSitemap: {BASE}/sitemap.xml\nSitemap: {BASE}/image-sitemap.xml\n")
    write("vercel.json",json.dumps({"cleanUrls":True,"trailingSlash":True,"headers":[{"source":"/(.*)","headers":[{"key":"X-Content-Type-Options","value":"nosniff"},{"key":"Referrer-Policy","value":"strict-origin-when-cross-origin"}]}]},indent=1))
def build_sitemaps():
    # sitemap page
    links="".join(f'<li><a href="{p}">{esc(t)}</a></li>' for p,t,d in pages)
    cr,sch=crumbs([("Home","/"),("Sitemap",None)])
    body=f'<div class="wrap">{cr}<article class="prose" style="margin:18px 0 56px"><h1>Sitemap</h1><p>{len(pages)+1} indexable pages including {len(A)} guides and 10 categories.</p><ul>{links}</ul></article></div>'
    page("/sitemap/",f"Sitemap | {BRAND}","HTML sitemap of all guides, categories, tools and information pages.",body,"Resources",[sch])
    urls="".join(f"<url><loc>{BASE}{p}</loc><lastmod>{TODAY}</lastmod></url>" for p,t,d in pages)
    write("sitemap.xml",f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    imgs=""
    for a in A: imgs+=f"<url><loc>{BASE}{art_url(a)}</loc><image:image><image:loc>{art_photo(a,1200)}</image:loc><image:title>{esc(a[2])}</image:title></image:image></url>"
    write("image-sitemap.xml",f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">{imgs}</urlset>')
def build_docs():
    write("docs/PRD.md",f"""# Water Damage Knowledge Hub PRD (faithful summary)

Source: Tahir PRD, 1 Jan 2027. Positioning locked: Water Damage = 100% informational and educational authority website. No pay per call, lead generation, contractor marketplace or service booking. Goal: Google organic traffic, topical authority, SEO, future AdSense.

- Markets: United States primary; United Kingdom, Canada, Australia secondary. Language: English (US).
- Design: Deep Navy #103B5C, Ocean Blue #087EAA, Aqua #39B9D5, Ice Blue #EAF5F9, Off White #F7F9FC, Slate #253447. Manrope headings, Inter body. Original droplet plus house SVG logo and favicon.
- Architecture: homepage, 10 categories (Fundamentals, Causes and Types, Flood, Basement, Mold and Moisture, Prevention, Insurance, Repair and Restoration Education, Costs, Tools and Research), article template with TOC, breadcrumbs, related guides, FAQs, key takeaways.
- Content: 200 topic roadmap (25/25/20/15/25/20/20/20/15/15), launch 30 to 40 researched guides, no thin mass publishing, no fabricated experts, statistics or prices.
- Tools: cost educational estimator, humidity guide, drying time calculator, documentation checklist, all with assumptions.
- SEO: clean URLs, sitemap, image sitemap, robots, canonical, OG and Twitter, Organization, WebSite, Article, BreadcrumbList and FAQ schema. No LocalBusiness, fake reviews or service schema.
- Pages: About, Editorial Policy, Contact, Authors, Sources, Privacy, Terms, Cookie Policy, Disclaimer, Sitemap, 404.
- Performance and accessibility targets: LCP 2.5s or less, INP 200ms or less, CLS 0.1 or less, WCAG 2.2 AA target, responsive 320 to 1920px, reduced motion respected.
- Account rule: info.thetahirabbas@gmail.com for GitHub and Vercel.
- Pending owner items: final brand and domain, GA4, Search Console, AdSense application and credentials.
""")
    write("README.md",f"""# {BRAND}

100% informational and educational website about water damage, flooding, mold, moisture, insurance education, costs and prevention. No services, lead generation or booking.

## Stack
Static generated HTML, CSS and JavaScript for speed and reliability. Generator: `build.py` with content in `data.py`. Regenerate with `python3 build.py`. Set `SITE_BASE` to the production URL for canonicals and sitemaps.

## Content
- {len(A)} launch guides across 10 categories
- 200 topic roadmap in `docs/content-roadmap-200.md`
- 4 educational tools under `/tools/`
- PRD summary in `docs/PRD.md`

## Deployment
Vercel static deployment linked to this GitHub repository. Account: info.thetahirabbas@gmail.com.
""")
def main():
    build_assets(); build_home(); build_categories(); build_articles(); build_tools(); build_simple_pages(); build_roadmap(); build_search_sitemap_404(); build_sitemaps(); build_docs()
    print(f"pages={len(pages)} articles={len(A)} categories={len(CATEGORIES)} base={BASE}")
if __name__=="__main__": main()
