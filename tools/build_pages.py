"""Genera las paginas internas del sitio a partir de index_13.html.

Uso (desde la raiz del repo):  python tools/build_pages.py

Produce:
  assets/site.css, assets/pages.css
  planes/index.html y planes/<slug>/index.html   (una pagina por plan)
  guias/isapre-vs-fonasa-seguro-complementario/index.html
  sitemap.xml

Los datos de cada plan (nombre, tope, beneficios) se leen de las fichas de
index_13.html; asi, si cambias un valor alli y vuelves a correr el script, las
paginas internas quedan al dia. El texto editorial propio de cada plan vive en
PLAN_COPY, mas abajo.
"""
import html as H
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from extract_plans import extract
from guides import GUIDES
from plan_details import DETAIL, NEW_PLANS
from plans_meta import SLUGS, IMAGE_ALT

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://cotizasaludchile.cl'
import datetime
TODAY = datetime.date.today().isoformat()      # fecha de generacion (lastmod / dateModified)
GUIDE_PUBLISHED = '2026-10-19'
GUIDE_SLUG = 'isapre-vs-fonasa-seguro-complementario'
GA_ID = 'G-0174BXJZ1D'      # Google Analytics 4 (medicion de conversiones)
AW_ID = 'AW-18535491182'     # Google Ads (conversiones de anuncios); va en el mismo bloque gtag


def esc(t):
    return H.escape(t, quote=False)


def attr(t):
    return H.escape(t, quote=True)


# --------------------------------------------------------------------------
# Contenido editorial por plan. Solo usa datos que ya estan en el sitio.
# --------------------------------------------------------------------------
# Frase de la ficha de + Protección (portal de Bupa): donde se atiende el plan.
ATENCION_PROT = 'Atención oportuna y de calidad, para ti y tu familia, en Clínica Bupa Santiago, Clínica Bupa Reñaca y toda la red IntegraMédica.'

PLAN_COPY = {
    'cuidado-total-70': dict(
        display='Bupa Cuidado Total 70',
        who='Pueden contratarlo afiliados a Isapre o a Fonasa (tramos B, C o D).',
        fit='Es el plan más elegido. Te sirve si quieres atenderte en clínicas de libre elección con una bonificación alta (70%), tener consultas y videoconsultas ilimitadas y dejar maternidad, salud mental y urgencias dentro de la cobertura. Si el presupuesto es lo que más pesa, compáralo con Cuidado Total 60.',
        related=['cuidado-total-80', 'cuidado-total-60', 'seguro-catastrofico']),
    'cuidado-total-80': dict(
        display='Bupa Cuidado Total 80',
        who='Pueden contratarlo afiliados a Isapre o a Fonasa (tramos B, C o D).',
        fit='Es el nivel más alto de la línea Cuidado Total: 80% de bonificación en clínicas de libre elección y un tope anual de UF 600, frente a UF 400 del plan 70. Te sirve si quieres la mayor cobertura de la línea y valoras tener consultas y videoconsultas ilimitadas, maternidad, salud mental y urgencias dentro del seguro.',
        related=['cuidado-total-70', 'cuidado-total-60', 'seguro-catastrofico']),
    'cuidado-total-60': dict(
        display='Bupa Cuidado Total 60',
        who='Pueden contratarlo afiliados a Isapre o a Fonasa (tramos B, C o D).',
        fit='Mantiene la lógica de libre elección y la cobertura de maternidad, salud mental y urgencias del plan 70, con 60% de bonificación y un tope anual menor (UF 250 frente a UF 400). Es la opción si quieres bajar el costo sin cambiar de tipo de plan.',
        related=['cuidado-total-70', 'cuidado-total-80', 'seguro-catastrofico']),
    'seguro-catastrofico': dict(
        display='Seguro Bupa Catastrófico',
        who='Pueden contratarlo afiliados a Isapre o a Fonasa (tramos B, C o D).',
        lead='Cobertura ante enfermedades de alto costo: hasta 100% de cobertura, deducible $0 en 5 patologías graves y hasta UF 30.000 por evento.',
        fit='Está pensado para el riesgo de alto costo, no para el gasto del día a día: cubre enfermedades graves con hasta UF 30.000 por evento (hasta los 69 años) y deducible $0 en 5 patologías. Funciona como una capa de protección sobre tu Isapre o Fonasa. Si además quieres cubrir consultas y exámenes habituales, mira Cuidado Total.',
        related=['cuidado-total-70', 'proteccion-80-70', 'multisalud']),
    'proteccion-80-70': dict(
        display='Bupa + Protección 80/70',
        who='Es exclusivo para afiliados a Fonasa.',
        lead='80% de cobertura hospitalaria y 70% ambulatoria en Clínica Bupa Santiago, Clínica Bupa Reñaca y toda la red IntegraMédica, con extensión catastrófica hasta UF 9.500 y seguro de vida incluido.',
        fit=ATENCION_PROT + ' Es para afiliados a Fonasa que quieren cobertura hospitalaria alta (80%) y ambulatoria (70%). Incluye extensión catastrófica y seguro de vida por muerte accidental. Si prefieres 70% también en hospitalización, revisa + Protección 70/70.',
        related=['proteccion-70-70', 'proteccion-70-25', 'multisalud']),
    'proteccion-70-70': dict(
        display='Bupa + Protección 70/70',
        who='Es exclusivo para afiliados a Fonasa.',
        lead='70% de cobertura hospitalaria y ambulatoria en Clínica Bupa Santiago, Clínica Bupa Reñaca y toda la red IntegraMédica, con extensión catastrófica hasta UF 9.500 y seguro de vida incluido.',
        fit=ATENCION_PROT + ' Tiene la misma estructura que + Protección 80/70, pero con 70% de cobertura tanto hospitalaria como ambulatoria. Es para afiliados a Fonasa que buscan una cobertura pareja, con extensión catastrófica y seguro de vida incluido.',
        related=['proteccion-80-70', 'proteccion-70-25', 'proteccion-ambulatorio-70']),
    'proteccion-70-25': dict(
        display='Bupa + Protección 70/25',
        who='Es exclusivo para afiliados a Fonasa.',
        fit=ATENCION_PROT + ' Tiene la misma estructura que + Protección 80/70 y 70/70 (base de salud hasta UF 500, extensión catastrófica hasta UF 9.500 y seguro de vida incluido), con 70% de cobertura hospitalaria y 25% ambulatoria. Es para afiliados a Fonasa que priorizan tener respaldo ante una hospitalización y usan poco la atención ambulatoria.',
        related=['proteccion-70-70', 'proteccion-80-70', 'proteccion-ambulatorio-70']),
    'proteccion-ambulatorio-70': dict(
        display='Bupa + Protección Ambulatorio 70',
        who='Es exclusivo para afiliados a Fonasa y cubre solo atención ambulatoria.',
        fit='Es la opción liviana: solo ambulatorio. Te sirve si quieres reducir el copago de consultas, exámenes e imágenes y no necesitas cobertura hospitalaria. Si te preocupa una hospitalización, + Protección 70/70 suma esa cobertura.',
        related=['proteccion-70-70', 'proteccion-80-70', 'multisalud']),
    'multisalud': dict(
        display='Bupa MultiSalud',
        who='Es exclusivo para afiliados a Fonasa de los tramos B, C o D.',
        fit='Es para afiliados a Fonasa (tramos B, C o D) que quieren elegir entre 3 redes de prestadores y llegar hasta 90% de cobertura hospitalaria en la red preferente, con extensión catastrófica de hasta UF 7.500 adicionales. Junto a MultiSalud PRO, tiene el tope anual más alto de las opciones para Fonasa del sitio (UF 1.500). Si usas mucho la atención ambulatoria, compáralo con MultiSalud PRO, que sube esa cobertura hasta 90%.',
        related=['multisalud-pro', 'proteccion-80-70', 'seguro-catastrofico']),
    'multisalud-pro': dict(
        display='Bupa MultiSalud PRO',
        who='Es exclusivo para afiliados a Fonasa de los tramos B, C o D.',
        fit='Mantiene todo lo de MultiSalud (3 redes de prestadores, tope anual de UF 1.500 y extensión catastrófica hasta UF 7.500 adicionales) pero con más cobertura en cada red: 90% hospitalario y 90% ambulatorio en la red preferente, 80% y 70% en la Red 1, y 70% y 60% en la Red 2. Es para afiliados a Fonasa que usan seguido consultas y exámenes y quieren pagar menos copago en ellos.',
        related=['multisalud', 'proteccion-80-70', 'seguro-catastrofico']),
    'complementa': dict(
        display='Bupa Complementa',
        who='Es exclusivo para afiliados a Isapre; no cubre a afiliados a Fonasa.',
        fit='Si ya tienes Isapre y lo que te pesa es el copago, este plan lo cubre al mismo porcentaje que tu plan de Isapre y no tiene deducible. Incluye hospitalización, oncología y maternidad. Para ingresar se completa una declaración de salud.',
        related=['cuidado-total-70', 'seguro-catastrofico', 'integramedica-100']),
    'integramedica-100': dict(
        display='Plan IntegraMédica 100% de Bupa',
        who='Pueden contratarlo afiliados a Isapre y a Fonasa (grupos B, C y D), sin declaración de salud (DPS).',
        fit='Está pensado para quien tiene enfermedades preexistentes o no quiere pasar por una declaración de salud. Cubre el 100% del copago en consultas, exámenes e imágenes dentro de la red IntegraMédica, sin deducible.',
        related=['adulto-mayor-integramedica-70', 'complementa', 'cuidado-total-60']),
    'pymes-70-smart': dict(
        display='Bupa Pyme Digital',
        who='Es para pymes con entre 5 y 350 colaboradores, afiliados a Isapre o a Fonasa.',
        fit='Es para pymes de 5 a 350 colaboradores que quieren ofrecer un seguro de salud a su equipo: cada colaborador elige dónde atenderse, con coberturas mejoradas en IntegraMédica y las Clínicas Bupa, telemedicina 100% y beneficios de salud digital. Se puede complementar con coberturas catastrófica, dental y de vida. Se cotiza por colaborador.',
        related=['cuidado-total-70', 'seguro-catastrofico', 'integramedica-100']),
    'adulto-mayor-integramedica-70': dict(
        display='Plan Adulto Mayor IntegraMédica 70',
        who='Pueden contratarlo personas desde los 60 años, afiliadas a Isapre o a Fonasa.',
        fit='Está pensado para personas desde los 60 años: cubre enfermedades ya diagnosticadas (sin preexistencias), con 70% en consultas, exámenes e imagenología y rescate de riesgo vital 24/7 en todo Chile.',
        related=['bupa-60-mas', 'integramedica-100', 'complementa']),
    'bupa-60-mas': dict(
        display='Bupa 60+ Protección',
        who='Pueden contratarlo personas desde los 60 años (hasta 84 años y 364 días), afiliadas a Isapre o Fonasa (tramos B, C o D), sin declaración de salud.',
        fit='Está pensado para mayores de 60 años que quieren cubrir sus atenciones ambulatorias y de urgencia sin pasar por una declaración de salud y sin deducible. Se elige entre dos versiones: 50% de cobertura, con la tarifa más baja, o 70%. Incluye consultas, exámenes, kinesiología, exámenes preventivos sin costo y beneficios en farmacias. Cubre la hospitalización solo cuando deriva de una urgencia traumatológica; si buscas una cobertura hospitalaria más amplia, compáralo con Cuidado Total.',
        related=['adulto-mayor-integramedica-70', 'integramedica-100', 'cuidado-total-70']),
    'mi-dental-integramedica': dict(
        display='Mi Dental IntegraMédica 65%',
        who='Pueden contratarlo personas desde los 18 años (hasta 89 años y 364 días), sin necesidad de pertenecer a un sistema previsional.',
        fit='Es un plan dental, no un seguro de salud: sirve si quieres cuidar tu salud bucal con una limpieza anual sin costo y descuentos en todos los tratamientos de la red dental IntegraMédica. No pide declaración de salud, no tiene deducible y puedes contratarlo para ti o para terceros.',
        related=['integramedica-100', 'adulto-mayor-integramedica-70', 'cuidado-total-60']),
}

