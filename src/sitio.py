"""Web publicada de CARDIODUARTE (diseño de la Opción 1).

Genera en la raíz del repositorio (y en dist/hostinger/ la web oficial):
- index.html                      portada (la Opción 1 en modo publicación)
- <micrositio>/index.html         una página por servicio, el Chequeo Ejecutivo y el doctor
- admin/                          panel del blog (php/blog/) y sus plantillas (src/blog.py)
- 404.html, sitemap.xml, robots.txt
"""
from pathlib import Path

import datos
from datos import *
import datos as D
import p1
from p1 import chip, btn, PLUS, FONTS, reserva_online

ROOT = Path(__file__).resolve().parent.parent
import datetime
HOY = datetime.date.today().isoformat()   # fecha del build (sitemap)

# ---------------------------------------------------------------- palabras clave
# título del servicio -> (H1, <title>, descripción, introducción, foto, posición, preparación)
KW = {
    "Consulta de cardiología": (
        "Cardiólogo en Medellín: consulta de cardiología",
        "Cardiólogo en Medellín, Av. El Poblado | CARDIODUARTE",
        "Cardiólogo en Medellín (Av. El Poblado, San Diego): valoración por dolor en el pecho, palpitaciones o presión alta. Particular, póliza y prepagada.",
        "Le atiende directamente el cardiólogo, con tiempo para escucharle, examinarle y explicarle qué tiene su corazón y qué hacer.",
        "v-consulta", "50% 78%", None),
    "Ecocardiograma transtorácico": (
        "Ecocardiograma en Medellín",
        "Ecocardiograma en Medellín, Av. El Poblado | CARDIODUARTE",
        "Ecocardiograma transtorácico en Medellín, hecho e interpretado por cardiólogo ecocardiografista. Sin dolor ni radiación. Av. El Poblado, sector San Diego.",
        "El ecocardiograma lo hace y lo interpreta el mismo cardiólogo ecocardiografista, y le explica el resultado.",
        "v-ecografo", "50% 55%", 0),
    "Ecocardiograma de estrés con ejercicio": (
        "Ecocardiograma de estrés con ejercicio en Medellín",
        "Eco de estrés con ejercicio en Medellín | CARDIODUARTE",
        "Ecocardiograma de estrés con ejercicio en Medellín (Av. El Poblado, San Diego): cómo responde el corazón al esfuerzo, con cardiólogo ecocardiografista.",
        "Un ecocardiograma antes y después del ejercicio en banda, con el especialista presente durante todo el examen.",
        "sala-ecocardiografia", "30% 50%", 1),
    "Ecocardiograma de estrés farmacológico": (
        "Ecocardiograma de estrés farmacológico en Medellín",
        "Eco de estrés farmacológico en Medellín | CARDIODUARTE",
        "Ecocardiograma de estrés farmacológico en Medellín para quien no puede hacer ejercicio, con vigilancia continua del cardiólogo. Av. El Poblado, San Diego.",
        "Para quien no puede caminar en banda: el esfuerzo se simula con un medicamento, con vigilancia continua del especialista.",
        "sala-ecocardiografia", "60% 50%", 1),
    "Electrocardiograma": (
        "Electrocardiograma en Medellín",
        "Electrocardiograma (EKG) en Medellín | CARDIODUARTE",
        "Electrocardiograma (EKG) en Medellín, Av. El Poblado (San Diego): la actividad eléctrica del corazón en pocos minutos, interpretada por cardiólogo.",
        "Un examen rápido y sencillo, interpretado por el cardiólogo.",
        "v-cuadros", "50% 50%", 2),
    "Prueba de esfuerzo": (
        "Prueba de esfuerzo en Medellín",
        "Prueba de esfuerzo (ergometría) en Medellín | CARDIODUARTE",
        "Prueba de esfuerzo en Medellín (Av. El Poblado, San Diego): electrocardiograma en banda para medir su capacidad física y la respuesta del corazón.",
        "Mide cómo responde su corazón al ejercicio, con el cardiólogo a su lado durante toda la prueba.",
        "v-esfuerzo", "50% 50%", 1),
    "Holter de ritmo (24 a 48 h)": (
        "Holter en Medellín (24 a 48 horas)",
        "Holter 24 a 48 horas en Medellín | CARDIODUARTE",
        "Holter de ritmo cardíaco de 24 a 48 horas en Medellín (Av. El Poblado, San Diego), para estudiar palpitaciones, mareos o desmayos. Lectura por cardiólogo.",
        "Estudio del ritmo del corazón durante 24 a 48 horas, con lectura e informe del cardiólogo.",
        "v-consulta", "50% 70%", 3),
    "Monitoreo de presión arterial (MAPA)": (
        "MAPA en Medellín: monitoreo de presión arterial de 24 horas",
        "MAPA: presión arterial 24 h en Medellín | CARDIODUARTE",
        "MAPA (presión arterial de 24 horas) en Medellín, Av. El Poblado (San Diego). Diagnóstico preciso de la hipertensión, con lectura por cardiólogo.",
        "Su presión arterial medida durante 24 horas, en su rutina diaria, para un diagnóstico preciso.",
        "recepcion", "50% 30%", 4),
}
CHQ = "Chequeo Ejecutivo Cardiovascular"


def svc_by_title(t):
    return next(s for s in SERVICIOS if s[1] == t)


# ---------------------------------------------------------------- piezas comunes
def header():
    nav = "".join(f'<a href="{nav_href(h)}">{t}</a>' for h, t in NAV)
    return f"""<header class="top"><div class="wrap bar">
  <a class="brand" href="{D.R or './'}" aria-label="CARDIODUARTE, inicio"><span class="logo"><i class="mark"></i></span><b>CARDIODUARTE</b></a>
  <nav class="main" aria-label="Principal">{nav}</nav>
  <a class="btn btn-primary head-cta" href="{DOCTORALIA}" target="_blank" rel="noopener"><span>Agendar cita</span><i>{PLUS}</i></a>
  {menu_btn()}
</div>{mnav()}</header>"""


