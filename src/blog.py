"""Blog, videos y pódcast de CARDIODUARTE: plantillas para el panel propio (Hostinger).

El consultorio escribe en www.CARDIODUARTE.com/admin/ (php/blog/, PHP en Hostinger). Al guardar,
el panel arma las páginas estáticas de /blog/ con estas dos plantillas, que salen del mismo
generador de la web (encabezado, pie, estilos en línea y velocidad iguales al resto del sitio):
- admin/plantillas/listado.html   /blog/
- admin/plantillas/entrada.html   /blog/<entrada>/
Las marcas %%…%% y <!--…--> las reemplaza el panel (php/blog/lib/publicar.php).
"""
import datos
from datos import *
import sitio
from p1 import chip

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
.bl-vacio{background:var(--white);border:1px solid var(--line);border-radius:24px;padding:clamp(24px,4vw,40px);display:grid;gap:10px}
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


def con_css(html):
    return html.replace("</head>", f"<style>{CSS}</style>\n</head>", 1)


FILTRO_JS = """<script>document.querySelectorAll('.bl-filtros button').forEach(function(b){b.addEventListener('click',function(){
document.querySelectorAll('.bl-filtros button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});
var t=b.dataset.f;document.querySelectorAll('[data-tipo]').forEach(function(c){c.hidden=t!=='todo'&&c.dataset.tipo!==t})})})</script>"""

# El reproductor (Spotify o YouTube) solo se carga cuando el paciente toca el botón: no pesa en la velocidad.
PLAYER_JS = """<script>(function(){var p=document.querySelector('.player');if(!p)return;p.querySelector('button').addEventListener('click',function(){
var f=document.createElement('iframe');f.className='player-frame';f.allow='autoplay; clipboard-write; encrypted-media; picture-in-picture';
f.title='Reproductor';f.src=p.dataset.src;if(p.dataset.alto==='0')f.classList.add('video');
(window.dataLayer=window.dataLayer||[]).push({event:p.dataset.ev,pagina:location.pathname});p.replaceWith(f)},{once:true})})()</script>"""


def plantilla_listado():
    datos.R = "../"
    datos.META = {"path": "blog/", "img": "dr-duarte",
                  "title": "Blog, videos y pódcast de cardiología | CARDIODUARTE",
                  "desc": "Artículos, videos y pódcast del Dr. Néstor Ricardo Duarte Suárez para entender su corazón, sus exámenes y cómo cuidarlo.",
                  "ld": {"@context": "https://schema.org", "@graph": [
                      sitio.org(), {"@type": "Blog", "name": "Blog CARDIODUARTE", "url": f"{SITE}/blog/", "inLanguage": "es-CO",
                                    "publisher": {"@id": f"{SITE}/#clinica"}}, sitio.crumbs_ld("Blog", "blog/")]}}
    body = sitio.crumbs("Blog") + f"""
<section class="sec bl-top"><div class="wrap">
  <div class="head-row"><div>{chip("Blog, videos y pódcast")}<h1 class="bl-h1">Entienda su corazón</h1>
    <p class="lead">Artículos, videos y episodios del {DOCTOR} para resolver dudas frecuentes sobre exámenes, prevención y cuidado del corazón.</p></div></div>
  <!--FILTROS-->
  <!--TARJETAS-->
</div></section>
{sitio.cita(None, "¿Quiere hablar con el especialista?")}
{FILTRO_JS}"""
    return con_css(sitio.page(body))


def plantilla_entrada():
    datos.R = "../../"
    datos.META = {"path": "blog/%%SLUG%%/", "img": "%%OGIMG%%", "title": "%%TITLE%%", "desc": "%%DESC%%",
                  "ld": {"__LD__": 1}}
    body = f"""<nav class="crumbs wrap" aria-label="Ruta"><a href="{datos.R}">Inicio</a><span aria-hidden="true">/</span><a href="../">Blog</a><span aria-hidden="true">/</span><span aria-current="page">%%CAT%%</span></nav>
<article>
  <header class="art"><div class="art-head">%%CHIP%%<h1>%%TITULO%%</h1><p class="lead">%%RESUMEN%%</p>
    <div class="revision"><img src="{datos.R}assets/img/dr-duarte.jpg" alt="" width="52" height="52" loading="lazy"><div><b>{DOCTOR}</b>
      <small>Cardiólogo ecocardiografista · Publicado el %%PUBLICADO%% · Revisado el %%REVISADO%%</small></div></div>
    <!--PLAYER--></div></header>
  <!--PORTADA-->
  <div class="art-body"><!--CUERPO-->
    <div class="compartir">Compartir: <a href="https://wa.me/?text=%%URLQ%%" target="_blank" rel="noopener">WhatsApp</a>
      <a href="https://www.facebook.com/sharer/sharer.php?u=%%URL%%" target="_blank" rel="noopener">Facebook</a>
      <a href="https://www.linkedin.com/sharing/share-offsite/?url=%%URL%%" target="_blank" rel="noopener">LinkedIn</a></div></div>
  <div class="aviso"><p><b>Importante:</b> este contenido es informativo y no reemplaza la valoración médica. Cada caso es diferente: consulte a su médico antes de tomar decisiones sobre su salud. Ante dolor en el pecho, falta de aire o desmayo, acuda a urgencias o llame al 123.</p></div>
</article>
{sitio.cita(None, "¿Tiene dudas sobre su caso?")}
{PLAYER_JS}"""
    html = con_css(sitio.page(body))
    return html.replace('{"__LD__":1}', "%%LD%%")


def plantillas():
    """{nombre: html} de las plantillas que usa el panel."""
    faltaba = NAV_ITEM not in datos.NAV   # las páginas del blog siempre llevan «Blog» en el menú
    if faltaba:
        datos.NAV.insert(4, NAV_ITEM)
    out = {"listado.html": plantilla_listado(), "entrada.html": plantilla_entrada()}
    if faltaba:
        datos.NAV.remove(NAV_ITEM)
    datos.R = "../"
    return out
