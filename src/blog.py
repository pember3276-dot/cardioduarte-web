"""Blog y pódcast de CARDIODUARTE.

El consultorio carga las entradas desde Pages CMS (app.pagescms.org), que guarda cada una
como contenido/blog/<slug>.md (front matter YAML + texto en Markdown) y sus fotos en
assets/img/blog/. Este módulo genera:
- blog/index.html            listado con filtro Todo / Artículos / Pódcast
- blog/<slug>/index.html     artículo o episodio
Solo se publican las entradas con `publicar: true` Y `revisado: true` (revisión del Dr. Duarte).
Si no hay ninguna publicada, no se genera la sección ni aparece «Blog» en el menú.
Dependencias: PyYAML, Markdown y Pillow (requirements.txt).
"""
import datetime
import html as H
import re
from pathlib import Path

import datos
from datos import *
import sitio
from p1 import chip

ROOT = Path(__file__).resolve().parent.parent
CARPETA = ROOT / "contenido" / "blog"
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
CATEGORIAS = {"examenes": "Exámenes", "prevencion": "Prevención", "sintomas": "Síntomas", "tratamientos": "Tratamientos",
              "podcast": "Pódcast", "video": "Videos"}
TIPOS = [("articulo", "Artículos"), ("video", "Videos"), ("podcast", "Pódcast")]
NAV_ITEM = ("blog/", "Blog")

CSS = """
.bl-filtros{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:28px}
.bl-filtros button{font:500 .9rem/1 var(--fb);padding:11px 16px;border-radius:999px;border:1px solid var(--line);background:var(--white);color:var(--ink);cursor:pointer}
.bl-filtros button[aria-pressed=true]{background:var(--navy);color:#fff;border-color:var(--navy)}
.bl-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
@media (max-width:980px){.bl-grid{grid-template-columns:repeat(2,1fr)}}
@media (max-width:620px){.bl-grid{grid-template-columns:1fr}}
.bl-card{background:var(--white);border:1px solid var(--line);border-radius:24px;overflow:hidden;display:grid;grid-template-rows:auto 1fr;text-decoration:none;transition:transform .2s,box-shadow .2s}
.bl-card:hover{transform:translateY(-3px);box-shadow:0 16px 36px rgba(20,50,79,.10)}
.bl-card picture{aspect-ratio:16/10;overflow:hidden}
.bl-body{padding:20px 22px 24px;display:grid;gap:10px;align-content:start}
.bl-body h3{font-size:1.18rem;line-height:1.3}
.bl-body p{color:var(--muted);font-size:.95rem}
.bl-meta{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:.8rem;color:var(--muted)}
.bl-tipo{display:inline-flex;align-items:center;gap:6px;background:var(--teal-xl);color:var(--navy);font:600 .74rem/1 var(--fb);padding:6px 10px;border-radius:999px}
.bl-tipo.pod{background:var(--navy);color:#fff}
.bl-dest{display:grid;grid-template-columns:1.1fr 1fr;gap:0;margin-bottom:28px}
.bl-top{padding-top:clamp(28px,4vw,48px)}
.bl-h1{font-size:clamp(2.2rem,4.6vw,3.2rem)}
.bl-dest picture{aspect-ratio:16/10;height:100%;max-height:420px}
.bl-dest .bl-body{padding:clamp(24px,4vw,44px);align-content:center;gap:14px}
.bl-dest h3{font-size:clamp(1.4rem,2.6vw,2rem)}
@media (max-width:820px){.bl-dest{grid-template-columns:1fr}.bl-dest picture{aspect-ratio:16/9}}
.art{max-width:760px;margin:0 auto;padding:clamp(28px,5vw,56px) 20px 0}
.art-head{display:grid;gap:16px;justify-items:start}
.art-head h1{font-size:clamp(2rem,4.4vw,3rem);line-height:1.1}
.art-cover{max-width:1000px;margin:32px auto 0;padding:0 20px}
.art-cover picture{border-radius:28px;overflow:hidden;aspect-ratio:16/8}
.art-body{max-width:760px;margin:0 auto;padding:36px 20px 0;font-size:1.08rem;line-height:1.75}
.art-body h2{font-size:clamp(1.5rem,2.6vw,1.9rem);margin:38px 0 12px}
.art-body p{margin:0 0 16px}
.art-body ul{padding-left:22px;margin:0 0 16px;display:grid;gap:6px}
.revision{display:flex;gap:14px;align-items:center;background:var(--white);border:1px solid var(--line);border-radius:20px;padding:14px 18px;margin-top:6px}
.revision img{width:52px;height:52px;border-radius:50%;object-fit:cover;object-position:50% 20%}
.revision small{display:block;color:var(--muted)}
.aviso{max-width:760px;margin:28px auto 0;padding:0 20px}
.aviso p{background:var(--teal-xl);color:var(--navy);border-radius:16px;padding:16px 18px;font-size:.92rem}
.player{display:flex;gap:16px;align-items:center;background:var(--navy);color:#fff;border-radius:24px;padding:18px 20px;margin:28px 0 8px}
.player button{width:58px;height:58px;border-radius:50%;border:0;background:var(--teal);color:#0B2A3F;display:grid;place-items:center;cursor:pointer;flex:none}
.player b{display:block;font-weight:500}
.player small{color:rgba(255,255,255,.7)}
.player-frame{border:0;border-radius:16px;width:100%;height:152px;margin-top:20px}
.player-frame.video{height:auto;aspect-ratio:16/9}
.player small a{color:inherit}
.art-body img{border-radius:16px;margin:8px 0 16px}
.art-body blockquote{margin:0 0 16px;padding:4px 0 4px 18px;border-left:3px solid var(--teal);color:var(--muted)}
.art-body ol{padding-left:22px;margin:0 0 16px;display:grid;gap:6px}
.art-body h3{margin:26px 0 8px}
.compartir{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:28px;font-size:.92rem;color:var(--muted)}
.compartir a{border:1px solid var(--line);border-radius:999px;padding:8px 14px;text-decoration:none;background:var(--white);color:var(--ink)}
"""