def footer():
    nav = "".join(f'<a href="{nav_href(h)}">{t}</a>' for h, t in NAV)
    svcs = "".join(f'<a href="{D.R}{SLUG[s[1]]}/">{s[1]}</a>' for s in SERVICIOS)
    return f"""<footer class="foot"><div class="wrap">
  <div class="fcols">
    <div class="fbrand"><a class="brand" href="{D.R or './'}"><span class="logo"><i class="mark"></i></span><b>CARDIODUARTE</b></a>
      <p>Cardiología y ecocardiografía. {DOCTOR}, cardiólogo ecocardiografista, en la Avenida El Poblado, sector San Diego, Medellín.</p>{linkedin_link("li-foot")}</div>
    <nav aria-label="Enlaces"><b>Enlaces</b>{nav}<a href="{D.R}{DOC_SLUG}/">{DOCTOR}</a><a href="{D.R}{SLUG[CHQ]}/">Chequeo Ejecutivo</a><a href="{DOCTORALIA}" target="_blank" rel="noopener">Agendar cita</a></nav>
    <nav aria-label="Servicios"><b>Servicios</b>{svcs}</nav>
    <div><b>Visítenos</b>{dir_link(DIR1 + ", " + DIR2 + ", Medellín")}{como_llegar()}<a href="tel:+573187984545">{TEL}</a><a href="mailto:{MAIL}">{MAIL}</a><span>{WEB}</span></div>
  </div>
  {politica_details()}
  <p class="giant" aria-hidden="true" data-t="CARDIODUARTE"></p>
  <p class="legal">{LEGAL}</p>
</div></footer>"""


def crumbs(name):
    return (f'<nav class="crumbs wrap" aria-label="Ruta"><a href="{D.R}">Inicio</a><span aria-hidden="true">/</span>'
            f'<span aria-current="page">{name}</span></nav>')


def cita(sel, titulo="Pida su cita"):
    return f"""<section class="sec" id="ubicacion"><div class="wrap visit">
  <div class="info">
    {chip("Ubicación y horario")}
    <h2>{titulo}</h2>
    <ul class="ilist">
      <li><i>{ic("pin", 18)}</i><div><b>Dirección</b><span>{dir_link(DIR1 + "<br>" + DIR2)}<br>{DIR3}</span>{como_llegar()}</div></li>
      <li><i>{ic("clock", 18)}</i><div><b>Horario</b><span>Lunes a jueves, 7:30 a. m. a 5:00 p. m.; viernes, 7:30 a. m. a 4:30 p. m.</span></div></li>
      <li><i>{ic("phone", 18)}</i><div><b>WhatsApp y teléfono</b><span><a href="tel:+573187984545">{TEL}</a></span></div></li>
      <li><i>{ic("mail", 18)}</i><div><b>Correo</b><span><a href="mailto:{MAIL}">{MAIL}</a></span></div></li>
    </ul>
    {mapa()}
  </div>
  <div class="formcard" id="cita"><span class="chip">{ic("star", 12, 2)}Solicitud de cita</span>
    {reserva_online()}
    <h2>O déjenos sus datos y le contactamos</h2>
    {form("btn btn-primary btn-submit", f"<i>{PLUS}</i>", sel=sel)}</div>
</div></section>"""


