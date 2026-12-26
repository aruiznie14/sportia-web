#!/usr/bin/env python3
"""Generador de sportiapicks.com (web estática para GitHub Pages).
Lee data/historial.csv (y data/hoy.json si existe) y escribe las páginas HTML en la raíz del repo.
Uso: python3 src/build.py"""
import csv, re, datetime as dt, html, json, os, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from casas import construir as casas_construir, sitemap_urls as casas_sitemap
from guias import guias, ampliar
from hubs import HUBS, NOMBRES, partidos, tabla_equipos
from equipos import clasificacion, ficha, url_equipo
import contenido
from previas import calendario, previa, previas_publicadas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://sportiapicks.com"
TG = "https://t.me/sportiapicks"
IG = "https://instagram.com/sportiapicks"
e = html.escape
DGOJ = ["La ludopatía es un riesgo del juego",
        "La probabilidad de ser un jugador que pierde dinero es del 75 %",
        "Las pérdidas del total de jugadores superan en 4 veces sus ganancias"]
LOGO = {"LaLiga": "esp.1", "Premier League": "eng.1", "Serie A": "ita.1", "Bundesliga": "ger.1", "Ligue 1": "fra.1",
        "Champions League": "uefa.champions", "Europa League": "uefa.europa", "Copa del Rey": "esp.copa_del_rey",
        "Conference League": "uefa.europa.conf", "EFL Cup": "eng.league_cup", "FA Cup": "eng.fa", "Coppa Italia": "ita.coppa_italia",
        "LaLiga 2": "esp.2", "Championship": "eng.2", "League One": "eng.3", "Serie B": "ita.2", "2. Bundesliga": "ger.2", "Ligue 2": "fra.2", "DFB Pokal": "ger.dfb_pokal", "Coupe de France": "fra.coupe_de_france", "Liga Portugal": "por.1", "Eredivisie": "ned.1"}
HOME_COMPS = contenido.COMPETICIONES  # las que tienen logo; el sistema analiza 38
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def fnum(x, d=2, sign=False):
    s = f"{abs(x):.{d}f}".replace(".", ",")
    return (("+" if x >= 0 else "−") + s) if sign else s


def fecha_larga(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


# ---------------- datos ----------------
def load():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "historial.csv"), encoding="utf-8")))
    for r in rows:
        r["cuota_f"] = float(r["cuota"] or 0)
        r["stake_f"] = float(r["stake"] or 0)
        r["u"] = float(r["unidades"]) if r.get("unidades") else 0.0
        r["txt"] = r.get("pick_txt") or r["pick"]
    rows.sort(key=lambda r: (r["fecha"], r.get("hora") or ""), reverse=True)
    done = [r for r in rows if r["estado"] in ("acierto", "fallo")]
    staked = sum(r["stake_f"] for r in done)
    units = sum(r["u"] for r in done)
    stats = {"picks": len(done), "aciertos": sum(r["estado"] == "acierto" for r in done),
             "units": units, "staked": staked, "yield": (units / staked * 100) if staked else 0,
             "cuota_media": (sum(r["cuota_f"] for r in done) / len(done)) if done else 0,
             "pendientes": [r for r in rows if r["estado"] in ("", "pendiente")]}
    stats["acierto_pct"] = stats["aciertos"] / stats["picks"] * 100 if stats["picks"] else 0
    # evolución acumulada por día
    days = sorted({r["fecha"] for r in done})
    acc, curve = 0.0, []
    for d in days:
        acc += sum(r["u"] for r in done if r["fecha"] == d)
        curve.append((d, acc))
    stats["curve"] = curve
    return rows, done, stats


# ---------------- plantilla ----------------
CSS = """
:root{--navy:#030529;--navy2:#0B0F45;--lime:#B1FB18;--pink:#FF2E93;--lav:#A9B1E6;--red:#FF4D5E;--white:#fff}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Inter,system-ui,sans-serif;background:var(--navy);color:var(--white);line-height:1.6;padding-bottom:64px}
a{color:var(--lime);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
header{position:sticky;top:0;z-index:20;background:rgba(3,5,41,.94);backdrop-filter:blur(8px);border-bottom:1px solid #1c2160}
.nav{display:flex;align-items:center;justify-content:space-between;height:68px;gap:16px}
.brand{display:flex;align-items:center;gap:10px;font-family:'Archivo Black';letter-spacing:1.5px;font-size:20px;color:#fff}
.brand img{width:36px;height:36px}
.menu{display:flex;gap:22px;align-items:center}.menu a,.menu summary{color:#dfe3ff;font-weight:600;font-size:15px;cursor:pointer}
.menu a[aria-current],.menu .on>summary{color:var(--lime)}
.dd{position:relative}.dd summary{list-style:none}.dd summary::-webkit-details-marker{display:none}.dd summary::after{content:" ▾";font-size:12px}
.dd .sub{position:absolute;top:34px;left:-14px;min-width:230px;background:var(--navy2);border:2px solid #232a7a;border-radius:14px;padding:8px;display:flex;flex-direction:column}
.dd .sub a{padding:8px 10px;border-radius:8px}.dd .sub a:hover{background:#151a5c;text-decoration:none}
.burger{display:none;background:none;border:2px solid #232a7a;color:#fff;border-radius:10px;padding:6px 10px;font-size:20px;cursor:pointer}
.crumbs{font-size:14px;color:var(--lav);padding-top:22px}.crumbs ol{list-style:none;display:flex;flex-wrap:wrap;gap:6px}
.crumbs li+li::before{content:"›";margin-right:6px;color:#5a63a8}.crumbs a{color:var(--lav)}.crumbs [aria-current]{color:#fff}
.btn{display:inline-block;background:var(--lime);color:var(--navy);font-weight:800;padding:12px 20px;border-radius:12px;border:3px solid var(--navy);box-shadow:5px 5px 0 var(--pink)}
.btn:hover{text-decoration:none;transform:translate(-1px,-1px)}
h1,h2,h3{font-family:'Archivo Black';text-transform:uppercase;line-height:1.05}
h1{font-size:clamp(34px,6vw,64px)}h2{font-size:clamp(24px,3.4vw,36px);margin:56px 0 18px}h3{font-size:20px}
.hero{padding:64px 0 32px;background:radial-gradient(circle at 80% 10%,rgba(108,43,255,.45),transparent 55%)}
.hero p{font-size:19px;color:#dfe3ff;max-width:640px;margin:18px 0 26px}
.accent{color:var(--lime)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px;margin-top:22px}
.kpi{background:var(--navy2);border:2px solid #232a7a;border-radius:16px;padding:18px}
.kpi .l{color:var(--lav);font-size:14px}.kpi .v{font-family:'Archivo Black';font-size:30px;margin-top:4px}
.pos{color:var(--lime)}.neg{color:var(--red)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.card{background:var(--navy2);border:2px solid #232a7a;border-radius:18px;padding:20px}
.card .comp{display:flex;align-items:center;gap:8px;color:var(--lav);font-size:14px}
.card .comp img{width:22px;height:22px;object-fit:contain;background:#fff;border-radius:6px;padding:2px}
.card .m{font-weight:800;font-size:18px;margin:8px 0}.card .p{font-family:'Archivo Black';color:var(--lime);font-size:18px}
.card .meta{display:flex;justify-content:space-between;margin-top:12px;color:#dfe3ff;font-size:15px}
table{width:100%;border-collapse:collapse;font-size:15px}
th{text-align:left;color:var(--lav);font-weight:600;padding:10px 8px;border-bottom:2px solid #232a7a;position:sticky;top:68px;background:var(--navy)}
td{padding:10px 8px;border-bottom:1px solid #1c2160;vertical-align:top}
.tag{display:inline-block;padding:2px 10px;border-radius:999px;font-weight:800;font-size:13px}
.tag.ok{background:rgba(177,251,24,.15);color:var(--lime)}.tag.ko{background:rgba(255,77,94,.15);color:var(--red)}.tag.pe{background:#232a7a;color:#dfe3ff}
.filters{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0 16px}
.filters button{background:var(--navy2);color:#fff;border:2px solid #232a7a;border-radius:999px;padding:8px 14px;font-weight:700;cursor:pointer}
.filters button.on{background:var(--lime);color:var(--navy);border-color:var(--lime)}
.prose{max-width:760px}.prose p,.prose li{color:#dfe3ff;font-size:17px;margin:10px 0}.prose ul{padding-left:22px}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}
.step{background:var(--navy2);border-left:6px solid var(--lime);border-radius:14px;padding:20px}
.step .n{font-family:'Archivo Black';color:var(--lime);font-size:38px}
.comps{display:flex;gap:8px;flex-wrap:wrap;margin-top:22px}
.comps img{width:40px;height:40px;object-fit:contain;background:#fff;border-radius:10px;padding:4px}
.complist{list-style:none;display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px;padding:0!important;margin:16px 0}
.complist li{display:flex;align-items:center;gap:10px;background:var(--navy2);border:2px solid #232a7a;border-radius:12px;padding:8px 12px;margin:0!important;font-size:15px!important}
.complist img{width:28px;height:28px;object-fit:contain;background:#fff;border-radius:6px;padding:2px}
.byline{color:var(--lav);font-size:14px;margin:10px 0 0}.byline a{color:var(--lav);text-decoration:underline}
.box{background:var(--navy2);border:2px solid #232a7a;border-left:6px solid var(--lime);border-radius:14px;padding:18px 20px;margin:22px 0}
.box.warn{border-left-color:var(--pink)}.box p{margin:6px 0}
.tbl{margin:18px 0}.tbl th{position:static}
.faq h3{font-family:Inter,sans-serif;text-transform:none;font-size:18px;margin-top:22px}
.chart{background:var(--navy2);border:2px solid #232a7a;border-radius:18px;padding:16px}
footer{margin-top:72px;border-top:1px solid #1c2160;padding:36px 0;color:var(--lav);font-size:14px}
footer .cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:20px}
footer a{color:#dfe3ff}
.rg{display:flex;align-items:center;gap:12px;margin-top:20px;flex-wrap:wrap}
.b18{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;border:3px solid #fff;font-weight:900}
/* Banda DGOJ fija (mín. 15 % no aplica a web; aviso permanente visible) */
.dgoj{position:fixed;left:0;right:0;bottom:0;z-index:30;background:#fff;color:#000;border-top:3px solid #000;font-family:Helvetica,Arial,sans-serif;font-weight:700;font-size:14px;text-align:center;padding:10px 12px}
.dgoj a{color:#000;text-decoration:underline}
/* Pop-up de edad y aviso (DGOJ) */
#gate{position:fixed;inset:0;z-index:100;background:rgba(0,0,0,.82);display:none;align-items:center;justify-content:center;padding:20px}
#gate .box{background:#fff;color:#000;border:4px solid #000;max-width:520px;width:100%;min-height:22vh;padding:28px;text-align:center;font-family:Helvetica,Arial,sans-serif}
#gate .box h2{font-family:Helvetica,Arial,sans-serif;text-transform:none;font-size:24px;margin:0 0 12px;color:#000}
#gate .box p{font-weight:700;margin:10px 0}
#gate button{font:700 16px Helvetica,Arial,sans-serif;padding:12px 22px;margin:8px;border:3px solid #000;cursor:pointer}
#gate .yes{background:#000;color:#fff}#gate .no{background:#fff;color:#000}
@media(max-width:860px){.burger{display:block}.menu{display:none;position:absolute;top:68px;left:0;right:0;background:var(--navy);border-bottom:2px solid #232a7a;flex-direction:column;align-items:flex-start;padding:14px 20px;gap:12px}
.menu.open{display:flex}.dd .sub{position:static;border:0;padding:4px 0 0 12px;min-width:0}.nav .btn{padding:8px 12px;font-size:14px;white-space:nowrap;box-shadow:3px 3px 0 var(--pink);margin-left:auto}.burger{order:3}}
@media(max-width:760px){th:nth-child(2),td:nth-child(2){display:none}}
"""