VID = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3z"/></svg>'
PLAY = '<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'
MIC = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>'


# ---------------------------------------------------------------- lectura de entradas
def _fecha(v):
    if isinstance(v, (datetime.date, datetime.datetime)):
        return v.strftime("%Y-%m-%d")
    return str(v or "")[:10]


def fecha_larga(iso):
    a, m, d = iso.split("-")
    return f"{int(d)} de {MESES[int(m) - 1]} de {a}"


def _md(texto):
    import markdown
    html = markdown.markdown(texto or "", extensions=["sane_lists"], output_format="html")
    # El título de la página es el único h1: los títulos del texto bajan a h2/h3.
    html = re.sub(r"<(/?)h1>", r"<\1h2>", html)
    # Enlaces externos en pestaña nueva; imágenes con carga diferida.
    html = re.sub(r'<a href="(https?://(?!www\.cardioduarte\.com)[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', html)
    html = html.replace("<img ", '<img loading="lazy" decoding="async" ')
    return html


def leer(todas=False):
    """Entradas ordenadas de la más reciente a la más antigua. todas=True incluye borradores."""
    import yaml
    entradas = []
    for f in sorted(CARPETA.glob("*.md")):
        txt = f.read_text(encoding="utf-8")
        m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", txt, re.S)
        if not m:
            print(f"aviso: {f.name} no tiene front matter; se omite")
            continue
        e = yaml.safe_load(m.group(1)) or {}
        e["cuerpo"] = m.group(2)
        e["slug"] = re.sub(r"[^a-z0-9-]+", "-", f.stem.lower()).strip("-")
        e["fecha"] = _fecha(e.get("fecha")) or datetime.date.today().isoformat()
        e["fecha_revision"] = _fecha(e.get("fecha_revision")) or e["fecha"]
        e["tipo"] = e.get("tipo") or "articulo"
        e["titulo"] = str(e.get("titulo") or "").strip()
        e["resumen"] = " ".join(str(e.get("resumen") or "").split())
        if not e["titulo"]:
            print(f"aviso: {f.name} no tiene título; se omite")
            continue
        listo = e.get("publicar") is True and e.get("revisado") is True
        if listo and e["fecha"] > datetime.date.today().isoformat():
            listo = False   # programada: sale sola el día de su fecha (la acción corre cada mañana)
        if not listo and e.get("publicar") is True:
            print(f"aviso: {f.name} marcado para publicar sin la revisión del doctor; queda como borrador")
        if listo or todas:
            palabras = len(re.findall(r"\w+", e["cuerpo"]))
            e["lectura"] = f"{max(1, round(palabras / 200))} min"
            entradas.append(e)
    return sorted(entradas, key=lambda e: e["fecha"], reverse=True)