def pasos():
    li = "".join(
        f'<li class="scard{" scard-dark" if i == 3 else ""} reveal"><div class="vtop"><span class="num">{i + 1:02d}</span>{ic("star", 18, 1.8)}</div>'
        f'<h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(PASOS))
    return f"""<section class="sec sec-alt"><div class="wrap">
  <div class="head-row"><div>{chip("Su cita")}<h2>Cómo pedir su cita</h2>
    <p class="lead">Le acompañamos desde el primer mensaje hasta la entrega de su resultado, explicado por el especialista.</p></div>
    <div class="ctas">{btn("Reservar en línea", D.DOCTORALIA, "primary", ' target="_blank" rel="noopener" data-canal="doctoralia"')}{btn("Escribir por WhatsApp", WA, "ghost", ' target="_blank" rel="noopener"')}</div></div>
  <ol class="steps">{li}</ol>
</div></section>"""


def faq_sec(items):
    qa = "".join(
        f'<details class="qa"{" open" if i == 0 else ""} data-acc="faq"><summary><h3>{q}</h3><i>{PLUS}</i></summary><p>{a}</p></details>'
        for i, (q, a) in enumerate(items))
    return f"""<section class="sec" id="faq"><div class="wrap faq">
  <div class="faq-l">{chip("Preguntas frecuentes")}<h2>Preguntas frecuentes</h2>
    <div class="ask reveal"><h3>¿Tiene otra pregunta?</h3><p>Escríbanos por WhatsApp al {TEL} y le respondemos en horario de atención.</p>
    {btn("Escribir por WhatsApp", WA, "primary", ' target="_blank" rel="noopener"')}</div></div>
  <div class="faq-r">{qa}</div>
</div></section>"""


def otros(excluir):
    cards = "".join(
        f'<a class="ocard reveal" href="{D.R}{SLUG[s[1]]}/"><span class="mc-ic">{ic(s[0])}</span><span>{s[1]}</span><i>{ic("arrow", 14, 2.2)}</i></a>'
        for s in SERVICIOS if s[1] != excluir)
    if excluir != CHQ:
        cards += f'<a class="ocard reveal" href="{D.R}{SLUG[CHQ]}/"><span class="mc-ic">{ic("heartecg")}</span><span>{CHQ}</span><i>{ic("arrow", 14, 2.2)}</i></a>'
    return f"""<section class="sec sec-alt"><div class="wrap">
  <div class="head-row"><div>{chip("Servicios")}<h2>Otros servicios en CARDIODUARTE</h2></div></div>
  <div class="ogrid">{cards}</div>
</div></section>"""


def hero(chip_t, h1, lead, img, pos, sel, extra=""):
    return f"""<section class="hero" id="inicio"><div class="wrap hero-grid">
  <div class="hero-copy">
    {chip(chip_t)}
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
    <div class="ctas">{btn("Agendar una cita", "#cita", "primary", f' data-servicio="{sel}"' if sel else "")}{btn("Escribir por WhatsApp", WA, "ghost", ' target="_blank" rel="noopener"')}</div>
    {extra}
  </div>
  <figure class="hero-media">
    {pic(img, ALT[img], eager=True, pos=pos)}
    <span class="badge">{ic("shield", 16, 2)}Servicios habilitados ante MinSalud</span>
    <figcaption class="hcard"><span class="hc-ic">{ic("heartecg", 20)}</span><span><b>{DOCTOR}</b><small>Cardiólogo ecocardiografista · Av. El Poblado, Medellín</small></span></figcaption>
  </figure>
</div></section>"""


def page(body, color="#164E78"):
    return head(1, FONTS, color) + header() + '\n<main id="contenido">\n' + body + "\n</main>\n" + footer() + "\n" + tail()


# ---------------------------------------------------------------- datos estructurados
def org():
    return {
        "@type": "MedicalClinic", "@id": f"{SITE}/#clinica", "name": "CARDIODUARTE",
        "description": "Consultorio de cardiología y ecocardiografía en la Avenida El Poblado, sector San Diego, Medellín.",
        "url": f"{SITE}/", "image": f"{SITE}/assets/img/recepcion.jpg", "logo": f"{SITE}/assets/img/logo-corazon.png",
        "telephone": "+57 318 798 4545", "email": MAIL, "medicalSpecialty": "Cardiovascular",
        "priceRange": "$$", "areaServed": {"@type": "City", "name": "Medellín"},
        "address": {"@type": "PostalAddress", "streetAddress": f"{DIR2}, {DIR1}", "addressLocality": "Medellín",
                    "addressRegion": "Antioquia", "postalCode": datos.CP, "addressCountry": "CO"},
        "hasMap": datos.MAPS.replace("&amp;", "&"),
        "geo": {"@type": "GeoCoordinates", "latitude": datos.LAT, "longitude": datos.LNG},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                       "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday"],
                                       "opens": "07:30", "closes": "17:00"},
                                      {"@type": "OpeningHoursSpecification",
                                       "dayOfWeek": ["Friday"], "opens": "07:30", "closes": "16:30"}],
        "contactPoint": {"@type": "ContactPoint", "contactType": "citas", "telephone": "+57 318 798 4545",
                         "email": MAIL, "availableLanguage": "es"},
        "paymentAccepted": "Efectivo, transferencia, pólizas y medicina prepagada",
        "employee": {"@id": f"{SITE}/#doctor"},
        "sameAs": [u for u in (datos.MAPS.replace("&amp;", "&"), datos.DOCTORALIA, datos.LINKEDIN) if u],
    }


def doctor_ld():
    return {"@type": "Physician", "@id": f"{SITE}/#doctor", "name": "Néstor Ricardo Duarte Suárez",
            "medicalSpecialty": "Cardiovascular", "image": f"{SITE}/assets/img/dr-duarte.jpg",
            "url": f"{SITE}/{DOC_SLUG}/", "worksFor": {"@id": f"{SITE}/#clinica"},
            "address": org()["address"], "telephone": "+57 318 798 4545",
            "sameAs": [u for u in (datos.LINKEDIN, datos.DOCTORALIA) if u]}


def crumbs_ld(name, path):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Inicio", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": f"{SITE}/{path}"}]}


def faq_ld(items):
    import re
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a).strip()}}
        for q, a in items]}


# ---------------------------------------------------------------- páginas
def portada():
    datos.R = ""
    datos.META = {
        "path": "", "img": "dr-duarte",
        "title": "Cardiólogo en Medellín y Ecocardiograma | CARDIODUARTE",
        "desc": ("Dr. Néstor Ricardo Duarte Suárez, cardiólogo ecocardiografista en la Av. El Poblado, San Diego, Medellín. "
                 "Consulta, ecocardiograma, eco estrés, Holter y MAPA."),
        "ld": {"@context": "https://schema.org", "@graph": [
            {"@type": "WebSite", "@id": f"{SITE}/#web", "url": f"{SITE}/", "name": "CARDIODUARTE", "inLanguage": "es-CO"},
            org(), doctor_ld(), faq_ld(FAQ)]},
    }
    return p1.page()