GATE_JS = """
<script>
(function(){
 var msgs=%s, m=msgs[Math.floor(Math.random()*msgs.length)];
 try{ if(sessionStorage.getItem('sp_seen')==='1') return; sessionStorage.setItem('sp_seen','1'); }catch(e){}
 try{ if(localStorage.getItem('sp_age_ok')==='1'){ showRisk(); return; } }catch(e){}
 var g=document.getElementById('gate');
 g.querySelector('.risk').textContent=m; g.style.display='flex';
 g.querySelector('.yes').onclick=function(){ try{localStorage.setItem('sp_age_ok','1');}catch(e){} g.style.display='none'; };
 g.querySelector('.no').onclick=function(){ location.href='https://www.juegoseguro.es'; };
 function showRisk(){ var r=document.getElementById('gate'); r.querySelector('.risk').textContent=m;
   r.querySelector('h2').textContent='Aviso de juego seguro'; r.querySelector('.ask').style.display='none';
   r.querySelector('.no').style.display='none'; r.querySelector('.yes').textContent='Entendido';
   r.style.display='flex'; var t=setTimeout(function(){r.style.display='none'},5000);
   r.querySelector('.yes').onclick=function(){clearTimeout(t);r.style.display='none'}; }
})();
</script>"""


# ---------------- menú, migas y schema ----------------
# Menú según la arquitectura: silo de apuestas (Pronósticos, Casas, Guías), silo de casino y marca (Histórico, Método).
MENU = [("Pronósticos", "/pronosticos/", [("Pronósticos de hoy", "/pronosticos/"), ("LaLiga", "/pronosticos/laliga/"),
                                          ("Premier League", "/pronosticos/premier-league/"), ("Champions League", "/pronosticos/champions-league/"), ("Estadísticas de equipos", "/equipos/")]),
        ("Casas de apuestas", "/casas-de-apuestas/", [("Comparativa de casas", "/casas-de-apuestas/"), ("Winamax", "/casas-de-apuestas/winamax/"),
                                                      ("Codere", "/casas-de-apuestas/codere/"), ("bwin", "/casas-de-apuestas/bwin/")]),
        ("Guías", "/guias/", []),
        ("Casino", "/casino/", [("Casinos online en España", "/casino/")]),
        ("Histórico", "/historico/", []),
        ("Método", "/metodo/", [])]

MENU_JS = """<script>
(function(){var b=document.querySelector('.burger'),m=document.getElementById('menu');
b.addEventListener('click',function(){var o=m.classList.toggle('open');b.setAttribute('aria-expanded',o)});
document.addEventListener('click',function(ev){document.querySelectorAll('.dd[open]').forEach(function(d){if(!d.contains(ev.target))d.removeAttribute('open')})});})();
</script>"""

ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": "Sportia Picks", "url": SITE + "/",
       "logo": SITE + "/assets/img/mark.png", "sameAs": [TG, IG]}
AUTHOR = {"@type": "Person", "@id": SITE + "/autor/alejandro-ruiz/#person", "name": "Alejandro Ruiz",
          "url": SITE + "/autor/alejandro-ruiz/", "worksFor": {"@id": SITE + "/#org"}}
# Referencia al autor dentro de Article/Review: Google pide @type y name aunque haya @id.
AUTHOR_REF = {k: AUTHOR[k] for k in ("@type", "@id", "name", "url")}


# Bio confirmada por Alejandro (21-12-2026). Sin la frase de exjugador de fútbol.
AUTHOR_BIO = ("Lleva desde 2019 en el sector del juego online, en operador y en afiliación, "
              "especializado en contenido y SEO para el mercado español.")


def byline():
    return (f'<p class="byline">Por <a href="/autor/alejandro-ruiz/">Alejandro Ruiz</a> · '
            f'Actualizado el {fecha_larga(dt.date.today().isoformat())}</p>')


def webpage(url, name):
    return {"@type": "WebPage", "@id": f"{SITE}/{url}#webpage", "url": f"{SITE}/{url}", "name": name,
            "inLanguage": "es-ES", "isPartOf": {"@id": SITE + "/#website"}, "author": AUTHOR_REF,
            "publisher": {"@id": SITE + "/#org"}, "dateModified": dt.date.today().isoformat()}


def url_of(path):
    return "/" + path.replace("index.html", "")


def menu(path):
    here = url_of(path)
    out = []
    for name, href, sub in MENU:
        on = here.startswith(href)
        cur = ' aria-current="page"' if here == href else ""
        if sub and len(sub) > 1:
            links = "".join(f'<a href="{h}"' + (' aria-current="page"' if here == h else "") + f'>{e(n)}</a>' for n, h in sub)
            out.append(f'<details class="dd{" on" if on else ""}"><summary>{e(name)}</summary><div class="sub">{links}</div></details>')
        else:
            out.append(f'<a href="{href}"{cur}>{e(name)}</a>')
    return '<nav class="menu" id="menu" aria-label="Menú principal">' + "".join(out) + "</nav>"


def breadcrumbs(crumbs):
    if not crumbs:
        return ""
    items = [("Inicio", "/")] + crumbs
    li = []
    for i, (n, h) in enumerate(items):
        li.append(f'<li aria-current="page">{e(n)}</li>' if i == len(items) - 1 else f'<li><a href="{h}">{e(n)}</a></li>')
    return f'<nav class="crumbs wrap" aria-label="Migas de pan"><ol>{"".join(li)}</ol></nav>'


def jsonld(path, crumbs, extra):
    graph = [ORG]
    if path == "index.html":
        graph.append({"@type": "WebSite", "@id": SITE + "/#website", "name": "Sportia Picks", "url": SITE + "/",
                      "inLanguage": "es-ES", "publisher": {"@id": SITE + "/#org"}})
    if crumbs:
        items = [("Inicio", "/")] + crumbs
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + h} for i, (n, h) in enumerate(items)]})
    graph += extra or []
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    return '<script type="application/ld+json">' + data.replace("</", "<\\/") + "</script>"


def page(path, title, desc, body, canonical=None, crumbs=None, schema=None):
    """crumbs: [(nombre, ruta)] sin «Inicio»; el último es la página actual.
    schema: lista de objetos JSON-LD extra (Person, Article…)."""
    msg = DGOJ[zlib.crc32(path.encode()) % len(DGOJ)]
    pre = "/"
    doc = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/{canonical if canonical is not None else path.replace('index.html', '')}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/assets/img/mark.png"><meta name="theme-color" content="#030529">
