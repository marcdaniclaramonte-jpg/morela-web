#!/usr/bin/env python3
"""
Generador del apartado de SERVICIOS de MORELA.

Todos los textos, fotos y enlaces de los servicios están en la lista CATS de
abajo. Al ejecutar este script:

  1. Se reescriben las fichas apiladas de la home (index.html), entre las
     marcas <!-- SERVICIOS:INICIO --> y <!-- SERVICIOS:FIN -->.
  2. Se generan las páginas de cada categoría y de cada tratamiento en
     servicios/*.html.
  3. Se actualiza sitemap.xml con esas páginas.

Uso (desde la raíz del repo):   python3 tools/servicios.py

No hace falta nada más: la web sigue siendo HTML estático (Vercel sirve los
archivos tal cual). Si cambias un texto o una foto, edítalo AQUÍ y vuelve a
ejecutar el script; no edites a mano los HTML generados.
"""
import html
import json
import os
import re
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.morelaestetica.com"
WA = "34641579467"
TEL = "+34641579467"

# ---------------------------------------------------------------------------
# DATOS
# Cada categoría: nombre, foto, descripción y sus tratamientos (subs).
# media: ("img", archivo, ancho, alto, posición) o ("video", mp4, póster, ancho, alto)
# h1: (parte normal, parte en cursiva dorada) del titular de la página.
# ---------------------------------------------------------------------------
LIGHT = dict(theme="light")
DARK = dict(theme="dark")

