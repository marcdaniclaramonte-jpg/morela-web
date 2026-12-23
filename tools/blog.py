#!/usr/bin/env python3
"""
Generador del BLOG de MORELA.

- Los datos de cada artículo (título, categoría, fecha, foto, textos de la
  tarjeta y del recuadro final) están en la lista POSTS.
- El cuerpo de cada artículo está en tools/blog/<slug>.html (HTML sencillo:
  <p>, <h2>, <h3>, <ul>, <figure>). Las preguntas que haya bajo el <h2>
  "Preguntas frecuentes" se marcan también para Google (FAQPage).

Uso (desde la raíz del repo):   python3 tools/blog.py

Reescribe blog/index.html y blog/<slug>.html, y añade los artículos al
sitemap.xml. Para un artículo nuevo: crea tools/blog/<slug>.html, añádelo
arriba del todo en POSTS y ejecuta el script.
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from servicios import PAGE_CSS, PAGE_JS, SITE, TEL, WA_SVG, ARROW, e, wa, nav, footer  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTHOR = "Paula Pastor"

# Más reciente primero
POSTS = [
    dict(
        slug="microblading-nanopigmentacion-powder-brows",
        cat="Cejas", date="2026-12-23",
        title="Microblading, nanopigmentación o powder brows: cómo elegir la técnica de cejas que va contigo",
        description="Diferencias entre microblading, nanopigmentación y powder brows: cómo es cada resultado, a quién le va mejor y cómo elegir tu técnica de cejas en Vila-real.",
        excerpt="Pelo a pelo, trazo suave o efecto maquillaje: te explicamos en qué se diferencian las técnicas de cejas, a quién le va mejor cada una y cómo elegir la tuya.",
        img=("serv-cejas.jpg", 1400, 788, "50% 40%"),
        alt="Cejas diseñadas y pigmentadas en MORELA clínica estética, Vila-real",
        cta_title="¿Aún no sabes qué técnica es la tuya?",
        cta_text="Ven a tu primera consulta gratuita: diseñamos tus cejas contigo y te recomendamos la técnica que mejor encaja con tu piel y tu estilo.",
        wa_text="Hola Paula! He leído el artículo de cejas y me gustaría pedir mi primera consulta gratuita ✨",
    ),
    dict(
        slug="micropigmentacion-cejas-vila-real",
        cat="Cejas", date="2026-06-25",
        title="Micropigmentación de cejas en Vila-real: qué esperar en tu primera sesión",
        description="¿Te haces la micropigmentación de cejas por primera vez en Vila-real? Te explicamos el diseño, la sensación, la duración, los cuidados y el resultado paso a paso.",
        excerpt="Diseño previo, sensación, duración y cuidados: así es, paso a paso, una primera sesión de micropigmentación de cejas en nuestra clínica.",
        img=("cejaschica.jpeg", 1600, 1600, "50% 40%"),
        alt="Antes y después de una micropigmentación de cejas realizada en Vila-real",
        cta_title="¿Lista para tus cejas perfectas?",
        cta_text="Reserva tu primera sesión de micropigmentación de cejas en MORELA y resolvemos todas tus dudas sin compromiso.",
        wa_text="Hola Paula! Quiero información sobre la micropigmentación de cejas ✨",
    ),
    dict(
        slug="extensiones-pestanas-vila-real",
        cat="Pestañas", date="2026-06-25",
        title="Extensiones de pestañas en Vila-real: tipos y cuál es mejor para ti",
        description="Pelo a pelo, volumen ruso, híbridas o efecto rímel: descubre los tipos de extensiones de pestañas en Vila-real y cuál se adapta mejor a tu mirada y tu estilo.",
        excerpt="Pelo a pelo, volumen o híbridas: te explicamos los tipos de extensiones de pestañas y cómo elegir la técnica ideal para tu mirada.",
        img=("serv-pestanas.jpg", 880, 1100, "50% 35%"),
        alt="Clientas con extensiones de pestañas realizadas en MORELA, Vila-real",
        cta_title="¿Cuál es tu mirada ideal?",
        cta_text="Cuéntanos qué efecto buscas y te recomendamos la técnica de pestañas que mejor va con tus ojos y tu día a día.",
        wa_text="Hola Paula! Quiero información sobre las extensiones de pestañas ✨",
    ),
    dict(
        slug="depilacion-laser-castellon",
        cat="Depilación láser", date="2026-06-25",
        title="Depilación láser en Castellón: preguntas frecuentes",
        description="¿Duele la depilación láser? ¿Cuántas sesiones necesito? ¿Sirve para mi tipo de piel? Resolvemos las preguntas frecuentes sobre la depilación láser en Castellón.",
        excerpt="¿Duele? ¿Cuántas sesiones necesito? ¿Sirve para todo tipo de piel? Resolvemos las dudas más habituales sobre la depilación láser.",
        img=("fotocara.jpeg", 739, 1448, "50% 30%"),
        alt="Piel cuidada tras depilación láser en Castellón",
        cta_title="¿Tienes más dudas sobre el láser?",
        cta_text="Escríbenos y te asesoramos sin compromiso sobre las sesiones que necesitas según tu piel y tu vello.",
        wa_text="Hola Paula! Quiero información sobre la depilación láser ✨",
    ),
]

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def fecha(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MESES[int(m) - 1]} {y}"


def body_of(p):
    return open(os.path.join(ROOT, "tools", "blog", p["slug"] + ".html"), encoding="utf-8").read()


def minutos(html_text):
    words = len(re.sub(r"<[^>]+>", " ", html_text).split())
    return max(2, math.ceil(words / 200))


def faqs(html_text):
    m = re.search(r"<h2>\s*Preguntas frecuentes[^<]*</h2>(.*?)(?=<h2>|\Z)", html_text, re.S)
    if not m:
        return []
    out = []
    for q, a in re.findall(r"<h3>(.*?)</h3>\s*(<p>.*?</p>(?:\s*<p>.*?</p>)*)", m.group(1), re.S):
        clean = lambda t: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t)).strip()
        out.append((clean(q), clean(a)))
    return out


BLOG_CSS = r"""
.b-wrap{max-width:760px;margin:0 auto;padding:0 clamp(1.1rem,4vw,2rem)}
.b-top{padding-top:calc(84px + clamp(1.5rem,4vw,3rem))}
.b-back{display:flex;flex-wrap:wrap;align-items:center;gap:.7rem;margin-bottom:1.6rem;font-size:.8rem;color:var(--muted)}
.b-back a{display:inline-flex;align-items:center;gap:.35rem;transition:color .3s}
.b-back a:hover{color:var(--gold-dark)}
.b-back svg{width:14px;height:14px}
.b-pill{display:inline-block;padding:.28rem .8rem;border-radius:999px;border:1px solid rgba(201,169,110,.55);background:rgba(201,169,110,.1);color:var(--gold-dark);font-size:.72rem;letter-spacing:.02em;white-space:nowrap}
.b-h1{font-family:var(--font-display);font-weight:400;font-size:clamp(2.1rem,5.2vw,3.4rem);line-height:1.1;color:var(--ink);letter-spacing:-.005em}
.b-meta{display:flex;flex-wrap:wrap;gap:.35rem .9rem;margin-top:1.2rem;padding-bottom:1.6rem;border-bottom:1px solid rgba(201,169,110,.35);font-size:.8rem;color:var(--muted)}
.b-meta b{color:var(--ink);font-weight:400}
.b-meta span[aria-hidden]{opacity:.5}
.b-cover{margin:2rem 0 2.4rem;border-radius:18px;overflow:hidden;aspect-ratio:16/9;background:#e6ddd2}
.b-cover img{width:100%;height:100%;object-fit:cover}
/* Cuerpo del artículo */
.prose{font-size:1.02rem;line-height:1.85;font-weight:300;color:#3a3430}
.prose>*+*{margin-top:1.15rem}
.prose .lead{font-size:1.1rem;color:var(--ink)}
.prose a{color:var(--gold-dark);border-bottom:1px solid rgba(168,126,60,.35);transition:border-color .3s}
.prose a:hover{border-color:var(--gold-dark)}
.prose strong{font-weight:400;color:var(--ink)}
.prose h2{font-family:var(--font-display);font-weight:400;font-size:clamp(1.6rem,3.4vw,2.05rem);line-height:1.2;color:var(--ink);margin-top:3rem}
.prose h3{font-family:var(--font-body);font-weight:400;font-size:1.05rem;color:var(--gold-dark);margin-top:2rem}
.prose h2+h3{margin-top:1.2rem}
.prose ul,.prose ol{background:#F4EEE6;border-left:3px solid var(--gold);border-radius:0 12px 12px 0;padding:1.3rem 1.5rem 1.3rem 2.6rem;margin-top:1.4rem}
.prose li{padding-left:.2rem}
.prose li+li{margin-top:.55rem}
.prose li::marker{color:var(--gold)}
.prose figure{margin:2rem 0}
.prose figure img{width:100%;max-height:520px;object-fit:cover;border-radius:16px;background:#e6ddd2}
.prose figcaption{text-align:center;font-size:.8rem;line-height:1.5;color:var(--muted);margin-top:.7rem;padding:0 1rem}
/* Recuadro de la clínica */
.b-clinic{margin:3rem 0 0;background:var(--ink);color:rgba(250,248,245,.88);border-radius:18px;padding:1.8rem 2rem;font-size:.92rem;line-height:1.8}
.b-clinic h2{font-family:var(--font-display);font-weight:400;font-size:1.55rem;color:var(--gold-light);margin-bottom:.6rem}
.b-clinic a{color:var(--gold-light)}
.b-clinic .b-clinic-links{display:flex;flex-wrap:wrap;gap:.4rem 1.4rem;margin-top:.3rem}
/* Relacionados */
.b-related{margin-top:3rem;padding-top:2.4rem;border-top:1px solid rgba(201,169,110,.35)}
.b-label{display:block;font-size:.72rem;letter-spacing:.22em;text-transform:uppercase;color:var(--gold-dark);margin-bottom:1.1rem}
.b-rel-grid{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
.b-rel{display:flex;gap:1rem;align-items:center;padding:1rem;border:1px solid rgba(201,169,110,.3);border-radius:14px;background:#FBF8F4;transition:transform .3s,box-shadow .3s}
.b-rel:hover{transform:translateY(-2px);box-shadow:0 12px 30px rgba(43,36,32,.08)}
.b-rel img{width:76px;height:64px;flex-shrink:0;object-fit:cover;border-radius:10px}
.b-rel small{display:block;font-size:.64rem;letter-spacing:.16em;text-transform:uppercase;color:var(--gold-dark);margin-bottom:.25rem}
.b-rel b{display:block;font-family:var(--font-display);font-weight:400;font-size:1.05rem;line-height:1.25;color:var(--ink)}
/* Recuadro final */
.b-cta{margin:2.4rem 0 clamp(3.5rem,7vw,5rem);text-align:center;background:#F4EEE6;border:1px solid rgba(201,169,110,.35);border-radius:18px;padding:2.2rem 1.6rem}
.b-cta h2{font-family:var(--font-display);font-weight:400;font-size:clamp(1.5rem,3.2vw,1.95rem);line-height:1.2;color:var(--ink);margin-bottom:.6rem}
.b-cta p{max-width:34em;margin:0 auto 1.5rem;font-size:.92rem;line-height:1.7;font-weight:300;color:var(--muted)}
/* Índice del blog */
.b-hero{padding:calc(84px + clamp(2rem,5vw,4rem)) clamp(1.1rem,4vw,4rem) clamp(2.5rem,5vw,3.5rem);text-align:center;background:radial-gradient(ellipse 60% 80% at 50% 0%,rgba(201,169,110,.16),transparent 70%),#F4EEE6;border-bottom:1px solid rgba(201,169,110,.3)}
.b-hero h1{font-family:var(--font-display);font-weight:300;font-size:clamp(2.6rem,6vw,4.4rem);line-height:1.05;color:var(--ink);margin:.4rem 0 .9rem}
.b-hero h1 em{font-style:italic;color:var(--gold-dark)}
.b-hero p{max-width:36em;margin:0 auto;font-size:.98rem;line-height:1.75;font-weight:300;color:var(--muted)}
.b-list{max-width:1200px;margin:0 auto;padding:clamp(3rem,6vw,5rem) clamp(1.1rem,4vw,4rem);display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.8rem}
.b-card{position:relative;display:flex;flex-direction:column;background:#fff;border:1px solid rgba(201,169,110,.28);border-radius:18px;overflow:hidden;transition:transform .35s,box-shadow .35s}
.b-card:hover{transform:translateY(-4px);box-shadow:0 22px 50px rgba(43,36,32,.1)}
.b-card-img{aspect-ratio:16/10;overflow:hidden;background:#e6ddd2}
.b-card-img img{width:100%;height:100%;object-fit:cover;transition:transform .8s}
.b-card:hover .b-card-img img{transform:scale(1.04)}
.b-card-body{display:flex;flex-direction:column;flex:1;padding:1.4rem 1.5rem 1.6rem}
.b-card-meta{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem;font-size:.76rem;color:var(--muted);margin-bottom:.9rem}
.b-card h2{font-family:var(--font-display);font-weight:400;font-size:1.42rem;line-height:1.2;color:var(--ink);margin-bottom:.7rem}
.b-card .b-card-ex{font-size:.86rem;line-height:1.7;font-weight:300;color:var(--muted);margin-bottom:1.4rem;flex:1}
.b-more{align-self:flex-start;display:inline-flex;align-items:center;gap:.45rem;background:var(--gold);color:var(--dark);padding:.7rem 1.2rem;border-radius:999px;font-size:.8rem;transition:background .3s}
.b-more svg{width:14px;height:14px}
.b-card:hover .b-more{background:var(--gold-light)}
.b-card .s-stretch{z-index:1}
@media (max-width:980px){.b-list{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){
 .b-list{grid-template-columns:1fr;gap:1.3rem}
 .b-rel-grid{grid-template-columns:1fr}
 .prose{font-size:.98rem}
 .prose ul,.prose ol{padding:1.1rem 1.1rem 1.1rem 2.2rem}
 .b-clinic{padding:1.5rem 1.4rem}
 .b-cover{border-radius:14px;margin:1.6rem 0 2rem}
}
"""

BACK = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6"/></svg>'


def head(title, description, path, image, jsonld, og_type="article"):
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <meta name="theme-color" content="#FAF8F5">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="author" content="{AUTHOR} · MORELA Clínica Estética">
  <link rel="canonical" href="{SITE}/{path}">
  <meta property="og:type" content="{og_type}">
  <meta property="og:url" content="{SITE}/{path}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:image" content="{SITE}/{image}">
  <meta property="og:locale" content="es_ES">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;1,300;1,400&family=DM+Sans:wght@300;400&display=swap" rel="stylesheet">
  <!-- Página generada por tools/blog.py: los cambios se hacen allí -->
  <style>{PAGE_CSS}{BLOG_CSS}</style>
  <script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head>
<body>
{nav()}
<main>
'''


def tail():
    return f'''</main>
{footer()}
<script>{PAGE_JS}</script>
</body>
</html>
'''


def publisher():
    return {"@type": "Organization", "name": "MORELA Clínica Estética", "url": SITE + "/",
            "logo": {"@type": "ImageObject", "url": f"{SITE}/local-morela.jpg"}}


def build_post(p):
    body = body_of(p)
    mins = minutos(body)
    others = [o for o in POSTS if o is not p][:4]
    related = "\n".join(
        f'''      <a class="b-rel" href="{o['slug']}.html">
        <img src="../{o['img'][0]}" alt="" width="76" height="64" loading="lazy" style="object-position:{o['img'][3]}">
        <span><small>{e(o['cat'])}</small><b>{e(o['title'])}</b></span>
      </a>''' for o in others)
    path = f"blog/{p['slug']}.html"
    graph = [
        {"@type": "BlogPosting", "headline": p["title"], "description": p["description"],
         "image": f"{SITE}/{p['img'][0]}", "datePublished": p["date"], "dateModified": p["date"],
         "inLanguage": "es-ES", "articleSection": p["cat"], "mainEntityOfPage": f"{SITE}/{path}",
         "author": {"@type": "Person", "name": AUTHOR, "url": f"{SITE}/#about"}, "publisher": publisher()},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Inicio", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog/"},
            {"@type": "ListItem", "position": 3, "name": p["title"], "item": f"{SITE}/{path}"}]},
    ]
    fq = faqs(body)
    if fq:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in fq]})
    w, h, pos = p["img"][1], p["img"][2], p["img"][3]
    html_out = head(f"{p['title']} | MORELA", p["description"], path, p["img"][0],
                    {"@context": "https://schema.org", "@graph": graph}) + f'''<article class="b-wrap b-top">
  <nav class="b-back" aria-label="Estás en">
    <a href="/blog/">{BACK}Volver al blog</a>
    <span class="b-pill">{e(p['cat'])}</span>
  </nav>
  <h1 class="b-h1">{e(p['title'])}</h1>
  <p class="b-meta"><span>Por <b>{AUTHOR}</b></span><span aria-hidden="true">·</span><time datetime="{p['date']}">{fecha(p['date'])}</time><span aria-hidden="true">·</span><span>{mins} min de lectura</span></p>
  <div class="b-cover"><img src="../{p['img'][0]}" alt="{e(p['alt'])}" width="{w}" height="{h}" fetchpriority="high" style="object-position:{pos}"></div>
  <div class="prose">
{body.rstrip()}
  </div>

  <aside class="b-clinic" aria-label="Datos de la clínica">
    <h2>MORELA Clínica Estética</h2>
    <p>Passatge Josep Pasqual Goterris Albiol, 12 (bajo) — Vila-real (Castellón)</p>
    <p class="b-clinic-links"><a href="tel:{TEL}">641 579 467</a><a href="{wa(p['wa_text'])}" target="_blank" rel="noopener">Escribir por WhatsApp</a></p>
  </aside>

  <section class="b-related" aria-labelledby="rel-title">
    <span class="b-label" id="rel-title">También te puede interesar</span>
    <div class="b-rel-grid">
{related}
    </div>
  </section>

  <section class="b-cta">
    <h2>{e(p['cta_title'])}</h2>
    <p>{e(p['cta_text'])}</p>
    <a class="s-wa" href="{wa(p['wa_text'])}" target="_blank" rel="noopener">{WA_SVG}Pide tu consulta gratuita</a>
  </section>
</article>
''' + tail()
    write(path, html_out)
    return path


def build_index():
    cards = "\n".join(f'''  <article class="b-card">
    <a class="s-stretch" href="{p['slug']}.html" aria-label="{e(p['title'])}"></a>
    <div class="b-card-img"><img src="../{p['img'][0]}" alt="{e(p['alt'])}" width="{p['img'][1]}" height="{p['img'][2]}" {'fetchpriority="high"' if i == 0 else 'loading="lazy"'} style="object-position:{p['img'][3]}"></div>
    <div class="b-card-body">
      <p class="b-card-meta"><span class="b-pill">{e(p['cat'])}</span><time datetime="{p['date']}">{fecha(p['date'])}</time></p>
      <h2>{e(p['title'])}</h2>
      <p class="b-card-ex">{e(p['excerpt'])}</p>
      <span class="b-more">Leer más{ARROW}</span>
    </div>
  </article>''' for i, p in enumerate(POSTS))
    ld = {"@context": "https://schema.org", "@type": "Blog", "name": "Blog de MORELA Clínica Estética",
          "url": f"{SITE}/blog/", "publisher": publisher(),
          "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": f"{SITE}/blog/{p['slug']}.html",
                        "datePublished": p["date"]} for p in POSTS]}
    out = head("Blog de estética en Vila-real | MORELA Clínica Estética",
               "Consejos sobre cejas, pestañas, labios y cuidado de la piel en Vila-real y Castellón. El blog de MORELA clínica estética, de la mano de Paula Pastor.",
               "blog/", POSTS[0]["img"][0], ld, og_type="website") + f'''<header class="b-hero">
  <span class="s-label">Blog · Vila-real</span>
  <h1>Consejos de <em>belleza y estética</em></h1>
  <p>Cejas, pestañas, labios y cuidado de la piel, explicados de forma clara por Paula Pastor y el equipo de MORELA.</p>
</header>
<section class="b-list" aria-label="Artículos">
{cards}
</section>
''' + tail()
    write("blog/index.html", out)
    return "blog/"


def write(rel, content):
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
        f.write(content)


def update_sitemap(paths):
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    for path in paths:
        if f"<loc>{SITE}/{path}</loc>" not in s:
            entry = f"  <url>\n    <loc>{SITE}/{path}</loc>\n    <changefreq>monthly</changefreq>\n    <priority>0.6</priority>\n  </url>\n"
            s = s.replace("  <!-- SERVICIOS -->", entry + "  <!-- SERVICIOS -->", 1)
    open(p, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    written = [build_post(p) for p in POSTS]
    build_index()
    update_sitemap(written)
    print(f"OK: blog/index.html + {len(written)} artículos")