<link rel="icon" href="{pre}assets/img/mark.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
<style>{CSS}</style>
{jsonld(path, crumbs, schema)}</head><body>
<header><div class="wrap nav"><a class="brand" href="/"><img src="{pre}assets/img/mark.png" alt="">SPORTIA</a>
{menu(path)}
<button class="burger" aria-label="Abrir menú" aria-expanded="false" aria-controls="menu">☰</button>
<a class="btn" href="{TG}" target="_blank" rel="noopener">Telegram gratis</a></div></header>
<main>{breadcrumbs(crumbs)}{body}</main>
<footer><div class="wrap"><div class="cols">
<div><div class="brand"><img src="{pre}assets/img/mark.png" alt="">SPORTIA</div><p style="margin-top:10px">Pronósticos de fútbol basados en datos: los últimos 11 partidos de cada equipo en su escenario, la forma de los últimos 6 y las medias de la temporada.</p></div>
<div><b>Secciones</b><br><a href="/pronosticos/">Pronósticos de hoy</a><br><a href="/historico/">Histórico de resultados</a><br><a href="/metodo/">El método Sportia</a><br><a href="/guias/">Guías de apuestas</a><br><a href="/equipos/">Estadísticas de equipos</a><br><a href="/casino/">Casino online</a><br><a href="/telegram/">Canal de Telegram</a><br><a href="/sobre-sportia/">Sobre Sportia</a><br><a href="/autor/alejandro-ruiz/">Alejandro Ruiz, editor</a></div>
<div><b>Legal</b><br><a href="/juego-responsable/">Juego responsable</a><br><a href="/aviso-legal/">Aviso legal</a><br><a href="/privacidad/">Privacidad y cookies</a></div>
<div><b>Síguenos</b><br><a href="{TG}">Telegram</a><br><a href="{IG}">Instagram</a></div></div>
<div class="rg"><span class="b18">+18</span><span>Contenido informativo para mayores de 18 años. Las apuestas conllevan riesgo de pérdida. Juega solo en operadores con licencia en España. Ayuda: <a href="https://www.juegoseguro.es">juegoseguro.es</a> · <a href="https://www.ordenacionjuego.es">ordenacionjuego.es</a></span></div>
<p style="margin-top:14px">© {dt.date.today().year} Sportia Picks.</p></div></footer>
<div class="dgoj">Solo para mayores de 18 años · {msg} · <a href="https://www.juegoseguro.es">www.juegoseguro.es</a></div>
<div id="gate" role="dialog" aria-modal="true"><div class="box"><h2>Solo para mayores de 18 años</h2>
<p class="risk"></p><p class="ask">¿Eres mayor de 18 años?</p>
<button class="yes">Sí, soy mayor de 18</button><button class="no">No</button>
<p style="font-size:13px;margin-top:14px">Solo para mayores de 18 años · <a href="https://www.juegoseguro.es" style="color:#000">www.juegoseguro.es</a></p></div></div>
{GATE_JS % json.dumps(DGOJ, ensure_ascii=False)}
{MENU_JS}
</body></html>"""
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)


def comp_logo(c, pre):
    k = LOGO.get(c)
    return f'<img src="{pre}assets/img/lg/{k}.png" alt="{e(c)}">' if k else ""


def pick_cards(rows, pre, limit=None):
    out = []
    for r in rows[:limit] if limit else rows:
        st = {"acierto": '<span class="tag ok">✓ Acierto</span>', "fallo": '<span class="tag ko">✗ Fallo</span>', "nulo": '<span class="tag pe">Nulo</span>'}.get(r["estado"], '<span class="tag pe">Pendiente</span>')
        u = f' · <b class="{"pos" if r["u"] >= 0 else "neg"}">{fnum(r["u"], sign=True)} u</b>' if r["estado"] in ("acierto", "fallo") else ""
        out.append(f"""<div class="card"><div class="comp">{comp_logo(r['competicion'], pre)}{e(r['competicion'])} · {r['fecha'][8:]}/{r['fecha'][5:7]} {e(r.get('hora') or '')}</div>
<div class="m">{e(r['partido'])}{(' · ' + e(r['marcador'])) if r.get('marcador') else ''}</div><div class="p">{e(r['txt'])}</div>
<div class="meta"><span>Cuota {fnum(r['cuota_f'])} · Stake {int(r['stake_f'])}/10</span><span>{st}{u}</span></div></div>""")
    return '<div class="cards">' + "".join(out) + "</div>"


def kpis(s):
    return f"""<div class="kpis">
<div class="kpi"><div class="l">Beneficio acumulado</div><div class="v {'pos' if s['units'] >= 0 else 'neg'}">{fnum(s['units'], sign=True)} u</div></div>
<div class="kpi"><div class="l">Yield</div><div class="v {'pos' if s['yield'] >= 0 else 'neg'}">{fnum(s['yield'], 1, True)} %</div></div>
<div class="kpi"><div class="l">Acierto</div><div class="v">{fnum(s['acierto_pct'], 1)} %</div></div>
<div class="kpi"><div class="l">Picks resueltos</div><div class="v">{s['picks']}</div></div>
<div class="kpi"><div class="l">Cuota media</div><div class="v">{fnum(s['cuota_media'])}</div></div></div>"""


def chart(curve):
    if len(curve) < 2:
        return ""
    W, H, P = 1000, 260, 30
    ys = [c[1] for c in curve] + [0]
    lo, hi = min(ys), max(ys)
    sx = lambda i: P + i * (W - 2 * P) / (len(curve) - 1)
    sy = lambda v: H - P - (v - lo) * (H - 2 * P) / ((hi - lo) or 1)
    pts = " ".join(f"{sx(i):.1f},{sy(v):.1f}" for i, (_, v) in enumerate(curve))
    lab = "".join(f'<text x="{sx(i):.0f}" y="{H - 6}" fill="#A9B1E6" font-size="13" text-anchor="middle">{d[8:]}/{d[5:7]}</text>' for i, (d, _) in enumerate(curve))
    return f"""<div class="chart"><svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Evolución del beneficio en unidades">
<line x1="{P}" x2="{W - P}" y1="{sy(0):.1f}" y2="{sy(0):.1f}" stroke="#232a7a" stroke-dasharray="4 4"/>
<polyline points="{pts}" fill="none" stroke="#B1FB18" stroke-width="4" stroke-linejoin="round"/>{lab}
<text x="{W - P}" y="{sy(curve[-1][1]) - 10:.0f}" fill="#B1FB18" font-size="18" font-weight="800" text-anchor="end">{fnum(curve[-1][1], sign=True)} u</text></svg></div>"""


# ---------------- páginas ----------------
def build():
    rows, done, s = load()
    HUB_URL = {h["comp"]: f"/pronosticos/{h['slug']}/" for h in HUBS}
    comps = "".join((f'<a href="{HUB_URL[k]}" title="Pronósticos {k}">' if k in HUB_URL else "") + f'<img src="/assets/img/lg/{LOGO[k]}.png" alt="{k}" title="{k}">' + ("</a>" if k in HUB_URL else "") for k in HOME_COMPS)
    hoy = s["pendientes"]
    page("index.html", "Sportia Picks · Pronósticos de fútbol con datos",
         "Pronósticos de fútbol con datos: los últimos 11 partidos de cada equipo en su escenario, la forma reciente y las medias. Histórico público con aciertos y fallos.",
         f"""<section class="hero"><div class="wrap"><h1>Pronósticos de fútbol<br><span class="accent">con datos</span>, no con el corazón</h1>
<p>Analizamos los <b>últimos 11 partidos</b> de cada equipo en su escenario, la forma de los últimos 6 y las medias de la temporada. Y lo publicamos todo: aciertos y fallos.</p>
<a class="btn" href="{TG}" target="_blank" rel="noopener">Recibe los picks gratis en Telegram</a>
<div class="comps">{comps}</div>
<p style="font-size:15px;color:#A9B1E6;margin:12px 0 0">Y así hasta {contenido.N_COMPETICIONES} competiciones: ligas, copas y torneos europeos. <a href="/pronosticos/">Ver todas</a>.</p>{kpis(s)}</div></section>
<div class="wrap"><h2>Pronósticos <span class="accent">en juego</span></h2>
{pick_cards(hoy, '/') if hoy else '<p>Hoy todavía no hay pronósticos publicados. Llegan cada día al <a href="' + TG + '">canal de Telegram</a>.</p>'}
<h2>Últimos <span class="accent">resultados</span></h2>{pick_cards(done, '/', 9)}
<p style="margin-top:18px"><a class="btn" href="/historico/">Ver el histórico completo</a></p>
<p style="margin-top:26px"><a href="/metodo/">Cómo funciona el método Sportia</a> · <a href="/telegram/">Qué recibes en el canal de Telegram</a></p>
<h2>El método <span class="accent">Sportia</span></h2>
<div class="steps"><div class="step"><div class="n">01</div><h3>Los últimos 11</h3><p>Cada equipo en su escenario: el local en casa y el visitante fuera. Los dos tienen que cumplir el pick en al menos 7 de 11.</p></div>
<div class="step"><div class="n">02</div><h3>La forma</h3><p>Los últimos 6 partidos confirman que la tendencia sigue viva: al menos 4 de 6.</p></div>
<div class="step"><div class="n">03</div><h3>Las medias</h3><p>Temporada entera y últimos 6. El rival tiene que acompañar: si el pick es «marca», el otro encaja al menos 1 gol de media.</p></div>
<div class="step"><div class="n">04</div><h3>Sin ventaja, no hay pick</h3><p>Los datos tienen que ver el pick al menos 5 puntos más probable que la cuota. Si no, el partido no se toca.</p></div></div></div></div>""", canonical="")

    trs = "".join(f"""<tr data-e="{r['estado'] or 'pendiente'}"><td>{r['fecha'][8:]}/{r['fecha'][5:7]}/{r['fecha'][2:4]}</td><td>{comp_logo(r['competicion'], '/').replace('<img', '<img style="width:20px;height:20px;background:#fff;border-radius:5px;padding:2px;vertical-align:middle;margin-right:6px"')}{e(r['competicion'])}</td>