HUB_GROUPS = [
    ('Isapre o Fonasa', 'Planes que pueden contratar afiliados a cualquiera de los dos sistemas (Fonasa, tramos B, C o D).',
     ['cuidado-total-70', 'cuidado-total-80', 'cuidado-total-60', 'seguro-catastrofico', 'integramedica-100']),
    ('Exclusivos para Fonasa', 'Planes pensados para afiliados a Fonasa.',
     ['proteccion-80-70', 'proteccion-70-70', 'proteccion-70-25', 'proteccion-ambulatorio-70', 'multisalud', 'multisalud-pro']),
    ('Si ya tienes Isapre', 'Un seguro que cubre el copago de tu plan actual.', ['complementa']),
    ('Adultos mayores', 'Cobertura desde los 60 años.', ['adulto-mayor-integramedica-70', 'bupa-60-mas']),
    ('Salud dental', 'Descuentos y limpieza anual en la red dental IntegraMédica.', ['mi-dental-integramedica']),
    ('Empresas y pymes', 'Salud para tu equipo, de 5 a 350 colaboradores.', ['pymes-70-smart']),
]


# --------------------------------------------------------------------------
# Piezas compartidas, leidas desde index_13.html
# --------------------------------------------------------------------------
def load_shared(src):
    css = re.search(r'<style>(.*?)</style>', src, re.S).group(1)
    sprite = re.search(r'<svg style="position:absolute;width:0;height:0;overflow:hidden;" aria-hidden="true">.*?</svg>', src, re.S).group(0)
    header = re.search(r'<header>.*?</header>', src, re.S).group(0)
    footer = re.search(r'<footer>.*?</footer>', src, re.S).group(0)
    wsp = re.search(r'<a href="[^"]*" class="wsp-float js-wsp-link".*?</a>', src, re.S).group(0)
    icon = re.search(r'<link rel="icon"[^>]*>', src).group(0)
    fonts = '\n'.join(re.findall(r'<link rel="(?:preconnect|stylesheet)"[^>]*fonts[^>]*>|<link href="https://fonts[^>]*>', src))
    webapp = re.search(r"var COTIZA_WEBAPP_URL = '([^']+)'", src).group(1)
    privacy = re.search(r'<div class="modal-overlay" id="privacyModal".*?Entendido</button>\s*</div>\s*</div>', src, re.S).group(0)

    def fix_hash(m):
        name = m.group(1)
        return 'href="/planes/"' if name == 'planes' else 'href="/#%s"' % name
    header = re.sub(r'href="#(\w+)"', fix_hash, header)
    footer = re.sub(r'href="#(\w+)"', lambda m: 'href="/#%s"' % m.group(1), footer)
    header = re.sub(r'<div class="logo">(.*?)</div>', r'<a class="logo" href="/" aria-label="CotizaSalud Chile, inicio">\1</a>', header, count=1, flags=re.S)
    footer = re.sub(r'<div class="logo">(.*?)</div>', r'<a class="logo" href="/" aria-label="CotizaSalud Chile, inicio">\1</a>', footer, count=1, flags=re.S)
    return dict(css=css, sprite=sprite, header=header, footer=footer, wsp=wsp, icon=icon, fonts=fonts, webapp=webapp, privacy=privacy)