# ---------------------------------------------------------------- imágenes
IMGS = set()   # rutas (relativas a la raíz) que hay que copiar a la web oficial


def _webp(src_rel):
    """Crea la versión .webp (máx. 1600 px) de una foto subida, si no existe. Devuelve la ruta .webp o None."""
    src = ROOT / src_rel
    dst = src.with_suffix(".webp")
    if src.suffix.lower() == ".webp":
        return src_rel
    if not src.exists():
        return None
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        im.thumbnail((1600, 1600))
        im.save(dst, "WEBP", quality=80, method=6)
    return dst.relative_to(ROOT).as_posix()


def foto(e, eager=False):
    """<picture> de la portada de la entrada (foto subida o, si no hay, la del doctor)."""
    img = str(e.get("imagen") or "").strip().lstrip("/")
    if not img or not (ROOT / img).exists():
        img = "assets/img/dr-duarte.jpg"
    webp = _webp(img)
    IMGS.add(img)
    if webp:
        IMGS.add(webp)
    alt = H.escape(str(e.get("imagen_alt") or e["titulo"]), quote=True)
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    src = f'<source srcset="{datos.R}{webp}" type="image/webp">' if webp and webp != img else ""
    return f'<picture>{src}<img src="{datos.R}{img}" alt="{alt}" {load}></picture>'


# ---------------------------------------------------------------- piezas
def tipo_chip(e):
    if e["tipo"] == "podcast":
        dur = f' · {H.escape(str(e["duracion"]))}' if e.get("duracion") else ""
        return f'<span class="bl-tipo pod">{MIC}Pódcast{dur}</span>'
    if e["tipo"] == "video":
        dur = f' · {H.escape(str(e["duracion"]))}' if e.get("duracion") else ""
        return f'<span class="bl-tipo pod">{VID}Video{dur}</span>'
    return f'<span class="bl-tipo">Artículo · {e["lectura"]}</span>'


def tarjeta(e, destacada=False):
    cls = "bl-card bl-dest reveal" if destacada else "bl-card reveal"
    return (f'<a class="{cls}" href="{e["slug"]}/" data-tipo="{e["tipo"]}">{foto(e)}'
            f'<div class="bl-body"><div class="bl-meta">{tipo_chip(e)}<span>{fecha_larga(e["fecha"])}</span></div>'
            f'<h3>{H.escape(e["titulo"])}</h3><p>{H.escape(e["resumen"])}</p></div></a>')


def con_css(html):
    return html.replace("</head>", f"<style>{CSS}</style>\n</head>", 1)


def embed(url):
    """Convierte el enlace del episodio (Spotify o YouTube) en la dirección del reproductor."""
    url = (url or "").strip()
    m = re.match(r"https://open\.spotify\.com/(?:intl-[a-z]+/)?(episode|show)/([A-Za-z0-9]+)", url)
    if m:
        return f"https://open.spotify.com/embed/{m.group(1)}/{m.group(2)}", 152
    m = re.match(r"https://(?:www\.)?(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/shorts/)([\w-]{11})", url)
    if m:
        return f"https://www.youtube-nocookie.com/embed/{m.group(1)}?autoplay=1", 0
    return "", 0