CATS = [
    dict(
        slug="cejas", name="Cejas", short="cejas", bg="#F2EBE2", **LIGHT, icon="brow",
        media=("img", "serv-cejas.jpg", 1400, 788, "50% 45%"),
        desc="Cada rostro tiene su propia belleza: el objetivo es encontrar el equilibrio entre forma, expresión y naturalidad.",
        h1=("Cejas", "a tu medida"),
        subs=[
            dict(slug="laminado-de-cejas", chip="Laminado", name="Laminado de cejas", h1=("Laminado", "de cejas"),
                 media=("img", "serv-cejas-laminado.jpg", 645, 1100, "50% 40%"),
                 desc="Peinamos y fijamos tus cejas en la dirección deseada para conseguir mayor volumen respetando su forma natural."),
            dict(slug="microblading", chip="Microblading", name="Microblading", h1=("Microblading", "pelo a pelo"),
                 media=("img", "serv-cejas-microblading.jpg", 825, 1100, "50% 35%"),
                 desc="Dibujamos pequeños pelitos a mano sobre la piel, uno a uno, para rellenar tus cejas respetando tus facciones."),
            dict(slug="nanopigmentacion-de-cejas", chip="Nanopigmentación", name="Nanopigmentación de cejas", h1=("Nanopigmentación", "de cejas"),
                 media=("img", "serv-cejas-nanopigmentacion.jpg", 1100, 645, "55% 45%"),
                 desc="Pequeños trazos realizados a mano de forma suave, creando un resultado natural que se adapta a tu rostro."),
            dict(slug="powder-brows", chip="Powder brows", name="Powder brows", h1=("Powder", "brows"),
                 media=("img", "serv-cejas-powder-brows.jpg", 645, 1100, "50% 40%"),
                 desc="Ceja maquillada con una sombra sutil, es decir, un degradado suave."),
        ],
    ),
    dict(
        slug="pestanas", name="Pestañas", short="pestañas", bg="#3B312B", **DARK, icon="lash",
        media=("img", "serv-pestanas.jpg", 880, 1100, "50% 40%"),
        desc="Realzamos tu mirada con la técnica que desees.",
        h1=("Pestañas", "que enamoran"),
        subs=[
            dict(slug="extensiones-de-pestanas-clasicas", chip="Extensiones clásicas", name="Extensiones de pestañas clásicas", h1=("Extensiones", "clásicas"),
                 media=("img", "serv-pestanas-clasicas.jpg", 645, 1100, "50% 45%"),
                 desc="Aplicamos una extensión sobre cada pestaña natural, consiguiendo un efecto de máscara de pestañas: similar al rímel, pero con mayor densidad."),
            dict(slug="extensiones-de-pestanas-hibridas", chip="Extensiones híbridas", name="Extensiones de pestañas híbridas", h1=("Extensiones", "híbridas"),
                 media=("img", "serv-pestanas-hibridas.jpg", 677, 903, "50% 35%"),
                 desc="Combinamos pestañas individuales y pequeños abanicos para conseguir una mirada más intensa: el punto medio entre naturalidad y volumen."),
            dict(slug="extensiones-de-pestanas-volumen", chip="Extensiones de volumen", name="Extensiones de pestañas de volumen", h1=("Extensiones", "de volumen"),
                 media=("img", "serv-pestanas-volumen.jpg", 677, 847, "50% 40%"),
                 desc="Abanicos de varias pestañas sobre cada pestaña natural para conseguir una mirada más intensa, mayor densidad y un efecto más lleno y sofisticado."),
            dict(slug="lifting-de-pestanas", chip="Lifting de pestañas", name="Lifting de pestañas", h1=("Lifting", "de pestañas"),
                 media=("img", "serv-pestanas-lifting.jpg", 825, 1100, "50% 35%"),
                 desc="Desde tus pestañas naturales conseguimos una curvatura desde la raíz que realza tu mirada, aportando un efecto más abierto, definido y elegante. Además, podrás maquillarlas con rímel siempre que quieras para intensificar aún más la mirada."),
        ],
    ),
    dict(
        slug="labios", name="Labios", short="labios", bg="#EBDCD5", **LIGHT, icon="lips",
        media=("img", "serv-labios.jpg", 733, 1100, "50% 50%"),
        desc="Dependiendo del objetivo que desees conseguir, bien sea definir, maquillar o hidratar, tendrás que elegir entre estas técnicas.",
        h1=("Labios", "con vida"),
        subs=[
            dict(slug="hidratacion-labial", chip="Hidratación labial", name="Hidratación labial", h1=("Hidratación", "labial"),
                 media=("img", "serv-labios-hidratacion.jpg", 677, 677, "50% 50%"),
                 desc="A base de ácido hialurónico conseguimos jugosidad en el labio sin aumentar excesivamente su volumen ni alterar su forma."),
            dict(slug="micropigmentacion-de-labios", chip="Color labial", name="Color labial (micropigmentación)", h1=("Color", "labial"),
                 media=("img", "serv-labios-color.jpg", 677, 904, "50% 50%"),
                 desc="Realzamos el color natural de tus labios aportando un tono uniforme y, sobre todo, natural."),
        ],
    ),
    dict(
        slug="ojos", name="Ojos", short="ojos", bg="#5C4E45", **DARK, icon="eye",
        media=("img", "serv-ojos.jpg", 1072, 677, "45% 50%"),
        desc="Dependiendo del objetivo que desees conseguir, bien sea volumen de pestañas, eyeliner sutil o sombreado, tendrás que elegir entre estas técnicas.",
        h1=("Ojos", "con intención"),
        subs=[
            dict(slug="micropigmentacion-volumen-de-pestanas", chip="Volumen de pestañas", name="Volumen de pestañas (micropigmentación)", h1=("Volumen", "de pestañas"),
                 media=("img", "serv-ojos-eyeliner.jpg", 825, 1100, "50% 40%"),
                 desc="Pigmentamos la línea entre tus pestañas para que se vean más densas y tu mirada gane profundidad, sin que se note un trazo."),
            dict(slug="eyeliner-sutil", chip="Eyeliner sutil", name="Eyeliner sutil", h1=("Eyeliner", "sutil"),
                 media=("img", "serv-ojos-eyeliner.jpg", 825, 1100, "50% 40%"),
                 desc="Un trazo fino y definido que enmarca y alarga tu mirada, para que te levantes cada día con los ojos ya definidos."),
            dict(slug="sombreado-de-ojos", chip="Sombreado", name="Sombreado de ojos", h1=("Sombreado", "de ojos"),
                 media=("img", "serv-ojos.jpg", 1072, 677, "45% 50%"),
                 desc="Un degradado suave sobre el párpado, tipo ahumado, que aporta profundidad y luz a tu mirada."),
        ],
    ),
    dict(
        slug="tratamientos-faciales", name="Tratamientos faciales", short="tratamiento facial", bg="#E7DCCD", **LIGHT, icon="face",
        media=("img", "tratamientos-faciales.jpg", 1100, 825, "40% 40%"),
        desc="Cuidados personalizados que mejoran la salud, la luminosidad y la apariencia de la piel.",
        h1=("Tratamientos", "faciales"),
        subs=[
            dict(slug="limpieza-facial", chip="Limpieza facial", name="Limpieza facial", h1=("Limpieza", "facial"),
                 media=("img", "fotopeeling.jpeg", 1086, 1448, "50% 40%"),
                 desc="Básica, sin aparatología, o con aparatología, seleccionando la más adecuada para cuidar y mejorar tu rostro."),
            dict(slug="dermapen", chip="Dermapen", name="Dermapen", h1=("Dermapen", "microneedling"),
                 media=("img", "serv-faciales-dermapen.jpg", 1100, 1100, "38% 50%"),
                 desc="Microagujas que crean pequeños canales controlados en la piel para estimular el colágeno y la elastina. Mejora la textura, los poros, las marcas de acné y las líneas finas, y potencia la absorción de los activos."),
            dict(slug="vapor-de-ozono", chip="Vapor de ozono", name="Vapor de ozono", h1=("Vapor", "de ozono"),
                 media=("img", "serv-faciales-vapor-ozono.jpg", 700, 393, "30% 50%"),
                 desc="Vapor enriquecido con ozono que abre los poros, oxigena la piel y tiene efecto purificante. Prepara el rostro para una limpieza más profunda y eficaz."),
            dict(slug="mascarilla-led", chip="Mascarilla LED", name="Mascarilla LED", h1=("Mascarilla", "LED"),
                 media=("img", "serv-faciales-mascarilla-led.jpg", 600, 600, "62% 50%"),
                 desc="Luz de distintos colores que actúa sobre la piel sin dolor: la roja estimula el colágeno y aporta luminosidad, y la azul ayuda a purificar las pieles con tendencia acneica."),
            dict(slug="radiofrecuencia-indiba", chip="Radiofrecuencia", name="Radiofrecuencia (Indiba)", h1=("Radiofrecuencia", "Indiba"),
                 media=("img", "serv-faciales-radiofrecuencia.jpg", 1100, 578, "52% 50%"),
                 desc="Calor profundo y controlado que activa la producción de colágeno y elastina. Reafirma, mejora la flacidez y devuelve la luminosidad a la piel."),
            dict(slug="gua-sha", chip="Gua sha", name="Gua sha facial", h1=("Gua sha", "facial"),
                 media=("img", "serv-faciales-gua-sha.jpg", 1100, 619, "46% 50%"),
                 desc="Masaje con piedra natural que drena, descongestiona y relaja la musculatura del rostro, definiendo el óvalo facial y aportando luz."),
            dict(slug="dermaplaning", chip="Dermaplaning", name="Dermaplaning", h1=("Dermaplaning", "piel de seda"),
                 media=("img", "serv-faciales-dermaplaning.jpg", 1024, 1024, "45% 50%"),
                 desc="Exfoliación con bisturí que retira las células muertas y el vello fino del rostro. La piel queda lisa y luminosa y el maquillaje se asienta mejor."),
            dict(slug="bonos-faciales", chip="Bonos personalizados", name="Bonos faciales personalizados", h1=("Bonos", "personalizados"),
                 media=("img", "paula-clinica.jpg", 1000, 1501, "50% 25%"),
                 desc="Bonos de 6 o 10 sesiones diseñados según tu piel: en cada sesión seleccionamos la aparatología más adecuada. Para conocer tus necesidades y resolver tus dudas, no dudes en asesorarte con Paula en tu centro de confianza."),
        ],
    ),
    dict(
        slug="tratamientos-corporales", name="Tratamientos corporales", short="tratamiento corporal", bg="#2C2520", **DARK, icon="body",
        tagline="Cuerpo y alma",
        media=("img", "serv-corporales.jpg", 677, 904, "50% 55%"),
        desc="Tratamientos personalizados que ayudan a mejorar la textura de la piel: eliminar grasa, tonificar, drenaje linfático y mucho más.",
        h1=("Cuerpo", "y alma"),
        subs=[
            dict(slug="biosphere", chip="Biosphere", name="Biosphere", book="Biosphere", h1=("Biosphere", "corporal"),
                 media=("video", "serv-biosphere.mp4", "serv-biosphere-poster.jpg", 464, 832),
                 desc="Tecnología de microvibración compresiva: un rodillo de esferas que activa la circulación y el drenaje linfático, reduce la retención de líquidos y el aspecto de la celulitis y tonifica la piel."),
            dict(slug="vela", chip="Vela", name="Vela", book="Vela", h1=("Vela", "corporal"),
                 media=("video", "serv-vela.mp4", "serv-vela-poster.jpg", 464, 832),
                 desc="Combina luz infrarroja, radiofrecuencia, vacío y masaje con rodillos para reducir la celulitis, remodelar el contorno y reafirmar la piel."),
            dict(slug="maderoterapia", chip="Maderoterapia", name="Maderoterapia", h1=("Madero", "terapia"),
                 media=("video", "serv-maderoterapia.mp4", "serv-maderoterapia-poster.jpg", 464, 832),
                 desc="Masaje con utensilios de madera de distintas formas que moldea la figura, ayuda a reducir la grasa localizada y la celulitis y activa la circulación y el drenaje linfático."),
            dict(slug="masaje-cuerpo-y-alma", chip="Cuerpo y alma", name="Masaje cuerpo y alma", h1=("Cuerpo", "y alma"),
                 media=("img", "serv-corporales.jpg", 677, 904, "50% 55%"),
                 desc="Masaje relajante de cuerpo completo para desconectar: liberamos tensiones, mejoramos la circulación y recargamos cuerpo y mente."),
        ],
    ),
]

