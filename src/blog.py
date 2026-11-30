"""Blog y pódcast de CARDIODUARTE (vista previa).

Lee las entradas de contenido/blog/*.md (las que el consultorio carga desde el panel)
y genera:
- blog/index.html            listado con filtro Todo / Artículos / Pódcast
- blog/<slug>/index.html     artículo o episodio
Cada entrada lleva la nota de revisión médica y el aviso de que no reemplaza la consulta.
"""
import html as H
import re
from pathlib import Path

import datos
from datos import *
import sitio
from p1 import chip, btn

ROOT = Path(__file__).resolve().parent.parent
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()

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
.player-frame{border:0;border-radius:16px;width:100%;height:152px;margin-top:8px}
.compartir{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:28px;font-size:.92rem;color:var(--muted)}
.compartir a{border:1px solid var(--line);border-radius:999px;padding:8px 14px;text-decoration:none;background:var(--white);color:var(--ink)}
"""

PLAY = '<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'
MIC = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>'


def fecha_larga(iso):
    a, m, d = iso.split("-")
    return f"{int(d)} de {MESES[int(m) - 1]} de {a}"


def md(texto):
    """Markdown mínimo: ## títulos, listas con guion, **negrita**, [enlace](url) y párrafos."""
    out, lista = [], False
    for linea in texto.strip().splitlines():
        s = linea.strip()
        s_html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", H.escape(s, quote=False))
        s_html = re.sub(r"\[(.+?)\]\((https?://[^)\s]+)\)", r'<a href="\2" rel="noopener">\1</a>', s_html)
        if s.startswith("- "):
            if not lista:
                out.append("<ul>")
                lista = True
            out.append(f"<li>{s_html[2:]}</li>")
            continue
        if lista:
            out.append("</ul>")
            lista = False
        if s.startswith("## "):
            out.append(f"<h2>{s_html[3:]}</h2>")
        elif s:
            out.append(f"<p>{s_html}</p>")
    if lista:
        out.append("</ul>")
    return "\n".join(out)


def leer():
    entradas = []
    for f in sorted((ROOT / "contenido" / "blog").glob("*.md")):
        txt = f.read_text(encoding="utf-8")
        _, fm, cuerpo = txt.split("---", 2)
        e = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in fm.strip().splitlines() if ":" in l)}
        if e.get("borrador") == "true":
            continue
        e["slug"], e["cuerpo"] = f.stem, cuerpo
        entradas.append(e)
    return sorted(entradas, key=lambda e: e["fecha"], reverse=True)


def tipo_chip(e):
    if e["tipo"] == "podcast":
        return f'<span class="bl-tipo pod">{MIC}Pódcast · {e.get("duracion", "")}</span>'
    return f'<span class="bl-tipo">Artículo · {e.get("lectura", "")}</span>'


def tarjeta(e, destacada=False):
    cls = "bl-card bl-dest reveal" if destacada else "bl-card reveal"
    return (f'<a class="{cls}" href="{e["slug"]}/" data-tipo="{e["tipo"]}">{pic(e["imagen"], ALT.get(e["imagen"], ""))}'
            f'<div class="bl-body"><div class="bl-meta">{tipo_chip(e)}<span>{fecha_larga(e["fecha"])}</span></div>'
            f'<h3>{e["titulo"]}</h3><p>{e["resumen"]}</p></div></a>')


def con_css(html):
    return html.replace("</head>", f"<style>{CSS}</style>\n</head>", 1)


def listado(entradas):
    datos.R = "../"
    datos.META = {"path": "blog/", "img": "dr-duarte",
                  "title": "Blog y pódcast de cardiología | CARDIODUARTE",
                  "desc": "Artículos y episodios del Dr. Néstor Ricardo Duarte Suárez para entender su corazón, sus exámenes y cómo cuidarlo.",
                  "ld": {"@context": "https://schema.org", "@graph": [
                      sitio.org(), {"@type": "Blog", "name": "Blog CARDIODUARTE", "url": f"{SITE}/blog/",
                                    "publisher": {"@id": f"{SITE}/#clinica"}}, sitio.crumbs_ld("Blog", "blog/")]}}
    dest, resto = entradas[0], entradas[1:]
    script = """<script>document.querySelectorAll('.bl-filtros button').forEach(function(b){b.addEventListener('click',function(){
document.querySelectorAll('.bl-filtros button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});
var t=b.dataset.f;document.querySelectorAll('[data-tipo]').forEach(function(c){c.hidden=t!=='todo'&&c.dataset.tipo!==t})})})</script>"""
    body = sitio.crumbs("Blog") + f"""
<section class="sec" style="padding-top:clamp(28px,4vw,48px)"><div class="wrap">
  <div class="head-row"><div>{chip("Blog y pódcast")}<h1 style="font-size:clamp(2.2rem,4.6vw,3.2rem)">Entienda su corazón</h1>
    <p class="lead">Artículos y episodios del {DOCTOR} para resolver dudas frecuentes sobre exámenes, prevención y cuidado del corazón.</p></div></div>
  <div class="bl-filtros" role="group" aria-label="Filtrar"><button type="button" data-f="todo" aria-pressed="true">Todo</button>
    <button type="button" data-f="articulo" aria-pressed="false">Artículos</button><button type="button" data-f="podcast" aria-pressed="false">Pódcast</button></div>
  {tarjeta(dest, True)}
  <div class="bl-grid">{"".join(tarjeta(e) for e in resto)}</div>
</div></section>
{sitio.cita(None, "¿Quiere hablar con el especialista?")}
{script}"""
    return con_css(sitio.page(body))