PAGES_CSS = '''/* Estilos de las paginas internas (planes, guias). Complementa site.css. */
.crumbs{font-size:13px;color:var(--slate);margin:0 0 22px;display:flex;flex-wrap:wrap;gap:6px;align-items:center;}
.crumbs a{color:var(--teal-deep);}
.crumbs a:hover{text-decoration:underline;}
.crumbs .sep{opacity:.5;}
.page-hero{padding:40px 0 56px;}
.ph-grid{display:grid;grid-template-columns:1.05fr .95fr;gap:48px;align-items:center;}
.page-hero h1{font-size:clamp(28px,3.6vw,44px);margin:6px 0 16px;color:var(--ink);}
.page-hero .lead{font-size:17px;line-height:1.6;color:var(--slate);margin:0 0 22px;max-width:560px;}
.ph-price{display:inline-flex;flex-direction:column;gap:2px;background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:14px 20px;margin:0 0 24px;box-shadow:var(--shadow-sm);}
.ph-price .from{font-size:12px;color:var(--slate);}
.ph-price .amt{font-family:'IBM Plex Mono',monospace;font-size:28px;font-weight:600;color:var(--ink);}
.ph-price .amt small{font-size:14px;color:var(--slate);font-weight:400;}
.ph-ctas{display:flex;gap:12px;flex-wrap:wrap;}
.ph-img{border-radius:20px;overflow:hidden;box-shadow:var(--shadow-md);aspect-ratio:4/3;background:var(--teal-pale);}
.ph-img img{width:100%;height:100%;object-fit:cover;}
.page-body{padding:0 0 72px;}
.content-grid{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,.65fr);gap:44px;align-items:start;}
.prose h2{font-size:clamp(21px,2.4vw,27px);margin:44px 0 14px;}
.prose h2:first-child{margin-top:0;}
.prose h3{font-size:18px;margin:28px 0 10px;}
.prose p{color:var(--slate);font-size:16px;line-height:1.75;margin:0 0 16px;}
.prose p a,.prose li a{color:var(--teal-deep);text-decoration:underline;}
.prose ul.bullets{margin:0 0 18px;padding-left:20px;list-style:disc;}
.prose ul.bullets li{color:var(--slate);font-size:16px;line-height:1.7;margin-bottom:8px;}
.big-feats{margin:0 0 8px;}
.big-feats li{display:flex;gap:12px;align-items:flex-start;padding:16px 18px;background:var(--card);border:1px solid var(--line);border-radius:var(--radius);margin-bottom:10px;font-size:16px;color:var(--ink-soft);line-height:1.45;}
.facts{position:sticky;top:96px;background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:24px;box-shadow:var(--shadow-sm);}
.facts h2{font-size:17px;margin:0 0 4px;}
.facts dl{margin:0;}
.facts dt{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--slate);font-weight:600;margin-top:16px;}
.facts dd{margin:3px 0 0;font-size:15px;color:var(--ink);font-weight:500;line-height:1.45;}
.facts .btn{width:100%;margin-top:22px;}
.related-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin-top:8px;}
.related-card{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:var(--radius);padding:22px;transition:border-color .18s ease, box-shadow .18s ease;}
.related-card:hover{border-color:var(--teal);box-shadow:var(--shadow-md);}
.related-card h3{font-size:16px;margin:0 0 6px;color:var(--ink);}
.related-card p{font-size:13px;color:var(--slate);margin:0 0 14px;flex:1;line-height:1.5;}
.related-card span{font-size:13.5px;font-weight:600;color:var(--teal-deep);}
.disclaimer{font-size:12.5px;color:var(--slate);line-height:1.6;border-top:1px solid var(--line);padding-top:18px;margin-top:36px;}
.cta-band{background:var(--ink);color:#fff;border-radius:24px;padding:48px 40px;text-align:center;margin-top:56px;}
.cta-band h2{color:#fff;font-size:clamp(22px,2.8vw,30px);margin:0 0 12px;}
.cta-band p{color:#B9C6CF;margin:0 auto 24px;max-width:520px;line-height:1.6;}
.cta-band .ph-ctas{justify-content:center;}
.hub-group{margin-bottom:44px;}
.hub-group .related-grid{grid-template-columns:repeat(auto-fill,minmax(250px,1fr));}
.hub-group h2{font-size:22px;margin-bottom:6px;}
.hub-group > p{color:var(--slate);margin:0 0 18px;}
.table-scroll{overflow-x:auto;margin:8px 0 24px;}
.cmp-table{width:100%;border-collapse:collapse;font-size:14.5px;background:var(--card);border:1px solid var(--line);}
.cmp-table th,.cmp-table td{padding:14px 16px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line);line-height:1.5;color:var(--slate);}
.cmp-table th{background:var(--teal-pale);color:var(--ink);font-family:'Montserrat',sans-serif;font-size:13px;}
.cmp-table td:first-child{font-weight:600;color:var(--ink);}
.article-meta{font-size:13px;color:var(--slate);margin:0 0 24px;}
.article-wrap{max-width:780px;margin:0 auto;}
@media (max-width:980px){
  .ph-grid{grid-template-columns:1fr;gap:28px;}
  .content-grid{grid-template-columns:1fr;gap:32px;}
  .facts{position:static;}
  .related-grid{grid-template-columns:1fr;}
}
@media (max-width:760px){
  .page-hero{padding:28px 0 40px;}
  .cta-band{padding:36px 22px;}
}
'''


def phone_script(webapp):
    # Teléfono, correo y ejecutiva van fijos en el HTML; ya no se leen de Google Sheets.
    return ''


def ld(obj):
    return '<script type="application/ld+json">\n%s\n</script>' % json.dumps(obj, ensure_ascii=False, indent=2)


BG_FX = '<div class="bg-fx" aria-hidden="true"><i class="grid-bg"></i><i class="orb o1"></i><i class="orb o2"></i><i class="orb o3"></i></div>'

WSP_URL = 'https://wa.me/56985937193?text=Hola%2C%20quiero%20cotizar%20un%20seguro%20complementario%20de%20salud'


def _min_header():
    logo = re.search(r'<a class="logo".*?</a>', shared['header'], re.S).group(0)
    return ('<header><div class="wrap nav">' + logo + '<div class="nav-actions">'
            '<div class="nav-phone">Asesoría telefónica<b class="js-phone-number">+56985937193</b></div>'
            '<a href="' + WSP_URL + '" class="btn btn-wsp js-wsp-link" target="_blank" rel="noopener">'
            '<svg class="icon-wsp" aria-hidden="true"><use href="#icon-wsp"></use></svg> WhatsApp</a></div></div></header>')


MIN_HEADER = MIN_FOOTER = None   # se completan en main (dependen de shared)

# Oferta de Navidad de Bupa Seguros: cinta bajo la cabecera, solo hasta el 24 de diciembre de 2026 (hora de Chile).
PROMO_END = '2026-12-25T00:00:00-03:00'


def promo_bar(href):
    return ('<div class="promo-bar" id="promoBar" role="region" aria-label="Descuento de Navidad" hidden>'
            '<div class="wrap promo-bar-in"><span class="promo-bar-tag">Descuento de Navidad</span>'
            '<p><b>20%% de descuento en la prima por siempre</b> al contratar tu seguro de salud Bupa hasta el 24 de diciembre.</p>'
            '<a class="promo-bar-cta" href="%s">Cotizar con descuento</a></div>'
            '<small class="promo-bar-note">Promoción de Bupa Seguros vigente hasta el 24 de diciembre de 2026, sujeta a las condiciones de la compañía. '
            'Confirma los detalles al cotizar.</small></div>\n'
            "<script>(function(){var b=document.getElementById('promoBar');if(b&&new Date()<new Date('%s'))b.hidden=false;})();</script>"
            % (href, PROMO_END))


def page(title, desc, path, body, jsonld, og_image, og_type='website', robots='index, follow', minimal=False, promo='auto'):
    url = SITE + path
    if promo == 'auto':
        promo = None if minimal else '/#contacto'
    promo_html = promo_bar(promo) if promo else ''
    body = re.sub(r'(<section class="page-hero"[^>]*>)', lambda m: m.group(1) + BG_FX, body)
    body = body.replace('<h1>', '<h1 data-words>', 1)
    header = MIN_HEADER if minimal else shared['header']
    footer = MIN_FOOTER if minimal else shared['footer']
    return '''<!DOCTYPE html>
<html lang="es-CL">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="es_CL">
<meta property="og:site_name" content="CotizaSalud Chile">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{og_image}">
{icon}
{fonts}
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/pages.css">
<link rel="stylesheet" href="/assets/theme.css?v=20261204">
<meta name="theme-color" content="#0F3153">
{jsonld}
<script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
<script defer src="/_vercel/insights/script.js"></script>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={ga}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{ga}');
  gtag('config', '{aw}');
</script>
<script src="/assets/track.js" defer></script>
<script src="/assets/motion.js" defer></script>
</head>
<body>
<div id="progress"></div>
{sprite}
{header}
{promo}
<main>
{body}
</main>
{footer}
{wsp}{script}
</body>
</html>
'''.format(title=attr(title), desc=attr(desc), url=url, og_type=og_type, og_image=og_image, body=body,
           icon=shared['icon'], fonts=shared['fonts'], jsonld='\n'.join(jsonld),
           ga=GA_ID, aw=AW_ID, robots=robots, sprite=shared['sprite'], header=header, promo=promo_html, footer=footer,
           wsp=shared['wsp'], script=phone_script(shared['webapp']))