# Paletas de las fichas según sean claras u oscuras
THEMES = {
    "light": dict(fg="#2B2420", muted="rgba(43,36,32,0.72)", chip_bg="rgba(43,36,32,0.05)", chip_bd="rgba(43,36,32,0.16)",
                  chip_hover="rgba(43,36,32,0.10)", btn_bg="#2B2420", btn_fg="#F7F1EA", ic_bg="rgba(247,241,234,0.16)",
                  sec_bd="rgba(43,36,32,0.28)", sec_ic="rgba(43,36,32,0.08)", count="#A87E3C"),
    "dark": dict(fg="#F6EFE6", muted="rgba(246,239,230,0.74)", chip_bg="rgba(246,239,230,0.07)", chip_bd="rgba(246,239,230,0.22)",
                 chip_hover="rgba(246,239,230,0.14)", btn_bg="#F6EFE6", btn_fg="#2B2420", ic_bg="rgba(43,36,32,0.10)",
                 sec_bd="rgba(246,239,230,0.35)", sec_ic="rgba(246,239,230,0.12)", count="#D9BC8E"),
}

# Iconos de línea (24x24) para el sello redondo de cada ficha
ICONS = {
    "brow": '<path d="M3 14.5c3.2-4.6 9.6-6.6 18-3.2"/><path d="M6 12.4l-.6-1.6M9 11l-.4-1.7M12 10.4l-.1-1.7M15 10.4l.2-1.6M18 10.9l.4-1.5"/>',
    "lash": '<path d="M3 13c3.8-4.5 14.2-4.5 18 0"/><path d="M6 11.2 4.6 8.8M9 10 8.3 7.3M12 9.6V6.8M15 10l.7-2.7M18 11.2l1.4-2.4"/>',
    "lips": '<path d="M3 12c2.3-2.6 4.6-4 6.4-4 1.2 0 1.9.7 2.6.7s1.4-.7 2.6-.7c1.8 0 4.1 1.4 6.4 4-2.6 3.4-5.6 5-9 5s-6.4-1.6-9-5Z"/><path d="M3 12h18"/>',
    "eye": '<path d="M2.5 12S6 6.5 12 6.5 21.5 12 21.5 12 18 17.5 12 17.5 2.5 12 2.5 12Z"/><circle cx="12" cy="12" r="3"/>',
    "face": '<path d="M12 3c4 0 7 3.2 7 7.6 0 5-3.4 10.4-7 10.4S5 15.6 5 10.6C5 6.2 8 3 12 3Z"/><path d="M9.2 10.5h.01M14.8 10.5h.01M9.8 15c1.3 1 3.1 1 4.4 0"/>',
    "body": '<path d="M12 21c-4-3-6-6.4-6-10.2C6 7.2 8.6 4.5 12 3c3.4 1.5 6 4.2 6 7.8 0 3.8-2 7.2-6 10.2Z"/><path d="M12 7.5V21"/><path d="M12 12.5c-1.6-.9-2.7-2.2-3.2-3.8M12 15.5c1.6-.9 2.7-2.2 3.2-3.8"/>',
}

ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M9 7h8v8"/></svg>'
CAL = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>'
PHONE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h3.2l1.6 4-2 1.3a11 11 0 0 0 6.9 6.9l1.3-2 4 1.6V19a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2Z"/></svg>'
WA_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>'


def e(s):
    return html.escape(s, quote=True)