def micrositio(t):
    s = svc_by_title(t)
    k, _, d, u, _img = s
    h1, title, desc, intro, img, pos, prep_i = KW[t]
    slug = SLUG[t]
    datos.R = "../"
    datos.META = {
        "path": f"{slug}/", "img": img, "title": title, "desc": desc,
        "ld": {"@context": "https://schema.org", "@graph": [
            org(), doctor_ld(),
            {"@type": "MedicalProcedure" if t == "Consulta de cardiología" else "MedicalTest",
             "name": t, "description": d, "url": f"{SITE}/{slug}/",
             "relevantSpecialty": "Cardiovascular", "provider": {"@id": f"{SITE}/#clinica"}},
            crumbs_ld(t, f"{slug}/"), faq_ld(FAQ[:4])]},
    }
    prep_blocks = [PREP[prep_i]] if prep_i is not None else []
    prep_blocks.append(PREP[5])
    prep = "".join(
        f'<article class="bcard reveal"><span class="bchip">{ic(pk, 16)}Preparación</span><h3>{pt}</h3><ul class="plist">'
        + "".join(f"<li>{x}</li>" for x in li) + '</ul></article>' for pk, pt, li in prep_blocks)
    razones = "".join(
        f'<article class="vcard reveal"><div class="vtop"><span class="num">{i + 1:02d}</span>{ic("star", 18, 1.8)}</div>'
        f'<h3>{rt}</h3><p>{rd}</p></article>' for i, (rk, rt, rd) in enumerate(RAZONES[:3]))
    body = crumbs(t) + hero("Servicio · Av. El Poblado, Medellín", h1, intro, img, pos, t) + f"""
<section class="sec"><div class="wrap split2">
  <div class="about-svc reveal">{chip("En qué consiste")}<h2>{t}</h2><p class="lead">{d}</p>
    <div class="util"><span>{ic(k, 22)}</span><p><b>Es útil si</b> {u}</p></div>
    <p class="fine-note">La indicación de cada examen la define su médico. Esta información es general y no reemplaza la valoración médica.</p></div>
  <div class="bstack">{prep}</div>
</div></section>
{pasos()}
<section class="sec"><div class="wrap">
  <div class="head-center">{chip("Por qué CARDIODUARTE")}<h2>Lo que encuentra en cada visita</h2></div>
  <div class="vgrid">{razones}</div>
</div></section>
{faq_sec(FAQ[:4])}
{cita(t)}
{otros(t)}"""
    return page(body)


def chequeo():
    slug = SLUG[CHQ]
    datos.R = "../"
    desc = ("Chequeo Ejecutivo Cardiovascular en Medellín: consulta de cardiología, eco de estrés, Holter de 24 horas y MAPA, "
            "con resultados explicados por el cardiólogo.")
    datos.META = {
        "path": f"{slug}/", "img": "v-letrero", "title": "Chequeo Ejecutivo Cardiovascular en Medellín | CARDIODUARTE", "desc": desc,
        "ld": {"@context": "https://schema.org", "@graph": [
            org(), doctor_ld(),
            {"@type": "MedicalTest", "name": CHQ, "description": desc, "url": f"{SITE}/{slug}/",
             "relevantSpecialty": "Cardiovascular", "provider": {"@id": f"{SITE}/#clinica"}},
            crumbs_ld(CHQ, f"{slug}/")]},
    }
    cards = "".join(
        f'<article class="gcard reveal"><div class="vtop"><span class="num">{i + 1:02d}</span>{ic("star", 18, 1.8)}</div>'
        f'<h3>{t}</h3><p>{d}</p></article>' for i, (t, d) in enumerate(CHEQUEO))
    body = crumbs(CHQ) + hero(
        "Para pacientes particulares", "Chequeo Ejecutivo Cardiovascular en Medellín",
        "Una evaluación completa de su corazón en un solo programa, con los exámenes que su caso necesita y los resultados explicados por el especialista.",
        "v-letrero", "50% 72%", CHQ) + f"""
<section class="sec"><div class="wrap">
  <div class="head-row"><div>{chip("Qué incluye")}<h2>Cuatro estudios, un solo especialista</h2>
    <p class="lead">El mismo cardiólogo hace los exámenes, los interpreta y le explica el resultado en una sola conversación.</p></div></div>
  <div class="ggrid ggrid-4">{cards}</div>
  <div class="center">{btn("Solicitar el chequeo", "#cita", "primary", f' data-servicio="{CHQ}"')}</div>
</div></section>
{pasos()}
{faq_sec(FAQ[:4])}
{cita(CHQ, "Agende su chequeo")}
{otros(CHQ)}"""
    return page(body)


def doctor():
    datos.R = "../"
    desc = ("Dr. Néstor Ricardo Duarte Suárez, cardiólogo ecocardiografista en Medellín con más de 15 años de trayectoria. "
            "Consulta y ecocardiografía en la Av. El Poblado.")
    datos.META = {
        "path": f"{DOC_SLUG}/", "img": "dr-duarte",
        "title": "Dr. Néstor Ricardo Duarte Suárez, cardiólogo | CARDIODUARTE", "desc": desc,
        "ld": {"@context": "https://schema.org", "@graph": [org(), doctor_ld(), crumbs_ld(DOCTOR, f"{DOC_SLUG}/")]},
    }
    cred = "".join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in CRED if a not in ("Formación", "Registro médico"))
    hab = "".join(
        f'<figure class="dist reveal">{pic(img, "Distintivo de habilitación " + c)}<figcaption><small>{g}</small><b>{t}</b><span>{c}</span></figcaption></figure>'
        for g, t, c, img in HAB)
    svcs = "".join(
        f'<a class="ocard reveal" href="../{SLUG[s[1]]}/"><span class="mc-ic">{ic(s[0])}</span><span>{s[1]}</span><i>{ic("arrow", 14, 2.2)}</i></a>'
        for s in SERVICIOS)
    body = crumbs(DOCTOR) + hero(
        "El doctor", f"{DOCTOR}, cardiólogo en Medellín", BIO, "dr-duarte", "50% 20%", None) + f"""
<section class="sec"><div class="wrap team">
  <article class="tm reveal">{pic("v-consulta", ALT["v-consulta"], pos="50% 80%")}<div class="tm-b"><span class="bchip">Cardiología</span><h2 class="h3">{DOCTOR}</h2><p>Cardiólogo ecocardiografista</p>{linkedin_link()}</div></article>
  <dl class="cred reveal">{cred}</dl>
</div></section>
<section class="wrap" id="habilitacion"><div class="panel panel-stats">
  <div class="ps-l">{chip("Habilitación", True)}<h2>Servicios habilitados ante el Ministerio de Salud</h2>
    <p>Prestador 0500127007 · {DOCTOR}. Puede verificar cada distintivo en el portal de MinSalud.</p>
    {btn("Verificar en MinSalud", MINSALUD, "lime", ' target="_blank" rel="noopener"')}</div>
  <div class="ps-r">{hab}</div>
</div></section>
<section class="sec"><div class="wrap">
  <div class="head-row"><div>{chip("Servicios")}<h2>Lo que hace el doctor por su corazón</h2></div></div>
  <div class="ogrid">{svcs}</div>
</div></section>
{cita(None, "Pida su cita con el doctor")}"""
    return page(body)


