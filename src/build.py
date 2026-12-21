#!/usr/bin/env python3
"""Generador de sportiapicks.com (web estática para GitHub Pages).
Lee data/historial.csv (y data/hoy.json si existe) y escribe las páginas HTML en la raíz del repo.
Uso: python3 src/build.py"""
import csv, datetime as dt, html, json, os, zlib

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
        "LaLiga 2": "esp.2", "DFB Pokal": "ger.dfb_pokal", "Coupe de France": "fra.coupe_de_france", "Liga Portugal": "por.1", "Eredivisie": "ned.1"}
HOME_COMPS = ["LaLiga", "Premier League", "Serie A", "Bundesliga", "Ligue 1", "Champions League", "Europa League", "Copa del Rey"]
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
.comps{display:flex;gap:14px;flex-wrap:wrap;margin-top:22px}
.comps img{width:64px;height:64px;object-fit:contain;background:#fff;border-radius:14px;padding:8px}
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
MENU = [("Pronósticos", "/pronosticos/", [("Pronósticos de hoy", "/pronosticos/")]),
        ("Casas de apuestas", "/casas-de-apuestas/", []),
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
<div><div class="brand"><img src="{pre}assets/img/mark.png" alt="">SPORTIA</div><p style="margin-top:10px">Pronósticos de fútbol basados en datos: los últimos 11 partidos de cada equipo, xG y ataque contra defensa.</p></div>
<div><b>Secciones</b><br><a href="/pronosticos/">Pronósticos de hoy</a><br><a href="/historico/">Histórico de resultados</a><br><a href="/metodo/">El método Sportia</a><br><a href="/guias/">Guías de apuestas</a><br><a href="/casino/">Casino online</a><br><a href="/autor/alejandro-ruiz/">Equipo editorial</a></div>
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
        st = {"acierto": '<span class="tag ok">✓ Acierto</span>', "fallo": '<span class="tag ko">✗ Fallo</span>'}.get(r["estado"], '<span class="tag pe">Pendiente</span>')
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
    comps = "".join(f'<img src="/assets/img/lg/{LOGO[k]}.png" alt="{k}" title="{k}">' for k in HOME_COMPS)
    hoy = s["pendientes"]
    page("index.html", "Sportia Picks · Pronósticos de fútbol con datos",
         "Pronósticos de fútbol basados en datos: los últimos 11 partidos de cada equipo, xG y ataque contra defensa. Histórico público con todos los aciertos y fallos.",
         f"""<section class="hero"><div class="wrap"><h1>Pronósticos de fútbol<br><span class="accent">con datos</span>, no con el corazón</h1>
<p>Analizamos los <b>últimos 11 partidos</b> de cada equipo, los goles esperados (xG) y el cruce entre ataque y defensa. Y lo publicamos todo: aciertos y fallos.</p>
<a class="btn" href="{TG}" target="_blank" rel="noopener">Recibe los picks gratis en Telegram</a>
<div class="comps">{comps}</div>{kpis(s)}</div></section>
<div class="wrap"><h2>Pronósticos <span class="accent">en juego</span></h2>
{pick_cards(hoy, '/') if hoy else '<p>Hoy todavía no hay pronósticos publicados. Llegan cada día al <a href="' + TG + '">canal de Telegram</a>.</p>'}
<h2>Últimos <span class="accent">resultados</span></h2>{pick_cards(done, '/', 9)}
<p style="margin-top:18px"><a class="btn" href="/historico/">Ver el histórico completo</a></p>
<h2>El método <span class="accent">Sportia</span></h2>
<div class="steps"><div class="step"><div class="n">01</div><h3>Los últimos 11</h3><p>Cada equipo, en el mismo escenario: sus últimos 11 partidos en casa o fuera.</p></div>
<div class="step"><div class="n">02</div><h3>Lo que mereció</h3><p>Los goles esperados (xG) separan la suerte del rendimiento real.</p></div>
<div class="step"><div class="n">03</div><h3>Ataque contra defensa</h3><p>Lo que genera uno frente a lo que concede el otro.</p></div>
<div class="step"><div class="n">04</div><h3>Sin ventaja, no hay pick</h3><p>Si los números no dan una ventaja clara, el partido no se toca.</p></div></div></div>""", canonical="")

    trs = "".join(f"""<tr data-e="{r['estado'] or 'pendiente'}"><td>{r['fecha'][8:]}/{r['fecha'][5:7]}/{r['fecha'][2:4]}</td><td>{comp_logo(r['competicion'], '/').replace('<img', '<img style="width:20px;height:20px;background:#fff;border-radius:5px;padding:2px;vertical-align:middle;margin-right:6px"')}{e(r['competicion'])}</td>
<td><b>{e(r['partido'])}</b>{('<br><span style="color:#A9B1E6">' + e(r['marcador']) + '</span>') if r.get('marcador') else ''}</td><td>{e(r['txt'])}</td><td>{fnum(r['cuota_f'])}</td><td>{int(r['stake_f'])}</td>
<td>{ {'acierto': '<span class="tag ok">Acierto</span>', 'fallo': '<span class="tag ko">Fallo</span>'}.get(r['estado'], '<span class="tag pe">Pendiente</span>') }</td>
<td class="{'pos' if r['u'] >= 0 else 'neg'}">{fnum(r['u'], sign=True) if r['estado'] in ('acierto', 'fallo') else '—'}</td></tr>""" for r in rows)
    page("historico/index.html", "Histórico de pronósticos · Sportia Picks",
         "Todos los pronósticos de Sportia Picks con su resultado, cuota, stake y unidades. Transparencia total: aciertos y fallos.",
         f"""<div class="wrap"><h1 style="margin-top:20px">Histórico <span class="accent">completo</span></h1>
<p style="color:#dfe3ff;max-width:720px;margin-top:12px">Todos los pronósticos publicados, sin borrar ninguno. Unidades: 1 u = 100 €. Beneficio = stake × (cuota − 1) si acierta; −stake si falla. Actualizado el {fecha_larga(dt.date.today().isoformat())}.</p>
{kpis(s)}<h2>Evolución</h2>{chart(s['curve'])}
<h2>Todos los picks</h2><div class="filters"><button class="on" data-f="all">Todos</button><button data-f="acierto">Aciertos</button><button data-f="fallo">Fallos</button><button data-f="pendiente">Pendientes</button></div>
<div style="overflow-x:auto"><table><thead><tr><th>Fecha</th><th>Competición</th><th>Partido</th><th>Pick</th><th>Cuota</th><th>Stake</th><th>Estado</th><th>Unidades</th></tr></thead><tbody>{trs}</tbody></table></div></div>
<script>document.querySelectorAll('.filters button').forEach(function(b){{b.onclick=function(){{document.querySelectorAll('.filters button').forEach(function(x){{x.classList.remove('on')}});b.classList.add('on');var f=b.dataset.f;document.querySelectorAll('tbody tr').forEach(function(t){{t.style.display=(f==='all'||t.dataset.e===f)?'':'none'}})}}}})</script>""", crumbs=[("Histórico", "/historico/")])

    page("metodo/index.html", "El método Sportia · Cómo analizamos cada partido",
         "Así analizamos los partidos en Sportia: los últimos 11 partidos de cada equipo, goles esperados (xG), ataque contra defensa y una regla de oro: sin ventaja no hay pronóstico.",
         f"""<div class="wrap prose"><h1 style="margin-top:20px">El método <span class="accent">Sportia</span></h1>
<p>En Sportia no hay corazonadas. Cada pronóstico sale de un proceso fijo que aplicamos a todos los partidos, de cualquier competición.</p>
<h2>01 · Los últimos 11</h2><p>Analizamos los <b>últimos 11 partidos</b> de cada equipo <b>en el mismo escenario</b>: los del local en su estadio y los del visitante fuera de casa. Once partidos son suficientes para ver una tendencia y lo bastante recientes para que reflejen el equipo de hoy, no el de hace seis meses.</p>
<h2>02 · Lo que mereció (xG)</h2><p>El marcador engaña. Un 1-0 con 0,4 goles esperados no es lo mismo que con 2,5. Usamos el <b>xG</b> (goles esperados) para detectar equipos que rinden mejor —o peor— de lo que dicen sus resultados.</p>
<h2>03 · Ataque contra defensa</h2><p>Cruzamos lo que genera un equipo con lo que concede su rival: goles, ocasiones, córners y tarjetas. Ahí aparecen los partidos de muchos goles, los de portería a cero y los que se juegan con el freno de mano.</p>
<h2>04 · El precio justo</h2><p>Comparamos nuestra probabilidad con la de las casas de referencia del mercado. Solo publicamos un pick cuando la cuota disponible está a la altura de lo que dicen los datos.</p>
<h2>05 · Sin ventaja, no hay pick</h2><p>Si los números no dan una ventaja clara, el partido no se toca. Hay días con pocos pronósticos, o ninguno: también es parte del método.</p>
<h2>Gestión del stake</h2><p>Cada pick lleva un <b>stake del 1 al 10</b> según la confianza. Llevamos la contabilidad en unidades y la publicamos entera en el <a href="/historico/">histórico</a>.</p>
<p><a class="btn" href="{TG}">Recibe los picks en Telegram</a></p></div>""", crumbs=[("Método", "/metodo/")])

    page("autor/alejandro-ruiz/index.html", "Alejandro Ruiz · Editor de Sportia Picks",
         "Alejandro Ruiz, editor de Sportia Picks. Más de siete años en el sector del iGaming, especializado en contenido y análisis de fútbol.",
         """<div class="wrap prose"><h1 style="margin-top:20px">Alejandro <span class="accent">Ruiz</span></h1>
<p><b>Editor y redactor de Sportia Picks.</b></p>
<p>Alejandro lleva desde 2019 trabajando en el sector del juego online, tanto en operador como en afiliación, especializado en contenido y SEO para el mercado español. Exjugador de fútbol en categorías semiprofesionales, supervisa la metodología de Sportia y revisa los análisis antes de su publicación.</p>
<p>En Sportia se encarga de que cada pronóstico siga el método (últimos 11 partidos, xG y ataque contra defensa) y de que el histórico sea completo y verificable.</p>
<p>Contacto: <a href="https://t.me/sportia_contacto">@sportia_contacto</a> en Telegram.</p></div>""", crumbs=[("Autor", "/autor/alejandro-ruiz/")], schema=[dict(AUTHOR, jobTitle="Editor", description="Editor y redactor de Sportia Picks.")])

    page("pronosticos/index.html", "Pronósticos de fútbol para hoy · Sportia Picks",
         "Pronósticos de fútbol para hoy con datos: LaLiga, Premier League, Serie A, Champions, Copa del Rey y más. Análisis de los últimos 11 partidos de cada equipo.",
         f"""<div class="wrap"><h1 style="margin-top:20px">Pronósticos <span class="accent">de hoy</span></h1>
<p style="color:#dfe3ff;max-width:720px;margin:12px 0 22px">Los pronósticos del día con su análisis. Se publican cada mañana en el canal de Telegram y aquí.</p>
<div class="comps" style="margin-bottom:24px">{comps}</div>
{pick_cards(hoy, '/') if hoy else '<p>Hoy todavía no hay pronósticos publicados.</p>'}
<h2>Resultados recientes</h2>{pick_cards(done, '/', 6)}</div>""", crumbs=[("Pronósticos", "/pronosticos/")])

    page("casas-de-apuestas/index.html", "Casas de apuestas legales en España · Sportia Picks",
         "Casas de apuestas con licencia de la DGOJ en España: cómo comprobar la licencia, qué mirar en una casa y nuestras recomendaciones.",
         """<div class="wrap prose"><h1 style="margin-top:20px">Casas de apuestas <span class="accent">legales en España</span></h1>
<p>En España solo pueden operar las casas con licencia de la <b>Dirección General de Ordenación del Juego (DGOJ)</b>. Antes de registrarte en cualquiera, comprueba que aparece en el <a href="https://www.ordenacionjuego.es/operadores-juego/operadores-licencia/operadores">listado oficial de operadores con licencia</a> y que su web muestra el sello de "Juego seguro".</p>
<h2>Qué mirar en una casa de apuestas</h2><ul>
<li><b>Licencia DGOJ</b> visible en la web (dominio .es).</li>
<li><b>Cuotas</b>: una diferencia de pocas centésimas, repetida en cientos de apuestas, cambia el resultado final.</li>
<li><b>Mercados de fútbol</b>: goles, córners, tarjetas, jugadores…</li>
<li><b>Herramientas de juego responsable</b>: límites de depósito, autoexclusión y registro de actividad.</li></ul>
<h2>Nuestras recomendaciones</h2><p>Estamos preparando las fichas de análisis de cada casa con licencia. Mientras tanto, en nuestros pronósticos indicamos siempre la cuota de referencia en el momento de la publicación.</p></div>""", crumbs=[("Casas de apuestas", "/casas-de-apuestas/")])

    page("guias/index.html", "Guías de apuestas deportivas · Sportia Picks",
         "Guías para entender las apuestas deportivas con cabeza: qué es una cuota, qué es el stake, qué es el xG y cómo gestionar un bank.",
         """<div class="wrap prose"><h1 style="margin-top:20px">Guías <span class="accent">Sportia</span></h1>
<h2>Qué es una cuota y cómo se lee</h2><p>La cuota decimal indica cuánto se devuelve por cada euro: una cuota de 1,50 devuelve 1,50 € por euro (0,50 € de beneficio). Su inversa es la probabilidad que le da la casa: 1 / 1,50 = 66,7 %. Si nuestros datos ven más probable el resultado de lo que dice la cuota, ahí hay valor.</p>
<h2>Qué es el stake</h2><p>El stake mide la confianza en un pronóstico, del 1 al 10. En Sportia 1 unidad equivale a 100 €: un stake 3 supone 300 €. Así una mala racha nunca te saca del juego.</p>
<h2>Qué es el xG (goles esperados)</h2><p>El xG asigna a cada disparo la probabilidad de acabar en gol según su posición, el tipo de remate y la jugada. Sumando el xG de un partido sabes cuántos goles "mereció" cada equipo, más allá del marcador.</p>
<h2>Cómo gestionar un bank</h2><ul><li>Define un bank que puedas permitirte perder y no lo amplíes para recuperar pérdidas.</li><li>Apuesta siempre en unidades, nunca por impulso.</li><li>Lleva un registro de todo, igual que hacemos en nuestro <a href="/historico/">histórico</a>.</li></ul>
<p>Si sientes que el juego deja de ser un entretenimiento, pide ayuda en <a href="https://www.juegoseguro.es">juegoseguro.es</a>.</p></div>""", crumbs=[("Guías", "/guias/")])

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
    urls = ["", "historico/", "metodo/", "pronosticos/", "casas-de-apuestas/", "guias/", "autor/alejandro-ruiz/"]
    open(os.path.join(ROOT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
        "".join(f"<url><loc>{SITE}/{u}</loc><lastmod>{dt.date.today().isoformat()}</lastmod></url>" for u in urls) + "</urlset>")
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    open(os.path.join(ROOT, "CNAME"), "w").write("sportiapicks.com\n")
    open(os.path.join(ROOT, ".nojekyll"), "w").write("")
    print("Web generada:", s["picks"], "picks resueltos,", len(s["pendientes"]), "pendientes")


if __name__ == "__main__":
    build()