def wa(text):
    return f"https://wa.me/{WA}?text={quote(text)}"


def wa_book(what):
    return wa(f"Hola Paula! Me gustaría reservar una cita de {what} en MORELA ✨")


def book_name(s):
    """Cómo se nombra el tratamiento en el mensaje de WhatsApp ('una cita de ...')."""
    return s.get("book") or s["name"][0].lower() + s["name"][1:]


def icon_svg(name, cls=""):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def theme_vars(cat):
    t = THEMES[cat["theme"]]
    return (f"--bg:{cat['bg']};--fg:{t['fg']};--muted:{t['muted']};--chip-bg:{t['chip_bg']};--chip-bd:{t['chip_bd']};"
            f"--chip-hover:{t['chip_hover']};--btn-bg:{t['btn_bg']};--btn-fg:{t['btn_fg']};--ic-bg:{t['ic_bg']};"
            f"--sec-bd:{t['sec_bd']};--sec-ic:{t['sec_ic']};--count:{t['count']}")


def media_html(m, alt, prefix, cls="", eager=False, sizes=None):
    """<img> o <video> para una ficha. prefix = '' (home) o '../' (servicios/)."""
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    if m[0] == "img":
        _, src, w, h, pos = m
        return (f'<img class="{cls}" src="{prefix}{src}" alt="{e(alt)}" width="{w}" height="{h}" {load} '
                f'decoding="async" style="object-position:{pos}">')
    _, src, poster, w, h = m
    return (f'<video class="{cls}" autoplay muted loop playsinline preload="metadata" poster="{prefix}{poster}" '
            f'width="{w}" height="{h}" aria-label="{e(alt)}"><source src="{prefix}{src}" type="video/mp4"></video>')


# ---------------------------------------------------------------------------
# 1) FICHAS APILADAS DE LA HOME
# ---------------------------------------------------------------------------
def home_cards():
    n = len(CATS)
    out = []
    for i, c in enumerate(CATS, 1):
        chips = "\n".join(
            f'          <li><a class="svc-chip" href="servicios/{s["slug"]}.html">{e(s["chip"])}{ARROW}</a></li>'
            for s in c["subs"])
        tagline = f'\n        <p class="svc-tagline">{e(c["tagline"])}</p>' if c.get("tagline") else ""
        out.append(f'''    <article class="svc-card" data-theme="{c['theme']}" style="{theme_vars(c)}" aria-labelledby="svc-{c['slug']}">
      <div class="svc-text">
        <span class="svc-count">{i} de {n}</span>
        <h3 class="svc-title" id="svc-{c['slug']}">{e(c['name'])}</h3>{tagline}
        <p class="svc-desc">{e(c['desc'])}</p>
        <ul class="svc-chips" aria-label="Tratamientos de {e(c['name'].lower())}">
{chips}
        </ul>
        <div class="svc-actions">
          <a class="svc-btn svc-btn-primary" href="{wa_book(c['short'])}" target="_blank" rel="noopener">Reservar {e(c['short'])}<span class="svc-ic">{CAL}</span></a>
          <a class="svc-btn svc-btn-secondary" href="servicios/{c['slug']}.html">Ver {e(c['name'].lower())}<span class="svc-ic">{ARROW}</span></a>
        </div>
      </div>
      <div class="svc-media">
        {media_html(c['media'], f"{c['name']} en MORELA clínica estética, Vila-real", "", "svc-photo")}
        <span class="svc-badge" aria-hidden="true">{icon_svg(c['icon'])}</span>
      </div>
    </article>''')
    return "\n\n".join(out)


def update_index():
    p = os.path.join(ROOT, "index.html")
    s = open(p, encoding="utf-8").read()
    start = "<!-- SERVICIOS:INICIO (generado por tools/servicios.py: no editar a mano) -->"
    end = "<!-- SERVICIOS:FIN -->"
    a, b = s.index(start) + len(start), s.index(end)
    s = s[:a] + "\n" + home_cards() + "\n    " + s[b:]
    open(p, "w", encoding="utf-8").write(s)