def pagina_404():
    datos.R = "/" if datos.INDEXABLE else "/cardioduarte-web/"
    datos.META = {"path": "404.html", "title": "Página no encontrada | CARDIODUARTE",
                  "desc": "La página que busca no existe. Vuelva al inicio de CARDIODUARTE.", "ld": {}}
    html = page(f"""<section class="sec"><div class="wrap head-center nf">{chip("Error 404")}<h1>No encontramos esta página</h1>
  <p class="lead">Puede volver al inicio o escribirnos por WhatsApp y le ayudamos con su cita.</p>
  <div class="ctas">{btn("Volver al inicio", datos.R, "primary")}{btn("Escribir por WhatsApp", WA, "ghost", ' target="_blank" rel="noopener"')}</div></div></section>""")
    return html.replace('content="index, follow, max-image-preview:large"', 'content="noindex"')


# ---------------------------------------------------------------- páginas legales
ACTUALIZADO = "29 de noviembre de 2026"
RESP = (f"Néstor Ricardo Duarte Suárez (CARDIODUARTE), prestador de servicios de salud habilitado con código 0500127007, "
        f"{DIR2}, {DIR1}, Medellín, Antioquia. Correo: <a href=\"mailto:{MAIL}\">{MAIL}</a>. Teléfono y WhatsApp: {TEL}.")