def crumbs(items):
    out = []
    for i, (label, href) in enumerate(items):
        if i:
            out.append('<span class="sep" aria-hidden="true">›</span>')
        out.append('<a href="%s">%s</a>' % (href, esc(label)) if href else '<span aria-current="page">%s</span>' % esc(label))
    return '<nav class="crumbs" aria-label="Migas de pan">%s</nav>' % ' '.join(out)


def breadcrumb_ld(items):
    return ld({
        '@context': 'https://schema.org', '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': name, 'item': SITE + href}
            for i, (name, href) in enumerate(items)],
    })


def price_text(price):
    return price.replace(' /', '/')


def ctas(label='Cotizar este plan'):
    return ('<div class="ph-ctas"><a href="/#contacto" class="btn btn-primary">%s</a>'
            '<a href="#" class="btn btn-wsp js-wsp-link" target="_blank" rel="noopener">'
            '<svg class="icon-wsp" aria-hidden="true"><use href="#icon-wsp"></use></svg> Hablar por WhatsApp</a></div>' % label)


def cta_band(name):
    return ('<div class="cta-band"><h2>Cotiza %s sin costo</h2>'
            '<p>Cuéntame tu caso y te envío tu propuesta con valores reales en menos de 24 horas, sin compromiso.</p>%s</div>' % (esc(name), ctas('Cotizar ahora')))


def disclaimer(pol=None):
    src = 'Información según la ficha comercial de Bupa Seguros'
    if pol:
        src += ' (póliza %s, depositada en la Comisión para el Mercado Financiero)' % pol
    return ('<p class="disclaimer">%s. Valores en UF, sujetos a tu edad y composición familiar. '
            'Las coberturas, topes y condiciones se rigen por las condiciones generales y particulares de la póliza vigente; '
            'las promociones tienen fecha de vencimiento. Confirma los datos al cotizar.</p>' % src)


# --------------------------------------------------------------------------
# Paginas
# --------------------------------------------------------------------------
def table(head, rows):
    body = ''.join('<tr><td>%s</td><td>%s</td></tr>' % (esc(a), esc(b)) for a, b in rows)
    return '<div class="table-scroll"><table class="cmp-table"><thead><tr><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>' % (esc(head[0]), esc(head[1]), body)


def table3(head, rows):
    th = ''.join('<th>%s</th>' % esc(h) for h in head)
    body = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % esc(c) for c in r) for r in rows)
    return '<div class="table-scroll"><table class="cmp-table"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (th, body)


def bullets(items):
    return '<ul class="bullets">%s</ul>' % ''.join('<li>%s</li>' % esc(i) for i in items)


def detail_html(d, name):
    if not d:
        return ''
    out = ['<h2>Coberturas y topes de %s</h2>' % esc(name), table(('Cobertura', 'Detalle'), d['rows'])]
    if d.get('ejemplo'):
        ej = d['ejemplo']
        out += ['<h2>%s</h2>' % esc(ej['title']), table3(ej['head'], ej['rows']), '<p class="article-meta">%s</p>' % esc(ej['note'])]
    if d.get('tarifas'):
        t = d['tarifas']
        tbl = table(t['head'], t['rows']) if len(t['head']) == 2 else table3(t['head'], t['rows'])
        out += ['<h2>%s de %s</h2>' % (esc(t['title']), esc(name)), tbl,
                '<p class="article-meta">%s</p>' % esc(t['note'])]
    out += ['<h2>Requisitos para contratar</h2>', bullets(d['requisitos']),
            '<h2>Deducible y condiciones</h2>', bullets(d['condiciones'])]
    if d.get('adicionales'):
        out += ['<h2>Beneficios adicionales</h2>', bullets(d['adicionales'])]
    out += ['<h2>Qué no cubre</h2>', bullets(d['exclusiones'])]
    return '\n        '.join(out)


GUIDE_COPAGO = 'copago-salud-como-reducirlo'
GUIDE_ADULTOS = 'seguro-salud-adultos-mayores-preexistencias'
GUIDE_CAT = 'seguro-catastrofico-cuando-conviene'
GUIDE_LINKS = {
    'cuidado-total-70': [GUIDE_COPAGO], 'cuidado-total-80': [GUIDE_COPAGO], 'cuidado-total-60': [GUIDE_COPAGO],
    'seguro-catastrofico': [GUIDE_CAT, GUIDE_COPAGO],
    'proteccion-80-70': [GUIDE_COPAGO], 'proteccion-70-70': [GUIDE_COPAGO, GUIDE_CAT], 'proteccion-70-25': [GUIDE_COPAGO],
    'proteccion-ambulatorio-70': [GUIDE_COPAGO], 'multisalud': [GUIDE_CAT], 'multisalud-pro': [GUIDE_CAT], 'complementa': [GUIDE_COPAGO],
    'integramedica-100': [GUIDE_ADULTOS, GUIDE_COPAGO], 'adulto-mayor-integramedica-70': [GUIDE_ADULTOS],
    'bupa-60-mas': [GUIDE_ADULTOS], 'mi-dental-integramedica': [GUIDE_ADULTOS],
}


def guides_block(slug):
    links = GUIDE_LINKS.get(slug)
    if not links:
        return ''
    titles = {g['slug']: g['h1'] for g in GUIDES}
    items = ''.join('<li><a href="/guias/%s/">%s</a></li>' % (g, esc(titles[g])) for g in links)
    return '<h2>Guías relacionadas</h2><ul class="bullets">%s</ul>' % items