# ---------------------------------------------------------------------------
# 2) PÁGINAS servicios/*.html
# ---------------------------------------------------------------------------
PAGE_CSS = r"""
:root{--cream:#FAF8F5;--beige:#E8E0D5;--dark:#1A1A18;--ink:#2B2420;--gold:#C9A96E;--gold-dark:#A87E3C;--gold-light:#D9BC8E;--text:#2C2C2A;--muted:#6E6259;--font-display:'Cormorant Garamond',Georgia,serif;--font-body:'DM Sans',system-ui,sans-serif}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;font-size:16px;-webkit-text-size-adjust:100%}
body{font-family:var(--font-body);background:var(--cream);color:var(--text);overflow-x:hidden;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
ul{list-style:none}
img,video{display:block;max-width:100%}
svg{fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}
:focus-visible{outline:2px solid var(--gold);outline-offset:3px;border-radius:6px}
/* NAV */
.s-nav{position:fixed;top:0;left:0;right:0;z-index:1000;display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:1rem clamp(1.1rem,4vw,4rem);background:rgba(250,248,245,.86);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);border-bottom:1px solid rgba(201,169,110,.25)}
.s-logo{font-family:var(--font-display);font-size:1.55rem;font-weight:300;letter-spacing:.18em;color:var(--dark)}
.s-logo i{color:var(--gold)}
.s-links{display:flex;align-items:center;gap:2rem}
.s-links a{font-size:.74rem;font-weight:300;letter-spacing:.14em;text-transform:uppercase;transition:color .3s}
.s-links a:hover{color:var(--gold-dark)}
.s-links .s-book{background:var(--dark);color:var(--cream);padding:.65rem 1.3rem;border-radius:999px;font-weight:400}
.s-links .s-book:hover{background:var(--gold);color:var(--dark)}
@media (max-width:760px){.s-links .s-hide{display:none}.s-links{gap:1rem}.s-logo{font-size:1.3rem}}
/* HERO */
.s-hero{--fg:var(--ink);position:relative;padding:calc(84px + clamp(1.5rem,4vw,3.5rem)) clamp(1.1rem,4vw,4rem) clamp(3rem,6vw,5.5rem);background:radial-gradient(ellipse 60% 70% at 78% 30%,rgba(255,252,247,.9),transparent 70%),linear-gradient(165deg,#F4EDE4 0%,var(--hero-bg,#E9DED1) 100%);overflow:hidden}
.s-hero[data-theme=dark]{--fg:#F6EFE6;background:radial-gradient(ellipse 60% 70% at 78% 30%,rgba(255,255,255,.07),transparent 70%),linear-gradient(165deg,var(--hero-bg) 0%,#1F1A17 100%);color:var(--fg)}
.s-hero-in{max-width:1200px;margin:0 auto;display:grid;grid-template-columns:1.05fr .95fr;gap:clamp(2rem,5vw,5rem);align-items:center}
.s-crumbs{display:flex;flex-wrap:wrap;gap:.45rem;font-size:.72rem;letter-spacing:.06em;color:var(--fg);opacity:.75;margin-bottom:1.4rem}
.s-crumbs a{border-bottom:1px solid transparent;transition:border-color .3s}
.s-crumbs a:hover{border-color:currentColor}
.s-crumbs span[aria-hidden]{opacity:.5}
.s-pill{display:inline-flex;align-items:center;gap:.5rem;padding:.45rem .95rem;border-radius:999px;border:1px solid rgba(201,169,110,.55);font-size:.66rem;letter-spacing:.2em;text-transform:uppercase;color:var(--gold-dark);background:rgba(255,255,255,.35)}
.s-hero[data-theme=dark] .s-pill{color:var(--gold-light);background:rgba(255,255,255,.05)}
.s-pill::before{content:'';width:6px;height:6px;border-radius:50%;background:currentColor}
.s-h1{font-family:var(--font-display);font-weight:300;font-size:clamp(2.9rem,7vw,6rem);line-height:.98;color:var(--fg);margin:1.2rem 0 1.3rem;letter-spacing:-.01em}
.s-h1 em{font-style:italic;color:var(--gold-dark);font-weight:300}
.s-hero[data-theme=dark] .s-h1 em{color:var(--gold-light)}
.s-lead{font-size:clamp(.98rem,1.3vw,1.08rem);line-height:1.8;font-weight:300;color:var(--fg);opacity:.85;max-width:34em;margin-bottom:2rem}
.s-actions{display:flex;flex-wrap:wrap;gap:.8rem;margin-bottom:2.2rem}
.s-btn{display:inline-flex;align-items:center;justify-content:space-between;gap:1rem;min-height:52px;padding:.45rem .45rem .45rem 1.5rem;border-radius:999px;font-size:.84rem;letter-spacing:.04em;transition:transform .3s,background .3s,color .3s,border-color .3s}
.s-btn:hover{transform:translateY(-2px)}
.s-btn .ic{width:40px;height:40px;border-radius:50%;display:grid;place-items:center;flex-shrink:0}
.s-btn .ic svg{width:17px;height:17px}
.s-btn-primary{background:var(--ink);color:var(--cream)}
.s-btn-primary .ic{background:rgba(250,248,245,.16)}
.s-btn-primary:hover{background:#000}
.s-btn-ghost{border:1px solid rgba(43,36,32,.3);color:var(--ink)}
.s-btn-ghost .ic{background:rgba(43,36,32,.07)}
.s-btn-ghost:hover{background:rgba(43,36,32,.06)}
.s-hero[data-theme=dark] .s-btn-primary{background:var(--cream);color:var(--ink)}
.s-hero[data-theme=dark] .s-btn-primary .ic{background:rgba(43,36,32,.1)}
.s-hero[data-theme=dark] .s-btn-ghost{border-color:rgba(246,239,230,.4);color:var(--fg)}
.s-hero[data-theme=dark] .s-btn-ghost .ic{background:rgba(246,239,230,.12)}
.s-facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border:1px solid rgba(201,169,110,.35);border-radius:16px;overflow:hidden;max-width:34rem;background:rgba(255,255,255,.25)}
.s-hero[data-theme=dark] .s-facts{background:rgba(255,255,255,.04)}
.s-facts li{padding:.85rem 1rem;border-left:1px solid rgba(201,169,110,.3)}
.s-facts li:first-child{border-left:0}
.s-facts b{display:block;font-family:var(--font-display);font-weight:400;font-size:1.15rem;color:var(--fg)}
.s-facts span{display:block;font-size:.7rem;line-height:1.4;color:var(--fg);opacity:.7;margin-top:.15rem}
.s-figure{position:relative;justify-self:end;width:100%;max-width:520px}
.s-figure::before{content:'';position:absolute;inset:-18px 18px 18px -18px;border:1px solid rgba(201,169,110,.45);border-radius:32px;pointer-events:none}
.s-frame{position:relative;border-radius:28px;overflow:hidden;aspect-ratio:4/5;background:#ddd3c7;box-shadow:0 30px 70px rgba(43,36,32,.18)}
.s-frame img,.s-frame video{width:100%;height:100%;object-fit:cover}
.s-badge{position:absolute;right:-14px;bottom:28px;width:78px;height:78px;border-radius:50%;display:grid;place-items:center;background:var(--cream);color:var(--gold-dark);box-shadow:0 12px 30px rgba(43,36,32,.18)}
.s-badge svg{width:34px;height:34px;stroke-width:1.2}
@media (max-width:900px){
 .s-hero-in{grid-template-columns:1fr}
 .s-figure{order:-1;justify-self:center;max-width:460px}
 .s-figure::before{inset:-12px 12px 12px -12px}
 .s-frame{aspect-ratio:4/4.4}
 .s-badge{right:-6px;width:64px;height:64px}
}
@media (max-width:480px){
 .s-actions{flex-direction:column}
 .s-btn{width:100%}
 .s-facts li{padding:.75rem .7rem}
 .s-facts b{font-size:1.02rem}
}
/* SECCIONES */
.s-sec{padding:clamp(3.5rem,7vw,6rem) clamp(1.1rem,4vw,4rem)}
.s-sec-in{max-width:1200px;margin:0 auto}
.s-label{display:block;font-size:.68rem;letter-spacing:.32em;text-transform:uppercase;color:var(--gold-dark);margin-bottom:.9rem}
.s-h2{font-family:var(--font-display);font-weight:300;font-size:clamp(2rem,4.4vw,3.4rem);line-height:1.08;color:var(--ink);margin-bottom:2.4rem}
.s-h2 em{font-style:italic;color:var(--gold-dark)}
.s-grid{display:flex;flex-wrap:wrap;gap:1.4rem}
.s-grid>.s-card{flex:1 1 250px;max-width:372px}
.s-card{display:flex;flex-direction:column;background:#fff;border-radius:22px;overflow:hidden;border:1px solid rgba(201,169,110,.22);box-shadow:0 10px 30px rgba(43,36,32,.05);transition:transform .35s,box-shadow .35s}
.s-card:hover{transform:translateY(-4px);box-shadow:0 22px 50px rgba(43,36,32,.11)}
.s-card-media{position:relative;aspect-ratio:4/4.6;overflow:hidden;background:#e6ddd2}
.s-card-media img,.s-card-media video{width:100%;height:100%;object-fit:cover;transition:transform .8s}
.s-card:hover .s-card-media img{transform:scale(1.04)}
.s-card-body{display:flex;flex-direction:column;flex:1;padding:1.3rem 1.3rem 1.4rem}
.s-card-name{font-family:var(--font-display);font-size:1.5rem;font-weight:400;line-height:1.15;color:var(--ink);margin-bottom:.55rem}
.s-card-desc{font-size:.84rem;line-height:1.7;font-weight:300;color:var(--muted);margin-bottom:1.2rem;flex:1}
.s-card-links{display:flex;flex-wrap:wrap;gap:.5rem}
.s-mini{display:inline-flex;align-items:center;gap:.4rem;padding:.55rem .95rem;border-radius:999px;font-size:.76rem;border:1px solid rgba(43,36,32,.2);transition:background .3s,border-color .3s}
.s-mini svg{width:13px;height:13px}
.s-mini:hover{background:rgba(43,36,32,.06)}
.s-mini.dark{background:var(--ink);color:var(--cream);border-color:var(--ink)}
.s-mini.dark:hover{background:#000}
.s-stretch{position:absolute;inset:0;z-index:1}
.s-card{position:relative}
.s-card-links{position:relative;z-index:2}
/* Otros servicios */
.s-alt{background:linear-gradient(180deg,#F1E9DF,#EBE1D4)}
.s-chips{display:flex;flex-wrap:wrap;gap:.6rem}
.s-chip{display:inline-flex;align-items:center;gap:.55rem;padding:.75rem 1.15rem;border-radius:999px;background:rgba(255,255,255,.6);border:1px solid rgba(201,169,110,.35);font-size:.86rem;color:var(--ink);transition:background .3s,transform .3s}
.s-chip svg{width:15px;height:15px;color:var(--gold-dark)}
.s-chip:hover{background:#fff;transform:translateY(-2px)}
.s-chip[aria-current]{background:var(--ink);color:var(--cream);border-color:var(--ink)}
.s-chip[aria-current] svg{color:var(--gold-light)}
/* CTA */
.s-cta{text-align:center;background:radial-gradient(ellipse 70% 80% at 50% 0%,rgba(201,169,110,.18),transparent 70%),var(--cream)}
.s-cta .s-h2{margin-bottom:1rem}
.s-cta p{max-width:32em;margin:0 auto 2rem;font-size:.98rem;line-height:1.75;font-weight:300;color:var(--muted)}
.s-wa{display:inline-flex;align-items:center;gap:.8rem;background:var(--gold);color:var(--dark);padding:1.05rem 2.4rem;border-radius:999px;font-size:.8rem;letter-spacing:.18em;text-transform:uppercase;transition:background .3s,transform .3s}
.s-wa svg{width:20px;height:20px;fill:currentColor;stroke:none}
.s-wa:hover{background:var(--gold-light);transform:translateY(-2px)}
/* FOOTER */
.s-foot{background:var(--dark);color:rgba(250,248,245,.7);padding:3rem clamp(1.1rem,4vw,4rem) 2.4rem;font-size:.8rem;line-height:1.8}
.s-foot-in{max-width:1200px;margin:0 auto;display:flex;flex-wrap:wrap;gap:1.5rem 3rem;justify-content:space-between}
.s-foot a{color:var(--gold-light)}
.s-foot .s-logo{color:var(--cream);display:inline-block;margin-bottom:.5rem}
.s-legal{width:100%;border-top:1px solid rgba(250,248,245,.12);padding-top:1.4rem;font-size:.72rem;letter-spacing:.04em}
/* WhatsApp flotante */
.wa-float{position:fixed;bottom:1.3rem;right:1.3rem;z-index:1500;width:56px;height:56px;border-radius:50%;background:#25D366;display:flex;align-items:center;justify-content:center;box-shadow:0 8px 24px rgba(0,0,0,.28);transition:transform .3s}
.wa-float:hover{transform:scale(1.08)}
.wa-float svg{width:30px;height:30px;fill:#fff;stroke:none}
@media (max-width:600px){.s-grid>.s-card{max-width:none}.s-card-media{aspect-ratio:4/3}}
/* Aparición suave */
.rv{opacity:0;transform:translateY(24px);transition:opacity .8s ease,transform .8s ease}
.rv.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}.rv{opacity:1;transform:none}}
"""