LEGAL_TXT = {
    "politica-de-datos": ("Política de tratamiento de datos personales",
        "Cómo CARDIODUARTE recoge, usa y protege sus datos personales y de salud, y cómo ejercer sus derechos (Ley 1581 de 2012).", f"""
<p>Esta política se adopta conforme a la Ley 1581 de 2012, el Decreto 1377 de 2013 (compilado en el Decreto 1074 de 2015) y las demás normas sobre protección de datos personales en Colombia.</p>
<h2>1. Responsable del tratamiento</h2>
<p>{RESP}</p>
<h2>2. Datos que recogemos</h2>
<ul>
<li>Datos de identificación y contacto: nombre, documento, celular, correo.</li>
<li>Datos de afiliación: aseguradora, póliza o medicina prepagada, autorizaciones.</li>
<li>Datos de salud (datos sensibles): motivo de consulta, síntomas, órdenes médicas, exámenes y resultados.</li>
<li>Datos de navegación de esta web, de forma agregada (ver el <a href="../aviso-de-cookies/">aviso de cookies</a>).</li>
</ul>
<h2>3. Finalidades</h2>
<ul>
<li>Agendar, confirmar, reprogramar y recordar citas y exámenes.</li>
<li>Enviarle la preparación de sus exámenes y responder sus preguntas.</li>
<li>Prestar la atención médica y llevar la historia clínica.</li>
<li>Gestionar autorizaciones, cuentas y facturación con su aseguradora o medicina prepagada.</li>
<li>Cumplir obligaciones legales y atender requerimientos de autoridades competentes.</li>
<li>Medir de forma agregada el uso de la web para mejorarla.</li>
</ul>
<p>No vendemos ni cedemos sus datos, ni los usamos para publicidad de terceros.</p>
<h2>4. Datos sensibles y menores de edad</h2>
<p>La información de salud es un dato sensible. Usted no está obligado a entregarla ni a autorizar su tratamiento, salvo lo que exija su propia atención médica. La historia clínica se conserva con la reserva y por los plazos que fija la ley (Resolución 1995 de 1999 y Resolución 839 de 2017). Los datos de menores de edad se tratan solo con autorización de su representante legal y respetando sus derechos prevalentes.</p>
<h2>5. Autorización</h2>
<p>Al marcar la casilla del formulario de cita, escribirnos por WhatsApp o correo, o reservar en la agenda en línea, usted autoriza de forma previa, expresa e informada el tratamiento de sus datos para las finalidades anteriores. Puede revocarla en cualquier momento, salvo cuando exista un deber legal o contractual de conservarlos.</p>
<h2>6. Encargados y transferencias</h2>
<p>Para prestar el servicio usamos proveedores que tratan datos por cuenta nuestra: la agenda en línea (Doctoralia), la mensajería (WhatsApp), el correo y el alojamiento web (Hostinger) y la medición de la web (Google Analytics). Algunos guardan información fuera de Colombia; exigimos que apliquen medidas de seguridad y confidencialidad equivalentes.</p>
<h2>7. Sus derechos</h2>
<ul>
<li>Conocer, actualizar y rectificar sus datos.</li>
<li>Pedir prueba de la autorización otorgada.</li>
<li>Saber qué uso se ha dado a sus datos.</li>
<li>Revocar la autorización o pedir la supresión de sus datos cuando no exista un deber legal de conservarlos.</li>
<li>Acceder gratuitamente a sus datos.</li>
<li>Presentar quejas ante la Superintendencia de Industria y Comercio, después de haber agotado el trámite con nosotros.</li>
</ul>
<h2>8. Cómo ejercer sus derechos</h2>
<p>Escríbanos a <a href="mailto:{MAIL}">{MAIL}</a> o llévenos su solicitud por escrito al consultorio, con su nombre, documento, lo que pide y un dato de contacto. Respondemos las consultas en máximo 10 días hábiles (prorrogables 5) y los reclamos en máximo 15 días hábiles (prorrogables 8), como dispone la Ley 1581 de 2012.</p>
<h2>9. Seguridad</h2>
<p>Aplicamos medidas técnicas, humanas y administrativas razonables para proteger sus datos contra pérdida, consulta o uso no autorizado.</p>
<h2>10. Vigencia</h2>
<p>Esta política rige desde su publicación. Los datos se conservan mientras sean necesarios para las finalidades descritas y por los plazos legales. Cualquier cambio sustancial se publicará en esta página.</p>"""),
    "aviso-de-cookies": ("Aviso de cookies",
        "Qué cookies usa la web de CARDIODUARTE, para qué sirven y cómo desactivarlas.", """
<p>Las cookies son pequeños archivos que un sitio guarda en su navegador. Esta web usa pocas y ninguna para publicidad.</p>
<h2>Cookies que usamos</h2>
<ul>
<li><strong>Google Tag Manager y Google Analytics 4</strong> (<code>_ga</code>, <code>_ga_*</code>): cuentan visitas, páginas vistas y clics en los botones de contacto (WhatsApp, teléfono, agenda en línea), de forma agregada y sin identificarle por su nombre. Duran hasta 2 años.</li>
<li><strong>Google Maps</strong>: el mapa de ubicación es de Google y solo se carga cuando usted llega a esa sección; Google puede guardar sus propias cookies.</li>
<li><strong>Preferencias técnicas</strong>: el navegador puede recordar ajustes básicos de la página. No se usan para seguimiento.</li>
</ul>
<p>Si en el futuro usamos cookies de publicidad (por ejemplo de Google Ads o Meta), lo informaremos en esta página antes de activarlas.</p>
<h2>Cómo desactivarlas</h2>
<p>Puede bloquear o borrar las cookies desde la configuración de su navegador, o instalar el complemento oficial de inhabilitación de Google Analytics. La web seguirá funcionando.</p>
<h2>Más información</h2>
<p>Los datos que se obtienen se tratan según nuestra <a href="../politica-de-datos/">política de tratamiento de datos personales</a>.</p>"""),
    "terminos-de-uso": ("Términos de uso",
        "Condiciones de uso de la web de CARDIODUARTE: información general que no reemplaza la consulta médica.", f"""
<p>Al usar www.CARDIODUARTE.com usted acepta estos términos.</p>
<h2>Información general, no diagnóstico</h2>
<p>El contenido de esta web es informativo. No es un diagnóstico ni reemplaza la consulta, el examen o las indicaciones de su médico. La indicación de cada examen la define el profesional que le atiende.</p>
<h2>Urgencias</h2>
<p>Esta web, el formulario y el WhatsApp no atienden urgencias. Si tiene dolor u opresión en el pecho, falta de aire repentina, desmayo o palpitaciones con malestar, acuda al servicio de urgencias más cercano o llame al <strong>123</strong>.</p>
<h2>Citas, valores y coberturas</h2>
<p>Una solicitud por la web o por WhatsApp no es una cita confirmada: la cita queda asignada cuando el consultorio la confirma. Los valores particulares y la cobertura de pólizas y medicina prepagada se confirman en cada caso.</p>
<h2>Enlaces a otros sitios</h2>
<p>La web enlaza a servicios de terceros (Doctoralia, WhatsApp, Google Maps, Waze, LinkedIn, MinSalud). CARDIODUARTE no responde por su contenido ni por sus políticas.</p>
<h2>Propiedad intelectual</h2>
<p>Los textos, fotografías, logotipo y diseño de esta web pertenecen a CARDIODUARTE o se usan con autorización. No pueden copiarse con fines comerciales sin permiso.</p>
<h2>Datos personales</h2>
<p>Los datos que usted nos entregue se tratan según la <a href="../politica-de-datos/">política de tratamiento de datos personales</a>.</p>
<h2>Ley aplicable</h2>
<p>Estos términos se rigen por las leyes de Colombia. Responsable: {RESP}</p>"""),
}


def legal(slug):
    titulo, desc, cuerpo = LEGAL_TXT[slug]
    datos.R = "../"
    datos.META = {"path": f"{slug}/", "img": "dr-duarte", "title": f"{titulo} | CARDIODUARTE", "desc": desc,
                  "ld": {"@context": "https://schema.org", "@graph": [org(), crumbs_ld(titulo, f"{slug}/")]}}
    body = crumbs(titulo) + f"""<section class="sec"><div class="wrap legal-doc">{chip("Información legal")}<h1>{titulo}</h1>
  <p class="upd">Última actualización: {ACTUALIZADO}</p>{cuerpo}</div></section>"""
    return page(body).replace('href="#cita"', 'href="../#cita"')   # estas páginas no tienen formulario


