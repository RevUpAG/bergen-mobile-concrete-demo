#!/usr/bin/env python3
"""src/ -> the proposal at the root and the website under site/ (English) and site/es/ (Spanish).
The old pumping address keeps working through a redirect page.
Fails if a file, image or anchor is missing, if a phone link is not dispatch, if email creeps back in,
if a link goes to their old site, if wording Matt asked to drop comes back, or if any Spanish text is missing."""
import hashlib, html, json, os, pathlib, re
here = pathlib.Path(__file__).parent
read = lambda f: (here / f).read_text(encoding='utf8')
TEL = '+12017977550'  # dispatch takes calls and texts on this number: confirm the texting number before launch
PUMP = 'concrete-pumping-service-new-jersey/'
SITE = 'site/'
LIVE = 'https://revupag.github.io/bergen-mobile-concrete-demo/'
NAV = [('#equipment', 'Equipment'), (PUMP, 'Pumping'), ('#metered', 'Why metered'), ('#quote', 'Calculator'), ('#reviews', 'Reviews'), ('#area', 'Service area')]
DROP = ['over the house', 'over roofs', 'email', 'mailto:', '@gmail', 'get a quote', 'quote it this way', 'keep going', 'correo', 'sobre la casa']
KEEP = {'Bergen Mobile Concrete', 'Rev Up Agency Group', 'Facebook', 'Instagram', 'YouTube', 'Ver en español', 'View in English', 'EN', 'ES',
        'Matt', 'Paula', 'Tim Conlon, TPC Landscape', '201-797-7550', 'Patio'}

BIZ = {"@type": "HomeAndConstructionBusiness", "@id": "https://www.bergenmobileconcrete.com/#business", "name": "Bergen Mobile Concrete",
       "description": "Ready mix concrete supplier with metered mobile mixers, concrete buggy, line pumping and boom pumping.", "telephone": "+1-201-797-7550",
       "logo": LIVE + "img/logo.webp", "image": LIVE + "img/share.jpg", "url": "https://www.bergenmobileconcrete.com/", "knowsLanguage": ["en", "es"],
       "address": {"@type": "PostalAddress", "streetAddress": "67 Goffle Rd", "addressLocality": "Hawthorne", "addressRegion": "NJ", "postalCode": "07506", "addressCountry": "US"},
       "areaServed": ["Bergen County, NJ", "Passaic County, NJ", "Morris County, NJ", "Essex County, NJ", "Hudson County, NJ"], "paymentAccepted": "Credit Card, Debit Card",
       "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "opens": "07:00", "closes": "17:00"}],
       "sameAs": ["https://www.facebook.com/BergenMobileConcrete", "https://www.instagram.com/bergenmobileconcrete/", "https://www.youtube.com/@BergenMobileConcreteHawthorne"]}
LD = {'index.html': {"@context": "https://schema.org", **BIZ},
      'pumping.html': {"@context": "https://schema.org", "@type": "Service", "serviceType": "Concrete pumping", "name": "Concrete line pumping and boom pumping",
                       "url": "https://www.bergenmobileconcrete.com/" + PUMP, "provider": BIZ, "areaServed": BIZ["areaServed"]}}

ARROW = {'-1': 'M15 4 7 12l8 8', '1': 'm9 4 8 8-8 8'}
def ctl(what):
    b = lambda d, w: f'<button type="button" aria-label="{w} {what}" data-d="{d}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ARROW[d]}"/></svg></button>'
    return (f'<div class="ctl">{b("-1", "Previous")}<div class="dots" role="group" aria-label="Choose a {what}"></div>{b("1", "Next")}'
            '<button type="button" class="pp" aria-label="Pause"><svg class="a" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14M16 5v14"/></svg><svg class="b" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></button></div>')
def faq(q, a):
    return f'<details name="faq"><summary>{q}<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v18M3 12h18"/></svg></summary><p>{a}</p></details>'
def end(title):
    return (f'<section class="end" aria-labelledby="h-e" data-nodock>\n  <div class="wrap">\n    <h2 id="h-e"><span class="livery">{title}</span></h2>\n'
            '    <div class="cta"><a class="btn ink" href="tel:+12017977550"><svg aria-hidden="true"><use href="#tel"/></svg>Call dispatch to order</a>'
            '<a class="btn line" href="sms:+12017977550" data-sms><svg aria-hidden="true"><use href="#sms"/></svg>Text dispatch</a></div>\n  </div>\n</section>')