PAGE_JS = r"""
(function(){
  var els=document.querySelectorAll('.rv');
  if(!('IntersectionObserver' in window)){els.forEach(function(el){el.classList.add('in')});return;}
  var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){en.target.classList.add('in');io.unobserve(en.target);}})},{rootMargin:'0px 0px -8% 0px'});
  els.forEach(function(el){io.observe(el)});
})();
"""


def nav():
    return f'''<nav class="s-nav" aria-label="Principal">
  <a href="/" class="s-logo" aria-label="MORELA, inicio">M<i>O</i>RELA</a>
  <ul class="s-links">
    <li class="s-hide"><a href="/#services">Servicios</a></li>
    <li class="s-hide"><a href="/#about">Sobre mí</a></li>
    <li class="s-hide"><a href="/blog/">Blog</a></li>
    <li><a class="s-book" href="{wa("Hola Paula! Me gustaría reservar una cita en MORELA ✨")}" target="_blank" rel="noopener">Reservar cita</a></li>
  </ul>
</nav>'''


def footer():
    return f'''<footer class="s-foot">
  <div class="s-foot-in">
    <div>
      <a href="/" class="s-logo">M<i>O</i>RELA</a>
      <p>Clínica estética · by Paula Pastor</p>
    </div>
    <div>
      <p>Passatge Josep Pasqual Goterris Albiol, 12 (bajo)<br>12540 Vila-real, Castellón</p>
    </div>
    <div>
      <p><a href="tel:{TEL}">641 579 467</a><br><a href="mailto:beautymorela@gmail.com">beautymorela@gmail.com</a></p>
    </div>
    <p class="s-legal"><a href="/aviso-legal.html">Aviso legal</a> · <a href="/politica-privacidad.html">Política de privacidad</a> · <a href="/politica-privacidad.html#cookies">Cookies</a> · © 2026 MORELA</p>
  </div>
</footer>
<a href="{wa("Hola Paula! Me gustaría reservar una cita en MORELA ✨")}" target="_blank" rel="noopener" class="wa-float" aria-label="Escríbenos por WhatsApp">{WA_SVG}</a>'''