def llms_txt():
    svcs = "\n".join(f"- [{s[1]}]({SITE}/{SLUG[s[1]]}/): {s[2]}" for s in SERVICIOS)
    return f"""# CARDIODUARTE

> Consultorio de cardiología y ecocardiografía del {DOCTOR}, cardiólogo ecocardiografista con más de 15 años de trayectoria, en la Avenida El Poblado, sector San Diego, Medellín (Colombia). Atiende adultos particulares, con póliza o con medicina prepagada, según cobertura.

- Dirección: {DIR2}, {DIR1}, Avenida El Poblado, sector San Diego, Medellín, Antioquia, {datos.CP}
- Horario: lunes a jueves, 7:30 a. m. a 5:00 p. m.; viernes, 7:30 a. m. a 4:30 p. m.
- Teléfono y WhatsApp: +57 {TEL}
- Correo: {MAIL}
- Agenda en línea: {datos.DOCTORALIA}
- Google Maps: {datos.MAPS}
- Habilitación: prestador 0500127007; servicios 302 Cardiología (DHSS0948333) y 745 Imágenes diagnósticas no ionizantes (DHSS0948334), Ministerio de Salud.

## Servicios

{svcs}
- [{CHQ}]({SITE}/{SLUG[CHQ]}/): consulta de cardiología, ecocardiograma de estrés, Holter de 24 horas y MAPA en un solo programa, para pacientes particulares.

## El doctor

- [{DOCTOR}]({SITE}/{DOC_SLUG}/): cardiólogo ecocardiografista. LinkedIn: {datos.LINKEDIN}

## Información legal

- [Política de tratamiento de datos personales]({SITE}/politica-de-datos/)
- [Aviso de cookies]({SITE}/aviso-de-cookies/)
- [Términos de uso]({SITE}/terminos-de-uso/)
"""


def limpiar_datos():
    """En la web publicada no se muestran las marcas de validación de las listas de datos."""
    import re
    quitar = lambda x: re.sub(r'\s*<span class="tag">[^<]*</span>', "", x)
    faq = [(q, quitar(a)) for q, a in datos.FAQ]
    cred = [(a, quitar(b)) for a, b in datos.CRED]
    for mod in (datos, p1, globals()):
        tgt = mod if isinstance(mod, dict) else vars(mod)
        tgt["FAQ"], tgt["CRED"] = faq, cred


HTACCESS = """# CARDIODUARTE · www.cardioduarte.com (Hostinger)
Options -Indexes
DirectoryIndex index.html
ErrorDocument 404 /404.html

<IfModule mod_rewrite.c>
RewriteEngine On
# Siempre https y siempre con www
RewriteCond %{HTTPS} off [OR]
RewriteCond %{HTTP_HOST} !^www\\. [NC]
RewriteRule ^ https://www.cardioduarte.com%{REQUEST_URI} [L,R=301]
</IfModule>

<IfModule mod_headers.c>
Header always set X-Content-Type-Options "nosniff"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
</IfModule>

<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType text/html "access plus 0 seconds"
ExpiresByType text/css "access plus 1 month"
ExpiresByType application/javascript "access plus 1 year"
ExpiresByType application/x-javascript "access plus 1 year"
ExpiresByType text/javascript "access plus 1 year"
ExpiresByType image/webp "access plus 6 months"
ExpiresByType image/jpeg "access plus 6 months"
ExpiresByType image/png "access plus 6 months"
ExpiresByType font/woff2 "access plus 1 year"
</IfModule>

AddType font/woff2 .woff2

<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml text/xml application/xml
</IfModule>
"""


# --- Velocidad (PageSpeed): solo en la web oficial ---
# assets/fonts: Inter y Geist (OFL) de Google Fonts, recortadas a latín y pesos 400-600 con fontTools.
FUENTES = ("@font-face{font-family:'Geist';font-style:normal;font-weight:400 600;font-display:swap;"
           "src:url(/assets/fonts/geist-latin.woff2) format('woff2')}"
           "@font-face{font-family:'Inter';font-style:normal;font-weight:400 600;font-display:swap;"
           "src:url(/assets/fonts/inter-latin.woff2) format('woff2')}")


def css_en_linea():
    """CSS de la web en un solo bloque, sin comentarios, con rutas absolutas."""
    import re
    css = ""
    for c in ("comun.css", "opcion-1.css"):
        css += (ROOT / "assets/css" / c).read_text(encoding="utf-8")
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s*\n\s*", "", css)
    css = css.replace("../img/logo-corazon.png", "/assets/img/logo-marca.png").replace("../img/", "/assets/img/")
    return FUENTES + css