<td><b>{e(r['partido'])}</b>{('<br><span style="color:#A9B1E6">' + e(r['marcador']) + '</span>') if r.get('marcador') else ''}</td><td>{e(r['txt'])}</td><td>{fnum(r['cuota_f'])}</td><td>{int(r['stake_f'])}</td>
<td>{ {'acierto': '<span class="tag ok">Acierto</span>', 'fallo': '<span class="tag ko">Fallo</span>', 'nulo': '<span class="tag pe">Nulo</span>'}.get(r['estado'], '<span class="tag pe">Pendiente</span>') }</td>
<td class="{'pos' if r['u'] >= 0 else 'neg'}">{fnum(r['u'], sign=True) if r['estado'] in ('acierto', 'fallo') else '—'}</td></tr>""" for r in rows)
    # ---------- Histórico ----------
    by_comp = {}
    for r in done:
        c = by_comp.setdefault(r["competicion"], {"n": 0, "ok": 0, "u": 0.0, "st": 0.0})
        c["n"] += 1; c["ok"] += r["estado"] == "acierto"; c["u"] += r["u"]; c["st"] += r["stake_f"]
    comp_rows = "".join(f"""<tr><td>{e(k)}</td><td>{v['n']}</td><td>{v['ok']} de {v['n']}</td><td class="{'pos' if v['u'] >= 0 else 'neg'}">{fnum(v['u'], sign=True)} u</td><td>{fnum(v['u'] / v['st'] * 100 if v['st'] else 0, 1, True)} %</td></tr>"""
                        for k, v in sorted(by_comp.items(), key=lambda kv: (-kv[1]['n'], kv[0])))
    desde = fecha_larga(min(r["fecha"] for r in done)) if done else ""
    hist_html, hist_faq = contenido.historico_extra(done, s, fnum, e, fecha_larga)
    page("historico/index.html", "Histórico de pronósticos: aciertos y fallos | Sportia",
         f"Histórico de pronósticos de Sportia: {s['picks']} picks resueltos, {fnum(s['units'], sign=True)} u y yield del {fnum(s['yield'], 1, True)} %. Cada pick con cuota, stake y resultado, sin borrar fallos.",
         f"""<div class="wrap"><h1 style="margin-top:20px">Histórico <span class="accent">de pronósticos</span></h1>
{byline()}
<p style="color:#dfe3ff;max-width:760px;margin-top:14px">En el histórico de pronósticos de Sportia van <b>{s['picks']} picks resueltos desde el {desde}: {s['aciertos']} aciertos y {s['picks'] - s['aciertos']} fallos</b>. Cada uno con su cuota, su stake y las unidades que ganó o perdió, sin borrar ninguno.</p>
{kpis(s)}<h2>Evolución del beneficio</h2>{chart(s['curve'])}
<h2>Rendimiento por competición</h2>
<div style="overflow-x:auto" class="tbl"><table><thead><tr><th>Competición</th><th>Picks</th><th>Aciertos</th><th>Unidades</th><th>Yield</th></tr></thead><tbody>{comp_rows}</tbody></table></div>
<p style="color:#dfe3ff;max-width:760px">Con tan pocos picks por competición, una tabla así cambia mucho con cada resultado. La miramos de verdad a partir de unos 50 picks.</p>
{hist_html}
<h2>Todos los picks</h2><div class="filters"><button class="on" data-f="all">Todos</button><button data-f="acierto">Aciertos</button><button data-f="fallo">Fallos</button><button data-f="pendiente">Pendientes</button></div>
<div style="overflow-x:auto"><table id="picks"><thead><tr><th>Fecha</th><th>Competición</th><th>Partido</th><th>Pick</th><th>Cuota</th><th>Stake</th><th>Estado</th><th>Unidades</th></tr></thead><tbody>{trs}</tbody></table></div>
<div class="prose"><h2>Cómo contamos cada pick</h2>
<p>Las cuentas son en unidades: <b>1 u = 100 €</b>. Si el pick acierta, suma stake × (cuota − 1); si falla, resta el stake entero. Un stake 3/10 a cuota 1,88 que acierta suma <b>+2,64 u</b>; si falla, <b>−3,00 u</b>.</p>
<p>La cuota es la de <b>Winamax</b> en el momento de publicar el pick, o la de Codere o bwin si Winamax no tiene ese mercado. Solo entra en el histórico lo que se publica en el <a href="/telegram/">canal de Telegram</a>, y el resultado se marca cuando acaba el partido.</p>
<p>Los criterios para elegir cada pick están en <a href="/metodo/">el método Sportia</a>. Cuando los datos fallan, no nos escondemos: el fallo se apunta aquí igual que un acierto.</p>
{contenido._faq_html(hist_faq, e) if hist_faq else ''}</div></div>
<script>document.querySelectorAll('.filters button').forEach(function(b){{b.onclick=function(){{document.querySelectorAll('.filters button').forEach(function(x){{x.classList.remove('on')}});b.classList.add('on');var f=b.dataset.f;document.querySelectorAll('#picks tbody tr').forEach(function(t){{t.style.display=(f==='all'||t.dataset.e===f)?'':'none'}})}}}})</script>""",
         crumbs=[("Histórico", "/historico/")], schema=[webpage("historico/", "Histórico de pronósticos")] + ([contenido.faq_schema(hist_faq)] if hist_faq else []))

    # ---------- Método ----------
    page("metodo/index.html", "Método Sportia: cómo analizamos cada partido",
         "El método Sportia: últimos 11 partidos de cada equipo en su escenario (7 de 11), forma de los últimos 6 (4 de 6), medias y 5 puntos de ventaja sobre la cuota.",
         f"""<div class="wrap prose"><h1 style="margin-top:20px">El método <span class="accent">Sportia</span></h1>
{byline()}
<p>El método Sportia publica un pick solo si <b>los dos equipos lo respaldan en al menos 7 de sus últimos 11 partidos</b> en su escenario y en 4 de sus últimos 6, y si los datos lo ven al menos 5 puntos más probable que la cuota. Si falta uno de los cuatro filtros, no hay pick.</p>
<div style="overflow-x:auto" class="tbl"><table><thead><tr><th>Filtro</th><th>Qué miramos</th><th>Mínimo para publicar</th></tr></thead><tbody>
<tr><td><b>1. Los últimos 11</b></td><td>Local en casa, visitante fuera</td><td>7 de 11 en los dos equipos</td></tr>
<tr><td><b>2. La forma</b></td><td>Últimos 6 partidos de cada equipo</td><td>4 de 6 en los dos equipos</td></tr>
<tr><td><b>3. Las medias</b></td><td>Temporada entera y últimos 6</td><td>El rival acompaña al pick</td></tr>
<tr><td><b>4. La ventaja</b></td><td>Probabilidad de los datos frente a la de la cuota</td><td>5 puntos o más</td></tr></tbody></table></div>

<h2>Los últimos 11, cada uno en su escenario</h2>
<p>Miramos los <b>últimos 11 partidos del local en su estadio y los 11 del visitante fuera</b>. Un equipo que gana 8 de 11 en casa puede ganar 2 de 11 a domicilio, y mezclarlo todo esconde justo lo que importa.</p>
<p>Los dos equipos tienen que cumplir el pick en al menos 7 de esos 11. Si el pick es «más de 2,5 goles», hacen falta 7 partidos con 3 goles o más en casa del local y otros 7 fuera del visitante.</p>

<h2>La forma: 4 de los últimos 6</h2>
<p>Los últimos 6 dicen si la tendencia sigue viva. Un 8 de 11 que viene de 1 de 6 es un equipo que ya ha cambiado: entrenador nuevo, lesiones o calendario. Pedimos al menos 4 de 6 a cada equipo.</p>

<h2>Las medias: el rival tiene que acompañar</h2>
<p>Comparamos las medias de goles, córners y tarjetas de la temporada entera y de los últimos 6. No basta con que un equipo marque mucho: si el pick es «marca el local», el visitante tiene que encajar <b>al menos 1 gol por partido de media</b>.</p>

<h2>Sin 5 puntos de ventaja, no hay pick</h2>
<p>Pasamos la cuota a probabilidad: una cuota de 1,80 equivale a un 55,6 %. Si los datos le dan al pick un 61 %, hay <b>5,4 puntos de ventaja</b> y se publica. Con un 58 %, no.</p>
<p>Por eso hay días con muchos picks, con pocos o con ninguno. No hay un número fijo: como mucho dos por partido y de mercados distintos.</p>

<h2>Cuotas, stake y unidades</h2>
<p>Usamos siempre la cuota de <b>Winamax</b>; si no tiene el mercado, la de Codere o bwin. Publicamos picks entre <b>1,40 y 2,20</b>: por debajo de 1,35 no sale nada salvo excepción, porque un solo fallo borra varios aciertos.</p>
<p>El stake va de <b>2/10 a 4/10</b> según la probabilidad que ven los datos, y 1 u = 100 €. Tras un fallo no se sube el stake para recuperar: el siguiente pick lleva el que le toca por sus datos.</p>
<div class="box warn"><p><b>Ojo:</b> el método filtra partidos, no garantiza resultados. Hay picks que cumplen los cuatro filtros y fallan, y salen en el <a href="/historico/">histórico</a> igual que los aciertos.</p></div>