def cta():
    return f'''<section class="s-sec s-cta">
  <div class="s-sec-in rv">
    <span class="s-label">Contacto</span>
    <h2 class="s-h2">Tu primera consulta <em>es gratuita</em></h2>
    <p>Ven a conocernos. Estudiamos tu caso y diseñamos un plan a tu medida, sin compromiso.</p>
    <a class="s-wa" href="{wa("Hola Paula! Me gustaría pedir mi primera consulta gratuita en MORELA ✨")}" target="_blank" rel="noopener">{WA_SVG}Reservar por WhatsApp</a>
  </div>
</section>'''


def other_cats(current_slug):
    chips = "\n".join(
        f'      <li><a class="s-chip" href="{c["slug"]}.html"{" aria-current=\"page\"" if c["slug"] == current_slug else ""}>'
        f'{icon_svg(c["icon"])}{e(c["name"])}</a></li>' for c in CATS)
    return f'''<section class="s-sec s-alt">
  <div class="s-sec-in rv">
    <span class="s-label">Todos los servicios</span>
    <h2 class="s-h2">Descubre <em>más tratamientos</em></h2>
    <ul class="s-chips">
{chips}
    </ul>
  </div>
</section>'''


def facts(cat):
    medida = {"tratamientos-faciales": "Adaptado a tu piel", "tratamientos-corporales": "Adaptado a tu cuerpo"}.get(cat["slug"], "Adaptado a tu rostro")
    return f'''<ul class="s-facts">
          <li><b>Gratis</b><span>Primera consulta, sin compromiso</span></li>
          <li><b>A medida</b><span>{medida}</span></li>
          <li><b>Con Paula</b><span>Especialista en estética</span></li>
        </ul>'''


def hero(cat, title, h1, lead, media, crumbs, book_what, pill, eager=True):
    crumb_html = ' <span aria-hidden="true">/</span> '.join(
        f'<a href="{href}">{e(t)}</a>' if href else f'<span aria-current="page">{e(t)}</span>' for t, href in crumbs)
    h1_html = e(h1[0]) + (f" <em>{e(h1[1])}</em>" if h1[1] else "")
    return f'''<header class="s-hero" data-theme="{cat['theme']}" style="--hero-bg:{cat['bg']}">
  <div class="s-hero-in">
    <div class="s-hero-text">
      <nav class="s-crumbs" aria-label="Estás en">{crumb_html}</nav>
      <span class="s-pill">{e(pill)}</span>
      <h1 class="s-h1">{h1_html}</h1>
      <p class="s-lead">{e(lead)}</p>
      <div class="s-actions">
        <a class="s-btn s-btn-primary" href="{wa_book(book_what)}" target="_blank" rel="noopener">Pedir cita<span class="ic">{CAL}</span></a>
        <a class="s-btn s-btn-ghost" href="tel:{TEL}">Llamar<span class="ic">{PHONE}</span></a>
      </div>
      {facts(cat)}
    </div>
    <div class="s-figure">
      <div class="s-frame">{media_html(media, f"{title} en MORELA clínica estética, Vila-real", "../", eager=eager)}</div>
      <span class="s-badge" aria-hidden="true">{icon_svg(cat['icon'])}</span>
    </div>
  </div>
</header>'''