# ---------------------------------------------------------------- páginas
def listado(entradas):
    datos.R = "../"
    datos.META = {"path": "blog/", "img": "dr-duarte",
                  "title": "Blog y pódcast de cardiología | CARDIODUARTE",
                  "desc": "Artículos, videos y pódcast del Dr. Néstor Ricardo Duarte Suárez para entender su corazón, sus exámenes y cómo cuidarlo.",
                  "ld": {"@context": "https://schema.org", "@graph": [
                      sitio.org(), {"@type": "Blog", "name": "Blog CARDIODUARTE", "url": f"{SITE}/blog/", "inLanguage": "es-CO",
                                    "publisher": {"@id": f"{SITE}/#clinica"}}, sitio.crumbs_ld("Blog", "blog/")]}}
    dest, resto = entradas[0], entradas[1:]
    presentes = [(k, t) for k, t in TIPOS if any(e["tipo"] == k for e in entradas)]
    filtros = ""
    if len(presentes) > 1:   # el filtro solo aparece si hay más de un tipo publicado
        filtros = ('<div class="bl-filtros" role="group" aria-label="Filtrar"><button type="button" data-f="todo" aria-pressed="true">Todo</button>'
                   + "".join(f'<button type="button" data-f="{k}" aria-pressed="false">{t}</button>' for k, t in presentes) + '</div>')
    script = """<script>document.querySelectorAll('.bl-filtros button').forEach(function(b){b.addEventListener('click',function(){
document.querySelectorAll('.bl-filtros button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});
var t=b.dataset.f;document.querySelectorAll('[data-tipo]').forEach(function(c){c.hidden=t!=='todo'&&c.dataset.tipo!==t})})})</script>"""
    grid = f'<div class="bl-grid">{"".join(tarjeta(e) for e in resto)}</div>' if resto else ""
    body = sitio.crumbs("Blog") + f"""
<section class="sec bl-top"><div class="wrap">
  <div class="head-row"><div>{chip("Blog, videos y pódcast")}<h1 class="bl-h1">Entienda su corazón</h1>
    <p class="lead">Artículos, videos y episodios del {DOCTOR} para resolver dudas frecuentes sobre exámenes, prevención y cuidado del corazón.</p></div></div>
  {filtros}
  {tarjeta(dest, True)}
  {grid}
</div></section>
{sitio.cita(None, "¿Quiere hablar con el especialista?")}
{script}"""
    return con_css(sitio.page(body))