def order(o, root):
    vias = '\n            '.join(f'<label><input type="radio" name="via" value="{v}" data-label="{html.escape(lab)}" data-say="{html.escape(say)}"{" checked" if i == 0 else ""}><span>{short}</span></label>'
                                   for i, (v, short, lab, say) in enumerate(o['vias']))
    s = read('src/_order.html')
    for k, x in dict(h2=o['h2'], lede=o['lede'], vias=vias, v5=' v5' if len(o['vias']) == 5 else '', root=root).items(): s = s.replace('{{%s}}' % k, x)
    s = s.replace(f'name="kind" value="{o["kind"]}"', f'name="kind" value="{o["kind"]}" checked')
    for d in re.findall(r'<div class="dims" data-for="(\w+)"[^>]*>', s):  # without JavaScript the chosen kind's sizes show
        s = re.sub(rf'<div class="dims" data-for="{d}"( hidden)?>', f'<div class="dims" data-for="{d}"' + ('' if d == o['kind'] else ' hidden') + '>', s)
    return s

# ---- Spanish: every visible text, alt, label, placeholder and description needs an entry in src/es.json
ES = json.loads(read('src/es.json'))
missing = {}
def tr(t):
    k = re.sub(r'\s+', ' ', html.unescape(t)).strip()
    if not re.search(r'[A-Za-z]', k) or k in KEEP or k.startswith('{{'): return t
    out = ES.get(k)
    if out is None: missing[k] = ''; return t
    lead, tail = re.match(r'^\s*', t).group(0), re.search(r'\s*$', t).group(0)
    return lead + html.escape(out, quote=False) + tail
def spanish(pg):
    parts = re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)', pg, flags=re.S)
    for i, p in enumerate(parts):
        if not p: continue
        if p.startswith('<script') or p.startswith('<style'): continue
        if p.startswith('<'):
            p = re.sub(r'\b(alt|aria-label|placeholder|title|data-label)="([^"]*)"', lambda m: f'{m.group(1)}="{html.escape(html.unescape(tr(m.group(2))))}"', p)
            if re.match(r'<meta\b', p) and re.search(r'(name="description"|property="og:(title|description|image:alt)")', p):
                p = re.sub(r'content="([^"]*)"', lambda m: f'content="{html.escape(html.unescape(tr(m.group(1))))}"', p)
            parts[i] = p
        else:
            parts[i] = tr(p)
    return ''.join(parts)

ver = lambda f: f'{f}?v={hashlib.md5(read(f).encode()).hexdigest()[:8]}'
layout = read('src/_layout.html').replace('style.css"', ver('style.css') + '"').replace('app.js"', ver('app.js') + '"')
built = {}
for f in sorted((here / 'src').glob('[a-z]*.html')):
    if f.name == 'proposal.html': continue
    raw = f.read_text(encoding='utf8'); meta = json.loads(re.match(r'<!--(\{.*?\})-->', raw, re.S).group(1)); src = raw.split('-->', 1)[1].strip()
    for lang in ('en', 'es'):
        base = SITE + ('es/' if lang == 'es' else '') + meta['canon']   # folder of this page
        other = SITE + ('' if lang == 'es' else 'es/') + meta['canon']
        rel = lambda target: './' if os.path.relpath(target, base) == '.' else os.path.relpath(target, base) + '/'
        root, site = rel('.') if rel('.') != './' else '', rel(SITE + ('es/' if lang == 'es' else ''))
        site = '' if site == './' else site
        here_nav = meta.get('nav', 'home')
        def link(u):
            if u == PUMP: return './' if here_nav == 'pumping' else site + PUMP
            return u if here_nav == 'home' or u == '#quote' else (site or './') + u
        nav = ''.join(f'<li><a href="{link(u)}"' + (' aria-current="page"' if u == PUMP and here_nav == 'pumping' else '') + f'>{t}</a></li>' for u, t in NAV)
        body = src.replace('{{order}}', order(meta['order'], '{{root}}'))
        body = re.sub(r'\{\{ctl:(\w+)\}\}', lambda m: ctl(m.group(1)), body)
        body = re.sub(r'\{\{faq:([^|]+)\|([^}]+)\}\}', lambda m: faq(m.group(1), m.group(2)), body)
        body = re.sub(r'\{\{end:([^}]+)\}\}', lambda m: end(m.group(1)), body)
        pg = layout
        for k, x in dict(title=html.escape(meta['title'], quote=False), desc=html.escape(meta['desc']), canon=('es/' if lang == 'es' else '') + meta['canon'], canon_en=meta['canon'],
                         ogtitle=html.escape(meta['ogtitle']), ogdesc=html.escape(meta['ogdesc']), preload=meta['preload'], nav=nav, body=body,
                         ld=json.dumps(LD[f.name], ensure_ascii=False, separators=(',', ':')), lang=lang, locale='es_US' if lang == 'es' else 'en_US',
                         alt=rel(other), altlang='en' if lang == 'es' else 'es', ALT='EN' if lang == 'es' else 'ES', altname='View in English' if lang == 'es' else 'Ver en español',
                         home=site or './').items():
            pg = pg.replace('{{%s}}' % k, x)
        pg = pg.replace('{{root}}', root).replace('{{site}}', site)
        assert '{{' not in pg, (f.name, lang, re.findall(r'\{\{[^}]*\}\}', pg)[:3])
        built[base + 'index.html'] = spanish(pg) if lang == 'es' else pg