def optimizar(html, css):
    """Quita lo que bloquea el primer pintado: fuentes de Google, hojas de estilo externas y Tag Manager."""
    import re
    pre = ('<link rel="preload" href="/assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
           '<link rel="preload" href="/assets/fonts/geist-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
           f"<style>{css}</style>")
    html, n = re.subn(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\n'
                      r'<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>\n'
                      r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/[^"]*">\n'
                      r'<link rel="stylesheet" href="[^"]*comun\.css">\n'
                      r'<link rel="stylesheet" href="[^"]*opcion-1\.css">', lambda m: pre, html)
    assert n == 1, "no encontré los <link> de fuentes y CSS"
    # Tag Manager (y con él GA4) se carga con la primera interacción (toque, mouse, rueda o tecla)
    # o 10 s después de cargar la página, para que no compita con el primer pintado.
    gtm = ("<script>window.dataLayer=window.dataLayer||[];(function(){var c=0;function g(){if(c)return;c=1;"
           "dataLayer.push({'gtm.start':Date.now(),event:'gtm.js'});var j=document.createElement('script');j.async=true;"
           f"j.src='https://www.googletagmanager.com/gtm.js?id={datos.GTM_ID}';document.head.appendChild(j)}}"
           "['pointerdown','keydown','touchstart','mousemove','wheel'].forEach(function(e){addEventListener(e,g,{once:true,passive:true})});"
           "addEventListener('load',function(){setTimeout(g,10000)})})();</script>")
    html, n = re.subn(r"<script>\(function\(w,d,s,l,i\).*?</script>", lambda m: gtm, html, count=1, flags=re.S)
    assert n == 1, "no encontré el código de Tag Manager"
    # sitio.js con versión en la URL: se puede guardar en caché un año sin servir uno viejo.
    import hashlib
    v = hashlib.sha1((ROOT / "assets/js/sitio.js").read_bytes()).hexdigest()[:8]
    html = html.replace('assets/js/sitio.js"', f'assets/js/sitio.js?v={v}"')
    html = re.sub(r'<link rel="icon" href="[^"]*logo-corazon\.png">', '<link rel="icon" href="/assets/img/logo-marca.png">', html)
    # La foto principal (LCP) se pide desde el <head>, sin esperar a leer el cuerpo.
    m = re.search(r'<source srcset="([^"]+\.webp)" type="image/webp"><img [^>]*fetchpriority="high"', html)
    if m:
        html = html.replace("<style>", f'<link rel="preload" as="image" href="{m.group(1)}" type="image/webp" fetchpriority="high">\n<style>', 1)
    return html


def generar(destino):
    """destino "github": copia de muestra en la raíz del repo (noindex).
    destino "hostinger": web oficial indexable en dist/hostinger/, lista para subir a public_html."""
    import re
    import shutil
    oficial = destino == "hostinger"
    base = ROOT / "dist" / "hostinger" if oficial else ROOT
    if oficial and base.exists():
        shutil.rmtree(base)
    datos.PROD = True
    datos.INDEXABLE = oficial
    limpiar_datos()
    import blog
    if datos.BLOG_ACTIVO and blog.NAV_ITEM not in datos.NAV:   # «Blog» en el menú de todas las páginas
        datos.NAV.insert(4, blog.NAV_ITEM)
    out = {"index.html": portada()}
    for t in KW:
        out[f"{SLUG[t]}/index.html"] = micrositio(t)
    out[f"{SLUG[CHQ]}/index.html"] = chequeo()
    out[f"{DOC_SLUG}/index.html"] = doctor()
    for slug in LEGAL_TXT:
        out[f"{slug}/index.html"] = legal(slug)
    out["404.html"] = pagina_404()
    if oficial:
        css = css_en_linea()
        out = {rel: optimizar(html, css) for rel, html in out.items()}
    for rel, html in out.items():
        f = base / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(html, encoding="utf-8")
    print(f"ok {destino}: {len(out)} páginas")
    if oficial:
        urls = [""] + [p[:-len("index.html")] for p in out if p.endswith("/index.html")] + (["blog/"] if datos.BLOG_ACTIVO else [])
        sm = "".join(f"<url><loc>{SITE}/{u}</loc><lastmod>{HOY}</lastmod><priority>{'1.0' if not u else '0.3' if u.rstrip('/') in LEGAL_TXT else '0.8'}</priority></url>\n" for u in urls)
        (base / "sitemap.xml").write_text(
            f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}</urlset>\n', encoding="utf-8")
        # Clave de IndexNow (Bing/Yandex), verificada en public_html.
        (base / "ee8c76129b0867a01def5baa5347ea1e.txt").write_text("ee8c76129b0867a01def5baa5347ea1e", encoding="utf-8")
        (base / "llms.txt").write_text(llms_txt(), encoding="utf-8")
        extra = f"Sitemap: {SITE}/sitemap-blog.xml\n" if datos.BLOG_ACTIVO else ""
        (base / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /admin/\n\nSitemap: {SITE}/sitemap.xml\n{extra}", encoding="utf-8")
        (base / ".htaccess").write_text(HTACCESS, encoding="utf-8")
        # Intermediario de la agenda de HiMed (las llaves van fuera de public_html, ver php/LEEME.md)
        (base / "api").mkdir(exist_ok=True)
        shutil.copy2(ROOT / "php" / "agenda.php", base / "api" / "agenda.php")
        # Panel del blog (www.CARDIODUARTE.com/admin/) y las plantillas con que arma /blog/ (ver php/blog/LEEME.md)
        shutil.copytree(ROOT / "php" / "blog", base / "admin", ignore=shutil.ignore_patterns("LEEME.md", "*.ejemplo.php"))
        pl = {n: optimizar(h, css) for n, h in blog.plantillas().items()}
        for n, h in pl.items():
            (base / "admin" / "plantillas" / n).parent.mkdir(parents=True, exist_ok=True)
            (base / "admin" / "plantillas" / n).write_text(h, encoding="utf-8")
        (base / "admin" / "plantillas" / ".htaccess").write_text("Require all denied\n", encoding="utf-8")
        # solo los recursos que usa la web oficial
        usados = set()
        semilla = [f.read_text(encoding="utf-8") for f in sorted((ROOT / "php/blog/semilla").glob("*.json"))]
        for html in list(out.values()) + list(pl.values()) + semilla:
            usados |= set(re.findall(r'assets/img/([\w.-]+\.\w+)', html))
        usados |= {n[:-4] + ".webp" for n in usados if n.endswith(".jpg") and (ROOT / "assets/img" / (n[:-4] + ".webp")).exists()}
        for c in ("comun.css", "opcion-1.css"):
            usados |= set(re.findall(r"img/([\w.-]+)", (ROOT / "assets/css" / c).read_text()))
        usados |= set(re.findall(r"/assets/img/([\w.-]+)", css))
        fuentes = ["assets/fonts/geist-latin.woff2", "assets/fonts/inter-latin.woff2"]
        for rel in ["assets/js/sitio.js"] + fuentes + [f"assets/img/{n}" for n in sorted(usados)]:
            (base / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, base / rel)
    datos.PROD = False
    datos.INDEXABLE = True
    datos.R = "../"


def main():
    generar("github")
    generar("hostinger")