<h2>De dónde salen los datos</h2>
<p>Los partidos de las dos últimas temporadas salen de football-data.co.uk, y los resultados, córners y tarjetas, de ESPN. Cada día revisamos las 15 competiciones con más partidos de una lista de 38, también las secundarias, que es donde la cuota suele tardar más en ajustarse.</p>
<p>Esto no es opinión. Es estadística. Los picks llegan cada día al <a href="/telegram/">canal de Telegram de Sportia</a> y se apuntan en el <a href="/historico/">histórico de pronósticos</a>.</p></div>""",
         crumbs=[("Método", "/metodo/")], schema=[webpage("metodo/", "El método Sportia")])

    # ---------- Telegram ----------
    tg_faq = [("¿El canal de Telegram es gratis?", "Sí. Los picks, los resultados y el balance se publican gratis en el canal."),
              ("¿Cuántos picks hay al día?", "No hay un número fijo: se publican todos los que pasan los filtros del método, con un máximo de dos por partido. Los fines de semana salen más y entre semana, menos. Si ningún partido los pasa, ese día no hay pick."),
              ("¿Qué cuota se publica?", "La de Winamax en el momento de publicar; si no tiene el mercado, la de Codere o bwin."),
              ("¿Se borran los fallos?", "No. Cada resultado se publica en respuesta a su pick y se apunta en el histórico de la web.")]
    tg_html, tg_faq_extra = contenido.telegram_extra(done, s, fnum, e)
    tg_faq += tg_faq_extra
    page("telegram/index.html", "Canal de Telegram de pronósticos gratis | Sportia",
         f"Canal de Telegram de pronósticos gratis: picks diarios con datos, resultados de cada pick y balance. {s['picks']} picks resueltos y {fnum(s['units'], sign=True)} u en el histórico.",
         f"""<div class="wrap prose"><h1 style="margin-top:20px">Canal de Telegram de <span class="accent">pronósticos gratis</span></h1>
{byline()}
<p>El canal de Telegram de Sportia publica <b>gratis los pronósticos de fútbol del día</b>, con su cuota y su stake, y el resultado de cada uno en cuanto acaba el partido. Llevamos {s['picks']} picks resueltos y <b class="{'pos' if s['units'] >= 0 else 'neg'}">{fnum(s['units'], sign=True)} u</b>.</p>
<p><a class="btn" href="{TG}" target="_blank" rel="noopener">Entrar en t.me/sportiapicks</a></p>
<h2>Qué llega al canal cada día</h2>
<div style="overflow-x:auto" class="tbl"><table><thead><tr><th>Cuándo</th><th>Qué</th></tr></thead><tbody>
<tr><td>Por la mañana</td><td>Los buenos días, con el balance del día anterior</td></tr>
<tr><td>12:30 h (hora peninsular)</td><td>Los picks del día: partido, mercado, cuota y stake</td></tr>
<tr><td>Al acabar cada partido</td><td>✅ ACIERTO o ❌ FALLO, con el marcador y las unidades, en respuesta al pick</td></tr></tbody></table></div>
<p>Los picks de la mañana pasan antes por los filtros del <a href="/metodo/">método Sportia</a>: últimos 11, últimos 6, medias y 5 puntos de ventaja sobre la cuota.</p>
<h2>Un pick, tal como sale en el canal</h2>
<p>Cada pick dice el partido, el mercado, la cuota de Winamax y el stake sobre 10. Lo que pasa después también se publica: estos son los últimos resultados.</p>
</div><div class="wrap">{pick_cards(done, '/', 3)}</div><div class="wrap prose">
<p>Todo lo que sale en el canal queda en el <a href="/historico/">histórico de pronósticos</a>, aciertos y fallos.</p>
{tg_html}
<h2>Preguntas frecuentes</h2><div class="faq">{''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in tg_faq)}</div>
<p>Para cualquier otra duda, escribe a <a href="https://t.me/sportia_contacto">@sportia_contacto</a> en Telegram.</p></div>""",
         crumbs=[("Telegram", "/telegram/")],
         schema=[webpage("telegram/", "Canal de Telegram de pronósticos gratis"),
                 {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in tg_faq]}])

    # ---------- Sobre Sportia ----------
    page("sobre-sportia/index.html", "Sobre Sportia Picks: quiénes somos y cómo trabajamos",
         "Sportia Picks es un proyecto independiente de pronósticos de fútbol con datos. El equipo que está detrás, cómo trabajamos, cómo se financia y cómo contactar.",
         f"""<div class="wrap prose"><h1 style="margin-top:20px">Sobre <span class="accent">Sportia Picks</span></h1>
{byline()}
<p>Sportia Picks es un proyecto independiente de pronósticos de fútbol que <b>elige cada pick con datos y publica todos los resultados</b>, aciertos y fallos. Detrás hay un <b>equipo de analistas profesionales</b> que estudia los datos de cada partido y busca errores en las cuotas: partidos en los que la casa paga más de lo que dicen los números. <a href="/autor/alejandro-ruiz/">Alejandro Ruiz</a> es el editor.</p>
<div class="box"><p><b>Los datos no mienten. Nosotros tampoco.</b></p></div>
<h2>Por qué existe</h2>
<p>Hay canales de pronósticos que enseñan los aciertos y borran los fallos. Sportia hace lo contrario: cada pick sale con su cuota y su stake, y su resultado se publica en respuesta al pick y en el <a href="/historico/">histórico</a>.</p>
<h2>Cómo trabajamos</h2>
<p>Un sistema revisa cada mañana los partidos de 15 competiciones y propone los que pasan los filtros del <a href="/metodo/">método</a>. Los analistas del equipo revisan cada propuesta, comparan su probabilidad con la cuota y solo publican lo que aprueban. Si un pick no se publica, no entra en el histórico.</p>
<h2>Dónde estamos</h2>
<p>Los picks se publican en el <a href="/telegram/">canal de Telegram</a>. En <a href="{IG}">Instagram</a> solo hay fútbol y datos, sin cuotas ni apuestas. Esta web reúne el método, el histórico, las guías y las previas.</p>
<h2>Cómo se financia</h2>
<p>Sportia se financiará con enlaces de afiliación a casas de apuestas y casinos con licencia en España. Cuando los haya, irán marcados y la página lo avisará. El pick nunca depende de la casa: si otra paga más, se dice.</p>
<h2>Contacto</h2>
<p>Escríbenos a <a href="https://t.me/sportia_contacto">@sportia_contacto</a> en Telegram.</p>
<p>Sportia es solo para mayores de 18 años. Si el juego deja de ser un entretenimiento, lee nuestra página de <a href="/juego-responsable/">juego responsable</a>.</p></div>""",
         crumbs=[("Sobre Sportia", "/sobre-sportia/")],
         schema=[{"@type": "AboutPage", "@id": SITE + "/sobre-sportia/#webpage", "url": SITE + "/sobre-sportia/", "name": "Sobre Sportia Picks",
                  "about": {"@id": SITE + "/#org"}, "inLanguage": "es-ES"}])

    # ---------- Autor ----------
    page("autor/alejandro-ruiz/index.html", "Alejandro Ruiz, editor de Sportia Picks",
         "Alejandro Ruiz, editor de Sportia Picks. Coordina al equipo de analistas que revisa cada pronóstico y se encarga de que el histórico sea completo y verificable.",
         f"""<div class="wrap prose"><h1 style="margin-top:20px">Alejandro <span class="accent">Ruiz</span></h1>
<p><b>Editor de Sportia Picks.</b> {e(AUTHOR_BIO)}</p>
<h2>Qué hace en Sportia</h2>
<p>Coordina al equipo de analistas de Sportia, que revisa cada pick que propone el sistema y decide cuáles se publican: solo salen los que pasan los cuatro filtros del <a href="/metodo/">método Sportia</a>. También firma las guías y las previas de esta web.</p>
<p>Se encarga de que el <a href="/historico/">histórico de pronósticos</a> esté completo: hoy son {s['picks']} picks resueltos, con {s['aciertos']} aciertos y {s['picks'] - s['aciertos']} fallos.</p>
<h2>Contacto</h2><p><a href="https://t.me/sportia_contacto">@sportia_contacto</a> en Telegram.</p></div>""",
         crumbs=[("Sobre Sportia", "/sobre-sportia/"), ("Alejandro Ruiz", "/autor/alejandro-ruiz/")],
         schema=[dict(AUTHOR, jobTitle="Editor de Sportia Picks", description=AUTHOR_BIO),
                 {"@type": "ProfilePage", "url": SITE + "/autor/alejandro-ruiz/", "mainEntity": {"@id": AUTHOR["@id"]}}])

    # ---------- Hubs de competición ----------
    hoy_d = dt.date.today()
    temp_desde = dt.date(hoy_d.year if hoy_d.month >= 7 else hoy_d.year - 1, 7, 1)
    todas_previas = []
    todos_equipos = []
    for h in HUBS:
        cr = [r for r in rows if r["competicion"] == h["comp"]]
        cd = [r for r in cr if r["estado"] in ("acierto", "fallo")]
        cp = [r for r in cr if r["estado"] in ("", "pendiente")]
        u = sum(r["u"] for r in cd); st = sum(r["stake_f"] for r in cd); ok = sum(r["estado"] == "acierto" for r in cd)
        resumen = (f"En el histórico llevamos <b>{len(cd)} {'pick' if len(cd) == 1 else 'picks'} de {h['nombre']} resueltos: {ok} {'acierto' if ok == 1 else 'aciertos'} y "
                   f'<span class="{"pos" if u >= 0 else "neg"}">{fnum(u, sign=True)} u</span></b>, con un yield del {fnum(u / st * 100 if st else 0, 1, True)} %.'
                   if cd else f"Todavía no hay picks de {h['nombre']} resueltos en el histórico: los primeros aparecerán aquí en cuanto se publiquen.")
        ms = partidos(ROOT, h["fd"])
        hub_html, hub_faq = contenido.hub_extra(h, ms, rows, done, hoy_d, fnum, e, fecha_larga)
        tabla = ""
        if ms:
            t = tabla_equipos(ms, temp_desde)
            ult = ms[-1]["f"]
            def fila(eq, x):
                return (f"<tr><td><b><a href=\"/{url_equipo(eq)}\" style=\"color:#fff\">{e(eq)}</a></b></td><td>{x['v']}-{x['e']}-{x['d']}</td><td>{fnum(x['gf'])}</td><td>{fnum(x['gc'])}</td>"
                        f"<td>{x['o25']} de {x['n']}</td><td>{x['btts']} de {x['n']}</td></tr>")
            cab = "<tr><th>Equipo</th><th>V-E-D</th><th>Goles a favor</th><th>Goles en contra</th><th>Más de 2,5</th><th>Ambos marcan</th></tr>"
            casa = "".join(fila(k, v["casa"]) for k, v in sorted(t.items(), key=lambda kv: (-kv[1].get("casa", {"v": 0})["v"], kv[0])) if "casa" in v)
            fuera = "".join(fila(k, v["fuera"]) for k, v in sorted(t.items(), key=lambda kv: (-kv[1].get("fuera", {"v": 0})["v"], kv[0])) if "fuera" in v)
            tabla = f"""<h2>Los últimos 11 de cada equipo en {e(h['nombre'])}</h2>