def entrada(e):
    datos.R = "../../"
    url = f"{SITE}/blog/{e['slug']}/"
    pod = e["tipo"] == "podcast"
    ld_e = {"@type": "PodcastEpisode" if pod else "BlogPosting",
            "headline": e["titulo"], "description": e["resumen"], "datePublished": e["fecha"],
            "dateModified": e.get("revisado", e["fecha"]), "url": url, "image": f"{SITE}/assets/img/{e['imagen']}.jpg",
            "author": {"@id": f"{SITE}/#doctor"}, "reviewedBy": {"@id": f"{SITE}/#doctor"},
            "publisher": {"@id": f"{SITE}/#clinica"}, "inLanguage": "es-CO"}
    datos.META = {"path": f"blog/{e['slug']}/", "img": e["imagen"], "title": f"{e['titulo']} | CARDIODUARTE",
                  "desc": e["resumen"], "ld": {"@context": "https://schema.org", "@graph": [
                      sitio.org(), sitio.doctor_ld(), ld_e, sitio.crumbs_ld("Blog", "blog/")]}}
    player = ""
    if pod:
        player = f"""<div class="player" data-src="{e.get('audio', '')}"><button type="button" aria-label="Escuchar el episodio">{PLAY}</button>
  <div><b>Escuchar el episodio</b><small>{e.get('duracion', '')} · también en Spotify, Apple Podcasts y YouTube</small></div></div>"""
    compartir_txt = H.escape(e["titulo"])
    body = f"""<nav class="crumbs wrap" aria-label="Ruta"><a href="{datos.R}">Inicio</a><span aria-hidden="true">/</span><a href="../">Blog</a><span aria-hidden="true">/</span><span aria-current="page">{e.get('categoria', '')}</span></nav>
<article>
  <header class="art"><div class="art-head">{tipo_chip(e)}<h1>{e['titulo']}</h1><p class="lead">{e['resumen']}</p>
    <div class="revision"><img src="{datos.R}assets/img/dr-duarte.jpg" alt="" loading="lazy"><div><b>{DOCTOR}</b>
      <small>Cardiólogo ecocardiografista · Publicado el {fecha_larga(e['fecha'])} · Revisado el {fecha_larga(e.get('revisado', e['fecha']))}</small></div></div>
    {player}</div></header>
  {"" if pod else f'<div class="art-cover">{pic(e["imagen"], ALT.get(e["imagen"], ""))}</div>'}
  <div class="art-body">{md(e['cuerpo'])}
    <div class="compartir">Compartir: <a href="https://wa.me/?text={compartir_txt}%20{url}" target="_blank" rel="noopener">WhatsApp</a>
      <a href="https://www.facebook.com/sharer/sharer.php?u={url}" target="_blank" rel="noopener">Facebook</a>
      <a href="https://www.linkedin.com/sharing/share-offsite/?url={url}" target="_blank" rel="noopener">LinkedIn</a></div></div>
  <div class="aviso"><p><b>Importante:</b> este contenido es informativo y no reemplaza la valoración médica. Cada caso es diferente: consulte a su médico antes de tomar decisiones sobre su salud. Ante dolor en el pecho, falta de aire o desmayo, acuda a urgencias o llame al 123.</p></div>
</article>
{sitio.cita(None, "¿Tiene dudas sobre su caso?")}"""
    script = ""
    if pod:
        script = """<script>(function(){var p=document.querySelector('.player');if(!p)return;p.querySelector('button').addEventListener('click',function(){
var u=p.dataset.src;if(/EJEMPLO/.test(u)){p.insertAdjacentHTML('afterend','<p class="fine-note">Vista previa: aquí se carga el reproductor de Spotify o YouTube del episodio real.</p>');return}
var f=document.createElement('iframe');f.className='player-frame';f.allow='autoplay; encrypted-media';f.loading='lazy';
f.src=u.replace('open.spotify.com/episode/','open.spotify.com/embed/episode/');p.replaceWith(f)},{once:true})})()</script>"""
    return con_css(sitio.page(body + script))


def generar(base, nav=True):
    """Escribe el blog en base/blog/. nav=True agrega «Blog» al menú."""
    if nav and ("blog/", "Blog") not in datos.NAV:
        datos.NAV.insert(4, ("blog/", "Blog"))
    entradas = leer()
    out = {"blog/index.html": listado(entradas)}
    for e in entradas:
        out[f"blog/{e['slug']}/index.html"] = entrada(e)
    for rel, html in out.items():
        f = base / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(html, encoding="utf-8")
    return out