def entrada(e):
    datos.R = "../../"
    url = f"{SITE}/blog/{e['slug']}/"
    pod = e["tipo"] == "podcast"
    vid = e["tipo"] == "video"
    medio = pod or vid
    titulo = H.escape(e["titulo"])
    img_abs = f"{SITE}/{str(e.get('imagen') or 'assets/img/dr-duarte.jpg').lstrip('/')}"
    ld_e = {"@type": "PodcastEpisode" if pod else "VideoObject" if vid else "BlogPosting",
            "headline": e["titulo"], "name": e["titulo"], "description": e["resumen"], "datePublished": e["fecha"],
            "dateModified": e["fecha_revision"], "url": url, "image": img_abs, "inLanguage": "es-CO",
            "author": {"@id": f"{SITE}/#doctor"}, "publisher": {"@id": f"{SITE}/#clinica"}}
    if not medio:
        ld_e["reviewedBy"] = {"@id": f"{SITE}/#doctor"}
    if pod and e.get("audio"):
        ld_e["associatedMedia"] = {"@type": "MediaObject", "contentUrl": str(e["audio"])}
    if vid:
        ld_e.update({"uploadDate": e["fecha"], "thumbnailUrl": img_abs})
        if embed(e.get("audio"))[0]:
            ld_e["embedUrl"] = embed(e.get("audio"))[0].split("?")[0]
    cat = CATEGORIAS.get(str(e.get("categoria") or ""), "Blog")
    datos.META = {"path": f"blog/{e['slug']}/", "img": "dr-duarte", "title": f"{e['titulo']} | CARDIODUARTE",
                  "desc": e["resumen"], "ld": {"@context": "https://schema.org", "@graph": [
                      sitio.org(), sitio.doctor_ld(), ld_e,
                      {"@type": "BreadcrumbList", "itemListElement": [
                          {"@type": "ListItem", "position": 1, "name": "Inicio", "item": f"{SITE}/"},
                          {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog/"},
                          {"@type": "ListItem", "position": 3, "name": e["titulo"], "item": url}]}]}}
    player = ""
    src, alto = embed(e.get("audio")) if medio else ("", 0)
    if src:
        accion = "Ver el video" if vid else "Escuchar el episodio"
        player = (f'<div class="player" data-src="{src}" data-alto="{alto}" data-ev="{"ver_video" if vid else "escuchar_podcast"}"><button type="button" aria-label="{accion}">{PLAY}</button>'
                  f'<div><b>{accion}</b><small>{H.escape(str(e.get("duracion") or ""))}'
                  f'{" · " if e.get("duracion") else ""}<a href="{H.escape(str(e["audio"]))}" target="_blank" rel="noopener">abrir en la aplicación</a></small></div></div>')
    q = H.escape(e["titulo"], quote=True).replace(" ", "%20")
    portada = "" if medio else f'<div class="art-cover">{foto(e, eager=True)}</div>'
    body = f"""<nav class="crumbs wrap" aria-label="Ruta"><a href="{datos.R}">Inicio</a><span aria-hidden="true">/</span><a href="../">Blog</a><span aria-hidden="true">/</span><span aria-current="page">{cat}</span></nav>
<article>
  <header class="art"><div class="art-head">{tipo_chip(e)}<h1>{titulo}</h1><p class="lead">{H.escape(e["resumen"])}</p>
    <div class="revision"><img src="{datos.R}assets/img/dr-duarte.jpg" alt="" width="52" height="52" loading="lazy"><div><b>{DOCTOR}</b>
      <small>Cardiólogo ecocardiografista · Publicado el {fecha_larga(e['fecha'])} · Revisado el {fecha_larga(e['fecha_revision'])}</small></div></div>
    {player}</div></header>
  {portada}
  <div class="art-body">{_md(e['cuerpo'])}
    <div class="compartir">Compartir: <a href="https://wa.me/?text={q}%20{url}" target="_blank" rel="noopener">WhatsApp</a>
      <a href="https://www.facebook.com/sharer/sharer.php?u={url}" target="_blank" rel="noopener">Facebook</a>
      <a href="https://www.linkedin.com/sharing/share-offsite/?url={url}" target="_blank" rel="noopener">LinkedIn</a></div></div>
  <div class="aviso"><p><b>Importante:</b> este contenido es informativo y no reemplaza la valoración médica. Cada caso es diferente: consulte a su médico antes de tomar decisiones sobre su salud. Ante dolor en el pecho, falta de aire o desmayo, acuda a urgencias o llame al 123.</p></div>
</article>
{sitio.cita(None, "¿Tiene dudas sobre su caso?")}"""
    script = ""
    if player:
        # El reproductor (Spotify o YouTube) solo se carga cuando el paciente toca «Escuchar»: no pesa en la velocidad.
        script = """<script>(function(){var p=document.querySelector('.player');if(!p)return;p.querySelector('button').addEventListener('click',function(){
var f=document.createElement('iframe');f.className='player-frame';f.allow='autoplay; clipboard-write; encrypted-media; picture-in-picture';
f.title='Reproductor';f.src=p.dataset.src;if(p.dataset.alto==='0')f.classList.add('video');
(window.dataLayer=window.dataLayer||[]).push({event:p.dataset.ev,pagina:location.pathname});p.replaceWith(f)},{once:true})})()</script>"""
    return con_css(sitio.page(body + script))


def paginas():
    """{ruta: html} del blog. Vacío si no hay entradas publicadas. Agrega «Blog» al menú cuando hay."""
    IMGS.clear()
    import os
    entradas = leer(todas=os.environ.get("BLOG_BORRADORES") == "1")   # 1: vista previa con borradores
    if not entradas:
        if NAV_ITEM in datos.NAV:
            datos.NAV.remove(NAV_ITEM)
        return {}
    if NAV_ITEM not in datos.NAV:
        datos.NAV.insert(4, NAV_ITEM)
    out = {"blog/index.html": listado(entradas)}
    for e in entradas:
        out[f"blog/{e['slug']}/index.html"] = entrada(e)
    datos.R = "../"
    return out