<p style="color:#dfe3ff;max-width:760px">Es la base de cada pick: los últimos 11 partidos de cada equipo en su escenario, con medias de goles por partido. Datos hasta el {fecha_larga(ult.isoformat())}.</p>
<h3 style="margin-top:22px">En casa</h3><div style="overflow-x:auto" class="tbl"><table>{cab}{casa}</table></div>
<h3 style="margin-top:22px">Fuera</h3><div style="overflow-x:auto" class="tbl"><table>{cab}{fuera}</table></div>
<p style="color:#dfe3ff;max-width:760px">Los equipos con «más de 2,5» y «ambos marcan» altos en los dos escenarios son los que más aparecen en nuestros picks de goles. La <a href="/guias/mas-menos-goles/">guía de más/menos goles</a> explica cómo se lee.</p>"""
        # Previas de los próximos partidos de esta liga
        prev_links = []
        if ms and h["fd"]:
            eqs_liga = {m["h"] for m in ms if m["f"] >= temp_desde} | {m["a"] for m in ms if m["f"] >= temp_desde}
            for pa in calendario(ROOT, h["fd"], hoy_d, equipos=eqs_liga):
                ruta, ti, de, bo, cr_, sc, purl = previa(pa, h, ms, rows, fnum, e, fecha_larga)
                page(ruta, ti, de, bo, crumbs=cr_, schema=sc)
                prev_links.append((pa, purl))
        todas_previas.extend((h, pa, purl) for pa, purl in prev_links)
        # Fichas de equipo de esta liga (equipos de la temporada actual)
        if ms:
            cl = clasificacion(ms, temp_desde)
            inv = {}
            for raw, nom in NOMBRES.items():
                inv.setdefault(nom, []).append(raw)
            for eq in sorted(cl, key=lambda k: cl[k]["pos"]):
                pe = [(pa, u) for pa, u in prev_links if eq in (pa["h"], pa["a"])]
                ruta, ti, de, bo, cr_, sc = ficha(eq, inv.get(eq, []) + [eq], h, ms, cl, rows, pe, fnum, e, fecha_larga, hoy_d)
                page(ruta, ti, de, bo, crumbs=cr_, schema=sc)
                todos_equipos.append((h, eq, cl[eq]))
        prev_html = ""
        if prev_links:
            prev_html = "<h2>Próximas previas</h2><ul class=\"prose\" style=\"padding-left:22px\">" + "".join(
                f'<li style="color:#dfe3ff;margin:8px 0"><a href="/{u}">Pronóstico {e(pa["h"])} vs {e(pa["a"])}</a> · {pa["k"].strftime("%d/%m %H:%M")} h</li>' for pa, u in prev_links) + "</ul>"
        g_slug, g_txt = h["guia"]
        page(f"pronosticos/{h['slug']}/index.html", f"Pronósticos {h['nombre']}: picks con datos | Sportia",
             f"Pronósticos {h['nombre']} con datos: los últimos 11 de cada equipo en casa y fuera, picks con cuota y stake y resultados de cada uno en el histórico.",
             f"""<div class="wrap"><h1 style="margin-top:20px">Pronósticos <span class="accent">{e(h['nombre'])}</span></h1>
{byline()}
<p style="color:#dfe3ff;max-width:760px;margin:14px 0 22px">Los pronósticos de {e(h['nombre'])} de Sportia salen de los <b>últimos 11 partidos de cada equipo en su escenario</b>, la forma de los últimos 6 y las medias de la temporada. {resumen}</p>
<h2>Picks de {e(h['nombre'])} en juego</h2>
{pick_cards(cp, '/') if cp else '<p style="color:#dfe3ff">Ahora mismo no hay picks de ' + e(h['nombre']) + ' en juego. Llegan cada día al <a href="/telegram/">canal de Telegram</a> y se publican aquí.</p>'}
{prev_html}
{('<h2>Últimos resultados</h2>' + pick_cards(cd, '/', 6)) if cd else ''}
{tabla}
<div class="prose">{hub_html}<h2>Cómo elegimos los picks de {e(h['nombre'])}</h2>
<p>Un partido de {e(h['nombre'])} solo tiene pick si los dos equipos lo cumplen en al menos 7 de sus últimos 11 y 4 de sus últimos 6, y si los datos lo ven al menos 5 puntos más probable que la cuota de Winamax. Los cuatro filtros están en <a href="/metodo/">el método Sportia</a>.</p>
{contenido._faq_html(hub_faq, e)}
<p>Más: <a href="/pronosticos/">pronósticos de hoy de todas las competiciones</a> · <a href="/historico/">histórico de pronósticos</a> · <a href="/guias/{g_slug}/">guía de {g_txt}</a>.</p></div></div>""",
             crumbs=[("Pronósticos", "/pronosticos/"), (h["nombre"], f"/pronosticos/{h['slug']}/")],
             schema=[webpage(f"pronosticos/{h['slug']}/", f"Pronósticos {h['nombre']}"), contenido.faq_schema(hub_faq)])

    # Índice de equipos
    bloques = ""
    for h in HUBS:
        eqs = [(eq, c) for hh, eq, c in todos_equipos if hh is h]
        if not eqs:
            continue
        filas = "".join(f'<tr><td>{c["pos"]}</td><td><b><a href="/{url_equipo(eq)}" style="color:#fff">{e(eq)}</a></b></td><td>{c["pj"]}</td>'
                        f'<td>{c["v"]}-{c["e"]}-{c["d"]}</td><td>{c["gf"]}-{c["gc"]}</td><td><b>{c["pts"]}</b></td></tr>' for eq, c in eqs)
        bloques += (f'<h2>{e(h["nombre"])}</h2><div style="overflow-x:auto" class="tbl"><table><thead><tr><th>Pos.</th><th>Equipo</th><th>PJ</th>'
                    f'<th>V-E-D</th><th>Goles</th><th>Puntos</th></tr></thead><tbody>{filas}</tbody></table></div>')
    if bloques:
        page("equipos/index.html", "Estadísticas de equipos de LaLiga y Premier | Sportia",
             "Estadísticas de cada equipo de LaLiga y Premier League: clasificación, últimos 11 en casa y fuera, goles, más de 2,5, ambos marcan y forma.",
             f"""<div class="wrap"><h1 style="margin-top:20px">Estadísticas <span class="accent">de equipos</span></h1>
{byline()}
<p style="color:#dfe3ff;max-width:760px;margin:14px 0 10px">Cada equipo de LaLiga y Premier League tiene su ficha con <b>sus últimos 11 partidos en casa y fuera</b>, la forma de los últimos 6 y sus próximos partidos. Es la misma base de datos con la que elegimos los picks.</p>
{bloques}
<p style="color:#dfe3ff;margin-top:18px">Clasificación calculada con los resultados de esta temporada (3 puntos por victoria; desempate por diferencia de goles). Cómo usamos estos datos: <a href="/metodo/">el método Sportia</a>.</p></div>""",
             crumbs=[("Equipos", "/equipos/")])

    pron_html, pron_faq = contenido.pronosticos_extra(rows, done, HUB_URL, lambda c: comp_logo(c, "/"), fnum, e)
    page("pronosticos/index.html", "Pronósticos de fútbol para hoy · Sportia Picks",
         f"Pronósticos de fútbol para hoy con datos de {contenido.N_COMPETICIONES} competiciones: LaLiga, Premier, Serie A, Champions, copas y ligas secundarias. Todos los picks del día, con cuota y stake.",
         f"""<div class="wrap"><h1 style="margin-top:20px">Pronósticos <span class="accent">de hoy</span></h1>
{byline()}
<p style="color:#dfe3ff;max-width:720px;margin:12px 0 22px">Los pronósticos de fútbol de hoy salen de <b>los últimos 11 partidos de cada equipo en su escenario</b>, la forma de los últimos 6 y las medias. Se publican todos los que pasan los filtros, con la cuota de Winamax y el stake, a las 12:30 h en el canal de Telegram y aquí.</p>
<div class="comps" style="margin-bottom:24px">{comps}</div>
{pick_cards(hoy, '/') if hoy else '<p>Hoy todavía no hay pronósticos publicados.</p>'}
{("<h2>Previas de los próximos días</h2><ul style=\"padding-left:22px\">" + "".join(f'<li style="color:#dfe3ff;margin:8px 0"><a href="/{u}">Pronóstico {e(pa["h"])} vs {e(pa["a"])}</a> · {e(hb["nombre"])} · {pa["k"].strftime("%d/%m %H:%M")} h</li>' for hb, pa, u in sorted(todas_previas, key=lambda x: x[1]["k"])) + "</ul>") if todas_previas else ""}
<h2>Resultados recientes</h2>{pick_cards(done, '/', 6)}
{pron_html}</div>""", crumbs=[("Pronósticos", "/pronosticos/")],
         schema=[webpage("pronosticos/", "Pronósticos de fútbol para hoy"), contenido.faq_schema(pron_faq)])

    # Comparativa y fichas de casas: contenido y datos en src/casas.py
    casas_construir(page, rows, done, fnum, e, fecha_larga, byline, SITE, AUTHOR, ROOT)

    # ---------- Guías (plantilla común) ----------
    GUIAS = ampliar(guias(rows, done, s, fnum, e, fecha_larga), {h["nombre"]: partidos(ROOT, h["fd"]) for h in HUBS if h["fd"]}, s, done, fnum, e, fecha_larga)
    TITULOS = {"que-es-una-cuota": "Qué es una cuota y cómo se lee"}
    TITULOS.update({g["slug"]: g["crumb"] for g in GUIAS})
    for g in GUIAS:
        url = f"guias/{g['slug']}/"
        rel = " · ".join(f'<a href="/guias/{r}/">{e(TITULOS[r])}</a>' for r in g["related"])
        faq = "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in g["faq"])
        page(url + "index.html", g["title"], g["desc"],
             f"""<div class="wrap prose"><h1 style="margin-top:20px">{g['h1']}</h1>
{byline()}
{g['body']}
<h2>Preguntas frecuentes</h2><div class="faq">{faq}</div>
<p>Más guías: {rel}. Los picks del día, con su cuota y su stake, llegan al <a href="/telegram/">canal de Telegram de Sportia</a>.</p></div>""",
             crumbs=[("Guías", "/guias/"), (g["crumb"], "/" + url)],
             schema=[{"@type": "Article", "@id": f"{SITE}/{url}#article", "headline": re.sub("<[^>]+>", "", g["h1"]),
                      "url": f"{SITE}/{url}", "inLanguage": "es-ES", "author": AUTHOR_REF,
                      "publisher": {"@id": SITE + "/#org"}, "datePublished": "2026-12-21", "dateModified": dt.date.today().isoformat()},
                     AUTHOR,
                     {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in g["faq"]]}])

    lista = [("que-es-una-cuota", "Qué es una cuota y cómo se lee", "Cuánto cobras por cada euro y qué probabilidad esconde cada cuota.")] + \
            [(g["slug"], re.sub("<[^>]+>", "", g["h1"]), g["desc"].split(":")[1].strip() if ":" in g["desc"] else g["desc"]) for g in GUIAS]
    tarjetas = "".join(f'<a class="card" href="/guias/{sl}/" style="display:block;color:#fff"><h3 style="font-size:18px">{e(t)}</h3><p style="color:#dfe3ff;margin-top:8px;font-size:15px">{e(d[:1].upper() + d[1:])}</p></a>' for sl, t, d in lista)
    page("guias/index.html", "Guías de apuestas deportivas con datos | Sportia",
         "Guías de apuestas deportivas: qué es una cuota, el stake, la gestión del bank, ambos marcan, más/menos goles, hándicap asiático y xG, con ejemplos reales.",
         f"""<div class="wrap"><h1 style="margin-top:20px">Guías de <span class="accent">apuestas deportivas</span></h1>
{byline()}
<p style="color:#dfe3ff;max-width:760px;margin:14px 0 26px">Siete guías para entender las apuestas deportivas con datos: <b>qué significa cada cuota, cuánto apostar y cómo funcionan los mercados</b> que más publicamos. Todas usan picks reales del <a href="/historico/">histórico</a>, aciertos y fallos.</p>
<div class="cards">{tarjetas}</div>
<p style="color:#dfe3ff;margin-top:26px">Si sientes que el juego deja de ser un entretenimiento, pide ayuda en <a href="https://www.juegoseguro.es">juegoseguro.es</a>.</p></div>""",
         crumbs=[("Guías", "/guias/")])
    # ---------- Guía: Qué es una cuota ----------
    def find(partido, pick_start):
        for r in done:
            if r["partido"].startswith(partido) and r["txt"].startswith(pick_start):
                return r
    ej = [x for x in (find("Hull City - Tottenham", "Menos de 2.5"), find("Liverpool - Bournemouth", "Más de 2.5"),
                      find("Castellón - Albacete", "Ambos marcan"), find("Juventus - Monza", "Gana Juventus")) if x]
    ej_rows = "".join(f"""<tr><td>{r['fecha'][8:]}/{r['fecha'][5:7]}</td><td><b>{e(r['partido'])}</b> ({e(r['marcador'])})</td><td>{e(r['txt'])}</td><td>{fnum(r['cuota_f'])}</td><td>{int(r['stake_f'])}/10 · {int(r['stake_f'] * 100)} €</td>