def sub_card(cat, s, current=None):
    return f'''      <article class="s-card rv">
        <a class="s-stretch" href="{s['slug']}.html" aria-label="Ver {e(s['name'])}"></a>
        <div class="s-card-media">{media_html(s['media'], f"{s['name']} en MORELA, Vila-real", "../")}</div>
        <div class="s-card-body">
          <h3 class="s-card-name">{e(s['name'])}</h3>
          <p class="s-card-desc">{e(s['desc'])}</p>
          <div class="s-card-links">
            <a class="s-mini" href="{s['slug']}.html">Ver más{ARROW}</a>
            <a class="s-mini dark" href="{wa_book(book_name(s))}" target="_blank" rel="noopener">Reservar{CAL}</a>
          </div>
        </div>
      </article>'''


def page(title, description, path, og_image, body, jsonld):
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <meta name="theme-color" content="#FAF8F5">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="canonical" href="{SITE}/{path}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{SITE}/{path}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:image" content="{SITE}/{og_image}">
  <meta property="og:locale" content="es_ES">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;1,300;1,400&family=DM+Sans:wght@300;400&display=swap" rel="stylesheet">
  <!-- Página generada por tools/servicios.py: los cambios se hacen allí -->
  <style>{PAGE_CSS}</style>
  <script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head>
<body>
{nav()}
<main>
{body}
</main>
{footer()}
<script>{PAGE_JS}</script>
</body>
</html>
'''


def provider():
    return {"@type": "BeautySalon", "name": "MORELA Clínica Estética", "url": SITE + "/", "telephone": TEL,
            "address": {"@type": "PostalAddress", "streetAddress": "Passatge Josep Pasqual Goterris Albiol, 12 (bajo)",
                        "postalCode": "12540", "addressLocality": "Vila-real", "addressRegion": "Castellón", "addressCountry": "ES"}}


def breadcrumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items, 1)]}


def media_src(m):
    return m[1] if m[0] == "img" else m[2]


def build_pages():
    outdir = os.path.join(ROOT, "servicios")
    os.makedirs(outdir, exist_ok=True)
    written = []
    for c in CATS:
        # --- Página de categoría ---
        cards = "\n".join(sub_card(c, s) for s in c["subs"])
        body = hero(c, c["name"], c["h1"], c["desc"], c["media"],
                    [("Inicio", "/"), ("Servicios", "/#services"), (c["name"], None)],
                    c["short"], f"{c['name']} en Vila-real") + f'''
<section class="s-sec">
  <div class="s-sec-in">
    <div class="rv">
      <span class="s-label">{len(c['subs'])} técnicas</span>
      <h2 class="s-h2">Elige <em>tu técnica</em></h2>
    </div>
    <div class="s-grid">
{cards}
    </div>
  </div>
</section>
{other_cats(c['slug'])}
{cta()}'''
        path = f"servicios/{c['slug']}.html"
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "Service", "name": f"{c['name']} en Vila-real", "description": c["desc"], "provider": provider(),
             "areaServed": "Vila-real, Castellón", "image": f"{SITE}/{media_src(c['media'])}",
             "hasOfferCatalog": {"@type": "OfferCatalog", "name": c["name"], "itemListElement": [
                 {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"], "url": f"{SITE}/servicios/{s['slug']}.html"}} for s in c["subs"]]}},
            breadcrumbs_ld([("Inicio", "/"), ("Servicios", "/#services"), (c["name"], "/" + path)])]}
        write(path, page(f"{c['name']} en Vila-real | MORELA Clínica Estética", c["desc"], path, media_src(c["media"]), body, ld))
        written.append(path)

        # --- Páginas de cada tratamiento ---
        for s in c["subs"]:
            siblings = "\n".join(sub_card(c, o) for o in c["subs"] if o is not s)
            more = f'''
<section class="s-sec">
  <div class="s-sec-in">
    <div class="rv">
      <span class="s-label">{e(c['name'])}</span>
      <h2 class="s-h2">Otras técnicas <em>de {e(c['name'].lower())}</em></h2>
    </div>
    <div class="s-grid">
{siblings}
    </div>
  </div>
</section>''' if siblings else ""
            book = book_name(s)
            body = hero(c, s["name"], s["h1"], s["desc"], s["media"],
                        [("Inicio", "/"), ("Servicios", "/#services"), (c["name"], f"{c['slug']}.html"), (s["chip"], None)],
                        book, f"{s['chip']} en Vila-real") + more + "\n" + other_cats(None) + "\n" + cta()
            path = f"servicios/{s['slug']}.html"
            ld = {"@context": "https://schema.org", "@graph": [
                {"@type": "Service", "name": f"{s['name']} en Vila-real", "serviceType": c["name"], "description": s["desc"],
                 "provider": provider(), "areaServed": "Vila-real, Castellón", "image": f"{SITE}/{media_src(s['media'])}"},
                breadcrumbs_ld([("Inicio", "/"), ("Servicios", "/#services"), (c["name"], f"/servicios/{c['slug']}.html"), (s["name"], "/" + path)])]}
            write(path, page(f"{s['name']} en Vila-real | MORELA Clínica Estética", s["desc"], path, media_src(s["media"]), body, ld))
            written.append(path)
    return written


def write(rel, content):
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
        f.write(content)


# ---------------------------------------------------------------------------
# 3) SITEMAP
# ---------------------------------------------------------------------------
def update_sitemap(paths):
    p = os.path.join(ROOT, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"\s*<!-- SERVICIOS -->.*?<!-- /SERVICIOS -->", "", s, flags=re.S)
    cat_paths = {f"servicios/{c['slug']}.html" for c in CATS}
    urls = "\n".join(
        f"  <url>\n    <loc>{SITE}/{path}</loc>\n    <changefreq>monthly</changefreq>\n    <priority>{'0.8' if path in cat_paths else '0.7'}</priority>\n  </url>"
        for path in paths)
    s = s.replace("</urlset>", f"  <!-- SERVICIOS -->\n{urls}\n  <!-- /SERVICIOS -->\n</urlset>")
    open(p, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    update_index()
    pages = build_pages()
    update_sitemap(pages)
    print(f"OK: fichas de la home + {len(pages)} páginas en servicios/ + sitemap.xml")
