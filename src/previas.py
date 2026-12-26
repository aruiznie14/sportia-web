"""Previas automáticas (/pronosticos/<liga>/<local>-vs-<visitante>/), según la plantilla de previa de la Guía de redacción:
caja resumen, últimos 11 del local en casa y del visitante fuera, ataque contra defensa, cara a cara y nuestro pronóstico.
Solo usa datos reales: data/ligas/*.csv (football-data.co.uk) y data/historial.csv. Sin pick publicado, la previa lo dice.
La URL es fija por enfrentamiento (sin fecha), como pide la arquitectura: cada vez que se repite el partido se actualiza."""
import csv, datetime as dt, os, re, unicodedata
from zoneinfo import ZoneInfo

MADRID = ZoneInfo("Europe/Madrid")

from hubs import NOMBRES, _fecha

HORA_MADRID = 1  # football-data.co.uk da la hora del Reino Unido; Madrid va siempre una hora por delante
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def _norm(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def slug(t):
    return _norm(t).replace(" ", "-")


def calendario(root, codigo, hoy, dias=3, equipos=None):
    """Partidos de la liga entre hoy y hoy + dias (hora de Madrid)."""
    fn = os.path.join(root, "data", "ligas", "fixtures.csv")
    if not os.path.exists(fn):
        return []
    out = []
    for r in csv.DictReader(open(fn, encoding="utf-8-sig")):
        if r.get("Div") != codigo:
            continue
        f = _fecha(r.get("Date", ""))
        if not f:
            continue
        try:
            hh, mm = map(int, (r.get("Time") or "00:00").split(":"))
            k = dt.datetime.combine(f, dt.time(hh, mm)) + dt.timedelta(hours=HORA_MADRID)
        except ValueError:
            k = dt.datetime.combine(f, dt.time(0, 0))
        if hoy <= k.date() <= hoy + dt.timedelta(days=dias):
            out.append({"k": k, "h": NOMBRES.get(r["HomeTeam"], r["HomeTeam"]), "a": NOMBRES.get(r["AwayTeam"], r["AwayTeam"]),
                        "h_raw": r["HomeTeam"], "a_raw": r["AwayTeam"]})
    # Calendario de ESPN (más completo y con más antelación); se añade lo que no esté ya
    vistos = {(m["k"].date(), m["h"], m["a"]) for m in out}
    for m in _calendario_espn(root, codigo, hoy, dias, equipos):
        if (m["k"].date(), m["h"], m["a"]) not in vistos:
            out.append(m)
    return sorted(out, key=lambda m: m["k"])


# Nombres de ESPN que la coincidencia automática resolvería mal o no resolvería
ESPN_NOMBRES = {"Deportivo Alavés": "Alavés", "Alavés": "Alavés", "Deportivo La Coruña": "Deportivo", "Atlético Madrid": "Atlético",
                "Athletic Club": "Athletic", "Real Betis": "Betis", "Celta Vigo": "Celta", "Racing Santander": "Racing",
                "Brighton & Hove Albion": "Brighton", "Tottenham Hotspur": "Tottenham", "AFC Bournemouth": "Bournemouth",
                "Wolverhampton Wanderers": "Wolves", "West Ham United": "West Ham", "Real Oviedo": "Oviedo"}


def _resolver(nombre, equipos):
    """Nombre de ESPN → nombre del equipo en nuestros datos (o None si no hay coincidencia clara)."""
    if nombre in ESPN_NOMBRES and ESPN_NOMBRES[nombre] in equipos:
        return ESPN_NOMBRES[nombre]
    if nombre in equipos:
        return nombre
    n = _norm(nombre)
    cands = [eq for eq in equipos if _norm(eq) and (_norm(eq) in n or n in _norm(eq))]
    return max(cands, key=lambda eq: len(_norm(eq))) if len(cands) >= 1 else None


def _calendario_espn(root, codigo, hoy, dias, equipos):
    fn = os.path.join(root, "data", "ligas", "calendario_espn.csv")
    if not os.path.exists(fn) or not equipos:
        return []
    out = []
    for r in csv.DictReader(open(fn, encoding="utf-8")):
        if r.get("Div") != codigo:
            continue
        try:
            k = dt.datetime.fromisoformat(r["Inicio"].replace("Z", "+00:00")).astimezone(MADRID).replace(tzinfo=None)
        except ValueError:
            continue
        h, a = _resolver(r["Local"], equipos), _resolver(r["Visitante"], equipos)
        if h and a and h != a and hoy <= k.date() <= hoy + dt.timedelta(days=dias):
            out.append({"k": k, "h": h, "a": a, "h_raw": r["Local"], "a_raw": r["Visitante"]})
    return out


def _claves(nombre, raw):
    ks = {_norm(nombre), _norm(raw)}
    return {k for k in ks if len(k) >= 4}


def _coincide(texto, claves):
    t = _norm(texto)
    return any(k in t or (len(t) >= 4 and t in k) for k in claves)


def pick_de(rows, partido, comp):
    """Pick del histórico para este partido (mismo enfrentamiento, fecha del partido)."""
    ch, ca = _claves(partido["h"], partido["h_raw"]), _claves(partido["a"], partido["a_raw"])
    for r in rows:
        if r["fecha"] != partido["k"].date().isoformat() or " - " not in r["partido"] or "+" in r["partido"]:
            continue
        loc, vis = r["partido"].split(" - ", 1)
        if _coincide(loc, ch) and _coincide(vis, ca):
            return r
    return None


def _ultimos(ms, equipo, lado, n=11):
    return [m for m in ms if (m["h"] if lado == "casa" else m["a"]) == equipo][-n:]


def _stats(mm, lado):
    gf = [m["hg"] if lado == "casa" else m["ag"] for m in mm]
    gc = [m["ag"] if lado == "casa" else m["hg"] for m in mm]
    n = len(mm) or 1
    v = sum(a > b for a, b in zip(gf, gc)); e = sum(a == b for a, b in zip(gf, gc))
    cor = [m.get("hc" if lado == "casa" else "ac") for m in mm]
    tar = [m.get("hy" if lado == "casa" else "ay") for m in mm]
    cor = [c for c in cor if c is not None]; tar = [t for t in tar if t is not None]
    return {"n": len(mm), "v": v, "e": e, "d": len(mm) - v - e, "gf": sum(gf) / n, "gc": sum(gc) / n,
            "o25": sum(a + b >= 3 for a, b in zip(gf, gc)), "btts": sum(a > 0 and b > 0 for a, b in zip(gf, gc)),
            "cero": sum(b == 0 for b in gc), "sinmarcar": sum(a == 0 for a in gf),
            "cor": (sum(cor) / len(cor)) if cor else None, "tar": (sum(tar) / len(tar)) if tar else None}


def angulo(sh, sa):
    """El dato más fuerte del cruce, solo si los dos equipos lo cumplen en al menos 7 de 11 (umbral del método).
    Devuelve (texto para el H1, mercado) o (None, None) si ningún dato es claro."""
    if not sh["n"] or not sa["n"]:
        return None, None
    lim = lambda x, n: x >= 7 * n / 11
    op = [
        (sh["o25"] + sa["o25"], lim(sh["o25"], sh["n"]) and lim(sa["o25"], sa["n"]), "partido de goles", "más de 2,5 goles"),
        (sh["n"] - sh["o25"] + sa["n"] - sa["o25"], lim(sh["n"] - sh["o25"], sh["n"]) and lim(sa["n"] - sa["o25"], sa["n"]), "pocos goles", "menos de 2,5 goles"),
        (sh["btts"] + sa["btts"], lim(sh["btts"], sh["n"]) and lim(sa["btts"], sa["n"]), "marcan los dos", "ambos marcan"),
        (sh["v"] + sa["d"], lim(sh["v"], sh["n"]) and lim(sa["d"], sa["n"]), "el local manda en casa", "victoria local"),
    ]
    ok = [o for o in op if o[1]]
    if not ok:
        return None, None
    m = max(ok)
    return m[2], m[3]


def _tabla_partidos(mm, equipo, lado, fl, e):
    filas = []
    for m in reversed(mm):
        rival = m["a"] if lado == "casa" else m["h"]
        gf, gc = (m["hg"], m["ag"]) if lado == "casa" else (m["ag"], m["hg"])
        res = "V" if gf > gc else ("E" if gf == gc else "D")
        col = "pos" if res == "V" else ("neg" if res == "D" else "")
        filas.append(f'<tr><td>{m["f"].strftime("%d/%m/%y")}</td><td>{e(rival)}</td><td>{m["hg"]}-{m["ag"]}</td><td class="{col}"><b>{res}</b></td>'
                     f'<td>{"Sí" if m["hg"] + m["ag"] >= 3 else "No"}</td><td>{"Sí" if m["hg"] > 0 and m["ag"] > 0 else "No"}</td></tr>')
    return ('<div style="overflow-x:auto" class="tbl"><table><thead><tr><th>Fecha</th><th>Rival</th><th>Marcador</th><th>Resultado</th>'
            '<th>Más de 2,5</th><th>Ambos marcan</th></tr></thead><tbody>' + "".join(filas) + "</tbody></table></div>")


def _resumen(eq, s, lado, fnum, e):
    donde = "en casa" if lado == "casa" else "fuera"
    extra = ""
    if s["cor"] is not None:
        extra = f" Saca {fnum(s['cor'], 1)} córners y ve {fnum(s['tar'], 1)} tarjetas amarillas por partido."
    return (f"<p>{e(eq)} {donde}: <b>{s['v']} victorias, {s['e']} empates y {s['d']} derrotas en sus últimos {s['n']}</b>. "
            f"Marca {fnum(s['gf'])} goles por partido y encaja {fnum(s['gc'])}. Hubo más de 2,5 goles en {s['o25']} de {s['n']} "
            f"y marcaron los dos en {s['btts']} de {s['n']}.{extra}</p>")


def guia_mercado(txt):
    t = _norm(txt)
    if "ambos marcan" in t:
        return "ambos-marcan", "qué es ambos marcan"
    if "mas de" in t or "menos de" in t:
        return "mas-menos-goles", "más/menos goles"
    if "handicap" in t:
        return "handicap-asiatico", "hándicap asiático"
    return "que-es-una-cuota", "qué es una cuota"


# Datos reales de cada liga para el schema del partido (sin superEvent: Google lo lee como otro evento)
LIGA_SCHEMA = {
    "E0": {"pais": "GB", "url": "https://www.premierleague.com/", "logo": "eng.1"},
    "SP1": {"pais": "ES", "url": "https://www.laliga.com/", "logo": "esp.1"},
}


def previa(p, hub, ms, rows, fnum, e, fecha_larga):
    """Devuelve (ruta, title, desc, body, crumbs, schema_extra, url) de la previa."""
    h, a = p["h"], p["a"]
    sh = _stats(_ultimos(ms, h, "casa"), "casa")
    sa = _stats(_ultimos(ms, a, "fuera"), "fuera")
    mh, ma = _ultimos(ms, h, "casa"), _ultimos(ms, a, "fuera")
    ang, mercado = angulo(sh, sa)
    pk = pick_de(rows, p, hub["comp"])
    titulo_ang = pk["txt"].lower() if pk else (ang or "los últimos 11 de cada uno")
    url = f"pronosticos/{hub['slug']}/{slug(h)}-vs-{slug(a)}/"
    fecha_txt = f"{DIAS[p['k'].weekday()]} {fecha_larga(p['k'].date().isoformat())}, {p['k'].strftime('%H:%M')} h (hora peninsular)"

    # La clave: el dato que más pesa en el cruce
    if mercado == "más de 2,5 goles":
        clave = f"Hubo más de 2,5 goles en {sh['o25']} de los últimos {sh['n']} de {h} en casa y en {sa['o25']} de los últimos {sa['n']} de {a} fuera."
    elif mercado == "menos de 2,5 goles":
        clave = f"Hubo menos de 2,5 goles en {sh['n'] - sh['o25']} de los últimos {sh['n']} de {h} en casa y en {sa['n'] - sa['o25']} de los últimos {sa['n']} de {a} fuera."
    elif mercado == "ambos marcan":
        clave = f"Marcaron los dos en {sh['btts']} de los últimos {sh['n']} de {h} en casa y en {sa['btts']} de los últimos {sa['n']} de {a} fuera."
    elif mercado == "victoria local":
        clave = f"{h} ganó {sh['v']} de sus últimos {sh['n']} en casa y {a} perdió {sa['d']} de sus últimos {sa['n']} fuera."
    else:
        clave = (f"Ningún mercado llega a 7 de 11 en los dos equipos: el más repetido es ambos marcan, con {sh['btts']} de {sh['n']} "
                 f"para {h} en casa y {sa['btts']} de {sa['n']} para {a} fuera.") if sh["btts"] + sa["btts"] >= sh["o25"] + sa["o25"] else (
                 f"Ningún mercado llega a 7 de 11 en los dos equipos: el más repetido es más de 2,5 goles, con {sh['o25']} de {sh['n']} "
                 f"para {h} en casa y {sa['o25']} de {sa['n']} para {a} fuera.")

    if pk:
        est = {"acierto": '<span class="tag ok">✓ Acierto</span>', "fallo": '<span class="tag ko">✗ Fallo</span>', "nulo": '<span class="tag pe">Nulo</span>'}.get(pk["estado"], '<span class="tag pe">En juego</span>')
        caja_pick = (f"<p><b>Pick:</b> <span class=\"accent\">{e(pk['txt'])}</span> · cuota {fnum(pk['cuota_f'])} · stake {int(pk['stake_f'])}/10 {est}</p>")
    else:
        caja_pick = "<p><b>Pick:</b> no hemos publicado pick para este partido. Si sale, llegará al <a href=\"/telegram/\">canal de Telegram</a> y se apuntará aquí.</p>"
    caja = f"""<div class="box"><p><b>{e(hub['nombre'])}</b> · {fecha_txt}</p>{caja_pick}<p><b>La clave:</b> {e(clave)}</p></div>"""

    # Ataque contra defensa
    ataque = (f"<p>{e(h)} marca <b>{fnum(sh['gf'])} goles por partido en casa</b> y {e(a)} encaja <b>{fnum(sa['gc'])} fuera</b>. "
              f"Al revés, {e(a)} marca {fnum(sa['gf'])} fuera y {e(h)} encaja {fnum(sh['gc'])} en casa. "
              f"{e(h)} dejó la portería a cero en {sh['cero']} de {sh['n']} y {e(a)} se quedó sin marcar en {sa['sinmarcar']} de {sa['n']}.</p>")

    # Cara a cara
    cara = [m for m in ms if {m["h"], m["a"]} == {h, a}][-7:]
    if cara:
        filas = "".join(f'<tr><td>{m["f"].strftime("%d/%m/%y")}</td><td>{e(m["h"])} {m["hg"]}-{m["ag"]} {e(m["a"])}</td></tr>' for m in reversed(cara))
        cara_html = f"""<h2>Cara a cara: los últimos {len(cara)} {'duelo' if len(cara) == 1 else 'duelos'}</h2>
<div style="overflow-x:auto" class="tbl"><table><thead><tr><th>Fecha</th><th>Partido</th></tr></thead><tbody>{filas}</tbody></table></div>"""
    else:
        cara_html = f"<h2>Cara a cara</h2><p>{e(h)} y {e(a)} no se han enfrentado en {e(hub['nombre'])} en las dos últimas temporadas.</p>"

    if pk:
        gs, gt = guia_mercado(pk["txt"])
        nuestro = (f"<p>Nuestro pronóstico es <b>{e(pk['txt'])} a cuota {fnum(pk['cuota_f'])}</b>, con stake {int(pk['stake_f'])}/10 (1 u = 100 €). "
                   f"Pasa los filtros del <a href=\"/metodo/\">método Sportia</a>: los dos equipos lo respaldan en sus últimos 11 y en sus últimos 6. "
                   f"Si es tu primera vez con este mercado, lee la <a href=\"/guias/{gs}/\">guía de {gt}</a>.</p>")
        if pk.get("marcador"):
            nuestro += f"<p>Resultado: <b>{e(pk['marcador'])}</b>. {'Los datos no mienten.' if pk['estado'] == 'acierto' else 'Hoy los datos fallaron. Nosotros no nos escondemos.' if pk['estado'] == 'fallo' else ''}</p>"
    else:
        gs, gt = guia_mercado(mercado or "")
        fuerte = (f"El dato más fuerte del cruce apunta a <b>{e(mercado)}</b>; la <a href=\"/guias/{gs}/\">guía de {gt}</a> explica cómo leerlo."
                  if mercado else "Aquí ningún mercado llega a ese 7 de 11 en los dos equipos, así que lo normal es que no haya pick.")
        nuestro = (f"<p>No hay pick publicado: un partido solo tiene pick si los dos equipos lo respaldan en al menos 7 de sus últimos 11 y 4 de sus últimos 6, "
                   f"y si los datos ven al menos 5 puntos de ventaja sobre la cuota. {fuerte}</p>")

    body = f"""<div class="wrap prose"><h1 style="margin-top:20px">Pronóstico {e(h)} vs {e(a)}: <span class="accent">{e(titulo_ang)}</span></h1>
<p class="byline">Por <a href="/autor/alejandro-ruiz/">Alejandro Ruiz</a> · Actualizado el {fecha_larga(dt.date.today().isoformat())} · Datos de football-data.co.uk</p>
<p>El pronóstico del {e(h)} vs {e(a)} parte de los <b>últimos 11 partidos de {e(h)} en casa y de {e(a)} fuera</b>. {e(h)} suma {sh['v']} victorias, {sh['e']} empates y {sh['d']} derrotas en casa; {e(a)}, {sa['v']}-{sa['e']}-{sa['d']} fuera.</p>
{caja}
<h2>{e(h)} en casa: sus últimos {sh['n']}</h2>{_resumen(h, sh, "casa", fnum, e)}<p><a href="/equipos/{slug(h)}/">Estadísticas completas de {e(h)}</a></p>{_tabla_partidos(mh, h, "casa", fecha_larga, e)}
<h2>{e(a)} fuera: sus últimos {sa['n']}</h2>{_resumen(a, sa, "fuera", fnum, e)}<p><a href="/equipos/{slug(a)}/">Estadísticas completas de {e(a)}</a></p>{_tabla_partidos(ma, a, "fuera", fecha_larga, e)}
<h2>Ataque contra defensa</h2>{ataque}
{cara_html}
<h2>Nuestro pronóstico</h2>{nuestro}
<p>Más: <a href="/pronosticos/{hub['slug']}/">pronósticos de {e(hub['nombre'])}</a> · <a href="/historico/">histórico de pronósticos</a> · <a href="/pronosticos/">pronósticos de hoy</a>.</p></div>"""

    title = f"Pronóstico {h} vs {a}: {titulo_ang} | Sportia"
    if len(title) > 60:
        title = f"Pronóstico {h} vs {a} | Sportia"
    desc = f"Pronóstico {h} vs {a} ({hub['nombre']}, {p['k'].strftime('%d/%m')}): {clave}"[:155]
    liga = LIGA_SCHEMA.get(hub["fd"], {})
    local, visit = {"@type": "SportsTeam", "name": h}, {"@type": "SportsTeam", "name": a}
    evento = {"@type": "SportsEvent", "name": f"{h} vs {a}", "description": f"Pronóstico y estadísticas del {h} vs {a} de {hub['nombre']}. {clave}",
              "startDate": p["k"].replace(tzinfo=MADRID).isoformat(timespec="minutes"),
              "eventStatus": "https://schema.org/EventScheduled", "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
              "sport": "Fútbol", "location": {"@type": "Place", "name": f"Estadio de {h}",
                                               "address": {"@type": "PostalAddress", "addressCountry": liga.get("pais", "")}},
              "homeTeam": local, "awayTeam": visit, "competitor": [local, visit], "performer": [local, visit]}
    if liga:
        evento["organizer"] = {"@type": "SportsOrganization", "name": hub["nombre"], "url": liga["url"]}
        evento["image"] = f"https://sportiapicks.com/assets/img/lg/{liga['logo']}.png"
    schema = [evento,
              {"@type": "Article", "headline": f"Pronóstico {h} vs {a}: {titulo_ang}", "author": {"@type": "Person", "@id": "https://sportiapicks.com/autor/alejandro-ruiz/#person", "name": "Alejandro Ruiz", "url": "https://sportiapicks.com/autor/alejandro-ruiz/"},
               "publisher": {"@id": "https://sportiapicks.com/#org"}, "dateModified": dt.date.today().isoformat(), "inLanguage": "es-ES",
               "url": f"https://sportiapicks.com/{url}"}]
    crumbs = [("Pronósticos", "/pronosticos/"), (hub["nombre"], f"/pronosticos/{hub['slug']}/"), (f"{h} vs {a}", "/" + url)]
    return url + "index.html", title, desc, body, crumbs, schema, url


def previas_publicadas(root):
    """URLs de todas las previas que existen en el repo (para el sitemap)."""
    base = os.path.join(root, "pronosticos")
    out = []
    for liga in sorted(os.listdir(base)) if os.path.isdir(base) else []:
        d = os.path.join(base, liga)
        if not os.path.isdir(d):
            continue
        for sub in sorted(os.listdir(d)):
            if "-vs-" in sub and os.path.exists(os.path.join(d, sub, "index.html")):
                out.append(f"pronosticos/{liga}/{sub}/")
    return out