<td class="{'pos' if r['u'] >= 0 else 'neg'}">{fnum(r['u'], sign=True)} u</td></tr>""" for r in ej)
    hull = ej[0] if ej else None
    rango = [r for r in done if 1.40 <= r["cuota_f"] <= 2.20]
    faq_c = [("¿Qué es una cuota de 2,00?", "Es una cuota que duplica lo apostado: con 10 € recuperas 20 €, de los que 10 € son beneficio. Equivale a una probabilidad del 50 %."),
             ("¿Qué cuota es buena?", "La que paga más de lo que dicen los datos. Una cuota de 1,60 es buena si el resultado ocurre un 70 % de las veces, y una de 3,00 es mala si solo ocurre un 25 %."),
             ("¿Una cuota baja es una apuesta segura?", "No. Una cuota de 1,30 sigue fallando casi una de cada cuatro veces según la propia casa (un 23 %), y un fallo con stake alto borra varios aciertos."),
             ("¿Por qué cambian las cuotas antes del partido?", "Porque la casa las ajusta con el dinero que entra y con las noticias: alineaciones, lesiones o rotaciones. Por eso en Sportia damos la cuota del momento de publicar.")]
    page("guias/que-es-una-cuota/index.html", "Qué es una cuota en apuestas y cómo se lee | Sportia",
         "Qué es una cuota en apuestas: cuánto cobras por cada euro y qué probabilidad esconde. Cómo calcularla, ejemplos reales del histórico y errores habituales.",
         f"""<div class="wrap prose"><h1 style="margin-top:20px">Qué es una <span class="accent">cuota</span> y cómo se lee</h1>
{byline()}
<p>Una cuota es el número que dice <b>cuánto cobras por cada euro apostado si aciertas</b>, con lo apostado incluido. Una cuota de 1,80 devuelve 1,80 € por euro: 0,80 € de beneficio. Su inversa, 1 / 1,80, es la probabilidad que le da la casa: un 55,6 %.</p>
<div style="overflow-x:auto" class="tbl"><table><thead><tr><th>Cuota</th><th>Cobras con 100 €</th><th>Beneficio</th><th>Probabilidad según la casa</th></tr></thead><tbody>
<tr><td>1,25</td><td>125 €</td><td>25 €</td><td>80,0 %</td></tr>
<tr><td>1,50</td><td>150 €</td><td>50 €</td><td>66,7 %</td></tr>
<tr><td>1,80</td><td>180 €</td><td>80 €</td><td>55,6 %</td></tr>
<tr><td>2,00</td><td>200 €</td><td>100 €</td><td>50,0 %</td></tr>
<tr><td>2,50</td><td>250 €</td><td>150 €</td><td>40,0 %</td></tr>
<tr><td>4,00</td><td>400 €</td><td>300 €</td><td>25,0 %</td></tr></tbody></table></div>
<p>Cuanto más baja es la cuota, más probable ve la casa ese resultado y menos paga por él. La cuota no dice lo que va a pasar: dice lo que la casa cree que va a pasar, más su margen.</p>

<h2>Una cuota real: Hull City - Tottenham a 1,88</h2>
{f'''<p>El {fecha_larga(hull['fecha'])} publicamos <b>menos de 2,5 goles en el Hull City - Tottenham a cuota {fnum(hull['cuota_f'])}</b>, con stake {int(hull['stake_f'])}/10. Con 1 u = 100 €, eran {int(hull['stake_f'] * 100)} € en juego. Acabó {e(hull['marcador'])}: se cobraron {fnum(hull['stake_f'] * 100 * hull['cuota_f'], 0)} €, es decir, <b>{fnum(hull['u'], sign=True)} u</b> de beneficio.</p>''' if hull else ''}
<p>Estos son algunos picks del <a href="/historico/">histórico de pronósticos</a>, con lo que dio cada cuota. Los fallos también cuentan: ahí la cuota da igual, se pierde el stake entero.</p>
<div style="overflow-x:auto" class="tbl"><table><thead><tr><th>Fecha</th><th>Partido</th><th>Pick</th><th>Cuota</th><th>Stake</th><th>Resultado</th></tr></thead><tbody>{ej_rows}</tbody></table></div>

<h2>Cómo se calcula lo que cobras</h2>
<p>Con una cuota decimal, la que se usa en España, bastan tres operaciones:</p>
<ul><li><b>Lo que cobras</b> = apuesta × cuota. 50 € a 1,80 son 90 €.</li>
<li><b>El beneficio</b> = apuesta × (cuota − 1). Esos mismos 50 € dejan 40 €.</li>
<li><b>La probabilidad que da la casa</b> = 1 / cuota × 100. A 1,80, un 55,6 %.</li></ul>
<p>La tercera es la que importa para decidir. Si tus datos ven el resultado más probable que la casa, la cuota paga de más. Si lo ven menos probable, paga de menos aunque parezca alta.</p>