def build_plan(plan, slug, by_slug):
    c = PLAN_COPY[slug]
    d = c['display']
    det = DETAIL.get(slug)
    lead = c.get('lead', plan['blurb'])
    path = '/planes/%s/' % slug
    price = price_text(plan['price'])
    label = plan['price_label'].lower()
    tag_parts = [t.strip() for t in plan['tag'].split('·')]

    faqs = [
        ('¿Qué cubre %s?' % d, '%s. Además: %s.' % (lead.rstrip('.'), '; '.join(f[0].lower() + f[1:] for f in plan['feats']))),
        ('¿Quién puede contratar %s?' % d, c['who']),
    ]
    if det and det.get('tarifas'):
        t = det['tarifas']
        if len(t['head']) == 2:
            precios = '; '.join('%s, %s' % (a, b) for a, b in t['rows'])
        else:
            precios = '; '.join('%s, %s (%s) o %s (%s)' % (r[0], r[1], t['head'][1], r[2], t['head'][2]) for r in t['rows'])
        faqs.append(('¿Cuánto cuesta %s?' % d,
                     'La tarifa mensual depende de la edad: %s. Son tarifas brutas mensuales en UF.' % precios))
    elif label == 'desde':
        faqs.append(('¿Cuánto cuesta %s?' % d,
                     'Tiene un valor referencial desde %s. El precio final depende de tu edad y de tu composición familiar; al cotizar recibes los valores reales para tu caso.' % price))
    elif label == 'descuento':
        faqs.append(('¿Qué descuento tiene %s?' % d,
                     'Ofrece %s sobre el arancel IntegraMédica en todos los tratamientos dentales. El valor del plan se informa al cotizar.' % price.replace(' dcto.', '')))
    else:
        faqs.append(('¿Cuál es el tope de cobertura de %s?' % d,
                     'El tope anual es %s. Es el máximo que el plan cubre al año, no el valor de la prima: el costo mensual depende de tu edad y de tu composición familiar, y lo recibes con valores reales al cotizar.' % price))
    if det and det.get('edades'):
        faqs.append(('¿Qué edad se exige para contratar %s?' % d, det['edades'] + '.'))
    if det and det.get('ded'):
        faqs.append(('¿%s tiene deducible?' % d, det['ded'] + '.'))

    jsonld = [
        breadcrumb_ld([('Inicio', '/'), ('Planes', '/planes/'), (d, path)]),
        ld({'@context': 'https://schema.org', '@type': 'Service', 'name': d,
            'serviceType': 'Seguro complementario de salud', 'description': lead,
            'url': SITE + path, 'areaServed': 'CL',
            'provider': {'@type': 'Organization', 'name': 'Bupa Seguros'},
            'broker': {'@type': 'InsuranceAgency', '@id': SITE + '/#organization', 'name': 'CotizaSalud Chile', 'url': SITE + '/'}}),
        ld({'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': q,
                            'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs]}),
    ]

    feats = ''.join('<li><span class="check">✓</span><span>%s</span></li>' % esc(f) for f in plan['feats'])
    faq_html = ''.join('<details class="faq-item"><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(a)) for q, a in faqs)
    related = ''.join(
        '<a class="related-card" href="/planes/%s/"><h3>%s</h3><p>%s</p><span>Ver detalle →</span></a>'
        % (r, esc(PLAN_COPY[r]['display']), esc(by_slug[r]['tag'])) for r in c['related'])

    facts = ['<dt>Se contrata con</dt><dd>%s</dd>' % esc(' · '.join(tag_parts)),
             '<dt>%s</dt><dd>%s</dd>' % (esc(plan['price_label']), esc(price))]
    if det and det.get('edades'):
        facts.append('<dt>Edad de ingreso</dt><dd>%s</dd>' % esc(det['edades']))
    if det and det.get('ded'):
        facts.append('<dt>Deducible</dt><dd>%s</dd>' % esc(det['ded']))
    facts.append('<dt>Cotización</dt><dd>Gratis, con respuesta en menos de 24 horas</dd>')

    body = '''<section class="page-hero">
  <div class="wrap ph-grid">
    <div>
      {crumbs}
      <span class="eyebrow">{eyebrow}</span>
      <h1>{h1}</h1>
      <p class="lead">{blurb}</p>
      <div class="ph-price"><span class="from">{label}</span><span class="amt">{price}</span></div>
      {ctas}
    </div>
    <div class="ph-img"><img src="/{img}-1200.webp" srcset="/{img}-640.webp 640w, /{img}-1200.webp 1200w" sizes="(max-width: 980px) 100vw, 520px" alt="{alt}" width="1200" height="800" loading="eager" fetchpriority="high"></div>
  </div>
</section>
<section class="page-body">
  <div class="wrap">
    <div class="content-grid">
      <div class="prose">
        <h2>Qué incluye {name}</h2>
        <ul class="big-feats">{feats}</ul>
        <h2>¿Es el plan para ti?</h2>
        <p>{fit}</p>
        {detail}
        <h2>Preguntas frecuentes sobre {name}</h2>
        <div class="faq-list">{faqs}</div>
        {disclaimer}
      </div>
      <aside class="facts">
        <h2>Datos clave</h2>
        <dl>{facts}</dl>
        <a href="/#contacto" class="btn btn-primary">Cotizar este plan</a>
      </aside>
    </div>
    <div class="prose" style="margin-top:56px;">
      <h2>Otros planes que podrían interesarte</h2>
      <div class="related-grid">{related}</div>
      <p style="margin-top:20px;"><a href="/planes/">Ver todos los planes Bupa →</a></p>
    </div>
    {band}
  </div>
</section>'''.format(
        crumbs=crumbs([('Inicio', '/'), ('Planes', '/planes/'), (d, None)]),
        eyebrow=esc(plan['eyebrow']), h1=esc('%s: qué cubre y cómo cotizarlo' % d), blurb=esc(lead),
        label=esc(plan['price_label']), price=esc(price), ctas=ctas(), img=plan['img'][:-4], alt=attr(IMAGE_ALT.get(plan['img'], '%s, seguro de salud Bupa' % d)),
        name=esc(d), feats=feats, fit=esc(c['fit']), detail=detail_html(det, d) + guides_block(slug), faqs=faq_html,
        disclaimer=disclaimer(det.get('pol') if det else None),
        facts=''.join(facts), related=related, band=cta_band(d))

    title = '%s: cobertura y cotización | CotizaSalud Chile' % d
    if len(title) > 65:
        title = '%s: cobertura y cotización' % d
    desc = '%s Cotiza gratis %s con tu ejecutiva Bupa Seguros.' % (lead.rstrip('.') + '.', d)
    if len(desc) > 165:
        desc = desc[:162].rsplit(' ', 1)[0] + '…'
    return path, page(title, desc, path, body, jsonld, '%s/%s' % (SITE, plan['img']))


def build_hub(plans, by_slug):
    path = '/planes/'
    groups = []
    for title, intro, slugs in HUB_GROUPS:
        cards = ''.join(
            '<a class="related-card" href="/planes/%s/"><h3>%s</h3><p>%s<br>%s %s</p><span>Ver detalle →</span></a>'
            % (s, esc(PLAN_COPY[s]['display']), esc(by_slug[s]['tag']),
               esc(by_slug[s]['price_label']), esc(price_text(by_slug[s]['price']))) for s in slugs)
        groups.append('<div class="hub-group"><h2>%s</h2><p>%s</p><div class="related-grid">%s</div></div>' % (esc(title), esc(intro), cards))
    jsonld = [
        breadcrumb_ld([('Inicio', '/'), ('Planes', path)]),
        ld({'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Planes de seguro de salud Bupa en Chile',
            'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': PLAN_COPY[s]['display'], 'url': '%s/planes/%s/' % (SITE, s)}
                                for i, s in enumerate(SLUGS)]}),
    ]
    body = '''<section class="page-hero" style="padding-bottom:32px;">
  <div class="wrap">
    {crumbs}
    <span class="eyebrow">Planes disponibles</span>
    <h1>Planes de seguro de salud Bupa en Chile</h1>
    <p class="lead">{n} planes de Bupa Seguros e IntegraMédica para afiliados a Isapre y Fonasa, adultos mayores y empresas. Elige uno para ver qué cubre, o cuéntame tu caso y te recomiendo el que mejor se ajusta.</p>
    {ctas}
  </div>
</section>
<section class="page-body">
  <div class="wrap">
    {groups}
    {disclaimer}
    {band}
  </div>
</section>'''.format(crumbs=crumbs([('Inicio', '/'), ('Planes', None)]), n=len(SLUGS), ctas=ctas('Cotizar gratis'),
                     groups=''.join(groups), disclaimer=disclaimer(), band=cta_band('tu seguro de salud'))
    title = 'Planes de seguro de salud Bupa en Chile | CotizaSalud Chile'
    desc = 'Compara los %d planes de salud Bupa: Cuidado Total, + Protección, MultiSalud, Catastrófico, Complementa, 60+, dental, pymes y adulto mayor. Cotiza gratis.' % len(SLUGS)
    return path, page(title, desc, path, body, jsonld, SITE + '/images/plans/cuidado-total-70.jpg')


ARTICLE = '''<section class="page-hero" style="padding-bottom:32px;">
  <div class="wrap article-wrap">
    {crumbs}
    <span class="eyebrow">Guía</span>
    <h1>Isapre vs Fonasa: qué conviene y cómo te ayuda un seguro complementario</h1>
    <p class="article-meta">Publicado el 19 de octubre de 2026 · Lectura de 5 minutos</p>
  </div>
</section>
<section class="page-body">
  <div class="wrap article-wrap prose">
    <p>Elegir entre Isapre y Fonasa es una de las decisiones de salud más importantes que toma una familia en Chile, y no tiene una respuesta única: depende de tu ingreso, tu edad, tu estado de salud y dónde quieres atenderte. Lo que sí es común a ambos sistemas es que ninguno cubre el 100% de los gastos médicos. La diferencia entre lo que cuesta una atención y lo que tu sistema paga es el <strong>copago</strong>, y ahí es donde entra un seguro complementario.</p>

    <h2>Fonasa en pocas palabras</h2>
    <p>Fonasa es el sistema público de salud. Cotizas el 7% de tu renta imponible (hasta el tope legal) y accedes a atención en la red pública. También puedes atenderte con prestadores privados mediante la modalidad de libre elección, donde Fonasa bonifica una parte del valor según tu tramo (A, B, C o D). El monto que pagas depende de tu ingreso, no de tu edad ni de tus enfermedades.</p>

    <h2>Isapre en pocas palabras</h2>
    <p>Las Isapres son aseguradoras privadas. Contratas un plan que define la red de prestadores, el porcentaje de cobertura y un precio expresado en UF. La cotización legal es el 7% de tu renta, pero el precio del plan puede ser mayor y la diferencia la pagas tú. El valor del plan puede variar según tu edad, sexo y número de cargas, y al ingresar pueden pedirte una declaración de salud. Revisa siempre las condiciones de tu contrato.</p>

    <h2>Comparación rápida</h2>
    <div class="table-scroll"><table class="cmp-table">
      <thead><tr><th></th><th>Fonasa</th><th>Isapre</th></tr></thead>
      <tbody>
        <tr><td>Quién lo administra</td><td>Sistema público</td><td>Aseguradoras privadas</td></tr>
        <tr><td>Cómo se paga</td><td>7% de tu renta imponible</td><td>7% de tu renta como mínimo, más lo que cueste tu plan</td></tr>
        <tr><td>Qué influye en el costo</td><td>Tu ingreso</td><td>Tu plan, edad, sexo y cargas</td></tr>
        <tr><td>Dónde te atiendes</td><td>Red pública o prestadores privados con bonificación</td><td>La red de prestadores de tu plan</td></tr>
        <tr><td>Copago</td><td>Depende de tu tramo y del prestador</td><td>Depende del plan que contrataste</td></tr>
      </tbody>
    </table></div>

    <h2>Lo que ninguno de los dos cubre del todo: el copago</h2>
    <p>Una hospitalización en clínica, un examen de imágenes o una consulta con un especialista de libre elección casi siempre dejan un saldo por pagar, aunque estés bien afiliado. Un seguro complementario de salud se suma a tu Isapre o Fonasa y reembolsa o bonifica parte de ese saldo. No reemplaza a tu sistema de salud: lo complementa.</p>

    <h2>Qué seguro complementario va con cada sistema</h2>
    <ul class="bullets">
      <li><strong>Si estás en Fonasa:</strong> existen planes exclusivos, como <a href="/planes/proteccion-80-70/">+ Protección 80/70</a>, <a href="/planes/proteccion-70-70/">+ Protección 70/70</a>, <a href="/planes/proteccion-70-25/">+ Protección 70/25</a>, <a href="/planes/proteccion-ambulatorio-70/">+ Protección Ambulatorio 70</a> y <a href="/planes/multisalud/">MultiSalud</a> (tramos B, C o D).</li>
      <li><strong>Si ya tienes Isapre:</strong> <a href="/planes/complementa/">Bupa Complementa</a> cubre el copago al mismo porcentaje que tu plan actual y no tiene deducible. Es exclusivo para afiliados a Isapre y se contrata con declaración de salud.</li>
      <li><strong>En cualquiera de los dos (en Fonasa, tramos B, C o D):</strong> <a href="/planes/cuidado-total-70/">Cuidado Total 70</a>, <a href="/planes/cuidado-total-80/">80</a> y <a href="/planes/cuidado-total-60/">60</a>, el <a href="/planes/seguro-catastrofico/">Seguro Catastrófico</a> y el <a href="/planes/integramedica-100/">Plan IntegraMédica 100%</a>, que no pide declaración de salud.</li>
      <li><strong>Desde los 60 años:</strong> <a href="/planes/adulto-mayor-integramedica-70/">Adulto Mayor IntegraMédica 70</a> y <a href="/planes/bupa-60-mas/">Bupa 60+ Protección</a>, que no pide declaración de salud.</li>
      <li><strong>Para tu salud bucal:</strong> <a href="/planes/mi-dental-integramedica/">Mi Dental IntegraMédica 65%</a>, que no exige pertenecer a Isapre ni a Fonasa.</li>
      <li><strong>Para empresas:</strong> <a href="/planes/pymes-70-smart/">Pyme Digital</a>, para pymes de 5 a 350 colaboradores.</li>
    </ul>

    <h2>Preguntas para decidir</h2>
    <ul class="bullets">
      <li>¿En qué clínicas u hospitales quiero atenderme normalmente?</li>
      <li>¿Qué copago puedo pagar sin que me complique el presupuesto si hay una hospitalización?</li>
      <li>¿Tengo enfermedades preexistentes que condicionen qué plan puedo contratar?</li>
      <li>¿Busco cobertura para el día a día, para eventos graves o para ambos?</li>
      <li>¿Es solo para mí o para mi familia?</li>
    </ul>
    <p>Si ya estás en Isapre o Fonasa y estás conforme con tu sistema, normalmente no necesitas cambiarte para mejorar tu cobertura: un seguro complementario es la forma más directa de reducir lo que pagas de tu bolsillo.</p>

    <p class="disclaimer">Esta guía es informativa y simplifica un sistema que cambia con la normativa. Para confirmar tus condiciones, consulta tu contrato, Fonasa o la Superintendencia de Salud. Las coberturas de los planes Bupa dependen de las condiciones de cada póliza.</p>

    {band}
  </div>
</section>'''


def build_article():
    path = '/guias/%s/' % GUIDE_SLUG
    title = 'Isapre vs Fonasa: qué conviene y seguro complementario'
    desc = 'Diferencias entre Isapre y Fonasa en Chile y cómo un seguro complementario de salud reduce tus copagos. Guía clara para decidir.'
    jsonld = [
        breadcrumb_ld([('Inicio', '/'), ('Guías', '/guias/'), ('Isapre vs Fonasa', path)]),
        ld({'@context': 'https://schema.org', '@type': 'Article',
            'headline': 'Isapre vs Fonasa: qué conviene y cómo te ayuda un seguro complementario',
            'description': desc, 'datePublished': GUIDE_PUBLISHED, 'dateModified': TODAY, 'inLanguage': 'es-CL',
            'mainEntityOfPage': SITE + path,
            'image': SITE + '/images/plans/cuidado-total-70.jpg',
            'author': {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'CotizaSalud Chile', 'url': SITE + '/'},
            'publisher': {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'CotizaSalud Chile', 'url': SITE + '/'}}),
    ]
    body = ARTICLE.replace('{crumbs}', crumbs([('Inicio', '/'), ('Guías', '/guias/'), ('Isapre vs Fonasa', None)])) \
                  .replace('{band}', cta_band('tu seguro complementario'))
    return path, page(title, desc, path, body, jsonld, SITE + '/images/plans/cuidado-total-70.jpg', og_type='article')


def es_date(iso):
    y, m, d = (int(x) for x in iso.split('-'))
    return '%d de %s de %d' % (d, ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'][m - 1], y)


ISAPRE_GUIDE = dict(slug=GUIDE_SLUG, title='Isapre vs Fonasa: qué conviene y seguro complementario',
                    desc='Diferencias entre Isapre y Fonasa en Chile y cómo un seguro complementario de salud reduce tus copagos. Guía clara para decidir.')


def build_guide(g, by_slug):
    path = '/guias/%s/' % g['slug']
    content = g['body']()
    mins = max(2, round(len(re.sub(r'<[^>]+>', ' ', content).split()) / 200))
    faq_html = ''.join('<details class="faq-item"><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(a)) for q, a in g['faqs'])
    related = ''.join(
        '<a class="related-card" href="/planes/%s/"><h3>%s</h3><p>%s</p><span>Ver detalle →</span></a>'
        % (r, esc(PLAN_COPY[r]['display']), esc(by_slug[r]['tag'])) for r in g['related'])
    published = g.get('published') or '2026-10-20'
    jsonld = [
        breadcrumb_ld([('Inicio', '/'), ('Guías', '/guias/'), (g['title'], path)]),
        ld({'@context': 'https://schema.org', '@type': 'Article', 'headline': g['h1'], 'description': g['desc'],
            'datePublished': published, 'dateModified': TODAY, 'inLanguage': 'es-CL', 'mainEntityOfPage': SITE + path,
            'image': '%s/%s' % (SITE, g['image']),
            'author': {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'CotizaSalud Chile', 'url': SITE + '/'},
            'publisher': {'@type': 'Organization', '@id': SITE + '/#organization', 'name': 'CotizaSalud Chile', 'url': SITE + '/'}}),
        ld({'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in g['faqs']]}),
    ]
    body = '''<section class="page-hero" style="padding-bottom:32px;">
  <div class="wrap article-wrap">
    {crumbs}
    <span class="eyebrow">Guía</span>
    <h1>{h1}</h1>
    <p class="article-meta">Publicado el {fecha} · Lectura de {mins} minutos</p>
  </div>
</section>
<section class="page-body">
  <div class="wrap article-wrap prose">
    {content}
    <h2>Preguntas frecuentes</h2>
    <div class="faq-list">{faqs}</div>
    <h2>Planes relacionados</h2>
    <div class="related-grid">{related}</div>
    {disclaimer}
    {band}
  </div>
</section>'''.format(
        crumbs=crumbs([('Inicio', '/'), ('Guías', '/guias/'), (g['title'], None)]), h1=esc(g['h1']), fecha=es_date(published),
        mins=mins, content=content, faqs=faq_html, related=related, disclaimer=disclaimer(), band=cta_band('tu seguro de salud'))
    return path, page(g['title'] + ' | CotizaSalud Chile' if len(g['title']) < 45 else g['title'], g['desc'], path, body, jsonld,
                      '%s/%s' % (SITE, g['image']), og_type='article')


def build_guides_hub():
    path = '/guias/'
    items = [ISAPRE_GUIDE] + [dict(slug=g['slug'], title=g['h1'], desc=g['desc']) for g in GUIDES]
    cards = ''.join('<a class="related-card" href="/guias/%s/"><h3>%s</h3><p>%s</p><span>Leer guía →</span></a>'
                    % (i['slug'], esc(i['title']), esc(i['desc'])) for i in items)
    jsonld = [breadcrumb_ld([('Inicio', '/'), ('Guías', path)]),
              ld({'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Guías de seguros de salud en Chile',
                  'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'name': i['title'], 'url': '%s/guias/%s/' % (SITE, i['slug'])}
                                      for n, i in enumerate(items)]})]
    body = '''<section class="page-hero" style="padding-bottom:32px;">
  <div class="wrap">
    {crumbs}
    <span class="eyebrow">Guías</span>
    <h1>Guías de seguros de salud en Chile</h1>
    <p class="lead">Explicaciones claras para decidir mejor: cómo se combinan Isapre y Fonasa con un seguro complementario, qué es el copago, el seguro catastrófico y las opciones para adultos mayores.</p>
  </div>
</section>
<section class="page-body">
  <div class="wrap">
    <div class="related-grid">{cards}</div>
    {band}
  </div>
</section>'''.format(crumbs=crumbs([('Inicio', '/'), ('Guías', None)]), cards=cards, band=cta_band('tu seguro de salud'))
    return path, page('Guías de seguros de salud en Chile | CotizaSalud Chile',
                      'Guías sobre Isapre y Fonasa, copago, seguro catastrófico y seguros para adultos mayores y preexistencias en Chile.',
                      path, body, jsonld, SITE + '/images/plans/cuidado-total-70.jpg')



LP_JS = r"""<script>
(function(){
  var URL_ = '[[webapp]]';
  var form = document.getElementById('lpForm'), btn = document.getElementById('lpBtn'),
      status = document.getElementById('lpStatus'), wrap = document.getElementById('lpWrap'), ok = document.getElementById('lpSuccess');
  var q = new URLSearchParams(location.search);
  var camp = q.get('utm_campaign') || q.get('utm_term') || '';
  var origen = 'landing-ads' + (camp ? ' · ' + camp.slice(0, 60) : '');
  var hpEl = document.createElement('input');
  hpEl.type = 'text'; hpEl.name = 'hp_contacto'; hpEl.tabIndex = -1; hpEl.autocomplete = 'off';
  hpEl.setAttribute('aria-hidden', 'true');
  hpEl.style.cssText = 'position:absolute;left:-9999px;width:1px;height:1px;opacity:0;';
  if (form) form.appendChild(hpEl);
  if (form) form.addEventListener('submit', function(e){
    e.preventDefault();
    if (!form.reportValidity()) return;
    var payload = { origen: origen, hp: hpEl.value, t: Math.round(performance.now()) };
    ['nombre','telefono','email','sistema','interes','mensaje'].forEach(function(k){ payload[k] = (document.getElementById('lp-' + k).value || '').trim(); });
    btn.disabled = true; var txt = btn.textContent; btn.textContent = 'Enviando...';
    status.className = 'form-status loading'; status.textContent = 'Enviando tu cotización...';
    fetch(URL_, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(payload) })
      .then(function(r){ return r.json(); })
      .then(function(d){
        if (d && d.ok) {
          status.className = ''; status.textContent = ''; form.reset(); wrap.style.display = 'none'; ok.style.display = 'block';
          try { sessionStorage.setItem('lead_ads', '1'); } catch (err) {}
          window.location.href = '/asesoria-gratis/gracias/' + (window.location.search || '');
        } else {
          status.className = 'form-status error'; status.textContent = (d && d.error) || 'No pudimos enviar tu cotización. Intenta nuevamente.';
        }
      })
      .catch(function(){ status.className = 'form-status error'; status.textContent = 'Error de conexión. Intenta nuevamente en unos minutos.'; })
      .finally(function(){ btn.disabled = false; btn.textContent = txt; });
  });
  var pm = document.getElementById('privacyModal');
  function openP(e){ if (e) e.preventDefault(); pm.classList.add('open'); document.body.style.overflow = 'hidden'; }
  function closeP(){ pm.classList.remove('open'); document.body.style.overflow = ''; }
  document.querySelectorAll('.privacy-link').forEach(function(a){ a.addEventListener('click', openP); });
  document.getElementById('privacyClose').addEventListener('click', closeP);
  document.getElementById('privacyAccept').addEventListener('click', closeP);
  pm.addEventListener('click', function(e){ if (e.target === pm) closeP(); });
})();
</script>"""

LP_FAQ = [
    ('¿La asesoría tiene algún costo?', 'No. Cotizar y recibir la asesoría es gratis y sin compromiso.'),
    ('¿Puedo contratar un seguro complementario si estoy en Fonasa?',
     'Sí. Hay planes exclusivos para Fonasa, como + Protección y MultiSalud (tramos B, C o D), y otros que aceptan afiliados a Fonasa o a Isapre.'),
    ('¿Y si tengo enfermedades preexistentes?',
     'Depende del plan: IntegraMédica 100%, Adulto Mayor IntegraMédica 70 y Mi Dental cubren preexistencias, y Bupa 60+ no pide declaración de salud. Te explico las condiciones de cada uno.'),
    ('¿Cuánto demora la respuesta?', 'Te respondo en menos de 24 horas con 2 o 3 alternativas comparadas, o antes si me escribes por WhatsApp.'),
]
LP_PLANS = ['cuidado-total-70', 'seguro-catastrofico', 'proteccion-70-70', 'complementa', 'bupa-60-mas', 'mi-dental-integramedica']


def build_ads_landing(by_slug):
    path = '/asesoria-gratis/'
    plans_opts = ''.join('<option>%s</option>' % esc(PLAN_COPY[s]['display']) for s in SLUGS)
    cards = ''.join('<a class="related-card" href="/planes/%s/"><h3>%s</h3><p>%s</p><span>Ver detalle →</span></a>'
                    % (s, esc(PLAN_COPY[s]['display']), esc(by_slug[s]['tag'])) for s in LP_PLANS)
    faqs = ''.join('<details class="faq-item"><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(a)) for q, a in LP_FAQ)
    body = """<section class="page-hero">
  <div class="wrap ph-grid">
    <div>
      <span class="eyebrow">Asesoría gratuita · Sin compromiso</span>
      <h1>Cotiza tu seguro complementario de salud con asesoría gratuita</h1>
      <p class="lead">Para afiliados a Fonasa e Isapre. Comparo coberturas, topes y deducibles de planes Bupa e IntegraMédica y te envío 2 o 3 alternativas reales en menos de 24 horas.</p>
      <ul class="cta-bullets">
        <li><span class="check">✓</span>Sin costo y sin compromiso</li>
        <li><span class="check">✓</span>Respuesta en menos de 24 horas</li>
        <li><span class="check">✓</span>Planes para afiliados a Fonasa e Isapre</li>
        <li><span class="check">✓</span>Atención también por WhatsApp</li>
      </ul>
      <p style="margin-top:22px;"><a href="[[wsp]]" class="btn btn-wsp js-wsp-link" target="_blank" rel="noopener"><svg class="icon-wsp" aria-hidden="true"><use href="#icon-wsp"></use></svg> Prefiero escribir por WhatsApp</a></p>
      <div class="comparator" style="margin-top:26px;max-width:460px;">
        <div class="comparator-body">
          <div class="advisor-top">
            <img class="advisor-photo" src="/images/brand/veronica-palacios.webp" width="80" height="80" alt="Verónica Palacios, ejecutiva de Bupa Seguros">
            <div>
              <p class="advisor-name">Verónica Palacios</p>
              <p class="advisor-role">Gestora Comercial · Bupa Seguros</p>
            </div>
          </div>
          <div class="results">
            <div class="result-row"><div class="result-name"><img class="result-logo" src="/images/brand/bupa-logo.webp" width="34" height="20" alt="Bupa">Venta oficial Bupa y CruzBlanca</div><span class="check">✓</span></div>
          </div>
          <p class="comparator-note">+1.200 familias asesoradas. Trabajo directamente en Bupa Seguros para ayudarte a encontrar el plan que mejor se ajuste a tu presupuesto.</p>
        </div>
      </div>
    </div>
    <div class="cta-section">
      <div class="cta-form">
        <h3>Cotiza tu seguro</h3>
        <div id="lpWrap">
          <form id="lpForm" onsubmit="return false;">
            <div class="form-grid">
              <div class="full"><label for="lp-nombre">Nombre completo</label><input id="lp-nombre" type="text" placeholder="Tu nombre" required></div>
              <div><label for="lp-telefono">Teléfono</label><input id="lp-telefono" type="tel" placeholder="+56 9 ...." required></div>
              <div><label for="lp-email">Correo</label><input id="lp-email" type="email" placeholder="tucorreo@mail.com" required></div>
              <div><label for="lp-sistema">Sistema de salud</label><select id="lp-sistema"><option>Isapre</option><option>Fonasa</option><option>No estoy seguro</option></select></div>
              <div><label for="lp-interes">Plan de tu interés</label><select id="lp-interes"><option>No estoy seguro</option>[[opts]]</select></div>
              <div class="full"><label for="lp-mensaje">Cuéntanos brevemente tu situación (opcional)</label><textarea id="lp-mensaje" rows="3" placeholder="Ej: busco un seguro para mis hijos"></textarea></div>
            </div>
            <div class="consent-row">
              <input type="checkbox" id="lp-consent" required>
              <label for="lp-consent">He leído y acepto la <a href="#" class="privacy-link">Política de Privacidad</a> y autorizo el uso de mis datos personales para ser contactado/a con esta cotización.*</label>
            </div>
            <button class="btn btn-primary" type="submit" id="lpBtn">Enviar y recibir mi cotización</button>
            <p class="form-status" id="lpStatus" aria-live="polite"></p>
          </form>
          <p class="form-fine">Tus datos se usan solo para contactarte con tu cotización. No hacemos spam.</p>
        </div>
        <div class="form-success" id="lpSuccess">
          <div class="check-circle">✓</div>
          <h4>¡Tu cotización fue enviada!</h4>
          <p>Gracias por confiar en nosotros. Te contactaremos a la brevedad con tu propuesta personalizada. También te enviamos un correo de confirmación.</p>
        </div>
      </div>
    </div>
  </div>
</section>
<section class="page-body">
  <div class="wrap">
    <div class="prose">
      <h2>Algunos seguros que puedo cotizarte</h2>
      <div class="related-grid">[[cards]]</div>
      <p style="margin-top:20px;"><a href="/planes/">Ver todos los planes →</a></p>
      <h2>Preguntas frecuentes</h2>
      <div class="faq-list">[[faqs]]</div>
      [[disclaimer]]
    </div>
  </div>
</section>
[[privacy]]
[[js]]"""
    for k, v in dict(wsp=WSP_URL, opts=plans_opts, cards=cards, faqs=faqs, disclaimer=disclaimer(), privacy=shared['privacy'],
                     js=LP_JS.replace('[[webapp]]', shared['webapp'])).items():
        body = body.replace('[[%s]]' % k, v)
    title = 'Asesoría gratuita en seguros complementarios de salud | CotizaSalud'
    desc = 'Cotiza tu seguro complementario de salud con asesoría gratuita. Para afiliados a Fonasa e Isapre. Respuesta en menos de 24 horas.'
    return path, page(title, desc, path, body, [], SITE + '/images/plans/cuidado-total-70.jpg', robots='noindex, follow', minimal=True, promo='#lpWrap')


def build_ads_thanks():
    path = '/asesoria-gratis/gracias/'
    body = """<section class="page-hero">
  <div class="wrap" style="max-width:720px;text-align:center;">
    <div class="form-success" style="display:block;">
      <div class="check-circle">✓</div>
      <h1 style="font-size:clamp(26px,3.2vw,38px);margin:8px 0 14px;">¡Tu cotización fue enviada!</h1>
      <p style="font-size:17px;color:var(--slate);line-height:1.6;max-width:none;">Gracias por confiar en nosotros. Te contactaremos en menos de 24 horas con tu propuesta personalizada. También te enviamos un correo de confirmación.</p>
    </div>
    <p style="margin-top:26px;"><a href="[[wsp]]" class="btn btn-wsp js-wsp-link" target="_blank" rel="noopener"><svg class="icon-wsp" aria-hidden="true"><use href="#icon-wsp"></use></svg> Escribirme por WhatsApp</a></p>
    <p style="margin-top:34px;color:var(--slate);">Mientras tanto, puedes revisar <a href="/planes/" style="color:var(--teal-deep);text-decoration:underline;">todos los planes</a> o leer nuestras <a href="/guias/" style="color:var(--teal-deep);text-decoration:underline;">guías de salud</a>.</p>
  </div>
</section>
<script>
(function(){
  try {
    var src = sessionStorage.getItem('lead_ads');
    if (src) {
      sessionStorage.removeItem('lead_ads');
      if (window.gtag) gtag('event', 'generate_lead', { form_id: 'lpForm', lead_source: src === '1' ? 'landing-ads' : src });
    }
  } catch (e) {}
})();
</script>""".replace('[[wsp]]', WSP_URL)
    title = 'Gracias por cotizar | CotizaSalud'
    desc = 'Recibimos tu solicitud de cotización de seguro complementario de salud.'
    return path, page(title, desc, path, body, [], SITE + '/images/plans/cuidado-total-70.jpg', robots='noindex, follow', minimal=True)


def build_sitemap(paths):
    rows = [('/', '1.0', 'weekly')]
    for p in paths:
        pr = '0.9' if p == '/planes/' else '0.8' if p.startswith('/planes/') else '0.7'
        rows.append((p, pr, 'monthly'))
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p, pr, cf in rows:
        out.append('  <url>\n    <loc>%s%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>%s</changefreq>\n    <priority>%s</priority>\n  </url>' % (SITE, p, TODAY, cf, pr))
    out.append('</urlset>')
    return '\n'.join(out) + '\n'


def write(rel, content):
    full = os.path.join(ROOT, rel.lstrip('/'))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)


if __name__ == '__main__':
    src = open(os.path.join(ROOT, 'index_13.html'), encoding='utf-8').read()
    shared = load_shared(src)
    MIN_HEADER = _min_header()
    MIN_FOOTER = ('<footer><div class="wrap"><div class="foot-bottom"><span>© 2026 CotizaSalud Chile — Ejecutiva de Ventas Bupa Seguros.</span>'
                  '<span><a href="#" class="privacy-link">Política de privacidad</a></span></div></div></footer>')
    by_slug = extract(src)
    assert list(by_slug) == SLUGS and set(PLAN_COPY) == set(SLUGS), 'SLUGS / PLAN_COPY desalineados'
    for slug, extra in NEW_PLANS.items():      # planes sin slide de carrusel: completar imagen y textos
        for k in ('img', 'eyebrow', 'blurb'):
            if not by_slug[slug][k]:
                by_slug[slug][k] = extra[k]
    plans = list(by_slug.values())

    write('assets/site.css', shared['css'].strip() + '\n')
    write('assets/pages.css', PAGES_CSS)

    paths = []
    p, html_ = build_hub(plans, by_slug)
    write(p + 'index.html', html_); paths.append(p)
    for slug, plan in by_slug.items():
        p, html_ = build_plan(plan, slug, by_slug)
        write(p + 'index.html', html_); paths.append(p)
    p, html_ = build_article()
    write(p + 'index.html', html_); paths.append(p)
    p, html_ = build_guides_hub()
    write(p + 'index.html', html_); paths.append(p)
    for g in GUIDES:
        p, html_ = build_guide(g, by_slug)
        write(p + 'index.html', html_); paths.append(p)

    p, html_ = build_ads_landing(by_slug)
    write(p + 'index.html', html_)      # noindex: no entra al sitemap

    p, html_ = build_ads_thanks()
    write(p + 'index.html', html_)      # noindex: no entra al sitemap

    write('sitemap.xml', build_sitemap(paths))
    print('ok:', len(paths), 'paginas')