if missing:
    raise SystemExit(f'{len(missing)} texts have no Spanish yet (add them to src/es.py):\n' + '\n'.join(missing))

# ---- the proposal at the root, and the old pumping address sends visitors to its new home
# Before/after rows: each "before" was checked on bergenmobileconcrete.com on a phone, November 29, 2026
ROWS = [('First screen on a phone', 'Your logo, with no headline and no buttons', 'Headline, Call and Text buttons, 4.8★ from 168 reviews'),
        ('How customers order', 'A form: name, email, phone and “May we send you future emails?”', 'Call dispatch, then text the agreed details'),
        ('Order details in writing', 'None: the form has no yards, day or equipment', 'A ready text: yards, town, day and equipment'),
        ('Calculator', 'Shows cubic yards, then stops', 'Estimate in ¼ yards, then call or text'),
        ('Pumping page', 'Text, one photo and a phone number', 'Choices for homeowners, specs for masons, job photos'),
        ('Google reviews', 'Not on the site', 'On the home page'),
        ('Languages', 'English only', 'English and Spanish')]
X = '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="m4 4 10 10M14 4 4 14"/></svg>'
V = '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="m3.5 9.5 3.5 3.5 7.5-8"/></svg>'
rows = '\n          '.join(f'<div class="row"><h3>{f}</h3><div class="was">{X}<span><span class="sr">Before: </span>{a}</span></div><div class="now">{V}<span><span class="sr">Now: </span>{n}</span></div></div>' for f, a, n in ROWS)
built['index.html'] = read('src/proposal.html').replace('{{rows}}', rows).replace('{{bars}}', '<i style="--h:0"></i>' * 12)
assert '{{' not in built['index.html'] and 'href="site/"' in built['index.html']
stub = re.sub(r'<body>.*', '', built[SITE + PUMP + 'index.html'], flags=re.S).split('<link rel="preload"')[0]
stub = re.sub(r'<script>document\.documentElement.*?</script>\n?', '', stub, flags=re.S).replace('../../', '../')
built[PUMP + 'index.html'] = stub + f'''<meta http-equiv="refresh" content="0; url=../{SITE}{PUMP}">
<script>location.replace('../{SITE}{PUMP}' + location.search + location.hash)</script>
</head>
<body><p><a href="../{SITE}{PUMP}">Concrete pumping, Bergen Mobile Concrete</a></p></body>
</html>
'''

# ---- checks
ids = {o: set(re.findall(r'\bid="([^"]+)"', b)) for o, b in built.items()}
for out, b in built.items():
    if out == PUMP + 'index.html': continue
    low = re.sub(r'<script type="application/ld\+json">.*?</script>', '', b, flags=re.S).lower()
    if out.startswith(SITE):
        assert 'name="robots" content="noindex"' in b and b.count('<h1') == 1 and 'data-demo' in b, out
        assert set(re.findall(r'(?:tel|sms):(\+?\d+)', b)) == {TEL}, (out, set(re.findall(r'(?:tel|sms):(\+?\d+)', b)))
        for w in DROP: assert w not in low, (out, w)
    assert not re.findall(r'<a\b[^>]*href="https?://(?:www\.)?bergenmobileconcrete\.com', b), (out, 'link to the old site')
    assert len(ids[out]) == len(re.findall(r'\bid="', b)), (out, 'duplicate id')
    d = os.path.dirname(out)
    rel = lambda u: os.path.normpath(os.path.join(d, u or '.'))
    page = lambda u: (lambda r: 'index.html' if r == '.' else r + '/index.html' if u.endswith('/') or u in ('', './') else r)(rel(u))
    for h in re.findall(r'href="([^"]*#[^"]+)"', b):
        u, frag = h.split('#', 1)
        assert frag in ids.get(out if u == '' else page(u), set()), (out, h)
    for u in re.findall(r'(?:src|href)="(?!https?:|tel:|sms:|#|data:|mailto:)([^"#?]+)', b):
        assert page(u) in built or (here / rel(u)).is_file(), (out, u)

for out, b in built.items():
    (here / out).parent.mkdir(parents=True, exist_ok=True); (here / out).write_text(b, encoding='utf8')
    print(f'{out:56} {len(b):6} bytes')