<h2>El margen: por qué la casa siempre gana un poco</h2>
<p>Si sumas las probabilidades de todos los resultados de un mercado, <b>siempre pasan del 100 %</b>. Lo que sobra es el margen de la casa. Imagina un «más/menos de 2,5 goles» con las dos opciones a 1,90: cada una da un 52,6 %, y juntas suman un 105,3 %.</p>
<p>Ese 5,3 % de más es lo que la casa se queda a la larga. Por eso dos casas pueden dar cuotas distintas para el mismo partido, y por eso conviene compararlas: la diferencia entre 1,85 y 1,95, repetida en cientos de apuestas, decide si un año acaba en positivo o en negativo.</p>

<h2>Cuota decimal, fraccionaria y americana</h2>
<p>En España las casas con licencia muestran la cuota decimal. En webs británicas o estadounidenses verás los otros dos formatos, que dicen lo mismo de otra forma:</p>
<div style="overflow-x:auto" class="tbl"><table><thead><tr><th>Decimal</th><th>Fraccionaria</th><th>Americana</th><th>Qué significa</th></tr></thead><tbody>
<tr><td>1,50</td><td>1/2</td><td>−200</td><td>Arriesgas 2 para ganar 1</td></tr>
<tr><td>2,00</td><td>1/1</td><td>+100</td><td>Arriesgas 1 para ganar 1</td></tr>
<tr><td>3,00</td><td>2/1</td><td>+200</td><td>Arriesgas 1 para ganar 2</td></tr></tbody></table></div>
<p>La fraccionaria da solo el beneficio, sin lo apostado. La americana con signo menos dice cuánto hay que apostar para ganar 100; con signo más, cuánto ganas apostando 100.</p>

<h2>Errores habituales con las cuotas</h2>
<h3>Pensar que una cuota baja no falla</h3>
<p>La Juventus - Monza estaba a 1,56 y acabó 1-2: <b>−4,00 u</b>. A 1,56, la propia casa le daba un 36 % de opciones a que fallara. Por eso en Sportia no publicamos cuotas de 1,35 o menos salvo excepción: un fallo se come el beneficio de muchos aciertos.</p>
<h3>Confundir lo que cobras con lo que ganas</h3>
<p>Una cuota de 1,50 no te hace ganar 1,50 € por euro, sino 0,50 €. Parece obvio, pero es la cuenta que más se olvida al mirar una combinada.</p>
<h3>Buscar cuotas altas por ser altas</h3>
<p>Una cuota de 4,00 solo vale la pena si el resultado pasa más de un 25 % de las veces. Si pasa un 15 %, es una mala apuesta aunque el premio sea grande.</p>
<h3>Juntar picks en combinadas sin mirar el margen</h3>
<p>En una combinada las cuotas se multiplican, pero los márgenes también. Dos picks a 1,90 dan una cuota de 3,61, y la casa cobra su margen dos veces.</p>

<h2>Cómo usamos la cuota en el método Sportia</h2>
<p>Cada pick pasa una prueba: los datos tienen que verlo <b>al menos 5 puntos más probable que la cuota</b>. Si Winamax paga 1,80 (55,6 %) y los últimos 11 y los últimos 6 apuntan a un 61 %, se publica. Si apuntan a un 58 %, no.</p>
<p>Publicamos entre 1,40 y 2,20, con la cuota de Winamax o, si no tiene el mercado, la de Codere o bwin. De los {s['picks']} picks resueltos del histórico, {len(rango)} están en ese rango, y la cuota media es de <b>{fnum(s['cuota_media'])}</b>. Los filtros completos están en <a href="/metodo/">el método Sportia</a>.</p>

<h2>Preguntas frecuentes</h2><div class="faq">{''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in faq_c)}</div>
<p>Sigue con las guías de <a href="/guias/que-es-el-stake/">qué es el stake</a> y <a href="/guias/gestion-del-bank/">cómo gestionar un bank</a>. Y si quieres ver cuotas reales cada día, están en el <a href="/telegram/">canal de Telegram de Sportia</a>.</p></div>""",
         crumbs=[("Guías", "/guias/"), ("Qué es una cuota", "/guias/que-es-una-cuota/")],
         schema=[{"@type": "Article", "@id": SITE + "/guias/que-es-una-cuota/#article", "headline": "Qué es una cuota y cómo se lee",
                  "url": SITE + "/guias/que-es-una-cuota/", "inLanguage": "es-ES", "author": AUTHOR_REF,
                  "publisher": {"@id": SITE + "/#org"}, "datePublished": "2026-12-21", "dateModified": dt.date.today().isoformat()},
                 AUTHOR,
                 {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_c]}])


    page("casino/index.html", "Casinos online legales en España · Sportia Picks",
         "Casinos online con licencia de la DGOJ en España: cómo comprobar la licencia y qué mirar antes de jugar.",
         """<div class="wrap prose"><h1 style="margin-top:20px">Casinos online <span class="accent">legales en España</span></h1>
<p>En España solo pueden ofrecer casino online los operadores con licencia de la <b>Dirección General de Ordenación del Juego (DGOJ)</b>. Antes de jugar, comprueba que el casino aparece en el <a href="https://www.ordenacionjuego.es/operadores-juego/operadores-licencia/operadores">listado oficial de operadores con licencia</a>.</p>
<h2>Qué mirar en un casino online</h2><ul>
<li><b>Licencia DGOJ</b> y dominio .es.</li>
<li><b>RTP</b> publicado de cada juego: el porcentaje teórico que devuelve a largo plazo.</li>
<li><b>Herramientas de juego responsable</b>: límites de depósito y de tiempo, y autoexclusión.</li></ul>
<h2>Próximamente</h2><p>Estamos preparando las reviews de los casinos con licencia y las secciones de tragaperras y ruleta. Mientras tanto, recuerda que el casino es entretenimiento, no una forma de ganar dinero: lee nuestra página de <a href="/juego-responsable/">juego responsable</a>.</p></div>""", crumbs=[("Casino", "/casino/")])

    page("juego-responsable/index.html", "Juego responsable · Sportia Picks", "Información sobre juego responsable, riesgos del juego y dónde pedir ayuda.",
         """<div class="wrap prose"><h1 style="margin-top:20px">Juego <span class="accent">responsable</span></h1>
<p>Sportia es un proyecto informativo de análisis de fútbol para <b>mayores de 18 años</b>. Apostar conlleva riesgo de perder dinero: según la DGOJ, la probabilidad de ser un jugador que pierde dinero es del 75 % y las pérdidas del total de jugadores superan en 4 veces sus ganancias.</p>
<ul><li>Apuesta solo dinero que puedas permitirte perder.</li><li>Fija límites de depósito y tiempo en tu casa de apuestas.</li><li>Nunca intentes recuperar pérdidas apostando más.</li><li>Si el juego te genera ansiedad o problemas, para y pide ayuda.</li></ul>
<p>Recursos: <a href="https://www.juegoseguro.es">www.juegoseguro.es</a> · Registro General de Interdicciones de Acceso al Juego (RGIAJ) en <a href="https://www.ordenacionjuego.es">ordenacionjuego.es</a>.</p></div>""", crumbs=[("Juego responsable", "/juego-responsable/")])
    page("aviso-legal/index.html", "Aviso legal · Sportia Picks", "Aviso legal de Sportia Picks.",
         """<div class="wrap prose"><h1 style="margin-top:20px">Aviso <span class="accent">legal</span></h1>
<p>Sportia Picks es un sitio web informativo sobre análisis de fútbol. Los pronósticos publicados son opiniones basadas en datos y no garantizan ningún resultado. Contenido dirigido exclusivamente a mayores de 18 años.</p>
<p>Este sitio puede contener enlaces a operadores de juego con licencia en España. Sportia Picks no organiza ni explota juegos de azar.</p>
<p>Contacto: <a href="https://t.me/sportia_contacto">@sportia_contacto</a>.</p></div>""", crumbs=[("Aviso legal", "/aviso-legal/")])
    page("privacidad/index.html", "Privacidad y cookies · Sportia Picks", "Política de privacidad y cookies de Sportia Picks.",
         """<div class="wrap prose"><h1 style="margin-top:20px">Privacidad <span class="accent">y cookies</span></h1>
<p>Este sitio no recoge datos personales mediante formularios. Solo guarda en tu navegador una preferencia local (que has confirmado ser mayor de edad) para no repetirte el aviso de edad. No usamos cookies publicitarias ni de seguimiento.</p></div>""", crumbs=[("Privacidad y cookies", "/privacidad/")])

    # SEO
    # Sitemap: solo páginas de contenido. Las legales no entran (arquitectura) y /casino/ entrará cuando tenga contenido.
    urls = ["", "historico/", "metodo/", "telegram/", "sobre-sportia/", "pronosticos/"] + [f"pronosticos/{h['slug']}/" for h in HUBS] + ["casas-de-apuestas/"] + casas_sitemap() + ["guias/", "guias/que-es-una-cuota/"] + [f"guias/{g['slug']}/" for g in GUIAS] + ["autor/alejandro-ruiz/"] + previas_publicadas(ROOT) + (["equipos/"] + [url_equipo(eq) for _, eq, _ in todos_equipos] if todos_equipos else [])
    open(os.path.join(ROOT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
        "".join(f"<url><loc>{SITE}/{u}</loc><lastmod>{dt.date.today().isoformat()}</lastmod></url>" for u in urls) + "</urlset>")
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    open(os.path.join(ROOT, "CNAME"), "w").write("sportiapicks.com\n")
    open(os.path.join(ROOT, ".nojekyll"), "w").write("")
    print("Web generada:", s["picks"], "picks resueltos,", len(s["pendientes"]), "pendientes")


if __name__ == "__main__":
    build()
